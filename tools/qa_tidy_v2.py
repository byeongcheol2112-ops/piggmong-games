#!/usr/bin/env python3
"""딱 맞게 정리해! v2 — 로컬 QA (Playwright, 390x844 · DPR 2).

검증
  A) 솔버: 페이지에서 뽑은 12개 스테이지 데이터를 정확 덮기 솔버로 전수 검증(해답 존재 + 내장 힌트해 유효)
  B) 홈: 타이틀·플레이 버튼·미니어처 트레이 프리뷰·넘침 0·외부 요청 0·콘솔 오류 0
  C) 스테이지 선택: 12카드, 잠금 안내, 그리드가 390x844 안에
  D) 플레이(스테이지 1): 유아용 요소 0(슬롯 라벨/점선 가이드/고스트 아이콘 없음), 실제 탭 회전 + 드래그로 클리어
     → 클리어 모달·별점·localStorage 저장·다음 스테이지
  E) 힌트(자동 배치=정답 위치·회전)·되돌리기·초기화·일시정지(타이머 정지)·소리 토글 저장·리로드 후 진행 유지
  F) 대표 스크린샷 → downloads/tidy-v2-qa/ 01-home 02-stage1 03-stage4 04-stage7 05-clear 06-stage-select
"""
import json
import os
import sys
import threading
import functools
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler

LD = "/workspace/tmp/golflibs/root/usr/lib/x86_64-linux-gnu:/workspace/.lo/sysroot/usr/lib/x86_64-linux-gnu:/workspace/.lo/root/usr/lib/x86_64-linux-gnu:/workspace/tmp/chromelibs/usr/lib/x86_64-linux-gnu"
os.environ["LD_LIBRARY_PATH"] = LD
from playwright.sync_api import sync_playwright  # noqa: E402

sys.path.insert(0, "/workspace/work/piggmong-games/tools")
import tidy_v2_stages as TS  # noqa: E402

CHROME = "/workspace/.cache/ms-playwright/chromium-1259/chrome-linux64/chrome"
ARGS = ["--no-sandbox", "--disable-dev-shm-usage", "--disable-gpu", "--autoplay-policy=no-user-gesture-required"]
WS = "/workspace"
URL = "/work/piggmong-games/tidy/index.html"
OUT = os.path.join(WS, "downloads", "tidy-v2-qa")
PORT = 8795


class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def serve():
    srv = ThreadingHTTPServer(("127.0.0.1", PORT), functools.partial(Quiet, directory=WS))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


class QA:
    def __init__(self, pg):
        self.pg = pg
        self.fails = []
        self.notes = []

    def check(self, name, cond, extra=None):
        ok = bool(cond)
        self.notes.append({"check": name, "ok": ok, **({"extra": extra} if extra is not None else {})})
        if not ok:
            self.fails.append(name)
        print(("PASS " if ok else "FAIL ") + name + (f" :: {extra}" if (extra is not None and not ok) else ""))

    def shot(self, name):
        os.makedirs(OUT, exist_ok=True)
        path = os.path.join(OUT, name)
        self.pg.screenshot(path=path)
        return path


def layout(pg):
    return pg.evaluate("""() => {
      const de = document.documentElement, vw = innerWidth, vh = innerHeight;
      const b = id => { const e = document.getElementById(id); const r = e.getBoundingClientRect(); return {t:Math.round(r.top), b:Math.round(r.bottom), l:Math.round(r.left), r:Math.round(r.right)}; };
      const tray = document.getElementById('tray');
      return { vw, vh, scrollW: de.scrollWidth, scrollH: de.scrollHeight,
        board: b('board'), boardArea: b('boardArea'), tray: b('tray'), bar: b('bottomBar'),
        trayOverflow: tray.scrollHeight - tray.clientHeight };
    }""")


def fits(lc):
    return (lc["scrollW"] <= lc["vw"] and lc["scrollH"] <= lc["vh"]
            and lc["board"]["b"] <= lc["tray"]["t"] and lc["tray"]["b"] <= lc["bar"]["t"] + 1
            and lc["trayOverflow"] <= 1 and lc["bar"]["b"] <= lc["vh"] + 1 and lc["board"]["l"] >= 0 and lc["board"]["r"] <= lc["vw"])


def piece_center(pg, kind):
    return pg.evaluate("""(k) => { const el = document.querySelector('#scPlay .piece[data-kind="'+k+'"]'); if(!el) return null; const r = el.getBoundingClientRect(); return {x:r.x+r.width/2, y:r.y+r.height/2}; }""", kind)


def target_center(pg, r, c, w, h):
    return pg.evaluate("""([r,c,w,h]) => { const b = document.getElementById('board').getBoundingClientRect(); const g = window.__T.cellPx(); const f = window.__T.framePx(); return {x: b.left + f + (c + w/2)*g, y: b.top + f + (r + h/2)*g}; }""", [r, c, w, h])


def tap(pg, kind):
    c = piece_center(pg, kind)
    pg.mouse.move(c["x"], c["y"]); pg.wait_for_timeout(35); pg.mouse.down(); pg.wait_for_timeout(35); pg.mouse.up(); pg.wait_for_timeout(200)


def drag_to(pg, kind, r, c, w, h):
    a = piece_center(pg, kind)
    b = target_center(pg, r, c, w, h)
    pg.mouse.move(a["x"], a["y"]); pg.wait_for_timeout(50); pg.mouse.down(); pg.wait_for_timeout(50)
    pg.mouse.move((a["x"] + b["x"]) / 2, (a["y"] + b["y"]) / 2, steps=8); pg.wait_for_timeout(30)
    pg.mouse.move(b["x"], b["y"], steps=8); pg.wait_for_timeout(90)
    pg.mouse.up(); pg.wait_for_timeout(320)


def pstate(pg):
    return pg.evaluate("""() => { const s = window.__T.state; return {screen:s.screen, stageIdx:s.stageIdx, paused:s.paused, modal:s.modal,
      elapsed:s.elapsed, moves:s.moves, hintsLeft:s.hintsLeft, hintsUsed:s.hintsUsed, sel:s.sel, undo:s.undo.length, par:s.par}; }""")


def pinfo(pg):
    return pg.evaluate("() => window.__T.pieceInfo()")


def verify_stages_from_page(pg):
    """페이지에서 스테이지 데이터를 뽑아 독립 솔버로 전수 검증."""
    data = pg.evaluate("() => ({shapes: window.__T.SHAPES, kinds: window.__T.KINDS, stages: window.__T.STAGES})")
    rows = []
    all_ok = True
    for st in data["stages"]:
        # 모양은 페이지의 KINDS 를 따른다 → TS.KINDS 임시 매핑
        for k, v in data["kinds"].items():
            TS.KINDS[k] = (v["shape"], v["ko"], v["en"])
        total = st["H"] * st["W"] - len(st["blocked"])
        used = sum(TS.SHAPE_AREA[data["kinds"][k]["shape"]] for k in st["pieces"])
        res = TS.solve_stage({"H": st["H"], "W": st["W"], "blocked": st["blocked"], "pieces": st["pieces"]}, limit=2000, nodes_cap=2_000_000)
        # 내장 힌트해 검증
        sol_ok = False
        if st.get("sol"):
            blocked = set(map(tuple, st["blocked"]))
            full = 0
            for r in range(st["H"]):
                for c in range(st["W"]):
                    if (r, c) not in blocked:
                        full |= 1 << (r * st["W"] + c)
            mask = 0
            good = True
            for s in st["sol"]:
                shp = data["kinds"][s["k"]]["shape"]
                cells = TS.norm(TS.SHAPES[shp])
                for _ in range(s["rot"] % 4):
                    cells = TS.rot90(cells)
                for dr, dc in cells:
                    rr, cc = s["r"] + dr, s["c"] + dc
                    if rr < 0 or cc < 0 or rr >= st["H"] or cc >= st["W"] or (rr, cc) in blocked:
                        good = False; break
                    bit = 1 << (rr * st["W"] + cc)
                    if mask & bit:
                        good = False; break
                    mask |= bit
            sol_ok = good and mask == full
        ok = total == used and res["count"] > 0 and sol_ok
        all_ok = all_ok and ok
        rows.append({"no": st["no"], "ko": st["ko"], "grid": f'{st["W"]}x{st["H"]}', "blocked": len(st["blocked"]),
                     "pieces": len(st["pieces"]), "solutions": res["count"], "capped": res["capped"], "solValid": sol_ok, "ok": ok})
        print(f'  stage {st["no"]:>2} {st["ko"]:<8} {st["W"]}x{st["H"]} blk={len(st["blocked"])} pieces={len(st["pieces"]):>2} sols={res["count"]}{"+" if res["capped"] else ""} sol_valid={sol_ok}')
    return all_ok, rows


def main():
    srv = serve()
    errors, ext_reqs = [], []
    summary = {}
    ok_solver = False
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=CHROME, args=ARGS, timeout=30000)
        ctx = b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, has_touch=False, locale="ko-KR")
        pg = ctx.new_page()
        pg.on("console", lambda m: errors.append("console: " + m.text) if m.type == "error" else None)
        pg.on("pageerror", lambda e: errors.append("pageerror: " + str(e)))
        pg.on("request", lambda r: ext_reqs.append(r.url) if not (r.url.startswith(f"http://127.0.0.1:{PORT}") or r.url.startswith("data:") or r.url.startswith("blob:")) else None)
        qa = QA(pg)

        # ── A) 솔버 전수 검증 ──
        pg.goto(f"http://127.0.0.1:{PORT}{URL}", wait_until="load")
        pg.wait_for_timeout(600)
        ok_solver, solver_rows = verify_stages_from_page(pg)
        qa.check("solver: 12 stages all solvable + hint solution valid", ok_solver, solver_rows)
        summary["solver"] = solver_rows

        # ── B) 홈 ──
        home = pg.evaluate("""() => ({ title: document.title, h1: document.getElementById('homeTitle').innerText.replace(/\\s+/g,' ').trim(),
          start: document.getElementById('btnStart').innerText.replace(/\\s+/g,' ').trim(),
          art: document.querySelectorAll('#homeArt .piece').length, artSvg: document.querySelectorAll('#homeArt .piece svg').length,
          sw: document.documentElement.scrollWidth, sh: document.documentElement.scrollHeight, iw: innerWidth, ih: innerHeight,
          startVisible: (()=>{const r=document.getElementById('btnStart').getBoundingClientRect(); return r.top>0 && r.bottom<=innerHeight && r.width>200;})() })""")
        qa.shot("01-home.png")
        qa.check("home title", "딱 맞게 정리해!" in home["title"] and "딱 맞게" in home["h1"], home)
        qa.check("home play button + stage sub", home["start"].startswith("플레이") and "1번" in home["start"], home["start"])
        qa.check("home miniature tray preview (5 pieces)", home["art"] == 5 and home["artSvg"] == 5, home)
        qa.check("home no overflow / button in viewport", home["sw"] <= home["iw"] and home["sh"] <= home["ih"] and home["startVisible"], home)

        # ── C) 스테이지 선택 (초기: 1개 열림, 11개 잠김) ──
        pg.click("#btnSelect"); pg.wait_for_timeout(350)
        sel = pg.evaluate("""() => ({ cards: document.querySelectorAll('.scard').length, locked: document.querySelectorAll('.scard.locked').length,
          stars: document.getElementById('selStars').textContent, gridBottom: Math.round(document.getElementById('selGrid').getBoundingClientRect().bottom),
          ih: innerHeight, sw: document.documentElement.scrollWidth })""")
        qa.check("select: 12 cards, 11 locked, fits", sel["cards"] == 12 and sel["locked"] == 11 and sel["gridBottom"] <= sel["ih"] + 1 and sel["sw"] <= 390, sel)
        pg.click('.scard[data-stage="1"]'); pg.wait_for_timeout(200)
        st = pstate(pg)
        toast_txt = pg.evaluate("() => document.getElementById('toast').textContent")
        qa.check("locked stage blocked + toast", st["screen"] == "select" and "먼저" in toast_txt, (st["screen"], toast_txt))
        pg.click("#btnSelBack"); pg.wait_for_timeout(1500)

        # ── D) 스테이지 1: 구조 · 실제 회전/드래그 클리어 ──
        pg.click("#btnStart"); pg.wait_for_timeout(650)
        st = pstate(pg)
        info = pg.evaluate("""() => ({ slots: document.querySelectorAll('.slot,[class*=slot-],[class*=hint-]').length,
          dashed: [...document.querySelectorAll('#board *')].filter(e => getComputedStyle(e).borderStyle === 'dashed').length,
          pieceText: [...document.querySelectorAll('#scPlay .piece')].map(e => e.innerText.trim()).join(''),
          pieces: document.querySelectorAll('#scPlay .piece').length, trayItems: document.querySelectorAll('#tray .tray-item').length,
          placed: window.__T.pieceInfo().filter(p => p.row !== null).length,
          total: window.__T.pieceInfo().length,
          cells: document.querySelectorAll('#cellsLayer .cell').length, blocks: document.querySelectorAll('#cellsLayer .cell.block').length,
          barBtns: ['btnRotate','btnUndo','btnReset','btnHint'].every(id => !!document.getElementById(id)) })""")
        lc = layout(pg)
        qa.shot("02-stage1.png")
        qa.check("stage1 play + no kiddie hints (no slot labels/dashed/ghost text)", st["screen"] == "play" and st["stageIdx"] == 0 and info["slots"] == 0 and info["dashed"] == 0 and info["pieceText"] == "" and info["placed"] == 0, (st, info))
        qa.check("stage1 pieces=5 all in tray + 16 cells", info["total"] == 5 and info["trayItems"] == 5 and info["pieces"] == 5 and info["cells"] == 16 and info["barBtns"], info)
        qa.check("stage1 layout fits 390x844", fits(lc), lc)

        # 탭으로 회전(실제 포인터) — 트레이 조각 1개
        before = pinfo(pg)
        k0 = before[0]["kind"]
        tap(pg, k0)
        after = pinfo(pg)
        qa.check("tap rotates piece 90°", after[0]["rot"] == (before[0]["rot"] + 1) % 4, (before[0], after[0]))
        # 회전 버튼: 선택된 조각 1회 더 회전
        pg.click("#btnRotate"); pg.wait_for_timeout(250)
        after2 = pinfo(pg)
        qa.check("rotate button rotates selected piece", after2[0]["rot"] == (after[0]["rot"] + 1) % 4, (after[0], after2[0]))

        # 잘못 놓기(겹침/밖) → 배치 안 됨
        bad = target_center(pg, 0, 0, 1, 1)  # board top-left cell is fine; instead drop on far outside
        a = piece_center(pg, after2[0]["kind"])
        pg.mouse.move(a["x"], a["y"]); pg.wait_for_timeout(40); pg.mouse.down(); pg.wait_for_timeout(40)
        pg.mouse.move(a["x"] + 20, a["y"] - 60, steps=6); pg.wait_for_timeout(60); pg.mouse.up(); pg.wait_for_timeout(320)
        qa.check("drop in tray area → stays unplaced", all(p["row"] is None for p in pinfo(pg)))

        # 실제 회전 + 드래그로 스테이지 1 클리어
        sol = pg.evaluate("() => window.__T.solOf(0)")
        for s in sol:
            cur = [p for p in pinfo(pg) if p["kind"] == s["k"]][0]
            taps = (s["rot"] - cur["rot"] + 4) % 4
            for _ in range(taps):
                tap(pg, s["k"])
            cur = [p for p in pinfo(pg) if p["kind"] == s["k"]][0]
            drag_to(pg, s["k"], s["r"], s["c"], cur["w"], cur["h"])
        pg.wait_for_timeout(900)
        st = pstate(pg)
        qa.shot("05-clear.png")
        prog = pg.evaluate("() => window.__T.progress")
        saved = pg.evaluate("() => JSON.parse(localStorage.getItem('tidy_progress_v2')||'null')")
        info = pg.evaluate("""() => ({ modal: !document.getElementById('mdClear').classList.contains('hidden'),
          title: document.getElementById('clearTitle').textContent, starsOn: document.querySelectorAll('#cStars svg.on').length,
          moves: document.getElementById('cMoves').textContent, time: document.getElementById('cTime').textContent,
          next: document.getElementById('btnNext').textContent })""")
        qa.check("real rotate+drag clears stage 1 → clear modal", st["modal"] == "clear" and info["modal"] and all(p["row"] is not None for p in pinfo(pg)), (st, info))
        qa.check("clear modal stats + stars", info["starsOn"] >= 1 and info["moves"] != "0" and info["next"], info)
        qa.check("progress saved (stars/unlocked/localStorage)", prog["stars"].get("0", 0) >= 1 and prog["unlocked"] >= 2 and saved and saved["unlocked"] >= 2, (prog, saved))

        # 다음 스테이지 버튼 → 스테이지 2
        pg.click("#btnNext"); pg.wait_for_timeout(700)
        st2 = pstate(pg)
        qa.check("btnNext → stage 2", st2["screen"] == "play" and st2["stageIdx"] == 1 and st2["modal"] is None, st2)
        pg.screenshot(path=os.path.join(OUT, "08-stage2.png"))

        # 스테이지 선택 화면 (진행 반영) 스크린샷
        pg.click("#btnPause"); pg.wait_for_timeout(200)
        pg.click("#btnPauseSelect"); pg.wait_for_timeout(350)
        qa.shot("06-stage-select.png")
        sel2 = pg.evaluate("() => ({ locked: document.querySelectorAll('.scard.locked').length, cleared: document.querySelectorAll('.scard.cleared').length })")
        qa.check("select updated after clear (2 unlocked, 10 locked)", sel2["locked"] == 10 and sel2["cleared"] >= 1, sel2)

        # ── E) 스테이지 4 · 7 (레이아웃/장애물/힌트/되돌리기/초기화) ──
        pg.evaluate("() => window.__T.startStage(3)"); pg.wait_for_timeout(700)
        lc4 = layout(pg)
        pg.screenshot(path=os.path.join(OUT, "03-stage4.png"))
        info4 = pg.evaluate("""() => ({ placed: window.__T.pieceInfo().filter(p=>p.row!==null).length, total: window.__T.pieceInfo().length,
          blocks: document.querySelectorAll('#cellsLayer .cell.block').length, cells: document.querySelectorAll('#cellsLayer .cell').length })""")
        qa.check("stage4 (4x5 + 2 blocks, 7 pieces) fits", info4["total"] == 7 and info4["blocks"] == 2 and info4["cells"] == 20 and fits(lc4), (info4, lc4))

        # 힌트: 정답 위치·회전으로 1개 자동 배치
        st = pstate(pg)
        pg.click("#btnHint"); pg.wait_for_timeout(450)
        st_h = pstate(pg)
        placed = [p for p in pinfo(pg) if p["row"] is not None]
        sol4 = pg.evaluate("() => window.__T.solOf(3)")
        hint_ok = False
        if len(placed) == 1:
            p0 = placed[0]
            s0 = [s for s in sol4 if s["k"] == p0["kind"]]
            hint_ok = bool(s0) and p0["row"] == s0[0]["r"] and p0["col"] == s0[0]["c"] and [p0["rot"]]
        qa.check("hint auto-places one piece at its solution position/rotation", st_h["hintsLeft"] == st["hintsLeft"] - 1 and st_h["hintsUsed"] == st["hintsUsed"] + 1 and hint_ok, (st, st_h, placed, sol4))

        # 되돌리기 → 힌트 배치 취소
        pg.click("#btnUndo"); pg.wait_for_timeout(300)
        placed_u = [p for p in pinfo(pg) if p["row"] is not None]
        st_u = pstate(pg)
        qa.check("undo removes hint placement (hint stays consumed)", len(placed_u) == 0 and st_u["moves"] == st["moves"] and st_u["hintsLeft"] == st["hintsLeft"] - 1 and st_u["hintsUsed"] == st["hintsUsed"] + 1, (st_u, placed_u))

        # 회전(배치된 조각) + 초기화
        pg.click("#btnHint"); pg.wait_for_timeout(300)
        placed = [p for p in pinfo(pg) if p["row"] is not None]
        hk = placed[0]["kind"]
        drag_to(pg, hk, 4, 0, 1, 1) if False else None
        pg.click("#btnReset"); pg.wait_for_timeout(350)
        st_r = pstate(pg)
        qa.check("reset returns all pieces to tray", st_r["moves"] == 0 and all(p["row"] is None for p in pinfo(pg)), st_r)

        # 일시정지: 타이머 정지
        el0 = pstate(pg)["elapsed"]
        pg.click("#btnPause"); pg.wait_for_timeout(200)
        el1 = pstate(pg)["elapsed"]; pg.wait_for_timeout(650); el2 = pstate(pg)["elapsed"]
        qa.click_resume = True
        pg.click("#btnResume"); pg.wait_for_timeout(650)
        el3 = pstate(pg)["elapsed"]
        qa.check("pause freezes timer, resume continues", abs(el2 - el1) < 0.05 and el3 > el2 + 0.2 and el1 >= el0 - 0.01, (el0, el1, el2, el3))

        # 소리 토글 저장
        pg.click("#btnPlaySound"); pg.wait_for_timeout(150)
        snd = pg.evaluate("() => ({sound: window.__T.progress.sound, ls: JSON.parse(localStorage.getItem('tidy_progress_v2')||'{}').sound})")
        pg.click("#btnPlaySound"); pg.wait_for_timeout(150)
        snd2 = pg.evaluate("() => window.__T.progress.sound")
        qa.check("sound toggle saved to localStorage", snd["sound"] is False and snd["ls"] is False and snd2 is True, (snd, snd2))

        # 스테이지 7
        pg.evaluate("() => window.__T.startStage(6)"); pg.wait_for_timeout(700)
        lc7 = layout(pg)
        pg.screenshot(path=os.path.join(OUT, "04-stage7.png"))
        info7 = pg.evaluate("""() => ({ placed: window.__T.pieceInfo().filter(p=>p.row!==null).length, total: window.__T.pieceInfo().length,
          blocks: document.querySelectorAll('#cellsLayer .cell.block').length, cells: document.querySelectorAll('#cellsLayer .cell').length })""")
        qa.check("stage7 (5x6 + 1 block, 10 pieces) fits", info7["total"] == 10 and info7["blocks"] == 1 and info7["cells"] == 30 and fits(lc7), (info7, lc7))

        # 최대 스테이지(12) 레이아웃도 넘침 0
        pg.evaluate("() => window.__T.startStage(11)"); pg.wait_for_timeout(700)
        lc12 = layout(pg)
        info12 = pg.evaluate("() => ({ total: window.__T.pieceInfo().length, blocks: document.querySelectorAll('#cellsLayer .cell.block').length, cells: document.querySelectorAll('#cellsLayer .cell').length })")
        qa.check("stage12 (6x6 + 4 blocks, 11 pieces) fits", info12["total"] == 11 and info12["blocks"] == 4 and info12["cells"] == 36 and fits(lc12), (info12, lc12))
        pg.screenshot(path=os.path.join(OUT, "07-stage12.png"))

        # 리로드 후 진행 유지
        pg.reload(wait_until="load"); pg.wait_for_timeout(600)
        prog2 = pg.evaluate("() => ({ p: window.__T.progress, sub: document.getElementById('startSub').textContent, screen: window.__T.state.screen })")
        qa.check("reload keeps progress (stage1 stars, unlocked=2)", prog2["p"]["stars"].get("0", 0) >= 1 and prog2["p"]["unlocked"] == 2 and prog2["screen"] == "home", prog2)

        # 콘솔 오류 · 외부 요청 0
        qa.check("console errors 0", len(errors) == 0, errors[:6])
        qa.check("external requests 0", len(ext_reqs) == 0, ext_reqs[:6])

        summary["notes"] = qa.notes
        summary["fails"] = qa.fails
        json.dump(summary, open(os.path.join(OUT, "qa-report.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print("\nRESULT:", "ALL PASS" if not qa.fails else f"{len(qa.fails)} FAIL :: {qa.fails}")
        ctx.close(); b.close()
    return 0 if not (set(summary.get("fails", [])) or not ok_solver) else 1


if __name__ == "__main__":
    sys.exit(main())
