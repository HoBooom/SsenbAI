# part-a 저작 노트 (2026-07-13) — 진단 문항 10건 신규

담당 범위 = math_model_link 3(easy 1·medium 1·hard 1) + code_reading 4(easy 1·medium 2·hard 1) + ai_code_verification 3(medium 2·hard 1). 스키마 = `docs/content-schema.md` §10(assessment.v1), 저작 표준 = `curriculum-authoring/references/assessment-authoring.md`. 파일은 `{"items":[...]}` 형태(병합용) — bank 래퍼(schema_version·bank_slug)는 오케스트레이터 병합 시 부여. 기존 diag-core-v1.json 8문항 소재(shape 행렬곱·softmax dim·StandardScaler leakage·overfitting 프롬프트·불균형 accuracy·cosine·model.eval·드리프트 첫 조치)와 비중복 확인 완료.

## 1. 문항-매핑 총괄

| # | item_key | item_type | difficulty | 정답 | concept_tags | binds_lesson | gap_tag |
|---|----------|-----------|------------|------|--------------|--------------|---------|
| 1 | diag-broadcast-bias-001 | math_model_link | easy | c | math.broadcasting, math.shape | math.linear-algebra-numerics | broadcasting |
| 2 | diag-lr-divergence-001 | math_model_link | medium | b | math.sgd, math.gradient | math.optimization | learning rate |
| 3 | diag-log-prob-underflow-001 | math_model_link | hard | d | math.log-sum-exp, math.numerical-stability | math.information-theory-loss | log 확률 |
| 4 | diag-axis-mean-001 | code_reading | easy | a | math.shape, math.tensor | math.data-representation | axis 평균 |
| 5 | diag-zero-grad-001 | code_reading | medium | c | ml.zero-grad, math.gradient | null | zero_grad |
| 6 | diag-detach-grad-001 | code_reading | medium | b | math.gradient | math.functions-and-differentiation | detach |
| 7 | diag-view-copy-001 | code_reading | hard | c | math.view-vs-copy, math.tensor | math.data-representation | view vs copy |
| 8 | diag-timeseries-split-001 | ai_code_verification | medium | d | ml.data-leakage, ml.train-test-split | null | 시계열 split |
| 9 | diag-stratify-missing-001 | ai_code_verification | medium | a | ml.imbalanced-data, ml.train-test-split | null | stratify |
| 10 | diag-test-early-stopping-001 | ai_code_verification | hard | b | ml.data-leakage, ml.train-val-split | null | test로 모델 선택 |

정답 위치 분포: a 2 · b 3 · c 3 · d 2(정답 티 방지 — 위치·길이 균형, 오답도 구체 서술로 유사 길이 유지).

## 2. 소재 선정 근거

- **Q1 broadcasting bias-add(easy)**: 후보 목록 "broadcasting 결과 shape" 채택. 기존 Q1(행렬곱 shape)의 다음 반 걸음 — 선형 층 X @ W + b가 한 줄로 성립하는 이유. 오답 = "에러 난다"(정렬 규칙 오해)·"첫 행만"(복제 오해)·"reshape 필수"(자동 확장 미인지).
- **Q2 learning rate 발산(medium)**: 후보 "경사하강 learning rate와 발산" 채택. 증상(줄다→커짐→NaN)에서 수학적 원인($\eta \nabla L$ 증폭 고리) 연결. 오답 = vanishing gradient(반대 증상)·batch 노이즈(기다리면 회복 착각)·log=NaN 원인(인과 뒤집기).
- **Q3 log 확률 underflow(hard)**: 후보 "log 확률 사용 이유(수치 안정)" 채택. 500토큰 곱=0.0 시나리오 — "0.0이 실제 확률" 오개념이 핵심 distractor. hard 근거 = 증상→float 표현 한계→log 항등식→LSE로 이어지는 복합 진단(assessment-authoring §4).
- **Q4 axis mean(easy)**: 후보 "axis 지정 mean 결과" 채택. "axis = 사라지는 축" 재인 수준. 코드 결함 아님 → `intentional_error: false`.
- **Q5 zero_grad 누락(medium)**: 후보 "zero_grad 누락" 채택(과제 프롬프트의 gap_tag 예시이기도 함). backward=누적(accumulate) 사실이 변별점. 의도적 결함 → `intentional_error: true`.
- **Q6 detach(medium)**: 후보 "detach 의미" 채택. gradient가 어디서 멈추는지 읽기 — encoder freeze 패턴. 정상 코드 → `intentional_error: false`. binds = math.functions-and-differentiation(챕터 3 backprop/chain rule 콘텐츠 실재 — backprop-relay viz).
- **Q7 view vs copy(hard)**: 후보 "slicing view vs copy" 채택. 기본 슬라이싱(view)과 불리언 인덱싱(copy)을 한 코드에 겹친 복합 판정(2단계 추론) → hard. 출력 "100 3" 실행 검증 완료.
- **Q8 시계열 random split(medium)**: 후보 채택. 기존 Q3(scaler leakage)과 다른 유출 축(temporal). 오답 = random_state 미신·test_size 크기론·"shuffle 권장" 일반론의 오적용.
- **Q9 stratify 누락(medium)**: 후보 채택. 기존 Q5(불균형 accuracy)와 각도 분리 — 지표 선택이 아니라 분할 품질(소수 클래스 표본 수→recall 분산). 수치 검산: test 500건×2% ≈ 양성 10건, 6건이면 1건당 recall 약 16.7%p.
- **Q10 test 기반 early stopping/모델 선택(hard)**: 후보 "test 데이터로 조기 종료 모니터링" 채택. gradient에 닿지 않는 선택 편향 leakage — "backward에 안 썼으니 무방" 오개념이 핵심 distractor. 형식(eval·no_grad) 완벽한 코드라 hard.

기각 소재: fillna 전체 평균·토크나이저 전체 fit(기존 Q3 scaler leakage와 동일 계열 — 전처리 fit 유출이라 변별 소재 중복), argmax axis(기존 Q2 softmax dim과 착점 중복), broadcasting shape을 code_reading에 재사용(Q1과 내부 중복 회피).

## 3. concept_tags 매핑 근거 + 신규 등재

**실존 kc 대응(diag-core-v1 notes.md의 한국어 kc→영문 슬러그 변환 규칙 계승):**
- `math.broadcasting` ← "broadcasting" (linear-algebra-numerics)
- `math.shape` ← "shape", `math.tensor` ← "텐서", (data-representation)
- `math.sgd` ← "SGD" (optimization) — learning rate는 SGD/경사하강 스텝 크기의 구성 요소로 optimization 레슨 실 콘텐츠(gd-lr-frames 시각자료)가 다룸. 별도 "learning-rate" kc 신설 대신 실존 kc 사용.
- `math.gradient` ← "gradient" (functions-and-differentiation)
- `math.log-sum-exp` ← "log-sum-exp" (information-theory-loss)
- `math.numerical-stability` ← "수치 안정성" (linear-algebra-numerics)
- `ml.data-leakage`·`ml.train-test-split`·`ml.train-val-split`·`ml.imbalanced-data` — curriculum.json ml 트랙 key_concepts 실재(linear-regression·training-loop-optimization·evaluation-metrics) 확인.

**신규 등재 2건(curriculum.json additive — 영문 슬러그):**
- `view-vs-copy` → math/data-representation key_concepts 추가(Q7). 넘파이 배열 메모리 모델은 챕터 1(데이터의 표현) 소관.
- `zero-grad` → ml/training-loop-optimization key_concepts 추가(Q5). 학습 루프 3박자(zero_grad→backward→step)의 구성 요소.

## 4. binds_lesson 근거

- Q1 → math.linear-algebra-numerics(broadcasting kc·챕터 2.3 브로드캐스팅 섹션 실재)
- Q2 → math.optimization(SGD·learning rate 콘텐츠 실재)
- Q3 → math.information-theory-loss(log-sum-exp kc — 2.4 LSE 코드 셀과도 연결)
- Q4·Q7 → math.data-representation(shape·텐서·인덱싱)
- Q6 → math.functions-and-differentiation(chain rule/backprop — detach는 그래프 절단)
- Q5·Q8·Q9·Q10 → null(ml 트랙 레슨은 draft 껍데기 — diag-core-v1 notes §3과 동일 정책, 프론트 /curriculum 폴백)

## 5. 자가 점검 결과 — 게이트 단언 17~19 (스크립트 검증)

- **17**: id 10종 전역 유일(기존 8건과 교집합 0) ✓ · usage/item_type/difficulty/answer_format enum ✓ · concept_tags 전 문항 ≥1이고 전 태그 커리큘럼 kc 사전(신규 등재 2건 포함) 실재 ✓ · stem_md 비어있지 않음 ✓ · ~습니다체·수식 $ 래핑(생짜 TeX 검출 0) ✓
- **18**: 전 문항 correct:true 정확히 1개 ✓ · 오답 explanation_md 30/30 ✓ · 종합 explanation_md 10/10 ✓
- **19**: binds_lesson 6건 전부 커리큘럼 실재 ✓ · lesson_quiz 없음→bound_section 불요 ✓ · stimulus 7건(Q4~Q10) 전부 `ast.parse` 통과 ✓ · intentional_error: 결함 코드 4건(Q5·Q8·Q9·Q10) true, 정상 코드 3건(Q4·Q6·Q7) false 명시
- **사실 검증**: Q4 출력 `(3,)`·Q7 출력 `100 3` 실제 numpy 실행으로 확인. Q3 수치: float64 하한 ≈ $10^{-308}$, $\log(10^{-500}) = -500\ln 10 \approx -1151$ 검산.
- ⚠ 계승 이슈: ml.* 태그는 kc 등재 완료 상태이나 해당 ml 레슨은 draft(미발행) — 게이트 19 커버리지 제약(발행 범위)은 diag-core-v1과 동일하게 진단 퍼널(F-DIAG-001) 발행 시점 정합화 대상.
- `gap_tag`는 diag-core-v1과 동일한 §10 미정의 추가 필드(결과 페이지 빈틈 칩) — 스키마 additive 등재 필요 사항 계승.
