# part-b 저작 노트 (2026-07-13) — 진단 문항 12건 (next_prompt_choice / data_eval_judgment / pipeline_judgment)

스키마 = `docs/content-schema.md` §10(assessment.v1), 저작 표준 = `curriculum-authoring/references/assessment-authoring.md`. 전 문항 usage=["diagnostic"] · answer_format=single_choice(4지선다) · status=in_review · content_version=1. 기존 8문항(diag-core-v1)과 중복 소재 없음(overfitting 체크리스트 프롬프트·불균형 accuracy 99.5%·배포 후 드리프트 첫 조치 회피 확인).

## 1. 문항-매핑 총괄

| # | item_key | item_type | difficulty | 정답 | concept_tags | binds_lesson | gap_tag |
|---|----------|-----------|------------|------|--------------|--------------|---------|
| 1 | diag-deprecated-api-prompt-001 | next_prompt_choice | easy | c | ml.error-message-reading | null | 에러 컨텍스트 전달 |
| 2 | diag-loss-nan-prompt-001 | next_prompt_choice | medium | a | math.gradient-clipping, math.numerical-stability | math.optimization | loss NaN 진단 |
| 3 | diag-single-class-prompt-001 | next_prompt_choice | medium | d | ml.imbalanced-data, ml.precision-recall | null | 단일 클래스 예측 |
| 4 | diag-score-jump-prompt-001 | next_prompt_choice | hard | b | ml.data-leakage, ml.train-test-split | null | 점수 급등 의심 |
| 5 | diag-cancer-recall-001 | data_eval_judgment | easy | b | ml.precision-recall | null | recall 우선 판단 |
| 6 | diag-val-deploy-gap-001 | data_eval_judgment | medium | a | ml.train-val-split, ml.data-leakage | null | 시간 기준 분할 |
| 7 | diag-mae-rmse-001 | data_eval_judgment | medium | c | ml.regression-metrics | null | MAE vs RMSE |
| 8 | diag-ab-early-stop-001 | data_eval_judgment | hard | d | ml.ab-testing | null | A/B 조기 종료 |
| 9 | diag-rollback-first-001 | pipeline_judgment | easy | a | ml.model-monitoring | null | 롤백 우선 |
| 10 | diag-retrain-trigger-001 | pipeline_judgment | medium | c | ml.data-drift, ml.model-monitoring | null | 재학습 트리거 |
| 11 | diag-gpu-cost-first-001 | pipeline_judgment | medium | b | ml.model-monitoring | null | 비용 귀속 |
| 12 | diag-serving-skew-001 | pipeline_judgment | hard | d | ml.training-serving-skew, ml.model-monitoring | null | 학습-서빙 skew |

난이도 분포(요청 고정 준수): 유형별 easy 1 · medium 2 · hard 1 (합계 easy 3 · medium 6 · hard 3). 정답 위치 분산: a×3, b×3, c×3, d×3.

## 2. 난이도 배정 근거 (assessment-authoring §4: 재인→적용→복합 진단)

- **easy**: Q1(에러 정보 전달 습관 — AI 협업의 기본 재인), Q5(FN 비용 큼 → recall — 비용 구조가 문항에 명시됨), Q9(급락+피해 진행 중 → 복구 먼저 — 운영 제1원칙 재인).
- **medium**: Q2(nan의 인과 사슬 가설 배열), Q3(증상→데이터 분포 가설 우선순위), Q6(무작위 분할↔배포 괴리 인과 연결), Q7(목적↔지표 성질 대응), Q10(고정 주기/수동/용량 각 대안의 실패 모드 비교), Q11(절감 액션 유혹을 이기고 귀속 먼저).
- **hard**: Q4(점수 급등의 leakage 의심 + "test셋 재측정도 오염 공유로 무효"라는 함정 오답 변별), Q8(peeking의 통계 원리 — '유의해질 때까지'가 같은 오류의 반대 방향임을 변별), Q12(오프라인/서빙 괴리에서 드리프트·과적합·어뷰징 가설을 증거로 소거하고 skew에 도달하는 복합 진단).

## 3. concept_tags 근거 + 신규 등재 (curriculum.json additive)

**실존 태그 사용(오케스트레이터 지정 ml 10종 중 8종 + math 2종):**
- `ml.imbalanced-data`·`ml.precision-recall`(Q3·Q5), `ml.data-leakage`(Q4·Q6)·`ml.train-test-split`(Q4)·`ml.train-val-split`(Q6), `ml.data-drift`·`ml.model-monitoring`(Q10, Q9·Q11·Q12) — ml 트랙 key_concepts 실재.
- `math.gradient-clipping` ← "gradient clipping"(math/optimization kc), `math.numerical-stability` ← "수치 안정성"(math/linear-algebra-numerics kc) — 한국어 kc→영문 슬러그 변환은 기존 notes.md 선례(행렬곱→math.matmul)를 따름.

**신규 등재 4종(curriculum.json `_workspace/content/curriculum.json`에 additive 반영 완료 — 프론트 복사본 동기화는 시드/sync 파이프라인 몫):**
| 신규 슬러그 | 등재 레슨 | 근거 |
|------------|----------|------|
| `error-message-reading` | ml/python-numpy-foundations (key_concepts 필드 신설) | 에러 메시지·트레이스백 읽기는 파이썬 기초 레슨의 자연 소속. Q1의 측정 대상(에러 컨텍스트를 AI에 전달하는 습관)의 근간 개념 |
| `regression-metrics` | ml/evaluation-metrics | MAE/RMSE는 평가 지표 레슨의 자연 소속(기존 precision-recall과 동렬) |
| `ab-testing` | ml/evaluation-metrics | 온라인 평가 방법론 — 평가 지표 레슨의 확장 축 |
| `training-serving-skew` | ml/evaluation-metrics | 기존 선례(data-drift·model-monitoring 등 ops성 개념이 이 레슨에 등재)를 따라 최근접 배치. 배포·운영 트랙 신설 시 `mlops.*` 이관 검토(기존 notes §2 ⚠와 동일) |

⚠ ml.* 태그는 기존 뱅크와 동일하게 "레슨 실재(draft)·콘텐츠 미발행" 상태 — 게이트 19 커버리지 제약(발행 범위)은 기존 8문항과 같은 유보 사항으로, ml 콘텐츠 저작·발행 시 함께 해소.

**binds_lesson**: Q2만 `math.optimization`(learning rate·gradient clipping 콘텐츠 실재, in_review — 기존 math 바인딩 선례와 동일 수준). 나머지는 ml 콘텐츠 미저작으로 null(프론트 /curriculum 폴백).

## 4. 오답 설계 의도 (대표)

- **next_prompt_choice 공통**: 나쁜 선택지 = ① 진단 없는 재시도/개선 요청("다시 짜줘") ② 증상 은폐(try/except·nan 배치 스킵·출력 무작위화) ③ 진단 없는 부품 교체(손실 함수·모델 크기·lr 찍기). 정답 = 증상+가설+점검 절차를 요구하는 프롬프트 — 단, 기존 Q4처럼 정답만 장문이 되지 않게 오답도 구체적 상황 문장으로 저작(전 문항 정답-최장 마진 ≤ +8자, 정답이 최장이 아닌 문항 5개 혼재).
- **Q4 함정 오답 d**("test셋에서 재측정"): 그럴듯한 검증 행동이지만 전처리 오염을 공유한 test는 함께 부풀어 있음 — hard의 변별 축.
- **Q8 함정 오답 b**("유의해질 때까지 연장"): 조기 종료의 반대 방향이 같은 오류(종료 규칙을 결과에 맞춤)임을 변별.
- **Q9 함정 오답 b**("롤백하면 단서가 사라진다"): 로그·아티팩트는 롤백 후에도 남는다는 사실로 반박 — '진단 먼저' 습관(기존 Q8 학습)을 급락 상황에 잘못 이식하는 오개념을 정조준. 기존 Q8(서서히 하락→진단 먼저)과 명시적 대비 축.
- **Q12 오답 a·b·c**: 각 가설이 "최근 한 달 오프라인 평가도 좋다"는 문항 내 증거로 소거됨을 해설에서 논증(드리프트·어뷰징이면 오프라인도 나빠야 함) — 명백히 틀린 오답이 아니라 증거로 배제되는 그럴듯한 가설.

## 5. 기존 뱅크·part-a와의 소재 경계

- 기존 Q8(drift-first: 서서히 하락→드리프트 확인)과 Q9·Q10·Q11의 경계: Q9=급락(복구 우선, 진단은 그다음 — Q8과 판단이 갈리는 지점이 학습 포인트), Q10=하락 이전의 정책 설계(트리거), Q11=성능 아닌 비용 축. Q12=드리프트가 오답인 상황(오프라인 동시기 양호)으로 Q8의 개념을 역방향 검증.
- part-a `diag-timeseries-split-001`(ai_code_verification: 주가 shuffle split 코드 검증)과 Q6(diag-val-deploy-gap-001)은 개념 인접(시간 무작위 분할 = 시간 leakage) — 단 측정 각도 상이(코드에서 위험 발견 vs 배포 괴리의 원인 역추적 판단)·유형 상이. 병합 시 동일 세션 동시 출제 회피 권장(검수자 판단 위임).
- part-a `diag-test-early-stopping-001`(test로 모델 선택)과 Q8(A/B peeking)은 "결과를 보고 멈추는 오류" 계열이나 도메인 상이(오프라인 학습 vs 온라인 실험) — 중복 아님.

## 6. 자가 점검 — 게이트 17~19

- **17**: id 12종 전역 유일(기존 8 + part-a 10과 교차 검증) ✓ · usage/item_type/difficulty/answer_format enum ✓ · concept_tags ≥1, 전 태그 curriculum.json kc 실재(신규 4종 등재 후) ✓ · stem 비어있지 않음 ✓ · 산문 ~습니다체·수식 $ 래핑(Q7 MAE/RMSE 공식, Q2 $\log(0)$) ✓.
- **18**: 전 문항 correct:true 정확히 1개 ✓ · 오답 explanation_md 36/36 ✓ · 종합 explanation_md 12/12 ✓.
- **19**: binds_lesson 1건(math.optimization) 커리큘럼 실재 ✓ · lesson_quiz 없음 → bound_section 불요 ✓ · stimulus 없음(전 문항 상황 서술형 — AST 검증 대상 없음) ✓ · 정답-최장 티 방지: 스크립트로 전 문항 길이 마진 검증(±8자 이내, 정답 비최장 5문항) ✓.
