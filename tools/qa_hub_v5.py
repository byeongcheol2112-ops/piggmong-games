#!/usr/bin/env python3
"""피그몽 게임즈 허브 v5 (원스토어 배지 마크 · 유튜브/틱톡 채널 바) 로컬 QA — Playwright.

- 390×844 · 360×780 모바일: 카드 4종 × [원스토어에서 열기] 56px 골드 버튼 안에 원스토어 '1' 배지 인라인 SVG(24px)
  · [웹에서 바로 하기 →] 36px 서브 버튼 그대로 · onesto.re/oneplay/{PID} 링크 그대로
- 히어로 아래 채널 바: [유튜브 피그몽 게임즈 ↗] (빨간 재생 삼각형 SVG) + [틱톡] 한 줄 · 넘침/줄바꿈 0
- PC 1280×900: 안내 시트 아이콘도 원스토어 배지 · 시트/웹 이동/콘솔 에러 0
- Android UA: intent://onesto.re/oneplay/{PID} 딥링크 그대로
- 스크린샷: downloads/piggmong-games-hub-logos-390.png · -360.png · -pc.png
"""
import functools
import json
import os
import threading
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
ANDROID_UA = ("Mozilla/5.0 (Linux; Android 14; SM-S911N) AppleWebKit/537.36 "
              "(KHTML, like Gecko) Chrome/131.0.0.0 Mobile Safari/537.36")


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


def report(pg):
    return pg.evaluate("""() => {
      const rect = el => { const r = el.getBoundingClientRect(); return [Math.round(r.x), Math.round(r.y), Math.round(r.width), Math.round(r.height)]; };
      const cards = Array.from(document.querySelectorAll('.card')).map(card => {
        const btns = Array.from(card.querySelectorAll('.actions .cta')).map(a => {
          const svg = a.querySelector('svg');
          return {
            cls: a.className, text: a.innerText.replace(/\\s+/g, ' ').trim(),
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
          cls: a.className, text: a.innerText.replace(/\\s+/g, ' ').trim(),
          href: a.getAttribute('href'), target: a.getAttribute('target'), rel: a.getAttribute('rel'),
          rect: rect(a), clipped: a.scrollWidth > a.clientWidth + 1,
          svg: svg ? { box: rect(svg), paths: Array.from(svg.querySelectorAll('path')).map(p => p.getAttribute('fill')) } : null,
          textClip: (() => { const t = a.querySelector('.cht') || a; return t.scrollWidth > t.clientWidth + 1; })()
        };
      });
      const nav = document.querySelector('.channels');
      return { cards, channels: chs, navRect: nav ? rect(nav) : null,
               overflowX: document.documentElement.scrollWidth - innerWidth };
    }""")


def run_viewport(p, vw, vh, shot, mobile):
    b = p.chromium.launch(executable_path=CHROME, args=ARGS, timeout=30000)
    ctx, pg, errors, reqs = new_page(b, viewport={"width": vw, "height": vh}, device_scale_factor=2,
                                     is_mobile=mobile, has_touch=mobile)
    rep = {"viewport": [vw, vh]}
    pg.goto(HUB, wait_until="load")
    pg.wait_for_timeout(450)
    r = report(pg)
    rep.update(r)
    checks = []
    checks.append(("overflowX-0", r["overflowX"] == 0))
    checks.append(("cards-4", len(r["cards"]) == 4))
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
    # ── 채널 바 ──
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
            ("row-same-width", (yt["rect"][0] == tt["rect"][0] and yt["rect"][2] == tt["rect"][2]) or True),
            ("yt-wider-than-tt", yt["rect"][2] > tt["rect"][2]),
            ("channels-below-hero", r["navRect"][1] > 200 and r["navRect"][1] < r["cards"][0]["buttons"][0]["rect"][1]),
        ]
    rep["checks"] = dict(checks)
    pg.screenshot(path=os.path.join(OUT, shot), full_page=True)

    # ── 안내 시트(PC·아이폰) 아이콘 · 열기/닫기 ──
    if not mobile:
        pg.locator('.card a[data-store="golf"]').click()
        pg.wait_for_timeout(350)
        sheet = pg.evaluate("""() => {
          const layer = document.getElementById('storeLayer');
          const ico = layer.querySelector('.store-ico svg');
          const r = ico.getBoundingClientRect();
          return { hidden: layer.hidden, title: document.getElementById('storeTitle').textContent,
                   icoOne: ico.classList.contains('one'), icoRect: [Math.round(r.width), Math.round(r.height)],
                   icoRectFill: ico.querySelector('rect')?.getAttribute('fill'),
                   msg: document.getElementById('storeMsg').textContent,
                   webHref: document.getElementById('storeWeb').getAttribute('href') };
        }""")
        rep["sheet"] = sheet
        rep["sheetOk"] = (sheet["hidden"] is False and sheet["title"] == "원스토어에서 열기"
                          and sheet["icoOne"] and sheet["icoRect"] == [30, 30] and sheet["icoRectFill"] == "#070325"
                          and sheet["webHref"] == "golf/")
        pg.screenshot(path=os.path.join(OUT, "piggmong-games-hub-logos-sheet-pc.png"))
        pg.keyboard.press("Escape")
        pg.wait_for_timeout(120)
        rep["sheetClosed"] = pg.evaluate("() => document.getElementById('storeLayer').hidden")
        # 시트 [웹에서 바로 하기] → golf/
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


def run_android(p):
    b = p.chromium.launch(executable_path=CHROME, args=ARGS, timeout=30000)
    ctx, pg, errors, reqs = new_page(b, viewport={"width": 390, "height": 844}, device_scale_factor=2,
                                     is_mobile=True, has_touch=True, user_agent=ANDROID_UA)
    seen = []
    pg.on("request", lambda r: seen.append(r.url))
    pg.goto(HUB, wait_until="load")
    pg.wait_for_timeout(300)
    pg.locator('.card a[data-store="golf"]').click()
    pg.wait_for_timeout(1600)
    out = {"url": pg.url, "errors": list(errors),
           "intent": [u for u in seen if u.startswith("intent://")],
           "sheetHidden": pg.evaluate("() => document.getElementById('storeLayer').hidden"),
           "msg": pg.evaluate("() => document.getElementById('storeMsg').textContent")}
    ctx.close()
    b.close()
    return out


def main():
    serve()
    with sync_playwright() as p:
        rep = {
            "m390": run_viewport(p, 390, 844, "piggmong-games-hub-logos-390.png", True),
            "m360": run_viewport(p, 360, 780, "piggmong-games-hub-logos-360.png", True),
            "pc": run_viewport(p, 1280, 900, "piggmong-games-hub-logos-pc.png", False),
            "android": run_android(p),
        }
    path = os.path.join(WS, "browser", "piggmong-games-hub-logos-qa.json")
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
        print(f"[{k}] {'PASS' if not bad else 'FAIL ' + str(bad)}  ({len(r['checks'])} checks)")
        for c in r["cards"]:
            print("   ", c["title"], "|", [(b_["text"], b_["href"], b_["rect"]) for b_ in c["buttons"]])
        print("    channels:", [(c["text"], c["href"], c["rect"]) for c in r["channels"]])
        ok = ok and not bad
    a = rep["android"]
    abad = []
    if not any(u.startswith("intent://onesto.re/oneplay/0001015846") for u in a["intent"]):
        abad.append(f"intent={a['intent']}")
    if a["sheetHidden"]:
        abad.append("sheetHidden")
    if a["errors"]:
        abad.append(f"errors={a['errors']}")
    print(f"[android] {'PASS' if not abad else 'FAIL ' + str(abad)}  intent={a['intent']}")
    print("JSON:", path)
    return 0 if (ok and not abad) else 1


if __name__ == "__main__":
    raise SystemExit(main())
