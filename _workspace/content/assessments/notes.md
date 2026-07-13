# diag-core-v1 저작 노트 (2026-07-13)

진단 문항 뱅크 8문항. 정본 = `assets/design_v2/ref_html/Paper & Ink design system/Diagnosis.dc.html`(QUESTIONS 배열 — stem·stimulus 코드·선택지 원문 그대로, 변형 없음) + `DiagnosisResult.dc.html`("왜 틀렸나" 오답 해설 5건·빈틈 칩·메우기 매핑). 스키마 = `docs/content-schema.md` §10(assessment.v1), 저작 표준 = `curriculum-authoring/references/assessment-authoring.md`.

## 1. 문항-매핑 총괄

| # | item_key | item_type | difficulty | 정답 | concept_tags | binds_lesson | gap_tag |
|---|----------|-----------|------------|------|--------------|--------------|---------|
| 1 | diag-shape-matmul-001 | math_model_link | easy | b | math.matmul, math.shape | math.linear-algebra-numerics | 행렬곱 shape |
| 2 | diag-softmax-dim-001 | code_reading | medium | c | math.softmax, math.shape | math.information-theory-loss | softmax dim |
| 3 | diag-leakage-scaler-001 | ai_code_verification | hard | c | ml.data-leakage, ml.train-test-split | null | data leakage |
| 4 | diag-next-prompt-overfit-001 | next_prompt_choice | medium | b | ml.overfitting, ml.train-val-split, math.overfitting | null | overfitting 진단 |
| 5 | diag-imbalanced-acc-001 | data_eval_judgment | medium | d | ml.imbalanced-data, ml.precision-recall | null | 불균형 지표 |
| 6 | diag-cosine-similarity-001 | math_model_link | easy | c | math.similarity, math.norm | math.data-representation | cosine similarity |
| 7 | diag-eval-mode-001 | ai_code_verification | hard | b | ml.dropout, ml.train-eval-mode | null | model.eval() |
| 8 | diag-drift-first-001 | pipeline_judgment | medium | b | ml.data-drift, ml.model-monitoring | null | 드리프트 모니터링 |

난이도 분포: easy 2 · medium 4 · hard 2. hard 배정 근거 — Q3·Q7은 "정상 실행되는 코드에서 숨은 결함/인과 사슬을 진단"하는 복합 상황(assessment-authoring §4의 hard=복합 상황 진단), Q4·Q8은 단일 원칙(진단 우선)의 적용 판단이라 medium.

영역 커버리지(§6): 수학-모델 연결 2(Q1·Q6) · 코드 읽기 1(Q2) · AI 코드 검증 2(Q3·Q7) · 다음 프롬프트 1(Q4) · 데이터·평가 판단 1(Q5) · 실무 파이프라인 1(Q8) — 6유형 전부 포함, 차별화 핵심(ai_code_verification) 2문항 확보.

## 2. concept_tags 매핑 근거

정규 태그 사전은 curriculum.json `key_concepts`의 승격으로 구축한다는 원칙(§10) 아래, 한국어 kc → 영문 slug 변환은 다음과 같다.

**실존 key_concepts 대응(수학 트랙 — kc 구축 완료):**
- `math.matmul` ← "행렬곱" (math/linear-algebra-numerics key_concepts)
- `math.shape` ← "shape" (math/data-representation key_concepts)
- `math.softmax` ← "softmax" (math/information-theory-loss key_concepts)
- `math.similarity` ← "similarity" (math/data-representation key_concepts)
- `math.norm` ← "norm" (math/data-representation key_concepts)
- `math.overfitting` ← "overfitting" (math/generalization-high-dim key_concepts) — Q4에 병기: 개념의 실재 콘텐츠가 수학 챕터 11(일반화와 고차원 데이터)에 있으므로, 진단 결과의 "부족한 개념 → 추천 챕터" 매핑이 실제 학습 가능 콘텐츠로 이어지게 함.

**트랙 수준 슬러그(ml 트랙 — 레슨은 실재하나 key_concepts 미구축·draft):**
- `ml.data-leakage`, `ml.train-test-split` (Q3) — 대응 예정 레슨 없음(DiagnosisResult의 "sklearn 파이프라인과 특성공학"은 커리큘럼 미등록). 가장 가까운 실존 레슨은 ml/evaluation-metrics(draft).
- `ml.overfitting`, `ml.train-val-split` (Q4) — content-schema §10 예시 표기와 동일. ml 트랙 kc 승격 시 등록 필요.
- `ml.imbalanced-data`, `ml.precision-recall` (Q5) — ml/evaluation-metrics(평가 지표, draft) 레슨이 실재하므로 kc 승격 시 이 레슨에 등록하는 것이 자연스러움.
- `ml.dropout`, `ml.train-eval-mode` (Q7) — ml/training-loop-optimization(학습 루프와 최적화, draft) 레슨에 대응 예정. DiagnosisResult 매핑("딥러닝 · PyTorch 학습 루프")의 딥러닝 과목은 커리큘럼 미등록이라 최근접 트랙 ml 사용.
- `ml.data-drift`, `ml.model-monitoring` (Q8) — 배포·운영(MLOps) 과목은 roadmap(프론트 정적 데이터)에만 있고 curriculum.json 트랙 미등록. 커리큘럼 실존 트랙(math/ml/nlp/cv) 중 최근접인 ml 사용. 배포·운영 트랙 신설 시 `mlops.*`로 이관 검토.

⚠ ml.* 태그 10종은 커리큘럼 개념 사전(kc)에 아직 없다 — **ml 트랙 key_concepts 승격이 선행 등록 과제**(assessment-authoring §5: "신규 개념 태그가 필요하면 커리큘럼 쪽 등록 먼저"). 진단 퍼널(F-DIAG-001) 구현 전 curriculum.json ml 레슨들의 key_concepts 채움과 함께 정합화할 것.

## 3. binds_lesson 근거

- Q1 → `math.linear-algebra-numerics`: DiagnosisResult 추천 시작점("수학 챕터 2 — 선형대수 기초와 수치계산")과 일치, 행렬곱 kc 실재.
- Q2 → `math.information-theory-loss`: DiagnosisResult Q2 메우기 링크("수학 챕터 6 · 정보이론과 손실함수") 그대로, softmax kc 실재.
- Q6 → `math.data-representation`: similarity·norm kc 실재(챕터 1 §5 유사도 섹션).
- Q3·Q4·Q5·Q7·Q8 → null: ML/DL/MLOps 해당 콘텐츠 미저작(ml 레슨은 draft 껍데기) — 프론트는 /curriculum 폴백. DiagnosisResult의 메우기 문안("머신러닝 · 평가와 검증" 등)은 향후 콘텐츠 저작 시 ml/evaluation-metrics(Q5)·ml/training-loop-optimization(Q7) 바인딩 후보.

## 4. 해설 저작 내역

**DiagnosisResult "왜 틀렸나" 원문 배치(5건 — 결과 페이지에서 사용자가 고른 오답 위치에 그대로):**
- Q2 → 오답 b("문제 없다 — dim 값은…")
- Q3 → 오답 b("split을 먼저 하면…이 순서가 맞다")
- Q5 → 오답 a("99.5%면 충분히 높으니 배포한다")
- Q7 → 오답 c("x_test를 GPU로 보내지 않았다") — 원문이 해당 오답 전용 반박이 아니라 정답 원리 서술이지만, 정본 문안 유지 원칙에 따라 무변형 배치. 사람 검수 시 GPU 오개념 직접 반박 문장 보강 여부 판단 요청.
- Q8 → 오답 a("즉시 전체 재학습을 돌린다")

**신규 저작(같은 톤 — ~습니다체, 그럴듯한 착각을 짚고 올바른 개념으로 착지):**
- 오답 해설 19건: Q1 a·c·d / Q2 a·d / Q3 a·d / Q4 a·c·d / Q5 b·c / Q6 a·b·d / Q7 a·d / Q8 c·d
- 정답 해설 8건: 전 문항 정답 옵션 explanation_md
- 종합 해설 8건: 전 문항 explanation_md

**gap_tag**: Q2/Q3/Q5/Q7/Q8은 DiagnosisResult 빈틈 칩 원문("softmax dim"·"data leakage"·"불균형 지표"·"model.eval()"·"드리프트 모니터링"). Q1/Q4/Q6은 결과 페이지 데모에서 정답 처리되어 칩이 없으므로 같은 문안 양식으로 신규 저작("행렬곱 shape"·"overfitting 진단"·"cosine similarity"). `gap_tag`는 assessment.v1 §10 미정의 추가 필드(진단 결과 빈틈 칩 렌더용) — 스키마 additive 등재 필요.

## 5. 어체·표기 특기

- stem·선택지 = Diagnosis.dc.html 원문 무변형(선택지의 평서문·명사형 종결은 원문 유지 — 산문 어체 규칙은 stem·해설에 적용).
- Q1 stem의 "Y = X @ W"·"(512, 256)" 등은 코드/shape 표기이므로 원문 그대로($ 미래핑). 신규 저작 해설 내 수식 조각은 $ 래핑($e^{z}$, $(m,k) @ (k,n)$, $\|x\|\|y\|\cos\theta$ 등).
- stimulus 3건(Q2·Q3·Q7) 모두 `intentional_error: true`(정상 실행되지만 결함 있는 코드) — AST 파싱 검증 통과(아래 §6).

## 6. 자가 점검 결과 — 게이트 단언 17~19

- **17 (문항 형식)**: id 8종 전역 유일 ✓ · usage=["diagnostic"] ✓ · item_type 6유형 enum 실재 ✓ · difficulty enum ✓ · concept_tags 전 문항 1개 이상 ✓ · stem_md 비어있지 않음 ✓ · 해설 산문 ~습니다체·수식 $ 래핑 ✓. **부분 유보**: math.* 태그 6종은 kc 실재 확인, ml.* 태그 10종은 kc 미구축으로 사전 등재 선행 필요(§2 ⚠).
- **18 (정답 유일성·해설 완결성)**: 전 문항 correct:true 정확히 1개 ✓ · 모든 오답 option explanation_md 존재(24/24) ✓ · 종합 explanation_md 존재(8/8) ✓.
- **19 (바인딩 정합)**: binds_lesson 3건(math.linear-algebra-numerics·math.information-theory-loss·math.data-representation) 커리큘럼 실재 ✓ · lesson_quiz usage 없음 → bound_section 불요 ✓ · stimulus.code 3건 `ast.parse` 통과 ✓.
