#!/usr/bin/env python3
"""「인생 2회차 — 이번 생엔 다르게」 원스토어 Web 상품(H5) 전용 실행 주소 생성.

life/index.html 을 원본 그대로 두고, 원스토어 ONEconsole Web 상품 가이드(H5 Game SDK v1.2.0)가
요구하는 대응만 더해 life/onestore/index.html 로 저장한다 (게임 로직·데이터·밸런스는 원본과 동일).

추가되는 것:
 1) <base href="../"> — onestore/ 하위에서도 assets/·js/·icon 을 그대로 찾도록 (원본 경로 수정 없음)
 2) ONE store H5 Game SDK v1.2.0 안전 래퍼 (iframe 안에서만 로드, 실패·미지원 시 조용히 폴백)
    - initializeAsync → setLoadingProgress(100) → startGameAsync
    - pause / resume / exit / onBackPressed 리스너 연결
    - safeArea → CSS 변수(--os-t/-r/-b/-l)
 3) 백그라운드 전환 시 사운드 일시정지, 복귀 시 재개, 뒤로가기(시트·모달 닫기 → 기록부로)
 4) 이용등급 안내(전체이용가 · IARC 자체등급분류 결과에 맞춰 조정)
 5) PWA 매니페스트·서비스워커 제거(하위 경로 404·구버전 캐시 방지)
 6) 인앱광고(IAA) 절제형 슬롯
    - 전면: 환생 전환 1회 (sdk.ads.showInterstitialAsync) · 지면 ID 없으면 요청하지 않음
    - 보상형: 재도전·타임머신 되감기·만약 그때 회귀 (sdk.ads.showRewardedAsync) · ID 없으면 게임이 자체 대체 지급
    * 지면 ID는 tools/onestore_ads.json 의 "life": {interstitial, rewarded} 에서 읽는다. 가짜 ID 금지.
"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)  # work/piggmong-games
ADS_CONFIG_PATH = os.path.join(HERE, "onestore_ads.json")


def load_life_ads():
    cfg = {"interstitial": "", "rewarded": "", "minIntervalSec": 90, "maxPerSession": 6, "minFirstDelaySec": 15}
    try:
        loaded = json.load(open(ADS_CONFIG_PATH, encoding="utf-8"))
        for k in ("minIntervalSec", "maxPerSession", "minFirstDelaySec"):
            if isinstance(loaded.get(k), (int, float)):
                cfg[k] = loaded[k]
        v = (loaded.get("life") or {}).get("interstitial")
        if isinstance(v, str):
            cfg["interstitial"] = v.strip()
        r = (loaded.get("life") or {}).get("rewarded")
        if isinstance(r, str):
            cfg["rewarded"] = r.strip()
    except FileNotFoundError:
        pass
    return json.dumps({"interstitialId": cfg["interstitial"], "minIntervalSec": cfg["minIntervalSec"],
                       "maxPerSession": cfg["maxPerSession"], "minFirstDelaySec": cfg["minFirstDelaySec"],
                       "rewardedId": cfg["rewarded"]}, ensure_ascii=False)


SDK_WRAPPER = r'''<!-- ONE store Web 상품(H5) 대응: 원스토어 앱 안(iframe)에서만 H5 Game SDK v1.2.0을 불러온다.
     일반 브라우저에서 직접 열면 SDK를 요청하지 않고 그대로 동작한다(실패·차단 시에도 조용히 폴백). -->
<script>
(function(){
  'use strict';
  var OS=window.__onestore={sdk:null,info:null,ready:false,paused:false,hooks:null,sdkLoaded:false,
    adsSupported:false,adShowing:false,adLastAt:0,adCount:0,adLog:[]};
  var SDK_URL='https://h5sdk.onestore.net/lib/v1.2.0/onestore-h5-sdk.min.js';
  /* 인앱 광고(IAA) 설정 — tools/onestore_ads.json 의 life 값으로 채운다. 빈 문자열이면 요청하지 않는다. */
  var AD_CFG=__ONESTORE_AD_CONFIG__;
  OS.adConfig=AD_CFG;
  var bootAt=Date.now();
  OS.pause=function(reason){ if(OS.paused) return; OS.paused=true; try{ if(OS.hooks&&OS.hooks.pause) OS.hooks.pause(reason); }catch(e){} };
  OS.resume=function(ev){ if(!OS.paused) return; OS.paused=false; try{ if(OS.hooks&&OS.hooks.resume) OS.hooks.resume(ev||{}); }catch(e){} };
  OS.save=function(){ try{ if(OS.hooks&&OS.hooks.save) OS.hooks.save(); }catch(e){} };
  OS.back=function(){ try{ return !!(OS.hooks&&OS.hooks.back&&OS.hooks.back()); }catch(e){ return false; } };
  OS.applySafeArea=function(sa){
    if(!sa||!document.documentElement||!document.documentElement.style) return;
    var st=document.documentElement.style;
    ['top','right','bottom','left'].forEach(function(k){
      var n=Number(sa[k]); if(isFinite(n)&&n>0) st.setProperty('--os-'+k.charAt(0),Math.round(n)+'px');
    });
  };
  OS.noteAd=function(reason,status,fail){ try{ OS.adLog.push({at:Date.now(),reason:reason||'',status:status,fail:fail||''}); if(OS.adLog.length>10) OS.adLog.shift(); }catch(e){} };
  /* ─── 전면 광고: 사망 → 환생 전환 1회 (90초 쿨다운 · 세션 6회 · 첫 노출 15초 후) ─── */
  OS.canShowInterstitial=function(){
    try{
      if(!OS.adsSupported) return false;
      if(!AD_CFG||!AD_CFG.interstitialId) return false;
      if(OS.adShowing) return false;
      if(OS.adCount>=(AD_CFG.maxPerSession||6)) return false;
      var now=Date.now();
      if(now-bootAt<(AD_CFG.minFirstDelaySec||15)*1000) return false;
      if(OS.adLastAt&&(now-OS.adLastAt)<(AD_CFG.minIntervalSec||90)*1000) return false;
      return true;
    }catch(e){ return false; }
  };
  OS.showInterstitial=function(reason){
    try{
      if(!OS.canShowInterstitial()) return false;
      var ads=OS.sdk&&OS.sdk.ads;
      if(!ads||typeof ads.showInterstitialAsync!=='function') return false;
      OS.adShowing=true; OS.adCount++; OS.adLastAt=Date.now();
      var p;
      try{ p=ads.showInterstitialAsync({placementId:AD_CFG.interstitialId}); }
      catch(e){ OS.adShowing=false; OS.noteAd(reason,'failed',(e&&e.reason)||'exception'); return true; }
      Promise.resolve(p).then(function(r){
        OS.adShowing=false;
        OS.noteAd(reason,(r&&r.status)||'unknown',(r&&r.reason)||'');
        try{ if(r&&r.status==='completed'&&typeof ads.loadInterstitial==='function') ads.loadInterstitial({placementId:AD_CFG.interstitialId}); }catch(e){}
      },function(e){ OS.adShowing=false; OS.noteAd(reason,'failed',(e&&e.reason)||'exception'); });
      return true;
    }catch(e){ try{ OS.adShowing=false; }catch(_){} return false; }
  };
  /* ─── 보상형 광고(재도전 · 타임머신 되감기 · 만약 그때 회귀): 지면 ID 없으면 게임이 즉시 지급 ─── */
  OS.canShowRewarded=function(){
    try{
      if(!OS.adsSupported) return false;
      if(!AD_CFG||!AD_CFG.rewardedId) return false;
      if(OS.adShowing) return false;
      var ads=OS.sdk&&OS.sdk.ads;
      if(!ads||typeof ads.showRewardedAsync!=='function') return false;
      return true;
    }catch(e){ return false; }
  };
  OS.showRewarded=function(reason,onReward){
    var done=function(ok,why){ try{ if(typeof onReward==='function') onReward(!!ok,why||''); }catch(e){} };
    try{
      if(!OS.canShowRewarded()){ done(false,'unavailable'); return false; }
      var ads=OS.sdk.ads;
      OS.adShowing=true; OS.adCount++; OS.adLastAt=Date.now();
      var p;
      try{ p=ads.showRewardedAsync({placementId:AD_CFG.rewardedId}); }
      catch(e){ OS.adShowing=false; OS.noteAd(reason,'failed',(e&&e.reason)||'exception'); done(false,'exception'); return true; }
      Promise.resolve(p).then(function(r){
        OS.adShowing=false;
        var ok=!!(r&&(r.status==='completed'||r.status==='rewarded'||r.rewarded===true));
        OS.noteAd(reason, ok?'completed':((r&&r.status)||'unknown'), (r&&r.reason)||'');
        done(ok,(r&&r.reason)||'');
      },function(e){ OS.adShowing=false; OS.noteAd(reason,'failed',(e&&e.reason)||'exception'); done(false,'exception'); });
      return true;
    }catch(e){ try{ OS.adShowing=false; }catch(_){} done(false,'exception'); return false; }
  };
  var embedded=false; try{ embedded=window.self!==window.top; }catch(e){ embedded=true; }
  if(!embedded) return;
  import(SDK_URL).then(function(m){
    if(!m||typeof m.createSDK!=='function') return null;
    var sdk; try{ sdk=m.createSDK(); }catch(e){ return null; }
    OS.sdk=sdk; OS.sdkLoaded=true;
    try{ sdk.on('pause',function(ev){ OS.pause('sdk:'+((ev&&ev.reason)||'background')); }); }catch(e){}
    try{ sdk.on('resume',function(ev){ OS.resume(ev); }); }catch(e){}
    try{ sdk.on('exit',function(){ OS.save(); }); }catch(e){}
    try{ if(typeof sdk.onBackPressed==='function') sdk.onBackPressed(function(){ return OS.back()===true; }); }catch(e){}
    return Promise.resolve().then(function(){ return sdk.initializeAsync(); }).then(function(info){
      if(!info||info.err) return null;
      OS.info=info;
      OS.applySafeArea(info.safeArea);
      try{ OS.adsSupported=!!(sdk.ads&&typeof sdk.ads.isSupported==='function'&&sdk.ads.isSupported('interstitial')); }catch(e){ OS.adsSupported=false; }
      try{ sdk.setLoadingProgress(100); }catch(e){}
      return Promise.resolve().then(function(){ return sdk.startGameAsync(); }).then(function(){
        OS.ready=true;
        try{ if(OS.adsSupported&&AD_CFG&&AD_CFG.interstitialId&&sdk.ads&&typeof sdk.ads.loadInterstitial==='function') sdk.ads.loadInterstitial({placementId:AD_CFG.interstitialId}); }catch(e){}
      },function(){ OS.ready=true; });
    }).catch(function(){ /* 호스트 응답 없음: 일반 브라우저처럼 동작 */ });
  }).catch(function(){ /* CDN 차단·로드 실패: SDK 없이 일반 브라우저처럼 동작 */ });
})();
</script>
'''

OS_CSS = r'''
/* ─── ONE store Web 상품 대응: SDK safeArea(여백) + 이용등급 안내 ─── */
:root{ --os-t:0px; --os-r:0px; --os-b:0px; --os-l:0px; }
#app{ padding-top:var(--os-t); padding-right:var(--os-r); padding-bottom:var(--os-b); padding-left:var(--os-l); }
.os-rating{display:flex;align-items:center;justify-content:center;gap:6px;font-size:10.5px;color:#e6dac2;letter-spacing:.01em;line-height:1.2}
.os-rating .osk{font-weight:800}
.os-rating b{display:inline-block;background:#2f6a55;color:#fff;border-radius:5px;padding:2px 7px 3px;font-size:10.5px;font-weight:800;letter-spacing:.02em;forced-color-adjust:none;-webkit-forced-color-adjust:none}
.os-rating .osn{color:#bfb39c}
'''

OS_RATING_HTML = """      <div class="os-rating" id="os-rating" role="note" aria-label="이용등급">
        <span class="osk">이용등급</span><b id="os-rating-grade">전체이용가</b><span class="osn">원스토어 자체등급분류</span>
      </div>
"""

OS_HOOKS_JS = r'''
/* ═══════════ ONE store Web 상품 연동 (H5 SDK 훅 · 백그라운드 일시정지 · 뒤로가기 · 절제형 광고) ═══════════ */
(function(){
  var OS=window.__onestore; if(!OS) return;
  OS.hooks={
    pause:function(){ try{ window.__LIFE && window.__LIFE.pause && window.__LIFE.pause(); }catch(_){ } },
    resume:function(){ try{ window.__LIFE && window.__LIFE.resume && window.__LIFE.resume(); }catch(_){ } },
    save:function(){ try{ window.__LIFE && window.__LIFE.save && window.__LIFE.save(); }catch(_){ } },
    back:function(){ try{ return !!(window.__LIFE && window.__LIFE.back && window.__LIFE.back()); }catch(_){ return false; } }
  };
  document.addEventListener('visibilitychange', function(){ if(document.hidden) OS.pause('hidden'); else OS.resume({}); });
  window.addEventListener('pagehide', function(){ OS.save(); });
})();
'''


def rep(s, old, new, count=1, label=""):
    n = s.count(old)
    assert n == count, f"[{label}] expected {count} occurrence(s), found {n}: {old[:80]!r}"
    return s.replace(old, new)


def build():
    src = open(os.path.join(ROOT, "life/index.html"), encoding="utf-8").read()
    s = src
    assert 'id="os-rating"' not in s, "life 원본에 이미 이용등급 자리가 있음"
    # 1) base href: onestore/ 하위에서도 ../assets, ../js 를 그대로 찾는다
    s = rep(s, '<meta charset="utf-8">\n', '<meta charset="utf-8">\n<base href="../">\n', label="life:base")
    # 2) manifest 제거 · og:url 조정
    s = rep(s, '<link rel="manifest" href="./manifest.json">\n', '', label="life:manifest")
    s = rep(s, 'content="https://byeongcheol2112-ops.github.io/piggmong-games/life/"',
            'content="https://byeongcheol2112-ops.github.io/piggmong-games/life/onestore/"', label="life:ogurl")
    # 3) CSS · 이용등급
    s = rep(s, '</style>\n</head>', OS_CSS + '</style>\n</head>', label="life:css")
    s = rep(s, '      <div class="streak" id="streakBadge"></div>\n',
            OS_RATING_HTML + '      <div class="streak" id="streakBadge"></div>\n', label="life:rating")
    # 4) SDK 래퍼(광고 설정 치환)
    s = rep(s, '</head>', '</head>\n' + SDK_WRAPPER, label="life:sdkhead")
    s = rep(s, '__ONESTORE_AD_CONFIG__', load_life_ads(), label="life:adconfig")
    # 5) PWA 서비스워커 등록 블록 제거
    s, n = re.subn(r"\n<script>\n/\* PWA 서비스워커 등록.*?</script>\n", "\n", s, flags=re.S)
    assert n == 1, f"[life:sw] service worker block count={n}"
    # 6) SDK 훅 — 반드시 <script> 태그로 감싼다(텍스트로 본문에 노출되지 않도록)
    s = rep(s, '</body>\n</html>', '<script>' + OS_HOOKS_JS + '</script>\n</body>\n</html>', label="life:hooks")
    out = os.path.join(ROOT, "life/onestore/index.html")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, "w", encoding="utf-8").write(s)
    return out, len(s)


if __name__ == "__main__":
    path, n = build()
    print("wrote", os.path.relpath(path, ROOT), f"({n:,} chars)")
