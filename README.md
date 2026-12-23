# 피그몽 게임즈 (piggmong-games)

설치 없이 링크로 바로 즐기는 무료 미니 게임 모음입니다. GitHub Pages로 배포됩니다.

- 사이트: <https://byeongcheol2112-ops.github.io/piggmong-games/>
- 골프: <https://byeongcheol2112-ops.github.io/piggmong-games/golf/>
- 카페: <https://byeongcheol2112-ops.github.io/piggmong-games/cafe/>

## 구성

| 경로 | 내용 |
| --- | --- |
| `index.html` | 게임 선택 랜딩 화면 |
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
| `tools/qa_onestore_local.py` | 원스토어 페이지 로컬 QA (직접 접속·가짜 원스토어 호스트 iframe) |

## 원스토어 Web 상품 실행 주소

- 골프: <https://byeongcheol2112-ops.github.io/piggmong-games/golf/onestore/>
- 카페: <https://byeongcheol2112-ops.github.io/piggmong-games/cafe/onestore/>

원본 게임을 고친 뒤에는 `python3 tools/make_onestore.py`로 두 주소를 다시 만들고 함께 푸시합니다.
원스토어 앱 안(iframe)에서는 ONE store H5 Game SDK v1.2.0을 불러오고, 일반 브라우저에서 직접 열면 SDK 요청 없이 그대로 동작합니다.

## 게임 추가·업데이트

1. 게임 폴더(`<이름>/index.html`)에 단일 HTML을 넣습니다. 외부 CDN·폰트 요청 없이 동작해야 합니다.
2. `index.html` 랜딩의 카드에서 준비 중 표시를 Live 카드로 바꿉니다.
3. 커밋 후 **`main`과 `gh-pages` 두 브랜치에 함께** 푸시하면 GitHub Pages가 자동 반영합니다(수십 초~1분).
   GitHub App 토큰이라 Pages API(`POST /pages`)를 못 쓰고, Pages 게시 소스가 `gh-pages` 브랜치라서 아래처럼 올려야 해요.

   ```bash
   git push origin main main:gh-pages
   ```

> 골프 게임 원본은 `work/mini-apps/golf-reincarnation/index.html`, 카페 원본은 `work/mini-apps/cafe-reincarnation/index.html`이며, 각 폴더의 `index.html`은 원본에 PWA 메타태그와 서비스워커 등록 스크립트만 추가한 복사본입니다(카페 복사본은 Pickle 앱용 74px 상단 여백을 뺀 상태). 게임 로직·저장값 키는 원본과 같습니다.
