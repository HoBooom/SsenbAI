# 수학 for 인공지능 5장 — 확률과 통계 개선 브리프

## 기준선

- 기준 시점: 2026-07-31 현재 워킹트리
- 원본: `_workspace/content/math/probability-statistics/`
- staging: `_workspace/refine/math-probability-statistics/sections/`
- staging 6개 JSON은 현재 section 객체의 수정 없는 기준선입니다.

## 대상 학습자와 개선 목표

- 확률 공식을 일부 외웠지만 확률변수·분포·Bayes·추정·sampling이 AI에서 어떻게 이어지는지 처음 배우는 대학생입니다.
- 가능한 값의 지도 → 중심과 퍼짐 → 증거로 갱신 → 파라미터 선택 → 실제 표본 생성 → AI 파이프라인의 순서로 기승전결을 만듭니다.
- 확률을 확신의 숫자로 오해하지 않고 조건·모집단·모델 가정에 따라 달라지는 분포로 읽게 합니다.
- 자연 빈도, 고정 동전 fixture, 결정론적 sampling seed를 유지해 시각·수식·코드가 같은 숫자를 말하게 합니다.

## 현재 분량 baseline

| 절 | 주 흐름 | 접기 | visible viz | 추정 |
|---|---:|---:|---:|---:|
| 1. `random-variables-and-distributions` | 4,185자 | 0자 | 2 | 9.0분 |
| 2. `expectation-and-variance` | 3,754자 | 0자 | 2 | 8.3분 |
| 3. `conditional-probability-and-bayes` | 3,897자 | 0자 | 2 | 8.5분 |
| 4. `mle-and-map` | 4,567자 | 0자 | 2 | 9.6분 |
| 5. `sampling` | 3,878자 | 0자 | 2 | 8.5분 |
| 6. `ai-link-probability-everywhere` | 4,692자 | 0자 | 3 | 10.8분 |

## 절 앞뒤 연결

1. 현실의 불확실한 결과를 확률변수의 값과 분포로 표현하고, 분포를 숫자 몇 개로 요약하는 기대값·분산으로 넘깁니다.
2. 중심과 퍼짐을 구분해 읽고, 새로운 증거가 들어왔을 때 분포를 어떻게 다시 계산하는지 조건부확률·Bayes로 넘깁니다.
3. prior·likelihood·posterior를 자연 빈도로 갱신하고, 관측 데이터에 가장 잘 맞는 모델 파라미터를 고르는 MLE/MAP로 넘깁니다.
4. likelihood와 prior가 선택 결과를 어떻게 바꾸는지 비교하고, 선택된 분포에서 실제 값을 뽑는 sampling으로 넘깁니다.
5. 반복 sampling의 변동과 수렴, temperature·top-k·top-p의 분포 변형을 세우고, 분류·언어모델·RL의 확률 파이프라인으로 넘깁니다.
6. softmax→loss→sampling의 역할을 종합하고, 확률분포와 손실의 관계를 다루는 정보이론·손실 장으로 연결합니다.

## notes에서 추출한 되돌리지 말 것

- 확률변수는 현실 결과를 숫자에 대응시키는 함수이고, PMF와 PDF에서 막대 높이·곡선 높이를 개별 확률로 같은 방식으로 읽지 않습니다.
- 기대값은 장기 평균/무게중심이며 반드시 실제 가능한 값일 필요가 없습니다. 분산은 편차가 아니라 제곱편차의 평균입니다.
- Bayes 자연 빈도 fixture: 전체 1000, prior `400/600`, evidence `300/60`, evidence 안 재정규화 posterior 약 `83%`를 보호합니다.
- 조건부확률의 분모가 조건으로 남은 집단이라는 판단과 base-rate 무시 오개념을 되돌리지 않습니다.
- MLE/MAP 동전 fixture `7/10`, likelihood 봉우리 `0.70`, prior 결합 posterior/MAP 약 `0.667` 판본을 보호합니다.
- MLE는 likelihood 최대화, MAP은 prior까지 포함한 posterior 최대화이며 둘을 cross-entropy와 연결할 때 가정 범위를 밝힙니다.
- sampling은 분포를 계산하는 일과 분포에서 값을 뽑는 일을 구분합니다. 고정 seed는 재현 장치이지 확률성 제거가 아닙니다.
- temperature는 단순 “창의성 버튼”이 아니라 logits 분포의 뾰족함을 바꾸며, top-k와 top-p는 후보 절단 규칙이 다릅니다.
- temperature/top-k/top-p 시각은 같은 logits 8개를 고정하고 top-p `0.9`에서 누적 `0.930`, 후보 5개 유지 fixture를 보호합니다.
- §6에서 분류 확률·다음 토큰·RL 정책은 모두 분포를 사용하지만 동일한 목적함수·sampling 절차라고 일반화하지 않습니다.
- 모든 code/static output과 2026-07-18 전면 이관의 최신 visual 판본을 보호합니다.

## 현재 visible viz와 type

| 절 | viz id | type |
|---|---|---|
| random-variables-and-distributions | `random-variable-mapping-states` | `frames` |
| random-variables-and-distributions | `pmf-pdf-states` | `frames` |
| expectation-and-variance | `mean-spread-overlay-states` | `frames` |
| expectation-and-variance | `variance-squared-deviations` | `frames` |
| conditional-probability-and-bayes | `bayes-natural-frequency-states` | `frames` |
| conditional-probability-and-bayes | `bayes-four-boxes` | `frames` |
| mle-and-map | `mle-map-peak-states` | `frames` |
| mle-and-map | `log-likelihood-transform-states` | `frames` |
| sampling | `sampling-convergence-states` | `frames` |
| sampling | `temperature-topk-topp-states` | `frames` |
| ai-link-probability-everywhere | `softmax-steps-states` | `frames` |
| ai-link-probability-everywhere | `cross-entropy-training-states` | `frames` |
| ai-link-probability-everywhere | `ai-probability-pipeline` | `frames` |

## 2026-07-31 후속 규율 — 수식 설명·접기·시각자료 재검수

- 대상 독자는 중학생 수준의 설명에서 출발해야 하는 AI 엔지니어 지망 대학생입니다.
- 모든 대표 공식과 인라인 수식은 접기를 열지 않아도 기호, 식의 결론, AI 사용 지점을 이해할 수 있어야 합니다.
- 항별 계산, 유도, 두 번째 수치 예시처럼 선택적으로 읽어도 되는 보충만 구체적인 제목의 `collapse`에 둡니다. 핵심 정의·판단 규칙·뒤 절이 인용하는 전제는 접지 않습니다.
- 시각자료는 실제 화면에서 목적·본문 수치·표현 선택·축/눈금·상태·모바일·접근성을 다시 검증합니다.
