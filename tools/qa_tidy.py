#!/usr/bin/env python3
"""딱 맞게 정리해! 로컬 QA (Playwright, 390x844 · DPR 2).

검증 항목
  1) 첫 화면(로고 + 시작하기) · 가로/세로 넘침 0 · 콘솔 오류 0 · 외부 요청 0
  2) 잠긴 스테이지 안내 · 잘못 놓기(실수/콤보 리셋) · 빈 곳 드롭(실수 아님)
  3) 힌트(3회) · 일시정지(타이머 정지) · 다시 시작 · 소리 토글 저장 · 시간 초과 → 재도전
  4) 실제 드래그&스냅으로 스테이지 1 클리어(별 3개) · localStorage 진행도 저장 · 다음 스테이지
  5) 스테이지 3·5·8·10 화면(진행도 주입) · 힌트 하이라이트 · 일시정지/시간초과 화면
  6) 대표 스크린샷 → downloads/tidy-qa/
"""
import functools
import json
import os
import sys
import threading
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler

LD = "/workspace/tmp/golflibs/root/usr/lib/x86_64-linux-gnu:/workspace/.lo/sysroot/usr/lib/x86_64-linux-gnu:/workspace/.lo/root/usr/lib/x86_64-linux-gnu:/workspace/tmp/chromelibs/usr/lib/x86_64-linux-gnu"
os.environ["LD_LIBRARY_PATH"] = LD
from playwright.sync_api import sync_playwright  # noqa: E402

CHROME = "/workspace/.cache/ms-playwright/chromium-1259/chrome-linux64/chrome"
ARGS = ["--no-sandbox", "--disable-dev-shm-usage", "--disable-gpu", "--autoplay-policy=no-user-gesture-required"]
WS = "/workspace"
URL = "/work/piggmong-games/tidy/index.html"
OUT = os.path.join(WS, "downloads", "tidy-qa")
PORT = 8794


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


def layout_check(pg):
    return pg.evaluate("""() => {
      const vw = innerWidth, vh = innerHeight;
      const de = document.documentElement;
      const bar = document.getElementById('bottomBar');
      const tray = document.getElementById('tray');
      const cards = [...document.querySelectorAll('.tcard')];
      const barR = bar ? bar.getBoundingClientRect() : null;
      const trayR = tray ? tray.getBoundingClientRect() : null;
      const maxCardBottom = cards.reduce((m, e) => Math.max(m, e.getBoundingClientRect().bottom), 0);
      return {
        vw, vh, scrollW: de.scrollWidth, scrollH: de.scrollHeight,
        barBottom: barR ? Math.round(barR.bottom) : null,
        trayBottom: trayR ? Math.round(trayR.bottom) : null,
        maxCardBottom: Math.round(maxCardBottom),
        overflowX: de.scrollWidth - vw,
        fits: (!barR || barR.bottom <= vh + 1) && maxCardBottom <= vh + 1 && de.scrollWidth <= vw,
        fullScreen: !document.getElementById('scPlay').classList.contains('hidden'),
      };
    }""")


def rects(pg, item, slot):
    return pg.evaluate("""([it, sl]) => {
      const card = document.querySelector(`.tcard[data-item="${it}"]`);
      const slot = document.querySelector(`.slot[data-slot="${sl}"]`);
      if (!card || !slot) return null;
      const a = card.getBoundingClientRect(), b = slot.getBoundingClientRect();
      return {ax: a.x + a.width / 2, ay: a.y + a.height / 2, bx: b.x + b.width / 2, by: b.y + b.height / 2,
              sw: b.width, sh: b.height};
    }""", [item, slot])


def drag(pg, item, slot, hold=90):
    c = rects(pg, item, slot)
    assert c, f"missing {item} -> {slot}"
    pg.mouse.move(c["ax"], c["ay"])
    pg.wait_for_timeout(50)
    pg.mouse.down()
    pg.wait_for_timeout(60)
    pg.mouse.move((c["ax"] + c["bx"]) / 2, (c["ay"] + c["by"]) / 2, steps=10)
    pg.wait_for_timeout(30)
    pg.mouse.move(c["bx"], c["by"], steps=10)
    pg.wait_for_timeout(hold)
    pg.mouse.up()
    pg.wait_for_timeout(300)


def drag_blank(pg, item):
    c = rects(pg, item, item)
    pg.mouse.move(c["ax"], c["ay"])
    pg.wait_for_timeout(50)
    pg.mouse.down()
    pg.wait_for_timeout(60)
    pg.mouse.move(c["ax"] + 10, c["ay"] - 120, steps=10)
    pg.wait_for_timeout(80)
    pg.mouse.up()
    pg.wait_for_timeout(300)


def state(pg):
    return pg.evaluate("""() => { const s = window.__T.state; return {
      screen: s.screen, stageIdx: s.stageIdx, paused: s.paused, modal: s.modal,
      timeLeft: s.timeLeft, combo: s.combo, maxCombo: s.maxCombo, mistakes: s.mistakes,
      score: s.score, hintsLeft: s.hintsLeft, placed: s.placedCount, total: s.total, sel: s.selItem }; }""")


def main():
    srv = serve()
    errors, ext_reqs = [], []
    qa = None
    summary = {}
    try:
        with sync_playwright() as p:
            b = p.chromium.launch(executable_path=CHROME, args=ARGS, timeout=30000)
            ctx = b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2,
                                has_touch=False, locale="ko-KR")
            pg = ctx.new_page()
            pg.on("console", lambda m: errors.append("console: " + m.text) if m.type == "error" else None)
            pg.on("pageerror", lambda e: errors.append("pageerror: " + str(e)))
            pg.on("request", lambda r: ext_reqs.append(r.url) if not r.url.startswith(f"http://127.0.0.1:{PORT}") and not r.url.startswith("data:") else None)
            qa = QA(pg)

            # ── 1) 홈 ──
            pg.goto(f"http://127.0.0.1:{PORT}{URL}", wait_until="load")
            pg.wait_for_timeout(700)
            info = pg.evaluate("""() => ({title: document.title, sw: document.documentElement.scrollWidth, sh: document.documentElement.scrollHeight,
              iw: innerWidth, ih: innerHeight,
              start: document.getElementById('btnStart').innerText.replace(/\\s+/g,' ').trim(),
              sel: !!document.getElementById('btnSelect'), art: !!document.querySelector('#homeArt svg'),
              starBtnVisible: (()=>{const b=document.getElementById('btnStart').getBoundingClientRect(); return b.top>0 && b.bottom<=innerHeight;})(),
              bodyText: document.body.innerText.replace(/\\s+/g,' ').trim().length })""")
            qa.shot("01-home.png")
            qa.check("home title", "딱 맞게 정리해!" in info["title"], info)
            qa.check("home 시작하기 버튼 + 부제", info["start"].startswith("시작하기") and "1번 · 책상 정리" in info["start"], info["start"])
            qa.check("home no overflow", info["sw"] <= info["iw"] and info["sh"] <= info["ih"], info)
            qa.check("home start button in viewport", info["starBtnVisible"], info)
            qa.check("home 깔끔(본문 짧음)", info["bodyText"] < 120, info["bodyText"])

            # ── 2) 스테이지 선택(초기: 1개 열림, 9개 잠김) ──
            pg.click("#btnSelect"); pg.wait_for_timeout(350)
            sel = pg.evaluate("""() => ({cards: document.querySelectorAll('.scard').length, locked: document.querySelectorAll('.scard.locked').length,
              stars: document.getElementById('selStars').textContent, sw: document.documentElement.scrollWidth,
              gridBottom: Math.round(document.getElementById('selGrid').getBoundingClientRect().bottom), ih: innerHeight})""")
            qa.shot("12-select-locked.png")
            qa.check("select 10 cards, 9 locked", sel["cards"] == 10 and sel["locked"] == 9, sel)
            qa.check("select grid fits viewport", sel["gridBottom"] <= sel["ih"] + 1 and sel["sw"] <= 390, sel)
            pg.click('.scard[data-stage="1"]'); pg.wait_for_timeout(200)
            toast_txt = pg.evaluate("() => document.getElementById('toast').textContent")
            st = state(pg)
            qa.check("locked stage blocked + toast", st["screen"] == "select" and "먼저" in toast_txt, (st["screen"], toast_txt))
            pg.click("#btnSelBack"); pg.wait_for_timeout(250)

            # ── 3) 시작 → 스테이지1 / 오조작 · 힌트 · 일시정지 · 소리 · 시간초과 ──
            pg.click("#btnStart"); pg.wait_for_timeout(500)
            st = state(pg)
            qa.check("start → stage 1 play", st["screen"] == "play" and st["stageIdx"] == 0 and st["total"] == 4, st)
            lc = layout_check(pg)
            qa.check("stage1 layout fits 390x844", lc["fits"], lc)
            r0 = rects(pg, "pen", "pen")
            qa.check("slot aspect compact (not stretched)", r0["sh"] <= r0["sw"] * 1.45, r0)

            # 잘못 놓기: pen → pencil 슬롯
            drag(pg, "pen", "pencil")
            st = state(pg)
            done_pencil = pg.evaluate("() => document.querySelector('.slot[data-slot=\"pencil\"]').classList.contains('done')")
            qa.check("wrong drop → mistake 1, combo 0, not placed", st["mistakes"] == 1 and st["combo"] == 0 and st["placed"] == 0 and not done_pencil, st)
            # 빈 곳 드롭: 실수 증가 없음
            drag_blank(pg, "pen")
            st = state(pg)
            qa.check("drop on empty → no penalty", st["mistakes"] == 1 and st["placed"] == 0, st)

            # 힌트
            pg.click("#btnHint"); pg.wait_for_timeout(300)
            st = state(pg)
            hint_on = pg.evaluate("() => ({src: document.querySelectorAll('.tcard.hint-src').length, dst: document.querySelectorAll('.slot.hint-dst').length})")
            qa.check("hint: 3→2 and highlight both ends", st["hintsLeft"] == 2 and hint_on["src"] == 1 and hint_on["dst"] == 1, (st["hintsLeft"], hint_on))

            # 일시정지: 타이머 정지
            pg.click("#btnPause"); pg.wait_for_timeout(250)
            t1 = state(pg)["timeLeft"]; pg.wait_for_timeout(700); t2 = state(pg)["timeLeft"]
            pause_open = pg.evaluate("() => !document.getElementById('mdPause').classList.contains('hidden')")
            qa.shot("08-pause.png")
            qa.check("pause opens and freezes timer", pause_open and abs(t1 - t2) < 0.08, (t1, t2))
            pg.click("#btnRestart"); pg.wait_for_timeout(450)
            st = state(pg)
            qa.check("restart resets stage", st["modal"] is None and st["mistakes"] == 0 and st["placed"] == 0 and st["timeLeft"] > 43, st)

            # 소리 토글 저장
            pg.click("#btnPlaySound"); pg.wait_for_timeout(120)
            snd1 = pg.evaluate("() => ({p: window.__T.progress.sound, ls: JSON.parse(localStorage.getItem('tidy_progress_v1')).sound})")
            pg.click("#btnPlaySound"); pg.wait_for_timeout(120)
            snd2 = pg.evaluate("() => window.__T.progress.sound")
            qa.check("sound toggle persists", snd1["p"] is False and snd1["ls"] is False and snd2 is True, (snd1, snd2))

            # 시간 초과 → 재도전
            pg.evaluate("() => { window.__T.state.timeLeft = 0.25; }")
            pg.wait_for_timeout(550)
            st = state(pg)
            fail_open = pg.evaluate("() => !document.getElementById('mdFail').classList.contains('hidden')")
            fail_txt = pg.evaluate("() => document.getElementById('failSub').textContent")
            qa.shot("09-fail.png")
            qa.check("timeout → fail modal + remaining count", fail_open and st["modal"] == "fail" and "4개" in fail_txt, (st["modal"], fail_txt))
            pg.click("#btnFailRetry"); pg.wait_for_timeout(450)
            st = state(pg)
            qa.check("fail retry restarts", st["modal"] is None and st["screen"] == "play" and st["placed"] == 0, st)

            # ── 4) 초기화 후 실제 드래그로 스테이지1 클리어 ──
            pg.evaluate("() => localStorage.clear()")
            pg.reload(wait_until="load"); pg.wait_for_timeout(600)
            pg.click("#btnStart"); pg.wait_for_timeout(500)
            qa.shot("02-stage1.png")
            order = ["pen", "pencil", "notebook", "tape"]
            combo_log = []
            for it in order:
                drag(pg, it, it)
                st = state(pg)
                combo_log.append((it, st["placed"], st["combo"], st["score"], st["mistakes"]))
            qa.check("4 drag-placements succeeded (combo 1→4, mistakes 0)",
                     [c[1] for c in combo_log] == [1, 2, 3, 4] and combo_log[-1][2] == 4 and combo_log[-1][4] == 0, combo_log)
            pg.wait_for_timeout(650)
            clr = pg.evaluate("""() => ({open: !document.getElementById('mdClear').classList.contains('hidden'),
              title: document.getElementById('clearTitle').textContent, sub: document.getElementById('clearSub').textContent,
              time: document.getElementById('cTime').textContent, combo: document.getElementById('cCombo').textContent,
              score: document.getElementById('cScore').textContent, miss: document.getElementById('cMiss').textContent,
              stars: document.querySelectorAll('#cStars svg.on').length,
              next: document.getElementById('btnNext').textContent, confetti: document.querySelectorAll('#confetti .conf').length})""")
            pg.wait_for_timeout(1000)
            clr["stars"] = pg.evaluate("() => document.querySelectorAll('#cStars svg.on').length")
            qa.shot("03-clear.png")
            qa.check("clear modal + 3 stars + stats", clr["open"] and clr["title"] == "정리 완료!" and clr["stars"] == 3 and clr["miss"] == "0" and clr["combo"] == "×4" and clr["next"] == "다음 스테이지", clr)
            saved = pg.evaluate("() => JSON.parse(localStorage.getItem('tidy_progress_v1'))")
            qa.check("progress saved (stars 0:3, unlocked 2)", str(saved.get("stars", {}).get("0")) == "3" and saved.get("unlocked") == 2, saved)

            # 다음 스테이지
            pg.click("#btnNext"); pg.wait_for_timeout(500)
            st = state(pg)
            qa.check("next stage → stage 2", st["screen"] == "play" and st["stageIdx"] == 1 and st["total"] == 5, st)
            pg.screenshot(path=os.path.join(OUT, "13-stage2.png"))

            # 스테이지 선택(진행 후)
            pg.click("#btnPause"); pg.wait_for_timeout(200)
            pg.click("#btnPauseSelect"); pg.wait_for_timeout(350)
            sel = pg.evaluate("""() => ({stars: document.getElementById('selStars').textContent,
              cleared: document.querySelectorAll('.scard.cleared').length, locked: document.querySelectorAll('.scard.locked').length,
              card1stars: document.querySelector('.scard[data-stage="0"] .sstars').textContent,
              gridBottom: Math.round(document.getElementById('selGrid').getBoundingClientRect().bottom), ih: innerHeight})""")
            qa.shot("04-stage-select.png")
            qa.check("select after clear: 1 cleared, 8 locked, ★3", sel["cleared"] == 1 and sel["locked"] == 8 and sel["card1stars"].count("★") == 3 and "★ 3 / 30" in sel["stars"], sel)

            # ── 5) 진행도 주입 → 스테이지 3·5·8·10 ──
            pg.evaluate("""() => { localStorage.setItem('tidy_progress_v1', JSON.stringify({stars:{0:3,1:2,2:1,3:2,4:1,5:2,6:1,7:1,8:1}, best:{}, unlocked:10, sound:true})); }""")
            pg.reload(wait_until="load"); pg.wait_for_timeout(600)
            pg.click("#btnSelect"); pg.wait_for_timeout(350)
            pg.screenshot(path=os.path.join(OUT, "14-select-all.png"))

            # stage 3 (냉장고): 2개 배치 후 촬영
            pg.click('.scard[data-stage="2"]'); pg.wait_for_timeout(500)
            drag(pg, "milk", "milk"); drag(pg, "egg", "egg")
            st = state(pg)
            qa.shot("05-stage3.png")
            lc3 = layout_check(pg)
            qa.check("stage 3 placed 2, combo 2, fits", st["placed"] == 2 and st["combo"] == 2 and lc3["fits"], (st, lc3))
            pg.click("#btnQuit"); pg.wait_for_timeout(200); pg.click("#btnPauseSelect"); pg.wait_for_timeout(300)

            # stage 5 (도시락) + 힌트 하이라이트
            pg.click('.scard[data-stage="4"]'); pg.wait_for_timeout(500)
            drag(pg, "rice", "rice")
            pg.click("#btnHint"); pg.wait_for_timeout(350)
            qa.shot("06-stage5.png")
            hs = pg.evaluate("() => ({src: document.querySelectorAll('.tcard.hint-src').length, dst: document.querySelectorAll('.slot.hint-dst').length})")
            qa.shot("11-hint.png")
            lc5 = layout_check(pg)
            qa.check("stage 5 hint highlight + fits", hs["src"] == 1 and hs["dst"] == 1 and lc5["fits"], (hs, lc5))
            pg.click("#btnPause"); pg.wait_for_timeout(200); pg.click("#btnPauseSelect"); pg.wait_for_timeout(300)

            # stage 8 (욕실): 3개 배치
            pg.click('.scard[data-stage="7"]'); pg.wait_for_timeout(500)
            for it in ("shampoo", "lotion", "towel"):
                drag(pg, it, it)
            st = state(pg)
            qa.shot("07-stage8.png")
            qa.check("stage 8 placed 3, combo 3, fits", st["placed"] == 3 and st["combo"] == 3 and layout_check(pg)["fits"], st)
            pg.click("#btnQuit"); pg.wait_for_timeout(200); pg.click("#btnPauseSelect"); pg.wait_for_timeout(300)

            # stage 10 (원룸 대정리): 8개 · 2줄 트레이
            pg.click('.scard[data-stage="9"]'); pg.wait_for_timeout(500)
            drag(pg, "book", "book"); drag(pg, "plant", "plant")
            pg.screenshot(path=os.path.join(OUT, "10-stage10.png"))
            lc10 = layout_check(pg)
            rows = pg.evaluate("""() => { const cs=[...document.querySelectorAll('.tcard')].map(e=>Math.round(e.getBoundingClientRect().top/24)); return [...new Set(cs)].length; }""")
            qa.check("stage 10 (8 items, 2 tray rows) fits", lc10["fits"] and rows == 2, (lc10, rows))

            # 힌트 소진 후 보상형 자리(광고 없음) 확인
            pg.click("#btnHint"); pg.wait_for_timeout(150); pg.click("#btnHint"); pg.wait_for_timeout(150); pg.click("#btnHint"); pg.wait_for_timeout(250)
            st0 = state(pg)
            hint_label = pg.evaluate("() => document.getElementById('btnHint').innerText.replace(/\\s+/g,' ').trim()")
            pg.click("#btnHint"); pg.wait_for_timeout(350)
            st1 = state(pg)
            qa.check("hint exhausted → rewarded placeholder grants +1",
                     st0["hintsLeft"] == 0 and "광고" in hint_label and st1["hintsLeft"] == 1 and pg.evaluate("() => document.querySelectorAll('.slot.hint-dst').length") == 1,
                     (st0["hintsLeft"], hint_label, st1["hintsLeft"]))

            # 전부 클리어 상태 홈 문구
            pg.evaluate("""() => { const p = JSON.parse(localStorage.getItem('tidy_progress_v1')); p.stars = {0:3,1:3,2:3,3:3,4:3,5:3,6:3,7:3,8:3,9:3}; p.unlocked = 10; localStorage.setItem('tidy_progress_v1', JSON.stringify(p)); }""")
            pg.reload(wait_until="load"); pg.wait_for_timeout(600)
            sub = pg.evaluate("() => document.getElementById('startSub').textContent")
            qa.check("all cleared → home sub label", "모든 스테이지" in sub, sub)

            qa.check("console errors 0", len(errors) == 0, errors)
            qa.check("external requests 0", len(ext_reqs) == 0, ext_reqs[:5])
            qa.shot("15-home-allclear.png")
            ctx.close()
            b.close()
    finally:
        srv.shutdown()

    summary = {"ok": len(qa.fails) == 0, "fails": qa.fails, "checks": len(qa.notes), "errors": errors, "external": ext_reqs[:5]}
    print(json.dumps(summary, ensure_ascii=False))
    sys.exit(0 if summary["ok"] else 1)


if __name__ == "__main__":
    main()
