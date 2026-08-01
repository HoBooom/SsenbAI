# 수학 for 인공지능 3장 — 함수와 미분 개선 브리프

## 기준선

- 기준 시점: 2026-07-31 현재 워킹트리
- 원본: `_workspace/content/math/functions-and-differentiation/`
- staging: `_workspace/refine/math-functions-and-differentiation/sections/`
- staging 7개 JSON은 현재 section 객체의 수정 없는 기준선입니다.

## 대상 학습자와 개선 목표

- AI 엔지니어를 희망하는 대학생이며 함수·미분은 중·고등학생 수준의 변화율과 그래프부터 설명합니다.
- 함수 → 미분 → 연쇄법칙 → gradient → Jacobian/Hessian → gradient check → backpropagation이 하나의 학습 계산으로 이어지게 합니다.
- 수식의 모양보다 “입력을 조금 바꾸면 출력이 얼마나 반응하는가”와 “그 책임이 어느 경로로 전달되는가”를 판단하게 합니다.
- 5~7절의 긴 원고는 핵심을 주 흐름에 남기고 추가 유도만 예고가 분명한 collapse 후보로 검토합니다.

## 현재 분량 baseline

| 절 | 주 흐름 | 접기 | visible viz | 추정 |
|---|---:|---:|---:|---:|
| 1. `model-is-a-function` | 3,811자 | 0자 | 4 | 10.4분 |
| 2. `derivative-and-tangent` | 2,572자 | 0자 | 3 | 7.3분 |
| 3. `composite-functions-and-chain-rule` | 2,843자 | 0자 | 2 | 6.7분 |
| 4. `partial-derivatives-and-gradient` | 3,926자 | 0자 | 2 | 8.5분 |
| 5. `jacobian-and-hessian` | 5,800자 | 0자 | 3 | 12.7분 |
| 6. `gradient-check` | 4,539자 | 0자 | 3 | 10.6분 |
| 7. `ai-link-backpropagation` | 4,924자 | 0자 | 4 | 12.2분 |

## 절 앞뒤 연결

1. 모델을 작은 함수의 합성으로 정의하고, 함수의 입력을 조금 바꿨을 때 출력이 얼마나 변하는지 미분으로 넘깁니다.
2. 평균 변화율→접선·접평면→바닥 후보를 세우고, 여러 함수가 이어질 때 변화율을 곱해 전달하는 연쇄법칙으로 넘깁니다.
3. 연쇄법칙을 계산 그래프와 MLP 합성에 연결하고, 입력·파라미터가 여러 개일 때 방향별 민감도를 모으는 gradient로 넘깁니다.
4. 편미분을 gradient 화살표로 모아 손실을 낮추는 방향을 세우고, 벡터 입력·출력과 곡률을 다루는 Jacobian/Hessian으로 확장합니다.
5. 1차 민감도 행렬과 2차 곡률 행렬을 구분하고, 복잡한 미분 구현이 맞는지 수치적으로 확인하는 gradient check로 넘깁니다.
6. 해석 gradient와 유한차분의 오차를 비교해 구현을 검산하고, 실제 신경망에서 연쇄법칙을 역방향으로 누적하는 backpropagation으로 넘깁니다.
7. forward→loss→backward→update 한 회전을 종합하고 다음 장의 optimizer가 gradient를 사용해 파라미터를 갱신하는 문제로 연결합니다.

## notes에서 추출한 되돌리지 말 것

- §2 미분 신설의 핵심: 평균 변화율 수열 `3→2.1→2.01→2.001→2`, 접선은 위치마다 달라지는 값, 접평면은 국소 선형 근사, 미분 0은 바닥의 충분조건이 아니라 후보라는 범위.
- §3 연쇄법칙은 작은 함수의 국소 민감도를 경로 순서대로 곱하는 계산이며, 일반 함수에서는 `f'`를 `u=g(x)` 지점에서 평가합니다.
- §4 fixture `∂f/∂x=3`, `∂f/∂y=2`, `∇f=(3,2)`와 code 출력 `f=12.0`, `grad=[12. 4.]`, `approx=12.0003`을 보호합니다.
- gradient는 가장 빠른 증가 방향이며 학습은 `−∇L`로 내려갑니다. optimizer 갱신과 autograd `.grad`의 역할을 섞지 않습니다.
- §5 Jacobian/Hessian 최신 사용자 편집을 보호합니다. 특히 사용자 수동 소제목과 삭제된 NumPy code 블록을 과거 판본에서 되살리지 않습니다.
- Hessian은 곡률 정보이며 고유값 부호·민감도 해석의 범위를 과장하지 않습니다.
- §6 gradient check는 학습기가 아니라 검산기입니다. 수학의 극한과 코드의 유한한 `h`를 구분하고, 너무 큰 h의 절단오차와 너무 작은 h의 반올림오차가 만드는 U자형 오차를 유지합니다.
- gradient check 시 dropout·랜덤성을 끄고 같은 입력·파라미터를 비교하는 실무 조건을 보호합니다.
- §7 계산 그래프 fixture `x=1,w1=2,w2=3`과 forward/backward 단계, 한 번의 backward에서 chain rule 항이 경로에 결속되는 구조를 보호합니다.
- 모든 code/static output과 2026-07-18~19 사용자 병합 결과를 기준으로 하며 편집기 stale 저장 판본으로 되돌리지 않습니다.

## 현재 visible viz와 type

| 절 | viz id | type |
|---|---|---|
| model-is-a-function | `function-machine` | `frames` |
| model-is-a-function | `ai-common-functions` | `frames` |
| model-is-a-function | `network-as-functions` | `frames` |
| model-is-a-function | `activation-necessity-states` | `frames` |
| derivative-and-tangent | `derivative-tangent-2d` | `frames` |
| derivative-and-tangent | `tangent-plane-3d` | `frames` |
| derivative-and-tangent | `derivative-zero-minimum` | `frames` |
| composite-functions-and-chain-rule | `chain-rule-relay-states` | `frames` |
| composite-functions-and-chain-rule | `mlp-as-composition` | `frames` |
| partial-derivatives-and-gradient | `partial-slice-3d` | `frames` |
| partial-derivatives-and-gradient | `gradient-direction-states` | `frames` |
| jacobian-and-hessian | `jacobian-fill-states` | `frames` |
| jacobian-and-hessian | `jacobian-chain-shapes-states` | `frames` |
| jacobian-and-hessian | `hessian-surfaces-states` | `frames` |
| gradient-check | `secant-h-shrink-states` | `frames` |
| gradient-check | `fd-error-ushape-states` | `frames` |
| gradient-check | `gradcheck-vs-backprop` | `frames` |
| ai-link-backpropagation | `forward-backward-flow-states` | `frames` |
| ai-link-backpropagation | `backprop-graph-steps-states` | `frames` |
| ai-link-backpropagation | `backprop-one-pass-states` | `frames` |
| ai-link-backpropagation | `training-loop-cycle` | `frames` |

## 2026-07-31 사용자 재결정 — true-3D 동일 장면 회전 제어

- `tangent-plane-3d`, `derivative-zero-minimum`, `partial-slice-3d`, `hessian-surfaces-states`는 재생 순간 다른 렌더·축·투영으로 바뀌면 실패입니다. **정지 화면에 보이던 동일 렌더 장면과 동일 축·격자·범위가 그대로 회전**해야 합니다.
- 우상단 제어는 단일 `▶/Ⅱ` 재생·일시정지 토글과 그 옆 `↻` 원래 보기 버튼으로 구성합니다. 일시정지는 현재 각도를 보존하고, 재생은 그 각도에서 이어지며, 원래 보기는 선택 상태의 최초 카메라로 즉시 복귀합니다.
- 한 바퀴는 20초의 느린 유한 360° 회전입니다. 자동재생·무한회전은 없고, 프레임 교체가 보이는 끊김·레이아웃 점프·축 변화가 없어야 합니다.
- 상태 버튼을 바꾸면 회전을 취소하고 새 상태의 최초 카메라를 보여 주며, 2/2/2/3 상태와 수학 fixture·정적 판단 의미는 보존합니다.

## 2026-07-31 후속 규율 — 수식 설명·접기·시각자료 재검수

- 대상 독자는 중학생 수준의 설명에서 출발해야 하는 AI 엔지니어 지망 대학생입니다.
- 모든 대표 공식과 인라인 수식은 접기를 열지 않아도 기호, 식의 결론, AI 사용 지점을 이해할 수 있어야 합니다.
- 항별 계산, 유도, 두 번째 수치 예시처럼 선택적으로 읽어도 되는 보충만 구체적인 제목의 `collapse`에 둡니다. 핵심 정의·판단 규칙·뒤 절이 인용하는 전제는 접지 않습니다.
- 시각자료는 실제 화면에서 목적·본문 수치·기하/공간감·축/눈금·상태·모바일·접근성을 다시 검증합니다.
