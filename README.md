# 피그몽 게임즈 (piggmong-games)

설치 없이 링크로 바로 즐기는 무료 미니 게임 모음입니다. GitHub Pages로 배포됩니다.

- 사이트: <https://byeongcheol2112-ops.github.io/piggmong-games/>
- 골프: <https://byeongcheol2112-ops.github.io/piggmong-games/golf/>
- 카페: <https://byeongcheol2112-ops.github.io/piggmong-games/cafe/>
- 정리 퍼즐: <https://byeongcheol2112-ops.github.io/piggmong-games/tidy/>
- 인생 2회차: <https://byeongcheol2112-ops.github.io/piggmong-games/life/>

## 구성

| 경로 | 내용 |
| --- | --- |
| `index.html` | 게임 선택 랜딩 화면(v7) — 카드 4종 모두 원스토어 판매중(골프·카페·정리 퍼즐·4호 「인생 2회차」 — 2026-12-26 검증완료·판매중). 메인 CTA `[원스토어에서 열기]`(원스토어 앱 공유 링크 `https://onesto.re/oneplay/{PID}` + 안내 시트)와 그 아래 작은 서브 버튼 `[웹에서 바로 하기]`. v5: 메인 CTA·안내 시트 왼쪽에 원스토어 '1' 배지 인라인 SVG(남색 `#070325` 라운드 스퀘어 + 흰 '1', 24px — 버튼 / 30px — 시트), 히어로 아래 채널 바 `[유튜브 피그몽 게임즈 ↗]`(`https://www.youtube.com/@piggmong_games`) + `[틱톡]`(`https://www.tiktok.com/@pigmongames`) 1줄. v6: 카카오톡 인앱 브라우저(UA `KAKAOTALK`)에서만 맨 위에 컴팩트 `[카톡 안에서 보고 있어요 · 외부 브라우저로 열기 ↗]` 바(`kakaotalk://web/openExternal?url=…`), `[원스토어에서 열기]`는 intent://(fallback `?ones=게임`) 시도 후 시트에 인앱 안내 한 줄(`카톡·인스타 안에선 우하단 ⋮ → 다른 브라우저로 열기를 누르면 원스토어 앱이 바로 열려요!`)과 카톡용 `[외부 브라우저로 열기 ↗]` 버튼, 인스타·네이버·페이스북·틱톡 등 다른 인앱·구형 웹뷰는 onesto.re https 로 보내지 않고 안내 시트(+⋮ 안내)로 유도. 일반 크롬·삼성 인터넷·PC 화면은 v5 와 픽셀 동일. v7: 카드 4종 순서를 최신순으로 재배치 — 「인생 2회차 — 이번 생엔 다르게」 → 「딱 맞게 정리해!」 → 「망하면 또 오픈함」 → 「OB 나면 또 환생함」 (모바일 1열·PC 2열 모두 좌상→우하 최신순, 내용·링크·배지·시트·JS 동작 무변경) v8: 게임 카드 4종 아래 `유틸 · 구독 앱` 섹션에 원스토어 Android 구독 앱「로또 주간노트」카드 추가 — 후킹 멘트(2026-12-28 확정) `올해도 그냥 자동? 운에만 맡기던 한 해는 끝! 2027년은 데이터·통계로 고르는 로또645` 그대로 + 동행복권 실제 당첨 통계·번호·구매 타이밍·캘린더 알림 소개, `원스토어에서 열기` 버튼 href `https://m.onestore.co.kr/v2/ko-kr/app/0001015972`(원스토어 공식 상세 페이지·canonical), 서브 버튼은 `원스토어 상세 페이지 ↗`, Android 는 `intent://common/product/0001015972?view_type=install` 딥링크, `?ones=lotto` 폴백, 긴 문장은 `word-break:keep-all`+`.nw` 로 어색한 줄바꿈 방지(360px 4줄) |
| `lotto/icon-512.png` | 「로또 주간노트」 원스토어 등록 아이콘 512×512 (원본 `downloads/onestore-lotto-assets/icon-512x512.png`) |
| `tools/qa_hub_v8.py` | 허브 v8 QA (390×844·360×780·1280×900 — 게임 4종 무결성·로또 카드 문구/줄바꿈/버튼·PC 시트·Android intent `onestore://common/product/0001015972`·카톡 UA·`?ones=lotto` 폴백, 스크린샷 `downloads/piggmong-games-hub-v8-390.png`·`-360.png`·`-pc.png`·`-kakao-390.png`) |
| `golf/` | 「OB 나면 또 환생함」 — 프로 골퍼 키우기 (PWA) |
| `golf/manifest.json` | PWA 매니페스트 (이름·아이콘·딥 그린 테마) |
| `golf/sw.js` | 오프라인 캐시 서비스워커 |
| `golf/icon-180.png` · `icon-192.png` · `icon-512.png` | 홈 화면 아이콘 |
| `cafe/` | 「망하면 또 오픈함」 — 동네 카페 사장님 키우기 (PWA) |
| `cafe/manifest.json` | PWA 매니페스트 (이름·아이콘·에스프레소 월넛 테마) |
| `cafe/sw.js` | 오프라인 캐시 서비스워커 |
| `cafe/icon-180.png` · `icon-192.png` · `icon-512.png` | 홈 화면 아이콘 |
| `tools/make_icons.py` | 골프 아이콘·600×600 로고 생성 스크립트 (PIL) |
| `tools/make_cafe_icons.py` | 카페 아이콘·600×600 로고 생성 스크립트 (PIL) |
| `golf/onestore/` | 원스토어 Web 상품(ONEplay) 등록용 실행 주소 — H5 SDK v1.2.0 래퍼·safeArea·이용등급 자리 추가본 |
| `cafe/onestore/` | 원스토어 Web 상품(ONEplay) 등록용 실행 주소 — 위와 동일 |
| `tools/make_onestore.py` | 위 `onestore/` 페이지를 원본 `index.html`에서 다시 만드는 스크립트 |
| `tools/onestore_ads.json` | 원스토어 인앱광고(IAA) 전면 광고 지면 ID(placementId) 설정 — 발급 전에는 빈 문자열 |
| `tools/qa_onestore_local.py` | 원스토어 페이지 로컬 QA (직접 접속·가짜 원스토어 호스트 iframe·전면 광고 흐름) |
| `tidy/` | 「딱 맞게 정리해!」 v2 — 성인 공간 퍼즐(폴리오미노 패킹 · 4×4~6×6 · 12스테이지) (PWA · 단일 HTML) |
| `tidy/manifest.json` · `tidy/sw.js` · `tidy/icon-*.png` | PWA 매니페스트 · 서비스워커 · 홈 화면 아이콘 (월넛/리넨 테마) |
| `tidy/onestore/` | 원스토어 Web 상품(ONEplay) 등록용 실행 주소 — H5 SDK v1.2.0 래퍼·safeArea·이용등급·전면/보상형 광고 훅 |
| `tools/make_tidy_icons.py` | 정리 퍼즐 v2 PWA 아이콘(180/192/512) 생성 스크립트 (게임의 미니어처 아트 재사용 → Playwright 렌더 → PIL) |
| `tools/tidy_v2_stages.py` | 정리 퍼즐 v2 스테이지 정의 · 정확 덮기 솔버 검증 · `tidy/index.html` 데이터 주입 (`verify` / `build`) |
| `tools/tidy_v2_src/` · `tools/tidy_v2_build.py` | 정리 퍼즐 v2 단일 HTML 소스 조각(헤드·본문·아트·로직)과 빌드 스크립트 |
| `tools/qa_tidy_v2.py` | 정리 퍼즐 v2 로컬 QA (390×844 · 솔버 12/12 검증 · 실제 탭 회전+드래그로 스테이지1 클리어 · 스크린샷 `downloads/tidy-v2-qa/`) |
| `tools/qa_onestore_tidy.py` | 정리 퍼즐 v2 원스토어 페이지 QA (직접 접속·가짜 호스트 iframe·전면/보상형 광고 흐름) |
| `tools/qa_hub_v2.py` | 허브 듀얼 버튼 QA (390×844·1280×900·안드로이드 UA — 원스토어 딥링크·안내 시트·웹 이동·콘솔 에러 0, 스크린샷 `downloads/piggmong-games-hub-v2*.png`) |
| `life/` | 「인생 2회차 — 이번 생엔 다르게」 v1.0 — 장면 삽화 15컷 + 초상 32컷(남 16·여 16) 인생 시뮬레이터 (PWA · `index.html` + `js/` 데이터·엔진 + `assets/` · Web Audio 감정별 터치음: 기쁜 선택 또로롱·고민 선택 띠링·아쉬운 선택 하강음·버튼 가벼운 틱 · 감성 적응형 BGM 4무드(calm·bright·tense·nostalgia · 마스터 0.95 · 실측 피크 0.15~0.24 · 소프트 리미터) · v14 타이틀: 후킹 카피 2문장·태그 배지 '인생 2회차 · 환생 시뮬레이터'·무음 수채화 배경 영상 루프(first_love.mp4·poster scene_cover.jpg·reduced-motion/실패 시 정적 폴백)·「? 게임 방법」 3단계 모달 · v14 친구 조언: 같은 조언은 한 생에 한 번(seenFriendAdvice)·자동 조언은 「🍻 뜻밖의 연락」 팝업(7년 간격·최대 3번·관문 불합격 직후 금지) · 스크립트 `?v=14` 캐시 우회 · SW `life-2nd-v14`) |
| `life/manifest.json` · `life/sw.js` · `life/icon-*.png` | PWA 매니페스트 · 서비스워커 · 홈 화면 아이콘 (크림/잉크 네이비 테마) |
| `life/onestore/` | 원스토어 Web 상품(ONEplay) 등록용 실행 주소 — `<base href="../">` + H5 SDK v1.2.0 래퍼·safeArea·이용등급·절제형 전면/보상형 광고 훅 (`tools/make_onestore_life.py`로 재생성) |
| `tools/make_life_assets.py` | 인생 2회차 아트 에셋 압축 스크립트 (원본 `work/life-art-src/raw_*.png` → 장면 960×540 · 초상 440×440 JPEG, `raw_fall` 테두리 크롭) |
| `tools/qa_life.py` | 인생 2회차 전 구간 QA (390×844 — 목표 3종 완주 · 성별/시작 시점 3종 · 평행세계 회귀·비교 · 컷신 2종 · PNG 성적표 · 원스토어 페이지 · 감정별 터치음 매핑 자동 검증 · BGM 4무드 실측 피크/리미터/실제 자동재생 정책 터치 테스트(200건) · v14 타이틀 후킹/배경영상/게임 방법 모달/360×780 제로 스크롤 · 친구 조언 반복 0·「뜻밖의 연락」 팝업(396건 검증), 스크린샷 `downloads/life-qa/` · `downloads/life-v14-title.png`·`life-v14-howto-modal.png`·`life-v14-title-360.png`·`life-v14-friend-popup.png`) |
| `tools/qa_hub_v4.py` | 허브 v4 QA (카드 4종 × 버튼 2개 · Android intent — 골프·life 모두 `intent://onesto.re/oneplay/{PID}` · 스크린샷 `downloads/piggmong-games-hub-v4*.png`) |
| `tools/qa_hub_v5.py` | 허브 v5 QA (390×844·360×780·1280×900 — 카드 4종 원스토어 배지 SVG 24px·`onesto.re/oneplay/{PID}` 유지·서브 버튼 유지, 채널 바 유튜브/틱톡 한 줄·넘침 0, 시트 아이콘, Android intent · 스크린샷 `downloads/piggmong-games-hub-logos-390.png`·`-360.png`·`-pc.png`·`-sheet-pc.png`) |
| `tools/qa_hub_v6.py` | 허브 v6 QA (390×844·360×780·1280×900 — v5 스크린샷과 픽셀 동일·카톡 바 숨김, 카톡 안드로이드 UA 바·href `kakaotalk://web/openExternal?url=`·카드 4종 전체 intent URL+`?ones=` 폴백·시트 인앱 안내/외부 브라우저 버튼·`?ones=` 폴백 진입·탈출 버튼 시트 닫힘, 인스타·네이버·페이스북·틱톡 인앱 시트, 안드로이드 크롬 기존 동작, 아이폰 카톡, 스크린샷 `downloads/piggmong-games-hub-kakao-390.png`·`-kakao-360.png`·`-kakao-sheet-390.png`·`-normal-390.png`·`-normal-360.png`·`-normal-pc.png`·`-normal-sheet-pc.png`·`-inapp-390.png`) |
| `tools/qa_hub_v7.py` | 허브 v7 QA (390×844·360×780·1280×900 — 카드 DOM·좌표 순서 최신순 인생 2회차→정리 퍼즐→카페→골프 · 카드 내용·링크·원스토어 '1' 배지 SVG·채널 바 무결성 · overflowX 0 · 콘솔 에러 0 · PC 안내 시트 life/·golf/ · 카톡 UA 탈출 바·intent·`?ones=` 폴백, 스크린샷 `downloads/piggmong-games-hub-v7-390.png`·`-360.png`·`-pc.png`·`-kakao-390.png`) |
| `tools/qa_hub_v3.py` | 허브 버튼 개편 QA v3 (390×844·1280×900·안드로이드 UA — 원스토어 직행 딥링크 `common/oneplay/webgame/detail/{PID}`·메인 56px/서브 36px 버튼 계층·안내 시트·웹 이동·콘솔 에러 0, 스크린샷 `downloads/piggmong-games-hub-v3*.png`) |

## 원스토어 Web 상품 실행 주소

랜딩 카드의 원스토어 PID: 골프 `0001015846` · 카페 `0001015847` · 정리 퍼즐 `0001016001` · 인생 2회차 `0001016035` · 로또 주간노트(Android 구독 앱) `0001015972`.

### 로또 주간노트(Android 구독 앱) 다운로드 링크 — 2026-12-28 검증

- 원스토어 공식 상세 페이지(canonical): <https://m.onestore.co.kr/v2/ko-kr/app/0001015972> — `<title>로또 주간노트 — 로또645·연금복권720+ 주간 통계 - 원스토어</title>`, 패키지 `com.piggmong.lottoweekly`, `다운로드` 버튼 확인. `https://m.onestore.co.kr/mobilepoc/apps/appsDetail.omp?prodId=0001015972` 는 301 → `ko-kr/apps/appsDetail.omp` → 이 주소로 넘어온다.
- 상세 페이지가 쓰는 공식 앱 딥링크: `onestore://common/product/0001015972?view_type=install` — 허브는 안드로이드 크롬·삼성 인터넷에서 `intent://common/product/0001015972?view_type=install#Intent;scheme=onestore;package=com.skt.skaf.A000Z00040;S.browser_fallback_url=<허브>?ones=lotto;end` 로 원스토어 앱을 바로 연다. (게임 4종의 `intent://onesto.re/oneplay/{PID}` 는 Web 상품 전용 경로라 이 앱에는 쓰지 않는다.)
- 폐기/부적합 확인(2026-12-28 이 작업 환경 기준): `https://onesto.re/0001015972` → 308 `m.onestore.net/url/urlMapping` → `m.onestore.net/en/…` (`ERR601` 오류 안내), `https://onesto.re/0001015972/` → `urlMapping.omp?param=0001015972/`(오류 안내), `https://onesto.re/oneplay/0001015972` → `about/oneplay`(Web 게임 소개), `https://onestore.co.kr/userpoc/apps/view?pid=0001015972` → 404.
- 원스토어 링크 리졸버 `https://m.onestore.co.kr/mobilepoc/url/urlMapping.omp?param=0001015972` 는 같은 상세 페이지(`initUrl //m.onestore.co.kr/v2/ko-kr/app/0001015972?scYn=Y`)·딥링크(`onestore://common/product/0001015972`)로 확인된다.
- 앱 카드는 웹 버전이 없어 서브 버튼이 `원스토어 상세 페이지 ↗` 로 바뀌고(PC·인앱에서는 이 링크로 유도), 카톡 안드로이드에서는 기존처럼 `[외부 브라우저로 열기 ↗]` 를 쓴다.

### 원스토어 게임 상세 직행 링크 (2026-12-26 공기계 SM-F721N 실기기 검증)

- AI 게임(Web 상품)의 원스토어 앱 게임 상세 화면 **공유** 링크는 `https://onesto.re/oneplay/{PID}` 입니다 — 골프 `0001015846` · 카페 `0001015847` · 정리 퍼즐 `0001016001` · 인생 2회차 `0001016035`(2026-12-26 검증완료·판매중, 허브 직행 전환).
- 공유 주소는 모바일 브라우저에서 `m.onestore.co.kr/mobilepoc/url/urlMapping.omp?param=oneplay/{PID}` 로 넘어가고, 그 페이지가 쓰는 원스토어 앱 딥링크는 `onestore://common/oneplay/webgame/detail/{PID}` 입니다(앱 내부 전용 — 외부에서 스킴을 직접 호출하면 상세 조회 `응답코드 1` 오류).
- 그래서 허브는 안드로이드 크롬·삼성 인터넷에서 `intent://onesto.re/oneplay/{PID}#Intent;scheme=https;package=com.skt.skaf.A000Z00040;S.browser_fallback_url=…;end`로 원스토어 앱에 공유 링크를 직접 넘겨 **해당 게임의 원스토어 상세 화면**으로 바로 들어갑니다(골프·카페·정리 퍼즐 3종 실기기 확인, 인생 2회차는 같은 경로로 2026-12-26 판매중 전환). 앱 미설치 시 `?ones=게임` 폴백 주소로 돌아와 안내 시트를 띄우고, 앱이 열려 페이지가 뒤로 간 경우에는 돌아와도 시트를 띄우지 않습니다(`document.hidden` 검사).
- 크롬 주소창에 `https://onesto.re/oneplay/{PID}` 를 직접 입력하면 앱링크 자동 연결이 되지 않아 ONEplay 소개 페이지로 떨어지므로, 허브 버튼은 intent 경로를 씁니다. PC·아이폰에서는 안내 시트에서 `웹에서 바로 하기`로 유도합니다.
- **인앱 브라우저(카톡 등) 대응 (허브 v6)**: 원스토어 공유 링크(`onesto.re/oneplay/…`)를 카톡 대화방에 직접 보내면 카톡 인앱 브라우저가 앱을 못 열고 `m.onestore.co.kr` 의 「원스토어앱 설치하기」 페이지를 열어 버리므로, 카톡 공유는 **허브 주소**(`https://byeongcheol2112-ops.github.io/piggmong-games/`)로 보냅니다. 허브를 카톡으로 열면(`KAKAOTALK` UA) 맨 위에 `[카톡 안에서 보고 있어요 · 외부 브라우저로 열기 ↗]` 바가 뜨고(`kakaotalk://web/openExternal?url=…` — 카카오 비공식 스킴, 안드로이드·아이폰 모두 동작 보고), `[원스토어에서 열기]`는 카톡 WebView 가 지원하는 `intent://…package=com.skt.skaf.A000Z00040;S.browser_fallback_url=<허브>?ones=게임;end` 로 원스토어 앱을 바로 시도합니다. 앱이 없거나 안 열리면 `?ones=게임` 폴백 또는 안내 시트(인앱 안내 한 줄 + `[외부 브라우저로 열기 ↗]` + `[웹에서 바로 하기 →]`)가 뜹니다. 인스타·네이버·페이스북·틱톡 등 다른 인앱 브라우저와 이름 없는 웹뷰(`; wv)`)는 intent 가 막힐 수 있어 onesto.re https 로 직접 보내지 않고 안내 시트의 `우하단 ⋮ → 다른 브라우저로 열기` 안내를 띄웁니다.
- 폐기한 규격: `onestore://common/product/{PID}`(일반 APK 상품용) → AI 게임에서는 원스토어 **메인 화면**으로 떨어졌음.
- 카드 버튼은 `원스토어에서 열기`가 메인 CTA(높이 56px·금색 그라데이션)이고, `웹에서 바로 하기`는 그 아래 작은 서브 버튼(높이 36px·연한 테두리)입니다.

- 골프: <https://byeongcheol2112-ops.github.io/piggmong-games/golf/onestore/>
- 카페: <https://byeongcheol2112-ops.github.io/piggmong-games/cafe/onestore/>
- 정리 퍼즐: <https://byeongcheol2112-ops.github.io/piggmong-games/tidy/onestore/>
- 인생 2회차: <https://byeongcheol2112-ops.github.io/piggmong-games/life/onestore/>

원본 게임을 고친 뒤에는 `python3 tools/make_onestore.py`로 세 주소를 다시 만들고 함께 푸시합니다.
(golf·cafe `onestore/` 출력은 그대로 — tidy 전용 보상형 광고 래퍼만 tidy 쪽에 덧붙는다)
원스토어 앱 안(iframe)에서는 ONE store H5 Game SDK v1.2.0을 불러오고, 일반 브라우저에서 직접 열면 SDK 요청 없이 그대로 동작합니다.

### 인앱광고(IAA) 전면 광고 — 2026-12-25 연동

- API: `sdk.ads.showInterstitialAsync({ placementId })` → `{ status: "completed" | "failed", reason? }` (실패해도 reject 안 됨). 전면 광고는 콜백 서버(SSV) 불필요, 테스트 광고 ID 없음.
- 노출 지점(자연스러운 화면 전환에서 1회, 화면 전환은 즉시 진행하고 광고는 비동기):
  - 골프 `/golf/onestore/`: 결과 화면의 **환생하고 강화하기** 버튼(환생 시점)
  - 카페 `/cafe/onestore/`: 결과 화면의 **다시 오픈하기**(재오픈 시점) · 7일차 주간 정산의 **다음으로**(영업 마감 시점)
  - 정리 퍼즐 v2 `/tidy/onestore/`: 클리어 화면의 **다음 스테이지**·**한 번 더** · 힌트 보상형은 `sdk.ads.showRewardedAsync` 자리(`tidy.rewarded`, 발급 전에는 게임이 자체 대체 동작으로 힌트 즉시 지급)
- 과노출 방지: 첫 노출까지 15초 대기 · 연속 노출 최소 간격 90초 · 세션당 최대 6회 (`tools/onestore_ads.json`에서 조정).
- 안전한 폴백: SDK 미로드·일반 브라우저·미지원·지면 ID 미발급(빈 값)·`no_fill`·`ad_opt_out`·타임아웃·예외 모두 게임 진행을 막지 않는다.
- **활성화 순서**: ONEconsole [계정설정 > 정산정보] 등록·승인 → [상품현황 > Web 상품관리 > 기본정보 > 광고 적용 여부] `예` 저장 → [수익화 > 인앱 광고]에서 전면 광고 `ID 발급 요청`(영업일 평균 1일) → 받은 지면 ID를 `tools/onestore_ads.json`의 `golf.interstitial` / `cafe.interstitial` / `tidy.interstitial`(＋힌트 보상형은 `tidy.rewarded`)에 넣고 `python3 tools/make_onestore.py` → `git push origin main main:gh-pages`.

## 게임 추가·업데이트

1. 게임 폴더(`<이름>/index.html`)에 단일 HTML을 넣습니다. 외부 CDN·폰트 요청 없이 동작해야 합니다.
2. `index.html` 랜딩의 카드에서 준비 중 표시를 Live 카드로 바꿉니다.
3. 커밋 후 **`main`과 `gh-pages` 두 브랜치에 함께** 푸시하면 GitHub Pages가 자동 반영합니다(수십 초~1분).
   GitHub App 토큰이라 Pages API(`POST /pages`)를 못 쓰고, Pages 게시 소스가 `gh-pages` 브랜치라서 아래처럼 올려야 해요.

   ```bash
   git push origin main main:gh-pages
   ```

> 골프 게임 원본은 `work/mini-apps/golf-reincarnation/index.html`, 카페 원본은 `work/mini-apps/cafe-reincarnation/index.html`이며, 각 폴더의 `index.html`은 원본에 PWA 메타태그와 서비스워커 등록 스크립트만 추가한 복사본입니다(카페 복사본은 Pickle 앱용 74px 상단 여백을 뺀 상태). 게임 로직·저장값 키는 원본과 같습니다.
> 정리 퍼즐 `tidy/` v2는 `tools/tidy_v2_src/`(소스 조각) + `tools/tidy_v2_stages.py`(스테이지·솔버)로 `python3 tools/tidy_v2_build.py`가 단일 `tidy/index.html`을 생성합니다(외부 요청 0 · UI 문자열은 `STRINGS` 객체 `ko`/`en` 분리, `__T.setLang('en')`으로 1분 전환).
> v2는 폴리오미노 공간 패킹 퍼즐입니다 — 모든 스테이지의 해답을 정확 덮기 솔버로 검증하고, 힌트는 검증된 해답의 조각 하나를 정답 위치·회전으로 자동 배치합니다.
