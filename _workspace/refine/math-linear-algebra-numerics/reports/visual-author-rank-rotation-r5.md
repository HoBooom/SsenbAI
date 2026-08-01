# 챕터 2 `rank-collapse-states` 회전 제어 — 저자 보고 Round 5

## 반려 원인과 수정

- Round 4는 `prefers-reduced-motion: reduce`일 때 사용자가 `재생`을 명시적으로 눌러도 회전을 시작하지 않았습니다. 이는 자동 모션을 피한다는 접근성 의도를 사용자의 직접 명령보다 앞세워, 필수 관찰인 360° 회전을 도달 불가능하게 만든 결함이었습니다.
- `playRotation()`의 reduced-motion 조기 종료 분기와 관련 JS 변수를 소스·생성 HTML에서 제거했습니다.
- 자동재생은 여전히 0건입니다. 회전은 `재생` 클릭으로만 시작하며, 8초 동안 현재 상태를 360° 한 번 회전한 뒤 시작 각도로 돌아와 자동 정지합니다.
- `prefers-reduced-motion` CSS는 비본질적 transition·scroll animation을 끄는 용도로 남겼습니다. 사용자가 직접 요청한 핵심 3D 회전은 정상 실행합니다.

## 보존 불변식

- 이산 상태 `3D 물체` / `그림자` / `겹침`, fixture `A=(1,1,3)`, `B=(1,1,1.5)`를 보존했습니다.
- 수학 claim `same_xy=1`, `depth_gap=1.5`, `projected_gap=0`, 상태 story·readout·alt·색 문법을 바꾸지 않았습니다.
- 16개 build-time WebP 프레임, 8초 회전, 프레임 경계를 넘을 때만 `src`를 바꾸는 성능 규율, Stop 즉시 중단, `aria-pressed`·live status를 보존했습니다.
- concept/index/frontend 및 다른 시각자료는 수정하지 않았습니다.

## 최종 브라우저 검증

재생성된 최종 HTML을 Chrome DevTools에서 `360×800` viewport로 계측했습니다.

- 가로 overflow: `innerWidth=360`, `htmlScrollWidth=360`, `bodyScrollWidth=360` → 0px.
- 우상단 회전 제어: `x=263.90625`, `width=87.09375`, `right=351` → viewport 안.
- 정상 모션: Play 0.65초 뒤 `frame 0→1`, `재생 aria-pressed=true`, rAF active.
- 정상 Stop: 클릭 뒤 frame 1, `정지 aria-pressed=true`, rAF null; 0.30초 뒤에도 frame 1 유지.
- 정상 자동정지: 다시 Play 후 8.40초에 시작 frame 1로 복귀, `정지=true`, rAF null, `360도 회전이 끝나 자동으로 정지했습니다.` 안내.
- **reduced-motion 강제 상태**: Play 0.65초 뒤 `frame 0→1`, `재생=true`, rAF active로 실제 회전 시작.
- reduced-motion Stop: 클릭 뒤 frame 1, `정지=true`, rAF null로 즉시 중단.
- reduced-motion 자동정지: 다시 Play 후 8.40초에 시작 frame 1로 복귀, `정지=true`, rAF null, 자동 정지 안내.

## 게이트·결정성

- `backend/.venv/bin/python tools/viz/mathcheck.py .../rank-collapse-states.html` → `1/1 통과`, exit 0.
- Python 소스 `py_compile` 통과.
- 생성 HTML: `992,707 bytes`, SHA-256 `de056aed2f00944577240962481fe75b76d40ae9274fed3754616b2bf9e5cb22`.
- 프레임 생성 fixture·카메라·16개 각도·WebP 경로는 Round 4와 동일하며, Round 4에서 동일 생성 소스의 연속 실행 SHA 일치를 확인했습니다. Round 5는 결정론적 JS 조기 종료 분기만 제거한 뒤 소스에서 HTML을 다시 생성했습니다.
- 최종 HTML의 외부 `http://`·`https://`, `Math.random`, `Date.now`, `new Date`, 자동재생 호출은 0건입니다.

## 수정 범위

- `_workspace/content/math/linear-algebra-numerics/visualizations/src/rank-collapse-states.py`
- `_workspace/content/math/linear-algebra-numerics/visualizations/rank-collapse-states.html`
- 이 보고서

