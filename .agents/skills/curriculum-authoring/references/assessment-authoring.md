# 문항 저작 표준 (assessment.v1) — 진단·실력 점검·레슨 퀴즈

> **신설 2026-07-12 (사업전략 v1.1).** 진단은 SsenbAI의 차별화 핵심이다 — "AI 엔지니어가 되기 위해 지금 무엇이 부족한지"를 문항으로 확인한다. 스키마 정본은 `docs/content-schema.md` §10(`assessment.v1`), 본 문서는 저작 방법 표준이다. 게이트 단언 17~19(quality-gates §2)가 형식을 검증하고, 문항 타당성(변별력·오답 매력도)은 사람 검수가 판단한다.

## 1. 문항의 목적 — 무엇을 측정하는가

측정 대상은 **암기가 아니라 "AI 엔지니어식 사고"**다: 수학이 모델 안에서 하는 역할을 아는가, 코드를 읽고 검증할 수 있는가, 데이터·평가의 함정을 발견하는가, AI와 협업할 때 좋은 다음 요청을 판단하는가. "정의를 고르시오"류 암기 문항은 반려 대상이다.

**용도 2종(`usage`):**
- `diagnostic` — 진단/실력 점검 문항 뱅크(레슨 독립, `_workspace/content/assessments/`). MVP Beta 목표 = 20~30문항.
- `lesson_quiz` — 레슨 퀴즈(섹션 말미 판단 문제, 레슨 디렉토리 `assessment.json` + `bound_section` 필수). North Star("주간 판단 학습 완료자")의 데이터 그릇이므로, 레슨 저작 시 판단 문제가 가능한 섹션에는 1개 이상 저작한다.
- 한 문항이 겸용 가능(`usage: ["diagnostic","lesson_quiz"]`).

## 2. 유형별 저작 가이드 (6유형)

| item_type | 측정 | 저작 포인트 |
|-----------|------|-------------|
| `math_model_link` | 수학 개념 ↔ 모델 역할 연결 | "이 수식/성질이 어떤 모델·현상에서 왜 필요한가"를 묻는다. 계산 문제 ✗, 역할 판단 ○ (예: softmax에 log-sum-exp가 필요한 이유) |
| `code_reading` | 코드가 하는 일을 읽는 능력 | `stimulus.code` 제시 → 출력·shape·동작 예측 또는 의도 파악. 코드는 소규모·결정론(§4 코드 규칙) |
| `data_eval_judgment` | 데이터·평가의 함정 발견 | leakage·불균형·지표 부적합·split 오류 상황 제시 → 문제점/올바른 선택 판단 |
| `ai_code_verification` | AI 생성 코드 검증 | "GPT가 만든 코드"를 stimulus로 제시(그럴듯하지만 결함 — `intentional_error: true`) → 위험 지점 발견. **가장 시대성 있는 유형, 뱅크에 충분히 배치** |
| `next_prompt_choice` | AI 협업 판단(다음 요청) | 문제 상황(예: train 98% vs val 61%) 제시 → 다음에 AI에게 던질 가장 적절한 프롬프트 선택. 나쁜 선택지 = 원인 진단 없는 "더 좋게 해줘"류 |
| `pipeline_judgment` | 실무 파이프라인 판단 | 배포·서빙·재학습·모니터링 상황의 설계 판단. Production Lens(applied.json) 사례와 연결하면 좋다 |

## 3. 오답 설계 — 변별력의 핵심

- 오답은 **그럴듯한 실수**여야 한다: 흔한 오개념, GPT 의존 학습자의 습관("정확도 더 높이는 코드 짜줘"), 겉보기에 맞는 코드. 명백히 틀린 선택지는 변별력이 없다(검수 반려).
- **모든 오답에 `explanation_md`("왜 아닌지") 필수** — 검증 역량 훈련이 목적이므로 해설이 문항의 본체다. 정답 해설(종합 `explanation_md`)은 "왜 맞는지의 원리"까지.
- 선택지 길이로 정답이 티나지 않게(정답만 유독 길거나 구체적이면 반려).
- `single_choice`는 정답 1개, `multi_choice`는 복수(문두에 "모두 고르세요" 명시). `block_placement`는 notebook.v1 변형 필드를 재사용(블록 배치 메커니즘 공유).

## 4. 공통 저작 규칙 (기존 표준 상속)

- 산문 = **~습니다체**, 수식 조각 = `$...$` 래핑(생짜 TeX 노출 금지), 어체·표기 규칙은 concept 본문과 동일(curriculum-authoring §2b).
- `stimulus.code`는 파이썬 AST 파싱 가능·소규모·결정론(랜덤/파일 I/O/네트워크 금지). 의도적 결함 코드는 `intentional_error: true` 표식(게이트의 AST 예외 처리 근거).
- 난이도(`difficulty: easy|medium|hard`)는 문항 축 — 지식 재인(easy) → 적용 판단(medium) → 복합 상황 진단(hard). 연습 셀의 순차 졸업 어휘와 일치시키되 별개 축.
- 채점은 결정론(선택지/슬롯 매칭, LLM 0). 채점 정책(가중치·점수 구간)은 스키마 밖(백엔드 소관, 열린 결정).

## 5. concept_tags — 개념 그래프 연결 (제품 정확성 직결)

- 모든 문항은 `concept_tags[]` 1개 이상. 표기 = `{track}.{concept-slug}`(예: `ml.overfitting`, `math.gradient`).
- **태그는 커리큘럼에 실재하는 개념이어야 한다** — 진단 결과의 "부족한 개념 → 추천 시작 챕터" 매핑과 취약점 복습 큐 출제가 이 태그를 따라가므로, 태그 오류 = 잘못된 추천이다. 정규 태그 사전은 curriculum.json `key_concepts`의 승격으로 구축·관리한다(신규 개념 태그가 필요하면 커리큘럼 쪽 등록 먼저).
- `binds_lesson`으로 추천 시작 챕터를 명시할 수 있다(부재 시 concept_tags로 유도).

## 6. 진단 뱅크 구성 원칙 (MVP Beta 20~30문항)

- **유형 커버리지**: 6유형이 모두 포함되게(유형당 최소 2문항 권장). `ai_code_verification`·`next_prompt_choice`는 차별화 핵심이므로 비중 확보.
- **영역 커버리지**: 진단 결과가 영역별(수학/ML 기본/코드·구현/데이터·평가/실무) 준비도를 말할 수 있도록 concept_tags 분포를 설계한다.
- **소요시간**: 문항당 1~2분, 전체 30분 이내(진단 완료율 50%+ 가설을 지켜야 한다). stem·stimulus는 필요 최소로 짧게.
- 뱅크 설계 의도(영역 분포·난이도 분포)는 `_workspace/content/assessments/notes.md`에 기록(검수자 대조용).

## 7. 검수 반려 기준 (content-reviewer 공유)

암기형 문항 · 명백히 틀린 오답(변별력 없음) · 오답 해설 누락 · 정답 티나는 선택지 구성 · 태그가 커리큘럼에 없음 · 어체 혼재/생짜 TeX · stimulus 코드 비결정론 · 문두-answer_format 불일치("모두 고르세요" 없는 multi_choice).
