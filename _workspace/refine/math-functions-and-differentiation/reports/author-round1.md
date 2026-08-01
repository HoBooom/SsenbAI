# 챕터 3 개선 저자 보고 — Round 1

## 작업 범위

- 본문 staging은 기준선 FAIL인 §1 `model-is-a-function`, §4 `partial-derivatives-and-gradient`만 수정했습니다.
- PASS인 §2·§3·§5·§6·§7 본문, `concept.json`, notebook, frontend는 수정하지 않았습니다.
- visible 시각자료 21개를 자체완결 HTML로 이관하고 해당 index 항목만 `interactive`로 전환했습니다.
- 기존 21개 프레임 생성 소스와 `frames/`는 삭제하지 않았습니다. 소스는 각각 `src/{id}.v2-frames.py.bak`으로 보존했습니다.

## 실제 본문 diff

### §1 모델은 함수다

1. ReLU를 모든 은닉층의 단일 기본값, softmax를 모든 다중 분류의 예외 없는 마지막 층, GELU를 모든 LLM의 사실상 기본값으로 읽히게 하던 문장을 조건부 설명으로 고쳤습니다.
2. 다중 라벨에서는 독립 sigmoid가 맞고, Transformer 계열도 GELU 외에 SiLU 등을 쓸 수 있다는 판독 경계를 추가했습니다.
3. `activation-necessity-states` 해설의 “ReLU 한 겹”을 실제 fixture와 같은 “1층과 2층 뒤 두 위치”로 고쳤습니다.
4. code 해설에서 `relu` 출력을 파란 곡선이라고 부르던 오류를 실제 색 규약인 “주황 꺾인 곡선”으로 고쳤습니다.

보호: 모델=함수, 층=합성 부품, 활성화가 선형 합성의 표현력 한계를 깬다는 세 문장 골격과 `3→7`, `5→11`, `linear == a*x+b` fixture는 유지했습니다.

### §4 편미분과 gradient

1. `$w \leftarrow w-\eta\nabla L$`을 모든 optimizer의 공통 갱신식으로 부르던 문장을 “기본 경사 하강법의 식”으로 한정했습니다.
2. Adam은 gradient의 과거 평균·제곱 평균을 추적해 파라미터별 이동량을 조절하므로 같은 식이 아니라는 경계를 세웠습니다.
3. 학습 순서의 3단계를 “gradient 반대로 이동”에서 “선택한 optimizer 규칙으로 업데이트”로 바꿨습니다.

보호: `∂f/∂x=3`, `∂f/∂y=2`, `∇f=(3,2)`, gradient=최급상승, 학습 방향=`-∇L`, code 출력 `12.0/[12. 4.]/12.0003`은 유지했습니다.

## 시각자료 이관

| 경로 | 자산 수 | 대상 |
|---|---:|---|
| C — matplotlib→mplsvg | 7 | `ai-common-functions`, `network-as-functions`, `activation-necessity-states`, `derivative-tangent-2d`, `gradient-direction-states`, `secant-h-shrink-states`, `fd-error-ushape-states` |
| A — 자유 배치 SVG/HTML | 10 | `function-machine`, `chain-rule-relay-states`, `mlp-as-composition`, `jacobian-fill-states`, `jacobian-chain-shapes-states`, `gradcheck-vs-backprop`, `forward-backward-flow-states`, `backprop-graph-steps-states`, `backprop-one-pass-states`, `training-loop-cycle` |
| Plotly3D — 실제 곡면 | 4 | `tangent-plane-3d`, `partial-slice-3d`, `derivative-zero-minimum`, `hessian-surfaces-states` |

- 플롯은 동일 축척·원점·격자를 유지하고 상태별 outer `viewBox`를 정규화했습니다.
- 수치 그림은 기존 fixture와 상태 수를 유지했습니다. 3D도 기존 2~3개 상태를 버튼으로 임의 점프할 수 있습니다.
- 본문 대괄호 상태 라벨과 버튼을 대조했습니다. §3의 기존 축약 라벨은 버튼도 `1단계/2단계/전체`로 맞췄고, §2도 `기울기 −3/+3/0`, `전체 뷰/확대`로 맞췄습니다.
- slider, 자유 입력, 자동 난수 데이터는 없습니다.
- `src/build-v3-html.py` 한 번으로 21개 HTML과 visible index 배선을 결정론적으로 재생성합니다.

## index 불변식

- 전체 항목 수: 29 → 29
- 이관 뒤 타입 분포: `interactive=23`, `animation=1`, `frames=5`
- visible 21개: 모두 `type=interactive`, `asset={id}.html`, 파일 존재
- hidden 후보 5개 legacy `frames`와 기존 interactive/animation 항목은 유지

## 검증 결과

```text
mathcheck (visible 21개): 21/21 PASS
index_count=29
visible_registered=21
legacy_source_backups=21
sliders=0
forbidden_runtime(Math.random/Date.now/new Date)=0
§1 JSON parse=PASS
§4 JSON parse=PASS
deterministic rebuild: 1차/2차 SHA-256 diff=0
mplsvg 다상태 root viewBox unique count=1 (7/7)
```

Plotly3D는 오프라인 번들을 유지하되 번들 내부의 사용하지 않는 문서 URL을 제거하고 내부 ID/시간 헬퍼를 고정해 자체완결성과 결정론 게이트를 함께 통과시켰습니다. 4개 모두 `mathcheck` PASS입니다.

## 저자 자가신고

- 자가신고 1: `network-as-functions`는 네 상태 중 세 상태가 실제 산점·결정경계 비교이므로 자산 전체를 경로 C로 분류했습니다. 첫 상태의 함수 상자도 같은 mplsvg 캔버스 안에서 보여 주며, 수치 플롯 위에 별도 손좌표 SVG를 겹치지는 않습니다.
- 자가신고 2: Plotly 자체완결 파일은 약 5MB씩으로 2D SVG보다 큽니다. 이는 실제 3D 곡면 네 자산에만 한정했으며, shared Plotly 최적화는 frontend 범위라 이번 작업에서 건드리지 않았습니다.
- 자가신고 3: 브라우저 전수 육안 검수는 이번 저자 라운드에서 수행하지 않았습니다. 자동 검사는 상태 수·라벨·viewBox·결정론·mathcheck·index 배선을 확인했고, 화면별 배치·겹침은 독립 critic 육안 검수 대상으로 넘깁니다.

