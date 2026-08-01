# 저자 보고서 — Round 9 제품 iframe 세로 overflow 수정

## 중계받은 FAIL과 수정 범위

Round 8은 가로 overflow만 측정했고, 실제 제품 높이 계약인 `772×640`에서 네 문서가 `scrollHeight=701`이었습니다. story 하단은 `640.84px`, note 하단은 `670.22px`여서 내부 세로 스크롤과 하단 잘림이 생겼습니다.

이번 라운드는 이 결함만 수정했습니다.

- 소스: `visualizations/src/build-v3-html.py`
- 생성물: `tangent-plane-3d.html`, `derivative-zero-minimum.html`, `partial-slice-3d.html`, `hessian-surfaces-states.html`
- 새 보고서: 본 파일
- concept/index/frontend/notes 및 다른 자산은 수정하지 않았습니다.

## 변경 내용

세로 공간을 실제로 차지하는 세 항목만 조정했습니다.

1. SVG 최대 폭을 `770px → 650px`로 낮췄습니다. `viewBox="0 0 740 500"`와 `height:auto`는 그대로이므로 장면 비율이나 투영은 바뀌지 않습니다. 제품 폭 772px에서 SVG는 `650×439.1875px`로 표시됩니다.
2. `.note`의 브라우저 기본 하단 paragraph margin을 없애고 `margin:8px 0 0`으로 명시했습니다.
3. body 하단 padding을 `18px → 12px`로 줄였습니다. 모바일의 기존 `padding:10px 10px 14px` 규칙은 그대로 유지됩니다.

장면 renderer, surface/grid/axis/tick/focus 구성, JS 상태머신, 버튼, 상태 데이터, fixture/claim에는 변경이 없습니다.

## 실제 Chrome 제품 크기 검증

### `772×640`

네 자산의 모든 9개 상태를 직접 눌러 측정했습니다.

| 자산 | 상태 | clientHeight | scrollHeight | story bottom | note bottom | 판정 |
|---|---|---:|---:|---:|---:|---|
| tangent-plane-3d | full / zoom | 640 | 640 | 594.234375 | 621.609375 | PASS |
| derivative-zero-minimum | slope / minimum | 640 | 640 | 594.234375 | 621.609375 | PASS |
| partial-slice-3d | x-slice / y-slice | 640 | 640 | 594.234375 | 621.609375 | PASS |
| hessian-surfaces-states | bowl / dome / saddle | 640 | 640 | 594.234375 | 621.609375 | PASS |

- 네 자산 모두 `documentElement.scrollHeight <= clientHeight`
- body 자체 높이는 634px
- story/note 모두 viewport 안에 완전히 노출
- 세로 scrollbar가 사라져 `clientWidth=scrollWidth=772`
- 회전 중에도 `scrollHeight=640`, note bottom `621.609375`로 불변

### `360×640`

네 자산의 모든 9개 상태를 직접 눌러 측정했습니다.

| 자산 | 상태 | clientHeight | scrollHeight | 최대 story bottom | 최대 note bottom | 판정 |
|---|---|---:|---:|---:|---:|---|
| tangent-plane-3d | full / zoom | 640 | 640 | 363.453125 | 410.203125 | PASS |
| derivative-zero-minimum | slope / minimum | 640 | 640 | 362.3125 | 409.0625 | PASS |
| partial-slice-3d | x-slice / y-slice | 640 | 640 | 362.3125 | 389.6875 | PASS |
| hessian-surfaces-states | bowl / dome / saddle | 640 | 640 | 381.0625 | 427.8125 | PASS |

- 네 자산 모두 가로·세로 overflow 0
- story/note 모두 완전 노출
- controls 2개와 상태 수 `2/2/2/3` 유지
- 상태 변경 뒤 `running=false`, `azimuth=-0.83775804` 유지

## 회귀 보존 증거

- `python3 -m py_compile visualizations/src/build-v3-html.py` → exit 0
- `backend/.venv/bin/python tools/viz/mathcheck.py <4 assets>` → **4/4 통과**
- Chrome console error → 0건
- 회전 중 Hessian 상태:
  - `Ⅱ`, `running=true`
  - SVG 장면 node 수 644로 불변
  - `scrollHeight=640`, note bottom 불변
- reset 뒤:
  - `▶`, `running=false`
  - `azimuth=-0.83775804`
  - 동일 node 수 644
- Round 8의 동일 SVG scene graph, 20초 유한 회전, pause/resume/reset/state reset 코드는 변경하지 않았습니다.
- `rotation-play`의 `▶/Ⅱ` 토글과 인접 `rotation-reset`의 `↻` 두 버튼만 유지합니다.
- frame/image swap, 자동재생, 무한회전, 랜덤, 외부 네트워크는 여전히 없습니다.

## 결정론 재생성

네 자산을 다시 생성한 전후 SHA-256이 각각 동일했습니다.

- tangent: `beca90cc54ad7b3fca212d3fe6b2b19cc654fd2303737fef721df78ea0f2c959`
- minimum: `1e86e5e00af869c8bd0c2c3dd5a01a3f8ff3f8525503b9ed88dbecf7c33e8189`
- partial: `4d6db2075460c4d4003a26cf412986e3821e473e96548871cc249a94231da08c`
- hessian: `bd746c07ef10d4a5443bd4df2bc9e9fdccba1bcbf6f5e88c7129ab6a0cf54252`

## 자가신고

- Round 8 보고의 “overflow 0”은 가로만 측정한 불완전한 주장이라 철회합니다. Round 9에서는 `documentElement`와 body의 `clientHeight/scrollHeight`, story/note의 실제 bounding rect 하단을 모두 측정했습니다.
- 최초 상태만 측정하지 않았습니다. 두 viewport에서 9개 상태를 모두 클릭해 story 길이 변화까지 포함했습니다.
- 장면을 세로로 억지 압축하지 않았습니다. SVG 비율은 계속 `740:500`이며 폭만 650px 상한으로 조정했습니다.
- 772×640에서 note 하단과 viewport 사이 여유는 약 18.39px입니다. body content 높이 634px로 6px의 문서 높이 여유도 남겼습니다.
