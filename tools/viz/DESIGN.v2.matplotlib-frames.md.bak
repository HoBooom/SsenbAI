# SsenbAI 학습 시각자료 통합 디자인 스펙 v2 (2026-07-24)

전 트랙(math·ml·nlp·cv) 학습 시각자료의 **단일 정본**. v1(수학 matplotlib 전용)을 대체하며,
구버전은 `DESIGN.v1.matplotlib.md.bak`으로 보존한다. 이 문서와 충돌하는 다른 문서·스킬 조항은
이 문서를 따른다(관련 개정: content-schema §6, curriculum-authoring §4a, math-track §4, quality-gates 15-1).

디자인 지향: **MLU-Explain의 명료함·인터랙션 문법 + Paper & Ink의 기하·색 규율.**
(MLU 실측: squidink 텍스트·코럴 액션·버튼 반전·주석 화살표 / P&I: 3–8px 각진 라디우스·pill 금지·hairline 구조)

## 1. 도구 결정 (2026-07-24 확정)

| 표현 | 표준 도구 | 출력 | 근거 |
|---|---|---|---|
| **2D 인터랙티브** (임곗값·비교·경계·라우팅 등 조작形) | 순수 HTML/SVG/JS (+ 필요시 D3 인라인) | 자체완결 `.html` | 가볍고 결정론 제어 용이. `tokens.css` 토큰만 사용 |
| **2D 정적 프레임** (행렬·수식 단계·손계산) | matplotlib + `vizstyle.py` | `frames/*.webp` | 기존 math frames 파이프라인 유지 |
| **3D 전반** (곡면·기하·공간) | **Plotly(WebGL) + `plotly3d.py`** | 자체완결 `.html` (자동 회전) | matplotlib 3D의 '가림 vs 입체' 딜레마 해소(진짜 z-buffer). math 포함 **3D는 HTML 금지의 예외** |
| 내레이션 애니메이션 | Manim (기존) | webm 클립 | frames 전환 클립 용도 유지 |
| 프리미엄 히어로(선택) | three.js | `.html` | 소수 대표 자료만, 검수 승인 필요 |

- 3D를 matplotlib로 신규 저작하지 않는다(레거시 재저작 시 plotly로 이관).
- plotly 자체완결은 ~4.9MB. 페이지에 plotly viz가 2개 이상이면 plotly.js를 페이지 1회 공유 로드하고
  `write3d(..., inline_js=False)`를 쓴다(프론트 합의 후). 단일 배포·프리뷰는 인라인 유지.

## 2. 공용 팔레트 (모든 도구 동일 계열)

| 역할 | 토큰/상수 | 값 |
|---|---|---|
| 잉크(본문·테두리·축) | `INK` / `--viz-ink` | `#37352f` |
| 보조 라벨 | `MUTED` / `--viz-muted` | `#787774` |
| 격자·경계 | `--viz-hairline` · `FAINT` | `#E9E9E7` · `#D3D1CB` |
| 캔버스 / 판 | `CANVAS` / `--viz-paper` · `--viz-cream` | `#ffffff` · `#F7F6F3` |
| 주 개념(파랑) | `PRIMARY(+_FILL)` / `--viz-primary(-deep/-soft)` | `#2a6fdb` / `#1c4fa0` / `#e3ecfb` |
| 대비 범주(주황) | `ORANGE(+_FILL)` / `--viz-orange` | `#e07b16` / `#f8e8d4` |
| **결과·주목(코럴)** | `ACCENT` / `--viz-accent` | `#EB5757` — 화면당 1역할만 |
| 데이터 범주 | `--viz-magenta·teal·yellow·purple·green` | tokens.css 참조. **의미=색 고정**(사기=magenta, 정상=teal, 오탐=orange, train=primary, test=yellow, LLM=purple, human=green) |
| 3D 곡면 음영 | `BLUE_SCALE` | `#eaf1fc→#9dbef0→#1c4fa0` 단색조 + LightSource/lighting |

inline hex 금지(2D HTML은 `var(--viz-*)`, 파이썬은 `vizstyle`/`plotly3d` 상수 import).
무지개·viridis 등 다색 컬러맵 금지 — 값의 크기는 단색조 음영으로.

## 3. 공용 규율 (도구 무관)

1. **프레임 안 한글 없음** — 그림·라벨·범례·버튼 등 자산 내 텍스트는 **영문(짧은 라벨)·숫자·수식만**.
   한글 해설은 본문(`visual.body_md`)·caption의 몫. → 한 자산을 여러 절·트랙·언어에서 재사용.
2. **각진 기하** — 버튼·칩 3px, 패널·카드 4px, SVG 박스 rx≤3. pill·타원 금지(데이터 점 제외).
3. **강조 위계** — 무대(격자·비강조)는 faint로 물러나고, 개념은 primary, 결과·주목은 accent 한 곳.
   "말하려는 것"만 굵고 진하게(선 2.4pt+, 강조 3pt+).
4. **결정론** — 같은 입력·상태 = 같은 화면. 난수는 seed 고정, 데이터는 fixture로 파일에 내장,
   시각 상태는 버튼·슬라이더의 유한 상태로 정의. Date.now/Math.random 기반 연출 금지.
5. **주석이 범례보다 먼저** — 핵심 지점은 화살표/라벨로 직접 가리킨다. 범례는 보조.
6. **접근성** — 색 외에 위치·모양·수치·텍스트 병행. 상태는 aria-pressed/aria-label. 숫자는 tabular-nums.
7. **저작 메타** — 각 자산 상단 주석에 목적 1문장·데이터 출처(fixture 여부)·고정 seed를 남긴다.

## 4. 2D 인터랙티브 HTML 규약 (ml·nlp·cv + math 예외 승인분)

- 자체완결 단일 `.html`(CSS·JS 인라인, 외부 요청 0). `tokens.css` 내용을 `:root`로 포함하되
  값 수정 금지(프론트 주입 시 덮어씀).
- 레이아웃 문법(견본 4종: threshold·group-split·decision-boundary·ml-router):
  `kicker(코럴 대문자) → h1(900) → step 버튼 행 → legend → stage(패널) → readout 카드 → 해설 문단`.
- **step 버튼** = 스크롤리텔링의 대체물. 흰 배경+1px ink 테두리, hover/active 반전(MLU 스펙),
  시나리오는 2~4개의 유한 상태.
- 조작(슬라이더·버튼)은 즉시·결정론 반영. 애니메이션 transition은 0.2~0.5s, 정보 전달에만.
- SVG 데이터 점 r 8~9, stroke #fff 2px. 축·0선은 ink, 격자는 hairline.

## 5. 3D Plotly 규약

- `plotly3d.py`의 `SURFACE`·`layout3d()`·`write3d()`를 사용. 곡면 opacity 0.72~0.85,
  등고선 투영(`contours.z` 또는 바닥 그림자)으로 접지감을 준다.
- **자동 360° 회전이 기본** — `write3d()`가 부착: 시간 기반 각도 누적(≈40s/바퀴, 결정론 궤도),
  우상단 ⏸/▶ 버튼, 드래그 시 2초 일시정지 후 재개. **reduced-motion으로 회전을 끄지 않는다**
  (2026-07-24 결정: 핵심 정보 전달 수단이므로 사용자 버튼으로 제어).
- 개념선 scatter3d width 7~10(primary-deep), 초점 marker 5~7(accent, 흰 테두리).
  카메라는 perspective 고정, aspectmode="cube".
- 정지 썸네일이 필요하면 회전 중 대표 각도 1~2장을 스크린샷해 `frames/`에 병행 저장.

## 6. 2D 정적 프레임(matplotlib) 규약 — v1 계승

v1의 형태 규율을 유지한다: 정사각 Rectangle(miter)·굵은 테두리 2.4pt+·recenter 중앙 정렬·
`save()` webp. 색만 §2 팔레트로 통일(vizstyle.py 2026-07-24 교체 완료). 3D는 이 경로로 만들지 않는다.
2D 기하 관례: 0축만 ink로 진하게, 보조 수선은 점선, 직각 마크 표기, 결과 벡터는 ACCENT.

## 7. 승인 게이트 (제작 전 4질문 + 검수)

제작 전 notes.md에: ①학습자가 무엇을 잘못 생각하기 쉬운가 ②무엇을 바꾸거나 비교하는가
③어떤 변화·실패를 관찰하는가 ④관찰 뒤 어떤 결정을 내릴 수 있는가 — ④에 답 못하면 장식이므로 제작 금지.
검수 체크: 팔레트 준수(inline hex 0)·영문 전용·결정론 재현·접근성 대체 텍스트·본문 해설과 수치 일치·
(3D) 회전+버튼 동작·(HTML) 외부 요청 0.

## 8. 파일 배치

```
tools/viz/
  DESIGN.md          # 본 문서(정본)
  tokens.css         # 2D HTML 공용 토큰
  vizstyle.py        # 2D matplotlib 헬퍼(팔레트 v2)
  plotly3d.py        # 3D Plotly 헬퍼(자동 회전)
  README.md          # 렌더 환경
_workspace/content/{track}/{slug}/visualizations/
  *.html             # 2D 인터랙티브·3D plotly (자체완결)
  frames/{viz_id}/*.webp · src/{viz_id}.py   # 2D 정적
  index.json         # 등록(§ content-schema §6)
```
