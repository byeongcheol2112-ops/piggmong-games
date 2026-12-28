#!/usr/bin/env python3
"""피그몽 게임즈 허브 v8 (유틸·구독 앱 「로또 주간노트」 카드 추가) 로컬 QA — Playwright.

- 게임 카드 4종은 v7 그대로: 순서(인생 2회차 → 딱 맞게 정리해! → 망하면 또 오픈함 → OB 나면 또 환생함)·내용·링크·배지·버튼 2개
- 유틸·구독 앱 섹션: 「로또 주간노트 — 로또645·연금복권720+ 주간 통계」 카드
  · 후킹 멘트 원문 그대로: "올해도 그냥 자동? 운에만 맡기던 한 해는 끝! 2027년은 데이터·통계로 고르는 로또645"
  · 원스토어 버튼 href = https://m.onestore.co.kr/v2/ko-kr/app/0001015972 (2026-12-28 검증: 원스토어 공식 상세 페이지)
  · 원스토어 '1' 배지 인라인 SVG(24px)·높이 56px·금색 그라데이션, 서브 버튼 없음(Android 앱 전용)
  · 아이콘 lotto/icon-512.png 로드 성공(naturalWidth 512)
- 390×844·360×780·1280×900: overflowX 0 · 텍스트 가로 잘림 0 · 콘솔 에러 0 · 외부 요청 0
- PC 시트 · Android Chrome intent · 카톡 Android UA · ?ones=lotto 폴백
- 스크린샷: downloads/piggmong-games-hub-v8-390.png · -360.png · -pc.png · -kakao-390.png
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
WANT_ORDER = ["life", "tidy", "cafe", "golf"]          # 게임 카드 최신순 (v7)
LOTTO = {
    "key": "lotto",
    "title": "로또 주간노트",
    "sub": "로또645·연금복권720+ 주간 통계",
    "pid": "0001015972",
    "page": "https://m.onestore.co.kr/v2/ko-kr/app/0001015972",
    "hook": "올해도 그냥 자동? 운에만 맡기던 한 해는 끝! 2027년은 데이터·통계로 고르는 로또645",
    "thumb": "lotto/icon-512.png",
    "chips": ["로또645 · 연금복권720+", "당첨 통계 · 구매 타이밍", "Android 앱 · 원스토어"],
}
YT = "https://www.youtube.com/@piggmong_games"
TT = "https://www.tiktok.com/@pigmongames"
INAPP_NOTE = "카톡·인스타 안에선 우하단 ⋮ → 다른 브라우저로 열기를 누르면 원스토어 앱이 바로 열려요!"
KAKAO_PREFIX = "kakaotalk://web/openExternal?url="
KAKAO_ANDROID_UA = ("Mozilla/5.0 (Linux; Android 14; SM-S911N; wv) AppleWebKit/537.36 "
                    "(KHTML, like Gecko) Version/4.0 Chrome/131.0.0.0 Mobile Safari/537.36 KAKAOTALK 10.5.0")
ANDROID_CHROME_UA = ("Mozilla/5.0 (Linux; Android 14; SM-F721N) AppleWebKit/537.36 "
                     "(KHTML, like Gecko) Chrome/131.0.0.0 Mobile Safari/537.36")
INTENT_APP = ("intent://common/product/0001015972?view_type=install#Intent;scheme=onestore;"
              "package=com.skt.skaf.A000Z00040;S.browser_fallback_url=")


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
  const textLines = el => {
    if (!el) return [];
    const walker = document.createTreeWalker(el, NodeFilter.SHOW_TEXT);
    const lines = [];
    let n;
    while ((n = walker.nextNode())) {
      for (let i = 0; i < n.textContent.length; i++) {
        const r = document.createRange();
        r.setStart(n, i); r.setEnd(n, i + 1);
        const b = r.getBoundingClientRect();
        if (b.width === 0 && b.height === 0) continue;
        const top = Math.round(b.top);
        let line = lines.find(l => Math.abs(l.top - top) <= 2);
        if (!line) { line = { top, text: '', left: b.left, right: b.right }; lines.push(line); }
        line.text += n.textContent[i];
        line.left = Math.min(line.left, b.left); line.right = Math.max(line.right, b.right);
      }
    }
    return lines.sort((a, b) => a.top - b.top).map(l => ({ text: l.text.trim(), w: Math.round(l.right - l.left), right: Math.round(l.right) }));
  };
  const cardInfo = (card) => {
    const btns = Array.from(card.querySelectorAll('.actions .cta')).map(a => {
      const svg = a.querySelector('svg');
      return {
        cls: a.className, text: a.innerText.replace(/\s+/g, ' ').trim(),
        href: a.getAttribute('href'), dataStore: a.getAttribute('data-store'), dataPid: a.getAttribute('data-pid'),
        target: a.getAttribute('target'), rel: a.getAttribute('rel'), display: getComputedStyle(a).display,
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
    const h2 = card.querySelector('h2'), sub = card.querySelector('.sub'), desc = card.querySelector('.desc');
    const chipsEl = card.querySelector('.chips');
    return {
      title: h2.innerText.trim(), sub: sub.innerText.trim(),
      thumb: thumb ? thumb.getAttribute('src') : null,
      thumbNatural: thumb ? [thumb.naturalWidth, thumb.naturalHeight] : null,
      thumbLoaded: thumb ? (thumb.complete && thumb.naturalWidth > 0) : false,
      rect: rect(card), buttons: btns,
      desc: desc.innerText.trim(), descLen: desc.innerText.trim().length,
      descRect: rect(desc), descClipped: desc.scrollWidth > desc.clientWidth + 1,
      descLines: textLines(desc),
      h2Rect: rect(h2), h2Clipped: h2.scrollWidth > h2.clientWidth + 1, h2Lines: textLines(h2),
      subRect: rect(sub), subClipped: sub.scrollWidth > sub.clientWidth + 1, subLines: textLines(sub),
      badge: card.querySelector('.badge') ? card.querySelector('.badge').innerText.trim() : null,
      badgeRect: card.querySelector('.badge') ? rect(card.querySelector('.badge')) : null,
      badgeClipped: card.querySelector('.badge') ? card.querySelector('.badge').scrollWidth > card.querySelector('.badge').clientWidth + 1 : null,
      chips: Array.from(card.querySelectorAll('.chip')).map(c => c.innerText.trim()),
      chipsClipped: Array.from(card.querySelectorAll('.chip')).map(c => c.scrollWidth > c.clientWidth + 1),
      chipsRect: rect(chipsEl), chipsOverflow: chipsEl.scrollWidth > chipsEl.clientWidth + 1,
      cardClipped: card.scrollWidth > card.clientWidth + 1
    };
  };
  const gameCards = Array.from(document.querySelectorAll('section.cards[aria-label="게임 목록"] .card')).map(cardInfo);
  const appSec = document.querySelector('.app-sec');
  const appCards = appSec ? Array.from(appSec.querySelectorAll('.card')).map(cardInfo) : [];
  const appHead = appSec ? appSec.querySelector('.app-head') : null;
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
  // 문서 안 모든 요소: 화면 밖으로 넘치는(가로 스크롤 유발) 요소
  const overflowers = [];
  document.querySelectorAll('.wrap *').forEach(el => {
    const r = el.getBoundingClientRect();
    if (r.width > 0 && (r.right > innerWidth + 0.5 || r.left < -0.5)) overflowers.push(el.tagName + '.' + (el.className || '') + ' ' + Math.round(r.left) + '..' + Math.round(r.right));
  });
  return {
    gameCards, appCards, appSection: appSec ? {
      rect: rect(appSec), headRect: appHead ? rect(appHead) : null,
      headTitle: appHead ? appHead.querySelector('b').innerText.trim() : null,
      headNote: appHead ? appHead.querySelector('span').innerText.trim() : null,
      headLines: appHead ? textLines(appHead.querySelector('b')) : [],
      headNoteLines: appHead ? textLines(appHead.querySelector('span')) : []
    } : null,
    channels: chs, navRect: nav ? rect(nav) : null,
    overflowX: document.documentElement.scrollWidth - innerWidth,
    overflowers,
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
    webVisible: isVis(web), webHref: web.getAttribute('href'), webText: web.innerText.replace(/\s+/g, ' ').trim(),
    webTarget: web.getAttribute('target'), webRel: web.getAttribute('rel'),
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


def lines_ok(lines, container_w):
    """가로 잘림 0(각 줄 폭 <= 컨테이너) · 어색한 줄바꿈 0(마지막 줄을 뺀 줄은 컨테이너의 60% 이상 채움)."""
    if not lines:
        return False, "empty"
    bad = []
    for i, l in enumerate(lines):
        if l["w"] > container_w + 1:
            bad.append(f"clip[{i}]:{l['w']}>{container_w}")
    for i, l in enumerate(lines[:-1]):
        if l["w"] < container_w * 0.6:
            bad.append(f"short-line[{i}]:{l['w']}/{container_w} '{l['text']}'")
    last = lines[-1]
    if len(lines) > 1 and last["w"] < container_w * 0.3 and len(last["text"].split()) < 2:
        bad.append(f"orphan-last-line:{last['w']}/{container_w} '{last['text']}'")
    return (not bad), bad


def base_checks(r):
    checks = []
    checks.append(("overflowX-0", r["overflowX"] == 0))
    checks.append(("overflowers-0", len(r["overflowers"]) == 0))
    gc = r["gameCards"]
    checks.append(("games-4", len(gc) == 4))
    checks.append(("games-order-titles", [c["title"] for c in gc] == [EXPECT[k]["title"] for k in WANT_ORDER]))
    checks.append(("games-order-data-store", [c["buttons"][0]["dataStore"] for c in gc if c["buttons"]] == WANT_ORDER))
    pos = [c["rect"] for c in gc]
    checks.append(("games-top-left-to-bottom-right", all(
        (pos[i][1], pos[i][0]) < (pos[i + 1][1], pos[i + 1][0]) if pos[i][1] != pos[i + 1][1]
        else (pos[i][0] < pos[i + 1][0]) for i in range(3))))
    for c in gc:
        key = c["buttons"][0]["dataStore"] if c["buttons"] else None
        exp = EXPECT.get(key)
        if not exp:
            checks.append((f"unknown-card-{c['title']}", False)); continue
        store, web = c["buttons"][0], c["buttons"][1]
        s = store["svg"]
        checks += [
            (f"{key}-title", c["title"] == exp["title"]),
            (f"{key}-sub", bool(c["sub"])),
            (f"{key}-desc", c["descLen"] > 20 and not c["descClipped"]),
            (f"{key}-chips-3", len(c["chips"]) == 3),
            (f"{key}-thumb", c["thumb"] == f"{key}/icon-512.png" and c["thumbLoaded"]),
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
            (f"{key}-no-extra-button", len(c["buttons"]) == 2),
        ]
    # 유틸·구독 앱 섹션 + 로또 주간노트 카드
    sec = r["appSection"]
    ac = r["appCards"]
    checks.append(("app-section", sec is not None and len(ac) == 1))
    if sec and len(ac) == 1:
        c = ac[0]
        checks += [
            ("app-section-below-games", sec["rect"][1] > gc[-1]["rect"][1] + gc[-1]["rect"][3]),
            ("app-head-title", sec["headTitle"].replace(" ", "") == "유틸·구독앱"),
            ("app-head-note", sec["headNote"] == "Android 앱 · 원스토어"),
            ("app-head-lines-ok", lines_ok(sec["headLines"], sec["headRect"][2])[0] and lines_ok(sec["headNoteLines"], sec["headRect"][2])[0]),
            ("lotto-title", c["title"] == LOTTO["title"]),
            ("lotto-sub", c["sub"] == LOTTO["sub"]),
            ("lotto-hook-in-desc", LOTTO["hook"] in c["desc"]),
            ("lotto-desc-no-guarantee", all(w not in c["desc"] for w in ["보장", "무조건", "적중", "확정", "1등 확"])),
            ("lotto-thumb", c["thumb"] == LOTTO["thumb"] and c["thumbLoaded"] and c["thumbNatural"] == [512, 512]),
            ("lotto-badge", c["badge"] == "● 원스토어 판매중" and not c["badgeClipped"]),
            ("lotto-chips", c["chips"] == LOTTO["chips"]),
            ("lotto-chips-no-clip", not any(c["chipsClipped"]) and not c["chipsOverflow"]),
            ("lotto-text-no-clip", (not c["descClipped"]) and (not c["h2Clipped"]) and (not c["subClipped"]) and (not c["cardClipped"])),
            ("lotto-desc-lines-ok", lines_ok(c["descLines"], c["descRect"][2])[0]),
            ("lotto-h2-lines-ok", lines_ok(c["h2Lines"], c["h2Rect"][2])[0]),
            ("lotto-sub-lines-ok", lines_ok(c["subLines"], c["subRect"][2])[0]),
            ("lotto-one-button", len(c["buttons"]) == 1),
        ]
        if c["buttons"]:
            st = c["buttons"][0]
            s = st["svg"]
            checks += [
                ("lotto-store-text", st["text"] == "원스토어에서 열기"),
                ("lotto-store-href", st["href"] == LOTTO["page"]),
                ("lotto-store-pid", st["dataPid"] == LOTTO["pid"]),
                ("lotto-store-data-store", st["dataStore"] == "lotto"),
                ("lotto-store-gradient", st["bg"] == "gradient"),
                ("lotto-store-56", st["rect"][3] == 56),
                ("lotto-store-font17", st["fontSize"] == 17),
                ("lotto-store-no-clip", not st["clipped"]),
                ("lotto-one-mark", bool(s) and s["hasRect"] and s["hasPath"] and s["rectFill"] == "#070325"
                 and s["pathFills"] == ["#fff"] and "one" in (s["cls"] or "")),
                ("lotto-one-24", bool(s) and s["box"][2] == 24 and s["box"][3] == 24),
                ("lotto-store-inside-card", st["rect"][0] + st["rect"][2] <= c["rect"][0] + c["rect"][2]),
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
            ("channels-above-cards", r["navRect"][1] < gc[0]["rect"][1]),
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
    checks = base_checks(r)
    checks.append(("bar-hidden", (bar["visible"] is False) and bar["hiddenAttr"] is True))
    checks.append(("bar-display-none", pg.evaluate("() => getComputedStyle(document.getElementById('inappBar')).display") == "none"))
    checks.append(("console-errors-0", not errors))
    rep["checks"] = dict(checks)
    pg.screenshot(path=os.path.join(OUT, shot), full_page=True)
    # 로또 카드 단독 스크린샷(모바일 뷰포트 폭 그대로)
    pg.locator(".app-sec").scroll_into_view_if_needed()
    pg.locator(".app-sec").screenshot(path=os.path.join(OUT, shot.replace(".png", "-lotto-card.png")))

    if not mobile:
        # PC: 로또 카드 → 시트(상세 페이지 서브 버튼 · 웹에서 바로 하기 없음)
        pg.locator('.card a[data-store="lotto"]').click()
        pg.wait_for_timeout(350)
        sheet = pg.evaluate(SHEET_JS)
        rep["lottoSheet"] = sheet
        rep["lottoSheetOk"] = (
            sheet["layerHidden"] is False and sheet["title"] == "원스토어에서 열기"
            and sheet["msg"] == "PC·아이폰에서는 원스토어 앱을 열 수 없어요."
            and "로또 주간노트" in sheet["sub"] and "안드로이드 전용 앱" in sheet["sub"]
            and sheet["webVisible"] and sheet["webHref"] == LOTTO["page"]
            and sheet["webText"].startswith("원스토어 상세 페이지")
            and sheet["webTarget"] == "_blank" and "noopener" in (sheet["webRel"] or "")
            and sheet["noteHidden"] is True and sheet["escapeVisible"] is False
            and sheet["sheetScrollW"] <= sheet["sheetClientW"] + 1
        )
        pg.keyboard.press("Escape")
        pg.wait_for_timeout(120)
        rep["lottoSheetClosed"] = pg.evaluate("() => document.getElementById('storeLayer').hidden")
        # 게임 카드를 다시 열면 기존 [웹에서 바로 하기 →] 로 정확히 되돌아온다
        pg.locator('.card a[data-store="life"]').click()
        pg.wait_for_timeout(350)
        sheet2 = pg.evaluate(SHEET_JS)
        rep["lifeSheetAfterLotto"] = sheet2
        rep["lifeSheetOk"] = (
            sheet2["webHref"] == "life/" and sheet2["webText"].startswith("웹에서 바로 하기")
            and sheet2["webTarget"] is None and sheet2["webRel"] is None
            and sheet2["msg"] == "PC·아이폰에서는 원스토어 앱을 열 수 없어요. 아래 [웹에서 바로 하기]로 바로 플레이하세요!"
        )
        pg.keyboard.press("Escape")
        pg.wait_for_timeout(120)
        rep["lifeSheetClosed"] = pg.evaluate("() => document.getElementById('storeLayer').hidden")
        # 골프 카드도 기존 그대로
        pg.locator('.card a[data-store="golf"]').click()
        pg.wait_for_timeout(250)
        rep["golfSheetWebHref"] = pg.evaluate("() => document.getElementById('storeWeb').getAttribute('href')")
        pg.keyboard.press("Escape")
        pg.wait_for_timeout(120)

    rep["errors"] = list(errors)
    rep["externalRequests"] = list(reqs)
    ctx.close()
    b.close()
    return rep


def _click_intent(ctx, key, wait_ms=1700):
    """Android UA 페이지를 새로 열어 카드 클릭 → CDP frameRequestedNavigation 으로 intent URL 수집."""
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
    p2.wait_for_timeout(wait_ms)
    hit = next((u for u in f2 if u.startswith("intent://")), None)
    st = p2.evaluate(SHEET_JS)
    cdp2.detach()
    p2.close()
    return hit, st, e2


def run_android_chrome(p, vw=390, vh=844):
    """안드로이드 크롬 UA: 로또 카드는 onestore://common/product/{PID} intent, 게임은 기존 oneplay intent 그대로."""
    b = p.chromium.launch(executable_path=CHROME, args=ARGS, timeout=30000)
    ctx, pg, errors, reqs = new_page(b, viewport={"width": vw, "height": vh}, device_scale_factor=2,
                                     is_mobile=True, has_touch=True, user_agent=ANDROID_CHROME_UA)
    pg.goto(HUB, wait_until="load")
    pg.wait_for_timeout(400)
    cfg = pg.evaluate("() => navigator.userAgent")
    ctx.close()

    ctx = b.new_context(viewport={"width": vw, "height": vh}, device_scale_factor=2, is_mobile=True, has_touch=True,
                        user_agent=ANDROID_CHROME_UA)
    rep = {"ua": cfg}
    checks = []
    hit, st, e2 = _click_intent(ctx, "lotto")
    fb = urllib.parse.unquote(hit.split("S.browser_fallback_url=", 1)[1].rsplit(";end", 1)[0]) if hit else None
    rep["lotto"] = {"intent": hit, "fallback": fb, "sheet": st, "errors": e2}
    checks += [
        ("lotto-intent-exact", hit == INTENT_APP + urllib.parse.quote(f"{HUB}?ones=lotto", safe="") + ";end"),
        ("lotto-intent-prefix", bool(hit) and hit.startswith(INTENT_APP)),
        ("lotto-fallback-hub-ones", fb == f"{HUB}?ones=lotto"),
        ("lotto-sheet-open", st["layerHidden"] is False),
        ("lotto-msg-android", st["msg"] == "원스토어 앱이 열리지 않았다면 아래 [원스토어 상세 페이지]에서 앱 정보를 확인하세요!"),
        ("lotto-sub-android", st["sub"].startswith("원스토어 앱이 없다면 Play 스토어에서") and "‘로또 주간노트’를 검색해 보세요." in st["sub"]),
        ("lotto-web-href", st["webHref"] == LOTTO["page"] and st["webVisible"] is True and st["webText"].startswith("원스토어 상세 페이지")),
        ("lotto-web-newtab", st["webTarget"] == "_blank" and "noopener" in (st["webRel"] or "")),
        ("lotto-note-hidden-chrome", st["noteHidden"] is True and st["escapeVisible"] is False),
        ("lotto-no-errors", not e2),
    ]
    # 게임 카드(인생 2회차)는 기존 oneplay intent 그대로
    hit2, st2, e3 = _click_intent(ctx, "life")
    rep["life"] = {"intent": hit2, "sheet": st2, "errors": e3}
    checks += [
        ("life-intent-unchanged", bool(hit2) and hit2.startswith(
            "intent://onesto.re/oneplay/0001016035#Intent;scheme=https;package=com.skt.skaf.A000Z00040;S.browser_fallback_url=")),
        ("life-web-href", st2["webHref"] == "life/" and st2["webText"].startswith("웹에서 바로 하기") and st2["webTarget"] is None),
        ("life-msg-android", st2["msg"] == "원스토어 앱이 열리지 않았다면 아래 [웹에서 바로 하기]로 바로 플레이하세요!"),
        ("life-no-errors", not e3),
    ]
    ctx.close()
    b.close()
    rep["checks"] = dict(checks)
    return rep


def run_kakao_android(p, vw=390, vh=844, shot="piggmong-games-hub-v8-kakao-390.png"):
    """카톡 안드로이드 UA: 탈출 바 유지 + 로또 카드 intent·카톡 안내 시트."""
    b = p.chromium.launch(executable_path=CHROME, args=ARGS, timeout=30000)
    ctx, pg, errors, reqs = new_page(b, viewport={"width": vw, "height": vh}, device_scale_factor=2,
                                     is_mobile=True, has_touch=True, user_agent=KAKAO_ANDROID_UA)
    rep = {"viewport": [vw, vh]}
    pg.goto(HUB, wait_until="load")
    pg.wait_for_timeout(450)
    r = pg.evaluate(REPORT_JS)
    rep.update(r)
    bar = r["inappBar"]
    checks = base_checks(r)
    checks += [
        ("bar-visible", bar["visible"] is True and bar["hiddenAttr"] is False),
        ("bar-text", bar["text"].startswith("카톡 안에서 보고 있어요")),
        ("bar-href-decodes-to-hub", dec_kakao(bar["href"]) == HUB),
        ("bar-no-clip", (not bar["clipped"]) and (not bar["textClip"]) and (not bar["linkClipped"])),
        ("bar-above-cards", bar["rect"][1] < r["gameCards"][0]["rect"][1]),
        ("console-errors-0", not errors),
    ]
    pg.screenshot(path=os.path.join(OUT, shot), full_page=True)
    all_errors = list(errors)
    ctx.close()

    ctx = b.new_context(viewport={"width": vw, "height": vh}, device_scale_factor=2, is_mobile=True, has_touch=True,
                        user_agent=KAKAO_ANDROID_UA)
    hit, st, e2 = _click_intent(ctx, "lotto")
    rep["lotto"] = {"intent": hit, "sheet": st, "errors": e2}
    checks += [
        ("kakao-lotto-intent", bool(hit) and hit.startswith(INTENT_APP)),
        ("kakao-lotto-sheet-open", st["layerHidden"] is False and st["isKakaoClass"] is True),
        ("kakao-lotto-msg", st["msg"] == "카톡 안에선 원스토어 앱이 바로 안 열릴 수 있어요."),
        ("kakao-lotto-note", st["noteVisible"] is True and st["note"] == INAPP_NOTE),
        ("kakao-lotto-escape", st["escapeVisible"] is True and dec_kakao(st["escapeHref"]) == HUB),
        ("kakao-lotto-web", st["webHref"] == LOTTO["page"] and st["webText"].startswith("원스토어 상세 페이지")),
        ("kakao-lotto-no-errors", not e2),
    ]
    all_errors += e2
    ctx.close()
    b.close()
    rep["checks"] = dict(checks)
    rep["errors"] = all_errors
    return rep


def run_fallback(p):
    """?ones=lotto · ?ones=tidy 폴백 진입 → 주소 정리 + 시트 자동 표시."""
    b = p.chromium.launch(executable_path=CHROME, args=ARGS, timeout=30000)
    out = {}
    checks = []
    for key, vw in (("lotto", 390), ("tidy", 360), ("life", 360), ("golf", 360), ("cafe", 360)):
        ctx, pg, errors, reqs = new_page(b, viewport={"width": vw, "height": 844}, device_scale_factor=2,
                                         is_mobile=True, has_touch=True)
        pg.goto(HUB + f"?ones={key}", wait_until="load")
        pg.wait_for_timeout(300)
        st = pg.evaluate(SHEET_JS)
        r = pg.evaluate(REPORT_JS)
        out[key] = {"url": pg.url, "sheet": st, "errors": list(errors)}
        checks.append((f"fallback-{key}-url-clean", pg.url == HUB))
        checks.append((f"fallback-{key}-sheet-open", st["layerHidden"] is False))
        if key == "lotto":
            checks.append(("fallback-lotto-web-href", st["webHref"] == LOTTO["page"] and st["webVisible"] is True
                           and st["webText"].startswith("원스토어 상세 페이지")))
            checks.append(("fallback-lotto-msg", "로또 주간노트" in st["sub"] and "안드로이드 전용 앱" in st["sub"]))
            checks.append(("fallback-lotto-desc-lines", lines_ok([c for c in r["appCards"]][0]["descLines"],
                                                                   r["appCards"][0]["descRect"][2])[0]))
        else:
            checks.append((f"fallback-{key}-web-href", st["webHref"] == EXPECT[key]["web"] and st["webVisible"] is True
                           and st["webText"].startswith("웹에서 바로 하기")))
        checks.append((f"fallback-{key}-no-errors", not errors))
        ctx.close()
    b.close()
    return {"cases": out, "checks": dict(checks)}


def main():
    serve()
    with sync_playwright() as p:
        rep = {
            "m390": run_viewport(p, 390, 844, "piggmong-games-hub-v8-390.png", True),
            "m360": run_viewport(p, 360, 780, "piggmong-games-hub-v8-360.png", True),
            "pc": run_viewport(p, 1280, 900, "piggmong-games-hub-v8-pc.png", False),
            "android390": run_android_chrome(p),
            "kakao390": run_kakao_android(p),
            "fallback": run_fallback(p),
        }
    path = os.path.join(WS, "browser", "piggmong-games-hub-v8-qa.json")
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
            if not r.get("lottoSheetOk"):
                bad.append(f"lottoSheet={r.get('lottoSheet')}")
            if not r.get("lottoSheetClosed") or not r.get("lifeSheetClosed"):
                bad.append("sheetClosed")
            if not r.get("lifeSheetOk"):
                bad.append(f"lifeSheet={r.get('lifeSheetAfterLotto')}")
            if r.get("golfSheetWebHref") != "golf/":
                bad.append(f"golfSheetWebHref={r.get('golfSheetWebHref')}")
        print(f"[{k}] {'PASS' if not bad else 'FAIL ' + str(bad)}  ({len(r['checks'])} checks) "
              f"overflowX={r['overflowX']} scrollH={r['scrollH']}")
        if k == "m360" and r["appCards"]:
            print("   lotto desc lines@360:", json.dumps(r["appCards"][0]["descLines"], ensure_ascii=False))
            print("   lotto chips@360:", r["appCards"][0]["chips"], "clipped:", r["appCards"][0]["chipsClipped"])
        ok = ok and not bad
    for k in ("android390", "kakao390", "fallback"):
        r = rep[k]
        bad = [n for n, v in r["checks"].items() if not v]
        errs = r.get("errors") or []
        if errs:
            bad.append(f"errors={errs}")
        print(f"[{k}] {'PASS' if not bad else 'FAIL ' + str(bad)}  ({len(r['checks'])} checks)")
        ok = ok and not bad
    print("JSON:", path)
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
