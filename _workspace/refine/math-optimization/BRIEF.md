# 수학 for 인공지능 4장 — 최적화 개선 브리프

## 기준선

- 기준 시점: 2026-07-31 현재 워킹트리
- 원본: `_workspace/content/math/optimization/`
- staging: `_workspace/refine/math-optimization/sections/`
- staging 6개 JSON은 현재 section 객체의 수정 없는 기준선입니다.

## 대상 학습자와 개선 목표

- gradient의 의미는 배웠지만 optimizer 선택과 설정값은 처음 보는 AI 엔지니어 지망 대학생입니다.
- 경사하강 → mini-batch 잡음 → Momentum/AdamW → schedule/clipping → regularization → 실전 학습 루프를 하나의 보폭 제어 이야기로 연결합니다.
- 알고리즘 이름을 나열하지 않고 각 장치가 해결하는 실패 신호, 바꾸는 값, 바꾸지 않는 값을 판단하게 합니다.
- LLM·diffusion·RL 사례는 현실적인 설정 맥락을 주되 특정 수치를 보편 정답처럼 단정하지 않습니다.

## 현재 분량 baseline

| 절 | 주 흐름 | 접기 | visible viz | 추정 |
|---|---:|---:|---:|---:|
| 1. `gradient-descent` | 3,644자 | 0자 | 2 | 8.1분 |
| 2. `sgd-and-mini-batch` | 4,191자 | 0자 | 2 | 9.0분 |
| 3. `momentum-and-adam` | 4,747자 | 0자 | 2 | 9.9분 |
| 4. `lr-schedule-and-clipping` | 4,175자 | 0자 | 2 | 9.0분 |
| 5. `regularization` | 4,140자 | 0자 | 2 | 8.9분 |
| 6. `ai-connections` | 4,776자 | 0자 | 3 | 11.0분 |

## 절 앞뒤 연결

1. gradient 반대 방향으로 학습률만큼 이동하는 기본 갱신을 세우고, 전체 데이터를 매번 쓰는 비용을 mini-batch로 넘깁니다.
2. full-batch gradient의 비용과 mini-batch 추정의 잡음을 비교하고, 흔들리는 gradient를 누적·적응시키는 Momentum/Adam으로 넘깁니다.
3. Momentum의 방향 누적과 AdamW의 좌표별 보폭·분리된 weight decay를 구분하고, 시간에 따라 학습률을 바꾸고 폭주를 막는 장치로 넘깁니다.
4. schedule은 보폭의 시간 변화, clipping은 한 걸음의 최대 크기 제한이라는 역할을 세우고, 훈련 데이터 과적합을 막는 regularization으로 넘깁니다.
5. L2·weight decay·dropout·data augmentation이 일반화를 돕는 방식과 맥락을 구분하고, 실제 LLM·diffusion·RL 루프에서 설정이 결합되는 종합 절로 넘깁니다.
6. optimizer 설정을 학습 루프의 위치에 매핑하고, 확률적 mini-batch·sampling·정책 선택의 불확실성을 다음 확률·통계 장으로 넘깁니다.

## notes에서 추출한 되돌리지 말 것

- 전 장을 관통하는 안개 낀 산·보폭 비유는 정의를 대신하지 않으며, gradient=방향 정보, learning rate=보폭이라는 대응으로 착지합니다.
- gradient descent fixture와 static output `2.000/0.800/0.320/0.128`, 학습률 비교 `0.1/0.3/1.1` 판본을 보호합니다.
- mini-batch는 full gradient의 결정론적 동일값이 아니라 추정치이며, 고정 시드 `default_rng(42)`는 재현을 위한 장치입니다.
- SGD 시각의 계산량 `6,000,000` 대 `5,120`, 약 `1,172배` 비교와 잡음-비용 tradeoff를 보호합니다.
- Momentum은 gradient EMA, diffusion에서 언급하는 EMA는 가중치 EMA일 수 있으므로 두 대상을 구분합니다.
- AdamW의 decoupled weight decay와 L2 penalty를 동일시하지 않습니다. §3의 예고와 §5의 본격 설명 연결을 보호합니다.
- schedule은 Robbins-Monro 직관과 연결하되 이론 조건을 실무 레시피의 보장으로 과장하지 않습니다.
- gradient clipping은 벡터 방향을 유지한 채 norm을 제한하는 fixture `[0.6,-0.8]`, `[6,-8]`, `max_norm=1.0`을 보호합니다.
- PPO ratio clipping과 gradient clipping은 서로 다른 대상을 자르는 장치임을 유지합니다.
- flat minima·implicit regularization은 확정 법칙이 아니라 연구 중인 설명/가설로 범위를 제한합니다.
- LLM 레시피 `β₂=0.95`, weight decay `0.1`, clip `1.0` 등은 맥락별 예시이며 보편 기본값으로 만들지 않습니다.
- 2026-07-18 전면 이관의 code/static output과 현재 visual fixture를 보호하고 과거 `gd-lr-frames` 판본으로 되돌리지 않습니다.

## 현재 visible viz와 type

| 절 | viz id | type |
|---|---|---|
| gradient-descent | `gd-parabola-position-states` | `frames` |
| gradient-descent | `gd-lr-compare-states` | `frames` |
| sgd-and-mini-batch | `minibatch-cost-states` | `frames` |
| sgd-and-mini-batch | `sgd-noise-tradeoff-states` | `frames` |
| momentum-and-adam | `momentum-smoothing-states` | `frames` |
| momentum-and-adam | `adam-adaptive-step-states` | `frames` |
| lr-schedule-and-clipping | `lr-schedule-shape-states` | `frames` |
| lr-schedule-and-clipping | `grad-clip-vector-states` | `frames` |
| regularization | `overfit-vs-trend-states` | `frames` |
| regularization | `regularization-smoothness-states` | `frames` |
| ai-connections | `training-loop-anatomy-states` | `frames` |
| ai-connections | `diffusion-training-flow-states` | `frames` |
| ai-connections | `config-to-loop-map` | `frames` |

## 2026-07-31 후속 규율 — 수식 설명·접기·시각자료 재검수

- 대상 독자는 중학생 수준의 설명에서 출발해야 하는 AI 엔지니어 지망 대학생입니다.
- 모든 대표 공식과 인라인 수식은 접기를 열지 않아도 기호, 식의 결론, AI 사용 지점을 이해할 수 있어야 합니다.
- 항별 계산, 유도, 두 번째 수치 예시처럼 선택적으로 읽어도 되는 보충만 구체적인 제목의 `collapse`에 둡니다. 핵심 정의·판단 규칙·뒤 절이 인용하는 전제는 접지 않습니다.
- 시각자료는 실제 화면에서 목적·본문 수치·기하/공간감·축/눈금·상태·모바일·접근성을 다시 검증합니다.
