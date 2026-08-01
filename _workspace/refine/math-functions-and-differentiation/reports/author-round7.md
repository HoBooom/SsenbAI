# 챕터 3 reduced-motion 명시적 재생 교정 — Author Round 7

## 중계받은 결함

Round 6 자산은 `prefers-reduced-motion: reduce` 환경에서 사용자가 우상단 `재생`을 직접 눌러도 회전을 생략했습니다. 자동재생을 막는 것과 사용자가 명시적으로 요청한 유한 회전까지 막는 것을 구분하지 못해, 해당 환경에서는 360°를 관찰할 경로가 없었습니다.

## 수정

- 생성 소스 `ROTATION_JS`에서 `matchMedia('(prefers-reduced-motion: reduce)')`에 따른 재생 차단 분기를 제거했습니다.
- 자동재생은 추가하지 않았습니다. 페이지 진입·상태 변경·회전 완료 시에는 기존 matplotlib 토큰 SVG 정지 화면을 유지합니다.
- reduced-motion 환경에서도 **사용자가 `재생`을 명시적으로 눌렀을 때만** 현재 상태를 8초 동안 정확히 한 바퀴 회전합니다.
- CSS의 reduced-motion 전환 제거 규칙은 유지했습니다. 버튼·상태 전환의 불필요한 CSS transition은 없지만, 명시적으로 요청한 360° 관찰은 가능해졌습니다.
- `정지` 즉시 rAF 취소·현재 각도 고정, 8초 뒤 자동 정지·기존 정지 SVG 복귀는 그대로 유지했습니다.

## 변경 범위

- `_workspace/content/math/functions-and-differentiation/visualizations/src/build-v3-html.py`
- 생성 HTML 4개:
  - `tangent-plane-3d.html`
  - `derivative-zero-minimum.html`
  - `partial-slice-3d.html`
  - `hessian-surfaces-states.html`
- 이 저자 보고서

`index.json`, `concept.json`, 본문, 프론트 파일은 편집하지 않았습니다. Round 6의 15×15 동적 SVG 투영, 상태 2/2/2/3, 데이터·수식·색·수학 claim, 초기 카메라 `elev=24`·`azim=-48`, 정지 SVG는 변경하지 않았습니다.

## 결함 해소 직접 확인

- 소스와 네 생성 HTML에서 `matchMedia` 및 “동작 줄이기 설정에 따라 회전을 생략” 분기: **0건**
- reduced-motion Chromium에서 `재생` 클릭 400ms 뒤:
  - 회전 SVG 노출
  - 196개 이상 곡면 셀 렌더
  - `aria-pressed="true"`
  - `정지` 활성
  - live status “현재 상태를 한 바퀴 회전하고 있습니다.”
- 같은 환경에서 `정지` 클릭 직후:
  - 예약 rAF 취소
  - 현재 각도 SVG 유지
  - `aria-pressed="false"`
  - live status “사용자가 회전을 정지했습니다.”
- 다시 `재생` 후 8.2초:
  - 회전 SVG 숨김
  - 기존 정지 SVG 복귀
  - `정지` 비활성
  - live status에 자동 정지 명시

## localhost 360px 브라우저 검증

`python3 -m http.server 8766 --bind 127.0.0.1`로 시각자료 디렉터리를 임시 제공하고, Chromium viewport 360×800 + `reduced_motion='reduce'`에서 네 자산을 검증했습니다.

- `tangent-plane-3d`: 명시적 재생·즉시 정지·8초 자동 정지 PASS
- `derivative-zero-minimum`: 명시적 재생·즉시 정지·8초 자동 정지 PASS
- `partial-slice-3d`: 명시적 재생·즉시 정지·8초 자동 정지 PASS
- `hessian-surfaces-states`: 명시적 재생·즉시 정지·8초 자동 정지 PASS
- 네 자산 모두 `body.clientWidth == body.scrollWidth == 360`: PASS
- stage `clientWidth == scrollWidth`, console error 0, page error 0: PASS
- 임시 localhost 서버는 검증 직후 종료했습니다.

## 생성·결정론·수학 검증

- 생성기 `py_compile`: PASS
- 생성기를 연속 두 번 실행한 뒤 SHA-256 동일: 4/4 PASS
  - `tangent-plane-3d.html`: `7c36ab4671625fbeb271aaf48c56d9a2b6d1a828746ad075818a8e449b4d0c60`
  - `derivative-zero-minimum.html`: `c819f28be1a15aeebbdd3e5dc6c76dcd679ac309d87d069882555c23975b58b4`
  - `partial-slice-3d.html`: `a1ef51e3f71a1af93610d7c25553c46827b4e41f90a1558bec8e6f4df5f61119`
  - `hessian-surfaces-states.html`: `fed92afc19ed11170f21bdf5247949e28124abe7e3dab4d57ebf7ad753163660`
- `backend/.venv/bin/python tools/viz/mathcheck.py <asset>`: 각 `1/1 통과`, 합계 4/4 PASS
- 외부 script/link/fetch/XHR/WebSocket, `Math.random`, `Date.now`, `new Date`, `setInterval`, `eval`, `atob`: 0건 유지

## 자가 점검과 독립 검증 요청

- 이번 수정은 자동재생을 도입하지 않고 **명시적 사용자 의도만 복원**했습니다.
- reduced-motion 환경에서도 회전이 끝없이 이어지지 않으며 8초·2π에서 반드시 정지합니다.
- 정지 상태만으로 핵심 판단이 가능한 Round 6 보호 계약을 유지했습니다.
- 데이터·상태·수학 claim·초기 카메라·본문 의미는 바뀌지 않았습니다.

독립 검증에서는 reduced-motion이 켜진 실제 제품 iframe에서 ① `재생` 클릭 직후 곡면 각도가 변하는지, ② `정지`가 즉시 현재 각도에서 얼리는지, ③ 8초 뒤 자동 정지와 기존 정지 SVG 복귀가 이루어지는지 확인해 주십시오.
