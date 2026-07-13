# SsenbAI — Paper & Ink 디자인 핸드오프

> Claude Code 등 구현 도구에 그대로 전달하는 단일 문서. 프로토타입(`*.dc.html`)과 동일한 토큰·규칙입니다.
> 룩의 정체성: **흰 종이 위 잉크, 헤어라인 구조, 3–8px 각진 라운드, 코랄 CTA 1개, 태그 칩 색상.**

---

## 1. 폰트 (완성도의 절반 — 반드시 이대로)

### 로드 태그 (HTML `<head>`)
```html
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Noto+Sans+KR:wght@400;500;600;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/static/pretendard.min.css">
```

### 스택 + 전역 리셋 (CSS)
```css
body {
  font-family: Inter, Pretendard, 'Noto Sans KR', -apple-system, BlinkMacSystemFont,
               'Segoe UI', Helvetica, Arial, sans-serif;
  color: #37352F;              /* 순검정(#000) 금지 — 웜 근검정 */
  background: #FFFFFF;
  -webkit-font-smoothing: antialiased;
  word-break: keep-all;        /* 한글 단어 중간 줄바꿈 방지 */
  text-rendering: optimizeLegibility;
}
a { color: #37352F; text-decoration: none; }
a:hover { color: #EB5757; }
```

- 라틴·숫자 = **Inter**, 한글 = **Pretendard**(1순위) → **Noto Sans KR**(폴백). 두 패밀리 모두 400/500/600/700만 사용.
- 시스템 고딕(Apple SD Gothic Neo 등)으로 폴백되면 자간·무게가 무너져 "볼품없어"집니다 — Pretendard 로드 확인 필수.

### 타이포 스케일 (음수 자간이 핵심)
| 토큰 | size | weight | line-height | letter-spacing | 용도 |
|---|---|---|---|---|---|
| display-1 | 56px | 700 | 1.05 | **-1.25px** | 히어로 헤드라인 |
| display-2 | 44px | 700 | 1.08 | **-0.875px** | 페이지 타이틀, CTA 밴드 |
| heading-1 | 36px | 700 | 1.15 | **-0.5px** | 섹션 헤드라인 |
| heading-2 | 28px | 700 | 1.2 | **-0.25px** | 서브 섹션, 학습 페이지 제목 |
| heading-3 | 20px | 600 | 1.3 | -0.1px | 카드 그룹 제목, 본문 소제목 |
| title | 17px | 600 | 1.4 | 0 | 카드 제목 |
| body-md | 16px | 400 | 1.55 | 0 | 기본 본문 (학습 산문은 1.7) |
| body-sm | 14px | 400 | 1.5 | 0 | UI 텍스트, 내비 링크 |
| button | 14px | 500 | 1 | 0 | 버튼 라벨 (히어로는 16px) |
| caption | 13px | 400 | 1.45 | 0 | 바이라인, 각주 |
| tag | 12px | 500 | 1.2 | 0 | 태그 칩 — **문장 대문자·자간 금지** |
| eyebrow | 12px | 600 | 1.3 | **+1px, UPPERCASE** | 섹션 라벨 (유일한 대문자) |

- 위계는 크기보다 **700 vs 400 무게 대비 + 회색 램프**로 만듭니다.
- 코드·출력: `'SF Mono', Menlo, Consolas, monospace` 13~13.5px.

---

## 2. 컬러 토큰

```css
:root {
  /* 표면 */
  --canvas: #FFFFFF;         /* 페이지·카드 기본 — 마케팅 캔버스는 항상 순백 */
  --canvas-soft: #F7F6F3;    /* 웜 크림 — 앱 표면·사이드바·콜아웃·표 헤더 (섹션 배경 금지) */
  --hairline: #E9E9E7;       /* 1px 경계·구분선 — 구조의 주역 */
  --border-input: #D3D1CB;   /* 입력 필드·세컨더리 버튼 테두리 */

  /* 잉크 */
  --ink: #37352F;            /* 제목·본문 */
  --ink-secondary: #787774;  /* 보조 카피 */
  --ink-muted: #9B9A97;      /* 바이라인·메타 */
  --ink-faint: #C4C3C0;      /* 플레이스홀더·번호 */

  /* 액션 */
  --primary: #EB5757;        /* 코랄 — 마케팅 CTA, 뷰당 1개 */
  --primary-active: #D64545;
  --ink-solid: #191919;      /* 검정 버튼 — 반복·보조 CTA */
  --app-accent: #2EAADC;     /* 앱(제품 UI) 내부 액션 전용 — 코랄과 같은 화면 금지 */
  --app-accent-active: #2795C2;

  /* 시맨틱 */
  --success: #0F7B6C;  --warning: #D9730D;  --danger: #E03E3E;
}
```

### 태그 칩 페어 (배경/글자 — 범주 색은 오직 여기)
| 이름 | bg | text | SsenbAI 용례 |
|---|---|---|---|
| gray | #EBECED | #64645F | AI필수, 기본 칩, 개수 |
| brown | #E9E5E3 | #64473A | GNN |
| orange | #FAEBDD | #D9730D | ML, 코어 단계 |
| yellow | #FBF3DB | #DFAB01 | 검수 중, 중급 |
| green | #DDEDEA | #0F7B6C | 학습 가능, 완료, 입문, 오픈소스 |
| blue | #DDEBF1 | #0B6E99 | CV, 공부 중, 필수, 산업 |
| purple | #EAE4F2 | #6940A5 | NLP/LLM, 연구, 수학 트랙 |
| pink | #F4DFEB | #AD1A72 | RL, 중요 |
| red | #FBE4E4 | #E03E3E | 심화, hot 배지(trend) |

### 하이라이트 칩 / 데이터 바 (포화 팔레트 — 장식 전용)
`#2F80ED`(blue) · `#219653`(green, 진도 바) · `#F2994A`(orange) · `#EB5757`(red) · `#9B51E0`(purple)
— 흰 글자, 헤드라인 속 한 단어 감싸기(회전 -1°~+1.5°, radius 6px), 차트 바에만. 버튼·링크 금지.

---

## 3. 형태 · 깊이 · 간격

```css
/* 라운드 — 필 금지가 브랜드 */
--r-xs: 3px;   /* 태그 칩, 칸반 카드, 앱 버튼 */
--r-sm: 4px;   /* 마케팅 버튼, 입력 필드 */
--r-md: 6px;   /* 콜아웃, 팝오버, 하이라이트 칩 */
--r-lg: 8px;   /* 카드, 스크린샷 프레임, 패널 */
--r-full: 9999px; /* 아바타·신호등 점·상태 점만 — 버튼/배지/카드 절대 금지 */

/* 그림자 — 작고 정직하게, 항상 1px 링과 함께 */
--sh-card:   rgba(15,15,15,0.06) 0 0 0 1px, rgba(15,15,15,0.06) 0 2px 4px;
--sh-raised: rgba(15,15,15,0.05) 0 0 0 1px, rgba(15,15,15,0.08) 0 3px 6px, rgba(15,15,15,0.06) 0 9px 24px;
--sh-modal:  rgba(15,15,15,0.05) 0 0 0 1px, rgba(15,15,15,0.1) 0 3px 6px, rgba(15,15,15,0.2) 0 9px 24px;

/* 간격 (4px 그리드) */
--s-xxs: 4px; --s-xs: 8px; --s-sm: 12px; --s-md: 16px; --s-lg: 24px; --s-xl: 32px; --s-xxl: 48px;
```

- 컨테이너: 1080~1200px 중앙 정렬. 학습 본문 측정폭 720px.
- 대부분의 카드는 그림자 없이 `1px var(--hairline)` 테두리만. 그림자는 진짜 떠 있는 것(스크린샷 프레임·칸반 카드·모달)에만.

---

## 4. 컴포넌트 규칙 (요약)

- **버튼**: 코랄 `--primary` 8×16(콤팩트)/12×24(히어로), radius 4px · 검정 `--ink-solid` radius 8px, 10×20 · 보더드(흰 바탕+`--border-input`) radius 4px · 앱 버튼 `--app-accent` radius 3px, 4×10~8×12. **필 버튼 없음.**
- **내비**: 흰 배경, 워드마크+로고(검정 Ss, radius 6px) 좌, 링크 14px 중앙(현재 페이지는 `--ink-muted`), 우측 로그인 텍스트 + 코랄 CTA.
- **태그 칩**: 2×6 padding, radius 3px, 12px/500, 문장체.
- **스크린샷 프레임**: mac 창 크롬 — 신호등 점(#EB5757/#F2C94C/#27AE60, 10px 원) + 타이틀 바, radius 8px, `--sh-raised`.
- **콜아웃**(왜 배우나요/한 줄 정리): `--canvas-soft` 배경 + 헤어라인, radius 6px, 라벨만 코랄 700.
- **공식 카드**: 흰 카드 + 헤어라인, 수식 중앙(KaTeX), "쉽게 말하면 —" 한 줄, 기호표 grid.
- **세그먼트 컨트롤**(시각자료 상태/기간): 크림 트랙 + 활성 = 흰 배경 + `--sh-card` + 700.
- **진도 바**: 5px 트랙 `#EBECED`, 채움 `#219653`, radius 2px, % 라벨.
- **하이라이트 헤드라인 칩**: 섹션당 1회만.
- **일러스트**: 흑백 라인 아트만, 프레임 없이 흰 캔버스 위 직접 배치 (`assets/mascot-web.png`).

## 5. Don't (한 줄씩)

필 셰이프 금지 · 캔버스 틴트 금지(크림은 컴포넌트 표면) · 코랄+앱블루 동일 화면 금지 · 태그색으로 버튼/링크 금지 · 큰 소프트 섀도 금지 · 태그 칩 대문자 금지 · 그라디언트/컬러 일러스트 금지 · 코랄은 뷰당 1개.

---

## 6. 페이지 인벤토리 (프로토타입 파일 ↔ 라우트)

| 파일 | 라우트 | 비고 |
|---|---|---|
| Home.dc.html | / | 히어로=제품 스크린샷(mac 창), CTA 밴드=마스코트+검정 버튼 |
| Curriculum.dc.html | /curriculum | 좌 5단계 흐름 맵(단계별 컨테이너) + 우 과목 상세(챕터 브리핑·진도) |
| Section.dc.html | /lessons/{id}/s/{n} | 크림 사이드바 목차 + 720px 본문, KaTeX, 프레임 상태 버튼, 코드+출력 |
| News.dc.html | /news | "Tech 뉴스" — 좌 리스트(4.5) + 우 상시 열람(5.5), 기간 세그먼트 |
| Login/Signup.dc.html | /login /signup | 420px 카드, 검정 CTA, 소셜 4종 |
| Account.dc.html | /me | 계정 관리/일일 활동(히트맵) 탭 |
| Admin.dc.html | /admin | 크림 데스크 + 검수 칸반(3px 카드) + 최근 편집 표 |
