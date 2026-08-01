# 저자 보고서 — Round 8 true-3D 동일 장면 회전 제어

## 작업 범위와 결론

- 수정 소스: `_workspace/content/math/functions-and-differentiation/visualizations/src/build-v3-html.py`
- 재생성 자산: `tangent-plane-3d.html`, `derivative-zero-minimum.html`, `partial-slice-3d.html`, `hessian-surfaces-states.html`
- `concept.json`, `notebook.json`, `notes.md`, `visualizations/index.json`, frontend 파일은 이번 라운드의 편집 범위에서 제외했습니다.
- 네 자산 모두 **정지 장면과 회전 장면을 하나의 SVG renderer로 통일**했습니다. 로드 직후 `START_AZIMUTH=-48°`를 같은 projector로 계산하며, Play 뒤에도 새 SVG·frame·image를 만들거나 교체하지 않습니다.

## 원인과 변경

### 제거한 결함 경로

이전 구현은 정지할 때 matplotlib이 생성한 SVG frame을 보여 주다가 재생 순간 별도 `rotation-scene`을 생성했습니다. 이 때문에 곡면 해상도, 축 범위, 투영, 높이 비율, 격자, 강조 요소가 동시에 바뀌었고 회전 시간도 8초였습니다.

Round 8에서는 다음 이중 경로를 제거했습니다.

- 정지용 `.frame` SVG와 재생용 SVG의 교체
- 재생 클릭 시 `scene.innerHTML`로 단순화 장면을 매번 재생성하는 경로
- `rotation-stop` 별도 정지 버튼과 텍스트 `재생`/`정지` 버튼
- 8초 회전과 재생 종료 뒤 정지 SVG로 다시 swap하는 경로

### 하나의 장면 그래프

- HTML에는 처음부터 `<svg id="rotation-stage" viewBox="0 0 740 500">` 하나만 있습니다.
- 초기 로드에서 surface polygon, wire mesh, floor/grid/contour, axes/ticks/labels, 상태별 강조 요소를 한 번 구성합니다.
- rAF의 `frame()`은 `projectScene(azimuth)`만 호출합니다. 기존 polygon/path/circle/text 노드의 `points`, `d`, `cx/cy`, `x/y`만 갱신합니다.
- surface polygon은 매 프레임 같은 노드들을 camera depth로 정렬해 painter 순서만 바꿉니다. 노드 교체나 이미지 swap은 없습니다.
- `replaceChildren()`은 **상태 버튼으로 상태를 바꿀 때만** 실행합니다. 재생·일시정지·재개·원래 보기 중에는 실행되지 않습니다.

### 공간감과 상태별 핵심 증거

모든 상태에서 perspective projection, 고정 축 범위, 바닥판, 바닥 격자, 축선, 눈금, 축 라벨, 반투명 surface skin, surface wire mesh를 유지합니다. 데스크톱과 모바일에서 같은 `viewBox`와 740:500 비율을 유지합니다.

- `tangent-plane-3d` 2상태: 전체/국소 확대 각각의 고정 범위, 곡면 wire mesh, 접평면, 접점 P, 바닥까지의 높이 기준선을 유지했습니다.
- `derivative-zero-minimum` 2상태: 같은 손실 곡면 위 경사진 접평면과 최저점의 수평 접평면, 접점, 바닥 등고선을 유지했습니다.
- `partial-slice-3d` 2상태: `y=1`/`x=1.5` 절단면, 단면 곡선, 해당 방향 접선, 접점과 높이 기준선을 유지했습니다.
- `hessian-surfaces-states` 3상태: 그릇/뒤집힌 그릇/안장 곡면, x·y 단면, 접점, `λx`·`λy` 부호 라벨을 같은 장면에 유지했습니다.

### 회전 제어 계약

- 우상단 버튼은 정확히 2개입니다.
  - `rotation-play`: 정지·일시정지 시 `▶`, 재생 중 `Ⅱ`
  - `rotation-reset`: 항상 `↻`
- `aria-label`과 `title`은 `3D 회전 재생`, `3D 회전 일시정지`, `3D 원래 보기`로 한국어 동작을 설명합니다.
- `TURN_MS=20000`, 한 번의 명시적 Play마다 유한 360°만 회전합니다.
- 일시정지는 현재 각도와 누적 활성 재생 시간을 보존합니다. 재생은 그 각도에서 이어집니다.
- reset은 즉시 최초 각도 `-0.83775804 rad`로 복귀하고 정지합니다.
- 20초가 끝나면 최초 각도로 정확히 복귀해 정지하며 아이콘도 `▶`로 돌아옵니다.
- 상태 변경은 기존 rAF를 취소하고 해당 상태의 최초 각도에서 정지합니다.
- 자동재생, 무한회전, 랜덤, 외부 네트워크, frame/image swap이 없습니다.
- `prefers-reduced-motion`은 CSS transition만 끄며 Play 이벤트와 rAF 경로는 막지 않습니다. 따라서 명시적 Play는 그대로 작동합니다.

## 보존 확인

- 상태 수: `2 / 2 / 2 / 3` 보존
- 상태 id·라벨·story/alt 보존
- 기존 note 문면 보존
- `math_decl()`의 fixture와 claims 보존
  - 접점 높이 `0.5848708561971804`
  - 경사진 점 높이 `.982`
  - 편미분 `3`
  - Hessian 고유값 부호 `[2,-2]`
- 상태 버튼에는 선택한 상태의 요소만 DOM에 구성하므로 다른 상태의 접평면·절단면·부호 라벨을 흐리게 미리 노출하지 않습니다.

## 검증 증거

### 정적·수학·결정론 검증

- `python3 -m py_compile .../build-v3-html.py` → exit 0
- `backend/.venv/bin/python tools/viz/mathcheck.py <4 assets>` → **4/4 통과**
- 네 3D 생성물의 금지 문자열 검사 → `rotation-stop`, 텍스트 `재생`/`정지` 버튼, `TURN_MS=8000`, `.frame`, `scene.innerHTML`, `Math.random`, `Date.now` 0건. 빌더 안의 `.frame` 문자열은 이번 범위 밖 2D 자산의 legacy-state 복구·직접 도식 생성 경로에만 남아 있습니다.
- 외부 URL은 네트워크 참조가 아니라 SVG DOM 생성을 위한 표준 namespace `http://www.w3.org/2000/svg`만 존재합니다.
- 재생성 전후 SHA-256 동일:
  - tangent: `d8ab3ae5c2a878e9801a70740154a9508ad1db861329f1e519c07038839f2cb7`
  - minimum: `5e848e9c375bc920292b22fafdb02a443e23473499d80111fead6023526dc9b7`
  - partial: `e15077d23d524150be77a7eac47d30950963b8a1edbae6a487cef03dfa756727`
  - hessian: `3838778fbe3bede3c64843822ec6657659d541765fdc08077ed609cf3d3e91a8`

시스템 Python에는 `sympy`/`matplotlib`이 설치되어 있지 않아 도구 자체 import가 실패했습니다. 프로젝트 검증 환경인 `backend/.venv/bin/python`으로 빌드와 mathcheck를 실행했으며 위 결과는 그 환경의 실제 exit 0입니다.

### 실제 Chrome 브라우저 — desktop

- viewport `1280×900`
- 네 자산 모두 문서 `clientWidth=1280`, `scrollWidth=1280`으로 가로 overflow 0
- body 폭 960px, stage 폭 932px, SVG `770×520.265625px`
- 실제 SVG 비율 `1.480013...`, viewBox 비율 `740/500=1.48`과 일치해 왜곡 0
- 네 자산 모두 controls 2개, stage SVG 1개, 상태 수 `2/2/2/3`

### 실제 Chrome 브라우저 — 360px

- 네 자산 모두 `clientWidth=360`, `scrollWidth=360`으로 가로 overflow 0
- stage 폭 340px, SVG 폭 334px, 최종 SVG 비율 `1.480024...`
- controls 2개, stage SVG 1개, legacy `.frame` 0개
- state 수 `2/2/2/3`, 최초 방위각 `-0.83775804`, 최초 `data-running=false`
- h1은 `word-break:keep-all`로 한국어 단어 중간 분리를 막았습니다.
- 작은 화면에서 tick/axis/focus label을 별도 확대해 축과 핵심 부호가 읽히도록 했습니다.

### 실제 Chrome 브라우저 — 제어 시퀀스

대표 `tangent-plane-3d`:

- 최초: `azimuth=-0.83775804`, `▶`, node 639
- Play 0.7초 뒤: `azimuth=-0.53302355`, `Ⅱ`, `running=true`, node 639, viewBox/stage 크기 불변
- pause: `azimuth=3.96887872`에서 0.35초 뒤에도 동일, `▶`, node 639
- resume 0.5초 뒤: `azimuth=4.21392295`, `Ⅱ`, node 639
- 자연 20초 종료: `azimuth=-0.83775804`, `▶`, `running=false`, status=`한 바퀴 회전이 끝나 원래 보기에서 정지했습니다.`, node 639
- reset: 즉시 `-0.83775804`, `▶`, `running=false`
- 회전 중 `확대` 상태 전환: rAF 취소, `state=zoom`, `-0.83775804`, `▶`, stage/viewBox 불변. 상태 자체가 바뀌므로 장면 node 수는 535로 재구성됩니다.

나머지 공통 상태머신 실브라우저 점검:

| 자산 | 재생 중 | reset 뒤 | node 수 불변 |
|---|---|---|---:|
| derivative-zero-minimum | `Ⅱ`, running, azimuth 변화 | `▶`, stopped, `-0.83775804` | 647 |
| partial-slice-3d | `Ⅱ`, running, azimuth 변화 | `▶`, stopped, `-0.83775804` | 650 |
| hessian-surfaces-states | `Ⅱ`, running, azimuth 변화 | `▶`, stopped, `-0.83775804` | 648 |

- Chrome console error 0건
- Browser 검증 뒤 임시 viewport override와 검증 탭을 정리했습니다.

## 자가신고

- 회전 중 DOM 동일성은 node 수만으로 추정하지 않았습니다. 소스에서 rAF 경로가 `projectScene()`만 호출하고, `buildState()`/`clearLayers()`는 상태 버튼 경로에서만 호출되는 것을 함께 확인했습니다. 브라우저에서도 각 재생·일시정지·재개 동안 node 수, SVG 1개, viewBox, stage 크기가 불변이었습니다.
- 렌더러는 WebGL/Plotly가 아니라 자체완결 SVG의 perspective projection + camera-depth painter 정렬입니다. z 값으로 원근과 가림 순서를 매 프레임 다시 계산하며, surface wire mesh·floor grid·축·tick으로 공간 기준을 유지합니다. 강조 접평면·절단면·단면은 학습 증거를 가리지 않도록 surface 위 focus layer에 유지한 의도적 교육 표현입니다.
- 상태를 바꿀 때는 서로 다른 수학 증거를 보여 주므로 장면 노드를 재구성합니다. 이는 재생 순간의 renderer swap이 아니며, 요구대로 상태 변경과 동시에 최초 각도·정지로 복귀합니다.
- 일반 `python3 tools/viz/mathcheck.py`의 실패는 자산 실패가 아니라 시스템 Python의 `sympy` 부재였습니다. 프로젝트 가상환경에서 4/4 통과를 확인했습니다.
