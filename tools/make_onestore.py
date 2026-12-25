#!/usr/bin/env python3
"""원스토어 Web 상품(H5) 전용 실행 주소 생성 스크립트.

golf/index.html, cafe/index.html, tidy/index.html 을 원본 그대로 복사한 뒤, 원스토어 ONEconsole
Web 상품 가이드(onestore-dev.gitbook.io/dev/tools/web-sdk, v1.2.0)가 요구하는
웹게임 대응만 덧붙여 golf/onestore/index.html, cafe/onestore/index.html, tidy/onestore/index.html 로 저장한다.

추가되는 것 (게임 로직·저장 키·밸런스는 원본과 동일):
  1) ONE store H5 Game SDK v1.2.0 안전 래퍼 (iframe 안에서만 로드, 실패·미지원 시 조용히 폴백)
     - initializeAsync -> setLoadingProgress(100) -> startGameAsync
     - pause / resume / exit / onBackPressed 리스너 연결
     - safeArea -> CSS 변수(--os-t/-r/-b/-l)
  2) 백그라운드 전환 시 게임 루프·사운드 일시정지, 복귀 시 재개
  3) 타이틀의 작은 이용등급 안내 영역(문구는 IARC 자체등급분류 결과에 맞춰 확정)
  4) PWA 서비스워커·매니페스트 제거(하위 경로 404·구버전 캐시 방지), 아이콘 경로 상대 조정
  5) 인앱광고(IAA) 전면 광고: ONEstore Web SDK v1.2.0 `sdk.ads.showInterstitialAsync({placementId})`
     - 지면 ID(placementId)는 tools/onestore_ads.json 에서 읽는다. 빈 값이면 광고를 요청하지 않는다.
     - 노출 시점은 게임의 자연스러운 화면 전환(골프: 환생 버튼 / 카페: 재오픈·주간 정산)이고,
       간격·세션 횟수·첫 노출 지연으로 과노출을 막는다. 실패·미로드·일반 브라우저는 조용히 넘어간다.

원본 golf/index.html · cafe/index.html 은 건드리지 않는다.
"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
ADS_CONFIG_PATH = os.path.join(HERE, "onestore_ads.json")


def load_ads_config(game):
    """tools/onestore_ads.json → 이 게임에 넣을 전면 광고 설정.

    지면 ID가 비어 있으면(ONEconsole [수익화 > 인앱 광고] 발급 전) 광고 요청을 하지 않는다.
    가짜 ID를 넣지 않는다. (tidy는 보상형 광고 자리 rewardedId를 추가로 읽는다 — golf/cafe 출력은 그대로)
    """
    cfg = {"golf": {"interstitial": "", "rewarded": ""},
           "cafe": {"interstitial": "", "rewarded": ""},
           "tidy": {"interstitial": "", "rewarded": ""},
           "minIntervalSec": 90, "maxPerSession": 6, "minFirstDelaySec": 15}
    try:
        loaded = json.load(open(ADS_CONFIG_PATH, encoding="utf-8"))
        for k in ("minIntervalSec", "maxPerSession", "minFirstDelaySec"):
            if isinstance(loaded.get(k), (int, float)):
                cfg[k] = loaded[k]
        for g in ("golf", "cafe", "tidy"):
            v = (loaded.get(g) or {}).get("interstitial")
            if isinstance(v, str):
                cfg[g]["interstitial"] = v.strip()
            r = (loaded.get(g) or {}).get("rewarded")
            if isinstance(r, str):
                cfg[g]["rewarded"] = r.strip()
    except FileNotFoundError:
        pass
    out = {"interstitialId": cfg[game]["interstitial"],
           "minIntervalSec": cfg["minIntervalSec"],
           "maxPerSession": cfg["maxPerSession"],
           "minFirstDelaySec": cfg["minFirstDelaySec"]}
    if game == "tidy":
        out["rewardedId"] = cfg["tidy"]["rewarded"]
    return json.dumps(out, ensure_ascii=False)


SDK_WRAPPER = r'''<!-- ONE store Web 상품(H5) 대응: 원스토어 앱 안(iframe)에서만 H5 Game SDK v1.2.0을 불러온다.
     일반 브라우저에서 직접 열면 SDK를 요청하지 않고 그대로 동작한다(실패·차단 시에도 조용히 폴백). -->
<script>
(function(){
  'use strict';
  var OS=window.__onestore={sdk:null,info:null,ready:false,paused:false,hooks:null,sdkLoaded:false,
    adsSupported:false,adShowing:false,adLastAt:0,adCount:0,adLog:[]};
  var SDK_URL='https://h5sdk.onestore.net/lib/v1.2.0/onestore-h5-sdk.min.js';
  /* 전면 광고(IAA) 설정 — make_onestore.py가 tools/onestore_ads.json 값으로 채운다.
     interstitialId가 빈 문자열이면 광고를 요청하지 않는다(ONEconsole 발급 전). */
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
  /* ─── 전면 광고(IAA): sdk.ads.showInterstitialAsync({placementId}) ───
     - 게임 흐름을 기다리게 하지 않는다: 호출 즉시 반환, 광고 결과는 비동기로 기록만 한다.
     - SDK 미로드·일반 브라우저·미지원·지면 ID 미발급·no_fill·ad_opt_out·타임아웃 모두 조용히 넘어간다.
     - 과노출 방지: 첫 노출 지연 · 연속 노출 최소 간격 · 세션당 최대 횟수. */
  OS.noteAd=function(reason,status,fail){ try{ OS.adLog.push({at:Date.now(),reason:reason||'',status:status,fail:fail||''}); if(OS.adLog.length>10) OS.adLog.shift(); }catch(e){} };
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
      /* 광고 지원 판정은 initializeAsync() 이후에 확정된다(이전 값은 낙관적). */
      try{ OS.adsSupported=!!(sdk.ads&&typeof sdk.ads.isSupported==='function'&&sdk.ads.isSupported('interstitial')); }catch(e){ OS.adsSupported=false; }
      try{ sdk.setLoadingProgress(100); }catch(e){}
      return Promise.resolve().then(function(){ return sdk.startGameAsync(); }).then(function(){
        OS.ready=true;
        /* 사전 로딩(선택): 첫 노출 대기 시간을 줄인다. 실패·미지원은 무시. */
        try{ if(OS.adsSupported&&AD_CFG&&AD_CFG.interstitialId&&sdk.ads&&typeof sdk.ads.loadInterstitial==='function') sdk.ads.loadInterstitial({placementId:AD_CFG.interstitialId}); }catch(e){}
      },function(){ OS.ready=true; });
    }).catch(function(){ /* 호스트 응답 없음(timeout 등): 일반 브라우저처럼 동작 */ });
  }).catch(function(){ /* CDN 차단·로드 실패: SDK 없이 일반 브라우저처럼 동작 */ });
})();
</script>
'''

GOLF_CSS = r'''
/* ─── ONE store Web 상품 대응: SDK safeArea(여백) + 이용등급 안내 ─── */
:root{ --os-t:0px; --os-r:0px; --os-b:0px; --os-l:0px; }
#app{ padding-top:max(env(safe-area-inset-top, 0px), var(--os-t)); padding-bottom:max(env(safe-area-inset-bottom, 0px), var(--os-b));
  padding-left:var(--os-l); padding-right:var(--os-r); }
.ov{ padding-top:calc(18px + max(env(safe-area-inset-top, 0px), var(--os-t)));
  padding-bottom:calc(14px + max(env(safe-area-inset-bottom, 0px), var(--os-b))); }
#ov-title{ padding:var(--os-t) var(--os-r) 0 var(--os-l); }
#btn-help-title{ top:calc(10px + max(env(safe-area-inset-top, 0px), var(--os-t))); }
#ov-tutorial{ padding:calc(12px + max(env(safe-area-inset-top, 0px), var(--os-t))) 14px calc(12px + max(env(safe-area-inset-bottom, 0px), var(--os-b))); }
.os-rating{display:flex;align-items:center;justify-content:center;gap:6px;margin:3px 0 8px;font-family:Pretendard,sans-serif;font-size:10px;color:#cfe3d5;letter-spacing:.01em;line-height:1.2}
.os-rating .osn{color:#9db8a9}
.os-rating b{display:inline-block;background:#2f8a55;color:#fff;border-radius:4px;padding:1.5px 7px 2.5px;font-family:"Do Hyeon",Pretendard,sans-serif;font-size:10.5px;font-weight:400;letter-spacing:.03em;forced-color-adjust:none;-webkit-forced-color-adjust:none}
'''

GOLF_RATING_HTML = r'''      <!-- 이용등급: IARC 자체등급분류 설문 결과가 나오면 id="os-rating-grade" 문구를 그 값으로 맞춘다 -->
      <div class="os-rating" id="os-rating" role="note" aria-label="이용등급">
        <span>이용등급</span><b id="os-rating-grade">전체이용가</b><span class="osn">원스토어 자체등급분류</span>
      </div>
'''

GOLF_HOOKS_JS = r'''
/* ═══════════ ONE store Web 상품 연동 (H5 SDK 훅 · 백그라운드 일시정지) ═══════════ */
(function(){
  var OS=window.__onestore; if(!OS) return;
  OS.hooks={
    pause:function(){ OS_PAUSED=true; try{SFX.pause();}catch(_){} },
    resume:function(){ OS_PAUSED=false; try{SFX.resume();}catch(_){} },
    save:function(){ try{ if(typeof R!=='undefined' && R && phase!=='idle' && phase!=='rounddone') saveRound(); }catch(_){} },
    back:function(){
      try{
        if(tutOpen()){ TUT.pending=null; hideOv('ov-tutorial'); return true; }
        if(!$('ov-badges').classList.contains('hidden')){ hideOv('ov-badges'); return true; }
        if(!$('ov-upgrade').classList.contains('hidden')){ hideOv('ov-upgrade'); refreshTitle(); return true; }
        if(!$('ov-holedone').classList.contains('hidden')){ $('btn-nexthole').click(); return true; }
        if(!$('ov-result').classList.contains('hidden')){ $('btn-home').click(); return true; }
      }catch(_){}
      return false;
    }
  };
  /* 전면 광고(IAA): 결과 화면에서 '환생하고 강화하기'를 누를 때(환생 시점) 1회 — 화면 전환은 즉시 진행하고 광고는 비동기로 띄운다.
     실패·미로드·일반 브라우저면 아무 일도 없이 그대로 강화 화면이 뜬다. */
  try{
    var rb=$('btn-rebirth'), rbOld=rb&&rb.onclick;
    if(rb) rb.onclick=function(ev){ if(rbOld) rbOld.call(this,ev); try{ OS.showInterstitial('rebirth'); }catch(_){} };
  }catch(_){}
  document.addEventListener('visibilitychange', function(){ if(document.hidden) OS.pause('hidden'); else OS.resume({}); });
  window.addEventListener('pagehide', function(){ OS.save(); });
})();
'''

CAFE_CSS = r'''
/* ─── ONE store Web 상품 대응: SDK safeArea(여백) + 이용등급 안내 ─── */
:root{ --os-t:0px; --os-r:0px; --os-b:0px; --os-l:0px; }
:root{ --top-inset: max(env(safe-area-inset-top, 0px), var(--os-t)); }
body{ padding-left:var(--os-l); padding-right:var(--os-r); padding-bottom:var(--os-b); }
.title-top{ justify-content:space-between; align-items:center; gap:8px; }
.os-rating{display:inline-flex;align-items:center;gap:6px;padding:4px 10px 4px 9px;border-radius:999px;
  background:#2b1a10;border:1.5px solid var(--brass-ink);color:#e8d9c1;font-family:var(--jua);font-size:11.5px;
  line-height:1;box-shadow:0 2px 0 #120a04, inset 0 1px 0 rgba(255,255,255,.12);white-space:nowrap}
.os-rating .osk{color:#cdbda6;font-size:10.5px}
.os-rating b{display:inline-block;background:#2f8a55;color:#fff;border-radius:5px;padding:2px 7px 3px;font-size:11.5px;font-weight:400;letter-spacing:-.01em;forced-color-adjust:none;-webkit-forced-color-adjust:none}
.os-rating .osn{display:none}
'''

CAFE_RATING_HTML = r'''      <!-- 이용등급: IARC 자체등급분류 설문 결과가 나오면 id="os-rating-grade" 문구를 그 값으로 맞춘다 -->
      <div class="os-rating" id="os-rating" role="note" aria-label="이용등급">
        <span class="osk">이용등급</span><b id="os-rating-grade">전체이용가</b><span class="osn">원스토어 자체등급분류</span>
      </div>
'''

CAFE_HOOKS_JS = r'''
/* ═══════════ ONE store Web 상품 연동 (H5 SDK 훅 · 백그라운드 일시정지) ═══════════ */
(function(){
  var OS=window.__onestore; if(!OS) return;
  OS.hooks={
    pause:function(){
      try{ sfx.suspend(); }catch(_){}
      try{ if(state.screen==='play' && state.dayR && !state.dayR.ended && !state.dayR.paused) pauseGame(); }catch(_){}
    },
    resume:function(){ try{ sfx.resumeAudio(); }catch(_){} },
    save:function(){ try{ saveRun(); }catch(_){} },
    back:function(){
      try{
        if(tutorialOpen()){ closeTutorial(false); return true; }
        var open=document.querySelector('.modal.open');
        if(open){ if(open.id==='pauseModal') resumeGame(); else closeModal(open.id); return true; }
        if(state.screen==='play'){ pauseGame(); return true; }
      }catch(_){}
      return false;
    }
  };
  /* 전면 광고(IAA): 폐업·완주 결과 화면의 '다시 오픈하기'(재오픈 시점)와 7일차 주간 정산 넘어가기(영업 마감 시점)에서 요청.
     화면 전환은 즉시 진행하고 광고는 비동기로 띄운다 — 실패·미로드·일반 브라우저·과노출(쿨타임)은 조용히 넘어간다. */
  try{
    var againBtn=document.getElementById('btnResultAgain');
    if(againBtn) againBtn.addEventListener('click', function(){ try{ OS.showInterstitial('reopen'); }catch(_){} });
    var settleBtn=document.getElementById('btnSettleNext');
    if(settleBtn) settleBtn.addEventListener('click', function(){ try{ OS.showInterstitial('settle'); }catch(_){} });
  }catch(_){}
  document.addEventListener('visibilitychange', function(){ if(document.hidden) OS.pause('hidden'); else OS.resume({}); });
  window.addEventListener('pagehide', function(){ OS.save(); });
})();
'''

SW_BLOCK_RE = re.compile(
    r"\n<!-- PWA 서비스워커 등록[^\n]*-->\n<script>\nif \('serviceWorker' in navigator.*?</script>\n", re.S)


# ─── tidy 전용 확장: 보상형 광고 자리(rewardedId) ───
# SDK_WRAPPER(골프·카페 공용)는 그대로 두고, tidy 페이지에만 아래 보상형 광고 래퍼를 덧붙인다.
REWARDED_EXT = r'''  /* ─── 보상형 광고(힌트 등): sdk.ads.showRewardedAsync({placementId}) ───
     - 지면 ID(rewardedId) 발급 전에는 canShowRewarded()가 false → 게임의 자체 대체 동작(자리 예약)으로 진행된다.
     - status가 완료/completed/rewarded일 때만 onReward(true). 실패·미로드·예외는 onReward(false, 이유)로 조용히 통보. */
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
'''
EMBED_ANCHOR = "  var embedded=false; try{ embedded=window.self!==window.top; }catch(e){ embedded=true; }\n"
assert SDK_WRAPPER.count(EMBED_ANCHOR) == 1, "SDK_WRAPPER embed anchor"
TIDY_SDK_WRAPPER = SDK_WRAPPER.replace(EMBED_ANCHOR, REWARDED_EXT + EMBED_ANCHOR)

TIDY_CSS = r'''
/* ─── ONE store Web 상품 대응: SDK safeArea(여백) + 이용등급 안내 ─── */
:root{ --os-t:0px; --os-r:0px; --os-b:0px; --os-l:0px; }
#app{ padding-top:var(--os-t); padding-right:var(--os-r); padding-bottom:var(--os-b); padding-left:var(--os-l); }
.os-rating{display:inline-flex;align-items:center;gap:6px;margin-top:10px;font-size:10.5px;color:#8b735d;letter-spacing:.01em;line-height:1.2}
.os-rating .osk{font-weight:800}
.os-rating b{display:inline-block;background:#23a085;color:#fff;border-radius:5px;padding:2px 7px 3px;font-size:10.5px;font-weight:800;letter-spacing:.02em;forced-color-adjust:none;-webkit-forced-color-adjust:none}
.os-rating .osn{color:#a58d76}
'''

TIDY_RATING_HTML = """      <!-- 이용등급: IARC 자체등급분류 설문 결과가 나오면 id="os-rating-grade" 문구를 그 값으로 맞춘다 -->
      <div class="os-rating" id="os-rating" role="note" aria-label="이용등급">
        <span class="osk">이용등급</span><b id="os-rating-grade">전체이용가</b><span class="osn">원스토어 자체등급분류</span>
      </div>
"""

TIDY_HOOKS_JS = r'''
/* ═══════════ ONE store Web 상품 연동 (H5 SDK 훅 · 백그라운드 일시정지 · 전면/보상형 광고) ═══════════ */
(function(){
  var OS=window.__onestore; if(!OS) return;
  OS.hooks={
    pause:function(){ try{ window.__T.osPause(); SFX.suspend(); }catch(_){} },
    resume:function(){ try{ SFX.resumeAudio(); window.__T.osResume(); }catch(_){} },
    save:function(){ try{ window.__T.saveProgress(); }catch(_){} },
    back:function(){ try{ return window.__T.osBack()===true; }catch(_){ return false; } }
  };
  /* 전면 광고(IAA): 클리어 화면의 '다음 스테이지'·'다시 하기', 실패 화면의 '다시 도전'에서 요청.
     화면 전환은 즉시 진행하고 광고는 비동기로 띄운다 — 실패·미로드·일반 브라우저·과노출(쿨타임)은 조용히 넘어간다.
     (힌트 보상형은 게임 코드가 OS.canShowRewarded()/OS.showRewarded('hint', cb)로 직접 처리한다.) */
  try{
    ['btnNext','btnReplay','btnFailRetry'].forEach(function(id){
      var el=document.getElementById(id);
      if(el) el.addEventListener('click', function(){ try{ OS.showInterstitial(id); }catch(_){} });
    });
  }catch(_){}
  document.addEventListener('visibilitychange', function(){ if(document.hidden) OS.pause('hidden'); else OS.resume({}); });
  window.addEventListener('pagehide', function(){ OS.save(); });
})();
'''


def rep(s, old, new, count=1, label=""):
    n = s.count(old)
    assert n == count, f"[{label}] expected {count} occurrence(s), found {n}: {old[:70]!r}"
    return s.replace(old, new)


def common_head(s, base, label, wrapper=SDK_WRAPPER):
    s = rep(s, '<link rel="manifest" href="./manifest.json">\n', '', label=label + ":manifest")
    s = rep(s, 'href="./icon-192.png"', 'href="../icon-192.png"', label=label + ":icon192")
    s = rep(s, 'href="./icon-180.png"', 'href="../icon-180.png"', label=label + ":icon180")
    s = rep(s, f'content="https://byeongcheol2112-ops.github.io/piggmong-games/{base}/"',
            f'content="https://byeongcheol2112-ops.github.io/piggmong-games/{base}/onestore/"', label=label + ":ogurl")
    # head 맨 끝: SDK 래퍼 + (스타일은 호출부에서 </style> 앞에 넣는다)
    s = rep(s, '</head>', '</head>\n' + wrapper, label=label + ":head")
    s = rep(s, '__ONESTORE_AD_CONFIG__', load_ads_config(base), label=label + ":adconfig")
    # PWA 서비스워커 등록 스크립트 제거(하위 경로 sw.js 404 · 구버전 캐시 방지)
    s, n = SW_BLOCK_RE.subn("\n", s)
    assert n == 1, f"[{label}] service worker block count={n}"
    return s


def build_golf():
    src = open(os.path.join(ROOT, "golf/index.html"), encoding="utf-8").read()
    s = src
    # 1) CSS
    s = rep(s, '</style>\n<!-- PWA · 공유 메타', GOLF_CSS + '</style>\n<!-- PWA · 공유 메타', label="golf:css")
    # 2) 타이틀 이용등급 안내 (title-logo 뒤, sheet 앞)
    s = rep(s,
            '        <div class="sub2">프로 골퍼 키우기 — 9홀 투어를 살아남아라</div>\n      </div>\n      <div class="sheet">',
            '        <div class="sub2">프로 골퍼 키우기 — 9홀 투어를 살아남아라</div>\n      </div>\n'
            + GOLF_RATING_HTML + '      <div class="sheet">', label="golf:rating")
    # 3) 사운드 일시정지/재개
    s = rep(s, '  let ctx=null,unlocked=false;\n  function ready(){if(typeof AudioContext',
            '  let ctx=null,unlocked=false,paused=false;\n  function ready(){if(paused)return false;if(typeof AudioContext', label="golf:sfx-ready")
    s = rep(s, '  const A={unlock(){if(ready())unlocked=true;},\n    impact(p)',
            '  const A={unlock(){if(ready())unlocked=true;},\n'
            '    pause(){paused=true;try{if(ctx&&ctx.state===\'running\')ctx.suspend().catch(()=>{});}catch(_){}},\n'
            '    resume(){paused=false;try{if(ctx&&ctx.state===\'suspended\')ctx.resume().catch(()=>{});}catch(_){}},\n'
            '    impact(p)', label="golf:sfx-methods")
    # 4) 메인 루프 일시정지
    s = rep(s, "let lastT=0;\nfunction loop(ts){\n  requestAnimationFrame(loop);\n  const t=ts/1000;\n",
            "let lastT=0;\nlet OS_PAUSED=false;\nfunction loop(ts){\n  requestAnimationFrame(loop);\n  const t=ts/1000;\n  if(OS_PAUSED){lastT=t;return;}\n",
            label="golf:loop")
    # 5) SDK 훅 (게임 스크립트 끝, __G 직후)
    s = rep(s,
            "window.__G={get phase(){return phase;},get R(){return R;},get H(){return H;},get puttsim(){return puttsim;},get tutStep(){return TUT.step;},startGame,resumeGame,openTutorial};\n</script>",
            "window.__G={get phase(){return phase;},get R(){return R;},get H(){return H;},get puttsim(){return puttsim;},get tutStep(){return TUT.step;},startGame,resumeGame,openTutorial};\n"
            + GOLF_HOOKS_JS + "</script>", label="golf:hooks")
    # 6) 공통 head
    s = common_head(s, "golf", "golf")
    out = os.path.join(ROOT, "golf/onestore/index.html")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, "w", encoding="utf-8").write(s)
    return out, len(s)


def build_cafe():
    src = open(os.path.join(ROOT, "cafe/index.html"), encoding="utf-8").read()
    s = src
    # 1) CSS
    s = rep(s, '</style>\n<!-- PWA · 공유 메타', CAFE_CSS + '</style>\n<!-- PWA · 공유 메타', label="cafe:css")
    # 2) 타이틀 상단 이용등급 안내 (도움말 버튼 왼쪽)
    s = rep(s,
            '    <div class="title-top">\n      <button class="help-pill" id="btnTitleHelp"',
            '    <div class="title-top">\n' + CAFE_RATING_HTML + '      <button class="help-pill" id="btnTitleHelp"', label="cafe:rating")
    # 3) 사운드 일시정지/재개
    s = rep(s, '  let ctx = null, master = null, buzz = null;\n  function ac(){\n    if (!state.sound) return null;',
            '  let ctx = null, master = null, buzz = null, paused = false;\n  function ac(){\n    if (!state.sound || paused) return null;', label="cafe:sfx-ac")
    s = rep(s, '  return {\n    unlock(){ ac(); },\n    cup(){',
            '  return {\n    unlock(){ ac(); },\n'
            '    suspend(){ paused = true; try{ if (buzz){ try{ buzz.o.stop(); }catch(e){} buzz = null; } if (ctx && ctx.state === \'running\' && ctx.suspend){ try{ var p = ctx.suspend(); if (p && p.catch) p.catch(function(){}); }catch(e){} } }catch(e){} },\n'
            '    resumeAudio(){ paused = false; try{ if (ctx && ctx.state === \'suspended\' && ctx.resume){ try{ var p = ctx.resume(); if (p && p.catch) p.catch(function(){}); }catch(e){} } }catch(e){} },\n'
            '    cup(){', label="cafe:sfx-methods")
    # 4) SDK 훅 (IIFE 끝, __cafe 직후)
    s = rep(s,
            "window.__cafe = { state, tutorial: { openTutorial, closeTutorial, tutState, tutorialSeen } };\n\n})();\n</script>",
            "window.__cafe = { state, tutorial: { openTutorial, closeTutorial, tutState, tutorialSeen } };\n"
            + CAFE_HOOKS_JS + "\n})();\n</script>", label="cafe:hooks")
    # 5) 공통 head
    s = common_head(s, "cafe", "cafe")
    out = os.path.join(ROOT, "cafe/onestore/index.html")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, "w", encoding="utf-8").write(s)
    return out, len(s)


def build_tidy():
    """딱 맞게 정리해! (tidy/) — 원본 tidy/index.html 은 건드리지 않는다."""
    src = open(os.path.join(ROOT, "tidy/index.html"), encoding="utf-8").read()
    s = src
    assert 'id="os-rating"' not in s, "tidy 원본에 이미 이용등급 자리가 있음"
    # 1) CSS (safeArea 여백 + 이용등급 스타일)
    s = rep(s, '</style>\n<!-- PWA · 공유 메타', TIDY_CSS + '</style>\n<!-- PWA · 공유 메타', label="tidy:css")
    # 2) 홈 타이틀 아래 이용등급 안내
    s = rep(s,
            '      <div class="home-tag" data-t="tagline">끌어다 놓으면 착! 정리 완성</div>\n',
            '      <div class="home-tag" data-t="tagline">끌어다 놓으면 착! 정리 완성</div>\n'
            + TIDY_RATING_HTML, label="tidy:rating")
    # 3) SDK 훅 (window.__T 직후 · pause/resume/save/back + 전면광고 트리거)
    s = rep(s, '/*__TIDY_OS_HOOKS__*/', TIDY_HOOKS_JS, label="tidy:hooks")
    # 4) 공통 head (tidy 전용 SDK 래퍼: 보상형 광고 자리 포함)
    s = common_head(s, "tidy", "tidy", wrapper=TIDY_SDK_WRAPPER)
    out = os.path.join(ROOT, "tidy/onestore/index.html")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, "w", encoding="utf-8").write(s)
    return out, len(s)


if __name__ == "__main__":
    for fn in (build_golf, build_cafe, build_tidy):
        path, n = fn()
        print("wrote", os.path.relpath(path, ROOT), f"({n:,} chars)")
