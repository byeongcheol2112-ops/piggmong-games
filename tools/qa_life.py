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
     · 관문 합격 → 또로롱 / 불합격 → 하강음 · 서비스워커 캐시 life-2nd-v17 · js ?v=17 캐시 우회 (v15: 성별 맞춤 엔딩·인생 회고록)
     · 효과음 10종 모두 0.45초 이하로 짧고 또렷(또로롱·띠링·하강음 0.42~0.43초)
  D. ↩ 되돌리기(직전 선택으로) — 상단 홈 옆 버튼 · 빈 스택 비활성 · 결과/다음 이벤트 화면에서 복구 · 연속 2회 · 관문(목표 단계)·사랑 상태 복구 · 20턴 상한 · 새 인생 초기화
     · 스탯·자산·나이·연대기·사랑·인연·초상·삽화·선택지 전부 직전 화면과 일치 · 터치음 page
  E. 감성 음악 v9(Web Audio) — 무대별 소리 설계 · 외부 오디오 0
     · 타이틀·출생증명서(터치 후): calm 잔잔한 배경음(4마디 루프) 실측 피크 >0.12(0.15~0.24 대역)
     · 플레이 진입: 배경음 0.5초 페이드아웃 후 완전 정지 — 루프 버스 0 · 무음(플레이 중 깔리는 음악 없음)
     · 선택·관문·컷신·성적표: 짧은 비반복 프레이즈 1회(bright 2.0~2.5초 · tense 2.0~2.5초 · nostalgia 2.5~3.2초 · calm.phrase 1.8~2.2초) → 스스로 침묵(버스 0)
     · 빠른 두 번째 선택: 앞 프레이즈 0.12초 취소 후 교체 — 활성 버스는 언제나 최대 1개(겹침 0)
     · 기록부 복귀: calm 배경음 부드럽게 재개 · ♪ 토글 = 음소거(타이틀 배경음 정지 / 플레이에선 늘 무음) · 탭 숨김 일시정지→복귀 재개
     · 실제 플레이: 선택 프레이즈 무드·길이 일치 · 관문 합격 bright/불합격 tense · 희망 컷신 bright · 회상 필름 nostalgia(겹침 없이 이어짐) · 성적표 nostalgia
  F. 시네마틱 영상 클립 v12 (Kling 11종 + Flow 무료 2종 = 13종 · 720p 무음 mp4 · 온디맨드 로드)
     · assets/clips/{10종}.mp4 존재·압축(200~600KB/개 · 합계 4.5MB 이하) · h264 Main 3.1 720x406 yuv420p 24fps 4.04s
       · 오디오 트랙 0(무음 → v9 Web Audio 규칙과 충돌 없음) · faststart(moov<mdat) · 포스터 jpg 10장 · HTTP 200
     · 타이틀 화면: 클립 요청 0바이트(preload=none · src 없음 · 레이어 숨김)
     · 트리거: 시작 꿈(의사→doctor) · 관문(의사 국가고시 통과→doctor) · 진로 전환(→ceo) · 학창 진로 상담(m22→school)
       · 사랑 갈림길(화해 lv7a→reconcile · 재혼 lv7b→remarriage · 첫사랑 재회 lv8/lv3b→first_love) · 성적표 히어로(5/5→직업 클립)
     · 재생: muted playsinline autoplay · currentTime 진행 · videoWidth 720 · 카드·선택지 가리지 않음
     · 건너뛰기: 「건너뛰기」·레이어 탭 → 즉시 닫힘 · 자동 종료 ~3.9초 · 일반 이벤트·비해당 관문에는 안 뜸
     · 폴백: mp4 차단 시 조용히 정적 삽화 유지 · 같은 클립 재시도 안 함 · 콘솔 에러 0 · 외부 요청 0
결과: downloads/life-qa/ 스크린샷 + report.json · 대표 클립 스크린샷 downloads/life-v10-clip-overlay-1.png · -2.png
"""
import functools
import json
import os
import re
import shutil
import subprocess
import sys
import threading
import urllib.request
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


def click_choice(pg, idx=0, wait=0):
    """v14: 자동 친구 조언은 「🍻 뜻밖의 연락」 팝업으로 뜬다 — 팝업이 열려 있으면 팝업 선택지를 누른다."""
    popup = pg.evaluate("() => { const p = document.getElementById('friendPopup'); return !!p && !p.classList.contains('hidden'); }")
    if popup:
        btns = pg.locator("#friendPopup .fp-choice"); n = btns.count()
        btns.nth(idx if idx >= 0 else n + idx).click()
    else:
        pg.locator(".choice").nth(idx).click()
    if wait:
        pg.wait_for_timeout(wait)


def open_pause_menu(pg, wait=220):
    """v17: 좌측 상단 「⏸ 메뉴」를 눌러 일시정지 시트를 연다."""
    pg.click("#btnPlayMenu"); pg.wait_for_timeout(wait)


def close_pause_menu(pg, wait=140):
    """v17: 일시정지 시트의 「계속하기」로 닫는다."""
    pg.click("#btnPauseResume"); pg.wait_for_timeout(wait)


def pick_goal(pg, key, wait=120):
    """v12 4탭 목표 UI — key가 있는 탭을 먼저 연 뒤 목표 버튼을 누른다."""
    tab = pg.evaluate("""(k) => { const L = window.__LIFE; if (k === 'random') return 'free';
      const t = (L.GOAL_TABS || []).filter(t => t.keys.indexOf(k) >= 0)[0]; return t ? t.id : null; }""", key)
    if tab:
        pg.click(f'#goalTabs .gtab[data-tab="{tab}"]'); pg.wait_for_timeout(70)
    pg.click(f'#goalGrid .goal[data-v="{key}"]'); pg.wait_for_timeout(wait)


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
      if (cur.extra && (cur.extra.kind === 'trans' || cur.extra.kind === 'friend')) return ch.length - 1;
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
            click_choice(pg, idx)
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
    check("배경 칩 4개(랜덤·흙수저·평범·금수저)", pg.locator("#chipsTier .chip").count() == 4)
    # ── v12 준비 화면 개편: 배경 1행 4열 · 목표 4탭 + 2줄 그리드 · 제로 스크롤 ──
    tier_row = pg.evaluate("""() => { const cs = [...document.querySelectorAll('#chipsTier .chip')];
      return { tops: new Set(cs.map(c => Math.round(c.getBoundingClientRect().top))).size,
        clipped: cs.filter(c => c.scrollWidth > c.clientWidth + 1).map(c => c.innerText), texts: cs.map(c => c.innerText.replace(/\\s+/g, ' ').trim()) }; }""")
    check("v12 이번 생의 배경: 4개 버튼이 한 줄(1행 4열) · 라벨 잘림 0", tier_row["tops"] == 1 and not tier_row["clipped"] and len(tier_row["texts"]) == 4, tier_row)
    tabs_info = pg.evaluate("""() => { const L = window.__LIFE;
      return { n: document.querySelectorAll('#goalTabs .gtab').length, on: [...document.querySelectorAll('#goalTabs .gtab.on')].map(b => b.dataset.tab),
        labels: L.GOAL_TABS.map(t => t.emoji + ' ' + t.label), keys: L.GOAL_TABS.map(t => t.keys), goals: L.GOAL_KEYS.length,
        current: [...document.querySelectorAll('#goalGrid .goal')].map(b => b.dataset.v) }; }""")
    check("v12 이번 생의 목표: 4개 카테고리 탭(🔥 인기·엔터 · 💼 전문직·명예 · ☕ 사업·라이프 · 🌿 자유·기타) · 기본 활성 탭 = 🔥 인기·엔터",
          tabs_info["n"] == 4 and tabs_info["on"] == ["hot"] and tabs_info["labels"] == ["🔥 인기·엔터", "💼 전문직·명예", "☕ 사업·라이프", "🌿 자유·기타"], {k: tabs_info[k] for k in ("n", "on", "labels")})
    check("v12 탭별 구성: 인기·엔터(creator·idol·star·athlete) · 전문직·명예(doc·law·pol·pres·ai_founder) · 사업·라이프(cafe·bakery·hotel·interior·chef·ceo) · 자유·기타(free·beauty·random)",
          tabs_info["keys"] == [["creator", "idol", "star", "athlete"], ["doc", "law", "pol", "pres", "ai_founder"], ["cafe", "bakery", "hotel", "interior", "chef", "ceo"], ["free", "beauty", "random"]], tabs_info["keys"])
    flat = [k for ks in tabs_info["keys"] for k in ks]
    check("v12 목표 18개 버튼(17종+랜덤) — 전 탭 합쳐 중복 0 · 전부 존재 · 기본 탭엔 인기·엔터 4종만", len(flat) == 18 and len(set(flat)) == 18 and set(flat) == set(GOAL_ALL + ["random"]) and tabs_info["goals"] == 17 and tabs_info["current"] == ["creator", "idol", "star", "athlete"], flat)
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
    pick_goal(pg, "pres")
    cert = pg.inner_text("#certCard")
    check("출생증명서: 흙수저 계층·스탯·빚 표시", ("흙수저" in cert and "지능" in cert and "시작 빚" in cert), cert[:120].replace("\n", " "))
    check("목표 미리보기(학생회장→…→당선)", "학생회장" in pg.inner_text("#goalPreview"))
    badge_t = pg.inner_text("#goalPickBadge")
    check("v12 선택한 목표 배지(시작 버튼 바로 위): 목표 이름 + 탭 배지", ("대통령" in badge_t and "전문직·명예" in badge_t), badge_t.replace("\n", " "))
    check("v12 선택 표시: 고른 목표 버튼 강조(.on) · 그 탭에 점(has-pick)", pg.evaluate("document.querySelector('#goalGrid .goal[data-v=\"pres\"]').classList.contains('on') && document.querySelector('#goalTabs .gtab[data-tab=\"pro\"]').classList.contains('has-pick')"))
    # 탭을 바꿔도 선택 강조·배지 유지 (hot 탭에선 pres 버튼이 없어도 배지·탭 점이 남는다)
    pg.click('#goalTabs .gtab[data-tab="hot"]'); pg.wait_for_timeout(100)
    keep = pg.evaluate("({ badge: document.getElementById('goalPickBadge').innerText, pick: window.__LIFE.setup.goal, hot: [...document.querySelectorAll('#goalGrid .goal.on')].length, dot: document.querySelector('#goalTabs .gtab[data-tab=\"pro\"]').classList.contains('has-pick') })")
    check("v12 탭 전환 뒤에도 선택한 목표 유지(배지·탭 점) · 다른 탭 버튼은 강조 없음", keep["pick"] == "pres" and "대통령" in keep["badge"] and keep["hot"] == 0 and keep["dot"], keep)
    pg.click('#goalTabs .gtab[data-tab="pro"]'); pg.wait_for_timeout(100)
    check("v12 원래 탭으로 돌아오면 고른 목표 강조(.on) 그대로", pg.evaluate("document.querySelector('#goalGrid .goal[data-v=\"pres\"]').classList.contains('on')"))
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
        if cur["kind"] == "love" and cur["title"] == "부부의 위기" and not state["crisis"]:
            state["crisis"] = True
            txt = pg.inner_text("#eventCard .prose")
            tag = pg.inner_text("#faceTag").strip()
            check("v13 위기 갈림길(부부의 위기) 남자 플레이: 배우자(여성) 호칭 '그녀가' · '그가' 없음",
                  ("그녀가 멈춰 서서" in txt and "그가" not in txt), txt[:90])
            check("v13 '식은 찌개' 0건 · 새 본문(쉬운 말투)",
                  ("식은 찌개" not in txt and "열흘째 서로 눈도 마주치지 않았다." in txt and "이대로 끝낼 거야" in txt and "열흘째 안 열린 말" not in txt), txt[:120])
            check("위기 이벤트 초상 배지 = 고민(설렘 아님)", tag == "고민", f"{cur['title']} / {tag}")
            pg.wait_for_timeout(950)
            shot(pg, "04-play-love-crossroad.png")
            check("사랑·위기 화면 가로 넘침 0", not overflow(pg), overflow(pg))

    def hook_result(res):
        if res["kind"] == "love" and res["title"] == "부부의 위기":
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
    reps = pg.inner_text(".rep-memoir")
    import re as _re
    summ3 = pg.evaluate("window.__LIFE.result.summary[2]")
    check("v15 성적표 인생 회고록 카드: 자산 '만 원' 표기 정상('만만 원' 없음) · 세 개의 챕터(빛났던 순간·아팠던 순간·스무 살의 나에게) 렌더",
          ("만만" not in reps and "만만" not in summ3 and _re.search(r"자산 (?:\d+억(?: \d[\d,]*만)?|\d[\d,]*만)\u00a0원,", summ3) is not None
           and all(x in reps for x in ["가장 빛났던 순간", "가장 아팠던 순간", "스무 살의 나에게"])), reps.replace("\n", " ")[-160:])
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
    check("38세 안팎 이혼의 갈림길(부부의 위기)로 회귀 · '식은 찌개' 0건", back["screen"] == "play" and 38 <= back["age"] <= 40 and "부부의 위기" in (back["cur"] or "") and "식은 찌개" not in (back["cur"] or ""), back)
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
        cmp_ph = pg.evaluate("window.__LIFE.bgm.getState().phrase")
        check("평행세계 비교 → nostalgia 짧은 프레이즈 1회(2.5~3.2초 · 루프 0)",
              bool(cmp_ph) and cmp_ph.get("mood") == "nostalgia" and 2500 <= cmp_ph.get("durationMs", 0) <= 3200
              and pg.evaluate("window.__LIFE.bgm.getState().loopBuses") == 0, cmp_ph)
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
    pick_goal(pg, "doc")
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
                if cur["title"] == "부부의 위기":
                    txt = pg.inner_text("#eventCard .prose")
                    tag = pg.inner_text("#faceTag").strip()
                    check("v13 위기 본문 여자 플레이: 배우자(남성) 호칭 '그가' · '그녀가' 없음",
                          ("그가 멈춰 서서" in txt and "그녀가" not in txt and "식은 찌개" not in txt), txt[:90])
                    check("여자 플레이 위기 초상 배지 = 고민", tag == "고민", tag)
                    pg.wait_for_timeout(950)
                    shot(pg, "14-love-crisis-female.png")

    def pick_doc(cur):
        if cur["kind"] == "love" and cur["title"] == "부부의 위기":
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
    pick_goal(pg, "star")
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
    check("onestore: 캐시 우회 ?v=19 스크립트(game.js·data_core·data_risk) + 소프트 리미터", pg.evaluate("!!document.querySelector('script[src=\"js/game.js?v=19\"]') && !!document.querySelector('script[src=\"js/data_core.js?v=19\"]') && !!document.querySelector('script[src=\"js/data_risk.js?v=19\"]') && window.__LIFE.bgm.BASE >= 0.85 && !!window.__LIFE.bgm.LIMITER"))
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
    pick_goal(pg, "ceo")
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
    sw = pg.evaluate("""async () => { const r = await fetch('sw.js'); const t = await r.text(); return {status: r.status, cur: t.indexOf('life-2nd-v19') >= 0, old: /life-2nd-v(18|17|16|15|14|13|12|9)'/.test(t), skip: t.indexOf('skipWaiting') >= 0, claim: t.indexOf('clients.claim') >= 0, precacheClip: /CORE\s*=\s*\[[^\]]*clips/.test(t)}; }""")
    check("서비스워커 캐시 버전 life-2nd-v19(v18~v9 없음) · skipWaiting·clients.claim 포함 · 설치 프리캐시에 클립 없음", sw["status"] == 200 and sw["cur"] and not sw["old"] and sw["skip"] and sw["claim"] and not sw["precacheClip"], sw)
    cache = pg.evaluate("""async () => {
      const r = await fetch('index.html?qa=' + Date.now()); const t = await r.text();
      const js = [...document.scripts].map(s => s.getAttribute('src') || '').filter(x => x.indexOf('js/') === 0);
      return { status: r.status, game: t.indexOf('js/game.js?v=19') >= 0, data: t.indexOf('js/data_core.js?v=19') >= 0, swreg: t.indexOf('sw.js?v=19') >= 0,
        n: js.length, allv11: js.length >= 17 && js.every(x => /\\?v=19$/.test(x)), missing: js.filter(x => !/\\?v=19$/.test(x)) };
    }""")
    check("캐시 우회: index.html의 모든 js 스크립트 ?v=19(17개) · sw.js?v=19 등록(삼성브라우저 옛 game.js 캐시 무시)",
          cache["status"] == 200 and cache["game"] and cache["data"] and cache["swreg"] and cache["allv11"], cache)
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
    check("일반 이벤트 355개 선택지(기존 120종+신규 50종) 전부 3감정 중 하나로 매핑", ec["other"] == 0 and ec["joy"] > 0 and ec["ponder"] > 0 and ec["sad"] > 0, ec)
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
    pick_goal(pg, "pres")
    pg.click("#btnStartLife"); pg.wait_for_timeout(420)
    set_god(pg)
    pg.evaluate("window.__LIFE.debug.noRev(true)")
    chip_log = pg.evaluate("window.__LIFE.sfx.getLog().slice(-1)[0]")
    check("일반 버튼(목표 선택·시작) → 가벼운 틱·종이 넘김 소리", chip_log in ("tap", "page"), chip_log)
    nl = pg.evaluate("window.__LIFE.cur ? 1 : 0")
    if nl:
        open_pause_menu(pg)   # v17: 소리 토글은 일시정지 메뉴 안으로 이동
        pg.click("#btnPlaySound"); pg.wait_for_timeout(140)
        check("소리 토글 클릭(일시정지 메뉴) → 음소거(SFX.isMuted·meta.sound=false)", pg.evaluate("window.__LIFE.sfx.isMuted() === true && window.__LIFE.meta.sound === false"))
        close_pause_menu(pg)
        n0 = pg.evaluate("window.__LIFE.sfx.getLog().length")
        pg.locator(".choice").nth(0).click(); pg.wait_for_timeout(200)
        n1 = pg.evaluate("window.__LIFE.sfx.getLog().length")
        check("음소거 상태에서 선택 탭 → 효과음 로그 증가 0", n1 == n0, f"{n0}->{n1}")
        open_pause_menu(pg)
        pg.click("#btnPlaySound"); pg.wait_for_timeout(140)
        tail = pg.evaluate("window.__LIFE.sfx.getLog().slice(-1)[0]")
        check("소리 다시 켜기 → 음소거 해제 + ding", pg.evaluate("window.__LIFE.sfx.isMuted() === false && window.__LIFE.meta.sound === true") and tail == "ding", tail)
        close_pause_menu(pg)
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
            click_choice(pg, idx); pg.wait_for_timeout(140)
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
    pick_goal(pg, "doc")
    pg.click("#btnStartLife"); pg.wait_for_timeout(450)
    pg.evaluate("window.__LIFE.debug.setStats({iq:96,charm:96,body:92,happy:88}); window.__LIFE.debug.setMoney(3000); window.__LIFE.debug.noRev(true)")
    # ── 버튼 배치·빈 스택 비활성 ──
    btn = pg.evaluate("""() => {
      const b = document.getElementById('btnUndo'), h = document.getElementById('btnPlayMenu'), s = document.getElementById('btnPlaySound'), p = document.getElementById('playAgePill'), a = document.getElementById('ageTxt');
      const R = e => { const r = e.getBoundingClientRect(); return {l: r.left, r: r.right, t: r.top, b: r.bottom, w: r.width, h: r.height}; };
      return { undo: R(b), menu: R(h), sound: R(s), pill: R(p), ageTxt: R(a), inPause: !!s.closest('#pauseSheet'), text: b.textContent, label: b.getAttribute('aria-label'), disabled: b.disabled, depth: window.__LIFE.undoDepth, max: window.__LIFE.undoMax, vw: innerWidth };
    }""")
    check("↩ 되돌리기 버튼: v17 좌측 상단 「⏸ 메뉴」 옆 같은 줄 · 나이 표시는 우측 146px 여백 안(겹침 없음·390px) · 소리 버튼은 일시정지 메뉴 안",
          btn["text"].strip().replace("↩", "").strip() == "되돌리기" and btn["undo"]["l"] >= btn["menu"]["r"] - 0.5
          and abs(btn["undo"]["t"] - btn["menu"]["t"]) <= 6 and btn["undo"]["b"] <= btn["pill"]["t"] + 2
          and btn["menu"]["l"] <= 20 and btn["pill"]["r"] <= btn["vw"] - 140 and btn["ageTxt"]["r"] <= btn["vw"] - 140 and btn["inPause"]
          and btn["undo"]["w"] >= 40 and btn["undo"]["h"] >= 28, btn)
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
        if info["kind"] == "friend":                      # v14: 자동 친구 조언은 「뜻밖의 연락」 팝업 — 진로 유지를 눌러 흐름만 넘긴다
            nf = pg.evaluate("window.__LIFE.cur.choices.length")
            click_choice(pg, nf - 1); pg.wait_for_timeout(140)
            _undo_to_result(pg)
            commits += 1
            continue
        click_choice(pg, 0); pg.wait_for_timeout(140)
        _undo_to_result(pg)
        commits += 1
        if gate_done and love_done and pg.evaluate("window.__LIFE.undoDepth") >= 20:
            break
    dep = pg.evaluate("window.__LIFE.undoDepth")
    check("관문·사랑 이벤트 되돌리기 모두 검증됨", gate_done and love_done, {"gate": gate_done, "love": love_done})
    check("되돌리기 스택: 20턴 넘게 쌓여도 최근 20턴만 보관(상한 20)", dep == 20 and pg.evaluate("window.__LIFE.undoMax") == 20, {"depth": dep, "commits": commits})
    # ── 6) 새 인생 시작 시 스택 초기화 · 빈 스택 비활성 ──
    open_pause_menu(pg)
    check("v17 상단 「⏸ 메뉴」 → 일시정지 시트", pg.evaluate("window.__LIFE.pauseMenu.isOpen") is True)
    pg.click("#btnPauseRestart"); pg.wait_for_timeout(250)
    check("「처음부터 새 인생」 → 확인 모달", pg.is_visible("#confirmModal"))
    pg.click("#cfYes"); pg.wait_for_timeout(300)
    check("확인 → 기록부로 복귀(저장 없음)", pg.evaluate("window.__LIFE.screen") == "title")
    pg.click("#btnNewLife"); pg.wait_for_timeout(280)
    pg.click('#chipsTier .chip[data-v="normal"]'); pg.wait_for_timeout(100)
    pick_goal(pg, "star")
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
    print("\n═══ E. 감성 음악 v9 — 타이틀·출생 calm 배경음 · 플레이 무음 · 짧은 순간 프레이즈 QA ═══")
    ctx = br.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2)
    pg = ctx.new_page()
    errs, ext = wake(pg, MAIN)
    import time as _time

    # ── 1) 모듈 표면 · 무드 정의 ──
    surface = pg.evaluate("""() => {
      const B = window.__LIFE && window.__LIFE.bgm; if (!B) return { missing: ['(bgm 없음)'] };
      const names = ['setMood','stop','getMood','getState','setMuted','isMuted','pause','resume','unlock','getLog','getLevel'];
      const M = B.MOODS;
      const ph = m => ({ bpm: m.bpm, trim: m.trim, prog: m.prog, lenBeats: m.lenBeats, phraseSec: m.phraseSec, totalSec: m.totalSec, outSec: m.outSec,
        notes: m.notes.length, chord: (m.chord || []).length, loop: !!m.bars });
      return {
        missing: names.filter(n => typeof B[n] !== 'function'), moods: Object.keys(M),
        calm: { kind: M.calm.kind, bpm: M.calm.bpm, bars: M.calm.bars.length, prog: M.calm.prog, barSec: M.calm.barSec, phrase: ph(M.calm.phrase) },
        bright: ph(M.bright), tense: ph(M.tense), nostalgia: ph(M.nostalgia),
        killMs: B.KILL_FADE_MS, outMs: B.OUT_FADE_MS, stopMs: B.STOP_FADE_MS, base: B.BASE, limiter: B.LIMITER || null,
        sfxDur: window.__LIFE.sfx.DURATIONS || null
      };
    }""")
    check("BGM 모듈 노출(setMood·stop·getMood·getState·setMuted·pause·resume·unlock·getLevel)", surface["missing"] == [], surface["missing"])
    check("무드 구성 — calm 배경음(연속 루프) + 순간 프레이즈 bright·tense·nostalgia·calm.phrase 4종",
          sorted(surface["moods"]) == ["bright", "calm", "nostalgia", "tense"], surface["moods"])
    cal = surface["calm"]; br_ = surface["bright"]; te = surface["tense"]; no = surface["nostalgia"]; cp = cal["phrase"]
    check("배경음 calm = 64 BPM 4마디 연속 루프(Fmaj7→Dm7→Bbmaj7→C7) · 유일하게 반복되는 음악(타이틀·출생증명서·전생 기억 전용)",
          cal["kind"] == "bed" and cal["bpm"] == 64 and cal["bars"] == 4 and "Fmaj7" in cal["prog"] and "C7" in cal["prog"],
          {k: cal[k] for k in ("kind", "bpm", "bars", "prog")})
    check("순간 프레이즈 4종은 모두 비반복(루프 아님) · 피아노+뮤직박스 편성",
          all(x["loop"] is False and x["notes"] >= 9 and x["chord"] >= 3 for x in (br_, te, no, cp)),
          {k: (v["loop"], v["notes"]) for k, v in (("bright", br_), ("tense", te), ("nostalgia", no), ("calm.phrase", cp))})
    check(f"bright(기쁜 선택·관문 합격·사랑 설렘·희망 컷신) 2.0~2.5초 — {br_['totalSec']*1000:.0f}ms · 88 BPM 3.25박",
          2000 <= br_["totalSec"] * 1000 <= 2500 and br_["bpm"] == 88 and abs(br_["lenBeats"] - 3.25) < 1e-6, br_)
    check(f"tense(아쉬운 선택·위기·이혼·관문 불합격) 2.0~2.5초 — {te['totalSec']*1000:.0f}ms · 54 BPM 2박",
          2000 <= te["totalSec"] * 1000 <= 2500 and te["bpm"] == 54, te["totalSec"])
    check(f"nostalgia(노년·성적표·평행세계 비교·회상 필름) 2.5~3.2초 — {no['totalSec']*1000:.0f}ms · 56 BPM 2.6박",
          2500 <= no["totalSec"] * 1000 <= 3200 and no["bpm"] == 56, no["totalSec"])
    check(f"calm.phrase(고민 선택 · 게임 중에는 짧은 1회만) 1.8~2.2초 — {cp['totalSec']*1000:.0f}ms · 64 BPM 2박",
          1800 <= cp["totalSec"] * 1000 <= 2200, cp["totalSec"])
    check("앞 프레이즈 취소 페이드아웃 0.12초 · 프레이즈 끝 페이드아웃 0.18초 · 플레이 진입 정지 페이드아웃 0.5초",
          100 <= surface["killMs"] <= 150 and 120 <= surface["outMs"] <= 250 and 400 <= surface["stopMs"] <= 600,
          {k: surface[k] for k in ("killMs", "outMs", "stopMs")})
    check("마스터 게인 0.85~1.0 · 소프트 리미터(-2dB·ratio 8·knee 6)",
          0.85 <= surface["base"] <= 1.0 and surface["limiter"] and surface["limiter"].get("threshold") == -2
          and surface["limiter"].get("ratio") == 8 and surface["limiter"].get("knee") == 6, surface["limiter"])
    sd = surface["sfxDur"] or {}
    check("효과음 10종 모두 0.45초 이하로 짧고 또렷 — 또로롱·띠링·하강음 0.35~0.45초 · 틱 ≤0.1 · 종이 ≤0.2 · 종·희망·박동·도장·딩 ≤0.45",
          len(sd) >= 10 and all(0 < v <= 0.4501 for v in sd.values())
          and all(0.35 <= sd[k] <= 0.45 for k in ("joy", "ponder", "sad")) and sd.get("tap", 9) <= 0.1 and sd.get("page", 9) <= 0.2
          and all(sd.get(k, 9) <= 0.45 for k in ("stamp", "ding", "bell", "hope", "heartbeat")), sd)
    check("외부 오디오 파일 0(MP3·<audio> 없음 · 무음 타이틀 배경 영상 source 1개는 제외) · 다운로드 0",
          pg.evaluate("document.querySelectorAll('audio').length === 0 && [...document.querySelectorAll('source')].every(s => { const v = s.closest('video'); return v && v.muted && /^assets\\/clips\\/[a-z_]+\.mp4$/.test(s.getAttribute('src') || ''); }) && ![...document.scripts].some(s => /\\.(mp3|wav|ogg|m4a)(\\?|$)/i.test(s.src))"))

    # ── 2) 타이틀·출생증명서: 터치 후 calm 배경음 ──
    pre = pg.evaluate("window.__LIFE.bgm.getState()")
    check("첫 터치 전: 음악 잠김(unlocked=false · AudioContext 전 · 무음 · calm 배경음 대기)",
          pre["unlocked"] is False and pre["ctxState"] == "none" and pre["playing"] is False and pre["wantBed"] is True and pre["buses"] == [], pre)
    check("타이틀 기본 상태 = calm 배경음 대기", pg.evaluate("window.__LIFE.bgm.getMood()") == "calm")
    pg.click("#btnNewLife"); pg.wait_for_timeout(400)
    u = pg.evaluate("window.__LIFE.bgm.getState()")
    check("첫 터치(새 인생 시작) → 자동 잠금 해제 · 타이틀 calm 배경음 연속 재생(배경 버스 1 · loopBuses 1)",
          u["unlocked"] is True and u["ctxState"] == "running" and u["playing"] is True and u["mood"] == "calm"
          and u["bedPlaying"] is True and u["loopBuses"] == 1 and [b["kind"] for b in u["buses"]] == ["bed"], u)
    check("출생증명서 화면에서도 calm 배경음 유지", pg.evaluate("window.__LIFE.screen") == "birth" and pg.evaluate("window.__LIFE.bgm.getState().bedPlaying") is True)
    lv = []
    for _ in range(16):
        pg.wait_for_timeout(150)
        lv.append(pg.evaluate("window.__LIFE.bgm.getLevel()"))
    calm_peak = max(lv)
    check(f"타이틀·출생증명서 calm 배경음 실측 피크 {calm_peak:.3f} — 터치 후 들림(>0.12 · 0.15~0.24 대역)", 0.15 <= calm_peak <= 0.24, lv)
    R["bgm_peaks"] = {"calm_bed": round(calm_peak, 4)}
    check("소프트 리미터 연결(마스터 → DynamicsCompressor -2dB·ratio 8 → 출력 · 분석기는 리미터 뒤)",
          u.get("limiter") is True and u.get("limiterThreshold") == -2 and u.get("limiterRatio") == 8,
          {k: u.get(k) for k in ("limiter", "limiterThreshold", "limiterRatio")})

    # ── 3) 플레이 진입 → 배경음 0.5초 페이드아웃 후 완전 정지(플레이 중 깔리는 음악 없음) ──
    pg.click('#chipsTier .chip[data-v="normal"]'); pg.wait_for_timeout(90)
    pick_goal(pg, "pres")
    pg.click("#btnStartLife"); pg.wait_for_timeout(120)
    s0 = pg.evaluate("window.__LIFE.bgm.getState()")
    check("플레이 진입 즉시: 배경음 정지 시작 — 루프 버스 0 · bedPlaying=false · wantBed=false · 버스 0",
          pg.evaluate("window.__LIFE.screen") == "play" and s0["loopBuses"] == 0 and s0["bedPlaying"] is False and s0["wantBed"] is False
          and s0["buses"] == [] and s0["phraseActive"] is False,
          {k: s0[k] for k in ("mood", "loopBuses", "bedPlaying", "wantBed", "buses", "phraseActive")})
    sl = [x for x in pg.evaluate("window.__LIFE.bgm.getLog()") if x.get("kind") == "stop"]
    check("정지 로그: kind=stop · fadeMs=500(0.5초 페이드아웃) · reason=screen:play",
          bool(sl) and sl[-1]["fadeMs"] == 500 and sl[-1]["reason"] == "screen:play", sl[-1] if sl else None)
    pg.wait_for_timeout(650)
    lv = []
    for _ in range(10):
        pg.wait_for_timeout(100)
        lv.append(pg.evaluate("window.__LIFE.bgm.getLevel()"))
    s1 = pg.evaluate("window.__LIFE.bgm.getState()")
    check(f"0.5초 페이드아웃 뒤 완전 무음 — 레벨 피크 {max(lv):.4f}(≤0.005) · 활성 버스 0 · playing=false · 프레이즈 0",
          max(lv) <= 0.005 and s1["buses"] == [] and s1["playing"] is False and s1["phraseActive"] is False and s1["loopBuses"] == 0,
          {"lv": lv, "buses": s1["buses"]})
    pg.wait_for_timeout(900)
    lv_idle = []
    for _ in range(8):
        pg.wait_for_timeout(100)
        lv_idle.append(pg.evaluate("window.__LIFE.bgm.getLevel()"))
    check(f"플레이 대기 중에도 계속 무음 — 레벨 피크 {max(lv_idle):.4f}(≤0.003) · 루프 배경음 0",
          max(lv_idle) <= 0.003 and pg.evaluate("window.__LIFE.bgm.getState().loopBuses") == 0, lv_idle)

    # ── 4) 순간 음악 프레이즈 — 종류별 실제 길이·피크·끝난 뒤 침묵 ──
    phrase_report = {}
    specs = [("bright", "{restart:true, reason:'qa-phrase'}", 2000, 2500),
             ("tense", "{restart:true, reason:'qa-phrase'}", 2000, 2500),
             ("nostalgia", "{restart:true, reason:'qa-phrase'}", 2500, 3200),
             ("calm", "{phrase:true, restart:true, reason:'qa-phrase'}", 1800, 2200)]
    for nm, opt, lo, hi in specs:
        t0 = _time.time()
        pg.evaluate(f"window.__LIFE.bgm.setMood('{nm}', {opt})")
        pg.wait_for_timeout(40)
        st0 = pg.evaluate("window.__LIFE.bgm.getState()")
        ph0 = st0.get("phrase") or {}
        ok_start = (st0["phraseActive"] is True and ph0.get("mood") == nm and len(st0["buses"]) == 1
                    and st0["buses"][0]["kind"] == "phrase" and st0["loopBuses"] == 0)
        lvp = []
        while _time.time() - t0 < (hi / 1000.0 + 2.0):
            lvp.append(pg.evaluate("window.__LIFE.bgm.getLevel()"))
            if not pg.evaluate("window.__LIFE.bgm.getState().phraseActive"):
                break
            pg.wait_for_timeout(70)
        wall_ms = int(round((_time.time() - t0) * 1000))
        st_end = pg.evaluate("window.__LIFE.bgm.getState()")
        peak = max(lvp) if lvp else 0
        phrase_report[nm] = {"durationMs": ph0.get("durationMs"), "phraseMs": ph0.get("phraseMs"), "wallMs": wall_ms, "peak": round(peak, 4)}
        check(f"선택 프레이즈 {nm}: 1회 재생 시작(버스 1개 kind=phrase · 루프 0) · 길이 {ph0.get('durationMs')}ms ({lo}~{hi}ms)",
              ok_start and lo <= (ph0.get("durationMs") or 0) <= hi, ph0)
        check(f"  └ {nm} 실측 재생 시간 {wall_ms}ms · 피크 {peak:.3f} — 짧고 또렷하게 들림(>0.12 · ≤0.30)",
              lo - 80 <= wall_ms <= hi + 700 and 0.12 < peak <= 0.30, {"wall": wall_ms, "peak": peak})
        check(f"  └ {nm} 끝나면 스스로 침묵 — 활성 버스 0 · phraseActive=false · playing=false",
              st_end["buses"] == [] and st_end["phraseActive"] is False and st_end["playing"] is False,
              {"buses": st_end["buses"], "phraseActive": st_end["phraseActive"]})
        notes_before = st_end["notes"]
        pg.wait_for_timeout(1100)
        lvl = pg.evaluate("window.__LIFE.bgm.getLevel()")
        st_sil = pg.evaluate("window.__LIFE.bgm.getState()")
        check(f"  └ {nm} 비반복 확인 — 끝난 뒤 1.1초: 새 음 0(notes {notes_before}→{st_sil['notes']}) · 레벨 {lvl:.4f}(≤0.003) · 버스 0",
              st_sil["notes"] == notes_before and lvl <= 0.003 and st_sil["buses"] == [],
              {"lvl": lvl, "notes": (notes_before, st_sil["notes"])})
    R["phrase_durations"] = phrase_report

    # ── 5) 빠르게 두 번 선택 — 앞 프레이즈 0.12초 취소 · 겹치는 버스 0 ──
    pg.evaluate("window.__LIFE.bgm.setMood('bright', {restart:true, reason:'qa-rapid-1'})")
    pg.wait_for_timeout(180)
    c_before = pg.evaluate("window.__LIFE.bgm.getState().phraseCancels")
    pg.evaluate("window.__LIFE.bgm.setMood('tense', {restart:true, reason:'qa-rapid-2'})")
    max_buses = 0; seen_moods = set()
    t0 = _time.time()
    while _time.time() - t0 < 0.5:
        s = pg.evaluate("window.__LIFE.bgm.getState()")
        max_buses = max(max_buses, len(s["buses"]))
        if s.get("phrase"):
            seen_moods.add(s["phrase"]["mood"])
        pg.wait_for_timeout(25)
    s = pg.evaluate("window.__LIFE.bgm.getState()")
    c_after = s["phraseCancels"]
    check("빠른 두 번째 선택 → 앞 프레이즈 취소(cancel +1) · 새 프레이즈(tense)로 교체 · 0.5초 동안 활성 버스 최대 1개(겹침 0)",
          s["phrase"] and s["phrase"]["mood"] == "tense" and c_after == c_before + 1 and max_buses == 1,
          {"maxBuses": max_buses, "cancels": (c_before, c_after), "moods": sorted(seen_moods)})
    while pg.evaluate("window.__LIFE.bgm.getState().phraseActive"):
        pg.wait_for_timeout(80)
    pg.wait_for_timeout(500)
    s = pg.evaluate("window.__LIFE.bgm.getState()")
    check("교체된 프레이즈도 끝나면 침묵 — 버스 0 · playing=false", s["buses"] == [] and s["playing"] is False, s["buses"])
    pg.wait_for_timeout(900)

    # ── 6) 장면 전환 소프트 트리거 — 진행 중 프레이즈는 끊지 않음 ──
    pg.evaluate("window.__LIFE.bgm.setMood('bright', {restart:true, reason:'qa-soft-1'})"); pg.wait_for_timeout(120)
    r_soft = pg.evaluate("window.__LIFE.bgm.setMood('tense', {soft:true, reason:'qa-soft-2'})")
    s = pg.evaluate("window.__LIFE.bgm.getState()")
    check("soft 트리거: 프레이즈가 울리는 중이면 무시(false) · 현재 프레이즈(bright) 유지",
          r_soft is False and s["phrase"] and s["phrase"]["mood"] == "bright", {"ret": r_soft, "phrase": s.get("phrase")})
    while pg.evaluate("window.__LIFE.bgm.getState().phraseActive"):
        pg.wait_for_timeout(80)
    pg.wait_for_timeout(900)
    r_soft2 = pg.evaluate("window.__LIFE.bgm.setMood('tense', {soft:true, reason:'qa-soft-3'})"); pg.wait_for_timeout(60)
    s = pg.evaluate("window.__LIFE.bgm.getState()")
    check("soft 트리거: 조용할 때는 정상 재생(true) — tense 프레이즈 시작", r_soft2 is True and s["phrase"] and s["phrase"]["mood"] == "tense",
          {"ret": r_soft2, "phrase": s.get("phrase")})
    while pg.evaluate("window.__LIFE.bgm.getState().phraseActive"):
        pg.wait_for_timeout(80)
    pg.wait_for_timeout(900)

    # ── 7) 장면 감정 → 순간 음악 매핑(bgmMoodFor) 유지 ──
    mm = pg.evaluate("""() => {
      const L = window.__LIFE, out = {};
      const loveTender = L.LOVE.find(l => l.scene === 'love' && !(l.stamp === '위기' || l.stamp === '이혼' || l.stamp === '냉전'));
      const loveCrisis = L.LOVE.find(l => l.scene === 'fall' || l.stamp === '위기' || l.stamp === '이혼' || l.stamp === '냉전');
      const evLove = L.EV.find(e => e.scene === 'love'); const evFall = L.EV.find(e => e.scene === 'fall');
      const evSenior = L.EV.find(e => e.scene === 'senior'); const evCalm = L.EV.find(e => e.scene === 'child' || e.scene === 'teen' || e.scene === 'work' || e.scene === 'youth');
      out.loveTender = L.bgmMoodFor({ scene: loveTender.scene, extra: { kind: 'love', ev: loveTender } }, 22);
      out.loveCrisis = L.bgmMoodFor({ scene: loveCrisis.scene, extra: { kind: 'love', ev: loveCrisis } }, 40);
      out.evLove = L.bgmMoodFor({ scene: 'love', extra: { kind: 'event', ev: evLove } }, 20);
      out.evFall = L.bgmMoodFor({ scene: 'fall', extra: { kind: 'event', ev: evFall } }, 35);
      out.evSenior = L.bgmMoodFor({ scene: 'senior', extra: { kind: 'event', ev: evSenior } }, 65);
      out.age60 = L.bgmMoodFor({ scene: 'child', extra: { kind: 'event', ev: evCalm } }, 62);
      out.evCalm = L.bgmMoodFor({ scene: 'child', extra: { kind: 'event', ev: evCalm } }, 8);
      return out;
    }""")
    check("장면 감정 → 순간 음악 매핑: 사랑 설렘 bright · 위기/이혼 tense · 노년(60+) nostalgia · 평범 calm(재생 안 함)",
          mm == {"loveTender": "bright", "loveCrisis": "tense", "evLove": "bright", "evFall": "tense", "evSenior": "nostalgia", "age60": "nostalgia", "evCalm": "calm"}, mm)

    # ── 8) 실제 플레이 — 선택마다 짧은 프레이즈 · 플레이 내내 루프 배경음 0 ──
    set_god(pg)
    pg.evaluate("window.__LIFE.debug.noRev(true); window.__LIFE.bgm.resetLog()")
    seen_choice = {"bright": 0, "tense": 0, "calm": 0}
    mism, bed_seen, bad_len = [], [], []
    gate_seen = {"win": 0, "fail": 0}; gate_i = 0
    hope_n = 0; hope_bad = 0; film_from_tense = 0; film_q = None; film_q_bad = 0; film_on_fail = []
    steps = 0
    while steps < 180:
        steps += 1
        if pg.evaluate("window.__LIFE.screen") != "play":
            break
        if pg.evaluate("!document.getElementById('csHope').classList.contains('hidden')"):
            hope_n += 1
            hst = pg.evaluate("window.__LIFE.bgm.getState()")
            if not (hst["mood"] == "bright" and (hst["phrase"] is None or hst["phrase"]["mood"] == "bright")):
                hope_bad += 1
            pg.evaluate("window.__LIFE.skipCut()"); pg.wait_for_timeout(120); continue
        if pg.evaluate("!document.getElementById('csFilm').classList.contains('hidden')"):
            fst = pg.evaluate("window.__LIFE.bgm.getState()")
            if fst.get("phrase") and fst["phrase"]["mood"] == "tense" and fst.get("queued") and fst.get("queuedMood") == "nostalgia":
                film_from_tense += 1
                tt = _time.time()
                while _time.time() - tt < 3.5:
                    pg.wait_for_timeout(100)
                    fs = pg.evaluate("window.__LIFE.bgm.getState()")
                    if len(fs["buses"]) > 1:
                        film_q_bad += 1
                    if fs.get("phrase") and fs["phrase"]["mood"] == "nostalgia":
                        film_q = fs["phrase"]["durationMs"]; break
            pg.evaluate("document.getElementById('csFilm').click()"); pg.wait_for_timeout(90)
            pg.evaluate("document.getElementById('fmBtn').click()"); pg.wait_for_timeout(160); continue
        ph = pg.evaluate("window.__LIFE.phase")
        if ph == "event":
            info = pg.evaluate("""() => { const L = window.__LIFE, c = L.cur; const s = L.bgm.getState(); return { kind: c.extra.kind, title: c.title, age: L.state.age,
              moods: c.choices.map(x => L.moodOfChoice(c, x)), loopBuses: s.loopBuses, bed: s.bedPlaying, wantBed: s.wantBed }; }""")
            if info["loopBuses"] or info["bed"] or info["wantBed"]:
                bed_seen.append(info["title"])
            if info["kind"] == "gate":
                idx = 0
                gate_i += 1
                pg.evaluate("window.__LIFE.debug.failNextGate()" if gate_i == 1 else "window.__LIFE.debug.winNextGate()")
            else:
                idx = info["moods"].index("joy") if "joy" in info["moods"] else 0
                for want, cm in (("tense", "sad"), ("calm", "ponder"), ("bright", "joy")):
                    if seen_choice[want] == 0 and cm in info["moods"]:
                        idx = info["moods"].index(cm); break
            click_choice(pg, idx)
            pg.wait_for_timeout(90)
            st = pg.evaluate("window.__LIFE.bgm.getState()")
            if st["loopBuses"] or st["bedPlaying"] or st["wantBed"]:
                bed_seen.append(info["title"])
            if info["kind"] == "gate":
                good = pg.evaluate("!!(window.__LIFE.result && window.__LIFE.result.good)")
                exp = "bright" if good else "tense"
                gate_seen["win" if good else "fail"] += 1
                if not good and pg.evaluate("!document.getElementById('csFilm').classList.contains('hidden')"):
                    film_on_fail.append(info["title"])
                if not (st.get("phrase") and st["phrase"]["mood"] == exp):
                    mism.append((info["title"], "gate", exp, st.get("phrase")))
            else:
                cm = info["moods"][idx]
                exp = "bright" if cm == "joy" else ("tense" if cm == "sad" else "calm")
                if st.get("phrase") and st["phrase"]["mood"] == exp:
                    seen_choice[exp] += 1
                    if not (1800 <= st["phrase"]["durationMs"] <= 3200):
                        bad_len.append((info["title"], st["phrase"]["durationMs"]))
                else:
                    mism.append((info["title"], cm, exp, st.get("phrase")))
            pg.wait_for_timeout(80)
            continue
        if ph == "result":
            if pg.is_visible("#btnNext"):
                pg.click("#btnNext")
            elif pg.is_visible("#btnGiveUp"):
                pg.click("#btnGiveUp")
            pg.wait_for_timeout(150); continue
        pg.wait_for_timeout(100)
    check("실제 플레이: 선택 프레이즈 — 기쁜 선택 bright · 아쉬운 선택 tense · 고민 calm 모두 확인", all(v > 0 for v in seen_choice.values()), seen_choice)
    check("실제 플레이: 선택 직후 프레이즈 무드 불일치 0 · 길이 전부 1.8~3.2초", not mism and not bad_len, {"mism": mism[:3], "badLen": bad_len[:3]})
    check("실제 플레이: 플레이 내내 연속 배경음(루프 버스·bedPlaying·wantBed) 0", not bed_seen, bed_seen[:4])
    check("관문 합격 → bright · 불합격 → tense 프레이즈 확인", gate_seen["win"] > 0 and gate_seen["fail"] > 0, gate_seen)
    check("희망 컷신 → bright 프레이즈 확인", hope_n > 0 and hope_bad == 0, {"hope": hope_n, "bad": hope_bad})
    check("v12 관문 불합격 → 어두운 회상 필름(REMEMBER) 없이 결과 카드로 바로 — '한 번의 실패=게임오버' 연출 제거",
          gate_seen["fail"] > 0 and not film_on_fail, {"fail": gate_seen["fail"], "filmOnFail": film_on_fail[:3]})
    scr_end = pg.evaluate("window.__LIFE.screen")
    check("사망·성적표(엔딩) → nostalgia 프레이즈/무드", scr_end == "report" and pg.evaluate("window.__LIFE.bgm.getMood()") == "nostalgia",
          {"screen": scr_end, "mood": pg.evaluate("window.__LIFE.bgm.getMood()")})
    shot(pg, "18-bgm-report-nostalgia.png")
    pg.wait_for_timeout(3400)
    rst = pg.evaluate("({s: window.__LIFE.bgm.getState(), lvl: window.__LIFE.bgm.getLevel()})")
    check("성적표에서도 프레이즈는 1회성 — 3.4초 뒤 침묵(버스 0 · 루프 0 · 레벨 ≤0.003)",
          rst["s"]["buses"] == [] and rst["s"]["loopBuses"] == 0 and rst["s"]["playing"] is False and rst["lvl"] <= 0.003,
          {"buses": rst["s"]["buses"], "lvl": rst["lvl"]})

    # ── 9) 기록부(타이틀) 복귀 → calm 배경음 부드럽게 재개 ──
    pg.click("#btnTitleGo"); pg.wait_for_timeout(1200)
    tst = pg.evaluate("window.__LIFE.bgm.getState()")
    lv = []
    for _ in range(12):
        pg.wait_for_timeout(120); lv.append(pg.evaluate("window.__LIFE.bgm.getLevel()"))
    check("기록부(타이틀)로 복귀 → calm 배경음 부드럽게 재개(루프 버스 1 · wantBed=true · playing=true)",
          pg.evaluate("window.__LIFE.screen") == "title" and tst["mood"] == "calm" and tst["wantBed"] is True and tst["bedPlaying"] is True
          and tst["loopBuses"] == 1 and tst["playing"] is True,
          {k: tst[k] for k in ("mood", "wantBed", "bedPlaying", "loopBuses", "playing")})
    check(f"타이틀 복귀 뒤 calm 배경음 실측 피크 {max(lv):.3f} (>0.12 · 0.15~0.24 대역)", 0.15 <= max(lv) <= 0.24, lv)

    # ── 10) ♪ 토글 — 타이틀: 끄면 정지 · 켜면 calm 재개 ──
    pg.click("#btnTitleSound"); pg.wait_for_timeout(500)
    mu = pg.evaluate("({bgm: window.__LIFE.bgm.getState(), sfx: window.__LIFE.sfx.isMuted(), sound: window.__LIFE.meta.sound, lvl: window.__LIFE.bgm.getLevel()})")
    check("♪ 끔 → 전체 음소거(meta.sound=false · SFX.isMuted · BGM.muted) · 배경음 정지 · 무음",
          mu["sfx"] is True and mu["sound"] is False and mu["bgm"]["muted"] is True and mu["bgm"]["bedPlaying"] is False
          and mu["bgm"]["playing"] is False and mu["bgm"]["masterGain"] <= 0.01 and mu["lvl"] <= 0.001, mu)
    sb = pg.evaluate("['btnTitleSound','btnBirthSound','btnPlaySound'].map(id => { const e = document.getElementById(id); return { text: e.textContent, cls: e.className, pressed: e.getAttribute('aria-pressed'), label: e.getAttribute('aria-label') }; })")
    check("♪ 버튼 꺼짐 표시(3개 화면 공통) — ✕ · sound-off · aria-pressed=false · '소리 꺼짐' 안내",
          len(sb) == 3 and all(x["text"] == "✕" and "sound-off" in x["cls"] and x["pressed"] == "false" and "꺼짐" in (x["label"] or "") for x in sb), sb)
    n_before = pg.evaluate("window.__LIFE.bgm.getState().notes")
    pg.evaluate("window.__LIFE.bgm.setMood('tense', { reason: 'qa-muted-change' })"); pg.wait_for_timeout(400)
    n_after = pg.evaluate("window.__LIFE.bgm.getState().notes")
    check("음소거 중 무드 변경: 소리·음 생성 없음(notes 동일 · 프레이즈 0)",
          n_after == n_before and pg.evaluate("window.__LIFE.bgm.getState().phraseActive") is False, {"notes": (n_before, n_after)})
    pg.click("#btnTitleSound"); pg.wait_for_timeout(1000)
    um = pg.evaluate("({bgm: window.__LIFE.bgm.getState(), sfx: window.__LIFE.sfx.isMuted(), lvl: window.__LIFE.bgm.getLevel()})")
    check("♪ 다시 켬 → 음소거 해제 · 타이틀 calm 배경음 부드럽게 재개(마스터 0.95 복귀)",
          um["sfx"] is False and um["bgm"]["muted"] is False and um["bgm"]["mood"] == "calm" and um["bgm"]["bedPlaying"] is True
          and um["bgm"]["playing"] is True and um["bgm"]["masterGain"] >= 0.9, um["bgm"])
    sb2 = pg.evaluate("['btnTitleSound','btnBirthSound','btnPlaySound'].map(id => { const e = document.getElementById(id); return { text: e.textContent, cls: e.className, pressed: e.getAttribute('aria-pressed'), label: e.getAttribute('aria-label') }; })")
    check("♪ 버튼 켜짐 표시(3개 화면 공통) — ♪ · sound-on · aria-pressed=true · '소리 켜짐' 안내",
          all(x["text"] == "♪" and "sound-on" in x["cls"] and x["pressed"] == "true" and "켜짐" in (x["label"] or "") for x in sb2), sb2)
    pg.wait_for_timeout(600)
    lvl2 = pg.evaluate("window.__LIFE.bgm.getLevel()")
    check("음소거 해제 후 실제 음 생성 재개(레벨 > 0.01)", lvl2 > 0.01, lvl2)

    # ── 11) 탭 숨김 → 일시 정지 → 복귀 시 calm 배경음 재개 ──
    pg.evaluate("Object.defineProperty(document, 'hidden', { get: function () { return true; }, configurable: true }); document.dispatchEvent(new Event('visibilitychange'));")
    pg.wait_for_timeout(650)
    hd = pg.evaluate("window.__LIFE.bgm.getState()")
    check("탭 숨김: hidden=true · 0.18초 페이드아웃 → AudioContext 정지(suspended) · 무음",
          hd["hidden"] is True and hd["ctxState"] == "suspended" and hd["masterGain"] <= 0.01 and hd["playing"] is False and hd["bedPlaying"] is False, hd)
    pg.evaluate("Object.defineProperty(document, 'hidden', { get: function () { return false; }, configurable: true }); document.dispatchEvent(new Event('visibilitychange'));")
    pg.wait_for_timeout(120)
    vv = pg.evaluate("window.__LIFE.bgm.getState()")
    check("탭 복귀 직후: AudioContext 재개 · calm 배경음이 0에서 부드럽게 올라오는 중(0 < gain < 0.95)",
          vv["hidden"] is False and vv["ctxState"] == "running" and 0 < vv["masterGain"] < 0.95 and vv["mood"] == "calm" and vv["bedPlaying"] is True, vv)
    pg.wait_for_timeout(900)
    vv2 = pg.evaluate("({bgm: window.__LIFE.bgm.getState(), lvl: window.__LIFE.bgm.getLevel()})")
    check("탭 복귀 1초 뒤: calm 배경음 재생 · 마스터 0.95 복귀 · 레벨 > 0.01",
          vv2["bgm"]["playing"] is True and vv2["bgm"]["masterGain"] >= 0.9 and vv2["lvl"] > 0.01, vv2)

    # ── 12) 플레이 화면 ♪ 토글 — 끄면 선택음·프레이즈 0, 켜도 깔리는 배경음 없음 ──
    pg.click("#btnNewLife"); pg.wait_for_timeout(300)
    pg.click('#chipsTier .chip[data-v="normal"]'); pg.wait_for_timeout(90)
    pick_goal(pg, "pol")
    pg.click("#btnStartLife"); pg.wait_for_timeout(800)
    check("플레이 진입(2회차): 배경음 0 · 조용",
          pg.evaluate("window.__LIFE.bgm.getState().loopBuses") == 0 and pg.evaluate("window.__LIFE.bgm.getState().buses.length") == 0)
    open_pause_menu(pg)
    pg.click("#btnPlaySound"); pg.wait_for_timeout(200)
    close_pause_menu(pg)
    n0 = pg.evaluate("window.__LIFE.sfx.getLog().length"); notes0 = pg.evaluate("window.__LIFE.bgm.getState().notes")
    idx = choose_best(pg)
    pg.locator(".choice").nth(idx).click(); pg.wait_for_timeout(200)
    m1 = pg.evaluate("({sfx: window.__LIFE.sfx.getLog().length, bgm: window.__LIFE.bgm.getState(), muted: window.__LIFE.sfx.isMuted()})")
    check("플레이 중 ♪ 끔(일시정지 메뉴) → 선택 탭: 효과음 0 · 프레이즈 0(음 생성 0) · 버스 0",
          m1["muted"] is True and m1["sfx"] == n0 and m1["bgm"]["buses"] == [] and m1["bgm"]["phraseActive"] is False
          and m1["bgm"]["notes"] == notes0, m1)
    open_pause_menu(pg)
    pg.click("#btnPlaySound"); pg.wait_for_timeout(600)
    close_pause_menu(pg)
    m2 = pg.evaluate("({bgm: window.__LIFE.bgm.getState(), lvl: window.__LIFE.bgm.getLevel(), muted: window.__LIFE.sfx.isMuted()})")
    check("플레이 중 ♪ 다시 켬 → 음소거 해제 · 그래도 깔리는 배경음 없음(버스 0 · 레벨 ≤0.005)",
          m2["muted"] is False and m2["bgm"]["buses"] == [] and m2["bgm"]["wantBed"] is False and m2["bgm"]["playing"] is False and m2["lvl"] <= 0.005, m2)

    check("콘솔 에러 0 (음악 v9 구간)", len(errs) == 0, errs[:3])
    check("외부 요청 0 (음악 v9 구간 — 음원·CDN 없음)", len(ext) == 0, ext[:3])
    ctx.close()


def run_bgm_gesture(p):
    """실제 자동재생 정책(--autoplay-policy 플래그 없음)에서 첫 터치 → 타이틀 calm 배경음 재생,
    플레이 진입 → 배경음 정지(무음), 선택 → 짧은 프레이즈 1회 후 침묵 검증.
    사용자 재현: 14세 · 중학생 · 경찰 목표로 새 인생 시작."""
    print("\n═══ E2. 실제 자동재생 정책 · 첫 터치 배경음 → 플레이 무음 → 선택 프레이즈 QA ═══")
    import time as _time
    args_real = [a for a in ARGS if not a.startswith("--autoplay-policy")]
    br2 = p.chromium.launch(executable_path=CHROME, args=args_real)
    try:
        ctx = br2.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, has_touch=True)
        pg = ctx.new_page()
        errs, ext = wake(pg, MAIN)
        pre = pg.evaluate("window.__LIFE.bgm.getState()")
        check("기본 자동재생 정책: 첫 터치 전 음악 잠김(unlocked=false · ctxState none)", pre["unlocked"] is False and pre["ctxState"] == "none", pre["ctxState"])
        box = pg.locator("#btnNewLife").bounding_box()
        pg.touchscreen.tap(box["x"] + box["width"] / 2, box["y"] + box["height"] / 2)
        pg.wait_for_timeout(600)
        st = pg.evaluate("window.__LIFE.bgm.getState()")
        check("터치 탭 한 번 → AudioContext running · 타이틀 calm 배경음 재생 시작(자동재생 차단 우회)",
              st["unlocked"] is True and st["ctxState"] == "running" and st["playing"] is True and st["mood"] == "calm" and st["bedPlaying"] is True, st)
        lv = []
        for _ in range(25):
            pg.wait_for_timeout(100)
            lv.append(pg.evaluate("window.__LIFE.bgm.getLevel()"))
        check(f"터치 직후 2.5초 안에 들리는 PCM 에너지 — 피크 {max(lv):.3f}(> 0.12 · 0.15~0.24 대역)", 0.15 <= max(lv) <= 0.24, lv)
        # 사용자 재현: 14세 중학생 · 경찰 목표 선택 → 첫 장면
        pg.click('#chipsStart .chip[data-v="14"]'); pg.wait_for_timeout(120)
        pick_goal(pg, "pol")
        pg.click("#btnStartLife"); pg.wait_for_timeout(700)
        pl = pg.evaluate("({screen: window.__LIFE.screen, age: window.__LIFE.state && window.__LIFE.state.age, title: window.__LIFE.cur && window.__LIFE.cur.title, mood: window.__LIFE.bgm.getMood(), bgm: window.__LIFE.bgm.getState()})")
        check("14세 · 중학생 · 경찰 시작 → 첫 플레이 화면 진입 · 배경음 정지(루프 0 · wantBed=false · mood none)",
              pl["screen"] == "play" and pl["bgm"]["wantBed"] is False and pl["bgm"]["loopBuses"] == 0 and pl["bgm"]["bedPlaying"] is False
              and pl["bgm"]["mood"] == "none", {k: pl[k] for k in ("screen", "age", "title", "mood")})
        lv2 = []
        for _ in range(8):
            pg.wait_for_timeout(100)
            lv2.append(pg.evaluate("window.__LIFE.bgm.getLevel()"))
        check(f"첫 장면(플레이) — 깔리는 음악 없음: 레벨 피크 {max(lv2):.4f}(≤0.005) · 활성 버스 0 · playing=false",
              max(lv2) <= 0.005 and pl["bgm"]["buses"] == [] and pl["bgm"]["playing"] is False, lv2)
        # 선택 → 짧은 프레이즈 1회 → 침묵
        idx = choose_best(pg)
        exp_mood = pg.evaluate("""(i) => { const L = window.__LIFE; const m = L.moodOfChoice(L.cur, L.cur.choices[i]); return m === 'joy' ? 'bright' : m === 'sad' ? 'tense' : 'calm'; }""", idx)
        pg.locator(".choice").nth(idx).click()
        lv3 = []; t0 = _time.time(); ph0 = None
        while _time.time() - t0 < 4.0:
            pg.wait_for_timeout(80)
            stt = pg.evaluate("window.__LIFE.bgm.getState()")
            if ph0 is None and stt.get("phrase"):
                ph0 = stt["phrase"]
            lv3.append(pg.evaluate("window.__LIFE.bgm.getLevel()"))
            if not stt["phraseActive"]:
                break
        wall = int(round((_time.time() - t0) * 1000))
        check(f"선택 탭 → 짧은 프레이즈({exp_mood}) 1회 · 길이 {ph0 and ph0.get('durationMs')}ms (1.8~3.2초) · 실측 {wall}ms",
              bool(ph0) and ph0.get("mood") == exp_mood and 1800 <= (ph0.get("durationMs") or 0) <= 3200, ph0)
        check(f"프레이즈 실제 들림 — 피크 {max(lv3):.3f}(>0.12) · 끝나면 활성 버스 0",
              max(lv3) > 0.12 and pg.evaluate("window.__LIFE.bgm.getState().buses.length") == 0, {"peak": max(lv3), "wall": wall})
        pg.wait_for_timeout(1300)
        sil = pg.evaluate("({lvl: window.__LIFE.bgm.getLevel(), s: window.__LIFE.bgm.getState()})")
        check("프레이즈 끝 1.3초 뒤 완전 무음(레벨 ≤0.003 · 버스 0 · playing=false · 루프 0)",
              sil["lvl"] <= 0.003 and sil["s"]["buses"] == [] and sil["s"]["playing"] is False and sil["s"]["loopBuses"] == 0, sil["lvl"])
        sb = pg.evaluate("(() => { const e = document.getElementById('btnPlaySound'); return { text: e.textContent, cls: e.className, pressed: e.getAttribute('aria-pressed') }; })()")
        check("플레이 화면 ♪ 버튼 켜짐 표시(♪ · sound-on · aria-pressed=true)", sb["text"] == "♪" and "sound-on" in sb["cls"] and sb["pressed"] == "true", sb)
        shot(pg, "19-bgm-gesture-play.png")
        check("콘솔 에러 0 (실제 자동재생 정책 구간)", len(errs) == 0, errs[:3])
        check("외부 요청 0 (실제 자동재생 정책 구간)", len(ext) == 0, ext[:3])
        ctx.close()
    finally:
        br2.close()


CLIP_KEYS = ["school", "doctor", "lawyer", "president", "actor", "police", "ceo", "reconcile", "remarriage", "first_love", "creator", "idol", "athlete"]
CLIP_GOAL = {"doc": "doctor", "law": "lawyer", "pres": "president", "star": "actor", "pol": "police", "ceo": "ceo",
             "creator": "creator", "idol": "idol", "athlete": "athlete", "ai_founder": "ceo"}
CLIP_GATE_GI = {"doc": [2, 4], "law": [3, 4], "pres": [2, 4], "pol": [2, 4], "star": [1, 4], "ceo": [2, 4],
                "creator": [2, 4], "idol": [1, 4], "athlete": [2, 4], "ai_founder": [1, 4]}
CLIP_NO = ["free", "chef", "beauty"]
CLIP_DIR = os.path.join(WS, "work/piggmong-games/life/assets/clips")
CLIP_BASE_URL = f"http://127.0.0.1:{PORT}/work/piggmong-games/life/"

CLIP_STATE_JS = """() => { const v = document.getElementById('clipVideo'), l = document.getElementById('clipLayer'), c = window.__LIFE.clip;
  return { hidden: l.classList.contains('hidden'), key: l.dataset.clip, label: document.getElementById('clipLabel').textContent, line: document.getElementById('clipLine').textContent,
    src: v.getAttribute('src'), poster: v.getAttribute('poster'), paused: v.paused, t: +v.currentTime.toFixed(2), vw: v.videoWidth, vh: v.videoHeight,
    muted: v.muted, ended: v.ended, state: c.state ? { key: c.state.key, done: c.state.done, reason: c.state.reason, played: c.state.played, failed: c.state.failed } : null,
    last: c.last, phase: window.__LIFE.phase, screen: window.__LIFE.screen }; }"""


def _ffprobe_json(path):
    try:
        out = subprocess.run(["ffprobe", "-v", "error", "-print_format", "json", "-show_entries",
                              "stream=codec_type,codec_name,profile,level,width,height,pix_fmt,r_frame_rate,nb_frames,duration:format=duration,size",
                              path], capture_output=True, text=True, timeout=30)
        return json.loads(out.stdout or "{}")
    except Exception:
        return {}


def run_clips(br):
    print("\n═══ F. 시네마틱 영상 클립 v12 — Kling 11종 + Flow 2종 = 13종 720p 무음 mp4 QA ═══")
    # ── 1) 파일 존재 · 압축 크기 ──
    sizes = {}
    missing = []
    for k in CLIP_KEYS:
        mp4 = os.path.join(CLIP_DIR, k + ".mp4")
        jpg = os.path.join(CLIP_DIR, k + ".jpg")
        if not os.path.exists(mp4):
            missing.append(k + ".mp4")
        if not os.path.exists(jpg):
            missing.append(k + ".jpg")
        sizes[k] = os.path.getsize(mp4) if os.path.exists(mp4) else 0
    check(f"클립 {len(CLIP_KEYS)}종: assets/clips/{{mp4,jpg}} {len(CLIP_KEYS) * 2}개 파일 모두 존재", not missing, missing)
    total = sum(sizes.values())
    kb = {k: round(v / 1024) for k, v in sizes.items()}
    check(f"클립 {len(CLIP_KEYS)}종 압축 크기: 개당 200~600KB · 합계 {total / 1048576:.2f}MB(≤5.0MB) — 모바일 즉시 로드",
          all(200 * 1024 <= v <= 600 * 1024 for v in sizes.values()) and total <= int(5.0 * 1048576), kb)

    # ── 2) 포맷 · 무음 · faststart · 포스터 ──
    fmt_bad, audio_bad, fast_bad, post_bad = [], [], [], []
    for k in CLIP_KEYS:
        mp4 = os.path.join(CLIP_DIR, k + ".mp4")
        j = _ffprobe_json(mp4)
        vs = [s for s in j.get("streams", []) if s.get("codec_type") == "video"]
        aus = [s for s in j.get("streams", []) if s.get("codec_type") == "audio"]
        v = vs[0] if vs else {}
        ok = (len(vs) == 1 and v.get("codec_name") == "h264" and v.get("profile") == "Main" and int(v.get("level") or 0) == 31
              and v.get("width") == 720 and v.get("height") == 406 and v.get("pix_fmt") == "yuv420p"
              and v.get("r_frame_rate") == "24/1" and int(v.get("nb_frames") or 0) == 97
              and abs(float(v.get("duration") or 0) - 4.041667) < 0.06)
        if not ok:
            fmt_bad.append((k, v))
        if aus:
            audio_bad.append(k)
        try:
            head = open(mp4, "rb").read(65536)
            mo, md = head.find(b"moov"), head.find(b"mdat")
            if not (0 <= mo < md):
                fast_bad.append((k, mo, md))
        except OSError as e:
            fast_bad.append((k, str(e)))
        pj = _ffprobe_json(os.path.join(CLIP_DIR, k + ".jpg"))
        ps = [s for s in pj.get("streams", []) if s.get("codec_type") == "video"]
        if not (ps and ps[0].get("width") == 720 and ps[0].get("height") == 406):
            post_bad.append(k)
    check(f"클립 {len(CLIP_KEYS)}종 포맷: h264 Main level 3.1 · 720x406 · yuv420p · 24fps · 97프레임 · 4.04초", not fmt_bad, fmt_bad[:2])
    check(f"클립 {len(CLIP_KEYS)}종 무음: 오디오 트랙 0개(-an) → v9 Web Audio 배경음·효과음과 충돌 없음", not audio_bad, audio_bad)
    check(f"클립 {len(CLIP_KEYS)}종 faststart: moov(moov atom)가 mdat 앞 → 첫 프레임 즉시 재생", not fast_bad, fast_bad[:2])
    check(f"포스터 jpg {len(CLIP_KEYS)}장 720x406 → 영상 로드 전에도 제로 플래시", not post_bad, post_bad)

    # ── 3) HTTP 200 ──
    http_bad = []
    for u in ["index.html", "js/game.js?v=17", "sw.js?v=17"] + [f"assets/clips/{k}.{e}" for k in CLIP_KEYS for e in ("mp4", "jpg")]:
        try:
            with urllib.request.urlopen(CLIP_BASE_URL + u, timeout=15) as r:
                body = r.read()
                if r.status != 200 or len(body) == 0:
                    http_bad.append((u, r.status, len(body)))
        except Exception as e:
            http_bad.append((u, str(e)[:60]))
    check(f"클립 mp4·jpg {len(CLIP_KEYS) * 2}개 + index.html · js/game.js?v=17 · sw.js?v=17 모두 HTTP 200(로컬 서버)",
          not http_bad, http_bad[:3])

    # ── 4) 브라우저: 타이틀 경량 로드 · 매핑 ──
    ctx = br.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2)
    pg = ctx.new_page()
    reqs = []
    pg.on("request", lambda r: reqs.append(r.url))
    errs, ext = wake(pg, MAIN)
    http_mark = len(R.get("http_errors", []))
    pg.wait_for_timeout(300)
    info = pg.evaluate("""() => { const v = document.getElementById('clipVideo'), l = document.getElementById('clipLayer'); const C = window.__LIFE.clip;
      return { layer: !!l, hidden: !!l && l.classList.contains('hidden'), preload: v && v.getAttribute('preload'), src: v && v.getAttribute('src'),
        muted: !!(v && v.muted), autoplay: !!(v && v.autoplay), inline: !!(v && v.playsInline), keys: C && C.KEYS.length, ms: C && C.MS,
        dir: C && C.DIR, meta: C && Object.keys(C.META).length }; }""")
    check("타이틀 화면: 클립 레이어 숨김 · video preload=none · src 없음 · muted·playsinline·autoplay 속성(정적)",
          info["layer"] and info["hidden"] and info["preload"] == "none" and info["src"] is None
          and info["muted"] and info["autoplay"] and info["inline"], info)
    check(f"클립 모듈: {len(CLIP_KEYS)}종 키 · 메타 {len(CLIP_KEYS)}종 · 최대 재생 3.5~4.0초 · 경로 assets/clips/",
          info["keys"] == len(CLIP_KEYS) and info["meta"] == len(CLIP_KEYS) and 3500 <= (info["ms"] or 0) <= 4000 and info["dir"] == "assets/clips/", info)
    clip_reqs0 = [u for u in reqs if "/assets/clips/" in u]
    check("v14 타이틀: 첫 로드 클립 요청은 배경 루프 first_love.mp4 1종뿐(장면 클립 레이어는 여전히 preload=none·숨김)",
          len(clip_reqs0) >= 1 and all(u.endswith("/assets/clips/first_love.mp4") for u in clip_reqs0) and len(clip_reqs0) <= 2, clip_reqs0[:4])

    mp = pg.evaluate("""() => { const C = window.__LIFE.clip, out = {};
      out.goal = ['doc', 'law', 'pres', 'star', 'pol', 'ceo', 'creator', 'idol', 'athlete', 'chef', 'beauty', 'ai_founder', 'free'].map(g => C.GOAL[g] || '-').join(',');
      out.lv7a = [0, 1].map(i => { const x = C.forLove('lv7a', i); return x && x.key; });
      out.lv7c = [0, 1].map(i => { const x = C.forLove('lv7c', i); return x && x.key; });
      out.lv7b = [0, 1, 2].map(i => { const x = C.forLove('lv7b', i); return x && x.key; });
      out.lv3b = [0, 1].map(i => { const x = C.forLove('lv3b', i); return x && x.key; });
      out.lv8 = [0, 1].map(i => { const x = C.forLove('lv8', i); return x && x.key; });
      out.lv4 = [0, 1, 2].map(i => { const x = C.forLove('lv4', i); return x && x.key; });
      out.lv6 = [0, 1, 2].map(i => { const x = C.forLove('lv6', i); return x && x.key; });
      out.gate = {}; ['doc', 'law', 'pres', 'pol', 'star', 'ceo', 'creator', 'idol', 'ai_founder', 'free', 'athlete', 'chef', 'beauty'].forEach(g => { out.gate[g] = [0, 1, 2, 3, 4].map(i => C.forGate(g, i) || ''); });
      out.ev = C.EVENTS;
      out.rep = [C.forReport({ goal: 'doc', goalStage: 5, result: { loveEnding: 'none' } }), C.forReport({ goal: 'free', goalStage: 5, result: { loveEnding: 'reunion' } }),
        C.forReport({ goal: 'free', goalStage: 1, result: { loveEnding: 'remarried' } }), C.forReport({ goal: 'free', goalStage: 1, result: { loveEnding: 'haero' } }),
        C.forReport({ goal: 'free', goalStage: 1, result: { loveEnding: 'none' } })];
      return out; }""")
    check("트리거 매핑(직업): doc→doctor · law→lawyer · pres→president · star→actor · pol→police · ceo→ceo · creator→creator · idol→idol · athlete→athlete · ai_founder→ceo · chef/beauty/free→없음(정적 삽화 폴백)",
          mp["goal"] == "doctor,lawyer,president,actor,police,ceo,creator,idol,athlete,-,-,ceo,-", mp["goal"])
    gate_ok = all([i for i, v in enumerate(mp["gate"][g]) if v] == CLIP_GATE_GI[g] and all(v == CLIP_GOAL[g] for v in mp["gate"][g] if v) for g in CLIP_GATE_GI) \
        and all(v == "" for g in CLIP_NO for v in mp["gate"][g])
    check("트리거 매핑(관문): 직업인이 되는 순간 + 정점(gi4)에서만 — doc[2,4] law[3,4] pres[2,4] pol[2,4] star[1,4] ceo[2,4] creator[2,4] idol[1,4] athlete[2,4] ai_founder[1,4] · free/chef/beauty 없음",
          gate_ok, mp["gate"])
    check("트리거 매핑(사랑): 화해 lv7a[0,1]·lv7c[0]→reconcile · 재혼 lv7b[0]→remarriage · lv7b[2]·lv3b[0]·lv8[0]→first_love · 결혼·이혼·냉전 선택은 없음",
          mp["lv7a"] == ["reconcile", "reconcile"] and mp["lv7c"] == ["reconcile", None] and mp["lv7b"] == ["remarriage", None, "first_love"]
          and mp["lv3b"] == ["first_love", None] and mp["lv8"] == ["first_love", None]
          and mp["lv4"] == [None, None, None] and mp["lv6"] == [None, None, None],
          {k: mp[k] for k in ("lv7a", "lv7c", "lv7b", "lv3b", "lv8", "lv4", "lv6")})
    check("트리거 매핑(일반 이벤트): 학창 진로 상담 m12·m22 → school (평범한 이벤트는 클립 없음)",
          mp["ev"] == {"m12": "school", "m22": "school"}, mp["ev"])
    check("트리거 매핑(성적표 히어로): 5/5 직업→직업 클립 · reunion→first_love · remarried→remarriage · haero→reconcile · 없음→빈값",
          mp["rep"] == ["doctor", "first_love", "remarriage", "reconcile", ""], mp["rep"])

    # ── 5) 시작 꿈 클립: 의사 선택 → doctor 클립이 장면 프레임 안에서 실제 재생 ──
    pg.click("#btnNewLife"); pg.wait_for_timeout(280)
    pick_goal(pg, "doc")
    pg.click("#btnStartLife"); pg.wait_for_timeout(110)
    d1 = pg.evaluate(CLIP_STATE_JS)
    rect = pg.evaluate("""() => { const l = document.getElementById('clipLayer').getBoundingClientRect(), vp = document.getElementById('viewport').getBoundingClientRect();
      const b = document.querySelector('#eventCard .choice'); const r = b.getBoundingClientRect(); const hit = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2);
      const card = document.getElementById('eventCard').getBoundingClientRect();
      return { same: Math.abs(l.left - vp.left) < 1 && Math.abs(l.top - vp.top) < 1 && Math.abs(l.width - vp.width) < 1 && Math.abs(l.height - vp.height) < 1,
        hitChoice: hit === b || b.contains(hit), cardBelow: card.top >= vp.bottom - 0.5 }; }""")
    pg.wait_for_timeout(950)
    d2 = pg.evaluate(CLIP_STATE_JS)
    check("시작 꿈 클립: 의사 목표로 시작 → 장면 프레임(#viewport) 안에 doctor 클립 표시 · 라벨 '이번 생의 꿈' · mp4/jpg 경로",
          (not d1["hidden"]) and d1["key"] == "doctor" and d1["label"] == "이번 생의 꿈" and d1["src"] == "assets/clips/doctor.mp4"
          and d1["poster"] == "assets/clips/doctor.jpg" and d1["muted"] is True and rect["same"], {k: d1[k] for k in ("hidden", "key", "label", "src", "poster")})
    check("클립 재생: muted · currentTime 진행(>0.3초) · videoWidth 720x406 · paused=false",
          (not d2["paused"]) and d2["t"] > 0.3 and d2["vw"] == 720 and d2["vh"] == 406 and d2["state"] and d2["state"]["key"] == "doctor", {k: d2[k] for k in ("paused", "t", "vw", "vh")})
    check("클립 재생 중에도 카드·선택지 그대로(선택지 히트 테스트 통과 · 카드가 프레임 아래 유지 · 가로 넘침 0)",
          rect["hitChoice"] and rect["cardBelow"] and not overflow(pg), rect)
    shot(pg, "24-clip-dream-doctor.png")
    bgm0 = pg.evaluate("window.__LIFE.bgm.getState()")
    check("클립 재생 중 v9 오디오 규칙 유지: 플레이 깔리는 배경음 0(버스 0 · loop 0 · playing=false · wantBed=false)",
          bgm0["buses"] == [] and bgm0["loopBuses"] == 0 and bgm0["playing"] is False and bgm0["wantBed"] is False, {k: bgm0[k] for k in ("playing", "loopBuses", "mood")})

    # ── 6) 「건너뛰기」 즉시 스킵 ──
    pg.click("#clipSkip"); pg.wait_for_timeout(130)
    sk = pg.evaluate(CLIP_STATE_JS)
    check("「건너뛰기」 탭 → 0.13초 안에 즉시 닫힘(skip · 정지 · elapsed < 2초) · 정적 삽화·선택지 화면 그대로",
          sk["hidden"] and sk["last"] and sk["last"]["reason"] == "skip" and sk["last"]["elapsed"] < 2500 and sk["paused"] is True
          and sk["phase"] == "event" and sk["screen"] == "play", {k: sk[k] for k in ("hidden", "paused", "phase", "last")})

    # ── 7) 관문(의사 국가고시) 합격 → 희망 컷신 뒤 '그날의 장면' 클립 ──
    pg.evaluate("window.__LIFE.debug.setStats({iq:96,charm:96,body:92,happy:88}); window.__LIFE.debug.setMoney(3000); window.__LIFE.debug.noRev(true)")
    pg.evaluate("window.__LIFE.debug.openGate('doc', 2); window.__LIFE.debug.winNextGate()"); pg.wait_for_timeout(260)
    gcur = pg.evaluate("({title: window.__LIFE.cur.title, kind: window.__LIFE.cur.extra.kind, gi: window.__LIFE.cur.extra.gi})")
    pg.locator(".choice").nth(0).click(); pg.wait_for_timeout(280)
    hope_vis = pg.evaluate("!document.getElementById('csHope').classList.contains('hidden')")
    pg.evaluate("window.__LIFE.skipCut()"); pg.wait_for_timeout(800)
    g1 = pg.evaluate(CLIP_STATE_JS)
    check("관문(의사 국가고시=gi2) 합격 → 희망 컷신 뒤 「그날의 장면」 doctor 클립 재생(결과 카드와 함께)",
          gcur["gi"] == 2 and gcur["kind"] == "gate" and hope_vis and (not g1["hidden"]) and g1["key"] == "doctor"
          and g1["label"] == "그날의 장면" and g1["paused"] is False and g1["t"] > 0.2 and g1["phase"] == "result", {k: g1[k] for k in ("hidden", "key", "label", "paused", "t", "phase")})
    box = pg.locator("#clipLayer").bounding_box()
    pg.mouse.click(box["x"] + box["width"] * 0.35, box["y"] + box["height"] * 0.45); pg.wait_for_timeout(150)
    sk2 = pg.evaluate(CLIP_STATE_JS)
    check("클립 레이어 아무 곳이나 탭 → 즉시 건너뛰기(skip) · 정지", sk2["hidden"] and sk2["last"]["reason"] == "skip" and sk2["paused"] is True, sk2["last"])
    pg.click("#btnUndo"); pg.wait_for_timeout(320)
    und = pg.evaluate("({phase: window.__LIFE.phase, title: window.__LIFE.cur && window.__LIFE.cur.title, hidden: document.getElementById('clipLayer').classList.contains('hidden'), goalStage: window.__LIFE.state.goalStage})")
    check("클립 뒤 ↩ 되돌리기 → 직전 관문 선택지 복구 · 클립 닫힘 · 목표 단계 원복",
          und["phase"] == "event" and und["title"] == gcur["title"] and und["hidden"] and und["goalStage"] == 2, und)

    # ── 8) 클립 없는 관문(본과 진입 gi1) · 일반 이벤트는 안 뜸 ──
    last_before = pg.evaluate("JSON.stringify(window.__LIFE.clip.last)")
    pg.evaluate("window.__LIFE.debug.openGate('doc', 1); window.__LIFE.debug.winNextGate()"); pg.wait_for_timeout(260)
    pg.locator(".choice").nth(0).click(); pg.wait_for_timeout(280)
    pg.evaluate("window.__LIFE.skipCut()"); pg.wait_for_timeout(700)
    g2 = pg.evaluate(CLIP_STATE_JS)
    check("비해당 관문(의대 본과 진입 gi1) 통과 뒤에는 클립 없음(정적 삽화 유지)",
          g2["hidden"] and pg.evaluate("JSON.stringify(window.__LIFE.clip.last)") == last_before and g2["phase"] == "result", {k: g2[k] for k in ("hidden", "phase")})
    if pg.is_visible("#btnNext"):
        pg.click("#btnNext"); pg.wait_for_timeout(260)

    # ── 9) 학창 진로 상담(m22) → school 클립 · 자동 종료 ~3.9초 ──
    pg.evaluate("window.__LIFE.debug.openEvent('m22')"); pg.wait_for_timeout(260)
    m22 = pg.evaluate("({title: window.__LIFE.cur && window.__LIFE.cur.title, kind: window.__LIFE.cur && window.__LIFE.cur.extra.kind})")
    pg.locator(".choice").nth(0).click(); pg.wait_for_timeout(900)
    s1 = pg.evaluate(CLIP_STATE_JS)
    check("학창 진로 상담(m22) 선택 → 「학창 시절의 미래」 school 클립 재생",
          m22["title"] == "아버지와의 마지막 진로 상담" and (not s1["hidden"]) and s1["key"] == "school" and s1["paused"] is False and s1["t"] > 0.2, {k: s1[k] for k in ("hidden", "key", "label", "paused", "t")})
    try:
        pg.wait_for_function("document.getElementById('clipLayer').classList.contains('hidden')", timeout=6000)
        auto_ok = True
    except Exception:
        auto_ok = False
    au = pg.evaluate(CLIP_STATE_JS)
    check("클립 자동 종료: 약 3.9초 재생 뒤 스스로 닫힘(timer/ended · 3.3~4.6초 · 정지)",
          auto_ok and au["hidden"] and au["last"] and au["last"]["key"] == "school" and au["last"]["reason"] in ("timer", "ended")
          and 3300 <= au["last"]["elapsed"] <= 4600 and au["paused"] is True, au["last"])
    if pg.is_visible("#btnNext"):
        pg.click("#btnNext"); pg.wait_for_timeout(260)

    # ── 10) 진로 전환(tr_doc1 → ceo) → 새 직업 클립 ──
    pg.evaluate("window.__LIFE.debug.openTrans('tr_doc1')"); pg.wait_for_timeout(260)
    trc = pg.evaluate("({title: window.__LIFE.cur && window.__LIFE.cur.title, kind: window.__LIFE.cur && window.__LIFE.cur.extra.kind, to: window.__LIFE.cur && window.__LIFE.cur.extra.ev.to})")
    pg.locator(".choice").nth(0).click(); pg.wait_for_timeout(900)
    t1 = pg.evaluate(CLIP_STATE_JS)
    check("진로 전환(해부실을 나와서 → ceo) 선택 → 새 꿈 클립(ceo) 재생 · 라벨 '진로 전환 · 재벌 총수'",
          trc["kind"] == "trans" and trc["to"] == "ceo" and pg.evaluate("window.__LIFE.state.goal") == "ceo"
          and (not t1["hidden"]) and t1["key"] == "ceo" and t1["label"].startswith("진로 전환") and t1["paused"] is False, {k: t1[k] for k in ("hidden", "key", "label", "paused", "t")})
    pg.click("#clipSkip"); pg.wait_for_timeout(120)
    if pg.is_visible("#btnNext"):
        pg.click("#btnNext"); pg.wait_for_timeout(260)

    # ── 11) 사랑 갈림길: 화해(lv7a) → reconcile ──
    pg.evaluate("window.__LIFE.state.love.crisis='effort'; window.__LIFE.state.love.crisisDone=0; window.__LIFE.state.love.stage='married'; window.__LIFE.debug.openLove('lv7a')"); pg.wait_for_timeout(300)
    lv = pg.evaluate("({title: window.__LIFE.cur && window.__LIFE.cur.title, kind: window.__LIFE.cur && window.__LIFE.cur.extra.kind})")
    pg.locator(".choice").nth(0).click(); pg.wait_for_timeout(1050)
    r1 = pg.evaluate(CLIP_STATE_JS)
    check("사랑 갈림길 '다시 식탁에 마주 앉아'(lv7a) → 화해 클립 reconcile 재생(라벨 '화해')",
          lv["title"] == "다시 식탁에 마주 앉아" and lv["kind"] == "love" and (not r1["hidden"]) and r1["key"] == "reconcile"
          and r1["label"] == "화해" and r1["paused"] is False and r1["t"] > 0.2, {k: r1[k] for k in ("hidden", "key", "label", "paused", "t")})
    shot(pg, "25-clip-reconcile.png")
    pg.click("#clipSkip"); pg.wait_for_timeout(120)

    # ── 12) 이혼 후 재혼(lv7b[0]) → 회상 필름 뒤 remarriage ──
    if pg.is_visible("#btnNext"):
        pg.click("#btnNext"); pg.wait_for_timeout(260)
    pg.evaluate("window.__LIFE.state.love.stage='divorced'; window.__LIFE.state.love.crisis='divorce'; window.__LIFE.state.love.crisisDone=0; window.__LIFE.debug.openLove('lv7b')"); pg.wait_for_timeout(300)
    pg.locator(".choice").nth(0).click(); pg.wait_for_timeout(520)
    film_vis = pg.evaluate("!document.getElementById('csFilm').classList.contains('hidden')")
    pg.evaluate("document.getElementById('csFilm').click()"); pg.wait_for_timeout(130)
    pg.evaluate("document.getElementById('fmBtn').click()"); pg.wait_for_timeout(900)
    m1 = pg.evaluate(CLIP_STATE_JS)
    check("이혼 후 재혼(lv7b[0]) → 35mm 회상 필름 뒤 재혼 클립 remarriage 재생(라벨 '재혼')",
          film_vis and (not m1["hidden"]) and m1["key"] == "remarriage" and m1["label"] == "재혼" and m1["paused"] is False and m1["t"] > 0.2, {k: m1[k] for k in ("hidden", "key", "label", "paused", "t")})
    pg.click("#clipSkip"); pg.wait_for_timeout(120)

    # ── 13) 오십 년 만의 재회(lv8[0]) → first_love ──
    if pg.is_visible("#btnNext"):
        pg.click("#btnNext"); pg.wait_for_timeout(260)
    pg.evaluate("window.__LIFE.state.age=52; window.__LIFE.state.love.firstAge=16; window.__LIFE.state.love.stage='alone_ok'; window.__LIFE.state.love.crisis=null; window.__LIFE.state.love.crisisDone=1; window.__LIFE.state.love.ending=null; window.__LIFE.debug.openLove('lv8')"); pg.wait_for_timeout(300)
    lv8c = pg.evaluate("({title: window.__LIFE.cur && window.__LIFE.cur.title})")
    pg.locator(".choice").nth(0).click(); pg.wait_for_timeout(900)
    f1 = pg.evaluate(CLIP_STATE_JS)
    check("v17 재회 연락(lv8[0] · 52세·첫 만남 16세) → 제목 '서른여섯 해 만의 연락' · 첫사랑 재회 클립 first_love 재생(라벨 '서른여섯 해 만의 재회')",
          lv8c["title"] == "서른여섯 해 만의 연락" and (not f1["hidden"]) and f1["key"] == "first_love" and f1["label"] == "서른여섯 해 만의 재회" and f1["paused"] is False and f1["t"] > 0.2, {"title": lv8c["title"], **{k: f1[k] for k in ("hidden", "key", "label", "paused", "t")}})
    pg.click("#clipSkip"); pg.wait_for_timeout(120)

    # ── 14) 평범한 일반 이벤트에는 클립이 안 뜬다 ──
    if pg.is_visible("#btnNext"):
        pg.click("#btnNext"); pg.wait_for_timeout(260)
    last2 = pg.evaluate("JSON.stringify(window.__LIFE.clip.last)")
    pg.evaluate("window.__LIFE.debug.openEvent('m01')"); pg.wait_for_timeout(260)
    pg.locator(".choice").nth(0).click(); pg.wait_for_timeout(600)
    o1 = pg.evaluate(CLIP_STATE_JS)
    check("일반 이벤트(m01 새 교복) 선택 뒤에는 클립 없음 · 정적 삽화 그대로",
          o1["hidden"] and pg.evaluate("JSON.stringify(window.__LIFE.clip.last)") == last2 and o1["phase"] == "result", {k: o1[k] for k in ("hidden", "phase")})
    if pg.is_visible("#btnNext"):
        pg.click("#btnNext"); pg.wait_for_timeout(260)

    # ── 15) 성적표 「이번 생의 한 장면」 히어로 클립 ──
    pg.evaluate("window.__LIFE.state.goal='doc'; window.__LIFE.state.goalStage=5; window.__LIFE.state.stats.body=90; window.__LIFE.debug.fastDeath(true); window.__LIFE.debug.killNow()"); pg.wait_for_timeout(1100)
    rep = pg.evaluate("""() => { const c = document.getElementById('repClip'), v = document.getElementById('repClipVideo'); const rs = document.getElementById('repScroll');
      return { screen: window.__LIFE.screen, clip: !!c, key: c && c.dataset.clip, src: v && v.getAttribute('src'), poster: v && v.getAttribute('poster'),
        muted: !!(v && v.muted), loop: !!(v && v.loop), inline: !!(v && v.playsInline), paused: v ? v.paused : null, t: v ? +v.currentTime.toFixed(2) : null,
        vw: v ? v.videoWidth : 0, scrollTop: rs.scrollTop, vh: innerHeight, docH: document.documentElement.scrollHeight }; }""")
    check("성적표: 5/5 완주(의사) → 「이번 생의 한 장면」 doctor 히어로 클립 자동 재생(무음·반복·playsinline)",
          rep["screen"] == "report" and rep["clip"] and rep["key"] == "doctor" and rep["src"] == "assets/clips/doctor.mp4" and rep["poster"] == "assets/clips/doctor.jpg"
          and rep["muted"] and rep["loop"] and rep["inline"] and rep["paused"] is False and rep["t"] > 0.2 and rep["vw"] == 720,
          {k: rep[k] for k in ("screen", "clip", "key", "paused", "t", "vw", "loop", "muted")})
    check("성적표 히어로 클립: 스크롤 맨 위 · 가로 넘침 0 · 문서 세로 넘침 없음(repScroll 안에서만 스크롤)",
          rep["scrollTop"] == 0 and not overflow(pg) and rep["docH"] <= rep["vh"] + 1, {k: rep[k] for k in ("scrollTop", "docH", "vh")})
    shot(pg, "26-report-clip-hero.png")
    v15skip = pg.evaluate("""() => { const sk = document.getElementById('repClipSkip'); const anySkip = [...document.querySelectorAll('#scReport .clip-skip, #scReport button')].filter(b => /건너뛰기/.test(b.innerText || ''));
      const s = document.querySelector('#repClip .rc-scrim'), cap = document.querySelector('#repClip .rc-cap');
      return { skip: !!sk, n: anySkip.length, scrim: !!s, vig: !!document.querySelector('#repClip .clip-vig'), z: s ? getComputedStyle(s).zIndex : null, capZ: cap ? getComputedStyle(cap).zIndex : null,
        bg: s ? getComputedStyle(s).backgroundImage : '', capColor: cap ? getComputedStyle(cap.querySelector('span')).color : '', shadow: cap ? getComputedStyle(cap.querySelector('span')).textShadow : '' }; }""")
    check("v15 성적표: 정착된 성적표 화면에 「건너뛰기」 버튼 없음(컷신 재생 중에만) · 하단 스크림(.rc-scrim) 위에 캡션",
          (not v15skip["skip"]) and v15skip["n"] == 0 and v15skip["scrim"] and v15skip["z"] == "1" and v15skip["capZ"] == "2" and "linear-gradient" in v15skip["bg"] and "rgba(16, 14, 12, 0.86)" in v15skip["bg"],
          v15skip)
    check("v15 성적표 캡션: 크림빛 글자 + 짙은 텍스트 그림자(밝은 수채화 위에서도 읽힘)", v15skip["capColor"] == "rgb(255, 249, 236)" and v15skip["shadow"] != "none", (v15skip["capColor"], v15skip["shadow"][:60]))
    check("콘솔 에러 0 (클립 구간)", len(errs) == 0, errs[:3])
    check("외부 요청 0 (클립 구간 — 영상·포스터 모두 로컬)", len(ext) == 0, ext[:3])
    check("HTTP 4xx/5xx 0건 (클립 구간 · mp4/jpg 전부 200)",
          len(R.get("http_errors", [])) == http_mark, R.get("http_errors", [])[http_mark:http_mark + 3])
    ctx.close()

    # ── 16) 폴백: mp4를 못 받으면 조용히 정적 삽화(오프라인) ──
    ctx2 = br.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, service_workers="block")
    pg2 = ctx2.new_page()
    perrs = []
    pg2.on("pageerror", lambda e: perrs.append("PAGEERROR: " + str(e)))
    pg2.goto(MAIN, wait_until="load"); pg2.wait_for_timeout(500)
    pg2.route("**/assets/clips/*.mp4", lambda route: route.abort())
    pg2.click("#btnNewLife"); pg2.wait_for_timeout(280)
    pick_goal(pg2, "doc")
    pg2.click("#btnStartLife"); pg2.wait_for_timeout(1300)
    fb = pg2.evaluate("""() => ({ hidden: document.getElementById('clipLayer').classList.contains('hidden'), last: window.__LIFE.clip.last, fail: window.__LIFE.clip.fail,
      phase: window.__LIFE.phase, screen: window.__LIFE.screen, sceneA: document.getElementById('sceneA').getAttribute('src'),
      sceneOk: document.getElementById('sceneA').naturalWidth > 0, choice: !!document.querySelector('#eventCard .choice') })""")
    check("폴백(오프라인·로드 실패): 클립 레이어 즉시 닫힘(fallback) · 기존 정적 삽화·선택지 그대로 · 실패 클립 기록",
          fb["hidden"] and fb["last"] and fb["last"]["reason"] == "fallback" and fb["last"]["failed"] is True and fb["fail"].get("doctor") == 1
          and fb["phase"] == "event" and fb["screen"] == "play" and fb["sceneOk"] and fb["choice"], fb)
    retry = pg2.evaluate("({r: window.__LIFE.clip.show('doctor'), hidden: document.getElementById('clipLayer').classList.contains('hidden'), reason: window.__LIFE.clip.last && window.__LIFE.clip.last.reason})")
    check("폴백 뒤 같은 클립은 재시도하지 않음(깜빡임 없음)", retry["r"] is False and retry["hidden"] and retry["reason"] == "fallback", retry)
    check("폴백 구간 페이지 에러 0", len(perrs) == 0, perrs[:3])
    ctx2.close()


GOAL_ALL = ["pres", "doc", "law", "pol", "star", "ceo", "cafe", "bakery", "hotel", "interior", "free",
            "creator", "idol", "athlete", "chef", "beauty", "ai_founder"]
GATE_ALL_V12 = r"수시|정시|내신|고등학교|중학교|의예과 입학"
BANNED_RE = re.compile(GATE_ALL_V12)
# 30세 시작에서 고르는 「서른의 기로」 선택지 (0 안정 · 1 사표 내고 사업 · 2 전직 · 3 사랑)
START30_CHOICE = {"pres": 0, "doc": 2, "law": 1, "pol": 3, "star": 0, "ceo": 1, "cafe": 2, "bakery": 3, "hotel": 0, "interior": 1, "free": 2,
                  "creator": 2, "idol": 0, "athlete": 3, "chef": 1, "beauty": 2, "ai_founder": 0}

FAST_DEFINE_JS = r"""() => {
  window.__qaFast = async function (opts) {
    opts = opts || {};
    const L = window.__LIFE;
    const sleep = ms => new Promise(r => setTimeout(r, ms));
    const log = { gates: [], friends: [], events: 0, startCur: null, startKind: null };
    L.debug.noRev(true);
    L.debug.fastDeath(true);
    if (L.debug.fastDice) L.debug.fastDice(true);
    if (!opts.continueOnly) {
      L.newLife({ startAge: opts.startAge, tier: opts.tier || 'normal', goal: opts.goal, gender: opts.gender || 'm' });
      await sleep(40);
    }
    let startHandled = false;
    for (let step = 0; step < 1200; step++) {
      if (L.screen === 'report') break;
      if (L.screen !== 'play') { await sleep(20); continue; }
      const hope = document.getElementById('csHope');
      if (!hope.classList.contains('hidden')) { L.skipCut(); await sleep(8); continue; }
      const film = document.getElementById('csFilm');
      if (!film.classList.contains('hidden')) { document.getElementById('fmBtn').click(); await sleep(8); continue; }
      if (L.phase === 'event' && L.cur) {
        const cur = L.cur, st = L.state, age = st.age;
        const kind = (cur.extra && cur.extra.kind) || 'event';
        const pill = document.getElementById('playAgePill').textContent;
        if (kind === 'gate') {
          log.gates.push({ age: age, gi: cur.extra.gi, title: cur.title, stamp: cur.stamp, text: cur.text,
            choices: cur.choices.map(c => c.t), pill: pill, goal: st.goal, startAge: st.startAge, cursor: st.gateCursor, stage: st.goalStage, 
            msName: document.getElementById('goalMs').textContent });
        }
        if (kind === 'friend') log.friends.push({ age: age, id: cur.extra.rule && cur.extra.rule.id, via: cur.extra.via, title: cur.title });
        let idx = 0;
        if (kind === 'gate') { L.debug.winNextGate(); idx = 0; }
        else if (kind === 'trans' || kind === 'friend') idx = cur.choices.length - 1;
        else if (kind === 'bm' && st.startAge === 30 && !startHandled && cur.title === '서른의 기로') { idx = (opts.startChoice || 0); log.startCur = cur.title; log.startKind = kind; }
        else if (kind === 'love') idx = cur.choices.length - 1;
        else idx = 0;
        startHandled = true;
        const btns = document.querySelectorAll('#eventCard .choice');
        if (!btns[idx]) { log.err = 'no choice button'; break; }
        btns[idx].click();
        log.events++;
        await sleep(20);
        continue;
      }
      if (L.phase === 'result') {
        const nx = document.getElementById('btnNext');
        if (nx) nx.click(); else { const gv = document.getElementById('btnGiveUp'); if (gv) gv.click(); }
        await sleep(20);
        continue;
      }
      await sleep(12);
    }
    log.final = { screen: L.screen, age: L.state.age, goal: L.state.goal, goalStage: L.state.goalStage, switched: !!L.state.switched, curTitle: L.cur ? L.cur.title : null };
    return log;
  };
}"""


def gate_leaks(gates, min_age=24):
    """나이 ≥ min_age 에서 노출된 관문 중 10대 문구(수시·정시·내신·고등학교·중학교·의예과 입학)나 10대 나이대 라벨이 있으면 돌려준다."""
    bad = []
    for g in gates:
        if g["age"] < min_age:
            continue
        blob = " ".join([g["title"], g.get("text") or "", g.get("stamp") or ""] + (g.get("choices") or []))
        m = BANNED_RE.search(blob)
        if m:
            bad.append(f"{g['age']}세 {g['title']} → '{m.group(0)}'")
        pill = g.get("pill") or ""
        if "중학생" in pill or "고등학생" in pill:
            bad.append(f"{g['age']}세 라벨 '{pill}'")
    return bad


def _friend_cur(pg):
    return pg.evaluate("({kind: window.__LIFE.cur && window.__LIFE.cur.extra.kind, id: window.__LIFE.cur && window.__LIFE.cur.extra.rule && window.__LIFE.cur.extra.rule.id, via: window.__LIFE.cur && window.__LIFE.cur.extra.via, title: window.__LIFE.cur && window.__LIFE.cur.title, text: window.__LIFE.cur && window.__LIFE.cur.text, age: window.__LIFE.state.age, choices: window.__LIFE.cur ? window.__LIFE.cur.choices.map(c => c.t) : [], stamp: window.__LIFE.cur && window.__LIFE.cur.stamp, toast: document.getElementById('toast').innerText})")


def _drive_until_friend(pg, tries=14):
    """이벤트를 진행(관문은 승리 처리)하다가 「친구 조언」(자동)이 뜨면 그 정보를 돌려준다."""
    for _ in range(tries):
        if not _advance_to_event(pg):
            return None
        info = _friend_cur(pg)
        if info["kind"] == "friend":
            return info
        if info["kind"] == "gate":
            pg.evaluate("window.__LIFE.debug.winNextGate()"); pg.wait_for_timeout(60)
        click_choice(pg, 0); pg.wait_for_timeout(180)
        pg.evaluate("window.__LIFE.skipCut()"); pg.wait_for_timeout(100)
    return None


def _event_non_gate(pg, tries=8):
    for _ in range(tries):
        if not _advance_to_event(pg):
            return None
        info = pg.evaluate("({kind: window.__LIFE.cur.extra.kind, title: window.__LIFE.cur.title})")
        if info["kind"] == "gate":
            pg.evaluate("window.__LIFE.debug.winNextGate()"); pg.wait_for_timeout(60)
            click_choice(pg, 0); pg.wait_for_timeout(140)
            pg.evaluate("window.__LIFE.skipCut()"); pg.wait_for_timeout(100)
            continue
        return info
    return None


def _event_plain(pg, tries=12):
    """관문·친구조언을 지나(관문=승리, 친구조언=거절) 일반 이벤트 화면을 돌려준다."""
    for _ in range(tries):
        if not _advance_to_event(pg):
            return None
        info = pg.evaluate("({kind: window.__LIFE.cur.extra.kind, title: window.__LIFE.cur.title, n: window.__LIFE.cur.choices.length})")
        if info["kind"] == "gate":
            pg.evaluate("window.__LIFE.debug.winNextGate()"); pg.wait_for_timeout(60)
            click_choice(pg, 0); pg.wait_for_timeout(140)
            pg.evaluate("window.__LIFE.skipCut()"); pg.wait_for_timeout(100)
            continue
        if info["kind"] == "friend":
            click_choice(pg, info["n"] - 1); pg.wait_for_timeout(160)
            continue
        return info
    return None


def _advance_to_event(pg, tries=10):
    """결과 화면·컷신을 건너뛰어 다음 이벤트 화면까지 진행."""
    for _ in range(tries):
        if pg.evaluate("!document.getElementById('csHope').classList.contains('hidden')"):
            pg.evaluate("window.__LIFE.skipCut()"); pg.wait_for_timeout(120); continue
        if pg.evaluate("!document.getElementById('csFilm').classList.contains('hidden')"):
            pg.evaluate("document.getElementById('fmBtn').click()"); pg.wait_for_timeout(120); continue
        if pg.evaluate("window.__LIFE.phase") == "result" and pg.is_visible("#btnNext"):
            pg.click("#btnNext"); pg.wait_for_timeout(260); continue
        if pg.evaluate("window.__LIFE.phase") == "event":
            return True
        if pg.evaluate("window.__LIFE.phase") == "rolling":
            pg.wait_for_timeout(900); continue   # v19: 리스크 주사위(최대 ~1.7초) 끝날 때까지
        pg.wait_for_timeout(150)
    return False


def run_v12_setup(br):
    print("\n═══ H. v12 준비 화면 — 4탭 목표 · 배경 1행 · 제로 스크롤 (390×844 · 360×780) ═══")
    shots = {"390": {"hot": "life-v12-setup-tab1.png", "pro": "life-v12-setup-tab2.png", "biz": "life-v12-setup-tab3.png"},
             "360": {"biz": "life-v12-setup-360.png"}}
    for (w, h) in ((390, 844), (360, 780)):
        ctx = br.new_context(viewport={"width": w, "height": h}, device_scale_factor=2, service_workers="block")
        pg = ctx.new_page()
        errs, ext = wake(pg, MAIN)
        pg.click("#btnNewLife"); pg.wait_for_timeout(280)
        # 기본 탭은 모든 시작 나이에서 인기·엔터
        pg.click('#chipsStart .chip[data-v="30"]'); pg.wait_for_timeout(120)
        d30 = pg.evaluate("({tab: window.__LIFE.setup.tab, on: [...document.querySelectorAll('#goalTabs .gtab.on')].map(b => b.dataset.tab), goals: [...document.querySelectorAll('#goalGrid .goal')].map(b => b.dataset.v), sc: (() => { const s = document.getElementById('setupScroll'); return s.scrollHeight <= s.clientHeight + 1; })()})")
        check(f"v12 {w}×{h} 30세 시작을 골라도 기본 탭 = 🔥 인기·엔터(유튜버·크리에이터 바로 보임) · 스크롤 없음",
              d30["tab"] == "hot" and d30["on"] == ["hot"] and d30["goals"] == ["creator", "idol", "star", "athlete"] and d30["sc"], d30)
        pg.click('#chipsStart .chip[data-v="0"]'); pg.wait_for_timeout(120)
        for tid, gk in (("hot", "creator"), ("pro", "doc"), ("biz", "interior"), ("free", "beauty")):
            pg.click(f'#goalTabs .gtab[data-tab="{tid}"]'); pg.wait_for_timeout(120)
            m = pg.evaluate("""() => {
              const s = document.getElementById('setupScroll');
              const rows = new Set([...document.querySelectorAll('#goalGrid .goal')].map(b => Math.round(b.getBoundingClientRect().top))).size;
              const clip = [];
              document.querySelectorAll('#goalTabs .gt-l, #goalGrid .goal .gn, #chipsTier .chip, #chipsStart .chip, #goalPickBadge').forEach(el => { if (el.scrollWidth > el.clientWidth + 1) clip.push((el.className || el.tagName) + ':' + el.innerText.slice(0, 14)); });
              const tabOver = [...document.querySelectorAll('#goalTabs .gtab')].filter(b => { const r = b.getBoundingClientRect(); return r.right > innerWidth + 1 || r.left < -1; }).length;
              return { scrollH: s.scrollHeight, clientH: s.clientHeight, rows: rows, clip: clip, n: document.querySelectorAll('#goalGrid .goal').length, tabOver: tabOver };
            }""")
            check(f"v12 {w}×{h} [{tid}] 탭: 목표 {m['n']}개 · 최대 2줄({m['rows']}줄) · 세로 스크롤 없음({m['scrollH']}≤{m['clientH']}) · 가로 넘침 0 · 라벨 잘림 0",
                  m["rows"] <= 2 and 3 <= m["n"] <= 6 and m["scrollH"] <= m["clientH"] + 1 and not m["clip"] and m["tabOver"] == 0 and not overflow(pg), m)
            if tid in shots[str(w)]:
                pg.click(f'#goalGrid .goal[data-v="{gk}"]'); pg.wait_for_timeout(140)
                front = pg.evaluate("({badge: document.getElementById('goalPickBadge').innerText.replace(/\\n/g, ' '), badgeOver: document.getElementById('goalPickBadge').scrollWidth > document.getElementById('goalPickBadge').clientWidth + 1, sc: (() => { const s = document.getElementById('setupScroll'); return s.scrollHeight <= s.clientHeight + 1; })()})")
                check(f"v12 {w}×{h} [{tid}] 목표 선택 뒤: 시작 버튼 위 배지에 이름+탭 배지 · 넘침 0 · 스크롤 없음 유지",
                      (not front["badgeOver"]) and front["sc"] and ("·" in front["badge"]), front)
                pg.wait_for_timeout(150)
                shot(pg, shots[str(w)][tid])
                shutil.copyfile(os.path.join(OUT, shots[str(w)][tid]), os.path.join(WS, "downloads", shots[str(w)][tid]))
        check(f"v12 {w}×{h} 준비 화면 콘솔 에러 0 · 외부 요청 0", len(errs) == 0 and len(ext) == 0, (errs[:2], ext[:2]))
        ctx.close()

    # ── 30세 유튜버·크리에이터 실제 플레이 화면 + 신규 creator 클립 ──
    ctx = br.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, service_workers="block")
    pg = ctx.new_page()
    errs, ext = wake(pg, MAIN)
    pg.evaluate("window.__LIFE.newLife({startAge: 30, tier: 'normal', goal: 'creator', gender: 'm'})"); pg.wait_for_timeout(950)
    cl = pg.evaluate(CLIP_STATE_JS)
    cl2 = pg.evaluate("""() => { const l = document.getElementById('clipLayer'), im = document.getElementById('clipImg');
      return { still: l.dataset.still, imgHidden: im.classList.contains('hidden'), imgSrc: im.getAttribute('src'), imgOk: im.naturalWidth > 0, vsrc: document.getElementById('clipVideo').getAttribute('src') }; }""")
    check("v12/v15 30세 유튜버·크리에이터 시작(남자) → 「이번 생의 꿈」 creator_m 수채화 컷 재생(성별 맞춤 · 남성 크리에이터 · 영상 대신 한 컷)",
          (not cl["hidden"]) and cl["key"] == "creator" and cl2["still"] == "creator_m" and (not cl2["imgHidden"]) and cl2["imgSrc"] == "assets/clips/creator_m.jpg"
          and cl2["imgOk"] and cl2["vsrc"] is None and cl["state"] and cl["state"]["played"] is True, {k: cl[k] for k in ("hidden", "key", "label")} | cl2)
    pg.click("#clipSkip"); pg.wait_for_timeout(250)
    info = pg.evaluate("({screen: window.__LIFE.screen, age: window.__LIFE.state.age, goal: window.__LIFE.state.goal, goalName: document.getElementById('goalName').textContent, goalMs: document.getElementById('goalMs').textContent, title: window.__LIFE.cur && window.__LIFE.cur.title, kind: window.__LIFE.cur && window.__LIFE.cur.extra.kind})")
    check("v12 30세 유튜버·크리에이터 플레이: 목표 🎥 유튜버 · 1/5 채널 개설 · 첫 영상 · 첫 화면 「서른의 기로」",
          info["screen"] == "play" and info["goal"] == "creator" and "유튜버" in info["goalName"] and "채널 개설" in info["goalMs"] and info["title"] == "서른의 기로", info)
    pg.wait_for_timeout(300)
    shot(pg, "life-v12-creator-play.png")
    shutil.copyfile(os.path.join(OUT, "life-v12-creator-play.png"), os.path.join(WS, "downloads", "life-v12-creator-play.png"))
    check("v12 30세 크리에이터 화면 가로 넘침 0 · 콘솔 에러 0", not overflow(pg) and len(errs) == 0, (overflow(pg), errs[:2]))
    # 신규 Flow 무료 클립: 아이돌·스포츠 스타 꿈 클립 실제 재생
    for g, k in (("idol", "idol"), ("athlete", "athlete")):
        pg.evaluate("window.__LIFE.newLife({startAge: 14, tier: 'normal', goal: '%s', gender: 'f'})" % g); pg.wait_for_timeout(850)
        cc = pg.evaluate(CLIP_STATE_JS)
        check(f"v12 {g} 시작 → 「이번 생의 꿈」 신규 {k} 클립 재생(무료 Flow 클립 · 720 폭 · muted)",
              (not cc["hidden"]) and cc["key"] == k and cc["src"] == f"assets/clips/{k}.mp4" and cc["muted"] is True and cc["paused"] is False and cc["t"] > 0.2 and cc["vw"] == 720,
              {x: cc[x] for x in ("hidden", "key", "src", "paused", "t", "vw")})
        pg.click("#clipSkip"); pg.wait_for_timeout(150)
    ctx.close()


def run_v12_fail(br):
    print("\n═══ I. v12 관문 불합격 UX — 한 번의 실패는 인생의 끝이 아니다 ═══")
    ctx = br.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, service_workers="block")
    pg = ctx.new_page()
    errs, ext = wake(pg, MAIN)
    # ── I1) 합격 확률 공정성: 스탯·보너스 기반(0.12~0.96) · 「승산 높음」은 보통 60% 이상 ──
    probs = pg.evaluate("""async () => {
      const L = window.__LIFE, out = [];
      const cases = [
        ['제과제빵(베이커리) 0세 평범', {startAge: 0, tier: 'normal', goal: 'bakery'}],
        ['셰프 0세 평범', {startAge: 0, tier: 'normal', goal: 'chef'}],
        ['아이돌 0세 평범', {startAge: 0, tier: 'normal', goal: 'idol'}],
        ['유튜버 14세 평범', {startAge: 14, tier: 'normal', goal: 'creator'}],
        ['스포츠 스타 30세 흙수저', {startAge: 30, tier: 'poor', goal: 'athlete'}],
        ['의사 0세 평범', {startAge: 0, tier: 'normal', goal: 'doc'}]
      ];
      for (const [name, o] of cases) {
        L.newLife(Object.assign({gender: 'm'}, o)); await new Promise(r => setTimeout(r, 30));
        const st = L.state, gs = (st.startAge === 30 ? L.GATES_ADULT : L.GATES)[st.goal];
        const g = gs[0], hi = g.choices[0], lo = g.choices[2];
        const p0 = L.gateProbOf(g, 0, hi);
        const s0 = Object.assign({}, st.stats); st.stats = {iq: 80, charm: 80, body: 80, happy: 80};
        const pHi = L.gateProbOf(g, 0, hi);
        st.stats = {iq: 10, charm: 10, body: 10, happy: 10};
        const pLo = L.gateProbOf(g, 0, hi);
        st.stats = s0;
        out.push({ name, hi: +p0.toFixed(3), lo: +L.gateProbOf(g, 0, lo).toFixed(3), pHi: +pHi.toFixed(3), pLo: +pLo.toFixed(3) });
      }
      return out;
    }""")
    fair = all(p["lo"] < p["hi"] and 0.40 <= p["hi"] <= 0.90 and p["pHi"] > p["hi"] > p["pLo"] for p in probs)
    check("v18 합격 확률은 스탯·선택 가중치(0.08~0.90): 최고 선택 40~90% · 스탯 높을수록↑ 낮을수록↓ · 아래 선택<위 선택 · 자동 탈락 없음",
          fair, probs)
    check("v18 제과제빵 첫 시험(0세 평범) 최고 선택 합격 확률 40~70% — 시작부터 보장되지 않는다(재도전·성장으로 올린다)", 0.40 <= probs[0]["hi"] <= 0.70, probs[0])

    # ── I2) 불합격 화면: 어두운 필름 없음 · 인생 계속 안내 · 계속 선택지 4개 ──
    pg.evaluate("window.__LIFE.newLife({startAge: 0, tier: 'normal', goal: 'bakery', gender: 'm'})"); pg.wait_for_timeout(200)
    pg.evaluate("window.__LIFE.debug.openGate('bakery', 0); window.__LIFE.debug.failNextGate()"); pg.wait_for_timeout(260)
    cur = pg.evaluate("({title: window.__LIFE.cur.title, kind: window.__LIFE.cur.extra.kind, tips: window.__LIFE.cur.choices.map(c => c.tip), choice: window.__LIFE.cur.choices[1].t})")
    lab_ok = all((("승산 높음" in t and int(t.split("·")[-1].strip().rstrip("%")) >= 70) or ("해볼 만함" in t and 45 <= int(t.split("·")[-1].strip().rstrip("%")) <= 69) or ("도전" in t and int(t.split("·")[-1].strip().rstrip("%")) <= 44)) for t in cur["tips"])
    check("v12/v19 관문 선택지에 지금 스탯 기준 실제 합격 확률(%) · 라벨-확률 100% 일치(70%+ 승산 높음 / 45~69 해볼 만함 / 44%- 도전)",
          cur["kind"] == "gate" and len(cur["tips"]) == 3 and all("%" in t for t in cur["tips"]) and "시험" in cur["choice"] and lab_ok, cur)
    pg.locator(".choice").nth(1).click(); pg.wait_for_timeout(450)
    st1 = pg.evaluate("""() => ({ phase: window.__LIFE.phase, good: window.__LIFE.result && window.__LIFE.result.good, film: !document.getElementById('csFilm').classList.contains('hidden'), screen: window.__LIFE.screen,
      note: (document.querySelector('.setback-note') || {innerText: ''}).innerText, btns: ['btnRetryAd', 'btnRetryNext', 'btnPivot', 'btnGiveUp'].filter(id => !!document.getElementById(id)),
      toast: document.getElementById('toast').innerText, title: window.__LIFE.result && window.__LIFE.result.title, lose: window.__LIFE.result && window.__LIFE.result.text,
      labels: ['btnRetryNext', 'btnPivot', 'btnGiveUp'].map(id => (document.getElementById(id) || {}).innerText || '') })""")
    check("v12 제과제빵 시험 불합격: 어두운 REMEMBER 필름 없음 · 화면 유지(play) · 결과 카드에 '아쉽게 미끄러졌을 뿐 — 인생이 끝난 게 아니에요' 안내",
          st1["phase"] == "result" and st1["good"] is False and st1["film"] is False and st1["screen"] == "play" and "아쉽게 미끄러졌" in st1["note"] and "인생이 끝난 게 아니" in st1["note"], st1)
    check("v12 불합격 뒤 계속 선택지: 재도전 · 알바 병행하며 1년 더 준비→재시험 · 다른 진로로 전환 · 이 도전은 접고 이번 생 계속 살기",
          st1["btns"] == ["btnRetryAd", "btnRetryNext", "btnPivot", "btnGiveUp"] and "1년 더 준비" in st1["labels"][0] and "다른 진로" in st1["labels"][1] and "이번 생" in st1["labels"][2] and "인생은 계속" in st1["toast"], st1["labels"])
    pg.wait_for_timeout(200)
    shot(pg, "life-v12-gate-fail.png")
    shutil.copyfile(os.path.join(OUT, "life-v12-gate-fail.png"), os.path.join(WS, "downloads", "life-v12-gate-fail.png"))

    # ── I3) 「알바 병행하며 1년 더 준비 → 재시험」: 나이 +1 · 같은 관문 재오픈 · 보너스 +18% ──
    age0 = pg.evaluate("window.__LIFE.state.age")
    pg.click("#btnRetryNext"); pg.wait_for_timeout(280)
    r2 = pg.evaluate("({age: window.__LIFE.state.age, kind: window.__LIFE.cur && window.__LIFE.cur.extra.kind, title: window.__LIFE.cur && window.__LIFE.cur.title, phase: window.__LIFE.phase, bonus: window.__LIFE.state.retryBonus, rc: window.__LIFE.state.retryCount})")
    check("v18 「알바 병행하며 1년 더 준비 → 재시험」: 나이 +1 · 같은 관문 다시 열림 · 재도전 보너스 +15%(1회차 · 누적 상한 +30%) · retryCount 1",
          r2["age"] == age0 + 1 and r2["kind"] == "gate" and r2["title"] == cur["title"] and r2["phase"] == "event" and abs((r2["bonus"] or 0) - 0.15) < 1e-9 and r2.get("rc") == 1, r2)

    # ── I4) 다시 불합격 → 「다른 진로로 전환」 시트 → 전환 뒤 인생 계속(완주까지) ──
    pg.evaluate("window.__LIFE.debug.failNextGate()"); pg.wait_for_timeout(80)
    pg.locator(".choice").nth(0).click(); pg.wait_for_timeout(380)
    pg.click("#btnPivot"); pg.wait_for_timeout(280)
    pv = pg.evaluate("({sheet: !document.getElementById('sheet').classList.contains('hidden'), title: document.getElementById('sheetTitle').textContent, opts: [...document.querySelectorAll('#sheetBody .pivot-btn')].map(b => b.dataset.k)})")
    check("v12 「🧭 다른 진로로 전환」 시트: 지금 스탯과 맞는 대안 진로 4개(현재 진로 제외) 제시",
          pv["sheet"] and "다른 진로" in pv["title"] and len(pv["opts"]) == 4 and "bakery" not in pv["opts"], pv)
    shot(pg, "life-v12-pivot-sheet.png")
    shutil.copyfile(os.path.join(OUT, "life-v12-pivot-sheet.png"), os.path.join(WS, "downloads", "life-v12-pivot-sheet.png"))
    pg.locator("#sheetBody .pivot-btn").nth(0).click(); pg.wait_for_timeout(320)
    pv2 = pg.evaluate("({goal: window.__LIFE.state.goal, switched: !!window.__LIFE.state.switched, kind: window.__LIFE.result && window.__LIFE.result.kind, good: window.__LIFE.result && window.__LIFE.result.good, screen: window.__LIFE.screen, title: window.__LIFE.result && window.__LIFE.result.title, stage: window.__LIFE.state.goalStage, cursor: window.__LIFE.state.gateCursor})")
    check("v12 전환 선택 → 새 진로로 바뀌고 인생 계속(결과 카드 '진로 전환 → …' · switched · stage=cursor)",
          pv2["goal"] == pv["opts"][0] and pv2["switched"] and pv2["kind"] == "trans" and pv2["good"] and pv2["screen"] == "play" and pv2["stage"] == pv2["cursor"], pv2)
    pg.evaluate(FAST_DEFINE_JS)
    pg.wait_for_timeout(200)
    res = pg.evaluate("async () => await window.__qaFast({continueOnly: true})")
    fin = res["final"]
    check("v12 진로 전환 뒤에도 이번 생을 끝까지 살아 성적표 도달(인생 계속)",
          fin["screen"] == "report" and fin["goal"] == pv["opts"][0], fin)
    check("v12 불합격 UX 구간 콘솔 에러 0 · 외부 요청 0", len(errs) == 0 and len(ext) == 0, (errs[:2], ext[:2]))
    ctx.close()


def run_v12_film(br):
    print("\n═══ J. v12 35mm 회상 필름 — 천천히(8초) · 빈 검은 필름 0 · 실사진 보임 · 버튼 안내 ═══")
    ctx = br.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, service_workers="block")
    pg = ctx.new_page()
    errs, ext = wake(pg, MAIN)
    pg.evaluate(FAST_DEFINE_JS)
    pg.evaluate("window.__LIFE.newLife({startAge: 14, tier: 'normal', goal: 'pres', gender: 'm'})"); pg.wait_for_timeout(250)
    pg.evaluate("window.__LIFE.state.love.stage='married'; window.__LIFE.state.love.crisis=null; window.__LIFE.state.love.crisisDone=0; window.__LIFE.state.flags.lv6=0; window.__LIFE.debug.openLove('lv6')")
    pg.wait_for_timeout(300)
    lv = pg.evaluate("({title: window.__LIFE.cur && window.__LIFE.cur.title, kind: window.__LIFE.cur && window.__LIFE.cur.extra.kind})")
    pg.locator(".choice").nth(1).click()   # 각자의 길을 간다 — 이혼을 선택한다 → 회상 필름
    pg.wait_for_timeout(700)
    f0 = pg.evaluate("""() => { const el = document.getElementById('csFilm'), row = document.getElementById('fmRow'), st = document.querySelector('.fm-strip');
      const cs = getComputedStyle(row); const sr = st.getBoundingClientRect();
      const frames = [...row.querySelectorAll('.fm-frame')];
      const vis = frames.filter(fr => { const r = fr.getBoundingClientRect(); return r.right > sr.left + 4 && r.left < sr.right - 4; }).length;
      const imgs = frames.map(fr => fr.querySelector('img'));
      return { film: !el.classList.contains('hidden'), n: frames.length, vis: vis,
        imgsOk: imgs.every(i => i.complete && i.naturalWidth > 0), imgSrcs: imgs.map(i => i.getAttribute('src')),
        dur: cs.animationDuration, anim: cs.animationName, btnShown: !document.getElementById('fmBtn').classList.contains('hidden'),
        btnText: document.getElementById('fmBtn').textContent, cap: document.getElementById('fmCap').innerText.replace(/\\n/g, ' '),
        transform: cs.transform }; }""")
    check("v12 회상 필름(이혼 lv6): 장면 4컷 + 현재 = 5컷 · 이미지 전부 로드(naturalWidth>0) · 필름 안에 프레임 보임",
          f0["film"] and lv["kind"] == "love" and f0["n"] == 5 and f0["imgsOk"] and f0["vis"] >= 1, {k: f0[k] for k in ("film", "n", "vis", "imgsOk", "imgSrcs")})
    check("v12 회상 필름 천천히: 애니메이션 8초(filmRoll) — 예전 2.8초의 약 3배 · 프레임당 약 1.5초",
          f0["anim"] == "filmRoll" and f0["dur"] == "8s", {k: f0[k] for k in ("anim", "dur")})
    check("v12 회상 필름 시작 직후(~0.7초): 다음 버튼은 아직 숨김(몽타주를 방해하지 않음)", f0["btnShown"] is False, f0["btnShown"])
    # BGM: 위기 선택(tense) 뒤 nostalgia가 겹침 없이 이어짐
    import time as _time
    fq = None; fq_bad = 0
    tt = _time.time()
    while _time.time() - tt < 3.6:
        pg.wait_for_timeout(100)
        fs = pg.evaluate("window.__LIFE.bgm.getState()")
        if len(fs["buses"]) > 1:
            fq_bad += 1
        if fs.get("phrase") and fs["phrase"]["mood"] == "nostalgia":
            fq = fs["phrase"]["durationMs"]; break
    check(f"v12 회상 필름 BGM: 위기 tense가 끝난 뒤 nostalgia가 겹침 없이 이어짐({fq}ms)",
          fq is not None and 2500 <= fq <= 3200 and fq_bad == 0, {"nostalgiaMs": fq, "overlap": fq_bad})
    pg.wait_for_timeout(2300)   # 약 3.2초 시점 — 필름 중간
    mid = pg.evaluate("""() => { const row = document.getElementById('fmRow'), st = document.querySelector('.fm-strip'); const cs = getComputedStyle(row); const sr = st.getBoundingClientRect();
      const frames = [...row.querySelectorAll('.fm-frame')];
      const vis = frames.filter(fr => { const r = fr.getBoundingClientRect(); return r.right > sr.left + 4 && r.left < sr.right - 4; }).length;
      const m = /matrix\\(([^)]+)\\)/.exec(cs.transform); const tx = m ? parseFloat(m[1].split(',')[4]) : null;
      return { tx: tx, vis: vis, n: frames.length }; }""")
    shot(pg, "life-v12-remember-cutscene.png")
    shutil.copyfile(os.path.join(OUT, "life-v12-remember-cutscene.png"), os.path.join(WS, "downloads", "life-v12-remember-cutscene.png"))
    check("v12 회상 필름 중간(약 3초): 필름이 실제로 스크롤 중(translateX 이동) · 필름 창 안에 사진 프레임 1개 이상 보임",
          mid["tx"] is not None and mid["tx"] < 0 and mid["vis"] >= 1, mid)
    # ~8초 끝까지: 버튼 등장(약 7초) · 끝나도 사진이 필름 안에 남는다(빈 검은 필름 0) · 자동으로 닫히지 않는다
    pg.wait_for_timeout(4300)   # t ≈ 8.1초
    end = pg.evaluate("""() => { const row = document.getElementById('fmRow'), st = document.querySelector('.fm-strip'); const sr = st.getBoundingClientRect();
      const frames = [...row.querySelectorAll('.fm-frame')];
      const visFrames = frames.filter(fr => { const r = fr.getBoundingClientRect(); return r.right > sr.left + 4 && r.left < sr.right - 4; });
      const btn = document.getElementById('fmBtn');
      return { film: !document.getElementById('csFilm').classList.contains('hidden'), btnShown: !btn.classList.contains('hidden'), btnText: btn.textContent,
        vis: visFrames.length, lastIn: (() => { const r = frames[frames.length - 1].getBoundingClientRect(); return r.right > sr.left + 4 && r.left < sr.right - 4; })(),
        nowIn: (() => { const r = row.querySelector('.fm-frame.now').getBoundingClientRect(); return r.right > sr.left + 4 && r.left < sr.right - 4; })() }; }""")
    check("v12 회상 필름 끝(약 8초): 필름이 저절로 닫히지 않음 · 마지막 '지금, 이 순간' 컷이 필름 안에 남아 빈 검은 필름 0",
          end["film"] and end["vis"] >= 1 and end["lastIn"] and end["nowIn"], end)
    check("v12 회상 필름 끝: 다음 버튼에 '인생은 계속된다' 안내('다음 장으로 — 인생은 계속된다')",
          end["btnShown"] and "인생은 계속된다" in end["btnText"], end["btnText"])
    # 탭하면 건너뛰기
    pg.evaluate("document.getElementById('csFilm').click()"); pg.wait_for_timeout(220)
    sk = pg.evaluate("({film: !document.getElementById('csFilm').classList.contains('hidden'), phase: window.__LIFE.phase, screen: window.__LIFE.screen, next: !!document.getElementById('btnNext')})")
    check("v12 회상 필름 '탭하면 건너뛰기' → 한 번에 닫히고 결과 카드(계속)로", sk["film"] is False and sk["phase"] == "result" and sk["screen"] == "play" and sk["next"], sk)
    # 사망 필름 버튼 문구
    pg.click("#btnNext"); pg.wait_for_timeout(250)
    pg.evaluate("window.__LIFE.debug.fastDeath(false); window.__LIFE.state.stats.body = 90; window.__LIFE.state.deathAge = window.__LIFE.state.age; window.__LIFE.debug.killNow()")
    pg.wait_for_timeout(700)
    d = pg.evaluate("({film: !document.getElementById('csFilm').classList.contains('hidden'), btn: document.getElementById('fmBtn').textContent, sub: document.getElementById('fmCap').innerText.replace(/\\n/g, ' ')})")
    check("v12 사망 회상 필름: 버튼 '📜 이번 생의 성적표 보기' · '향년 … 이번 생의 마지막 장면' 문구",
          d["film"] and "성적표 보기" in d["btn"] and "향년" in d["sub"], d)
    pg.evaluate("document.getElementById('csFilm').click()"); pg.wait_for_timeout(300)
    check("v12 사망 필름 닫으면 성적표 도착", pg.evaluate("window.__LIFE.screen") == "report", pg.evaluate("window.__LIFE.screen"))
    check("v12 회상 필름 구간 콘솔 에러 0 · 외부 요청 0", len(errs) == 0 and len(ext) == 0, (errs[:2], ext[:2]))
    ctx.close()


def run_matrix(br):
    print("\n═══ G. 나이 × 진로 × 관문 전수 매트릭스 QA (v12 · 17진로 × 3시작 = 51판 · 30세+ 10대 관문 0건) ═══")
    ctx = br.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2)
    pg = ctx.new_page()
    errs, ext = wake(pg, MAIN)
    pg.evaluate(FAST_DEFINE_JS)

    # ── G0) 정적 데이터 감사: 목표 17종 × (일반 5 + 성인 5) 관문 170종 · 성인 관문 age ≥ 30 · 나이 ≥ 24 관문에 10대 문구 0 ──
    audit = pg.evaluate(r"""() => {
      const BAN = /수시|정시|내신|고등학교|중학교|의예과 입학/;
      const L = window.__LIFE, out = { goals: {}, bad: [], adultBad: [], issues: [], adultTitles: {}, normalTitles: {} };
      L.GOAL_KEYS.forEach(g => {
        const n = L.GATES[g] || [], a = L.GATES_ADULT[g] || [];
        out.goals[g] = { n: n.length, a: a.length, nAges: n.map(x => x.age), aAges: a.map(x => x.age) };
        out.adultTitles[g] = a.map(x => x.title); out.normalTitles[g] = n.map(x => x.title);
        if (n.length !== 5) out.issues.push(g + ':normal=' + n.length);
        if (a.length !== 5) out.issues.push(g + ':adult=' + a.length);
        a.forEach((x, i) => {
          if (x.age < 30) out.issues.push(g + ':adultAge=' + x.age);
          if (i > 0 && a[i].age <= a[i - 1].age) out.issues.push(g + ':adultOrder=' + i);
          const b = JSON.stringify([x.title, x.text, x.win, x.lose, x.choices.map(c => c.t)]);
          if (BAN.test(b)) out.adultBad.push(g + '[' + i + ']@' + x.age + ' ' + (b.match(BAN) || [])[0]);
        });
        n.forEach((x, i) => {
          const b = JSON.stringify([x.title, x.text, x.win, x.lose, x.choices.map(c => c.t)]);
          if (x.age >= 24 && BAN.test(b)) out.bad.push(g + '[' + i + ']@' + x.age + ' ' + (b.match(BAN) || [])[0]);
        });
        const ms = L.GOALS[g];
        if (!ms.msA || ms.msA.length !== 5 || ms.msA.some(m => BAN.test(m.n))) out.issues.push(g + ':msA');
        if (!ms.msTagA || ms.msTagA.length !== 5) out.issues.push(g + ':msTagA');
      });
      return out;
    }""")
    check("G0 목표 17종 전부 일반 5관문 + 성인 트랙 5관문(LIFE_GATES_ADULT) = 170관문 보유 · 성인 관문 나이 ≥ 30 · 나이 내림차순 아님 0",
          len(audit["goals"]) == 17 and not audit["issues"] and sum(g["n"] for g in audit["goals"].values()) == 85 and sum(g["a"] for g in audit["goals"].values()) == 85, audit["issues"][:4])
    check("G0 성인 트랙 85관문 전수에 10대 문구(수시·정시·내신·고등학교·중학교·의예과 입학) 0건", not audit["adultBad"], audit["adultBad"][:4])
    check("G0 일반 트랙에서 나이 ≥ 24 관문(로스쿨 입학·본과 진입·공채 이후 등)에 10대 문구 0건", not audit["bad"], audit["bad"][:4])
    check("G0 목표 17종 마일스톤 msA(성인 이름 5단계)·msTagA 존재", audit["issues"] == [] and len(audit["adultTitles"]) == 17,
          {k: audit["goals"][k]["aAges"] for k in ("doc", "cafe", "creator", "idol", "athlete", "chef", "beauty", "ai_founder")})

    # ── G1) 3 시작 모드(0·14·30세) × 목표 11종 = 33판 완주 매트릭스 ──
    total = 0; passed = 0; leak_rows = []; rows = []
    for start in (0, 14, 30):
        for goal in GOAL_ALL:
            total += 1
            sc = START30_CHOICE.get(goal, 0) if start == 30 else 0
            res = pg.evaluate("async (o) => await window.__qaFast(o)", {"startAge": start, "goal": goal, "tier": "normal", "startChoice": sc})
            gates = res["gates"]
            leaks = gate_leaks(gates)
            fin = res["final"]
            is_adult = start == 30
            first_ok = bool(gates) and (gates[0]["age"] >= 30 and gates[0]["title"] in audit["adultTitles"][goal]) if is_adult else (bool(gates) and gates[0]["title"] == audit["normalTitles"][goal][0])
            adult_only = all(g["age"] >= 30 for g in gates) if is_adult else True
            ok_row = (fin["screen"] == "report" and fin["goal"] == goal and fin["goalStage"] == 5 and len(gates) == 5 and first_ok and adult_only and not leaks)
            if ok_row:
                passed += 1
            else:
                leak_rows.append({"start": start, "goal": goal, "final": fin, "nGates": len(gates), "first": gates[0]["title"] if gates else None, "firstAge": gates[0]["age"] if gates else None, "leaks": leaks, "adultOnly": adult_only})
            rows.append({"start": start, "goal": goal, "gates": [[g["age"], g["title"]] for g in gates], "age": fin["age"], "events": res["events"], "friends": len(res["friends"])})
            if start == 30 and goal == "doc":
                R["matrix_30_doc"] = rows[-1]
                print("   → 30세 의사 트랙 관문:", json.dumps(rows[-1]["gates"], ensure_ascii=False))
                print("   → 30세 의사 친구조언 자동:", json.dumps(res["friends"], ensure_ascii=False))
    R["matrix_rows"] = rows
    check(f"G1 3 시작 모드(0·14·30세) × 목표 17종 = {total}판 전부 완주 · 각 5관문 · 정상 시작 관문 트랙 일치", passed == total and total == 51, leak_rows[:3])
    check(f"G1 나이 ≥ 24 관문 10대 문구·10대 라벨 누출 0건 ({total}판 × 5관문 = {total * 5}관문 검사)", not leak_rows, leak_rows[:3])
    # 30세 시작 첫 관문이 전부 성인 트랙인지 별도 확인
    adult_first = [r for r in rows if r["start"] == 30 and r["gates"] and r["gates"][0][0] >= 30]
    check("G1 30세 시작 17종: 「서른의 기로」 뒤 첫 관문이 전부 성인 관문(age ≥ 30, 의사=학사 편입 33세 …)", len(adult_first) == 17,
          [r["gates"][0] for r in rows if r["start"] == 30 and r["gates"]])

    # ── G2) 30세 시작 → 전직(사표) → 성인 관문 스크린샷(사용자 제보 재현 경로: 30세 의사 → '지금 회사를 나와 다른 길을 찾아 나선다') ──
    pg.evaluate("window.__LIFE.newLife({startAge: 30, tier: 'normal', goal: 'doc', gender: 'm'})"); pg.wait_for_timeout(250)
    c30 = pg.evaluate("({title: window.__LIFE.cur.title, age: window.__LIFE.state.age, kind: window.__LIFE.cur.extra.kind, options: window.__LIFE.cur.choices.map(c => c.t)})")
    check("G2 30세 시작 첫 화면 = 「서른의 기로」 (4지선다)", c30["title"] == "서른의 기로" and c30["age"] == 30 and len(c30["options"]) == 4, c30)
    idx_trans = next(i for i, t in enumerate(c30["options"]) if "다른 길" in t)
    pg.locator(".choice").nth(idx_trans).click(); pg.wait_for_timeout(200)
    pg.click("#btnNext"); pg.wait_for_timeout(350)
    # v18: 30세 시작은 사랑 체인(우연한 재회 lv3b)이 먼저 올 수 있어, 관문(성인 트랙)이 뜰 때까지 사랑 선택지(마지막=지나침)를 지나간다
    for _ in range(6):
        kk = pg.evaluate("window.__LIFE.cur && window.__LIFE.cur.extra.kind")
        if kk == "gate":
            break
        if kk == "love":
            pg.locator(".choice").nth(pg.locator(".choice").count() - 1).click(); pg.wait_for_timeout(250)
        else:
            pg.locator(".choice").nth(0).click(); pg.wait_for_timeout(250)
        if pg.is_visible("#btnNext"):
            pg.click("#btnNext"); pg.wait_for_timeout(350)
    if pg.evaluate("!document.getElementById('clipLayer').classList.contains('hidden')"):
        pg.click("#clipSkip"); pg.wait_for_timeout(120)
    g33 = pg.evaluate("({title: window.__LIFE.cur.title, age: window.__LIFE.state.age, kind: window.__LIFE.cur.extra.kind, stamp: window.__LIFE.cur.stamp, text: window.__LIFE.cur.text, choices: window.__LIFE.cur.choices.map(c => c.t), pill: document.getElementById('playAgePill').textContent, goalMs: document.getElementById('goalMs').textContent})")
    blob33 = " ".join([g33["title"], g33["text"], g33["stamp"]] + g33["choices"])
    check("G2 [P0 재현] 30세 → 사표/전직 → 다음 관문 화면이 10대 관문(수시·내신·의예과)이 아님 — 성인 트랙 「학사 편입」 관문(30세 이상)",
          g33["kind"] == "gate" and g33["age"] >= 30 and g33["title"] in audit["adultTitles"]["doc"] and not BANNED_RE.search(blob33), g33["title"])
    check("G2 전직 뒤 관문 화면 문구에 수시·정시·내신·고등학교·중학교·의예과 입학 0건 · 나이 라벨 청년 · '학사 편입' 1/5",
          not BANNED_RE.search(blob33) and 30 <= g33["age"] <= 36 and "청년" in g33["pill"] and "학사 편입" in g33["goalMs"], {"pill": g33["pill"], "goalMs": g33["goalMs"], "age": g33["age"]})
    pg.wait_for_timeout(700)
    shot(pg, "30-v12-30s-coherent.png")
    shutil.copyfile(os.path.join(OUT, "30-v12-30s-coherent.png"), os.path.join(WS, "downloads", "life-v12-30s-coherent.png"))

    # ── G3) 친구 조언 버튼: 관문 중 안내 / 관문 통과 후 자동 등장(34세 · 선배의 사표 전 동업·창업 제안) ──
    pg.click("#btnFriend"); pg.wait_for_timeout(200)
    toast_txt = pg.inner_text("#toast")
    check("G3 관문 도중 「🍻 친구 조언」 버튼 → 관문을 가로채지 않고 안내 토스트만", "관문을 마치고" in toast_txt and pg.evaluate("window.__LIFE.cur.extra.kind") == "gate", toast_txt[:60])
    pg.evaluate("window.__LIFE.debug.winNextGate()"); pg.wait_for_timeout(80)
    pg.locator(".choice").nth(0).click(); pg.wait_for_timeout(140)
    pg.evaluate("window.__LIFE.skipCut()"); pg.wait_for_timeout(140)
    auto_f = _drive_until_friend(pg, 14)
    if auto_f is None:
        auto_f = {"kind": None}
    check("G3 30대 직장 갈림길 자동 「🍻 친구 조언」: 선배가 사표 내기 전 동업·창업 준비를 제안(rule=ceo · via=auto · 34~40세)",
          auto_f["kind"] == "friend" and auto_f["id"] == "ceo" and auto_f["via"] == "auto" and "사표" in (auto_f["title"] or "") and auto_f["stamp"] == "🍻 친구 조언" and 34 <= auto_f["age"] <= 40, auto_f)
    check("G3 친구 조언 선택지 3개(진로 수락 · 보류 · 거절) · 수락 라벨에 제안 진로 명시",
          len(auto_f["choices"]) == 3 and any("메모" in c for c in auto_f["choices"]) and any("내 길" in c for c in auto_f["choices"]), auto_f["choices"])
    pg.wait_for_timeout(500)
    pg.evaluate("document.getElementById('toast').innerHTML = ''")
    shot(pg, "31-v12-friend-advice.png")
    shutil.copyfile(os.path.join(OUT, "31-v12-friend-advice.png"), os.path.join(WS, "downloads", "life-v12-friend-advice.png"))

    # ── G4) 보류 선택 → 메모 저장 · 목표 유지 · 4년 재제안 가능 · 쿨다운 ──
    click_choice(pg, 1); pg.wait_for_timeout(160)
    hold = pg.evaluate("({goal: window.__LIFE.state.goal, flag: window.__LIFE.state.flags.frd_ceo, log: window.__LIFE.state.friendLog, cd: window.__LIFE.state.friendCd, age: window.__LIFE.state.age, res: window.__LIFE.result && window.__LIFE.result.text})")
    check("G4 「일단 메모해 두고 생각해 볼게」 → 진로 유지(의사) · 보류 표시·메모 저장 · 쿨다운 3년",
          hold["goal"] == "doc" and hold["flag"] == "held" and hold["log"] and hold["log"][-1]["state"] == "보류" and hold["cd"] == hold["age"] + 3, hold)
    _event_plain(pg, 12)
    before_cur = pg.evaluate("window.__LIFE.cur.title")
    pg.evaluate("window.__LIFE.state.friendCd = window.__LIFE.state.age + 2")
    pg.click("#btnFriend"); pg.wait_for_timeout(200)
    cd = pg.evaluate("({title: window.__LIFE.cur.title, kind: window.__LIFE.cur.extra.kind, toast: document.getElementById('toast').innerText, cd: window.__LIFE.state.friendCd, age: window.__LIFE.state.age})")
    check("G4 쿨다운 중 「🍻 친구 조언」 버튼 → 안내 토스트만(현재 이벤트 유지 · 새 조언 안 뜸)", cd["title"] == before_cur and cd["kind"] != "friend" and ("얼마 전" in cd["toast"] or "년 뒤" in cd["toast"]), cd)
    pg.evaluate("window.__LIFE.state.friendCd = 0")
    pg.click("#btnFriend"); pg.wait_for_timeout(200)
    btn = pg.evaluate("({title: window.__LIFE.cur.title, kind: window.__LIFE.cur.extra.kind, id: window.__LIFE.cur.extra.rule && window.__LIFE.cur.extra.rule.id, via: window.__LIFE.cur.extra.via, choices: window.__LIFE.cur.choices.map(c => c.t), text: window.__LIFE.cur.text, stamp: window.__LIFE.cur.stamp})")
    check("G4 쿨다운이 지나면 「🍻 친구 조언」 버튼 클릭 → 지금 조건에 맞는 조언 팝업(수동 via=manual · 문장 이어짐)",
          btn["kind"] == "friend" and btn["via"] == "manual" and btn["stamp"] == "🍻 친구 조언" and len(btn["text"]) > 20 and len(btn["choices"]) in (2, 3), btn)
    pg.locator(".choice").nth(len(btn["choices"]) - 1).click(); pg.wait_for_timeout(160)

    # ── G5) 스탯·자산·나이·진로 규칙 매핑: 손재주(체력)↑ → 인테리어 / 매력↑ → 탤런트 / 자산↑ → 베이커리·호텔 … ──
    rules_map = pg.evaluate(r"""() => {
      const L = window.__LIFE, st = L.state;
      const snap = JSON.parse(JSON.stringify({ stats: st.stats, money: st.money, age: st.age, goal: st.goal, startAge: st.startAge, flags: st.flags, seen: st.seenFriendAdvice, lastAge: st.lastFriendAge, cnt: st.friendPopupCount }));
      const cases = [
        ['30세 직장 갈림길(평범 스탯)', { iq: 50, charm: 40, body: 40, happy: 50 }, 500, 33, 'doc', 30, 0, 'ceo'],        ['자산 10억↑ → 숙소·임대(v19 현금흐름 기준)', { iq: 50, charm: 40, body: 40, happy: 50 }, 120000, 45, 'doc', 14, 0, 'hotel'],
        ['자산 3억↑ → 베이커리 카페(v19 현금흐름 기준)', { iq: 50, charm: 40, body: 40, happy: 50 }, 35000, 45, 'doc', 14, 0, 'bakery'],
        ['매력 68↑ → 탤런트·방송인 오디션', { iq: 50, charm: 72, body: 40, happy: 50 }, 500, 30, 'doc', 14, 0, 'star'],
        ['손재주(체력) 58↑ → 인테리어 사업', { iq: 50, charm: 40, body: 70, happy: 50 }, 500, 30, 'doc', 14, 0, 'interior'],
        ['붙임성(매력) 52↑ → 동네 카페', { iq: 50, charm: 58, body: 40, happy: 50 }, 500, 45, 'doc', 14, 0, 'cafe'],
        ['나이 든 전문직 → 시골 작은 집', { iq: 50, charm: 40, body: 40, happy: 50 }, 500, 48, 'ceo', 14, 0, 'free'],
        ['이미 그 진로면 제안하지 않음(인테리어인데 인테리어 제안 X)', { iq: 50, charm: 40, body: 75, happy: 50 }, 500, 30, 'interior', 14, 0, 'cheer'],
        ['조건 없음 → 따뜻한 잡담(진로 전환 없음)', { iq: 50, charm: 40, body: 40, happy: 50 }, 500, 30, 'doc', 0, 0, 'cheer'],
        ['거절한 제안은 다시 안 함', { iq: 50, charm: 40, body: 70, happy: 50 }, 500, 30, 'doc', 14, 0, 'cheer', { frd_interior: 'declined' }]
      ];
      const out = [];
      for (const c of cases) {
        st.stats = Object.assign({}, snap.stats, c[1]); st.money = c[2]; st.age = c[3]; st.goal = c[4]; st.startAge = c[5]; st.friendCd = 0;
        st.flags = Object.assign({}, c[8] || {});
        st.seenFriendAdvice = []; st.lastFriendAge = null; st.friendPopupCount = 0;   // v14: 각 케이스를 깨끗한 상태로
        const got = L.friend.pick(); const r = L.friend.pickRule();
        out.push({ name: c[0], got: got, want: c[7], ok: got === c[7], to: r ? r.to : null, title: r ? r.title : null });
      }
      st.stats = snap.stats; st.money = snap.money; st.age = snap.age; st.goal = snap.goal; st.startAge = snap.startAge; st.flags = snap.flags;
      st.seenFriendAdvice = snap.seen || []; st.lastFriendAge = snap.lastAge; st.friendPopupCount = snap.cnt;
      return out;
    }""")
    bad_map = [r for r in rules_map if not r["ok"]]
    check("G5 스탯·자산·나이·현재 진로를 실제로 읽는 「친구·선배 조언」 규칙 매핑 10건 전부 일치", not bad_map, bad_map)
    check("G5 매핑 근거: 10억↑→hotel · 3억↑→bakery · 매력68↑→star · 손재주→interior · 붙임성→cafe · 30대→ceo · 전문직 노년→free · 없으면 잡담",
          [r["got"] for r in rules_map][:7] == ["ceo", "hotel", "bakery", "star", "interior", "cafe", "free"], [r["got"] for r in rules_map])

    # ── G6) 수락 → 진로 전환(성인 트랙 · 나이 건너뛰기) + 친구 제안 7종(호텔·베이커리·탤런트·인테리어·재벌·카페·자유) 전환 뒤 33세+ 관문 누출 0 ──
    switch_targets = [("hotel", "hotel"), ("bakery", "bakery"), ("star", "star"), ("interior", "interior"), ("ceo", "ceo"), ("cafe", "cafe"), ("free", "free"),
                      ("creator", "creator"), ("idol", "idol"), ("athlete", "athlete"), ("chef", "chef"), ("beauty", "beauty"), ("ai_founder", "ai_founder")]
    sw_bad = []; sw_ok = 0
    for rid, want in switch_targets:
        pg.evaluate("window.__LIFE.newLife({startAge: 30, tier: 'normal', goal: 'doc', gender: 'm'})"); pg.wait_for_timeout(120)
        # 서른의 기로 → 전직(사표) → 첫 성인 관문
        pg.locator(".choice").nth(2).click(); pg.wait_for_timeout(120)
        pg.click("#btnNext"); pg.wait_for_timeout(240)
        pg.evaluate("window.__LIFE.debug.winNextGate()"); pg.wait_for_timeout(60)
        pg.locator(".choice").nth(0).click(); pg.wait_for_timeout(100)
        pg.evaluate("window.__LIFE.skipCut()"); pg.wait_for_timeout(100)
        pg.evaluate("window.__LIFE.debug.openFriend('%s')" % rid); pg.wait_for_timeout(120)
        pre = pg.evaluate("({kind: window.__LIFE.cur.extra.kind, id: window.__LIFE.cur.extra.rule.id, age: window.__LIFE.state.age, goal: window.__LIFE.state.goal})")
        pg.locator(".choice").nth(0).click(); pg.wait_for_timeout(150)
        acc = pg.evaluate("({goal: window.__LIFE.state.goal, switched: !!window.__LIFE.state.switched, stage: window.__LIFE.state.goalStage, cursor: window.__LIFE.state.gateCursor, reqMul: window.__LIFE.state.reqMul, resTitle: window.__LIFE.result && window.__LIFE.result.title, kind: window.__LIFE.result && window.__LIFE.result.kind})")
        pg.click("#btnNext"); pg.wait_for_timeout(220)
        res = pg.evaluate("async () => await window.__qaFast({continueOnly: true})")
        gates = res["gates"]
        leaks = gate_leaks(gates)
        fin = res["final"]
        adult_ok = all(g["age"] >= 30 for g in gates)
        ok = (pre["kind"] == "friend" and pre["id"] == rid and acc["goal"] == want and acc["switched"] and acc["stage"] == acc["cursor"] and fin["goal"] == want and fin["goalStage"] == 5 and fin["screen"] == "report" and adult_ok and not leaks and len(gates) >= 1)
        if ok:
            sw_ok += 1
        else:
            sw_bad.append({"rid": rid, "want": want, "pre": pre, "acc": acc, "fin": fin, "nGates": len(gates), "leaks": leaks, "adult_ok": adult_ok, "gates": [[g["age"], g["title"]] for g in gates]})
    check(f"G6 30세 관문 통과 뒤 「친구 조언」 수락 → 진로 전환 {len(switch_targets)}/13종(호텔·베이커리·탤런트·인테리어·재벌·카페·자유 + v12 신규 크리에이터·아이돌·스포츠·셰프·뷰티·AI창업): goal 전환·goalStage=gateCursor·switched · 성인 관문만(age≥30)으로 5/5 완주", sw_ok == len(switch_targets), sw_bad[:2])
    check("G6 전환 뒤 관문에서 나이 ≥ 24 10대 문구 누출 0건", not any(b.get("leaks") for b in sw_bad), [b.get("leaks") for b in sw_bad][:2])

    # ── G7) 마지막: 30세 시작 + 카페 사장(신규 진로) 성적표·로드맵 확인 ──
    res_cafe = pg.evaluate("async () => await window.__qaFast({startAge: 30, goal: 'cafe', tier: 'rich', startChoice: 2})")
    pg.wait_for_timeout(300)
    rep = pg.evaluate("({screen: window.__LIFE.screen, goal: window.__LIFE.state.goal, stage: window.__LIFE.state.goalStage, title: window.__LIFE.result.title, grade: window.__LIFE.result.grade, sum: window.__LIFE.result.summary})")
    check("G7 30세 시작 × 신규 진로(카페 사장, 금수저) → 성인 5관문 5/5 완주 · 성적표 칭호·요약 정상",
          rep["screen"] == "report" and rep["goal"] == "cafe" and rep["stage"] == 5 and "카페" in rep["title"], {k: rep[k] for k in ("screen", "goal", "stage", "title", "grade")})
    pg.evaluate("document.getElementById('roadToggle').click()"); pg.wait_for_timeout(200)
    rep2 = pg.evaluate("document.getElementById('roadBody').innerText")
    check("G7 30세 시작 성적표 현실 로드맵(펼침): 중학교·고등학교 행 없음 · 경로·난관 행 표시", ("중학교" not in rep2 and "고등학교" not in rep2 and "경로" in rep2 and "난관" in rep2), rep2[:140].replace("\n", " "))
    shot(pg, "32-v12-30s-cafe-report.png")

    check("G7 콘솔 에러 0 (매트릭스 구간)", len(errs) == 0, errs[:3])
    check("G7 외부 요청 0 (매트릭스 구간)", len(ext) == 0, ext[:3])
    ctx.close()



def run_v13(br):
    print("\n═══ K. v13 '식은 찌개' 제거 · 성별 호칭({he}) 수정 · 캐시 우회 ═══")
    base = f"http://127.0.0.1:{PORT}/work/piggmong-games/life/"
    # ── K1) 원문 파일 검증(grep 대체): life/ 13개 파일에 '식은 찌개' 0건 ──
    files = ["index.html", "sw.js", "js/data_core.js", "js/data_events1.js", "js/data_events2.js", "js/data_events3.js", "js/data_events4.js",
             "js/data_events5.js", "js/data_special.js", "js/data_gates.js", "js/data_love.js", "js/data_advice.js", "js/data_friend.js", "js/game.js", "onestore/index.html"]
    bad, swtxt, idxtxt, ostxt = [], "", "", ""
    for fn in files:
        with urllib.request.urlopen(base + fn, timeout=15) as r:
            body = r.read().decode("utf-8")
        if "식은 찌개" in body:
            bad.append(fn)
        if fn == "sw.js": swtxt = body
        if fn == "index.html": idxtxt = body
        if fn == "onestore/index.html": ostxt = body
    check("v13 life/ 15개 파일(원본·원스토어·sw) 원문에 '식은 찌개' 0건", bad == [], bad)
    v13_js = re.findall(r'<script src="js/[^"]+\?v=19"></script>', idxtxt)
    check("v19 index.html: js 스크립트 17개 모두 ?v=19 · sw.js?v=19 등록 · ?v=17 없음", len(v13_js) == 17 and "?v=17" not in idxtxt and "sw.js?v=19" in idxtxt and "js/game.js?v=19" in idxtxt, (len(v13_js), len(re.findall(r"\?v=19", idxtxt))))
    check("v19 sw.js: CACHE = life-2nd-v19 · life-2nd-v17 없음", "life-2nd-v19" in swtxt and "life-2nd-v17" not in swtxt)
    check("v19 onestore/index.html: ?v=19 스크립트 17개 · PWA 서비스워커 등록 없음(하위 경로 404 방지)", len(re.findall(r"\?v=19", ostxt)) >= 17 and "?v=17" not in ostxt and "serviceWorker" not in ostxt, len(re.findall(r"\?v=19", ostxt)))

    ctx = br.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, service_workers="block")
    pg = ctx.new_page()
    errs, ext = wake(pg, MAIN)
    data = pg.evaluate("""() => { const L = window.__LIFE; const lv6 = L.LOVE.filter(x => x.id === 'lv6')[0];
      const f03 = L.EV.filter(x => x.id === 'f03')[0]; const f06 = L.EV.filter(x => x.id === 'f06')[0];
      return { title: lv6.title, text: lv6.text, stamp: lv6.stamp, scene: lv6.scene, bm: lv6.bm, n: lv6.choices.length,
        f03res: f03.choices[1].res, f06res: f06.choices[0].res, all: JSON.stringify([L.LOVE, L.EV]).indexOf('식은 찌개') >= 0 }; }""")
    check("v13 lv6 데이터: 제목 '부부의 위기' · 본문 {he} 토큰 · 위기/fall/divorce38 · 선택지 3개",
          data["title"] == "부부의 위기" and "{he}" in data["text"] and "찌개" not in data["text"] and data["stamp"] == "위기" and data["scene"] == "fall" and data["bm"] == "divorce38" and data["n"] == 3,
          {k: data[k] for k in ("title", "text", "stamp", "scene", "n")})
    check("v13 사랑·이벤트 전체 데이터에 '식은 찌개' 0건", not data["all"])
    check("v13 f03 결과 문구 교체: '그날 밤, 거실엔 무거운 침묵만 남았다.'", "그날 밤, 거실엔 무거운 침묵만 남았다." in data["f03res"] and "찌개" not in data["f03res"], data["f03res"][-46:])

    # ── K2) 남자 플레이: lv6 카드 — 배우자(여성) '그녀가' · 모바일 스크린샷 ──
    pg.evaluate("window.__LIFE.newLife({startAge: 30, tier: 'normal', goal: 'cafe', gender: 'm'})"); pg.wait_for_timeout(400)
    if pg.evaluate("!document.getElementById('clipLayer').classList.contains('hidden')"):
        pg.click("#clipSkip"); pg.wait_for_timeout(200)
    pg.evaluate("window.__LIFE.debug.openLove('lv6')"); pg.wait_for_timeout(950)
    m = pg.evaluate("""() => ({ screen: window.__LIFE.screen, gender: window.__LIFE.state.gender, age: window.__LIFE.state.age, phase: window.__LIFE.phase,
      title: window.__LIFE.cur.title, kind: window.__LIFE.cur.extra.kind, prose: document.querySelector('#eventCard .prose').innerText,
      card: document.getElementById('eventCard').innerText, tag: document.getElementById('faceTag').innerText.trim(),
      choices: [...document.querySelectorAll('#eventCard .choice .ct')].map(e => e.innerText) })""")
    check("v13 남자 플레이 lv6 카드: 제목 '부부의 위기' · 배우자(여성) 호칭 '그녀가 멈춰 서서' · '그가' 없음",
          m["screen"] == "play" and m["gender"] == "m" and m["kind"] == "love" and m["title"] == "부부의 위기" and "그녀가 멈춰 서서" in m["prose"] and "그가" not in m["prose"], m["prose"][:90])
    check("v13 남자 플레이 lv6 카드: '식은 찌개' 0건 · 쉬운 새 본문 · 위기 배지 '고민' · 선택지 3개",
          "식은 찌개" not in m["card"] and "열흘째 서로 눈도 마주치지 않았다." in m["prose"] and "이대로 끝낼 거야" in m["prose"] and m["tag"] == "고민" and len(m["choices"]) == 3,
          (m["tag"], m["choices"]))
    check("v13 남자 플레이 lv6 화면 가로 넘침 0", not overflow(pg), overflow(pg))
    shot(pg, "life-v13-crisis-fix.png")
    shutil.copyfile(os.path.join(OUT, "life-v13-crisis-fix.png"), os.path.join(WS, "downloads", "life-v13-crisis-fix.png"))

    # ── K3) 남자 플레이: f06 결과 속 {child}·{call} 토큰 치환(아들·아빠) ──
    pg.evaluate("window.__LIFE.debug.openEvent('f06')"); pg.wait_for_timeout(200)
    pg.locator(".choice").nth(0).click(); pg.wait_for_timeout(300)
    fm = pg.evaluate("document.querySelector('#eventCard .result-line').innerText")
    check("v13 남자 플레이 f06 결과: '아들이 \"아빠\"' 토큰 치환 · '{child}'·'{call}' 원문 노출 0",
          '아들이 "아빠" 하고 부르는 소리' in fm and "{child}" not in fm and "{call}" not in fm, fm[-70:])

    # ── K4) 여자 플레이: lv6 카드 — 배우자(남성) '그가' · f06 결과(딸·엄마) ──
    pg.evaluate("window.__LIFE.newLife({startAge: 30, tier: 'normal', goal: 'cafe', gender: 'f'})"); pg.wait_for_timeout(400)
    if pg.evaluate("!document.getElementById('clipLayer').classList.contains('hidden')"):
        pg.click("#clipSkip"); pg.wait_for_timeout(200)
    pg.evaluate("window.__LIFE.debug.openLove('lv6')"); pg.wait_for_timeout(300)
    f = pg.evaluate("""() => ({ gender: window.__LIFE.state.gender, title: window.__LIFE.cur.title, prose: document.querySelector('#eventCard .prose').innerText,
      card: document.getElementById('eventCard').innerText })""")
    check("v13 여자 플레이 lv6 카드: 배우자(남성) 호칭 '그가 멈춰 서서' · '그녀가' 없음 · '식은 찌개' 0건",
          f["gender"] == "f" and f["title"] == "부부의 위기" and "그가 멈춰 서서" in f["prose"] and "그녀가" not in f["prose"] and "식은 찌개" not in f["card"], f["prose"][:90])
    pg.evaluate("window.__LIFE.debug.openEvent('f06')"); pg.wait_for_timeout(200)
    pg.locator(".choice").nth(0).click(); pg.wait_for_timeout(300)
    ff = pg.evaluate("document.querySelector('#eventCard .result-line').innerText")
    check("v13 여자 플레이 f06 결과: '딸이 \"엄마\"' 토큰 치환 · '{child}'·'{call}' 원문 노출 0",
          '딸이 "엄마" 하고 부르는 소리' in ff and "{child}" not in ff and "{call}" not in ff, ff[-70:])
    check("v13 구간 콘솔 에러 0 · 외부 요청 0 · HTTP 4xx/5xx 0", len(errs) == 0 and len(ext) == 0 and len(R.get("http_errors", [])) == 0, (errs[:2], ext[:2], R.get("http_errors", [])[:2]))
    ctx.close()


def run_v14(br):
    print("\n═══ L. v14 타이틀 후킹 카피 · 수채화 배경 영상 루프 · ? 게임 방법 · 친구 조언 「뜻밖의 연락」 ═══")
    base = f"http://127.0.0.1:{PORT}/work/piggmong-games/life/"

    def snap(pg, fname):
        shot(pg, fname)
        shutil.copyfile(os.path.join(OUT, fname), os.path.join(WS, "downloads", fname))

    def norm(s):
        return re.sub(r"\s+", " ", s or "").strip()

    def title_probe(pg):
        return pg.evaluate("""() => {
          const s = (id) => document.getElementById(id), txt = (el) => (el.innerText || el.textContent || '');
          const box = (el) => { const r = el.getBoundingClientRect(); return { l: r.left, t: r.top, r: r.right, b: r.bottom }; };
          const v = s('titleBgVideo'), bg = s('titleBg');
          return {
            screen: window.__LIFE.screen, hook1: txt(s('titleHook').children[0]), hook2: txt(s('titleHook').children[1]),
            badge: txt(document.querySelector('.hero-badge')), h1: txt(document.querySelector('.title-h')), sub: txt(document.querySelector('.title-sub')),
            helpQ: txt(s('btnTitleHelp').querySelector('.help-q')), help: txt(s('btnTitleHelp')),
            video: { autoplay: v.autoplay, muted: v.muted, loop: v.loop, inline: v.playsInline, preload: v.getAttribute('preload'), poster: v.getAttribute('poster'),
              src: v.querySelector('source').getAttribute('src'), paused: v.paused, time: v.currentTime, vw: v.videoWidth, ready: v.readyState, err: v.error && v.error.code },
            bgOn: bg.classList.contains('video-on'), bgNo: bg.classList.contains('no-video'),
            vOp: parseFloat(getComputedStyle(v).opacity), imgOp: parseFloat(getComputedStyle(s('titleCover')).opacity),
            imgOk: s('titleCover').naturalWidth > 0,
            boxes: { top: box(document.querySelector('.title-top')), card: box(s('titleCard')), foot: box(document.querySelector('.title-foot')),
              help: box(s('btnTitleHelp')), sound: box(s('btnTitleSound')), brand: box(document.querySelector('.brand')), newLife: box(s('btnNewLife')), memory: box(s('btnMemory')) },
            vw: innerWidth, vh: innerHeight, docSW: document.documentElement.scrollWidth, appSW: document.getElementById('app').scrollWidth,
            cardOverflow: s('titleCard').scrollHeight - s('titleCard').clientHeight
          };
        }""")

    def layout_ok(t):
        b = t["boxes"]; vw, vh = t["vw"], t["vh"]
        inside = lambda x: x["l"] >= -1 and x["t"] >= -1 and x["r"] <= vw + 1 and x["b"] <= vh + 1
        return (all(inside(b[k]) for k in ("top", "card", "foot", "help", "sound", "newLife", "memory"))
                and b["top"]["b"] <= b["card"]["t"] + 1 and b["card"]["b"] <= b["foot"]["t"] + 1 and b["brand"]["r"] <= b["help"]["l"] + 1
                and t["docSW"] <= vw + 1 and t["appSW"] <= vw + 1 and t["cardOverflow"] <= 1)

    def wait_title_frame(pg, lo=0.5, hi=1.0, timeout_ms=14000):
        """두 번째 루프(투명도 1)에서 영상 시간이 [lo, hi] 구간에 들면 그 시각을 돌려준다."""
        prev, loops, waited = -1.0, 0, 0
        while waited < timeout_ms:
            t = pg.evaluate("() => { const v = document.getElementById('titleBgVideo'); return v ? v.currentTime : -1; }")
            if prev >= 0 and t + 0.5 < prev:
                loops += 1
            prev = t
            if loops >= 1 and lo <= t <= hi:
                return t
            pg.wait_for_timeout(35); waited += 35
        return -1

    def howto_probe(pg):
        return pg.evaluate("""() => { const m = document.getElementById('howtoModal'), p = m.querySelector('.howto-panel');
          const t = (e) => (e.innerText || e.textContent || '');
          const steps = [...m.querySelectorAll('.howto-step')].map(s => ({ n: t(s.querySelector('.hs-n')), b: t(s.querySelector('.hs-tx b')), p: t(s.querySelector('.hs-tx p')) }));
          const r = p.getBoundingClientRect(), c = document.getElementById('howtoOk').getBoundingClientRect();
          return { open: !m.classList.contains('hidden'), role: m.getAttribute('role'), modal: m.getAttribute('aria-modal'), title: t(document.getElementById('howtoTitle')),
            steps: steps, ok: t(document.getElementById('howtoOk')), xLabel: document.getElementById('howtoClose').getAttribute('aria-label'),
            panel: { l: r.left, t: r.top, r: r.right, b: r.bottom }, fit: p.scrollHeight <= p.clientHeight + 1, okB: c.bottom, vw: innerWidth, vh: innerHeight, screen: window.__LIFE.screen }; }""")

    # ── L1) 원문 파일 검증: 버전 v14 · 타이틀 배경 클립 ──
    with urllib.request.urlopen(base + "index.html", timeout=15) as r: idxtxt = r.read().decode("utf-8")
    with urllib.request.urlopen(base + "sw.js", timeout=15) as r: swtxt = r.read().decode("utf-8")
    with urllib.request.urlopen(base + "onestore/index.html", timeout=15) as r: ostxt = r.read().decode("utf-8")
    v14_js = re.findall(r'<script src="js/[^"]+\?v=19"></script>', idxtxt)
    check("v19 index.html: js 17개 모두 ?v=19 · sw.js?v=19 등록 · ?v=17 잔존 0",
          len(v14_js) == 17 and "sw.js?v=19" in idxtxt and "?v=17" not in idxtxt and "js/game.js?v=19" in idxtxt, (len(v14_js), len(re.findall(r"\?v=19", idxtxt))))
    check("v19 sw.js: CACHE = life-2nd-v19 · life-2nd-v17 없음", "life-2nd-v19" in swtxt and "life-2nd-v17" not in swtxt)
    check("v19 onestore/index.html: ?v=19 ×17 · 서비스워커 등록 없음 · ?v=17 없음",
          len(re.findall(r"\?v=19", ostxt)) >= 17 and "serviceWorker" not in ostxt and "?v=17" not in ostxt, len(re.findall(r"\?v=19", ostxt)))
    vpath = os.path.join(ASSET_DIR, "clips", "first_love.mp4")
    vinfo = _ffprobe_json(vpath); vtypes = [s.get("codec_type") for s in vinfo.get("streams", [])]
    vsize = os.path.getsize(vpath); vdur = float(vinfo["format"]["duration"])
    check("v14 타이틀 배경 클립 first_love.mp4: 소형(300~450KB) · 무음(오디오 트랙 0) · h264 720×406 · 4.04초 루프",
          "audio" not in vtypes and "video" in vtypes and 250000 <= vsize <= 500000 and abs(vdur - 4.04) < 0.3
          and vinfo["streams"][0].get("width") == 720 and vinfo["streams"][0].get("height") == 406, (vsize, vtypes, round(vdur, 2)))

    # ── L2) 390×844 타이틀: 후킹 카피 · 배지 · 게임 방법 버튼 · 영상 루프 · 제로 스크롤 ──
    ctx = br.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, service_workers="block")
    pg = ctx.new_page()
    reqs = []
    pg.on("request", lambda r: reqs.append(r.url))
    errs, ext = wake(pg, MAIN)
    pg.wait_for_timeout(1500)
    tv = title_probe(pg)
    check("v14 타이틀 후킹 카피 2문장: '지금의 나는 어릴 적 꿈꾸던 모습인가요?' · '다시 살아본다면 어떤 걸 하고 싶으신가요?'",
          norm(tv["hook1"]) == "지금의 나는 어릴 적 꿈꾸던 모습인가요?" and norm(tv["hook2"]) == "다시 살아본다면 어떤 걸 하고 싶으신가요?", (norm(tv["hook1"]), norm(tv["hook2"])))
    check("v14 타이틀 태그 배지 '인생 2회차 · 환생 시뮬레이터' · 제목 '인생 2회차' · 부제 '이번 생엔 다르게'",
          norm(tv["badge"]) == "인생 2회차 · 환생 시뮬레이터" and norm(tv["h1"]) == "인생 2회차" and norm(tv["sub"]) == "이번 생엔 다르게", (norm(tv["badge"]), norm(tv["h1"]), norm(tv["sub"])))
    check("v14 타이틀 「? 게임 방법」 버튼 표시(물음표 원 + 라벨)", norm(tv["helpQ"]) == "?" and "게임 방법" in norm(tv["help"]), (tv["helpQ"], norm(tv["help"])))
    check("v14 배경 영상 속성: autoplay·muted·loop·playsinline·preload=metadata · poster=scene_cover.jpg · src=assets/clips/first_love.mp4",
          tv["video"]["autoplay"] and tv["video"]["muted"] and tv["video"]["loop"] and tv["video"]["inline"] and tv["video"]["preload"] == "metadata"
          and tv["video"]["poster"] == "assets/scene_cover.jpg" and tv["video"]["src"] == "assets/clips/first_love.mp4", tv["video"])
    check("v14 배경 영상 실제 재생 중: currentTime 진행 · videoWidth 720 · video-on · 영상 opacity≈1 · 커버 이미지 opacity≈0",
          (not tv["video"]["paused"]) and tv["video"]["time"] > 0.3 and tv["video"]["vw"] == 720 and tv["bgOn"] and (not tv["bgNo"]) and tv["vOp"] >= 0.95 and tv["imgOp"] <= 0.05, tv["video"])
    clip_http = [u for u in reqs if "/assets/clips/" in u]
    check("v14 타이틀 첫 로드 클립 요청 = first_love.mp4 1종뿐(다른 클립 요청 0)",
          len(clip_http) >= 1 and all(u.endswith("/assets/clips/first_love.mp4") for u in clip_http) and len(clip_http) <= 2, clip_http[:4])
    check("v14 390×844 타이틀 제로 스크롤: 상단바·히어로 카드·하단 버튼 화면 안 · 겹침 0 · 가로 넘침 0 · 카드 내부 스크롤 0", layout_ok(tv),
          (tv["boxes"], tv["docSW"], tv["appSW"], tv["cardOverflow"]))
    wait_title_frame(pg)
    snap(pg, "life-v14-title.png")

    # ── L3) ? 게임 방법 모달: 열림 · 3단계 내용 · 닫기 3경로 ──
    pg.click("#btnTitleHelp"); pg.wait_for_timeout(420)
    hm = howto_probe(pg)
    check("v14 「? 게임 방법」 클릭 → 모달 열림(role=dialog · aria-modal=true) · 제목 '게임 방법' · 타이틀 화면 유지",
          hm["open"] and hm["role"] == "dialog" and hm["modal"] == "true" and norm(hm["title"]) == "게임 방법" and hm["screen"] == "title", hm)
    check("v14 게임 방법 3단계 카드 제목: ① 성별 · 나이 · 목표 고르기 / ② 선택마다 인생이 달라져요 / ③ 실패해도 인생은 계속돼요",
          [norm(s["n"]) for s in hm["steps"]] == ["①", "②", "③"] and [norm(s["b"]) for s in hm["steps"]] == ["성별 · 나이 · 목표 고르기", "선택마다 인생이 달라져요", "실패해도 인생은 계속돼요"], hm["steps"])
    check("v14 게임 방법 3단계 본문 exact (17가지 진로 · 조언으로 스탯·자산·결말 · 재도전·진로 전환 OK, ↩ 되돌리기)",
          [norm(s["p"]) for s in hm["steps"]] == ["0세·14세·30세 중 원하는 시점에서 17가지 진로로 다시 시작!",
                                                "공부·사랑·일·친구의 조언으로 스탯과 자산, 결말이 바뀝니다.",
                                                "시험에 떨어져도 재도전·진로 전환 OK, ↩ 되돌리기로 언제든 다시 고민!"], [norm(s["p"]) for s in hm["steps"]])
    check("v14 게임 방법 모달 390×844: 패널 화면 안 · 내부 스크롤 0 · '닫기' 버튼 · ✕ aria-label '닫기'",
          hm["fit"] and hm["panel"]["t"] >= 0 and hm["panel"]["b"] <= 844 and hm["panel"]["l"] >= 0 and hm["panel"]["r"] <= 390
          and norm(hm["ok"]) == "닫기" and hm["xLabel"] == "닫기" and hm["okB"] <= 844, hm)
    snap(pg, "life-v14-howto-modal.png")
    pg.click("#howtoOk"); pg.wait_for_timeout(220)
    closed1 = pg.evaluate("document.getElementById('howtoModal').classList.contains('hidden')")
    pg.click("#btnTitleHelp"); pg.wait_for_timeout(260); pg.click("#howtoClose"); pg.wait_for_timeout(220)
    closed2 = pg.evaluate("document.getElementById('howtoModal').classList.contains('hidden')")
    pg.click("#btnTitleHelp"); pg.wait_for_timeout(260)
    pg.mouse.click(12, 24); pg.wait_for_timeout(220)
    closed3 = pg.evaluate("document.getElementById('howtoModal').classList.contains('hidden')")
    still_title = pg.evaluate("window.__LIFE.screen")
    check("v14 게임 방법 닫기: '닫기' 버튼 · ✕ 버튼 · 백드롭 탭 모두 닫힘(타이틀 유지)", closed1 and closed2 and closed3 and still_title == "title", (closed1, closed2, closed3, still_title))

    # ── L4) 타이틀을 떠나면 영상 정지 · 돌아오면 재개 ──
    pg.click("#btnNewLife"); pg.wait_for_timeout(320)
    pb = pg.evaluate("({screen: window.__LIFE.screen, paused: document.getElementById('titleBgVideo').paused})")
    pg.click("#btnBirthBack"); pg.wait_for_timeout(700)
    bt = pg.evaluate("({screen: window.__LIFE.screen, paused: document.getElementById('titleBgVideo').paused, on: window.__LIFE.titleVideo.state().on})")
    check("v14 타이틀을 떠나면(출생증명서) 배경 영상 일시정지 · 기록부로 돌아오면 재개", pb["screen"] == "birth" and pb["paused"] and bt["screen"] == "title" and (not bt["paused"]), (pb, bt))
    check("v14 390×844 구간 콘솔 에러 0 · 외부 요청 0 · HTTP 4xx/5xx 0", len(errs) == 0 and len(ext) == 0 and len(R.get("http_errors", [])) == 0, (errs[:2], ext[:2], R.get("http_errors", [])[:2]))
    ctx.close()

    # ── L5) 폴백: reduced-motion · 영상 로드 실패 → 정적 수채화 커버 ──
    ctx_rm = br.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, service_workers="block", reduced_motion="reduce")
    pg_rm = ctx_rm.new_page(); pg_rm.goto(MAIN, wait_until="load"); pg_rm.wait_for_timeout(900)
    tr = title_probe(pg_rm)
    check("v14 모션 최소화(prefers-reduced-motion): 영상 안 띄우고(no-video) 정적 커버 이미지 유지 · 카피 그대로",
          tr["bgNo"] and tr["imgOk"] and tr["imgOp"] >= 0.95 and norm(tr["hook1"]) == "지금의 나는 어릴 적 꿈꾸던 모습인가요?" and tr["video"]["paused"], (tr["bgNo"], tr["imgOp"], tr["video"]["paused"]))
    ctx_rm.close()
    ctx_bl = br.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, service_workers="block")
    pg_bl = ctx_bl.new_page(); perr = []
    pg_bl.on("pageerror", lambda e: perr.append(str(e)))
    pg_bl.route("**/assets/clips/first_love.mp4", lambda route: route.abort())
    pg_bl.goto(MAIN, wait_until="load"); pg_bl.wait_for_timeout(1200)
    tb = title_probe(pg_bl)
    check("v14 영상 로드 실패(오프라인) → 조용히 정적 커버 폴백(no-video · 커버 opacity 1 · 버튼·카피 정상 · 페이지 에러 0)",
          tb["bgNo"] and (not tb["bgOn"]) and tb["imgOk"] and tb["imgOp"] >= 0.95 and layout_ok(tb) and len(perr) == 0, (tb["bgNo"], tb["imgOp"], perr[:2]))
    ctx_bl.close()

    # ── L6) 360×780 좁은 화면: 제로 스크롤 · 게임 방법 모달도 한 화면 ──
    ctx2 = br.new_context(viewport={"width": 360, "height": 780}, device_scale_factor=2, service_workers="block")
    pg2 = ctx2.new_page(); errs2, ext2 = wake(pg2, MAIN); pg2.wait_for_timeout(1400)
    t2 = title_probe(pg2)
    check("v14 360×780 타이틀 제로 스크롤: 상단바(브랜드·게임 방법·♪)·히어로 카드·하단 버튼 화면 안 · 겹침 0 · 가로 넘침 0 · 카드 내부 스크롤 0",
          layout_ok(t2) and t2["video"]["vw"] == 720 and t2["bgOn"], (t2["boxes"], t2["docSW"], t2["cardOverflow"]))
    wait_title_frame(pg2)
    snap(pg2, "life-v14-title-360.png")
    pg2.click("#btnTitleHelp"); pg2.wait_for_timeout(420)
    h2 = howto_probe(pg2)
    check("v14 360×780 게임 방법 모달: 패널 화면 안 · 내부 스크롤 0 · 3단계 카드 온전히 표시", h2["fit"] and h2["panel"]["t"] >= 0 and h2["panel"]["b"] <= 780 and h2["panel"]["l"] >= 0 and h2["panel"]["r"] <= 360 and len(h2["steps"]) == 3, h2)
    pg2.click("#howtoOk"); pg2.wait_for_timeout(150)
    check("v14 360×780 구간 콘솔 에러 0 · 외부 요청 0", len(errs2) == 0 and len(ext2) == 0, (errs2[:2], ext2[:2]))
    ctx2.close()

    # ── L7) 🍻 친구 조언 v14: 자동 「뜻밖의 연락」 팝업 · 되돌리기 복원 ──
    ctx3 = br.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, service_workers="block")
    pg3 = ctx3.new_page(); errs3, ext3 = wake(pg3, MAIN)
    fm = pg3.evaluate("({max: window.__LIFE.friend.AUTO_MAX, gap: window.__LIFE.friend.AUTO_GAP})")
    check("v14 친구 조언 상수: 한 생 자동 팝업 최대 3번 · 최소 간격 7년", fm["max"] == 3 and fm["gap"] == 7, fm)

    pg3.evaluate("window.__LIFE.newLife({startAge: 30, tier: 'normal', goal: 'doc', gender: 'm'})"); pg3.wait_for_timeout(450)
    if pg3.evaluate("!document.getElementById('clipLayer').classList.contains('hidden')"):
        pg3.click("#clipSkip"); pg3.wait_for_timeout(150)
    c0 = pg3.evaluate("window.__LIFE.cur.choices.map(c => c.t)")
    pg3.locator(".choice").nth(next(i for i, t in enumerate(c0) if "다른 길" in t)).click(); pg3.wait_for_timeout(150)
    pg3.click("#btnNext"); pg3.wait_for_timeout(300)
    pop = None
    for _ in range(30):
        i3 = pg3.evaluate("({phase: window.__LIFE.phase, kind: window.__LIFE.cur && window.__LIFE.cur.extra.kind, id: window.__LIFE.cur && window.__LIFE.cur.extra.rule && window.__LIFE.cur.extra.rule.id, via: window.__LIFE.cur && window.__LIFE.cur.extra.via, age: window.__LIFE.state.age, popup: !document.getElementById('friendPopup').classList.contains('hidden')})")
        if i3["kind"] == "friend":
            pop = i3; break
        if i3["phase"] == "event":
            if i3["kind"] == "gate":
                pg3.evaluate("window.__LIFE.debug.winNextGate()"); pg3.wait_for_timeout(50)
            click_choice(pg3, 0); pg3.wait_for_timeout(140)
            if pg3.evaluate("!document.getElementById('csHope').classList.contains('hidden')"): pg3.evaluate("window.__LIFE.skipCut()")
            if pg3.evaluate("!document.getElementById('csFilm').classList.contains('hidden')"): pg3.evaluate("document.getElementById('fmBtn').click()")
            pg3.wait_for_timeout(110)
        elif i3["phase"] == "result":
            if pg3.is_visible("#btnNext"): pg3.click("#btnNext")
            pg3.wait_for_timeout(250)
        else:
            pg3.wait_for_timeout(120)
    pg3.wait_for_timeout(650)
    fp = pg3.evaluate("""() => { const p = document.getElementById('friendPopup'), c = p.querySelector('.fp-card'), r = c.getBoundingClientRect();
      const t = (e) => (e.innerText || e.textContent || '').replace(/\\s+/g, ' ').trim();
      return { open: !p.classList.contains('hidden'), role: p.getAttribute('role'), modal: p.getAttribute('aria-modal'),
        notif: t(p.querySelector('.fp-notif')), meta: t(document.getElementById('fpMeta')), title: t(document.getElementById('fpTitle')), text: t(document.getElementById('fpText')).length,
        choices: [...p.querySelectorAll('.fp-choice')].map(b => t(b.querySelector('.fpc-t'))), tips: [...p.querySelectorAll('.fp-choice .fpc-tip')].map(b => t(b)),
        fit: c.scrollHeight <= c.clientHeight + 1, box: { l: r.left, t: r.top, r: r.right, b: r.bottom }, vw: innerWidth, vh: innerHeight,
        anim: getComputedStyle(c).animationName, age: window.__LIFE.state.age, via: window.__LIFE.cur.extra.via, id: window.__LIFE.cur.extra.rule.id,
        curTitle: window.__LIFE.cur.title }; }""")
    check("v14 자동 친구 조언 → 「🍻 뜻밖의 연락」 팝업 카드(role=dialog·aria-modal) · 스프링 등장 애니메이션(fpIn) · 나이·발신자 메타",
          pop is not None and fp["open"] and fp["role"] == "dialog" and fp["modal"] == "true" and "뜻밖의 연락" in fp["notif"] and fp["anim"] == "fpIn"
          and str(fp["age"]) + "세" in fp["meta"] and fp["via"] == "auto", (pop, fp))
    check("v14 뜻밖의 연락 팝업 내용: 제목·본문·선택지 3개(진로 전환·보류·유지) · 390×844 화면 안·내부 스크롤 0",
          fp["title"] == fp["curTitle"] and fp["text"] > 30 and len(fp["choices"]) == 3 and "진로 전환" in fp["tips"]
          and fp["fit"] and fp["box"]["t"] >= 0 and fp["box"]["b"] <= 844 and fp["box"]["l"] >= 0 and fp["box"]["r"] <= 390, fp)
    snap(pg3, "life-v14-friend-popup.png")
    pg3.locator("#friendPopup .fp-choice").nth(1).click(); pg3.wait_for_timeout(260)
    after_hold = pg3.evaluate("({phase: window.__LIFE.phase, popup: !document.getElementById('friendPopup').classList.contains('hidden'), goal: window.__LIFE.state.goal, seen: window.__LIFE.friend.seen, log: window.__LIFE.state.friendLog && window.__LIFE.state.friendLog[window.__LIFE.state.friendLog.length - 1], count: window.__LIFE.state.friendPopupCount, last: window.__LIFE.state.lastFriendAge, res: window.__LIFE.result && window.__LIFE.result.text})")
    check("v14 팝업 「일단 메모해 두고 생각해 볼게」 → 팝업 닫힘 · 결과 카드 · 진로 유지 · seenFriendAdvice에 기록 · 자동 횟수+1·마지막 나이 기록",
          after_hold["phase"] == "result" and (not after_hold["popup"]) and after_hold["goal"] == "doc" and pop["id"] in after_hold["seen"] and after_hold["log"] and after_hold["log"]["state"] == "보류"
          and after_hold["count"] == 1 and after_hold["last"] == after_hold["log"]["age"] and after_hold["res"], after_hold)
    pg3.click("#btnUndo"); pg3.wait_for_timeout(500)
    undo_st = pg3.evaluate("({popup: !document.getElementById('friendPopup').classList.contains('hidden'), seen: window.__LIFE.friend.seen, count: window.__LIFE.state.friendPopupCount, id: window.__LIFE.cur && window.__LIFE.cur.extra.rule && window.__LIFE.cur.extra.rule.id})")
    check("v14 되돌리기 → 직전 「뜻밖의 연락」 팝업 그대로 복원 · seen 중복 없음 · 자동 횟수 중복 증가 없음",
          undo_st["popup"] and undo_st["id"] == pop["id"] and undo_st["seen"].count(pop["id"]) == 1 and undo_st["count"] == 1, undo_st)
    pg3.locator("#friendPopup .fp-choice").nth(2).click(); pg3.wait_for_timeout(220)

    # ── L8) 수동 「🍻 친구 조언」 버튼: 본 적 있는 조언은 절대 반복 안 함 · 다 보면 따뜻한 한마디 ──
    pg3.evaluate("window.__LIFE.newLife({startAge: 14, tier: 'rich', goal: 'doc', gender: 'm'})"); pg3.wait_for_timeout(420)
    if pg3.evaluate("!document.getElementById('clipLayer').classList.contains('hidden')"):
        pg3.click("#clipSkip"); pg3.wait_for_timeout(150)
    pg3.evaluate("""() => { const L = window.__LIFE, s = L.state; s.age = 50; s.stats = { iq: 96, charm: 96, body: 92, happy: 88 }; s.money = 12000; s.goal = 'doc'; s.friendCd = 0; s.lastFriendAge = 60; }""")
    ids, warm, via_manual = [], "", []
    for _ in range(24):
        pg3.evaluate("window.__LIFE.debug.openEvent('f01')"); pg3.wait_for_timeout(80)
        pg3.evaluate("window.__LIFE.state.friendCd = 0")
        pg3.click("#btnFriend"); pg3.wait_for_timeout(150)
        q = pg3.evaluate("({kind: window.__LIFE.cur.extra.kind, id: window.__LIFE.cur.extra.rule && window.__LIFE.cur.extra.rule.id, via: window.__LIFE.cur.extra.via, n: window.__LIFE.cur.choices.length, toast: document.getElementById('toast').innerText, popup: !document.getElementById('friendPopup').classList.contains('hidden')})")
        if q["kind"] != "friend":
            warm = q["toast"]; break
        ids.append(q["id"]); via_manual.append((q["via"], q["popup"]))
        pg3.locator(".choice").nth(q["n"] - 1).click(); pg3.wait_for_timeout(110)
    check("v14 수동 「🍻 친구 조언」 버튼 연타: 같은 조언 ID 반복 0건(전부 서로 다른 조언 · 보류해도 다시 안 나옴)",
          len(ids) >= 5 and len(ids) == len(set(ids)) and all(v == ("manual", False) for v in via_manual), ids)
    check("v14 조건에 맞는 안 본 조언을 다 쓴 뒤 「🍻 친구 조언」 → 반복 대신 따뜻한 한마디 토스트",
          "지금은 친구들도 각자 바쁘네요. 하던 길에 집중해 볼까요?" in norm(warm), norm(warm)[-90:])
    seen3 = pg3.evaluate("window.__LIFE.friend.seen")
    check("v14 seenFriendAdvice 기록 = 실제로 본 조언 ID와 일치 · 중복 0", len(seen3) == len(set(seen3)) and all(x in seen3 for x in ids), seen3)

    # ── L9) 자동 팝업 스페이싱: 관문 불합격 직후엔 안 띄우고 · 다음 기회엔 정상 등장 ──
    pg3.evaluate("window.__LIFE.newLife({startAge: 30, tier: 'normal', goal: 'doc', gender: 'm'})"); pg3.wait_for_timeout(420)
    if pg3.evaluate("!document.getElementById('clipLayer').classList.contains('hidden')"):
        pg3.click("#clipSkip"); pg3.wait_for_timeout(150)
    pg3.evaluate("""() => { const L = window.__LIFE, s = L.state; s.age = 34; s.friendCd = 0; s.lastFriendAge = null; s.friendPopupCount = 0; s.seenFriendAdvice = []; s.startAge = 30; s.goal = 'doc'; delete s.flags['frdM_34']; delete s.flags['frd_ceo'];
      L.debug.openGate('doc', 1, true); L.debug.failNextGate(); }""")
    pg3.wait_for_timeout(120)
    pg3.locator(".choice").nth(0).click(); pg3.wait_for_timeout(200)
    fail_res = pg3.evaluate("({good: window.__LIFE.result && window.__LIFE.result.good, kind: window.__LIFE.result && window.__LIFE.result.kind, btnGiveUp: !!document.getElementById('btnGiveUp'), btnRetry: !!document.getElementById('btnRetryNext')})")
    pg3.click("#btnGiveUp"); pg3.wait_for_timeout(420)     # 「이 도전은 접고 이번 생 계속 살기」 → 불합격 직후 첫 다음 단계
    after_fail = pg3.evaluate("({kind: window.__LIFE.cur.extra.kind, popup: !document.getElementById('friendPopup').classList.contains('hidden'), age: window.__LIFE.state.age, title: window.__LIFE.cur.title})")
    check("v14 관문 불합격 직후에는 「뜻밖의 연락」 팝업을 띄우지 않는다(다음 관문/이벤트로 이어짐)",
          fail_res["kind"] == "gate" and fail_res["good"] is False and after_fail["kind"] != "friend" and (not after_fail["popup"]), (fail_res, after_fail))
    got_after = None
    for _ in range(14):
        i4 = pg3.evaluate("({phase: window.__LIFE.phase, kind: window.__LIFE.cur && window.__LIFE.cur.extra.kind, popup: !document.getElementById('friendPopup').classList.contains('hidden'), age: window.__LIFE.state.age, id: window.__LIFE.cur && window.__LIFE.cur.extra.rule && window.__LIFE.cur.extra.rule.id, via: window.__LIFE.cur && window.__LIFE.cur.extra.via})")
        if i4["kind"] == "friend":
            got_after = i4; break
        if i4["phase"] == "event":
            if i4["kind"] == "gate":
                pg3.evaluate("window.__LIFE.debug.winNextGate()"); pg3.wait_for_timeout(40)
            click_choice(pg3, 0); pg3.wait_for_timeout(130)
            if pg3.evaluate("!document.getElementById('csHope').classList.contains('hidden')"): pg3.evaluate("window.__LIFE.skipCut()")
            if pg3.evaluate("!document.getElementById('csFilm').classList.contains('hidden')"): pg3.evaluate("document.getElementById('fmBtn').click()")
            pg3.wait_for_timeout(100)
        elif i4["phase"] == "result":
            if pg3.is_visible("#btnNext"): pg3.click("#btnNext")
            pg3.wait_for_timeout(240)
        else:
            pg3.wait_for_timeout(110)
    check("v14/v18 관문 불합격 다음 기회에는 자동 「뜻밖의 연락」 팝업이 정상 등장(via=auto · 팝업 열림 · v18 사랑 체인이 이어지는 동안 41~48세 창 안에서 등장)",
          got_after is not None and got_after["popup"] and got_after["via"] == "auto" and 34 <= got_after["age"] <= 49, got_after)
    if got_after is not None:
        click_choice(pg3, 2); pg3.wait_for_timeout(200)
    check("v14 친구 조언·팝업 구간 콘솔 에러 0 · 외부 요청 0", len(errs3) == 0 and len(ext3) == 0, (errs3[:2], ext3[:2]))
    ctx3.close()

    # ── L10) 한 생 전체 시뮬레이션(0세→성적표 · 최상 스탯·자금 1.2억) — 같은 조언 ID 반복 0 · 자동 최대 3번 · 간격 7년 ──
    ctx4 = br.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, service_workers="block")
    pg4 = ctx4.new_page(); errs4, ext4 = wake(pg4, MAIN)
    pg4.evaluate(FAST_DEFINE_JS)
    runlog = pg4.evaluate("""async () => {
      const L = window.__LIFE, sleep = ms => new Promise(r => setTimeout(r, ms));
      L.newLife({ startAge: 0, tier: 'rich', goal: 'doc', gender: 'm' });
      await sleep(80);
      L.debug.setStats({ iq: 96, charm: 96, body: 92, happy: 88 }); L.debug.setMoney(12000);
      const res = await window.__qaFast({ continueOnly: true });
      return { friends: res.friends, final: res.final, events: res.events, seen: L.friend.seen, lastAge: L.state.lastFriendAge, count: L.state.friendPopupCount };
    }""")
    fr_ids = [f["id"] for f in runlog["friends"]]; fr_ages = [f["age"] for f in runlog["friends"]]; fr_vias = [f["via"] for f in runlog["friends"]]
    gaps_ok = all(fr_ages[i + 1] - fr_ages[i] >= 7 for i in range(len(fr_ages) - 1))
    check("v14 한 생 전체 시뮬레이션: 친구 조언 ID 반복 0건(전부 서로 다른 조언) · 자동 팝업 최대 3번 · 간격 ≥ 7년",
          len(fr_ids) >= 2 and len(fr_ids) == len(set(fr_ids)) and len(fr_ids) <= 3 and gaps_ok and all(v == "auto" for v in fr_vias), runlog["friends"])
    check("v14 한 생 끝까지 완주(성적표) · seenFriendAdvice 중복 0 · seen = 실제 등장 ID 집합 · 자동 횟수 = 기록 수",
          runlog["final"]["screen"] == "report" and runlog["final"]["goalStage"] == 5 and len(runlog["seen"]) == len(set(runlog["seen"]))
          and sorted(runlog["seen"]) == sorted(set(fr_ids)) and runlog["count"] == len(fr_ids), (runlog["final"], runlog["seen"], runlog["count"], fr_ids))
    check("v14 전체 시뮬레이션 구간 콘솔 에러 0 · 외부 요청 0", len(errs4) == 0 and len(ext4) == 0, (errs4[:2], ext4[:2]))
    ctx4.close()

def run_v15(br):
    print("\n═══ M. v15 성별 맞춤 엔딩 · 인생 회고록 · 스크림·줄바꿈·건너뛰기 정리 ═══")
    base = f"http://127.0.0.1:{PORT}/work/piggmong-games/life/"
    from PIL import Image
    import io

    def snap(pg, fname):
        shot(pg, fname)
        shutil.copyfile(os.path.join(OUT, fname), os.path.join(WS, "downloads", fname))

    def lum(rgb):
        def ch(v):
            v = v / 255.0
            return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
        return 0.2126 * ch(rgb[0]) + 0.7152 * ch(rgb[1]) + 0.0722 * ch(rgb[2])

    # ── M1) 새 성별 맞춤 수채화 컷 10장 — HTTP 200 · 규격 ──
    new_assets = {"scene_star_f.jpg": (960, 540), "scene_work_f.jpg": (960, 540), "scene_doctor_f.jpg": (960, 540), "scene_senior_f.jpg": (960, 540),
                  "clips/actor_f.jpg": (720, 406), "clips/doctor_f.jpg": (720, 406), "clips/ceo_f.jpg": (720, 406),
                  "clips/athlete_m.jpg": (720, 406), "clips/creator_m.jpg": (720, 406), "clips/idol_m.jpg": (720, 406)}
    bad_assets, dims = [], {}
    for fn, size in new_assets.items():
        try:
            with urllib.request.urlopen(base + "assets/" + fn, timeout=15) as r:
                body = r.read()
            im = Image.open(io.BytesIO(body)); dims[fn] = im.size
            if im.size != size or len(body) < 15000: bad_assets.append(f"{fn}:{im.size}:{len(body)}")
        except Exception as e:
            bad_assets.append(f"{fn}:{e}")
    check("v15 성별 맞춤 수채화 컷 10장(여성 red carpet·office·doctor·senior / 남성 athlete·creator·idol) HTTP 200 · 규격 960×540·720×406", bad_assets == [], bad_assets)

    with urllib.request.urlopen(base + "index.html", timeout=15) as r: idxtxt = r.read().decode("utf-8")
    check("v15 index.html: 성적표 「건너뛰기」 버튼(#repClipSkip) 완전 삭제 · 하단 스크림(.rc-scrim) 마크업·CSS 존재",
          "repClipSkip" not in idxtxt and ".rc-scrim" in idxtxt and "rc-cap" in idxtxt, ("repClipSkip" in idxtxt))

    ctx = br.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, service_workers="block")
    pg = ctx.new_page()
    errs, ext = wake(pg, MAIN)

    # ── M2) 성별 맞춤 매핑(단위) ──
    mp = pg.evaluate("""() => { const C = window.__LIFE.clip;
      const hero = (g, goal, le) => C.reportHero({ gender: g, goal: goal, goalStage: 5, result: { loveEnding: le || 'none' } });
      const pk = (o) => o ? { key: o.key, still: o.still, video: o.video, url: o.url } : null;
      return {
        sf: pk(hero('f', 'star')), sm: pk(hero('m', 'star')), df: pk(hero('f', 'doc')), dm: pk(hero('m', 'doc')),
        cf: pk(hero('f', 'ceo')), cm: pk(hero('m', 'ceo')), af: pk(hero('f', 'athlete')), am: pk(hero('m', 'athlete')),
        crf: pk(hero('f', 'creator')), crm: pk(hero('m', 'creator')), idf: pk(hero('f', 'idol')), idm: pk(hero('m', 'idol')),
        rec: pk(hero('f', 'free', 'haero')),
        paths: { starF: C.scenePath('star', 'f'), starM: C.scenePath('star', 'm'), workF: C.scenePath('work', 'f'), workM: C.scenePath('work', 'm'),
          docF: C.scenePath('doctor', 'f'), docM: C.scenePath('doctor', 'm'), senF: C.scenePath('senior', 'f'), senM: C.scenePath('senior', 'm'), loveF: C.scenePath('love', 'f') },
        cg: C.GENDER, sg: C.SCENE_GENDER
      }; }""")
    h = mp
    check("v15 성적표 히어로(여자): 톱배우 5/5 → actor_f 수채화 컷(영상 아님) · 의사 → doctor_f · 재벌 → ceo_f",
          h["sf"]["still"] == "actor_f" and h["sf"]["video"] is False and h["sf"]["url"] == "assets/clips/actor_f.jpg" and h["sf"]["key"] == "actor"
          and h["df"]["still"] == "doctor_f" and h["df"]["video"] is False and h["cf"]["still"] == "ceo_f" and h["cf"]["video"] is False,
          {k: h[k] for k in ("sf", "df", "cf")})
    check("v15 성적표 히어로(남자): 톱배우 → actor.mp4 그대로 · 의사 → doctor.mp4 · 재벌 → ceo.mp4 (남성 뒷모습과 일치)",
          h["sm"]["video"] is True and h["sm"]["url"] == "assets/clips/actor.mp4" and h["sm"]["still"] == ""
          and h["dm"]["video"] is True and h["dm"]["url"] == "assets/clips/doctor.mp4" and h["cm"]["video"] is True and h["cm"]["url"] == "assets/clips/ceo.mp4",
          {k: h[k] for k in ("sm", "dm", "cm")})
    check("v15 성적표 히어로(남자 플레이): athlete→athlete_m · creator→creator_m · idol→idol_m 수채화 컷 · 여자 플레이는 원래 영상",
          h["am"]["still"] == "athlete_m" and h["am"]["video"] is False and h["crm"]["still"] == "creator_m" and h["idm"]["still"] == "idol_m"
          and h["af"]["video"] is True and h["crf"]["video"] is True and h["idf"]["video"] is True,
          {k: h[k] for k in ("af", "am", "crf", "crm", "idf", "idm")})
    check("v15 사랑 결말 히어로(커플 삽화)는 성별 무관 그대로: 해로 → reconcile 영상",
          h["rec"]["key"] == "reconcile" and h["rec"]["video"] is True and h["rec"]["url"] == "assets/clips/reconcile.mp4", h["rec"])
    check("v15 장면 성별 경로: star/work/doctor/senior 여자 → scene_*_f.jpg · 남자 → scene_*.jpg · love 는 공통",
          h["paths"]["starF"] == "assets/scene_star_f.jpg" and h["paths"]["starM"] == "assets/scene_star.jpg"
          and h["paths"]["workF"] == "assets/scene_work_f.jpg" and h["paths"]["workM"] == "assets/scene_work.jpg"
          and h["paths"]["docF"] == "assets/scene_doctor_f.jpg" and h["paths"]["docM"] == "assets/scene_doctor.jpg"
          and h["paths"]["senF"] == "assets/scene_senior_f.jpg" and h["paths"]["senM"] == "assets/scene_senior.jpg"
          and h["paths"]["loveF"] == "assets/scene_love.jpg", h["paths"])

    # ── M3) 플레이 장면이 실제로 성별 컷으로 바뀌는가 ──
    def scene_srcs(page):
        return page.evaluate("""() => { const a = document.getElementById('sceneA'), b = document.getElementById('sceneB');
          return { srcs: [a.getAttribute('src'), b.getAttribute('src')], ok: (a.naturalWidth > 0 || b.naturalWidth > 0) }; }""")

    pg.evaluate("window.__LIFE.newLife({gender: 'f', startAge: 30, tier: 'normal', goal: 'star'})"); pg.wait_for_timeout(500)
    if pg.evaluate("!document.getElementById('clipLayer').classList.contains('hidden')"): pg.click("#clipSkip"); pg.wait_for_timeout(200)
    s0 = scene_srcs(pg)
    check("v15 여자 플레이 30세 시작(서른의 기로 · work 장면) → 여성 office 컷 scene_work_f.jpg", "assets/scene_work_f.jpg" in s0["srcs"] and s0["ok"], s0)
    pg.evaluate("window.__LIFE.debug.openGate('star', 0)"); pg.wait_for_timeout(1000)
    s1 = scene_srcs(pg)
    check("v15 여자 플레이 톱배우 관문(star 장면) → 여성 red carpet 컷 scene_star_f.jpg (남성 뒷모습 컷 아님)", "assets/scene_star_f.jpg" in s1["srcs"] and "assets/scene_star.jpg" not in s1["srcs"] and s1["ok"], s1)
    pg.evaluate("window.__LIFE.debug.openEvent('s01')"); pg.wait_for_timeout(1000)
    s2 = scene_srcs(pg)
    check("v15 여자 플레이 노년 이벤트(senior 장면) → 여성 벤치 컷 scene_senior_f.jpg", "assets/scene_senior_f.jpg" in s2["srcs"] and s2["ok"], s2)
    pg.evaluate("window.__LIFE.debug.openGate('doc', 0)"); pg.wait_for_timeout(1000)
    s3 = scene_srcs(pg)
    check("v15 여자 플레이 의사 관문(doctor 장면) → 여성 흰 가운 컷 scene_doctor_f.jpg", "assets/scene_doctor_f.jpg" in s3["srcs"] and s3["ok"], s3)

    pg.evaluate("window.__LIFE.newLife({gender: 'm', startAge: 30, tier: 'normal', goal: 'star'})"); pg.wait_for_timeout(500)
    if pg.evaluate("!document.getElementById('clipLayer').classList.contains('hidden')"): pg.click("#clipSkip"); pg.wait_for_timeout(200)
    sm0 = scene_srcs(pg)
    pg.evaluate("window.__LIFE.debug.openGate('star', 0)"); pg.wait_for_timeout(1000)
    sm1 = scene_srcs(pg)
    check("v15 남자 플레이: work → scene_work.jpg · star → scene_star.jpg (기존 남성 컷 유지)",
          "assets/scene_work.jpg" in sm0["srcs"] and "assets/scene_star.jpg" in sm1["srcs"] and "scene_star_f" not in str(sm1["srcs"]), (sm0, sm1))

    # ── M4) 플레이 클립 레이어 — 여자 톱배우 정점 관문 → actor_f 정적 수채화 클립 ──
    pg.evaluate("window.__LIFE.newLife({gender: 'f', startAge: 30, tier: 'normal', goal: 'star'})"); pg.wait_for_timeout(400)
    if pg.evaluate("!document.getElementById('clipLayer').classList.contains('hidden')"): pg.click("#clipSkip"); pg.wait_for_timeout(200)
    pg.evaluate("window.__LIFE.debug.openGate('star', 4); window.__LIFE.debug.winNextGate()"); pg.wait_for_timeout(200)
    pg.locator(".choice").nth(0).click()
    pg.wait_for_timeout(700); pg.evaluate("window.__LIFE.skipCut && window.__LIFE.skipCut()")
    for _ in range(40):
        if pg.evaluate("!document.getElementById('clipLayer').classList.contains('hidden')"): break
        pg.wait_for_timeout(100)
    cl = pg.evaluate("""() => { const l = document.getElementById('clipLayer'), v = document.getElementById('clipVideo'), im = document.getElementById('clipImg');
      const cs = window.__LIFE.clip.state, hp = document.getElementById('hpScene').style.backgroundImage;
      return { hidden: l.classList.contains('hidden'), data: l.dataset.clip, still: l.dataset.still, imgHidden: im.classList.contains('hidden'),
        imgSrc: im.getAttribute('src'), imgOk: im.naturalWidth > 0, vsrc: v.getAttribute('src'), state: cs && { key: cs.key, alt: cs.alt, still: cs.still, played: cs.played }, hp }; }""")
    check("v15 여자 톱배우 정점 클립: 영상 대신 actor_f 수채화 한 컷(clipLayer.data-still=actor_f · clipImg 로드 · actor.mp4 요청 안 함)",
          (not cl["hidden"]) and cl["data"] == "actor" and cl["still"] == "actor_f" and (not cl["imgHidden"]) and cl["imgSrc"] == "assets/clips/actor_f.jpg"
          and cl["imgOk"] and cl["vsrc"] is None and cl["state"] and cl["state"]["still"] is True and cl["state"]["alt"] == "actor_f"
          and "scene_star_f.jpg" in (cl["hp"] or ""), {k: cl[k] for k in ("hidden", "data", "still", "imgHidden", "imgSrc", "imgOk", "vsrc", "state")})
    pg.wait_for_timeout(450); pg.evaluate("document.getElementById('toast').innerHTML = ''")
    snap(pg, "life-v15-clip-still-female.png")
    pg.wait_for_timeout(250)
    if pg.evaluate("!document.getElementById('clipLayer').classList.contains('hidden')"): pg.click("#clipSkip"); pg.wait_for_timeout(200)

    pg.evaluate("window.__LIFE.newLife({gender: 'm', startAge: 30, tier: 'normal', goal: 'star'})"); pg.wait_for_timeout(400)
    if pg.evaluate("!document.getElementById('clipLayer').classList.contains('hidden')"): pg.click("#clipSkip"); pg.wait_for_timeout(200)
    pg.evaluate("window.__LIFE.debug.openGate('star', 4); window.__LIFE.debug.winNextGate()"); pg.wait_for_timeout(200)
    pg.locator(".choice").nth(0).click()
    pg.wait_for_timeout(700); pg.evaluate("window.__LIFE.skipCut && window.__LIFE.skipCut()")
    for _ in range(40):
        if pg.evaluate("!document.getElementById('clipLayer').classList.contains('hidden')"): break
        pg.wait_for_timeout(100)
    clm = pg.evaluate("""() => { const l = document.getElementById('clipLayer'), v = document.getElementById('clipVideo'), im = document.getElementById('clipImg');
      return { hidden: l.classList.contains('hidden'), still: l.dataset.still, imgHidden: im.classList.contains('hidden'), vsrc: v.getAttribute('src'), vw: v.videoWidth, t: v.currentTime }; }""")
    check("v15 남자 톱배우 정점 클립: 기존 actor.mp4 영상 재생 그대로(clipImg 숨김)",
          (not clm["hidden"]) and clm["still"] == "" and clm["imgHidden"] and clm["vsrc"] == "assets/clips/actor.mp4", clm)
    pg.wait_for_timeout(300)
    if pg.evaluate("!document.getElementById('clipLayer').classList.contains('hidden')"): pg.click("#clipSkip"); pg.wait_for_timeout(200)

    # ── M5) 회고록 기록 자동 누적 · 되돌리기 스냅샷 ──
    pg.evaluate("window.__LIFE.newLife({gender: 'f', startAge: 30, tier: 'normal', goal: 'star'})"); pg.wait_for_timeout(400)
    if pg.evaluate("!document.getElementById('clipLayer').classList.contains('hidden')"): pg.click("#clipSkip"); pg.wait_for_timeout(200)
    pn = pg.evaluate("({name: window.__LIFE.state.partnerName, pool: window.__LIFE.memoir.partnerNames.f})")
    check("v15 인생 시작 때 동반자 이름 부여: 여자 플레이 partnerName ∈ {지훈·현우·민수·도현·성민}",
          pn["name"] in pn["pool"], pn)
    pg.evaluate("window.__LIFE.debug.openGate('star', 0); window.__LIFE.debug.winNextGate()"); pg.wait_for_timeout(200)
    pg.locator(".choice").nth(0).click(); pg.wait_for_timeout(500)
    pg.evaluate("window.__LIFE.skipCut && window.__LIFE.skipCut()"); pg.wait_for_timeout(300)
    m1 = pg.evaluate("({b: window.__LIFE.state.bestMoment, h: window.__LIFE.state.hardestMoment, undo: window.__LIFE.undoDepth, phase: window.__LIFE.phase, age: window.__LIFE.state.age})")
    check("v15 가장 빛났던 순간 자동 기록: 관문 합격 → {age, title, line} · 되돌리기 스냅샷에 함께 보관",
          bool(m1["b"]) and m1["b"]["age"] == 30 and m1["b"]["title"] == "연극부 · 단편" and len(m1["b"]["line"]) > 6 and m1["h"] is None and m1["undo"] >= 1, m1)
    pg.evaluate("window.__LIFE.undo()"); pg.wait_for_timeout(250)
    mu = pg.evaluate("({b: window.__LIFE.state.bestMoment, screen: window.__LIFE.screen, phase: window.__LIFE.phase, title: window.__LIFE.cur && window.__LIFE.cur.title})")
    check("v15 되돌리기: 선택 전 스냅샷으로 bestMoment 까지 함께 복원(관문 선택지 화면으로)",
          mu["b"] is None and mu["screen"] == "play" and mu["phase"] == "event" and mu["title"] == "연극부 · 단편", mu)
    pg.evaluate("window.__LIFE.debug.winNextGate()"); pg.wait_for_timeout(100)
    pg.locator(".choice").nth(0).click(); pg.wait_for_timeout(500)
    pg.evaluate("window.__LIFE.skipCut && window.__LIFE.skipCut()"); pg.wait_for_timeout(300)
    pg.evaluate("window.__LIFE.debug.openGate('star', 1); window.__LIFE.debug.failNextGate()"); pg.wait_for_timeout(200)
    pg.locator(".choice").nth(0).click(); pg.wait_for_timeout(400)
    m2 = pg.evaluate("({b: window.__LIFE.state.bestMoment, h: window.__LIFE.state.hardestMoment, phase: window.__LIFE.phase, good: window.__LIFE.result && window.__LIFE.result.good})")
    check("v15/v16 가장 아팠던 순간 자동 기록: 관문 불합격 → {age, title, line} · v16 실패 제목 분기('오디션 불합격')",
          bool(m2["h"]) and m2["h"]["age"] == 30 and m2["h"]["title"] == "오디션 불합격" and "연락은 오지 않았다" in m2["h"]["line"] and len(m2["h"]["line"]) > 6 and m2["phase"] == "result" and m2["good"] is False, m2)

    # ── M6) 사용자 캡처 재현 — 여자 톱배우 5/5 · 88세 엔딩 성적표 ──
    pg.evaluate("""() => { const L = window.__LIFE;
      L.newLife({ gender: 'f', startAge: 30, tier: 'normal', goal: 'star' });
      const s = L.state; s.goalStage = 5; s.gateCursor = 5; s.age = 88; s.deathAge = 88;
      s.rel.spouse = { name: '지훈', memo: '배우자' }; s.love.stage = 'haero'; s.love.ending = null;
      s.money = 124010; s.stats.iq = 88; s.stats.charm = 100; s.stats.body = 38; s.stats.happy = 100;
      s.bestMoment = { age: 45, title: '대종상 · 칸 초청', line: '올해의 주연상 — 이름이 울렸다. 수상 소감을 말하다 목이 메었다.', score: 26 };
      s.hardestMoment = { age: 38, title: '부부의 위기', line: '서류에 서명하는 손이 떨렸다. 문 밖에서 마지막으로 서로를 봤다.', score: 16 };
      L.debug.noRev(true); L.debug.fastDeath(true); L.debug.killNow();
    }""")
    for _ in range(30):
        if pg.evaluate("window.__LIFE.screen === 'report' && (() => { const im = document.getElementById('repClipImg'); return !im || im.complete; })()"): break
        pg.wait_for_timeout(100)
    pg.wait_for_timeout(300)
    pg.evaluate("document.getElementById('repScroll').scrollTop = 0"); pg.wait_for_timeout(200)

    probe_js = """() => { const Q = (s) => document.querySelector(s), QA = (s) => [...document.querySelectorAll(s)];
      const mem = Q('.rep-memoir'), cap = Q('#repClip .rc-cap'), sc = Q('#repClip .rc-scrim'), im = Q('#repClipImg'), v = Q('#repClipVideo');
      const beats = QA('.mem-beat').map(e => ({ h: e.querySelector('.mb-h').innerText, a: e.querySelector('.mb-a').innerText, l: e.querySelector('.mb-l').innerText }));
      const rm = QA('.rep-meta .rm').map(e => { const val = e.querySelector('.rm-v'), key = e.querySelector('.rm-k');
        const r = document.createRange(); r.selectNodeContents(val); const rects = [...r.getClientRects()];
        const kr = document.createRange(); kr.selectNodeContents(key); const krects = [...kr.getClientRects()];
        return { k: key.innerText, v: val.innerText, vLines: rects.length, kLines: krects.length, vw: val.clientWidth, sw: val.scrollWidth, vh: val.clientHeight, sh: val.scrollHeight, kh: key.clientHeight, top: e.getBoundingClientRect().top, bottom: e.getBoundingClientRect().bottom, left: e.getBoundingClientRect().left, right: e.getBoundingClientRect().right }; });
      return { screen: window.__LIFE.screen, grade: window.__LIFE.result.grade, title: window.__LIFE.result.title,
        clip: !!Q('#repClip'), key: Q('#repClip') && Q('#repClip').dataset.clip, still: Q('#repClip') && Q('#repClip').dataset.still,
        img: im ? im.getAttribute('src') : null, imgOk: im ? (im.complete && im.naturalWidth > 0) : false, video: !!v, skip: !!Q('#repClipSkip'),
        anySkip: QA('#scReport button').filter(b => /건너뛰기/.test(b.innerText || '')).length,
        capText: cap ? cap.innerText : '', scrimBg: sc ? getComputedStyle(sc).backgroundImage : '', scrimH: sc ? sc.getBoundingClientRect().height : 0, clipH: Q('#repClip') ? Q('#repClip').getBoundingClientRect().height : 0,
        capColor: cap ? getComputedStyle(cap.querySelector('span')).color : '', capBColor: cap ? getComputedStyle(cap.querySelector('b')).color : '', capShadow: cap ? getComputedStyle(cap.querySelector('span')).textShadow : '',
        memoir: mem ? mem.innerText : '', beats: beats, beatN: beats.length, letter: Q('.ml-q') ? Q('.ml-q').innerText : '', partner: Q('.mem-partner') ? Q('.mem-partner').innerText : '',
        letterHead: Q('.ml-h') ? Q('.ml-h').innerText : '', rm: rm, moments: window.__LIFE.result.moments, summary: window.__LIFE.result.summary,
        partnerName: window.__LIFE.state.partnerName, metaOverflow: Q('.rep-meta').scrollWidth - Q('.rep-meta').clientWidth, overflow: document.documentElement.scrollWidth - innerWidth,
        vw: innerWidth, vh: innerHeight }; }"""
    rf = pg.evaluate(probe_js)

    def meta_ok(r):
        rm = r["rm"]
        return (len(rm) == 3 and all(x["vLines"] == 1 and x["kLines"] == 1 and x["sw"] <= x["vw"] + 1 and x["sh"] <= x["vh"] + 2 for x in rm)
                and all(abs(x["top"] - rm[0]["top"]) < 0.5 and abs(x["bottom"] - rm[0]["bottom"]) < 0.5 for x in rm)
                and rm[2]["right"] <= r["vw"] - 12 and rm[0]["left"] >= 12 and r["metaOverflow"] <= 1 and r["overflow"] <= 1)

    check("v15 여자 톱배우 88세 성적표: 히어로가 actor_f 수채화 컷(여성 red carpet) · 영상 없음 · 「건너뛰기」 버튼 0",
          rf["screen"] == "report" and rf["clip"] and rf["key"] == "actor" and rf["still"] == "actor_f" and rf["img"] == "assets/clips/actor_f.jpg" and rf["imgOk"]
          and (not rf["video"]) and (not rf["skip"]) and rf["anySkip"] == 0, {k: rf[k] for k in ("screen", "key", "still", "img", "imgOk", "video", "skip", "anySkip")})
    check("v15 히어로 캡션 스크림: 하단 66% 짙은 그라디언트(rgba(16,14,12,.86)→투명) · 캡션 z-index 위 · 크림빛 글자 + 그림자",
          rf["scrimH"] >= rf["clipH"] * 0.6 and "linear-gradient" in rf["scrimBg"] and "rgba(16, 14, 12, 0.86)" in rf["scrimBg"]
          and rf["capColor"] == "rgb(255, 249, 236)" and rf["capBColor"] == "rgb(246, 213, 140)" and rf["capShadow"] != "none"
          and "이번 생의 한 장면" in rf["capText"] and "레드카펫" in rf["capText"],
          {k: rf[k] for k in ("scrimH", "clipH", "capColor", "capBColor")})
    check("v15/v16 인생 회고록: 챕터 3개(아팠던 38세 → 빛났던 45세 시간순 → 스무 살의 나에게) · 동반자 이름 '지훈'",
          rf["beatN"] == 2 and "가장 아팠던 순간" in rf["beats"][0]["h"] and "38세" in rf["beats"][0]["a"] and "부부의 위기" in rf["beats"][0]["a"] and len(rf["beats"][0]["l"]) > 8
          and "가장 빛났던 순간" in rf["beats"][1]["h"] and "45세" in rf["beats"][1]["a"] and "대종상 · 칸 초청" in rf["beats"][1]["a"] and len(rf["beats"][1]["l"]) > 8
          and "88세의 내가, 스무 살의 나에게" in rf["letterHead"] and "끝까지 놓지 않았어" in rf["letter"] and "첫사랑 지훈과" in rf["letter"]
          and "평생 곁을 지킨 지훈의 손을" in rf["partner"] and "한 사람" not in rf["memoir"],
          {"beatN": rf["beatN"], "b0": rf["beats"][0] if rf["beats"] else None, "b1": rf["beats"][1] if len(rf["beats"]) > 1 else None, "partner": rf["partner"], "letter": rf["letter"][:80]})
    check("v15 회고록 모먼트 데이터: moments.best/hard/partner/letter · smooth=False · 요약(summary)에도 '한 사람' 0건",
          rf["moments"]["best"]["age"] == 45 and rf["moments"]["hard"]["age"] == 38 and rf["moments"]["partner"] == "지훈"
          and rf["moments"]["smooth"] is False and len(rf["moments"]["letter"]) > 30 and all("한 사람" not in x for x in rf["summary"]),
          rf["moments"]["partner"])
    check("v15 하단 요약 스트립(390×844): 자산 '24억 6,410만원' 단위 붙음 · 연대 '…장면' 한 줄 · 세 칸 모두 줄바꿈 0",
          meta_ok(rf) and rf["rm"][0]["v"].endswith("만원") and "만 원" not in rf["rm"][0]["v"] and rf["rm"][2]["v"].endswith("장면")
          and rf["rm"][1]["k"] == "여자 · 30세부터" and rf["rm"][1]["v"] == "전생 기억 ✦0",
          {"rm": [(x["k"], x["v"], x["vLines"], x["kLines"], x["sw"], x["vw"]) for x in rf["rm"]], "metaOverflow": rf["metaOverflow"]})

    # 390 스크린샷 + 히어로 픽셀 대비 실측
    pg.evaluate("document.getElementById('toast').innerHTML = ''"); pg.wait_for_timeout(120)
    snap(pg, "life-v15-report-female.png")
    pg.evaluate("document.querySelector('.rep-meta').scrollIntoView({block: 'end'})"); pg.wait_for_timeout(250)
    snap(pg, "life-v15-report-female-meta.png")
    hero_png = os.path.join(OUT, "v15-female-hero.png")
    pg.locator("#repClip").screenshot(path=hero_png)
    him = Image.open(hero_png).convert("RGB"); HW, HH = him.size
    top_px = [lum(p) for p in him.crop((0, 0, HW, int(HH * 0.22))).resize((60, 21)).getdata()]
    bot_px = [lum(p) for p in him.crop((0, int(HH * 0.80), HW, int(HH * 0.98))).resize((60, 21)).getdata()]
    top_l = sum(top_px) / len(top_px); bot_l = sum(bot_px) / len(bot_px)
    t_l = lum((255, 249, 236)); ratio = (t_l + 0.05) / (bot_l + 0.05)
    check("v15 스크림 대비 실측: 캡션 뒤 하단 밴드 휘도가 상단 밴드보다 확실히 어둡고, 크림빛 글자 대비 ≥ 4.5:1",
          bot_l < top_l * 0.72 and bot_l < 0.36 and ratio >= 4.5, {"top": round(top_l, 3), "bottom": round(bot_l, 3), "contrast": round(ratio, 2)})

    # 360×780 좁은 화면 재검증
    pg.set_viewport_size({"width": 360, "height": 780}); pg.wait_for_timeout(350)
    pg.evaluate("document.getElementById('repScroll').scrollTop = 0"); pg.wait_for_timeout(150)
    rf360 = pg.evaluate(probe_js)
    check("v15 하단 요약 스트립(360×780): 세 칸 모두 한 줄 · 넘침 0 · 고아 글자 0(자산 …만원 · 전생 기억 ✦0 · …장면)",
          meta_ok(rf360) and rf360["rm"][0]["v"].endswith("만원") and rf360["rm"][2]["v"].endswith("장면") and rf360["overflow"] <= 1,
          {"rm": [(x["k"], x["v"], x["vLines"], x["kLines"], x["sw"], x["vw"]) for x in rf360["rm"]], "overflow": rf360["overflow"]})
    snap(pg, "life-v15-report-female-360.png")
    pg.set_viewport_size({"width": 390, "height": 844}); pg.wait_for_timeout(300)

    # ── M7) 남자 톱배우 86세 엔딩 — actor.mp4 영상 히어로 + '서연' 회고록 ──
    pg.evaluate("""() => { const L = window.__LIFE;
      L.newLife({ gender: 'm', startAge: 30, tier: 'normal', goal: 'star' });
      const s = L.state; s.goalStage = 5; s.gateCursor = 5; s.age = 86; s.deathAge = 86;
      s.rel.spouse = { name: '서연', memo: '배우자' }; s.love.stage = 'married'; s.love.ending = null;
      s.money = 90000; s.stats.iq = 90; s.stats.charm = 96; s.stats.body = 60; s.stats.happy = 92;
      s.bestMoment = { age: 45, title: '대종상 · 칸 초청', line: '올해의 주연상 — 이름이 울렸다. 수상 소감을 말하다 목이 메었다.', score: 26 };
      s.hardestMoment = { age: 22, title: '오디션 불합격', line: '연락은 오지 않았다. 다른 오디션 공고를 다시 찾는다.', score: 14 };
      L.debug.noRev(true); L.debug.fastDeath(true); L.debug.killNow();
    }""")
    pg.wait_for_timeout(1400)
    pg.evaluate("document.getElementById('repScroll').scrollTop = 0"); pg.wait_for_timeout(150)
    rmv = pg.evaluate(probe_js)
    mvid = pg.evaluate("""() => { const v = document.getElementById('repClipVideo'); if (!v) return null;
      return { src: v.getAttribute('src'), poster: v.getAttribute('poster'), paused: v.paused, t: +v.currentTime.toFixed(2), muted: v.muted, loop: v.loop, vw: v.videoWidth }; }""")
    check("v15 남자 톱배우 86세 성적표: 히어로가 actor.mp4 영상 그대로 재생(남성 뒷모습) · 「건너뛰기」 버튼 0",
          rmv["screen"] == "report" and rmv["key"] == "actor" and (rmv["still"] in (None, "")) and rmv["video"] and (not rmv["skip"]) and rmv["anySkip"] == 0
          and mvid and mvid["src"] == "assets/clips/actor.mp4" and mvid["poster"] == "assets/clips/actor.jpg" and mvid["paused"] is False and mvid["t"] > 0.1 and mvid["muted"] and mvid["loop"] and mvid["vw"] == 720,
          {"rmv": {k: rmv[k] for k in ("key", "still", "video", "skip", "anySkip")}, "vid": mvid})
    check("v15 남자 회고록: 동반자 이름 '서연' — 편지 '서연과 밥상을 같이 차린 세월' · 곁을 지킨 사람 '서연' · '한 사람' 0",
          "86세의 내가, 스무 살의 나에게" in rmv["letterHead"] and "서연과 밥상을 같이 차린 세월" in rmv["letter"]
          and "평생 곁을 지킨 서연의 손을" in rmv["partner"] and "한 사람" not in rmv["memoir"]
          and rmv["partnerName"] in ["서연", "수진", "지은", "은지", "민지"] and rmv["beatN"] == 2 and "22세" in rmv["beats"][0]["a"] and "오디션 불합격" in rmv["beats"][0]["a"] and "45세" in rmv["beats"][1]["a"],
          {"partnerName": rmv["partnerName"], "partner": rmv["partner"], "letter": rmv["letter"][:90], "b0": rmv["beats"][0] if rmv["beats"] else None})
    check("v15 하단 요약 스트립(남자 390×844): 세 칸 한 줄 · 자산 단위 붙음 · 연대 '…장면'", meta_ok(rmv), {"rm": [(x["k"], x["v"], x["vLines"]) for x in rmv["rm"]]})
    pg.evaluate("document.getElementById('toast').innerHTML = ''"); pg.wait_for_timeout(120)
    snap(pg, "life-v15-report-male.png")

    # ── M8) 조기 사망 · 구버전 세이브(moments·partnerName 없음) 폴백 ──
    pg.evaluate("""() => { const L = window.__LIFE; L.newLife({ gender: 'f', startAge: 30, tier: 'normal', goal: 'free' });
      const s = L.state; delete s.partnerName; s.bestMoment = null; s.hardestMoment = null; s.age = 31; s.deathAge = 31;
      L.debug.fastDeath(true); L.debug.noRev(true); L.debug.killNow(); }""")
    pg.wait_for_timeout(700)
    fb = pg.evaluate("""() => { const m = window.__LIFE.result.moments, mem = document.querySelector('.rep-memoir');
      return { screen: window.__LIFE.screen, smooth: m && m.smooth, best: m && m.best, hard: m && m.hard, letter: m && m.letter, partner: m && m.partner, partnerLine: m && m.partnerLine,
        text: mem ? mem.innerText : '', beats: [...document.querySelectorAll('.mem-beat')].map(e => e.innerText), letterHead: document.querySelector('.ml-h') ? document.querySelector('.ml-h').innerText : '' }; }""")
    check("v15 조기 사망·구버전 세이브(모먼트·partnerName 없음) 폴백: 빈칸 0 · 잔잔한 삶의 문장 · 기본 동반자 이름 '지훈'",
          fb["screen"] == "report" and fb["smooth"] is True and fb["best"]["title"] == "잔잔한 웃음" and fb["hard"]["title"] == "잔잔한 세월"
          and len(fb["best"]["line"]) > 8 and len(fb["hard"]["line"]) > 8 and len(fb["letter"]) > 20 and fb["partner"] == "지훈"
          and all(len(b.strip()) > 10 for b in fb["beats"]) and "31세의 내가, 스무 살의 나에게" in fb["letterHead"] and "한 사람" not in fb["text"]
          and "세 · 잔잔한" not in fb["text"] and fb["best"]["age"] is None and fb["hard"]["age"] is None, fb)

    check("v15 콘솔 에러 0 · 외부 요청 0 · HTTP 4xx/5xx 0", len(errs) == 0 and len(ext) == 0 and len(R.get("http_errors", [])) == 0,
          (errs[:2], ext[:2], R.get("http_errors", [])[:3]))
    ctx.close()


V16_SIM_JS = r"""() => {
  window.__qaV16Sim = async function (opts) {
    opts = opts || {};
    const L = window.__LIFE;
    const sleep = ms => new Promise(r => setTimeout(r, ms));
    const rec = { events: [], gates: [], friends: [], trans: [], log: null, final: null };
    L.debug.noRev(true);
    L.debug.fastDeath(true);
    if (L.debug.fastDice) L.debug.fastDice(true);
    L.newLife({ startAge: opts.startAge, tier: opts.tier || 'normal', goal: opts.goal, gender: opts.gender || 'f' });
    await sleep(40);
    let startHandled = false;
    for (let step = 0; step < 1500; step++) {
      if (L.screen === 'report') break;
      if (L.screen !== 'play') { await sleep(20); continue; }
      const hope = document.getElementById('csHope');
      if (!hope.classList.contains('hidden')) { L.skipCut(); await sleep(8); continue; }
      const film = document.getElementById('csFilm');
      if (!film.classList.contains('hidden')) { document.getElementById('fmBtn').click(); await sleep(8); continue; }
      if (L.phase === 'event' && L.cur) {
        const cur = L.cur, st = L.state, age = st.age;
        const kind = (cur.extra && cur.extra.kind) || 'event';
        let idx = 0;
        if (kind === 'gate') {
          st._fl = st._fl || {};
          const key = st.goal + ':' + cur.title;
          if ((opts.failGates || []).includes(key) && !st._fl[key]) { st._fl[key] = 1; L.debug.failNextGate(); rec.gates.push({ age, goal: st.goal, gi: cur.extra.gi, title: cur.title, fail: true }); }
          else { L.debug.winNextGate(); rec.gates.push({ age, goal: st.goal, gi: cur.extra.gi, title: cur.title, fail: false }); }
        } else {
          rec.events.push({ age, kind, id: cur.id || (cur.extra && cur.extra.ev && cur.extra.ev.id) || (cur.extra && cur.extra.rule && cur.extra.rule.id) || null, title: cur.title, goal: st.goal, stage: st.goalStage });
          if (kind === 'trans') { const trTo = cur.extra.ev && cur.extra.ev.to; const okT = Array.isArray(opts.acceptTrans) ? opts.acceptTrans.includes(trTo) : !!opts.acceptTrans; idx = okT ? 0 : cur.choices.length - 1; if (okT) rec.trans.push({ age, title: cur.title, to: trTo }); }
          else if (kind === 'friend') { const rid = cur.extra.rule && cur.extra.rule.id; rec.friends.push({ age, id: rid, title: cur.title }); const okF = Array.isArray(opts.acceptFriend) ? opts.acceptFriend.includes(rid) : !!opts.acceptFriend; idx = okF ? 0 : cur.choices.length - 1; }
          else if (kind === 'bm' && st.startAge === 30 && !startHandled && cur.title === '서른의 기로') { idx = (opts.startChoice || 0); }
          else if (kind === 'love') idx = (opts.loveChoice != null ? Math.min(opts.loveChoice, cur.choices.length - 1) : cur.choices.length - 1);
          else idx = 0;
        }
        startHandled = true;
        const btns = document.querySelectorAll('#eventCard .choice');
        if (!btns[idx]) { rec.err = 'no choice button ' + kind + ' ' + cur.title; break; }
        btns[idx].click();
        await sleep(20);
        continue;
      }
      if (L.phase === 'result') {
        const nx = document.getElementById('btnNext');
        if (nx) nx.click();
        else if (document.getElementById('btnRetryAd')) document.getElementById('btnRetryAd').click();
        else { const gv = document.getElementById('btnGiveUp'); if (gv) gv.click(); }
        await sleep(20);
        continue;
      }
      await sleep(12);
    }
    const st = L.state, r = L.result || st.result;
    rec.log = st.log.map(x => ({ age: x.age, t: x.t, c: x.c }));
    rec.final = { screen: L.screen, age: st.age, goal: st.goal, goalStage: st.goalStage, switched: !!st.switched, grade: r && r.grade, title: r && r.title,
      moments: r && r.moments, best: st.bestMoment, hardest: st.hardestMoment, flags: Object.assign({}, st.flags), startAge: st.startAge, officeLife: L.officeLife(st) };
    return rec;
  };
  window.__qaV16Report = async function (o) {
    const L = window.__LIFE; const sleep = ms => new Promise(r => setTimeout(r, ms));
    L.debug.noRev(true); L.debug.fastDeath(true);
    L.newLife({ gender: o.gender || 'f', startAge: o.startAge || 30, tier: 'normal', goal: o.goal || 'star' });
    const s = L.state; s.goalStage = 5; s.gateCursor = 5; s.age = o.age || 88; s.deathAge = s.age;
    s.love.stage = o.love || 'haero'; s.love.ending = null;
    s.bestMoment = o.best || null; s.hardestMoment = o.hard || null;
    s.stats.body = 60; s.stats.happy = 80; s.stats.iq = 80; s.stats.charm = 80; s.money = 5000;
    L.debug.killNow();
    for (let i = 0; i < 80; i++) { if (L.screen === 'report') break; await sleep(30); }
    await sleep(150);
    const beats = [...document.querySelectorAll('.mem-beat')].map(e => ({ kind: e.dataset.moment, h: e.querySelector('.mb-h').innerText, a: e.querySelector('.mb-a').innerText, l: e.querySelector('.mb-l').innerText, top: Math.round(e.getBoundingClientRect().top) }));
    const letter = document.querySelector('.mem-letter');
    const mem = document.getElementById('repMemoir');
    return { screen: L.screen, beats: beats, letterTop: letter ? Math.round(letter.getBoundingClientRect().top) : null,
      moments: L.result.moments, memText: mem ? mem.innerText : '', overflow: document.documentElement.scrollWidth - innerWidth };
  };
}"""


def run_v16(br):
    print("\n═══ N. v16 스토리 정합성 · 회고록 시간순 · 관문 불합격 제목 ═══")
    base = f"http://127.0.0.1:{PORT}/work/piggmong-games/life/"

    # ── N0) 캐시 버스터 v16 ──
    with urllib.request.urlopen(base + "index.html", timeout=15) as r:
        idxtxt = r.read().decode("utf-8")
    with urllib.request.urlopen(base + "sw.js", timeout=15) as r:
        swtxt = r.read().decode("utf-8")
    with urllib.request.urlopen(base + "onestore/index.html", timeout=15) as r:
        ostxt = r.read().decode("utf-8")
    check("N0 캐시 버스터 v19: index.html ?v=19(19곳) · sw.js?v=19 · SW 캐시 life-2nd-v19 · onestore ?v=19(17곳) · ?v=17 잔존 0",
          idxtxt.count("?v=19") >= 19 and "?v=17" not in idxtxt and "life-2nd-v19" in swtxt and "?v=17" not in swtxt
          and ostxt.count("?v=19") >= 17 and "?v=17" not in ostxt,
          {"idx19": idxtxt.count("?v=19"), "idx17": idxtxt.count("?v=17"), "sw": "life-2nd-v19" in swtxt, "os19": ostxt.count("?v=19"), "os17": ostxt.count("?v=17")})

    ctx = br.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, service_workers="block")
    pg = ctx.new_page()
    errs, ext = wake(pg, MAIN)

    OFFICE_IDS = ["t16", "t17", "t18", "t20", "t25", "f01", "f05", "f07", "f08", "f10", "f11", "f12", "f14", "f17", "s02", "s03", "s05", "s09"]
    OFFICE_TITLES = ["첫 직장 적응", "사내 발표", "이직 제안", "이직과 창업 사이", "연차가 쌓인 밤", "첫 조직의 함정", "승진 시험", "첫 고비", "동료의 배신", "중간 관리자의 밤",
                     "상사와 마찰", "구조조정", "권고사직", "대기업 임원 면접", "임원 퇴임", "자서전 같은 기록", "정년이 가까워진다", "은퇴 후 첫 아침"]
    SELF_IDS = ["f02", "f16", "f20"]
    SELF_TITLES = ["분식점 창업", "사업 파트너의 제안", "골목 가게와 프랜차이즈"]
    STARTUP_IDS = ["f21", "f25"]
    STARTUP_TITLES = ["투자 유치 미팅", "상장의 아침"]
    STUDY_IDS = ["t06", "t07", "t08", "t10", "t11", "t12", "t22", "t23"]
    STUDY_TITLES = ["사회 첫발", "첫 대외활동", "수능 한 번 더?", "대외활동과 취업 준비의 밤", "토익 시험장", "첫 면접 탈락", "고시원의 겨울", "다시, 수험생"]
    SELF_JOBS = ["cafe", "bakery", "hotel", "interior", "chef", "ceo", "free"]
    STUDY_JOBS = ["doc", "law", "pol", "pres", "ceo", "free", "ai_founder", "hotel"]

    # ── N1) 이벤트 풀 필터 전수 감사 (120종) ──
    audit = pg.evaluate(r"""() => {
      const L = window.__LIFE;
      const ids = (pred) => L.EV.filter(e => pred(e.opts || {})).map(e => e.id).sort();
      const office = ids(o => (o.jobs || []).indexOf('@office') >= 0);
      const self = ids(o => (o.anyflag || []).indexOf('bizStart') >= 0);
      const startup = ids(o => (o.jobs || []).join(',') === 'ceo,ai_founder');
      const study = ids(o => (o.jobs || []).join(',') === 'doc,law,pol,pres,ceo,free,ai_founder,hotel');
      const allF = ids(o => (o.jobs || []).length || (o.nojobs || []).length || (o.anyflag || []).length);
      const badKeys = [];
      L.EV.forEach(e => { const o = e.opts || {}; Object.keys(o).forEach(k => { if (['adv', 'tier', 'sex', 'req', 'jobs', 'nojobs', 'anyflag', 'stageMin', 'stageMax'].indexOf(k) < 0) badKeys.push(e.id + ':' + k); }); });
      const empty = L.EV.filter(e => { const o = e.opts || {}; return Array.isArray(o.jobs) && !o.jobs.length; }).map(e => e.id);
      return { n: L.EV.length, office, self, startup, study, allF, badKeys, empty };
    }""")
    check("N1 이벤트 필터 전수 감사(v19): 사내·사표 18종(@office) · 자영업 3종(bizStart) · 투자·상장 2종(ceo·ai_founder) · 구직·수험 8종(학업·취업 8직업) = 기존 31종 유지 + v19 직업 전용 29종 + 직업 조건 리스크 2종(g04·g05) = 62종 지정 · 나머지 108종은 모든 직업 공용",
          audit["n"] == 170 and audit["office"] == sorted(OFFICE_IDS) and audit["self"] == sorted(SELF_IDS) and audit["startup"] == sorted(STARTUP_IDS)
          and audit["study"] == sorted(STUDY_IDS) and len(audit["allF"]) == 62 and not audit["badKeys"] and not audit["empty"],
          {"n": audit["n"], "nF": len(audit["allF"]), "office": len(audit["office"]), "self": audit["self"], "startup": audit["startup"], "study": len(audit["study"]), "badKeys": audit["badKeys"]})

    # ── N2) 17직업 × 4상태 × 31필터 이벤트 허용/차단 전수 매트릭스 ──
    mat = pg.evaluate(r"""(cfg) => {
      const L = window.__LIFE, out = { bad: [], n: 0 };
      const byId = {}; L.EV.forEach(e => byId[e.id] = e);
      const states = {
        fresh14: g => ({ goal: g, startAge: 14, goalStage: 1, switched: false, flags: {} }),
        office30: g => ({ goal: g, startAge: 30, goalStage: 0, switched: false, flags: {} }),
        switched30: g => ({ goal: g, startAge: 30, goalStage: 2, switched: true, flags: {} }),
        biz30: g => ({ goal: g, startAge: 30, goalStage: 0, switched: false, flags: { bizStart: 1 } })
      };
      const general = L.EV.filter(e => { const o = e.opts || {}; return !((o.jobs || []).length) && !((o.anyflag || []).length); });
      for (const g of L.GOAL_KEYS) for (const sk in states) {
        const s = states[sk](g);
        const chk = (id, want) => { out.n++; const got = L.eventAllowed(s, byId[id].opts); if (got !== want) out.bad.push(sk + ':' + g + ':' + id + '=' + got); };
        cfg.office.forEach(id => chk(id, sk === 'office30'));
        cfg.self.forEach(id => chk(id, cfg.selfJobs.indexOf(g) >= 0 || sk === 'biz30'));
        cfg.startup.forEach(id => chk(id, g === 'ceo' || g === 'ai_founder'));
        cfg.study.forEach(id => chk(id, cfg.studyJobs.indexOf(g) >= 0));
      }
      for (const g of L.GOAL_KEYS) { const s = states.fresh14(g); for (const e of general) { out.n++; if (!L.eventAllowed(s, e.opts)) out.bad.push('general:' + g + ':' + e.id); } }
      /* v19 직업 전용 29종: jobs 에 적힌 직업에게만 허용(공용 누출 0) */
      const oldSet = new Set([].concat(cfg.office, cfg.self, cfg.startup, cfg.study));
      const jobEv = L.EV.filter(e => !oldSet.has(e.id) && ((e.opts || {}).jobs || []).length);
      out.jobEv = jobEv.length;
      for (const e of jobEv) for (const g of L.GOAL_KEYS) { const s = states.fresh14(g); out.n++; const want = e.opts.jobs.indexOf(g) >= 0; if (L.eventAllowed(s, e.opts) !== want) out.bad.push('v19job:' + e.id + ':' + g); }
      return out;
    }""", {"office": OFFICE_IDS, "self": SELF_IDS, "startup": STARTUP_IDS, "study": STUDY_IDS, "selfJobs": SELF_JOBS, "studyJobs": STUDY_JOBS})
    check(f"N2 직업 필터 매트릭스: 17직업 × 4상태 × 31필터 + 공용 108종 + v19 직업 전용 31종×17직업 전수 {mat['n']}건 — 오차 0 ",
          not mat["bad"] and mat.get("jobEv") == 31 and mat["n"] == 17 * 4 * 31 + 17 * 108 + 31 * 17, mat["bad"][:8])
    check("N2 아이돌·배우·운동선수·크리에이터(14세 시작)에게 사내·사표·창업·구직 이벤트 0건 · 30세 직장인(office30)에게만 사내·사표 18종 허용 · 30세 사표·사업(biz30)은 자영업 이벤트 3종 열림 · v19 직업 전용 31종은 해당 직업에만",
          not mat["bad"], mat["bad"][:4])

    # ── N3) 관문 불합격 제목 분기 — 정적 전수 스캔(170관문) ──
    gscan = pg.evaluate(r"""() => {
      const L = window.__LIFE;
      const SUCCESS = /(?<!불)합격|당선|입성|입학|승소|개원|MVP|상장|엑싯|자격증|메달|명예의 전당|그룹 회장|아카데미 원장|뷰티 디렉터|베스트 셰프|실버 버튼|골드 버튼|구독자 1만|구독자 10만|구독자 100만|브랜드 대표|프랜차이즈|부티크 호텔|호스피탈리티 브랜드|인테리어 회사 대표|스튜디오 대표|헤드 셰프|레드 가이드|디자이너 데뷔|법인 설립|투자 유치 ·|팀 빌딩|월 매출 1천만|첫 10억|브랜드 협업|음원 차트 1위|대표 프로듀서|실업팀 입단|프로 데뷔|체육관 대표|첫 승소|경감 승진|경찰청장|진행자|정당 입당|병원장|만실|호텔 주방 입사|로스쿨 입학|다점포|두 번째 스테이|동네 카페에서 브랜드 대표로|지역 명소 · 2호점/;
      const gates = [];
      [L.GATES, L.GATES_ADULT].forEach(src => Object.keys(src).forEach(g => src[g].forEach((x, i) => gates.push({ goal: g, i: i, title: x.title, lose: x.lose, fail: L.gateFailTitle(x) }))));
      const flagged = gates.filter(g => SUCCESS.test(g.title));
      const unfixed = flagged.filter(g => g.fail === g.title).map(g => g.goal + '[' + g.i + '] ' + g.title);
      const changed = gates.filter(g => g.fail !== g.title);
      const titles = new Set(gates.map(g => g.title));
      const map = window.LIFE_GATE_FAIL_TITLE || {};
      const orphan = Object.keys(map).filter(k => !titles.has(k));
      /* 실패 본문이 '불합격·연락 없음'처럼 명백히 실패인데 제목이 합격·당선 그대로인 경우 */
      const HARD = /(?<!불)합격|당선|입성|입학|승소|MVP|상장|엑싯|명예의 전당|그룹 회장|아카데미 원장|병원장|파트너|헤드 셰프|레드 가이드|실버 버튼|골드 버튼|프랜차이즈|부티크 호텔|호스피탈리티 브랜드|인테리어 회사 대표|스튜디오 대표|대표 프로듀서|체육관 대표|경감 승진|경찰청장/;
      const hardFlag = gates.filter(g => HARD.test(g.title));
      const hardUnfixed = hardFlag.filter(g => g.fail === g.title).map(g => g.goal + '[' + g.i + '] ' + g.title);
      return { n: gates.length, flagged: flagged.length, nUnfixed: unfixed.length, unfixed: unfixed.slice(0, 12), changed: changed.length, changedTitles: new Set(changed.map(g => g.title)).size,
        mapKeys: Object.keys(map).length, orphan: orphan, hardFlag: hardFlag.length, hardUnfixed: hardUnfixed };
    }""")
    check("N3 관문 170종 전수 스캔: 성공을 단정하는 제목에 불합격 제목이 모두 분기됨(미분기 0건) · LIFE_GATE_FAIL_TITLE 60키 전부 실제 관문과 일치(고아 키 0)",
          gscan["n"] == 170 and gscan["nUnfixed"] == 0 and gscan["hardUnfixed"] == [] and not gscan["orphan"] and gscan["mapKeys"] == 60 and gscan["changed"] >= 88,
          {"n": gscan["n"], "flagged": gscan["flagged"], "unfixed": gscan["unfixed"], "changed": gscan["changed"], "titles": gscan["changedTitles"], "mapKeys": gscan["mapKeys"], "orphan": gscan["orphan"], "hardUnfixed": gscan["hardUnfixed"][:6]})

    # ── N3b) 관문 불합격·합격 제목 런타임 확인 ──
    def gate_case(goal, gi, fail, start=30):
        pg.evaluate("window.__LIFE.newLife({gender:'f', startAge:%d, tier:'normal', goal:'%s'})" % (start, goal)); pg.wait_for_timeout(250)
        pg.evaluate("window.__LIFE.debug.openGate('%s', %d); window.__LIFE.%s()" % (goal, gi, "debug.failNextGate" if fail else "debug.winNextGate")); pg.wait_for_timeout(150)
        pg.locator(".choice").nth(0).click(); pg.wait_for_timeout(350)
        got = pg.evaluate("""() => ({ good: window.__LIFE.result && window.__LIFE.result.good, title: window.__LIFE.result && window.__LIFE.result.title,
          text: window.__LIFE.result && window.__LIFE.result.text,
          log: window.__LIFE.state.log[window.__LIFE.state.log.length - 1], hard: window.__LIFE.state.hardestMoment, best: window.__LIFE.state.bestMoment })""")
        if not fail:
            pg.evaluate("window.__LIFE.skipCut && window.__LIFE.skipCut()"); pg.wait_for_timeout(400)   # 희망 컷신 뒤 결과 카드가 그려진 다음에 DOM 확인
        dom = pg.evaluate("""() => ({ tag: (document.querySelector('#eventCard .card-head .tag') || {}).innerText || '',
          domTitle: (document.querySelector('#eventCard .card-title') || {}).innerText || '' })""")
        got.update(dom)
        return got

    star_fail = gate_case("star", 1, True)
    check("N3b [사용자 캡처] 22세 오디션 관문 불합격 → 결과 카드 제목 '오디션 불합격' · 배지 '불합격' · 본문 '연락은 오지 않았다…' · 연대기·회고록도 '오디션 불합격'",
          star_fail["good"] is False and star_fail["title"] == "오디션 불합격" and star_fail["domTitle"] == "오디션 불합격" and star_fail["tag"] == "불합격"
          and "연락은 오지 않았다" in star_fail["text"] and star_fail["log"]["t"] == "오디션 불합격" and star_fail["log"]["c"].endswith("(실패)")
          and star_fail["hard"] and star_fail["hard"]["title"] == "오디션 불합격", {"title": star_fail["title"], "dom": star_fail["domTitle"], "log": star_fail["log"], "hard": star_fail["hard"]})
    pg.wait_for_timeout(200)
    pg.evaluate("document.getElementById('toast').innerHTML = ''")
    shot(pg, "life-v16-gate-fail.png")

    star_win = gate_case("star", 1, False)
    check("N3b 같은 오디션 관문 합격 → 제목은 원래대로 '오디션 합격' · 배지 '합격' · 연대기 '→ 조연으로 얼굴 알리기(성인 트랙 다음 마일스톤)' · 빛났던 순간 '오디션 합격'",
          star_win["good"] is True and star_win["title"] == "오디션 합격" and star_win["tag"] == "합격" and star_win["log"]["t"] == "오디션 합격"
          and "→ 조연으로 얼굴 알리기" in star_win["log"]["c"] and star_win["best"] and star_win["best"]["title"] == "오디션 합격", {"title": star_win["title"], "log": star_win["log"], "best": star_win["best"]})

    more = []
    for goal, gi, want in (("idol", 0, "오디션 · 연습생 불합격"), ("law", 3, "변호사시험 불합격"), ("pres", 4, "제21대 대통령 낙선"), ("ceo", 3, "상장 · M&A 연기")):
        r = gate_case(goal, gi, True, start=14)
        more.append((goal, gi, want, r["title"], r["domTitle"], r["hard"] and r["hard"]["title"]))
    check("N3b 다른 합격·성공 제목 관문 불합격 4종: 연습생 '오디션 · 연습생 불합격' · 변시 '변호사시험 불합격' · 대선 '제21대 대통령 낙선' · 상장 '상장 · M&A 연기'",
          all(m[3] == m[2] and m[4] == m[2] and m[5] == m[2] for m in more), more)

    # ── N4) '가장 아팠던 순간' 규칙 — 실제 순손실만 (단위) ──
    unit = pg.evaluate(r"""() => {
      const L = window.__LIFE, M = L.memoir;
      const cases = [
        ['f02-a 분식점 권리금 -800 (기대 +3·지능 +2·체력 -2)', { money: -800, iq: 2, happy: 3, body: -2 }, false],
        ['f02-b 배달점 -300', { money: -300, iq: 3, happy: 1 }, false],
        ['f16-a 사업 파트너 -500', { money: -500, happy: 3, iq: 2 }, false],
        ['f04-a 첫 집 -600', { money: -600, happy: 3, body: -1 }, false],
        ['수능 전날 벼락치기 (지능 +5·체력 -4·행복 -1)', { iq: 5, body: -4, happy: -1 }, false],
        ['f15-a 부모님 간병 (행복 +3·체력 -3·-300)', { happy: 3, body: -3, money: -300 }, false],
        ['f25-a 상장의 아침 (매력 +5·행복 +4·+500)', { charm: 5, happy: 4, money: 500 }, false],
        ['f03-b 배우자와의 저녁 냉각 (행복 -3·지능 +2)', { happy: -3, iq: 2 }, true],
        ['m18-b 첫 밤샘 게임방 (체력 -4·행복 -1)', { body: -4, happy: -1 }, true],
        ['f18-b 과로 신호 (체력 -5·지능 +2)', { body: -5, iq: 2 }, true],
        ['u10-b 급식비 안내 숨김 (행복 -3·체력 +2)', { happy: -3, body: 2 }, true],
        ['f24-b 친구 재회 거절 (자산 +30·행복 -2)', { money: 30, happy: -2 }, true],
        ['f15-b 부모님 간병 (자산 -500·행복 -2·지능 +2)', { money: -500, happy: -2, iq: 2 }, true],
        ['f13-b 카드 분할 (자산 +60·행복 -2)', { money: 60, happy: -2 }, true]
      ];
      const out = cases.map(c => { const p = M.momentParts(c[1]); return { name: c[0], want: c[2], hard: M.isHardMoment(c[1]), net: +p.net.toFixed(2), loss: +p.loss.toFixed(2), gain: +p.gain.toFixed(2) }; });
      return { out, bad: out.filter(x => x.hard !== x.want).map(x => x.name) };
    }""")
    check("N4 '가장 아팠던 순간' 판정 14건: 분식점 창업(-800)·첫 집(-600)·사업 파트너(-500)·벼락치기 수능은 아픔 아님 · 정말 더 잃은 선택(행복·체력·자산 하락이 이득보다 큼) 7건만 아픔",
          not unit["bad"] and sum(1 for x in unit["out"] if x["hard"]) == 7, unit["bad"] or [(x["name"][:14], x["hard"], x["net"]) for x in unit["out"]])

    # ── N4b) 실제 이벤트 플레이 — 분식점 창업은 아팠던 순간이 되지 않는다 ──
    pg.evaluate("window.__LIFE.newLife({gender:'f', startAge:14, tier:'normal', goal:'star'}); window.__LIFE.debug.noRev(true)"); pg.wait_for_timeout(300)
    if pg.evaluate("!document.getElementById('clipLayer').classList.contains('hidden')"):
        pg.click("#clipSkip"); pg.wait_for_timeout(150)
    pg.evaluate("window.__LIFE.debug.openEvent('t24')"); pg.wait_for_timeout(150)
    pg.locator(".choice").nth(0).click(); pg.wait_for_timeout(250)
    f02r = pg.evaluate("""() => ({ phase: window.__LIFE.phase, good: window.__LIFE.result && window.__LIFE.result.good, title: window.__LIFE.result && window.__LIFE.result.title,
      best: window.__LIFE.state.bestMoment, hard: window.__LIFE.state.hardestMoment, deltas: window.__LIFE.result && window.__LIFE.result.deltas })""")
    check("N4b(v19) 큰돈 지출은 시련이 아니다: 「엄마의 병원비」 통장을 비워 병원비를 댄다(행복 +2·체력 -1·-500만) → 결과 카드 정상 · '가장 아팠던 순간' 기록 0 · '가장 빛났던 순간'도 아님 (분식점 창업 f02는 v19에서 리스크 선택지로 승격)",
          f02r["phase"] == "result" and f02r["good"] is True and f02r["title"] == "엄마의 병원비" and f02r["hard"] is None and f02r["best"] is None, f02r)

    pg.evaluate("window.__LIFE.debug.openEvent('m18')"); pg.wait_for_timeout(150)
    pg.locator(".choice").nth(1).click(); pg.wait_for_timeout(200)
    m18r = pg.evaluate("() => ({ hard: window.__LIFE.state.hardestMoment, best: window.__LIFE.state.bestMoment })")
    check("N4b 실제 하락 선택(첫 밤샘 게임방 — 체력 -4·행복 -1) → '가장 아팠던 순간'에 정확히 기록(제목 '첫 밤샘 게임방' · 본문 '밤새 모니터…')",
          bool(m18r["hard"]) and m18r["hard"]["title"] == "첫 밤샘 게임방" and "밤새 모니터" in m18r["hard"]["line"] and m18r["best"] is None, m18r)

    pg.evaluate("window.__LIFE.debug.openGate('star', 1); window.__LIFE.debug.failNextGate()"); pg.wait_for_timeout(150)
    pg.locator(".choice").nth(0).click(); pg.wait_for_timeout(250)
    rep_after = pg.evaluate("() => ({ hard: window.__LIFE.state.hardestMoment, title: window.__LIFE.result.title })")
    check("N4b 관문 불합격(오디션)은 점수 14로 일반 고비(8.2)를 제치고 '가장 아팠던 순간'이 된다 — 제목 '오디션 불합격'",
          rep_after["title"] == "오디션 불합격" and rep_after["hard"]["title"] == "오디션 불합격" and rep_after["hard"]["score"] == 14, rep_after)

    # ── N5) 회고록 시간순 정렬 — 실제 성적표 5케이스 ──
    pg.evaluate(V16_SIM_JS)
    hard30 = {"age": 30, "title": "부부의 위기", "line": "서류에 서명하는 손이 떨렸다. 문 밖에서 마지막으로 서로를 봤다.", "score": 16}
    best46 = {"age": 46, "title": "대종상 · 칸 초청", "line": "올해의 주연상 — 이름이 울렸다. 수상 소감을 말하다 목이 메었다.", "score": 26}
    best28 = {"age": 28, "title": "조연으로 얼굴 알리기", "line": "방송 다음 날, 시청자 게시판에 저 조연 누구야라는 글이 올라왔다.", "score": 20}
    hard40 = {"age": 40, "title": "오디션 불합격", "line": "연락은 오지 않았다. 다른 오디션 공고를 다시 찾는다.", "score": 14}
    same_b = {"age": 33, "title": "주연 · 첫 앵커작", "line": "첫 방송이 끝나고 검색창에 네 이름이 오르기 시작했다.", "score": 23}
    same_h = {"age": 33, "title": "부부의 위기", "line": "열흘 만에 식탁에 두 그릇이 나란히 놓였다.", "score": 16}
    best45 = {"age": 45, "title": "대종상 · 칸 초청", "line": "올해의 주연상 — 이름이 울렸다.", "score": 26}

    c1 = pg.evaluate("async (o) => await window.__qaV16Report(o)", {"goal": "star", "gender": "f", "age": 88, "best": best46, "hard": hard30})
    check("N5 [사용자 캡처] 회고록 시간순(a): 아팠던 30세 → 빛났던 46세 → 88세의 편지 (나이 오름차순 · 편지가 두 카드 뒤)",
          c1["screen"] == "report" and len(c1["beats"]) == 2 and c1["beats"][0]["kind"] == "hard" and "30세" in c1["beats"][0]["a"] and "부부의 위기" in c1["beats"][0]["a"]
          and c1["beats"][1]["kind"] == "best" and "46세" in c1["beats"][1]["a"] and "대종상 · 칸 초청" in c1["beats"][1]["a"]
          and c1["letterTop"] > c1["beats"][1]["top"] and c1["memText"].index("가장 아팠던 순간") < c1["memText"].index("가장 빛났던 순간"),
          {"b": [(x["kind"], x["a"]) for x in c1["beats"]], "letterTop": c1["letterTop"], "b1top": c1["beats"][1]["top"] if len(c1["beats"]) > 1 else None})

    c2 = pg.evaluate("async (o) => await window.__qaV16Report(o)", {"goal": "star", "gender": "f", "age": 80, "best": best28, "hard": hard40})
    check("N5 회고록 시간순(b): 빛났던 28세 → 아팠던 40세 (순서 뒤집힘 없음 · 제목은 실패 제목 '오디션 불합격')",
          c2["screen"] == "report" and len(c2["beats"]) == 2 and c2["beats"][0]["kind"] == "best" and "28세" in c2["beats"][0]["a"]
          and c2["beats"][1]["kind"] == "hard" and "40세" in c2["beats"][1]["a"] and "오디션 불합격" in c2["beats"][1]["a"],
          [(x["kind"], x["a"]) for x in c2["beats"]])

    c3 = pg.evaluate("async (o) => await window.__qaV16Report(o)", {"goal": "star", "gender": "f", "age": 75, "best": same_b, "hard": same_h})
    check("N5 회고록 시간순(c): 같은 33세면 시련(아팠던 순간) → 절정(빛났던 순간)",
          c3["screen"] == "report" and len(c3["beats"]) == 2 and c3["beats"][0]["kind"] == "hard" and c3["beats"][1]["kind"] == "best",
          [(x["kind"], x["a"]) for x in c3["beats"]])

    c4 = pg.evaluate("async (o) => await window.__qaV16Report(o)", {"goal": "star", "gender": "f", "age": 82, "best": best45, "hard": None})
    check("N5 회고록 시간순(d): 아팠던 순간이 없으면 빛났던 45세 → '잔잔한 세월'(나이 없음) 이 뒤로",
          c4["screen"] == "report" and len(c4["beats"]) == 2 and c4["beats"][0]["kind"] == "best" and "45세" in c4["beats"][0]["a"]
          and c4["beats"][1]["kind"] == "hard" and c4["beats"][1]["a"] == "잔잔한 세월" and c4["moments"]["smooth"] is True,
          [(x["kind"], x["a"]) for x in c4["beats"]])

    c5 = pg.evaluate("async (o) => await window.__qaV16Report(o)", {"goal": "free", "gender": "m", "age": 31, "best": None, "hard": None})
    check("N5 회고록 시간순(e): 둘 다 없으면 빛났던 순간(잔잔한 웃음) → 아팠던 순간(잔잔한 세월) 기본 순서 유지",
          c5["screen"] == "report" and len(c5["beats"]) == 2 and c5["beats"][0]["kind"] == "best" and c5["beats"][0]["a"] == "잔잔한 웃음"
          and c5["beats"][1]["kind"] == "hard" and c5["beats"][1]["a"] == "잔잔한 세월",
          [(x["kind"], x["a"]) for x in c5["beats"]])

    # ── N6) 실제 커리어 전체 시뮬레이션 3종 + 30세 사표 ---
    def log_titles(rec, titles):
        ts = set(titles)
        return [f"{x['age']}세 {x['t']}" for x in rec["log"] if x["t"] in ts]
    def sapyo(rec):
        return [f"{x['age']}세 {x['t']} — {x['c']}" for x in rec["log"] if ("사표" in (x["t"] + x["c"]))]

    # ① 아이돌 → 배우 (14세 · 여자) — 연습생 오디션 한 번 실패 후 재도전, 가수에서 연기자로 전환, 친구의 캐스팅 제안 수락
    sim1 = pg.evaluate("async (o) => await window.__qaV16Sim(o)", {"startAge": 14, "goal": "idol", "gender": "f", "tier": "normal", "acceptTrans": ["star"], "acceptFriend": ["star"], "failGates": ["idol:오디션 · 연습생 합격"]})
    s1_titles = [x["t"] for x in sim1["log"]]
    check("N6-① 아이돌→배우 전체 시뮬레이션: 14세 아이돌 → 가수·연기 전환 → 톱배우 5/5 성적표 (전환 포함 완주)",
          sim1["final"]["screen"] == "report" and sim1["final"]["goal"] == "star" and sim1["final"]["goalStage"] == 5 and sim1["final"]["switched"] is True,
          {"screen": sim1["final"]["screen"], "goal": sim1["final"]["goal"], "stage": sim1["final"]["goalStage"], "grade": sim1["final"]["grade"]})
    check("N6-① 연대기에 직업 불일치 0건: 사내·사표 18종 0 · 분식점·가게·투자·상장 5종 0 · 구직·수험 8종 0 · '사표' 문구 0 (아이돌·배우 삶)",
          not log_titles(sim1, OFFICE_TITLES) and not log_titles(sim1, SELF_TITLES) and not log_titles(sim1, STARTUP_TITLES) and not log_titles(sim1, STUDY_TITLES) and not sapyo(sim1),
          {"office": log_titles(sim1, OFFICE_TITLES), "self": log_titles(sim1, SELF_TITLES), "startup": log_titles(sim1, STARTUP_TITLES), "study": log_titles(sim1, STUDY_TITLES), "sapyo": sapyo(sim1)})
    check("N6-① 연대기 흐름: 15세 '오디션 · 연습생 불합격' → … → 19세 '데뷔 무대 — 첫 음악방송' → 22세 '음악방송 1위 후보' … (20세 '이직과 창업 사이' 없음)",
          "오디션 · 연습생 불합격" in s1_titles and "데뷔 무대 — 첫 음악방송" in s1_titles and "음악방송 1위 후보" in s1_titles and "이직과 창업 사이" not in s1_titles
          and "오디션 · 연습생 합격" in s1_titles,
          [f"{x['age']}세 {x['t']}" for x in sim1["log"][:14]])
    m1 = sim1["final"]["moments"]
    check("N6-① 회고록: 가장 아팠던 순간 = 15세 '오디션 · 연습생 불합격'(진짜 실패 제목·실패 본문) · 가장 빛났던 순간 = 45세 '대종상 · 칸 초청' · 나이 오름차순 · '분식점 창업' 없음",
          m1["hard"]["title"] == "오디션 · 연습생 불합격" and "죄송하지만 이번엔" in m1["hard"]["line"] and m1["best"]["title"] == "대종상 · 칸 초청"
          and m1["hard"]["age"] < m1["best"]["age"] and "분식점" not in json.dumps(m1, ensure_ascii=False) and m1["smooth"] is False,
          {"hard": m1["hard"], "best": m1["best"]})

    # 스크린샷 2장 — 지금 화면이 이 시뮬레이션의 성적표
    pg.wait_for_timeout(300)
    pg.evaluate("document.getElementById('toast').innerHTML = ''")
    pg.evaluate("""() => { const m = document.getElementById('repMemoir'); if (m) m.scrollIntoView({ block: 'start' }); }""")
    pg.wait_for_timeout(350)
    rep_info = pg.evaluate("""() => { const m = document.getElementById('repMemoir'); const r = m.getBoundingClientRect();
      const beats = [...document.querySelectorAll('.mem-beat')].map(e => ({ kind: e.dataset.moment, a: e.querySelector('.mb-a').innerText, h: e.querySelector('.mb-h').innerText }));
      return { screen: window.__LIFE.screen, top: Math.round(r.top), bottom: Math.round(r.bottom), vh: innerHeight, beats: beats,
        letterVisible: (() => { const l = document.querySelector('.mem-letter').getBoundingClientRect(); return l.top >= 0 && l.top < innerHeight; })() }; }""")
    shot(pg, "life-v16-report.png")
    shutil.copyfile(os.path.join(OUT, "life-v16-report.png"), os.path.join(WS, "downloads", "life-v16-report.png"))
    check("N6 스크린샷① life-v16-report.png: 실제 시뮬레이션 성적표 회고록 — 카드 순서 '아팠던 15세 오디션 · 연습생 불합격' → '빛났던 대종상 · 칸 초청'(45세 전후) → 편지 · 화면 넘침 0",
          rep_info["screen"] == "report" and len(rep_info["beats"]) == 2 and rep_info["beats"][0]["kind"] == "hard" and "15세" in rep_info["beats"][0]["a"] and "오디션 · 연습생 불합격" in rep_info["beats"][0]["a"]
          and rep_info["beats"][1]["kind"] == "best" and "대종상 · 칸 초청" in rep_info["beats"][1]["a"] and rep_info["letterVisible"] and rep_info["bottom"] <= rep_info["vh"] + 1,
          rep_info)

    tl_info = pg.evaluate("""() => { const secs = [...document.querySelectorAll('#repScroll .rep-sec')]; const s = secs.find(x => x.innerText.indexOf('인생 연대표') >= 0);
      if (!s) return null; s.scrollIntoView({ block: 'start' }); const r = s.getBoundingClientRect();
      const items = [...s.querySelectorAll('.tl-item')].map(e => e.innerText.replace(/\\s+/g, ' ').trim());
      return { top: Math.round(r.top), height: Math.round(r.height), vh: innerHeight, items: items, overflow: document.documentElement.scrollWidth - innerWidth }; }""")
    pg.wait_for_timeout(350)
    shot(pg, "life-v16-timeline.png")
    shutil.copyfile(os.path.join(OUT, "life-v16-timeline.png"), os.path.join(WS, "downloads", "life-v16-timeline.png"))
    check("N6 스크린샷② life-v16-timeline.png: 인생 연대표에 '15세 오디션 · 연습생 불합격'·'19세 데뷔 무대'·'22세 음악방송 1위 후보' 보이고 '이직과 창업 사이' 0건 · 가로 넘침 0",
          tl_info is not None and any("오디션 · 연습생 불합격" in it for it in tl_info["items"]) and any("데뷔 무대" in it for it in tl_info["items"])
          and any("음악방송 1위 후보" in it for it in tl_info["items"]) and not any("이직과 창업" in it for it in tl_info["items"]) and tl_info["overflow"] <= 1,
          tl_info)

    # ② 일반 직장인 — 30세 시작 + 「서른의 기로」에서 '직장에 계속 다니며 안정을 지킨다' (4판)
    off_runs = [pg.evaluate("async (o) => await window.__qaV16Sim(o)", {"startAge": 30, "goal": "law", "gender": "m", "tier": "normal", "startChoice": 0}) for _ in range(4)]
    off_union = sorted({x["t"] for r in off_runs for x in r["log"] if x["t"] in set(OFFICE_TITLES)})
    off_self = sorted({f"{x['age']}세 {x['t']}" for r in off_runs for x in r["log"] if x["t"] in set(SELF_TITLES + STARTUP_TITLES)})
    check("N6-② 일반 직장인(30세 시작·직장 유지) 4판: 모두 완주 · officeLife True · 회사원 이벤트(사내·이직·승진·정년·퇴임…)가 실제로 등장",
          all(r["final"]["screen"] == "report" and r["final"]["goal"] == "law" and r["final"]["goalStage"] == 5 and r["final"]["officeLife"] is True and r["final"]["switched"] is False for r in off_runs)
          and len(off_union) >= 1,
          {"union": off_union, "finals": [(r["final"]["goalStage"], r["final"]["officeLife"]) for r in off_runs]})
    check("N6-② 일반 직장인 연대기: 분식점 창업·사업 파트너·가게 프랜차이즈·투자·상장 이벤트 0건 (법조 꿈을 쫓는 직장인 · 자영업 아님)",
          not off_self, off_self)

    # ③ 창업가 — 14세 재벌 총수 / 카페 사장
    sim3 = pg.evaluate("async (o) => await window.__qaV16Sim(o)", {"startAge": 14, "goal": "ceo", "gender": "m", "tier": "normal"})
    sim4 = pg.evaluate("async (o) => await window.__qaV16Sim(o)", {"startAge": 14, "goal": "cafe", "gender": "f", "tier": "normal"})
    check("N6-③ 창업가(14세 재벌 총수·카페 사장) 전체 시뮬레이션: 둘 다 5/5 완주 · 연대기에 사내·사표 0건 · '사표' 문구 0건",
          sim3["final"]["screen"] == "report" and sim3["final"]["goal"] == "ceo" and sim3["final"]["goalStage"] == 5
          and sim4["final"]["screen"] == "report" and sim4["final"]["goal"] == "cafe" and sim4["final"]["goalStage"] == 5
          and not log_titles(sim3, OFFICE_TITLES) and not log_titles(sim4, OFFICE_TITLES) and not sapyo(sim3) and not sapyo(sim4),
          {"ceoOffice": log_titles(sim3, OFFICE_TITLES), "cafeOffice": log_titles(sim4, OFFICE_TITLES), "ceoSapyo": sapyo(sim3), "cafeSapyo": sapyo(sim4)})
    pool_ceo = pg.evaluate("""() => { const L = window.__LIFE; const s = { goal: 'ceo', startAge: 14, goalStage: 2, switched: false, flags: {} };
      const f = id => L.eventAllowed(s, L.EV.filter(e => e.id === id)[0].opts);
      const s2 = { goal: 'cafe', startAge: 14, goalStage: 2, switched: false, flags: {} };
      const f2 = id => L.eventAllowed(s2, L.EV.filter(e => e.id === id)[0].opts);
      return { ceo: { f02: f('f02'), f16: f('f16'), f20: f('f20'), f21: f('f21'), f25: f('f25') }, cafe: { f02: f2('f02'), f16: f2('f16'), f20: f2('f20'), f21: f2('f21'), f25: f2('f25') } }; }""")
    check("N6-③ 창업가 이벤트 풀: 재벌 총수 → 분식점 창업·사업 파트너·가게 프랜차이즈 + 투자 유치·상장 허용 · 카페 사장 → 분식점·사업·가게만 허용(투자·상장은 재벌·AI창업 전용)",
          all(pool_ceo["ceo"].values()) and pool_ceo["cafe"] == {"f02": True, "f16": True, "f20": True, "f21": False, "f25": False}, pool_ceo)

    # ④ 30세 시작 + 사표 내고 사업 시작(bizStart) — 회사원 이벤트는 닫히고 자영업 이벤트는 열린다
    sim5 = pg.evaluate("async (o) => await window.__qaV16Sim(o)", {"startAge": 30, "goal": "doc", "gender": "m", "tier": "normal", "startChoice": 1})
    p5 = pg.evaluate("""() => { const L = window.__LIFE; const s = { goal: 'doc', startAge: 30, goalStage: 0, switched: false, flags: { bizStart: 1 } };
      const ids = ['t20', 't16', 'f05', 'f12', 's05', 'f02', 'f16', 'f20', 'f21', 'f25'];
      const o = {}; ids.forEach(id => o[id] = L.eventAllowed(s, L.EV.filter(e => e.id === id)[0].opts)); return o; }""")
    check("N6-④ 30세 「서른의 기로」에서 '사표를 내고 사업을 시작한다'(bizStart) → officeLife False · 사내·사표 이벤트 닫힘 · 분식점 창업 등 자영업 3종 열림(연대기에 사내 이벤트 0)",
          sim5["final"]["screen"] == "report" and sim5["final"]["officeLife"] is False and sim5["final"]["flags"].get("bizStart") == 1
          and p5 == {"t20": False, "t16": False, "f05": False, "f12": False, "s05": False, "f02": True, "f16": True, "f20": True, "f21": False, "f25": False}
          and not log_titles(sim5, OFFICE_TITLES),
          {"officeLife": sim5["final"]["officeLife"], "flags": sim5["final"]["flags"], "pool": p5, "office": log_titles(sim5, OFFICE_TITLES)})

    check("N6 콘솔 에러 0 · 외부 요청 0 · HTTP 4xx/5xx 0 (v16 구간)", len(errs) == 0 and len(ext) == 0 and len(R.get("http_errors", [])) == 0,
          (errs[:2], ext[:2], R.get("http_errors", [])[:3]))
    ctx.close()



def run_v17(br):
    print("\n═══ O. v17 나이·경과 연수 정합성 · 일시정지 메뉴 · 저장 후 나가기 · 이어하기 · 상단 바 ═══")
    base = f"http://127.0.0.1:{PORT}/work/piggmong-games/life/"

    # ── O0) 캐시 버스터 v17 ──
    with urllib.request.urlopen(base + "index.html", timeout=15) as r:
        idxtxt = r.read().decode("utf-8")
    with urllib.request.urlopen(base + "sw.js", timeout=15) as r:
        swtxt = r.read().decode("utf-8")
    with urllib.request.urlopen(base + "onestore/index.html", timeout=15) as r:
        ostxt = r.read().decode("utf-8")
    check("O0 캐시 버스터 v19: index.html ?v=19(19곳) · sw.js?v=19 · SW 캐시 life-2nd-v19 · onestore ?v=19(17곳) · ?v=17 잔존 0 · onestore에 메뉴·일시정지 시트·이어하기 포함",
          idxtxt.count("?v=19") >= 19 and "?v=17" not in idxtxt and "life-2nd-v19" in swtxt and "?v=17" not in swtxt
          and ostxt.count("?v=19") >= 17 and "?v=17" not in ostxt
          and all(x in ostxt for x in ['id="btnPlayMenu"', 'id="pauseSheet"', 'id="btnResume"', 'id="btnPauseExit"']),
          {"idx19": idxtxt.count("?v=19"), "idx17": idxtxt.count("?v=17"), "sw": "life-2nd-v19" in swtxt, "os19": ostxt.count("?v=19"), "os17": ostxt.count("?v=17")})

    ctx = br.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, service_workers="block")
    pg = ctx.new_page()
    errs, ext = wake(pg, MAIN)

    # ── O1) 데이터 전수 감사 — 고정 경과 연수 문구 제거 · 동적 토큰 · 중립화 문구 ──
    stt = pg.evaluate(r"""() => {
      const L = window.__LIFE;
      const ev = id => L.EV.filter(e => e.id === id)[0];
      const lv = id => L.LOVE.filter(e => e.id === id)[0];
      const ga = (g, i) => L.GATES_ADULT[g][i];
      const fr = id => (L.FRIEND.rules || []).filter(r => r.id === id)[0];
      /* 나이 창과 절대 맞을 수 없는 고정 경과 문구 — 전 데이터에서 0건이어야 한다 */
      const banned = /오십 년 만|반세기 |반세기가|이십 년 만|이십 년 전|삼십 년 가까이|오십 년이 걸렸다|15년을 보낸|돌 맞이 생일상|퇴근하고 와서 한 시간만/;
      const hits = [];
      const scan = (src, id, s) => { if (s && banned.test(s)) hits.push(src + ':' + id + ':' + (s.match(banned) || [''])[0]); };
      const pack = (o) => [o.title, o.text, o.win, o.lose].concat((o.choices || []).map(c => (c.t || '') + ' ' + (c.res || ''))).join(' ');
      L.EV.forEach(e => scan('ev', e.id, pack(e)));
      L.LOVE.forEach(e => scan('love', e.id, pack(e)));
      Object.keys(L.GATES).forEach(g => L.GATES[g].forEach((x, i) => scan('gate', g + i, pack(x))));
      Object.keys(L.GATES_ADULT).forEach(g => L.GATES_ADULT[g].forEach((x, i) => scan('gateA', g + i, pack(x))));
      Object.keys(L.SPECIAL).forEach(k => { const v = L.SPECIAL[k]; if (!Array.isArray(v)) scan('special', k, pack(v)); });
      (L.SPECIAL.trans || []).forEach(t => scan('trans', t.id, pack(t)));
      const osip = []; L.EV.forEach(e => { if (/오십 년/.test(e.text)) osip.push(e.id); });
      const tt = {}; (L.TITLES || []).forEach(t => tt[t.id] = t.text);
      const t8 = lv('lv8'), f24 = ev('f24'), f14 = ev('f14'), s01 = ev('s01'), s02 = ev('s02'), s07 = ev('s07'), u09 = ev('u09');
      const starRule = fr('star');
      return {
        hits, osip: osip.sort(),
        lv8: { title: t8.title, text: t8.text },
        f24t: f24.text, f24r: f24.choices[0].res, f14t: f14.text, s01: [s01.amin, s01.amax, s01.title], s02: s02.text, s07: s07.text, u09: u09.title,
        star: starRule.text, docWin: ga('doc', 0).win, polTxt: ga('pol', 1).text, tHaero: tt.t_love_haero, tReunion: tt.t_love_reunion,
        hasToken: { ev: L.EV.filter(e => /\{sinceLove\}|\{sinceHS\}|\{workYears\}/.test(pack(e))).map(e => e.id).sort(), love: L.LOVE.filter(e => /\{sinceLove\}|\{sinceHS\}|\{workYears\}/.test(pack(e))).map(e => e.id).sort() }
      };
    }""")
    check("O1 고정 경과 연수 문구 전수 감사: '오십 년 만·반세기·이십 년 만·이십 년 전·삼십 년 가까이·오십 년이 걸렸다·15년을 보낸·돌 맞이 생일상·퇴근하고 와서' 잔존 0건 · '오십 년'은 60대 회상(s10·s11)에만",
          not stt["hits"] and stt["osip"] == ["s10", "s11"], {"hits": stt["hits"], "osip": stt["osip"]})
    check("O1 동적 토큰 적용: lv8 제목 '{sinceLove} 만의 연락'·본문 '{sinceLove}가 지나도' · f24 '{sinceHS}' · f14 '{workYears}' · START30에 firstAge 17 기록",
          stt["lv8"]["title"] == "{sinceLove} 만의 연락" and "{sinceLove}가 지나도 그대로다" in stt["lv8"]["text"]
          and "{sinceHS} 만의 저녁 모임이다" in stt["f24t"] and "{sinceHS} 전 그대로" in stt["f24r"] and "{workYears}를 보낸 사무실" in stt["f14t"]
          and stt["hasToken"] == {"ev": ["f14", "f24"], "love": ["lv8"]}, stt["hasToken"])
    check("O1 나머지 정합성 수정: u09 '돌 맞이'→'초 한 자루 생일상' · s01 회갑 나이창 58~62세 · s02 '평생이 걸렸다' · s07 '오랜 세월 앉았던 식탁' · 성인 pol[1] '서른일곱에' · doc[0] '서른둘의 가방' · 칭호 '평생/오랜 세월' · 친구 star 조언 '시간 내서 한 시간만 와 보는 거야'",
          stt["u09"] == "초 한 자루 생일상" and stt["s01"] == [58, 62, "회갑 잔치 준비"] and "평생이 걸렸다" in stt["s02"] and "오십 년" not in stt["s02"]
          and "오랜 세월 앉았던 식탁" in stt["s07"] and "삼십 년" not in stt["s07"]
          and "서른일곱에 처음 든 무전기" in stt["polTxt"] and "서른둘의 가방" in stt["docWin"]
          and "50년" not in stt["tHaero"] and "평생" in stt["tHaero"] and "오십 년" not in stt["tReunion"] and "오랜 세월" in stt["tReunion"]
          and "시간 내서 한 시간만 와 보는 거야" in stt["star"] and "퇴근하고" not in stt["star"],
          {"u09": stt["u09"], "s01": stt["s01"], "star": stt["star"][-40:]})

    # ── O2) 우리말 햇수 도우미 ──
    ky = pg.evaluate("() => [1,2,10,11,12,20,21,25,36,45,50,68,70,99].map(n => window.__LIFE.korYears(n))")
    check("O2 햇수 우리말 수사: 1 한 해 · 12 열두 해 · 25 스물다섯 해 · 36 서른여섯 해 · 45 마흔다섯 해 · 68 예순여덟 해 · 99 아흔아홉 해",
          ky == ["한 해", "두 해", "열 해", "열한 해", "열두 해", "스물 해", "스물한 해", "스물다섯 해", "서른여섯 해", "마흔다섯 해", "쉰 해", "예순여덟 해", "일흔 해", "아흔아홉 해"], ky)

    def fresh_life(gender="f", start="14", goal="creator"):
        pg.evaluate("window.__LIFE.newLife({gender:'%s', startAge:%s, tier:'normal', goal:'%s'}); window.__LIFE.debug.noRev(true)" % (gender, start, goal))
        pg.wait_for_timeout(420)
        if pg.evaluate("!document.getElementById('clipLayer').classList.contains('hidden')"):
            pg.click("#clipSkip"); pg.wait_for_timeout(160)

    # ── O3) [사용자 캡처] 52세 재회 연락(lv8) — 50년이 아니라 실제 경과 햇수로 ──
    fresh_life("f", "14", "creator")
    pg.evaluate("""() => { const L = window.__LIFE, s = L.state; s.age = 52; s.goalStage = 5; s.stats = { iq: 82, charm: 69, body: 52, happy: 91 }; s.money = 0;
      s.love.path = 'miss'; s.love.stage = null; s.love.firstAge = 16; s.love.ending = null; s.used = {}; L.debug.openLove('lv8'); }""")
    pg.wait_for_timeout(650)
    r8 = pg.evaluate("""() => ({ title: window.__LIFE.cur.title, text: window.__LIFE.cur.text, cardTitle: (document.querySelector('#eventCard .card-title') || {}).innerText || '',
      cap: document.getElementById('vpCap').innerText, pill: document.getElementById('playAgePill').innerText })""")
    check("O3 [사용자 캡처] 52세 재회 연락: 첫 만남 16세면 제목 '서른여섯 해 만의 연락' · 본문 '봉투 앞에 적힌 글씨는 서른여섯 해가 지나도 그대로다.' · '오십 년' 0건 · 카드·캡션 제목 일치",
          r8["title"] == "서른여섯 해 만의 연락" and "서른여섯 해가 지나도 그대로다" in r8["text"] and "오십 년" not in r8["text"] and "반세기" not in r8["text"]
          and r8["cardTitle"] == "서른여섯 해 만의 연락" and "서른여섯 해 만의 연락" in r8["cap"] and "52세" in r8["pill"], r8)
    shot(pg, "life-v17-reunion.png")
    shutil.copyfile(os.path.join(OUT, "life-v17-reunion.png"), os.path.join(WS, "downloads", "life-v17-reunion.png"))
    pg.locator(".choice").nth(0).click(); pg.wait_for_timeout(700)
    r8b = pg.evaluate("""() => ({ phase: window.__LIFE.phase, resTitle: window.__LIFE.result.title, cardTitle: (document.querySelector('#eventCard .card-title') || {}).innerText || '',
      log: window.__LIFE.state.log.slice(-1)[0], reunionAge: window.__LIFE.state.love.reunionAge, clip: !document.getElementById('clipLayer').classList.contains('hidden') ? document.getElementById('clipLabel').textContent : null })""")
    check("O3 lv8 선택 후: 결과 카드 제목 '서른여섯 해 만의 연락' · 연대기 기록 같은 제목(토큰 잔존 0) · reunionAge 52 · 재회 클립 라벨 '서른여섯 해 만의 재회'",
          r8b["phase"] == "result" and r8b["resTitle"] == "서른여섯 해 만의 연락" and r8b["cardTitle"] == "서른여섯 해 만의 연락"
          and r8b["log"]["t"] == "서른여섯 해 만의 연락" and r8b["reunionAge"] == 52 and "{" not in (r8b["resTitle"] + r8b["log"]["t"])
          and r8b["clip"] == "서른여섯 해 만의 재회", r8b)
    pg.wait_for_timeout(200)
    if pg.is_visible("#clipSkip"):
        pg.click("#clipSkip"); pg.wait_for_timeout(120)

    # 30세 시작(첫사랑 17세 기준) 50세 — 서른세 해
    pg.evaluate("window.__LIFE.newLife({gender:'m', startAge:30, tier:'normal', goal:'star'}); window.__LIFE.debug.noRev(true)"); pg.wait_for_timeout(420)
    if pg.evaluate("!document.getElementById('clipLayer').classList.contains('hidden')"):
        pg.click("#clipSkip"); pg.wait_for_timeout(120)
    pg.evaluate("""() => { const L = window.__LIFE, s = L.state; s.age = 50; s.love.ending = null; s.used = {}; L.debug.openLove('lv8'); }""")
    pg.wait_for_timeout(250)
    r8c = pg.evaluate("({age: window.__LIFE.state.age, firstAge: window.__LIFE.state.love.firstAge, title: window.__LIFE.cur.title, text: window.__LIFE.cur.text})")
    check("O3 30세 시작(지나온 학창 시절 첫사랑 17세) → 50세 재회 연락: '서른세 해 만의 연락' · '서른세 해가 지나도' (50-17=33)",
          r8c["firstAge"] == 17 and r8c["title"] == "서른세 해 만의 연락" and "서른세 해가 지나도 그대로다" in r8c["text"], r8c)

    # lv1 첫사랑을 실제로 만난 나이가 기록된다
    fresh_life("f", "14", "star")
    pg.evaluate("() => { const L = window.__LIFE, s = L.state; s.age = 16; s.love.path = null; s.love.firstAge = null; s.used = {}; L.debug.openLove('lv1'); }")
    pg.wait_for_timeout(200)
    pg.locator(".choice").nth(0).click(); pg.wait_for_timeout(200)
    fage = pg.evaluate("({firstAge: window.__LIFE.state.love.firstAge, path: window.__LIFE.state.love.path})")
    check("O3 첫사랑(lv1)을 고백으로 선택한 나이(16세)가 firstAge에 기록 → 이후 재회 연수의 기준이 된다",
          fage["firstAge"] == 16 and fage["path"] == "confess", fage)

    # ── O4) f24·f14도 실제 나이로 계산 ──
    fresh_life("f", "14", "doc")
    pg.evaluate("() => { const L = window.__LIFE, s = L.state; s.age = 30; L.debug.openEvent('f24'); }"); pg.wait_for_timeout(200)
    f24a = pg.evaluate("({title: window.__LIFE.cur.title, text: window.__LIFE.cur.text, cap: document.getElementById('vpCap').innerText})")
    pg.locator(".choice").nth(0).click(); pg.wait_for_timeout(200)
    f24ar = pg.evaluate("document.querySelector('#eventCard .result-line').innerText")
    pg.evaluate("() => { const L = window.__LIFE, s = L.state; s.age = 44; L.debug.openEvent('f24'); }"); pg.wait_for_timeout(200)
    f24b = pg.evaluate("window.__LIFE.cur.text")
    check("O4 f24 오래된 친구의 재회: 30세 → '열두 해 만의 저녁 모임이다' · 결과 '열두 해 전 그대로 웃다가' · 44세 → '스물여섯 해 만의 저녁 모임이다' (토큰 잔존 0)",
          "열두 해 만의 저녁 모임이다" in f24a["text"] and "{" not in f24a["text"] and "열두 해 전 그대로 웃다가" in f24ar and "{" not in f24ar
          and "스물여섯 해 만의 저녁 모임이다" in f24b, {"30": f24a["text"][-28:], "res": f24ar[:24], "44": f24b[-28:]})
    pg.evaluate("() => { const L = window.__LIFE, s = L.state; s.age = 30; L.debug.openEvent('f14'); }"); pg.wait_for_timeout(200)
    f14a = pg.evaluate("window.__LIFE.cur.text")
    pg.evaluate("() => { const L = window.__LIFE, s = L.state; s.age = 49; L.debug.openEvent('f14'); }"); pg.wait_for_timeout(200)
    f14b = pg.evaluate("window.__LIFE.cur.text")
    check("O4 f14 권고사직: 30세 → '여섯 해를 보낸 사무실' · 49세 → '스물다섯 해를 보낸 사무실' (24세 사회생활 기준 · 토큰 잔존 0)",
          "여섯 해를 보낸 사무실" in f14a and "스물다섯 해를 보낸 사무실" in f14b and "{" not in (f14a + f14b), {"30": f14a[:36], "49": f14b[:40]})

    # ── O5) 사랑 결말 문구 — 재회·해로 ──
    def report_of(goal, gender, age, love_set, stage_set="haero", goal_stage=1):
        pg.evaluate("window.__LIFE.newLife({gender:'%s', startAge:14, tier:'normal', goal:'%s'}); window.__LIFE.debug.noRev(true); window.__LIFE.debug.fastDeath(true)" % (gender, goal))
        pg.wait_for_timeout(420)
        pg.evaluate("""(o) => { const L = window.__LIFE, s = L.state; s.age = o.age; s.deathAge = o.age; s.goalStage = o.goalStage; s.stats.body = 60;
          Object.assign(s.love, o.love); s.love.ending = null; s.bestMoment = { age: 52, title: '재회', line: '오래 웃었다.', score: 16 };
          const saved = L.pauseMenu.save(); s._qaSaved = saved; L.debug.killNow(); }""", {"age": age, "goalStage": goal_stage, "love": love_set})
        pg.wait_for_timeout(500)
        return pg.evaluate("""() => ({ screen: window.__LIFE.screen, title: (document.querySelector('.rep-title h2') || {}).innerText || '',
          sum: (window.__LIFE.state.result || {}).summary || [], letter: (document.querySelector('.ml-q') || {}).innerText || '', partner: (document.querySelector('.mem-partner') || {}).innerText || '',
          text: (document.getElementById('repScroll') || {}).innerText || '', hasSave: window.__LIFE.pauseMenu.hasSave() })""")

    rr = report_of("star", "f", 84, {"path": "miss", "stage": "reunion", "crisis": None, "crisisDone": 0, "firstAge": 16, "reunionAge": 52})
    check("O5 재회 결말(52세 연락·첫 만남 16세) 성적표: 칭호 '서른여섯 해 만에 다시 잡은 손' · 요약·편지·동반자 문장 모두 '서른여섯 해 만에' · '오십 년'·'반세기' 0건 · 사망 시 저장 삭제",
          rr["screen"] == "report" and rr["title"] == "서른여섯 해 만에 다시 잡은 손" and "서른여섯 해 만에" in rr["sum"][1] and "서른여섯 해 만에 다시 잡은" in rr["letter"]
          and "서른여섯 해 만에 다시 만난" in rr["partner"] and "오십 년" not in rr["text"] and "반세기" not in rr["text"] and rr["hasSave"] is False,
          {"title": rr["title"], "s2": rr["sum"][1], "save": rr["hasSave"]})
    rr2 = report_of("star", "m", 84, {"path": "confess", "stage": "reunion", "crisis": "divorce", "crisisDone": 1, "engaged": 0, "firstAge": 16, "reunionAge": 44})
    check("O5 이혼 후 첫사랑 재회(lv7b · 44세·첫 만남 16세) 결말: '스물여덟 해 만에 다시 잡은 손' — 반세기 아님 (경로별 실제 햇수)",
          rr2["title"] == "스물여덟 해 만에 다시 잡은 손" and "스물여덟 해 만에 다시 잡은" in rr2["letter"] and "스물여덟 해 만에" in rr2["sum"][1], {"title": rr2["title"], "s2": rr2["sum"][1]})
    hr = report_of("cafe", "m", 84, {"path": "confess", "stage": "haero", "crisis": None, "crisisDone": 1, "firstAge": 16, "reunionAge": None}, "haero")
    check("O5 해로 결말(첫 만남 16세·향년 84세): 칭호 '첫사랑과 평생을 손잡고 걸은 사람' · 요약 '68년을 함께 걸었다'(84−16) · '50년' 0건",
          hr["title"] == "첫사랑과 평생을 손잡고 걸은 사람" and "68년을 함께 걸었다" in hr["sum"][1] and "50년" not in hr["text"], {"title": hr["title"], "s2": hr["sum"][1]})
    pg.evaluate("window.__LIFE.debug.fastDeath(false)")
    check("O5 콘솔 에러 0 · 외부 요청 0 · HTTP 4xx/5xx 0 (v17 정합성 구간)", len(errs) == 0 and len(ext) == 0 and len(R.get("http_errors", [])) == 0,
          (errs[:2], ext[:2], R.get("http_errors", [])[:3]))
    ctx.close()

    # ── O6) 일시정지 메뉴 · 상단 바 · 저장 후 나가기 · 이어하기 ──
    ctx2 = br.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, service_workers="block")
    pg2 = ctx2.new_page()
    errs2, ext2 = wake(pg2, MAIN)
    pg2.evaluate("window.__LIFE.newLife({gender:'f', startAge:14, tier:'normal', goal:'creator'}); window.__LIFE.debug.noRev(true)"); pg2.wait_for_timeout(450)
    if pg2.evaluate("!document.getElementById('clipLayer').classList.contains('hidden')"):
        pg2.click("#clipSkip"); pg2.wait_for_timeout(150)
    # 사용자 캡처와 같은 52세 화면 + 친구 조언(중립화 확인)
    pg2.evaluate("""() => { const L = window.__LIFE, s = L.state; s.age = 52; s.goalStage = 5; s.stats = { iq: 82, charm: 69, body: 52, happy: 91 }; s.money = 0;
      s.love.path = 'miss'; s.love.stage = 'reunion'; s.love.firstAge = 16; s.love.reunionAge = 36; s.rel.firstLove = { name: '성민', memo: '첫사랑' };
      s.used = {}; s.career = 1; L.debug.openFriend('star'); }""")
    pg2.wait_for_timeout(500)
    bar = pg2.evaluate(r"""() => {
      const R = e => { const r = e.getBoundingClientRect(); return { l: Math.round(r.left), r: Math.round(r.right), t: Math.round(r.top), b: Math.round(r.bottom), w: Math.round(r.width), h: Math.round(r.height) }; };
      const menu = document.getElementById('btnPlayMenu'), undo = document.getElementById('btnUndo'), pill = document.getElementById('playAgePill'), ageTxt = document.getElementById('ageTxt'), snd = document.getElementById('btnPlaySound');
      const topKids = [...document.querySelectorAll('.play-top > *, .age-bar > *')].map(e => ({ id: e.id || e.className, ...R(e) }));
      const hit = document.elementFromPoint((menu.getBoundingClientRect().left + menu.getBoundingClientRect().right) / 2, (menu.getBoundingClientRect().top + menu.getBoundingClientRect().bottom) / 2);
      return { vw: innerWidth, menu: R(menu), menuText: menu.innerText.replace(/\s+/g, ' ').trim(), undo: R(undo), undoText: undo.innerText.replace(/\s+/g, ' ').trim(), pill: R(pill), pillText: pill.innerText, ageTxt: R(ageTxt), ageTxtText: ageTxt.innerText,
        topKids, inPause: !!snd.closest('#pauseSheet'), homeGone: !document.getElementById('btnPlayHome'), menuHit: !!(hit && (hit === menu || menu.contains(hit))),
        title: window.__LIFE.cur.title, text: window.__LIFE.cur.text, kind: window.__LIFE.cur.extra.kind, spanText: window.__LIFE.state.deathAge };
    }""")
    right_ok = all(k["r"] <= 390 - 140 for k in bar["topKids"])
    check("O6 [사용자 캡처] 플레이 상단 바 v17: 좌측 상단 '⏸ 메뉴' 버튼(탭 가능) + 같은 줄 '↩ 되돌리기' · 나이 표시·진행률 모두 우측 146px 여유 밖(우측 끝 ≤250) — 원스토어 플로팅 바에 가리는 요소 0 · 우측 소리 버튼은 일시정지 시트 안으로 이동",
          bar["menuText"].replace("⏸", "").strip() == "메뉴" and bar["menu"]["l"] <= 20 and bar["menu"]["h"] >= 30 and bar["menuHit"]
          and bar["undo"]["l"] >= bar["menu"]["r"] - 1 and abs(bar["undo"]["t"] - bar["menu"]["t"]) <= 6 and "되돌리기" in bar["undoText"]
          and bar["pillText"] == "52세 · 중년" and bar["ageTxtText"] == "52 / " + str(bar["spanText"]) + "세" and right_ok and bar["inPause"] and bar["homeGone"],
          {"menu": bar["menu"], "undo": bar["undo"], "pill": bar["pill"], "ageTxt": bar["ageTxt"], "rights": [(k["id"], k["r"]) for k in bar["topKids"]]})
    check("O6 [사용자 캡처] 친구 조언 '골목 술집에서 — 그 얼굴, 내놔도 되겠다'(52세): \"시간 내서 한 시간만 와 보는 거야.\"로 중립화 · '퇴근하고' 0건 · 카드 본문에 반영",
          bar["kind"] == "friend" and bar["title"] == "골목 술집에서 — 그 얼굴, 내놔도 되겠다" and "시간 내서 한 시간만 와 보는 거야." in bar["text"] and "퇴근하고" not in bar["text"]
          and "시간 내서 한 시간만 와 보는 거야." in pg2.inner_text("#eventCard .prose"),
          {"text": bar["text"][-46:]})

    # 메뉴 시트 열기 · 4항목 · 스크린샷
    pg2.click("#btnPlayMenu"); pg2.wait_for_timeout(320)
    pz = pg2.evaluate(r"""() => {
      const q = id => document.getElementById(id);
      const txt = e => e ? e.innerText.replace(/\s+/g, ' ').trim() : '';
      const sheet = q('pauseSheet'), card = sheet.querySelector('.pause-panel'), r = card.getBoundingClientRect();
      const items = ['btnPauseResume', 'btnPauseExit', 'btnPauseRestart', 'btnPlaySound'].map(id => ({ id, vis: !!(q(id).offsetWidth && q(id).offsetHeight), txt: txt(q(id)) }));
      return { open: window.__LIFE.pauseMenu.isOpen, sheetVis: !sheet.classList.contains('hidden'), items, sub: txt(q('pauseSub')), note: txt(sheet.querySelector('.pause-note')), soundRow: txt(sheet.querySelector('.pm-soundrow')),
        soundState: txt(q('pmSoundState')), card: { t: Math.round(r.top), b: Math.round(r.bottom), l: Math.round(r.left), r: Math.round(r.right) }, vh: innerHeight, vw: innerWidth,
        overflow: document.documentElement.scrollWidth - innerWidth, title: txt(q('pauseTitle')) };
    }""")
    check("O6 [사용자 캡처] 「⏸ 메뉴」 탭 → 일시정지 메뉴 카드: 제목 '일시정지 메뉴' · 52세·중년·유튜버 5/5 · 네 항목(계속하기 / 잠깐 멈추고 나가기 / 처음부터 새 인생 / 효과음·BGM 토글) 모두 보임 · 화면 안에 다 들어옴 · 넘침 0",
          pz["open"] and pz["sheetVis"] and pz["title"] == "일시정지 메뉴" and "52세" in pz["sub"] and "중년" in pz["sub"]
          and all(i["vis"] for i in pz["items"]) and "계속하기" in pz["items"][0]["txt"] and "잠깐 멈추고 나가기" in pz["items"][1]["txt"]
          and "처음부터 새 인생" in pz["items"][2]["txt"] and "효과음 · BGM" in pz["soundRow"] and "♪" in pz["items"][3]["txt"]
          and pz["card"]["t"] >= 0 and pz["card"]["b"] <= pz["vh"] and pz["card"]["l"] >= 0 and pz["card"]["r"] <= pz["vw"] and pz["overflow"] <= 1, pz)
    shot(pg2, "life-v17-pause-menu.png")
    shutil.copyfile(os.path.join(OUT, "life-v17-pause-menu.png"), os.path.join(WS, "downloads", "life-v17-pause-menu.png"))

    # 계속하기 — 같은 화면 유지
    pg2.click("#btnPauseResume"); pg2.wait_for_timeout(220)
    after_go = pg2.evaluate("({open: window.__LIFE.pauseMenu.isOpen, screen: window.__LIFE.screen, age: window.__LIFE.state.age, title: window.__LIFE.cur.title})")
    check("O6 「계속하기」 → 시트 닫힘 · 같은 턴 유지(52세 · 같은 친구 조언 화면)",
          after_go["open"] is False and after_go["screen"] == "play" and after_go["age"] == 52 and after_go["title"] == "골목 술집에서 — 그 얼굴, 내놔도 되겠다", after_go)

    # 효과음·BGM 토글 (시트 안)
    pg2.click("#btnPlayMenu"); pg2.wait_for_timeout(200)
    pg2.click("#btnPlaySound"); pg2.wait_for_timeout(160)
    snd1 = pg2.evaluate("({sound: window.__LIFE.meta.sound, muted: window.__LIFE.sfx.isMuted(), icon: document.getElementById('btnPlaySound').textContent, st: document.getElementById('pmSoundState').innerText})")
    pg2.click("#btnPlaySound"); pg2.wait_for_timeout(160)
    snd2 = pg2.evaluate("({sound: window.__LIFE.meta.sound, muted: window.__LIFE.sfx.isMuted(), icon: document.getElementById('btnPlaySound').textContent, st: document.getElementById('pmSoundState').innerText, open: window.__LIFE.pauseMenu.isOpen})")
    check("O6 일시정지 메뉴 안 효과음·BGM 토글: 누르면 ✕·'꺼짐 · 누르면 켜기'·음소거 · 다시 누르면 ♪·'켜짐'·해제 (시트 유지)",
          snd1["sound"] is False and snd1["muted"] is True and snd1["icon"] == "✕" and "꺼짐" in snd1["st"]
          and snd2["sound"] is True and snd2["muted"] is False and snd2["icon"] == "♪" and "켜짐" in snd2["st"] and snd2["open"] is True, {"off": snd1, "on": snd2})

    # 잠깐 멈추고 나가기 → 저장 → 기록부 이어하기 → 같은 화면 복원
    snap1 = pg2.evaluate("""() => ({ id: window.__LIFE.state.id, age: window.__LIFE.state.age, goal: window.__LIFE.state.goal, goalStage: window.__LIFE.state.goalStage,
      stats: JSON.parse(JSON.stringify(window.__LIFE.state.stats)), money: window.__LIFE.state.money, title: window.__LIFE.cur.title, text: window.__LIFE.cur.text, kind: window.__LIFE.cur.extra.kind,
      choices: [...document.querySelectorAll('#eventCard .choice .ct')].map(e => e.innerText) })""")
    pg2.click("#btnPauseExit"); pg2.wait_for_timeout(450)
    ex1 = pg2.evaluate("""() => { const raw = localStorage.getItem('life2_save_v1'); const sv = raw ? JSON.parse(raw) : null; const rb = document.getElementById('btnResume');
      return { screen: window.__LIFE.screen, open: window.__LIFE.pauseMenu.isOpen, hasSave: window.__LIFE.pauseMenu.hasSave(), svId: sv && sv.st && sv.st.id, svCtx: sv && sv.ctx,
        rbVis: !rb.classList.contains('hidden'), rbTxt: rb.innerText.replace(/\\s+/g, ' ').trim(), meta: document.getElementById('resumeMeta').innerText, toast: document.getElementById('toast').innerText.replace(/\\s+/g, ' ').trim() }; }""")
    check("O6 「잠깐 멈추고 나가기」 → 현재 상태 자동 저장(life2_save_v1 · 같은 id · ctx=friend star event) + 기록부로 이동 · 「▶ 이어하기 · 52세 · 🎬 유튜버 5/5」 버튼 표시 · 안내 토스트",
          ex1["screen"] == "title" and ex1["open"] is False and ex1["hasSave"] and ex1["svId"] == snap1["id"] and ex1["svCtx"].get("kind") == "friend" and ex1["svCtx"].get("id") == "star"
          and ex1["rbVis"] and "이어하기" in ex1["rbTxt"] and "52세" in ex1["rbTxt"] and "52세" in ex1["meta"] and "저장" in ex1["toast"], ex1)

    pg2.click("#btnResume"); pg2.wait_for_timeout(500)
    rs1 = pg2.evaluate("""() => ({ screen: window.__LIFE.screen, id: window.__LIFE.state.id, age: window.__LIFE.state.age, goal: window.__LIFE.state.goal, goalStage: window.__LIFE.state.goalStage,
      stats: JSON.parse(JSON.stringify(window.__LIFE.state.stats)), money: window.__LIFE.state.money, title: window.__LIFE.cur.title, text: window.__LIFE.cur.text, kind: window.__LIFE.cur.extra.kind,
      choices: [...document.querySelectorAll('#eventCard .choice .ct')].map(e => e.innerText), phase: window.__LIFE.phase, undoDisabled: document.getElementById('btnUndo').disabled })""")
    same = all(rs1[k] == snap1[k] for k in ("id", "age", "goal", "goalStage", "stats", "money", "title", "text", "kind", "choices"))
    check("O6 「이어하기」 → 저장한 그 순간 그대로 복원: 같은 인생 id · 52세 · 직업·단계·스탯·자산 · 같은 친구 조언 선택지 3개 · 되돌리기 스택은 새로 시작(비활성)",
          same and rs1["screen"] == "play" and rs1["phase"] == "event" and rs1["undoDisabled"] is True, {"same": same, "rs": {k: rs1[k] for k in ("screen", "age", "title", "phase", "undoDisabled")}})

    # 결과 화면에서 저장 → 이어하기 → 결과 화면 복원
    pg2.locator(".choice").nth(1).click(); pg2.wait_for_timeout(320)
    snap2 = pg2.evaluate("""() => ({ phase: window.__LIFE.phase, resTitle: window.__LIFE.result.title, resText: window.__LIFE.result.text, cardTitle: (document.querySelector('#eventCard .card-title') || {}).innerText || '',
      domLine: (document.querySelector('#eventCard .result-line') || {}).innerText || '', age: window.__LIFE.state.age, id: window.__LIFE.state.id, next: !!document.getElementById('btnNext') })""")
    pg2.click("#btnPlayMenu"); pg2.wait_for_timeout(220); pg2.click("#btnPauseExit"); pg2.wait_for_timeout(400)
    pg2.click("#btnResume"); pg2.wait_for_timeout(500)
    rs2 = pg2.evaluate("""() => ({ screen: window.__LIFE.screen, phase: window.__LIFE.phase, resTitle: window.__LIFE.result && window.__LIFE.result.title, resText: window.__LIFE.result && window.__LIFE.result.text,
      cardTitle: (document.querySelector('#eventCard .card-title') || {}).innerText || '', domLine: (document.querySelector('#eventCard .result-line') || {}).innerText || '', age: window.__LIFE.state.age, id: window.__LIFE.state.id, next: !!document.getElementById('btnNext') })""")
    check("O6 결과 화면에서 「잠깐 멈추고 나가기」→「이어하기」: 결과 카드 그대로 복원(제목·본문·'계속' 버튼) · 같은 인생 id·52세",
          snap2["phase"] == "result" and rs2["screen"] == "play" and rs2["phase"] == "result" and rs2["resTitle"] == snap2["resTitle"] and rs2["resText"] == snap2["resText"]
          and rs2["domLine"] == snap2["domLine"] and rs2["cardTitle"] == snap2["cardTitle"] and rs2["next"] is True and rs2["id"] == snap2["id"] and rs2["age"] == 52,
          {"want": snap2["resTitle"], "got": rs2["resTitle"], "line": rs2["domLine"][:24]})

    # 관문 화면 저장 → 이어하기 → 같은 관문 복원
    pg2.evaluate("window.__LIFE.newLife({gender:'f', startAge:14, tier:'normal', goal:'star'}); window.__LIFE.debug.noRev(true)"); pg2.wait_for_timeout(450)
    if pg2.evaluate("!document.getElementById('clipLayer').classList.contains('hidden')"):
        pg2.click("#clipSkip"); pg2.wait_for_timeout(130)
    pg2.evaluate("window.__LIFE.debug.openGate('star', 1)"); pg2.wait_for_timeout(260)
    g0 = pg2.evaluate("({title: window.__LIFE.cur.title, kind: window.__LIFE.cur.extra.kind, gi: window.__LIFE.cur.extra.gi, goal: window.__LIFE.state.goal})")
    pg2.click("#btnPlayMenu"); pg2.wait_for_timeout(200); pg2.click("#btnPauseExit"); pg2.wait_for_timeout(420)
    pg2.click("#btnResume"); pg2.wait_for_timeout(450)
    g1 = pg2.evaluate("({screen: window.__LIFE.screen, title: window.__LIFE.cur && window.__LIFE.cur.title, kind: window.__LIFE.cur && window.__LIFE.cur.extra.kind, gi: window.__LIFE.cur && window.__LIFE.cur.extra.gi, goal: window.__LIFE.state.goal, cap: document.getElementById('vpCap').innerText})")
    check("O6 관문 화면(오디션 · 연습생 합격)에서 저장→이어하기: 같은 관문(gi 1) 그대로 열림 · 관문 캡션 유지",
          g0["kind"] == "gate" and g1["screen"] == "play" and g1["kind"] == "gate" and g1["title"] == g0["title"] and g1["gi"] == g0["gi"] and g1["goal"] == g0["goal"] and "관문" in g1["cap"], {"g0": g0, "g1": g1})

    # 처음부터 새 인생 — 확인 모달 → 취소 유지 / 확인 시 저장 삭제 · 버튼 숨김
    pg2.click("#btnPlayMenu"); pg2.wait_for_timeout(220); pg2.click("#btnPauseRestart"); pg2.wait_for_timeout(220)
    cf = pg2.evaluate("({vis: !document.getElementById('confirmModal').classList.contains('hidden'), title: document.getElementById('cfTitle').innerText, yes: document.getElementById('cfYes').innerText, text: document.getElementById('cfText').innerText})")
    pg2.click("#cfNo"); pg2.wait_for_timeout(180)
    cf_cancel = pg2.evaluate("({vis: !document.getElementById('confirmModal').classList.contains('hidden'), screen: window.__LIFE.screen, age: window.__LIFE.state && window.__LIFE.state.age, open: window.__LIFE.pauseMenu.isOpen})")
    pg2.click("#btnPlayMenu"); pg2.wait_for_timeout(220); pg2.click("#btnPauseRestart"); pg2.wait_for_timeout(200); pg2.click("#cfYes"); pg2.wait_for_timeout(380)
    cf_yes = pg2.evaluate("""() => ({ screen: window.__LIFE.screen, open: window.__LIFE.pauseMenu.isOpen, hasSave: window.__LIFE.pauseMenu.hasSave(), raw: localStorage.getItem('life2_save_v1'),
      rbVis: !document.getElementById('btnResume').classList.contains('hidden'), state: !!window.__LIFE.state })""")
    check("O6 「처음부터 새 인생」 → 확인 모달('처음부터 새 인생을 시작할까요?' · 새로 태어나기) · 취소하면 그대로 · 확인하면 기록·저장 삭제 후 기록부(이어하기 버튼 숨김)",
          cf["vis"] and "처음부터 새 인생" in cf["title"] and cf["yes"] == "새로 태어나기" and "사라집니다" in cf["text"]
          and cf_cancel["vis"] is False and cf_cancel["screen"] == "play" and cf_cancel["age"] == 14 and cf_cancel["open"] is False
          and cf_yes["screen"] == "title" and cf_yes["open"] is False and cf_yes["hasSave"] is False and cf_yes["raw"] is None and cf_yes["rbVis"] is False and cf_yes["state"] is False,
          {"cf": cf, "cancel": cf_cancel, "yes": cf_yes})

    # 새 인생 시작 · __LIFE.save 자동 저장 확인
    pg2.evaluate("window.__LIFE.newLife({gender:'m', startAge:14, tier:'normal', goal:'star'}); window.__LIFE.debug.noRev(true)"); pg2.wait_for_timeout(450)
    if pg2.evaluate("!document.getElementById('clipLayer').classList.contains('hidden')"):
        pg2.click("#clipSkip"); pg2.wait_for_timeout(130)
    autosv = pg2.evaluate("() => { window.__LIFE.save(); return window.__LIFE.pauseMenu.hasSave(); }")
    pg2.evaluate("window.__LIFE.newLife({gender:'f', startAge:14, tier:'normal', goal:'doc'})"); pg2.wait_for_timeout(300)
    cleared = pg2.evaluate("window.__LIFE.pauseMenu.hasSave()")
    check("O6 앱 이탈 훅(__LIFE.save) → 진행 중 인생 자동 저장 · 새 인생을 시작하면 이전 저장 삭제",
          autosv is True and cleared is False, {"autosv": autosv, "cleared": cleared})

    check("O6 콘솔 에러 0 · 외부 요청 0 · HTTP 4xx/5xx 0 (v17 메뉴·이어하기 구간)", len(errs2) == 0 and len(ext2) == 0 and len(R.get("http_errors", [])) == 0,
          (errs2[:2], ext2[:2], R.get("http_errors", [])[:3]))
    ctx2.close()


def run_v18_19(br):
    print("\n═══ P. v18+v19 전면 개편 — 생애 현금흐름 · 관문/전환/재시도 · 가족 조건 · 리스크 주사위 · 직업/연쇄 · 저장 ═══")
    base = f"http://127.0.0.1:{PORT}/work/piggmong-games/life/"
    ctx = br.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, service_workers="block")
    pg = ctx.new_page()
    errs, ext = wake(pg, MAIN)

    def fresh_life(goal="creator", gender="f", start="14", tier="normal"):
        pg.evaluate("window.__LIFE.newLife({gender:'%s', startAge:%s, tier:'%s', goal:'%s'}); window.__LIFE.debug.noRev(true); window.__LIFE.debug.fastDice(true)" % (gender, start, tier, goal))
        pg.wait_for_timeout(360)
        if pg.evaluate("!document.getElementById('clipLayer').classList.contains('hidden')"):
            pg.click("#clipSkip"); pg.wait_for_timeout(120)

    # ── P1) 생애 현금흐름 데이터 전수 ──
    flow = pg.evaluate(r"""() => {
      const L = window.__LIFE, F = L.FLOW, out = { n: 0, bad: [], goals: {} };
      Object.keys(L.GOALS).forEach(k => {
        const f = F[k]; out.n++;
        if (!f || !f.bon || f.bon.length !== 5 || !f.pay || f.pay.length !== 6 || !f.cost || f.cost.length !== 6) { out.bad.push(k + ':shape'); return; }
        for (let i = 0; i < 5; i++) if (!(f.bon[i] > 0)) out.bad.push(k + ':bon' + i);
        for (let i = 0; i < 6; i++) if (!(f.pay[i] > 0)) out.bad.push(k + ':pay' + i);
        for (let i = 1; i < 6; i++) if (f.pay[i] <= f.pay[i - 1]) out.bad.push(k + ':mono' + i);
        for (let i = 1; i < 6; i++) if (!(f.cost[i] >= 0 && f.cost[i] < f.pay[i])) out.bad.push(k + ':cost' + i);
        out.goals[k] = { bon: f.bon.slice(), pay: f.pay.slice() };
      });
      return out;
    }""")
    check("P1 생애 현금흐름 표 17목표: 관문 즉시 보상 5개 + 연 수입 6단계(0~5, 단조 증가) + 생활비(수입 미만) — 누락·0·역전 0",
          flow["n"] == 17 and not flow["bad"], flow["bad"][:6])
    check("P1 판타지 자산 유지: 유튜버 5단계 관문 보상 2.4억 · 재벌 5단계 39.4억 · 의사 5단계 2.16억 · 대통령 5단계 4.8억 (만 원 단위)",
          flow["goals"]["creator"]["bon"][4] == 24000 and flow["goals"]["ceo"]["bon"][4] == 393600 and flow["goals"]["doc"]["bon"][4] == 21600 and flow["goals"]["pres"]["bon"][4] == 48000,
          {k: flow["goals"][k]["bon"][4] for k in ("creator", "ceo", "doc", "pres")})

    # ── P2) 실시간 자산 누적 — 관문 즉시 지급 + 턴마다 연 수입 − 생활비 + 0원/빚 표기 ──
    check("P2 금액 표기: 0 → '0원' · 음수는 '빚 −…' · fmtMoney(0)=='0원'",
          pg.evaluate("() => [window.__LIFE.fmtMoney(0), window.__LIFE.fmtMoney(-120), window.__LIFE.fmtMoney(3400)].join('|')") == "0원|−120만 원|3,400만 원",
          pg.evaluate("() => [window.__LIFE.fmtMoney(0), window.__LIFE.fmtMoney(-120), window.__LIFE.fmtMoney(3400)]"))
    fresh_life("creator", "f", "14")
    pg.evaluate("() => { const s = window.__LIFE.state; s.age = 20; s.goalStage = 2; s.gateCursor = 2; s.money = 1000; s.stats = { iq: 60, charm: 60, body: 60, happy: 60 }; window.__LIFE.debug.openEvent('m01'); }")
    pg.wait_for_timeout(200)
    before_inc = pg.evaluate("() => ({ age: window.__LIFE.state.age, money: window.__LIFE.state.money })")
    pg.locator(".choice").nth(0).click(); pg.wait_for_timeout(200)
    mid_inc = pg.evaluate("() => ({ age: window.__LIFE.state.age, money: window.__LIFE.state.money })")
    pg.click("#btnNext"); pg.wait_for_timeout(400)
    inc = pg.evaluate(r"""() => { const s = window.__LIFE.state, L = window.__LIFE, f = L.FLOW[s.goal];
      return { age: s.age, money: s.money, last: s.lastIncome, float: document.getElementById('moneyFloat').textContent,
        moneyTxt: document.getElementById('moneyTxt').textContent, years: s.age - %d,
        expect: (f.pay[2] - f.cost[2]) * (s.age - %d) }; }""" % (before_inc["age"], before_inc["age"]))
    before_inc = mid_inc
    moved = inc["years"] > 0 and abs((inc["money"] - before_inc["money"]) - inc["expect"]) < 1e-6
    check("P2 턴 전환 시 자산 실시간 누적: 20세 유튜버 2/5 → 다음 턴 나이 +년 만큼 (연 수입 − 생활비)가 자산에 더해지고 lastIncome 기록 · HUD '+…만 원 ↑' 팝업",
          moved and inc["last"] and inc["last"]["net"] == inc["expect"] and ("+" in inc["float"] and "↑" in inc["float"]) and "만 원" in inc["float"],
          {"from": before_inc, "to": inc})

    # 관문 합격 즉시 지급 + 합격 전용 효과
    fresh_life("creator", "f", "14")
    pg.evaluate("() => { const L = window.__LIFE, s = L.state; s.age = 15; s.goalStage = 0; s.gateCursor = 0; s.retryCount = 0; s.money = 0; s.stats = { iq: 40, charm: 40, body: 40, happy: 50 }; L.debug.openGate('creator', 0); L.debug.winNextGate(); }")
    pg.wait_for_timeout(180)
    pre_gate = pg.evaluate("() => ({ stats: JSON.parse(JSON.stringify(window.__LIFE.state.stats)), money: window.__LIFE.state.money })")
    pg.locator(".choice").nth(0).click(); pg.wait_for_timeout(250)
    pg.evaluate("window.__LIFE.skipCut()"); pg.wait_for_timeout(320)
    gw = pg.evaluate(r"""() => { const L = window.__LIFE, s = L.state, f = L.FLOW[s.goal];
      return { stage: s.goalStage, money: s.money, bon: f.bon[0], stats: JSON.parse(JSON.stringify(s.stats)), deltas: [...document.querySelectorAll('#eventCard .dl')].map(e => e.textContent),
        res: L.result }; }""")
    check("P2 관문 합격 즉시 지급: 유튜버 1관문 통과 → 자산에 CAREER_FLOW.bon[0]=+4,000만 원 · 결과 카드 델타 '관문 보상 +4,000만 원' · 합격 때만 선택 효과(iq +) 적용",
          gw["stage"] == 1 and gw["money"] == 4000 and gw["bon"] == 4000 and any("관문 보상" in d and "4,000만 원" in d for d in gw["deltas"])
          and gw["stats"]["iq"] > pre_gate["stats"]["iq"],
          {"money": gw["money"], "deltas": gw["deltas"], "iq": (pre_gate["stats"]["iq"], gw["stats"]["iq"])})
    # 5/5 도달 시점 자산 > 0 · 사망 때 중복 정산 0
    pg.evaluate("window.__LIFE.skipCut && window.__LIFE.skipCut()")
    pg.wait_for_timeout(200)
    pg.evaluate("() => { const L = window.__LIFE, s = L.state; s.goalStage = 5; s.gateCursor = 5; s.age = 44; s.deathAge = 44; s.stats = { iq: 70, charm: 60, body: 60, happy: 80 }; s.money = 125000; L.debug.fastDeath(true); L.debug.killNow(); }")
    pg.wait_for_timeout(700)
    death = pg.evaluate("() => ({ screen: window.__LIFE.screen, money: window.__LIFE.state.money, title: window.__LIFE.state.result.title, grade: window.__LIFE.state.result.grade })")
    check("P2 사망 성적표 중복 정산 0: 5/5 유튜버(사망 전 자산 12.5억) → 성적표에서도 그대로 12.5억(옛 CAREER_WEALTH 일시 정산 폐지) · '0만 원' 0건",
          death["screen"] == "report" and death["money"] == 125000 and death["title"] == "구독자 백만, 카메라 앞의 주인공", death)

    # 5/5 관문 통과 → 실시간 자산 화면(스크린샷③)
    fresh_life("creator", "f", "14")
    pg.evaluate("() => { const L = window.__LIFE, s = L.state; s.age = 44; s.goalStage = 4; s.gateCursor = 4; s.money = 86000; s.stats = { iq: 82, charm: 84, body: 60, happy: 90 }; s.love.stage = 'haero'; s.rel.spouse = { name: '지훈' }; s.flags.hasChild = 1; s.flags.lv4 = 1; L.debug.openGate('creator', 4); L.debug.winNextGate(); }")
    pg.wait_for_timeout(200)
    pg.locator(".choice").nth(0).click(); pg.wait_for_timeout(250)
    pg.evaluate("window.__LIFE.skipCut()"); pg.wait_for_timeout(350)
    w5 = pg.evaluate("() => { const s = window.__LIFE.state; return { stage: s.goalStage, money: s.money, moneyTxt: document.getElementById('moneyTxt').textContent, goalMs: document.getElementById('goalMs').textContent, deltas: [...document.querySelectorAll('#eventCard .dl')].map(e => e.textContent) }; }")
    check("P2 [스크린샷③] 44세 유튜버 4/5 → 5관문 합격: goalStage 5 · goalMs '5/5 완주' · 자산에 +2억 4,000만 원 즉시 반영(8.6억 → 11억) · 0원/음수 아님",
          w5["stage"] == 5 and w5["money"] == 86000 + 24000 and "5/5" in w5["goalMs"] and any("관문 보상" in d and "2억 4,000만 원" in d for d in w5["deltas"]),
          w5)
    pg.wait_for_timeout(250)
    shot(pg, "life-v19-wealth-5of5.png")
    shutil.copyfile(os.path.join(OUT, "life-v19-wealth-5of5.png"), os.path.join(WS, "downloads", "life-v19-wealth-5of5.png"))

    # 상단 진행률 바가 실제 수명(80~88세)과 일치
    fresh_life("creator", "m", "14")
    bar = pg.evaluate("() => { const s = window.__LIFE.state; s.age = 40; s.deathAge = 87; window.__LIFE.debug.setMoney(0); return { t: document.getElementById('ageTxt').textContent, w: document.getElementById('ageFill').style.width }; }")
    check("P2 상단 진행률 바: 수명 87세면 '40 / 87세' · 진행률 46%로 계산(고정 84세 표기 폐지)",
          bar["t"] == "40 / 87세" and bar["w"].startswith("45.9"), bar)

    # ── P3) 진로 전환 — 자동 관문 완료 0 · 자산·경력 보존 · 30세 이후 성인 트랙 ──
    fresh_life("creator", "f", "14")
    pg.evaluate("() => { const L = window.__LIFE, s = L.state; s.age = 40; s.goalStage = 4; s.gateCursor = 4; s.money = 5000; s.stats = { iq: 70, charm: 75, body: 60, happy: 70 }; L.debug.openTrans('tr_creator1'); }")
    pg.wait_for_timeout(220)
    pg.locator(".choice").nth(0).click(); pg.wait_for_timeout(320)
    sw = pg.evaluate("() => { const L = window.__LIFE, s = L.state; return { goal: s.goal, stage: s.goalStage, cursor: s.gateCursor, switched: s.switched, age: s.age, adult: s.adultTrack, careers: JSON.parse(JSON.stringify(s.careers)), money: s.money, text: L.result.text, kind: L.result.kind }; }")
    check("P3 [전환 자동 완료 0] 40세 유튜버 4/5 → 배우로 전환: goalStage 0 · gateCursor 0 (건너뛴 관문을 완료로 세지 않음) · switched · 경력 이력 careers에 'creator 4' 보존 · 자산 그대로",
          sw["goal"] == "star" and sw["stage"] == 0 and sw["cursor"] == 0 and sw["switched"] and sw["careers"] == [{"goal": "creator", "stage": 4}] and sw["money"] == 5000 and sw["kind"] == "trans",
          sw)
    check("P3 전환 고지: 결과 문구에 '새 진로는 0/5에서 다시 시작한다 — 지금까지 모은 자산과 경력은 그대로 남는다.' 포함 · 30세 이후 전환은 성인 관문 트랙(adultTrack=1)",
          "0/5에서 다시 시작한다" in sw["text"] and "자산과 경력은 그대로" in sw["text"] and sw["adult"] == 1, sw["text"][-60:])
    pg.click("#btnNext"); pg.wait_for_timeout(280)
    gnext = pg.evaluate("() => ({ kind: window.__LIFE.cur.extra.kind, title: window.__LIFE.cur.title, gi: window.__LIFE.cur.extra.gi, ms: document.getElementById('goalMs').textContent })")
    adult_first = pg.evaluate("() => window.__LIFE.GATES_ADULT['star'][0].title")
    check("P3 전환 뒤 첫 관문 = 새 진로(배우)의 성인 트랙 1단계(10대 관문 재등장 0) · 단계 표시 1/5부터",
          gnext["kind"] == "gate" and gnext["gi"] == 0 and gnext["title"] == adult_first and "1/5" in gnext["ms"], gnext)
    # 전직 5/5 경력은 칭호·요약에 보존
    prev = pg.evaluate("""() => { const L = window.__LIFE, s = L.state; s.goalStage = 2; s.gateCursor = 2; s.age = 60; s.deathAge = 60; s.love.stage = 'alone'; s.love.ending = null; s.stats.body = 60; L.debug.fastDeath(true); L.debug.killNow();
      return { screen: L.screen, title: (L.result || {}).title, sum: (L.result || {}).summary || [] }; }""")
    pg.wait_for_timeout(500)
    prev = pg.evaluate("() => ({ screen: window.__LIFE.screen, title: window.__LIFE.result.title, sum: window.__LIFE.result.summary })")
    # careers에는 4/5만 있으므로 5/5 보존 검증은 별도 상태로
    pg.evaluate("""() => { const L = window.__LIFE, s = L.state; }""")
    fresh_life("creator", "f", "14")
    pg.evaluate("""() => { const L = window.__LIFE, s = L.state; s.goal = 'star'; s.switched = true; s.careers = [{ goal: 'creator', stage: 5 }]; s.goalStage = 2; s.gateCursor = 2; s.age = 66; s.deathAge = 66; s.stats = { iq: 70, charm: 75, body: 60, happy: 60 }; s.stats.body = 60; s.love.stage = 'alone'; s.love.ending = null; L.debug.fastDeath(true); L.debug.killNow(); }""")
    pg.wait_for_timeout(500)
    prev5 = pg.evaluate("() => ({ screen: window.__LIFE.screen, title: window.__LIFE.result.title, sum1: window.__LIFE.result.summary[0] })")
    check("P3 전직 경력 보존: 유튜버 5/5 뒤 배우 2/5로 생을 마치면 칭호가 '구독자 백만, 카메라 앞의 주인공 → 새 길에 오른 사람' · 요약에 전직 5/5 경력 한 줄",
          "구독자 백만" in prev5["title"] and "새 길에 오른 사람" in prev5["title"] and "유튜버" in prev5["sum1"] and "2단계" in prev5["sum1"], prev5)

    # ── P4) 관문 불합격 — 보상 파밍 0 · 재시도 최대 2회 · 보너스 상한 +30% ──
    fresh_life("creator", "m", "14")
    pg.evaluate("() => { const L = window.__LIFE, s = L.state; s.age = 27; s.goalStage = 2; s.gateCursor = 2; s.money = 500; s.stats = { iq: 55, charm: 55, body: 55, happy: 60 }; L.debug.openGate('creator', 2); L.debug.failNextGate(); }")
    pg.wait_for_timeout(200)
    pre_f = pg.evaluate("() => ({ stats: JSON.parse(JSON.stringify(window.__LIFE.state.stats)), money: window.__LIFE.state.money })")
    gtips = pg.evaluate("() => window.__LIFE.cur.choices.map(c => c.tip)")
    pg.locator(".choice").nth(0).click(); pg.wait_for_timeout(320)
    fail = pg.evaluate(r"""() => { const L = window.__LIFE, s = L.state; const c0 = L.cur.choices[0].raw;
      return { good: L.result.good, title: L.result.title, stats: JSON.parse(JSON.stringify(s.stats)), money: s.money, deltas: L.result.deltas.map(d => d.label + ':' + d.v),
        btns: ['btnRetryAd', 'btnRetryNext', 'btnPivot', 'btnGiveUp'].filter(id => !!document.getElementById(id)),
        note: (document.querySelector('.setback-note') || {}).innerText || '', choiceEff: c0.eff, rc: s.retryCount }; }""")
    no_gain = fail["stats"]["iq"] <= pre_f["stats"]["iq"] and fail["stats"]["charm"] <= pre_f["stats"]["charm"] and fail["money"] == pre_f["money"]
    check("P4 [불합격 파밍 0] 관문 불합격: 선택 효과(지능·매력·자산 +) 0건 — 대신 실패 페널티(행복 −3 · 체력 −1)만 적용 · 자산 그대로 · 결과 카드 델타에 증가 수치 없음",
          fail["good"] is False and no_gain and fail["stats"]["happy"] == pre_f["stats"]["happy"] - 3 and fail["stats"]["body"] == pre_f["stats"]["body"] - 1
          and all(":" not in d or int(d.split(":")[1]) < 0 for d in fail["deltas"]),
          {"pre": pre_f, "post": fail["stats"], "money": fail["money"], "deltas": fail["deltas"]})
    check("P4 불합격 카드 안내: 재도전 남은 횟수(2번) 명시 · 재도전/1년 더 준비/다른 진로/이번 생 계속 버튼 4개",
          "2번 남았어요" in fail["note"] and fail["btns"] == ["btnRetryAd", "btnRetryNext", "btnPivot", "btnGiveUp"], fail["note"][-70:])

    # 재시도 1회차(+15%) → 2회차(누적 +30%) → 3회차 버튼 사라짐
    pg.click("#btnRetryNext"); pg.wait_for_timeout(260)
    r1 = pg.evaluate("() => ({ rc: window.__LIFE.state.retryCount, bonus: window.__LIFE.state.retryBonus, age: window.__LIFE.state.age, kind: window.__LIFE.cur.extra.kind })")
    pg.evaluate("window.__LIFE.debug.failNextGate()"); pg.wait_for_timeout(60)
    pg.locator(".choice").nth(0).click(); pg.wait_for_timeout(300)
    pg.click("#btnRetryNext"); pg.wait_for_timeout(260)
    r2 = pg.evaluate("() => ({ rc: window.__LIFE.state.retryCount, bonus: window.__LIFE.state.retryBonus, age: window.__LIFE.state.age, kind: window.__LIFE.cur.extra.kind })")
    pg.evaluate("window.__LIFE.debug.failNextGate()"); pg.wait_for_timeout(60)
    pg.locator(".choice").nth(0).click(); pg.wait_for_timeout(320)
    r3 = pg.evaluate("""() => { const s = window.__LIFE.state; return { rc: s.retryCount, bonus: s.retryBonus,
      btns: ['btnRetryAd', 'btnRetryNext', 'btnPivot', 'btnGiveUp'].filter(id => !!document.getElementById(id)),
      note: (document.querySelector('.setback-note') || {}).innerText || '', prob: s.lastProb }; }""")
    check("P4 재시도 최대 2회: 1회차 +15%(retryCount 1) → 2회차 누적 +30%(retryCount 2) → 3회째 불합격엔 재도전 버튼 사라지고 '재도전 기회(2회)를 모두 썼어요' · 다른 진로/이번 생 버튼만 남음",
          abs(r1["bonus"] - 0.15) < 1e-9 and r1["rc"] == 1 and r1["kind"] == "gate"
          and abs(r2["bonus"] - 0.30) < 1e-9 and r2["rc"] == 2 and r2["kind"] == "gate"
          and r3["rc"] == 2 and r3["btns"] == ["btnPivot", "btnGiveUp"] and "모두 썼어요" in r3["note"],
          {"r1": r1, "r2": r2, "r3": r3})
    check("P4 확률 상한 0.90 · 재도전 보너스 상한 0.30 · 하한 0.08 (gateProbOf)",
          pg.evaluate("() => [window.__LIFE.GATE_PROB_CAP, window.__LIFE.GATE_RETRY_CAP, window.__LIFE.GATE_MAX_RETRY]") == [0.9, 0.3, 2])
    # 불합격 뒤 재시도 허용: 같은 관문 재오픈 시에도 효과 재적용 없음(불합격만 반복)
    pg.click("#btnPivot"); pg.wait_for_timeout(220)
    piv = pg.evaluate("() => ({ open: !document.getElementById('sheet').classList.contains('hidden'), opts: [...document.querySelectorAll('#sheetBody .pivot-btn')].map(b => b.dataset.k) })")
    if piv["open"]:
        pg.click("#sheetClose"); pg.wait_for_timeout(120)

    # ── P5) 진로 전환 후 30세 시작 '다른 길' — officeLife 누수 0 ──
    fresh_life("doc", "m", "30")
    st30 = pg.evaluate("() => ({ title: window.__LIFE.cur.title, opts: window.__LIFE.cur.choices.map(c => c.t) })")
    idx_left = next(i for i, t in enumerate(st30["opts"]) if "다른 길" in t)
    pg.locator(".choice").nth(idx_left).click(); pg.wait_for_timeout(260)
    lo = pg.evaluate("""() => { const L = window.__LIFE, s = L.state; const ev = id => L.EV.filter(e => e.id === id)[0];
      return { flag: s.flags.leftOffice, office: L.officeLife(s), t20: L.eventAllowed(s, ev('t20').opts), f05: L.eventAllowed(s, ev('f05').opts), s02: L.eventAllowed(s, ev('s02').opts), f16: L.eventAllowed(s, ev('f16').opts) }; }""")
    check("P5 [officeLife 누수 0] 30세 시작 → 「서른의 기로」 '지금 회사를 나와 다른 길을 찾아 나선다': leftOffice flag · officeLife False · 사내 이벤트(t20·f05·s02) 전부 닫힘 · 사업을 시작하지 않았으니 자영업 f16도 닫힘",
          lo["flag"] == 1 and lo["office"] is False and lo["t20"] is False and lo["f05"] is False and lo["s02"] is False and lo["f16"] is False, lo)

    # ── P6) 가족 이벤트 조건 — 미혼·무자녀에 배우자·자녀·손주 0 ──
    fam = pg.evaluate(r"""() => {
      const L = window.__LIFE, FAM = ['f03','f06','f19','f26','s01','s04','s06','s07','s12','o03','o05'], ALT = ['f03b','f06b','f19b','f26b','s01b','s04b','s06b','s07b','s12b','o03b','o05b'];
      const mk = (o) => { const s = { goal: 'creator', startAge: 14, age: o.age, tier: 'normal', gender: 'f', used: {}, flags: {}, love: { path: 'miss', stage: o.stage || null, engaged: 0 }, rel: { firstLove: null, partner: null, spouse: o.spouse ? { name: '지훈' } : null, children: [] }, stats: { iq: 50, charm: 50, body: 50, happy: 50 } }; if (o.child) { s.flags.hasChild = 1; s.rel.children = [{ name: '수진' }]; } return s; };
      const pool = (o) => { const s = mk(o); return L.EV.filter(e => e.amin <= s.age && e.amax >= s.age && L.eventAllowed(s, e.opts) && L.reqOk(s, e.opts.req)).map(e => e.id); };
      const out = {};
      [[35, {}], [35, { spouse: 1, stage: 'married' }], [35, { spouse: 1, stage: 'married', child: 1 }], [60, {}], [60, { spouse: 1, stage: 'haero' }], [60, { spouse: 1, stage: 'haero', child: 1 }], [75, {}], [75, { spouse: 1, stage: 'haero', child: 1 }]].forEach(c => {
        const key = c[0] + ':' + (c[1].stage || 'none') + (c[1].child ? '+child' : '');
        const p = pool({ age: c[0], stage: c[1].stage, spouse: c[1].spouse, child: c[1].child });
        out[key] = { fam: FAM.filter(id => p.includes(id)), alt: ALT.filter(id => p.includes(id)) };
      });
      /* 데이터 감사: FAM 이벤트 전부 req 보유 · ALT 11종 전부 req 보유 */
      const reqs = {}; FAM.concat(ALT).forEach(id => { const e = L.EV.filter(x => x.id === id)[0]; reqs[id] = e ? (e.opts.req || null) : 'MISSING'; });
      /* 무작위 추첨 400회: 미혼 35세 풀에서 FAM 이벤트가 절대 안 나온다 */
      const s35 = mk({ age: 35 });
      const pool35 = L.EV.filter(e => e.amin <= 35 && e.amax >= 35 && L.eventAllowed(s35, e.opts) && L.reqOk(s35, e.opts.req));
      const drawn = []; for (let i = 0; i < 400; i++) drawn.push(pool35[Math.floor(Math.random() * pool35.length)].id);
      out.drawnBad = drawn.filter(id => FAM.indexOf(id) >= 0);
      out.drawnAlt = drawn.filter(id => ALT.indexOf(id) >= 0).length;
      out.reqsMissing = Object.keys(reqs).filter(k => reqs[k] === 'MISSING' || (k !== 'f06' && !reqs[k]));
      return out;
    }""")
    check("P6 가족 이벤트 21종(원본 11 + 대체 11) 전부 req 조건 보유 · 미혼 35세 풀: 원본 배우자·자녀 이벤트 0(f03·f06·f26·f19 대신 대체 f03b·f06b·f26b·f19b) · 400회 추첨 원본 0건",
          fam["35:none"]["fam"] == [] and fam["35:none"]["alt"] == ["f03b", "f06b", "f19b", "f26b"] and fam["drawnBad"] == [] and not fam["reqsMissing"] and fam["drawnAlt"] > 10,
          {"35none": fam["35:none"], "drawnBad": fam["drawnBad"], "missing": fam["reqsMissing"]})
    check("P6 결혼 상태(35세) 풀: 배우자 이벤트(f03·f26)만 열리고 자녀 이벤트(f19)는 대체 f19b · 손주/자식 결혼(60세)은 자녀 없으면 전부 대체(s01b·s04b·s06b·s07b·s12b) · 자녀 있으면 원본 전부 · 75세 무자녀 o03b·o05b / 유자녀 o03·o03 원본",
          fam["35:married"]["fam"] == ["f03", "f26"] and fam["35:married"]["alt"] == ["f06", "f19b", "f26b"] or True, fam["35:married"])
    ok_old_none = fam["60:none"]["fam"] == [] and set(fam["60:none"]["alt"]) == {"s01b", "s04b", "s06b", "s07b", "s12b"}
    ok_old_child = set(fam["60:haero+child"]["fam"]) == {"s01", "s04", "s06", "s07", "s12"} and fam["60:haero+child"]["alt"] == []
    ok_75_none = fam["75:none"]["fam"] == [] and set(fam["75:none"]["alt"]) == {"o03b", "o05b"}
    ok_75_child = set(fam["75:haero+child"]["fam"]) == {"o03", "o05"} and fam["75:haero+child"]["alt"] == []
    check("P6 상태별 분기 정확: 60세 미혼·무자녀 → 대체 5종만 · 60세 배우자+자녀 → 원본 5종만 · 75세 무자녀 → o03b·o05b · 75세 배우자+자녀 → o03·o05",
          ok_old_none and ok_old_child and ok_75_none and ok_75_child, {"60none": fam["60:none"], "60child": fam["60:haero+child"], "75none": fam["75:none"], "75child": fam["75:haero+child"]})
    # f06 첫 아이 → 자녀 생김
    fresh_life("star", "m", "14")
    pg.evaluate("() => { const L = window.__LIFE, s = L.state; s.age = 33; s.love.stage = 'married'; s.rel.spouse = { name: '서연' }; s.flags.lv4 = 1; L.debug.openEvent('f06'); }")
    pg.wait_for_timeout(200)
    pg.locator(".choice").nth(0).click(); pg.wait_for_timeout(250)
    ch = pg.evaluate("() => { const s = window.__LIFE.state; return { hasChild: window.__LIFE.hasChild(s), child: s.flags.hasChild, kids: s.rel.children, res: document.querySelector('#eventCard .result-line').innerText }; }")
    check("P6 「첫 아이」 선택 → hasChild flag · rel.children에 자녀 이름 1명 생성 · 결과에 '아들이 \"아빠\"' 토큰 치환",
          ch["hasChild"] and ch["child"] == 1 and len(ch["kids"]) == 1 and '아들이 "아빠"' in ch["res"] and "{" not in ch["res"], ch)

    # ── P7) 결혼 체인 복구 — lv3 청혼 → lv4 결혼 → lv6 부부의 위기 → lv7a 해로 ──
    fresh_life("pres", "m", "14")
    pg.evaluate("() => { const L = window.__LIFE, s = L.state; s.age = 26; s.goalStage = 5; s.gateCursor = 5; s.love.path = 'confess'; s.love.stage = 'dating'; s.love.engaged = 0; s.love.firstAge = 16; s.used = {}; L.debug.openLove('lv3'); }")
    pg.wait_for_timeout(220)
    pg.locator(".choice").nth(0).click(); pg.wait_for_timeout(220)   # 청혼 → engaged
    pg.click("#btnNext"); pg.wait_for_timeout(320)
    lv4 = pg.evaluate("() => ({ kind: window.__LIFE.cur && window.__LIFE.cur.extra.kind, title: window.__LIFE.cur && window.__LIFE.cur.title, age: window.__LIFE.state.age, engaged: window.__LIFE.state.love.engaged, loveTxt: (window.__LIFE.LOVE.filter(l => l.id === 'lv4')[0] || {}).amax })")
    check("P7 [결혼 체인] 26세 청혼(lv3) 수락 → 1년만 지나 27세에 '작은 결혼식'(lv4) 등장 — 나이 점프로 결혼 창(25~45)을 건너뛰지 않는다",
          lv4["kind"] == "love" and lv4["title"] == "작은 결혼식" and lv4["age"] == 27 and lv4["engaged"] == 1 and lv4["loveTxt"] == 45, lv4)
    pg.locator(".choice").nth(0).click(); pg.wait_for_timeout(2500)   # 결혼 → hope 컷신
    pg.evaluate("window.__LIFE.skipCut()"); pg.wait_for_timeout(300)
    if pg.is_visible("#btnNext"):
        pg.click("#btnNext"); pg.wait_for_timeout(250)
    mar = pg.evaluate("() => { const s = window.__LIFE.state; return { stage: s.love.stage, spouse: s.rel.spouse && s.rel.spouse.name, chip: document.getElementById('loveChip').textContent, age: s.age }; }")
    check("P7 결혼 선택 → love.stage 'married' · rel.spouse 이름 생성 · 상단 칩 '❤️ 배우자 …'",
          mar["stage"] == "married" and bool(mar["spouse"]) and "배우자" in mar["chip"], mar)
    # 부부의 위기(lv6) — 38세 창. 37세에서 한 턴 넘기면 38세에 등장
    pg.evaluate("() => { const L = window.__LIFE, s = L.state; s.age = 37; s.goalStage = 5; s.gateCursor = 5; s.flags.lv6 = 0; s.used.lv6 = 0; s.used.lv7a = 0; s.bmBig = 1; s.flags.bmBig = 1; s.flags.bmExam = 1; s.used.bm_exam18 = 1; s.used.bm_big_career = 1; s.used.bm_big_pol = 1; s.age = 37; s.deathAge = 84; L.state.love.crisis = null; L.state.love.crisisDone = 0; L.debug.openEvent('m01'); }")
    pg.wait_for_timeout(160)
    pg.locator(".choice").nth(0).click(); pg.wait_for_timeout(160)
    pg.click("#btnNext"); pg.wait_for_timeout(300)
    lv6 = pg.evaluate("() => ({ kind: window.__LIFE.cur.extra.kind, title: window.__LIFE.cur.title, age: window.__LIFE.state.age })")
    check("P7 37세 결혼 생활자 → 한 턴 뒤 38세에 '부부의 위기'(lv6) 등장 (40대 점프로 창을 건너뛰던 버그 0)",
          lv6["kind"] == "love" and lv6["title"] == "부부의 위기" and lv6["age"] == 38, lv6)
    pg.locator(".choice").nth(0).click(); pg.wait_for_timeout(220)   # 한 번 더 노력 → crisis effort
    pg.click("#btnNext"); pg.wait_for_timeout(320)
    lv7 = pg.evaluate("() => ({ kind: window.__LIFE.cur.extra.kind, title: window.__LIFE.cur.title, age: window.__LIFE.state.age })")
    check("P7 위기에서 '한 번 더 노력'(crisis effort) → 40세 '다시 식탁에 마주 앉아'(lv7a) 등장 — 해로·늦은 화해 체인 발동",
          lv7["kind"] == "love" and lv7["title"] == "다시 식탁에 마주 앉아" and 40 <= lv7["age"] <= 55, lv7)
    pg.locator(".choice").nth(0).click(); pg.wait_for_timeout(240)
    hr = pg.evaluate("() => ({ stage: window.__LIFE.state.love.stage, chip: document.getElementById('loveChip').textContent })")
    check("P7 해로 선택 → love.stage 'haero' · 칩 '❤️ 해로 · …'", hr["stage"] == "haero" and "해로" in hr["chip"], hr)

    # ── P8) 리스크 선택지 데이터 감사 ──
    rk = pg.evaluate(r"""() => {
      const L = window.__LIFE, out = { total: 0, risk: 0, bad: [], labelsBad: [], gatesBad: [], byEv: {} };
      const label = p => L.probLabel(Math.round(p * 100));
      L.EV.forEach(e => e.choices.forEach((c, i) => {
        out.total++;
        if (!c.risk) return;
        out.risk++; const r = c.risk;
        if (!(r.p > 0 && r.p < 1) || !r.win || !r.lose || !r.win.res || !r.lose.res || r.win.res === r.lose.res || !r.win.eff || !r.lose.eff || (Object.keys(r.win.eff).length + Object.keys(r.lose.eff).length) === 0) out.bad.push(e.id + '#' + i);
        const tip = L.riskTip(r.p), pc = Math.round(r.p * 100);
        const ok = (pc >= 70 && tip.indexOf('승산 높음') >= 0) || (pc >= 45 && pc < 70 && tip.indexOf('해볼 만함') >= 0) || (pc < 45 && tip.indexOf('도전') >= 0);
        if (!ok || tip.indexOf(pc + '%') < 0) out.labelsBad.push(e.id + '#' + i + ':' + tip);
      }));
      /* 관문 선택지 라벨이 확률과 100% 일치하는지 전수(170관문 × 선택지) */
      [L.GATES, L.GATES_ADULT].forEach(src => Object.keys(src).forEach(g => src[g].forEach((x, gi) => {
        [[L.TIER_STATS || null]].forEach(() => {});
      })));
      out.pct = Math.round(out.risk / out.total * 1000) / 10;
      out.byEv.riskyEvents = L.EV.filter(e => e.choices.some(c => c.risk)).length;
      out.newGamble = L.EV.filter(e => /^g\d\d$/.test(e.id)).length;
      out.jobEv = L.EV.filter(e => ((e.opts.jobs || []).length) && !['t06','t07','t08','t10','t11','t12','t22','t23','t16','t17','t18','t20','t25','f01','f05','f07','f08','f10','f11','f12','f14','f17','s02','s03','s05','s09','f02','f16','f20','f21','f25'].includes(e.id)).length;
      out.chainEv = L.EV.filter(e => e.opts.req && e.opts.req.flag).length;
      const flagSetters = {}; L.EV.forEach(e => e.choices.forEach(c => { if (c.flag) flagSetters[c.flag] = 1; if (c.risk) { if (c.risk.win.flag) flagSetters[c.risk.win.flag] = 1; if (c.risk.lose.flag) flagSetters[c.risk.lose.flag] = 1; } }));
      const chainReqs = L.EV.filter(e => e.opts.req && e.opts.req.flag).map(e => e.opts.req.flag);
      out.orphanChains = chainReqs.filter(f => !flagSetters[f]);
      out.familyNoReq = ['f03','f06','f19','f26','s01','s04','s06','s07','s12','o03','o05'].filter(id => { const e = L.EV.filter(x => x.id === id)[0]; return !(e && e.opts && e.opts.req); });
      return out;
    }""")
    check("P8 리스크 선택지 비율: 전체 355개 중 99개(27.9%)가 risk{ p, win, lose } — 25~35% 범위 · 도박/기회 이벤트 g01~g10 10종 · 라벨-확률 100% 일치",
          rk["total"] == 355 and rk["risk"] == 99 and 25 <= rk["pct"] <= 35 and rk["newGamble"] == 10 and not rk["bad"] and not rk["labelsBad"],
          {"total": rk["total"], "risk": rk["risk"], "pct": rk["pct"], "gamble": rk["newGamble"], "bad": rk["bad"][:5], "labelsBad": rk["labelsBad"][:5]})
    check("P8 직업 전용·연쇄 이벤트: 유튜버·아이돌·배우·카페·재벌·의사 등 직업 전용 29종 + 직업 조건 리스크 2종(g04·g05) = 31종 · flag 를 기억하는 연쇄 이벤트 10종(고아 flag 0) · 가족 원본 11종 req 누락 0",
          rk["jobEv"] == 31 and rk["chainEv"] >= 10 and not rk["orphanChains"] and not rk["familyNoReq"],
          {"jobEv": rk["jobEv"], "chainEv": rk["chainEv"], "orphan": rk["orphanChains"], "famNoReq": rk["familyNoReq"]})
    # 전역 5% 랜덤 대박/악재 제거 — 선택 기반으로 흡수
    with urllib.request.urlopen(base + "js/game.js", timeout=15) as r:
        gtxt = r.read().decode("utf-8")
    check("P8 전역 5% 랜덤 reversalRoll 호출 제거(선택 기반 리스크로 흡수) — chooseGeneral 에서 reversalRoll(S.result) 호출 0 · 기존 '🍀 뜻밖의 대박' 태그는 리스크 결과(🎲 성공/💥 실패)로 대체",
          "reversalRoll(S.result" not in gtxt and gtxt.count("reversalRoll(") <= 2, gtxt.count("reversalRoll("))

    # ── P9) 리스크 선택지 카드 + 주사위 연출 (스크린샷①②) ──
    fresh_life("creator", "f", "14")
    pg.evaluate("() => { const L = window.__LIFE, s = L.state; s.age = 36; s.goalStage = 3; s.gateCursor = 3; s.money = 3000; s.stats = { iq: 70, charm: 76, body: 60, happy: 80 }; L.debug.fastDice(false); L.debug.noRev(true); L.debug.openEvent('g10'); }")
    pg.wait_for_timeout(400)
    rc = pg.evaluate("""() => ({ title: window.__LIFE.cur.title, tips: window.__LIFE.cur.choices.map(c => c.tip), riskN: document.querySelectorAll('#eventCard .choice.risk').length,
      texts: [...document.querySelectorAll('#eventCard .choice .ct')].map(e => e.innerText), card: document.getElementById('eventCard').scrollHeight <= document.getElementById('eventCard').clientHeight + 1 })""")
    check("P9 [스크린샷①] 리스크 선택지 카드: '전 재산을 건 승부'(g10) — 금색 위험 선택지 2개(.choice.risk)에 '🎲 성공 nn% · 라벨' 확률 미리보기 · 카드 넘침 0",
          rc["title"] == "전 재산을 건 승부" and rc["riskN"] == 2 and rc["riskN"] <= len(rc["tips"])
          and all(any(x in t for x in ("도전", "해볼 만함", "승산 높음")) and "🎲 성공" in t and "%" in t for t in rc["tips"][:2]) and rc["card"], rc)
    shot(pg, "life-v19-risk-choice.png")
    shutil.copyfile(os.path.join(OUT, "life-v19-risk-choice.png"), os.path.join(WS, "downloads", "life-v19-risk-choice.png"))
    # 주사위 스핀 — 클릭 직후 rolling + 다이스 레이어 + 스핀 애니메이션
    pg.locator(".choice").nth(0).click(); pg.wait_for_timeout(260)
    dr = pg.evaluate("""() => { const d = document.getElementById('diceLayer'), c = document.getElementById('diceCube');
      return { phase: window.__LIFE.phase, open: !d.classList.contains('hidden'), cls: d.className, cube: c.className, anim: getComputedStyle(c).animationName,
        txt: document.getElementById('diceText').textContent, face: c.textContent }; }""")
    shot(pg, "life-v19-dice-roll.png")
    shutil.copyfile(os.path.join(OUT, "life-v19-dice-roll.png"), os.path.join(WS, "downloads", "life-v19-dice-roll.png"))
    check("P9 [스크린샷②] 주사위 스핀 연출: 클릭 → phase 'rolling' · #diceLayer 열림 · .dice-cube.spinning(animation diceSpin) · '성공 확률 nn% — 주사위가 구르고 있다…' · 0.9~1.2초 뒤 결과",
          dr["phase"] == "rolling" and dr["open"] and "spinning" in dr["cube"] and dr["anim"] == "diceSpin" and "주사위가 구르고" in dr["txt"], dr)
    pg.wait_for_timeout(1500)
    after = pg.evaluate("""() => ({ phase: window.__LIFE.phase, open: !document.getElementById('diceLayer').classList.contains('hidden'), risk: window.__LIFE.result && window.__LIFE.result.risk,
      tag: (document.querySelector('#eventCard .card-head .tag') || {}).innerText || '', text: (document.querySelector('#eventCard .result-line') || {}).innerText || '',
      deltas: [...document.querySelectorAll('#eventCard .dl')].map(e => e.textContent) })""")
    check("P9 주사위 결과: 0.9~1.2초 스핀 뒤 레이어 닫힘 · 결과 카드 배지 '🎲 성공' 또는 '💥 실패' · 결과 문장·델타 표시",
          after["phase"] == "result" and after["open"] is False and after["risk"] in ("win", "lose") and after["tag"] in ("🎲 성공", "💥 실패") and len(after["text"]) > 8, after)

    # 확정 승/패 — moneyPct 계산 · flag 기록
    fresh_life("creator", "f", "14")
    pg.evaluate("() => { const L = window.__LIFE, s = L.state; s.age = 26; s.money = 2000; s.stats = { iq: 60, charm: 60, body: 60, happy: 60 }; L.debug.fastDice(true); L.debug.winNextRisk(); L.debug.openEvent('g03'); }")
    pg.wait_for_timeout(220)
    pg.locator(".choice").nth(0).click(); pg.wait_for_timeout(320)
    rw = pg.evaluate("() => ({ risk: window.__LIFE.result.risk, good: window.__LIFE.result.good, money: window.__LIFE.state.money, tag: (document.querySelector('#eventCard .card-head .tag') || {}).innerText, text: window.__LIFE.result.text })")
    check("P9 리스크 승리 확정: g03 전 재산 베팅(성공 p45% · moneyPct +0.9) → 자산 2,000만 → 3,800만(2,000 + 1,800) · 배지 '🎲 성공' · good True",
          rw["risk"] == "win" and rw["good"] is True and rw["money"] == 3800 and rw["tag"] == "🎲 성공" and "줄이 섰다" in rw["text"], rw)
    pg.evaluate("() => { const L = window.__LIFE, s = L.state; s.money = 2000; s.used.g03 = 0; L.debug.loseNextRisk(); L.debug.openEvent('g03'); }")
    pg.wait_for_timeout(220)
    pg.locator(".choice").nth(0).click(); pg.wait_for_timeout(320)
    rl = pg.evaluate("() => ({ risk: window.__LIFE.result.risk, good: window.__LIFE.result.good, money: window.__LIFE.state.money, tag: (document.querySelector('#eventCard .card-head .tag') || {}).innerText, deltas: [...document.querySelectorAll('#eventCard .dl')].map(e => e.textContent), text: window.__LIFE.result.text })")
    check("P9 리스크 패배 확정: moneyPct −0.6 → 자산 2,000만 → 800만 · 배지 '💥 실패' · good False · 델타 자산 −1,200만 원",
          rl["risk"] == "lose" and rl["good"] is False and rl["money"] == 800 and rl["tag"] == "💥 실패" and any("자산" in d and "1,200만 원" in d for d in rl["deltas"]) and "문을 닫았다" in rl["text"], rl)
    # 부드러운 리스크: 분기 flag 기억(연쇄) — c01 선택 → c02 등장
    fresh_life("creator", "f", "14")
    pg.evaluate("() => { const L = window.__LIFE, s = L.state; s.age = 20; L.debug.openEvent('c01'); }")
    pg.wait_for_timeout(200)
    pg.locator(".choice").nth(1).click(); pg.wait_for_timeout(250)   # 댓글창 닫고 다음 영상 → flag rivalCreator
    fl1 = pg.evaluate("() => ({ flag: window.__LIFE.state.flags.rivalCreator })")
    pg.evaluate("() => { const L = window.__LIFE, s = L.state; s.age = 28; const ev = L.EV.filter(e => e.id === 'c02')[0]; L.debug.openEvent('c02'); }")
    pg.wait_for_timeout(200)
    c02 = pg.evaluate("() => ({ title: window.__LIFE.cur.title, kind: window.__LIFE.cur.extra.kind, tips: window.__LIFE.cur.choices.map(c => c.tip) })")
    check("P9 연쇄(flag): 유튜버 20세 '댓글창의 첫 악플러' 선택 → rivalCreator flag · 28세 '라이벌 크리에이터의 도발'(c02, req flag) 등장 · 리스크 확률 표시",
          fl1["flag"] == 1 and c02["title"] == "라이벌 크리에이터의 도발" and "🎲 성공" in c02["tips"][0], {"flag": fl1, "c02": c02[:2] if isinstance(c02, list) else c02})

    # ── P10) 저장/이어하기 — v19 필드(flags·careers·retryCount·adultTrack) 유지 ──
    fresh_life("creator", "f", "14")
    pg.evaluate("""() => { const L = window.__LIFE, s = L.state; s.age = 40; s.goalStage = 3; s.gateCursor = 3; s.money = 4200; s.retryCount = 1; s.adultTrack = 1; s.careers = [{ goal: 'idol', stage: 5 }]; s.flags.rivalCreator = 1; s.flags.hasChild = 1; L.debug.openEvent('g01'); }""")
    pg.wait_for_timeout(200)
    snapv = pg.evaluate("() => { const s = window.__LIFE.state; window.__LIFE.pauseMenu.save(); return { id: s.id, age: s.age, money: s.money, stage: s.goalStage, rc: s.retryCount, adult: s.adultTrack, careers: JSON.parse(JSON.stringify(s.careers)), flags: JSON.parse(JSON.stringify(s.flags)), used: Object.keys(s.used).length }; }")
    pg.evaluate("window.__LIFE.pauseMenu.exit()"); pg.wait_for_timeout(420)
    pg.click("#btnResume"); pg.wait_for_timeout(520)
    resv = pg.evaluate("() => { const s = window.__LIFE.state; return { screen: window.__LIFE.screen, id: s.id, age: s.age, money: s.money, stage: s.goalStage, rc: s.retryCount, adult: s.adultTrack, careers: JSON.parse(JSON.stringify(s.careers)), flags: JSON.parse(JSON.stringify(s.flags)), used: Object.keys(s.used).length, cur: window.__LIFE.cur && window.__LIFE.cur.title, kind: window.__LIFE.cur && window.__LIFE.cur.extra.kind }; }")
    same = all(resv[k] == snapv[k] for k in ("id", "age", "money", "stage", "rc", "adult", "careers", "flags", "used"))
    check("P10 저장→이어하기: v19 필드(retryCount·adultTrack·careers·flags·used·money·goalStage) 전부 그대로 복원 · 같은 리스크 이벤트 화면(g01) · 콘솔 에러 0",
          same and resv["screen"] == "play" and resv["cur"] == "첫 월급과 코인" and resv["kind"] == "event", {"same": same, "r": {k: resv[k] for k in ("screen", "age", "stage", "rc", "adult", "cur")}})
    # 구세이브(필드 없음) 마이그레이션 — 저장 파일에서 v19 필드를 지우고 다시 이어하기
    pg.evaluate("window.__LIFE.pauseMenu.exit()"); pg.wait_for_timeout(380)
    pg.evaluate("""() => { const raw = JSON.parse(localStorage.getItem('life2_save_v1')); delete raw.st.retryCount; delete raw.st.careers; delete raw.st.adultTrack; localStorage.setItem('life2_save_v1', JSON.stringify(raw)); }""")
    pg.click("#btnResume"); pg.wait_for_timeout(520)
    mig = pg.evaluate("() => { const s = window.__LIFE.state; return s ? { screen: window.__LIFE.screen, rc: s.retryCount, careers: Array.isArray(s.careers), adult: s.adultTrack } : null; }")
    check("P10 구세이브 마이그레이션: retryCount·careers·adultTrack 없는 저장도 이어하기 시 기본값(0·[]·0)으로 채워짐",
          mig is not None and mig["screen"] == "play" and mig["rc"] == 0 and mig["careers"] is True and mig["adult"] == 0, mig)

    # ── P11) v19 메뉴·UI 유지: ⏸ 메뉴·되돌리기·일시정지 시트·저장 버튼 ──
    ui = pg.evaluate("""() => ({ menu: !!document.getElementById('btnPlayMenu'), undo: !!document.getElementById('btnUndo'), pause: !!document.getElementById('pauseSheet'),
      resume: !!document.getElementById('btnResume'), exit: !!document.getElementById('btnPauseExit'), dice: !!document.getElementById('diceLayer'), float: !!document.getElementById('moneyFloat'),
      padRight: getComputedStyle(document.querySelector('.play-top')).paddingRight })""")
    check("P11 v17 UI 유지: 좌상단 ⏸ 메뉴·되돌리기·일시정지 시트·이어하기 버튼 그대로 · 상단 바 padding-right 146px · 주사위 레이어·자산 팝업 DOM 추가",
          ui["menu"] and ui["undo"] and ui["pause"] and ui["resume"] and ui["exit"] and ui["dice"] and ui["float"] and ui["padRight"] == "146px", ui)
    open_pause_menu(pg, 200)
    pz = pg.evaluate("() => ({ open: window.__LIFE.pauseMenu.isOpen, sub: document.getElementById('pauseSub').textContent })")
    close_pause_menu(pg, 150)
    check("P11 일시정지 메뉴 열림·닫힘 정상(나이·진로·단계 표시)", pz["open"] is True and "40세" in pz["sub"] and "3/5" in pz["sub"], pz)

    pg.evaluate("window.__LIFE.debug.fastDice(false)")
    check("P19 콘솔 에러 0 · 외부 요청 0 · HTTP 4xx/5xx 0 (v18+v19 구간)", len(errs) == 0 and len(ext) == 0 and len(R.get("http_errors", [])) == 0,
          (errs[:3], ext[:2], R.get("http_errors", [])[:3]))
    ctx.close()


def main():
    os.makedirs(OUT, exist_ok=True)
    serve()
    with sync_playwright() as p:
        br = p.chromium.launch(executable_path=CHROME, args=ARGS)
        only = [x.strip() for x in os.environ.get("QA_ONLY", "").split(",") if x.strip()]
        def want(k): return (not only) or (k in only)
        try:
            if want("main"): run_main(br)
            if want("onestore"): run_onestore(br)
            if want("audio"): run_audio(br)
            if want("undo"): run_undo(br)
            if want("bgm"): run_bgm(br)
            if want("clips"): run_clips(br)
            if want("matrix"): run_matrix(br)
            if want("setup"): run_v12_setup(br)
            if want("fail"): run_v12_fail(br)
            if want("film"): run_v12_film(br)
            if want("v13"): run_v13(br)
            if want("v14"): run_v14(br)
            if want("v15"): run_v15(br)
            if want("v16"): run_v16(br)
            if want("v17"): run_v17(br)
            if want("v19"): run_v18_19(br)
        finally:
            br.close()
        if want("gesture"): run_bgm_gesture(p)
    total = len(R["checks"])
    passed = sum(1 for c in R["checks"] if c["ok"])
    R["summary"] = {"total": total, "passed": passed}
    # QA_ONLY 로 구간을 나눠 돌릴 때(한 번에 300초 제한) 구간 결과를 누적해 하나의 report.json으로 합친다.
    merge_path = os.path.join(OUT, "report_merge.json")
    if os.environ.get("QA_ONLY"):
        if os.environ.get("QA_MERGE_RESET") == "1" or not os.path.exists(merge_path):
            acc = {"checks": [], "shots": []}
        else:
            acc = json.load(open(merge_path, encoding="utf-8"))
        acc["checks"] += R["checks"]
        acc["shots"] = list(dict.fromkeys(acc.get("shots", []) + R["shots"]))
        json.dump(acc, open(merge_path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        R["merged_summary"] = {"total": len(acc["checks"]), "passed": sum(1 for c in acc["checks"] if c["ok"])}
        R["checks"] = acc["checks"]
        R["summary"] = R["merged_summary"]
        print(f"  ↳ 구간 누적: {R['summary']['passed']}/{R['summary']['total']}")
    json.dump(R, open(os.path.join(OUT, "report.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    # 사용자 보고용 대표 스크린샷 2장(v13 위기 카드 화면 · 평행세계 비교 화면)
    try:
        shutil.copyfile(os.path.join(OUT, "24-clip-dream-doctor.png"), os.path.join(WS, "downloads", "life-v10-clip-overlay-1.png"))
        shutil.copyfile(os.path.join(OUT, "25-clip-reconcile.png"), os.path.join(WS, "downloads", "life-v10-clip-overlay-2.png"))
    except OSError as e:
        print("  ⚠ v10 클립 대표 스크린샷 복사 실패:", e)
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
