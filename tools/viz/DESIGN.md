# SsenbAI 학습 시각자료 통합 디자인 스펙 v3.1 (2026-07-27)

> **v3.1 개정 요지 — matplotlib은 '출력 포맷'이 아니라 '그리기 도구'다.**
> v3는 "2D는 전부 HTML"을 얻는 대가로 matplotlib을 통째로 금지했는데, 그 결과 막대·축·눈금·
> 곡선·등고선 같은 **수치 플롯을 손좌표 SVG로 재발명**하게 되어 완성도가 떨어졌다(레이아웃·
> 눈금 간격·겹침 회피를 전부 손으로 해야 했다). v3.1은 **출력은 자체완결 HTML 그대로 두고,
> 그리기만 matplotlib에 되돌려준다** — `mplsvg.py`가 matplotlib을 webp가 아니라 **SVG로 뽑아
> 팔레트를 `--viz-*` 토큰으로 치환**하므로 v3가 얻은 다섯 가지(토큰 반응·벡터·텍스트 접근성·
> diff·재렌더 불요)를 하나도 잃지 않는다. **금지 대상은 matplotlib이 아니라 `type:"frames"`
> webp 산출이다**(§1·§4.5).

전 트랙(math·ml·nlp·cv·programming) 학습 시각자료의 **단일 정본**.
v2(2026-07-24, 2D를 정적 frames와 인터랙티브 HTML로 이원화)를 대체하며 구버전은
`DESIGN.v2.matplotlib-frames.md.bak`, v1은 `DESIGN.v1.matplotlib.md.bak`으로 보존한다.
이 문서와 충돌하는 다른 문서·스킬 조항은 이 문서를 따른다
(관련 개정: content-schema §6·§6.1·§6.2, quality-gates 15-1·15-4, curriculum-authoring §4a,
math-track §4, ml-track, learner-web-frontend §viz).

디자인 지향: **MLU-Explain의 명료함·인터랙션 문법 + Paper & Ink의 기하·색 규율.**

## 0. v2 → v3에서 바뀐 것

| | v2 (2026-07-24) | **v3 (2026-07-27)** |
|---|---|---|
| 2D 정적 | matplotlib + `vizstyle.py` → `frames/*.webp` | **자체완결 `.html` (SVG/CSS/vanilla JS)** — 조작형과 동일 경로 |
| 2D 조작형 | 자체완결 `.html` | 동일(변경 없음) |
| 수식 표기 | matplotlib mathtext(이미지에 구워짐) | **MathML**(실제 텍스트, 외부 폰트·요청 0) |
| 수학 정확도 | 저작자 육안 + 파이썬 계산 관행 | **`mathcheck` 하네스 — JS 런타임과 sympy 독립 재계산이 일치해야 통과(§5)** |
| 3D | Plotly + `plotly3d.py` | 동일(변경 없음) |
| matplotlib | 2D 정적 표준(→ webp) | **[v3.1] 그리기 도구로는 유지, 출력만 SVG로 전환**(`mplsvg.py`). webp `frames` 산출만 금지 |

**통일한 이유.** 같은 2D인데 정적이냐 조작형이냐로 도구가 갈리면서 팔레트·타이포·기하 규율이
두 벌로 관리됐고, 실제로 v2 팔레트 교체 뒤에도 기존 프레임 421장이 구 색으로 남는 백로그가
생겼다. 이미지로 구운 자산은 (1) 토큰 주입을 못 받아 테마·다크모드에 반응하지 못하고
(2) 확대하면 뭉개지며 (3) 텍스트가 텍스트가 아니라 스크린리더·검색·번역에서 사라지고
(4) diff가 불가능해 리뷰가 육안 확인으로 퇴화하고 (5) 색 하나 바꾸려면 전량 재렌더가 필요하다.
HTML/SVG는 다섯 가지가 모두 해소되고, 자산 1건이 5~10KB로 webp보다도 가볍다.

## 1. 도구 결정 (v3 확정)

| 표현 | 표준 도구 | 출력 | 근거 |
|---|---|---|---|
| **2D 도식·비교·조작형** (박스&화살표·행렬·수식 단계·영수증·임곗값 등) | 순수 HTML/SVG/vanilla JS (+ 필요시 D3 인라인) | 자체완결 `.html` | 자유 배치가 본질 — matplotlib이 오히려 불리 |
| **2D 수치 플롯** (막대·축·곡선·산점·등고선·분포·회귀선) | **matplotlib → `mplsvg.py`** (토큰화 SVG) | 자체완결 `.html` | 축·눈금·레이아웃 품질을 손좌표로 재발명하지 않는다 |
| **3D 전반** (곡면·기하·공간) | Plotly(WebGL) + `plotly3d.py` | 자체완결 `.html` (자동 회전) | 진짜 z-buffer. matplotlib 3D의 '가림 vs 입체' 딜레마 해소 |
| 내레이션 애니메이션 | Manim | webm 클립 | 시간축 서사가 본질인 소수 자료만 |
| 프리미엄 히어로(선택) | three.js | `.html` | 소수 대표 자료만, 검수 승인 필요 |

- **[v3.1] 금지되는 것은 `type:"frames"` webp 산출이지 matplotlib 자체가 아니다.** 수치 플롯은
  matplotlib으로 그리되 `mplsvg.py`로 **SVG를 뽑아 HTML에 심는다**(§4.5-C). 3D는 여전히 Plotly다.
  `vizstyle.py`(webp 저장 헬퍼)는 레거시 재렌더 전용으로만 남는다 — 신규 저작은 `mplsvg.py`를 쓴다.
- 어느 쪽으로 그리든 산출물은 `.html` 하나이고 §3 규율·§5 `mathcheck`를 똑같이 적용받는다.
- 기존 `type:"frames"` 자산은 **동결 레거시**다 — 렌더러는 계속 지원하되(§content-schema 6.1),
  해당 절을 개정·재저작할 때 HTML로 이관한다. 일괄 재렌더는 하지 않는다.
- plotly 자체완결은 ~4.9MB. 페이지에 plotly viz가 2개 이상이면 plotly.js를 페이지 1회 공유 로드하고
  `write3d(..., inline_js=False)`를 쓴다. 단일 배포·프리뷰는 인라인 유지.

## 2. 공용 팔레트 (모든 도구 동일 계열)

| 역할 | 토큰/상수 | 값 |
|---|---|---|
| 잉크(본문·테두리·축) | `--viz-ink` / `INK` | `#37352f` |
| 보조 라벨 | `--viz-muted` / `MUTED` | `#787774` |
| 격자·경계 | `--viz-hairline` · `--viz-faint` | `#E9E9E7` · `#D3D1CB` |
| 캔버스 / 판 | `--viz-paper` · `--viz-cream` | `#ffffff` · `#F7F6F3` |
| 주 개념(파랑) | `--viz-primary(-deep/-soft)` | `#2a6fdb` / `#1c4fa0` / `#e3ecfb` |
| 대비 범주(주황) | `--viz-orange(-soft)` | `#e07b16` / `#f8e8d4` |
| **결과·주목(코럴)** | `--viz-accent` | `#EB5757` — 화면당 1역할만 |
| 데이터 범주 | `--viz-magenta·teal·yellow·purple·green` | `tokens.css` 참조. **의미=색 고정**(사기=magenta, 정상=teal, 오탐=orange, train=primary, test=yellow, LLM=purple, human=green) |
| 3D 곡면 음영 | `BLUE_SCALE` | `#eaf1fc→#9dbef0→#1c4fa0` 단색조 + lighting |

`tokens.css`가 단일 소스다. HTML 자산은 그 내용을 `:root`로 인라인 복사하되 **값을 수정하지 않는다**
(프론트가 iframe에 주입할 때 덮어쓴다). **inline hex 금지** — `var(--viz-*)`만 쓴다.
무지개·viridis 등 다색 컬러맵 금지 — 값의 크기는 단색조 음영으로.

## 3. 공용 규율 (도구 무관)

1. **자산 안 텍스트는 한국어** — [2026-07-28 전환, 이전 규율 "영문 전용" 폐기] 그림·라벨·
   범례·버튼은 본문과 같은 언어로 읽는 편이 학습에 유리하다는 사용자 결정. 전문 용어는
   한국어 옆에 영문을 **병기**한다(`정밀도(precision)`, `과적합(overfitting)`) — 개념의 영어
   이름을 익히는 것 자체가 학습 목표이기 때문이다. 축·범례 라벨은 여전히 **짧게**(구 단위),
   긴 해설은 본문(`visual.body_md`)의 몫이라는 원칙은 그대로다.
   **영어 원문은 버리지 않고 숨겨 보존한다**(글로벌 버전용) —
   · 파이썬 생성(경로 B·C·프레임): `from fonts import L` 후 `L("손실", "loss")`. 기본은 한국어,
     `VIZ_LANG=en`으로 다시 실행하면 영어 자산이 나온다.
   · 손저작 HTML/SVG(경로 A): 보이는 텍스트는 한국어, 영어는 `data-en` 속성에 —
     `<text data-en="w small">기울기 작음</text>`. 렌더되지 않고 diff·치환으로 추출된다.
   · 상태 버튼 라벨·`alt`(index.json): `label_en`·`alt_en`(선택 필드)에 남긴다.
   한글 글리프 폰트는 `fonts.use_korean_font()`가 등록한다(Pretendard → 시스템 한글 폰트).
   matplotlib은 webp를 굽는 것뿐 아니라 **글자 폭을 재서 배치를 정하므로** 반드시 호출한다.
2. **각진 기하** — 버튼·칩 3px, 패널·카드 4px, SVG 박스 `rx`≤3. pill·타원 금지(데이터 점 제외).
3. **강조 위계** — 무대(격자·비강조)는 faint로 물러나고, 개념은 primary, 결과·주목은 accent 한 곳.
   "말하려는 것"만 굵고 진하게(선 2.4px+, 강조 3px+).
4. **결정론** — 같은 입력·상태 = 같은 화면. 데이터는 fixture로 파일에 내장하고, 시각 상태는
   버튼·슬라이더의 유한 상태로 정의한다. `Date.now`·`Math.random` 사용 금지(난수가 개념 자체일 때만
   고정 seed의 결정론 PRNG를 파일 안에 구현하고 §5 fixture에 seed를 남긴다).
5. **주석이 범례보다 먼저** — 핵심 지점은 화살표·라벨로 직접 가리킨다. 범례는 보조.
6. **접근성** — 색 외에 위치·모양·수치·텍스트 병행. `<svg role="img" aria-label>`, 상태 버튼은
   `aria-pressed`. 숫자는 `font-variant-numeric:tabular-nums`. **SVG 안 글자는 실제 `<text>`**
   (경로로 굽지 않는다).
7. **저작 메타** — 파일 상단 HTML 주석에 목적 1문장·데이터 출처(fixture 여부)·seed를 남긴다.

## 4. 2D 자체완결 HTML 규약 (전 트랙 공통)

### 4.1 문서 골격

단일 `.html`, CSS·JS 인라인, **외부 요청 0**(폰트·CDN·이미지 URL 금지). 뼈대는 `template2d.html`:

```
<head> :root 토큰(tokens.css 복사) + 공용 CSS
<body>
  [kicker]   선택 — 코럴 대문자 한 줄
  [h1]       선택 — 900 weight 제목
  [steps]    다상태일 때만 — step/state 버튼 행 (role="group", aria-pressed)
  [legend]   선택
  stage      필수 — 패널 안 <svg viewBox> 1개
  [readout]  선택 — 수치 카드 그리드(tabular-nums)
  [note]     선택 — 한국어 1~2문장 해설(긴 해설은 본문 몫)
  <script type="application/json" id="viz-math">   ... §5 필수
  <script id="viz-math-js">                        ... §5 (수치가 있으면 필수)
  <script>                                          ... 렌더·상호작용
```

### 4.2 정적과 조작형은 같은 파일, 상태 수만 다르다

- **정적 도식** = 상태 1개. `steps` 블록 없음. JS는 없거나 그리기만 한다.
- **다상태(구 frames)** = v2에서 `states[]`로 굽던 것을 **step 버튼의 유한 상태**로 옮긴다.
  상태 2~4개 권장. 상태 전환은 즉시·결정론. 상태마다 `aria-label`로 무엇이 달라지는지 말한다.
- **조작형** = 슬라이더·드래그가 학습의 핵심일 때. 조작 결과도 결정론(같은 값 → 같은 화면).
- 전환 애니메이션은 0.2~0.5s, 정보 전달에만. `prefers-reduced-motion`에서 전환만 끄고
  **상태 자체는 항상 도달 가능해야 한다**.

### 4.3 수식은 MathML

자산 안에 수식이 필요하면 **MathML**을 쓴다(브라우저 내장, 외부 폰트·스크립트 0, 실제 텍스트).
KaTeX/MathJax를 자산에 인라인하지 않는다(용량·외부 폰트). 한 줄짜리 단순 식은 SVG `<text>` +
이탤릭 `<tspan>`으로 충분하다. 자산 안 수식은 **본문 `formula` 블록의 대체가 아니라 그림의 라벨**이다 —
긴 유도는 본문 KaTeX가 담당한다.

```html
<math display="inline"><mrow><mi>ŷ</mi><mo>=</mo><mi>w</mi><mi>x</mi><mo>+</mo><mi>b</mi></mrow></math>
```

### 4.4 크기·반응형

`<svg viewBox="0 0 W H">` + `svg{width:100%;height:auto}`. 고정 px 크기 금지.
`index.json`의 `sandbox.max_height_px`는 SSR·로딩 중 iframe 높이 힌트다(권장 360~480).
로드 후 렌더러가 자산 `body`의 실제 높이를 받아 iframe을 자동 조절하므로, 큰 값을 넣어 공백을
예약하거나 작은 값으로 내용을 압축하지 않는다. 자산 자체의 세로 스크롤은 금지하며, 가로는
640~760 viewBox 기준으로 잡는다.

### 4.5 저작 세 경로 (출력은 어느 쪽이든 `.html` 하나)

**경로는 "무엇을 그리는가"로 고른다. 출력 포맷은 세 경로 모두 동일하다.**

| | 쓰는 때 | 도구 | 소스 커밋 |
|---|---|---|---|
| **A. 직접 저작** | 박스&화살표·영수증·행렬 격자·상태 비교·조작형 — **자유 배치가 본질** | 손으로 쓴 SVG/JS | `.html` 하나 |
| **B. 계산형 생성** | 좌표만 계산하면 되는 단순 도형(수식 단계·손계산 스텝) | `svgkit.write2d()` | `src/{viz_id}.py` + `.html` |
| **C. 플롯 생성** | **막대·축·눈금·곡선·산점·등고선·분포·회귀선** | **`mplsvg.write2d_mpl()`** | `src/{viz_id}.py` + `.html` |

- **A(직접 저작)** — fixture 상수를 파일에 박고 JS가 그린다.
  견본: `ml/decision-trees/visualizations/threshold-scan-impurity.html`,
  `ml/linear-regression/visualizations/weighted-sum-receipt.html`.
- **B·C(생성)** — **소스 `.py`를 함께 커밋**하고 재실행 시 **동일 출력**이어야 한다(날짜·난수 금지).
  견본(C): `ml/linear-regression/visualizations/src/squared-error-area.py`.
- **C를 쓸 때의 규율** — 색은 `mplsvg.P.*` 상수만 쓴다(내보낼 때 `--viz-*` 토큰으로 치환되며,
  매핑에 없는 색이 남으면 **생성이 실패**한다). 다상태는 `states=[...]`로 넘기면 SVG 여러 장이
  한 파일에 들어가고 step 버튼(`aria-pressed`)이 자동 생성된다 — webp를 만들지 않는다.
- **A와 C를 한 자산에서 섞지 않는다.** 플롯 위에 주석·화살표가 필요하면 matplotlib의
  `annotate`로 그린다(좌표계가 둘로 갈리면 반응형에서 어긋난다).

## 5. 수학 정확도 검증 하네스 `mathcheck` (v3 신설)

그림이 그럴듯한데 수치가 틀린 사고를 막는 장치다. **자산이 화면에 보여 주는 모든 수치는
검증 가능한 주장으로 선언**되고, 두 독립 구현(자산의 JS · 검증기의 sympy/numpy)이 일치해야 한다.

### 5.1 자산이 선언하는 것

```html
<script type="application/json" id="viz-math">{
  "kind": "numeric",
  "fixture": { "lab": [0,0,0,1,1,1] },
  "claims": [
    { "id": "wgini-cut3",
      "shown_as": "weighted Gini @ cut 3",
      "js": "VIZMATH.wgini(lab, 3)",
      "ref": "1 - (Rational(sum(lab[:3]),3))**2 - (1-Rational(sum(lab[:3]),3))**2",
      "value": 0.0, "tol": 1e-9, "in_asset": false }
  ]
}</script>
<script id="viz-math-js">/* DOM 접근 금지 — 순수 함수만 */
var VIZMATH=(function(){
  function gini(a){ ... } function wgini(a,c){ ... }
  return {gini:gini, wgini:wgini};
})();
if(typeof module!=="undefined") module.exports=VIZMATH;   /* mathcheck용 */
</script>
```

- `kind`: `"numeric"`(수치 있음) | `"diagram"`(순수 도식, `claims: []` 허용).
  도식이라고 선언했는데 자산에 숫자 리터럴이 보이면 검수가 반려한다.
- `js`: `viz-math-js` 블록만으로 평가 가능한 순수 식. `fixture` 키가 변수로 주입된다.
- `ref`: **sympy로 독립 재계산**할 식. JS를 파이썬으로 옮겨 적은 것이 아니라
  **정의로 되돌아간 식**이어야 한다(같은 실수를 두 번 하지 않기 위함).
- `value`: 자산이 실제로 보여 주는 값.
- `in_asset`: 값이 마크업에 **구워져** 있으면 `true`(또는 찾을 표시 문자열). 그러면 검증기가
  그 문자열이 파일 안에 실제로 있는지까지 확인한다(생성 경로·정적 라벨용). JS가 런타임에
  그려 넣는 값은 파일에 없으므로 `false`.
- `tol`: 허용오차(기본 1e-9). 표시용 반올림이 있으면 표시 자릿수에 맞춘다.

### 5.2 검증기

`python3 tools/viz/mathcheck.py <경로...>` — 파일·디렉토리·`index.json` 어느 것이든 받는다.

1. `viz-math` JSON을 파싱한다(없으면 실패 — 모든 2D HTML 자산에 필수).
2. `viz-math-js` 블록을 **node로 단독 실행**해 각 `claims[].js`를 평가한다(DOM 없음 → DOM을 만지면 여기서 터진다).
3. 같은 fixture로 `claims[].ref`를 **sympy에서 평가**한다.
4. `|js − ref| ≤ tol`, 그리고 `value`가 있으면 `|value − ref| ≤ tol`을 단언한다.
5. `in_asset:true`면 `value`의 표시 문자열이 파일에 존재하는지 확인한다.
6. 부수 검사: 외부 `http(s)://` 참조 0 · inline hex 0 · `Math.random`/`Date.now` 0 ·
   `<svg viewBox>` 존재 · 상태 버튼의 `aria-pressed` 존재.

종료코드 0=통과. CI/게이트(quality-gates 15-4)가 이 명령을 그대로 호출한다.

## 6. 3D Plotly 규약 (v2 §5 유지)

- `plotly3d.py`의 `SURFACE`·`layout3d()`·`write3d()`를 사용. 곡면 opacity 0.72~0.85,
  등고선 투영으로 접지감을 준다.
- **자동 360° 회전이 기본** — `write3d()`가 부착(≈40s/바퀴, 결정론 궤도), 우상단 ⏸/▶ 버튼,
  드래그 시 2초 일시정지 후 재개. **reduced-motion으로 회전을 끄지 않는다**(사용자 버튼으로 제어).
- 개념선 scatter3d width 7~10(primary-deep), 초점 marker 5~7(accent, 흰 테두리).
  카메라 perspective 고정, `aspectmode="cube"`.
- 3D 자산도 `viz-math` 블록을 갖는다(`write3d()`가 fixture·claims를 받아 심는다).

## 7. 승인 게이트 (제작 전 4질문 + 검수)

제작 전 `notes.md`에: ①학습자가 무엇을 잘못 생각하기 쉬운가 ②무엇을 바꾸거나 비교하는가
③어떤 변화·실패를 관찰하는가 ④관찰 뒤 어떤 결정을 내릴 수 있는가 — ④에 답 못하면 장식이므로 제작 금지.

검수 체크: 팔레트 준수(inline hex 0) · 한국어 라벨(영문 원문은 `L()`/`data-en`에 보존) · 결정론 재현 · `aria-label`/대체 텍스트 ·
본문 해설과 자산 수치 일치 · **`mathcheck` 통과(§5)** · 외부 요청 0 · (3D) 회전+버튼 동작 ·
(다상태) 상태가 학습 포인트를 담는가(불필요한 상태 쪼개기 반려).

**[v3.1] 경로 선택 검수** — 막대·축·눈금·곡선·산점·등고선을 **손좌표 SVG로 그렸으면 반려**하고
경로 C(`mplsvg`)로 돌린다(축 정렬·눈금 간격·라벨 겹침이 손좌표에서 반복 실패하기 때문).
반대로 박스&화살표 도식을 matplotlib으로 억지로 배치한 것도 반려한다 — 경로 A가 맞다.
생성 경로(B·C)는 `src/{viz_id}.py` **재실행 결과가 커밋된 `.html`과 동일한지**까지 본다.

## 8. 파일 배치

```
tools/viz/
  DESIGN.md          # 본 문서(정본 v3)
  tokens.css         # 공용 토큰(단일 소스)
  template2d.html    # 2D 자체완결 HTML 뼈대 — 경로 A(직접 저작) 출발점
  svgkit.py          # 경로 B(계산형 생성) 헬퍼 — 토큰·골격 정의도 여기
  mplsvg.py          # 경로 C(플롯 생성) — matplotlib → 토큰화 SVG → HTML [v3.1]
  mathcheck.py       # 수학 정확도 검증기(§5)
  plotly3d.py        # 3D Plotly 헬퍼(자동 회전)
  vizstyle.py        # [레거시] 기존 frames webp 재렌더 전용 — 신규 저작은 mplsvg.py
  README.md          # 렌더 환경
_workspace/content/{track}/{slug}/visualizations/
  {viz_id}.html      # 2D 전체 · 3D plotly (자체완결)
  src/{viz_id}.py    # 생성 경로일 때만
  index.json         # 등록(content-schema §6)
  frames/…           # [레거시 동결] 기존 자산만. 신규 생성 금지
```

## 9. 마이그레이션 정책

- 신규·개정 저작은 **v3만** 따른다. 기존 `frames` 686건을 일괄 변환하지 않는다.
- 어떤 절을 손대면 그 절에 묶인 frames 자산을 그때 HTML로 이관한다(절 단위 이관).
- 이관 완료 자산의 `frames/*.webp`·`src/*.py`는 삭제하지 않고 남겨 두되 `index.json`에서
  참조를 끊는다(리뷰 이력 보존). 정리는 별도 커밋에서 일괄 수행한다.
- v2 백로그였던 "math frames 421장 팔레트 재렌더"는 **폐기**한다 — 재렌더 대신 이관으로 대체한다.
