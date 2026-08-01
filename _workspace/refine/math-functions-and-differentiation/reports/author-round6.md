# 챕터 3 true-3D 유한 회전 추가 — Author Round 6

## 요청과 변경 범위

실제 노출 중인 3D 자산 네 개에 우상단 `재생`·`정지` 버튼과 **현재 선택 상태의 360° 1회 회전**을 추가했습니다.

- `tangent-plane-3d`
- `derivative-zero-minimum`
- `partial-slice-3d`
- `hessian-surfaces-states`

변경은 공용 생성 소스 `visualizations/src/build-v3-html.py`, 위 네 생성 HTML, 이 보고서에 한정했습니다. `index.json`, `concept.json`, 본문, 프론트 미러는 편집하지 않았습니다.

## 구현 결정

- **정지 화면 정본 보존:** 기존 상태별 matplotlib→토큰 SVG를 그대로 유지했습니다. 페이지를 열었을 때, 한 바퀴가 끝났을 때, 상태 버튼을 바꿨을 때는 기존 SVG가 보입니다. 따라서 축·눈금·곡면·접평면·절단면·단면곡선·접선·수학 claim을 모션 없이 판단할 수 있습니다.
- **가벼운 회전 레이어:** 사전 렌더 프레임을 추가하지 않고, 재생 중에만 동일 수식·범위·강조 요소를 하나의 SVG에 결정론적으로 재투영합니다. 15×15 격자의 196개 곡면 셀을 매 프레임 같은 순서로 생성하므로 새 자산 증가는 약 11KB이며 외부 런타임이나 네트워크가 없습니다.
- **카메라 보존:** 정지 SVG의 `elev=24`, `azim=-48`을 회전 레이어의 시작값 `ELEVATION=24°`, `START_AZIMUTH=-48°`로 그대로 옮겼습니다. 재생은 이 시작점에서 정확히 `2π`만 진행합니다.
- **유한 실행:** 재생 시간은 8초입니다. `progress < 1`일 때만 다음 `requestAnimationFrame`을 예약하고, 한 바퀴 뒤 기존 정지 SVG로 복귀하며 자동 정지합니다. `setInterval`이나 무한 rAF 루프는 없습니다.
- **즉시 정지:** `정지`를 누르면 예약된 rAF를 즉시 취소하고 현재 각도의 회전 SVG를 그대로 얼립니다. 다시 `재생`하면 현재 선택 상태를 시작 카메라에서 새로 한 바퀴 회전합니다.
- **상태 계약:** 상태 버튼을 누르면 회전을 취소하고 해당 상태의 기존 정지 SVG로 복귀합니다. 상태 수와 라벨은 2/2/2/3으로 유지했습니다.
- **접근성:** 회전 버튼 그룹 이름, `aria-controls`, 재생 `aria-pressed`, 상태별 회전 SVG `aria-label`, `aria-live` 상태 알림을 넣었습니다. `prefers-reduced-motion: reduce`에서는 모션을 생략하고 기존 정지 SVG를 유지하며 그 사실을 알립니다.
- **360px 대응:** 제목에 우측 버튼 여백을 예약하고, 420px 이하에서 버튼·상태 탭·stage 패딩을 줄였습니다. 회전 SVG는 고정 `viewBox="0 0 740 460"`을 폭 100%로 축소합니다.

## 보호 항목 확인

- `tangent-plane-3d`: 전체/국소 확대 범위, 접점 `P=(0.6,0.4)`, 회색 곡면, 파란 접평면, 높이 기준선을 보존했습니다.
- `partial-slice-3d`: `y=1`의 x 단면·기울기 3과 `x=1.5`의 y 단면·기울기 2, 절단면·접선을 보존했습니다.
- `derivative-zero-minimum`: 경사진 점 `(1.1,0.8,0.982)`의 기울어진 접평면과 원점의 수평 접평면을 보존했습니다.
- `hessian-surfaces-states`: 볼록·오목·안장 3상태와 x 단면=검정, y 단면=주황의 곡률 부호 비교를 보존했습니다.
- 기존 `viz-math` fixture와 claim은 수정하지 않았습니다. 각 자산은 기존 claim 1개를 그대로 갖습니다.
- 정적 HTML에서 외부 script/link/fetch/XHR/WebSocket, `Math.random`, `Date.now`, `new Date`, `setInterval`, `eval`, `atob`은 0건입니다.

## 자동·브라우저 검증

### 생성·결정론

- 생성: `MPLCONFIGDIR=/private/tmp/ssenbai-mpl backend/.venv/bin/python _workspace/content/math/functions-and-differentiation/visualizations/src/build-v3-html.py` — PASS
- 같은 명령을 다시 실행한 뒤 네 HTML SHA-256이 모두 동일했습니다.
  - `tangent-plane-3d.html`: `71875088c4a55ffa018517b69a0ce6438b615b28ff0462f94044ba7af5529829`
  - `derivative-zero-minimum.html`: `f4dbcce690c54689e66b7639efda214e494d7ff682ce49e42a9947497fd5dda2`
  - `partial-slice-3d.html`: `2e0372f18dce282b08cd8402daa25bd13e79f81acbd7bb0fe484d226b5aeaeba`
  - `hessian-surfaces-states.html`: `36b382e637a4532e9c8c6b79e8171ee3d0b03f023f7512c06f2b905ffb260a10`

### mathcheck

- `backend/.venv/bin/python tools/viz/mathcheck.py <asset>` — 네 자산 각각 `1/1 통과`, 합계 4/4 PASS

### 실제 Chromium 360px

- 네 자산의 9개 상태를 각각 선택한 뒤 재생·정지: PASS
- 재생 중 곡면 셀 196개 이상, 해당 상태 라벨이 회전 SVG 접근성 이름에 포함: PASS
- 정지 버튼 클릭 직후 rAF 취소·현재 각도 고정: PASS
- 재생 후 8.2초 대기 시 자동 정지·기존 SVG 복귀: 4/4 PASS
- `prefers-reduced-motion: reduce`에서 회전 생략·정지 SVG 유지·상태 알림: PASS
- 네 자산 모두 `body.scrollWidth == body.clientWidth == 360`, stage `scrollWidth == clientWidth`, console/page error 0: PASS
- `tangent-plane-3d` 정지·회전 중 360px 스크린샷을 육안 확인해 우상단 버튼, 상태 버튼, 축, 곡면, 접평면, 접점이 stage 안에서 잘리지 않음을 확인했습니다.

## 자가 점검과 독립 검증 요청

- 모션은 학습 판단의 전제가 아니며, 기본·완료·상태 전환 시 기존 정지 SVG만으로 핵심 결론에 도달합니다.
- 재생은 사용자 명시 동작으로만 시작하고 한 바퀴 뒤 반드시 끝납니다.
- 수동 정지는 현재 각도를 보존하므로 회전 중 보던 면을 멈춰 비교할 수 있습니다.
- 3D 데이터·상태·수학 claim·초기 카메라·본문 의미를 바꾸지 않았습니다.

독립 검증에서는 ① 9개 상태별 강조 요소가 회전 중에도 의미를 유지하는지, ② 수동 정지가 실제로 즉시 얼어붙는지, ③ 8초 뒤 자동 정지와 기존 정지 SVG 복귀가 확실한지, ④ 360px 실제 제품 iframe에서도 버튼·축·곡면이 잘리지 않는지를 우선 확인해 주십시오.
