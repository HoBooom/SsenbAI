# 챕터 3 개선 저자 보고 — Round 2

## 범위와 보호

- critic Round 1의 `## 아쉬운 점`에 해당하는 시각자료 생성기·HTML·index만 수정했습니다.
- §1·§4의 Round 1 본문 개선은 그대로 유지했습니다.
- PASS 본문 §2·§3·§5·§6·§7, fixture 수치, code/static output, `concept.json`, frontend, 다른 장은 수정하지 않았습니다.
- index 29개, visible 21개, legacy source backup 21개, legacy frames를 유지했습니다.

## 실제 diff

### 1. 3D 백지 해소

- Plotly 번들의 `Date.now` 등 토큰을 문자열 치환하던 코드를 제거했습니다. 공식 번들을 유효한 상태 그대로 base64에 넣어 자체완결 HTML에서 실행합니다.
- `tangent-plane-3d`, `partial-slice-3d`, `derivative-zero-minimum`, `hessian-surfaces-states`에 기존 2~3개 상태를 실제 trace visibility로 연결했습니다.
- 접평면의 `확대` 상태는 전체 곡면 trace를 숨기고 접점 주변의 고밀도 local surface trace를 드러냅니다. 비교 기준이 흔들리지 않도록 카메라와 x/y/z range는 전체 상태와 동일하게 유지합니다.
- Plotly 제목과 상태 버튼이 겹치지 않도록 HTML heading과 plot stage를 분리했습니다.

### 1-b. 3D 공간 기준 보강

- 네 자산 모두 x/y/z 축 범위와 1단위 눈금을 고정하고, 같은 카메라 `(1.7,-1.7,1.25)`와 aspect ratio를 상태 전환 동안 유지합니다.
- 모든 곡면에 x/y wire contour를 얹고 z 등고선을 바닥에 투영했습니다. 곡면의 높이 변화와 굴곡 방향을 축·바닥 격자에 동시에 맞춰 읽을 수 있습니다.
- 접평면 자산은 주황 경계선과 접점에서 바닥으로 내린 파란 높이 기준선을 추가했습니다. 학습자는 접평면이 곡면에 닿는 위치와 어느 방향으로 기울었는지 판단할 수 있습니다.
- 편미분 자산은 상태마다 `y=1` 또는 `x=1.5` 절단 평면을 실제 반투명 면으로 표시합니다. 학습자는 “다른 변수를 고정한다”가 곡면에서 어느 평면을 선택하는 동작인지 판단할 수 있습니다.
- 미분 0 자산은 경사진 점의 접평면과 원점의 수평 접평면을 상태별로 교체하고, 경사진 점에는 바닥까지 높이 기준선을 둡니다. 학습자는 점의 위치가 아니라 접평면의 기울기 유무로 두 상태를 구분할 수 있습니다.
- Hessian 자산은 볼록·오목·안장 곡면 모두 동일 축·카메라에서 mesh와 바닥 등고선을 공유합니다. 학습자는 화면 크기 변화가 아니라 x/y 방향 굴곡 부호로 세 상태를 판정할 수 있습니다.

### 2. 역전파 방향과 단계 공개

- `forward-backward-flow-states`: 순전파 SVG path는 `M128.0,122 H167.5`, 역전파는 `M167.5,122 H128.0`으로 반전했습니다. 역전파 상태 라벨도 `∂L/∂ŷ → ∂L/∂w₂ → ∂L/∂w₁ → 입력 민감도` 역할을 화면에 표시합니다.
- 다음 직접저작 다상태 자산은 상태별 도식을 따로 만들었습니다: `chain-rule-relay-states`, `mlp-as-composition`, `jacobian-fill-states`, `jacobian-chain-shapes-states`, `forward-backward-flow-states`, `backprop-graph-steps-states`, `backprop-one-pass-states`.
- 예: 연쇄법칙 첫 상태에는 `Δx=1 → ×2 → Δu=2`만 있고 `×3`, `Δy=6`은 없습니다. 두 번째 상태에는 `Δu=2 → ×3 → Δy=6`, 전체 상태에만 다섯 요소가 함께 나옵니다.
- 역전파 계산 그래프의 출발 상태에는 `y=6`, `∂y/∂y=1`만 있고 최종 `∂y/∂w₁=3`은 마지막 상태에서만 나타납니다.

### 3. 높이 잘림

- visible interactive 21개의 `sandbox.max_height_px`를 600에서 920으로 높였습니다.
- 실제 768px 폭에서 `activation-necessity-states`의 visible 하단은 625.6px, `gradient-direction-states`는 840.1px로 측정되어 모두 920px 안에 들어옵니다.

### 4. 실제 fixture로 통제 비교 복원

- `activation-necessity-states`: legacy fixture의 동일한 `W1/b1/W2/b2/W3/b3`를 두 forward에 공유하고 ReLU 적용 여부만 바꿉니다. 비활성 합성이 `0.86x+2.20`인지 assert합니다.
- `network-as-functions`: linear 상태는 seed 0 데이터에 `np.polyfit`으로 실제 최소제곱선을 구합니다. sigmoid 상태는 seed 2 V자 데이터에 400회 결정론적 gradient descent로 학습한 로지스틱 경계를 그립니다. network 상태는 기존 고정 MLP의 `x₂=|x₁|-0.1` 경계를 유지합니다.

### 5. 실제 수치 mathcheck

R1의 공통 `identity(1)` claim을 제거했습니다. 숫자가 학습 근거인 자산은 실제 정의를 순수 JS와 sympy에서 독립 재유도합니다.

| 자산 | 실제 claim |
|---|---|
| `function-machine` | `2×3+1=7` |
| `ai-common-functions` | logits `[2,1,.1]`의 첫 softmax 확률 `0.659…` |
| `activation-necessity-states` | 공유 3층 가중치의 유효 기울기 `0.86` |
| `network-as-functions` | 고정 MLP 경계점 logit `0` |
| `derivative-tangent-2d` | `f(x)=x²-1`, `x=1.5`의 기울기 `3` |
| `gradient-direction-states` | `∇(x²+y²)|(1.5,1)=(3,2)` |
| `secant-h-shrink-states` | `h=.05` 할선 기울기 `2.05` |
| `fd-error-ushape-states` | `h=10⁻⁴` 전방차분 `4.0001` |
| `chain-rule-relay-states` | `2×3=6` |
| `partial-slice-3d` | `∂(x²+y²)/∂x=3` |
| `tangent-plane-3d` | 접점의 곡면 높이 `sin(1.2x)cos(1.2y)` |
| `derivative-zero-minimum` | 경사진 점의 손실 `0.982` |
| `jacobian-chain-shapes-states` | 합성 shape `(2,4)` |
| `backprop-graph-steps-states` | `∂y/∂w₁=w₂x=3` |
| `hessian-surfaces-states` | 안장 고유값 부호 `(2,-2)` |

숫자가 계산 결과가 아닌 순수 흐름/기호 주소 자산은 `kind:"diagram"`, 빈 claims로 선언했습니다.

## 실제 브라우저 검증

Chrome에서 localhost로 생성 HTML을 직접 열어 확인했습니다.

```text
tangent-plane-3d: canvas=1, plot=1, console errors=0
partial-slice-3d: canvas=1, plot=1, console errors=0
derivative-zero-minimum: canvas=1, plot=1, console errors=0
hessian-surfaces-states: canvas=1, plot=1, console errors=0
tangent 전체→확대: 같은 축·카메라에서 전체 곡면→접점 주변 local surface로 실제 trace 전환
forward arrow path:  M128.0,122 H167.5
backward arrow path: M167.5,122 H128.0
768px activation visible bottom: 625.6px < 920px
768px gradient visible bottom: 840.1px < 920px
```

critic이 구체적으로 지목한 연쇄법칙·역전파 계산 그래프·순전파/역전파 자산은 모든 버튼의 visible DOM 텍스트와 화살표 path를 확인했습니다. 나머지 직접저작 상태는 생성 결과 정적 검사를 수행했습니다. 브라우저 테스트 후 임시 viewport는 기본값으로 복원했습니다.

## 자동 검증

```text
mathcheck visible 21개: 21/21 PASS
연속 두 번 생성 SHA-256 diff: 0
index 항목: 29
타입 분포: interactive=23, animation=1, frames=5
visible max_height_px: 920
legacy source backup: 21
```

## 저자 자가신고

- Plotly self-contained 파일은 번들 때문에 여전히 자산당 수 MB입니다. 실제 3D 네 건으로 한정했고 runtime 정상 실행을 브라우저로 확인했습니다.
- mathcheck는 숫자가 결론을 가르는 15개 자산에 실제 claim을 두었습니다. 나머지 6개는 계산 결과를 화면에 제시하지 않는 흐름·기호 도식이라 diagram으로 선언했습니다.
- `network-as-functions`의 로지스틱 학습 결과는 생성 Python에서 실측하지만 브라우저 JS claim은 고정 MLP 경계의 독립 검산을 담당합니다. 로지스틱 최적화 전체를 sympy claim으로 중복 구현하지 않았습니다.
