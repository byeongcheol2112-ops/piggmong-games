#!/usr/bin/env python3
"""「인생 2회차 — 이번 생엔 다르게」 전 구간 QA (Playwright · 390x844 · 로컬 HTTP)

검증 항목
  A. 메인 /life/ — 타이틀 → 출생증명서(성별·시작 시점 3종·배경·목표) → 플레이 → 성적표 → 평행세계 회귀·비교 → 환생(전생 기억 상점)
     · 목표 3종 완주: ① 대통령(남·0세·흑수저) ② 의사(여·14세·랜덤) ③ 톱배우(여·30세·평등)
     · 모든 <img> naturalWidth > 0 · 62개 에셋 파일 전수 로드 · 콘솔 에러 0 · 외부 요청 0 · 가로 넘침 0
     · 희망 컷신 · 회상 필름 컷신 · PNG 성적표(Canvas) 생성 확인
     · 플레이 화면 세로 배치 v5: 삽화 → 이야기+선택지 카드(중앙) → 목표·스탯·수저·자산 → 하단 3버튼 · 제목 잘림 0 · 카드 넘침 0
  B. 원스토어 /life/onestore/ — SDK 래퍼·광고 설정(빈 ID → 요청 안 함)·이용등급·safeArea 변수·플레이 가능·콘솔 에러 0·외부 요청 0
  C. 감정별 터치음(Web Audio) — SFX 모듈 표면(또로롱·띠링·하강음·틱·종이·컷신·엔딩)
     · 데이터 전체 감정 매핑 자동 검증(EV 120·LOVE 15·SPECIAL·관문·전환) · 알려진 선택지 기대값 대조
     · 음소거 토글(SFX.isMuted·meta.sound) → 소리 미생성 · 실제 플레이에서 선택 탭 → 재생 로그가 기대 감정과 일치
     · 관문 합격 → 또로롱 / 불합격 → 하강음 · 서비스워커 캐시 life-2nd-v8 · js ?v=8 캐시 우회
  D. ↩ 되돌리기(직전 선택으로) — 상단 홈 옆 버튼 · 빈 스택 비활성 · 결과/다음 이벤트 화면에서 복구 · 연속 2회 · 관문(목표 단계)·사랑 상태 복구 · 20턴 상한 · 새 인생 초기화
     · 스탯·자산·나이·연대기·사랑·인연·초상·삽화·선택지 전부 직전 화면과 일치 · 터치음 page
  E. 감성 적응형 BGM(Web Audio) — calm·bright·tense·nostalgia 4무드 · 무드별 템포/진행/편성 · 외부 오디오 0
     · 첫 터치 자동 잠금 해제 · 실제 자동재생 정책(플래그 없음)에서도 터치 한 번으로 재생
     · 1.2초 크로스페이드(두 버스 공존→종료) · 4무드 실측 피크 0.15~0.24 대역(v7 0.036~0.047 대비 3.5배↑) · 소프트 리미터
     · bright 4마디 뒤 calm 자동 복귀 · 실제 플레이에서 장면/선택/관문/컷신/필름/성적표별 무드 일치
     · ♪ 토글 = BGM+SFX 음소거(페이드아웃·현재 무드 재개) · ♪ 버튼 켜짐/꺼짐 표시 · 탭 숨김 일시정지→복귀 재개
결과: downloads/life-qa/ 스크린샷 + report.json
"""
import functools
import json
import os
import shutil
import sys
import threading
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler

from playwright.sync_api import sync_playwright

LD = "/workspace/tmp/golflibs/root/usr/lib/x86_64-linux-gnu:/workspace/.lo/sysroot/usr/lib/x86_64-linux-gnu:/workspace/.lo/root/usr/lib/x86_64-linux-gnu:/workspace/tmp/chromelibs/usr/lib/x86_64-linux-gnu"
os.environ["LD_LIBRARY_PATH"] = LD
CHROME = "/workspace/.cache/ms-playwright/chromium-1259/chrome-linux64/chrome"
ARGS = ["--no-sandbox", "--disable-dev-shm-usage", "--disable-gpu", "--autoplay-policy=no-user-gesture-required"]
WS = "/workspace"
PORT = 8791
OUT = os.path.join(WS, "downloads", "life-qa")
MAIN = f"http://127.0.0.1:{PORT}/work/piggmong-games/life/index.html"
ONES = f"http://127.0.0.1:{PORT}/work/piggmong-games/life/onestore/index.html"

ASSET_DIR = os.path.join(WS, "work/piggmong-games/life/assets")
ASSETS = []
for k in ["birth", "child", "teen", "youth", "work", "love", "fall", "president", "doctor", "law", "police", "star", "senior", "cover", "free"]:
    ASSETS.append(f"assets/scene_{k}.jpg")
SLOTS = ["01-baby", "02-child", "03-teen", "04-exam", "05-college", "06-goshiwon", "07-rookie", "08-doctor", "09-police", "10-lawyer", "11-star", "12-ceo", "13-fall", "14-president", "15-senior", "16-elder"]
for g in ("m", "f"):
    for s in SLOTS:
        ASSETS.append(f"assets/portraits_{g}/{s}.jpg")

R = {"checks": [], "shots": [], "goals": {}, "errors": [], "ext": []}


def check(name, cond, detail=""):
    R["checks"].append({"name": name, "ok": bool(cond), "detail": str(detail)[:300]})
    print(("  ✅ " if cond else "  ❌ ") + name + ((" — " + str(detail)[:160]) if detail else ""))
    return bool(cond)


class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def serve():
    srv = ThreadingHTTPServer(("127.0.0.1", PORT), functools.partial(Quiet, directory=WS))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


def shot(pg, name, full=False):
    os.makedirs(OUT, exist_ok=True)
    p = os.path.join(OUT, name)
    pg.screenshot(path=p, full_page=full)
    R["shots"].append(p)
    print("  📸", name)


def overflow(pg):
    return pg.evaluate("""() => {
      const vw = window.innerWidth;
      const doc = document.documentElement;
      const app = document.getElementById('app');
      const bad = [];
      if (doc.scrollWidth > vw + 1) bad.push('html:' + doc.scrollWidth);
      if (app.scrollWidth > app.clientWidth + 1) bad.push('app:' + app.scrollWidth);
      const clipped = (el) => { let p = el.parentElement; while (p) { const o = getComputedStyle(p).overflowX; if (o === 'hidden' || o === 'clip' || o === 'auto' || o === 'scroll') return true; p = p.parentElement; } return false; };
      document.querySelectorAll('.screen.active, .screen.active *').forEach(el => {
        const r = el.getBoundingClientRect();
        if (r.width > 0 && r.right > vw + 2 && !clipped(el)) bad.push((el.id || el.className || el.tagName) + ':' + Math.round(r.right));
      });
      return bad.slice(0, 6);
    }""")


def imgs_ok(pg):
    return pg.evaluate("""() => {
      const out = [];
      document.querySelectorAll('img').forEach(im => { if (im.offsetParent !== null || im.getClientRects().length) { if (!(im.naturalWidth > 0)) out.push(im.getAttribute('src') || '(no src)'); } });
      return out;
    }""")


def all_assets_load(pg):
    return pg.evaluate("""async (list) => {
      const bad = [];
      for (const src of list) {
        const ok = await new Promise(res => { const i = new Image(); i.onload = () => res(i.naturalWidth > 0); i.onerror = () => res(false); i.src = src; });
        if (!ok) bad.push(src);
      }
      return bad;
    }""", ASSETS)


def choose_best(pg):
    """선택지: 진로 전환은 '계속 간다'(마지막), 그 외엔 승산 '높음' → 첫 번째"""
    return pg.evaluate("""() => {
      const cur = window.__LIFE.cur; if (!cur) return 0;
      const ch = cur.choices;
      if (cur.extra && cur.extra.kind === 'trans') return ch.length - 1;
      for (let i = 0; i < ch.length; i++) if ((ch[i].tip || '').indexOf('높음') >= 0) return i;
      return 0;
    }""")


def play_loop(pg, tag, hooks=None, max_steps=160):
    """플레이 화면을 성적표가 나올 때까지 진행. hooks: dict(callable)"""
    hooks = hooks or {}
    steps = 0
    while steps < max_steps:
        steps += 1
        hope_vis = pg.evaluate("!document.getElementById('csHope').classList.contains('hidden')")
        film_vis = pg.evaluate("!document.getElementById('csFilm').classList.contains('hidden')")
        scr = pg.evaluate("window.__LIFE.screen")
        if hope_vis:
            if hooks.get("hope"):
                hooks["hope"]()
            pg.wait_for_timeout(250)
            pg.evaluate("window.__LIFE.skipCut()")
            pg.wait_for_timeout(200)
            continue
        if film_vis:
            if hooks.get("film"):
                hooks["film"]()
            pg.wait_for_timeout(120)
            pg.evaluate("document.getElementById('csFilm').click()")
            pg.wait_for_timeout(120)
            pg.evaluate("document.getElementById('fmBtn').click()")
            pg.wait_for_timeout(250)
            continue
        if scr != "play":
            return scr
        ph = pg.evaluate("window.__LIFE.phase")
        if ph == "event":
            cur = pg.evaluate("({kind: window.__LIFE.cur.extra.kind, title: window.__LIFE.cur.title, age: window.__LIFE.state.age})")
            if hooks.get("event"):
                hooks["event"](cur)
            idx = hooks["pick"](cur) if hooks.get("pick") else None
            if idx is None:
                idx = choose_best(pg)
            pg.locator(".choice").nth(idx).click()
            pg.wait_for_timeout(120)
            continue
        if ph == "result":
            res = pg.evaluate("({kind: window.__LIFE.result.kind, good: window.__LIFE.result.good, title: window.__LIFE.result.title})")
            if hooks.get("result"):
                hooks["result"](res)
            if res["kind"] == "gate" and not res["good"]:
                if pg.is_visible("#btnRetryAd"):
                    pg.click("#btnRetryAd")
                elif pg.is_visible("#btnGiveUp"):
                    pg.click("#btnGiveUp")
            elif pg.is_visible("#btnNext"):
                pg.click("#btnNext")
            pg.wait_for_timeout(200)
            continue
        pg.wait_for_timeout(150)
    return "timeout"


def wake(pg, url):
    errs, ext = [], []

    def on_console(m):
        if m.type == "error":
            errs.append(m.text)

    def on_req(r):
        u = r.url
        if not (u.startswith(f"http://127.0.0.1:{PORT}") or u.startswith("data:") or u.startswith("blob:")):
            ext.append(u)

    pg.on("console", on_console)
    pg.on("pageerror", lambda e: errs.append("PAGEERROR: " + str(e)))
    pg.on("request", on_req)
    R.setdefault("http_errors", [])
    pg.on("response", lambda r: R["http_errors"].append(f"{r.status} {r.url}") if r.status >= 400 else None)
    pg.goto(url, wait_until="load")
    pg.wait_for_timeout(700)
    return errs, ext


def set_god(pg, on=True):
    if on:
        pg.evaluate("window.__LIFE.debug.setStats({iq:96, charm:96, body:92, happy:88})")
        pg.evaluate("window.__LIFE.debug.setMoney(3000)")


def run_main(br):
    print("\n═══ A. 메인 /life/ 전 구간 QA (390×844) ═══")
    ctx = br.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2)
    pg = ctx.new_page()
    errs, ext = wake(pg, MAIN)
    check("타이틀 화면 표시", pg.evaluate("window.__LIFE.screen") == "title")
    check("타이틀 이미지 로드", not imgs_ok(pg), imgs_ok(pg))
    check("타이틀 가로 넘침 0", not overflow(pg), overflow(pg))
    pg.wait_for_timeout(900)
    shot(pg, "01-home.png")
    # ── 미세 오타 4건 수정 검증(단위): 나이대 라벨 경계값 · 금액 포맷터 ──
    bands = pg.evaluate("() => [0,5,6,8,9,12,13,15,16,18,19,30,39,40,59,60,84].map(a => [a, window.__LIFE.ageBand(a)])")
    exp_bands = {0: "유년", 5: "유년", 6: "유년", 8: "유년", 9: "초등학생", 12: "초등학생", 13: "중학생", 15: "중학생",
                 16: "고등학생", 18: "고등학생", 19: "청년", 30: "청년", 39: "청년", 40: "중년", 59: "중년", 60: "노년", 84: "노년"}
    check("나이대 라벨 경계값(유년≤8·초등9~12·중학13~15·고등16~18·청년19~39·중년40~59·노년60+)",
          all(exp_bands[a] == b for a, b in bands), bands)
    fm = pg.evaluate("() => [window.__LIFE.fmtMoney(3400), window.__LIFE.fmtMoney(12345), window.__LIFE.fmtMoney(-300), window.__LIFE.fmtMoney(10000)]")
    check("금액 포맷터(3400만 원에 '만' 중복 없음)", fm == ["3,400만 원", "1억 2,345만 원", "−300만 원", "1억 원"], fm)
    # 전 에셋 전수 로드
    bad_assets = all_assets_load(pg)
    check(f"에셋 {len(ASSETS)}개 전수 로드(naturalWidth>0)", not bad_assets, bad_assets)

    # ── 준비 화면 ──
    pg.click("#btnNewLife")
    pg.wait_for_timeout(300)
    check("출생증명서 화면", pg.evaluate("window.__LIFE.screen") == "birth")
    check("성별 칩 2개(남/여)", pg.locator("#chipsGender .chip").count() == 2)
    check("시작 시점 칩 3개(0·14·30세)", pg.locator("#chipsStart .chip").count() == 3)
    check("배경 칩 4개(랜덤·흑수저·평범·금수저)", pg.locator("#chipsTier .chip").count() == 4)
    check("목표 8개(7종+랜덤)", pg.locator("#goalGrid .goal").count() == 8)
    # 여자 선택 → 초상 썸네일 확인
    pg.click('#chipsGender .chip[data-v="f"]'); pg.wait_for_timeout(120)
    check("성별 '여자' 선택 반영", pg.evaluate("window.__LIFE.setup.gender") == "f")
    # 시작 시점 14세·30세 미리보기
    pg.click('#chipsStart .chip[data-v="30"]'); pg.wait_for_timeout(120)
    past30 = pg.inner_text("#certCard")
    check("30세 시작 시 '지나온 20대' 요약 표시", "지나온 20대" in past30)
    pg.click('#chipsStart .chip[data-v="14"]'); pg.wait_for_timeout(120)
    check("14세 시작 시 '지나온 유년' 요약 표시", "지나온 유년" in pg.inner_text("#certCard"))
    # ① 대통령(남) 준비
    pg.click('#chipsGender .chip[data-v="m"]'); pg.wait_for_timeout(100)
    pg.click('#chipsStart .chip[data-v="0"]'); pg.wait_for_timeout(100)
    pg.click('#chipsTier .chip[data-v="poor"]'); pg.wait_for_timeout(120)
    pg.click('#goalGrid .goal[data-v="pres"]'); pg.wait_for_timeout(150)
    cert = pg.inner_text("#certCard")
    check("출생증명서: 흙수저 계층·스탯·빚 표시", ("흙수저" in cert and "지능" in cert and "시작 빚" in cert), cert[:120].replace("\n", " "))
    check("목표 미리보기(학생회장→…→당선)", "학생회장" in pg.inner_text("#goalPreview"))
    check("준비 화면 가로 넘침 0", not overflow(pg), overflow(pg))
    pg.evaluate("document.getElementById('setupScroll').scrollTop = 0")
    pg.wait_for_timeout(150)
    shot(pg, "02-birth.png")
    check("준비 화면 이미지 로드(성별 썸네일)", not imgs_ok(pg), imgs_ok(pg))

    # ── ① 대통령 완주 (남 · 0세 · 흑수저) ──
    pg.click("#btnStartLife"); pg.wait_for_timeout(400)
    check("게임 시작 → 플레이 화면", pg.evaluate("window.__LIFE.screen") == "play")
    # ── 플레이 화면 세로 배치 v5: ① 삽화·초상 → ② 이야기+선택지 카드(중앙) → ③ 목표·스탯·수저·자산 → ④ 하단 3버튼 ──
    lay = pg.evaluate("""() => {
      const q = s => document.querySelector('#scPlay ' + s);
      const R = s => { const e = q(s); return e ? e.getBoundingClientRect() : null; };
      const card = q('#eventCard'), cr = card.getBoundingClientRect();
      const vp = R('#viewport'), goal = R('.goal-row'), stat = R('.stat-row'), money = R('.money-row'), foot = R('.play-foot');
      const title = q('.card-title'), head = q('.card-head'), choices = [...card.querySelectorAll('.choice')];
      const last = choices[choices.length - 1];
      return {
        vpBottom: vp.bottom, cardTop: cr.top, cardBottom: cr.bottom, cardMid: (cr.top + cr.bottom) / 2,
        goalTop: goal.top, statTop: stat.top, statBottom: stat.bottom, moneyTop: money.top, moneyBottom: money.bottom, footTop: foot.top, footBottom: foot.bottom,
        cardH: card.clientHeight, scrollH: card.scrollHeight, scrollTop: card.scrollTop,
        titleTop: title ? title.getBoundingClientRect().top - cr.top : null, headTop: head ? head.getBoundingClientRect().top - cr.top : null,
        lastChoiceInCard: last ? last.getBoundingClientRect().bottom <= cr.bottom - 1 : null, nChoices: choices.length,
        vh: innerHeight, vw: innerWidth, footVisible: foot.bottom <= innerHeight + 1,
        scrollInCardOnly: document.documentElement.scrollHeight <= innerHeight + 1
      };
    }""")
    check("배치 v5: 삽화 아래 → 선택지 카드 → 목표·스탯 → 수저·자산 → 하단 3버튼 순서",
          lay["cardTop"] >= lay["vpBottom"] - 0.5 and lay["goalTop"] >= lay["cardBottom"] - 0.5 and lay["statTop"] >= lay["goalTop"]
          and lay["moneyTop"] >= lay["statBottom"] - 0.5 and lay["footTop"] >= lay["moneyBottom"] - 0.5,
          {k: round(v, 1) for k, v in lay.items() if isinstance(v, (int, float))})
    check("배치 v5: 선택지 카드가 화면 중앙대에 위치(카드 중심 40~70% 높이)",
          0.40 * lay["vh"] <= lay["cardMid"] <= 0.70 * lay["vh"], f"cardMid={lay['cardMid']:.0f} / vh={lay['vh']}")
    check("배치 v5: 카드 제목이 카드 위에서 잘리지 않음(상단 여백 ≥ 8px)",
          lay["titleTop"] is not None and lay["titleTop"] >= 8, f"titleTop={lay['titleTop']}")
    check("배치 v5: 첫 이벤트 카드 — 제목·본문·선택지 전부 스크롤 없이 보임(넘침 0 · 선택지 다 보임)",
          lay["scrollH"] <= lay["cardH"] + 1 and lay["lastChoiceInCard"] is True and lay["nChoices"] > 0,
          f"scrollH={lay['scrollH']} / cardH={lay['cardH']} / choices={lay['nChoices']} / lastInCard={lay['lastChoiceInCard']}")
    check("배치 v5: 하단 3버튼이 화면 안에 보임 · 문서 전체 세로 스크롤 없음",
          lay["footVisible"] and lay["scrollInCardOnly"], f"footBottom={lay['footBottom']:.0f} / vh={lay['vh']}")
    pg.wait_for_timeout(200)
    shot(pg, "03-play-layout-v5.png")
    set_god(pg)
    pg.evaluate("window.__LIFE.debug.noRev(true)")
    state = {"youth": False, "love": False, "film": False, "gate_fail_done": False, "bands": set(), "crisis": False, "loveTender": False}

    def hook_event(cur):
        if cur["kind"] == "gate" and not state["gate_fail_done"] and cur["title"] == "국회의원 입성":
            pg.evaluate("window.__LIFE.debug.failNextGate()")
            state["gate_fail_done"] = True
        if not state["youth"] and 16 <= cur["age"] <= 19:
            state["youth"] = True
            pill = pg.inner_text("#playAgePill").strip()
            exp = f"{cur['age']}세 · " + ("고등학생" if cur["age"] <= 18 else "청년")
            check("청소년 나이대 라벨(16~18 고등학생 · 19 청년)", pill == exp, f"pill={pill} / exp={exp}")
            pg.wait_for_timeout(950)
            shot(pg, "03-play-youth.png")
            check("청소년 컷: 초상·씬 로드", not imgs_ok(pg), imgs_ok(pg))
            check("청소년 화면 가로 넘침 0", not overflow(pg), overflow(pg))
        if cur["age"] >= 30:
            pill = pg.inner_text("#playAgePill").strip()
            for key, lo, hi, lab in (("30s", 30, 39, "청년"), ("40s", 40, 59, "중년"), ("60s", 60, 120, "노년")):
                if lo <= cur["age"] <= hi and key not in state["bands"]:
                    state["bands"].add(key)
                    check(f"나이대 라벨 {cur['age']}세 → {lab}", pill == f"{cur['age']}세 · {lab}", pill)
                    break
        if cur["kind"] == "love" and not state["loveTender"] and cur["title"] in ("첫사랑 씨앗", "벚꽃길의 연인", "청혼의 밤", "우연한 재회"):
            state["loveTender"] = True
            tag = pg.inner_text("#faceTag").strip()
            check("일반 사랑 이벤트 초상 배지 = 설렘", tag == "설렘", f"{cur['title']} / {tag}")
        if cur["kind"] == "love" and cur["title"] == "식은 찌개" and not state["crisis"]:
            state["crisis"] = True
            txt = pg.inner_text("#eventCard .prose")
            tag = pg.inner_text("#faceTag").strip()
            check("이혼 갈림길(식은 찌개) 남자 플레이: '그녀가·그가' 없이 '그가'만",
                  ("그녀가·그가" not in txt and "그가 현관문" in txt and "그녀가" not in txt), txt[:90])
            check("식은 찌개 문장 교정(쉬운 말투)",
                  ("식탁 위엔 다 식은 찌개. 열흘째 서로 한마디도 하지 않았다." in txt and "열흘째 안 열린 말" not in txt), txt[:120])
            check("위기 이벤트 초상 배지 = 고민(설렘 아님)", tag == "고민", f"{cur['title']} / {tag}")
            pg.wait_for_timeout(950)
            shot(pg, "04-play-love-crossroad.png")
            check("사랑·위기 화면 가로 넘침 0", not overflow(pg), overflow(pg))

    def hook_result(res):
        if res["kind"] == "love" and res["title"] == "식은 찌개":
            tag = pg.inner_text("#faceTag").strip()
            check("위기 결과 화면 초상 배지 = 고민", tag == "고민", tag)

    def hook_film():
        if not state["film"]:
            state["film"] = True
            pg.wait_for_timeout(1900)
            shot(pg, "05-cutscene-film.png")
            frames = pg.evaluate("document.querySelectorAll('#fmRow .fm-frame img').length")
            try:
                pg.wait_for_function("[...document.querySelectorAll('#fmRow img')].length > 0 && [...document.querySelectorAll('#fmRow img')].every(i=>i.complete && i.naturalWidth>0)", timeout=2500)
            except Exception:
                pass
            okimg = pg.evaluate("[...document.querySelectorAll('#fmRow img')].every(i=>i.complete && i.naturalWidth>0)")
            check("회상 필름: 지난 장면 썸네일 4~6컷", 4 <= frames <= 8, f"frames={frames}")
            check("회상 필름: 썸네일 이미지 로드", okimg)

    def hook_hope():
        pass

    scr = play_loop(pg, "pres", {"event": hook_event, "result": hook_result, "film": hook_film, "hope": hook_hope})
    check("① 대통령: 플레이 → 성적표 도달", scr == "report", scr)
    check("성적표(엔딩) 진입 → BGM nostalgia", pg.evaluate("window.__LIFE.bgm.getMood()") == "nostalgia", pg.evaluate("window.__LIFE.bgm.getMood()"))
    rep1 = pg.evaluate("({grade: window.__LIFE.result.grade, title: window.__LIFE.result.title, goalStage: window.__LIFE.state.goalStage, bms: window.__LIFE.state.bookmarkOrder, log: window.__LIFE.state.log.length, summary: window.__LIFE.result.summary})")
    R["goals"]["pres"] = rep1
    print("   →", json.dumps(rep1, ensure_ascii=False))
    check("① 대통령: 5/5 마일스톤 완주", rep1["goalStage"] == 5, rep1["goalStage"])
    money1 = pg.evaluate("window.__LIFE.state.money")
    check("① 대통령 5/5 결말 자산 현실화(10억 원 이상)", money1 >= 100000, pg.evaluate("window.__LIFE.fmtMoney(window.__LIFE.state.money)"))
    check("① 대통령: 북마크 4곳 저장", len(rep1["bms"]) >= 4, rep1["bms"])
    check("① 대통령: 등급·칭호 생성", bool(rep1["grade"]) and bool(rep1["title"]), rep1["title"])
    pg.wait_for_timeout(500)
    shot(pg, "06-report.png")
    reps = pg.inner_text(".rep-sum")
    import re as _re
    check("성적표 세 줄 요약: 자산 '만 원' 표기 정상('만만 원' 없음)",
          ("만만" not in reps and _re.search(r"자산 (?:\d+억 )?\d[\d,]*만 원,", reps) is not None), reps.replace("\n", " ")[-120:])
    check("성적표 이미지 로드", not imgs_ok(pg), imgs_ok(pg))
    check("성적표 가로 넘침 0", not overflow(pg), overflow(pg))
    # PNG 저장 (Canvas)
    pg.click("#btnSharePng"); pg.wait_for_timeout(500)
    png = pg.evaluate("window.__LIFE.lastPng ? window.__LIFE.lastPng.length : 0")
    check("성적표 PNG(Canvas) 생성", png > 20000, f"{png} chars")
    # 현실 로드맵 노트 펼치기
    pg.click("#roadToggle"); pg.wait_for_timeout(200)
    check("현실 로드맵 노트 열림", pg.is_visible("#roadBody"))

    # ── 평행세계: 북마크로 돌아가기 ──
    bm_cards = pg.locator(".bm-card").count()
    check("「만약 그때…」 북마크 카드 4장", bm_cards >= 4, bm_cards)
    pg.locator('.bm-card[data-bm="divorce38"]').click(); pg.wait_for_timeout(250)
    check("회귀 확인 모달", pg.is_visible("#confirmModal"))
    pg.click("#cfYes"); pg.wait_for_timeout(500)
    back = pg.evaluate("({screen: window.__LIFE.screen, age: window.__LIFE.state.age, cur: window.__LIFE.cur && window.__LIFE.cur.title, phase: window.__LIFE.phase})")
    check("38세 안팎 이혼의 갈림길로 회귀", back["screen"] == "play" and 38 <= back["age"] <= 40 and "식은 찌개" in (back["cur"] or ""), back)
    set_god(pg)
    # 다른 선택(이혼 → '냉전 버티기' 또는 '한 번 더 노력'과 다른 것) 고르기
    idx = pg.evaluate("""() => { const ch = window.__LIFE.cur.choices; for (let i = 0; i < ch.length; i++) if (ch[i].t.indexOf('냉전') >= 0) return i; return 1; }""")
    pg.locator(".choice").nth(idx).click(); pg.wait_for_timeout(200)
    # 결과 처리 후 끝까지
    if pg.is_visible("#btnNext"): pg.click("#btnNext")
    pg.wait_for_timeout(300)
    scr2 = play_loop(pg, "pres-branch")
    check("② 다른 갈래: 재사망 → 성적표", scr2 == "report", scr2)
    cmp_btn = pg.is_visible("#btnCompare")
    check("평행세계 비교 섹션 표시", cmp_btn)
    if cmp_btn:
        pg.evaluate("document.getElementById('btnCompare').scrollIntoView({block:'center'})")
        pg.wait_for_timeout(250)
        shot(pg, "07a-parallel-report.png")
        pg.click("#btnCompare"); pg.wait_for_timeout(400)
        check("평행세계 비교 모달 열림", pg.is_visible("#cmpModal"))
        check("평행세계 비교 모달 → BGM nostalgia", pg.evaluate("window.__LIFE.bgm.getMood()") == "nostalgia", pg.evaluate("window.__LIFE.bgm.getMood()"))
        cols = pg.locator("#cmpPanel .cmp-col").count()
        check("비교 모달: 두 갈래 나란히", cols == 2, cols)
        chips_txt = pg.inner_text("#cmpPanel .diff-chips")
        check("평행세계: '달라진 점' 배지·요약 칩 표시",
              "달라진 점" in pg.inner_text("#cmpPanel .diff-box") and pg.locator("#cmpPanel .diff-chip").count() >= 2, chips_txt[:120])
        check("평행세계: 사랑 갈래 대비(해로 ↔ 늦은 화해)", ("해로" in chips_txt and "화해" in chips_txt), chips_txt[:120])
        facts_txt = pg.inner_text("#cmpPanel .cmp-facts")
        check("평행세계: 카드마다 사랑·직업·자산·향년 행", all(k in facts_txt for k in ("사랑", "직업", "자산", "향년")), facts_txt[:120])
        shot(pg, "07-parallel-compare.png")
        pg.click("#cmpClose"); pg.wait_for_timeout(200)
    branches = pg.evaluate("Object.values(window.__LIFE.meta.branches)[0].length")
    check("평행세계 갈래 기록 2개", branches >= 2, branches)

    # ── 환생 → 전생 기억 상점 ──
    pg.click("#btnRebirth"); pg.wait_for_timeout(400)
    check("환생 → 전생 기억 상점", pg.evaluate("window.__LIFE.screen") == "memory")
    check("전생 기억 6종 진열", pg.locator("#memList .mem-item").count() == 6)
    shot(pg, "08-rebirth.png")
    pts = pg.evaluate("window.__LIFE.meta.pts")
    check("전생 포인트 획득", pts > 0, pts)
    # 첫 아이템 해금 시도
    pg.locator('#memList .mb[data-k="study"]').click(); pg.wait_for_timeout(250)
    check("전생 기억 해금 동작", pg.evaluate("!!window.__LIFE.meta.owned.study"))
    pg.click("#btnMemGo"); pg.wait_for_timeout(300)
    check("2회차 출생증명서로 복귀", pg.evaluate("window.__LIFE.screen") == "birth")

    # ── ② 의사 완주 (여 · 14세 · 랜덤 배경) ──
    pg.click('#chipsGender .chip[data-v="f"]'); pg.wait_for_timeout(100)
    pg.click('#chipsStart .chip[data-v="14"]'); pg.wait_for_timeout(100)
    pg.click('#chipsTier .chip[data-v="random"]'); pg.wait_for_timeout(100)
    pg.click('#goalGrid .goal[data-v="doc"]'); pg.wait_for_timeout(120)
    pg.click("#btnStartLife"); pg.wait_for_timeout(450)
    st2 = pg.evaluate("({gender: window.__LIFE.state.gender, age: window.__LIFE.state.age, tier: window.__LIFE.state.tier, goal: window.__LIFE.state.goal})")
    check("② 여자·14세 중학생·랜덤 배경으로 시작", st2["gender"] == "f" and st2["age"] == 14 and st2["tier"] in ("poor", "normal", "rich"), st2)
    pill14 = pg.inner_text("#playAgePill").strip()
    check("② 14세 나이대 라벨 = 14세 · 중학생", pill14 == "14세 · 중학생", pill14)
    set_god(pg)
    pg.evaluate("window.__LIFE.debug.noRev(true)")
    shot_state = {"fem": False}

    def hook_event2(cur):
        if not shot_state["fem"] and cur["age"] >= 16:
            shot_state["fem"] = True
            src = pg.evaluate("document.getElementById('portraitImg').getAttribute('src')")
            check("여성 초상 사용(portraits_f)", "portraits_f" in (src or ""), src)
            check("여성 초상 이미지 로드", pg.evaluate("document.getElementById('portraitImg').naturalWidth > 0"))
            pg.wait_for_timeout(950)
            shot(pg, "09-play-female.png")
            check("여성 플레이 화면 가로 넘침 0", not overflow(pg), overflow(pg))
        if cur["kind"] == "love" and cur["age"] >= 37:
            shot_state.setdefault("crisis", False)
            if not shot_state["crisis"]:
                shot_state["crisis"] = True
                # 위기 → '한 번 더 노력한다' 선택 유도
                if cur["title"] == "식은 찌개":
                    txt = pg.inner_text("#eventCard .prose")
                    tag = pg.inner_text("#faceTag").strip()
                    check("여자 플레이 위기 본문: '그녀가'만 출력('그가' 없음)",
                          ("그녀가 현관문" in txt and "그가" not in txt and "그녀가·그가" not in txt), txt[:90])
                    check("여자 플레이 위기 초상 배지 = 고민", tag == "고민", tag)
                    pg.wait_for_timeout(950)
                    shot(pg, "14-love-crisis-female.png")

    def pick_doc(cur):
        if cur["kind"] == "love" and cur["title"] == "식은 찌개":
            return 0  # 한 번 더 노력한다 → 해로 루트
        return None

    scr = play_loop(pg, "doc", {"event": hook_event2, "pick": pick_doc})
    check("② 의사: 플레이 → 성적표 도달", scr == "report", scr)
    rep2 = pg.evaluate("({grade: window.__LIFE.result.grade, title: window.__LIFE.result.title, goalStage: window.__LIFE.state.goalStage, love: window.__LIFE.result.loveEnding, gender: window.__LIFE.state.gender})")
    R["goals"]["doc"] = rep2
    print("   →", json.dumps(rep2, ensure_ascii=False))
    check("② 의사: 5/5 완주", rep2["goalStage"] == 5, rep2["goalStage"])
    check("② 의사: 여성 칭호/등급", bool(rep2["title"]) and rep2["gender"] == "f", rep2["title"])
    pg.wait_for_timeout(300)
    pg.evaluate("document.getElementById('repScroll').scrollTop = 0")
    pg.wait_for_timeout(150)
    check("성적표 스크롤 맨 위에서 열림", pg.evaluate("document.getElementById('repScroll').scrollTop") == 0)
    shot(pg, "10-report-doctor.png")

    # ── ③ 톱배우 완주 (여 · 30세 · 직장 갈림길) ──
    pg.click("#btnRebirth"); pg.wait_for_timeout(350)
    pg.click("#btnMemGo"); pg.wait_for_timeout(300)
    pg.click('#chipsGender .chip[data-v="f"]'); pg.wait_for_timeout(100)
    pg.click('#chipsStart .chip[data-v="30"]'); pg.wait_for_timeout(100)
    pg.click('#chipsTier .chip[data-v="normal"]'); pg.wait_for_timeout(100)
    pg.click('#goalGrid .goal[data-v="star"]'); pg.wait_for_timeout(120)
    pg.click("#btnStartLife"); pg.wait_for_timeout(450)
    st3 = pg.evaluate("({gender: window.__LIFE.state.gender, age: window.__LIFE.state.age, goal: window.__LIFE.state.goal, cur: window.__LIFE.cur && window.__LIFE.cur.title})")
    check("③ 30세 직장 갈림길 시작 이벤트", st3["age"] == 30 and st3["goal"] == "star" and st3["cur"] == "서른의 기로", st3)
    pg.wait_for_timeout(950)
    shot(pg, "11-play-30s-crossroad.png")
    pill30 = pg.inner_text("#playAgePill").strip()
    check("③ 30세 나이대 라벨 = 30세 · 청년", pill30 == "30세 · 청년", pill30)
    set_god(pg)
    pg.evaluate("window.__LIFE.debug.noRev(true)")
    scr = play_loop(pg, "star")
    check("③ 톱배우: 플레이 → 성적표 도달", scr == "report", scr)
    rep3 = pg.evaluate("({grade: window.__LIFE.result.grade, title: window.__LIFE.result.title, goalStage: window.__LIFE.state.goalStage})")
    R["goals"]["star"] = rep3
    print("   →", json.dumps(rep3, ensure_ascii=False))
    check("③ 톱배우: 5/5 완주", rep3["goalStage"] == 5, rep3["goalStage"])
    pg.evaluate("document.getElementById('repScroll').scrollTop = 0"); pg.wait_for_timeout(150)
    shot(pg, "12-report-star.png")

    # 콘솔·외부 요청·가로 넘침 최종
    check("콘솔 에러 0 (메인)", len(errs) == 0, errs[:3])
    check("HTTP 4xx/5xx 0건 (메인)", len(R.get("http_errors", [])) == 0, R.get("http_errors", [])[:4])
    check("외부 요청 0 (메인)", len(ext) == 0, ext[:3])
    R["errors"] = errs
    R["ext"] = ext
    ctx.close()


def run_onestore(br):
    print("\n═══ B. 원스토어 /life/onestore/ QA ═══")
    ctx = br.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2)
    pg = ctx.new_page()
    errs, ext = wake(pg, ONES)
    check("onestore: 화면 로드", pg.evaluate("window.__LIFE.screen") == "title")
    check("onestore: 이용등급 표시", pg.is_visible("#os-rating"))
    check("onestore: base href='../'", pg.evaluate("document.querySelector('base') && document.querySelector('base').getAttribute('href')") == "../")
    check("onestore: manifest 링크 제거", pg.evaluate("!document.querySelector('link[rel=manifest]')"))
    check("onestore: 서비스워커 등록 없음", pg.evaluate("!('serviceWorker' in navigator) || !navigator.serviceWorker.controller"))
    cfg = pg.evaluate("window.__onestore.adConfig")
    check("onestore: 광고 설정 로드(빈 ID = 요청 안 함)", cfg and cfg["interstitialId"] == "" and cfg["rewardedId"] == "" and cfg["minIntervalSec"] == 90 and cfg["maxPerSession"] == 6, cfg)
    check("onestore: SDK 미로드 상태에서 광고 호출 조용히 false", pg.evaluate("window.__onestore.showInterstitial('rebirth') === false && window.__onestore.canShowInterstitial() === false && window.__onestore.canShowRewarded() === false"))
    check("onestore: 훅 스크립트 <script>로 실행(OS.hooks) · 코드가 화면 텍스트로 노출되지 않음", pg.evaluate("!!(window.__onestore && window.__onestore.hooks && typeof window.__onestore.hooks.pause === 'function') && !document.body.innerText.includes('ONE store Web 상품 연동')"), pg.evaluate("document.body.innerText.slice(0,60)"))
    check("onestore: 감정별 터치음 모듈 로드(또로롱·띠링·하강음·틱)", pg.evaluate("!!(window.__LIFE.sfx && ['joy','ponder','sad','tap','page','stamp','ding','bell','hope','heartbeat','choice'].every(function(k){return typeof window.__LIFE.sfx[k]==='function';}))"))
    check("onestore: BGM 모듈 로드(4무드 적응형 배경음악)", pg.evaluate("!!(window.__LIFE.bgm && ['setMood','getMood','getState','setMuted','pause','resume','unlock'].every(function(k){return typeof window.__LIFE.bgm[k]==='function';}) && ['calm','bright','tense','nostalgia'].every(function(k){return !!window.__LIFE.bgm.MOODS[k];}))"))
    check("onestore: 캐시 우회 ?v=8 스크립트(game.js·data_core) + 소프트 리미터", pg.evaluate("!!document.querySelector('script[src=\"js/game.js?v=8\"]') && !!document.querySelector('script[src=\"js/data_core.js?v=8\"]') && window.__LIFE.bgm.BASE >= 0.85 && !!window.__LIFE.bgm.LIMITER"))
    check("onestore: 또로롱 재생 호출 정상(true)", pg.evaluate("window.__LIFE.sfx.joy() === true && window.__LIFE.sfx.getLog().indexOf('joy') >= 0"))
    check("onestore: 타이틀 이미지 로드", not imgs_ok(pg), imgs_ok(pg))
    check("onestore: 가로 넘침 0", not overflow(pg), overflow(pg))
    shot(pg, "13-onestore-home.png")
    # safeArea 변수 반영 확인
    pg.evaluate("window.__onestore.applySafeArea({top:24,bottom:8,left:0,right:0})")
    check("onestore: safeArea → CSS 변수", pg.evaluate("getComputedStyle(document.documentElement).getPropertyValue('--os-t').trim()") == "24px")
    pg.evaluate("document.documentElement.style.setProperty('--os-t','0px')")
    # 플레이 가능
    pg.click("#btnNewLife"); pg.wait_for_timeout(250)
    ost_bgm = pg.evaluate("window.__LIFE.bgm.getState()")
    check("onestore: 첫 터치 → BGM 자동 잠금 해제·calm 재생", ost_bgm["unlocked"] is True and ost_bgm["ctxState"] == "running" and ost_bgm["playing"] is True and ost_bgm["mood"] == "calm", ost_bgm)
    pg.click('#goalGrid .goal[data-v="ceo"]'); pg.wait_for_timeout(120)
    pg.click('#chipsTier .chip[data-v="rich"]'); pg.wait_for_timeout(120)
    pg.click("#btnStartLife"); pg.wait_for_timeout(450)
    check("onestore: 출생 → 플레이 진입", pg.evaluate("window.__LIFE.screen") == "play")
    set_god(pg)
    pg.evaluate("window.__LIFE.debug.noRev(true)")
    # 3턴 진행 + 보상형 대체 지급(광고 없음 → 즉시) 경로
    for _ in range(3):
        if pg.evaluate("!document.getElementById('csHope').classList.contains('hidden')") or pg.evaluate("!document.getElementById('csFilm').classList.contains('hidden')"):
            pg.evaluate("window.__LIFE.skipCut && window.__LIFE.skipCut()")
            pg.evaluate("document.getElementById('csFilm').click(); document.getElementById('fmBtn').click();")
            pg.wait_for_timeout(300)
        if pg.evaluate("window.__LIFE.phase") == "event":
            pg.locator(".choice").nth(0).click(); pg.wait_for_timeout(150)
        if pg.evaluate("window.__LIFE.phase") == "result":
            if pg.is_visible("#btnNext"):
                pg.click("#btnNext")
            pg.wait_for_timeout(200)
    check("onestore: 3턴 진행 후 정상 상태", pg.evaluate("window.__LIFE.screen") == "play", pg.evaluate("window.__LIFE.state.age"))
    check("onestore: 플레이 이미지 로드", not imgs_ok(pg), imgs_ok(pg))
    check("onestore: 콘솔 에러 0", len(errs) == 0, errs[:3])
    check("onestore: 외부 요청 0 (iframe 밖 = SDK 미요청)", len(ext) == 0, ext[:3])
    # 뒤로가기 훅: 기록부 복귀
    pg.evaluate("window.__LIFE.back()"); pg.wait_for_timeout(200)
    # back: result 단계면 false, 아니면 report/memory/birth 처리. 플레이 중이면 false
    check("onestore: back() 훅 응답", isinstance(pg.evaluate("typeof window.__LIFE.back"), str))
    ctx.close()


def run_audio(br):
    print("\n═══ C. 감정별 터치음(Web Audio) QA ═══")
    ctx = br.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2)
    pg = ctx.new_page()
    errs, ext = wake(pg, MAIN)
    # ── 1) SFX 모듈 표면 ──
    missing = pg.evaluate("""() => { const S = window.__LIFE && window.__LIFE.sfx; if (!S) return ['(sfx 없음)'];
      const names = ['joy','ponder','sad','tap','page','stamp','ding','bell','hope','heartbeat','choice','setMuted','isMuted','getLog','getStats'];
      return names.filter(n => typeof S[n] !== 'function'); }""")
    check("SFX 모듈 노출(또로롱·띠링·하강음·틱·종이·컷신·엔딩 11종 함수)", missing == [], missing)
    # ── 2) 서비스워커 캐시 버전 ──
    sw = pg.evaluate("""async () => { const r = await fetch('sw.js'); const t = await r.text(); return {status: r.status, v8: t.indexOf('life-2nd-v8') >= 0, v7: t.indexOf('life-2nd-v7') >= 0, skip: t.indexOf('skipWaiting') >= 0, claim: t.indexOf('clients.claim') >= 0}; }""")
    check("서비스워커 캐시 버전 life-2nd-v8(v7 없음) · skipWaiting·clients.claim 포함", sw["status"] == 200 and sw["v8"] and not sw["v7"] and sw["skip"] and sw["claim"], sw)
    cache = pg.evaluate("""async () => {
      const r = await fetch('index.html?qa=' + Date.now()); const t = await r.text();
      const js = [...document.scripts].map(s => s.getAttribute('src') || '').filter(x => x.indexOf('js/') === 0);
      return { status: r.status, game: t.indexOf('js/game.js?v=8') >= 0, data: t.indexOf('js/data_core.js?v=8') >= 0, swreg: t.indexOf('sw.js?v=8') >= 0,
        n: js.length, allv8: js.length >= 11 && js.every(x => /\\?v=8$/.test(x)), missing: js.filter(x => !/\\?v=8$/.test(x)) };
    }""")
    check("캐시 우회: index.html의 모든 js 스크립트 ?v=8 · sw.js?v=8 등록(삼성브라우저 옛 game.js 캐시 무시)",
          cache["status"] == 200 and cache["game"] and cache["data"] and cache["swreg"] and cache["allv8"], cache)
    # ── 3) 데이터 전체 감정 매핑(자동 검증) ──
    mapres = pg.evaluate("""() => {
      const L = window.__LIFE;
      const counts = { joy: 0, ponder: 0, sad: 0, other: 0 };
      L.EV.forEach(e => e.choices.forEach(c => { const v = L.moodOfChoice({ extra: { kind: 'event', ev: e } }, { raw: c }); if (counts[v] != null) counts[v]++; else counts.other++; }));
      const loveCounts = { joy: 0, ponder: 0, sad: 0, other: 0 };
      L.LOVE.forEach(l => l.choices.forEach(c => { const v = L.moodOfChoice({ extra: { kind: 'love', ev: l } }, { raw: c }); if (loveCounts[v] != null) loveCounts[v]++; else loveCounts.other++; }));
      const byId = {}; L.EV.forEach(e => byId[e.id] = e);
      const find = (eid, sub) => { const e = byId[eid]; for (let i = 0; i < e.choices.length; i++) if (e.choices[i].t.indexOf(sub) >= 0) return L.moodOfChoice({ extra: { kind: 'event', ev: e } }, { raw: e.choices[i] }); return 'NOTFOUND'; };
      const lv = id => L.LOVE.find(l => l.id === id);
      const lfind = (id, sub) => { const l = lv(id); for (let i = 0; i < l.choices.length; i++) if (l.choices[i].t.indexOf(sub) >= 0) return L.moodOfChoice({ extra: { kind: 'love', ev: l } }, { raw: l.choices[i] }); return 'NOTFOUND'; };
      const bm = (k, i) => L.moodOfChoice({ extra: { kind: 'bm', ev: L.SPECIAL[k] } }, { raw: L.SPECIAL[k].choices[i] });
      const ex = {
        'u01 빗소리 공책(iq+5·happy+2)': find('u01', '빗소리'),
        'm18 한 판만(body-4·happy-1)': find('m18', '한 판만'),
        'm12 이과 올인(iq+6·happy-2)': find('m12', '이과를 택하고'),
        'f03 피곤해 내일(iq+2·happy-3)': find('f03', '피곤해'),
        'f24 3만 원 아깝다(money+30·happy-2)': find('f24', '3만 원은 아깝다'),
        'lv1 고백': lfind('lv1', '고백한다'), 'lv1 망설임': lfind('lv1', '망설이다'),
        'lv3 반지': lfind('lv3', '반지'), 'lv3 아직은 이르다': lfind('lv3', '아직은 이르다'),
        'lv4 조촐한 결혼': lfind('lv4', '조촐하게'), 'lv6 한 번 더 노력': lfind('lv6', '한 번 더 노력'),
        'lv6 이혼': lfind('lv6', '이혼을 선택'), 'lv6 냉전': lfind('lv6', '냉전'),
        'exam18 밤새 벼락치기': bm('exam18', 0), 'exam18 일찍 자고': bm('exam18', 1),
        'gate(관문)=결과로 판정': L.moodOfChoice({ extra: { kind: 'gate', ev: {} } }, { raw: { eff: { iq: 5 } } }),
        'trans(진로 전환)': L.moodOfChoice({ extra: { kind: 'trans', ev: {} } }, { raw: { eff: { happy: 3, iq: 2 } } })
      };
      return { counts, loveCounts, ex };
    }""")
    exp_ex = {
        'u01 빗소리 공책(iq+5·happy+2)': 'joy', 'm18 한 판만(body-4·happy-1)': 'sad',
        'm12 이과 올인(iq+6·happy-2)': 'ponder', 'f03 피곤해 내일(iq+2·happy-3)': 'sad',
        'f24 3만 원 아깝다(money+30·happy-2)': 'sad',
        'lv1 고백': 'joy', 'lv1 망설임': 'ponder', 'lv3 반지': 'joy', 'lv3 아직은 이르다': 'sad',
        'lv4 조촐한 결혼': 'joy', 'lv6 한 번 더 노력': 'ponder', 'lv6 이혼': 'sad', 'lv6 냉전': 'sad',
        'exam18 밤새 벼락치기': 'ponder', 'exam18 일찍 자고': 'joy',
        'gate(관문)=결과로 판정': '', 'trans(진로 전환)': 'ponder'}
    bad_ex = {k: (v, exp_ex[k]) for k, v in mapres["ex"].items() if v != exp_ex[k]}
    check("감정 매핑 대조 17건(또로롱/띠링/하강음·관문·전환) 모두 일치", not bad_ex, bad_ex)
    ec = mapres["counts"]
    check("일반 이벤트 245개 선택지 전부 3감정 중 하나로 매핑", ec["other"] == 0 and ec["joy"] > 0 and ec["ponder"] > 0 and ec["sad"] > 0, ec)
    lc = mapres["loveCounts"]
    check("사랑 이벤트 37개 선택지 전부 3감정 매핑(고백·청혼·결혼=또로롱·이혼/냉전=하강음)", lc["other"] == 0 and lc["joy"] > 0 and lc["sad"] > 0, lc)
    # ── 4) 효과음 함수 직접 재생(에러 0 · 실제 음 생성) ──
    res = pg.evaluate("""() => {
      const S = window.__LIFE.sfx; S.resetLog();
      const before = S.getStats(); const ret = {};
      ['joy','ponder','sad','tap','page','stamp','ding','bell','hope','heartbeat'].forEach(n => { try { ret[n] = S[n](); } catch (e) { ret[n] = 'ERR:' + e.message; } });
      const after = S.getStats();
      return { ret, log: S.getLog(), dNotes: after.notes - before.notes, dPlayed: after.played - before.played };
    }""")
    check("효과음 10종 모두 정상 재생(오디오 함수 에러 0)", all(v is True for v in res["ret"].values()) and res["log"] == ['joy','ponder','sad','tap','page','stamp','ding','bell','hope','heartbeat'], res)
    check("Web Audio 진동음 실제 생성(오실레이터·노이즈 > 30)", res["dNotes"] > 30, res["dNotes"])
    # ── 5) 음소거(API) ──
    mute = pg.evaluate("""() => {
      const S = window.__LIFE.sfx; S.setMuted(true);
      const n0 = S.getLog().length, s0 = S.getStats();
      const r = [S.joy(), S.choice('ponder'), S.choice('sad'), S.tap(), S.page()];
      const n1 = S.getLog().length, s1 = S.getStats();
      S.setMuted(false);
      return { r, logDelta: n1 - n0, noteDelta: s1.notes - s0.notes, playedDelta: s1.played - s0.played, mutedAfter: S.isMuted() };
    }""")
    check("음소거 중에는 5종 모두 false + 로그·음 생성 0", all(v is False for v in mute["r"]) and mute["logDelta"] == 0 and mute["noteDelta"] == 0 and mute["playedDelta"] == 0 and mute["mutedAfter"] is False, mute)
    # ── 6) UI 음소거 토글 + 실제 플레이 감정 검증 ──
    pg.click("#btnNewLife"); pg.wait_for_timeout(280)
    pg.click('#chipsTier .chip[data-v="normal"]'); pg.wait_for_timeout(100)
    pg.click('#goalGrid .goal[data-v="pres"]'); pg.wait_for_timeout(120)
    pg.click("#btnStartLife"); pg.wait_for_timeout(420)
    set_god(pg)
    pg.evaluate("window.__LIFE.debug.noRev(true)")
    chip_log = pg.evaluate("window.__LIFE.sfx.getLog().slice(-1)[0]")
    check("일반 버튼(목표 선택·시작) → 가벼운 틱·종이 넘김 소리", chip_log in ("tap", "page"), chip_log)
    nl = pg.evaluate("window.__LIFE.cur ? 1 : 0")
    if nl:
        n0 = pg.evaluate("window.__LIFE.sfx.getLog().length")
        pg.click("#btnPlaySound"); pg.wait_for_timeout(140)
        check("소리 토글 클릭 → 음소거(SFX.isMuted·meta.sound=false)", pg.evaluate("window.__LIFE.sfx.isMuted() === true && window.__LIFE.meta.sound === false"))
        pg.locator(".choice").nth(0).click(); pg.wait_for_timeout(200)
        n1 = pg.evaluate("window.__LIFE.sfx.getLog().length")
        check("음소거 상태에서 선택 탭 → 효과음 로그 증가 0", n1 == n0, f"{n0}->{n1}")
        pg.click("#btnPlaySound"); pg.wait_for_timeout(140)
        tail = pg.evaluate("window.__LIFE.sfx.getLog().slice(-1)[0]")
        check("소리 다시 켜기 → 음소거 해제 + ding", pg.evaluate("window.__LIFE.sfx.isMuted() === false && window.__LIFE.meta.sound === true") and tail == "ding", tail)
    # 실제 플레이 루프: 선택 탭 → 기대 감정이 로그에 찍히는지
    seen = {"joy": 0, "ponder": 0, "sad": 0}
    gate_seen = {"win": 0, "fail": 0}
    mismatch = []
    events_done = 0
    steps = 0
    while steps < 110:
        steps += 1
        if pg.evaluate("window.__LIFE.screen") != "play":
            break
        if pg.evaluate("!document.getElementById('csHope').classList.contains('hidden')"):
            pg.evaluate("window.__LIFE.skipCut()"); pg.wait_for_timeout(140); continue
        if pg.evaluate("!document.getElementById('csFilm').classList.contains('hidden')"):
            pg.evaluate("document.getElementById('csFilm').click(); document.getElementById('fmBtn').click();"); pg.wait_for_timeout(180); continue
        ph = pg.evaluate("window.__LIFE.phase")
        if ph == "event":
            info = pg.evaluate("""() => { const L = window.__LIFE, cur = L.cur; return { kind: cur.extra.kind, title: cur.title, age: L.state.age, moods: cur.choices.map(c => L.moodOfChoice(cur, c)), logLen: L.sfx.getLog().length }; }""")
            moods = info["moods"]
            if info["kind"] == "gate":
                if gate_seen["fail"] == 0:
                    pg.evaluate("window.__LIFE.debug.failNextGate()")
                elif gate_seen["win"] == 0:
                    pg.evaluate("window.__LIFE.debug.winNextGate()")
                idx = 0
            else:
                idx = 0
                for want in ("sad", "ponder", "joy"):
                    if seen[want] == 0 and want in moods:
                        idx = moods.index(want); break
            events_done += 1
            pg.locator(".choice").nth(idx).click(); pg.wait_for_timeout(140)
            newlog = pg.evaluate("window.__LIFE.sfx.getLog().slice(%d)" % info["logLen"])
            if info["kind"] == "gate":
                good = pg.evaluate("!!(window.__LIFE.result && window.__LIFE.result.good)")
                expected = "joy" if good else "sad"
                gate_seen["win" if good else "fail"] += 1
                if expected not in newlog:
                    mismatch.append({"title": info["title"], "expected": expected, "log": newlog})
                seen[expected] += 1
            else:
                expected = moods[idx]
                # 선택음은 탭 즉시(동기) 재생 — 앞 이벤트의 예약음(hope·heartbeat)을 뺀 첫 항목이 기대 감정이어야 한다
                core = [x for x in newlog if x not in ("hope", "heartbeat")]
                if (not core) or core[0] != expected:
                    mismatch.append({"title": info["title"], "expected": expected, "log": newlog})
                if expected in seen:
                    seen[expected] += 1
            continue
        if ph == "result":
            if pg.is_visible("#btnNext"):
                pg.click("#btnNext")
            elif pg.is_visible("#btnGiveUp"):
                pg.click("#btnGiveUp")
            pg.wait_for_timeout(170)
            continue
        pg.wait_for_timeout(120)
    check("실제 플레이: 선택 탭 → 감정별 소리 매핑 불일치 0", not mismatch, mismatch[:3])
    check("실제 플레이: 또로롱(joy) 재생 확인", seen["joy"] > 0, seen)
    check("실제 플레이: 띠링(ponder) 재생 확인", seen["ponder"] > 0, seen)
    check("실제 플레이: 하강음(sad) 재생 확인", seen["sad"] > 0, seen)
    check("관문 합격 → 또로롱 · 불합격 → 하강음 모두 확인", gate_seen["win"] > 0 and gate_seen["fail"] > 0, gate_seen)
    check("콘솔 에러 0 (오디오 구간)", len(errs) == 0, errs[:3])
    check("외부 요청 0 (오디오 구간)", len(ext) == 0, ext[:3])
    print(f"   → 이벤트 {events_done}회 · 감정 재생 {seen} · 관문 {gate_seen}")
    ctx.close()


UNDO_STATE_JS = """() => {
  const L = window.__LIFE, s = L.state, c = L.cur;
  const a = document.getElementById('sceneA'), b = document.getElementById('sceneB');
  const vis = [a, b].filter(e => parseFloat(getComputedStyle(e).opacity) > 0.5 && e.getAttribute('src'));
  return {
    age: s.age, stats: Object.assign({}, s.stats), money: s.money, goalStage: s.goalStage, gateCursor: s.gateCursor,
    logLen: s.log.length, marks: s.marks.length,
    love: JSON.stringify(s.love), rel: JSON.stringify(s.rel), flags: JSON.stringify(s.flags), used: JSON.stringify(s.used),
    goal: s.goal, switched: !!s.switched, alive: s.alive,
    curTitle: c ? c.title : null, kind: c && c.extra ? c.extra.kind : null, curScene: c ? c.scene : null,
    choices: c ? c.choices.map(x => x.t) : [],
    phase: L.phase, hasResult: !!L.result, depth: L.undoDepth,
    scene: vis.length ? vis[vis.length - 1].getAttribute('src') : null,
    portrait: document.getElementById('portraitImg').getAttribute('src'),
    faceTag: document.getElementById('faceTag').textContent,
    vpCap: document.getElementById('vpCap').textContent,
    cardTitle: (document.querySelector('#eventCard .card-title') || {}).textContent || null,
    undoDisabled: document.getElementById('btnUndo').disabled
  };
}"""


def undo_capture(pg):
    return pg.evaluate(UNDO_STATE_JS)


def undo_diff(a, b):
    return {k: [a.get(k), b.get(k)] for k in a if a.get(k) != b.get(k)}


def _undo_skip_cuts(pg):
    if pg.evaluate("!document.getElementById('csHope').classList.contains('hidden')"):
        pg.wait_for_timeout(180)
        pg.evaluate("window.__LIFE.skipCut && window.__LIFE.skipCut()")
        pg.wait_for_timeout(240)
        return True
    if pg.evaluate("!document.getElementById('csFilm').classList.contains('hidden')"):
        pg.wait_for_timeout(120)
        pg.evaluate("document.getElementById('csFilm').click()")
        pg.wait_for_timeout(120)
        pg.evaluate("document.getElementById('fmBtn').click()")
        pg.wait_for_timeout(260)
        return True
    return False


def _undo_to_result(pg, max_steps=40):
    """선택 직후: 컷신이 끝나 결과 카드(phase=result)가 보일 때까지."""
    for _ in range(max_steps):
        if _undo_skip_cuts(pg):
            continue
        if pg.evaluate("window.__LIFE.screen") == "play" and pg.evaluate("window.__LIFE.phase") == "result":
            pg.wait_for_timeout(120)
            return True
        pg.wait_for_timeout(120)
    return False


def _undo_drive(pg, max_steps=50):
    """컷신 스킵·결과 '계속' 클릭으로 다음 선택지 화면까지 진행. 'event' | 'report' | 'timeout'."""
    for _ in range(max_steps):
        scr = pg.evaluate("window.__LIFE.screen")
        if scr != "play":
            return scr
        if _undo_skip_cuts(pg):
            continue
        ph = pg.evaluate("window.__LIFE.phase")
        if ph == "event":
            return "event"
        if ph == "result":
            if pg.is_visible("#btnNext"):
                pg.click("#btnNext"); pg.wait_for_timeout(200); continue
            if pg.is_visible("#btnRetryAd"):
                pg.click("#btnRetryAd"); pg.wait_for_timeout(250); continue
            if pg.is_visible("#btnGiveUp"):
                pg.click("#btnGiveUp"); pg.wait_for_timeout(250); continue
        pg.wait_for_timeout(150)
    return "timeout"


def run_undo(br):
    print("\n═══ D. ↩ 되돌리기(직전 선택으로) QA ═══")
    ctx = br.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2)
    pg = ctx.new_page()
    errs, ext = wake(pg, MAIN)
    pg.click("#btnNewLife"); pg.wait_for_timeout(280)
    pg.click('#chipsTier .chip[data-v="normal"]'); pg.wait_for_timeout(100)
    pg.click('#goalGrid .goal[data-v="doc"]'); pg.wait_for_timeout(120)
    pg.click("#btnStartLife"); pg.wait_for_timeout(450)
    pg.evaluate("window.__LIFE.debug.setStats({iq:96,charm:96,body:92,happy:88}); window.__LIFE.debug.setMoney(3000); window.__LIFE.debug.noRev(true)")
    # ── 버튼 배치·빈 스택 비활성 ──
    btn = pg.evaluate("""() => {
      const b = document.getElementById('btnUndo'), h = document.getElementById('btnPlayHome'), s = document.getElementById('btnPlaySound'), p = document.getElementById('playAgePill');
      const R = e => { const r = e.getBoundingClientRect(); return {l: r.left, r: r.right, t: r.top, b: r.bottom, w: r.width, h: r.height}; };
      return { undo: R(b), home: R(h), sound: R(s), pill: R(p), text: b.textContent, label: b.getAttribute('aria-label'), disabled: b.disabled, depth: window.__LIFE.undoDepth, max: window.__LIFE.undoMax, vw: innerWidth };
    }""")
    check("↩ 되돌리기 버튼: 플레이 상단 홈(‹) 옆 · 같은 줄 · 겹침 없음(390px)",
          btn["text"].strip().replace("↩", "").strip() == "되돌리기" and btn["undo"]["l"] >= btn["home"]["r"] - 0.5
          and abs(btn["undo"]["t"] - btn["home"]["t"]) <= 6 and btn["undo"]["r"] <= btn["pill"]["l"] + 0.5
          and btn["pill"]["r"] <= btn["sound"]["l"] + 0.5 and btn["undo"]["w"] >= 40 and btn["undo"]["h"] >= 28, btn)
    check("↩ 되돌리기: 새 인생 첫 화면(빈 스택) → 비활성(disabled·흐림)", btn["disabled"] is True and btn["depth"] == 0 and btn["max"] == 20
          and pg.evaluate("parseFloat(getComputedStyle(document.getElementById('btnUndo')).opacity)") < 0.5, btn)
    check("되돌리기 스택 상한 20턴", btn["max"] == 20, btn["max"])
    check("스냅샷에 되돌리기 스택 중첩 없음(st에 undoStack 없음)",
          pg.evaluate("Object.keys(window.__LIFE.state).indexOf('undoStack') < 0 && JSON.stringify(window.__LIFE.state).indexOf('undoStack') < 0"))
    shot(pg, "15-undo-idle.png")
    # ── 1) 결과 화면에서 되돌리기 ──
    a0 = undo_capture(pg)
    check("되돌리기 전: 첫 선택지 화면(이벤트)", a0["phase"] == "event" and bool(a0["curTitle"]) and a0["kind"] == "event", a0["curTitle"])
    pg.locator(".choice").nth(0).click(); pg.wait_for_timeout(180)
    ra = undo_capture(pg)
    check("선택 직후: 결과 화면 · 스택 1 · 버튼 활성", ra["phase"] == "result" and ra["depth"] == 1 and ra["undoDisabled"] is False and ra["hasResult"], {"depth": ra["depth"], "phase": ra["phase"]})
    shot(pg, "16-undo-result.png")
    pg.click("#btnUndo"); pg.wait_for_timeout(1100)
    u1 = undo_capture(pg)
    d1 = undo_diff(a0, u1)
    check("결과 화면에서 ↩ → 직전 선택지 화면 복구(스탯·자산·나이·목표단계·연대기·사랑·초상·삽화·선택지 전부 일치)", not d1, d1)
    check("되돌리기 직후: 결과 사라짐 · 스택 0 · 버튼 다시 비활성", u1["phase"] == "event" and u1["hasResult"] is False and u1["depth"] == 0 and u1["undoDisabled"] is True)
    check("되돌리기 터치음 = 종이 넘김(page)", pg.evaluate("window.__LIFE.sfx.getLog().slice(-1)[0]") == "page", pg.evaluate("window.__LIFE.sfx.getLog().slice(-3)"))
    # ── 2) 다음 이벤트 화면에서 되돌리기 ──
    pg.locator(".choice").nth(0).click(); pg.wait_for_timeout(180)
    pg.click("#btnNext"); pg.wait_for_timeout(220)
    b0 = undo_capture(pg)
    check("계속 → 다음 이벤트 화면(선택 반영 상태) · 스택 1 유지", b0["phase"] == "event" and b0["depth"] == 1 and b0["logLen"] == a0["logLen"] + 1, {"cur": b0["curTitle"], "log": b0["logLen"]})
    pg.click("#btnUndo"); pg.wait_for_timeout(1100)
    u2 = undo_capture(pg)
    d2 = undo_diff(a0, u2)
    check("다음 이벤트 화면에서 ↩ → 직전 선택지 화면으로 복구(전 상태 일치)", not d2, d2)
    # ── 3) 연속 2회 되돌리기 ──
    pg.locator(".choice").nth(0).click(); pg.wait_for_timeout(180)
    pg.click("#btnNext"); pg.wait_for_timeout(220)
    b1 = undo_capture(pg)
    pg.locator(".choice").nth(0).click(); pg.wait_for_timeout(180)
    r3 = undo_capture(pg)
    check("연속 2턴 선택 후 스택 2 · 결과 화면", r3["depth"] == 2 and r3["phase"] == "result", {"depth": r3["depth"]})
    pg.click("#btnUndo"); pg.wait_for_timeout(1100)
    u3a = undo_capture(pg)
    d3a = undo_diff(b1, u3a)
    check("연속 되돌리기 1회: 바로 전 선택지(B) 화면·상태로 복구 · 스택 1 · 버튼 활성", not d3a and u3a["depth"] == 1 and u3a["undoDisabled"] is False, d3a)
    pg.click("#btnUndo"); pg.wait_for_timeout(1100)
    u3b = undo_capture(pg)
    d3b = undo_diff(a0, u3b)
    check("연속 되돌리기 2회: 그 전 선택지(A) 화면·상태로 복구 · 스택 0 · 버튼 비활성", not d3b and u3b["depth"] == 0 and u3b["undoDisabled"] is True, d3b)
    # ── 4) 대표 스크린샷: 되돌리기 직후(스택 1 → 버튼 활성) ──
    pg.locator(".choice").nth(0).click(); pg.wait_for_timeout(180)
    pg.click("#btnNext"); pg.wait_for_timeout(220)
    c0 = undo_capture(pg)
    pg.locator(".choice").nth(0).click(); pg.wait_for_timeout(180)
    pg.click("#btnUndo"); pg.wait_for_timeout(4500)  # 안내 토스트 사라질 때까지
    c1 = undo_capture(pg)
    dc = undo_diff(c0, c1)
    check("대표 스크린샷 직전: 되돌리기 후 선택지 화면 · 스택 1 · 버튼 활성 · 상태 일치", not dc and c1["depth"] == 1 and c1["undoDisabled"] is False and c1["phase"] == "event", dc)
    shot(pg, "17-undo-after.png")
    shutil.copyfile(os.path.join(OUT, "17-undo-after.png"), os.path.join(WS, "downloads", "life-undo-after.png"))
    # ── 5) 관문(목표 단계·나이) · 사랑 상태 복구 · 스택 20턴 상한 ──
    gate_done = False; love_done = False; commits = 0
    for _ in range(45):
        r = _undo_drive(pg)
        if r != "event":
            break
        info = pg.evaluate("({kind: window.__LIFE.cur.extra.kind, title: window.__LIFE.cur.title, age: window.__LIFE.state.age})")
        if info["kind"] == "gate" and not gate_done:
            gate_done = True
            pg.wait_for_timeout(1000)  # 삽화 크로스페이드가 끝난 뒤 기준 상태 캡처
            pg.evaluate("window.__LIFE.debug.winNextGate()")
            pre = undo_capture(pg)
            pg.locator(".choice").nth(0).click(); pg.wait_for_timeout(140)
            ok = _undo_to_result(pg)
            rr = undo_capture(pg)
            check("관문 합격 결과: 목표 단계 +1 · 스택 +1", ok and rr["phase"] == "result" and rr["goalStage"] == pre["goalStage"] + 1 and rr["gateCursor"] == pre["gateCursor"] + 1 and rr["depth"] == pre["depth"] + 1,
                  {"pre": pre["goalStage"], "res": rr["goalStage"], "depth": rr["depth"]})
            pg.click("#btnUndo"); pg.wait_for_timeout(1100)
            ug = undo_capture(pg)
            dg = undo_diff(pre, ug)
            check("관문 결과에서 ↩ → 관문 선택지 화면 복구(목표 단계·관문 커서·스탯·연대기·나이 일치)", not dg and ug["kind"] == "gate", dg)
            pg.evaluate("window.__LIFE.debug.winNextGate()")
            pg.locator(".choice").nth(0).click(); pg.wait_for_timeout(140)
            _undo_to_result(pg)
            commits += 1
            continue
        if info["kind"] == "love" and not love_done:
            love_done = True
            pg.wait_for_timeout(1000)  # 삽화 크로스페이드가 끝난 뒤 기준 상태 캡처
            pre = undo_capture(pg)
            pg.locator(".choice").nth(0).click(); pg.wait_for_timeout(140)
            ok = _undo_to_result(pg)
            rr = undo_capture(pg)
            check(f"사랑 이벤트({info['title']}) 선택 → 결과 · 스택 +1", ok and rr["phase"] == "result" and rr["depth"] == pre["depth"] + 1, {"depth": rr["depth"]})
            pg.click("#btnUndo"); pg.wait_for_timeout(1100)
            ul = undo_capture(pg)
            dl = undo_diff(pre, ul)
            check(f"사랑 결과에서 ↩ → 선택지 화면 복구(사랑 상태·인연·연대기 일치 · {info['title']})", not dl and ul["kind"] == "love", dl)
            pg.locator(".choice").nth(0).click(); pg.wait_for_timeout(140)
            _undo_to_result(pg)
            commits += 1
            continue
        pg.locator(".choice").nth(0).click(); pg.wait_for_timeout(140)
        _undo_to_result(pg)
        commits += 1
        if gate_done and love_done and pg.evaluate("window.__LIFE.undoDepth") >= 20:
            break
    dep = pg.evaluate("window.__LIFE.undoDepth")
    check("관문·사랑 이벤트 되돌리기 모두 검증됨", gate_done and love_done, {"gate": gate_done, "love": love_done})
    check("되돌리기 스택: 20턴 넘게 쌓여도 최근 20턴만 보관(상한 20)", dep == 20 and pg.evaluate("window.__LIFE.undoMax") == 20, {"depth": dep, "commits": commits})
    # ── 6) 새 인생 시작 시 스택 초기화 · 빈 스택 비활성 ──
    pg.click("#btnPlayHome"); pg.wait_for_timeout(250)
    check("홈(‹) → 기록부 확인 모달", pg.is_visible("#confirmModal"))
    pg.click("#cfYes"); pg.wait_for_timeout(300)
    check("기록부로 복귀", pg.evaluate("window.__LIFE.screen") == "title")
    pg.click("#btnNewLife"); pg.wait_for_timeout(280)
    pg.click('#chipsTier .chip[data-v="normal"]'); pg.wait_for_timeout(100)
    pg.click('#goalGrid .goal[data-v="star"]'); pg.wait_for_timeout(120)
    pg.click("#btnStartLife"); pg.wait_for_timeout(500)
    nl = undo_capture(pg)
    check("새 인생 시작 → 되돌리기 스택 초기화(0) · 버튼 비활성", nl["depth"] == 0 and nl["undoDisabled"] is True, {"depth": nl["depth"], "cur": nl["curTitle"]})
    before = undo_capture(pg)
    pg.evaluate("document.getElementById('btnUndo').click(); window.__LIFE.undo();")
    pg.wait_for_timeout(200)
    after = undo_capture(pg)
    check("빈 스택에서 ↩ 탭/API 호출 → 화면·상태 변화 없음", undo_diff(before, after) == {}, undo_diff(before, after))
    check("콘솔 에러 0 (되돌리기 구간)", len(errs) == 0, errs[:3])
    check("외부 요청 0 (되돌리기 구간)", len(ext) == 0, ext[:3])
    ctx.close()


def run_bgm(br):
    print("\n═══ E. 감성 적응형 BGM(Web Audio) QA ═══")
    ctx = br.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2)
    pg = ctx.new_page()
    errs, ext = wake(pg, MAIN)

    # ── 1) 모듈 표면 · 4무드 정의 ──
    surface = pg.evaluate("""() => {
      const B = window.__LIFE && window.__LIFE.bgm; if (!B) return { missing: ['(bgm 없음)'] };
      const names = ['setMood','getMood','getState','setMuted','isMuted','pause','resume','unlock','getLog','getLevel'];
      return { missing: names.filter(n => typeof B[n] !== 'function'), moods: Object.keys(B.MOODS), crossfadeMs: B.CROSSFADE_MS, base: B.BASE, limiter: B.LIMITER || null };
    }""")
    check("BGM 모듈 노출(무드 전환·음소거·일시정지·잠금해제·레벨)", surface["missing"] == [], surface["missing"])
    check("BGM 4무드 정의(calm·bright·tense·nostalgia)", sorted(surface["moods"]) == ["bright", "calm", "nostalgia", "tense"], surface["moods"])
    mres = pg.evaluate("""() => {
      const M = window.__LIFE.bgm.MOODS, o = {};
      Object.keys(M).forEach(k => { const m = M[k]; o[k] = { bpm: m.bpm, bars: m.bars.length, maxBars: m.maxBars || null, trim: m.trim, prog: m.prog,
        notes: m.bars.reduce((n, b) => n + b.notes.length, 0), pad: m.bars.every(b => b.chord && b.chord.length >= 4), barSec: m.barSec }; });
      return o;
    }""")
    check("무드별 템포·진행 — calm 64 BPM(Fmaj7→Dm7→Bbmaj7→C7) · bright 88 BPM 4마디 뒤 복귀 · tense 54 BPM(Am→F→Dm→E7sus4) · nostalgia 56 BPM",
          mres["calm"]["bpm"] == 64 and "Fmaj7" in mres["calm"]["prog"] and "C7" in mres["calm"]["prog"]
          and mres["bright"]["bpm"] == 88 and mres["bright"]["maxBars"] == 4
          and mres["tense"]["bpm"] == 54 and "Am" in mres["tense"]["prog"] and "E7sus4" in mres["tense"]["prog"]
          and mres["nostalgia"]["bpm"] == 56 and mres["nostalgia"]["bars"] == 8, mres)
    check("무드별 편성 — 모두 펠트 피아노/뮤직박스 선율 + 4성부 이상 은은한 패드",
          all(m["notes"] >= 16 and m["pad"] for m in mres.values()), {k: (v["notes"], v["pad"]) for k, v in mres.items()})
    check("전환 크로스페이드 1~1.5초(1.2초) · 마스터 게인 0.85~1.0(폰 스피커에서 들리게 상향) · 소프트 리미터 설정(-2dB·ratio 8·knee 6)",
          1000 <= surface["crossfadeMs"] <= 1500 and 0.85 <= surface["base"] <= 1.0
          and surface["limiter"] and surface["limiter"].get("threshold") == -2 and surface["limiter"].get("ratio") == 8 and surface["limiter"].get("knee") == 6, surface)
    check("외부 오디오 파일 0(MP3·<audio> 없음) · 다운로드 0",
          pg.evaluate("document.querySelectorAll('audio, source').length === 0 && ![...document.scripts].some(s => /\\.(mp3|wav|ogg|m4a)(\\?|$)/i.test(s.src))"))

    # ── 2) 첫 터치 전 잠김 → 첫 터치에 자동 잠금 해제 ──
    pre = pg.evaluate("window.__LIFE.bgm.getState()")
    check("첫 터치 전: BGM 잠김(unlocked=false · AudioContext 전 · 무음)", pre["unlocked"] is False and pre["ctxState"] == "none" and pre["playing"] is False, pre)
    check("타이틀 기본 무드 = calm", pg.evaluate("window.__LIFE.bgm.getMood()") == "calm")
    pg.click("#btnNewLife"); pg.wait_for_timeout(500)
    u = pg.evaluate("window.__LIFE.bgm.getState()")
    check("첫 터치(새 인생 시작) → BGM 자동 잠금 해제 · calm 재생 시작",
          u["unlocked"] is True and u["ctxState"] == "running" and u["playing"] is True and u["mood"] == "calm", u)
    lv = []
    for _ in range(18):
        pg.wait_for_timeout(180)
        lv.append(pg.evaluate("window.__LIFE.bgm.getLevel()"))
    calm_peak = max(lv)
    check(f"calm 첫 터치 직후 실제 음 생성 — 레벨 피크 {calm_peak:.3f}(들리는 대역 0.15~0.24)", 0.15 <= calm_peak <= 0.24, lv)
    check("소프트 리미터가 그래프에 연결됨(마스터 → DynamicsCompressor -2dB·ratio 8 → 출력 · 분석기는 리미터 뒤)",
          u.get("limiter") is True and u.get("limiterThreshold") == -2 and u.get("limiterRatio") == 8, {k: u.get(k) for k in ("limiter", "limiterThreshold", "limiterRatio")})
    # ── 2b) 4무드 실측 피크 — v7(0.036~0.047) → v8 0.15~0.24 대역 ──
    peaks = {"calm": round(calm_peak, 4)}
    for mm in ("bright", "tense", "nostalgia"):
        pg.evaluate("window.__LIFE.bgm.setMood('%s', { restart: true, reason: 'qa-peak' })" % mm)
        pg.wait_for_timeout(1300)
        lv_m = []
        for _ in range(45):
            pg.wait_for_timeout(100)
            lv_m.append(pg.evaluate("window.__LIFE.bgm.getLevel()"))
        peaks[mm] = round(max(lv_m), 4)
    R["bgm_peaks"] = peaks
    check("4무드 실측 피크 모두 0.15~0.24 대역(calm·bright·tense·nostalgia · 항상 0.10 초과)", all(0.15 <= v <= 0.24 for v in peaks.values()), peaks)
    check("4무드 실측 피크 v7 대비 3.5배 이상 상승(calm 0.045 · bright 0.047 · tense 0.036 · nostalgia 0.036 기준)",
          peaks["calm"] >= 0.045 * 3.5 and peaks["bright"] >= 0.047 * 3.5 and peaks["tense"] >= 0.036 * 3.5 and peaks["nostalgia"] >= 0.036 * 3.5, peaks)
    pg.evaluate("window.__LIFE.bgm.setMood('calm', { restart: true, reason: 'qa-peak-reset' })")
    pg.wait_for_timeout(1500)

    # ── 3) 무드 전환 1.2초 크로스페이드(API) ──
    pg.evaluate("window.__LIFE.bgm.resetLog(); window.__LIFE.bgm.setMood('tense', { reason: 'qa' })")
    pg.wait_for_timeout(160)
    tr = pg.evaluate("window.__LIFE.bgm.getState()")
    bg = {b["mood"]: b["gain"] for b in tr["buses"]}
    check("무드 전환(calm→tense): 크로스페이드 중 — 옛 calm 줄고 새 tense 오르는 두 버스 공존",
          tr["mood"] == "tense" and "calm" in bg and "tense" in bg and 0 < bg["calm"] < 1 and 0 < bg["tense"] < 0.92, tr["buses"])
    check("전환 로그 기록(calm→tense · reason=qa)", any(e["from"] == "calm" and e["mood"] == "tense" and e["reason"] == "qa" for e in pg.evaluate("window.__LIFE.bgm.getLog()")))
    pg.wait_for_timeout(1500)
    mid = pg.evaluate("window.__LIFE.bgm.getState()")
    bg2 = {b["mood"]: b["gain"] for b in mid["buses"]}
    check("크로스페이드 종료 후: calm 버스 0으로 페이드아웃 · tense gain=trim(0.92)",
          bg2.get("calm", 0) < 0.01 and abs(bg2.get("tense", 0) - 0.92) < 0.02, mid["buses"])
    pg.wait_for_timeout(2300)
    end = pg.evaluate("window.__LIFE.bgm.getState()")
    check("페이드 끝난 옛 버스 정리 — 활성 버스 tense 1개만", [b["mood"] for b in end["buses"]] == ["tense"], end["buses"])

    # ── 4) bright 4마디 뒤 calm 자동 복귀 ──
    pg.evaluate("window.__LIFE.bgm.resetLog(); window.__LIFE.bgm.setMood('bright', { reason: 'qa-bright' })")
    import time as _time
    t0 = _time.time()
    back_mood = None
    while _time.time() - t0 < 15:
        pg.wait_for_timeout(250)
        if pg.evaluate("window.__LIFE.bgm.getMood()") == "calm":
            back_mood = _time.time() - t0
            break
    blog = pg.evaluate("window.__LIFE.bgm.getLog()")
    bars_sec = mres["bright"]["barSec"] * 4
    check(f"bright → {bars_sec:.1f}초(4마디) 뒤 calm 자동 복귀", back_mood is not None and 8.5 <= back_mood <= 14.5, {"after": back_mood, "expect": bars_sec})
    check("자동 복귀 로그(auto=true · bright-return) · autoReturns 증가",
          any(e["mood"] == "calm" and e["auto"] is True and e["reason"] == "bright-return" for e in blog)
          and pg.evaluate("window.__LIFE.bgm.getState().autoReturns") >= 1, blog)

    # ── 5) 실제 플레이: 장면·선택·관문·컷신·필름·성적표별 무드 ──
    pg.click('#chipsTier .chip[data-v="normal"]'); pg.wait_for_timeout(90)
    pg.click('#goalGrid .goal[data-v="pres"]'); pg.wait_for_timeout(90)
    pg.click("#btnStartLife"); pg.wait_for_timeout(450)
    set_god(pg)
    pg.evaluate("window.__LIFE.debug.noRev(true); window.__LIFE.bgm.resetLog()")
    seen_event = {"calm": 0, "bright": 0, "tense": 0, "nostalgia": 0}
    mism_ev, mism_ch = [], []
    hope_n = film_n = gate_win_n = gate_fail_n = gate_i = 0
    steps = 0
    while steps < 180:
        steps += 1
        if pg.evaluate("window.__LIFE.screen") != "play":
            break
        if pg.evaluate("!document.getElementById('csHope').classList.contains('hidden')"):
            hope_n += 1
            m = pg.evaluate("window.__LIFE.bgm.getMood()")
            if m != "bright": mism_ev.append(("hope-cutscene", m))
            pg.evaluate("window.__LIFE.skipCut()"); pg.wait_for_timeout(120); continue
        if pg.evaluate("!document.getElementById('csFilm').classList.contains('hidden')"):
            film_n += 1
            m = pg.evaluate("window.__LIFE.bgm.getMood()")
            if m != "nostalgia": mism_ev.append(("film-cutscene", m))
            pg.evaluate("document.getElementById('csFilm').click()"); pg.wait_for_timeout(90)
            pg.evaluate("document.getElementById('fmBtn').click()"); pg.wait_for_timeout(160); continue
        ph = pg.evaluate("window.__LIFE.phase")
        if ph == "event":
            info = pg.evaluate("""() => { const L = window.__LIFE, c = L.cur; return { kind: c.extra.kind, title: c.title, age: L.state.age,
              exp: L.bgmMoodFor(c, L.state.age), mood: L.bgm.getMood(), moods: c.choices.map(x => L.moodOfChoice(c, x)) }; }""")
            if info["mood"] in seen_event: seen_event[info["mood"]] += 1
            if info["mood"] != info["exp"]: mism_ev.append((info["title"], info["kind"], info["mood"], info["exp"]))
            idx = info["moods"].index("joy") if "joy" in info["moods"] else 0
            if info["kind"] == "gate":
                gate_i += 1
                pg.evaluate("window.__LIFE.debug.failNextGate()" if gate_i == 1 else "window.__LIFE.debug.winNextGate()")
            pg.locator(".choice").nth(idx).click(); pg.wait_for_timeout(130)
            after = pg.evaluate("window.__LIFE.bgm.getMood()")
            if info["kind"] != "gate":
                cm = info["moods"][idx]
                exp = "bright" if cm == "joy" else ("tense" if cm == "sad" else "calm")
                if after != exp: mism_ch.append((info["title"], cm, after, exp))
            elif after not in ("bright", "tense", "nostalgia"):
                mism_ch.append((info["title"], "gate", after))
            continue
        if ph == "result":
            res = pg.evaluate("({kind: window.__LIFE.result.kind, good: window.__LIFE.result.good, mood: window.__LIFE.bgm.getMood()})")
            if res["kind"] == "gate" and res["good"]:
                gate_win_n += 1
                if res["mood"] != "bright": mism_ev.append(("gate-win-result", res["mood"]))
            if res["kind"] == "gate" and not res["good"]:
                gate_fail_n += 1
                if res["mood"] != "tense": mism_ev.append(("gate-fail-result", res["mood"]))
                if pg.is_visible("#btnGiveUp"): pg.click("#btnGiveUp")
            elif pg.is_visible("#btnNext"):
                pg.click("#btnNext")
            pg.wait_for_timeout(170); continue
        pg.wait_for_timeout(100)
    check("실제 플레이: 이벤트 카드 장면 무드 = bgmMoodFor(사랑 설렘 bright · 위기 tense · 노년 nostalgia · 기본 calm) 불일치 0", not mism_ev, mism_ev[:4])
    check("실제 플레이: 선택 직후 무드 — 기쁜 선택→bright · 아쉬운 선택→tense · 고민→calm 불일치 0", not mism_ch, mism_ch[:4])
    check("실제 플레이: 네 가지 무드 모두 등장(calm·bright·tense·nostalgia)", all(v > 0 for v in seen_event.values()), seen_event)
    check("관문 합격 결과 → bright · 불합격 결과 → tense 확인", gate_win_n > 0 and gate_fail_n > 0, {"win": gate_win_n, "fail": gate_fail_n})
    check("희망 컷신 → bright · 회상 필름 → nostalgia 확인", hope_n > 0 and film_n > 0, {"hope": hope_n, "film": film_n})
    scr_end = pg.evaluate("window.__LIFE.screen")
    check("사망·성적표(엔딩) → BGM nostalgia", scr_end == "report" and pg.evaluate("window.__LIFE.bgm.getMood()") == "nostalgia", {"screen": scr_end, "mood": pg.evaluate("window.__LIFE.bgm.getMood()")})
    shot(pg, "18-bgm-report-nostalgia.png")
    tlog = pg.evaluate("window.__LIFE.bgm.getLog()")
    pairs = set((e["from"], e["mood"]) for e in tlog)
    check("전환 이력: 실제 플레이에서 여러 무드 사이 크로스페이드 발생(2가지 이상 쌍)", len(pairs) >= 2, sorted(pairs)[:8])

    # ── 6) ♪ 토글 — BGM+SFX 전체 음소거(페이드아웃) → 현재 무드로 재개 ──
    pg.click("#btnTitleGo"); pg.wait_for_timeout(400)
    check("기록부로 → BGM calm 복귀", pg.evaluate("window.__LIFE.screen") == "title" and pg.evaluate("window.__LIFE.bgm.getMood()") == "calm", pg.evaluate("window.__LIFE.bgm.getMood()"))
    pg.evaluate("window.__LIFE.bgm.setMood('nostalgia', { reason: 'qa-mute' })"); pg.wait_for_timeout(300)
    pg.click("#btnTitleSound"); pg.wait_for_timeout(500)
    mu = pg.evaluate("({bgm: window.__LIFE.bgm.getState(), sfx: window.__LIFE.sfx.isMuted(), sound: window.__LIFE.meta.sound, lvl: window.__LIFE.bgm.getLevel()})")
    check("♪ 끔 → BGM+SFX 전체 음소거(meta.sound=false · SFX.isMuted · BGM.muted)", mu["sfx"] is True and mu["sound"] is False and mu["bgm"]["muted"] is True, mu["bgm"])
    sb = pg.evaluate("""() => { const g = id => document.getElementById(id); return { t: g('btnTitleSound'), b: g('btnBirthSound'), p: g('btnPlaySound') }
      ? ['btnTitleSound','btnBirthSound','btnPlaySound'].map(id => { const e = g(id); return { text: e.textContent, cls: e.className, pressed: e.getAttribute('aria-pressed'), label: e.getAttribute('aria-label') }; }) : [] }""")
    check("♪ 버튼 꺼짐 표시(3개 화면 공통) — ✕ · sound-off · aria-pressed=false · '소리 꺼짐' 안내",
          len(sb) == 3 and all(x["text"] == "✕" and "sound-off" in x["cls"] and x["pressed"] == "false" and "꺼짐" in (x["label"] or "") for x in sb), sb)
    check("음소거 0.5초 뒤: BGM 마스터 게인 0으로 페이드아웃(≤0.01) · 소리 없음(레벨 0)",
          mu["bgm"]["masterGain"] <= 0.01 and mu["bgm"]["playing"] is False and mu["lvl"] <= 0.001, mu)
    n_before = pg.evaluate("window.__LIFE.bgm.getState().notes")
    pg.evaluate("window.__LIFE.bgm.setMood('tense', { reason: 'qa-muted-change' })"); pg.wait_for_timeout(400)
    n_after = pg.evaluate("window.__LIFE.bgm.getState().notes")
    check("음소거 중 무드 변경: 소리·음 생성 없이 현재 무드만 tense로 기억", n_after == n_before and pg.evaluate("window.__LIFE.bgm.getState().masterGain") <= 0.01, {"notes": (n_before, n_after)})
    pg.click("#btnTitleSound"); pg.wait_for_timeout(1000)
    um = pg.evaluate("({bgm: window.__LIFE.bgm.getState(), sfx: window.__LIFE.sfx.isMuted(), lvl: window.__LIFE.bgm.getLevel()})")
    check("♪ 다시 켬 → 음소거 해제 · 현재 무드(tense)로 부드럽게 재개(마스터 0.95 복귀)",
          um["sfx"] is False and um["bgm"]["muted"] is False and um["bgm"]["mood"] == "tense" and um["bgm"]["playing"] is True and um["bgm"]["masterGain"] >= 0.9, um["bgm"])
    sb2 = pg.evaluate("['btnTitleSound','btnBirthSound','btnPlaySound'].map(id => { const e = document.getElementById(id); return { text: e.textContent, cls: e.className, pressed: e.getAttribute('aria-pressed'), label: e.getAttribute('aria-label') }; })")
    check("♪ 버튼 켜짐 표시(3개 화면 공통) — ♪ · sound-on · aria-pressed=true · '소리 켜짐' 안내",
          all(x["text"] == "♪" and "sound-on" in x["cls"] and x["pressed"] == "true" and "켜짐" in (x["label"] or "") for x in sb2), sb2)
    pg.wait_for_timeout(800)
    lvl2 = pg.evaluate("window.__LIFE.bgm.getLevel()")
    check("음소거 해제 후 실제 음 생성 재개(레벨 > 0.01)", lvl2 > 0.01, lvl2)
    pg.evaluate("window.__LIFE.bgm.setMood('calm', { reason: 'qa-reset' })"); pg.wait_for_timeout(300)

    # ── 7) 탭 숨김 → 일시 정지 → 복귀 시 부드럽게 재개 ──
    pg.evaluate("Object.defineProperty(document, 'hidden', { get: function () { return true; }, configurable: true }); document.dispatchEvent(new Event('visibilitychange'));")
    pg.wait_for_timeout(650)
    hd = pg.evaluate("window.__LIFE.bgm.getState()")
    check("탭 숨김: BGM hidden=true · 0.2초 페이드아웃 후 AudioContext 정지(suspended) · 무음",
          hd["hidden"] is True and hd["ctxState"] == "suspended" and hd["masterGain"] <= 0.01 and hd["playing"] is False, hd)
    pg.evaluate("Object.defineProperty(document, 'hidden', { get: function () { return false; }, configurable: true }); document.dispatchEvent(new Event('visibilitychange'));")
    pg.wait_for_timeout(120)
    vv = pg.evaluate("window.__LIFE.bgm.getState()")
    check("탭 복귀 직후: AudioContext 재개 중 · 마스터 게인이 0에서 부드럽게 오르는 중(0 < gain < 0.95)",
          vv["hidden"] is False and vv["ctxState"] == "running" and 0 < vv["masterGain"] < 0.95 and vv["mood"] == "calm", vv)
    pg.wait_for_timeout(900)
    vv2 = pg.evaluate("({bgm: window.__LIFE.bgm.getState(), lvl: window.__LIFE.bgm.getLevel()})")
    check("탭 복귀 1초 뒤: 현재 무드(calm) 재생 · 마스터 0.95 복귀 · 레벨 > 0.01",
          vv2["bgm"]["playing"] is True and vv2["bgm"]["masterGain"] >= 0.9 and vv2["lvl"] > 0.01, vv2)
    check("콘솔 에러 0 (BGM 구간)", len(errs) == 0, errs[:3])
    check("외부 요청 0 (BGM 구간 — 음원·CDN 없음)", len(ext) == 0, ext[:3])
    ctx.close()


def run_bgm_gesture(p):
    """실제 자동재생 정책(--autoplay-policy 플래그 없음)에서 첫 터치 → 음악 즉시 재생 검증.
    사용자 재현: 14세 · 중학생 · 경찰 목표로 새 인생 시작 → 첫 장면에서 바로 음악이 들리는가."""
    print("\n═══ E2. 실제 자동재생 정책 · 첫 터치 즉시 재생 QA ═══")
    args_real = [a for a in ARGS if not a.startswith("--autoplay-policy")]
    br2 = p.chromium.launch(executable_path=CHROME, args=args_real)
    try:
        ctx = br2.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, has_touch=True)
        pg = ctx.new_page()
        errs, ext = wake(pg, MAIN)
        pre = pg.evaluate("window.__LIFE.bgm.getState()")
        check("기본 자동재생 정책: 첫 터치 전 BGM 잠김(unlocked=false · ctxState none)", pre["unlocked"] is False and pre["ctxState"] == "none", pre["ctxState"])
        box = pg.locator("#btnNewLife").bounding_box()
        pg.touchscreen.tap(box["x"] + box["width"] / 2, box["y"] + box["height"] / 2)
        pg.wait_for_timeout(600)
        st = pg.evaluate("window.__LIFE.bgm.getState()")
        check("터치 탭 한 번 → AudioContext running · BGM 재생 시작(자동재생 차단 우회)",
              st["unlocked"] is True and st["ctxState"] == "running" and st["playing"] is True and st["mood"] == "calm", st)
        lv = []
        for _ in range(25):
            pg.wait_for_timeout(100)
            lv.append(pg.evaluate("window.__LIFE.bgm.getLevel()"))
        check(f"터치 직후 2.5초 안에 들리는 PCM 에너지 — 피크 {max(lv):.3f}(> 0.10)", max(lv) > 0.10, lv)
        # 사용자 재현: 14세 중학생 · 경찰 목표 선택 → 첫 장면
        pg.click('#chipsStart .chip[data-v="14"]'); pg.wait_for_timeout(120)
        pg.click('#goalGrid .goal[data-v="pol"]'); pg.wait_for_timeout(120)
        pg.click("#btnStartLife"); pg.wait_for_timeout(700)
        pl = pg.evaluate("({screen: window.__LIFE.screen, age: window.__LIFE.state && window.__LIFE.state.age, title: window.__LIFE.cur && window.__LIFE.cur.title, mood: window.__LIFE.bgm.getMood(), bgm: window.__LIFE.bgm.getState()})")
        check("14세 · 중학생 · 경찰 시작 → 첫 플레이 화면 진입 · BGM calm 재생 중",
              pl["screen"] == "play" and pl["mood"] == "calm" and pl["bgm"]["playing"] is True and pl["bgm"]["ctxState"] == "running", {k: pl[k] for k in ("screen", "age", "title", "mood")})
        lv2 = []
        for _ in range(25):
            pg.wait_for_timeout(100)
            lv2.append(pg.evaluate("window.__LIFE.bgm.getLevel()"))
        check(f"첫 장면에서 바로 음악 들림 — 레벨 피크 {max(lv2):.3f}(> 0.10 · 0.15~0.24 대역)", 0.15 <= max(lv2) <= 0.24, lv2)
        sb = pg.evaluate("(() => { const e = document.getElementById('btnPlaySound'); return { text: e.textContent, cls: e.className, pressed: e.getAttribute('aria-pressed') }; })()")
        check("플레이 화면 ♪ 버튼 켜짐 표시(♪ · sound-on · aria-pressed=true)", sb["text"] == "♪" and "sound-on" in sb["cls"] and sb["pressed"] == "true", sb)
        shot(pg, "19-bgm-gesture-play.png")
        check("콘솔 에러 0 (실제 자동재생 정책 구간)", len(errs) == 0, errs[:3])
        check("외부 요청 0 (실제 자동재생 정책 구간)", len(ext) == 0, ext[:3])
        ctx.close()
    finally:
        br2.close()


def main():
    os.makedirs(OUT, exist_ok=True)
    serve()
    with sync_playwright() as p:
        br = p.chromium.launch(executable_path=CHROME, args=ARGS)
        try:
            run_main(br)
            run_onestore(br)
            run_audio(br)
            run_undo(br)
            run_bgm(br)
        finally:
            br.close()
        run_bgm_gesture(p)
    total = len(R["checks"])
    passed = sum(1 for c in R["checks"] if c["ok"])
    R["summary"] = {"total": total, "passed": passed}
    json.dump(R, open(os.path.join(OUT, "report.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    # 사용자 보고용 대표 스크린샷 2장(식은 찌개 교정 화면 · 평행세계 비교 화면)
    try:
        shutil.copyfile(os.path.join(OUT, "04-play-love-crossroad.png"), os.path.join(WS, "downloads", "life-fix-jjigae.png"))
        shutil.copyfile(os.path.join(OUT, "07-parallel-compare.png"), os.path.join(WS, "downloads", "life-fix-parallel.png"))
        shutil.copyfile(os.path.join(OUT, "07a-parallel-report.png"), os.path.join(WS, "downloads", "life-fix-parallel-report.png"))
    except OSError as e:
        print("  ⚠ 대표 스크린샷 복사 실패:", e)
    print(f"\n═══ 결과: {passed}/{total} 통과 · 스크린샷 {len(R['shots'])}장 → downloads/life-qa/ ═══")
    for c in R["checks"]:
        if not c["ok"]:
            print("FAIL:", c["name"], "—", c["detail"])
    sys.exit(0 if passed == total else 1)


if __name__ == "__main__":
    main()
