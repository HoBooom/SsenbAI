# SsenbAI Design System (v2)

> **문서 성격:** SsenbAI 학습 플랫폼의 시각 시스템 명세 (현행 v2 디자인 기준)
> **적용 기준 파일:** `SsenbAI v2.dc.html` (홈), 이후 확장되는 모든 학습자용 화면
> **이전 버전:** v1은 애플식 미니멀(단일 블루·화이트/파치먼트/다크). v2는 **밝고 친근한 코딩 교육 플랫폼** 방향으로 전환 — 무거운 디스플레이 타이포, 파스텔 카드, 손그림 장식, 추상 도형 일러스트.

## Overview

SsenbAI v2는 "GPU 없이 손으로 체화하는 AI 교육"이라는 성격을 **밝고 자신감 있는 부트캠프형 랜딩** 언어로 표현한다. 핵심은 세 가지다.

1. **무거운 디스플레이 헤드라인** — Black Han Sans의 두꺼운 포스터형 제목이 각 섹션의 앵커. 본문은 Noto Sans KR로 차분하게 받친다.
2. **파스텔 카드 + 선명한 블루** — 옐로·그린·블루 파스텔 카드가 리듬을 만들고, 단 하나의 선명한 블루(`#3B5BFF`)가 모든 액션을 담당한다.
3. **친근한 장식** — 손그림 화살표, 추상 "코드 창" 패널, 마일스톤 경로, 플로팅 스탯/칩, 점 텍스처. 저작권 있는 3D 일러스트·사진 대신 **CSS 도형 + 라인 아이콘 + 스켈레톤**으로 느낌을 낸다.

밀도는 중간. 각 섹션은 넉넉한 여백(상하 84–92px) 위에 헤드라인 → 서브카피 → 카드/도형 순으로 쌓인다. 배경은 섹션마다 부드러운 파스텔 그라데이션 밴드로 전환되며, 이 색 전환이 섹션 구분선을 대신한다.

**핵심 특징**
- 두꺼운 디스플레이 캡스( Black Han Sans ) + 깔끔한 본문( Noto Sans KR )의 2폰트 대비.
- 단일 액션 블루 `#3B5BFF`. 파스텔(옐로/그린/블루)은 카드 표면색이지 액션색이 아니다.
- 카드·패널은 큰 라운드(18–30px)와 **부드러운 그림자**. v1과 달리 카드에도 옅은 그림자를 허용한다.
- 손그림 화살표·점 텍스처·추상 코드창 등 **친근한 장식 모티프**가 브랜드 개성을 만든다.
- 영문 대문자 아이브로우( `POPULAR LESSONS`, `WHY SSENBAI` )가 한글 제목 위에 얹혀 리듬과 위계를 준다.

---

## Colors

### Brand & Accent
- **Action Blue** (`primary` — `#3B5BFF`): 유일한 액션색. 모든 버튼·링크·아이브로우·아이콘 강조·포커스·활성 상태. Tweak으로 4종 교체 가능(`#3B5BFF` 기본 / `#4F46E5` 인디고 / `#2563EB` 로열 / `#0EA5A5` 틸).
- **Deep Blue** (`footer` — `#2B49E6`): 푸터 배경 등 넓은 블루 면.
- **Blue Panel Gradient**: `linear-gradient(155deg, #3B5BFF, #6E86FF)` — 히어로 제품 패널, 커뮤니티 패널.
- **Banner Gradient**: `linear-gradient(120deg, #3B5BFF, #5B78F0)` — 하단 CTA 배너.
- **Logo/Icon Gradient**: `linear-gradient(150deg, #3B5BFF, #7C4DFF)` — 로고 마크, 스파크 아이콘 박스.

### Surface — 파스텔 카드
- **Card Yellow** (`#FBE7BC`): 파스텔 옐로/피치 카드.
- **Card Green** (`#D3E8C5`): 파스텔 그린 카드.
- **Card Blue** (`#D9E6FF`): 파스텔 블루 카드.
- 세 색은 인기 레슨 정보카드, Why 카드 하단 밴드에서 순환하며 리듬을 만든다.

### Surface — 배경 밴드 (섹션 그라데이션)
- **Hero**: `linear-gradient(180deg, #E9F0FF 0%, #F3F0FF 46%, #FFFFFF 100%)`
- **Why**: `linear-gradient(180deg, #FFFFFF, #FBF3E9)` (화이트→크림)
- **Guidance/Community**: `linear-gradient(180deg, #FBF3E9, #EAF4EE)` (크림→민트)
- **White** (`#FFFFFF`): 인기 레슨·실력 다지기·후기 섹션의 기본 캔버스.
- 규칙: 파스텔 밴드와 화이트를 번갈아 배치하고, 색 전환 자체를 섹션 구분으로 쓴다(하드 보더 금지).

### Surface — 다크 코드 패널
- **Code Panel** (`#20242E` 기본, 변주 `#1F2430` / `#2B3550` / `#3A2B50`): 사진·일러스트 대신 쓰는 추상 "코드 창" 패널 배경. 상단에 트래픽 도트, 아래로 스켈레톤 바.

### Text
- **Ink** (`#14161B`): 모든 제목·강조 텍스트.
- **Body Base** (`#15171C`): 기본 본문 잉크.
- **Body** (`#2C333F`): 리스트/불릿 본문.
- **Body Soft** (`#5B6472`): 서브카피·설명.
- **Muted** (`#6B7280` / `#8A93A3`): 캡션·메타·플레이스홀더.
- **On-Blue**: `#FFFFFF` 및 `rgba(255,255,255,0.9)` (블루 면 위 서브카피), `rgba(255,255,255,0.6)` (푸터 미세문구).

### Tints — 아이콘 박스 / 칩 배경
- **Blue Tint** (`#E7ECFF`) + dot `#3B5BFF`
- **Amber Tint** (`#FBEFD6`) + dot `#E5A83B`
- **Green Tint** (`#E1F0DA`) + dot `#3FA45B`
- 불릿 체크 아이콘 박스는 항상 Blue Tint(`#E7ECFF`) 위 블루 체크.

### Hairlines & Borders
- **Nav divider** `#EEF0F4` · **Chip/soft border** `#E3E8F2` · **Pill border** `#DFE4EE` · **Outline button** `#D8DDE8` · **Code chip** `#ECECEC`.
- 경계는 얇은 헤어라인 1px. 카드 구분은 그림자·표면색으로, 하드 라인은 최소화.

### 액센트 소품 색
- **Traffic dots**: `#ff5f57` / `#febc2e` / `#28c840` (코드 창 상단).
- **Flag/Star**: `#FBBF24` (마일스톤 깃발, 스파크).
- **Avatar gradients** (겹친 아바타·후기 아바타): `#FF7A59→#FBBF24`, `#3B5BFF→#7C4DFF`, `#28C840→#9DE5A0`, `#F857A6→#FF7A59`.

### 그라데이션 사용 원칙
v1과 반대로 **그라데이션을 적극 사용**한다. 단, 두 종류만:
1. **섹션 배경 밴드**(부드러운 파스텔, 세로 방향).
2. **브랜드 블루 서라이스**(히어로/배너/로고, 사선 방향 `#3B5BFF→#6E86FF/#5B78F0/#7C4DFF`).
장식용 무지개·과채도 그라데이션은 금지.

---

## Typography

### Font Family
- **Display**: `'Black Han Sans', sans-serif` — 한글/영문 모두 두꺼운 포스터형. 단일 웨이트(400이지만 시각적으로 900급). 히어로·섹션 제목·로고·후기 제목 등 큰 캡스에만.
- **Body / UI**: `'Noto Sans KR', system-ui, sans-serif` — 웨이트 400/500/700/900. 본문·버튼·서브헤딩·라벨·캡션 전부.
- **Mono** (코드 모티프): `ui-monospace, SFMono-Regular, Menlo, monospace` — 제품 카드·코드칩·파일명 라벨.
- 로딩: `https://fonts.googleapis.com/css2?family=Black+Han+Sans&family=Noto+Sans+KR:wght@400;500;700;900&display=swap`

### Hierarchy

| 토큰 | 폰트 | 크기 | 웨이트 | 행간 | 자간 | 용도 |
|---|---|---|---|---|---|---|
| `hero-display` | Black Han Sans | 60px | 400 | 1.08 | -0.5px | 히어로 헤드라인 |
| `display-lg` | Black Han Sans | 42px | 400 | 1.14 | 0 | Why 대제목 |
| `display-md` | Black Han Sans | 34–38px | 400 | 1.15 | 0 | 섹션 제목(인기/실력/후기/배너) |
| `subhead` | Noto Sans KR | 22–26px | 700 | 1.3 | 0 | 서브섹션 헤딩 |
| `card-title` | Noto Sans KR | 17–19px | 700 | 1.25 | 0 | 카드 제목 |
| `body` | Noto Sans KR | 15–17px | 400/500 | 1.6 | 0 | 본문·서브카피 |
| `caption` | Noto Sans KR | 13–14px | 400/500 | 1.5 | 0 | 캡션·메타·카드 설명 |
| `eyebrow` | Noto Sans KR | 12px | 700 | 1 | 1.5px | 영문 대문자 아이브로우(accent 색) |
| `button` | Noto Sans KR | 15–16px | 700 | 1 | 0 | 버튼 라벨 |
| `mono` | ui-monospace | 11.5–12.5px | 400/700 | 1.7 | 0 | 코드·파일명·칩 |

### Principles
- **디스플레이는 Black Han Sans, 본문은 Noto Sans KR.** 이 경계는 깨지 않는다. 두꺼운 제목이 개성을, 깔끔한 본문이 가독성을 담당.
- **영문 대문자 아이브로우**를 한글 제목 위에 얹는다(`POPULAR LESSONS`, `WHY SSENBAI`, `REAL-WORLD PRACTICE`, `GUIDANCE`, `COMMUNITY`, `TESTIMONIALS`). 12px / 700 / letter-spacing 1.5px / accent 색.
- **본문 행간 1.6.** 친근하고 읽기 쉬운 페이스.
- 강조 단어는 본문 안에서 accent 색 + 700(예: "무료 데모 레슨").
- 제목 하이라이트: 단어를 accent 배경 박스로 감싼다(예: 왜 `[SsenbAI]` 인가? — 흰 글자 + 블루 라운드 박스).

---

## Layout & Spacing

- **Base unit** 4px. 구조는 8/12/16/18/24/44px에 스냅.
- **Max content width** 1200px, 좌우 패딩 24px (`max-width:1200px;margin:0 auto;padding:0 24px`).
- **섹션 세로 패딩** 84–92px.
- **Nav 높이** 72px, sticky, frosted.
- **카드 그리드**: `display:flex;flex-wrap:wrap;gap:18–44px`, 카드는 `flex:1 1 <basis>`로 반응형(예: `flex:1 1 180px`). 그리드 다중 트랙(`grid-template-columns` 콤마 값)은 DC 컴파일러 이슈로 피하고 flex를 쓴다.
- **가로 스크롤 행**: 인기 레슨은 `overflow-x:auto`로 카드가 옆으로 흐르며 다음 카드가 살짝 보인다(`flex:0 0 <width>`).
- **여백 철학**: 각 섹션 제목 위 60px+, 카드 사이 18px, 블록 사이 38–44px. 푸터만 밀도를 높인다.

---

## Elevation & Depth

| 레벨 | 처리 | 용도 |
|---|---|---|
| Flat | 그림자 없음 | 섹션 배경, 텍스트 블록, 파스텔 밴드 |
| Card soft | `0 10–12px 30px rgba(20,30,60,0.06)` | 흰 카드(Why 카드 등) |
| Floating chip | `0 8–14px 20–30px rgba(20,30,80,0.10–0.16)` | 플로팅 스탯/정보 칩 |
| Product card | `0 18px 40px rgba(20,30,80,0.24)` | 히어로 제품 미니카드(블루 패널 위) |
| Frosted nav | `backdrop-filter: blur(14px) saturate(180%)` + 흰 0.85 + 1px 하단 보더 | 상단 sticky 내비 |
| Dot texture | `radial-gradient(#fff 1.4px, transparent 1.6px)` `background-size:22–24px`, opacity 0.14–0.18 | 블루 패널/배너 위 미세 질감 |

**그림자 철학.** v1의 "그림자 1개" 규칙은 폐기. v2는 카드·칩·제품카드에 **부드럽고 파랗게 tint된 그림자**(`rgba(20,30,60~80,·)`)를 계층적으로 쓴다. 단 과하지 않게, blur 크고 불투명도 낮게.

---

## Shapes — Border Radius

| 토큰 | 값 | 용도 |
|---|---|---|
| `sm` | 7–9px | 코드칩, 카드 CTA 버튼, 아이콘 박스(소) |
| `md` | 10–11px | 기본 버튼(프라이머리/아웃라인) |
| `lg` | 16–18px | 카드, 제품 미니카드, 플로팅 칩 |
| `xl` | 22–30px | 큰 패널(히어로 30, 배너 28, 후기 26, 코드/커뮤니티 패널 22) |
| `pill` | 9999px | 아이브로우 칩, 필터 필, 아바타 원, 후기 화살표 버튼 |

- 큰 라운드가 기본 정서. 각진 모서리는 쓰지 않는다.
- 아이콘 박스는 정사각 라운드(9–16px), 아바타·필터·화살표 버튼은 완전 원/필.

---

## Components

### Global Nav (`nav-frosted`)
Sticky 상단바. 배경 `rgba(255,255,255,0.85)` + `backdrop-filter: blur(14px) saturate(180%)`, 높이 72px, 하단 1px `#EEF0F4`. 좌: 그라데이션 로고 마크(11px 라운드) + `SsenbAI`(Black Han Sans 22px). 중앙: 텍스트 링크(Noto 15px/500; 현재 페이지는 accent 색). 우: `시작하기` 프라이머리 버튼.

### Buttons
- **primary**: 배경 `accent`, 흰 글자, radius 10–11px, 패딩 11–14px × 20–24px, 700. 활성 `transform:scale(0.95~0.96)`.
- **outline**: 흰 배경, 1px `#D8DDE8`, 잉크 글자, radius 11px. (히어로 "커리큘럼 보기")
- **dark-utility**: 배경 `#14161B`, 흰 글자, radius 9px, 13px/700. (카드 "레슨 시작 →")
- **on-blue**: 흰 배경 + `accent` 글자. (배너 "무료로 시작하기 →")
- **text-link**: 배경 없음, 잉크 700, "더 보기 →" 형태.
- **circle-nav**: 46×46 원형. prev는 흰 배경 + accent 화살표, next는 accent 배경 + 흰 화살표. (후기 캐러셀)
- 모든 버튼 활성 상태는 `scale` 마이크로 인터랙션.

### Cards
- **info-card (파스텔)**: 파스텔 배경(옐로/그린/블루), radius 18px, 패딩 20px. 상단 태그 필 + 메타, 하단 제목/서브/CTA. 인기 레슨 정보카드.
- **image-card (코드창)**: 다크 배경 `#20242E`계열, radius 18px. 트래픽 도트 3개 + 스켈레톤 바 + 좌하단 파일명(mono). 사진·일러스트 대체.
- **why-card**: 흰 카드, radius 18px, `overflow:hidden`. 상단 다크 코드창(118px) + 하단 파스텔 밴드(제목/설명/더보기). soft 그림자.
- **feature-chip (플로팅)**: 흰 배경, radius 13px, 패딩 10–13px, floating 그림자. 좌측 tint 아이콘 박스 + 2줄 텍스트(제목 700 / 서브 muted).
- **stat-card (플로팅)**: 흰 배경, radius 16px. 라벨 + Black Han 수치 + 미니 막대차트(SVG). `v2float` 애니메이션으로 부유.

### Testimonial (`quote-card`)
`#E9F1FF` 배경, radius 26px, 패딩 50×60px, 중앙 정렬. 상단 좌측 큰 따옴표(Black Han 76px, `#C7D8FB`). 중앙 상단 그라데이션 아바타 원(66px, 흰 4px 보더). 인용문 20px/이탤릭. 이름 700 + 역할 caption. 좌우 밖으로 튀어나온 원형 화살표(prev 흰/accent, next accent/흰)로 여러 후기 전환.

### CTA Banner
블루 그라데이션(`120deg,#3B5BFF→#5B78F0`), radius 28px, 패딩 52×56px, 점 텍스처 오버레이. 좌: 흰 Black Han 제목 + `rgba(255,255,255,0.9)` 서브 + 흰 버튼 + 겹친 아바타 클러스터("15,000+ 학습자와 함께"). 우: 흰 라운드 박스 속 스파크 아이콘(추상 마스코트).

### Footer
배경 `#2B49E6`, 흰 글자, 패딩 50px, 중앙 정렬. 로고(반투명 박스 + Black Han) → 링크 행(`rgba(255,255,255,0.85)`) → 저작권 미세문구(`rgba(255,255,255,0.6)`).

---

## Motifs & Decoration (브랜드 개성)

- **손그림 화살표**: 파란 SVG 곡선 + 화살촉. 히어로·인기 레슨 등에서 시선 유도. Tweak `showDoodles`로 on/off.
- **추상 코드 창**: 트래픽 도트 + 스켈레톤 바. 모든 "이미지 자리"를 대체(사진·일러스트 금지 정책의 핵심).
- **마일스톤 경로**: 점선 SVG 패스 + 노드 원 + 깃발. "실력 다지기" 진행 은유.
- **플로팅 스탯/칩**: 패널 위에 겹쳐 뜨는 정보 카드. 부드러운 부유 애니메이션(`@keyframes v2float`, ±9px, 5s).
- **점 텍스처**: 블루 면 위 radial-gradient 도트로 질감.
- **그라데이션 아바타·클러스터**: 사람 사진 대신 다색 그라데이션 원. 겹쳐서 "많은 학습자" 표현.
- **원칙**: 저작권 있는 3D 일러스트·스톡 사진을 쓰지 않는다. 실제 이미지가 필요하면 `image-slot`(사용자 업로드)로 대체.

---

## Voice & Content

- 한국어, **친근하고 자신감 있는** 코딩 교육 톤. 명령형 헤드라인("이해하고, 배치하고, 완성하라.").
- 영문 대문자 아이브로우로 섹션 성격을 라벨링.
- 숫자·통계는 신뢰 신호로만 절제 사용(정확도 84%, 3트랙·17레슨, 15,000+ 학습자). 근거 없는 수치 나열 금지.
- SsenbAI 고유 개념을 셀링 포인트로: 이중 깊이 개념(Easy·Master), 블록 배치 실습, 결정론 채점(LLM 0), 순차 졸업, GPU 불필요.

---

## Do's and Don'ts

### Do
- 제목은 Black Han Sans, 본문은 Noto Sans KR로 명확히 분리한다.
- 액션은 오직 `accent`(`#3B5BFF`) 하나로 통일한다. 파스텔은 표면색일 뿐.
- 파스텔 배경 밴드와 화이트를 번갈아 쌓고, 색 전환을 섹션 구분으로 쓴다.
- 이미지 자리는 추상 코드창·도형·스켈레톤으로 채운다(또는 `image-slot`).
- 카드·칩에는 파랗게 tint된 부드러운 그림자를, 버튼에는 `scale` 활성 상태를 준다.
- 영문 대문자 아이브로우로 한글 제목에 위계를 얹는다.

### Don't
- 두 번째 액션색을 만들지 않는다(파스텔을 버튼색으로 쓰지 않기).
- 저작권 있는 3D 일러스트·스톡 사진을 넣지 않는다.
- 장식용 과채도·무지개 그라데이션을 쓰지 않는다(브랜드 블루/파스텔 밴드만).
- 본문에 Black Han Sans를 쓰지 않는다(디스플레이 전용).
- 하드한 굵은 보더로 카드를 가르지 않는다(그림자·표면색으로 구분).
- DC 인라인 스타일에서 `grid-template-columns`의 콤마 다중 트랙(`minmax(0,1fr)`, `repeat(3,1fr)`)을 쓰지 않는다 — flex + `flex:1 1 <basis>`로 대체(컴파일러 콤마 분리 이슈).

---

## Responsive

- **Container**: 1200px 락, 좌우 24px. 이상은 마진 흡수.
- **Flex-wrap 반응형**: 모든 카드/2단 레이아웃은 `flex-wrap:wrap` + `flex:1 1 <basis>`로 자동 줄바꿈. 데스크톱 우선, 좁아지면 세로 스택.
- **가로 스크롤**: 인기 레슨 카드 행은 좁은 폭에서 스와이프.
- **터치 타깃**: 버튼·화살표 최소 44×44 확보(원형 nav 46px).
- **타이포 스케일 다운**(권장): hero 60→40(1024↓)→32(640↓), display 34–42→28–32, 본문 15–17 유지.

---

## Known Gaps
- v2는 **홈(랜딩)** 기준으로 정의됨. 커리큘럼·뉴스·학습(2-pane) 화면의 v2 컴포넌트는 확장 시 이 시스템 위에서 정의한다.
- 실제 학습 노트북(블록 배치) UI는 v1 명세(개발명세서)의 상호작용을 따르되, 표면·타이포는 이 v2 토큰으로 리스킨한다.
- 폼 검증/에러 상태, 다크 모드는 아직 미정의.
