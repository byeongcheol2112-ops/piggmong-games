/* ═══════════════════════════════════════════════════════════════
   「인생 2회차 — 이번 생엔 다르게」 게임 엔진 (v1.0)
   장면 삽화 + 초상 32컷 · 목표 7종 · 이벤트 120+ · 게이트 35 · 사랑 16 · 조언 36
   ═══════════════════════════════════════════════════════════════ */
(function () {
'use strict';

/* ───────── 공용 유틸 ───────── */
var $ = function (id) { return document.getElementById(id); };
var clamp = function (v, a, b) { return Math.max(a, Math.min(b, v)); };
var pick = function (a) { return a[Math.floor(Math.random() * a.length)]; };
var clone = function (o) { return JSON.parse(JSON.stringify(o)); };
var STATN = { iq: '지능', charm: '매력', body: '체력', happy: '행복' };
var STATI = { iq: '🧠', charm: '✨', body: '💪', happy: '☀️' };
var NAMES_F = ['수진', '지영', '은지', '하은', '세라', '민주', '유나', '다은', '소희', '채원'];
var NAMES_M = ['도현', '준호', '민재', '태윤', '성민', '재훈', '현우', '지훈', '우진', '승호'];
/* v15: 평생의 동반자 이름 — 여자 플레이=남성 이름 · 남자 플레이=여성 이름 (인생 회고록의 '곁을 지킨 사람') */
var PARTNER_NAMES = { f: ['지훈', '현우', '민수', '도현', '성민'], m: ['서연', '수진', '지은', '은지', '민지'] };

function fmtMoney(m) {
  m = Math.round(m || 0);
  if (m === 0) return '0원';   // v18: '0만 원' → '0원'
  var neg = m < 0; m = Math.abs(m);
  var s;
  if (m >= 10000) { var eok = Math.floor(m / 10000), man = m % 10000; s = eok + '억' + (man ? ' ' + man.toLocaleString() + '만' : ''); }
  else s = m.toLocaleString() + '만';
  return (neg ? '−' : '') + s + ' 원';
}
/* v15: 단위를 붙여 한 줄에 고정 — '12억 4,010만원' · '−120만원' (성적표 하단 요약 스트립용) */
function fmtMoneyCompact(m) { return fmtMoney(m).replace(/\s+원$/, '원'); }
/* 받침에 따라 조사 고르기 — 지훈과/현우와 · 지훈을/현우를 · 지훈이/현우가 */
function hasBatchim(word) { var w = String(word || '').trim(); if (!w) return false; var c = w.charCodeAt(w.length - 1); return c >= 0xAC00 && c <= 0xD7A3 && ((c - 0xAC00) % 28) > 0; }
function withAnd(name) { return name + (hasBatchim(name) ? '과' : '와'); }
function withObj(name) { return name + (hasBatchim(name) ? '을' : '를'); }
function withSubj(name) { return name + (hasBatchim(name) ? '이' : '가'); }
function todayStr() { var d = new Date(); return d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0'); }
function yesterStr() { var d = new Date(Date.now() - 864e5); return d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0'); }
function store(k, v) { try { if (v === undefined) { return JSON.parse(localStorage.getItem(k) || 'null'); } localStorage.setItem(k, JSON.stringify(v)); } catch (e) { } return null; }

/* ───────── 데이터 정규화 ───────── */
var GOALS = window.GOALS, TIERS = window.TIERS, TITLES = window.TITLES, MEMORY_ITEMS = window.MEMORY_ITEMS, STARTS = window.STARTS;
var LIFE_GATES = window.LIFE_GATES, GATE_REQ = window.LIFE_GATE_REQ, LIFE_LOVE = window.LIFE_LOVE, LIFE_ADVICE = window.LIFE_ADVICE, SPECIAL = window.LIFE_SPECIAL;
var GOAL_KEYS = window.GOAL_KEYS || Object.keys(GOALS);
var GOAL_TABS = window.GOAL_TABS || [{ id: 'all', label: '전체', keys: GOAL_KEYS.concat(['random']) }];
var LIFE_GATES_ADULT = window.LIFE_GATES_ADULT || {}, LIFE_FRIEND = window.LIFE_FRIEND || { minAge: 25, cooldownYears: 3, holdYears: 4, autoAges: [], rules: [] };
var EV = (window.LIFE_EVENTS || []).map(function (a) {
  return { id: a[0], amin: a[1], amax: a[2], scene: a[3], stamp: a[4], title: a[5], text: a[6],
    choices: a[7].map(function (c) { var o = { t: c[0], eff: c[1] || {}, res: c[2] || '' }; if (c[3]) for (var k in c[3]) o[k] = c[3][k]; return o; }),
    opts: a[8] || {} };
});
var ADV = {}; LIFE_ADVICE.forEach(function (a) { ADV[a.id] = a; });
/* v18: 생애 현금흐름 표(관문 즉시 지급 bon · 단계별 연 수입 pay · 생활비 cost) */
var CAREER_FLOW = window.CAREER_FLOW || {};
/* v19: 기존 이벤트 선택지에 '한 방' 리스크(risk) 입히기 */
(window.LIFE_RISK_PATCH || []).forEach(function (p) {
  for (var i = 0; i < EV.length; i++) if (EV[i].id === p.id) { if (EV[i].choices[p.i]) EV[i].choices[p.i].risk = p.risk; break; }
});
var TOTAL_GATES = 0; Object.keys(LIFE_GATES).forEach(function (k) { TOTAL_GATES += LIFE_GATES[k].length; });
var TOTAL_GATES_ADULT = 0; Object.keys(LIFE_GATES_ADULT).forEach(function (k) { TOTAL_GATES_ADULT += LIFE_GATES_ADULT[k].length; });

/* ───────── 나이 × 진로 × 관문 트랙 (v11) ─────────
   30세 시작(startAge === 30)은 10대 관문(수시·정시·내신·입학)을 절대 타지 않고 성인 트랙(LIFE_GATES_ADULT)만 탄다.
   중도 진로 전환·친구 조언 수락도 gatesOf()/msOf()/tagsOf()를 거쳐 같은 트랙을 쓴다. */
/* v18: 30세 시작은 성인 트랙. 14세 시작이라도 30세 이후에 다른 진로로 전환하면 그때부터 성인 관문을 쓴다(adultTrack) */
function adultTrack(s) { return !!(s && (s.startAge === 30 || s.adultTrack)); }
function gatesOf(s, goal) {
  var gk = goal || (s && s.goal);
  if (s && adultTrack(s) && LIFE_GATES_ADULT[gk]) return LIFE_GATES_ADULT[gk];
  return LIFE_GATES[gk];
}
function msOf(s, goal) {
  var g = GOALS[goal || (s && s.goal)];
  return (adultTrack(s) && g.msA) ? g.msA : g.ms;
}
function tagsOf(s) {
  var g = GOALS[s.goal];
  return (adultTrack(s) && g.msTagA) ? g.msTagA : g.msTag;
}

/* ───────── 사운드 (Web Audio API · 외부 파일 0 · 감정별 터치음) ─────────
   ① 또로롱(joy)   — 기쁜·긍정 선택: C5→E5→G5→C6 상승 아르페지오(따뜻한 벨)
   ② 띠링(ponder)  — 고민·갈림길 선택: A4→E5 두 음 차임(맑고 여운 있는 벨)
   ③ 하강음(sad)   — 아쉬운·아픈 선택: E4→C4 부드러운 두 음 하강(자극 없음)
   ④ 틱/종이(tap·page) — 일반 버튼·화면 이동: 아주 가벼운 틱 · 종이 넘김(볼륨 낮게)
   ⑤ 컷신·엔딩(hope·heartbeat·bell·stamp·ding) — 희망·회상·엔딩 톤과 어우러지게 정리
   음소거(muted) 상태에서는 어떤 소리도 만들지 않는다. */
var SFX = (function () {
  var ctx = null, muted = false, out = null;
  var log = [], stats = { played: 0, notes: 0 }, muteHooks = [];
  var BELL = [{ ratio: 2, g: 0.22, d: 0.5, type: 'triangle' }, { ratio: 3.01, g: 0.06, d: 0.3 }];
  /* BGM과 같은 AudioContext를 공유한다(음소거 상태여도 컨텍스트 자체는 만들어 둘 수 있음). */
  function ensureCtx() {
    try {
      if (!ctx) { ctx = new (window.AudioContext || window.webkitAudioContext)(); out = ctx.destination; }
      return ctx;
    } catch (e) { return null; }
  }
  function ac() {
    if (muted) return null;
    var c = ensureCtx(); if (!c) return null;
    try { if (c.state === 'suspended') c.resume(); } catch (e) { }
    return c;
  }
  function record(name) { log.push(name); if (log.length > 120) log.shift(); stats.played++; }
  /* 한 음: 부드러운 어택(linear) → 지수 감쇠. partials로 종·마림바 배음을 얹는다. */
  function voice(c, f, when, dur, gain, o) {
    o = o || {};
    var t0 = c.currentTime + when, atk = o.atk != null ? o.atk : 0.012, i;
    var g = c.createGain();
    g.gain.setValueAtTime(0.0001, t0);
    g.gain.linearRampToValueAtTime(Math.max(0.0002, gain), t0 + atk);
    g.gain.exponentialRampToValueAtTime(0.0001, t0 + dur);
    g.connect(out);
    var osc = c.createOscillator();
    osc.type = o.type || 'sine';
    osc.frequency.setValueAtTime(f, t0);
    if (o.slideTo) osc.frequency.exponentialRampToValueAtTime(o.slideTo, t0 + dur * (o.slideAt || 1));
    osc.connect(g); osc.start(t0); osc.stop(t0 + dur + 0.03);
    stats.notes++;
    var ps = o.partials || [];
    for (i = 0; i < ps.length; i++) {
      var pt = ps[i], pg = c.createGain(), po = c.createOscillator();
      pg.gain.setValueAtTime(0.0001, t0);
      pg.gain.linearRampToValueAtTime(Math.max(0.0001, gain * pt.g), t0 + atk * 0.7);
      pg.gain.exponentialRampToValueAtTime(0.0001, t0 + dur * pt.d);
      pg.connect(out);
      po.type = pt.type || 'sine';
      po.frequency.setValueAtTime(f * pt.ratio, t0);
      po.connect(pg); po.start(t0); po.stop(t0 + dur * pt.d + 0.03);
      stats.notes++;
    }
  }
  /* 종이·바람 소리: 여운 있게 감쇠하는 여과 노이즈 */
  function swish(c, dur, freq, gain, atk, type) {
    var n = Math.max(1, Math.floor(c.sampleRate * dur));
    var buf = c.createBuffer(1, n, c.sampleRate), d = buf.getChannelData(0), i;
    for (i = 0; i < n; i++) { var x = i / n; d[i] = (Math.random() * 2 - 1) * Math.pow(1 - x, 1.6) * Math.min(1, x / Math.max(0.02, atk)); }
    var src = c.createBufferSource(); src.buffer = buf;
    var f = c.createBiquadFilter(); f.type = type || 'bandpass'; f.frequency.value = freq; f.Q.value = 0.7;
    var g = c.createGain(); g.gain.value = gain;
    src.connect(f); f.connect(g); g.connect(out); src.start();
    stats.notes++;
  }
  /* 효과음 길이(초) — 모두 0.45초 이하로 짧고 또렷하게 다듬어 순간 음악(프레이즈)과 뒤섞이지 않는다 */
  var DURATIONS = { joy: 0.42, ponder: 0.43, sad: 0.43, tap: 0.045, page: 0.14, stamp: 0.18, ding: 0.40, bell: 0.42, hope: 0.42, heartbeat: 0.40, roll: 0.35 };
  var api = {
    DURATIONS: DURATIONS,
    /* ① 기쁜·긍정 선택 — 또로롱 (C5→E5→G5→C6) · 0.42초 */
    joy: function () {
      var c = ac(); if (!c) return false;
      var seq = [[523.25, 0, 0.22, 0.10], [659.25, 0.05, 0.24, 0.105], [783.99, 0.10, 0.25, 0.11], [1046.5, 0.16, 0.26, 0.115]];
      for (var i = 0; i < seq.length; i++) voice(c, seq[i][0], seq[i][1], seq[i][2], seq[i][3], { type: 'sine', atk: 0.006, partials: BELL });
      voice(c, 1567.98, 0.20, 0.22, 0.026, { type: 'sine', atk: 0.01 });
      record('joy'); return true;
    },
    /* ② 고민·갈림길 선택 — 띠링 (A4→E5) · 0.43초 */
    ponder: function () {
      var c = ac(); if (!c) return false;
      voice(c, 440, 0, 0.26, 0.095, { type: 'sine', atk: 0.008, partials: BELL });
      voice(c, 659.25, 0.08, 0.35, 0.11, { type: 'sine', atk: 0.008, partials: BELL });
      voice(c, 1318.51, 0.08, 0.24, 0.028, { type: 'sine', atk: 0.01 });
      record('ponder'); return true;
    },
    /* ③ 아쉬운·아픈 선택 — 부드러운 두 음 하강 (E4→C4) · 0.43초 */
    sad: function () {
      var c = ac(); if (!c) return false;
      voice(c, 329.63, 0, 0.22, 0.10, { type: 'triangle', atk: 0.014, slideTo: 311.13 });
      voice(c, 261.63, 0.09, 0.34, 0.095, { type: 'triangle', atk: 0.014, slideTo: 246.94 });
      record('sad'); return true;
    },
    /* ④ 일반 버튼 — 아주 가벼운 틱 · 0.045초 */
    tap: function () {
      var c = ac(); if (!c) return false;
      voice(c, 1174.66, 0, 0.045, 0.028, { type: 'sine', atk: 0.003 });
      swish(c, 0.035, 2600, 0.016, 0.15, 'highpass');
      record('tap'); return true;
    },
    /* ④ 화면 이동 — 종이 넘김 · 0.14초 */
    page: function () {
      var c = ac(); if (!c) return false;
      swish(c, 0.14, 1900, 0.026, 0.35, 'bandpass');
      record('page'); return true;
    },
    /* 감정 코드(joy·ponder·sad)로 재생 */
    choice: function (mood) {
      if (mood === 'joy') return api.joy();
      if (mood === 'sad') return api.sad();
      if (mood === 'ponder') return api.ponder();
      return api.tap();
    },
    success: function () { return api.joy(); },
    stamp: function () {
      var c = ac(); if (!c) return false;
      voice(c, 116, 0, 0.18, 0.12, { type: 'sine', atk: 0.014, slideTo: 84 });
      swish(c, 0.12, 700, 0.05, 0.2, 'lowpass');
      record('stamp'); return true;
    },
    ding: function () {
      var c = ac(); if (!c) return false;
      voice(c, 880, 0, 0.40, 0.08, { type: 'sine', atk: 0.006, partials: BELL });
      record('ding'); return true;
    },
    bell: function () {
      /* 엔딩의 종 — 짧게 울리고(0.42초) 바로 nostalgia 프레이즈로 이어진다 */
      var c = ac(); if (!c) return false;
      voice(c, 261.63, 0, 0.36, 0.12, { type: 'sine', atk: 0.02, partials: BELL });
      voice(c, 329.63, 0.03, 0.34, 0.07, { type: 'sine', atk: 0.02 });
      voice(c, 392, 0.06, 0.32, 0.065, { type: 'sine', atk: 0.02 });
      voice(c, 523.25, 0.10, 0.32, 0.07, { type: 'sine', atk: 0.02, partials: BELL });
      record('bell'); return true;
    },
    hope: function () {
      var c = ac(); if (!c) return false;
      voice(c, 261.63, 0, 0.34, 0.08, { type: 'triangle', atk: 0.03 });
      voice(c, 329.63, 0.03, 0.32, 0.07, { type: 'triangle', atk: 0.03 });
      voice(c, 392, 0.06, 0.32, 0.065, { type: 'triangle', atk: 0.03 });
      voice(c, 523.25, 0.10, 0.32, 0.075, { type: 'sine', atk: 0.02, partials: BELL });
      record('hope'); return true;
    },
    heartbeat: function () {
      var c = ac(); if (!c) return false;
      voice(c, 62, 0, 0.18, 0.2, { type: 'sine', atk: 0.02, slideTo: 50 });
      voice(c, 58, 0.22, 0.18, 0.15, { type: 'sine', atk: 0.02, slideTo: 46 });
      record('heartbeat'); return true;
    },
    brass: function () { return api.hope(); },
    /* v19: 주사위 굴림 소리 — 짧은 딸깍 네 번 + 바스락 (0.45초 이내) */
    roll: function () {
      var c = ac(); if (!c) return false;
      for (var i = 0; i < 4; i++) { voice(c, 480 + i * 95, i * 0.075, 0.055, 0.032, { type: 'triangle', atk: 0.003 }); swish(c, 0.05, 1100 + i * 240, 0.02, 0.2, 'bandpass'); }
      record('roll'); return true;
    },
    unlock: function () { return !!ac(); },
    setMuted: function (m) {
      var mm = !!m; if (mm === muted) return;
      muted = mm;
      for (var i = 0; i < muteHooks.length; i++) { try { muteHooks[i](muted); } catch (e) { } }
    },
    onMuteChange: function (fn) { if (typeof fn === 'function') muteHooks.push(fn); return muted; },
    getCtx: function () { return ensureCtx(); },
    isMuted: function () { return muted; },
    suspend: function () { try { if (ctx && ctx.state === 'running') ctx.suspend(); } catch (e) { } },
    resume: function () { try { if (ctx && ctx.state === 'suspended' && !muted) ctx.resume(); } catch (e) { } },
    getLog: function () { return log.slice(); },
    getStats: function () { return { played: stats.played, notes: stats.notes }; },
    resetLog: function () { log.length = 0; }
  };
  return api;
})();

/* ───────── 감성 음악 (Web Audio API · 외부 MP3 0 · 다운로드 0) ─────────
   [배경음 — calm 연속 루프]  타이틀 · 출생증명서 · 전생 기억 화면에서만
       잔잔한 펠트 피아노 아르페지오 64 BPM · Fmaj7→Dm7→Bbmaj7→C7 (4마디 반복)
       · 게임 플레이(play)에 들어가면 0.5초 페이드아웃 후 배경음 완전 정지 — 플레이 중 깔리는 음악 없음
   [순간 음악 — 짧은 비반복 프레이즈 1회 재생 후 스스로 침묵]  선택 · 관문 · 컷신 · 성적표
       bright    (기쁜 선택·관문 합격·사랑 설렘·희망 컷신)   C 메이저 뮤직박스+피아노 상승  3.25박 ≈ 2.4초
       tense     (아쉬운 선택·위기·이혼·관문 불합격)         A 마이너 낮은 피아노          2.00박 ≈ 2.4초
       nostalgia (노년·성적표·평행세계 비교·회상 필름)        C 메이저 느린 피아노          2.60박 ≈ 3.0초
       calm.phrase (고민 선택 — 게임 중에는 짧은 1회 프레이즈) F 메이저 잔잔한 아르페지오  2.00박 ≈ 2.1초
   · 새 프레이즈가 시작되면 이전 프레이즈·배경음은 0.12초 안에 페이드아웃 후 즉시 버스 해제 — 겹침 0
   · 볼륨은 휴대폰 스피커에서도 또렷이 들리게(마스터 0.95 · 실측 피크 0.15~0.24) + 소프트 리미터(-2dB·ratio 8·knee 6)
   · ♪ 토글 = SFX.setMuted와 자동 연결 · 탭 숨김 일시정지 · 첫 터치(pointerdown·pointerup·click·keydown) 자동 잠금 해제 */
var BGM = (function () {
  var BASE = 0.95;          // 마스터 볼륨 — 실측 피크 0.15~0.24
  var MASTER_CUT = 2400;    // 따뜻한 로우패스 — 기계음·삐삐음·쨍한 배음 제거
  var LIMIT_TH = -2, LIMIT_RATIO = 8, LIMIT_KNEE = 6;
  var LOOK = 0.45, TICK_MS = 120;
  var OUT_FADE = 0.18;      // 프레이즈 끝 페이드아웃(초)
  var KILL_FADE = 0.12;     // 앞 프레이즈 취소 페이드아웃(초)
  var BED_FADE = 0.9;       // 배경음 페이드인(초)
  var STOP_FADE = 0.5;      // 플레이 진입 시 배경음 페이드아웃(초)

  /* [비트, MIDI음, 길이(비트), 세기, 악기('p'=펠트 피아노 · 'b'=뮤직박스)] */
  /* calm 배경음(타이틀·출생증명서·전생 기억) — 64 BPM 4마디 루프 */
  var BED = {
    name: 'calm', kind: 'bed', label: '잔잔한 일상', bpm: 64, beats: 4, trim: 1.0, padVel: 0.55, bassVel: 0.45, prog: 'Fmaj7→Dm7→Bbmaj7→C7',
    bars: [
      { chord: [53, 57, 60, 64], bass: 41, notes: [
        [0, 53, 1.6, 0.62, 'p'], [0.5, 60, 1.4, 0.45, 'p'], [1, 57, 1.4, 0.50, 'p'], [1.5, 64, 1.4, 0.50, 'p'],
        [2, 69, 1.8, 0.62, 'p'], [2.5, 64, 1.2, 0.42, 'p'], [3, 60, 1.5, 0.42, 'p'], [3.5, 67, 1.4, 0.40, 'b']
      ] },
      { chord: [50, 53, 57, 60], bass: 38, notes: [
        [0, 50, 1.6, 0.60, 'p'], [0.5, 57, 1.4, 0.45, 'p'], [1, 53, 1.4, 0.50, 'p'], [1.5, 60, 1.4, 0.50, 'p'],
        [2, 65, 1.8, 0.60, 'p'], [2.5, 62, 1.2, 0.42, 'p'], [3, 57, 1.5, 0.42, 'p'], [3.5, 69, 1.4, 0.40, 'b']
      ] },
      { chord: [46, 50, 53, 57], bass: 46, notes: [
        [0, 46, 1.6, 0.60, 'p'], [0.5, 53, 1.4, 0.45, 'p'], [1, 57, 1.4, 0.50, 'p'], [1.5, 62, 1.4, 0.50, 'p'],
        [2, 69, 1.8, 0.62, 'p'], [2.5, 65, 1.2, 0.42, 'p'], [3, 62, 1.5, 0.42, 'p'], [3.5, 74, 1.3, 0.40, 'b']
      ] },
      { chord: [48, 52, 55, 58], bass: 48, notes: [
        [0, 48, 1.6, 0.60, 'p'], [0.5, 55, 1.4, 0.45, 'p'], [1, 58, 1.4, 0.50, 'p'], [1.5, 64, 1.4, 0.50, 'p'],
        [2, 67, 1.8, 0.60, 'p'], [2.5, 64, 1.2, 0.42, 'p'], [3, 60, 1.5, 0.42, 'p'], [3.5, 67, 1.4, 0.40, 'b']
      ] }
    ]
  };

  /* 순간 음악 프레이즈 — lenBeats 안에서 시작해 스스로 끝난다(비반복 · 1회) */
  var PHRASES = {
    bright: {
      name: 'bright', kind: 'phrase', label: '설레는 순간', bpm: 88, trim: 0.50, lenBeats: 3.25, outSec: OUT_FADE, prog: 'C→F→C (짧은 상승)',
      chord: [48, 55, 60, 64], chordVel: 0.40, bass: 36, bassVel: 0.46,
      notes: [
        [0.00, 48, 0.90, 0.60, 'p'], [0.25, 55, 0.70, 0.46, 'p'], [0.50, 60, 0.70, 0.48, 'p'], [0.75, 64, 0.70, 0.48, 'p'],
        [1.00, 65, 0.90, 0.50, 'p'], [1.50, 55, 0.70, 0.44, 'p'], [2.00, 60, 0.60, 0.44, 'p'], [2.25, 64, 0.50, 0.46, 'p'],
        [2.50, 65, 0.75, 0.48, 'p'], [2.50, 53, 0.75, 0.42, 'p'], [2.75, 60, 0.50, 0.42, 'p'],
        [0.00, 76, 0.80, 0.55, 'b'], [0.50, 79, 0.70, 0.46, 'b'], [1.00, 84, 0.95, 0.58, 'b'],
        [1.75, 81, 0.55, 0.42, 'b'], [2.25, 79, 0.45, 0.44, 'b'], [2.50, 84, 0.75, 0.60, 'b']
      ]
    },
    tense: {
      name: 'tense', kind: 'phrase', label: '먹먹한 순간', bpm: 54, trim: 0.55, lenBeats: 2.0, outSec: OUT_FADE, prog: 'Am→F→E (짧은 단조)',
      chord: [52, 57, 60], chordVel: 0.36, bass: 45, bassVel: 0.55,
      notes: [
        [0.00, 45, 1.50, 0.56, 'p'], [0.50, 52, 1.00, 0.36, 'p'], [0.75, 57, 0.80, 0.36, 'p'], [1.00, 60, 0.70, 0.40, 'p'],
        [1.00, 53, 0.85, 0.44, 'p'], [1.25, 65, 0.60, 0.34, 'p'], [1.50, 40, 0.50, 0.46, 'p'], [1.50, 47, 0.50, 0.34, 'p'], [1.50, 59, 0.45, 0.34, 'p'],
        [1.00, 76, 0.40, 0.28, 'b'], [1.50, 71, 0.50, 0.30, 'b']
      ]
    },
    nostalgia: {
      name: 'nostalgia', kind: 'phrase', label: '아련한 회상', bpm: 56, trim: 0.52, lenBeats: 2.60, outSec: OUT_FADE, prog: 'Cmaj7→Am7→G (짧은 회상)',
      chord: [48, 55, 59, 64], chordVel: 0.40, bass: 36, bassVel: 0.46,
      notes: [
        [0.00, 48, 1.60, 0.56, 'p'], [0.25, 55, 1.20, 0.40, 'p'], [0.50, 59, 1.00, 0.40, 'p'], [0.75, 64, 0.90, 0.42, 'p'],
        [1.35, 45, 1.25, 0.50, 'p'], [1.45, 52, 1.00, 0.38, 'p'], [1.55, 57, 0.90, 0.36, 'p'], [1.65, 60, 0.85, 0.40, 'p'],
        [2.15, 43, 0.45, 0.36, 'p'], [2.15, 50, 0.45, 0.32, 'p'],
        [0.25, 76, 0.60, 0.48, 'b'], [0.75, 79, 0.50, 0.42, 'b'], [1.25, 76, 0.55, 0.42, 'b'],
        [1.75, 72, 0.50, 0.44, 'b'], [2.15, 74, 0.45, 0.42, 'b']
      ]
    },
    calm: {
      name: 'calm', kind: 'phrase', label: '고민의 순간', bpm: 64, trim: 0.46, lenBeats: 2.0, outSec: OUT_FADE, prog: 'Fmaj7→Dm7 (짧은 잔잔)',
      chord: [53, 57, 60, 64], chordVel: 0.40, bass: 41, bassVel: 0.42,
      notes: [
        [0.00, 53, 1.40, 0.56, 'p'], [0.25, 60, 1.00, 0.44, 'p'], [0.50, 57, 0.90, 0.42, 'p'], [0.75, 64, 0.80, 0.42, 'p'],
        [1.00, 50, 1.00, 0.46, 'p'], [1.15, 57, 0.85, 0.36, 'p'],
        [0.50, 69, 0.55, 0.44, 'b'], [1.00, 72, 0.50, 0.42, 'b'], [1.50, 69, 0.50, 0.40, 'b']
      ]
    }
  };
  for (var pk in PHRASES) { var P = PHRASES[pk]; P.spb = 60 / P.bpm; P.phraseSec = P.lenBeats * P.spb; P.totalSec = P.phraseSec + P.outSec; }
  BED.barSec = (60 / BED.bpm) * BED.beats;

  var MOODS = {
    calm: { name: 'calm', kind: 'bed', label: BED.label, bpm: BED.bpm, beats: BED.beats, trim: BED.trim, prog: BED.prog, bars: BED.bars, barSec: BED.barSec, phrase: PHRASES.calm },
    bright: PHRASES.bright, tense: PHRASES.tense, nostalgia: PHRASES.nostalgia
  };

  var ctx = null, master = null, tone = null, delay = null, wet = null, fb = null, analyser = null, comp = null;
  var muted = SFX.onMuteChange(function (m) { setMutedInternal(m); });
  var hidden = false, unlocked = false;
  var wantBed = false, curMood = 'calm';
  var bedBus = null, bedNextBar = 0, bedBarIdx = 0, bedTimer = null;
  var busList = [], phrase = null, queueTimer = null, queueMood = null, suspendTimer = null;
  var log = [], stats = { notes: 0, bars: 0, switches: 0, beds: 0, phrases: 0, phraseCancels: 0, queued: 0, stops: 0 };
  var meterBuf = null;

  function toHz(m) { return 440 * Math.pow(2, (m - 69) / 12); }

  function ensureGraph() {
    var c = SFX.getCtx(); if (!c) return false;
    if (ctx === c) return true;
    ctx = c;
    master = ctx.createGain(); master.gain.value = muted ? 0.0001 : BASE;
    /* 마스터 뒤 소프트 리미터 — 출력 피크가 0.24를 넘어도 부드럽게 눌러 어떤 기기에서도 찌그러지지 않는다 */
    comp = ctx.createDynamicsCompressor();
    comp.threshold.value = LIMIT_TH; comp.knee.value = LIMIT_KNEE; comp.ratio.value = LIMIT_RATIO; comp.attack.value = 0.003; comp.release.value = 0.2;
    tone = ctx.createBiquadFilter(); tone.type = 'lowpass'; tone.frequency.value = MASTER_CUT; tone.Q.value = 0.4;
    delay = ctx.createDelay(0.6); delay.delayTime.value = 0.31;
    fb = ctx.createGain(); fb.gain.value = 0.24;
    wet = ctx.createGain(); wet.gain.value = 0.15;
    tone.connect(master); master.connect(comp); comp.connect(ctx.destination);
    tone.connect(delay); delay.connect(fb); fb.connect(delay); delay.connect(wet); wet.connect(master);
    try { analyser = ctx.createAnalyser(); analyser.fftSize = 1024; comp.connect(analyser); meterBuf = new Float32Array(analyser.fftSize); } catch (e) { analyser = null; }
    return true;
  }

  /* 펠트 피아노 — 부드러운 어택, 지수 감쇠, 낮은 로우패스로 둥근 질감 */
  function pianoNote(bus, t, midi, dur, vel) {
    var f = toHz(midi), peak = 0.20 * vel, end = t + dur + 0.08;
    var out = ctx.createGain();
    out.gain.setValueAtTime(0.0001, t);
    out.gain.linearRampToValueAtTime(peak, t + 0.022);
    out.gain.exponentialRampToValueAtTime(Math.max(0.0001, peak * 0.42), t + Math.min(0.55, dur * 0.4));
    out.gain.exponentialRampToValueAtTime(0.0001, t + dur);
    var lp = ctx.createBiquadFilter(); lp.type = 'lowpass'; lp.frequency.value = clamp(850 + f * 2.6, 900, 3200); lp.Q.value = 0.4;
    out.connect(lp); lp.connect(bus);
    var o1 = ctx.createOscillator(); o1.type = 'sine'; o1.frequency.value = f;
    var o2 = ctx.createOscillator(); o2.type = 'triangle'; o2.frequency.value = f; o2.detune.value = 4;
    var g2 = ctx.createGain(); g2.gain.value = 0.26;
    var o3 = ctx.createOscillator(); o3.type = 'sine'; o3.frequency.value = f * 2;
    var g3 = ctx.createGain();
    g3.gain.setValueAtTime(0.0001, t); g3.gain.linearRampToValueAtTime(peak * 0.14, t + 0.012);
    g3.gain.exponentialRampToValueAtTime(0.0001, t + Math.min(dur * 0.55, 1.5));
    o1.connect(out); o2.connect(g2); g2.connect(out); o3.connect(g3); g3.connect(lp);
    o1.start(t); o2.start(t); o3.start(t); o1.stop(end); o2.stop(end); o3.stop(end);
    stats.notes++;
  }
  /* 뮤직박스 — 맑은 사인 + 옅은 2·3배음, 짧은 어택 */
  function boxNote(bus, t, midi, dur, vel) {
    var f = toHz(midi), peak = 0.14 * vel, end = t + dur + 0.08;
    var g = ctx.createGain();
    g.gain.setValueAtTime(0.0001, t);
    g.gain.linearRampToValueAtTime(peak, t + 0.007);
    g.gain.exponentialRampToValueAtTime(Math.max(0.0001, peak * 0.3), t + Math.min(0.3, dur * 0.3));
    g.gain.exponentialRampToValueAtTime(0.0001, t + dur);
    var lp = ctx.createBiquadFilter(); lp.type = 'lowpass'; lp.frequency.value = 3200; lp.Q.value = 0.35;
    g.connect(lp); lp.connect(bus);
    var parts = [[1, 1, 'sine'], [2, 0.2, 'sine'], [3.01, 0.05, 'sine']];
    for (var i = 0; i < parts.length; i++) {
      var o = ctx.createOscillator(); o.type = parts[i][2]; o.frequency.value = f * parts[i][0];
      var pg = ctx.createGain(); pg.gain.value = parts[i][1];
      o.connect(pg); pg.connect(g); o.start(t); o.stop(end);
    }
    stats.notes++;
  }
  /* 은은한 패드 — 살짝 어긋난 두 삼각파 + 사인, 느린 어택과 긴 릴리즈 */
  function padNote(bus, t, midi, durSec, vel) {
    var f = toHz(midi), peak = 0.040 * vel, atk = Math.min(1.1, durSec * 0.45), rel = 1.8, end = t + durSec + rel;
    var g = ctx.createGain();
    g.gain.setValueAtTime(0.0001, t);
    g.gain.linearRampToValueAtTime(peak, t + atk);
    g.gain.setValueAtTime(peak, t + Math.max(atk, durSec * 0.9));
    g.gain.exponentialRampToValueAtTime(0.0001, end);
    var lp = ctx.createBiquadFilter(); lp.type = 'lowpass'; lp.frequency.value = 950; lp.Q.value = 0.3;
    g.connect(lp); lp.connect(bus);
    var o1 = ctx.createOscillator(); o1.type = 'triangle'; o1.frequency.value = f; o1.detune.value = -5;
    var o2 = ctx.createOscillator(); o2.type = 'triangle'; o2.frequency.value = f; o2.detune.value = 6;
    var o3 = ctx.createOscillator(); o3.type = 'sine'; o3.frequency.value = f;
    var ga = ctx.createGain(); ga.gain.value = 0.5;
    var gb = ctx.createGain(); gb.gain.value = 0.5;
    var gc = ctx.createGain(); gc.gain.value = 0.25;
    o1.connect(ga); ga.connect(g); o2.connect(gb); gb.connect(g); o3.connect(gc); gc.connect(g);
    o1.start(t); o2.start(t); o3.start(t); o1.stop(end + 0.05); o2.stop(end + 0.05); o3.stop(end + 0.05);
    stats.notes++;
  }
  function bassNote(bus, t, midi, durSec, vel) {
    var f = toHz(midi), peak = 0.12 * vel, end = t + durSec + 0.05;
    var g = ctx.createGain();
    g.gain.setValueAtTime(0.0001, t);
    g.gain.linearRampToValueAtTime(peak, t + 0.12);
    g.gain.exponentialRampToValueAtTime(0.0001, t + durSec);
    var lp = ctx.createBiquadFilter(); lp.type = 'lowpass'; lp.frequency.value = 430; lp.Q.value = 0.4;
    g.connect(lp); lp.connect(bus);
    var o = ctx.createOscillator(); o.type = 'sine'; o.frequency.value = f;
    o.connect(g); o.start(t); o.stop(end);
    stats.notes++;
  }

  /* calm 배경음 — 한 마디(4박) 스케줄 */
  function scheduleBedBar(m, bus, t0, idx) {
    var spb = 60 / m.bpm, bar = m.bars[idx % m.bars.length], i;
    var pv = m.padVel != null ? m.padVel : 0.55;
    if (bar.chord) for (i = 0; i < bar.chord.length; i++) padNote(bus, t0, bar.chord[i], m.barSec, pv);
    if (bar.bass != null) bassNote(bus, t0, bar.bass, Math.min(m.barSec * 1.05, 4.6), m.bassVel != null ? m.bassVel : 0.5);
    var ns = bar.notes || [];
    for (i = 0; i < ns.length; i++) {
      var n = ns[i], bt = t0 + n[0] * spb, dur = n[2] * spb;
      if (n[4] === 'b') boxNote(bus, bt, n[1], Math.min(Math.max(dur, 0.9), 2.4), n[3]);
      else pianoNote(bus, bt, n[1], Math.min(Math.max(dur, 0.6), 4.2), n[3]);
    }
  }
  /* 순간 음악 프레이즈 — 한 번만 통째로 스케줄(비반복) */
  function schedulePhrase(p, bus, t0) {
    var spb = p.spb, i, lenSec = p.phraseSec;
    if (p.chord) for (i = 0; i < p.chord.length; i++) pianoNote(bus, t0, p.chord[i], Math.min(lenSec * 0.82, 1.9), p.chordVel != null ? p.chordVel : 0.4);
    if (p.bass != null) bassNote(bus, t0, p.bass, Math.min(lenSec * 0.92, 1.9), p.bassVel != null ? p.bassVel : 0.44);
    var ns = p.notes || [];
    for (i = 0; i < ns.length; i++) {
      var n = ns[i], bt = t0 + n[0] * spb, dur = n[2] * spb;
      if (n[4] === 'b') boxNote(bus, bt, n[1], Math.max(0.2, dur), n[3]);
      else pianoNote(bus, bt, n[1], Math.max(0.3, dur), n[3]);
    }
  }

  function untrackBus(b) { var i = busList.indexOf(b); if (i >= 0) busList.splice(i, 1); }
  function detachBus(b) { untrackBus(b); try { b.gain.disconnect(); } catch (e) { } }
  function fadeBusOut(b, sec) {
    if (!ctx || !b) return;
    var now = ctx.currentTime;
    try {
      b.gain.gain.cancelScheduledValues(now);
      b.gain.gain.setValueAtTime(Math.max(0.0001, b.gain.gain.value), now);
      b.gain.gain.linearRampToValueAtTime(0.0001, now + sec);
    } catch (e) { }
  }
  function fadeMasterTo(v, sec) {
    if (!master) return;
    var now = ctx.currentTime, cur = master.gain.value;
    try {
      master.gain.cancelScheduledValues(now);
      master.gain.setValueAtTime(Math.max(0.0001, cur), now);
      master.gain.linearRampToValueAtTime(Math.max(0.0001, v), now + sec);
    } catch (e) { }
  }

  /* ── calm 배경음(연속 루프) ── */
  function bedTick() {
    if (!ctx || !bedBus || muted || hidden || !wantBed) return;
    if (ctx.state !== 'running') { try { if (ctx.state === 'suspended') ctx.resume(); } catch (e) { } return; }
    var now = ctx.currentTime;
    if (bedNextBar < now - 0.05) bedNextBar = now + 0.05;
    var guard = 0;
    while (bedNextBar < now + LOOK && guard++ < 4) {
      scheduleBedBar(BED, bedBus.gain, bedNextBar, bedBarIdx);
      bedNextBar += BED.barSec; bedBarIdx++; stats.bars++;
    }
  }
  function ensureBedTimer() { if (!bedTimer) bedTimer = setInterval(bedTick, TICK_MS); }
  function clearBedTimer() { if (bedTimer) { clearInterval(bedTimer); bedTimer = null; } }
  function clearBed(sec) {
    clearBedTimer();
    var b = bedBus; bedBus = null;
    if (!b) return;
    untrackBus(b);
    fadeBusOut(b, sec);
    setTimeout(function () { try { b.gain.disconnect(); } catch (e) { } }, sec * 1000 + 50);
  }
  function startBed(opts) {
    wantBed = true; curMood = 'calm';
    if (!ctx) return;
    if (bedBus) { fadeMasterTo(BASE, 0.3); bedTick(); ensureBedTimer(); return; }
    clearQueue();
    if (phrase) cancelPhrase(KILL_FADE);
    var fade = opts && opts.fade != null ? opts.fade : BED_FADE;
    var now = ctx.currentTime;
    var g = ctx.createGain();
    g.gain.setValueAtTime(0.0001, now);
    g.gain.linearRampToValueAtTime(BED.trim || 1, now + fade);
    g.connect(tone);
    bedBus = { mood: 'calm', kind: 'bed', gain: g, trim: BED.trim || 1, at: Date.now(), startedAt: now, endsAt: null };
    busList.push(bedBus);
    bedNextBar = now + 0.08; bedBarIdx = 0;
    stats.beds++; stats.switches++;
    fadeMasterTo(BASE, 0.25);
    bedTick(); ensureBedTimer();
  }

  /* ── 순간 음악 프레이즈(비반복 1회) ── */
  function clearQueue() { if (queueTimer) { clearTimeout(queueTimer); queueTimer = null; } queueMood = null; }
  function cancelPhrase(sec) {
    var p = phrase; if (!p) return;
    phrase = null;
    if (p.endTimer) clearTimeout(p.endTimer);
    if (p.killTimer) clearTimeout(p.killTimer);
    untrackBus(p.bus);
    fadeBusOut(p.bus, sec);
    var b = p.bus;
    setTimeout(function () { try { b.gain.disconnect(); } catch (e) { } }, sec * 1000 + 50);
    stats.phraseCancels++;
  }
  function startPhrase(name, def, opts) {
    if (phrase) cancelPhrase(KILL_FADE);        // 앞 프레이즈는 0.12초 페이드아웃 후 해제 — 겹침 0
    if (bedBus) clearBed(KILL_FADE);
    var now = ctx.currentTime, t0 = now + 0.03;
    var g = ctx.createGain();
    g.gain.setValueAtTime(0.0001, now);
    g.gain.linearRampToValueAtTime(def.trim || 1, now + 0.04);
    g.connect(tone);
    var phaseEnd = t0 + def.phraseSec, endsAt = t0 + def.totalSec;
    var bus = { mood: name, kind: 'phrase', gain: g, trim: def.trim || 1, at: Date.now(), startedAt: t0, phaseEndsAt: phaseEnd, endsAt: endsAt };
    busList.push(bus);
    schedulePhrase(def, g, t0);
    var p = { mood: name, bus: bus, def: def, startedAt: t0, phaseEndsAt: phaseEnd, endsAt: endsAt, reason: (opts && opts.reason) || '', fading: false };
    phrase = p;
    p.endTimer = setTimeout(function () {
      if (phrase !== p) return;
      p.fading = true;
      var t = ctx.currentTime;
      try {
        g.gain.cancelScheduledValues(t);
        g.gain.setValueAtTime(Math.max(0.0001, g.gain.value), t);
        g.gain.linearRampToValueAtTime(0.0001, t + def.outSec);
      } catch (e) { }
      p.killTimer = setTimeout(function () {
        if (phrase === p) phrase = null;
        detachBus(bus);
      }, def.outSec * 1000 + 60);
    }, Math.max(0, (phaseEnd - now) * 1000));
    stats.phrases++; stats.switches++;
    fadeMasterTo(BASE, 0.2);
  }

  /* 플레이 진입 등 — 배경음·프레이즈 모두 페이드아웃 후 완전 정지 */
  function stop(fadeSec, reason) {
    var f = fadeSec != null ? fadeSec : STOP_FADE;
    clearQueue();
    clearBedTimer();
    wantBed = false;
    if (phrase) cancelPhrase(f);
    if (bedBus) clearBed(f);
    if (busList.length) {
      var rest = busList.slice(); busList.length = 0;
      rest.forEach(function (b) { fadeBusOut(b, f); setTimeout(function () { try { b.gain.disconnect(); } catch (e) { } }, f * 1000 + 50); });
    }
    var from = curMood;
    curMood = 'none';
    stats.stops++;
    log.push({ mood: 'none', kind: 'stop', from: from, at: Date.now(), fadeMs: Math.round(f * 1000), reason: reason || '' });
    if (log.length > 120) log.shift();
  }

  function setMood(name, opts) {
    opts = opts || {};
    if (!MOODS[name]) return false;
    var isPhraseCall = (name !== 'calm') || !!opts.phrase;
    if (!isPhraseCall) {
      /* calm 배경음 — 타이틀·출생증명서·전생 기억의 연속 배경음 */
      if (bedBus && curMood === 'calm') { wantBed = true; return false; }
      var from0 = curMood;
      startBed(opts);
      log.push({ mood: 'calm', kind: 'bed', from: from0, at: Date.now(), reason: opts.reason || '' });
      if (log.length > 120) log.shift();
      return true;
    }
    var def = name === 'calm' ? PHRASES.calm : PHRASES[name];
    if (!def) return false;
    if (opts.soft && phrase) return false;              // 장면 전환의 은은한 트리거: 진행 중 프레이즈는 끊지 않는다
    if (name === curMood && phrase && phrase.mood === name && !opts.restart) return false;
    if (opts.queue && phrase) {                          // 앞 프레이즈가 끝난 뒤 이어서 — 겹침 0
      clearQueue();
      var wait = Math.max(0, (phrase.endsAt - ctx.currentTime) * 1000) + 70;
      queueMood = name;
      queueTimer = setTimeout(function () { queueTimer = null; var q = queueMood; queueMood = null; if (q) setMood(q, { reason: opts.reason, restart: true }); }, wait);
      stats.queued++;
      log.push({ mood: name, kind: 'phrase', queued: true, from: curMood, at: Date.now(), durationMs: Math.round(def.totalSec * 1000), reason: opts.reason || '' });
      if (log.length > 120) log.shift();
      return true;
    }
    clearQueue();
    var from = curMood;
    curMood = name;
    if (ctx && unlocked && !muted && !hidden && ctx.state === 'running') startPhrase(name, def, opts);
    log.push({ mood: name, kind: 'phrase', from: from, at: Date.now(), reason: opts.reason || '', durationMs: Math.round(def.totalSec * 1000), phraseMs: Math.round(def.phraseSec * 1000), fadeMs: Math.round(KILL_FADE * 1000) });
    if (log.length > 120) log.shift();
    return true;
  }

  function setMutedInternal(m) {
    muted = !!m;
    if (muted) {
      clearQueue();
      if (master && ctx) fadeMasterTo(0.0001, 0.25);
      if (phrase) cancelPhrase(0.08);
      if (bedBus) clearBed(0.08);
    } else if (!hidden) {
      if (!ensureGraph()) return;
      if (ctx.state === 'suspended') { try { ctx.resume(); } catch (e) { } }
      if (wantBed) startBed({ fade: 0.7 });
      else fadeMasterTo(0.0001, 0.05);
    }
  }
  function unlock() {
    if (!ensureGraph()) return false;
    unlocked = true;
    if (muted || hidden) return true;
    if (ctx.state === 'suspended') { try { ctx.resume(); } catch (e) { } }
    if (wantBed) {
      if (!bedBus) startBed({ fade: BED_FADE });
      else { fadeMasterTo(BASE, 0.3); bedTick(); ensureBedTimer(); }
    }
    return true;
  }
  /* 탭 숨김: 0.18초 페이드아웃 → 0.24초 뒤 컨텍스트 정지 → 복귀 시 배경음만 부드럽게 재개 */
  function pause() {
    hidden = true;
    clearQueue();
    clearBedTimer();
    if (master && ctx) fadeMasterTo(0.0001, 0.18);
    if (phrase) cancelPhrase(0.12);
    if (bedBus) clearBed(0.12);
    if (suspendTimer) clearTimeout(suspendTimer);
    suspendTimer = setTimeout(function () {
      suspendTimer = null;
      if (hidden) { try { SFX.suspend(); } catch (e) { } }
    }, 240);
  }
  function resume() {
    hidden = false;
    if (suspendTimer) { clearTimeout(suspendTimer); suspendTimer = null; }
    try { SFX.resume(); } catch (e) { }
    if (muted || !unlocked) return;
    if (!ensureGraph()) return;
    if (ctx.state === 'suspended') { try { ctx.resume(); } catch (e) { } }
    if (wantBed) startBed({ fade: 0.6 });
  }
  function getLevel() {
    if (!analyser || !meterBuf) return 0;
    try {
      analyser.getFloatTimeDomainData(meterBuf);
      var pk = 0;
      for (var i = 0; i < meterBuf.length; i++) { var a = Math.abs(meterBuf[i]); if (a > pk) pk = a; }
      return +pk.toFixed(4);
    } catch (e) { return 0; }
  }

  var api = {
    MOODS: MOODS, PHRASES: PHRASES, BED: BED, BASE: BASE,
    KILL_FADE_MS: KILL_FADE * 1000, OUT_FADE_MS: OUT_FADE * 1000, STOP_FADE_MS: STOP_FADE * 1000, BED_FADE_MS: BED_FADE * 1000,
    LIMITER: { threshold: LIMIT_TH, ratio: LIMIT_RATIO, knee: LIMIT_KNEE },
    setMood: setMood, stop: stop,
    getMood: function () { return curMood; },
    getState: function () {
      var now = ctx ? ctx.currentTime : 0, ph = null;
      if (phrase) {
        ph = { mood: phrase.mood, active: true, fading: !!phrase.fading, reason: phrase.reason,
          startedAt: +phrase.startedAt.toFixed(3), endsAt: +phrase.endsAt.toFixed(3),
          elapsedMs: Math.max(0, Math.round((now - phrase.startedAt) * 1000)),
          remainingMs: Math.max(0, Math.round((phrase.endsAt - now) * 1000)),
          durationMs: Math.round((phrase.endsAt - phrase.startedAt) * 1000),
          phraseMs: Math.round(phrase.def.phraseSec * 1000), outMs: Math.round(phrase.def.outSec * 1000) };
      }
      return {
        mood: curMood, muted: muted, hidden: hidden, unlocked: unlocked, wantBed: wantBed,
        ctxState: ctx ? ctx.state : 'none',
        playing: !!(ctx && unlocked && !muted && !hidden && ctx.state === 'running' && busList.length > 0 && master && master.gain.value > 0.01),
        bedPlaying: !!bedBus, loopBuses: busList.filter(function (b) { return b.kind === 'bed'; }).length,
        phraseActive: !!phrase, phrase: ph,
        queued: !!queueTimer, queuedMood: queueMood,
        masterGain: master ? +master.gain.value.toFixed(5) : 0,
        baseGain: BASE, limiter: !!comp, limiterThreshold: comp ? comp.threshold.value : null, limiterRatio: comp ? comp.ratio.value : null, limiterReduction: comp ? +comp.reduction.toFixed(2) : 0,
        bedBarIdx: bedBarIdx, bars: stats.bars, notes: stats.notes, switches: stats.switches, beds: stats.beds, phrases: stats.phrases,
        phraseCancels: stats.phraseCancels, queuedCount: stats.queued, stops: stats.stops,
        buses: busList.map(function (b) { return { mood: b.mood, kind: b.kind, gain: +b.gain.gain.value.toFixed(4), trim: b.trim, startedAt: b.startedAt != null ? +b.startedAt.toFixed(3) : null, endsAt: b.endsAt != null ? +b.endsAt.toFixed(3) : null }; })
      };
    },
    getLog: function () { return log.slice(); },
    resetLog: function () { log.length = 0; },
    getLevel: getLevel,
    setMuted: setMutedInternal,
    isMuted: function () { return muted; },
    pause: pause, resume: resume, unlock: unlock
  };
  return api;
})();

/* ───────── 감정별 선택음 매핑 ─────────
   joy(또로롱)  : 손해 없이 기분 좋은 선택 · 사랑 성취(고백·청혼·결혼) · 관문 합격
   ponder(띠링) : 얻는 것과 잃는 것이 맞서는 고민 선택 · 위기 갈림길 · 진로 전환 · 「만약 그때」 갈림길
   sad(하강음)  : 아쉬움이 더 큰 선택 · 이별·이혼·냉전 · 관문 불합격 */
function choiceScore(eff) {
  eff = eff || {};
  var s = (eff.happy || 0) * 1.6 + (eff.iq || 0) + (eff.charm || 0) + (eff.body || 0) * 0.9;
  if (eff.money) s += clamp(eff.money / 100, -4, 4);   // 100만 원 ≈ 1점 (최대 ±4점)
  return s;
}
function hasBigLoss(eff) {
  eff = eff || {};
  return (eff.happy || 0) <= -2 || (eff.iq || 0) <= -2 || (eff.charm || 0) <= -2 || (eff.body || 0) <= -2 || (eff.money || 0) <= -100;
}
function moodFromEff(eff) {
  var v = choiceScore(eff);
  if (v <= -2) return 'sad';
  if (v >= 4) return 'joy';
  if (!hasBigLoss(eff) && v > 0) return 'joy';
  return 'ponder';
}
function moodOfChoice(cur, ch) {
  var kind = cur && cur.extra ? cur.extra.kind : 'event';
  if (kind === 'gate') return '';          // 관문은 합격/불합격 판정 때(chooseGate) 또로롱·하강음으로 재생
  if (kind === 'trans') return 'ponder';    // 진로 전환 갈림길 — 띠링
  var raw = (ch && ch.raw) || ch || {}, eff = raw.eff || {}, set = raw.set || {}, m;
  if (kind === 'love') {
    if (set.stage === 'married' || set.stage === 'remarried' || set.stage === 'haero' || set.stage === 'late' || set.stage === 'reunion' || set.engaged === 1) return 'joy';
    if (set.stage === 'broken' || set.stage === 'divorced' || set.stage === 'cold' || set.crisis === 'divorce' || set.crisis === 'cold') return 'sad';
    if (set.crisis === 'effort') return 'ponder';
    m = moodFromEff(eff);
    if (cur.extra.ev && loveIsCrisis(cur.extra.ev) && m === 'joy') return 'ponder';
    return m;
  }
  if (raw.risk) return 'ponder';   // v19: 리스크 선택은 주사위를 굴리기 전 — 띠링(두근)
  return moodFromEff(eff);
}

/* ───────── 장면 감정별 BGM 무드 매핑 ─────────
   calm: 기본·유년·평범 / bright: 사랑 설렘 / tense: 위기·이별 / nostalgia: 노년 */
function bgmMoodFor(cur, age) {
  var ex = (cur && cur.extra) || {}, kind = ex.kind || 'event', ev = ex.ev || {};
  if (kind === 'love') return loveIsCrisis(ev) ? 'tense' : 'bright';
  if (kind === 'friend') return 'bright';
  if (kind === 'event') {
    if (cur.scene === 'senior' || (age != null && age >= 60)) return 'nostalgia';
    if (cur.scene === 'fall') return 'tense';
    if (cur.scene === 'love') return 'bright';
  }
  return 'calm';
}

/* ───────── 메타(전생 기억·최고 기록·스트릭) ───────── */
var META_KEY = 'life2_meta_v1', BRANCH_KEY = 'life2_branches_v1';
var meta = store(META_KEY) || {};
meta.pts = meta.pts || 0;
meta.owned = meta.owned || {};
meta.best = meta.best || null;
meta.sound = meta.sound !== false;
meta.streak = meta.streak || { last: null, count: 0, total: 0 };
meta.gender = meta.gender || 'm';
meta.lives = meta.lives || 0;
meta.branches = meta.branches || {};
function saveMeta() { store(META_KEY, meta); }
SFX.setMuted(!meta.sound);

(function updateStreak() {
  var t = todayStr();
  if (meta.streak.last !== t) {
    meta.streak.count = (meta.streak.last === yesterStr()) ? (meta.streak.count + 1) : 1;
    meta.streak.last = t;
    meta.streak.total = (meta.streak.total || 0) + 1;
    meta.streak.fresh = true;
    saveMeta();
  }
})();

/* ───────── 상태 ───────── */
var S = {
  screen: 'title',
  setup: { gender: meta.gender, startAge: 0, tier: 'random', goal: null, tab: GOAL_TABS[0].id },
  cur: null, phase: 'event', result: null, debugGate: null, softHint: false,
  filmBusy: false, hopeSkip: null, filmSkip: null,
  clip: null, lastClip: null, clipFail: {}
};
var st = null;

/* ───────── ↩ 되돌리기 (직전 선택으로 돌아가기) ─────────
   선택을 적용하기 직전 상태(st 전체)와 그때 보던 선택지 화면(S.cur)을 스택(최근 20턴)에 쌓아 두고,
   결과 화면·다음 이벤트 화면 어디서든 누르면 직전 선택지 화면으로 되돌린다.
   스택은 st 바깥(모듈 변수)에 두어 스냅샷·북마크에 중첩 저장되지 않는다. */
var UNDO_MAX = 20, undoStack = [];
function updateUndoBtn() {
  var b = $('btnUndo'); if (!b) return;
  var empty = !undoStack.length;
  b.disabled = empty;
  b.classList.toggle('off', empty);
  b.setAttribute('aria-disabled', empty ? 'true' : 'false');
  b.setAttribute('title', empty ? '되돌릴 선택이 없어요' : '직전 선택으로 돌아가기');
}
function undoReset() { undoStack = []; updateUndoBtn(); }
function undoPush() {
  if (!st || !S.cur || S.phase !== 'event') return;
  var snap = clone(st);
  delete snap._pre; delete snap._preChoice;
  undoStack.push({ snap: snap, cur: S.cur });
  if (undoStack.length > UNDO_MAX) undoStack.shift();
  updateUndoBtn();
}
function undoReopen(cur) {
  var ex = (cur && cur.extra) || {};
  if (ex.kind === 'gate') return openGate(ex.ev);
  if (ex.kind === 'love') return openLove(ex.ev);
  if (ex.kind === 'bm') return openSpecial(ex.ev, 'bm');
  if (ex.kind === 'trans') return openTrans(ex.ev);
  if (ex.kind === 'friend') return openFriend(ex.rule, ex.via, true);
  return openGeneral(ex.ev);
}
function doUndo() {
  if (!st || !undoStack.length || S.screen !== 'play') return;
  if (!$('csHope').classList.contains('hidden') || !$('csFilm').classList.contains('hidden')) return;
  var e = undoStack.pop();
  closeFriendPopup();
  st = clone(e.snap);
  S.result = null; S.phase = 'event';
  SFX.page();
  undoReopen(e.cur);
  updateUndoBtn();
  toast('↩', '직전 선택으로 되돌렸어요.');
}

/* ───────── 화면 전환 ───────── */
var SCREENS = ['scTitle', 'scBirth', 'scPlay', 'scReport', 'scMemory'];
function show(name) {
  S.screen = name;
  SCREENS.forEach(function (id) { $(id).classList.toggle('active', id === 'sc' + name.charAt(0).toUpperCase() + name.slice(1)); });
}
function screenId(n) { return 'sc' + n.charAt(0).toUpperCase() + n.slice(1); }
function goto(name) {
  S.screen = name; SCREENS.forEach(function (id) { $(id).classList.toggle('active', id === screenId(name)); });
  // 화면별 음악 —
  //  · 기록부·출생증명서·전생 기억: calm 잔잔한 배경음(연속 루프)
  //  · 플레이: 진입 즉시 배경음 0.5초 페이드아웃 후 완전 정지(플레이 중 깔리는 음악 없음 · 선택 순간만 짧은 프레이즈)
  //  · 성적표: renderReport의 nostalgia 짧은 프레이즈
  if (name !== 'play') { hideClip('goto:' + name); closeFriendPopup(); }   // 다른 화면으로 나가면 재생 중인 클립·연락 팝업도 닫는다
  if (name === 'title') TITLE_VID.play(); else TITLE_VID.pause();   // v14: 타이틀 배경 영상 루프는 타이틀에 있을 때만 재생
  if (name === 'title' || name === 'birth' || name === 'memory') BGM.setMood('calm', { reason: 'screen:' + name });
  else if (name === 'play') BGM.stop(0.5, 'screen:play');
}

/* ───────── 토스트 ───────── */
function toast(title, text) {
  var box = $('toast'), el = document.createElement('div');
  el.className = 'toast-item';
  el.innerHTML = '<b>' + title + '</b><div><small>' + (text && text.tag ? text.tag : '') + '</small>' + (text && text.text ? text.text : (text || '')) + '</div>';
  box.appendChild(el);
  setTimeout(function () { el.style.transition = 'opacity .4s'; el.style.opacity = '0'; setTimeout(function () { el.remove(); }, 420); }, 3600);
}

/* ───────── 타이틀 ───────── */
function renderTitle() {
  $('titlePts').textContent = meta.pts;
  var sb = $('streakBadge');
  if (meta.streak.count > 1) sb.innerHTML = '<span class="sd">生</span>연속 <b>' + meta.streak.count + '일째</b> · 인생 기록부';
  else sb.innerHTML = '<span class="sd">生</span>오늘의 인생 기록부';
  $('titleBest').textContent = meta.best ? ('최고 기록: ' + meta.best.grade + ' · “' + meta.best.title + '”') : '최고 기록: 아직 없음';
  /* v17: 저장된 인생이 있으면 「이어하기」 버튼을 보여 준다 */
  var sv = loadSavedRun(), rb = $('btnResume');
  if (rb) {
    rb.classList.toggle('hidden', !sv);
    if (sv) { var sg = GOALS[sv.st.goal] || {}; $('resumeMeta').textContent = sv.st.age + '세 · ' + (sg.emoji || '') + ' ' + (sg.short || sg.name || '') + ' ' + sv.st.goalStage + '/5'; }
  }
  paintSoundBtns();
  if (meta.streak.fresh) { meta.streak.fresh = false; setTimeout(function () { $('titleStamp').classList.remove('in'); void $('titleStamp').offsetWidth; $('titleStamp').classList.add('in'); SFX.stamp(); }, 250); }
}

/* ───────── 타이틀 배경 영상 루프(v14) — 무음 클립 1종(first_love) · 자동재생 실패·모션 최소화 시 정적 커버 폴백 ───────── */
var TITLE_VID = (function () {
  var v = document.getElementById('titleBgVideo'), bg = document.getElementById('titleBg');
  if (!v || !bg) return { play: function () { }, pause: function () { }, state: function () { return { ok: false }; } };
  var broken = false;
  function off() { broken = true; bg.classList.remove('video-on'); bg.classList.add('no-video'); try { v.pause(); } catch (e) { } }
  function play() {
    if (broken || clipReduced() || S.screen !== 'title') return;
    if (!v.paused) return;
    try {
      var p = v.play();
      if (p && typeof p.catch === 'function') p.catch(function () { /* 자동재생 차단 → 정적 커버 유지(첫 터치에 다시 시도) */ });
    } catch (e) { }
  }
  function pause() { try { if (!v.paused) v.pause(); } catch (e) { } }
  if (clipReduced()) off();
  else {
    v.addEventListener('playing', function () { if (!broken) bg.classList.add('video-on'); });
    v.addEventListener('error', off);
    var src = v.querySelector('source');
    if (src) src.addEventListener('error', off);
    play();
  }
  return {
    play: play, pause: pause,
    state: function () {
      var s = v.querySelector('source');
      return { broken: broken, reduced: clipReduced(), on: bg.classList.contains('video-on'), noVideo: bg.classList.contains('no-video'),
        paused: v.paused, time: v.currentTime, ready: v.readyState, vw: v.videoWidth, loop: v.loop, muted: v.muted,
        src: s ? s.getAttribute('src') : '', poster: v.getAttribute('poster'), preload: v.getAttribute('preload') };
    }
  };
})();

/* ───────── 게임 방법 (v14) ───────── */
function openHowto() { $('howtoModal').classList.remove('hidden'); }
function closeHowto() { $('howtoModal').classList.add('hidden'); }

/* ───────── 설정(출생증명서) ───────── */
var certNo = (Math.floor(Math.random() * 9000000) + 1000000).toLocaleString();
$('certNo').textContent = String(certNo).replace(/,/g, ' ');
function rollTier() {
  var r = Math.random() * 100;
  return r < TIERS.poor.prob ? 'poor' : r < TIERS.poor.prob + TIERS.normal.prob ? 'normal' : 'rich';
}
function startStatsFor(tierKey, startAge) {
  var t = TIERS[tierKey], s = { iq: t.stats.iq, charm: t.stats.charm, body: t.stats.body, happy: t.stats.happy }, money = t.money;
  if (startAge === 14) { s.iq += 6; s.charm += 4; s.body += 4; s.happy += 1; }
  if (startAge === 30) {
    s.iq += 12; s.charm += 10; s.body += 8;
    if (tierKey === 'poor') { s.happy += 5; money = 400; }
    else if (tierKey === 'normal') { s.happy += 0; money = 2500; }
    else { s.happy += 8; money = 12000; }
  }
  return { stats: s, money: money };
}
function renderSetup() {
  var su = S.setup;
  // 칩 상태
  [].forEach.call($('chipsGender').children, function (b) { b.classList.toggle('on', b.dataset.v === su.gender); });
  [].forEach.call($('chipsTier').children, function (b) { b.classList.toggle('on', b.dataset.v === su.tier); });
  // 시작 시점
  var cs = $('chipsStart');
  if (!cs.children.length) {
    [0, 14, 30].forEach(function (k) {
      var b = document.createElement('button'); b.className = 'chip col'; b.dataset.v = k;
      b.innerHTML = '<b>' + STARTS[k].label + '</b><small>' + STARTS[k].desc + '</small>';
      b.addEventListener('click', function () { su.startAge = k; renderSetup(); });
      cs.appendChild(b);
    });
  }
  [].forEach.call(cs.children, function (b) { b.classList.toggle('on', Number(b.dataset.v) === su.startAge); });
  // 목표 (v12) — 4개 카테고리 탭 + 탭당 3~6개(최대 2줄) 버튼. 스크롤 없이 고른다.
  var tabsBox = $('goalTabs'), gg = $('goalGrid');
  var curTab = GOAL_TABS.filter(function (t) { return t.id === su.tab; })[0] || GOAL_TABS[0];
  su.tab = curTab.id;
  var tabOf = function (k) { for (var i = 0; i < GOAL_TABS.length; i++) if (GOAL_TABS[i].keys.indexOf(k) >= 0) return GOAL_TABS[i]; return null; };
  if (tabsBox && !tabsBox.children.length) {
    GOAL_TABS.forEach(function (t) {
      var b = document.createElement('button'); b.type = 'button'; b.className = 'gtab'; b.dataset.tab = t.id; b.setAttribute('role', 'tab');
      b.innerHTML = '<span class="gt-e">' + (t.emoji || '') + '</span><span class="gt-l">' + t.label + '</span>';
      b.addEventListener('click', function () { su.tab = t.id; renderSetup(); });
      tabsBox.appendChild(b);
    });
  }
  if (tabsBox) [].forEach.call(tabsBox.children, function (b) {
    var on = b.dataset.tab === su.tab;
    b.classList.toggle('on', on);
    b.setAttribute('aria-selected', on ? 'true' : 'false');
    var tt = GOAL_TABS.filter(function (t) { return t.id === b.dataset.tab; })[0];
    b.classList.toggle('has-pick', !!(su.goal && tt && tt.keys.indexOf(su.goal) >= 0));
  });
  gg.innerHTML = '';
  curTab.keys.forEach(function (k) {
    var g, b = document.createElement('button'); b.type = 'button'; b.className = 'goal'; b.dataset.v = k;
    if (k === 'random') b.innerHTML = '<span class="ge">🎲</span><span class="gn">랜덤</span>';
    else { g = GOALS[k]; b.innerHTML = '<span class="ge">' + g.emoji + '</span><span class="gn">' + (g.short || g.name) + '</span>'; }
    b.addEventListener('click', function () { su.goal = k; renderSetup(); });
    gg.appendChild(b);
  });
  [].forEach.call(gg.children, function (b) { b.classList.toggle('on', b.dataset.v === su.goal); });
  // 선택한 목표 배지 — 시작 버튼 바로 위에 이름 + 탭 배지
  var badge = $('goalPickBadge');
  if (badge) {
    var gt = su.goal ? tabOf(su.goal) : null;
    if (su.goal === 'random') badge.innerHTML = '<span class="pb-k">선택한 목표</span><span class="pb-v">🎲 랜덤 · 뜻밖의 인생</span><span class="pb-t">🌿 자유·기타</span>';
    else if (su.goal && GOALS[su.goal]) badge.innerHTML = '<span class="pb-k">선택한 목표</span><span class="pb-v">' + GOALS[su.goal].emoji + ' ' + GOALS[su.goal].name + '</span>' + (gt ? '<span class="pb-t">' + (gt.emoji || '') + ' ' + gt.label + '</span>' : '');
    else badge.innerHTML = '<span class="pb-k">선택한 목표</span><span class="pb-v pb-none">아직 고르지 않았어요 — 위 탭에서 골라 주세요</span>';
    badge.classList.toggle('none', !su.goal);
  }
  var gp = $('goalPreview');
  if (su.goal === 'random') gp.innerHTML = '🎲 <b>뜻밖의 인생</b> — ' + GOAL_KEYS.length + '개 목표 중 하나가 무작위로 정해집니다.';
  else if (su.goal) { var g = GOALS[su.goal]; var pvMs = (su.startAge === 30 && g.msA) ? g.msA : g.ms; gp.innerHTML = g.emoji + ' <b>' + g.name + '</b> — ' + pvMs.map(function (m) { return m.n; }).join(' → ') + ' <span style="color:var(--muted)">(' + g.statName + ')</span>'; }
  else gp.innerHTML = '이번 생의 목표를 하나 고르세요. 고른 목표에 따라 5개의 관문과 엔딩이 달라집니다.';
  // 증명서
  var card = $('certCard');
  if (su.tier === 'random') {
    card.innerHTML =
      '<div class="cert-top"><div class="cert-title">출 생 증 명 서</div><span class="stamp st-navy">미정</span></div>' +
      '<div class="cert-tier"><span class="em">🎲</span><div><div class="nm">운명의 주사위</div><div class="lb">무작위 뽑기 — 인생은 시작선을 고를 수 없다</div></div></div>' +
      '<div class="odds"><i style="width:28%;background:#B84535"></i><i style="width:60%;background:#2E6A50"></i><i style="width:12%;background:#C59632"></i></div>' +
      '<div class="cert-row" style="margin-top:6px"><span class="k">확률</span><span>🥣 흙수저 28% · 🍚 평범 60% · 💎 금수저 12%</span></div>' +
      '<div class="cert-note">“이번 생은 뽑기의 결과로 시작한다. 어떤 수저가 나와도 목표를 바꾸지는 않는다.”</div>' +
      (su.startAge ? '<div class="cert-past"><b>' + (su.startAge === 14 ? '14세 · 지나온 유년' : '30세 · 지나온 20대') + '</b><br>' + (su.startAge === 14 ? '유년기는 짧은 회상 두 줄로 지나간다. 중학교 교복을 입고, 그 시절로 다시 돌아간다.' : '학창과 20대는 지나갔다. 이제 30세, 지금 이 자리에서 다시 선택한다.') + '</div>' : '');
  } else {
    var t = TIERS[su.tier], ss = startStatsFor(su.tier, su.startAge);
    var past = su.startAge === 14 ? t.past14 : su.startAge === 30 ? t.past30 : '';
    card.innerHTML =
      '<div class="cert-top"><div class="cert-title">출 생 증 명 서</div><span class="stamp ' + (su.tier === 'poor' ? 'st-verm' : su.tier === 'rich' ? 'st-gold' : 'st-green') + '">' + t.name + '</span></div>' +
      '<div class="cert-tier"><span class="em">' + t.emoji + '</span><div><div class="nm">' + t.name + '</div><div class="lb">' + t.home + '</div></div></div>' +
      '<div class="cert-rows"><div class="cert-row"><span class="k">부모</span><span>' + t.parents + '</span></div></div>' +
      '<div class="cert-stats">' + ['iq', 'charm', 'body', 'happy'].map(function (k) { return '<div class="cstat"><span>' + STATN[k] + '</span><b>' + ss.stats[k] + '</b></div>'; }).join('') + '</div>' +
      '<div class="cert-money"><span>' + (ss.money < 0 ? '시작 빚' : '시작 자산') + '</span><b style="color:' + (ss.money < 0 ? 'var(--verm)' : 'var(--green)') + '">' + fmtMoney(ss.money).replace(' 원', '') + ' 원</b></div>' +
      '<div class="cert-note">“' + t.note + '”</div>' +
      (past ? '<div class="cert-past"><b>' + (su.startAge === 14 ? '14세 · 지나온 유년' : '30세 · 지나온 20대') + '</b><br>' + past + '</div>' : '') +
      (Object.keys(meta.owned).length ? '<div class="cert-past"><b>✦ 전생의 기억</b><br>' + Object.keys(meta.owned).map(function (k) { var it = MEMORY_ITEMS.filter(function (m) { return m.key === k; })[0]; return it.icon + ' ' + it.name; }).join(' · ') + '</div>' : '');
  }
}

/* ───────── 인생 시작 ───────── */
function newLifeState() {
  var su = S.setup;
  var tierKey = su.tier === 'random' ? rollTier() : su.tier;
  var goalKey = su.goal === 'random' ? pick(Object.keys(GOALS)) : su.goal;
  var ss = startStatsFor(tierKey, su.startAge);
  var s = {
    id: 'L' + Date.now() + Math.floor(Math.random() * 999),
    gender: su.gender, startAge: su.startAge, tier: tierKey, goal: goalKey,
    age: su.startAge === 30 ? 30 : su.startAge === 14 ? 14 : 6,
    stats: ss.stats, money: ss.money,
    goalStage: 0, gateCursor: 0, reqMul: null, retryBonus: 0, switched: false, retryCount: 0, careers: [], adultTrack: 0,
    used: {}, flags: {}, triedTr: {}, log: [], marks: [], adviceSeen: {},
    seenFriendAdvice: [], lastFriendAge: null, friendPopupCount: 0, friendCd: 0,   // v14: 같은 친구 조언은 한 생에 한 번 · 자동 팝업 간격·횟수
    love: { path: su.startAge >= 30 ? 'miss' : null, stage: null, crisis: null, crisisDone: 0, engaged: 0, ending: null, firstAge: su.startAge >= 30 ? 17 : null, reunionAge: null },
    rel: { firstLove: null, partner: null, spouse: null, children: [] },
    bookmarks: {}, bookmarkOrder: [], alive: true, deathAge: 80 + Math.floor(Math.random() * 9),
    partnerName: pick(PARTNER_NAMES[su.gender] || PARTNER_NAMES.m), bestMoment: null, hardestMoment: null,
    rewinds: 0, bmReturn: null, revs: 0, returning: null
  };
  s.stats.iq = clamp(s.stats.iq, 0, 100); s.stats.charm = clamp(s.stats.charm, 0, 100); s.stats.body = clamp(s.stats.body, 0, 100); s.stats.happy = clamp(s.stats.happy, 0, 100);
  // 전생 기억 적용
  var owned = meta.owned;
  if (owned.study) s.stats.iq = clamp(s.stats.iq + 4, 0, 100);
  if (owned.money) s.money += 300;
  if (owned.people) { s.stats.charm = clamp(s.stats.charm + 4, 0, 100); s.stats.happy = clamp(s.stats.happy + 3, 0, 100); }
  if (owned.body) { s.stats.body = clamp(s.stats.body + 6, 0, 100); s.deathAge += 3; }
  if (owned.time) s.rewinds = 1;
  // 과거 요약
  if (su.startAge === 14) {
    log(s, '유년 회상', TIERS[tierKey].past14);
  } else if (su.startAge === 30) {
    log(s, '20대 회상', TIERS[tierKey].past30);
    s.stats.happy = clamp(s.stats.happy + (TIERS[tierKey].key === 'poor' ? 4 : 0), 0, 100);
  }
  if (su.startAge === 30) { s.love.path = 'miss'; }
  return s;
}
function startLife() {
  if (!S.setup.goal) { toast('🎯', '이번 생의 목표를 하나 고르세요.'); return; }
  st = newLifeState();
  clearSave();   // v17: 새 인생을 시작하면 저장해 둔 이어하기 기록은 지운다
  undoReset();
  meta.lives = (meta.lives || 0) + 1; meta.gender = S.setup.gender; saveMeta();
  S.softHint = !!meta.owned.hint;
  S.cur = null; S.result = null; S.phase = 'event';
  goto('play');
  renderPlayShell(); updatePlayMeta();
  if (st.startAge === 30) { openSpecial(SPECIAL.start30, 'bm'); }
  else { nextStep(); }
  clipDream();   // v10: 이번 생의 꿈 — 목표가 직업 클립으로 이어지면 첫 장면 위에 짧게 띄운다
}
function log(s, title, text) { s.log.push({ age: s.age, t: title, c: text || '' }); }
function mark(s, scene, title) { if (scene) { s.marks.push({ scene: scene, title: title, age: s.age }); if (s.marks.length > 24) s.marks.shift(); } }

/* ───────── 목표 스탯 · 게이트 ───────── */
function goalStat(s) {
  var g = GOALS[s.goal], w = g.statW, v = 0;
  for (var k in w) v += (s.stats[k] || 0) * w[k];
  return v;
}
function nextGate() {
  var gs = gatesOf(st);
  if (st.gateCursor >= gs.length) return null;
  return gs[st.gateCursor];
}
function bigFor(s) {
  if (s.goal === 'pres' || s.goal === 'law') return SPECIAL.bigPol;
  if (s.goal === 'ceo' || s.goal === 'free') return SPECIAL.bigBiz;
  return SPECIAL.bigCareer;
}
function pickTransition(s) {
  if (s.switched) return null;
  var cands = SPECIAL.trans.filter(function (t) { return t.goal === s.goal && s.age >= t.amin && s.age <= t.amax && !s.triedTr[t.id]; });
  if (!cands.length) return null;
  var c = cands[0], p = s.age >= c.amax ? 1 : 0.32;
  if (Math.random() < p) { s.triedTr[c.id] = 1; return c; }
  return null;
}
/* ───────── v16: 직업·트랙 정합성 — 사내·사표·창업 이벤트는 그 삶을 사는 사람에게만 ─────────
   · '@office' = 30세 시작(지나온 20대가 회사 생활)으로 「서른의 기로」에서 사표를 내지 않고 직장을 지킨 트랙.
     사내 발표·이직·승진·구조조정·권고사직·정년 같은 회사원 이벤트(jobs: ['@office'])는 이 트랙에서만 나온다.
   · jobs: 허용 직업(목표 key) 목록 · anyflag: 플래그로 허용(사업 시작 등) · nojobs: 제외 직업 목록 · stageMin/stageMax: 목표 단계 제한
   · 구직·수험(토익·취업준비·면접·고시원·재수) 이벤트는 학업·취업 트랙 8직업(jobs 목록)에만 — 아이돌·배우·운동선수·크리에이터·자영업 트랙에는 나오지 않는다. */
var SELF_JOBS = ['cafe', 'bakery', 'hotel', 'interior', 'chef', 'ceo', 'free'];
function officeLife(s) {
  if (!s || s.startAge !== 30) return false;
  return !s.switched && !s.flags.bizStart && !s.flags.leftOffice;   // v18: 「서른의 기로」 '다른 길'(leftOffice)도 회사 생활 종료
}
function eventAllowed(s, o) {
  o = o || {};
  if (o.jobs && o.jobs.length) {
    var ok = o.jobs.indexOf(s.goal) >= 0 || (o.jobs.indexOf('@office') >= 0 && officeLife(s));
    if (!ok && o.anyflag && o.anyflag.length) ok = o.anyflag.some(function (f) { return !!s.flags[f]; });
    if (!ok) return false;
  }
  if (o.nojobs && o.nojobs.indexOf(s.goal) >= 0) return false;
  if (o.stageMin != null && s.goalStage < o.stageMin) return false;
  if (o.stageMax != null && s.goalStage > o.stageMax) return false;
  return true;
}
/* v18: 가족 이벤트 조건 — 배우자·자녀가 실제로 있을 때만 배우자·자녀·손주가 등장한다 */
function hasSpouse(s) {
  if (!s || !s.love) return false;
  var stg = s.love.stage;
  if (stg === 'divorced' || stg === 'broken' || stg === 'alone' || stg === 'alone_ok') return false;
  if (s.love.spouse) return true;
  return !!(s.rel && s.rel.spouse) || stg === 'married' || stg === 'haero' || stg === 'late' || stg === 'cold' || stg === 'remarried';
}
function hasChild(s) {
  if (!s) return false;
  if (s.flags && s.flags.hasChild) return true;
  return !!(s.rel && s.rel.children && s.rel.children.length);
}
function reqOk(s, req) {
  if (!req) return true;
  if (req.flag && s.flags[req.flag] !== (req.val == null ? 1 : req.val)) return false;
  if (req.spouse === true && !hasSpouse(s)) return false;
  if (req.spouse === false && hasSpouse(s)) return false;
  if (req.child === true && !hasChild(s)) return false;
  if (req.child === false && hasChild(s)) return false;
  return true;
}
function grantChild(s) {
  s.flags = s.flags || {};
  s.flags.hasChild = 1;
  s.rel = s.rel || { firstLove: null, partner: null, spouse: null, children: [] };
  if (!s.rel.children) s.rel.children = [];
  if (!s.rel.children.length) {
    var pool = s.gender === 'm' ? NAMES_F : NAMES_M, nm = pick(pool);
    if (s.partnerName === nm) nm = pool[(pool.indexOf(nm) + 1) % pool.length];
    s.rel.children.push({ name: nm });
  }
}
function pickGeneral(s) {
  var pool = EV.filter(function (e) {
    if (s.used[e.id]) return false;
    if (s.age < e.amin || s.age > e.amax) return false;
    var o = e.opts;
    if (o.tier) { if (typeof o.tier === 'string') { if (o.tier !== s.tier) return false; } else if (o.tier.indexOf(s.tier) < 0) return false; }
    if (o.sex && o.sex !== s.gender) return false;
    if (!reqOk(s, o.req)) return false;   // v18: flag + 배우자(spouse)·자녀(child) 조건
    if (!eventAllowed(s, o)) return false;
    return true;
  });
  if (!pool.length) return null;
  return pool[Math.floor(Math.random() * pool.length)];
}

/* ───────── 다음 단계 ───────── */
function nextStep() {
  var prevRes = S.result;                       // v14: 직전 결과(친구 조언 직후)를 자동 팝업 간격 판단에 넘긴다
  var afterGateFail = !!S.gateFailJustNow; S.gateFailJustNow = false;   // v14: 관문 불합격 직후 첫 다음 단계
  closeFriendPopup();
  S.phase = 'event'; S.result = null;
  if (!st || !st.alive) return;
  if (st.age >= st.deathAge || st.stats.body <= 0) return die();
  // 1) 목표 게이트
  var g = nextGate();
  if (g && st.age >= g.age) return openGate(g);
  // 2) 사랑 체인
  for (var i = 0; i < LIFE_LOVE.length; i++) {
    var lv = LIFE_LOVE[i];
    if (st.used[lv.id]) continue;
    if (st.age < lv.amin || st.age > lv.amax) continue;
    try { if (lv.need(st)) return openLove(lv); } catch (e) { }
  }
  // 3) 북마크 ① 수능
  if (!st.flags.bmExam && st.startAge !== 30 && st.age >= 18 && st.age <= 19) return openSpecial(SPECIAL.exam18, 'bm');
  // 4) 북마크 ④ 대형 사업·선거
  if (!st.flags.bmBig && st.startAge !== 30 && st.age >= 44 && st.age <= 48) return openSpecial(bigFor(st), 'bm');
  // 5) 자동 친구·선배 조언 — 「🍻 뜻밖의 연락」 팝업 (34·41·48·55세 창 · 7년 간격 · 최대 3번 · 관문 불합격 직후엔 쉼)
  var fr = autoFriendRule(st, prevRes, afterGateFail);
  if (fr) return openFriend(fr, 'auto');
  // 6) 중도 전환
  var tr = pickTransition(st);
  if (tr) return openTrans(tr);
  // 7) 일반 이벤트
  var ev = pickGeneral(st);
  if (ev) return openGeneral(ev);
  // 남은 이벤트 없음 → 나이 살짝 진행
  var before = st.age;
  advanceAge(2);
  if (st.age > before) applyLifeIncome(st.age - before);
  if (st.age === before || st.age >= 86) { st.age = st.deathAge; return die(); }
  return setTimeout(nextStep, 0);
}
function defaultJump(age) { return age < 13 ? 2 : age < 19 ? 1 : age < 30 ? 2 : age < 50 ? 3 : 4; }
function nextSpecialAge(from) {
  var f = from == null ? st.age : from, cands = [];
  var g = nextGate(); if (g) cands.push(g.age);
  /* v18: 사랑 체인의 나이 창을 나이 점프가 건너뛰지 못하게 캡한다(from = 점프 전 나이 기준).
     · 아직 창 전이면 창 시작(amin)에서 멈추고, · 지금 조건을 채운 사랑 이벤트가 창 안에 있으면 1년씩만 나이를 먹인다. */
  LIFE_LOVE.forEach(function (lv) {
    if (st.used[lv.id] || st.love.ending) return;
    var need = false; try { need = !!lv.need(st); } catch (e) { need = false; }
    if (f < lv.amin) cands.push(lv.amin);
    else if (need && f <= lv.amax) cands.push(f + 1);
  });
  if (!st.flags.bmExam && st.startAge !== 30) cands.push(18);
  if (!st.flags.bmBig && st.startAge !== 30) cands.push(44);
  cands = cands.filter(function (a) { return a > f; });
  return cands.length ? Math.min.apply(null, cands) : null;
}
function advanceAge(jump) {
  var before = st.age;
  var j = jump || defaultJump(before);
  var target = before + j;
  var ns = nextSpecialAge(before);
  if (ns !== null && target > ns) target = ns;
  st.age = Math.min(target, st.deathAge);
}

/* ───────── 초상 선택 ───────── */
var PRO = { doc: '08-doctor', pol: '09-police', law: '10-lawyer', star: '11-star', ceo: '12-ceo', cafe: '12-ceo', bakery: '12-ceo', hotel: '12-ceo', interior: '12-ceo', pres: '14-president', free: null,
  creator: '12-ceo', idol: '11-star', athlete: '07-rookie', chef: '12-ceo', beauty: '11-star', ai_founder: '12-ceo' };
function portraitFor(s) {
  var age = s.age;
  if (s.flags.bottom || s.money <= -800 || s.stats.body < 18 && age > 25) return '13-fall';
  if (age < 6) return '01-baby';
  if (age < 13) return '02-child';
  if (age < 17) return '03-teen';
  if (age < 20) return '04-exam';
  if (age < 24) return '05-college';
  var pro = PRO[s.goal]; if (s.goal === 'pres') pro = s.goalStage >= 4 ? '14-president' : (s.goalStage >= 2 ? '12-ceo' : null);
  if (age < 27) return (s.goalStage >= 1 && pro) ? pro : '06-goshiwon';
  if (age < 32) return (s.goalStage >= 1 && pro) ? pro : '07-rookie';
  if (age < 40) return (s.goalStage >= 2 && pro) ? pro : (s.goalStage >= 1 ? '07-rookie' : '06-goshiwon');
  if (age < 56) return (s.goalStage >= 3 && pro) ? pro : ((s.goalStage >= 2 && pro) ? pro : '07-rookie');
  if (age < 62) return (s.goal === 'pres' && s.goalStage >= 5) ? '14-president' : '15-senior';
  if (age < 66) return s.goal === 'pres' && s.goalStage >= 5 ? '14-president' : '15-senior';
  return '16-elder';
}
function portraitSrc(key) { return 'assets/portraits_' + st.gender + '/' + key + '.jpg'; }

/* ───────── 연출: 파티클 · 장면 · 초상 ───────── */
var PART = { birth: ['dust', 'up'], child: ['petal', 'fall'], teen: ['petal', 'fall'], youth: ['rain', 'fall'], work: ['dust', 'up'], love: ['petal', 'fall'], fall: ['rain', 'fall'], president: ['gold', 'up'], doctor: ['dust', 'up'], law: ['dust', 'up'], police: ['rain', 'fall'], star: ['gold', 'up'], senior: ['leaf', 'fall'], cover: ['dust', 'up'], free: ['petal', 'fall'] };
function spawnParticles(container, scene, n) {
  container.innerHTML = '';
  if (window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  var cfg = PART[scene] || ['dust', 'up'], cls = cfg[0], dir = cfg[1];
  var count = Math.min(n || 16, 22);
  for (var i = 0; i < count; i++) {
    var sp = document.createElement('span');
    sp.className = 'pt ' + cls + ' ' + dir;
    sp.style.left = (Math.random() * 100) + '%';
    if (dir === 'up') sp.style.top = (55 + Math.random() * 45) + '%';
    sp.style.setProperty('--dx', (Math.random() * 60 - 30) + 'px');
    sp.style.setProperty('--rot', (Math.random() * 420 - 210) + 'deg');
    sp.style.setProperty('--dur', (4.5 + Math.random() * 4) + 's');
    sp.style.setProperty('--delay', (Math.random() * 5) + 's');
    container.appendChild(sp);
  }
}
/* ───────── v15: 성별 맞춤 삽화 ─────────
   남성/여성의 뒷모습이 분명한 장면·클립은 성별 전용 수채화 컷으로 바꿔 준다.
   여자 플레이: red carpet(star·actor) · office(work·ceo) · white coat(doctor) · 노년 벤치(senior) → 여성 컷
   남자 플레이: athlete · creator · idol 클립 → 남성 컷 */
var SCENE_GENDER = { star: { f: 'scene_star_f' }, work: { f: 'scene_work_f' }, doctor: { f: 'scene_doctor_f' }, senior: { f: 'scene_senior_f' } };
var CLIP_GENDER = { actor: { f: 'actor_f' }, doctor: { f: 'doctor_f' }, ceo: { f: 'ceo_f' }, athlete: { m: 'athlete_m' }, creator: { m: 'creator_m' }, idol: { m: 'idol_m' } };
function scenePath(sceneKey, gender) {
  var g = gender || (st && st.gender) || 'm', alt = SCENE_GENDER[sceneKey] && SCENE_GENDER[sceneKey][g];
  return 'assets/' + (alt || ('scene_' + sceneKey)) + '.jpg';
}
function clipStillFor(key, gender) {
  var g = gender || (st && st.gender) || 'm', alt = CLIP_GENDER[key] && CLIP_GENDER[key][g];
  return alt ? { key: alt, base: key, url: 'assets/clips/' + alt + '.jpg' } : null;
}
function sceneImgFail(img, sceneKey) {
  var base = 'assets/scene_' + sceneKey + '.jpg';
  if (img && img.getAttribute('src') !== base) { img.onerror = null; img.src = base; }
}
var lastScene = null;
function setScene(sceneKey) {
  var a = $('sceneA'), b = $('sceneB');
  var url = scenePath(sceneKey);
  if (lastScene === null) { a.onerror = function () { sceneImgFail(a, sceneKey); }; b.onerror = function () { sceneImgFail(b, sceneKey); }; a.src = url; a.style.opacity = 1; b.src = url; b.style.opacity = 0; lastScene = sceneKey; spawnParticles($('particles'), sceneKey, 16); return; }
  if (lastScene === sceneKey) {
    // 같은 장면 연속 → 줌 방향 토글
    a.classList.toggle('alt'); b.classList.toggle('alt');
    return;
  }
  // 크로스페이드: 앞 레이어(b)에 새 컷을 깔고 페이드 인
  var showingA = a.style.opacity !== '0' && a.style.opacity !== '';
  var front = showingA ? a : b, back = showingA ? b : a;
  back.onerror = function () { sceneImgFail(back, sceneKey); };
  back.src = url; back.style.transition = 'opacity .8s ease'; back.style.opacity = 0;
  back.classList.remove('alt'); void back.offsetWidth; back.classList.add('alt');
  requestAnimationFrame(function () { back.style.opacity = 1; front.style.opacity = 0; });
  lastScene = sceneKey; spawnParticles($('particles'), sceneKey, 16);
}
/* ───────── 시네마틱 영상 클립 (v10 · Kling 10종 · 720p 무음 mp4) ─────────
   꿈·관문·사랑 갈림길처럼 인생이 갈리는 순간에만 장면 프레임(#viewport) 안에 겹쳐 약 3.9초 재생한다.
   평범한 선택·일반 이벤트에는 띄우지 않는다.
   · muted playsinline autoplay · preload="none"(src는 보여 줄 때만 지정 → 첫 로드 때 클립 0바이트)
   · 레이어 아무 곳이나 탭 / 「건너뛰기」 → 즉시 닫힘(카드·선택지는 가리지 않아 그대로 조작 가능)
   · 로드 실패·오프라인·모션 최소화 설정 → 조용히 정적 삽화로 폴백(같은 클립 재시도 안 함) */
var CLIP_KEYS = ['school', 'doctor', 'lawyer', 'president', 'actor', 'police', 'ceo', 'reconcile', 'remarriage', 'first_love', 'creator', 'idol', 'athlete'];
var CLIP_DIR = 'assets/clips/';
var CLIP_MS = 3950;
var CLIP_META = {
  school: { title: '교실의 미래', line: '교실 창가, 그때 우리는 무엇이든 될 수 있었다.' },
  doctor: { title: '새벽의 흰 가운', line: '새벽 복도, 흰 가운의 뒷모습이 되어 병원의 불을 끈다.' },
  lawyer: { title: '법정의 빛줄기', line: '목조 법정, 빛줄기 아래에서 사람의 말을 무기로 삼는다.' },
  president: { title: '국회의사당', line: '국회 단상, 스포트라이트 아래에서 이 나라의 꼭대기에.' },
  actor: { title: '레드카펫', line: '레드카펫의 불빛이 쏟아진다. 카메라가 나를 부른다.' },
  police: { title: '새벽 순찰차', line: '새벽 거리, 파란 불빛이 잠든 골목을 지킨다.' },
  ceo: { title: '서울의 스카이라인', line: '창밖 서울의 스카이라인이 펼쳐진다. 저 위가 내 자리다.' },
  reconcile: { title: '비 갠 식탁', line: '비가 그친 창가, 식탁 위에 두 그릇의 찌개가 나란히 놓였다.' },
  remarriage: { title: '가을 공원의 벤치', line: '가을 공원 벤치, 늦게 찾아온 황혼의 손을 잡았다.' },
  first_love: { title: '노을빛 골목', line: '노을빛 골목길, 그 시절 그대로의 얼굴이 서 있다.' },
  creator: { title: '노을 진 책상', line: '노을 진 책상, 링라이트를 켠다. 카메라 앞에서 오늘의 이야기가 시작된다.' },
  idol: { title: '무대 위의 첫 음', line: '조명이 꺼지고, 첫 음이 터진다. 함성이 내 이름을 부른다.' },
  athlete: { title: '결승선', line: '트랙 위에 해가 뜬다. 숨이 차오르고, 결승선이 가까워진다.' }
};
/* 목표(직업) → 클립: 시작할 때 '이번 생의 꿈' · 진로 전환 · 관문 통과 · 성적표 하이라이트 */
var GOAL_CLIP = { doc: 'doctor', law: 'lawyer', pres: 'president', star: 'actor', pol: 'police', ceo: 'ceo',
  creator: 'creator', idol: 'idol', athlete: 'athlete', ai_founder: 'ceo' };
/* 관문(0부터) 통과 뒤 클립을 띄우는 단계 — 직업인이 되는 순간과 정점(5단계) */
var GATE_CLIP_GI = { doc: [2, 4], law: [3, 4], pres: [2, 4], pol: [2, 4], star: [1, 4], ceo: [2, 4], creator: [2, 4], idol: [1, 4], athlete: [2, 4], ai_founder: [1, 4] };
/* 일반 이벤트 id → 클립: 학창 시절의 진로 상담(문·이과 갈림길 · 아버지와의 마지막 진로 상담) = 교실의 미래 */
var EVENT_CLIP = { m12: 'school', m22: 'school' };
function clipReduced() { return !!(window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches); }
/* 사랑 갈림길 → 클립 (사랑 이벤트 id · 선택 index 기준으로만 명시) */
function loveClipFor(lv, idx) {
  var id = lv ? lv.id : '';
  if (id === 'lv7a') return { key: 'reconcile', label: '화해' };                    // 다시 식탁에 마주 앉아
  if (id === 'lv7c' && idx === 0) return { key: 'reconcile', label: '늦은 화해' };  // 냉전 끝, 문을 두드린 밤
  if (id === 'lv7b' && idx === 0) return { key: 'remarriage', label: '재혼' };      // 이혼 후 새로운 사람과 재혼
  if (id === 'lv7b' && idx === 2) return { key: 'first_love', label: '첫사랑' };    // 이혼 후 첫사랑에게 연락
  if (id === 'lv3b' && idx === 0) return { key: 'first_love', label: '우연한 재회' };      // 서점 앞 재회 → 연락처 교환
  if (id === 'lv8' && idx === 0) return { key: 'first_love', label: korYears(loveReunionYears(st)) + ' 만의 재회' };  // 편지를 들고 만나러 간다 — v17: 실제 경과 햇수
  return null;
}
function clipForGate(goal, gi) {
  var list = GATE_CLIP_GI[goal];
  if (!list || !GOAL_CLIP[goal] || list.indexOf(gi) < 0) return '';
  return GOAL_CLIP[goal];
}
/* 성적표 「이번 생의 한 장면」 — 5/5 완주한 직업 클립, 또는 남은 사랑 결말 클립 */
function clipForReport(s) {
  if (!s || !s.result) return '';
  if (s.goalStage >= 5 && GOAL_CLIP[s.goal]) return GOAL_CLIP[s.goal];
  var le = s.result.loveEnding;
  if (le === 'reunion') return 'first_love';
  if (le === 'remarried') return 'remarriage';
  if (le === 'haero' || le === 'late') return 'reconcile';
  return '';
}
/* v15: 성적표 히어로 — 이 성별에 맞는 수채화 컷(clips/actor_f · doctor_f · ceo_f · athlete_m …)이 있으면
   영상 대신 그 한 장을 보여 주고, 없으면 기존 직업 클립 영상을 그대로 쓴다. */
function reportHeroFor(s) {
  var key = clipForReport(s);
  if (!key) return null;
  var meta = CLIP_META[key] || {}, still = clipStillFor(key, s.gender);
  if (still) return { key: key, still: still.key, video: false, url: still.url, poster: '', line: meta.line || '', title: meta.title || '' };
  return { key: key, still: '', video: true, url: CLIP_DIR + key + '.mp4', poster: CLIP_DIR + key + '.jpg', line: meta.line || '', title: meta.title || '' };
}
function hideClip(reason) {
  var layer = $('clipLayer'), v = $('clipVideo'), im = $('clipImg');
  if (S.clip && !S.clip.done) {
    S.clip.done = true; S.clip.reason = reason || 'hide';
    if (S.clip.timer) { clearTimeout(S.clip.timer); S.clip.timer = null; }
    S.lastClip = { key: S.clip.key, alt: S.clip.alt || null, reason: S.clip.reason, at: Date.now(), elapsed: Date.now() - S.clip.at, played: !!S.clip.played, failed: !!S.clip.failed };
    var cb = S.clip.onDone; S.clip.onDone = null;
    if (layer) { layer.classList.add('hidden'); layer.setAttribute('aria-hidden', 'true'); }
    if (im) { im.classList.add('hidden'); im.onerror = null; }
    if (v) { v.onended = null; v.onerror = null; try { v.pause(); } catch (e) { } }
    if (cb) { try { cb(); } catch (e) { } }
    return true;
  }
  if (layer && !layer.classList.contains('hidden')) { layer.classList.add('hidden'); layer.setAttribute('aria-hidden', 'true'); }
  if (im) { im.classList.add('hidden'); im.onerror = null; }
  if (v) { try { v.pause(); } catch (e) { } }
  return false;
}
function clipFallback(key) {
  S.clipFail[key] = 1;   // 오프라인·미지원: 이번 실행에서는 같은 클립을 다시 시도하지 않고 정적 삽화 유지
  if (S.clip && S.clip.key === key && !S.clip.done) { S.clip.failed = true; hideClip('fallback'); }
}
function showClip(key, opts) {
  opts = opts || {};
  if (!key || CLIP_KEYS.indexOf(key) < 0) return false;
  var layer = $('clipLayer'), v = $('clipVideo'), im = $('clipImg');
  if (!layer || !v) return false;
  hideClip('replace');
  var still = clipStillFor(key);   // v15: 이 성별에 맞는 정적 수채화 컷이 있으면 영상 대신 그 한 컷을 보여 준다
  if (clipReduced() || (!still && S.clipFail[key]) || (still && S.clipFail[still.key])) {
    var why = clipReduced() ? 'reduced-motion' : 'fallback';
    S.lastClip = { key: key, alt: still ? still.key : null, reason: why, at: Date.now(), elapsed: 0, played: false, failed: true };
    return false;
  }
  var meta = CLIP_META[key] || {};
  layer.dataset.clip = key;
  layer.dataset.still = still ? still.key : '';
  $('clipLabel').textContent = opts.label || meta.title || '';
  $('clipLine').textContent = opts.line || meta.line || '';
  layer.classList.remove('hidden'); layer.setAttribute('aria-hidden', 'false');
  S.clip = { key: key, alt: still ? still.key : null, still: !!still, at: Date.now(), done: false, reason: '', played: false, failed: false, timer: null, onDone: opts.onDone || null };
  // 다시 나타날 때마다 페이드 인 재생
  layer.style.animation = 'none'; void layer.offsetWidth; layer.style.animation = '';
  if (still) {
    /* 정적 삽화 클립 — 같은 길이(3.95초)만큼 부드럽게 확대되며 머문다. 실패하면 조용히 정적 장면으로 폴백 */
    try { v.pause(); } catch (e) { }
    v.onended = null; v.onerror = null; v.removeAttribute('src');
    if (im) {
      im.onerror = function () { S.clipFail[still.key] = 1; S.clipFail[key] = 1; if (S.clip && S.clip.key === key && !S.clip.done) { S.clip.failed = true; hideClip('fallback'); } };
      im.src = still.url; im.classList.remove('hidden');
    }
    S.clip.played = true;
    if (S.clip && !S.clip.done) { S.clip.timer = setTimeout(function () { if (S.clip && S.clip.key === key && !S.clip.done) hideClip('timer'); }, opts.ms || CLIP_MS); }
    return true;
  }
  if (im) { im.classList.add('hidden'); im.onerror = null; }
  v.onended = function () { if (S.clip && S.clip.key === key) hideClip('ended'); };
  v.onerror = function () { if (S.clip && S.clip.key === key && !S.clip.done) clipFallback(key); };
  v.poster = CLIP_DIR + key + '.jpg';
  if (v.getAttribute('src') !== CLIP_DIR + key + '.mp4') v.src = CLIP_DIR + key + '.mp4';
  try { v.currentTime = 0; } catch (e) { }
  try {
    v.muted = true;
    var pr = v.play();
    if (pr && pr.then) pr.then(function () { if (S.clip && S.clip.key === key && !S.clip.done) S.clip.played = true; },
      function () { if (S.clip && S.clip.key === key && !S.clip.done) clipFallback(key); });
  } catch (e) { clipFallback(key); }
  if (S.clip && !S.clip.done) { S.clip.timer = setTimeout(function () { if (S.clip && S.clip.key === key && !S.clip.done) hideClip('timer'); }, opts.ms || CLIP_MS); }
  return true;
}
/* 트리거 도우미 — 각 갈림길에서 한 줄로 호출 */
function clipDream() {
  var key = GOAL_CLIP[st && st.goal];
  if (key) showClip(key, { label: '이번 생의 꿈', line: GOALS[st.goal].line });
}
function clipTrans() {
  var key = GOAL_CLIP[st && st.goal];
  if (key) showClip(key, { label: '진로 전환 · ' + GOALS[st.goal].name, line: GOALS[st.goal].line });
}
function clipGatePassed(gi, g) {
  var key = clipForGate(st && st.goal, gi);
  if (!key) return;
  if (gi === 4) { showClip(key, { label: '정점 · ' + GOALS[st.goal].name, line: GOALS[st.goal].line }); return; }
  var ms = msOf(st)[gi];
  showClip(key, { label: '그날의 장면', line: ms ? ms.n + ' — ' + g.title : g.title });
}
function clipLoveChoice(lv, idx) {
  var c = loveClipFor(lv, idx);
  if (c) showClip(c.key, { label: c.label, line: (CLIP_META[c.key] || {}).line });
}
function clipEvent(ev) {
  var key = ev ? EVENT_CLIP[ev.id] : '';
  if (key) showClip(key, { label: '학창 시절의 미래', line: (CLIP_META[key] || {}).line });
}
function faceTagFor(kind, good) {
  if (kind === 'gate') return good ? '성취' : '절망';
  if (kind === 'love') return '설렘';
  if (kind === 'bm') return '갈림길';
  if (st.flags.bottom) return '절망';
  return '';
}
/* 사랑 체인의 위기·이혼·냉전(장면 'fall')은 설렘이 아니라 고민 표정 */
function loveIsCrisis(lv) {
  return !!(lv && (lv.scene === 'fall' || lv.stamp === '위기' || lv.stamp === '이혼' || lv.stamp === '냉전'));
}
function loveFaceTag(lv) { return loveIsCrisis(lv) ? '고민' : '설렘'; }
/* 나이대 라벨 — 이벤트 태그와 같은 학제 기준
   (유년 6~8 / 초등 9~12 / 중학 13~15 / 고1~고3 16~18 / 20대 이벤트 19~ → 청년)
   청년 19~39 · 중년 40~59 · 노년 60~ */
function ageBandLabel(age) {
  if (age <= 8) return '유년';
  if (age <= 12) return '초등학생';
  if (age <= 15) return '중학생';
  if (age <= 18) return '고등학생';
  if (age <= 39) return '청년';
  if (age <= 59) return '중년';
  return '노년';
}

/* ───────── v18: 생애 현금흐름 — 관문 즉시 지급 + 턴마다 연 수입 − 생활비 ───────── */
function applyLifeIncome(years) {
  if (!st || !CAREER_FLOW[st.goal] || !(years > 0)) return 0;
  var f = CAREER_FLOW[st.goal], stage = clamp(st.goalStage || 0, 0, 5);
  var gross = (f.pay[stage] || 0) * years, cost = (f.cost[stage] || 0) * years, net = gross - cost;
  if (!net) return 0;
  st.money += net;
  st.lastIncome = { gross: gross, cost: cost, net: net, years: years, stage: stage, age: st.age };
  S.incomeFx = st.lastIncome;
  return net;
}
function moneyText(m) { return (m < 0 ? '빚 ' : '') + fmtMoney(m); }
var _moneyAnim = null;
function animateMoney(from, to) {
  var el = $('moneyTxt'); if (!el) return;
  if (_moneyAnim) cancelAnimationFrame(_moneyAnim);
  if (typeof clipReduced === 'function' && clipReduced()) { el.textContent = moneyText(to); return; }
  var t0 = null, dur = 420;
  function step(t) {
    if (t0 == null) t0 = t;
    var k = Math.min(1, (t - t0) / dur), e = 1 - Math.pow(1 - k, 3);
    el.textContent = moneyText(from + (to - from) * e);
    if (k < 1) _moneyAnim = requestAnimationFrame(step); else { _moneyAnim = null; el.textContent = moneyText(to); }
  }
  _moneyAnim = requestAnimationFrame(step);
}
var _incomeFxTimer = null;
function showIncomeFx(fx) {
  var el = $('moneyFloat'); if (!el) return;
  var sign = fx.net > 0 ? '+' : '';
  el.textContent = sign + fmtMoney(fx.net) + ' ' + (fx.net > 0 ? '↑' : '↓');
  el.title = '연 수입 ' + fmtMoney(fx.gross) + ' · 생활비 −' + fmtMoney(fx.cost) + ' (' + fx.years + '년)';
  el.className = 'money-float show ' + (fx.net < 0 ? 'neg' : 'up');
  if (_incomeFxTimer) clearTimeout(_incomeFxTimer);
  _incomeFxTimer = setTimeout(function () { el.className = 'money-float'; }, 1900);
}

/* ───────── 플레이 화면 셸 ───────── */
function renderPlayShell() { }
function updatePlayMeta() {
  if (!st) return;
  var g = GOALS[st.goal];
  var ms = msOf(st), next = nextGate();
  var label = st.age + '세 · ' + ageBandLabel(st.age);
  $('playAgePill').textContent = label;
  var span = st.deathAge || 84;   // v18: 실제 수명(80~88세)과 진행률을 일치
  $('ageFill').style.width = Math.min(100, st.age / span * 100) + '%';
  $('ageTxt').textContent = st.age + ' / ' + span + '세';
  $('goalName').textContent = g.emoji + ' ' + (g.short || g.name);
  $('goalDots').innerHTML = ms.map(function (m, i) { return '<i class="' + (i < st.goalStage ? 'on' : '') + '"></i>'; }).join('');
  $('goalMs').textContent = st.goalStage >= ms.length ? '5/5 완주' : (st.goalStage + 1) + '/' + ms.length + ' ' + ms[st.goalStage].n;
  $('loveChip').textContent = loveChipText();
  ['iq', 'charm', 'body', 'happy'].forEach(function (k) { $('playAgePill').parentNode; var el = document.querySelector('.stat-row .st[data-k="' + k + '"] b'); if (el) el.textContent = st.stats[k]; });
  var mt = $('moneyTxt'); mt.textContent = moneyText(st.money); mt.classList.toggle('neg', st.money < 0);
  if (S.incomeFx) { var fx = S.incomeFx; S.incomeFx = null; animateMoney(st.money - fx.net, st.money); showIncomeFx(fx); }
  $('tierMini').textContent = TIERS[st.tier].emoji + ' ' + TIERS[st.tier].name + ' 출신' + (st.switched ? ' · 전환' : '');
  $('btnPlaySound').textContent = meta.sound ? '♪' : '✕';
  // 초상
  var pk = portraitFor(st);
  var pi = $('portraitImg'), src = portraitSrc(pk);
  if (pi.getAttribute('data-k') !== src) { pi.src = src; pi.setAttribute('data-k', src); }
  $('faceTag').textContent = faceTagOf(st).text || '';
  updateUndoBtn();
}
function faceTagOf(s) { return { text: S.faceTag || '' }; }
function loveChipText() {
  var l = st.love, rel = st.rel;
  if (!l) return '';
  if (l.ending === 'haero' || l.stage === 'haero') return '❤️ 해로 · ' + (rel.spouse ? rel.spouse.name : '');
  if (l.stage === 'late') return '❤️ 늦은 화해';
  if (l.stage === 'cold') return '💔 냉전';
  if (l.stage === 'reunion') return '❤️ 재회 · ' + (rel.firstLove ? rel.firstLove.name : '');
  if (l.stage === 'remarried') return '❤️ 재혼 · ' + (rel.spouse ? rel.spouse.name : '');
  if (l.stage === 'divorced') return '💔 이혼';
  if (l.stage === 'alone_ok' || l.stage === 'alone') return '🌿 혼자의 삶';
  if (l.stage === 'married') return '❤️ 배우자 ' + (rel.spouse ? rel.spouse.name : '');
  if (l.stage === 'dating' || l.stage === 'dating2') return '❤️ ' + (rel.partner ? rel.partner.name : '연인');
  if (l.stage === 'broken') return '💔 이별';
  if (l.path) return '❤️ 첫사랑의 기억';
  return '';
}
/* ───────── v15: 평생의 동반자 이름 ─────────
   state.partnerName은 인생 시작 때 성별에 맞춰 정해진다(여자 플레이=지훈·현우·민수·도현·성민 / 남자 플레이=서연·수진·지은·은지·민지).
   첫사랑이 아닌 새 인연·배우자는 이 이름을 쓰고, 회고록은 실제 곁을 지킨 사람(배우자>연인>첫사랑>partnerName)을 부른다. */
function partnerPoolFor(g) { return g === 'm' ? NAMES_F : NAMES_M; }
function freshPartnerName(s) {
  var pool = partnerPoolFor(s.gender), nm = s.partnerName || pool[0];
  var fl = s.rel && s.rel.firstLove && s.rel.firstLove.name;
  if (fl && fl === nm) { var i = pool.indexOf(nm); if (i >= 0) nm = pool[(i + 1) % pool.length]; if (nm === fl) nm = pool[(i + 2) % pool.length]; }
  s.partnerName = nm; return nm;
}
function partnerNameOf(s) {
  if (!s) return '';
  if (s.rel && s.rel.spouse && s.rel.spouse.name) return s.rel.spouse.name;
  if (s.rel && s.rel.partner && s.rel.partner.name) return s.rel.partner.name;
  if (s.rel && s.rel.firstLove && s.rel.firstLove.name) return s.rel.firstLove.name;
  return s.partnerName || (s.gender === 'm' ? PARTNER_NAMES.m[0] : PARTNER_NAMES.f[0]);
}
function ensureNames() {
  var l = st.love;
  var pool = partnerPoolFor(st.gender);
  var toName = pick(pool);
  if (st.partnerName && toName === st.partnerName) toName = pool[(pool.indexOf(toName) + 1) % pool.length];
  if (l.path && !st.rel.firstLove) st.rel.firstLove = { name: toName, memo: '첫사랑' };
}

/* ───────── v17: 나이·연수 정합성 — 실제 나이에서 계산한 경과 햇수 ─────────
   고정 문구('오십 년 만', '이십 년 만' 등)는 52세에 나오면 2살에 만난 셈이 되는 오류를 만들었다.
   이제 문구는 토큰({sinceLove}·{sinceHS}·{workYears})으로 두고, 화면에 그릴 때 현재 나이에서 뺀 햇수를 우리말 수사로 채운다.
   · firstAge = 첫사랑과 처음 만난 나이 (lv1 첫사랑 이벤트에서 기록 · 30세 시작은 지나온 학창 시절 기준 17세)
   · reunionAge = 재회(연락)가 실제로 온 나이 (lv8 · lv7b 첫사랑 연락에서 기록) */
function loveFirstAge(s) {
  var l = (s && s.love) || {};
  if (l.firstAge) return l.firstAge;
  return (s && s.startAge >= 30) ? 17 : 16;
}
function loveSinceYears(s) {
  var age = s && s.age != null ? s.age : loveFirstAge(s);
  return Math.max(1, Math.round(age - loveFirstAge(s)));
}
function loveReunionYears(s) {
  var l = (s && s.love) || {}, age = s && s.age != null ? s.age : 0;
  var ra = l.reunionAge || age;
  return Math.max(1, Math.round(ra - loveFirstAge(s)));
}
function korNativeNum(n) {
  n = Math.max(0, Math.min(99, Math.round(n)));
  if (n === 0) return '영';
  var ones = ['', '한', '두', '세', '네', '다섯', '여섯', '일곱', '여덟', '아홉'];
  var tens = ['', '열', '스물', '서른', '마흔', '쉰', '예순', '일흔', '여든', '아흔'];
  var t = Math.floor(n / 10), o = n % 10;
  if (!t) return o === 1 ? '한' : ones[o];
  return tens[t] + (o ? (o === 1 && t === 1 ? '한' : ones[o]) : '');
}
function korYears(n) { return korNativeNum(n) + ' 해'; }

/* ───────── 이벤트 열기 ───────── */
/* v13: {he}는 배우자 — 남자 플레이(배우자=여성)면 '그녀가', 여자 플레이(배우자=남성)면 '그가'
   {child} 남자→아들·여자→딸 / {call} 남자→아빠·여자→엄마 / {parent} 남자→아버지·여자→어머니 / {grand} 남자→할아버지·여자→할머니
   v17: {sinceLove} 첫사랑 이후 경과 · {sinceHS} 고등학교 졸업(18세) 이후 경과 · {workYears} 사회생활(24세) 이후 경과 */
function tok(t) {
  if (!t) return '';
  var m = st && st.gender === 'm';
  var out = t.replace(/\{child\}/g, m ? '아들' : '딸').replace(/\{call\}/g, m ? '아빠' : '엄마').replace(/\{he\}/g, m ? '그녀가' : '그가')
    .replace(/\{parent\}/g, m ? '아버지' : '어머니').replace(/\{grand\}/g, m ? '할아버지' : '할머니');
  if (out.indexOf('{sinceLove}') >= 0) out = out.replace(/\{sinceLove\}/g, korYears(loveSinceYears(st)));
  if (out.indexOf('{sinceHS}') >= 0) out = out.replace(/\{sinceHS\}/g, korYears(Math.max(1, ((st && st.age) || 18) - 18)));
  if (out.indexOf('{workYears}') >= 0) out = out.replace(/\{workYears\}/g, korYears(Math.max(1, ((st && st.age) || 30) - 24)));
  return out;
}
function showCur(scene, stamp, stampCls, title, text, choices, extra) {
  var tTitle = tok(title);
  S.cur = { scene: scene, stamp: stamp, stampCls: stampCls, title: tTitle, text: tok(text), choices: choices, extra: extra || {} };
  S.faceTag = extra && extra.kind === 'love' ? loveFaceTag(extra.ev) : extra && extra.kind === 'bm' ? '갈림길' : (extra && extra.kind === 'gate' ? '관문' : (extra && extra.kind === 'friend' ? '조언' : ''));
  S.phase = 'event'; S.result = null;
  if (S.clip && !S.clip.done) hideClip('nav');   // 새 장면을 열면 앞 장면의 클립은 닫는다
  setScene(scene);
  updatePlayMeta();
  $('vpCap').innerHTML = '<b>' + st.age + '세</b>' + (S.cur.extra.cap || tTitle);
  renderCard();
  var card = $('eventCard'); card.scrollTop = 0;
  // 장면 감정에 맞는 짧은 순간 음악 — 사랑 설렘 bright · 위기 tense · 노년 nostalgia (기본 calm은 깔지 않음 = 조용)
  // 진행 중인 앞 프레이즈는 끊지 않는다(soft) — 다음 장면을 열 때마다 음악이 잘리지 않도록
  var evMood = bgmMoodFor(S.cur, st.age);
  if (evMood !== 'calm') BGM.setMood(evMood, { reason: 'event', soft: true });
}
function probLabel(pc) { return pc >= 70 ? '승산 높음' : pc >= 45 ? '해볼 만함' : '도전'; }   // v19: 확률과 라벨 100% 일치(70%+ 높음 · 45~69 해볼 만함 · 44%- 도전)
function riskTip(p) { return '🎲 성공 ' + Math.round(p * 100) + '% · ' + probLabel(p * 100); }
function openGeneral(ev) {
  var chs = ev.choices.map(function (c, i) { return { t: c.t, tip: c.risk ? riskTip(c.risk.p) : optTip(c), eff: c.eff, res: c.res, raw: c }; });
  showCur(ev.scene, ev.stamp, '', ev.title, ev.text, chs, { kind: 'event', ev: ev, adv: ev.opts.adv });
  if (S.softHint && ev.opts.adv) showAdvInline(ev.opts.adv);
}
function optTip(c) { return c.tip || ''; }
function openGate(g) {
  var gi = st.gateCursor;
  // v12: 선택지마다 지금 스탯 기준 실제 합격 확률을 함께 보여 준다(공정한 판정).
  var chs = g.choices.map(function (c) {
    var pr = Math.round(gateProbOf(g, gi, c) * 100);
    return { t: c.t, tip: probLabel(pr) + ' · ' + pr + '%', eff: c.eff, raw: c };
  });
  showCur(g.scene, g.stamp, 'gold', g.title, g.text, chs, { kind: 'gate', ev: g, gi: gi, cap: GOALS[st.goal].name + ' · ' + msOf(st)[gi].n });
  $('vpCap').innerHTML = '<b>' + st.age + '세 · 관문</b>' + g.title;
}
/* v12 합격 확률 — 스탯이 요구치보다 높으면 확률이 오르고, '승산 높음' 선택은 보너스를 두 배로 받는다.
   기본 50% + (스탯−요구치)×3.5% + 보너스×2 + 전생기억 + 재도전 보너스 (12%~96%).
   → 평범한 노력(승산 높음)으로도 보통 60~80%는 붙는다 — 한 번 떨어졌다고 인생이 끝나지 않는다. */
var GATE_MAX_RETRY = 2, GATE_RETRY_CAP = 0.30, GATE_PROB_CAP = 0.90;
/* v18 확률 재조정 — 기본 34% + (스탯−요구치)×4.0% + 선택 보너스×1.5 + 전생기억 3% + 재도전 보너스(최대 +30%), 상한 90%
   → 재시도 없이 5/5 가 100% 되지 않고, 스탯·선택·재도전으로 충분히 도달 가능하다. */
function gateProbOf(g, gi, c) {
  var req0 = GATE_REQ[gi] != null ? GATE_REQ[gi] : 60;
  var req = st.reqMul ? req0 * st.reqMul : req0;
  var stat = goalStat(st);
  if (st.goal === 'ceo') stat += clamp(st.money / 800, 0, 12);
  var memB = meta.owned.study ? 0.03 : 0;
  return clamp(0.34 + (stat - req) * 0.040 + (c.bonus || 0) * 1.5 + memB + (st.retryBonus || 0), 0.08, GATE_PROB_CAP);
}
function openLove(lv) {
  ensureNames();
  if (lv.bm) saveBookmark(lv.bm, lv.title, lv.id, 'love');
  var chs = lv.choices.map(function (c) { return { t: c.t, tip: c.tip || '', eff: c.eff, res: c.res, raw: c }; });
  showCur(lv.scene, lv.stamp, 'verm', lv.title, lv.text, chs, { kind: 'love', ev: lv, bm: lv.bm });
}
function openSpecial(ev, as) {
  if (ev.bm) saveBookmark(ev.bm, ev.title, ev.id, 'special');
  var chs = ev.choices.map(function (c) { return { t: c.t, tip: c.tip || '', eff: c.eff, res: c.res, raw: c }; });
  showCur(ev.scene, ev.stamp, 'verm', ev.title, ev.text, chs, { kind: 'bm', ev: ev });
}
function openTrans(tr) {
  var chs = [{ t: tr.t, tip: '전환', eff: { happy: 3, iq: 2 }, res: tr.r, raw: { trans: true } }, { t: '지금 길을 계속 간다', tip: '유지', eff: { iq: 3 }, res: '흔들리는 마음을 접어 두었다. 원래 가던 길이 여전히 내 길이다.', raw: {} }];
  showCur(tr.scene, tr.stamp, 'verm', tr.title, tr.text, chs, { kind: 'trans', ev: tr });
}

/* ───────── 🍻 친구·선배 조언 (v11 · v14 개편) ─────────
   지금의 나이·스탯·자산·진로를 실제로 읽어(LIFE_FRIEND.rules[].when) 맞는 제안 하나를 고른다.
   수락 → switchGoal(성인 트랙·나이 건너뛰기) · 보류 → 메모 · 거절 → 같은 제안 안 함.
   v14: 한 생에 같은 조언은 딱 한 번(st.seenFriendAdvice) — 자동·수동 모두 아직 안 본 조언만 고른다.
        자동 조언은 「🍻 뜻밖의 연락」 팝업 카드로 뜨고, 간격 7년 · 한 생 최대 3번 · 관문 불합격 직후 금지. */
var FRIEND_AUTO_MAX = 3;     // v14: 한 생에 자동 팝업은 최대 3번
var FRIEND_AUTO_GAP = 7;     // v14: 자동 팝업 사이 최소 7년 간격
function friendSeen(s, id) { return !!(s && s.seenFriendAdvice && s.seenFriendAdvice.indexOf(id) >= 0); }
function friendRuleBlocked(s, r) {
  if (friendSeen(s, r.id)) return true;                         // v14: 이미 본 조언은 다시 안 나온다(보류해도)
  var v = s.flags['frd_' + r.id];
  if (v === 'accepted' || v === 'declined') return true;
  if (r.to && r.to === s.goal) return true;
  return false;
}
function pickFriendRule(s) {
  var rules = LIFE_FRIEND.rules || [];
  for (var i = 0; i < rules.length; i++) {
    var r = rules[i];
    if (friendRuleBlocked(s, r)) continue;
    var ok = false; try { ok = !!r.when(s); } catch (e) { ok = false; }
    if (ok) return r;
  }
  return null;
}
function friendRuleById(id) { var rs = LIFE_FRIEND.rules || []; for (var i = 0; i < rs.length; i++) if (rs[i].id === id) return rs[i]; return null; }
function autoFriendRule(s, prevRes, afterGateFail) {
  var ages = LIFE_FRIEND.autoAges || [];
  if ((s.friendPopupCount || 0) >= FRIEND_AUTO_MAX) return null;                    // 한 생 최대 3번
  if (s.age < LIFE_FRIEND.minAge) return null;
  if (s.lastFriendAge != null && s.age - s.lastFriendAge < FRIEND_AUTO_GAP) return null;   // 최소 7년 간격
  if (s.friendCd && s.age < s.friendCd) return null;
  if (afterGateFail) return null;                                                   // 관문 불합격 직후엔 띄우지 않는다
  if (prevRes && prevRes.kind === 'gate' && !prevRes.good) return null;             // (구버전 호환)
  if (prevRes && prevRes.kind === 'friend') return null;                            // 조언 바로 다음에 또 띄우지 않는다
  for (var i = 0; i < ages.length; i++) {
    var a = ages[i];
    if (s.age < a) continue;
    var key = 'frdM_' + a;
    if (s.flags[key]) continue;
    if (s.age > a + 7) { s.flags[key] = 1; continue; }      // 한참 지난 자리는 건너뜀
    var r = pickFriendRule(s);
    if (!r || !r.to) return null;                            // 진로 제안(안 본 것)이 없으면 자동으로 띄우지 않는다
    s.flags[key] = 1;
    return r;
  }
  return null;
}
/* ── 🍻 뜻밖의 연락 팝업 (v14) — 자동 친구 조언은 화면 위로 떠오르는 팝업 카드로 ── */
function friendPopupOpen() { return !$('friendPopup').classList.contains('hidden'); }
function openFriendPopup(rule) {
  if (!rule || !S.cur || !(S.cur.extra && S.cur.extra.kind === 'friend') || S.cur.extra.rule !== rule || S.phase !== 'event') return;
  $('fpMeta').textContent = st.age + '세 · ' + (rule.who || '친구');
  $('fpTitle').textContent = rule.title;
  $('fpText').textContent = S.cur.text;
  $('fpChoices').innerHTML = S.cur.choices.map(function (c, i) {
    return '<button class="fp-choice' + (i === 0 ? ' offer' : '') + '" type="button" data-i="' + i + '"><span class="fpc-n">' + (i + 1) + '</span><span class="fpc-t">' + c.t + '</span>' + (c.tip ? '<span class="fpc-tip">' + c.tip + '</span>' : '') + '</button>';
  }).join('');
  var card = $('friendPopup').querySelector('.fp-card');
  if (card) { card.style.animation = 'none'; void card.offsetWidth; card.style.animation = ''; }   // 스프링 등장을 매번 새로
  $('friendPopup').classList.remove('hidden');
  SFX.ding();
}
function closeFriendPopup() { var p = $('friendPopup'); if (p && !p.classList.contains('hidden')) p.classList.add('hidden'); }
function openFriend(rule, via, reopen) {
  if (!rule) return;
  var isOffer = !!rule.to;
  var chs = isOffer ? [
    { t: rule.offer, tip: '진로 전환', eff: { happy: 4, iq: 2 }, res: rule.acceptRes, raw: { friend: 'accept' } },
    { t: '일단 메모해 두고 생각해 볼게', tip: '보류', eff: { happy: 1 }, res: rule.holdRes, raw: { friend: 'hold' } },
    { t: '고마워, 난 내 길 갈게', tip: '유지', eff: { iq: 1, happy: 1 }, res: rule.declineRes, raw: { friend: 'decline' } }
  ] : [
    { t: '고마워, 그 말이 힘이 된다', tip: '감사', eff: { happy: 2, charm: 1 }, res: rule.acceptRes, raw: { friend: 'cheer' } },
    { t: '일단 메모해 두고 생각해 볼게', tip: '보류', eff: { iq: 1, happy: 1 }, res: rule.holdRes, raw: { friend: 'hold' } }
  ];
  var txt = typeof rule.text === 'function' ? rule.text(st) : rule.text;
  st.friendCd = st.age + (LIFE_FRIEND.cooldownYears || 3);
  st.seenFriendAdvice = st.seenFriendAdvice || [];
  if (st.seenFriendAdvice.indexOf(rule.id) < 0) st.seenFriendAdvice.push(rule.id);   // v14: 보여 준 순간 '봤음' 기록
  if (!reopen) {
    st.friendOffers = st.friendOffers || [];
    st.friendOffers.push({ age: st.age, id: rule.id, via: via || 'manual' });
    if (via === 'auto') { st.lastFriendAge = st.age; st.friendPopupCount = (st.friendPopupCount || 0) + 1; }
  }
  showCur(rule.scene || 'youth', '🍻 친구 조언', 'gold', rule.title, txt, chs, { kind: 'friend', rule: rule, via: via || 'manual' });
  if (via === 'auto') openFriendPopup(rule);   // 자동 조언은 뜻밖의 연락 팝업으로
}
function friendBtnClick() {
  if (!st || S.screen !== 'play' || S.phase !== 'event' || !S.cur) return;
  var ex = S.cur.extra || {};
  if (ex.kind === 'gate') { toast('🍻', '관문을 마치고 나서 친구 얘기 들어볼게.'); return; }
  if (ex.kind === 'friend') return;
  if (st.age < LIFE_FRIEND.minAge) { toast('🍻', '어른이 되면 친구들이 이런 얘기도 해 줘.'); return; }
  if (st.friendCd && st.age < st.friendCd) { toast('🍻', '얼마 전에 얘기 나눴잖아. ' + (st.friendCd - st.age) + '년 뒤에 또 보자.'); return; }
  var r = pickFriendRule(st);
  if (!r) { toast('🍻', '지금은 친구들도 각자 바쁘네요. 하던 길에 집중해 볼까요?'); return; }   // v14: 본 조언을 다 쓴 뒤엔 반복 대신 따뜻한 한마디
  undoPush();
  openFriend(r, 'manual');
}
function saveBookmark(bm, title, evId, kind) {
  if (st.bookmarks[bm]) return;
  var snap = clone(st); snap.snapAge = st.age;
  st.bookmarks[bm] = { bm: bm, title: title, age: st.age, evId: evId, kind: kind, snap: snap, choiceLabel: null };
  if (st.bookmarkOrder.indexOf(bm) < 0) st.bookmarkOrder.push(bm);
}

/* ───────── 카드 렌더 (이벤트 / 결과) ───────── */
function renderCard() {
  var c = $('eventCard');
  if (!S.cur) return;
  var cur = S.cur, phase = S.phase, res = S.result;
  if (phase === 'result' && res) S.faceTag = res.kind === 'gate' ? (res.good ? '성취' : '절망') : res.kind === 'love' ? (res.face || '마음') : (res.kind === 'bm' ? '갈림길' : S.faceTag);
  var ft = $('faceTag'); if (ft) ft.textContent = S.faceTag || '';
  if (phase === 'event') {
    var html = '<div class="card-head"><span class="tag ' + (cur.stampCls || '') + '">' + cur.stamp + '</span><span class="card-title">' + cur.title + '</span></div>';
    html += '<div class="prose">' + cur.text + '</div>';
    html += '<div id="advInline"></div>';
    html += '<div class="choices">';
    cur.choices.forEach(function (ch, i) {
      var tipCls = /높음/.test(ch.tip) ? '' : /해볼 만함|보통/.test(ch.tip) ? 'mid' : /도전|낮음/.test(ch.tip) ? 'low' : '';
      var isRisk = !!(ch.raw && ch.raw.risk);
      html += '<button class="choice' + (isRisk ? ' risk' : '') + '" data-i="' + i + '"><span class="no">' + (i + 1) + '</span><span class="ct">' + ch.t + '</span>' + (ch.tip ? '<span class="tip ' + tipCls + '">' + ch.tip + '</span>' : '') + '</button>';
    });
    html += '</div>';
    c.innerHTML = html;
    [].forEach.call(c.querySelectorAll('.choice'), function (b) { b.addEventListener('click', function () { onChoose(Number(b.dataset.i)); }); });
    if (S.softHint && cur.extra.adv) showAdvInline(cur.extra.adv);
  } else if (phase === 'result') {
    var resTag = res.kind === 'gate' ? (res.good ? '합격' : '불합격') : res.kind === 'love' ? '마음' : res.kind === 'trans' ? '전환' : (res.risk ? (res.risk === 'win' ? '🎲 성공' : '💥 실패') : '결과');
    var resCls = res.kind === 'gate' ? (res.good ? 'green' : 'verm') : res.kind === 'love' ? (res.good ? 'green' : 'verm') : res.kind === 'trans' ? 'green' : (res.risk ? (res.risk === 'win' ? 'gold' : 'verm') : (res.good ? 'green' : 'verm'));
    var html2 = '<div class="card-head"><span class="tag ' + resCls + '">' + resTag + '</span><span class="card-title">' + (res.title || cur.title) + '</span></div>';
    html2 += '<div class="result-line ' + (res.good ? '' : 'bad') + '">' + (res.rev ? '<span class="rev-tag ' + res.rev + '">' + (res.rev === 'jackpot' ? '🍀 뜻밖의 대박' : '⚡ 뜻밖의 악재') + '</span><br>' : '') + tok(res.text) + '</div>';
    if (res.deltas && res.deltas.length) {
      html2 += '<div class="deltas">' + res.deltas.map(function (d) { return '<span class="dl ' + (d.v < 0 ? 'dn' : '') + '">' + d.label + ' ' + (d.v > 0 ? '+' : '') + (d.money ? fmtMoney(d.v) : d.v) + '</span>'; }).join('') + '</div>';
    }
    var acts = '<div class="result-acts">';
    if (res.kind === 'gate' && !res.good) {
      var retryLeft = GATE_MAX_RETRY - (st.retryCount || 0);
      acts += '<div class="setback-note"><b>이번 도전은 아쉽게 미끄러졌을 뿐</b> — 인생이 끝난 게 아니에요. 아래에서 골라 <b>이번 생을 그대로</b> 계속 살아가세요.' +
        (retryLeft > 0 ? ' <b>재도전은 ' + retryLeft + '번 남았어요</b>(최대 2회 · 보너스 최대 +30%).' : ' <b>이 관문의 재도전 기회(2회)를 모두 썼어요.</b>') + '</div>';
      if (retryLeft > 0) {
        acts += '<button class="btn-primary" id="btnRetryAd">🔁 재도전 <small style="font-size:11px;font-weight:700;opacity:.8"> (광고 · 승률 +30%)</small></button>';
        acts += '<button class="btn-ghost" id="btnRetryNext">💪 알바 병행하며 1년 더 준비 → 재시험</button>';
      }
      acts += '<button class="btn-ghost" id="btnPivot">🧭 다른 진로로 전환</button>';
      acts += '<button class="btn-ghost" id="btnGiveUp">➡ 이 도전은 접고 이번 생 계속 살기</button>';
      if (!st.rewindAdUsed) acts += '<button class="btn-ghost" id="btnRewindAd">⏳ 타임머신 되감기 (광고 · 생당 1회)</button>';
    } else {
      acts += '<button class="btn-primary" id="btnNext">계속</button>';
      if (st.rewinds > 0 && res.kind !== 'gate') acts += '<button class="btn-ghost" id="btnRewind">⏳ 되돌리기 ' + st.rewinds + '</button>';
    }
    acts += '</div>';
    html2 += acts;
    c.innerHTML = html2;
    if ($('btnNext')) $('btnNext').addEventListener('click', afterResult);
    if ($('btnRetryAd')) $('btnRetryAd').addEventListener('click', function () { osReward('retry', function (ok) { if (ok) doRetryGate(0.30); }); });
    if ($('btnRetryNext')) $('btnRetryNext').addEventListener('click', doRetryGateYear);
    if ($('btnPivot')) $('btnPivot').addEventListener('click', openPivotSheet);
    if ($('btnGiveUp')) $('btnGiveUp').addEventListener('click', giveUpGate);
    if ($('btnRewindAd')) $('btnRewindAd').addEventListener('click', function () { osReward('rewind', function (ok) { if (ok && st.rewinds <= 0) { st.rewindAdUsed = 1; st.rewinds = 1; doRewind(); } }); });
    if ($('btnRewind')) $('btnRewind').addEventListener('click', doRewind);
  }
}
function showAdvInline(id) {
  var box = $('advInline'); if (!box || !ADV[id]) return;
  box.innerHTML = '<div class="adv-inline">💡 <b>전생의 조언</b> — ' + ADV[id].text + '</div>';
  if (!st.adviceSeen[id]) st.adviceSeen[id] = 1;
}

/* ───────── 선택 처리 ───────── */
function onChoose(i) {
  if (!S.cur || S.phase !== 'event') return;
  var cur = S.cur, ch = cur.choices[i];
  if (S.clip && !S.clip.done) hideClip('choose');   // 다음 선택을 누르면 앞 클립은 즉시 종료
  // ↩ 되돌리기용 스냅샷 (선택 적용 직전 상태·선택지 화면 통째로)
  undoPush();
  // 타임머신 되감기(생당 1회)용 부분 스냅샷
  st._pre = { stats: clone(st.stats), money: st.money, happyLog: st.log.length, loved: clone(st.love), flags: clone(st.flags), goalStage: st.goalStage, gateCursor: st.gateCursor, retryCount: st.retryCount || 0, careers: clone(st.careers || []), adultTrack: st.adultTrack || 0 };
  st._preChoice = i;
  // 감정별 선택음 — 누르는 순간 바로 (관문은 합격/불합격 판정 때 따로 재생)
  // 선택 순간 음악 = 짧은 비반복 프레이즈 1회(2.0~3.0초) — 이전 프레이즈는 0.12초 페이드아웃 후 새로 시작(겹침 0)
  if (cur.extra.kind !== 'gate') {
    var mood = moodOfChoice(cur, ch);
    if (mood) {
      SFX.choice(mood);
      if (mood === 'joy') BGM.setMood('bright', { reason: 'choice:' + mood, restart: true });
      else if (mood === 'sad') BGM.setMood('tense', { reason: 'choice:' + mood, restart: true });
      else BGM.setMood('calm', { phrase: true, reason: 'choice:' + mood, restart: true });
    }
  }
  if (cur.extra.kind === 'gate') return chooseGate(i, ch);
  if (cur.extra.kind === 'trans') return chooseTrans(i, ch);
  if (cur.extra.kind === 'love') return chooseLove(i, ch);
  if (cur.extra.kind === 'bm') return chooseSpecial(i, ch);
  if (cur.extra.kind === 'friend') return chooseFriend(i, ch);
  return chooseGeneral(i, ch);
}
function applyEff(s, eff) {
  var out = [];
  ['iq', 'charm', 'body', 'happy'].forEach(function (k) {
    if (eff[k]) { var b = s.stats[k]; s.stats[k] = clamp(b + eff[k], 0, 100); if (s.stats[k] !== b) out.push({ k: k, label: STATN[k], v: s.stats[k] - b }); }
  });
  if (eff.money) { s.money += eff.money; out.push({ k: 'money', label: '자산', v: eff.money, money: true }); }
  return out;
}
/* ───────── v15: 인생 회고록 — 가장 빛났던 순간 · 가장 아팠던 순간 기록 ─────────
   선택·관문·사랑의 결과를 짧게 다듬어 st.bestMoment / st.hardestMoment 에 최고점 하나씩만 남긴다.
   되돌리기 스냅샷·북마크 스냅샷이 st 전체를 복사하므로 따로 초기화할 필요가 없다. */
/* v16: 선택의 이득(gain)과 손실(loss)을 따로 센다.
   · momentScore(순이득 = gain − loss)는 「가장 빛났던 순간」 기준 그대로.
   · 「가장 아팠던 순간」은 isHardMoment — 실제로 더 잃은 선택(loss ≥ 2.5 · 순손실 ≥ 1)만.
     집·가게를 산 것처럼 큰돈을 써도 기분·성장이 더 컸던 계획이나, 밤새 공부해 성적을 올린 날이
     시련으로 둔갑하지 않는다. */
function momentParts(eff) {
  eff = eff || {};
  var gain = 0, loss = 0, v;
  v = eff.happy || 0; if (v > 0) gain += v * 1.6; else loss += -v * 1.6;
  v = eff.iq || 0; if (v > 0) gain += v; else loss += -v;
  v = eff.charm || 0; if (v > 0) gain += v; else loss += -v;
  v = eff.body || 0; if (v > 0) gain += v * 0.9; else loss += -v * 0.9;
  v = clamp((eff.money || 0) / 150, -3, 3); if (v > 0) gain += v; else loss += -v;
  return { gain: gain, loss: loss, net: gain - loss };
}
function momentScore(eff) { return momentParts(eff).net; }
function isHardMoment(eff) { var p = momentParts(eff); return p.loss >= 2.5 && (p.loss - p.gain) >= 1; }
function trimMomentText(txt, max) {
  var t = tok(String(txt || '')).replace(/\s+/g, ' ').trim();
  if (!t) return '';
  t = t.replace(/^[\s"'“”‘’]+/, '');
  var m = t.match(/^.+?[.!?…。](?:\s|$)/);
  if (m && m[0].trim().length <= 72) t = m[0].trim();
  t = t.replace(/["“”]/g, '').replace(/\s+/g, ' ').trim();
  if (t.length > max) t = t.slice(0, max - 1).trim() + '…';
  return t;
}
function recordMoment(kind, score, age, title, line) {
  if (!st || !(score > 0) || !title) return;
  var key = kind === 'best' ? 'bestMoment' : 'hardestMoment';
  var cur = st[key];
  if (cur && (cur.score || 0) >= score) return;
  var ln = trimMomentText(line, 62) || (kind === 'best' ? '그날의 웃음이 오래 남았다.' : '마음이 오래 무거웠던 날이었다.');
  st[key] = { age: age, title: String(title), line: ln, score: +(+score).toFixed(2) };
}
/* v15: 회고록에 쓰는 문장 — 5/5 완성·문턱·시도·외면·전환 · 사랑 12갈래에 맞춘 스무 살의 나에게 보내는 편지 */
function memoirLetter(s, le) {
  var pn = partnerNameOf(s), pw = withAnd(pn), ps = withSubj(pn);
  var career;
  if (s.switched) career = '길을 바꾸는 데도 용기가 필요했지 — 그 결단 덕분에 지금의 내가 여기까지 왔어.';
  else if (s.goalStage >= 5) career = '그때 가슴 떨려서 아무에게도 못 말했던 그 꿈, 다행히 나는 끝까지 놓지 않았어.';
  else if (s.goalStage >= 3) career = '꿈의 문턱에서 주저앉고 싶던 밤이 있었지 — 거기까지 걸어온 네가 자랑스러워.';
  else if (s.goalStage >= 1) career = '꿈을 향해 두어 걸음 내디뎠던 그 용기, 잊지 마 — 시작해 본 사람만이 얻는 게 있더라.';
  else career = '문 앞에서 돌아섰던 그 선택도 괜찮아 — 다른 길에서 만난 사람들과 웃음이 나를 지켜 줬어.';
  var love;
  if (le === 'haero') love = '첫사랑 ' + pw + ' 평생 손을 놓지 않은 세월이 내게 준 가장 큰 상이었어.';
  else if (le === 'reunion') love = korYears(loveReunionYears(s)) + ' 만에 다시 잡은 ' + pn + '의 손 — 늦은 봄이 그렇게 따뜻하더라.';
  else if (le === 'late') love = pw + ' 어긋났던 마음을 다시 잡은 그 화해가 내 삶을 오래 지탱해 줬어.';
  else if (le === 'cold') love = '성공은 해냈지만 ' + ps + ' 있는 식탁이 조용해지던 밤, 그게 제일 아팠어 — 다음엔 그 사람 마음도 꼭 들여다봐 줘.';
  else if (le === 'remarried') love = '한 번의 이별이 끝이 아니었어 — 다시 ' + pw + ' 웃을 수 있어서 다행이야.';
  else if (le === 'married') love = pw + ' 밥상을 같이 차린 세월이 내 인생에서 제일 큰 상이었어.';
  else if (le === 'divorced') love = pw + ' 헤어지던 날에도 밥은 꼭 챙겨 먹었지 — 혼자서도 잘 살아낸 네가 대견해.';
  else if (le === 'dating') love = '마음을 정하지 못해 아쉬웠지만, ' + ps + ' 곁에서 설레던 날들이 네 청춘을 반짝이게 했어.';
  else if (le === 'broken') love = pw + ' 흩어지고 오래 아팠지만, 그만큼 깊이 사랑할 줄 아는 사람이었단다.';
  else if (le === 'alone_ok') love = '곁에 사람이 없어도 인생은 충분히 넓었어 — 혼자서도 잘 먹고 잘 웃어 준 너를 칭찬해.';
  else if (le === 'firstlove') love = '첫사랑 ' + pn + '의 이름 하나를 평생 책갈피처럼 품고 살았지 — 그 마음이 참 다정했어.';
  else love = '사랑은 오지 않았지만 그 시간 내내 너 자신과 잘 지냈어 — 외롭지 않게 살아낸 네가 대견해.';
  return career + ' ' + love;
}
function memoirPartnerLine(s, le) {
  var pn = partnerNameOf(s), pw = withAnd(pn), ps = withSubj(pn);
  if (le === 'haero' || le === 'married') return '평생 곁을 지킨 ' + pn + '의 손을 마지막까지 놓지 않았다.';
  if (le === 'late') return '한 번 놓았던 ' + pn + '의 손을, 늦게라도 다시 잡을 수 있었다.';
  if (le === 'reunion') return korYears(loveReunionYears(s)) + ' 만에 다시 만난 ' + pn + ' — 그 이름이 마지막까지 가슴에 남았다.';
  if (le === 'remarried') return '새 삶을 함께한 ' + ps + ' 마지막까지 곁을 지켜 주었다.';
  if (le === 'cold') return '곁에는 늘 ' + ps + ' 있었지만, 끝내 마음을 다하지 못했다.';
  if (le === 'divorced') return pw + ' 다른 길을 걸었지만, 함께했던 계절은 지워지지 않는다.';
  if (le === 'dating') return '끝내 마음을 정하지 못한 채, ' + ps + ' 곁에 있어 주었다.';
  if (le === 'broken') return pw + ' 흩어진 뒤에도, 그 계절의 온기는 오래 남았다.';
  if (le === 'firstlove') return '첫사랑 ' + pn + ' — 그 이름 하나를 평생의 책갈피로 간직했다.';
  if (le === 'alone_ok' || le === 'none') return '곁을 지킨 건 언제나 자기 자신 — 그 손을 마지막까지 놓지 않았다.';
  return '평생 곁을 지킨 ' + pn + '의 손을 마지막까지 놓지 않았다.';
}
function reversalRoll(res, title) {
  if (S.debugNoRev) return null;
  var r = Math.random();
  if (r < 0.05) { var jp = pick(window.JACKPOTS); res.rev = 'jackpot'; res.deltas = res.deltas.concat(applyEff(st, { money: 150, happy: 4, iq: 2 })); res.text += ' ' + jp; st.revs++; recordMoment('best', 13, st.age, title || '뜻밖의 행운', jp); }
  else if (r < 0.10) { var ms = pick(window.MISHAPS); res.rev = 'mishap'; res.deltas = res.deltas.concat(applyEff(st, { money: -100, happy: -4, body: -2 })); res.text += ' ' + ms; recordMoment('hardest', 11, st.age, title || '뜻밖의 악재', ms); }
  return res.rev;
}
/* ───────── v19: '한 방' 리스크 선택지 — 주사위 판정 · 연출 ─────────
   risk: { p, win: { eff, res, flag? }, lose: { eff, res, flag? } } · moneyPct 는 선택 순간 자산 기준으로 환산.
   기존 전역 5% 랜덤 대박/악재(reversalRoll)는 이 선택 기반 주사위로 흡수했다(chooseGeneral 에서 호출 제거). */
function resolveRiskEff(eff) {
  eff = eff || {}; var out = {}, k;
  for (k in eff) out[k] = eff[k];
  if (out.moneyPct != null) { var base = Math.max(200, st.money > 0 ? st.money : 0); out.money = Math.round(base * out.moneyPct); delete out.moneyPct; }
  return out;
}
function rollDice(risk, done) {
  var win = S.debugRisk === 'win' ? true : S.debugRisk === 'lose' ? false : (Math.random() < risk.p);
  S.debugRisk = null;
  var layer = $('diceLayer'), cube = $('diceCube'), txt = $('diceText'), no = $('diceNo');
  if (!layer) { done(win); return; }
  var faces = ['⚀', '⚁', '⚂', '⚃', '⚄', '⚅'];
  var fast = !!(S.debugFastDice || clipReduced());
  var dur = fast ? 40 : (900 + Math.floor(Math.random() * 300));   // 0.9~1.2초 스핀
  txt.textContent = '성공 확률 ' + Math.round(risk.p * 100) + '% — 주사위가 구르고 있다…';
  layer.className = 'dice-layer';
  layer.setAttribute('aria-hidden', 'false');
  cube.className = 'dice-cube spinning';
  cube.textContent = faces[Math.floor(Math.random() * 6)];
  no.textContent = '';
  var spin = null;
  if (!fast) {
    try { if (SFX.roll) SFX.roll(); } catch (e) { }
    spin = setInterval(function () { cube.textContent = faces[Math.floor(Math.random() * 6)]; }, 70);
  }
  setTimeout(function () {
    if (spin) clearInterval(spin);
    cube.className = 'dice-cube ' + (win ? 'win' : 'lose');
    cube.textContent = win ? faces[5] : faces[1];
    no.textContent = win ? '성공!' : '실패';
    layer.className = 'dice-layer ' + (win ? 'win' : 'lose');
    txt.textContent = win ? '🎉 주사위가 내 편이었다!' : '💥 주사위가 등을 돌렸다…';
    if (win) { try { SFX.joy(); } catch (e) { } }
    else {
      try { SFX.sad(); } catch (e) { }
      var scr = $('scPlay'); if (scr) { scr.classList.add('shake'); setTimeout(function () { scr.classList.remove('shake'); }, 420); }
    }
    setTimeout(function () {
      layer.className = 'dice-layer hidden'; layer.setAttribute('aria-hidden', 'true'); cube.className = 'dice-cube';
      done(win);
    }, fast ? 40 : 560);
  }, dur);
}
function commitGeneral(ev, c, label, resText, riskWin) {
  st.used[ev.id] = 1;
  var eff = riskWin == null ? (c.eff || {}) : resolveRiskEff((riskWin ? c.risk.win.eff : c.risk.lose.eff) || {});
  var deltas = applyEff(st, eff);
  if (c.flag) st.flags[c.flag] = 1;
  if (riskWin === true && c.risk.win.flag) st.flags[c.risk.win.flag] = 1;
  if (riskWin === false && c.risk.lose.flag) st.flags[c.risk.lose.flag] = 1;
  if (c.child) grantChild(st);   // v18: 첫 아이 이벤트 → 자녀 생김(이후 자녀·손주 이벤트가 자연스럽게 이어진다)
  log(st, ev.title, label);
  mark(st, ev.scene, ev.title);
  S.result = { kind: 'event', good: riskWin !== false, title: ev.title, text: resText, deltas: deltas, risk: riskWin == null ? null : (riskWin ? 'win' : 'lose') };
  var gsc = momentScore(eff);
  if (riskWin === true) recordMoment('best', clamp(gsc + 4, 8, 20), st.age, ev.title, resText);
  else if (riskWin === false) recordMoment('hardest', clamp(-gsc + 3, 6, 11), st.age, ev.title, resText);   // 관문 불합격(12+)보다는 아래 — 도박의 아픔은 시련의 밑에 둔다
  else if (gsc >= 4.5) recordMoment('best', gsc + 3, st.age, ev.title, resText);
  else if (isHardMoment(eff)) recordMoment('hardest', -gsc + 3, st.age, ev.title, resText);   // v16: 실제 순손실만
  S.phase = 'result'; updatePlayMeta(); renderCard();
  clipEvent(ev);   // v10: 학창 시절의 진로 상담(문·이과 갈림길 · 마지막 진로 상담) → 교실의 미래 클립
}
function chooseGeneral(i, ch) {
  var ev = S.cur.extra.ev, c = ch.raw;
  if (c && c.risk) {
    S.phase = 'rolling'; S.riskPending = { ev: ev, c: c };
    rollDice(c.risk, function (win) {
      S.riskPending = null;
      if (!st || !st.alive) return;
      var rr = win ? c.risk.win : c.risk.lose;
      commitGeneral(ev, c, ch.t, rr.res, win);
    });
    return;
  }
  commitGeneral(ev, c, ch.t, ch.res, null);
}
function chooseLove(i, ch) {
  var lv = S.cur.extra.ev, c = ch.raw;
  st.used[lv.id] = 1;
  var deltas = applyEff(st, c.eff || {});
  if (c.set) Object.assign(st.love, c.set);
  if (c.flag) st.flags[c.flag] = 1;
  /* v17: 경과 연수 계산의 기준 나이 — 첫사랑 이벤트를 본 나이 · 재회(연락)가 온 나이 */
  if (lv.id === 'lv1' && !st.love.firstAge) st.love.firstAge = st.age;
  if (c.set && c.set.stage === 'reunion' && !st.love.reunionAge) st.love.reunionAge = st.age;
  var lvTitle = tok(lv.title);
  ensureNames();
  if (st.love.partner === 1 || st.love.partner === 2) { st.rel.partner = { name: st.rel.firstLove ? st.rel.firstLove.name : freshPartnerName(st), memo: st.love.partner === 1 ? '첫사랑' : '두 번째 인연' }; }
  if (st.love.partner === 3) st.rel.partner = { name: freshPartnerName(st), memo: '두 번째 인연' };
  if (st.love.spouse === 1) st.rel.spouse = { name: st.rel.firstLove ? st.rel.firstLove.name : (st.rel.partner ? st.rel.partner.name : freshPartnerName(st)), memo: '배우자' };
  if (st.love.spouse === 2 || st.love.spouse === 3) st.rel.spouse = { name: freshPartnerName(st), memo: st.love.spouse === 3 ? '재혼 배우자' : '배우자' };
  if (st.love.stage === 'reunion' && !st.rel.firstLove) st.rel.firstLove = { name: freshPartnerName(st), memo: '첫사랑' };
  log(st, lvTitle, ch.t);
  mark(st, lv.scene, lvTitle);
  if (st.bookmarks[lv.bm] && !(st.bmReturn && st.bmReturn.bm === lv.bm)) st.bookmarks[lv.bm].choiceLabel = ch.t;
  if (lv.bm) { st.bmChoices = st.bmChoices || {}; st.bmChoices[lv.bm] = ch.t; }
  if (st.returning && st.bmReturn && st.returning === lv.bm) { st.bmReturn.chosenLabel = ch.t; st.returning = null; }
  S.result = { kind: 'love', good: true, title: lvTitle, text: ch.res, deltas: deltas, face: loveIsCrisis(lv) ? '고민' : '마음' };
  /* v15: 회고록 — 결혼·해로·재회·화해는 가장 빛난 순간, 이별·위기·냉전은 가장 아팠던 순간 후보 */
  var lset = c.set || {};
  if (lset.stage === 'haero') recordMoment('best', 19, st.age, lvTitle, ch.res);
  else if (lset.stage === 'married') recordMoment('best', 15, st.age, lvTitle, ch.res);
  else if (lset.stage === 'remarried' || lset.stage === 'reunion' || lset.stage === 'late') recordMoment('best', 16, st.age, lvTitle, ch.res);
  else if (lset.crisis === 'divorce' || lset.crisis === 'cold' || lset.stage === 'divorced' || lset.stage === 'cold') recordMoment('hardest', 16, st.age, lvTitle, ch.res);
  else if (lset.stage === 'broken') recordMoment('hardest', 8, st.age, lvTitle, ch.res);
  else if (lv.id === 'lv1' && lset.path === 'confess') recordMoment('best', 7, st.age, lvTitle, ch.res);
  var hope = (lv.id === 'lv4' || lv.id === 'lv5b') && st.love.stage === 'married';
  var film = (lv.id === 'lv6' && st.love.crisis === 'divorce') || (lv.id === 'lv7b') || (lv.id === 'lv6' && st.love.crisis === 'cold');
  S.phase = 'result'; updatePlayMeta();
  if (hope) { setTimeout(function () { SFX.hope(); }, 420); playHope(lv.scene, '결혼', '두 사람이 한 가족이 됐다.', '결혼', function () { renderCard(); clipLoveChoice(lv, i); }); return; }
  if (film) { setTimeout(function () { SFX.heartbeat(); }, 560); playFilm(st, lv.id === 'lv6' ? '식탁 위에 남은 두 그릇, 그리고 오래된 침묵.' : '아픈 기억도 지나가면 한 장면이 된다.', '그래도 그날의 너는 최선을 다했어.', function () { renderCard(); clipLoveChoice(lv, i); }, { btn: '다음 장으로 — 인생은 계속된다' }); return; }
  renderCard();
  clipLoveChoice(lv, i);   // v10: 화해·재혼·첫사랑 재회 갈림길에서만 짧은 클립
}
function chooseSpecial(i, ch) {
  var ev = S.cur.extra.ev, c = ch.raw;
  st.used[ev.id] = 1;
  var deltas = applyEff(st, c.eff || {});
  if (c.flag) st.flags[c.flag] = 1;
  if (ev.bm) { st.flags['bm_' + ev.bm] = 1; if (ev.id === 'bm_exam18') st.flags.bmExam = 1; if (ev.bm === 'big') st.flags.bmBig = 1; if (st.bookmarks[ev.bm] && !(st.bmReturn && st.bmReturn.bm === ev.bm)) st.bookmarks[ev.bm].choiceLabel = ch.t; st.bmChoices = st.bmChoices || {}; st.bmChoices[ev.bm] = ch.t; }
  if (st.returning && st.bmReturn && st.returning === ev.bm) { st.bmReturn.chosenLabel = ch.t; st.returning = null; }
  log(st, ev.title, ch.t);
  mark(st, ev.scene, ev.title);
  S.result = { kind: 'bm', good: true, title: ev.title, text: ch.res, deltas: deltas };
  var bsc = momentScore(c.eff || {});
  if (bsc >= 4.5) recordMoment('best', bsc + 3, st.age, ev.title, ch.res);
  else if (isHardMoment(c.eff || {})) recordMoment('hardest', -bsc + 3, st.age, ev.title, ch.res);   // v16: 실제 순손실만
  S.phase = 'result'; updatePlayMeta(); renderCard();
}
function chooseTrans(i, ch) {
  var tr = S.cur.extra.ev;
  if (i === 0) {
    var deltas = applyEff(st, { happy: 3, iq: 2 });
    switchGoal(tr.to);
    st.switched = true;
    log(st, tr.title, tr.t);
    mark(st, tr.scene, tr.title);
    S.result = { kind: 'trans', good: true, title: '진로 전환 → ' + GOALS[tr.to].name, text: tr.r + ' ' + SWITCH_NOTE, deltas: deltas };
    recordMoment('best', 9, st.age, '진로 전환 · ' + GOALS[tr.to].name, tr.r);
  } else {
    var d2 = applyEff(st, { iq: 3 });
    log(st, tr.title, '지금 길을 계속 간다');
    S.result = { kind: 'trans', good: true, title: tr.title, text: '흔들리는 마음을 접어 두었다. 원래 가던 길이 여전히 내 길이다.', deltas: d2 };
  }
  S.phase = 'result'; updatePlayMeta(); renderCard();
  if (i === 0) clipTrans();   // v10: 진로 전환으로 새 목표가 되면 그 직업의 클립을 띄운다
}
/* v18: 진로 전환 — 건너뛴 관문을 '완료'로 세던 goalStage=n 자동 부여를 없앤다.
   새 진로는 0/5에서 다시 시작한다(지금까지 통과한 관문만이 경력이다). 자산·전직 경력은 st.careers 에 보존된다.
   30세 이후의 전환이면 그때부터 성인 관문 트랙(adultTrack)을 쓴다 — 40대에 10대 관문을 다시 보지 않도록. */
var SWITCH_NOTE = '새 진로는 0/5에서 다시 시작한다 — 지금까지 모은 자산과 경력은 그대로 남는다.';
function switchGoal(newKey) {
  if (st.goal && st.goalStage > 0) { st.careers = st.careers || []; st.careers.push({ goal: st.goal, stage: st.goalStage }); }
  st.goal = newKey;
  if (st.startAge !== 30 && st.age >= 30) st.adultTrack = 1;
  st.goalStage = 0; st.gateCursor = 0; st.reqMul = 0.7; st.retryBonus = 0; st.retryCount = 0;
}

/* ───────── 🍻 친구·선배 조언 선택 처리 ───────── */
function chooseFriend(i, ch) {
  closeFriendPopup();
  var rule = S.cur.extra.rule, kind = ch.raw.friend;
  var deltas = applyEff(st, ch.eff || {});
  st.friendLog = st.friendLog || [];
  if (kind === 'accept' && rule.to) {
    switchGoal(rule.to);
    st.switched = true;
    st.flags['frd_' + rule.id] = 'accepted';
    st.friendLog.push({ age: st.age, id: rule.id, state: '수락', to: rule.to });
    log(st, rule.title, ch.t);
    mark(st, rule.scene, rule.title);
    S.result = { kind: 'friend', good: true, title: '진로 전환 → ' + GOALS[rule.to].name, text: ch.res + ' ' + SWITCH_NOTE, deltas: deltas };
    recordMoment('best', 8, st.age, '진로 전환 · ' + GOALS[rule.to].name, ch.res);
  } else if (kind === 'hold') {
    st.flags['frd_' + rule.id] = 'held';
    st.flags['frdAge_' + rule.id] = st.age;
    st.friendLog.push({ age: st.age, id: rule.id, state: '보류' });
    log(st, rule.title, ch.t);
    S.result = { kind: 'friend', good: true, title: rule.title, text: ch.res, deltas: deltas };
  } else {
    st.flags['frd_' + rule.id] = rule.to ? 'declined' : 'cheer';
    st.friendLog.push({ age: st.age, id: rule.id, state: rule.to ? '거절' : '감사' });
    log(st, rule.title, ch.t);
    S.result = { kind: 'friend', good: true, title: rule.title, text: ch.res, deltas: deltas };
  }
  S.phase = 'result'; updatePlayMeta(); renderCard();
  if (kind === 'accept' && rule.to) clipTrans();   // v10: 기존 직업 클립이 있으면 새 목표의 클립을 띄운다
}

/* ───────── 게이트 판정 ───────── */
/* v16: 관문 제목을 결과에 맞춰 분기 — 「오디션 합격」 관문에서 떨어졌는데 제목이 「오디션 합격」으로 남던 불일치 수정 */
function gateFailTitle(g) {
  if (!g) return '';
  if (g.failTitle) return g.failTitle;
  var m = window.LIFE_GATE_FAIL_TITLE || {};
  return m[g.title] || g.title;
}
function gateTitleFor(g, win) { return win ? g.title : gateFailTitle(g); }
function chooseGate(i, ch) {
  var cur = S.cur, g = cur.extra.ev, c = ch.raw, gi = cur.extra.gi;
  var p = gateProbOf(g, gi, c);
  st.lastProb = p;
  var win = S.debugGate === 'win' ? true : S.debugGate === 'fail' ? false : (Math.random() < p);
  S.debugGate = null;
  S.gateFailJustNow = !win;   // v14: 관문 불합격 직후 다음 단계에선 「뜻밖의 연락」 팝업을 띄우지 않는다
  st.retryBonus = 0; st.reqMul = null;
  var rTitle = gateTitleFor(g, win);   // 합격: 도전 이름 그대로 / 불합격: 실패 제목(오디션 불합격 등)
  log(st, rTitle, ch.t + (win ? ' → ' + msOf(st)[gi].n : ' (실패)'));
  mark(st, g.scene, rTitle);   // v16: 회상 필름 프레임 라벨도 결과에 맞는 제목(불합격이면 오디션 불합격)
  /* v18: 선택 효과는 '판정 뒤' 적용한다 — 불합격 재시도로 스탯·자산을 파밍하던 구멍 제거.
     합격: 선택 효과 + 관문 즉시 보상(CAREER_FLOW.bon[gi]) / 불합격: 실패 페널티(행복 −3 · 체력 −1)만. */
  var deltas;
  if (win) {
    deltas = applyEff(st, c.eff || {});
    var cf = CAREER_FLOW[st.goal], bon = cf && cf.bon ? (cf.bon[gi] || 0) : 0;
    if (bon) { st.money += bon; deltas.push({ k: 'money', label: '관문 보상', v: bon, money: true }); }
    st.goalStage++; st.gateCursor++; st.retryCount = 0;
    S.result = { kind: 'gate', good: true, title: g.title, text: g.win, deltas: deltas, gi: gi };
    recordMoment('best', 14 + gi * 3, st.age, g.title, g.win);
    S.phase = 'result'; updatePlayMeta();
    SFX.joy();
    BGM.setMood('bright', { reason: 'gate-pass', restart: true });
    setTimeout(function () { SFX.hope(); }, 520);
    playHope(g.scene, 'HOPE ' + (gi + 1), g.win, tagsOf(st)[gi], function () { updatePlayMeta(); renderCard(); clipGatePassed(gi, g); });
  } else {
    /* v12: 한 번의 불합격은 게임오버도, 인생의 끝도 아니다.
       어두운 35mm 회상 필름(REMEMBER)을 띄우지 않고 곧바로 결과 카드에서
       재도전 / 알바 병행 후 재시험 / 다른 진로 전환 / 이번 생 계속 중 하나를 고르게 한다. */
    deltas = applyEff(st, { happy: -3, body: -1 });
    S.result = { kind: 'gate', good: false, title: rTitle, text: g.lose, deltas: deltas, gi: gi };
    recordMoment('hardest', 12 + gi * 2, st.age, rTitle, g.lose);
    S.phase = 'result'; updatePlayMeta();
    SFX.sad();
    BGM.setMood('tense', { reason: 'gate-fail', restart: true });
    setTimeout(function () { SFX.heartbeat(); }, 600);
    renderCard();
    toast('💪', '이번 도전은 아쉽게 미끄러졌어요. 인생은 계속됩니다 — 다시 도전하거나 다른 길로 가도 좋아요.');
  }
}
/* v18: 재시도는 최대 2회 · 보너스는 누적 상한 +30% — 무한 재시도(사실상 100% 통과)를 없앤다 */
function doRetryGate(bonus) {
  var used = st.retryCount || 0;
  if (used >= GATE_MAX_RETRY) { toast('🔁', '이 관문의 재도전 기회(2회)를 모두 썼어요. 다른 진로로 방향을 틀거나 이번 생을 이어 가세요.'); return; }
  st.retryCount = used + 1;
  st.retryBonus = clamp(Math.min(GATE_RETRY_CAP, bonus + used * 0.15), 0, GATE_RETRY_CAP);
  // 같은 게이트를 다시 연다(성인 트랙 포함 gatesOf 사용)
  S.debugGate = null;
  var gs = gatesOf(st);
  openGate(gs[st.gateCursor]);
}
function doRetryGateYear() {
  // 알바·학원 병행 대신 1년 더 준비하고 재시험 (나이 +1 · 승률 보너스 누적 최대 +30%)
  if ((st.retryCount || 0) >= GATE_MAX_RETRY) { toast('🔁', '이 관문의 재도전 기회(2회)를 모두 썼어요.'); return; }
  st.age += 1;
  applyLifeIncome(1);   // 그 1년의 연 수입도 자산에 반영
  log(st, '한 해 더 준비', '아르바이트하며 다음 시험을 준비했다');
  toast('📚', st.age + '세 — 한 해 더 준비해 다시 도전합니다.');
  doRetryGate(0.15);
}
function giveUpGate() {
  st.gateCursor++; // 이 관문은 접고 다음 단계로 (목표 진척 없음 · 인생은 계속)
  st.retryCount = 0; st.retryBonus = 0;
  log(st, '한 관문을 접었다', '이번 생은 계속된다');
  S.result = null;
  afterResult();
}
/* v12: 불합격 뒤 「다른 진로로 전환」 — 지금 스탯과 잘 맞는 다른 진로를 골라 이번 생을 그대로 이어 간다. */
function goalMatchScore(s, k) {
  var g = GOALS[k], w = g.statW, v = 0; for (var q in w) v += (s.stats[q] || 0) * w[q]; return v;
}
function failPivotOptions() {
  var pool = GOAL_KEYS.filter(function (k) { return k !== st.goal; });
  return pool.map(function (k) { return { k: k, sc: goalMatchScore(st, k) }; }).sort(function (a, b) { return b.sc - a.sc; }).slice(0, 4).map(function (x) { return x.k; });
}
function openPivotSheet() {
  if (!st || S.screen !== 'play') return;
  var keys = failPivotOptions(), cur = GOALS[st.goal], ms = msOf(st);
  var html = '<div class="pivot-note">「' + cur.name + '」의 이번 도전은 아쉽게 미끄러졌을 뿐, 인생이 끝난 게 아니에요. 지금 스탯과 잘 맞는 다른 진로로 방향을 틀어 <b>이번 생을 계속</b> 살아갈 수 있어요.</div><div class="pivot-list">';
  keys.forEach(function (k) { var g = GOALS[k]; html += '<button type="button" class="pivot-btn" data-k="' + k + '"><span class="pe">' + g.emoji + '</span><span class="pt"><b>' + g.name + '</b><small>' + g.statName + ' · ' + ms[0].n + '부터 다시</small></span><span class="pa">전환 ›</span></button>'; });
  html += '</div><button type="button" class="btn-ghost" id="pivotClose" style="width:100%;margin-top:8px">아니요, 다시 생각해 볼게요</button>';
  openSheet('🧭 다른 진로로 전환', html);
  [].forEach.call($('sheetBody').querySelectorAll('.pivot-btn'), function (b) { b.addEventListener('click', function () { failPivot(b.dataset.k); }); });
  var pc = $('pivotClose'); if (pc) pc.addEventListener('click', function () { $('sheet').classList.add('hidden'); });
}
function failPivot(newKey) {
  if (!GOALS[newKey]) return;
  $('sheet').classList.add('hidden');
  switchGoal(newKey);
  st.switched = true;
  log(st, '진로 전환 → ' + GOALS[newKey].name, '이번 도전은 접고 방향을 틀었다');
  mark(st, GOALS[newKey].scene, '진로 전환');
  S.phase = 'result';
  S.result = { kind: 'trans', good: true, title: '진로 전환 → ' + GOALS[newKey].name, text: '이번 도전은 접고 ' + GOALS[newKey].name + '의 길로 방향을 틀었다. 인생은 계속된다 — 새 길의 첫 관문은 요구치가 조금 낮아진다. ' + SWITCH_NOTE, deltas: [] };
  updatePlayMeta(); renderCard();
  clipTrans();
}
function afterResult() {
  if (!st.alive) return;
  var r = S.result;
  var before = st.age;
  if (r && r.kind === 'gate' && r.good) advanceAge(1); else advanceAge(0);
  var yrs = st.age - before;
  if (yrs > 0) applyLifeIncome(yrs);   // v18: 턴 전환 시 현재 단계 연 수입 − 생활비 누적
  S.result = null;
  nextStep();
}
function doRewind() {
  if (st.rewinds <= 0 || !st._pre) return;
  var p = st._pre;
  st.rewinds--; st.stats = clone(p.stats); st.money = p.money; st.log.length = Math.min(st.log.length, p.happyLog); st.love = clone(p.loved); st.flags = clone(p.flags);
  if (st.result && st.result.kind === 'gate') { st.goalStage = p.goalStage; st.gateCursor = p.gateCursor; }
  if (p.retryCount != null) st.retryCount = p.retryCount; if (p.careers) st.careers = clone(p.careers); if (p.adultTrack != null) st.adultTrack = p.adultTrack;
  S.result = null; S.phase = 'event';
  log(st, '⏳ 타임머신', '방금 선택을 되돌렸다');
  updatePlayMeta(); renderCard();
  var rwMood = bgmMoodFor(S.cur, st.age);
  if (rwMood !== 'calm') BGM.setMood(rwMood, { reason: 'rewind', soft: true });
  toast('⏳', '타임머신의 기억 — 방금 선택을 되돌렸습니다.');
}

/* ───────── 시네마틱 ① 희망 '빙글' 컷신 ───────── */
function playHope(sceneKey, label, text, stampText, done) {
  var el = $('csHope');
  $('hpScene').style.backgroundImage = 'url("' + scenePath(sceneKey) + '")';
  $('hpStamp').textContent = stampText || '합격';
  $('hpLabel').textContent = label || 'HOPE';
  $('hpText').textContent = text || '';
  spawnParticles($('hpParticles'), sceneKey, 26);
  // 파티클 상승형 강제
  [].forEach.call($('hpParticles').children, function (sp, i) {
    sp.className = 'hp-pt pt ' + (PART[sceneKey] && PART[sceneKey][0] === 'rain' ? 'gold' : (PART[sceneKey] ? PART[sceneKey][0] : 'gold'));
    sp.style.left = (Math.random() * 100) + '%'; sp.style.top = (35 + Math.random() * 60) + '%';
    sp.style.setProperty('--dx', (Math.random() * 120 - 60) + 'px');
    sp.style.setProperty('--dy', -(80 + Math.random() * 180) + 'px');
    sp.style.setProperty('--rot', (Math.random() * 500 - 250) + 'deg');
    sp.style.setProperty('--dur', (1.1 + Math.random() * 0.9) + 's');
    sp.style.setProperty('--delay', (0.15 + Math.random() * 0.55) + 's');
    sp.style.animation = 'none'; void sp.offsetWidth; sp.style.animation = '';
  });
  var reduced = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  el.classList.remove('hidden');
  BGM.setMood('bright', { reason: 'hope' });   // 합격·결혼의 희망 컷신 — 설레는 짧은 프레이즈(이미 같은 프레이즈가 울리면 그대로)
  var finished = false;
  function finish() {
    if (finished) return; finished = true;
    el.classList.add('hidden'); el.removeEventListener('click', finish); if (S.hopeSkip === finish) S.hopeSkip = null;
    if (done) done();
  }
  S.hopeSkip = finish;
  el.addEventListener('click', finish);
  setTimeout(finish, reduced ? 900 : 2200);
}

/* ───────── 시네마틱 ② 35mm 회상 필름 몽타주 ───────── */
/* v12: 회상 필름 — 장면 4컷 + 현재 = 최대 5컷. 8초 동안 천천히 흘러(프레임당 약 1.5초) 끝에는 마지막 컷이 남아 빈 필름이 되지 않는다.
   이미지는 eager/sync로 바로 읽고, 하나라도 실패하면 scene_cover.jpg로 대체해 검은 컷이 생기지 않는다. */
var FM_MS = 8000;
var FILM_SCENES = ['birth', 'child', 'teen', 'love', 'fall', 'senior'];
var FILM_TITLES = { birth: '태어나던 새벽', child: '골목의 해질녘', teen: '교실의 창가', love: '벚꽃길', fall: '비 오는 골목', senior: '한강의 저녁' };
function filmReelFor(s) {
  var seen = {}, out = [];
  s.marks.forEach(function (m) { if (!seen[m.scene] && out.length < 4) { seen[m.scene] = 1; out.push(m); } });
  if (out.length < 4) FILM_SCENES.forEach(function (k) { if (!seen[k] && out.length < 4) { seen[k] = 1; out.push({ scene: k, title: FILM_TITLES[k], age: null }); } });
  return out;
}
function filmFrameHtml(scene, label, now) {
  return '<div class="fm-frame' + (now ? ' now' : '') + '"><img src="' + scenePath(scene) + '" alt="" loading="eager" decoding="sync" onerror="this.onerror=null;this.src=\'assets/scene_cover.jpg\'"><span>' + label + '</span></div>';
}
var FILM_CAPS = ['그래도 그날의 너는 최선을 다했어.', '그 겨울, 네 곁에 누군가 있었잖아.', '열여덟의 너는 꽤 괜찮았어.', '빚더미에서도 너는 밥을 먹고 잠을 잤다.', '그래도 그날의 너는 최선을 다했어.'];
function playFilm(s, capText, subText, done, opts) {
  opts = opts || {};
  var el = $('csFilm'), row = $('fmRow');
  var reel = filmReelFor(s);
  // 마지막 칸은 현재 장면 (최대 5컷)
  var curScene = S.cur ? S.cur.scene : (reel.length ? reel[reel.length - 1].scene : 'cover');
  row.innerHTML = reel.map(function (m) {
    return filmFrameHtml(m.scene, (m.age != null ? m.age + '세 · ' : '') + (m.title || ''), false);
  }).join('') + filmFrameHtml(curScene, '지금, 이 순간', true);
  $('fmCap').innerHTML = '<b>REMEMBER</b>' + (capText || '그래도 그날의 너는 최선을 다했어.') + (subText ? '<br><span style="font-size:12.5px;color:#c9b68c">' + subText + '</span>' : '');
  var btn = $('fmBtn');
  btn.textContent = opts.btn || '다음 장으로 — 인생은 계속된다';
  var reduced = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  el.classList.remove('hidden');
  btn.classList.add('hidden');
  // 35mm 회상 필름 — 아련한 짧은 프레이즈. 앞 프레이즈(위기 tense 등)가 울리는 중이면 끝난 뒤 이어서(겹침 0)
  BGM.setMood('nostalgia', { reason: 'film', queue: true });
  // 애니메이션 재시작 (느리게 — css filmRoll 8s)
  row.style.animation = 'none'; void row.offsetWidth; row.style.animation = '';
  var finished = false, btnShown = false;
  function showBtn() { if (btnShown) return; btnShown = true; btn.classList.remove('hidden'); }
  function finish() {
    if (finished) return; finished = true;
    el.classList.add('hidden'); el.removeEventListener('click', onTap); btn.removeEventListener('click', onBtn);
    if (S.filmSkip === finish) S.filmSkip = null;
    if (done) done();
  }
  function onTap() { finish(); }   // 탭하면 건너뛰기 — 한 번에 닫힌다
  function onBtn(e) { e.stopPropagation(); finish(); }
  el.addEventListener('click', onTap);
  btn.addEventListener('click', onBtn);
  S.filmSkip = finish;
  setTimeout(showBtn, reduced ? 300 : Math.round(FM_MS * 0.88));   // 몽타주가 거의 다 훑은 뒤 다음 버튼
}

/* ───────── 사망 · 성적표 ───────── */
function die() {
  if (!st.alive) return;
  st.alive = false;
  S.cur = null;
  undoReset();
  if (S.clip && !S.clip.done) hideClip('death');
  SFX.bell();
  BGM.setMood('nostalgia', { reason: 'death' });
  var lastCap = st.age >= st.deathAge && st.stats.body > 0 ? '강에 해가 진다. 지나온 봄들이 한꺼번에 떠오르고, 찻잔에서 김이 오른다.' : '숨이 멎는 순간, 인생이 한 편의 영화처럼 스쳐 지나간다.';
  updatePlayMeta();
  var go = function () { computeResult(); renderReport(); goto('report'); var rs = $('repScroll'); rs.scrollTop = 0; setTimeout(function () { rs.scrollTop = 0; }, 60); SFX.stamp(); };
  // 사망도 회상 필름으로
  if (S.fastDeath) { go(); return; }
  playFilm(st, lastCap, '향년 ' + st.age + '세 — 이번 생의 마지막 장면', go, { btn: '📜 이번 생의 성적표 보기' });
}
function loveEndingOf(s) {
  var l = s.love;
  if (l.stage === 'haero') return 'haero';
  if (l.stage === 'late') return 'late';
  if (l.stage === 'cold') return 'cold';
  if (l.stage === 'reunion') return 'reunion';
  if (l.stage === 'alone_ok' || l.stage === 'alone') return 'alone_ok';
  if (l.stage === 'remarried') return 'remarried';
  if (l.stage === 'divorced') return 'divorced';
  if (l.stage === 'married') return 'married';
  if (l.stage === 'broken') return 'broken';
  if (l.stage === 'dating' || l.stage === 'dating2') return 'dating';
  return s.love.path ? 'firstlove' : 'none';
}
var LOVE_SCORE = { haero: 10, late: 7, reunion: 9, alone_ok: 6, remarried: 5, married: 4, cold: 2, dating: 3, divorced: 1, broken: 1, firstlove: 1, none: 0 };
function titleFor(s, ge) {
  var g = s.goal, le = ge.loveEnding;
  if (s.goalStage < 5 && s.careers && s.careers.length) {
    for (var ci = s.careers.length - 1; ci >= 0; ci--) {
      if (s.careers[ci].stage >= 5) return titleFor({ goal: s.careers[ci].goal, goalStage: 5, tier: s.tier, switched: false }, ge) + ' → 새 길에 오른 사람';
    }
  }
  if (s.goalStage >= 5) {
    if (g === 'pres') return s.tier === 'poor' ? '흙수저 출신 제21대 대통령' : '제21대 대통령, 이 나라의 꼭대기';
    if (g === 'doc') return '밤샘 끝에 흰 가운을 입은 사람';
    if (g === 'law') return '법정의 스물아홉 번째 봄';
    if (g === 'pol') return '밤거리를 지킨 사람';
    if (g === 'star') return '스포트라이트 끝까지 걸어간 배우';
    if (g === 'ceo') return s.tier === 'poor' ? '골목의 전설, 노숙자→재벌' : '재계 1위 그룹 회장';
    if (g === 'free') return '아무것도 소유하지 않고 다 가진 사람';
    if (g === 'cafe') return '골목 카페를 브랜드로 키운 사장';
    if (g === 'bakery') return '빵 굽는 냄새로 동네를 모은 사장';
    if (g === 'hotel') return '손님의 하룻밤을 지켜 낸 숙소 대표';
    if (g === 'interior') return '손재주 하나로 집을 바꾼 사장';
    if (g === 'creator') return '구독자 백만, 카메라 앞의 주인공';
    if (g === 'idol') return '무대 위에서 가장 밝게 빛난 사람';
    if (g === 'athlete') return '태극기를 가슴에 안고 뛴 사람';
    if (g === 'chef') return '불꽃 위에서 한 접시를 완성한 셰프';
    if (g === 'beauty') return '사람의 자신감을 그려 낸 뷰티 디자이너';
    if (g === 'ai_founder') return '혼자 시작해 AI로 세상을 바꾼 창업가';
  }
  if (le === 'haero') return '첫사랑과 평생을 손잡고 걸은 사람';
  if (le === 'reunion') return korYears(loveReunionYears(s)) + ' 만에 다시 잡은 손';
  if (le === 'late') return '이혼을 돌이킨 늦은 화해의 주인공';
  if (le === 'cold') return '성공했지만 끝내 마음을 놓친 사람';
  if (le === 'alone_ok') return '혼자여도 인생을 다 채운 사람';
  if (s.switched) return '꿈을 바꿀 용기가 있었던 사람';
  if (s.goalStage >= 4) return '꿈의 문턱에서 손잡이를 잡은 사람';
  if (s.goalStage === 3) return '꿈의 중턱까지 올라간 사람';
  if (s.goalStage === 2) return '방향을 찾은 사람';
  if (s.goalStage === 1) return '다시 일어선 사람';
  if (s.tier === 'rich') return '황금 우리에 갇혔던 재벌 3세';
  if (s.tier === 'normal') return '평범한 회사원의 조용한 승리';
  if (s.tier === 'poor') return '흙수저, 끝까지 버틴 사람';
  return '이번 생을 끝까지 살아낸 사람';
}
/* 5/5 완주 엔딩의 경력 자산 정산 (단위: 만 원) — '대통령 당선 + 자산 2,990만 원' 같은 비현실적 조합을 막는다.
   기본액 + 스탯 가산이라 같은 칭호라도 갈래마다 금액이 조금씩 달라진다. */
var CAREER_WEALTH = { pres: 170000, doc: 42000, law: 36000, pol: 14000, star: 26000, ceo: 3200000, free: 16000, cafe: 22000, bakery: 35000, hotel: 45000, interior: 26000,
  creator: 30000, idol: 35000, athlete: 28000, chef: 30000, beauty: 25000, ai_founder: 80000 };
/* v18: 사망 성적표 전용 일시 정산은 폐지 — 생애 현금흐름(CAREER_FLOW)이 플레이 중에 이미 누적한다.
   (함수는 구세이브·외부 호출 호환용으로 0을 돌려주는 빈 껍데기만 남긴다.) */
function settleCareerWealth(s) { return 0; }
function computeResult() {
  var le = loveEndingOf(st);
  st.love.ending = le;
  clearSave();   // v17: 이번 생이 끝나면 저장해 둔 이어하기 기록은 지운다
  // v18: 경력 자산은 이제 관문 즉시 보상 + 턴마다 연 수입으로 이미 자산에 누적됐다(사망 때 한 번에 더하지 않는다)
  var avg = (st.stats.iq + st.stats.charm + st.stats.body + st.stats.happy) / 4;
  var score = st.goalStage * 13 + avg * 0.25 + (LOVE_SCORE[le] || 0) + (st.switched ? 2 : 0);
  score = clamp(score, 0, 100);
  var grade = score >= 93 ? 'S+' : score >= 85 ? 'S' : score >= 75 ? 'A' : score >= 62 ? 'B' : score >= 48 ? 'C' : score >= 34 ? 'D' : 'F';
  var title = titleFor(st, { loveEnding: le });
  var g = GOALS[st.goal];
  var sum1;
  if (st.goalStage >= 5) sum1 = TIERS[st.tier].name + ' 출신, ' + g.name + '의 꿈을 끝까지 이뤄냈다 — “' + msOf(st)[4].n + '”.';
  else if (st.goalStage >= 3) sum1 = TIERS[st.tier].name + ' 출신, ' + g.name + '의 꿈을 ' + st.goalStage + '단계까지 밀어붙였다. 마지막 문은 다음 생의 몫이다.';
  else if (st.goalStage >= 1) sum1 = TIERS[st.tier].name + ' 출신이지만 ' + g.name + '의 길에 ' + st.goalStage + '번의 발자국을 남겼다.';
  else sum1 = TIERS[st.tier].name + ' 출신으로 태어나 ' + g.name + '을 꿈꿨지만, 문 앞에서 돌아섰다.';
  var prev5 = null; (st.careers || []).forEach(function (c) { if (c.stage >= 5) prev5 = c; });
  if (st.goalStage < 5 && prev5) sum1 = TIERS[st.tier].name + ' 출신, ' + GOALS[prev5.goal].name + '의 꿈을 끝까지 이뤄냈고 — 다시 ' + g.name + '의 길에서 ' + st.goalStage + '단계를 밟았다. 마지막 문은 다음 생의 몫이다.';
  var pn = partnerNameOf(st), pw = withAnd(pn), po = withObj(pn);
  var sum2 = {
    haero: '첫사랑 ' + pw + ' 끝까지 손을 잡고 ' + Math.max(1, Math.round(st.age - loveFirstAge(st))) + '년을 함께 걸었다.',
    reunion: korYears(loveReunionYears(st)) + ' 만에 ' + pw + ' 다시 잡은 손 — 늦은 봄이 오래 남았다.',
    late: '이혼을 돌이킨 늦은 화해 — 오래된 식탁에 ' + pw + ' 다시 두 그릇이 놓였다.',
    cold: '성공은 했지만, 마지막 밤 식탁엔 늘 ' + pw + '의 침묵만 남았다.',
    alone_ok: '사랑 없이도 인생은 충분히 넓었다. 혼자의 계절을 다 채웠다.',
    remarried: '한 번의 이별 끝에 ' + po + ' 만나 새 가족을 이루고 다시 웃는 법을 배웠다.',
    married: pw + ' 오래 결혼 생활을 이어 갔다.',
    divorced: '한때 한 가족이었던 ' + pw + ' 다른 길을 걸었다.',
    dating: '끝내 마음을 정하지 못한 채, ' + pn + ' 곁에 사람을 두고 살았다.',
    broken: '이별의 상처를 안고 ' + pw + ' 각자의 계절로 흩어졌다.',
    firstlove: '첫사랑 ' + pn + '의 기억 하나를 평생의 책갈피로 남겼다.',
    none: '사랑은 오지 않았고, 그 시간 내내 자신과 살았다.'
  }[le];
  var sum3 = st.age + '세에 눈을 감았다. 자산 ' + fmtMoney(st.money).replace(' 원', '\u00A0원') + ', 행복 ' + st.stats.happy + '. 남은 것은 ' + (st.goalStage >= 4 ? '‘' + msOf(st)[st.goalStage - 1].n + '’이라는 이름' : (le === 'haero' || le === 'late' ? '곁에 있던 손 하나' : '지나온 장면들')) + '이다.';
  var pts = 1 + st.goalStage + (grade === 'S+' ? 1 : 0);
  /* v15: 인생 회고록 — 가장 빛났던/아팠던 순간(없으면 잔잔한 삶의 여운) · 스무 살의 나에게 보내는 편지 · 곁을 지킨 사람 */
  var bestM = st.bestMoment, hardM = st.hardestMoment, smooth = !hardM;
  if (!bestM) bestM = { age: null, title: '잔잔한 웃음', line: '특별한 사건 없이도, 웃는 날이 웃지 못한 날보다 많았다.' };
  if (!hardM) hardM = { age: null, title: '잔잔한 세월', line: '큰 파도 없이 흘러간 세월 — 그 평온이 이번 생의 큰 복이었다.' };
  var moments = {
    best: { age: bestM.age, title: bestM.title, line: bestM.line },
    hard: { age: hardM.age, title: hardM.title, line: hardM.line },
    smooth: smooth, letter: memoirLetter(st, le), partner: pn, partnerLine: memoirPartnerLine(st, le)
  };
  st.result = { grade: grade, score: Math.round(score), title: title, summary: [sum1, sum2, sum3], pts: pts, loveEnding: le, deathAge: st.age, cause: st.stats.body <= 0 ? '건강' : '노환', moments: moments };
  // 전생 포인트 지급 · 최고 기록
  meta.pts += pts; saveMeta();
  if (!meta.best || score > meta.best.score) { meta.best = { grade: grade, title: title, score: Math.round(score) }; saveMeta(); }
  recordBranch();
}
function recordBranch() {
  var r = st.result;
  var arr = meta.branches[st.id] || [];
  arr.push({
    bm: st.bmReturn ? st.bmReturn.bm : null,
    bmTitle: st.bmReturn ? st.bmReturn.bmTitle : null,
    origChoice: st.bmReturn ? st.bmReturn.origChoice : null,
    chosen: st.bmReturn ? st.bmReturn.chosenLabel : null,
    grade: r.grade, score: r.score, title: r.title, summary: r.summary.slice(), age: r.deathAge,
    goal: GOALS[st.goal].name, goalKey: st.goal, goalStage: st.goalStage, switched: !!st.switched,
    loveEnding: r.loveEnding, money: st.money, moneyText: fmtMoney(st.money),
    stats: { iq: st.stats.iq, charm: st.stats.charm, body: st.stats.body, happy: st.stats.happy },
    at: Date.now(), choices: clone(st.bmChoices || {})
  });
  meta.branches[st.id] = arr; saveMeta();
}

/* ───────── 평행세계 비교 카드 ─────────
   같은 등급·칭호라도 '달라진 점'을 맨 위에 크게 띄우고, 사랑·직업·자산·향년을 나란히 대비한다. */
var LOVE_LABEL = {
  haero: '첫사랑과 해로', late: '이혼 후 늦은 화해', cold: '냉전만 하다 끝', reunion: '오랜 세월 만에 재회',
  alone_ok: '혼자서도 알차게', remarried: '이혼 후 재혼', married: '결혼 생활 유지', divorced: '이혼 후 혼자',
  dating: '연애만 하다 끝', broken: '이별 후 혼자', firstlove: '첫사랑을 놓친 채', none: '사랑 없이'
};
var LOVE_ICON2 = { haero: '❤️', late: '❤️', reunion: '❤️', remarried: '❤️', married: '❤️', dating: '❤️', cold: '💔', divorced: '💔', broken: '💔', alone_ok: '🌿', firstlove: '🌸', none: '🌿' };
function escHtml(t) { return String(t == null ? '' : t).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); }
function branchMoneyText(b) {
  if (b.moneyText) return b.moneyText;
  if (b.money != null) return fmtMoney(b.money);
  var m = b.summary && b.summary[2] ? /자산\s*([^,]+),/.exec(b.summary[2]) : null;
  return m ? m[1].trim() : null;
}
function branchLoveText(b) {
  if (b.loveEnding && LOVE_LABEL[b.loveEnding]) return LOVE_LABEL[b.loveEnding];
  if (b.loveLabel) return b.loveLabel;
  return (b.summary && b.summary[1]) ? b.summary[1] : null;
}
function branchLoveIcon(b) { return (b.loveEnding && LOVE_ICON2[b.loveEnding]) || '💞'; }
function branchGoalText(b) {
  var g = b.goal || '';
  if (b.goalStage != null && b.goalStage > 0) g += ' ' + b.goalStage + '/5';
  return g || null;
}
function branchChoice(b, other) {
  return b.chosen || (other && other.bm && b.choices ? b.choices[other.bm] : null) || null;
}
function shortMoney(t) { return t ? String(t).replace(/\s*원$/, '') : '—'; }
function compareDiff(A, B) {
  var la = branchLoveText(A) || '—', lb = branchLoveText(B) || '—';
  var ma = branchMoneyText(A) || '—', mb = branchMoneyText(B) || '—';
  var ga = branchGoalText(A) || '—', gb = branchGoalText(B) || '—';
  var aa = A.age != null ? A.age + '세' : '—', ab = B.age != null ? B.age + '세' : '—';
  return {
    love: la !== lb, money: ma !== mb, goal: ga !== gb,
    grade: A.grade !== B.grade, score: A.score !== B.score, title: A.title !== B.title, age: aa !== ab,
    sameHead: A.grade === B.grade && A.title === B.title,
    la: la, lb: lb, ma: ma, mb: mb, ga: ga, gb: gb, aa: aa, ab: ab
  };
}
function compareColHTML(b, label, choice, d, win, full) {
  var rows = [
    { k: '사랑', v: branchLoveIcon(b) + ' ' + (branchLoveText(b) || '—'), hot: d.love },
    { k: '직업', v: branchGoalText(b) || '—', hot: d.goal },
    { k: '자산', v: branchMoneyText(b) || '—', hot: d.money },
    { k: '향년', v: b.age != null ? b.age + '세' : '—', hot: d.age }
  ];
  var facts = rows.map(function (r) {
    return '<div class="cf ' + (r.hot ? 'hot' : 'same') + '"><span>' + r.k + '</span><b>' + escHtml(r.v) + '</b></div>';
  }).join('');
  return '<div class="cmp-col' + (win ? ' win' : '') + '">' +
    '<div class="cl">' + label + '</div>' +
    (choice ? '<div class="chosen">선택: ' + escHtml(choice) + '</div>' : '') +
    '<div class="cmp-grade"><span class="cg">' + b.grade + '</span><span class="cscore">' + b.score + '점</span></div>' +
    '<div class="ct">' + escHtml(b.title) + '</div>' +
    '<div class="cmp-facts">' + facts + '</div>' +
    (full ? '<div class="cc">' + b.summary.map(escHtml).join(' ') + '</div>' : '') +
    '</div>';
}
function compareHTML(A, B, full) {
  var d = compareDiff(A, B);
  var chips = [];
  if (d.love) chips.push({ k: '사랑', a: d.la, b: d.lb, hot: true });
  if (d.money) chips.push({ k: '자산', a: shortMoney(d.ma), b: shortMoney(d.mb), hot: true });
  if (d.goal) chips.push({ k: '직업', a: d.ga, b: d.gb, hot: true });
  if (d.grade) chips.push({ k: '등급', a: A.grade, b: B.grade, hot: true });
  else if (d.score) chips.push({ k: '점수', a: A.score + '점', b: B.score + '점', hot: true });
  if (d.age) chips.push({ k: '향년', a: d.aa, b: d.ab, hot: false });
  if (d.title && !d.grade) chips.push({ k: '칭호', a: A.title, b: B.title, hot: true });
  var chipHtml = chips.length
    ? chips.map(function (c) { return '<span class="diff-chip' + (c.hot ? ' hot' : '') + '"><b>' + c.k + '</b><span class="da">' + escHtml(c.a) + '</span><i>↔</i><span class="db">' + escHtml(c.b) + '</span></span>'; }).join('')
    : '<span class="diff-chip same">차이 없음 — 같은 선택을 다시 살았다</span>';
  var diffBox = '<div class="diff-box">' +
    '<div class="diff-head"><span class="diff-badge">달라진 점</span><span>' + (chips.length ? chips.length + '가지' : '없음') + '</span>' +
    '<small>' + (d.sameHead ? '등급·칭호는 같음 · 아래 결과가 갈렸어요' : '갈래 1 ↔ 갈래 2') + '</small></div>' +
    '<div class="diff-chips">' + chipHtml + '</div></div>';
  var choiceA = branchChoice(A, B), choiceB = branchChoice(B, A);
  var winA = A.score > B.score;
  return diffBox + '<div class="cmp-row">' +
    compareColHTML(A, '갈래 1 · 원래', choiceA, d, winA, full) +
    compareColHTML(B, '갈래 2 · 이번', choiceB, d, !winA, full) +
    '</div>';
}

/* ───────── v15: 인생 회고록 카드 — 잔잔한 이력서 요약 대신 세 개의 영화 챕터 ───────── */
/* v16: 두 순간 카드는 시간순(나이 오름차순)으로 — 아팠던 시련 → 빛났던 절정 → 마지막 편지.
   (나이 없는 '잔잔한' 기본값은 날짜 있는 카드 뒤로. 둘 다 없으면 빛났던 순간이 먼저.) */
function memoirBeats(b, h) {
  var list = [
    { kind: 'best', cls: 'mb-best', h: '✨ 가장 빛났던 순간', age: b.age, title: b.title, line: b.line },
    { kind: 'hard', cls: 'mb-hard', h: '🌧️ 가장 아팠던 순간', age: h.age, title: h.title, line: h.line }
  ];
  list.sort(function (x, y) {
    if (x.age == null && y.age == null) return x.kind === 'best' ? -1 : 1;
    if (x.age == null) return 1;
    if (y.age == null) return -1;
    if (x.age !== y.age) return x.age - y.age;
    return x.kind === 'hard' ? -1 : 1;   // 같은 나이라면 시련 → 절정
  });
  return list;
}
function memoirHTML(r) {
  var m = r.moments || {};
  var b = m.best || { age: null, title: '잔잔한 웃음', line: '특별한 사건 없이도, 웃는 날이 웃지 못한 날보다 많았다.' };
  var h = m.hard || { age: null, title: '잔잔한 세월', line: '큰 파도 없이 흘러간 세월 — 그 평온이 이번 생의 큰 복이었다.' };
  var letter = m.letter || memoirLetter(st, r.loveEnding);
  var pline = m.partnerLine || memoirPartnerLine(st, r.loveEnding);
  var close = (r.summary && r.summary[2]) ? r.summary[2] : '';
  var beatsHtml = memoirBeats(b, h).map(function (x) {
    var ag = (x.age != null) ? '<b>' + x.age + '세</b> · ' : '';
    return '<div class="mem-beat ' + x.cls + '" data-moment="' + x.kind + '"><div class="mb-h">' + x.h + '</div><div class="mb-a">' + ag + escHtml(x.title) + '</div><p class="mb-l">' + escHtml(x.line) + '</p></div>';
  }).join('');
  return '<div class="rep-sum rep-memoir" id="repMemoir">' +
    '<div class="mem-top"><span class="mem-kicker">✦ 인생 회고록</span><span class="mem-sub">이번 생, 나의 이야기</span></div>' +
    '<p class="mem-oneline">' + escHtml(r.summary && r.summary[0] || '') + '</p>' +
    beatsHtml +
    '<div class="mem-letter"><div class="ml-h">💌 ' + r.deathAge + '세의 내가, 스무 살의 나에게</div><blockquote class="ml-q">“' + escHtml(letter) + '”</blockquote></div>' +
    '<div class="mem-partner">🕊️ ' + escHtml(pline) + '</div>' +
    (close ? '<div class="mem-close">' + escHtml(close) + '</div>' : '') +
    '</div>';
}
/* ───────── 성적표 렌더 ───────── */
function renderReport() {
  var r = st.result, box = $('repScroll');
  var g = GOALS[st.goal];
  BGM.setMood('nostalgia', { reason: 'report' });   // 성적표(엔딩) — 아련한 무드
  var gcls = /^(S|A)/.test(r.grade) ? '' : /^B/.test(r.grade) ? 'g2' : /^[CD]/.test(r.grade) ? 'g3' : 'g4';
  var html = '';
  // v15: 성적표 히어로 — 성별에 맞는 수채화 컷(여성 red carpet actor_f · doctor_f · ceo_f / 남성 athlete_m …)이 있으면 한 장,
  //      없으면 직업 클립 영상. 정착된 성적표 화면이라 「건너뛰기」 버튼은 두지 않는다(컷신 재생 중에만 있던 버튼).
  var hero = clipReduced() ? null : reportHeroFor(st);
  if (hero) {
    html += '<div class="rep-clip" id="repClip" data-clip="' + hero.key + '"' + (hero.still ? ' data-still="' + hero.still + '"' : '') + '>' +
      (hero.video
        ? '<video id="repClipVideo" src="' + hero.url + '" poster="' + hero.poster + '" muted loop playsinline autoplay preload="none" disablepictureinpicture></video>'
        : '<img id="repClipImg" src="' + hero.url + '" alt="" class="rep-still">') +
      '<div class="rc-scrim"></div>' +
      '<div class="rc-cap"><b>이번 생의 한 장면</b><span>' + (hero.line || '') + '</span></div></div>';
  }
  html += '<div class="rep-head"><div class="rep-death">' + (r.cause === '건강' ? '건강이 멎어' : '긴 생을 마치고') + ' · ' + (st.gender === 'm' ? '남자' : '여자') + '</div><div class="rep-age">향년 ' + r.deathAge + '세</div><span class="stamp st-ink rep-stamp">사망</span></div>';
  html += '<div class="rep-main"><div class="grade-box ' + gcls + '">' + r.grade + '</div><div class="rep-title"><div class="lb">TITLE · 칭호</div><h2>' + r.title + '</h2><div class="sc">인생 점수 ' + r.score + ' · ' + g.emoji + ' ' + g.name + ' ' + st.goalStage + '/5 · ' + TIERS[st.tier].emoji + ' ' + TIERS[st.tier].name + ' 출신' + (st.switched ? ' · 진로 전환' : '') + '</div></div></div>';
  html += memoirHTML(r);
  html += '<div class="rep-grid">' + ['iq', 'charm', 'body', 'happy'].map(function (k) { return '<div class="st"><span>' + STATN[k] + '</span><b>' + st.stats[k] + '</b></div>'; }).join('') + '</div>';
  html += '<div class="rep-meta">' +
    '<div class="rm"><span class="rm-k">자산</span><b class="rm-v">' + fmtMoneyCompact(st.money) + '</b></div>' +
    '<div class="rm"><span class="rm-k">' + (st.gender === 'm' ? '남자' : '여자') + ' · ' + STARTS[st.startAge].label.split(' ')[0] + '부터</span><b class="rm-v">전생 기억 ✦' + (Object.keys(meta.owned).length) + '</b></div>' +
    '<div class="rm"><span class="rm-k">연대</span><b class="rm-v">' + st.log.length + '장면</b></div>' +
    '</div>';
  html += '<div class="rep-pts">✦ 전생 포인트 +' + r.pts + ' <span style="font-size:11.5px;font-weight:700;color:var(--goldD)">(보유 ' + meta.pts + ')</span></div>';

  // 연대표
  html += '<div class="rep-sec"><div class="rep-sec-h">📜 인생 연대표 <small>나이 · 한 줄</small></div><div style="background:var(--card);border:1px solid var(--line2);border-radius:14px;padding:6px 12px">';
  var tl = st.log.slice(0, 14);
  html += tl.map(function (l) { return '<div class="tl-item"><span class="ag">' + l.age + '세</span><span class="tx"><b>' + l.t + '</b>' + (l.c ? ' — ' + l.c : '') + '</span></div>'; }).join('');
  if (st.log.length > 14) html += '<div class="tl-item"><span class="ag">…</span><span class="tx">외 ' + (st.log.length - 14) + '장면</span></div>';
  html += '</div></div>';

  // 평행세계 비교 (2개 이상 갈래)
  var branches = meta.branches[st.id] || [];
  html += '<div class="rep-sec"><div class="rep-sec-h">🔀 평행세계 <small>이 생에서 갈라진 갈래 ' + branches.length + '개</small></div>';
  if (branches.length >= 2) {
    var A = branches[branches.length - 2], B = branches[branches.length - 1];
    html += '<div style="margin-bottom:8px">' + compareHTML(A, B, false) + '</div><button class="btn-ghost" id="btnCompare" style="width:100%">🔀 두 갈래 나란히 비교하기</button>';
  } else {
    html += '<div class="cmp-card" style="font-size:12.5px;line-height:1.6;color:var(--ink2)">아직 갈래가 하나입니다. 아래 「만약 그때…」에서 다른 선택을 살아보면, 두 인생이 이 자리에 나란히 놓입니다.</div>';
  }
  html += '</div>';

  // 북마크 4곳
  html += '<div class="rep-sec"><div class="rep-sec-h">🔀 만약 그때 다른 선택을 했다면? <small>탭해서 그 순간으로</small></div>';
  var bms = st.bookmarkOrder.map(function (k) { return st.bookmarks[k]; });
  if (!bms.length) html += '<div class="cmp-card" style="font-size:12.5px;color:var(--ink2)">이 생에는 남겨진 갈림길이 없습니다.</div>';
  bms.forEach(function (b) {
    html += '<button class="bm-card ' + (b.returned ? 'done' : '') + '" data-bm="' + b.bm + '"><span class="bi">' + (b.bm === 'exam18' ? '📚' : b.bm === 'love17' ? '🌸' : b.bm === 'divorce38' ? '💔' : '🏛️') + '</span><span class="bt"><b>' + b.age + '세 · ' + b.title + '</b><small>' + (b.choiceLabel ? '내 선택: ' + b.choiceLabel : '그 순간으로 돌아가기') + '</small></span><span class="ba">' + (b.returned ? '다른 갈래 생존' : '돌아가기 ›') + '</span></button>';
  });
  html += '</div>';

  // 현실 로드맵 노트
  var rd = g.road;
  html += '<div class="rep-sec"><div class="road"><button class="road-toggle" id="roadToggle"><span>📋 현실 로드맵 노트 — ' + g.name + '</span><span id="roadArrow" style="font-size:12px;color:var(--muted)">펼치기 ▾</span></button>' +
    '<div class="road-body hidden" id="roadBody">' +
    (st.startAge === 30 ? '' : '<div class="road-row"><span class="rk">중학교</span><span>' + rd.mid + '</span></div>' +
    '<div class="road-row"><span class="rk">고등학교</span><span>' + rd.high + '</span></div>') +
    '<div class="road-row"><span class="rk">' + (st.startAge === 30 ? '경로' : '진학·시험') + '</span><span>' + rd.path + '</span></div>' +
    '<div class="road-row"><span class="rk">난관·돌파</span><span>' + rd.tip + '</span></div>' +
    '<div class="road-adv"><div style="font-weight:800;color:var(--ink);font-size:12.5px;margin-bottom:4px">💡 전생의 조언 ' + LIFE_ADVICE.length + '가지 중 이번 생에 스쳐 간 것들</div>' +
    LIFE_ADVICE.filter(function (a) { return st.adviceSeen[a.id]; }).map(function (a) { return '<div><b>' + a.tag + '</b>' + a.text + '</div>'; }).join('') +
    (Object.keys(st.adviceSeen).length ? '' : '<div style="color:var(--muted)">이번 생에서 마주친 조언이 없습니다.</div>') +
    '</div></div></div></div>';

  // 버튼
  html += '<div class="rep-acts"><button class="btn-primary" id="btnRebirth">🔁 다음 생으로 환생하기</button>' +
    '<div class="row2"><button class="btn-ghost" id="btnSharePng">📋 성적표 PNG 저장</button><button class="btn-ghost" id="btnTitleGo">🏠 기록부로</button></div></div>';
  html += '<div class="fine-note">현실 제도·수치는 2026년 12월 기준이며 대학별 입결·요강은 해마다 달라질 수 있습니다.<br>인생 2회차 — 이번 생엔 다르게 · 피그몽 게임즈</div>';
  box.innerHTML = html;
  box.scrollTop = 0;

  // v15 성적표 히어로 — 영상이면 자동 재생(무음 반복) · 삽화면 그대로 · 로드 실패 시 조용히 제거 · 「건너뛰기」 버튼 없음
  if ($('repClip')) {
    (function () {
      var box = $('repClip'), rv = $('repClipVideo'), ri = $('repClipImg');
      var drop = function () { if (box && box.parentNode) box.parentNode.removeChild(box); };
      if (rv) {
        rv.onerror = function () { S.clipFail[hero.key] = 1; drop(); };
        try { rv.muted = true; var rp = rv.play(); if (rp && rp.catch) rp.catch(function () { }); } catch (e) { }
      }
      if (ri) ri.onerror = function () { drop(); };
    })();
  }

  // 이벤트 바인딩
  $('roadToggle').addEventListener('click', function () { var b = $('roadBody'); b.classList.toggle('hidden'); $('roadArrow').textContent = b.classList.contains('hidden') ? '펼치기 ▾' : '접기 ▴'; });
  $('btnSharePng').addEventListener('click', function () { downloadReportPng(); });
  $('btnRebirth').addEventListener('click', doRebirth);
  $('btnTitleGo').addEventListener('click', function () { renderTitle(); goto('title'); });
  if ($('btnCompare')) $('btnCompare').addEventListener('click', openCompare);
  [].forEach.call(box.querySelectorAll('.bm-card'), function (b) { b.addEventListener('click', function () { askReturn(b.dataset.bm); }); });
}
function openCompare() {
  var arr = meta.branches[st.id] || []; if (arr.length < 2) return;
  BGM.setMood('nostalgia', { reason: 'compare', restart: true });   // 평행세계 비교 — 회상 짧은 프레이즈
  var A = arr[arr.length - 2], B = arr[arr.length - 1];
  $('cmpPanel').innerHTML = '<h3>🔀 평행세계 비교</h3><div class="mh-sub">' + (B.bmTitle || A.bmTitle || '갈림길') + ' — 같은 순간, 다른 선택</div>' +
    compareHTML(A, B, true) +
    '<div class="cmp-note">같은 출생·같은 스탯, 갈림길 하나에서 다른 선택을 한 두 인생입니다.</div>' +
    '<button class="btn-primary" id="cmpClose" style="margin-top:12px;min-height:46px;font-size:15px">닫기</button>';
  $('cmpModal').classList.remove('hidden');
  $('cmpClose').addEventListener('click', function () { $('cmpModal').classList.add('hidden'); });
}
function askReturn(bm) {
  var b = st.bookmarks[bm]; if (!b) return;
  $('cfTitle').textContent = '🔀 ' + b.age + '세 · ' + b.title;
  $('cfText').innerHTML = '그 순간으로 돌아가 다른 선택으로 다시 살아봅니다.<br>지금까지의 인생은 <b>평행세계 갈래 1</b>로 보관됩니다.';
  $('confirmModal').classList.remove('hidden');
  var yes = $('cfYes'), no = $('cfNo');
  function close() { $('confirmModal').classList.add('hidden'); yes.onclick = null; no.onclick = null; }
  no.onclick = close;
  yes.onclick = function () { close(); osReward('bookmark', function (ok) { if (ok) doReturn(bm); }); };
}
function doReturn(bm) {
  var b = st.bookmarks[bm]; if (!b) return;
  var snap = clone(b.snap);
  snap.bmReturn = { bm: bm, bmTitle: b.title, origChoice: b.choiceLabel, chosenLabel: null };
  snap.returning = bm;
  snap.rewinds = st.rewinds;
  snap.bookmarks = snap.bookmarks || {};
  snap.bookmarks[bm] = { bm: b.bm, title: b.title, age: b.age, evId: b.evId, kind: b.kind, snap: null, choiceLabel: b.choiceLabel, returned: true };
  snap.bookmarkOrder = snap.bookmarkOrder || []; if (snap.bookmarkOrder.indexOf(bm) < 0) snap.bookmarkOrder.push(bm);
  if (st.bookmarks && st.bookmarks[bm]) st.bookmarks[bm].returned = true;
  // 앞서 만든 다른 북마크 선택은 스냅샷에 그대로 남아 있음
  st = snap;
  undoReset();
  S.result = null; S.phase = 'event';
  goto('play');
  toast('🔀', b.age + '세 · ' + b.title + '로 돌아왔습니다. 다른 선택으로 살아보세요.');
  // 같은 이벤트를 다시 연다
  if (b.kind === 'love') { var lv = LIFE_LOVE.filter(function (x) { return x.id === b.evId; })[0]; if (lv) { lv.used = lv.used; st.used[lv.id] = 0; return openLove(lv); } }
  if (b.kind === 'special') { var sp = SPECIAL.exam18.id === b.evId ? SPECIAL.exam18 : (SPECIAL.start30.id === b.evId ? SPECIAL.start30 : (SPECIAL.bigBiz.id === b.evId ? SPECIAL.bigBiz : SPECIAL.bigPol.id === b.evId ? SPECIAL.bigPol : SPECIAL.bigCareer)); st.used[sp.id] = 0; return openSpecial(sp, 'bm'); }
  nextStep();
}
function downloadReportPng() {
  var r = st.result, g = GOALS[st.goal];
  var W = 720, H = 1080, cv = document.createElement('canvas'); cv.width = W; cv.height = H;
  var x = cv.getContext('2d');
  x.fillStyle = '#F6F1E7'; x.fillRect(0, 0, W, H);
  x.strokeStyle = '#C59632'; x.lineWidth = 4; x.strokeRect(22, 22, W - 44, H - 44);
  x.strokeStyle = 'rgba(197,150,50,.45)'; x.lineWidth = 1.5; x.strokeRect(32, 32, W - 64, H - 64);
  x.fillStyle = '#7a8494'; x.font = '700 20px "Noto Sans KR", sans-serif'; x.textAlign = 'center';
  x.fillText('LIFE RECORD · 인생 성적표', W / 2, 84);
  x.fillStyle = '#162338'; x.font = '900 46px "Noto Serif KR", Georgia, serif';
  x.fillText('향년 ' + r.deathAge + '세', W / 2, 146);
  // 등급 박스
  x.save(); x.translate(150, 236); x.rotate(-0.07);
  x.strokeStyle = /^(S|A)/.test(r.grade) ? '#C59632' : /^B/.test(r.grade) ? '#2E6A50' : '#B84535'; x.lineWidth = 5;
  x.strokeRect(-62, -62, 124, 124);
  x.fillStyle = x.strokeStyle; x.font = '900 74px "Noto Serif KR", Georgia, serif'; x.textAlign = 'center'; x.textBaseline = 'middle';
  x.fillText(r.grade, 0, 4); x.restore(); x.textBaseline = 'alphabetic';
  x.fillStyle = '#7a8494'; x.font = '700 18px "Noto Sans KR", sans-serif'; x.textAlign = 'left'; x.fillText('TITLE · 칭호', 250, 206);
  x.fillStyle = '#162338'; x.font = '900 30px "Noto Serif KR", Georgia, serif';
  wrapText(x, r.title, 250, 248, 420, 38);
  x.fillStyle = '#7a8494'; x.font = '700 18px "Noto Sans KR", sans-serif';
  x.fillText('인생 점수 ' + r.score + ' · ' + g.emoji + ' ' + g.name + ' ' + st.goalStage + '/5 · ' + TIERS[st.tier].name + ' 출신', 250, 336);
  // 요약
  x.fillStyle = '#162338'; x.font = '500 22px "Noto Serif KR", Georgia, serif';
  var y = 404;
  r.summary.forEach(function (line) { y = wrapText(x, line, 70, y, 580, 34) + 12; });
  // 스탯
  y = Math.max(y + 14, 560);
  ['iq', 'charm', 'body', 'happy'].forEach(function (k, i) {
    var bx = 70 + i * 148;
    x.fillStyle = 'rgba(22,35,56,.06)'; x.fillRect(bx, y, 132, 76);
    x.fillStyle = '#7a8494'; x.font = '700 16px "Noto Sans KR", sans-serif'; x.textAlign = 'center'; x.fillText(STATN[k], bx + 66, y + 28);
    x.fillStyle = '#162338'; x.font = '900 30px "Noto Sans KR", sans-serif'; x.fillText(String(st.stats[k]), bx + 66, y + 62);
  });
  x.textAlign = 'left'; x.fillStyle = '#3c4a5e'; x.font = '700 19px "Noto Sans KR", sans-serif';
  y += 118; x.fillText('자산 ' + fmtMoney(st.money) + '   ·   연대 ' + st.log.length + '장면   ·   ' + (st.gender === 'm' ? '남자' : '여자') + ' · ' + (STARTS[st.startAge] ? STARTS[st.startAge].label : ''), 70, y);
  // 연대표 6줄
  y += 40; x.fillStyle = '#C59632'; x.font = '900 20px "Noto Sans KR", sans-serif'; x.fillText('📜 인생 연대표', 70, y);
  y += 32; x.font = '500 18px "Noto Sans KR", sans-serif'; x.fillStyle = '#3c4a5e';
  st.log.slice(0, 7).forEach(function (l) { x.fillStyle = '#8f6c1f'; x.fillText(l.age + '세', 70, y); x.fillStyle = '#3c4a5e'; x.fillText((l.t + (l.c ? ' — ' + l.c : '')).slice(0, 34), 140, y); y += 28; });
  // 워터마크
  x.textAlign = 'center'; x.fillStyle = '#7a8494'; x.font = '700 18px "Noto Sans KR", sans-serif';
  x.fillText('인생 2회차 — 이번 생엔 다르게', W / 2, H - 70);
  x.fillStyle = '#a39a88'; x.font = '500 14px "Noto Sans KR", sans-serif';
  x.fillText('피그몽 게임즈 · byeongcheol2112-ops.github.io/piggmong-games/life/', W / 2, H - 46);
  window.__LIFE.lastPng = cv.toDataURL('image/png');
  try {
    cv.toBlob(function (blob) {
      if (!blob) return;
      var url = URL.createObjectURL(blob), a = document.createElement('a');
      a.href = url; a.download = '인생성적표_' + r.grade + '_' + r.deathAge + '세.png';
      document.body.appendChild(a); a.click(); setTimeout(function () { a.remove(); URL.revokeObjectURL(url); }, 1500);
    }, 'image/png');
  } catch (e) { }
  toast('📋', '인생 성적표를 PNG 이미지로 저장했습니다.');
  SFX.stamp();
}
function wrapText(ctx, text, x, y, maxW, lh) {
  var line = '', lines = [];
  for (var i = 0; i < text.length; i++) {
    var test = line + text[i];
    if (ctx.measureText(test).width > maxW && line) { lines.push(line); line = text[i]; } else line = test;
  }
  if (line) lines.push(line);
  lines.forEach(function (l, i) { ctx.fillText(l, x, y + i * lh); });
  return y + lines.length * lh;
}

/* ───────── 환생 · 전생 기억 상점 ───────── */
function doRebirth() {
  undoReset();
  osInterstitial('rebirth');
  renderMemory(); goto('memory');
}
function renderMemory() {
  $('memPts').textContent = '✦ ' + meta.pts;
  var html = MEMORY_ITEMS.map(function (it) {
    var owned = !!meta.owned[it.key], can = meta.pts >= it.cost && !owned;
    return '<div class="mem-item ' + (owned ? 'owned' : '') + '"><span class="mi">' + it.icon + '</span><div class="mt"><b>' + it.name + '</b><small>' + it.desc + '</small></div>' +
      (owned ? '<button class="mb owned" disabled>해금 ✓</button>' : '<button class="mb" data-k="' + it.key + '" ' + (can ? '' : 'disabled') + '>✦ ' + it.cost + '</button>') + '</div>';
  }).join('');
  $('memList').innerHTML = html;
  [].forEach.call($('memList').querySelectorAll('.mb[data-k]'), function (b) {
    b.addEventListener('click', function () {
      var it = MEMORY_ITEMS.filter(function (m) { return m.key === b.dataset.k; })[0];
      if (!it || meta.owned[it.key] || meta.pts < it.cost) return;
      meta.pts -= it.cost; meta.owned[it.key] = 1; saveMeta(); SFX.ding(); renderMemory();
      toast('✦', it.name + ' — ' + it.desc + ' (다음 생부터 자동 적용)');
    });
  });
  $('btnMemGo').textContent = meta.pts > 0 ? '이번 생으로 태어나기 (✦ ' + meta.pts + ' 남음)' : '이번 생으로 태어나기';
}

/* ───────── 꾸미기: 시트(연대기 · 관계 · 조언) ───────── */
function openSheet(title, html) { $('sheetTitle').textContent = title; $('sheetBody').innerHTML = html; $('sheet').classList.remove('hidden'); }
function openChronicle() {
  if (!st) return;
  var html = st.log.map(function (l) { return '<div class="tl-item"><span class="ag">' + l.age + '세</span><span class="tx"><b>' + l.t + '</b>' + (l.c ? ' — ' + l.c : '') + '</span></div>'; }).join('');
  openSheet('📜 연대기', html || '<div>아직 기록이 없습니다.</div>');
}
function openRelation() {
  if (!st) return;
  var rows = [];
  rows.push({ i: '👤', n: (st.gender === 'm' ? '나' : '나') + ' (' + (st.gender === 'm' ? '남' : '여') + ')', m: TIERS[st.tier].label + ' · ' + GOALS[st.goal].name + ' ' + st.goalStage + '/5' });
  if (st.rel.firstLove) rows.push({ i: '🌸', n: st.rel.firstLove.name, m: '첫사랑' + (st.love.path === 'confess' ? ' · 고백함' : st.love.path === 'miss' ? ' · 놓침' : st.love.path === 'study' ? ' · 공부 선택' : '') });
  if (st.rel.partner) rows.push({ i: '❤️', n: st.rel.partner.name, m: st.rel.partner.memo });
  if (st.rel.spouse) rows.push({ i: '💍', n: st.rel.spouse.name, m: st.rel.spouse.memo + ' · ' + (st.love.stage === 'haero' ? '해로' : st.love.stage === 'divorced' ? '이혼' : st.love.stage === 'late' ? '늦은 화해' : st.love.stage === 'cold' ? '냉전' : '함께') });
  html = rows.map(function (r) { return '<div class="rel-row"><span class="ri">' + r.i + '</span><div><b>' + r.n + '</b><small>' + r.m + '</small></div></div>'; }).join('');
  openSheet('❤️ 관계', html || '<div>아직 곁에 사람이 없습니다.</div>');
}
function openAdvice() {
  if (!st) return;
  var seen = st.adviceSeen || {};
  var list = LIFE_ADVICE.map(function (a) { var s = seen[a.id]; return '<div class="road-row" style="opacity:' + (s ? 1 : .55) + '"><span class="rk">' + a.tag + (s ? ' ✦' : '') + '</span><span>' + a.text + '</span></div>'; }).join('');
  openSheet('💡 전생의 조언', '<div style="margin-bottom:8px;color:var(--muted);font-size:12px">2026년 12월 대한민국 제도 기준 · 마주친 조언 ' + Object.keys(seen).length + ' / ' + LIFE_ADVICE.length + '</div>' + list);
}

/* ───────── 광고 래퍼 (원스토어 H5 SDK · 미지원 시 즉시 지급) ───────── */
function osReward(reason, cb) {
  var OS = window.__onestore;
  if (OS && typeof OS.canShowRewarded === 'function' && OS.canShowRewarded()) {
    OS.showRewarded(reason, function (ok) { if (ok) cb(true); else toast('💡', '광고를 끝까지 보지 않아 보상을 받지 않았어요.'); });
  } else { cb(true); }
}
function osInterstitial(reason) { try { if (window.__onestore && window.__onestore.showInterstitial) window.__onestore.showInterstitial(reason); } catch (e) { } }

/* ───────── 이벤트 바인딩 ───────── */
function bind() {
  // 일반 버튼 — 가벼운 틱 / 화면 이동 버튼은 종이 넘김 (선택지·소리 토글은 각자 처리)
  var PAGE_BTNS = { btnNewLife: 1, btnStartLife: 1, btnRebirth: 1, btnBirthBack: 1, btnMemory: 1, btnMemGo: 1, btnMemBack: 1, btnNext: 1, roadToggle: 1 };
  document.addEventListener('click', function (e) {
    var el = e.target;
    while (el && el !== document && !(el.tagName === 'BUTTON')) el = el.parentNode;
    if (!el || el.tagName !== 'BUTTON') return;
    if (el.classList && (el.classList.contains('choice') || el.classList.contains('fp-choice') || el.classList.contains('mb'))) return;   // 선택지는 감정별 소리(onChoose) · 전생 기억 해금은 ding
    if (el.id === 'btnTitleSound' || el.id === 'btnBirthSound' || el.id === 'btnPlaySound') return; // 토글: 켤 때만 ding
    if (el.id === 'btnUndo') return; // 되돌리기: doUndo에서 종이 넘김(page) 직접 재생
    if (PAGE_BTNS[el.id]) SFX.page(); else SFX.tap();
  }, true);
  // 첫 터치(모바일)에서 오디오 잠금 해제 — BGM은 calm으로 조용히 시작된다
  var gestureUnlock = function () { BGM.unlock(); if (S.screen === 'title') TITLE_VID.play(); };
  document.addEventListener('pointerdown', gestureUnlock, { passive: true });
  document.addEventListener('touchstart', gestureUnlock, { passive: true });
  document.addEventListener('pointerup', gestureUnlock, { passive: true });
  document.addEventListener('click', gestureUnlock, { passive: true });
  document.addEventListener('keydown', gestureUnlock);
  $('btnNewLife').addEventListener('click', function () { SFX.unlock && SFX.unlock(); BGM.unlock(); S.setup.gender = meta.gender || 'm'; S.setup.startAge = 0; S.setup.tier = 'random'; S.setup.goal = null; S.setup.tab = GOAL_TABS[0].id; renderSetup(); goto('birth'); });
  $('btnMemory').addEventListener('click', function () { renderMemory(); goto('memory'); });
  $('btnTitleSound').addEventListener('click', toggleSound);
  $('btnTitleHelp').addEventListener('click', openHowto);
  $('howtoClose').addEventListener('click', closeHowto);
  $('howtoOk').addEventListener('click', closeHowto);
  $('howtoModal').addEventListener('click', function (e) { if (e.target === $('howtoModal')) closeHowto(); });
  $('btnBirthSound').addEventListener('click', toggleSound);
  $('btnPlaySound').addEventListener('click', toggleSound);
  $('btnBirthBack').addEventListener('click', function () { renderTitle(); goto('title'); });
  [].forEach.call($('chipsGender').children, function (b) { b.addEventListener('click', function () { S.setup.gender = b.dataset.v; renderSetup(); }); });
  [].forEach.call($('chipsTier').children, function (b) { b.addEventListener('click', function () { S.setup.tier = b.dataset.v; renderSetup(); }); });
  $('btnStartLife').addEventListener('click', startLife);
  /* v17: 상단 「⏸ 메뉴」 일시정지 시트 · 저장 후 나가기 · 이어하기 */
  $('btnPlayMenu').addEventListener('click', openPause);
  $('btnPauseResume').addEventListener('click', closePause);
  $('btnPauseExit').addEventListener('click', pauseExit);
  $('btnPauseRestart').addEventListener('click', pauseRestart);
  $('pauseSheet').addEventListener('click', function (e) { if (e.target === $('pauseSheet')) closePause(); });
  $('btnResume').addEventListener('click', resumeRun);
  $('btnChronicle').addEventListener('click', openChronicle);
  $('btnUndo').addEventListener('click', doUndo);
  $('btnRelation').addEventListener('click', openRelation);
  $('btnAdvice').addEventListener('click', openAdvice);
  if ($('btnFriend')) $('btnFriend').addEventListener('click', friendBtnClick);
  $('fpChoices').addEventListener('click', function (e) {
    var b = e.target; while (b && b !== this && !(b.tagName === 'BUTTON')) b = b.parentNode;
    if (!b || b.tagName !== 'BUTTON') return;
    if (!S.cur || S.phase !== 'event' || !(S.cur.extra && S.cur.extra.kind === 'friend')) return;
    onChoose(parseInt(b.getAttribute('data-i'), 10) || 0);
  });
  $('sheetClose').addEventListener('click', function () { $('sheet').classList.add('hidden'); });
  $('sheet').addEventListener('click', function (e) { if (e.target === $('sheet')) $('sheet').classList.add('hidden'); });
  $('btnMemBack').addEventListener('click', function () { renderTitle(); goto('title'); });
  $('btnMemGo').addEventListener('click', function () { S.setup.startAge = 0; S.setup.tier = 'random'; S.setup.goal = null; S.setup.tab = GOAL_TABS[0].id; renderSetup(); goto('birth'); });
  $('cmpModal').addEventListener('click', function (e) { if (e.target === $('cmpModal')) $('cmpModal').classList.add('hidden'); });
  $('confirmModal').addEventListener('click', function (e) { if (e.target === $('confirmModal')) $('confirmModal').classList.add('hidden'); });
  // v10 시네마틱 클립 — 레이어(또는 「건너뛰기」 버튼) 아무 곳이나 탭하면 즉시 닫힘
  if ($('clipLayer')) $('clipLayer').addEventListener('click', function () { hideClip('skip'); });
  document.addEventListener('visibilitychange', function () {
    if (document.hidden) { BGM.pause(); TITLE_VID.pause(); }
    else { BGM.resume(); if (S.screen === 'title') TITLE_VID.play(); }
  });
}
/* ───────── v17: 확인 모달 · 일시정지 메뉴 · 저장 후 나가기 · 이어하기 ─────────
   · 잠깐 멈추고 나가기 → 지금 st와 지금 보고 있는 화면(이벤트·관문·사랑·친구·결과)의 위치를 life2_save_v1에 저장하고 기록부로.
   · 기록부 「이어하기」 → 저장된 st 복원 뒤 같은 화면을 다시 연다(이어하기 스택은 비움).
   · 새 인생 시작 · 사망(성적표) · 처음부터 새 인생 → 저장 삭제. */
var SAVE_KEY = 'life2_save_v1', SAVE_VER = 1;
function openConfirm(title, text, onYes, yesLabel) {
  $('cfTitle').textContent = title;
  $('cfText').textContent = text;
  $('cfYes').textContent = yesLabel || '확인';
  $('confirmModal').classList.remove('hidden');
  var yes = $('cfYes'), no = $('cfNo');
  function close() { $('confirmModal').classList.add('hidden'); yes.onclick = null; no.onclick = null; }
  no.onclick = close;
  yes.onclick = function () { close(); if (onYes) onYes(); };
}
function confirmLeave() {
  openConfirm('기록부로 돌아갈까요?', '진행 중인 이번 생은 사라집니다.', function () { st = null; undoReset(); renderTitle(); goto('title'); }, '돌아가기');
}
function clearSave() { try { localStorage.removeItem(SAVE_KEY); } catch (e) { } }
function loadSavedRun() {
  var sv = store(SAVE_KEY);
  if (!sv || sv.v !== SAVE_VER || !sv.st || !sv.st.id || !sv.st.alive || !sv.ctx) return null;
  return sv;
}
function curSaveCtx() {
  if (!S.cur) return null;
  var ex = S.cur.extra || {}, kind = ex.kind || 'event';
  var c = { kind: kind, phase: S.phase === 'result' ? 'result' : 'event', cap: ex.cap || '' };
  if (kind === 'gate') { c.goal = st.goal; c.gi = ex.gi != null ? ex.gi : st.gateCursor; }
  else if (kind === 'friend') { c.id = ex.rule && ex.rule.id; c.via = ex.via || 'manual'; }
  else if (ex.ev && ex.ev.id) c.id = ex.ev.id;
  return c;
}
function saveRun() {
  if (!st || !st.alive || !S.cur) return false;
  var ctx = curSaveCtx();
  if (!ctx || (!ctx.id && ctx.kind !== 'gate')) return false;
  var mcur = null, sres = null;
  if (S.phase === 'result') {
    var ex = S.cur.extra || {};
    mcur = { scene: S.cur.scene, stamp: S.cur.stamp, stampCls: S.cur.stampCls, title: S.cur.title, text: S.cur.text, choices: [], extra: { kind: ex.kind || 'event', cap: ex.cap || '' } };
    sres = clone(S.result || null);
  }
  var payload = { v: SAVE_VER, at: Date.now(), st: clone(st), ctx: ctx, cur: mcur, result: sres };
  try { localStorage.setItem(SAVE_KEY, JSON.stringify(payload)); return true; } catch (e) { return false; }
}
function reopenSavedEvent(c) {
  if (!c) return false;
  var kind = c.kind || 'event';
  if (kind === 'event') { var ev = EV.filter(function (x) { return x.id === c.id; })[0]; if (!ev) return false; openGeneral(ev); return true; }
  if (kind === 'love') { var lv = LIFE_LOVE.filter(function (x) { return x.id === c.id; })[0]; if (!lv) return false; openLove(lv); return true; }
  if (kind === 'bm') { var sp = null; Object.keys(SPECIAL).forEach(function (k) { var v = SPECIAL[k]; if (!Array.isArray(v) && v && v.id === c.id) sp = v; }); if (!sp) return false; openSpecial(sp, 'bm'); return true; }
  if (kind === 'trans') { var tr = SPECIAL.trans.filter(function (x) { return x.id === c.id; })[0]; if (!tr) return false; openTrans(tr); return true; }
  if (kind === 'friend') { var r = friendRuleById(c.id); if (!r) return false; openFriend(r, c.via || 'manual', true); return true; }
  if (kind === 'gate') { var gs = gatesOf(st, c.goal || st.goal), g = gs[c.gi]; if (!g) return false; st.goal = c.goal || st.goal; st.gateCursor = c.gi; openGate(g); return true; }
  return false;
}
function resumeRun() {
  var sv = loadSavedRun();
  if (!sv) { toast('💾', '이어할 인생이 없어요.'); renderTitle(); return; }
  closePause(); closeFriendPopup(); hideClip('resume');
  st = sv.st; undoReset();
  /* v19: 늘어난 필드(재시도 횟수·전직 경력·성인 트랙)를 구세이브에도 안전하게 채운다 */
  if (st.retryCount == null) st.retryCount = 0; if (!st.careers) st.careers = []; if (st.adultTrack == null) st.adultTrack = 0; if (!st.flags) st.flags = {};
  S.cur = null; S.result = null; S.phase = 'event'; S.faceTag = '';
  goto('play'); renderPlayShell();
  if (sv.ctx.phase === 'result' && sv.result && sv.cur) {
    S.cur = sv.cur; S.phase = 'result'; S.result = sv.result;
    var r = S.result;
    S.faceTag = r.kind === 'gate' ? (r.good ? '성취' : '절망') : r.kind === 'love' ? (r.face || '마음') : r.kind === 'bm' ? '갈림길' : r.kind === 'trans' ? '전환' : '';
    setScene(S.cur.scene);
    $('vpCap').innerHTML = '<b>' + st.age + '세</b>' + ((S.cur.extra && S.cur.extra.cap) || S.cur.title);
    updatePlayMeta(); renderCard();
    return;
  }
  var ok = false;
  try { ok = reopenSavedEvent(sv.ctx); } catch (e) { ok = false; }
  if (!ok) nextStep();
  updatePlayMeta();
}
function openPause() {
  if (!st || S.screen !== 'play') return;
  var g = GOALS[st.goal] || {};
  $('pauseSub').textContent = st.age + '세 · ' + ageBandLabel(st.age) + ' · ' + (g.emoji || '') + ' ' + (g.short || g.name || '') + ' ' + st.goalStage + '/5';
  $('pauseSheet').classList.remove('hidden');
  if (S.clip && !S.clip.done) hideClip('pause');
}
function closePause() { var p = $('pauseSheet'); if (p) p.classList.add('hidden'); }
function pauseIsOpen() { var p = $('pauseSheet'); return !!p && !p.classList.contains('hidden'); }
function pauseExit() {
  if (!st) { closePause(); return; }
  var ok = saveRun();
  closePause();
  st = null; undoReset(); S.cur = null; S.result = null; S.phase = 'event'; S.faceTag = '';
  renderTitle(); goto('title');
  toast(ok ? '💾' : '⚠', ok ? '현재 인생을 저장했어요. 기록부의 「이어하기」로 돌아올 수 있어요.' : '저장하지 못했어요. 기기 저장 공간을 확인해 주세요.');
}
function pauseRestart() {
  closePause();   // 확인 모달이 일시정지 시트에 가려지지 않게 먼저 닫는다
  openConfirm('처음부터 새 인생을 시작할까요?', '지금 살고 있는 이번 생과 저장된 기록은 사라집니다.', function () {
    clearSave(); closePause();
    st = null; undoReset(); S.cur = null; S.result = null; S.phase = 'event'; S.faceTag = '';
    renderTitle(); goto('title');
  }, '새로 태어나기');
}
/* ♪ 소리 버튼 — 켜짐(♪ · 초록 테두리) / 꺼짐(✕ · 붉은 테두리)을 색·모양·읽어주기로 한눈에 구분 */
function paintSoundBtns() {
  ['btnTitleSound', 'btnBirthSound', 'btnPlaySound'].forEach(function (id) {
    var b = $(id); if (!b) return;
    var on = !!meta.sound;
    b.textContent = on ? '♪' : '✕';
    b.classList.toggle('sound-on', on);
    b.classList.toggle('sound-off', !on);
    b.setAttribute('aria-label', on ? '소리 켜짐 — 누르면 끄기' : '소리 꺼짐 — 누르면 켜기');
    b.setAttribute('aria-pressed', on ? 'true' : 'false');
    b.setAttribute('title', on ? '소리 켜짐' : '소리 꺼짐');
  });
  var pms = $('pmSoundState'); if (pms) pms.textContent = meta.sound ? '켜짐 · 누르면 끄기' : '꺼짐 · 누르면 켜기';
}
function toggleSound() {
  meta.sound = !meta.sound; SFX.setMuted(!meta.sound); saveMeta();
  paintSoundBtns();
  if (meta.sound) SFX.ding();
}

/* ───────── 초기화 ───────── */
function init() {
  bind();
  paintSoundBtns();
  renderTitle();
  goto('title');
  // 커버·배경 미리 로드
  ['scene_birth', 'scene_child', 'scene_teen', 'scene_love', 'scene_work', 'scene_fall', 'scene_senior'].forEach(function (k) { var i = new Image(); i.src = 'assets/' + k + '.jpg'; });
  window.__LIFE = {
    sfx: SFX, bgm: BGM, bgmMoodFor: bgmMoodFor, moodOfChoice: moodOfChoice, moodFromEff: moodFromEff, choiceScore: choiceScore,
    /* v16: 직업·트랙 정합성 필터 · 관문 불합격 제목 분기 · 회고록 시련 판정 */
    officeLife: officeLife, eventAllowed: eventAllowed, SELF_JOBS: SELF_JOBS, gateFailTitle: gateFailTitle, gateTitleFor: gateTitleFor,
    momentParts: momentParts, isHardMoment: isHardMoment, memoirBeats: memoirBeats, pickGeneralPool: function (s) { return EV.filter(function (e) { return eventAllowed(s, e.opts); }); },
    get state() { return st; }, get screen() { return S.screen; }, get cur() { return S.cur; }, get phase() { return S.phase; }, get result() { return S.result || (st && st.result); },
    get undoDepth() { return undoStack.length; }, undo: doUndo, undoMax: UNDO_MAX,
    setup: S.setup, meta: meta, EV: EV, GATES: LIFE_GATES, GATES_ADULT: LIFE_GATES_ADULT, FRIEND: LIFE_FRIEND, LOVE: LIFE_LOVE, ADVICE: LIFE_ADVICE, TITLES: TITLES, GOALS: GOALS, TIERS: TIERS, SPECIAL: SPECIAL, STARTS: STARTS, GOAL_KEYS: GOAL_KEYS, GOAL_TABS: GOAL_TABS, ageBand: ageBandLabel, fmtMoney: fmtMoney, gateProbOf: gateProbOf, STATS: { EV: EV.length, GATES: TOTAL_GATES, GATES_ADULT: TOTAL_GATES_ADULT, LOVE: LIFE_LOVE.length, ADVICE: LIFE_ADVICE.length, TITLES: TITLES.length },
    friend: {
      RULES: LIFE_FRIEND.rules || [],
      pick: function () { var r = st ? pickFriendRule(st) : null; return r ? r.id : null; },
      pickRule: function () { return st ? pickFriendRule(st) : null; },
      open: friendBtnClick,
      popupOpen: friendPopupOpen,
      get seen() { return st ? (st.seenFriendAdvice || []).slice() : []; },
      AUTO_MAX: FRIEND_AUTO_MAX, AUTO_GAP: FRIEND_AUTO_GAP
    },
    newLife: function (o) { Object.assign(S.setup, o || {}); if (S.setup.goal === 'press') S.setup.goal = 'pres'; startLife(); },
    skipCut: function () { if (S.hopeSkip) S.hopeSkip(); },
    clip: {
      KEYS: CLIP_KEYS, META: CLIP_META, GOAL: GOAL_CLIP, GATE: GATE_CLIP_GI, EVENTS: EVENT_CLIP, MS: CLIP_MS, DIR: CLIP_DIR,
      show: showClip, hide: hideClip,
      forLove: function (id, idx) { return loveClipFor(LIFE_LOVE.filter(function (x) { return x.id === id; })[0], idx); },
      forGate: clipForGate, forReport: clipForReport, reportHero: reportHeroFor, stillFor: clipStillFor,
      GENDER: CLIP_GENDER, SCENE_GENDER: SCENE_GENDER, scenePath: scenePath,
      get state() { return S.clip; }, get last() { return S.lastClip; }, get fail() { return S.clipFail; }, get reduced() { return clipReduced(); }
    },
    /* v15: 인생 회고록 · 성별 맞춤 삽화 · 동반자 이름 */
    memoir: {
      LETTERS: memoirLetter, PARTNER_LINES: memoirPartnerLine, partnerNameOf: partnerNameOf, partnerNames: PARTNER_NAMES,
      beats: memoirBeats, isHardMoment: isHardMoment, momentParts: momentParts,
      get moments() { return st && st.result ? st.result.moments : null; }, get best() { return st ? st.bestMoment : null; }, get hardest() { return st ? st.hardestMoment : null; }
    },
    /* v17: 일시정지 메뉴 · 저장 후 나가기 · 이어하기 · 경과 햇수 도우미 */
    pauseMenu: { open: openPause, close: closePause, get isOpen() { return pauseIsOpen(); }, save: saveRun, exit: pauseExit, restart: pauseRestart,
      hasSave: function () { return !!loadSavedRun(); }, saved: function () { return loadSavedRun(); }, clear: clearSave, resume: resumeRun },
    korYears: korYears, korNativeNum: korNativeNum, loveFirstAge: loveFirstAge, loveSinceYears: loveSinceYears, loveReunionYears: loveReunionYears,
    /* v18/v19: 생애 현금흐름 · 가족 조건 · 게임기억 flag · 리스크 주사위 */
    FLOW: CAREER_FLOW, SWITCH_NOTE: SWITCH_NOTE, GATE_MAX_RETRY: GATE_MAX_RETRY, GATE_RETRY_CAP: GATE_RETRY_CAP, GATE_PROB_CAP: GATE_PROB_CAP,
    hasSpouse: hasSpouse, hasChild: hasChild, reqOk: reqOk, probLabel: probLabel, riskTip: riskTip, applyLifeIncome: applyLifeIncome, resolveRiskEff: resolveRiskEff,
    riskStats: function () { var tot = 0, rk = 0; EV.forEach(function (e) { e.choices.forEach(function (c) { tot++; if (c.risk) rk++; }); }); return { total: tot, risk: rk, pct: Math.round(rk / tot * 1000) / 10 }; },
    fmtMoneyCompact: fmtMoneyCompact, hasBatchim: hasBatchim,
    pause: function () { try { BGM.pause(); } catch (e) { } TITLE_VID.pause(); },
    resume: function () { try { BGM.resume(); } catch (e) { } if (S.screen === 'title') TITLE_VID.play(); },
    titleVideo: { play: function () { TITLE_VID.play(); }, pause: function () { TITLE_VID.pause(); }, state: function () { return TITLE_VID.state(); } },
    howto: { open: openHowto, close: closeHowto, get open() { return !$('howtoModal').classList.contains('hidden'); } },
    save: function () { try { saveMeta(); if (st && st.alive && S.screen === 'play' && S.cur) saveRun(); } catch (e) { } },   // v17: 앱이 백그라운드로 갈 때도 현재 인생 저장
    back: function () {
      try {
        if (!$('pauseSheet').classList.contains('hidden')) { closePause(); return true; }
        if (!$('howtoModal').classList.contains('hidden')) { closeHowto(); return true; }
        if (!$('sheet').classList.contains('hidden')) { $('sheet').classList.add('hidden'); return true; }
        if (!$('cmpModal').classList.contains('hidden')) { $('cmpModal').classList.add('hidden'); return true; }
        if (!$('confirmModal').classList.contains('hidden')) { $('confirmModal').classList.add('hidden'); return true; }
        if (S.screen === 'play') { if ($('eventCard') && S.phase === 'result' && S.result && S.result.kind === 'gate' && !S.result.good) { return false; } }
        if (S.screen === 'report' || S.screen === 'memory' || S.screen === 'birth') { renderTitle(); goto('title'); return true; }
      } catch (e) { }
      return false;
    },
    debug: {
      setStats: function (o) { if (!st) return; for (var k in o) if (k in st.stats) st.stats[k] = o[k]; updatePlayMeta(); },
      setMoney: function (v) { if (st) { st.money = v; updatePlayMeta(); } },
      failNextGate: function () { S.debugGate = 'fail'; },
      winNextGate: function () { S.debugGate = 'win'; },
      killNow: function () { if (st) { st.deathAge = st.age; if (S.screen === 'play') die(); } },
      fastDeath: function (v) { S.fastDeath = !!v; },
      noRev: function (v) { S.debugNoRev = !!v; },
      openLove: function (id) { var lv = LIFE_LOVE.filter(function (x) { return x.id === id; })[0]; if (lv && st && S.screen === 'play') { S.phase = 'event'; openLove(lv); } },
      openTrans: function (id) { var tr = SPECIAL.trans.filter(function (x) { return x.id === id; })[0]; if (tr && st && S.screen === 'play') { S.phase = 'event'; openTrans(tr); } },
      openFriend: function (id) { var r = friendRuleById(id); if (r && st && S.screen === 'play') { S.phase = 'event'; openFriend(r, 'debug'); } },
      openEvent: function (id) { var ev = EV.filter(function (x) { return x.id === id; })[0]; if (ev && st && S.screen === 'play') { S.phase = 'event'; openGeneral(ev); } },
      openGate: function (goal, gi, adult) { if (!st || S.screen !== 'play') return; var gs = adult ? LIFE_GATES_ADULT[goal] : (st.adultTrack ? (LIFE_GATES_ADULT[goal] || LIFE_GATES[goal]) : LIFE_GATES[goal]); if (!gs || !gs[gi]) return; st.goal = goal; st.goalStage = gi; st.gateCursor = gi; st.retryBonus = 0; st.retryCount = 0; S.phase = 'event'; openGate(gs[gi]); },
      winNextRisk: function () { S.debugRisk = 'win'; },
      loseNextRisk: function () { S.debugRisk = 'lose'; },
      fastDice: function (v) { S.debugFastDice = !!v; },
      openPivot: function () { openPivotSheet(); },
      failPivot: function (k) { failPivot(k); },
      jumpToBm: function () { /* noop */ }
    }
  };
}
if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();

})();
