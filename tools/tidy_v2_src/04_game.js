/* ─────── 유틸 ─────── */
function $(id){ return document.getElementById(id); }
function clamp(v, a, b){ return Math.max(a, Math.min(b, v)); }
function isBlocked(st, r, c){ for (let i = 0; i < st.blocked.length; i++){ if (st.blocked[i][0] === r && st.blocked[i][1] === c) return true; } return false; }
function esc(s){ return String(s).replace(/[&<>"]/g, function(c){ return ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'})[c]; }); }

const SAVE_KEY = 'tidy_progress_v2';
let progress = { stars:{}, best:{}, unlocked:1, sound:true };
function loadProgress(){
  try{
    const p = JSON.parse(localStorage.getItem(SAVE_KEY) || 'null');
    if (p && typeof p === 'object'){
      progress = {
        stars: (p.stars && typeof p.stars === 'object') ? p.stars : {},
        best: (p.best && typeof p.best === 'object') ? p.best : {},
        unlocked: Math.max(1, Math.min(STAGE_COUNT, Number(p.unlocked) || 1)),
        sound: p.sound !== false
      };
    }
  }catch(e){}
}
function saveProgress(){ try{ localStorage.setItem(SAVE_KEY, JSON.stringify(progress)); }catch(e){} }
loadProgress();
const TOTAL_STARS = STAGE_COUNT * 3;
function stageStars(i){ return Number(progress.stars[i] || 0) || 0; }
function totalStars(){ let n = 0; for (let i = 0; i < STAGE_COUNT; i++) n += stageStars(i); return n; }
function nextStageIndex(){ for (let i = 0; i < STAGE_COUNT; i++) if (!stageStars(i)) return i; return 0; }
function isUnlocked(i){ return i < progress.unlocked; }
function curStage(){ return STAGES[state.stageIdx]; }

/* ─────── 사운드 (Web Audio 합성 · 나무 '탁!' 사운드) ─────── */
const SFX = (function(){
  let ctx = null, master = null, paused = false, muted = !progress.sound;
  function ensure(){
    if (paused) return null;
    try{
      if (!ctx){
        const AC = window.AudioContext || window.webkitAudioContext;
        if (!AC) return null;
        ctx = new AC();
        master = ctx.createGain(); master.gain.value = 0.3; master.connect(ctx.destination);
      }
      if (ctx.state === 'suspended'){ const p = ctx.resume(); if (p && p.catch) p.catch(function(){}); }
      return ctx;
    }catch(e){ return null; }
  }
  function tone(freq, dur, opt){
    opt = opt || {};
    if (muted) return;
    const c = ensure(); if (!c) return;
    try{
      const t0 = c.currentTime + (opt.delay || 0);
      const o = c.createOscillator(), g = c.createGain();
      o.type = opt.type || 'sine';
      o.frequency.setValueAtTime(freq, t0);
      if (opt.to) o.frequency.exponentialRampToValueAtTime(Math.max(30, opt.to), t0 + dur);
      const v = (opt.vol === undefined ? 0.5 : opt.vol);
      g.gain.setValueAtTime(0.0001, t0);
      g.gain.exponentialRampToValueAtTime(v, t0 + 0.008);
      g.gain.exponentialRampToValueAtTime(0.0001, t0 + dur);
      o.connect(g); g.connect(master);
      o.start(t0); o.stop(t0 + dur + 0.04);
    }catch(e){}
  }
  function noise(dur, vol, delay, type, freq, q){
    if (muted) return;
    const c = ensure(); if (!c) return;
    try{
      const t0 = c.currentTime + (delay || 0);
      const len = Math.max(1, Math.floor(c.sampleRate * dur));
      const buf = c.createBuffer(1, len, c.sampleRate);
      const d = buf.getChannelData(0);
      for (let i = 0; i < len; i++) d[i] = (Math.random() * 2 - 1) * Math.pow(1 - i / len, 2.4);
      const s = c.createBufferSource(); s.buffer = buf;
      const f = c.createBiquadFilter(); f.type = type || 'bandpass'; f.frequency.value = freq || 1200;
      if (q !== undefined) f.Q.value = q;
      const g = c.createGain(); g.gain.value = vol;
      s.connect(f); f.connect(g); g.connect(master); s.start(t0);
    }catch(e){}
  }
  return {
    unlock(){ if (!muted) ensure(); },
    setMuted(v){ muted = !!v; },
    isMuted(){ return muted; },
    suspend(){ paused = true; try{ if (ctx && ctx.state === 'running' && ctx.suspend){ const p = ctx.suspend(); if (p && p.catch) p.catch(function(){}); } }catch(e){} },
    resumeAudio(){ paused = false; try{ if (ctx && ctx.state === 'suspended' && ctx.resume){ const p = ctx.resume(); if (p && p.catch) p.catch(function(){}); } }catch(e){} },
    ui(){ tone(560, 0.035, {type:'triangle', vol:0.22}); },
    pick(){ tone(430, 0.03, {type:'triangle', vol:0.26}); noise(0.018, 0.1, 0, 'bandpass', 1300, 1.2); },
    tick(){ tone(540, 0.03, {type:'triangle', vol:0.28}); noise(0.02, 0.12, 0, 'bandpass', 1500, 1.4); },
    snap(strength, combo){
      const k = Math.pow(1.045, Math.min(combo || 1, 10) - 1);
      noise(0.045, 0.34, 0, 'bandpass', 1050 * k, 1.5);
      tone(150 * k, 0.12, {type:'sine', vol:0.55, to:68});
      tone(780 * k, 0.035, {type:'triangle', vol:0.26});
      if (strength >= 2) tone(1050 * k, 0.05, {type:'sine', vol:0.2, delay:0.012});
      if (strength >= 3) noise(0.05, 0.2, 0.03, 'highpass', 2500, 0.7);
    },
    invalid(){ tone(128, 0.12, {type:'sine', vol:0.5, to:78}); noise(0.05, 0.16, 0, 'lowpass', 300, 0.8); },
    undo(){ noise(0.08, 0.14, 0, 'bandpass', 800, 0.9); tone(320, 0.05, {type:'sine', vol:0.18, to:240}); },
    hint(){ tone(988, 0.12, {type:'sine', vol:0.34}); tone(1319, 0.16, {type:'sine', vol:0.3, delay:0.08}); tone(1976, 0.22, {type:'sine', vol:0.16, delay:0.16}); },
    star(i){ const f = [784, 988, 1319][i] || 1319; tone(f, 0.22, {type:'triangle', vol:0.42}); tone(f * 2, 0.24, {type:'sine', vol:0.16, delay:0.02}); },
    clear(){ [392, 523, 659, 784, 1047, 1319].forEach(function(f, i){ tone(f, 0.24, {type:'triangle', vol:0.42, delay:i * 0.08}); }); tone(1568, 0.6, {type:'sine', vol:0.22, delay:0.5}); noise(0.3, 0.08, 0.12, 'highpass', 3500, 0.6); }
  };
})();
function buzz(p){ try{ if (navigator.vibrate) navigator.vibrate(p); }catch(e){} }

/* ─────── 상태 ─────── */
const FRAME = 14;
let cellPx = 48;
let state = {
  screen:'home', stageIdx:0,
  paused:false, modal:null, osPaused:false,
  elapsed:0, tPrev:0, moves:0, combo:0, maxCombo:0,
  hintsLeft:3, hintsUsed:0, sel:null, just:null, par:0,
  drag:null, runId:0, lastCompleteAt:0, undo:[]
};
let runtime = { pieces:[], initialRot:{}, trayUnit:28 };

function getPiece(kind){ for (const p of runtime.pieces) if (p.kind === kind) return p; return null; }

/* ─────── 화면 전환 · 토스트 ─────── */
function showScreen(name){
  state.screen = name;
  $('scHome').classList.toggle('hidden', name !== 'home');
  $('scSelect').classList.toggle('hidden', name !== 'select');
  $('scPlay').classList.toggle('hidden', name !== 'play');
}
let toastT = null;
function toast(msg){
  const el = $('toast'); el.textContent = msg; el.classList.add('show');
  clearTimeout(toastT); toastT = setTimeout(function(){ el.classList.remove('show'); }, 1500);
}
function closeModals(){
  $('mdPause').classList.add('hidden');
  $('mdClear').classList.add('hidden');
  state.modal = null;
}

/* ─────── 홈 · 스테이지 선택 ─────── */
function buildHomeArt(){
  const st = STAGES[0]; const g = 56; const frame = 15;
  const inner = st.W * g, bsz = inner + frame * 2;
  let html = '<div class="mini-board" style="width:' + bsz + 'px;height:' + bsz + 'px;position:relative;margin:0 auto">';
  html += '<div class="tray-inner" style="left:' + frame + 'px;top:' + frame + 'px;width:' + inner + 'px;height:' + inner + 'px"></div>';
  for (let r = 0; r < st.H; r++) for (let c = 0; c < st.W; c++){
    html += '<div class="cell" style="left:' + (frame + c * g + 2) + 'px;top:' + (frame + r * g + 2) + 'px;width:' + (g - 4) + 'px;height:' + (g - 4) + 'px"></div>';
  }
  (st.sol || []).forEach(function(s){
    const shape = KINDS[s.k].shape; const b = shapeBase(shape); const ori = shapeOri(shape, s.rot);
    const cx = frame + (s.c + ori.w / 2) * g, cy = frame + (s.r + ori.h / 2) * g;
    html += '<div class="piece pv" style="left:' + (cx - b.w * g / 2) + 'px;top:' + (cy - b.h * g / 2) + 'px;width:' + (b.w * g) + 'px;height:' + (b.h * g) + 'px;transform:rotate(' + (s.rot * 90) + 'deg)">' + pieceSvg(s.k) + '</div>';
  });
  html += '</div>';
  $('homeArt').innerHTML = html;
}
function renderHome(){
  const idx = nextStageIndex();
  const all = totalStars() >= TOTAL_STARS;
  const st = STAGES[idx];
  $('startSub').textContent = all ? t('startSubAll') : fmt(t('startSub'), {n: st.no, title: LANG === 'en' ? st.en : st.ko});
  $('homeStars').textContent = '★ ' + totalStars() + ' / ' + TOTAL_STARS;
}
function openSelect(){ closeModals(); state.paused = false; showScreen('select'); renderSelect(); }
function showHome(){ closeModals(); state.paused = false; showScreen('home'); renderHome(); }

function miniGrid(st){
  let s = '<svg class="smini" viewBox="0 0 ' + st.W + ' ' + st.H + '" aria-hidden="true">';
  for (let r = 0; r < st.H; r++) for (let c = 0; c < st.W; c++){
    s += '<rect x="' + (c + 0.09) + '" y="' + (r + 0.09) + '" width="0.82" height="0.82" rx="0.16" fill="' + (isBlocked(st, r, c) ? '#5b3e2c' : '#d9b98c') + '"/>';
  }
  return s + '</svg>';
}
function renderSelect(){
  let html = '';
  STAGES.forEach(function(st, i){
    const locked = !isUnlocked(i); const stars = stageStars(i);
    let stg = ''; for (let k = 0; k < 3; k++) stg += (k < stars ? '<b>★</b>' : '★');
    html += '<button class="scard' + (locked ? ' locked' : '') + (stars ? ' cleared' : '') + '" data-stage="' + i + '">' +
      '<span class="sno">' + esc(fmt(t('stageWord'), {n: st.no})) + '</span>' +
      '<span class="stt">' + esc(LANG === 'en' ? st.en : st.ko) + '</span>' +
      '<span class="smeta">' + esc(fmt(t('gridWord'), {w: st.W, h: st.H})) + ' · ' + st.pieces.length + ' ' + esc(t('pieceWord')) + (st.blocked.length ? ' · ' + esc(fmt(t('blockWord'), {n: st.blocked.length})) : '') + '</span>' +
      '<span class="sstars">' + stg + '</span>' + miniGrid(st) +
      (locked ? '<svg class="slock" aria-hidden="true"><use href="#i-lock"/></svg>' : '') +
      '</button>';
  });
  $('selGrid').innerHTML = html;
  $('selStars').textContent = fmt(t('selTotal'), {n: totalStars(), max: TOTAL_STARS});
}

/* ─────── 보드 레이아웃 ─────── */
let cellEls = [];
function ensureTrayInner(){
  let ti = $('trayInner');
  if (!ti){ ti = document.createElement('div'); ti.id = 'trayInner'; ti.className = 'tray-inner'; $('board').insertBefore(ti, $('board').firstChild); }
  return ti;
}
function layoutStage(){
  const st = curStage();
  const area = $('boardArea').getBoundingClientRect();
  const maxW = Math.min(area.width, 440) - 8 - FRAME * 2;
  const maxH = area.height - 4 - FRAME * 2;
  let g = Math.floor(Math.min(maxW / st.W, maxH / st.H));
  g = clamp(g, 26, 78);
  cellPx = g;
  const bw = st.W * g + FRAME * 2, bh = st.H * g + FRAME * 2;
  const board = $('board');
  board.style.width = bw + 'px'; board.style.height = bh + 'px';
  const ti = ensureTrayInner();
  ti.style.left = FRAME + 'px'; ti.style.top = FRAME + 'px'; ti.style.width = (st.W * g) + 'px'; ti.style.height = (st.H * g) + 'px';
  let html = '';
  cellEls = [];
  for (let r = 0; r < st.H; r++){
    cellEls[r] = [];
    for (let c = 0; c < st.W; c++){
      const blocked = isBlocked(st, r, c);
      html += '<div class="cell' + (blocked ? ' block' : '') + '" data-r="' + r + '" data-c="' + c + '" style="left:' + (FRAME + c * g + 2.5) + 'px;top:' + (FRAME + r * g + 2.5) + 'px;width:' + (g - 5) + 'px;height:' + (g - 5) + 'px"></div>';
    }
  }
  $('cellsLayer').innerHTML = html;
  $('cellsLayer').style.cssText = 'position:absolute;inset:0;z-index:1;pointer-events:none';
  $('piecesLayer').style.cssText = 'position:absolute;inset:0;z-index:2;pointer-events:none';
  $('fx').innerHTML = '';
  const nodes = $('cellsLayer').querySelectorAll('.cell');
  for (let i = 0; i < nodes.length; i++){ const el = nodes[i]; cellEls[+el.dataset.r][+el.dataset.c] = el; }
}

function canPlace(kind, row, col, rot){
  const st = curStage(); const p = getPiece(kind); if (!p) return false;
  const ori = shapeOri(p.shape, rot);
  for (const [dr, dc] of ori.cells){
    const rr = row + dr, cc = col + dc;
    if (rr < 0 || cc < 0 || rr >= st.H || cc >= st.W) return false;
    if (isBlocked(st, rr, cc)) return false;
    for (const o of runtime.pieces){
      if (o.kind === kind || o.row == null) continue;
      const oo = shapeOri(o.shape, o.rot);
      for (const [er, ec] of oo.cells){ if (o.row + er === rr && o.col + ec === cc) return false; }
    }
  }
  return true;
}

function renderBoardPieces(){
  const g = cellPx; const layer = $('piecesLayer');
  let html = '';
  for (const p of runtime.pieces){
    if (p.row == null) continue;
    const b = shapeBase(p.shape); const ori = shapeOri(p.shape, p.rot);
    const cx = FRAME + (p.col + ori.w / 2) * g, cy = FRAME + (p.row + ori.h / 2) * g;
    html += '<div class="piece' + (state.sel === p.kind ? ' sel' : '') + (state.just === p.kind ? ' pop' : '') + '" data-kind="' + p.kind + '" style="left:' + (cx - b.w * g / 2) + 'px;top:' + (cy - b.h * g / 2) + 'px;width:' + (b.w * g) + 'px;height:' + (b.h * g) + 'px;transform:rotate(' + (p.rot * 90) + 'deg)">' + pieceSvg(p.kind) + '</div>';
  }
  layer.innerHTML = html;
  $('tLeft').textContent = String(runtime.pieces.filter(function(p){ return p.row == null; }).length);
}

function renderTray(){
  const tray = $('tray');
  const unplaced = runtime.pieces.filter(function(p){ return p.row == null; });
  $('tLeft').textContent = String(unplaced.length);
  const top = tray.getBoundingClientRect().top;
  const maxH = Math.max(92, window.innerHeight - top - 64 - 10);
  let unit = 32;
  function draw(u){
    let html = '';
    for (const p of unplaced){
      const b = shapeBase(p.shape), ori = shapeOri(p.shape, p.rot);
      const w = b.w * u, h = b.h * u, bw = ori.w * u, bh = ori.h * u;
      html += '<div class="tray-item" data-kind="' + p.kind + '" style="width:' + bw + 'px;height:' + bh + 'px">' +
        '<div class="piece' + (state.sel === p.kind ? ' sel' : '') + '" data-kind="' + p.kind + '" style="width:' + w + 'px;height:' + h + 'px;margin-left:' + (-w / 2) + 'px;margin-top:' + (-h / 2) + 'px;transform:rotate(' + (p.rot * 90) + 'deg)">' + pieceSvg(p.kind) + '</div></div>';
    }
    tray.innerHTML = html;
    return tray.scrollHeight;
  }
  let h = draw(unit), guard = 0;
  while (h > maxH && unit > 15 && guard++ < 20){ unit -= 2; h = draw(unit); }
  runtime.trayUnit = unit;
  if (!unplaced.length) tray.innerHTML = '<div class="tray-empty">' + '</div>';
}

function renderAll(){
  renderBoardPieces();
  renderTray();
  updateHUD();
  updateHintUI();
  updateUndoUI();
}
function updateSelUI(){
  document.querySelectorAll('#scPlay .piece').forEach(function(el){
    el.classList.toggle('sel', el.dataset.kind === state.sel);
  });
}
function updateHUD(){
  const st = curStage();
  const placed = runtime.pieces.filter(function(p){ return p.row != null; }).length;
  const total = runtime.pieces.length;
  $('hFill').style.width = (total ? Math.round(placed / total * 100) : 0) + '%';
  $('hCount').textContent = placed + ' / ' + total;
  $('hTime').textContent = fmt(t('minUnit'), {m: Math.floor(state.elapsed / 60), s: String(Math.floor(state.elapsed % 60)).padStart(2, '0')});
  $('stNo').textContent = fmt(t('stageWord'), {n: st.no});
  $('stTitle').textContent = LANG === 'en' ? st.en : st.ko;
}
function updateUndoUI(){ $('btnUndo').classList.toggle('dim', state.undo.length === 0); }

/* ─────── 스테이지 시작/종료 ─────── */
function startStage(idx){
  const st = STAGES[idx]; if (!st) return;
  closeModals();
  state.stageIdx = idx; state.paused = false; state.modal = null; state.osPaused = false;
  state.elapsed = 0; state.tPrev = performance.now(); state.moves = 0; state.combo = 0; state.maxCombo = 0;
  state.hintsLeft = 3; state.hintsUsed = 0; state.sel = null; state.just = null; state.drag = null; state.undo = [];
  state.runId++;
  runtime.pieces = [];
  runtime.initialRot = {};
  st.pieces.forEach(function(kind){
    const shape = KINDS[kind].shape;
    const sol = (st.sol || []).filter(function(s){ return s.k === kind; })[0];
    let rot;
    if (idx === 0 && Math.random() < 0.4 && sol) rot = sol.rot;
    else if (sol) rot = (sol.rot + 1 + Math.floor(Math.random() * 3)) % 4;
    else rot = Math.floor(Math.random() * 4);
    runtime.pieces.push({ kind: kind, shape: shape, rot: rot, row: null, col: null });
    runtime.initialRot[kind] = rot;
  });
  state.par = parForStage(runtime);
  showScreen('play');
  // 레이아웃은 화면이 보인 뒤 계산
  requestAnimationFrame(function(){
    layoutStage();
    renderAll();
    $('btnNext').textContent = (idx === STAGE_COUNT - 1) ? t('toSelectShort') : t('nextStage');
  });
}

function checkComplete(){
  if (isComplete()) scheduleComplete();
}
function isComplete(){
  if (!runtime.pieces.length) return false;
  for (const p of runtime.pieces) if (p.row == null) return false;
  return true;
}
let completeTimer = null;
function scheduleComplete(){
  clearTimeout(completeTimer);
  const rid = state.runId;
  completeTimer = setTimeout(function(){ if (rid === state.runId && state.screen === 'play' && !state.modal && isComplete()) clearStage(); }, 280);
}
function parForStage(rt){
  const st = curStage(); let taps = 0;
  rt.pieces.forEach(function(p){
    const sol = (st.sol || []).filter(function(s){ return s.k === p.kind; })[0]; if (!sol) return;
    const target = shapeOri(p.shape, sol.rot).cells.map(function(c){ return c.join(','); }).sort().join('|');
    let best = 4;
    for (let r = 0; r < 4; r++){
      const cs = shapeOri(p.shape, r).cells.map(function(c){ return c.join(','); }).sort().join('|');
      if (cs === target){ const d = (r - p.rot + 8) % 4; if (d < best) best = d; }
    }
    taps += best;
  });
  return rt.pieces.length + taps + 3;
}
function starRule(){
  const par = state.par || (runtime.pieces.length + 3);
  if (state.hintsUsed === 0 && state.moves <= par) return 3;
  if (state.hintsUsed <= 1 && state.moves <= Math.round(par * 1.6) + 2) return 2;
  return 1;
}
function clearStage(){
  if (state.modal) return;
  state.modal = 'clear';
  const idx = state.stageIdx; const st = STAGES[idx];
  const stars = starRule();
  const score = Math.max(100, 1500 - state.moves * 12 - state.hintsUsed * 220 - Math.floor(state.elapsed) * 3);
  const prevBest = progress.best[idx] || null;
  const isBest = !prevBest || score > prevBest.score;
  if (!progress.stars[idx] || stars > stageStars(idx)) progress.stars[idx] = stars;
  if (isBest) progress.best[idx] = { score: score, time: Math.round(state.elapsed * 10) / 10, moves: state.moves, stars: stars };
  if (progress.unlocked < idx + 2) progress.unlocked = Math.min(STAGE_COUNT, idx + 2);
  saveProgress();

  const isLast = idx === STAGE_COUNT - 1;
  $('clearTitle').textContent = isLast ? t('allClearTitle') : t('clearTitle');
  $('clearSub').textContent = isLast ? t('allClearSub') : t('clearSub');
  $('cTime').textContent = fmt(t('minUnit'), {m: Math.floor(state.elapsed / 60), s: String(Math.floor(state.elapsed % 60)).padStart(2, '0')});
  $('cMoves').textContent = String(state.moves);
  $('cHints').textContent = String(state.hintsUsed);
  $('cBest').classList.toggle('hidden', !isBest);
  let cs = '';
  for (let i = 0; i < 3; i++) cs += '<svg class="' + (i === 1 ? 'mid' : '') + '" viewBox="0 0 24 24"><path d="M12 2.6l2.9 6 6.6.9-4.8 4.6 1.2 6.6L12 17.6 6.1 20.7 7.3 14.1 2.5 9.5l6.6-.9z" stroke="#a67a2c" stroke-width="1" stroke-linejoin="round"/></svg>';
  $('cStars').innerHTML = cs;
  const els = $('cStars').querySelectorAll('svg');
  const rid = state.runId;
  for (let i = 0; i < stars; i++){
    (function(i){ setTimeout(function(){ if (state.modal === 'clear' && rid === state.runId){ els[i].classList.add('on'); SFX.star(i); } }, 220 + i * 190); })(i);
  }
  $('btnNext').textContent = isLast ? t('toSelectShort') : t('nextStage');
  $('mdClear').classList.remove('hidden');
  SFX.clear();
  confetti();
  renderHome();
}

/* ─────── 힌트 ─────── */
function updateHintUI(){
  const n = state.hintsLeft;
  $('hintLabel').textContent = n > 0 ? t('hint') : t('hintAd');
  $('hintN').textContent = n > 0 ? String(n) : '';
  $('btnHint').classList.toggle('ad', n <= 0);
}
function matchesSol(p, s){
  const ori = shapeOri(p.shape, p.rot);
  const cur = ori.cells.map(function(c){ return (p.row + c[0]) + ',' + (p.col + c[1]); }).sort().join('|');
  const oriS = shapeOri(KINDS[s.k].shape, s.rot);
  const want = oriS.cells.map(function(c){ return (s.r + c[0]) + ',' + (s.c + c[1]); }).sort().join('|');
  return cur === want;
}
function snapshot(){
  state.undo.push({
    pieces: runtime.pieces.map(function(p){ return [p.row, p.col, p.rot]; }),
    moves: state.moves
  });
  if (state.undo.length > 120) state.undo.shift();
  updateUndoUI();
}
function restore(snap){
  if (!snap) return;
  snap.pieces.forEach(function(v, i){ const p = runtime.pieces[i]; p.row = v[0]; p.col = v[1]; p.rot = v[2]; });
  state.moves = snap.moves;
}
function undo(){
  if (state.screen !== 'play' || state.paused || state.modal || state.osPaused) return;
  if (!state.undo.length){ toast(t('undoEmpty')); SFX.invalid(); return; }
  const snap = state.undo.pop();
  restore(snap);
  state.just = null; state.combo = 0;
  SFX.undo();
  renderAll();
  updateSelUI();
}
function onHintClick(){
  if (state.screen !== 'play' || state.paused || state.modal || state.osPaused) return;
  SFX.unlock();
  if (state.hintsLeft > 0){ state.hintsLeft--; applyHint(); updateHintUI(); }
  else requestRewardHint();
}
function applyHint(){
  const st = curStage(); const sol = st.sol || [];
  let target = null;
  for (const s of sol){ const p = getPiece(s.k); if (!p) continue; if (!matchesSol(p, s)){ target = s; break; } }
  if (!target) return false;
  snapshot();
  const ori = shapeOri(KINDS[target.k].shape, target.rot);
  const want = ori.cells.map(function(c){ return [target.r + c[0], target.c + c[1]]; });
  for (const o of runtime.pieces){
    if (o.kind === target.k || o.row == null) continue;
    const oo = shapeOri(o.shape, o.rot);
    const clash = oo.cells.some(function(c){ const rr = o.row + c[0], cc = o.col + c[1]; return want.some(function(w){ return w[0] === rr && w[1] === cc; }); });
    if (clash){ o.row = null; o.col = null; }
  }
  const p = getPiece(target.k);
  p.row = target.r; p.col = target.c; p.rot = target.rot;
  state.hintsUsed++; state.just = target.k; state.sel = target.k;
  SFX.hint(); buzz(10);
  renderAll();
  const el = document.querySelector('#piecesLayer .piece[data-kind="' + target.k + '"]');
  if (el) el.classList.add('glow');
  spawnSnapFx(p);
  checkComplete();
  return true;
}
function requestRewardHint(){
  const OS = window.__onestore;
  if (OS && typeof OS.showRewarded === 'function' && typeof OS.canShowRewarded === 'function' && OS.canShowRewarded()){
    OS.showRewarded('hint', function(ok){
      if (ok && state.screen === 'play' && !state.paused && !state.modal){
        state.hintsLeft = 1; state.hintsLeft--; applyHint(); updateHintUI(); toast(t('hintGot'));
      } else if (!ok){ toast(t('adFail')); }
    });
  } else {
    /* PWA · 원스토어 보상형 지면 ID 발급 전(자리 예약): 즉시 지급 */
    state.hintsLeft = 1; state.hintsLeft--; applyHint(); updateHintUI(); toast(t('hintGot'));
  }
}

/* ─────── 조각 조작 ─────── */
function snapshotForChange(){ snapshot(); }

function countTouch(p, ori){
  const st = curStage();
  const occ = {};
  for (const o of runtime.pieces){
    if (o.kind === p.kind || o.row == null) continue;
    const oo = shapeOri(o.shape, o.rot);
    for (const [dr, dc] of oo.cells) occ[(o.row + dr) + ',' + (o.col + dc)] = 1;
  }
  let n = 0;
  for (const [dr, dc] of ori.cells){
    const rr = p.row + dr, cc = p.col + dc;
    [[-1, 0], [1, 0], [0, -1], [0, 1]].forEach(function(d){
      const nr = rr + d[0], nc = cc + d[1];
      if (nr < 0 || nc < 0 || nr >= st.H || nc >= st.W) return;
      if (isBlocked(st, nr, nc)) return;
      const isOwn = ori.cells.some(function(c){ return p.row + c[0] === nr && p.col + c[1] === nc; });
      if (isOwn) return;
      if (occ[nr + ',' + nc]) n++;
    });
  }
  return n;
}

function placePiece(kind, row, col){
  const p = getPiece(kind); if (!p) return;
  snapshot();
  p.row = row; p.col = col;
  state.moves++; state.combo++; if (state.combo > state.maxCombo) state.maxCombo = state.combo;
  const ori = shapeOri(p.shape, p.rot);
  const touch = countTouch(p, ori);
  SFX.snap(1 + Math.min(2, touch), state.combo);
  buzz(8);
  state.just = kind; state.sel = kind;
  renderAll();
  updateSelUI();
  spawnSnapFx(p);
  if (isComplete()) scheduleComplete();
}

function unplacePiece(kind){
  const p = getPiece(kind); if (!p || p.row == null) return;
  snapshot();
  p.row = null; p.col = null; state.combo = 0; state.just = null;
  SFX.pick();
  renderAll();
}

function rotatePiece(kind){
  const p = getPiece(kind); if (!p) return;
  state.sel = kind;
  const newRot = (p.rot + 1) % 4;
  if (p.row == null){
    snapshot();
    p.rot = newRot; state.moves++;
    SFX.tick();
    renderAll();
    const el = document.querySelector('#tray .piece[data-kind="' + kind + '"]');
    if (el) el.classList.add('pop');
    updateSelUI();
    return;
  }
  const oriOld = shapeOri(p.shape, p.rot), oriNew = shapeOri(p.shape, newRot);
  const cx = p.col + oriOld.w / 2, cy = p.row + oriOld.h / 2;
  const r0 = Math.round(cy - oriNew.h / 2), c0 = Math.round(cx - oriNew.w / 2);
  const cands = [];
  for (let dr = -1; dr <= 1; dr++) for (let dc = -1; dc <= 1; dc++) cands.push([dr, dc]);
  cands.sort(function(a, b){ return (Math.abs(a[0]) + Math.abs(a[1])) - (Math.abs(b[0]) + Math.abs(b[1])); });
  let hit = null;
  for (const [dr, dc] of cands){ const r = r0 + dr, c = c0 + dc; if (canPlace(kind, r, c, newRot)){ hit = [r, c]; break; } }
  if (!hit){ SFX.invalid(); toast(t('noRoom')); shakePiece(kind); return; }
  snapshot();
  p.row = hit[0]; p.col = hit[1]; p.rot = newRot; state.moves++; state.just = kind;
  SFX.tick(); buzz(6);
  renderAll();
  updateSelUI();
  spawnDust(p, 6);
  if (isComplete()) scheduleComplete();
}

function resetStage(){
  if (state.screen !== 'play' || state.paused || state.modal || state.osPaused) return;
  clearTimeout(completeTimer);
  runtime.pieces.forEach(function(p){ p.row = null; p.col = null; p.rot = runtime.initialRot[p.kind] || 0; });
  state.moves = 0; state.elapsed = 0; state.tPrev = performance.now(); state.combo = 0; state.sel = null; state.just = null; state.undo = [];
  SFX.undo();
  renderAll();
}
function rotateSelected(){
  if (state.screen !== 'play' || state.paused || state.modal || state.osPaused) return;
  SFX.unlock();
  if (!state.sel){ toast(t('noSel')); SFX.invalid(); return; }
  rotatePiece(state.sel);
}

function shakePiece(kind){
  const els = document.querySelectorAll('#scPlay .piece[data-kind="' + kind + '"]');
  els.forEach(function(el){
    try{ el.animate([{translate:'0 0'}, {translate:'-5px 0'}, {translate:'5px 0'}, {translate:'-3px 0'}, {translate:'0 0'}], {duration:260, easing:'ease-out'}); }catch(e){}
  });
}

/* ─────── 파티클 · 클리어 연출 ─────── */
function spawnSnapFx(p){
  if (p.row == null) return;
  const g = cellPx; const ori = shapeOri(p.shape, p.rot);
  const fx = $('fx'); const st = curStage();
  const cx = FRAME + (p.col + ori.w / 2) * g, cy = FRAME + (p.row + ori.h / 2) * g;
  // 은은한 확산 링
  const ring = document.createElement('div'); ring.className = 'ring';
  ring.style.left = (FRAME + p.col * g) + 'px'; ring.style.top = (FRAME + p.row * g) + 'px';
  ring.style.width = (ori.w * g) + 'px'; ring.style.height = (ori.h * g) + 'px';
  fx.appendChild(ring); setTimeout(function(){ ring.remove(); }, 520);
  spawnDust(p, 16);
}
function spawnDust(p, n){
  const g = cellPx; const ori = shapeOri(p.shape, p.rot);
  const fx = $('fx');
  const cx = FRAME + (p.col + ori.w / 2) * g, cy = FRAME + (p.row + ori.h / 2) * g;
  for (let i = 0; i < n; i++){
    const d = document.createElement('span'); d.className = 'dust';
    const size = 3 + Math.random() * 5;
    const ang = Math.random() * Math.PI * 2, dist = ori.w * g * 0.3 + Math.random() * g * 0.7;
    d.style.left = (cx + (Math.random() - 0.5) * ori.w * g * 0.6) + 'px';
    d.style.top = (cy + (Math.random() - 0.5) * ori.h * g * 0.6) + 'px';
    d.style.width = size + 'px'; d.style.height = size + 'px';
    d.style.setProperty('--dx', (Math.cos(ang) * dist).toFixed(1) + 'px');
    d.style.setProperty('--dy', (Math.sin(ang) * dist - 8).toFixed(1) + 'px');
    d.style.animationDelay = (Math.random() * 0.06) + 's';
    d.style.opacity = 0.5 + Math.random() * 0.45;
    fx.appendChild(d);
    setTimeout(function(){ d.remove(); }, 860);
  }
}
function confetti(){
  const box = $('confetti'); box.innerHTML = '';
  const cols = ['#c8a15b', '#be5f3c', '#7d9179', '#f1e7d6', '#5b3e2c', '#41674f', '#d9b98c'];
  for (let i = 0; i < 54; i++){
    const c = document.createElement('i'); c.className = 'conf';
    const w = 4 + Math.random() * 5;
    c.style.left = (Math.random() * 100) + '%';
    c.style.width = w + 'px'; c.style.height = (w * (1.2 + Math.random() * 1.4)) + 'px';
    c.style.background = cols[i % cols.length];
    c.style.setProperty('--rot', (360 + Math.random() * 720) + 'deg');
    c.style.animationDuration = (1.5 + Math.random() * 1.1) + 's';
    c.style.animationDelay = (Math.random() * 0.35) + 's';
    c.style.opacity = 0.85;
    box.appendChild(c);
  }
  setTimeout(function(){ box.innerHTML = ''; }, 3200);
}

/* ─────── 드래그 & 탭 (포인터 이벤트) ─────── */
let ghostEl = null, ghostMeta = null, lastPreview = [];
function clearPreview(){
  for (const el of lastPreview){ el.classList.remove('pre-ok', 'pre-no'); }
  lastPreview = [];
}
function setPreview(kind, row, col, valid){
  clearPreview();
  const p = getPiece(kind); const st = curStage(); const ori = shapeOri(p.shape, p.rot);
  for (const [dr, dc] of ori.cells){
    const rr = row + dr, cc = col + dc;
    if (rr < 0 || cc < 0 || rr >= st.H || cc >= st.W) continue;
    const el = cellEls[rr] && cellEls[rr][cc]; if (!el) continue;
    el.classList.add(valid ? 'pre-ok' : 'pre-no'); lastPreview.push(el);
  }
}
function onDown(e){
  if (state.screen !== 'play' || state.modal || state.paused || state.osPaused) return;
  const el = e.target.closest ? e.target.closest('.piece') : null;
  if (!el) return;
  const inTray = !!el.closest('#tray');
  const inBoard = !!el.closest('#piecesLayer');
  if (!inTray && !inBoard) return;
  const kind = el.dataset.kind; if (!getPiece(kind)) return;
  if (state.drag) return;
  SFX.unlock();
  state.drag = { kind: kind, fromTray: inTray, pid: e.pointerId, sx: e.clientX, sy: e.clientY, moved: false, el: el,
    row: null, col: null, inBoard: false };
  if (e.cancelable) e.preventDefault();
}
function startDrag(d){
  d.moved = true;
  const p = getPiece(d.kind); const b = shapeBase(p.shape); const g = cellPx;
  ghostEl = document.createElement('div'); ghostEl.className = 'ghost';
  ghostEl.style.cssText = 'position:fixed;z-index:999;pointer-events:none;transition:none;filter:drop-shadow(0 14px 16px rgba(30,18,8,.42)) drop-shadow(0 2px 0 rgba(255,255,255,.15))';
  ghostEl.style.width = (b.w * g) + 'px'; ghostEl.style.height = (b.h * g) + 'px';
  ghostEl.style.transform = 'rotate(' + (p.rot * 90) + 'deg)';
  ghostEl.innerHTML = pieceSvg(d.kind);
  document.body.appendChild(ghostEl);
  ghostMeta = { w: b.w * g, h: b.h * g };
  if (d.fromTray){
    const item = d.el.closest('.tray-item'); if (item) item.classList.add('dragging');
  } else {
    d.el.style.visibility = 'hidden';
  }
  state.sel = d.kind; updateSelUI();
  SFX.pick();
}
function onMove(e){
  const d = state.drag; if (!d || e.pointerId !== d.pid) return;
  const dx = e.clientX - d.sx, dy = e.clientY - d.sy;
  if (!d.moved){
    if (Math.hypot(dx, dy) < 6) return;
    startDrag(d);
  }
  if (e.cancelable) e.preventDefault();
  const p = getPiece(d.kind); const st = curStage(); const ori = shapeOri(p.shape, p.rot); const g = cellPx;
  const cx = e.clientX, cy = e.clientY - 30;
  ghostEl.style.left = (cx - ghostMeta.w / 2) + 'px';
  ghostEl.style.top = (cy - ghostMeta.h / 2) + 'px';
  const br = $('board').getBoundingClientRect();
  d.inBoard = (cx > br.left - 12 && cx < br.right + 12 && cy > br.top - 12 && cy < br.bottom + 12);
  if (!d.inBoard){ clearPreview(); d.row = null; d.col = null; return; }
  const col = Math.round((cx - br.left - FRAME) / g - ori.w / 2) || 0;
  const row = Math.round((cy - br.top - FRAME) / g - ori.h / 2) || 0;
  d.row = row; d.col = col;
  const valid = canPlace(d.kind, row, col, p.rot);
  setPreview(d.kind, row, col, valid);
}
function cleanupGhost(){
  if (ghostEl){ ghostEl.remove(); ghostEl = null; }
  ghostMeta = null; clearPreview();
}
function onUp(e){
  const d = state.drag; if (!d || e.pointerId !== d.pid) return;
  state.drag = null;
  if (!d.moved){
    rotatePiece(d.kind);
    updateSelUI();
    return;
  }
  cleanupGhost();
  if (d.inBoard && d.row != null && canPlace(d.kind, d.row, d.col, getPiece(d.kind).rot)){
    placePiece(d.kind, d.row, d.col);
  } else if (!d.inBoard){
    if (d.fromTray){ renderAll(); } else { unplacePiece(d.kind); }
  } else {
    SFX.invalid(); buzz(12);
    state.combo = 0;
    renderAll();
    shakePiece(d.kind);
  }
}
function onCancel(e){
  const d = state.drag; if (!d || e.pointerId !== d.pid) return;
  cleanupGhost(); state.drag = null;
  renderAll();
}

/* ─────── 일시정지 · 원스토어 훅 ─────── */
function openPause(){
  if (state.screen !== 'play' || state.modal) return;
  if (state.drag){ cleanupGhost(); state.drag = null; renderAll(); }
  state.paused = true; state.modal = 'pause';
  $('pauseSub').textContent = LANG === 'en' ? curStage().en : curStage().ko;
  $('mdPause').classList.remove('hidden');
  updateSoundUI();
  SFX.ui();
}
function closePause(){
  if (state.modal !== 'pause') return;
  state.paused = false; state.modal = null;
  $('mdPause').classList.add('hidden');
  state.tPrev = performance.now();
  SFX.ui();
}
function osPause(){
  if (state.screen === 'play' && !state.paused && !state.modal){
    if (state.drag){ cleanupGhost(); state.drag = null; renderAll(); }
    state.osPaused = true;
  }
  state.tPrev = performance.now();
}
function osResume(){ state.osPaused = false; state.tPrev = performance.now(); }
function osBack(){
  if (state.screen === 'play'){
    if (state.modal === 'pause'){ closePause(); return true; }
    if (state.modal === 'clear'){ openSelect(); return true; }
    if (!state.paused){ openPause(); return true; }
    return true;
  }
  if (state.screen === 'select'){ showHome(); return true; }
  return false;
}

/* ─────── 사운드 UI · 다국어 ─────── */
function soundIcon(on){ return '<svg><use href="#' + (on ? 'i-sound' : 'i-mute') + '"/></svg>'; }
function updateSoundUI(){
  const on = progress.sound;
  ['btnHomeSound', 'btnSelSound', 'btnPlaySound'].forEach(function(id){
    const b = $(id); if (!b) return;
    b.innerHTML = soundIcon(on);
    b.setAttribute('aria-label', t(on ? 'soundOn' : 'soundOff'));
  });
  const ps = $('btnPauseSound');
  if (ps) ps.textContent = t(on ? 'soundOn' : 'soundOff');
}
function toggleSound(){
  progress.sound = !progress.sound;
  SFX.setMuted(!progress.sound);
  saveProgress();
  updateSoundUI();
  if (progress.sound){ SFX.unlock(); SFX.ui(); }
}
function applyStaticLang(){
  document.querySelectorAll('[data-t]').forEach(function(el){ el.textContent = t(el.getAttribute('data-t')); });
  $('homeTitle').innerHTML = LANG === 'ko' ? '딱 맞게 <em>정리해!</em>' : 'Tidy <em>Up!</em>';
  document.title = t('appTitle');
  updateHintUI(); updateSoundUI();
  if (state.screen === 'play'){ updateHUD(); renderAll(); }
  else if (state.screen === 'select') renderSelect();
  else renderHome();
}

/* ─────── 타이머 ─────── */
setInterval(function(){
  const now = performance.now();
  const dt = (now - state.tPrev) / 1000;
  state.tPrev = now;
  if (state.screen !== 'play' || state.paused || state.modal || state.osPaused || document.hidden) return;
  state.elapsed += Math.max(0, Math.min(dt, 0.5));
  $('hTime').textContent = fmt(t('minUnit'), {m: Math.floor(state.elapsed / 60), s: String(Math.floor(state.elapsed % 60)).padStart(2, '0')});
}, 200);

/* ─────── 버튼 연결 ─────── */
$('btnStart').onclick = function(){ SFX.unlock(); SFX.ui(); startStage(nextStageIndex()); };
$('btnSelect').onclick = function(){ SFX.unlock(); SFX.ui(); openSelect(); };
$('btnHomeSound').onclick = toggleSound;
$('btnSelSound').onclick = toggleSound;
$('btnPlaySound').onclick = toggleSound;
$('btnSelBack').onclick = function(){ SFX.ui(); showHome(); };
$('btnQuit').onclick = openPause;
$('btnPause').onclick = openPause;
$('btnResume').onclick = closePause;
$('btnRestart').onclick = function(){ SFX.ui(); startStage(state.stageIdx); };
$('btnPauseSelect').onclick = function(){ SFX.ui(); openSelect(); };
$('btnPauseSound').onclick = toggleSound;
$('btnHint').onclick = onHintClick;
$('btnRotate').onclick = rotateSelected;
$('btnUndo').onclick = undo;
$('btnReset').onclick = resetStage;
$('btnNext').onclick = function(){
  SFX.ui();
  const idx = state.stageIdx;
  if (idx === STAGE_COUNT - 1) openSelect(); else startStage(idx + 1);
};
$('btnReplay').onclick = function(){ SFX.ui(); startStage(state.stageIdx); };
$('btnClearSelect').onclick = function(){ SFX.ui(); openSelect(); };

$('selGrid').addEventListener('click', function(e){
  const card = e.target.closest ? e.target.closest('.scard') : null;
  if (!card) return;
  const i = Number(card.dataset.stage);
  if (!isUnlocked(i)){
    toast(t('lockedToast')); SFX.invalid();
    card.classList.remove('shake'); void card.offsetWidth; card.classList.add('shake');
    return;
  }
  SFX.unlock(); SFX.ui();
  startStage(i);
});

window.addEventListener('pointerdown', onDown, {passive:false});
window.addEventListener('pointermove', onMove, {passive:false});
window.addEventListener('pointerup', onUp);
window.addEventListener('pointercancel', onCancel);

let _rsz = null;
window.addEventListener('resize', function(){
  clearTimeout(_rsz);
  _rsz = setTimeout(function(){ if (state.screen === 'play' && !state.modal){ layoutStage(); renderAll(); } else if (state.screen === 'select') renderSelect(); else renderHome(); }, 120);
});
document.addEventListener('visibilitychange', function(){
  if (document.hidden){ if (state.screen === 'play' && !state.paused && !state.modal) osPause(); }
  else osResume();
});
window.addEventListener('pagehide', function(){ saveProgress(); });

/* ─────── 초기화 ─────── */
buildHomeArt();
applyStaticLang();
showScreen('home');
renderHome();

window.__T = {
  get state(){ return state; },
  get progress(){ return progress; },
  get runtime(){ return runtime; },
  STAGES: STAGES, KINDS: KINDS, SHAPES: SHAPES, STRINGS: STRINGS,
  t: t, fmt: fmt, kindName: kindName,
  startStage: startStage, nextStageIndex: nextStageIndex,
  openSelect: openSelect, showHome: showHome,
  saveProgress: saveProgress, osPause: osPause, osResume: osResume, osBack: osBack,
  rotatePiece: rotatePiece, undo: undo, resetStage: resetStage, applyHint: applyHint,
  pieceInfo: function(){ return runtime.pieces.map(function(p){ const o = shapeOri(p.shape, p.rot); return { kind: p.kind, shape: p.shape, rot: p.rot, row: p.row, col: p.col, w: o.w, h: o.h }; }); },
  solOf: function(i){ return STAGES[i].sol; },
  cellPx: function(){ return cellPx; }, framePx: function(){ return FRAME; },
  pieceSvg: pieceSvg,
  setLang: function(l){ LANG = (l === 'en') ? 'en' : 'ko'; applyStaticLang(); }
};
/*__TIDY_OS_HOOKS__*/
</script>
<!-- PWA 서비스워커 등록 (오프라인 플레이·홈 화면 추가용) -->
<script>
if ('serviceWorker' in navigator && location.protocol === 'https:') {
  window.addEventListener('load', function () {
    navigator.serviceWorker.register('./sw.js').catch(function () {});
  });
}
</script>
</body>
</html>
