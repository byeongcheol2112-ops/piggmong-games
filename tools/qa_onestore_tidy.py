#!/usr/bin/env python3
"""원스토어 전용 실행 주소(tidy/onestore/index.html) 로컬 QA (Playwright, 390x844).

1) 직접 접속(일반 브라우저): 콘솔 오류 0 · 외부 요청 0(SDK 미로드) · 이용등급 표시 · 시작하기 → 플레이
   · 드래그&스냅으로 1개 배치 · osPause/osResume(타이머 정지) · osBack(일시정지 열기/닫기) · 진행도 저장
   · 광고 미지원 환경에서도 전면·보상형 호출이 조용히 false(힌트는 자체 대체 동작으로 지급)
2) 원스토어 호스트 흉내(iframe + 가짜 호스트): SDK v1.2.0 로드 → initializeAsync → safeArea 반영
   · lifecycle pause/resume · backPressed → core.backConsumed · destroy → 저장
3) 광고 흐름(호스트 목 + ads 스텁): 지면 ID 없음 차단 · 전면광고 호출/쿨타임/실패/예외 폴백 · 보상형 힌트 지급
"""
import json
import os
import sys
import threading
import functools
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler

from playwright.sync_api import sync_playwright

LD = "/workspace/tmp/golflibs/root/usr/lib/x86_64-linux-gnu:/workspace/.lo/sysroot/usr/lib/x86_64-linux-gnu:/workspace/.lo/root/usr/lib/x86_64-linux-gnu:/workspace/tmp/chromelibs/usr/lib/x86_64-linux-gnu"
os.environ["LD_LIBRARY_PATH"] = LD
CHROME = "/workspace/.cache/ms-playwright/chromium-1259/chrome-linux64/chrome"
ARGS = ["--no-sandbox", "--disable-dev-shm-usage", "--disable-gpu", "--autoplay-policy=no-user-gesture-required"]
WS = "/workspace"
PATH = "/work/piggmong-games/tidy/onestore/index.html"
PORT = 8796
OUT = os.path.join(WS, "downloads", "tidy-qa")

HOST_HTML = r"""<!doctype html><meta charset="utf-8"><link rel="icon" href="data:,"><title>one store host mock</title>
<style>html,body{margin:0;height:100%}iframe{display:block;width:390px;height:844px;border:0}</style>
<iframe id="f" src="SRC"></iframe>
<script>
window.__hostLog=[]; window.__backResult=null; window.__quit=false;
var f=document.getElementById('f');
function respond(id,data){ f.contentWindow.postMessage({ch:'onestore-h5',v:'1.0',msg:{version:'1.0',requestId:id,success:true,data:data}},'*'); }
window.addEventListener('message',function(e){
  var d=e.data; if(!d||d.ch!=='onestore-h5') return;
  window.__hostLog.push(d.type||(d.msg&&d.msg.action)||'?');
  if(d.type==='hello'){ f.contentWindow.postMessage({ch:'onestore-h5',v:'1.0',type:'handshake'},'*'); return; }
  var m=d.msg; if(!m) return;
  if(m.requestId){
    if(m.action==='core.getConfig') respond(m.requestId,{playerId:'p1',locale:'ko-KR',ringerSilent:false,safeArea:{top:24,bottom:8,left:0,right:0},supportedActions:[]});
    else respond(m.requestId,{});
  }
  if(m.action==='core.backConsumed') window.__backResult=m.params;
  if(m.action==='core.quit') window.__quit=true;
});
window.hostEvent=function(name,data){ f.contentWindow.postMessage({ch:'onestore-h5',v:'1.0',msg:{version:'1.0',event:name,data:data||{}}},'*'); };
</script>
"""


class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def serve():
    srv = ThreadingHTTPServer(("127.0.0.1", PORT), functools.partial(Quiet, directory=WS))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


def piece_center(pg, kind):
    return pg.evaluate("""(k) => { const el = document.querySelector('#scPlay .piece[data-kind="'+k+'"]'); if(!el) return null; const r = el.getBoundingClientRect(); return {x:r.x+r.width/2, y:r.y+r.height/2}; }""", kind)


def target_center(pg, r, c, w, h):
    return pg.evaluate("""([r,c,w,h]) => { const b = document.getElementById('board').getBoundingClientRect(); const g = window.__T.cellPx(); const f = window.__T.framePx(); return {x: b.left + f + (c + w/2)*g, y: b.top + f + (r + h/2)*g}; }""", [r, c, w, h])


def tap(pg, kind):
    c = piece_center(pg, kind)
    pg.mouse.move(c["x"], c["y"]); pg.wait_for_timeout(35); pg.mouse.down(); pg.wait_for_timeout(35); pg.mouse.up(); pg.wait_for_timeout(200)


def place_first_by_pointer(pg):
    """스테이지 1의 솔루션 첫 조각을 실제 탭 회전 + 드래그로 배치한다."""
    s = pg.evaluate("() => window.__T.solOf(0)[0]")
    cur = [p for p in pg.evaluate("() => window.__T.pieceInfo()") if p["kind"] == s["k"]][0]
    for _ in range((s["rot"] - cur["rot"] + 4) % 4):
        tap(pg, s["k"])
    cur = [p for p in pg.evaluate("() => window.__T.pieceInfo()") if p["kind"] == s["k"]][0]
    a = piece_center(pg, s["k"]); b = target_center(pg, s["r"], s["c"], cur["w"], cur["h"])
    pg.mouse.move(a["x"], a["y"]); pg.wait_for_timeout(50); pg.mouse.down(); pg.wait_for_timeout(50)
    pg.mouse.move((a["x"] + b["x"]) / 2, (a["y"] + b["y"]) / 2, steps=8); pg.wait_for_timeout(30)
    pg.mouse.move(b["x"], b["y"], steps=8); pg.wait_for_timeout(90); pg.mouse.up(); pg.wait_for_timeout(340)
    return s["k"]


def test_direct(p):
    errors, reqs = [], []
    b = p.chromium.launch(executable_path=CHROME, args=ARGS, timeout=30000)
    ctx = b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2)
    pg = ctx.new_page()
    pg.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
    pg.on("pageerror", lambda e: errors.append(str(e)))
    pg.on("request", lambda r: reqs.append(r.url) if not r.url.startswith(f"http://127.0.0.1:{PORT}") else None)
    pg.goto(f"http://127.0.0.1:{PORT}{PATH}", wait_until="load")
    pg.wait_for_timeout(700)
    info = pg.evaluate("""() => { const el=document.getElementById('os-rating'); const r=el?el.getBoundingClientRect():null;
      return {rating: el?el.innerText.replace(/\\s+/g,' ').trim():null, visible: !!(r&&r.width>0&&r.height>0),
              sdkLoaded: !!(window.__onestore&&window.__onestore.sdkLoaded),
              overflowX: document.documentElement.scrollWidth - innerWidth,
              screen: window.__T.state.screen,
              canRewarded: window.__onestore.canShowRewarded(), canInter: window.__onestore.canShowInterstitial(),
              interReturn: window.__onestore.showInterstitial('qa'), rewardReturn: (()=>{ let got=null; const r=window.__onestore.showRewarded('qa', function(ok, why){ got=ok; }); return {ret:r, got:got}; })() }; }""")
    pg.click("#btnStart"); pg.wait_for_timeout(550)
    placed_kind = place_first_by_pointer(pg)
    st = pg.evaluate("""() => ({screen: window.__T.state.screen, placed: window.__T.pieceInfo().filter(p=>p.row!==null).length, combo: window.__T.state.combo})""")
    # osPause: 타이머 정지
    pg.evaluate("() => window.__onestore.pause('qa')"); pg.wait_for_timeout(500)
    t1 = pg.evaluate("() => window.__T.state.elapsed"); pg.wait_for_timeout(500)
    t2 = pg.evaluate("() => window.__T.state.elapsed")
    pg.evaluate("() => window.__onestore.resume({})"); pg.wait_for_timeout(350)
    t3 = pg.evaluate("() => window.__T.state.elapsed")
    # osBack: 플레이 중 → 일시정지 열림, 다시 → 닫힘
    back1 = pg.evaluate("() => window.__onestore.back()"); pg.wait_for_timeout(200)
    pause_open = pg.evaluate("() => !document.getElementById('mdPause').classList.contains('hidden')")
    back2 = pg.evaluate("() => window.__onestore.back()"); pg.wait_for_timeout(200)
    pause_closed = pg.evaluate("() => document.getElementById('mdPause').classList.contains('hidden')")
    # save
    pg.evaluate("() => window.__onestore.save()")
    saved = pg.evaluate("() => { window.__T.saveProgress(); return !!localStorage.getItem('tidy_progress_v2'); }")
    out = {"direct": {"rating": info["rating"], "ratingVisible": info["visible"], "sdkLoaded": info["sdkLoaded"],
                      "overflowX": info["overflowX"], "screen": st["screen"], "placed": st["placed"], "combo": st["combo"],
                      "canRewarded": info["canRewarded"], "canInterstitial": info["canInter"], "adCallsReturned": [info["interReturn"], info["rewardReturn"]],
                      "timerFrozen": abs(t1 - t2) < 0.05, "timerResumes": t3 > t2, "back1": back1, "pauseOpen": pause_open,
                      "back2": back2, "pauseClosed": pause_closed, "saved": saved, "errors": errors, "external": reqs}}
    print(json.dumps(out, ensure_ascii=False))
    ctx.close(); b.close()
    return out["direct"]


def test_embed(p):
    errors = []
    host_path = os.path.join(WS, "tmp", "onestore-host-tidy.html")
    os.makedirs(os.path.dirname(host_path), exist_ok=True)
    open(host_path, "w", encoding="utf-8").write(HOST_HTML.replace("SRC", PATH))
    b = p.chromium.launch(executable_path=CHROME, args=ARGS, timeout=30000)
    ctx = b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2)
    pg = ctx.new_page()
    pg.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
    pg.on("pageerror", lambda e: errors.append(str(e)))
    pg.on("response", lambda r: errors.append(f"HTTP {r.status} {r.url}") if r.status >= 400 else None)
    pg.goto(f"http://127.0.0.1:{PORT}/tmp/onestore-host-tidy.html", wait_until="load")
    frame = None
    for _ in range(60):
        frame = next((f for f in pg.frames if f.url.endswith(PATH)), None)
        if frame: break
        pg.wait_for_timeout(200)
    pg.wait_for_timeout(500)
    for _ in range(70):
        if frame.evaluate("() => !!(window.__onestore && window.__onestore.ready)"): break
        pg.wait_for_timeout(200)
    st = frame.evaluate("""() => { const OS=window.__onestore; const cs=getComputedStyle(document.documentElement);
      return {sdkLoaded: OS.sdkLoaded, ready: OS.ready, playerId: (OS.info||{}).playerId, locale: (OS.info||{}).locale,
              safeT: cs.getPropertyValue('--os-t').trim(), safeB: cs.getPropertyValue('--os-b').trim(),
              adsSupported: OS.adsSupported, canShowRewarded: OS.canShowRewarded(), canShowInterstitial: OS.canShowInterstitial()}; }""")
    st["hostLog"] = pg.evaluate("() => window.__hostLog.slice()")
    # 플레이 시작 → backPressed → 일시정지 열림(소비됨)
    frame.click("#btnStart"); pg.wait_for_timeout(400)
    pg.evaluate("() => window.hostEvent('lifecycle.backPressed',{seq:1})"); pg.wait_for_timeout(350)
    st["backResult"] = pg.evaluate("() => window.__backResult")
    st["pauseOpenAfterBack"] = frame.evaluate("() => !document.getElementById('mdPause').classList.contains('hidden')")
    pg.evaluate("() => window.hostEvent('lifecycle.backPressed',{seq:2})"); pg.wait_for_timeout(300)
    st["pauseClosedAfterBack2"] = frame.evaluate("() => document.getElementById('mdPause').classList.contains('hidden')")
    # lifecycle pause/resume
    pg.evaluate("() => window.hostEvent('lifecycle.pause',{reason:'background'})"); pg.wait_for_timeout(250)
    st["osPausedAfterSdk"] = frame.evaluate("() => window.__onestore.paused")
    pg.evaluate("() => window.hostEvent('lifecycle.resume',{})"); pg.wait_for_timeout(250)
    st["resumedAfterSdk"] = frame.evaluate("() => !window.__onestore.paused")
    # destroy → 저장
    pg.evaluate("() => window.hostEvent('lifecycle.destroy',{})"); pg.wait_for_timeout(300)
    st["savedAfterDestroy"] = frame.evaluate("() => !!localStorage.getItem('tidy_progress_v2')")
    st["errors"] = errors
    print(json.dumps({"embed": st}, ensure_ascii=False))
    ctx.close(); b.close()
    return st


def test_ads_embed(p):
    errors = []
    host_path = os.path.join(WS, "tmp", "onestore-host-tidy.html")
    open(host_path, "w", encoding="utf-8").write(HOST_HTML.replace("SRC", PATH))
    b = p.chromium.launch(executable_path=CHROME, args=ARGS, timeout=30000)
    ctx = b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2)
    pg = ctx.new_page()
    pg.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
    pg.on("pageerror", lambda e: errors.append(str(e)))
    pg.goto(f"http://127.0.0.1:{PORT}/tmp/onestore-host-tidy.html", wait_until="load")
    frame = None
    for _ in range(60):
        frame = next((f for f in pg.frames if f.url.endswith(PATH)), None)
        if frame: break
        pg.wait_for_timeout(200)
    for _ in range(70):
        if frame.evaluate("() => !!(window.__onestore && window.__onestore.ready)"): break
        pg.wait_for_timeout(200)
    out = {}
    out["no_id_blocked"] = frame.evaluate("() => [window.__onestore.showInterstitial('qa'), window.__onestore.showRewarded('qa', function(){})]")
    # SDK ads 스텁(로컬 QA 전용)
    frame.evaluate("""() => { const OS=window.__onestore; window.__adCalls=[]; window.__rwCalls=[];
      OS.sdk.ads = OS.sdk.ads || {};
      OS.sdk.ads.isSupported = () => true;
      OS.sdk.ads.showInterstitialAsync = (o) => { window.__adCalls.push(o); return Promise.resolve({status:'completed'}); };
      OS.sdk.ads.showRewardedAsync = (o) => { window.__rwCalls.push(o); return Promise.resolve({status:'completed'}); };
      OS.sdk.ads.loadInterstitial = () => {};
      OS.adsSupported = true; OS.adConfig.interstitialId = 'QA_STUB_PLACEMENT'; OS.adConfig.rewardedId = 'QA_STUB_REWARDED';
      OS.adConfig.minFirstDelaySec = 0.0001; OS.adConfig.minIntervalSec = 90; OS.adCount = 0; OS.adLastAt = 0; OS.adLog.length = 0; }""")
    out["first_interstitial"] = frame.evaluate("() => window.__onestore.showInterstitial('qa')")
    pg.wait_for_timeout(250)
    out["after_interstitial"] = frame.evaluate("() => ({calls: window.__adCalls.slice(), adCount: window.__onestore.adCount, log: window.__onestore.adLog.slice()})")
    out["second_blocked_cooldown"] = frame.evaluate("() => window.__onestore.showInterstitial('qa')") is False and frame.evaluate("() => window.__adCalls.length") == 1
    # 실패(no_fill) → onReward(false) · 흐름 유지
    frame.evaluate("""() => { const OS=window.__onestore; OS.sdk.ads.showRewardedAsync=(o)=>{ window.__rwCalls.push(o); return Promise.resolve({status:'failed', reason:'no_fill'}); }; }""")
    out["rewarded_fail"] = frame.evaluate("""() => new Promise(res => window.__onestore.showRewarded('hint', function(ok, why){ res({ok:ok, why:why}); }))""")
    # 예외 → 조용히 false
    frame.evaluate("""() => { const OS=window.__onestore; OS.sdk.ads.showRewardedAsync=(o)=>{ throw new Error('boom'); }; }""")
    out["rewarded_throw"] = frame.evaluate("""() => new Promise(res => window.__onestore.showRewarded('hint', function(ok, why){ res({ok:ok, why:why}); }))""")
    # 게임의 힌트 보상형 흐름: 힌트 소진 → #btnHint → showRewarded → 지급
    frame.evaluate("""() => { const OS=window.__onestore; OS.adShowing=false; OS.adLastAt=0; window.__rwCalls=[];
      OS.sdk.ads.showRewardedAsync=(o)=>{ window.__rwCalls.push(o); return Promise.resolve({status:'completed'}); };
      document.getElementById('btnStart').click(); }""")
    pg.wait_for_timeout(450)
    frame.evaluate("() => { window.__T.state.hintsLeft = 0; }")
    frame.click("#btnHint"); pg.wait_for_timeout(450)
    out["hint_flow"] = frame.evaluate("""() => ({hintsLeft: window.__T.state.hintsLeft, hintsUsed: window.__T.state.hintsUsed, rwCalls: window.__rwCalls.slice(),
        placed: window.__T.pieceInfo().filter(p=>p.row!==null).length, screen: window.__T.state.screen})""")
    # 게임 트리거(전면광고): btnNext 클릭 시 리스너가 showInterstitial 호출
    frame.evaluate("""() => { const OS=window.__onestore; OS.adShowing=false; OS.adLastAt=0; window.__adCalls=[]; }""")
    frame.evaluate("() => document.getElementById('btnNext').click()")
    pg.wait_for_timeout(300)
    out["next_trigger_calls"] = frame.evaluate("() => window.__adCalls.slice()")
    out["next_screen"] = frame.evaluate("() => ({screen: window.__T.state.screen, idx: window.__T.state.stageIdx})")
    out["errors"] = errors
    print(json.dumps({"ads_embed": out}, ensure_ascii=False))
    ctx.close(); b.close()
    return out


def main():
    srv = serve()
    try:
        with sync_playwright() as p:
            d = test_direct(p)
            e = test_embed(p)
            a = test_ads_embed(p)
    finally:
        srv.shutdown()
    ok = (d["rating"] and "전체이용가" in d["rating"] and d["ratingVisible"] and not d["sdkLoaded"] and d["overflowX"] <= 0
          and d["screen"] == "play" and d["placed"] == 1 and d["combo"] == 1 and d["canRewarded"] is False and d["canInterstitial"] is False
          and d["adCallsReturned"][0] is False and d["adCallsReturned"][1]["ret"] is False and d["adCallsReturned"][1]["got"] is False
          and d["timerFrozen"] and d["timerResumes"] and d["back1"] is True and d["pauseOpen"] and d["back2"] is True and d["pauseClosed"] and d["saved"]
          and not d["errors"] and not d["external"])
    ok2 = (e["sdkLoaded"] and e["ready"] and e.get("playerId") == "p1" and e["safeT"] == "24px" and e["safeB"] == "8px"
           and e["backResult"] and e["backResult"].get("consumed") is True and e["pauseOpenAfterBack"] and e["pauseClosedAfterBack2"]
           and e["osPausedAfterSdk"] and e["resumedAfterSdk"] and e["savedAfterDestroy"] and not e["errors"])
    ok3 = (a["no_id_blocked"] == [False, False] and a["first_interstitial"] is True and len(a["after_interstitial"]["calls"]) == 1
           and a["second_blocked_cooldown"] and a["rewarded_fail"] == {"ok": False, "why": "no_fill"}
           and a["rewarded_throw"] == {"ok": False, "why": "exception"}
           and a["hint_flow"]["hintsLeft"] == 0 and a["hint_flow"]["hintsUsed"] == 1 and len(a["hint_flow"]["rwCalls"]) == 1
           and a["hint_flow"]["rwCalls"][0].get("placementId") == "QA_STUB_REWARDED" and a["hint_flow"]["placed"] == 1
           and len(a["next_trigger_calls"]) == 1 and a["next_screen"]["screen"] == "play"
           and not a["errors"])
    print(json.dumps({"ok": bool(ok and ok2 and ok3), "direct": bool(ok), "embed": bool(ok2), "ads": bool(ok3)}, ensure_ascii=False))
    sys.exit(0 if (ok and ok2 and ok3) else 1)


if __name__ == "__main__":
    main()
