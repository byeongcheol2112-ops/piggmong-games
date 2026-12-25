<script>
/* ═══════════════════════════════════════════════════════════════
   딱 맞게 정리해! v2 — 폴리오미노 공간 패킹 퍼즐 (단일 HTML, 외부 요청 0)
   ═══════════════════════════════════════════════════════════════ */
'use strict';

/* ─────── 다국어(ko 기본 · en 키 준비) ─────── */
const STRINGS = {
  ko: {
    appTitle:'딱 맞게 정리해!', tagline:'빈틈없이, 딱 맞게.',
    start:'플레이', startSub:'{n}번 · {title}', startSubAll:'12개 스테이지 완주 · 다시 도전',
    selectBtn:'스테이지 선택', homeNote:'진행은 이 기기에만 저장돼요',
    selTitle:'스테이지', selTotal:'★ {n} / {max}', stageWord:'STAGE {n:2}',
    lockedToast:'앞 스테이지를 먼저 완성해요',
    pauseTitle:'일시정지', resume:'계속하기', restart:'처음부터', toSelect:'스테이지 목록',
    soundOn:'소리 켜짐', soundOff:'소리 꺼짐',
    hint:'힌트', hintAd:'광고 보고 힌트 +1', hintGot:'힌트 +1!', adFail:'지금은 광고를 불러올 수 없어요',
    trayLabel:'남은 조각', leftN:'{n}', placedN:'{n} / {m}',
    rotate:'회전', undo:'되돌리기', reset:'초기화',
    undoEmpty:'되돌릴 게 없어요', noSel:'조각을 먼저 고르면 돌려 드려요', noRoom:'여기엔 돌릴 자리가 없어요',
    snapOk:'착!', fitDone:'딱 맞았다!',
    clearTitle:'딱 맞게 정리 완료', clearSub:'빈틈없이 완벽하게 채웠어요',
    allClearTitle:'12칸 모두 정리!', allClearSub:'모든 수납 트레이를 딱 맞게 채웠어요',
    timeLabel:'걸린 시간', movesLabel:'이동', hintUsedLabel:'힌트', scoreLabel:'점수',
    newBest:'새 최고 기록!', nextStage:'다음 스테이지', replay:'한 번 더', toSelectShort:'목록으로',
    secUnit:'{n}초', minUnit:'{m}:{s}',
    pieceWord:'조각', gridWord:'{w}×{h}', blockWord:'칸막이 {n}'
  },
  en: {
    appTitle:'Tidy Up!', tagline:'Every piece, exactly in place.',
    start:'Play', startSub:'Stage {n} · {title}', startSubAll:'All 12 cleared · Play again',
    selectBtn:'Stages', homeNote:'Progress is saved on this device only',
    selTitle:'Stages', selTotal:'★ {n} / {max}', stageWord:'STAGE {n:2}',
    lockedToast:'Clear the previous stage first',
    pauseTitle:'Paused', resume:'Resume', restart:'Restart', toSelect:'Stages',
    soundOn:'Sound on', soundOff:'Sound off',
    hint:'Hint', hintAd:'Watch ad → Hint +1', hintGot:'Hint +1!', adFail:'Ad is not available right now',
    trayLabel:'Pieces left', leftN:'{n}', placedN:'{n} / {m}',
    rotate:'Rotate', undo:'Undo', reset:'Reset',
    undoEmpty:'Nothing to undo', noSel:'Pick a piece to rotate it', noRoom:'No room to rotate here',
    snapOk:'Snap!', fitDone:'Perfect fit!',
    clearTitle:'Perfectly Tidy', clearSub:'Not a single gap left.',
    allClearTitle:'All 12 tidied!', allClearSub:'Every tray filled to the last slot.',
    timeLabel:'Time', movesLabel:'Moves', hintUsedLabel:'Hints', scoreLabel:'Score',
    newBest:'New best!', nextStage:'Next stage', replay:'Play again', toSelectShort:'Back to list',
    secUnit:'{n}s', minUnit:'{m}:{s}',
    pieceWord:'pcs', gridWord:'{w}×{h}', blockWord:'{n} blocks'
  }
};
let LANG = 'ko';
function t(k){ const d = STRINGS[LANG] || STRINGS.ko; return (d[k] !== undefined ? d[k] : (STRINGS.ko[k] !== undefined ? STRINGS.ko[k] : k)); }
function fmt(s, o){ return String(s).replace(/\{(\w+)(?::(\d+))?\}/g, function(m, k, pad){ let v = (o && o[k] !== undefined) ? o[k] : m; if (pad && typeof v === 'number') v = String(v).padStart(Number(pad), '0'); return v; }); }

/* ─────── 스테이지 데이터 (tools/tidy_v2_stages.py 가 검증·주입) ─────── */
const DATA = /*__TIDY_V2_DATA_BEGIN__*/null/*__TIDY_V2_DATA_END__*/;
const SHAPES = DATA.shapes, KINDS = DATA.kinds, STAGES = DATA.stages;
const STAGE_COUNT = STAGES.length;

function normCells(cells){ let mr = 99, mc = 99; for (const [r, c] of cells){ if (r < mr) mr = r; if (c < mc) mc = c; } return cells.map(function(x){ return [x[0] - mr, x[1] - mc]; }).sort(function(a, b){ return a[0] - b[0] || a[1] - b[1]; }); }
function rotCW(cells){ return normCells(cells.map(function(x){ return [x[1], -x[0]]; })); }
const _oriCache = {};
function shapeOri(shape, rot){
  const key = shape + ':' + (rot % 4);
  if (_oriCache[key]) return _oriCache[key];
  let c = normCells(SHAPES[shape].map(function(x){ return x.slice(); }));
  for (let i = 0; i < (rot % 4); i++) c = rotCW(c);
  let w = 0, h = 0; for (const [r, cc] of c){ if (r + 1 > h) h = r + 1; if (cc + 1 > w) w = cc + 1; }
  const o = { cells: c, w: w, h: h };
  _oriCache[key] = o;
  return o;
}
function shapeBase(shape){ return shapeOri(shape, 0); }
function kindName(kind){ const k = KINDS[kind]; return k ? (LANG === 'en' ? k.en : k.ko) : kind; }

/* ─────── 물건 미니어처 아트 (탑다운 · 전부 코드로 그린 SVG) ─────── */
let _uid = 0;
function svgBox(kind, w0, h0, body){
  const p = 'k' + (++_uid) + '_';
  return '<svg viewBox="0 0 ' + (w0 * 100) + ' ' + (h0 * 100) + '" xmlns="http://www.w3.org/2000/svg">' + body(p, w0, h0) + '</svg>';
}
function steelGrad(id, light, dark){ return '<linearGradient id="' + id + '" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="' + light + '"/><stop offset=".45" stop-color="' + dark + '"/><stop offset=".62" stop-color="#e9eef0"/><stop offset="1" stop-color="' + dark + '"/></linearGradient>'; }
function verticalGrad(id, a, b, c){ return '<linearGradient id="' + id + '" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="' + a + '"/><stop offset=".55" stop-color="' + b + '"/><stop offset="1" stop-color="' + c + '"/></linearGradient>'; }
function diagGrad(id, a, b){ return '<linearGradient id="' + id + '" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="' + a + '"/><stop offset="1" stop-color="' + b + '"/></linearGradient>'; }

const ART = {
  /* ── 1칸 (100×100) ── */
  mug: function(p){ return '<defs><radialGradient id="' + p + 'c" cx="40%" cy="34%" r="72%"><stop offset="0" stop-color="#fdf9f0"/><stop offset=".72" stop-color="#e7dcc9"/><stop offset="1" stop-color="#c7b9a2"/></radialGradient><radialGradient id="' + p + 'k" cx="38%" cy="32%" r="76%"><stop offset="0" stop-color="#9a6a44"/><stop offset=".55" stop-color="#60391f"/><stop offset="1" stop-color="#37200f"/></radialGradient></defs>' +
    '<path d="M79 40a22 22 0 0 1 0 28" fill="none" stroke="#d9cdb8" stroke-width="11" stroke-linecap="round"/>' +
    '<circle cx="47" cy="53" r="38" fill="url(#' + p + 'c)"/><circle cx="47" cy="53" r="38" fill="none" stroke="#b9aa92" stroke-width="1.5"/>' +
    '<circle cx="47" cy="53" r="29" fill="url(#' + p + 'k)"/>' +
    '<path d="M28 44a22 22 0 0 1 18-13" fill="none" stroke="#fff" stroke-width="4" stroke-linecap="round" opacity=".32"/>' +
    '<ellipse cx="39" cy="45" rx="10" ry="5" fill="#fff" opacity=".12"/>'; },

  perfume: function(p){ return '<defs>' + diagGrad(p + 'l', '#f6d49a', '#b06f2e') + '</defs>' +
    '<rect x="18" y="24" width="64" height="64" rx="13" fill="#fff" fill-opacity=".28" stroke="#e4dccd" stroke-width="3"/>' +
    '<rect x="25" y="34" width="50" height="47" rx="10" fill="url(#' + p + 'l)"/>' +
    '<rect x="40" y="6" width="20" height="20" rx="4" fill="#c8a15b"/><rect x="35" y="22" width="30" height="8" rx="3" fill="#8d6a2c"/>' +
    '<path d="M29 42l16-9" stroke="#fff" stroke-width="4" stroke-linecap="round" opacity=".55"/>' +
    '<rect x="36" y="50" width="26" height="14" rx="3" fill="#f8f1e2" opacity=".9"/><path d="M40 57h18" stroke="#a58a62" stroke-width="2"/>'; },

  candle: function(p){ return '<defs><radialGradient id="' + p + 'a" cx="46%" cy="40%" r="70%"><stop offset="0" stop-color="#f9e6bb"/><stop offset=".68" stop-color="#e3b978"/><stop offset="1" stop-color="#b17d3e"/></radialGradient></defs>' +
    '<circle cx="50" cy="54" r="41" fill="#efe0c6"/><circle cx="50" cy="54" r="41" fill="none" stroke="#c8b390" stroke-width="2"/>' +
    '<circle cx="50" cy="54" r="34" fill="url(#' + p + 'a)"/><circle cx="50" cy="54" r="23" fill="#fdf5e3"/>' +
    '<circle cx="50" cy="54" r="23" fill="none" stroke="#d8ba8c" stroke-width="2"/>' +
    '<path d="M50 55q-5-9 1-14" stroke="#5b3d28" stroke-width="2.6" fill="none" stroke-linecap="round"/>' +
    '<circle cx="51" cy="40" r="4.5" fill="#ffd27a"/><circle cx="51" cy="40" r="10" fill="#ffd27a" opacity=".22"/>'; },

  succulent: function(p){ let s = '<defs><radialGradient id="' + p + 'g" cx="42%" cy="36%" r="76%"><stop offset="0" stop-color="#b7cda8"/><stop offset="1" stop-color="#4c6e55"/></radialGradient></defs>' +
      '<circle cx="50" cy="52" r="40" fill="#b98763"/><circle cx="50" cy="52" r="33" fill="#7f5a40"/><circle cx="50" cy="52" r="30" fill="#5d4230"/>';
    for (let i = 0; i < 8; i++) s += '<g transform="rotate(' + (i * 45) + ' 50 52)"><ellipse cx="50" cy="31" rx="10" ry="15" fill="url(#' + p + 'g)" stroke="#3d5a44" stroke-width="1.4"/></g>';
    for (let i = 0; i < 6; i++) s += '<g transform="rotate(' + (i * 60 + 20) + ' 50 52)"><ellipse cx="50" cy="42" rx="7.5" ry="11" fill="#9dbb90" stroke="#3d5a44" stroke-width="1.2"/></g>';
    return s + '<circle cx="50" cy="52" r="6" fill="#d3e2c0"/>'; },

  tape: function(p){ return '<circle cx="50" cy="50" r="38" fill="#d6c2a1"/><circle cx="50" cy="50" r="38" fill="none" stroke="#a98c66" stroke-width="2"/>' +
    '<circle cx="50" cy="50" r="30" fill="none" stroke="#c2a982" stroke-width="1.5" stroke-dasharray="3 4"/>' +
    '<circle cx="50" cy="50" r="23" fill="#8a6a48"/><circle cx="50" cy="50" r="20" fill="#c59763"/>' +
    '<path d="M50 12a38 38 0 0 1 33 19" stroke="#f8efdd" stroke-width="3" fill="none" opacity=".65"/>'; },

  oil: function(p){ return '<defs>' + diagGrad(p + 'b', '#5c6a45', '#2c3624') + '</defs>' +
    '<circle cx="50" cy="57" r="35" fill="#2a3222"/><circle cx="50" cy="57" r="30" fill="url(#' + p + 'b)"/>' +
    '<rect x="40" y="14" width="20" height="18" rx="5" fill="#8a5a34"/><rect x="36" y="28" width="28" height="9" rx="3" fill="#5d3b22"/>' +
    '<rect x="33" y="46" width="34" height="24" rx="4" fill="#efe2c9"/><path d="M38 53h24M38 59h18M38 65h12" stroke="#a58a62" stroke-width="2"/>' +
    '<path d="M28 42a32 32 0 0 1 13-11" fill="none" stroke="#fff" stroke-width="4" stroke-linecap="round" opacity=".3"/>'; },

  lens: function(p){ return '<defs><radialGradient id="' + p + 'l" cx="38%" cy="34%" r="72%"><stop offset="0" stop-color="#8db4d4"/><stop offset=".45" stop-color="#3a5876"/><stop offset="1" stop-color="#161c26"/></radialGradient></defs>' +
    '<circle cx="50" cy="50" r="41" fill="#22252a"/><circle cx="50" cy="50" r="35" fill="#34383e"/><circle cx="50" cy="50" r="35" fill="none" stroke="#15171a" stroke-width="3"/>' +
    '<circle cx="50" cy="50" r="25" fill="none" stroke="#c8a15b" stroke-width="2" opacity=".7"/>' +
    '<circle cx="50" cy="50" r="21" fill="url(#' + p + 'l)"/>' +
    '<path d="M37 41a18 18 0 0 1 13-9" fill="none" stroke="#d8ecf6" stroke-width="3" stroke-linecap="round" opacity=".7"/>' +
    '<circle cx="60" cy="61" r="4" fill="#8fb9d6" opacity=".55"/>'; },

  /* ── 1×2 (200×100) ── */
  diary: function(p){ return '<defs>' + diagGrad(p + 'l', '#a26d4a', '#6a4229') + '</defs>' +
    '<rect x="10" y="10" width="182" height="80" rx="12" fill="url(#' + p + 'l)"/><rect x="10" y="10" width="182" height="80" rx="12" fill="none" stroke="#48291a" stroke-width="2"/>' +
    '<rect x="26" y="22" width="94" height="56" rx="5" fill="none" stroke="#e6c98c" stroke-width="1.6" opacity=".55"/>' +
    '<rect x="154" y="10" width="11" height="80" fill="#38200f" opacity=".75"/>' +
    '<rect x="176" y="30" width="7" height="40" rx="3.5" fill="#c8a15b"/>' +
    '<path d="M126 90h12v9l-6-3.5-6 3.5z" fill="#be5f3c"/>' +
    '<path d="M22 18v64" stroke="#fff" stroke-width="2" opacity=".16" stroke-linecap="round"/>'; },

  wallet: function(p){ return '<defs>' + diagGrad(p + 'l', '#96593a', '#5a3320') + '</defs>' +
    '<rect x="8" y="14" width="184" height="72" rx="13" fill="url(#' + p + 'l)"/><rect x="8" y="14" width="184" height="72" rx="13" fill="none" stroke="#3d2214" stroke-width="2"/>' +
    '<rect x="17" y="23" width="166" height="54" rx="9" fill="none" stroke="#f0d9b0" stroke-width="1.6" stroke-dasharray="5 5" opacity=".65"/>' +
    '<line x1="118" y1="14" x2="118" y2="86" stroke="#3d2214" stroke-width="2" opacity=".55"/>' +
    '<rect x="168" y="36" width="20" height="28" rx="5" fill="#c8a15b"/><circle cx="178" cy="50" r="3.5" fill="#6d4f20"/>' +
    '<path d="M26 22l22-0" stroke="#fff" opacity=".2" stroke-width="2" stroke-linecap="round"/>'; },

  glasses: function(p){ return '<defs>' + verticalGrad(p + 'l', '#3d6250', '#2a4638', '#1e3128') + '</defs>' +
    '<rect x="10" y="16" width="180" height="70" rx="35" fill="url(#' + p + 'l)"/><rect x="10" y="16" width="180" height="70" rx="35" fill="none" stroke="#152420" stroke-width="2"/>' +
    '<path d="M28 32h144" stroke="#7b9a86" stroke-width="3.5" stroke-linecap="round"/><path d="M28 32h144" stroke="#1a2c24" stroke-width="1.4" stroke-dasharray="3 4"/>' +
    '<ellipse cx="70" cy="46" rx="30" ry="7" fill="#fff" opacity=".1"/>' +
    '<circle cx="173" cy="64" r="7" fill="none" stroke="#c8a15b" stroke-width="3"/>'; },

  brush: function(p){ let s = '<defs>' + verticalGrad(p + 'h', '#a46e42', '#7a4d2c', '#5b381f') + verticalGrad(p + 'b', '#e8d2ae', '#b99a6c', '#8a6e48') + '</defs>';
    s += '<rect x="8" y="40" width="96" height="20" rx="10" fill="url(#' + p + 'h)"/><rect x="20" y="43" width="60" height="4" rx="2" fill="#fff" opacity=".22"/>';
    s += '<rect x="100" y="31" width="28" height="38" rx="5" fill="#c8a15b"/><rect x="100" y="31" width="28" height="38" rx="5" fill="none" stroke="#8d6a2c" stroke-width="2"/><path d="M106 34v32M114 34v32M122 34v32" stroke="#8d6a2c" stroke-width="1.4" opacity=".6"/>';
    s += '<path d="M128 28h48c12 0 20 10 20 22s-8 22-20 22h-48z" fill="url(#' + p + 'b)"/>';
    for (let i = 0; i < 7; i++) s += '<path d="M' + (136 + i * 8) + ' 30v40" stroke="#6e5434" stroke-width="1.3" opacity=".45"/>';
    s += '<path d="M182 32c8 3 13 9 13 18s-5 15-13 18" fill="none" stroke="#5f472a" stroke-width="2" opacity=".6"/>';
    return s; },

  tumbler: function(p){ return '<defs>' + steelGrad(p + 's', '#dfe4e7', '#8d969c') + '</defs>' +
    '<rect x="8" y="16" width="184" height="68" rx="18" fill="url(#' + p + 's)"/><rect x="8" y="16" width="184" height="68" rx="18" fill="none" stroke="#6c757b" stroke-width="2"/>' +
    '<rect x="150" y="16" width="42" height="68" rx="18" fill="#343f45"/><rect x="150" y="16" width="42" height="68" rx="18" fill="none" stroke="#1e2629" stroke-width="2"/>' +
    '<circle cx="176" cy="36" r="8" fill="#161c1f"/><rect x="30" y="24" width="10" height="52" rx="5" fill="#fff" opacity=".35"/>' +
    '<rect x="8" y="76" width="184" height="8" rx="4" fill="#2a3236" opacity=".45"/>'; },

  wine: function(p){ return '<defs>' + verticalGrad(p + 'b', '#3e5c43', '#263f2c', '#16281c') + '</defs>' +
    '<path d="M36 30h118a26 20 0 0 1 0 40H36a20 20 0 0 1 0-40z" fill="url(#' + p + 'b)"/>' +
    '<rect x="8" y="40" width="34" height="20" rx="3" fill="#1d2c1f"/><rect x="2" y="37" width="12" height="26" rx="3" fill="#c8a15b"/>' +
    '<rect x="74" y="38" width="58" height="26" rx="3" fill="#efe2c9"/><path d="M80 46h46M80 52h34M80 58h24" stroke="#9d8664" stroke-width="1.8"/>' +
    '<path d="M44 36h100" stroke="#fff" stroke-width="3" opacity=".16" stroke-linecap="round"/>'; },

  phone: function(p){ return '<defs>' + diagGrad(p + 'l', '#254236', '#0f1a20') + '</defs>' +
    '<rect x="12" y="10" width="176" height="80" rx="17" fill="#15171b"/><rect x="12" y="10" width="176" height="80" rx="17" fill="none" stroke="#000" stroke-width="1.5"/>' +
    '<rect x="19" y="17" width="162" height="66" rx="11" fill="url(#' + p + 'l)"/>' +
    '<rect x="29" y="23" width="34" height="26" rx="7" fill="#0c0e11"/><circle cx="38" cy="32" r="6" fill="#2c3440"/><circle cx="54" cy="40" r="6" fill="#2c3440"/>' +
    '<path d="M112 22l34 52" stroke="#fff" opacity=".08" stroke-width="14"/><rect x="26" y="60" width="52" height="6" rx="3" fill="#fff" opacity=".22"/><rect x="26" y="70" width="34" height="6" rx="3" fill="#fff" opacity=".14"/>'; },

  chocolate: function(p){ let s = '<defs>' + diagGrad(p + 'l', '#8e5d36', '#5a371f') + '</defs><rect x="10" y="12" width="180" height="76" rx="8" fill="#3f2715"/>';
    for (let r = 0; r < 2; r++) for (let c = 0; c < 5; c++){ const x = 48 + c * 28, y = 17 + r * 33; s += '<rect x="' + x + '" y="' + y + '" width="24" height="29" rx="4" fill="url(#' + p + 'l)" stroke="#3f2513" stroke-width="1.6"/><path d="M' + (x + 3) + ' ' + (y + 3) + 'h18" stroke="#fff" opacity=".18" stroke-width="2" stroke-linecap="round"/>'; }
    s += '<rect x="10" y="12" width="34" height="76" rx="6" fill="#efe2c9"/><path d="M16 20v60M24 20v60M32 20v60" stroke="#c8b28d" stroke-width="2"/><path d="M44 12v76" stroke="#2b1a0d" stroke-width="2"/>';
    return s; },

  /* ── 1×3 (300×100) ── */
  book: function(p){ return '<defs>' + verticalGrad(p + 'l', '#3b6050', '#2b4a3c', '#1f352b') + '</defs>' +
    '<rect x="10" y="10" width="268" height="80" rx="8" fill="url(#' + p + 'l)"/><rect x="10" y="10" width="268" height="80" rx="8" fill="none" stroke="#14261e" stroke-width="2"/>' +
    '<rect x="278" y="14" width="16" height="72" rx="3" fill="#f3ead6"/><path d="M282 20v60M287 20v60" stroke="#cbbd9f" stroke-width="1.6"/>' +
    '<rect x="38" y="26" width="160" height="15" rx="3" fill="#e6c98c" opacity=".92"/><rect x="38" y="50" width="96" height="7" rx="3" fill="#e6c98c" opacity=".5"/><rect x="38" y="64" width="60" height="6" rx="3" fill="#e6c98c" opacity=".3"/>' +
    '<line x1="30" y1="10" x2="30" y2="90" stroke="#16281f" stroke-width="4"/><path d="M196 90h12v9l-6-3.5-6 3.5z" fill="#be5f3c"/>'; },

  ruler: function(p){ let s = '<defs>' + verticalGrad(p + 'l', '#e3c48f', '#c99b68', '#a97b4c') + '</defs><rect x="8" y="26" width="284" height="48" rx="7" fill="url(#' + p + 'l)"/><rect x="8" y="26" width="284" height="48" rx="7" fill="none" stroke="#7c5a36" stroke-width="2"/><circle cx="21" cy="50" r="5" fill="#6b4f22"/>';
    for (let i = 0; i < 26; i++){ const x = 34 + i * 10; const long = i % 5 === 0; s += '<path d="M' + x + ' 70v' + (long ? -18 : -10) + '" stroke="#5d4122" stroke-width="' + (long ? 2.2 : 1.5) + '" stroke-linecap="round"/>'; }
    s += '<path d="M36 34h240" stroke="#fff" stroke-width="2" opacity=".3" stroke-linecap="round"/>';
    return s; },

  keyboard: function(p){ let s = '<defs>' + verticalGrad(p + 'l', '#3a3d43', '#282a2f', '#1a1b1f') + '</defs><rect x="8" y="12" width="284" height="76" rx="12" fill="url(#' + p + 'l)"/><rect x="8" y="12" width="284" height="76" rx="12" fill="none" stroke="#0f1012" stroke-width="2"/>';
    for (let r = 0; r < 3; r++){ for (let c = 0; c < 11; c++){ if (r === 2 && c > 2 && c < 8) continue; const x = 18 + c * 24.6, y = 19 + r * 19; const accent = (r === 0 && c === 0); s += '<rect x="' + x + '" y="' + y + '" width="21" height="15" rx="3" fill="' + (accent ? '#be5f3c' : '#51565e') + '" stroke="#17181b" stroke-width="1.2"/><path d="M' + (x + 3) + ' ' + (y + 3) + 'h15" stroke="#fff" opacity=".18" stroke-width="1.6" stroke-linecap="round"/>'; } }
    s += '<rect x="18" y="57" width="60" height="15" rx="3" fill="#51565e" stroke="#17181b" stroke-width="1.2"/><rect x="200" y="57" width="84" height="15" rx="3" fill="#51565e" stroke="#17181b" stroke-width="1.2"/>';
    return s; },

  screwdriver: function(p){ return '<defs>' + verticalGrad(p + 'h', '#cf7550', '#a84e2f', '#7c371f') + steelGrad(p + 's', '#dfe4e7', '#8d969c') + '</defs>' +
    '<rect x="6" y="30" width="112" height="42" rx="15" fill="url(#' + p + 'h)"/><rect x="30" y="30" width="8" height="42" fill="#2b2118" opacity=".55"/><rect x="62" y="30" width="8" height="42" fill="#2b2118" opacity=".55"/><path d="M16 37h86" stroke="#fff" opacity=".25" stroke-width="3" stroke-linecap="round"/>' +
    '<rect x="118" y="43" width="136" height="16" rx="5" fill="url(#' + p + 's)"/><rect x="118" y="43" width="136" height="16" rx="5" fill="none" stroke="#6c757b" stroke-width="1.5"/>' +
    '<path d="M252 43h22l16 8-16 8h-22z" fill="#9aa2a7"/><path d="M262 48v6M268 48v6" stroke="#5b6367" stroke-width="1.5"/>' +
    '<rect x="132" y="47" width="70" height="3" rx="1.5" fill="#fff" opacity=".4"/>'; },

  umbrella_fold: function(p){ return '<defs>' + verticalGrad(p + 'l', '#56788c', '#3a5668', '#263d4c') + '</defs>' +
    '<rect x="26" y="24" width="228" height="52" rx="24" fill="url(#' + p + 'l)"/><rect x="26" y="24" width="228" height="52" rx="24" fill="none" stroke="#1b2c37" stroke-width="2"/>' +
    '<path d="M70 30v40M100 28v44M130 27v46M160 28v44M190 28v44M220 30v40" stroke="#16252e" stroke-width="2" opacity=".5"/>' +
    '<rect x="18" y="34" width="22" height="32" rx="10" fill="#c8a15b"/><rect x="246" y="44" width="30" height="12" rx="6" fill="#b9c0c4"/>' +
    '<rect x="150" y="24" width="14" height="52" rx="4" fill="#2f4c3e"/><path d="M44 32h190" stroke="#fff" opacity=".22" stroke-width="2.5" stroke-linecap="round"/>'; },

  /* ── 1×4 (400×100) ── */
  mat: function(p){ return '<defs>' + verticalGrad(p + 'l', '#9db094', '#7d9179', '#5d7159') + '</defs>' +
    '<rect x="26" y="20" width="362" height="60" rx="30" fill="url(#' + p + 'l)"/><rect x="26" y="20" width="362" height="60" rx="30" fill="none" stroke="#465943" stroke-width="2"/>' +
    '<ellipse cx="38" cy="50" rx="24" ry="30" fill="#e9dcc6"/><ellipse cx="38" cy="50" rx="24" ry="30" fill="none" stroke="#b9a888" stroke-width="2"/>' +
    '<ellipse cx="38" cy="50" rx="16" ry="20" fill="none" stroke="#b9a888" stroke-width="2"/><ellipse cx="38" cy="50" rx="8" ry="10" fill="none" stroke="#b9a888" stroke-width="2"/><circle cx="38" cy="50" r="3" fill="#8a7455"/>' +
    '<rect x="196" y="20" width="18" height="60" fill="#5b3e2c"/><rect x="196" y="20" width="18" height="60" fill="none" stroke="#33200f" stroke-width="2"/>' +
    '<path d="M70 28h110" stroke="#fff" opacity=".2" stroke-width="3" stroke-linecap="round"/>'; },

  /* ── 2×2 (200×200) ── */
  laptop: function(p){ let s = '<defs>' + verticalGrad(p + 'd', '#c3c9ce', '#9ba2a8', '#7d858b') + diagGrad(p + 'g', '#31474f', '#0e1418') + '</defs>' +
      '<rect x="8" y="8" width="184" height="184" rx="16" fill="url(#' + p + 'd)"/><rect x="8" y="8" width="184" height="184" rx="16" fill="none" stroke="#6a7278" stroke-width="2"/>' +
      '<rect x="22" y="18" width="156" height="82" rx="7" fill="#11161b"/><rect x="26" y="22" width="148" height="74" rx="5" fill="url(#' + p + 'g)"/>' +
      '<path d="M40 26l56 64" stroke="#fff" opacity=".08" stroke-width="16"/><rect x="22" y="100" width="156" height="6" rx="3" fill="#6d757b"/>';
    for (let r = 0; r < 4; r++){ for (let c = 0; c < 10; c++){ const x = 26 + c * 15.1, y = 112 + r * 12.6; if (r === 3 && c > 2 && c < 7) continue; s += '<rect x="' + x + '" y="' + y + '" width="12.8" height="10.2" rx="2" fill="#4c5258" stroke="#2c3236" stroke-width="0.8"/>'; } }
    s += '<rect x="26" y="162.6" width="42" height="10.2" rx="2" fill="#4c5258"/><rect x="129" y="162.6" width="42" height="10.2" rx="2" fill="#4c5258"/>' +
      '<rect x="66" y="163" width="0" height="0"/><rect x="66" y="163" width="68" height="0"/><rect x="64" y="164" width="72" height="20" rx="4" fill="#b4bcc2" stroke="#8a9298" stroke-width="1.4"/>';
    return s; },

  camera: function(p){ return '<defs><radialGradient id="' + p + 'l" cx="38%" cy="34%" r="72%"><stop offset="0" stop-color="#8fb7d6"/><stop offset=".5" stop-color="#33465c"/><stop offset="1" stop-color="#12161d"/></radialGradient></defs>' +
    '<rect x="30" y="18" width="46" height="18" rx="6" fill="#2b2d31"/>' +
    '<rect x="10" y="32" width="180" height="138" rx="20" fill="#2a2c30"/><rect x="10" y="32" width="180" height="138" rx="20" fill="none" stroke="#121315" stroke-width="2"/>' +
    '<rect x="10" y="32" width="44" height="138" rx="20" fill="#393c41"/><path d="M18 44v112" stroke="#fff" opacity=".14" stroke-width="2.5"/>' +
    '<circle cx="108" cy="101" r="55" fill="#17191c"/><circle cx="108" cy="101" r="46" fill="#30343a"/><circle cx="108" cy="101" r="46" fill="none" stroke="#c8a15b" stroke-width="2" opacity=".6"/>' +
    '<circle cx="108" cy="101" r="31" fill="url(#' + p + 'l)"/><path d="M88 90a24 24 0 0 1 18-12" fill="none" stroke="#dbedf8" stroke-width="3.5" stroke-linecap="round" opacity=".7"/>' +
    '<circle cx="120" cy="114" r="5" fill="#93bcd8" opacity=".55"/>' +
    '<rect x="150" y="42" width="30" height="14" rx="7" fill="#c8a15b"/><circle cx="168" cy="88" r="13" fill="#3a3e44" stroke="#c8a15b" stroke-width="2.2"/><circle cx="168" cy="88" r="4" fill="#c8a15b"/>' +
    '<circle cx="36" cy="160" r="4" fill="#be5f3c"/>'; },

  pot: function(p){ return '<defs>' + steelGrad(p + 's', '#e6eaec', '#8e989e') + '<radialGradient id="' + p + 'g" cx="40%" cy="34%" r="72%"><stop offset="0" stop-color="#dce8ea"/><stop offset=".6" stop-color="#93a7ad"/><stop offset="1" stop-color="#5d7076"/></radialGradient></defs>' +
    '<rect x="2" y="86" width="30" height="28" rx="10" fill="#2a2d31"/><rect x="168" y="86" width="30" height="28" rx="10" fill="#2a2d31"/>' +
    '<circle cx="100" cy="100" r="84" fill="url(#' + p + 's)"/><circle cx="100" cy="100" r="84" fill="none" stroke="#5d676c" stroke-width="2"/>' +
    '<circle cx="100" cy="100" r="71" fill="#48525a"/><circle cx="100" cy="100" r="62" fill="url(#' + p + 'g)"/>' +
    '<path d="M62 78a52 52 0 0 1 30-24" fill="none" stroke="#fff" stroke-width="5" stroke-linecap="round" opacity=".35"/>' +
    '<circle cx="100" cy="100" r="17" fill="#3b2a1b"/><circle cx="100" cy="100" r="11" fill="#c8a15b"/><circle cx="96" cy="96" r="3.5" fill="#fff" opacity=".45"/>'; },

  knit: function(p){ let s = '<defs>' + verticalGrad(p + 'l', '#e2d6c0', '#cdbfa3', '#ab9c7e') + '</defs><rect x="10" y="10" width="180" height="180" rx="18" fill="url(#' + p + 'l)"/><rect x="10" y="10" width="180" height="180" rx="18" fill="none" stroke="#8a7b5d" stroke-width="2"/>';
    for (let c = 0; c < 6; c++){ const x = 26 + c * 26; s += '<rect x="' + x + '" y="18" width="18" height="164" rx="9" fill="#b9a989" opacity=".75"/><rect x="' + (x + 3) + '" y="22" width="4" height="156" rx="2" fill="#fff" opacity=".25"/>'; }
    s += '<path d="M18 100h164" stroke="#7a6a4d" stroke-width="3" opacity=".45"/><path d="M18 104h164" stroke="#fff" stroke-width="2" opacity=".25"/>' +
      '<path d="M100 10v180" stroke="#8a7b5d" stroke-width="2" opacity=".3"/>' +
      '<path d="M60 40c10 8 10 20 0 28M140 40c-10 8-10 20 0 28M60 120c10 8 10 20 0 28M140 120c-10 8-10 20 0 28" fill="none" stroke="#8a7b5d" stroke-width="2.2" opacity=".5"/>';
    return s; },

  plant: function(p){ let s = '<defs><radialGradient id="' + p + 'p" cx="40%" cy="34%" r="72%"><stop offset="0" stop-color="#d59a72"/><stop offset=".7" stop-color="#b5744f"/><stop offset="1" stop-color="#8c5537"/></radialGradient><radialGradient id="' + p + 'l" cx="40%" cy="34%" r="80%"><stop offset="0" stop-color="#6f9a72"/><stop offset="1" stop-color="#2f5a41"/></radialGradient></defs>';
    s += '<circle cx="100" cy="100" r="88" fill="url(#' + p + 'p)"/><circle cx="100" cy="100" r="88" fill="none" stroke="#7c4a30" stroke-width="2"/><circle cx="100" cy="100" r="74" fill="#463123"/>';
    const leaves = [[100, 52, 0], [150, 70, 44], [162, 112, 92], [138, 152, 142], [96, 164, 188], [56, 140, 232], [44, 96, 276], [72, 62, 318]];
    for (const [cx, cy, a] of leaves) s += '<g transform="rotate(' + a + ' 100 100)"><path d="M100 100C78 86 70 60 100 30c30 30 22 56 0 70z" fill="url(#' + p + 'l)" stroke="#234530" stroke-width="2" transform="translate(' + (cx - 100) + ' ' + (cy - 100) + ')"/></g>';
    s += '<circle cx="100" cy="100" r="9" fill="#234530"/>';
    return s; },

  book_open: function(p){ return '<defs>' + verticalGrad(p + 'l', '#4d7561', '#2f4c3e', '#21382d') + '</defs>' +
    '<rect x="6" y="22" width="188" height="156" rx="10" fill="url(#' + p + 'l)"/><rect x="6" y="22" width="188" height="156" rx="10" fill="none" stroke="#16271f" stroke-width="2"/>' +
    '<path d="M16 30h82v140h-82z" fill="#f4ecda"/><path d="M102 30h82v140h-82z" fill="#efe6d1"/>' +
    '<path d="M92 30h16v140h-16z" fill="#c9bda2" opacity=".6"/>' +
    '<path d="M26 46h56M26 58h62M26 70h48M26 82h58M26 94h50M26 106h60M26 118h44M26 130h56" stroke="#b7a88b" stroke-width="2.2" stroke-linecap="round"/>' +
    '<path d="M114 46h56M114 58h48M114 70h60M114 82h50M114 94h56M114 106h42M114 118h58M114 130h46" stroke="#b7a88b" stroke-width="2.2" stroke-linecap="round"/>' +
    '<path d="M104 170v22l8-6 8 6v-22z" fill="#be5f3c"/>' +
    '<path d="M100 30v140" stroke="#8d7f65" stroke-width="1.4" opacity=".7"/>'; },

  tablet: function(p){ return '<defs>' + diagGrad(p + 'l', '#3a5b4c', '#101a1f') + '</defs>' +
    '<rect x="16" y="8" width="168" height="184" rx="20" fill="#141619"/><rect x="16" y="8" width="168" height="184" rx="20" fill="none" stroke="#000" stroke-width="1.5"/>' +
    '<rect x="24" y="18" width="152" height="164" rx="13" fill="url(#' + p + 'l)"/>' +
    '<path d="M62 26l72 130" stroke="#fff" opacity=".07" stroke-width="26"/><circle cx="100" cy="22" r="2.4" fill="#3a4048"/>' +
    '<rect x="44" y="60" width="70" height="10" rx="5" fill="#fff" opacity=".25"/><rect x="44" y="80" width="46" height="10" rx="5" fill="#fff" opacity=".16"/><rect x="44" y="100" width="56" height="10" rx="5" fill="#fff" opacity=".12"/>' +
    '<rect x="44" y="128" width="112" height="44" rx="8" fill="#fff" opacity=".08"/>'; },

  /* ── 2×3 (300×200) ── */
  blanket: function(p){ let s = '<defs>' + verticalGrad(p + 'l', '#c97a5c', '#b25e44', '#8d4530') + '</defs><rect x="8" y="8" width="284" height="184" rx="20" fill="url(#' + p + 'l)"/><rect x="8" y="8" width="284" height="184" rx="20" fill="none" stroke="#6d3221" stroke-width="2"/>';
    for (let i = 0; i < 9; i++) s += '<path d="M' + (52 + i * 30) + ' 8l-30 184" stroke="#6d3221" stroke-width="1.6" opacity=".25"/><path d="M' + (52 + i * 30) + ' 8l30 184" stroke="#6d3221" stroke-width="1.6" opacity=".25"/>';
    for (let r = 0; r < 5; r++) for (let c = 0; c < 7; c++) s += '<circle cx="' + (40 + c * 36) + '" cy="' + (28 + r * 36) + '" r="2.4" fill="#f3dcc4" opacity=".65"/>';
    s += '<rect x="8" y="8" width="46" height="184" rx="20" fill="#d38d71" opacity=".85"/><path d="M54 8v184" stroke="#6d3221" stroke-width="3" opacity=".55"/><path d="M20 26v148" stroke="#fff" stroke-width="2.5" opacity=".25" stroke-linecap="round"/>';
    return s; },

  sketchbook: function(p){ let s = '<defs>' + verticalGrad(p + 'l', '#4b372a', '#33241a', '#241810') + '</defs><rect x="6" y="10" width="288" height="180" rx="10" fill="url(#' + p + 'l)"/><rect x="6" y="10" width="288" height="180" rx="10" fill="none" stroke="#1a110b" stroke-width="2"/>';
    s += '<rect x="16" y="18" width="132" height="164" rx="4" fill="#f6efdf"/><rect x="152" y="18" width="132" height="164" rx="4" fill="#f1e8d4"/>';
    for (let i = 0; i < 12; i++) s += '<circle cx="150" cy="' + (26 + i * 13.6) + '" r="3.2" fill="#b9a98c"/><circle cx="150" cy="' + (26 + i * 13.6) + '" r="1.4" fill="#7d6c50"/>';
    s += '<path d="M36 150c22-42 48-58 92-52" fill="none" stroke="#6f5a44" stroke-width="2.6" stroke-linecap="round"/><path d="M44 118c18-14 40-18 62-12" fill="none" stroke="#6f5a44" stroke-width="2" stroke-linecap="round" opacity=".7"/>' +
      '<path d="M176 60h82M176 82h60M176 104h74M176 126h52" stroke="#a89a80" stroke-width="2.4" stroke-linecap="round"/>' +
      '<path d="M180 150l18 18M198 150l-18 18" stroke="#be5f3c" stroke-width="2.4" stroke-linecap="round"/>';
    return s; },

  pillow: function(p){ return '<defs>' + verticalGrad(p + 'l', '#e8e2d0', '#cfd6c2', '#a9b59d') + '</defs>' +
    '<rect x="10" y="12" width="280" height="176" rx="44" fill="url(#' + p + 'l)"/><rect x="10" y="12" width="280" height="176" rx="44" fill="none" stroke="#7f8c76" stroke-width="2"/>' +
    '<rect x="30" y="30" width="240" height="140" rx="32" fill="none" stroke="#8e9c84" stroke-width="2" stroke-dasharray="7 6" opacity=".7"/>' +
    '<circle cx="90" cy="70" r="4" fill="#8e9c84"/><circle cx="150" cy="70" r="4" fill="#8e9c84"/><circle cx="210" cy="70" r="4" fill="#8e9c84"/>' +
    '<circle cx="90" cy="130" r="4" fill="#8e9c84"/><circle cx="150" cy="130" r="4" fill="#8e9c84"/><circle cx="210" cy="130" r="4" fill="#8e9c84"/>' +
    '<path d="M60 50c30-14 60-16 90-12" fill="none" stroke="#fff" stroke-width="3" opacity=".4" stroke-linecap="round"/>'; },

  /* ── L3 (200×200: 좌상·좌하·우하) ── */
  lamp: function(p){ return '<defs>' + verticalGrad(p + 'l', '#47695a', '#2f4c3e', '#1f352b') + '<radialGradient id="' + p + 'g" cx="45%" cy="40%" r="65%"><stop offset="0" stop-color="#fff4d6"/><stop offset=".7" stop-color="#f2d494"/><stop offset="1" stop-color="#d5a758"/></radialGradient></defs>' +
    '<rect x="52" y="82" width="24" height="112" rx="12" fill="url(#' + p + 'l)"/><rect x="16" y="128" width="168" height="26" rx="13" fill="#3a2a1c"/>' +
    '<circle cx="150" cy="141" r="30" fill="#c8a15b"/><circle cx="150" cy="141" r="14" fill="#6d4f20"/>' +
    '<circle cx="52" cy="52" r="44" fill="url(#' + p + 'l)"/><circle cx="52" cy="52" r="33" fill="url(#' + p + 'g)"/><circle cx="52" cy="52" r="14" fill="#fff8e6" opacity=".9"/>' +
    '<path d="M26 42a32 32 0 0 1 16-18" fill="none" stroke="#fff" stroke-width="3" stroke-linecap="round" opacity=".5"/>'; },

  dryer: function(p){ return '<defs>' + verticalGrad(p + 'b', '#5a6068', '#34393f', '#1e2226') + verticalGrad(p + 'n', '#d9dee1', '#9aa3a9', '#6d767c') + '</defs>' +
    '<rect x="14" y="112" width="174" height="64" rx="30" fill="url(#' + p + 'b)"/><rect x="14" y="112" width="174" height="64" rx="30" fill="none" stroke="#101214" stroke-width="2"/>' +
    '<rect x="120" y="116" width="14" height="56" fill="#be5f3c"/><circle cx="168" cy="144" r="14" fill="#262b30" stroke="#fff" stroke-width="1.5" stroke-opacity=".2"/>' +
    '<path d="M22 12h58a10 10 0 0 1 10 10v92h-78z" fill="url(#' + p + 'n)"/><path d="M22 12h58a10 10 0 0 1 10 10v92h-78z" fill="none" stroke="#565e64" stroke-width="2"/>' +
    '<path d="M30 26h46M30 40h46M30 54h46" stroke="#4c545a" stroke-width="3" opacity=".55"/><path d="M18 100h60" stroke="#34393f" stroke-width="6"/>' +
    '<path d="M36 20v84" stroke="#fff" opacity=".3" stroke-width="3" stroke-linecap="round"/>'; },

  charger: function(p){ return '<defs>' + verticalGrad(p + 'b', '#6e4c35', '#4a3122', '#33200f') + diagGrad(p + 's', '#3d6052', '#101a1f') + '</defs>' +
    '<rect x="12" y="128" width="176" height="44" rx="16" fill="url(#' + p + 'b)"/><rect x="12" y="128" width="176" height="44" rx="16" fill="none" stroke="#1e1208" stroke-width="2"/>' +
    '<circle cx="148" cy="150" r="17" fill="none" stroke="#c8a15b" stroke-width="3.5"/><circle cx="148" cy="150" r="5" fill="#c8a15b"/>' +
    '<rect x="34" y="8" width="72" height="116" rx="9" fill="#141619"/><rect x="39" y="14" width="62" height="104" rx="6" fill="url(#' + p + 's)"/>' +
    '<path d="M46 20l34 62" stroke="#fff" opacity=".12" stroke-width="10"/><rect x="52" y="118" width="36" height="14" rx="4" fill="#c8a15b"/>'; },

  /* ── L4 (200×300: 좌상·중·좌하·우하) ── */
  scarf: function(p){ let s = '<defs>' + verticalGrad(p + 'l', '#d88a68', '#b9613f', '#8f4229') + '</defs>';
    s += '<path d="M18 14h74a10 10 0 0 1 10 10v172h66a10 10 0 0 1 10 10v70a10 10 0 0 1-10 10H28a10 10 0 0 1-10-10z" fill="url(#' + p + 'l)"/><path d="M18 14h74a10 10 0 0 1 10 10v172h66a10 10 0 0 1 10 10v70a10 10 0 0 1-10 10H28a10 10 0 0 1-10-10z" fill="none" stroke="#6a2c18" stroke-width="2"/>';
    for (let i = 0; i < 5; i++) s += '<rect x="22" y="' + (34 + i * 34) + '" width="92" height="11" fill="#f0d9b0" opacity=".8"/>';
    for (let i = 0; i < 4; i++) s += '<rect x="' + (116 + i * 24) + '" y="248" width="12" height="44" fill="#f0d9b0" opacity=".8"/>';
    for (let i = 0; i < 7; i++) s += '<path d="M' + (24 + i * 13) + ' 296v14" stroke="#8f4229" stroke-width="3" stroke-linecap="round"/>';
    s += '<path d="M104 30v160" stroke="#fff" opacity=".2" stroke-width="3" stroke-linecap="round"/>';
    return s; },

  towel: function(p){ let s = '<defs>' + verticalGrad(p + 'l', '#f7f1e4', '#e6dcc8', '#cbbda3') + '</defs>';
    s += '<path d="M14 18h80a12 12 0 0 1 12 12v168h62a12 12 0 0 1 12 12v66a12 12 0 0 1-12 12H26a12 12 0 0 1-12-12z" fill="url(#' + p + 'l)"/><path d="M14 18h80a12 12 0 0 1 12 12v168h62a12 12 0 0 1 12 12v66a12 12 0 0 1-12 12H26a12 12 0 0 1-12-12z" fill="none" stroke="#9c8a6c" stroke-width="2"/>';
    s += '<rect x="14" y="46" width="106" height="12" fill="#7d9179" opacity=".85"/><rect x="14" y="66" width="106" height="5" fill="#7d9179" opacity=".55"/><rect x="14" y="256" width="170" height="14" fill="#7d9179" opacity=".85"/><rect x="14" y="280" width="170" height="5" fill="#7d9179" opacity=".55"/>';
    s += '<path d="M30 110h74M30 132h74M30 154h74M30 176h34" stroke="#c2b296" stroke-width="2.4" stroke-linecap="round" opacity=".8"/>';
    s += '<path d="M24 28v60" stroke="#fff" stroke-width="3" opacity=".45" stroke-linecap="round"/>';
    return s; },

  /* ── T4 (300×200: 상단 3칸 + 하단 중앙) ── */
  tshirt: function(p){ return '<defs>' + verticalGrad(p + 'l', '#4c6a58', '#385243', '#263a2f') + '</defs>' +
    '<path d="M16 60L70 18c14 20 46 20 60 0l54 42-30 34-18-14v106c0 6-4 10-10 10H74c-6 0-10-4-10-10V80L46 94z" fill="url(#' + p + 'l)"/>' +
    '<path d="M16 60L70 18c14 20 46 20 60 0l54 42-30 34-18-14v106c0 6-4 10-10 10H74c-6 0-10-4-10-10V80L46 94z" fill="none" stroke="#182720" stroke-width="2"/>' +
    '<path d="M70 18c14 20 46 20 60 0" fill="none" stroke="#e6c98c" stroke-width="3"/>' +
    '<path d="M16 60l18 22M284 60l-18 22" stroke="#fff" stroke-width="2" opacity=".2"/>' +
    '<circle cx="150" cy="60" r="3.5" fill="#e6c98c"/><circle cx="150" cy="76" r="3.5" fill="#e6c98c"/>'; },

  /* ── S4 (300×200: (0,1)(0,2)(1,0)(1,1)) ── */
  cable: function(p){ return '<defs><linearGradient id="' + p + 'l" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#f4efe4"/><stop offset="1" stop-color="#c4b99f"/></linearGradient></defs>' +
    '<path d="M40 160c30-60 70-20 70-70 0-40 50-64 110-56 30 4 44 24 44 44" fill="none" stroke="#2b2118" stroke-width="25" stroke-linecap="round" opacity=".35"/>' +
    '<path d="M40 160c30-60 70-20 70-70 0-40 50-64 110-56 30 4 44 24 44 44" fill="none" stroke="url(#' + p + 'l)" stroke-width="18" stroke-linecap="round"/>' +
    '<path d="M40 160c30-60 70-20 70-70 0-40 50-64 110-56 30 4 44 24 44 44" fill="none" stroke="#fff" stroke-width="2.5" stroke-linecap="round" opacity=".5" stroke-dasharray="10 12"/>' +
    '<rect x="18" y="150" width="42" height="22" rx="8" fill="#c8a15b" transform="rotate(-52 39 161)"/><rect x="238" y="62" width="46" height="24" rx="8" fill="#34393f" transform="rotate(28 261 74)"/>' +
    '<rect x="8" y="150" width="22" height="14" rx="5" fill="#34393f" transform="rotate(-52 39 161)"/>'; },

  /* ── P5 (200×300: (0,0)(0,1)(1,0)(1,1)(2,0)) ── */
  kettle: function(p){ return '<defs>' + steelGrad(p + 's', '#e8ecee', '#8f989e') + '<radialGradient id="' + p + 't" cx="40%" cy="35%" r="72%"><stop offset="0" stop-color="#e08a62"/><stop offset=".7" stop-color="#b95f3c"/><stop offset="1" stop-color="#8a3f24"/></radialGradient></defs>' +
    '<path d="M160 96c34 4 40 44 30 76-6 20-22 32-40 34" fill="none" stroke="#2a2d31" stroke-width="16" stroke-linecap="round"/>' +
    '<circle cx="100" cy="106" r="84" fill="url(#' + p + 't)"/><circle cx="100" cy="106" r="84" fill="none" stroke="#6a2f1a" stroke-width="2"/>' +
    '<circle cx="100" cy="106" r="62" fill="none" stroke="#f0c9b0" stroke-width="2" opacity=".45"/>' +
    '<circle cx="100" cy="106" r="20" fill="#3a2a1c"/><circle cx="100" cy="106" r="12" fill="#c8a15b"/><circle cx="96" cy="102" r="3.5" fill="#fff" opacity=".5"/>' +
    '<path d="M52 84a56 56 0 0 1 32-26" fill="none" stroke="#fff" stroke-width="5" stroke-linecap="round" opacity=".35"/>' +
    '<path d="M40 210c6-28 26-46 46-54l42 68c-22 8-46 22-58 48-8 16-36 4-30-14z" fill="url(#' + p + 's)"/><path d="M40 210c6-28 26-46 46-54l42 68c-22 8-46 22-58 48-8 16-36 4-30-14z" fill="none" stroke="#5d676c" stroke-width="2"/>' +
    '<ellipse cx="76" cy="238" rx="20" ry="9" fill="#2a2d31" transform="rotate(-28 76 238)"/>'; },

  iron: function(p){ return '<defs>' + verticalGrad(p + 'l', '#e7926c', '#c4643d', '#93462a') + steelGrad(p + 's', '#e8ecee', '#8f989e') + '</defs>' +
    '<path d="M14 34c0-12 10-22 22-22h128c16 0 28 12 28 28v136c0 18-14 30-32 30H58c-14 0-24-8-30-20L8 166c-4-8-2-18 0-26z" fill="url(#' + p + 'l)"/>' +
    '<path d="M16 36c0-12 10-22 22-22h128c16 0 28 12 28 28v136c0 18-14 30-32 30H58" fill="none" stroke="#6a2f1a" stroke-width="2"/>' +
    '<path d="M22 180c10 8 24 10 36 6l40 92c-22 8-48 6-66-8-14-10-18-34-16-56z" fill="url(#' + p + 's)"/><path d="M22 180c10 8 24 10 36 6l40 92c-22 8-48 6-66-8-14-10-18-34-16-56z" fill="none" stroke="#5d676c" stroke-width="2"/>' +
    '<rect x="44" y="36" width="110" height="34" rx="14" fill="#f3e2d6" opacity=".55"/><circle cx="150" cy="120" r="22" fill="#2a2d31" stroke="#c8a15b" stroke-width="3"/><circle cx="150" cy="120" r="6" fill="#c8a15b"/>' +
    '<circle cx="70" cy="52" r="4" fill="#2a2d31"/><circle cx="86" cy="52" r="4" fill="#2a2d31"/><circle cx="102" cy="52" r="4" fill="#2a2d31"/>' +
    '<path d="M50 230l8 22M62 232l8 22M74 234l8 22" stroke="#5d676c" stroke-width="2.5" stroke-linecap="round"/>'; },

  /* ── U5 (300×200: (0,0)(0,2)(1,0)(1,1)(1,2)) ── */
  headphones: function(p){ return '<defs>' + verticalGrad(p + 'l', '#4a4e56', '#2d3036', '#1b1d21') + diagGrad(p + 'c', '#d79a76', '#a8633f') + '</defs>' +
    '<path d="M50 118C50 176 100 180 150 180s100-4 100-62" fill="none" stroke="#1f2225" stroke-width="26" stroke-linecap="round"/>' +
    '<path d="M50 118C50 176 100 180 150 180s100-4 100-62" fill="none" stroke="#4a4e56" stroke-width="14" stroke-linecap="round"/>' +
    '<circle cx="50" cy="54" r="42" fill="url(#' + p + 'l)"/><circle cx="50" cy="54" r="42" fill="none" stroke="#111315" stroke-width="2"/><circle cx="50" cy="54" r="30" fill="url(#' + p + 'c)"/><circle cx="50" cy="54" r="29" fill="none" stroke="#6d3d22" stroke-width="2" stroke-dasharray="4 4"/><circle cx="50" cy="54" r="12" fill="#3a2418"/><circle cx="50" cy="54" r="4.5" fill="#c8a15b"/>' +
    '<circle cx="250" cy="54" r="42" fill="url(#' + p + 'l)"/><circle cx="250" cy="54" r="42" fill="none" stroke="#111315" stroke-width="2"/><circle cx="250" cy="54" r="30" fill="url(#' + p + 'c)"/><circle cx="250" cy="54" r="29" fill="none" stroke="#6d3d22" stroke-width="2" stroke-dasharray="4 4"/><circle cx="250" cy="54" r="12" fill="#3a2418"/><circle cx="250" cy="54" r="4.5" fill="#c8a15b"/>' +
    '<path d="M30 36a30 30 0 0 1 16-14" fill="none" stroke="#fff" stroke-width="3" stroke-linecap="round" opacity=".35"/><path d="M230 36a30 30 0 0 1 16-14" fill="none" stroke="#fff" stroke-width="3" stroke-linecap="round" opacity=".35"/>'; }
};

/* 물건 조각 SVG (rot 0 바운딩박스 기준) — ART 에 없으면 단순 라운드 블록 폴백 */
function pieceSvg(kind){
  const k = KINDS[kind]; const sh = k.shape; const b = shapeBase(sh);
  const fn = ART[kind];
  if (fn) return svgBox(kind, b.w, b.h, fn);
  return svgBox(kind, b.w, b.h, function(p){ return '<rect x="8" y="8" width="' + (b.w * 100 - 16) + '" height="' + (b.h * 100 - 16) + '" rx="16" fill="#b9a989" stroke="#7c6a4d" stroke-width="3"/>'; });
}
