#!/usr/bin/env python3
"""피그몽 게임즈 허브 v7 (카드 순서 최신순 재배치) 로컬 QA — Playwright.

- 카드 4종 DOM 순서가 최신순인지: 인생 2회차 → 딱 맞게 정리해! → 망하면 또 오픈함 → OB 나면 또 환생함
  (data-store 순서 life → tidy → cafe → golf, 좌표 기준으로도 위→아래 / PC 2열 좌상→우상→좌하→우하)
- 카드 내용·링크·원스토어 '1' 배지 SVG·채널 바·카톡 탈출 바·시트·JS 핸들러(v6 동작) 그대로 유지
- 390×844·360×780·1280×900: overflowX 0 · 콘솔 에러 0
- 스크린샷: downloads/piggmong-games-hub-v7-390.png · -360.png · -pc.png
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
WANT_ORDER = ["life", "tidy", "cafe", "golf"]          # 최신순
YT = "https://www.youtube.com/@piggmong_games"
TT = "https://www.tiktok.com/@pigmongames"
INAPP_NOTE = "카톡·인스타 안에선 우하단 ⋮ → 다른 브라우저로 열기를 누르면 원스토어 앱이 바로 열려요!"
KAKAO_PREFIX = "kakaotalk://web/openExternal?url="
KAKAO_ANDROID_UA = ("Mozilla/5.0 (Linux; Android 14; SM-S911N; wv) AppleWebKit/537.36 "
                    "(KHTML, like Gecko) Version/4.0 Chrome/131.0.0.0 Mobile Safari/537.36 KAKAOTALK 10.5.0")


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
    const thumb = card.querySelector('img.thumb');
    return {
      title: card.querySelector('h2').innerText.trim(),
      sub: card.querySelector('.sub').innerText.trim(),
      thumb: thumb ? thumb.getAttribute('src') : null,
      rect: rect(card), buttons: btns,
      descLen: card.querySelector('.desc').innerText.trim().length,
      chips: Array.from(card.querySelectorAll('.chip')).map(c => c.innerText.trim())
    };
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
  const bar = document.getElementById('inappBar');
  const barLink = document.getElementById('inappGo');
  const barTxt = bar.querySelector('.inapp-txt');
  return {
    cards, channels: chs, navRect: nav ? rect(nav) : null,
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
    escapeVisible: isVis(esc), escapeHref: esc.getAttribute('href'),
    webVisible: isVis(web), webHref: web.getAttribute('href'),
    sheetScrollW: sheet.scrollWidth, sheetClientW: sheet.clientWidth,
    icoOne: ico.classList.contains('one'), icoRect: [Math.round(ir.width), Math.round(ir.height)],
    icoRectFill: ico.querySelector('rect')?.getAttribute('fill'),
    activeInSheet: sheet.contains(document.activeElement)
  };
}"""


def dec_kakao(href):
    if not href or not href.startswith(KAKAO_PREFIX):
        return None
    return urllib.parse.unquote(href[len(KAKAO_PREFIX):])


def order_checks(r):
    """카드 순서·내용·버튼 무결성 공통 검사."""
    cards = r["cards"]
    checks = []
    checks.append(("overflowX-0", r["overflowX"] == 0))
    checks.append(("cards-4", len(cards) == 4))
    titles = [c["title"] for c in cards]
    stores = [c["buttons"][0]["dataStore"] for c in cards if c["buttons"]]
    checks.append(("order-titles-newest-first", titles == [EXPECT[k]["title"] for k in WANT_ORDER]))
    checks.append(("order-data-store", stores == WANT_ORDER))
    # 시각적 위→아래 순서: 카드 top 좌표가 순서대로 (같은 줄이면 x 순)
    pos = [c["rect"] for c in cards]
    checks.append(("order-top-left-to-bottom-right", all(
        (pos[i][1], pos[i][0]) < (pos[i + 1][1], pos[i + 1][0]) if pos[i][1] != pos[i + 1][1]
        else (pos[i][0] < pos[i + 1][0]) for i in range(3))))
    for c in cards:
        key = c["buttons"][0]["dataStore"] if c["buttons"] else None
        exp = EXPECT.get(key)
        if not exp:
            checks.append((f"unknown-card-{c['title']}", False)); continue
        store, web = c["buttons"][0], c["buttons"][1]
        s = store["svg"]
        checks += [
            (f"{key}-title", c["title"] == exp["title"]),
            (f"{key}-sub", bool(c["sub"])),
            (f"{key}-desc", c["descLen"] > 20),
            (f"{key}-chips-3", len(c["chips"]) == 3),
            (f"{key}-thumb", c["thumb"] == f"{key}/icon-512.png"),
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
            ("yt-no-clip", (not yt["clipped"]) and (not yt["textClip"])),
            ("tt-text", tt["text"] == "틱톡"),
            ("tt-href", tt["href"] == TT),
            ("tt-newtab", tt["target"] == "_blank" and "noopener" in (tt["rel"] or "")),
            ("tt-icon", bool(tt["svg"]) and "#fff" in tt["svg"]["paths"] and len(tt["svg"]["paths"]) == 3),
            ("tt-no-clip", not tt["clipped"]),
            ("one-row", abs(yt["rect"][1] - tt["rect"][1]) <= 1 and abs(yt["rect"][3] - tt["rect"][3]) <= 1),
            ("channels-above-cards", r["navRect"][1] < cards[0]["rect"][1]),
        ]
    return checks


def run_viewport(p, vw, vh, shot, mobile):
    b = p.chromium.launch(executable_path=CHROME, args=ARGS, timeout=30000)
    ctx, pg, errors, reqs = new_page(b, viewport={"width": vw, "height": vh}, device_scale_factor=2,
                                     is_mobile=mobile, has_touch=mobile)
    rep = {"viewport": [vw, vh]}
    pg.goto(HUB, wait_until="load")
    pg.wait_for_timeout(450)
    r = pg.evaluate(REPORT_JS)
    rep.update(r)
    bar = r["inappBar"]
    checks = order_checks(r)
    checks.append(("bar-hidden", (bar["visible"] is False) and bar["hiddenAttr"] is True))
    checks.append(("bar-display-none", pg.evaluate("() => getComputedStyle(document.getElementById('inappBar')).display") == "none"))
    checks.append(("console-errors-0", not errors))
    rep["checks"] = dict(checks)
    pg.screenshot(path=os.path.join(OUT, shot), full_page=True)

    if not mobile:
        # PC: 맨 위 카드(인생 2회차)의 원스토어 버튼 → 안내 시트(웹에서 바로 하기 href=life/) → 닫기 → 웹 이동
        pg.locator('.card a[data-store="life"]').click()
        pg.wait_for_timeout(350)
        sheet = pg.evaluate(SHEET_JS)
        rep["sheet"] = sheet
        rep["sheetOk"] = (
            sheet["layerHidden"] is False and sheet["title"] == "원스토어에서 열기"
            and sheet["icoOne"] and sheet["icoRect"] == [30, 30] and sheet["icoRectFill"] == "#070325"
            and sheet["webHref"] == "life/" and sheet["webVisible"] and sheet["noteHidden"] is True
            and sheet["noteVisible"] is False and sheet["escapeVisible"] is False
            and sheet["isKakaoClass"] is False and sheet["activeInSheet"] is True
            and sheet["sheetScrollW"] <= sheet["sheetClientW"] + 1
        )
        pg.keyboard.press("Escape")
        pg.wait_for_timeout(120)
        rep["sheetClosed"] = pg.evaluate("() => document.getElementById('storeLayer').hidden")
        # 맨 아래 카드(OB 나면 또 환생함)의 시트도 여전히 golf/ 를 가리킨다
        pg.locator('.card a[data-store="golf"]').click()
        pg.wait_for_timeout(250)
        rep["golfSheetWebHref"] = pg.evaluate("() => document.getElementById('storeWeb').getAttribute('href')")
        pg.locator("#storeWeb").click()
        pg.wait_for_load_state("load")
        pg.wait_for_timeout(250)
        rep["sheetWebNav"] = pg.url
    rep["errors"] = list(errors)
    rep["allConsoleErrors"] = list(errors)
    rep["externalRequests"] = list(reqs)
    ctx.close()
    b.close()
    return rep


def run_kakao_android(p, vw=390, vh=844, shot="piggmong-games-hub-v7-kakao-390.png"):
    """카톡 안드로이드 UA: 탈출 바·인앱 안내 시트 유지 + 카드 순서 최신순."""
    b = p.chromium.launch(executable_path=CHROME, args=ARGS, timeout=30000)
    ctx, pg, errors, reqs = new_page(b, viewport={"width": vw, "height": vh}, device_scale_factor=2,
                                     is_mobile=True, has_touch=True, user_agent=KAKAO_ANDROID_UA)
    rep = {"viewport": [vw, vh]}
    pg.goto(HUB, wait_until="load")
    pg.wait_for_timeout(450)
    r = pg.evaluate(REPORT_JS)
    rep.update(r)
    bar = r["inappBar"]
    checks = order_checks(r)
    checks += [
        ("bar-visible", bar["visible"] is True and bar["hiddenAttr"] is False),
        ("bar-text", bar["text"].startswith("카톡 안에서 보고 있어요")),
        ("bar-href-decodes-to-hub", dec_kakao(bar["href"]) == HUB),
        ("bar-no-clip", (not bar["clipped"]) and (not bar["textClip"]) and (not bar["linkClipped"])),
        ("bar-above-cards", bar["rect"][1] < r["cards"][0]["rect"][1]),
        ("console-errors-0", not errors),
    ]
    rep["checks"] = dict(checks)
    pg.screenshot(path=os.path.join(OUT, shot), full_page=True)
    all_errors = list(errors)

    # 맨 위(인생 2회차) · 맨 아래(골프) 카드: intent + 폴백 + 카톡 안내 시트
    intents = {}
    for key in ("life", "golf"):
        exp = EXPECT[key]
        p2 = ctx.new_page()
        e2, f2 = [], []
        p2.on("console", lambda m: e2.append(m.text) if m.type == "error" else None)
        p2.on("pageerror", lambda e: e2.append("pageerror: " + str(e)))
        cdp2 = ctx.new_cdp_session(p2)
        cdp2.send("Page.enable")
        cdp2.on("Page.frameRequestedNavigation", lambda e: f2.append(e.get("url", ""))
                if e.get("url", "").startswith("intent://") else None)
        p2.goto(HUB, wait_until="load")
        p2.wait_for_timeout(450)
        p2.locator(f'.card a[data-store="{key}"]').click()
        p2.wait_for_timeout(1700)
        want = f"intent://onesto.re/oneplay/{exp['pid']}#Intent;scheme=https;package=com.skt.skaf.A000Z00040;S.browser_fallback_url="
        hit = next((u for u in f2 if u.startswith(want)), None)
        fb = urllib.parse.unquote(hit.split("S.browser_fallback_url=", 1)[1].rsplit(";end", 1)[0]) if hit else None
        st = p2.evaluate(SHEET_JS)
        intents[key] = {"intent": hit, "fallback": fb, "sheet": st}
        checks += [
            (f"{key}-intent", hit is not None),
            (f"{key}-fallback-hub-ones", fb == f"{HUB}?ones={key}"),
            (f"{key}-sheet-open", st["layerHidden"] is False),
            (f"{key}-msg-kakao", st["msg"] == "카톡 안에선 원스토어 앱이 바로 안 열릴 수 있어요."),
            (f"{key}-note-exact", st["noteVisible"] is True and st["note"] == INAPP_NOTE),
            (f"{key}-escape-visible", st["escapeVisible"] is True and st["isKakaoClass"] is True),
            (f"{key}-escape-href-decodes", dec_kakao(st["escapeHref"]) == HUB),
            (f"{key}-web-href", st["webHref"] == exp["web"] and st["webVisible"] is True),
            (f"{key}-no-console-errors", not e2),
        ]
        all_errors += e2
        cdp2.detach()
        p2.close()
    rep["intents"] = intents
    rep["errors"] = all_errors
    ctx.close()
    b.close()
    return rep


def run_fallback(p):
    """?ones=tidy 폴백 진입 → 주소 정리 + 시트 자동 표시(웹에서 바로 하기 href=tidy/)."""
    b = p.chromium.launch(executable_path=CHROME, args=ARGS, timeout=30000)
    ctx, pg, errors, reqs = new_page(b, viewport={"width": 390, "height": 844}, device_scale_factor=2,
                                     is_mobile=True, has_touch=True)
    pg.goto(HUB + "?ones=tidy", wait_until="load")
    pg.wait_for_timeout(300)
    st = pg.evaluate(SHEET_JS)
    r = pg.evaluate(REPORT_JS)
    out = {
        "url": pg.url, "sheet": st,
        "checks": {
            "fallback-url-clean": pg.url == HUB,
            "fallback-sheet-open": st["layerHidden"] is False,
            "fallback-web-href": st["webHref"] == "tidy/" and st["webVisible"] is True,
            "fallback-order-intact": [c["title"] for c in r["cards"]] == [EXPECT[k]["title"] for k in WANT_ORDER],
            "fallback-no-errors": not errors,
        },
        "errors": list(errors),
    }
    ctx.close()
    b.close()
    return out


def main():
    serve()
    with sync_playwright() as p:
        rep = {
            "m390": run_viewport(p, 390, 844, "piggmong-games-hub-v7-390.png", True),
            "m360": run_viewport(p, 360, 780, "piggmong-games-hub-v7-360.png", True),
            "pc": run_viewport(p, 1280, 900, "piggmong-games-hub-v7-pc.png", False),
            "kakao390": run_kakao_android(p),
            "fallback": run_fallback(p),
        }
    path = os.path.join(WS, "browser", "piggmong-games-hub-v7-qa.json")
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
            if r.get("golfSheetWebHref") != "golf/":
                bad.append(f"golfSheetWebHref={r.get('golfSheetWebHref')}")
            if "/golf/" not in r.get("sheetWebNav", ""):
                bad.append("sheetWebNav")
        print(f"[{k}] {'PASS' if not bad else 'FAIL ' + str(bad)}  ({len(r['checks'])} checks) "
              f"order={[c['title'] for c in r['cards']]} overflowX={r['overflowX']} scrollH={r['scrollH']}")
        ok = ok and not bad
    r = rep["kakao390"]
    bad = [n for n, v in r["checks"].items() if not v]
    if r["errors"]:
        bad.append(f"errors={r['errors']}")
    print(f"[kakao390] {'PASS' if not bad else 'FAIL ' + str(bad)}  ({len(r['checks'])} checks) order={[c['title'] for c in r['cards']]}")
    ok = ok and not bad
    r = rep["fallback"]
    bad = [n for n, v in r["checks"].items() if not v]
    print(f"[fallback] {'PASS' if not bad else 'FAIL ' + str(bad)}  ({len(r['checks'])} checks)")
    ok = ok and not bad
    print("JSON:", path)
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
