#!/usr/bin/env python3
"""원스토어 전용 실행 주소 로컬 QA (Playwright, 390x844).

1) 직접 접속(일반 브라우저): 콘솔 에러 0 · 외부 요청 0(SDK 미로드) · 타이틀/플레이 정상 · 이용등급 표시
2) 원스토어 호스트 흉내(iframe + 가짜 호스트): SDK v1.2.0 로드 → handshake → initializeAsync →
   setLoadingProgress → startGameAsync → safeArea 반영 · pause/resume · backPressed · exit 저장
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
OUT = os.path.join(WS, "browser")
PORT = 8791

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
    h = functools.partial(Quiet, directory=WS)
    srv = ThreadingHTTPServer(("127.0.0.1", PORT), h)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


def test_top(p, game, path, actions):
    errors, reqs = [], []
    b = p.chromium.launch(executable_path=CHROME, args=ARGS, timeout=30000)
    ctx = b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2)
    pg = ctx.new_page()
    pg.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
    pg.on("pageerror", lambda e: errors.append(str(e)))
    pg.on("request", lambda r: reqs.append(r.url) if not r.url.startswith(f"http://127.0.0.1:{PORT}") else None)
    pg.goto(f"http://127.0.0.1:{PORT}{path}", wait_until="load")
    pg.wait_for_timeout(700)
    rating = pg.evaluate("""() => { const el=document.getElementById('os-rating'); if(!el) return null; const r=el.getBoundingClientRect(); const cs=getComputedStyle(el);
        return {text:el.innerText.replace(/\\s+/g,' ').trim(), visible: r.width>0&&r.height>0&&cs.display!=='none', rect:[Math.round(r.x),Math.round(r.y),Math.round(r.width),Math.round(r.height)]}; }""")
    info = {"game": game, "rating": rating,
            "sdkLoaded": pg.evaluate("() => !!(window.__onestore && window.__onestore.sdkLoaded)"),
            "docOverflowX": pg.evaluate("() => document.documentElement.scrollWidth - window.innerWidth")}
    pg.screenshot(path=os.path.join(OUT, f"onestore-{game}-title-390.png"))
    info.update(actions(pg, game))
    info["errors"] = errors
    info["external_requests"] = reqs
    ctx.close(); b.close()
    print(json.dumps(info, ensure_ascii=False))
    return info


def golf_flow(pg, game):
    pg.click("#btn-tour")
    pg.wait_for_timeout(250)
    tut_open = pg.evaluate("() => !document.getElementById('ov-tutorial').classList.contains('hidden')")
    back_tut = pg.evaluate("() => window.__onestore.back()")
    tut_closed = pg.evaluate("() => document.getElementById('ov-tutorial').classList.contains('hidden')")
    # 게임 시작까지: 방법 팝업 스킵 버튼이 없으니 4스텝 다음 → 시작
    pg.click("#btn-tour"); pg.wait_for_timeout(150)
    for _ in range(4):
        pg.click("#tut-next"); pg.wait_for_timeout(80)
    pg.wait_for_timeout(1200)
    phase = pg.evaluate("() => window.__G.phase")
    pg.screenshot(path=os.path.join(OUT, f"onestore-{game}-play-390.png"))
    # pause/resume 훅
    pg.evaluate("() => window.__onestore.pause('test')")
    pg.wait_for_timeout(300)
    paused_flag = pg.evaluate("() => window.__onestore.paused")
    pg.evaluate("() => window.__onestore.resume({})")
    pg.wait_for_timeout(300)
    resumed_flag = pg.evaluate("() => !window.__onestore.paused")
    pg.evaluate("() => window.__onestore.save()")
    saved = pg.evaluate("() => !!localStorage.getItem('golf_round_save')")
    return {"tut_open": tut_open, "back_consumed": back_tut, "tut_closed": tut_closed,
            "phase_after_start": phase, "paused": paused_flag, "resumed": resumed_flag, "saved_after_exit": saved}


def cafe_flow(pg, game):
    before = pg.evaluate("() => window.__cafe.state.screen")
    pg.click("#btnStart")
    pg.wait_for_timeout(350)
    mid = pg.evaluate("() => ({screen: window.__cafe.state.screen, modal: (document.querySelector('.modal.open')||{}).id||null, tut: !!document.querySelector('#tutorialModal.open')})")
    pg.screenshot(path=os.path.join(OUT, f"onestore-{game}-after-start-390.png"))
    back1 = pg.evaluate("() => window.__onestore.back()")
    pg.wait_for_timeout(250)
    after_back = pg.evaluate("() => ({screen: window.__cafe.state.screen, modal: (document.querySelector('.modal.open')||{}).id||null, tut: !!document.querySelector('#tutorialModal.open')})")
    pg.evaluate("() => window.__onestore.pause('test')")
    pg.wait_for_timeout(250)
    paused_flag = pg.evaluate("() => window.__onestore.paused")
    pg.evaluate("() => window.__onestore.resume({})")
    pg.evaluate("() => window.__onestore.save()")
    return {"screen_before": before, "after_click_start": mid, "back_consumed": back1, "after_back": after_back,
            "paused": paused_flag}


def test_embed(p, game, path, flow):
    errors = []
    host_path = os.path.join(WS, "tmp", f"onestore-host-{game}.html")
    os.makedirs(os.path.dirname(host_path), exist_ok=True)
    open(host_path, "w", encoding="utf-8").write(HOST_HTML.replace("SRC", path))
    b = p.chromium.launch(executable_path=CHROME, args=ARGS, timeout=30000)
    ctx = b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2)
    pg = ctx.new_page()
    pg.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
    pg.on("pageerror", lambda e: errors.append(str(e)))
    pg.on("response", lambda r: errors.append(f"HTTP {r.status} {r.url}") if r.status >= 400 else None)
    pg.goto(f"http://127.0.0.1:{PORT}/tmp/onestore-host-{game}.html", wait_until="load")
    fr = pg.frame_locator("#f")
    frame = None
    for _ in range(40):
        frame = next((f for f in pg.frames if f.url.endswith(path)), None)
        if frame: break
        pg.wait_for_timeout(200)
    pg.wait_for_timeout(500)
    for _ in range(50):
        ready = frame.evaluate("() => !!(window.__onestore && window.__onestore.ready)")
        if ready: break
        pg.wait_for_timeout(200)
    st = frame.evaluate("""() => { const OS=window.__onestore; const cs=getComputedStyle(document.documentElement);
      return {sdkLoaded:OS.sdkLoaded, ready:OS.ready, playerId:(OS.info||{}).playerId, locale:(OS.info||{}).locale,
              safeT:cs.getPropertyValue('--os-t').trim(), safeB:cs.getPropertyValue('--os-b').trim()}; }""")
    hostLog = pg.evaluate("() => window.__hostLog.slice()")
    # lifecycle pause / resume
    pg.evaluate("() => window.hostEvent('lifecycle.pause',{reason:'background'})"); pg.wait_for_timeout(250)
    st["pausedAfterSdk"] = frame.evaluate("() => window.__onestore.paused")
    pg.evaluate("() => window.hostEvent('lifecycle.resume',{})"); pg.wait_for_timeout(250)
    st["resumedAfterSdk"] = frame.evaluate("() => !window.__onestore.paused")
    # backPressed while tutorial open
    if game == "golf":
        frame.evaluate("() => window.__G.openTutorial(null)"); pg.wait_for_timeout(200)
        pg.evaluate("() => window.hostEvent('lifecycle.backPressed',{seq:1})"); pg.wait_for_timeout(300)
        st["backResult"] = pg.evaluate("() => window.__backResult")
        st["tutAfterBack"] = frame.evaluate("() => document.getElementById('ov-tutorial').classList.contains('hidden')")
    # exit event -> save
    pg.evaluate("() => window.hostEvent('lifecycle.destroy',{})"); pg.wait_for_timeout(300)
    st["hostLog"] = hostLog[:12]
    st["errors"] = errors
    print(json.dumps({"embed": game, **st}, ensure_ascii=False))
    ctx.close(); b.close()
    return st


if __name__ == "__main__":
    srv = serve()
    try:
        with sync_playwright() as p:
            test_top(p, "golf", "/work/piggmong-games/golf/onestore/index.html", golf_flow)
            test_top(p, "cafe", "/work/piggmong-games/cafe/onestore/index.html", cafe_flow)
            test_embed(p, "golf", "/work/piggmong-games/golf/onestore/index.html", golf_flow)
            test_embed(p, "cafe", "/work/piggmong-games/cafe/onestore/index.html", cafe_flow)
    finally:
        srv.shutdown()
