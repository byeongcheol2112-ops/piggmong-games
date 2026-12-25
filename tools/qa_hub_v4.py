#!/usr/bin/env python3
"""피그몽 게임즈 허브 v4 (4호 「인생 2회차 — 이번 생엔 다르게」 카드 추가) 로컬 QA — Playwright.

- 390×844 모바일 · 1280×900 PC: 카드 4종 × 버튼 2개 — 원스토어 메인 CTA(56px·금색) / 웹 서브 버튼(36px·작은 테두리)
- 1~3호(golf·cafe·tidy): 기존 그대로 — 클릭 시 안내 시트(PC) · intent:// 딥링크(Android)
- 4호(life): 원스토어 판매중 → data-pending 없음 · 클릭 시 PC 안내 시트 / Android intent:// 딥링크(onesto.re/oneplay/0001016035) · [웹에서 바로 하기]는 life/ 직행
- 콘솔 에러 0 · 외부 요청 0 · 가로 넘침 0
- 스크린샷: downloads/piggmong-games-hub-v4.png (390×844 전체) · -pc.png · -sheet-*.png
"""
import functools
import json
import os
import re
import threading
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler

from playwright.sync_api import sync_playwright

LD = "/workspace/tmp/golflibs/root/usr/lib/x86_64-linux-gnu:/workspace/.lo/sysroot/usr/lib/x86_64-linux-gnu:/workspace/.lo/root/usr/lib/x86_64-linux-gnu:/workspace/tmp/chromelibs/usr/lib/x86_64-linux-gnu"
os.environ["LD_LIBRARY_PATH"] = LD
CHROME = "/workspace/.cache/ms-playwright/chromium-1259/chrome-linux64/chrome"
ARGS = ["--no-sandbox", "--disable-dev-shm-usage", "--disable-gpu"]
WS = "/workspace"
OUT = os.path.join(WS, "downloads")
PORT = 8796
HUB = f"http://127.0.0.1:{PORT}/work/piggmong-games/index.html"

EXPECT = {
    "golf": {"title": "OB 나면 또 환생함", "pid": "0001015846", "web": "golf/"},
    "cafe": {"title": "망하면 또 오픈함", "pid": "0001015847", "web": "cafe/"},
    "tidy": {"title": "딱 맞게 정리해!", "pid": "0001016001", "web": "tidy/"},
    "life": {"title": "인생 2회차 — 이번 생엔 다르게", "pid": "0001016035", "web": "life/", "pending": False},
}
MSG_ANDROID = "원스토어 앱이 열리지 않았다면 아래 [웹에서 바로 하기]로 바로 플레이하세요!"
SUB_ANDROID = "원스토어 앱이 없다면 Play 스토어에서 ‘원스토어’를 설치하거나, 앱 검색창에 ‘{title}’을 검색해 보세요."
MSG_PC = "PC·아이폰에서는 원스토어 앱을 열 수 없어요. 아래 [웹에서 바로 하기]로 바로 플레이하세요!"
SUB_PC = "안드로이드 휴대폰에서는 [원스토어에서 열기]를 누르면 ‘{title}’ 원스토어 페이지로 바로 이동해요!"
DEEP = "https://onesto.re/oneplay/{pid}"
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


def card_report(pg):
    return pg.evaluate("""() => Array.from(document.querySelectorAll('.card')).map(card => {
      const btns = Array.from(card.querySelectorAll('.actions .cta')).map(a => {
        const r = a.getBoundingClientRect(), cs = getComputedStyle(a);
        return {
          cls: a.className, text: a.innerText.replace(/\\s+/g, ' ').trim(),
          href: a.getAttribute('href'), dataStore: a.getAttribute('data-store'), dataPid: a.getAttribute('data-pid'), dataPending: a.getAttribute('data-pending'),
          bg: cs.backgroundImage !== 'none' ? 'gradient' : cs.backgroundColor,
          fontSize: Math.round(parseFloat(cs.fontSize) * 10) / 10,
          rect: [Math.round(r.x), Math.round(r.y), Math.round(r.width), Math.round(r.height)],
          clipped: a.scrollWidth > a.clientWidth + 1,
          visible: r.width > 0 && r.height > 0
        };
      });
      return {
        title: card.querySelector('h2').innerText.trim(),
        badge: card.querySelector('.badge')?.innerText.trim(),
        buttons: btns
      };
    })""")


def sheet_state(pg):
    return pg.evaluate("""() => {
      const layer = document.getElementById('storeLayer');
      const sheet = layer.querySelector('.store-sheet');
      const r = sheet.getBoundingClientRect();
      return {
        hidden: layer.hidden,
        msg: document.getElementById('storeMsg').textContent,
        sub: document.getElementById('storeSub').textContent,
        webHref: document.getElementById('storeWeb').getAttribute('href'),
        webText: document.getElementById('storeWeb').innerText.replace(/\\s+/g, ' ').trim(),
        focus: document.activeElement && (document.activeElement.id || document.activeElement.className),
        sheetRect: [Math.round(r.x), Math.round(r.y), Math.round(r.width), Math.round(r.height)],
        inViewport: r.left >= 0 && r.right <= innerWidth + 0.5 && r.bottom <= innerHeight + 0.5
      };
    }""")


def run_viewport(p, name, vw, vh, dsf, mobile, shot):
    b = p.chromium.launch(executable_path=CHROME, args=ARGS, timeout=30000)
    ctx, pg, errors, reqs = new_page(b, viewport={"width": vw, "height": vh}, device_scale_factor=dsf,
                                     is_mobile=mobile, has_touch=mobile)
    rep = {"view": name, "viewport": [vw, vh]}
    pg.goto(HUB, wait_until="load")
    pg.wait_for_timeout(500)
    cards = card_report(pg)
    rep["cards"] = cards
    checks = []
    for key, exp in EXPECT.items():
        card = next(c for c in cards if c["title"] == exp["title"])
        store, web = card["buttons"][0], card["buttons"][1]
        checks += [
            ("dual-buttons", len(card["buttons"]) == 2),
            (f"{key}-store-text", store["text"] == "원스토어에서 열기"),
            (f"{key}-store-href", store["href"] == DEEP.format(pid=exp["pid"])),
            (f"{key}-store-pid", store["dataPid"] == exp["pid"]),
            (f"{key}-store-gradient", store["bg"] == "gradient"),
            (f"{key}-store-56", store["rect"][3] == 56),
            (f"{key}-store-font17", store["fontSize"] == 17),
            (f"{key}-web-text", web["text"].startswith("웹에서 바로 하기")),
            (f"{key}-web-href", web["href"] == exp["web"]),
            (f"{key}-web-36", web["rect"][3] == 36),
            (f"{key}-web-font13", web["fontSize"] == 13),
            (f"{key}-store-bigger", store["rect"][3] > web["rect"][3] and store["rect"][2] > web["rect"][2]),
            (f"{key}-no-clip", (not store["clipped"]) and (not web["clipped"])),
            (f"{key}-pending-flag", (store["dataPending"] == "true") == bool(exp.get("pending"))),
        ]
    rep["checks"] = dict(checks)
    rep["overflowX"] = pg.evaluate("() => document.documentElement.scrollWidth - innerWidth")
    pg.screenshot(path=os.path.join(OUT, shot), full_page=True)

    # ── [원스토어에서 열기] → 안내 시트 표시 (4종 모두 판매중: 일반 시트) ──
    flows = {}
    for key, exp in EXPECT.items():
        pg.locator(f'.card a[data-store="{key}"]').click()
        pg.wait_for_timeout(320)
        st = sheet_state(pg)
        flows[key] = st
        if key == "golf":
            pg.screenshot(path=os.path.join(OUT, f"piggmong-games-hub-v4-sheet-{name}.png"))
        if key == "life":
            pg.screenshot(path=os.path.join(OUT, f"piggmong-games-hub-v4-sheet-life-{name}.png"))
        # 닫기: backdrop 클릭
        pg.locator(".store-veil").click(position={"x": 10, "y": 10})
        pg.wait_for_timeout(120)
        flows[key]["closedByVeil"] = sheet_state(pg)["hidden"]
    rep["sheetFlows"] = flows
    rep["sheetChecks"] = {
        "golf-immediate": flows["golf"]["hidden"] is False,
        "pc-msg": all(v["msg"] == MSG_PC for k, v in flows.items()),
        "pc-sub": all(v["sub"] == SUB_PC.format(title=EXPECT[k]["title"]) for k, v in flows.items()),
        "life-pc-msg": flows["life"]["msg"] == MSG_PC and flows["life"]["sub"] == SUB_PC.format(title=EXPECT["life"]["title"]),
        "golf-webHref": flows["golf"]["webHref"] == "golf/",
        "cafe-webHref": flows["cafe"]["webHref"] == "cafe/",
        "tidy-webHref": flows["tidy"]["webHref"] == "tidy/",
        "life-webHref": flows["life"]["webHref"] == "life/",
        "sheet-in-viewport": all(v["inViewport"] for v in flows.values()),
        "closed-by-veil": all(v["closedByVeil"] for v in flows.values()),
    }
    # ESC 닫기 · 포커스 복귀 · 닫기 버튼
    pg.locator('.card a[data-store="cafe"]').click()
    pg.wait_for_timeout(150)
    pg.keyboard.press("Escape")
    pg.wait_for_timeout(100)
    rep["escClosed"] = sheet_state(pg)["hidden"]
    pg.locator('.card a[data-store="tidy"]').click()
    pg.wait_for_timeout(150)
    pg.locator(".store-close").click()
    pg.wait_for_timeout(100)
    rep["closeBtnClosed"] = sheet_state(pg)["hidden"]
    rep["errors"] = list(errors)
    rep["externalRequests"] = list(reqs)

    # 시트의 [웹에서 바로 하기] → 골프 페이지 이동 확인
    pg.locator('.card a[data-store="golf"]').click()
    pg.wait_for_timeout(150)
    pg.locator("#storeWeb").click()
    pg.wait_for_load_state("load")
    pg.wait_for_timeout(300)
    rep["sheetWebNav"] = {"url": pg.url, "title": pg.title()}

    # 카드의 [웹에서 바로 하기] → 카페 페이지 이동 확인
    pg.goto(HUB, wait_until="load")
    pg.locator('a.cta.web[href="cafe/"]').click()
    pg.wait_for_load_state("load")
    pg.wait_for_timeout(300)
    rep["webBtnNav"] = {"url": pg.url, "title": pg.title()}
    # 4호 life [웹에서 바로 하기] → /life/ 이동 확인
    pg.goto(HUB, wait_until="load")
    pg.locator('a.cta.web[href="life/"]').click()
    pg.wait_for_load_state("load")
    pg.wait_for_timeout(400)
    rep["lifeWebNav"] = {"url": pg.url, "title": pg.title()}
    ctx.close()
    b.close()
    return rep


def run_android(p):
    b = p.chromium.launch(executable_path=CHROME, args=ARGS, timeout=30000)
    ctx, pg, errors, reqs = new_page(b, viewport={"width": 390, "height": 844}, device_scale_factor=2,
                                     is_mobile=True, has_touch=True, user_agent=ANDROID_UA)
    out = {"view": "android-390", "ua": ANDROID_UA}
    seen = []
    pg.on("request", lambda r: seen.append(r.url))
    seen_before_fallback = len(seen)
    # 1) 폴백 복귀 주소(?ones=cafe) → 안드로이드 안내 시트 자동 표시 + 주소 정리
    pg.goto(HUB + "?ones=cafe", wait_until="load")
    pg.wait_for_timeout(400)
    st = sheet_state(pg)
    out["fallback"] = {"sheet": st, "url": pg.url,
                       "msgOk": st["msg"] == MSG_ANDROID and st["sub"] == SUB_ANDROID.format(title=EXPECT["cafe"]["title"]),
                       "webHref": st["webHref"], "hidden": st["hidden"]}
    pg.screenshot(path=os.path.join(OUT, "piggmong-games-hub-v4-sheet-android.png"))
    pg.locator(".store-close").click()
    pg.wait_for_timeout(100)

    # 2) [원스토어에서 열기] 클릭 → intent:// 딥링크 시도 후 1.1초 뒤 안내 시트
    pg.locator('.card a[data-store="golf"]').click()
    pg.wait_for_timeout(1600)
    st2 = sheet_state(pg)
    out["click"] = {"sheet": st2, "msgOk": st2["msg"] == MSG_ANDROID and st2["sub"] == SUB_ANDROID.format(title=EXPECT["golf"]["title"]),
                    "webHref": st2["webHref"], "url": pg.url,
                    "intentRequests": [u for u in seen[seen_before_fallback:] if not u.startswith(f"http://127.0.0.1:{PORT}/")]}
    out["errors"] = errors
    out["externalRequests"] = reqs
    ctx.close()

    # 3) 4호 life: 판매중 → 별도 컨텍스트에서 intent:// 딥링크(onesto.re/oneplay/0001016035) 시도 후 1.1초 뒤 안내 시트
    #    (intent:// 시도 뒤에는 같은 페이지에 신뢰 클릭이 더 안 들어가므로 골프 테스트와 컨텍스트를 분리한다)
    ctx2, pg2, errors2, reqs2 = new_page(b, viewport={"width": 390, "height": 844}, device_scale_factor=2,
                                          is_mobile=True, has_touch=True, user_agent=ANDROID_UA)
    seen2 = []
    pg2.on("request", lambda r: seen2.append(r.url))
    pg2.goto(HUB, wait_until="load")
    pg2.wait_for_timeout(300)
    pg2.locator('.card a[data-store="life"]').click()
    pg2.wait_for_timeout(1600)
    st3 = sheet_state(pg2)
    out["lifeClick"] = {"sheet": st3, "msgOk": st3["msg"] == MSG_ANDROID and st3["sub"] == SUB_ANDROID.format(title=EXPECT["life"]["title"]),
                         "webHref": st3["webHref"], "url": pg2.url,
                         "intentRequests": [u for u in seen2 if not u.startswith(f"http://127.0.0.1:{PORT}/")]}
    pg2.screenshot(path=os.path.join(OUT, "piggmong-games-hub-v4-sheet-life-android.png"))
    out["lifeErrors"] = errors2
    ctx2.close()
    b.close()
    return out


def main():
    serve()
    with sync_playwright() as p:
        rep = {
            "mobile": run_viewport(p, "mobile-390x844", 390, 844, 2, True, "piggmong-games-hub-v4.png"),
            "pc": run_viewport(p, "pc-1280x900", 1280, 900, 1, False, "piggmong-games-hub-v4-pc.png"),
            "android": run_android(p),
        }
    path = os.path.join(WS, "browser", "piggmong-games-hub-v4-qa.json")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(rep, f, ensure_ascii=False, indent=1)
    # 요약 출력
    ok = True
    for v in ("mobile", "pc"):
        r = rep[v]
        bad = [k for k, val in r["checks"].items() if not val]
        bad += [k for k, val in r["sheetChecks"].items() if not val]
        if r["overflowX"] != 0: bad.append(f"overflowX={r['overflowX']}")
        if r["errors"]: bad.append(f"errors={r['errors']}")
        if r["externalRequests"]: bad.append(f"external={r['externalRequests'][:3]}")
        if not r["escClosed"]: bad.append("esc")
        if not r["closeBtnClosed"]: bad.append("closeBtn")
        if "/golf/" not in r["sheetWebNav"]["url"]: bad.append("sheetWebNav")
        if "/cafe/" not in r["webBtnNav"]["url"]: bad.append("webBtnNav")
        if "/life/" not in r["lifeWebNav"]["url"]: bad.append("lifeWebNav")
        print(f"[{v}] {'PASS' if not bad else 'FAIL ' + str(bad)}")
        print("  nav:", r["webBtnNav"], r["sheetWebNav"])
        for c in r["cards"]:
            print("  card:", c["title"], "|", [(b["text"], b["href"], b["rect"]) for b in c["buttons"]])
        ok = ok and not bad
    a = rep["android"]
    abad = []
    if not a["fallback"]["msgOk"]: abad.append("fallback.msg")
    if a["fallback"]["hidden"]: abad.append("fallback.hidden")
    if a["fallback"]["webHref"] != "cafe/": abad.append("fallback.webHref")
    if "?ones=" in a["fallback"]["url"]: abad.append("fallback.urlNotCleaned")
    if not a["click"]["msgOk"]: abad.append("click.msg")
    if a["click"]["webHref"] != "golf/": abad.append("click.webHref")
    ir = a["click"]["intentRequests"]
    if not any(u.startswith("intent://onesto.re/oneplay/0001015846") for u in ir): abad.append(f"click.intent={ir}")
    lp = a["lifeClick"]
    if not lp["msgOk"]: abad.append("lifeClick.msg")
    if lp["webHref"] != "life/": abad.append("lifeClick.webHref")
    if not any(u.startswith("intent://onesto.re/oneplay/0001016035") for u in lp["intentRequests"]): abad.append(f"lifeClick.intent={lp['intentRequests']}")
    print(f"[android] {'PASS' if not abad else 'FAIL ' + str(abad)}")
    print("  fallback:", a["fallback"])
    print("  click:", a["click"])
    print("  lifeClick:", lp)
    print("  android console errors:", a["errors"])
    print("  android life console errors:", a.get("lifeErrors"))
    print("  JSON:", path)
    return 0 if (ok and not abad) else 1


if __name__ == "__main__":
    raise SystemExit(main())
