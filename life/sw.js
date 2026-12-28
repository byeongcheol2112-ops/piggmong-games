/* 인생 2회차 — 이번 생엔 다르게 · 오프라인 캐시 서비스워커 (life/ 스코프) */
const CACHE = 'life-2nd-v19';
const CORE = ['./', './index.html', './manifest.json', './icon-180.png', './icon-192.png', './icon-512.png'];
/* v12: 영상 클립 11종(assets/clips/*.mp4·*.jpg)은 설치 때 프리캐시하지 않는다 — SW 설치는 그대로 즉시,
   클립은 실제로 보여 줄 때만 온디맨드로 캐시한다(안 본 클립은 내려받지 않음).
   v14: 타이틀 배경 루프(first_love.mp4 · poster scene_cover.jpg)도 같은 온디맨드 경로를 탄다.
   v15: 성별 맞춤 컷(scene_*_f · clips/*_f/*_m)도 같은 온디맨드 경로 — 본 컷만 캐시한다.
   v16: 데이터·로직 변경(직업 정합성·회고록 순서·오기) — 캐시 이름을 life-2nd-v16으로 올려 즉시 교체.
   v17: 나이·경과 연수 정합성(동적 햇수) · 일시정지 메뉴·저장 후 나가기·이어하기 · 원스토어 상단 바 회피.
   v18+v19: 생애 현금흐름(관문 보상·연 수입) · 관문/전환/재시도 수술 · 가족 조건 · 리스크 선택지+주사위 연출 · 직업/라이벌/연쇄 이벤트 — 캐시 life-2nd-v19. */

self.addEventListener('install', (event) => {
  event.waitUntil(caches.open(CACHE).then((c) => c.addAll(CORE)).then(() => self.skipWaiting()));
});
self.addEventListener('activate', (event) => {
  event.waitUntil(caches.keys().then((keys) => Promise.all(keys.filter((k) => k !== CACHE).map((k) => caches.delete(k)))).then(() => self.clients.claim()));
});
self.addEventListener('fetch', (event) => {
  const req = event.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url);
  if (url.origin !== self.location.origin) return;
  if (req.mode === 'navigate') {
    event.respondWith(fetch(req).then((res) => {
      if (res && res.ok) { const copy = res.clone(); caches.open(CACHE).then((c) => c.put('./index.html', copy)); }
      return res;
    }).catch(() => caches.match('./index.html')));
    return;
  }
  /* v10 영상 클립(온디맨드 캐시): 영상의 Range 요청에 206을 그대로 주면 Cache API가 거부하므로
     첫 재생은 Range 없이 전체(→200, ≤0.5MB)를 받아 캐시에 넣고, 그 뒤로는 캐시에서 바로 준다. */
  if (url.pathname.indexOf('/assets/clips/') >= 0) {
    event.respondWith(caches.match(req.url, { ignoreVary: true }).then((hit) => {
      if (hit) return hit;
      return fetch(url.href, { cache: 'no-store' }).then((res) => {
        if (res && res.status === 200) { const copy = res.clone(); caches.open(CACHE).then((c) => c.put(req.url, copy)).catch(() => {}); }
        return res;
      });
    }));
    return;
  }
  event.respondWith(caches.match(req).then((hit) => hit || fetch(req).then((res) => {
    if (res && res.ok) { const copy = res.clone(); caches.open(CACHE).then((c) => c.put(req, copy)); }
    return res;
  })));
});
