# 사전 검수 — 진단 문항 뱅크 diag-core-v1 (2026-07-13)

**판정: 조건부 통과(사람 검수 준비됨)** — 조건 = ml.* 태그 10종의 커리큘럼 개념 사전 등재(진단 퍼널 F-DIAG-001 구현 전 선행).

대상: `_workspace/content/assessments/diag-core-v1.json`(8문항) · 근거 `notes.md`
정본 대조: `assets/design_v2/ref_html/Paper & Ink design system/Diagnosis.dc.html` · `DiagnosisResult.dc.html`

## 1. 게이트 17~19 독립 재검증 (스크립트 실행)

| 단언 | 결과 |
|------|------|
| 17 id 유일 | PASS — 8종 전역 유일 |
| 17 enum(usage/item_type/answer_format/difficulty) | PASS — 6유형 전부 실재, single_choice 8 |
| 17 concept_tags ≥1 + 사전 실재 | **부분** — math.* 6종은 curriculum.json key_concepts 실재 확인(행렬곱·shape·softmax·similarity·norm·overfitting). **ml.* 10종은 ml 트랙 key_concepts가 비어 있어 미등재**(notes §2 ⚠와 일치 — 저작 결함이 아니라 사전 구축 선행 과제) |
| 17 stem 비어있지 않음 · ~습니다체 · $ 래핑 | PASS — 생짜 TeX 0건(정규식 스캔), 산문 전부 습니다체 |
| 18 correct 정확히 1 | PASS — 8/8 |
| 18 오답 explanation_md 전수 | PASS — 24/24 + 정답 해설 8 + 종합 해설 8 |
| 19 binds_lesson 실존 | PASS — math.linear-algebra-numerics · math.information-theory-loss · math.data-representation 3건 실재, 나머지 null |
| 19 stimulus AST 파싱 | PASS — Q2·Q3·Q7 3건 `ast.parse` 통과, 전부 `intentional_error: true` |
| 채점 정합(정답 인덱스) | PASS — [1:b, 2:c, 3:c, 4:b, 5:d, 6:c, 7:b, 8:b] 일치 |

## 2. 정본 대조

- Diagnosis.dc.html QUESTIONS 8문항의 stem·stimulus 코드·선택지 32건 = JSON과 **무변형 일치**.
- DiagnosisResult.dc.html "왜 틀렸나" 5건(Q2b·Q3b·Q5a·Q7c·Q8a) = 해당 오답 explanation_md에 원문 그대로 배치 확인.

## 3. 검수 중 직접 수정 (필드 값 보정만, 구조 무변경)

1. **Q7 오답 c("x_test를 GPU로 보내지 않았다") 해설 보강** — 원문(정답 원리 서술)은 무변형 유지하고, GPU 오개념 직접 반박 1문장을 뒤에 추가: 장치 불일치는 조용한 값 흔들림이 아니라 즉시 에러이며, '돌릴 때마다 달라진다'는 증상은 dropout을 가리킨다는 착지.
2. **status 8건 `published` → `in_review`** — 사람 검수(NFR 100%) 전 published는 상태머신(draft→in_review→approved→published) 위반. 발행은 사람 승인 후에만.

## 4. 오답 변별 품질 (교육 심사)

전 24개 오답이 "그럴듯한 착각"에 해당 — 무의미 더미 0건. 대표 확인:
- Q1a(W shape 그대로)·Q1c(입력 shape 유지)·Q1d(전치) — shape 계산의 3대 전형 실수.
- Q2a("에러가 난다")는 조용한 버그의 위험을, Q7d("시드만 고정")는 "재현되는 잘못된 점수"라는 정확한 반박으로 착지 — 특히 우수.
- Q4a/c/d = GPT 의존 습관("더 좋게 해줘"·에폭 2배·더 큰 모델) — 유형 취지(next_prompt_choice) 정확.
- 교육적 사실 검증: Q1 shape 산술, Q2 softmax dim 의미·양수 출력, Q3 leakage 기제, Q5 all-negative 분류기 accuracy 99.5%/recall 0%, Q6 $x \cdot y = \|x\|\|y\|\cos\theta$, Q7 train/eval 모드·no_grad 구분, Q8 드리프트 — **오류 없음**.

## 5. 사람 검수 시 주의점 (플래그 — 판단 위임)

1. **[선행 과제] ml.* 태그 10종 미등재** — ml 트랙 레슨(draft)의 key_concepts 승격 전에는 게이트 17 태그 실재 단언이 엄밀히는 미충족. 진단 결과 추천 매핑이 이 태그를 따르므로 F-DIAG-001 전 정합화 필수(notes §2에 등재 계획 있음).
2. **[스키마] `gap_tag`·`bank_slug`는 §10 미정의 additive 필드** — content-schema §10 등재 필요(진단 결과 빈틈 칩 렌더용). 현행 게이트는 additive라 통과하나 명시 등재 권고.
3. **정답 선택지 길이 패턴** — Q2·Q4·Q5·Q6·Q7에서 정답이 가장 길고 구체적(§3 "정답 티나는 구성" 반려 기준 저촉 소지). 단, 선택지는 정본(Diagnosis.dc.html) 무변형 원칙 대상이라 검수자 수정 권한 밖에서 보정하지 않음 — 정본 개정 여부는 사람 판단 필요.
4. **선택지 종결 어체** — 선택지 본문은 평서문/명사형("~돌린다" 등, 정본 원문). 산문 어체 규칙(stem·해설)과 별개 취급이 관례이나 명문화는 안 되어 있음.
5. Q7c 보강 문장(§3-1)은 정본 원문 밖 신규 저작 — 문안 승인 요청.

## 6. 뱅크 구성 확인

- 6유형 전부 포함(ai_code_verification 2 확보), easy 2 · medium 4 · hard 2 — hard 배정 근거(복합 상황 진단) 타당.
- 영역: 수학 2 · 코드 읽기 1 · AI 검증 2 · 프롬프트 1 · 데이터·평가 1 · 파이프라인 1. MVP Beta 목표 20~30문항 대비 8문항 — 추가 저작 필요(뱅크 자체는 유효한 1차분).
- 암기형 문항 0건 — 전 문항이 판단·진단형.

---

# 사전 검수 (append) — 30문항 확충분 (2026-07-13)

**판정: 조건부 통과(사람 검수 준비됨)** — 조건 2건 = ① 게이트 19 발행 범위 유보 계승(ml.* 태그 레슨은 draft — F-DIAG-001 발행 시점 정합화, 기존 검수와 동일) ② §11-2 정답 길이 편중의 저작자 보완 또는 사람 검수자 수용 판단.

대상: `diag-core-v1.json` **30문항**(기존 8 + part-a 10 + part-b 12). 근거: `draft-parts/part-a-notes.md`·`part-b-notes.md`. 기존 8건은 회귀 확인만(§12), 신규 22건이 주 심사 대상. 직접 수정 **0건**(결함 미발견 — 플래그 사안만 존재).

## 7. 게이트 17~19 독립 재검증 (30문항, 스크립트 실행)

| 단언 | 결과 |
|------|------|
| 17 id 유일 | PASS — 30종 전역 유일 |
| 17 enum(usage/item_type/answer_format/difficulty) | PASS — 6유형 각 5문항, single_choice 30 |
| 17 concept_tags ≥1 + 커리큘럼 사전 실재 | **PASS — 30/30 전 태그 해석**. 신규 등재 6종(view-vs-copy·zero-grad·error-message-reading·regression-metrics·ab-testing·training-serving-skew) curriculum.json key_concepts 실재 확인(기존 검수의 "ml.* 미등재" 조건이 등재로 해소됨). 한국어 kc→영문 슬러그 변환(행렬곱→matmul·텐서→tensor·수치 안정성→numerical-stability 등) 포함 전수 대조 |
| 17 stem 비어있지 않음 · ~습니다체 · $ 래핑 | PASS — 생짜 TeX 0건(정규식, $·코드 스팬 제외 스캔), 반말 서술체 종결 0건(stem·전 해설 문장 단위 스캔. 선택지 본문의 평서/명사형 종결은 §5-4 관례 유지) |
| 18 correct 정확히 1 | PASS — 30/30 |
| 18 오답 explanation_md 전수 + 종합 해설 | PASS — 오답 90/90 + 정답 해설 30 + 종합 30 |
| 19 binds_lesson 실존 | PASS — 9건(math 5개 레슨) 전부 실재, 21건 null(ml 레슨 draft 정책 — part-a/b notes와 일치) |
| 19 stimulus AST 파싱 | PASS — 10건 전부 `ast.parse` 통과. `intentional_error` 정합: 결함 코드 7건 true / 정상 코드 3건(axis-mean·detach·view-copy) false — 오배정 0건 |
| 19 발행 범위(미발행 과목 태그) | **유보(계승)** — ml.* 태그 레슨 실재하나 draft. 기존 검수 §5-1과 동일한 F-DIAG-001 선행 조건. 신규로 악화된 것 없음 |
| status | PASS — 30건 전부 in_review |

## 8. 사실 정확성 검증 (신규 22건 — 실행 검산 포함)

**numpy 실행으로 확인(재현 완료):**
- `diag-axis-mean-001`: `np.arange(12).reshape(4,3).mean(axis=0).shape` == `(3,)` ✓
- `diag-view-copy-001`: 실행 출력 `100 3` ✓ (기본 슬라이싱 view / 불리언 인덱싱 copy 서술 정확)
- `diag-log-prob-underflow-001`: `0.1**500 == 0.0` ✓ · float64 정규 하한 2.2e-308("약 $10^{-308}$" 서술 정합) · $-500\ln 10 = -1151.29$("약 $-1151$" ✓)
- `diag-stratify-missing-001`: test 5,000×0.1=500건 × 2% = 기대 양성 10건 ✓ · 1/6 ≈ 16.7 → "17%p" 반올림 ✓
- `diag-mae-rmse-001`: $60^2/5^2 = 144$("5분짜리 오차 144개와 맞먹어") ✓ · MAE/RMSE 공식 정확

**수기 검증(개념·API 동작):** zero_grad(backward는 .grad 누적 — accumulate 설계 사실·gradient accumulation 근거 정확) · detach(그래프 절단, 값 공유, 장치 무관, backward 에러 없음 — 전부 정확) · timeseries shuffle(temporal leakage·TimeSeriesSplit 처방 정확) · test 기반 best 저장(선택 편향 leakage 논증 정확) · pandas 2.0 `DataFrame.append` 제거·`pd.concat` 대체 ✓ · loss NaN 인과 사슬(lr→폭주→log(0)/overflow) ✓ · A/B peeking(위양성 부풀림·순차 검정 처방 — 통계적으로 정확, 오답 b "유의해질 때까지 연장"이 같은 오류임을 정확히 변별) ✓ · serving skew(오답 a·b·c가 "동시기 오프라인 평가 양호"라는 문항 내 증거로 소거되는 논증 — 타당) ✓ · 사실 오류 **0건**.

**사람 검수 참고(오류 아님, 단순화 2건):** ① log-prob 오답 b의 "float64 표현 하한 약 $10^{-308}$"은 정규수 기준(비정규수는 ~5e-324) — 결론($10^{-500}$은 어느 쪽이든 미달)은 불변 ② val-deploy-gap 오답 b의 "서버가 달라도 출력은 같습니다(결정론적 추론)"는 교육적 단순화(하드웨어 간 부동소수점 미세 차이 존재) — 논증의 본줄기(체계적 하락≠인프라)는 유효.

## 9. 오답 변별·정답 티 (독립 확인)

- **오답 변별**: 신규 66개 오답 전수 확인 — 무의미 더미 0건, 전부 "그럴듯한 착각"(원인 없는 재시도·증상 은폐·부품 교체·통계 오개념·그럴듯하지만 증거로 소거되는 가설). 특히 우수: score-jump 오답 d("test셋 재측정" — 오염 공유로 무효), ab-early-stop 오답 b(조기 종료의 거울상 오류), rollback-first 오답 b("단서 사라진다" — 기존 drift-first의 '진단 먼저' 습관을 급락 상황에 오적용하는 오개념 정조준), serving-skew 오답 3종(증거 기반 소거). 모든 오답 해설이 착각을 직접 반박하고 정답 원리로 착지함.
- **정답 위치**: a 5 · b 10 · c 9 · d 6 — b·c 편중은 주로 레거시 8건(b4·c3·d1·a0) 기여. 신규 22건 자체는 a5·b6·c6·d5로 균형. 허용 범위이나 후속 확충 시 a·d 보강 권장.
- **정답 길이 편중 [주요 플래그 — §11-2]**: 문자 수 기준 **정답=최장 26/30**. part-b 12건은 자가 검증 주장에 근접(최장 마진 +2~+9자, 정답 비최장 4건 — notes의 "5건" 주장과 1건 차이·"≤+8자" 대비 loss-nan +9자로 경미 초과). **part-a 10건은 notes의 "길이 균형 유지" 주장과 달리 10/10 정답=최장**, 최대 zero-grad(77자 vs 오답 최장 43자)·view-copy(64 vs 30·30·30)·stratify(+28)·log-prob(+28)·test-early-stopping(+22).

## 10. 세트 품질 — 소재 중복도 판정

- **leakage 계열 5문항**(leakage-scaler·timeseries-split·test-early-stopping·score-jump·val-deploy-gap): 기제가 각각 다름 — 전처리 fit 유출 / 시계열 shuffle(코드 발견) / 선택 편향 / 피처 생성 유출(추적 프롬프트) / 시계열 무작위 검증(배포 괴리 역추적). **중복 아님**. 단 `timeseries-split ↔ val-deploy-gap`은 동일 핵심 기제(시간 순서 데이터의 무작위 분할)의 정방향/역방향 — **인접 판정**: 유형·측정 각도 상이로 뱅크 공존은 타당하나, **동일 진단 세션 동시 출제 회피**를 F-DIAG-001 출제 로직 요건(배제 그룹)으로 전달 권장. score-jump는 각도 충분히 다름(피처 단위 추적).
- **모니터링·운영 계열 5문항**(drift-first·rollback-first·retrain-trigger·gpu-cost·serving-skew): 서서히 하락→진단 / 급락→복구 / 사전 정책 / 비용 축 / 드리프트가 오답인 괴리 — 각도 전부 상이, serving-skew가 drift-first의 개념을 역방향 검증하는 설계는 변별 자산. 중복 없음.
- **불균형 계열 4문항**(imbalanced-acc·stratify-missing·single-class-prompt·cancer-recall): 지표 함정 / 분할 품질 / 진단 프롬프트 / 비용 구조 판단 — 각도 상이, 중복 없음.
- **커버리지**: 6유형 × 정확히 5문항 ✓ · easy 7 / medium 15 / hard 8 ✓ · gap_tag 30종 전부 상이 ✓ · 암기형 0건 ✓. 유형×난이도: ai_code_verification만 easy 0(m2·h3) — 유형 본질(AI 코드 검증은 적용 이상)상 타당하나 notes에 사유 명시는 없음(경미).
- **어체·표기**: 전 산문 ~습니다체 ✓ · 수식 $ 래핑 30/30 ✓ · 스타일 레거시와 일관.

## 11. 사람 검수 시 주의점 (플래그 — 판단 위임)

1. **[계승] 게이트 19 발행 범위** — ml.* 태그 10+6종의 레슨이 draft. 진단 결과 추천이 미발행 챕터를 가리키는 문제는 F-DIAG-001 발행 시점에 정합화(기존 §5-1과 동일, 태그 사전 등재 자체는 이번에 해소됨).
2. **[보완 권고] 정답 길이 편중** — 세트 전체 정답=최장 26/30: 길이 휴리스틱만으로 87% 득점 가능한 구조. 특히 part-a의 zero-grad·view-copy·stratify·log-prob·test-early-stopping 5건은 §3 "정답만 유독 길거나 구체적" 저촉 소지(정답 대비 오답 최장 1.5~2.1배). 선택지 문안 재저작은 변별 설계 판단이라 검수 단계에서 수정하지 않음 — **curriculum-author 보완 요청(오답에 구체 상황·기제 서술을 더해 길이 균형) 또는 사람 검수자의 수용 판단** 필요. part-b 방식(오답도 구체 문장, 마진 한 자릿수)이 준거.
3. **[경미] part-a notes 자가 검증 주장 불일치** — "위치·길이 균형" 주장과 실측(10/10 정답=최장) 불일치. 콘텐츠 결함이 아니라 notes 신뢰도 이슈(향후 자가 검증에 길이 마진 스크립트 의무화 권장). part-b notes도 "정답 비최장 5건"(실측 4건)·"마진 ≤+8자"(실측 최대 +9자) 경미 오차.
4. **[계승] `gap_tag`·`bank_slug` §10 미정의 additive 필드** — 기존 §5-2와 동일, content-schema 등재 필요.
5. **[전달] 출제 배제 그룹** — §10의 timeseries-split ↔ val-deploy-gap 동시 출제 회피를 진단 퍼널 출제 로직 요건으로 전달.
6. **[동기화] curriculum.json 신규 kc 6종** — 프론트 복사본 동기화는 시드/sync 파이프라인 몫(part-b notes 명시) — 발행 전 sync 확인 필요.

## 12. 기존 8건 회귀 확인

- 2026-07-13 1차 검수의 직접 수정 2건 반영 유지 확인: ① eval-mode 오답 c 보강 문장 존재 ✓ ② status 30건 전부 in_review(published 재유입 없음) ✓.
- 기존 8건 stem·선택지·해설 무변형(1차 검수 대조 내용과 일치), 신규 병합으로 인한 필드 훼손 없음 ✓.
