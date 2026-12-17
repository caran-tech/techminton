# 태전테크민턴 공식 홈페이지 (1단계 · 공개 홈페이지)

대구 북구 태전동 **태전테크민턴**의 공개 홈페이지입니다. 정적 사이트(HTML/CSS/JS)로, GitHub Pages에 그대로 배포됩니다.
2단계 학부모 포털·관리자 화면은 이 저장소 위에 이어서 붙일 수 있도록 구성했습니다.

- 라이브 주소: https://caran-tech.github.io/taejeon-techminton/
- 저장소: caran-tech/taejeon-techminton

## 구성

```
index.html                 페이지 전체 (한 장)
assets/css/styles.css      디자인·반응형
assets/js/main.js          메뉴·스크롤·주소복사 등 (외부 라이브러리 없음)
assets/logo/logo.svg       로고 (헤더·풋터 공용, 밝은 배경용 아님)
assets/logo/logo-dark.svg  로고 (밝은 배경용 진한 버전)
assets/logo/favicon.svg    파비콘 원본 + favicon-32.png, apple-touch-icon.png
assets/img/                사진 (hero, 체육관, 라켓 비교, 수업·대회)
robots.txt, sitemap.xml    검색엔진 수집용
```

## 로고 교체 방법

로고 파일만 바꾸면 헤더·풋터에 한 번에 적용됩니다.

1. 새 로고를 **SVG**로 받았다면 `assets/logo/logo.svg` 를 같은 이름으로 덮어씁니다.
   (`index.html` 에 `<img src="assets/logo/logo.svg">` 두 곳: 헤더·풋터. 경로만 맞으면 됩니다.)
2. 새 로고가 **PNG/JPG**라면 `assets/logo/logo.png` 로 저장한 뒤 `index.html` 에서
   `assets/logo/logo.svg` 를 `assets/logo/logo.png` 로 바꿉니다. (아이콘은 `favicon.svg`·`apple-touch-icon.png` 교체)

> 현재 로고는 공식 `TECHMINTON` 워드마크(별이 O 자리)를 SVG로 다시 그린 임시본입니다.
> 공식 원본 파일을 받으면 위 방법으로 교체해 주세요.

## 내용 수정

- 문구·시간표·연락처: `index.html` 에서 해당 문장을 직접 수정합니다.
- 사진: `assets/img/` 에 같은 파일명으로 넣으면 그대로 반영됩니다.
- 수강료는 공개하지 않는 원칙이라 금액을 넣지 않았습니다.

## 배포

```bash
git add -A && git commit -m "홈페이지 수정" && git push
```

`main` 브랜치에 푸시하면 GitHub Pages가 몇 분 안에 자동 반영합니다.

## 검색 등록 (다음 단계로 남은 일)

- 네이버 서치어드바이저(https://searchadvisor.naver.com) → 사이트 등록 → `robots.txt`·`sitemap.xml` 제출
- Google Search Console(https://search.google.com/search-console) → URL 접두사 `https://caran-tech.github.io/taejeon-techminton/` 등록
- 네이버 플레이스·카카오맵에 홈페이지 주소 등록 (지도에서 바로 연결)
