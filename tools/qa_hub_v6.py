#!/usr/bin/env python3
"""피그몽 게임즈 허브 v6 (카톡 인앱 브라우저 탈출 바 · 인앱 안내 시트) 로컬 QA — Playwright.

- 일반 모바일 390×844 · 360×780 · PC 1280×900: v5 와 똑같은 화면(카톡 바 숨김 · overflowX 0) +
  이전 v5 스크린샷과 픽셀 비교(완전 동일) · PC 안내 시트도 v5 와 동일
- 카카오톡 안드로이드 UA: 맨 위 컴팩트 [외부 브라우저로 열기] 바 표시(href = kakaotalk://web/openExternal?url=…)
  · 카드 4종 [원스토어에서 열기] → intent://onesto.re/oneplay/{PID} + S.browser_fallback_url=<hub>?ones={게임}
  · 시트: 인앱 안내 한 줄 · [외부 브라우저로 열기] 버튼(href 카톡 스킴 · 탭하면 시트 닫힘) · [웹에서 바로 하기] 유지
  · ?ones=golf 폴백 진입 시 주소 정리 후 시트 자동 표시
- 그 외 인앱(인스타·네이버·페이스북·틱톡): 바 숨김 · onesto.re https/intent 로 보내지 않고 안내 시트(+⋮ 안내)만
- 안드로이드 크롬: 기존 intent 경로 그대로 · 안내 시트에 인앱 줄/카톡 탈출 버튼 없음
- 아이폰 카톡: 바 표시 · 시트는 아이폰 안내(인앱 줄 없음)
- 스크린샷: downloads/piggmong-games-hub-kakao-390.png · -normal-390.png · -kakao-360.png
  · -kakao-sheet-390.png · -normal-360.png · -normal-pc.png · -normal-sheet-pc.png
"""
import functools
import json
import os
import threading
import urllib.parse
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler

from playwright.sync_api import sync_playwright

LD = "/workspace/tmp/golflibs/root/usr/lib/x86_64-linux-gnu:/workspace/.lo/sysroot/usr/lib/x86_64-linux-gnu:/workspace/.lo/root/usr/lib/x86_64-linux-gnu:/workspace/tmp/chromelibs/usr/lib/x86_64-linux-gnu"
os.environ["LD_LIBRARY_PATH"] = LD
CHROME = "/workspace/.cache/ms-playwright/chromium-1259/chrome-linux64/chrome"
ARGS = ["--no-sandbox", "--disable-dev-shm-usage", "--disable-gpu"]
WS = "/workspace"
OUT = os.path.join(WS, "downloads")
PORT = 8799
HUB = f"http://127.0.0.1:{PORT}/work/piggmong-games/index.html"

EXPECT = {
    "golf": {"title": "OB 나면 또 환생함", "pid": "0001015846", "web": "golf/"},
    "cafe": {"title": "망하면 또 오픈함", "pid": "0001015847", "web": "cafe/"},
    "tidy": {"title": "딱 맞게 정리해!", "pid": "0001016001", "web": "tidy/"},
    "life": {"title": "인생 2회차 — 이번 생엔 다르게", "pid": "0001016035", "web": "life/"},
}
YT = "https://www.youtube.com/@piggmong_games"
TT = "https://www.tiktok.com/@pigmongames"
INAPP_NOTE = "카톡·인스타 안에선 우하단 ⋮ → 다른 브라우저로 열기를 누르면 원스토어 앱이 바로 열려요!"
KAKAO_PREFIX = "kakaotalk://web/openExternal?url="
ANDROID_UA = ("Mozilla/5.0 (Linux; Android 14; SM-S911N) AppleWebKit/537.36 "
              "(KHTML, like Gecko) Chrome/131.0.0.0 Mobile Safari/537.36")
KAKAO_ANDROID_UA = ("Mozilla/5.0 (Linux; Android 14; SM-S911N; wv) AppleWebKit/537.36 "
                    "(KHTML, like Gecko) Version/4.0 Chrome/131.0.0.0 Mobile Safari/537.36 KAKAOTALK 10.5.0")
IG_ANDROID_UA = ("Mozilla/5.0 (Linux; Android 14; SM-S911N; wv) AppleWebKit/537.36 "
                 "(KHTML, like Gecko) Version/4.0 Chrome/131.0.0.0 Mobile Safari/537.36 Instagram 360.0.0.0.100")
NAVER_ANDROID_UA = ("Mozilla/5.0 (Linux; Android 14; SM-S911N; wv) AppleWebKit/537.36 "
                    "(KHTML, like Gecko) Version/4.0 Chrome/131.0.0.0 Mobile Safari/537.36 NAVER(inapp; search; 1400; 12.5.0)")
FB_ANDROID_UA = ("Mozilla/5.0 (Linux; Android 14; SM-S911N; wv) AppleWebKit/537.36 "
                 "(KHTML, like Gecko) Version/4.0 Chrome/131.0.0.0 Mobile Safari/537.36 [FBAN/FB4A;FBAV/470.0.0.0.0;]")
TT_ANDROID_UA = ("Mozilla/5.0 (Linux; Android 14; SM-S911N; wv) AppleWebKit/537.36 "
                 "(KHTML, like Gecko) Version/4.0 Chrome/131.0.0.0 Mobile Safari/537.36 musical_ly_2025.0.0 (BytedanceWebview)")
IOS_KAKAO_UA = ("Mozilla/5.0 (iPhone; CPU iPhone OS 18_1 like Mac OS X) AppleWebKit/605.1.15 "
                "(KHTML, like Gecko) Mobile/15E148 KAKAOTALK 10.5.0")


class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def serve():
    h = functools.partial(Quiet, directory=WS)
    srv = ThreadingHTTPServer(("127.0.0.1", PORT), h)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


def new_page(browser, **kw):
    ctx = browser.new_context(**kw)
    pg = ctx.new_page()
    errors, reqs = [], []
    pg.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
    pg.on("pageerror", lambda e: errors.append("pageerror: " + str(e)))
    pg.on("request", lambda r: reqs.append(r.url) if not r.url.startswith(f"http://127.0.0.1:{PORT}/") else None)
    return ctx, pg, errors, reqs


REPORT_JS = r"""() => {
  const rect = el => { const r = el.getBoundingClientRect(); return [Math.round(r.x), Math.round(r.y), Math.round(r.width), Math.round(r.height)]; };
  const isVis = el => { if (!el) return false; const cs = getComputedStyle(el); const r = el.getBoundingClientRect(); return cs.display !== 'none' && cs.visibility !== 'hidden' && r.width > 0 && r.height > 0; };
  const cards = Array.from(document.querySelectorAll('.card')).map(card => {
    const btns = Array.from(card.querySelectorAll('.actions .cta')).map(a => {
      const svg = a.querySelector('svg');
      return {
        cls: a.className, text: a.innerText.replace(/\s+/g, ' ').trim(),
        href: a.getAttribute('href'), dataStore: a.getAttribute('data-store'), dataPid: a.getAttribute('data-pid'),
        bg: getComputedStyle(a).backgroundImage !== 'none' ? 'gradient' : getComputedStyle(a).backgroundColor,
        fontSize: Math.round(parseFloat(getComputedStyle(a).fontSize) * 10) / 10,
        rect: rect(a), clipped: a.scrollWidth > a.clientWidth + 1,
        svg: svg ? {
          cls: svg.getAttribute('class'), box: rect(svg),
          hasRect: !!svg.querySelector('rect'),
          rectFill: svg.querySelector('rect') ? svg.querySelector('rect').getAttribute('fill') : null,
          hasPath: !!svg.querySelector('path'),
          pathFills: Array.from(svg.querySelectorAll('path')).map(p => p.getAttribute('fill'))
        } : null
      };
    });
    return { title: card.querySelector('h2').innerText.trim(), buttons: btns };
  });
  const chs = Array.from(document.querySelectorAll('.channels a.ch')).map(a => {
    const svg = a.querySelector('svg');
    return {
      cls: a.className, text: a.innerText.replace(/\s+/g, ' ').trim(),
      href: a.getAttribute('href'), target: a.getAttribute('target'), rel: a.getAttribute('rel'),
      rect: rect(a), clipped: a.scrollWidth > a.clientWidth + 1,
      svg: svg ? { box: rect(svg), paths: Array.from(svg.querySelectorAll('path')).map(p => p.getAttribute('fill')) } : null,
      textClip: (() => { const t = a.querySelector('.cht') || a; return t.scrollWidth > t.clientWidth + 1; })()
    };
  });
  const nav = document.querySelector('.channels');
  const brand = document.querySelector('.brand');
  const bar = document.getElementById('inappBar');
  const barLink = document.getElementById('inappGo');
  const barTxt = bar.querySelector('.inapp-txt');
  return {
    cards, channels: chs, navRect: nav ? rect(nav) : null, brandRect: brand ? rect(brand) : null,
    overflowX: document.documentElement.scrollWidth - innerWidth,
    scrollH: document.documentElement.scrollHeight,
    inappBar: {
      hiddenAttr: bar.hidden, visible: isVis(bar), rect: rect(bar), text: bar.innerText.replace(/\s+/g, ' ').trim(),
      href: barLink.getAttribute('href'), clipped: bar.scrollWidth > bar.clientWidth + 1,
      textClip: barTxt.scrollWidth > barTxt.clientWidth + 1, linkRect: rect(barLink), linkClipped: barLink.scrollWidth > barLink.clientWidth + 1
    }
  };
}"""

SHEET_JS = r"""() => {
  const rect = el => { const r = el.getBoundingClientRect(); return [Math.round(r.x), Math.round(r.y), Math.round(r.width), Math.round(r.height)]; };
  const isVis = el => { if (!el) return false; const cs = getComputedStyle(el); const r = el.getBoundingClientRect(); return cs.display !== 'none' && cs.visibility !== 'hidden' && r.width > 0 && r.height > 0; };
  const layer = document.getElementById('storeLayer');
  const sheet = layer.querySelector('.store-sheet');
  const note = document.getElementById('storeInapp');
  const esc = document.getElementById('storeEscape');
  const web = document.getElementById('storeWeb');
  const ico = layer.querySelector('.store-ico svg');
  const ir = ico.getBoundingClientRect();
  return {
    layerHidden: layer.hidden, isKakaoClass: sheet.classList.contains('is-kakao'),
    title: document.getElementById('storeTitle').textContent,
    msg: document.getElementById('storeMsg').textContent,
    sub: document.getElementById('storeSub').textContent,
    noteHidden: note.hidden, noteVisible: isVis(note), note: note.textContent,
    noteRect: rect(note),
    escapeVisible: isVis(esc), escapeHref: esc.getAttribute('href'), escapeRect: rect(esc),
    escapeText: esc.innerText.replace(/\s+/g, ' ').trim(),
    webVisible: isVis(web), webHref: web.getAttribute('href'), webRect: rect(web),
    webFont: Math.round(parseFloat(getComputedStyle(web).fontSize) * 10) / 10,
    webBg: getComputedStyle(web).backgroundImage !== 'none' ? 'gradient' : getComputedStyle(web).backgroundColor,
    sheetRect: rect(sheet), sheetScrollW: sheet.scrollWidth, sheetClientW: sheet.clientWidth,
    sheetScrollH: sheet.scrollHeight, sheetClientH: sheet.clientHeight,
    icoOne: ico.classList.contains('one'), icoRect: [Math.round(ir.width), Math.round(ir.height)],
    icoRectFill: ico.querySelector('rect')?.getAttribute('fill'),
    activeInSheet: sheet.contains(document.activeElement)
  };
}"""


def dec_kakao(href):
    """kakaotalk://web/openExternal?url=<encoded> → 디코딩한 대상 URL (아니면 None)."""
    if not href or not href.startswith(KAKAO_PREFIX):
        return None
    return urllib.parse.unquote(href[len(KAKAO_PREFIX):])


def is_onestore_web(u):
    """onesto.re / m.onestore.co.kr 같은 https 웹 주소인지(intent:// 스킴은 제외)."""
    return u.startswith(("http://", "https://")) and (("onesto.re" in u) or ("onestore" in u))


def run_viewport(p, vw, vh, shot, sheet_shot, mobile):
    b = p.chromium.launch(executable_path=CHROME, args=ARGS, timeout=30000)
    ctx, pg, errors, reqs = new_page(b, viewport={"width": vw, "height": vh}, device_scale_factor=2,
                                     is_mobile=mobile, has_touch=mobile)
    rep = {"viewport": [vw, vh]}
    pg.goto(HUB, wait_until="load")
    pg.wait_for_timeout(450)
    r = pg.evaluate(REPORT_JS)
    rep.update(r)
    bar = r["inappBar"]
    checks = []
    checks.append(("overflowX-0", r["overflowX"] == 0))
    checks.append(("cards-4", len(r["cards"]) == 4))
    checks.append(("bar-hidden", (bar["visible"] is False) and bar["hiddenAttr"] is True))
    checks.append(("bar-display-none", pg.evaluate("() => getComputedStyle(document.getElementById('inappBar')).display") == "none"))
    for key, exp in EXPECT.items():
        card = next(c for c in r["cards"] if c["title"] == exp["title"])
        store, web = card["buttons"][0], card["buttons"][1]
        s = store["svg"]
        checks += [
            (f"{key}-store-text", store["text"] == "원스토어에서 열기"),
            (f"{key}-store-href", store["href"] == f"https://onesto.re/oneplay/{exp['pid']}"),
            (f"{key}-store-pid", store["dataPid"] == exp["pid"]),
            (f"{key}-store-gradient", store["bg"] == "gradient"),
            (f"{key}-store-56", store["rect"][3] == 56),
            (f"{key}-store-font17", store["fontSize"] == 17),
            (f"{key}-store-no-clip", not store["clipped"]),
            (f"{key}-one-mark", bool(s) and s["hasRect"] and s["hasPath"] and s["rectFill"] == "#070325"
             and s["pathFills"] == ["#fff"] and "one" in (s["cls"] or "")),
            (f"{key}-one-24", bool(s) and s["box"][2] == 24 and s["box"][3] == 24),
            (f"{key}-one-inside", bool(s) and s["box"][0] >= store["rect"][0] and s["box"][0] + s["box"][2] <= store["rect"][0] + store["rect"][2]),
            (f"{key}-web-text", web["text"].startswith("웹에서 바로 하기")),
            (f"{key}-web-href", web["href"] == exp["web"]),
            (f"{key}-web-36", web["rect"][3] == 36),
            (f"{key}-web-no-clip", not web["clipped"]),
            (f"{key}-store-bigger", store["rect"][3] > web["rect"][3]),
        ]
    ch = r["channels"]
    checks.append(("channel-2", len(ch) == 2))
    if len(ch) == 2:
        yt, tt = ch[0], ch[1]
        checks += [
            ("yt-text", yt["text"].replace(" ↗", "").strip() == "유튜브 피그몽 게임즈"),
            ("yt-href", yt["href"] == YT),
            ("yt-newtab", yt["target"] == "_blank" and "noopener" in (yt["rel"] or "")),
            ("yt-icon", bool(yt["svg"]) and yt["svg"]["paths"] == ["#ff0000", "#fff"]),
            ("yt-icon-24", bool(yt["svg"]) and yt["svg"]["box"][2] == 24 and yt["svg"]["box"][3] == 24),
            ("yt-height-46", yt["rect"][3] == 46),
            ("yt-no-clip", (not yt["clipped"]) and (not yt["textClip"])),
            ("tt-text", tt["text"] == "틱톡"),
            ("tt-href", tt["href"] == TT),
            ("tt-newtab", tt["target"] == "_blank" and "noopener" in (tt["rel"] or "")),
            ("tt-icon", bool(tt["svg"]) and "#fff" in tt["svg"]["paths"] and len(tt["svg"]["paths"]) == 3),
            ("tt-no-clip", not tt["clipped"]),
            ("one-row", abs(yt["rect"][1] - tt["rect"][1]) <= 1 and abs(yt["rect"][3] - tt["rect"][3]) <= 1),
            ("row-in-viewport", yt["rect"][0] >= 0 and tt["rect"][0] + tt["rect"][2] <= vw),
            ("row-gap-8", tt["rect"][0] - (yt["rect"][0] + yt["rect"][2]) == 8),
            ("yt-wider-than-tt", yt["rect"][2] > tt["rect"][2]),
            ("channels-below-hero", r["navRect"][1] > 200 and r["navRect"][1] < r["cards"][0]["buttons"][0]["rect"][1]),
        ]
    rep["checks"] = dict(checks)
    pg.screenshot(path=os.path.join(OUT, shot), full_page=True)

    if not mobile:
        pg.locator('.card a[data-store="golf"]').click()
        pg.wait_for_timeout(350)
        sheet = pg.evaluate(SHEET_JS)
        rep["sheet"] = sheet
        rep["sheetOk"] = (
            sheet["layerHidden"] is False and sheet["title"] == "원스토어에서 열기"
            and sheet["icoOne"] and sheet["icoRect"] == [30, 30] and sheet["icoRectFill"] == "#070325"
            and sheet["webHref"] == "golf/" and sheet["webVisible"] and sheet["webBg"] == "gradient"
            and sheet["noteHidden"] is True and sheet["noteVisible"] is False
            and sheet["escapeVisible"] is False and sheet["isKakaoClass"] is False
        )
        pg.screenshot(path=os.path.join(OUT, sheet_shot))
        pg.keyboard.press("Escape")
        pg.wait_for_timeout(120)
        rep["sheetClosed"] = pg.evaluate("() => document.getElementById('storeLayer').hidden")
        pg.locator('.card a[data-store="golf"]').click()
        pg.wait_for_timeout(200)
        pg.locator("#storeWeb").click()
        pg.wait_for_load_state("load")
        pg.wait_for_timeout(250)
        rep["sheetWebNav"] = pg.url
        pg.goto(HUB, wait_until="load")
        pg.wait_for_timeout(200)
    rep["errors"] = list(errors)
    rep["externalRequests"] = list(reqs)
    ctx.close()
    b.close()
    return rep


def run_kakao_android(p, vw=390, vh=844, shot="piggmong-games-hub-kakao-390.png",
                      sheet_shot="piggmong-games-hub-kakao-sheet-390.png"):
    b = p.chromium.launch(executable_path=CHROME, args=ARGS, timeout=30000)
    ctx, pg, errors, reqs = new_page(b, viewport={"width": vw, "height": vh}, device_scale_factor=2,
                                     is_mobile=True, has_touch=True, user_agent=KAKAO_ANDROID_UA)

    def open_fresh(url):
        """카드마다 새 페이지를 연다 — 헤드리스 크로미움은 첫 intent:// 시도 뒤 뜨는 외부 스킴 확인창이
        같은 페이지의 다음 마우스 클릭을 막기 때문(실제 카톡 WebView 에는 해당 없음)."""
        p2 = ctx.new_page()
        e2, r2, f2 = [], [], []
        p2.on("console", lambda m: e2.append(m.text) if m.type == "error" else None)
        p2.on("pageerror", lambda e: e2.append("pageerror: " + str(e)))
        p2.on("request", lambda r: r2.append(r.url) if not r.url.startswith(f"http://127.0.0.1:{PORT}/") else None)
        cdp2 = ctx.new_cdp_session(p2)
        cdp2.send("Page.enable")
        cdp2.on("Page.frameRequestedNavigation", lambda e: f2.append(e.get("url", ""))
                if e.get("url", "").startswith("intent://") else None)
        p2.goto(url, wait_until="load")
        p2.wait_for_timeout(450)
        return p2, e2, r2, f2, cdp2

    rep = {"viewport": [vw, vh]}
    pg.goto(HUB, wait_until="load")
    pg.wait_for_timeout(450)
    r = pg.evaluate(REPORT_JS)
    rep.update(r)
    bar = r["inappBar"]
    checks = [
        ("bar-visible", bar["visible"] is True and bar["hiddenAttr"] is False),
        ("bar-text", bar["text"].startswith("카톡 안에서 보고 있어요")),
        ("bar-link-text", "외부 브라우저로 열기" in bar["text"]),
        ("bar-href-prefix", (bar["href"] or "").startswith(KAKAO_PREFIX)),
        ("bar-href-decodes-to-hub", dec_kakao(bar["href"]) == HUB),
        ("bar-no-clip", (not bar["clipped"]) and (not bar["textClip"]) and (not bar["linkClipped"])),
        ("bar-in-viewport", bar["rect"][0] >= 0 and bar["rect"][0] + bar["rect"][2] <= vw
         and bar["linkRect"][0] + bar["linkRect"][2] <= vw),
        ("bar-compact-44to60", 44 <= bar["rect"][3] <= 60),
        ("bar-above-brand", r["brandRect"] and bar["rect"][1] + bar["rect"][3] <= r["brandRect"][1]),
        ("overflowX-0", r["overflowX"] == 0),
        ("cards-4", len(r["cards"]) == 4),
        ("console-errors-0", not errors),
    ]
    pg.screenshot(path=os.path.join(OUT, shot), full_page=True)
    all_errors = list(errors)

    # 카드 4종: 원스토어에서 열기 → intent + 카톡용 안내 시트
    for key, exp in EXPECT.items():
        p2, e2, r2, f2, cdp2 = open_fresh(HUB)
        p2.locator(f'.card a[data-store="{key}"]').click()
        p2.wait_for_timeout(1700)
        want = f"intent://onesto.re/oneplay/{exp['pid']}#Intent;scheme=https;package=com.skt.skaf.A000Z00040;S.browser_fallback_url="
        # CDP Page.frameRequestedNavigation 은 #Intent;… 프래그먼트까지 전체 intent URL 을 준다
        hit = next((u for u in f2 if u.startswith(want)), None)
        fb = None
        if hit:
            fb = urllib.parse.unquote(hit.split("S.browser_fallback_url=", 1)[1].rsplit(";end", 1)[0])
        st = p2.evaluate(SHEET_JS)
        checks += [
            (f"{key}-intent", hit is not None),
            (f"{key}-request-intent", any(u.startswith(f"intent://onesto.re/oneplay/{exp['pid']}") for u in r2)),
            (f"{key}-fallback-hub-ones", fb == f"{HUB}?ones={key}"),
            (f"{key}-sheet-open", st["layerHidden"] is False and st["sheetRect"][1] >= 0
             and st["sheetRect"][1] + st["sheetRect"][3] <= vh + 2),
            (f"{key}-sheet-no-xoverflow", st["sheetScrollW"] <= st["sheetClientW"] + 1),
            (f"{key}-msg-kakao", st["msg"] == "카톡 안에선 원스토어 앱이 바로 안 열릴 수 있어요."),
            (f"{key}-note-visible-exact", st["noteVisible"] is True and st["noteHidden"] is False and st["note"] == INAPP_NOTE),
            (f"{key}-escape-visible", st["escapeVisible"] is True and st["isKakaoClass"] is True),
            (f"{key}-escape-text", st["escapeText"].startswith("외부 브라우저로 열기")),
            (f"{key}-escape-href-decodes", dec_kakao(st["escapeHref"]) == HUB),
            (f"{key}-web-href", st["webHref"] == exp["web"] and st["webVisible"] is True),
            (f"{key}-web-secondary-46", st["webRect"][3] == 46 and st["webBg"] == "rgba(255, 255, 255, 0.06)" and st["webFont"] == 14.5),
            (f"{key}-escape-above-web", st["escapeRect"][1] + st["escapeRect"][3] <= st["webRect"][1]),
            (f"{key}-no-onestore-https-nav", not any(is_onestore_web(u) for u in r2)),
            (f"{key}-no-console-errors", not e2),
        ]
        all_errors += e2
        if key == "golf":
            rep["sheet"] = st
            rep["intentFull"] = hit
            p2.screenshot(path=os.path.join(OUT, sheet_shot))
            # 카톡 탈출 버튼: 누르면 시트가 닫힌다(스킴 이동은 테스트용 preventDefault 로 막고 확인)
            p2.evaluate("""() => { const a = document.getElementById('storeEscape');
                a.addEventListener('click', e => e.preventDefault(), { once: true }); }""")
            p2.evaluate("() => document.getElementById('storeEscape').click()")
            p2.wait_for_timeout(150)
            checks.append(("escape-click-closes-sheet", p2.evaluate("() => document.getElementById('storeLayer').hidden") is True))
            # 닫기 후에도 bar 탈출 링크 유지
            r3 = p2.evaluate(REPORT_JS)
            checks.append(("bar-href-after-sheet", dec_kakao(r3["inappBar"]["href"]) == HUB))
        p2.close()
        try:
            cdp2.detach()
        except Exception:
            pass

    # ?ones=golf 폴백(원스토어 앱 미설치 시 S.browser_fallback_url) → 주소 정리 + 시트 자동 + 카톡 안내·탈출 버튼
    fp, fe, fr, ff, fcdp = open_fresh(HUB + "?ones=golf")
    fp.wait_for_timeout(150)
    fb_state = {"url": fp.url, "sheet": fp.evaluate(SHEET_JS), "bar": fp.evaluate(REPORT_JS)["inappBar"]}
    rep["fallback"] = fb_state
    all_errors += fe
    fs = fb_state["sheet"]
    checks += [
        ("fallback-url-clean", fb_state["url"] == HUB),
        ("fallback-sheet-open", fs["layerHidden"] is False),
        ("fallback-msg-kakao", fs["msg"] == "카톡 안에선 원스토어 앱이 바로 안 열릴 수 있어요."),
        ("fallback-note-exact", fs["noteVisible"] is True and fs["note"] == INAPP_NOTE),
        ("fallback-escape-href-clean", dec_kakao(fs["escapeHref"]) == HUB),
        ("fallback-bar-href-clean", dec_kakao(fb_state["bar"]["href"]) == HUB),
        ("fallback-no-errors", not fe),
    ]
    fp.close()
    try:
        fcdp.detach()
    except Exception:
        pass
    rep["checks"] = dict(checks)
    rep["errors"] = all_errors
    rep["externalRequests"] = []
    ctx.close()
    b.close()
    return rep


def run_other_inapp(p, name, ua):
    b = p.chromium.launch(executable_path=CHROME, args=ARGS, timeout=30000)
    ctx, pg, errors, reqs = new_page(b, viewport={"width": 390, "height": 844}, device_scale_factor=2,
                                     is_mobile=True, has_touch=True, user_agent=ua)
    seen = []
    pg.on("request", lambda r: seen.append(r.url))
    pg.goto(HUB, wait_until="load")
    pg.wait_for_timeout(400)
    r = pg.evaluate(REPORT_JS)
    checks = [
        ("bar-hidden", r["inappBar"]["visible"] is False),
        ("overflowX-0", r["overflowX"] == 0),
    ]
    pg.locator('.card a[data-store="golf"]').click()
    pg.wait_for_timeout(600)
    st = pg.evaluate(SHEET_JS)
    checks += [
        ("sheet-open", st["layerHidden"] is False),
        ("note-visible-exact", st["noteVisible"] is True and st["note"] == INAPP_NOTE),
        ("escape-hidden", st["escapeVisible"] is False and st["isKakaoClass"] is False),
        ("msg-inapp", st["msg"] == "인앱 브라우저에선 원스토어 앱이 바로 안 열릴 수 있어요."),
        ("web-primary", st["webHref"] == "golf/" and st["webVisible"] and st["webBg"] == "gradient"),
        ("no-intent", not any(u.startswith("intent://") for u in seen)),
        ("no-onestore-https", not any(is_onestore_web(u) for u in seen)),
        ("no-errors", not errors),
    ]
    out = {"ua": ua, "checks": dict(checks), "errors": list(errors), "url": pg.url}
    if name == "instagram":
        pg.screenshot(path=os.path.join(OUT, "piggmong-games-hub-inapp-390.png"))
    ctx.close()
    b.close()
    return out


def run_android_chrome(p):
    b = p.chromium.launch(executable_path=CHROME, args=ARGS, timeout=30000)
    ctx, pg, errors, reqs = new_page(b, viewport={"width": 390, "height": 844}, device_scale_factor=2,
                                     is_mobile=True, has_touch=True, user_agent=ANDROID_UA)
    seen = []
    pg.on("request", lambda r: seen.append(r.url))
    pg.goto(HUB, wait_until="load")
    pg.wait_for_timeout(300)
    r = pg.evaluate(REPORT_JS)
    pg.locator('.card a[data-store="golf"]').click()
    pg.wait_for_timeout(1600)
    st = pg.evaluate(SHEET_JS)
    out = {
        "url": pg.url, "errors": list(errors),
        "intent": [u for u in seen if u.startswith("intent://")],
        "sheetHidden": pg.evaluate("() => document.getElementById('storeLayer').hidden"),
        "msg": st["msg"],
        "checks": {
            "bar-hidden": r["inappBar"]["visible"] is False,
            "overflowX-0": r["overflowX"] == 0,
            "intent": any(u.startswith("intent://onesto.re/oneplay/0001015846") for u in seen),
            "sheet-open": pg.evaluate("() => document.getElementById('storeLayer').hidden") is False,
            "msg-unchanged": st["msg"] == "원스토어 앱이 열리지 않았다면 아래 [웹에서 바로 하기]로 바로 플레이하세요!",
            "note-hidden": st["noteVisible"] is False and st["noteHidden"] is True,
            "escape-hidden": st["escapeVisible"] is False,
            "web-primary": st["webBg"] == "gradient" and st["webHref"] == "golf/",
            "no-onestore-https": not any(is_onestore_web(u) for u in seen),
            "no-errors": not errors,
        }
    }
    ctx.close()
    b.close()
    return out


def run_kakao_ios(p):
    b = p.chromium.launch(executable_path=CHROME, args=ARGS, timeout=30000)
    ctx, pg, errors, reqs = new_page(b, viewport={"width": 390, "height": 844}, device_scale_factor=2,
                                     is_mobile=True, has_touch=True, user_agent=IOS_KAKAO_UA)
    seen = []
    pg.on("request", lambda r: seen.append(r.url))
    pg.goto(HUB, wait_until="load")
    pg.wait_for_timeout(400)
    r = pg.evaluate(REPORT_JS)
    pg.locator('.card a[data-store="golf"]').click()
    pg.wait_for_timeout(500)
    st = pg.evaluate(SHEET_JS)
    out = {
        "errors": list(errors),
        "checks": {
            "bar-visible": r["inappBar"]["visible"] is True,
            "bar-href-decodes": dec_kakao(r["inappBar"]["href"]) == HUB,
            "overflowX-0": r["overflowX"] == 0,
            "no-intent": not any(u.startswith("intent://") for u in seen),
            "sheet-open": st["layerHidden"] is False,
            "note-hidden-ios": st["noteVisible"] is False and st["noteHidden"] is True,
            "escape-visible": st["escapeVisible"] is True and st["isKakaoClass"] is True,
            "escape-href-decodes": dec_kakao(st["escapeHref"]) == HUB,
            "msg-ios": "아이폰" in st["msg"],
            "web-secondary": st["webVisible"] is True and st["webBg"] == "rgba(255, 255, 255, 0.06)",
            "no-errors": not errors,
        }
    }
    ctx.close()
    b.close()
    return out


def img_diff(a, b):
    from PIL import Image, ImageChops
    ia, ib = Image.open(a).convert("RGB"), Image.open(b).convert("RGB")
    if ia.size != ib.size:
        return f"size {ia.size} != {ib.size}"
    bbox = ImageChops.difference(ia, ib).getbbox()
    return "identical" if bbox is None else f"diff bbox={bbox}"


def main():
    serve()
    with sync_playwright() as p:
        rep = {
            "m390": run_viewport(p, 390, 844, "piggmong-games-hub-normal-390.png",
                                 "piggmong-games-hub-normal-sheet-390.png", True),
            "m360": run_viewport(p, 360, 780, "piggmong-games-hub-normal-360.png",
                                 "piggmong-games-hub-normal-sheet-360.png", True),
            "pc": run_viewport(p, 1280, 900, "piggmong-games-hub-normal-pc.png",
                               "piggmong-games-hub-normal-sheet-pc.png", False),
            "kakao390": run_kakao_android(p, 390, 844, "piggmong-games-hub-kakao-390.png",
                                          "piggmong-games-hub-kakao-sheet-390.png"),
            "kakao360": run_kakao_android(p, 360, 780, "piggmong-games-hub-kakao-360.png",
                                          "piggmong-games-hub-kakao-sheet-360.png"),
            "androidChrome": run_android_chrome(p),
            "kakaoIos": run_kakao_ios(p),
            "inapp": {
                "instagram": run_other_inapp(p, "instagram", IG_ANDROID_UA),
                "naver": run_other_inapp(p, "naver", NAVER_ANDROID_UA),
                "facebook": run_other_inapp(p, "facebook", FB_ANDROID_UA),
                "tiktok": run_other_inapp(p, "tiktok", TT_ANDROID_UA),
            },
        }
    # v5 와 픽셀 비교(일반 화면은 100% 동일해야 한다)
    pairs = [
        ("normal-390", "piggmong-games-hub-normal-390.png", "piggmong-games-hub-logos-390.png"),
        ("normal-360", "piggmong-games-hub-normal-360.png", "piggmong-games-hub-logos-360.png"),
        ("normal-pc", "piggmong-games-hub-normal-pc.png", "piggmong-games-hub-logos-pc.png"),
        ("normal-sheet-pc", "piggmong-games-hub-normal-sheet-pc.png", "piggmong-games-hub-logos-sheet-pc.png"),
    ]
    rep["pixelVsV5"] = {}
    for name, new, old in pairs:
        pa, pb = os.path.join(OUT, new), os.path.join(OUT, old)
        if os.path.exists(pa) and os.path.exists(pb):
            rep["pixelVsV5"][name] = img_diff(pa, pb)
        else:
            rep["pixelVsV5"][name] = "missing-old-or-new"
    path = os.path.join(WS, "browser", "piggmong-games-hub-v6-qa.json")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(rep, f, ensure_ascii=False, indent=1)

    ok = True
    for k in ("m390", "m360", "pc"):
        r = rep[k]
        bad = [n for n, v in r["checks"].items() if not v]
        if r["errors"]:
            bad.append(f"errors={r['errors']}")
        if r["externalRequests"]:
            bad.append(f"external={r['externalRequests'][:3]}")
        if k == "pc":
            if not r.get("sheetOk"):
                bad.append(f"sheet={r.get('sheet')}")
            if not r.get("sheetClosed"):
                bad.append("sheetClosed")
            if "/golf/" not in r.get("sheetWebNav", ""):
                bad.append("sheetWebNav")
        print(f"[{k}] {'PASS' if not bad else 'FAIL ' + str(bad)}  ({len(r['checks'])} checks) scrollH={r['scrollH']}")
        ok = ok and not bad
    for k in ("kakao390", "kakao360"):
        r = rep[k]
        bad = [n for n, v in r["checks"].items() if not v]
        if r["errors"]:
            bad.append(f"errors={r['errors']}")
        print(f"[{k}] {'PASS' if not bad else 'FAIL ' + str(bad)}  ({len(r['checks'])} checks) "
              f"bar={r['inappBar']['rect']} href={r['inappBar']['href'][:78]}…")
        ok = ok and not bad
    for k in ("androidChrome", "kakaoIos"):
        r = rep[k]
        bad = [n for n, v in r["checks"].items() if not v]
        if r["errors"]:
            bad.append(f"errors={r['errors']}")
        print(f"[{k}] {'PASS' if not bad else 'FAIL ' + str(bad)}  ({len(r['checks'])} checks)")
        ok = ok and not bad
    for k, r in rep["inapp"].items():
        bad = [n for n, v in r["checks"].items() if not v]
        if r["errors"]:
            bad.append(f"errors={r['errors']}")
        print(f"[inapp:{k}] {'PASS' if not bad else 'FAIL ' + str(bad)}  ({len(r['checks'])} checks)")
        ok = ok and not bad
    print("[pixelVsV5]", rep["pixelVsV5"])
    print("JSON:", path)
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
