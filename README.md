# 태전테크민턴 공식 홈페이지 (1단계 · 공개 홈페이지)

대구 북구 태전동 **태전테크민턴**의 공개 홈페이지입니다. 정적 사이트(HTML/CSS/JS)로, GitHub Pages에 그대로 배포됩니다.
2단계 학부모 포털·관리자 화면은 이 저장소 위에 이어서 붙일 수 있도록 구성했습니다.

- 라이브 주소: https://caran-tech.github.io/techminton/
- 저장소: caran-tech/techminton

## 구성

```
index.html                 페이지 전체 (한 장)
assets/css/styles.css      디자인·반응형
assets/js/main.js          메뉴·스크롤·주소복사 등 (외부 라이브러리 없음)
assets/logo/logo.svg       로고 (파란 배경용 · 흰 워드마크 + 골드 별 + 떨어지는 셔틀콕)
assets/logo/logo-dark.svg  로고 (흰 배경용 · 네이비 워드마크)
assets/logo/mark.svg       마름모 TM 엠블럼만 (파란 배경용) / mark-blue.svg (흰 배경용)
assets/logo/favicon.svg    파비콘 원본 + favicon-32.png, apple-touch-icon.png
tools/make_logo.py         로고 SVG 생성기 (엠블럼·워드마크·별·셔틀콕을 벡터로 다시 그림)
assets/img/                사진 (체육관, 라켓 비교, 수업·대회)
assets/video/              첫 화면 비교 영상 (badminton.mp4 · techminton.mp4) + 성장 변화 영상 자리 (growth.mp4)
tools/make_sample_videos.py 첫 화면 비교용 임시(샘플) 영상 생성기
robots.txt, sitemap.xml    검색엔진 수집용
```

## 로고

로고는 공식 로고(마름모 **TM 엠블럼** + `TECHMINT★N` 워드마크)를 사진에서 그대로 잘라 쓰지 않고
**벡터(SVG)로 다시 그렸습니다.** 창문 세로줄 같은 배경 요소는 들어가지 않습니다.

- 엠블럼: 마름모 외곽 + T·M 모노그램
- 워드마크: `TECHMINT` + 별(O 자리) + `N`
- 셔틀콕: 코르크가 아래, 깃털이 위를 향한 **떨어지는 모습**으로 배치 (요청 반영)

로고를 바꾸려면 `assets/logo/logo.svg`(파란 배경용)·`logo-dark.svg`(흰 배경용)를 같은 이름으로 덮어쓰면
헤더·풋터에 함께 적용됩니다. 파비콘은 `favicon.svg`·`apple-touch-icon.png`를 교체합니다.
모양을 손보려면 `python3 tools/make_logo.py` 로 다시 생성할 수 있습니다.

## 첫 화면 비교 영상

첫 화면 가운데에 **일반 배드민턴(성인 경기 1포인트) vs 테크민턴(학생 1포인트)** 영상이 나란히(모바일은 위아래로)
자동 반복 재생됩니다. 영상 위 라벨 배지와 소리 켜기/끄기 버튼은 `index.html` 의 `.cmp` 블록에 있습니다.

- 지금은 배치 확인용 **샘플 영상**입니다. 실제 영상이 준비되면 아래 두 파일만 같은 이름으로 덮어쓰면 바로 적용됩니다.
  - `assets/video/badminton.mp4` — 일반 배드민턴(성인) 1포인트
  - `assets/video/techminton.mp4` — 테크민턴(학생) 1포인트
- 권장: 16:9(1280×720), H.264 mp4, 6~10초, 2~3MB 이하, 소리는 없어도 됩니다(처음엔 음소거로 재생).
- 샘플 영상은 `python3 tools/make_sample_videos.py` 로 다시 만들 수 있습니다(사진에 줌·패닝 + ‘샘플 영상’ 자막).
- 실제 영상으로 바꾸면 첫 화면 아래 `※ 지금은 배치 확인용 샘플 영상입니다…` 문장은 지워 주세요.

## 성장 변화 영상

첫 화면(히어로 + 특징 요약 띠) 바로 아래 `#growth` 섹션에 학생 실력 성장 변화 영상 자리가 있습니다.
설명 섹션보다 먼저 결과를 보여 주는 위치입니다.

- 지금은 배치 확인용 **샘플 영상**(`assets/video/growth.mp4`)입니다. 수업 사진 4장으로 `01 처음 라켓 잡은 날 → 02 조금 지난 뒤 → 03 더 지난 뒤 → 04 현재 실력` 흐름을 만든 7.8초·16:9·무음 mp4입니다.
- 실제 편집 영상이 준비되면 `assets/video/growth.mp4` 만 같은 이름으로 덮어쓰면 바로 적용됩니다.
  그다음 `index.html` 의 `<figcaption class="growth__sample">샘플 자리 · 실제 성장 영상으로 교체 예정</figcaption>` 줄(과 위 주석)을 지우면 됩니다.
- 4단계 칩 문구는 `index.html` 의 `.growth__steps` 에서 직접 수정합니다.
- 샘플 영상은 `python3 tools/make_sample_videos.py` 의 `build_growth()` 로 다시 만들 수 있습니다.

## 내용 수정

- 문구·시간표·연락처: `index.html` 에서 해당 문장을 직접 수정합니다.
- 사진: `assets/img/` 에 같은 파일명으로 넣으면 그대로 반영됩니다.
- 수강료는 공개하지 않는 원칙이라 금액을 넣지 않았습니다.

## 배포

```bash
git add -A && git commit -m "홈페이지 수정" && git push
```

`main` 브랜치에 푸시하면 GitHub Pages가 몇 분 안에 자동 반영합니다.

## 검색 노출 상태

현재는 **검색에 노출되지 않도록 막아 둔 상태**입니다(지렌님 요청).
- `index.html` 헤드: `<meta name="robots" content="noindex, nofollow">`
- `robots.txt`: `User-agent: * / Disallow: /`

공개로 전환할 때는 이 두 곳만 되돌리고 `sitemap.xml` 주소를 다시 안내하면 됩니다.

## 검색 등록 (공개 전환 후 할 일)

- 네이버 서치어드바이저(https://searchadvisor.naver.com) → 사이트 등록 → `robots.txt`·`sitemap.xml` 제출
- Google Search Console(https://search.google.com/search-console) → URL 접두사 `https://caran-tech.github.io/techminton/` 등록
- 네이버 플레이스·카카오맵에 홈페이지 주소 등록 (지도에서 바로 연결)
