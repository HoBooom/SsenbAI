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
