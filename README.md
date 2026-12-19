# 태전테크민턴 공식 홈페이지 (1단계 · 공개 홈페이지)

대구 북구 태전동 **태전테크민턴**의 공개 홈페이지입니다. 정적 사이트(HTML/CSS/JS)로, GitHub Pages에 그대로 배포됩니다.
2단계 학부모 포털·관리자 화면은 이 저장소 위에 이어서 붙일 수 있도록 구성했습니다.

- 라이브 주소: https://caran-tech.github.io/techminton/
- 저장소: caran-tech/techminton

## 구성

```
index.html                 페이지 전체 (한 장)
assets/css/styles.css      디자인·반응형
assets/js/config.js        설정값 (무료 체험 버튼 ON/OFF 스위치)
assets/js/main.js          메뉴·스크롤·영상 소리·주소복사 등 (외부 라이브러리 없음)
assets/logo/logo.svg       로고 (파란 배경용 · 흰 워드마크 + 골드 별 + 떨어지는 셔틀콕)
assets/logo/logo-dark.svg  로고 (흰 배경용 · 네이비 워드마크)
assets/logo/mark.svg       마름모 TM 엠블럼만 (파란 배경용) / mark-blue.svg (흰 배경용)
assets/logo/favicon.svg    파비콘 원본 + favicon-32.png, apple-touch-icon.png
tools/make_logo.py         로고 SVG 생성기 (엠블럼·워드마크·별·셔틀콕을 벡터로 다시 그림)
tools/verify.py            Playwright 렌더링 점검 (데스크톱 1280 · 모바일 390 · 360 · 무료 체험 ON/OFF · 비교표 모바일 좌우 2칸 검사)
tools/deploy.sh            저장소 푸시 + Pages 상태 확인
assets/img/                사진 (체육관, 라켓 비교, 수업·대회)
assets/video/              첫 화면 비교 영상 (badminton.mp4 · techminton.mp4) + 성장 변화 영상 자리 (growth.mp4)
tools/make_sample_videos.py 샘플 영상 생성기 (비교 2개 · 성장 1개)
robots.txt, sitemap.xml    검색엔진 수집용
```

## 페이지 흐름 (2026-12-19 개편 · 잼코딩 전략 + 필하모니 스타일)

**결과를 먼저 보여 주고(잼코딩), 사진과 짧은 문구로 한눈에(필하모니)** 읽히도록 정리했습니다.

1. **첫 화면(Hero)** — 결과 문장 `태전테크민턴은 실력으로 보여줍니다` + 일반 배드민턴·테크민턴 1포인트 비교 영상 2개 + 핵심 성과 요약 스트립(`5~10분` · `14년` · `1·2·3부` · `전 타임 셔틀`) + 신청 버튼
2. **`#growth` 실력 변화** — 제목과 성장 변화 영상만 (설명 칩 없음)
3. **`#field` 수업·성과·현장** — 리그·급수대회·수업 사진 6장 (사진 중심 그리드)
4. **`#about` 체육관 소개** — 관장 프로필 사진 + 짧은 인사 + "왜 스텝부터" 차이 카드 + 특징 4카드 + 체육관 사진 4장 + 지도자 이력(접기)
5. **`#techminton` 테크민턴이란?** — 라켓 비교 사진 + 핵심 3가지 + 비교표(데스크톱은 3열 표 `구분 | 테크민턴 | 일반 배드민턴`, 640px 이하는 가로 스크롤 없이 항목 제목 아래 좌우 2칸 `테크민턴 | 일반 배드민턴` 비교 카드)
6. **`#curriculum` 수업·커리큘럼** — 50분 3단계 카드 + 주요 교육 내용 + 훈련 포인트(접기) + 수업 사진 3장
7. **`#schedule` 시간표·셔틀** — 1·2·3부 시간 카드(1부 17:30 · 2부 19:00 · 3부 20:30, 전 타임 셔틀) + 셔틀·수강료 안내
8. **`#location` 오시는 길·문의** — 주소·전화·주차·블로그·시간 + 지도 카드 + 상담 신청 밴드(`.cta-band`)

모바일 하단 고정 바(`.quickbar`)와 헤더, 상담 신청 밴드, 첫 화면에 모두 **입관 상담 신청 · 무료 체험 신청** 버튼이 있습니다. 두 버튼 모두 `tel:053-312-7747` 전화 연결입니다.

## 무료 체험 버튼 ON / OFF 스위치

`assets/js/config.js` 의 값 **하나**만 바꾸면 됩니다.

```js
window.TECHMINTON_CONFIG = {
  FREE_TRIAL_ENABLED: true   // true = 표시, false = 숨김(입관 상담 버튼만)
};
```

- 무료 체험 버튼 요소에는 모두 `data-free-trial` 속성이 붙어 있고, `<html data-free-trial="on|off">` 값에 따라 CSS가 보임/숨김을 처리합니다.
- 꺼도 레이아웃이 어색하지 않게: 모바일 하단 바·상담 밴드는 입관 상담 버튼이 전체 폭으로 채워지고, 첫 화면 버튼은 넓어지며, 헤더에는 입관 상담 버튼만 남습니다.
- **런타임 전환(2단계 Firebase 관리자 스위치 연동용)**:
  - `window.TM.setFreeTrial(false)` / `window.TM.setFreeTrial(true)` 를 호출하면 즉시 반영됩니다.
  - 현재 상태는 `window.TM.getFreeTrial()` 로 확인합니다.
  - 관리자 화면에서 Firebase 설정 문서(예: `config/site`의 `freeTrialEnabled`)를 읽어 위 함수를 호출하면 됩니다.
- 확인 방법: `python3 tools/verify.py <URL> shots <label>` — ON 상태 스크린샷과 `window.TM.setFreeTrial(false)` OFF 상태(`*-off-*.png`)를 함께 검증합니다.

## 첫 화면 비교 영상

첫 화면 가운데에 **일반 배드민턴(성인 경기 1포인트) vs 테크민턴(학생 1포인트)** 영상이 나란히(모바일은 위아래로)
자동 반복 재생됩니다. 영상 위 라벨 배지와 소리 켜기/끄기 버튼은 `index.html` 의 `.cmp` 블록에 있습니다.

- 지금은 배치 확인용 **샘플 영상**입니다. 실제 영상이 준비되면 아래 두 파일만 같은 이름으로 덮어쓰면 바로 적용됩니다.
  - `assets/video/badminton.mp4` — 일반 배드민턴(성인) 1포인트
  - `assets/video/techminton.mp4` — 테크민턴(학생) 1포인트
- 권장: 16:9(1280×720), H.264 mp4, 6~10초, 2~3MB 이하, 소리는 없어도 됩니다(처음엔 음소거로 재생).
- 샘플 영상은 `python3 tools/make_sample_videos.py` 로 다시 만들 수 있습니다(사진에 줌·패닝 + ‘샘플 영상’ 자막).
- 실제 영상으로 바꾸면 첫 화면 아래 `※ 지금은 배치 확인용 샘플 영상입니다…` 문장(`.cmp__note`)은 지워 주세요.

## 성장 변화 영상

첫 화면(히어로) 바로 아래 `#growth` 섹션에 학생 실력 성장 변화 영상 자리가 있습니다.
설명 섹션보다 먼저 결과를 보여 주는 위치입니다.

- 지금은 배치 확인용 **샘플 영상**(`assets/video/growth.mp4`)입니다. 수업 사진 4장으로 성장 흐름을 만든 7.8초·16:9·무음 mp4입니다(샘플 영상 자체에 단계 자막이 들어가 있음).
- 섹션 구성은 eyebrow(`실력 변화`) + 제목 + 영상만 둡니다(단계 설명 칩·영상 좌상단 배지·리드 문구 없음).
- 실제 편집 영상이 준비되면 `assets/video/growth.mp4` 만 같은 이름으로 덮어쓰면 바로 적용됩니다.
  그다음 `index.html` 의 `<figcaption class="growth__sample">샘플 자리 · 실제 성장 영상으로 교체 예정</figcaption>` 줄(과 위 주석)을 지우면 됩니다.
- 샘플 영상은 `python3 tools/make_sample_videos.py` 의 `build_growth()` 로 다시 만들 수 있습니다.

## 내용 수정

- 문구·시간표·연락처: `index.html` 에서 해당 문장을 직접 수정합니다.
- 사진: `assets/img/` 에 같은 파일명으로 넣으면 그대로 반영됩니다.
- 수강료는 공개하지 않는 원칙이라 금액을 넣지 않았습니다.
- 원생 이름·연락처 등 개인정보는 싣지 않습니다.
- 무료 체험 버튼 표시: `assets/js/config.js` 의 `FREE_TRIAL_ENABLED`.

## 배포

```bash
git add -A && git commit -m "홈페이지 수정" && git push
```

`main` 브랜치에 푸시하면 GitHub Pages가 몇 분 안에 자동 반영합니다.
(푸시 후 `gh api /repos/caran-tech/techminton/pages --jq .status` 로 `built` 확인)

## 검증

```bash
python3 tools/verify.py https://caran-tech.github.io/techminton/ shots live
```

- 데스크톱 1280×800 · 모바일 390×844 · 360×780 스크린샷(`shots/<label>-*.png`), 콘솔/요청 오류, 가로 넘침, noindex 확인
- `#techminton` 비교표: 데스크톱 3열 표 유지 / 모바일은 좌우 2칸 나란히 배치·내부 가로 넘침 0인지 자동 점검(`compare` 항목)
- 무료 체험 ON/OFF 스위치(`window.TM.setFreeTrial(false)` → OFF 스크린샷)
- 영상 자동 재생·이미지 로드·주소/전화/시간표 문구 확인

## 검색 노출 상태

현재는 **검색에 노출되지 않도록 막아 둔 상태**입니다(지렌님 요청).
- `index.html` 헤드: `<meta name="robots" content="noindex, nofollow">`
- `robots.txt`: `User-agent: * / Disallow: /`

공개로 전환할 때는 이 두 곳만 되돌리고 `sitemap.xml` 주소를 다시 안내하면 됩니다.

## 검색 등록 (공개 전환 후 할 일)

- 네이버 서치어드바이저(https://searchadvisor.naver.com) → 사이트 등록 → `robots.txt`·`sitemap.xml` 제출
- Google Search Console(https://search.google.com/search-console) → URL 접두사 `https://caran-tech.github.io/techminton/` 등록
- 네이버 플레이스·카카오맵에 홈페이지 주소 등록 (지도에서 바로 연결)
