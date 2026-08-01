# 챕터 2 `rank-collapse-states` 3D 회전 제어 — 저자 보고 Round 4

## 결과

- 기존 이산 상태 `3D 물체` / `그림자` / `겹침`과 fixture `A=(1,1,3)`, `B=(1,1,1.5)`를 그대로 유지했습니다.
- 우상단에 `재생`·`정지` 버튼을 두었습니다. `재생`은 현재 상태와 현재 카메라 각도에서 360°를 8초 동안 한 번 회전한 뒤 시작 각도로 돌아와 자동 정지합니다. `정지`는 진행 중인 `requestAnimationFrame`을 즉시 취소하고 그 각도를 유지합니다.
- 상태 버튼을 누르면 회전을 정지하고 해당 이산 상태의 기준 시점으로 이동합니다. 상태 해설과 `x=1, y=1`, `Δz=1.5`, `xy 투영 거리=0` readout은 바꾸지 않았습니다.
- 정지 상태만으로도 같은 `(x,y)`·다른 `z`와 하나의 투영점이라는 핵심을 읽을 수 있습니다. 회전은 가려진 축과 깊이를 보조 확인하는 기능입니다.

## 생성 방식과 성능 판단

- 기존 Plotly build-time raster 계보를 유지했습니다. 런타임 Plotly 번들 대신 Plotly/Kaleido가 저작 시점에 상태별 16개 각도(22.5° 간격)를 렌더합니다.
- 원본 PNG 3장 방식에서 고해상도 `1120×700` WebP 48장(16장×3상태)을 data URI로 내장했습니다. 파일은 자체완결이며 외부 네트워크 요청이 없습니다.
- 최종 HTML 크기: `992,975 bytes`(약 970 KiB). Plotly.js를 인라인하는 수 MB 방식보다 작고, 화면에서는 단일 `<img>`의 `src`만 바꾸므로 상태별 이미지 노드를 48개 유지하지 않습니다.
- 16프레임은 수학 트랙의 유한 상태 규율을 지키면서 8초 회전의 저작물 크기를 1MB 미만으로 제한하는 선택입니다. rAF는 시간만 계측하고 각 22.5° 경계를 넘을 때만 이미지를 바꿔 한 바퀴의 실제 `src` 변경을 16회로 제한합니다. 무한 rAF는 없으며 완료 분기에서 다음 프레임을 예약하지 않습니다.

## 접근성·모션

- 상태 버튼과 회전 버튼 모두 `aria-pressed`를 갱신합니다. 초기값과 자동 완료 뒤에는 `정지=true`, 재생 중에는 `재생=true`입니다.
- 회전 제어는 `role="group" aria-label="3D 회전 제어"`, 장면은 상태별 한국어 `alt`, 동작 결과는 `role="status" aria-live="polite"`로 제공합니다.
- `prefers-reduced-motion: reduce`에서는 프레임 애니메이션을 시작하지 않고 현재 정지 화면을 유지하며 그 사실을 라이브 영역에 알립니다.

## 검산 증거

### 수학·결정성

- `backend/.venv/bin/python tools/viz/mathcheck.py .../rank-collapse-states.html` → `1/1 통과`, exit 0.
- 동일 소스를 연속 재생성한 최종 HTML SHA-256이 두 번 모두 `07fa590c42d85e9ac4f5775afd7c281cdb5575e077996f4b798c419fded37b4f`였습니다.
- 최종 HTML에서 외부 `http://`·`https://`, `Math.random`, `Date.now`, `new Date`는 0건입니다.
- 화면 수치 선언은 보존했습니다: `same_xy=1`, `depth_gap=1.5`, `projected_gap=0`.

### 360px 브라우저 계측

- Chrome DevTools device metrics: `innerWidth=360`, `htmlScrollWidth=360`, `bodyScrollWidth=360` → 가로 overflow 0.
- 우상단 제어 bbox: `x=263.90625`, `width=87.09375`, `right=351`; stage bbox: `x=9`, `width=342`, `right=351`.
- 재생 0.65초 뒤 `currentFrame: 0→1`, `재생 aria-pressed=true`, `animationId!=null`을 확인했습니다.
- 정지 직후 `currentFrame=1`, `정지 aria-pressed=true`, `animationId=null`; 0.30초 뒤에도 frame 1로 같았습니다.
- 다시 재생해 8.40초 뒤 frame 1로 복귀하고 `정지 aria-pressed=true`, `animationId=null`, 자동 정지 안내가 노출됐습니다. 이 한 바퀴에서 MutationObserver가 센 `src` 변경은 정확히 16회였습니다.
- reduced-motion 강제 상태에서는 frame 0 유지, `정지 aria-pressed=true`, `animationId=null`을 확인했습니다.

## 결함 10유형 자가 점검

1. 그림의 주장: 같은 `(x,y)`·다른 `z`와 동일 투영점의 기하는 모든 회전 프레임에서 같은 3D fixture로 생성됩니다.
2. 목록 정합: 세 상태의 수·순서·문면을 보존했습니다.
3. 본문 인용 문자열: 상태 라벨·readout·story를 보존했습니다.
4. 결론 변수: `x`, `y`, 깊이 `z`, 투영선, 하나의 결과점이 화면에 남습니다.
5. 좁은 폭: 360px scrollWidth와 모든 핵심 컨트롤 bbox를 직접 계측했습니다.
6. 색 문법: A=primary, B=ink, 결과 S=orange 배정을 보존했습니다.
7. 출처·최상급: 세계에 대한 새 빈도·최상급 주장을 추가하지 않았습니다.
8. 순서 주장: 이산 상태의 기존 인과 순서를 바꾸지 않았습니다.
9. 자산 상호작용: concept/index/frontend는 수정하지 않았고 이 자산 내부 상태 전환만 변경했습니다.
10. 실제 반영: 소스 재생성 SHA, 생성 HTML 문자열, 실제 브라우저 상태를 각각 확인했습니다.

## 수정 범위

- `_workspace/content/math/linear-algebra-numerics/visualizations/src/rank-collapse-states.py`
- `_workspace/content/math/linear-algebra-numerics/visualizations/rank-collapse-states.html`
- 이 보고서

`concept.json`, `visualizations/index.json`, frontend 미러와 다른 자산은 수정하지 않았습니다.
