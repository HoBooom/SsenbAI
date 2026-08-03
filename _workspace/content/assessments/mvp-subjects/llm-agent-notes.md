# 저작 노트 — LLM·에이전트 엔지니어링 20문항 (`mvp-llm-agent-v1`)

- 산출: `_workspace/content/assessments/mvp-subjects/llm-agent.json`
- 출제 근거: `frontend/src/content/roadmap.ts` 144~165행 (`id: "llm-agent"`) 목차뿐.
  목차에 없는 소재는 만들지 않았습니다.
- 상태: 전 문항 `status: "draft"` · `usage: ["lesson_quiz"]` · `content_version: 1`
- 레슨 미저작이므로 `binds_lesson`(`llm.{chapter-slug}`)과 `bound_section`은 **예약 id**입니다.
  향후 레슨 저작 시 이 slug를 그대로 씁니다.
- **개정 이력**: rev1 초판(2026-08-04) → rev2(반려 8건 반영) → **rev3**(2026-08-04,
  재심사 잔여 반려 3건 + 경미 2건 반영). 심사서 정본은
  `_workspace/content/qa/review-mvp-llm-agent.md`이고, 대응 내역은 §7(rev2)·§7-1(rev3)입니다.

## 1. 문항 ↔ 장·절 매핑

| # | 문항 id | 장 | 절(`bound_section`) | item_type | answer_format | 난이도 | 정답 |
|---|---|---|---|---|---|---|---|
| 1 | `quiz-llm-pretraining-evolution-5-001` | 1 임베딩·사전학습의 진화 | 5 `survival-map-bert-as-reranker` | concept_check | single_choice | medium | b |
| 2 | `quiz-llm-pretraining-evolution-4-002` | 1 임베딩·사전학습의 진화 | 4 `instruction-tuning-and-rlhf` | concept_check | true_false | easy | x |
| 3 | `quiz-llm-working-with-llms-4-001` | 2 LLM 다루기 | 4 `structured-output-json` | code_reading | block_placement | medium | — |
| 4 | `quiz-llm-working-with-llms-5-002` | 2 LLM 다루기 | 5 `cost-logging-and-model-tiering` | next_prompt_choice | single_choice | medium | d |
| 5 | `quiz-llm-context-engineering-5-001` | 3 컨텍스트 엔지니어링 | 5 `defensive-design-injection` | ai_code_verification | block_placement | medium | — |
| 6 | `quiz-llm-context-engineering-4-002` | 3 컨텍스트 엔지니어링 | 4 `context-budget-summarization-compaction` | next_prompt_choice | single_choice | medium | a |
| 7 | `quiz-llm-tool-protocols-2-001` | 4 도구 연결 프로토콜 | 2 `function-schema` | code_reading | block_placement | medium | — |
| 8 | `quiz-llm-tool-protocols-3-002` | 4 도구 연결 프로토콜 | 3 `mcp-standard` | concept_check | true_false | easy | o |
| 9 | `quiz-llm-rag-1-001` | 5 RAG | 1 `why-rag-hallucination-freshness` | concept_check | single_choice | medium | a |
| 10 | `quiz-llm-rag-2-002` | 5 RAG | 2 `chunking-and-indexing` | code_reading | block_placement | medium | — |
| 11 | `quiz-llm-rag-6-003` | 5 RAG | 6 `rag-in-practice` | next_prompt_choice | single_choice | hard | c |
| 12 | `quiz-llm-harness-design-4-001` | 6 하네스 설계 | 4 `guardrails` | ai_code_verification | block_placement | medium | — |
| 13 | `quiz-llm-harness-design-5-002` | 6 하네스 설계 | 5 `permission-boundaries` | concept_check | single_choice | medium | d |
| 14 | `quiz-llm-loop-engineering-1-001` | 7 루프 엔지니어링 | 1 `reason-act-loop` | ai_code_verification | block_placement | medium | — |
| 15 | `quiz-llm-loop-engineering-6-002` | 7 루프 엔지니어링 | 6 `research-agent-and-failure-modes` | next_prompt_choice | single_choice | medium | b |
| 16 | `quiz-llm-open-weight-hosting-1-001` | 8 오픈 웨이트·자체 호스팅 | 1 `open-weight-ecosystem-and-licenses` | concept_check | true_false | easy | x |
| 17 | `quiz-llm-lora-qlora-1-001` | 9 LoRA·QLoRA | 1 `prompt-vs-rag-vs-finetuning` | concept_check | single_choice | medium | c |
| 18 | `quiz-llm-lora-qlora-2-002` | 9 LoRA·QLoRA | 2 `lora-low-rank-adapters` | code_reading | block_placement | medium | — |
| 19 | `quiz-llm-llm-evaluation-4-001` | 10 LLM 평가 | 4 `rag-and-agent-evaluation` | next_prompt_choice | single_choice | hard | d |
| 20 | `quiz-llm-capstone-qa-agent-1-001` | 11 통합: 도메인 Q&A 에이전트 | 1 `qa-agent-service-integration` | concept_check | single_choice | hard | b |

### 장 커버리지

| 장 | 문항 수 |
|---|---|
| 1 임베딩과 사전학습의 진화 | 2 |
| 2 LLM 다루기 | 2 |
| 3 컨텍스트 엔지니어링 | 2 |
| 4 도구 연결 프로토콜 | 2 |
| 5 RAG | 3 |
| 6 하네스 설계 | 2 |
| 7 루프 엔지니어링 | 2 |
| 8 오픈 웨이트·자체 호스팅 | 1 |
| 9 LoRA·QLoRA | 2 |
| 10 LLM 평가 | 1 |
| 11 통합 (졸업 장) | 1 |

11개 장 전부 덮었고 한 장 최대 3문항(5장 RAG)을 넘지 않습니다. 졸업 장은 1문항입니다.
**절 단위 커버리지는 전수가 아닙니다** — 미커버 절 목록은 §6에 있습니다.

## 2. 유형·분포

| 항목 | 값 | 사양서 요구 |
|---|---|---|
| `concept_check` | 8 (single_choice 5 + true_false 3) | 8 (5+3) ✔ |
| `code_reading` | 4 (전부 block_placement) | 4 ✔ |
| `ai_code_verification` | 3 (전부 block_placement + `stimulus.intentional_error`) | 3 ✔ |
| `next_prompt_choice` | 5 (전부 single_choice) | 5 ✔ |
| 난이도 | easy 3 · medium 14 · hard 3 | 블록배치 7문항 전부 medium 고정 ✔ |
| 정답 위치(4지선다 10문항) | a 2 · b 3 · c 2 · d 3 | 고른 분산 ✔ |
| 정답 위치(OX 3문항) | o 1 · x 2 | — |

### 선택지 길이 균형 (rev2 — 심사 [치명 1] 대응)

rev1은 4지선다 10/10에서 정답이 최장이었고 배율이 4~5배였습니다. rev2는 **정답을 줄이지 않고
오답 `body_md`를 정답과 같은 층위의 구체적 주장으로 다시 써서** 균형을 맞췄습니다
(오답 `explanation_md`에만 있던 근거를 선택지 본문으로 끌어올림).

| 문항 | 최단 | 최장 | 배율 | 정답이 최장? |
|---|---|---|---|---|
| `quiz-llm-pretraining-evolution-5-001` | 87 | 106 | 1.22 | 예 |
| `quiz-llm-working-with-llms-5-002` | 85 | 125 | 1.47 | 예 |
| `quiz-llm-context-engineering-4-002` | 94 | 125 | 1.33 | 예 |
| `quiz-llm-rag-1-001` | 87 | 97 | 1.11 | 예 |
| `quiz-llm-rag-6-003` | 90 | 124 | 1.38 | 예 |
| `quiz-llm-harness-design-5-002` | 86 | 96 | 1.12 | **아니오** |
| `quiz-llm-loop-engineering-6-002` | 89 | 110 | 1.24 | 예 |
| `quiz-llm-lora-qlora-1-001` | 76 | 96 | 1.26 | 예 |
| `quiz-llm-llm-evaluation-4-001` | 83 | 105 | 1.27 | 예 |
| `quiz-llm-capstone-qa-agent-1-001` | 86 | 95 | 1.10 | **아니오** |

10문항 전부 목표(**배율 1.5 이내 또는 정답이 최장이 아님**)를 충족합니다. rev1 대비 최악 배율은
5.0 → 1.47입니다. `next_prompt_choice` 5문항은 형태 신호도 함께 제거했습니다 — 오답 4개도
정답과 같은 "~하고, ~한 뒤, ~해 줘" 3단 복문으로 통일했고, 틀린 지점은 문장 구조가 아니라
**재는 대상과 인과 순서**에만 있습니다(진단 없는 개선 · 증상 은폐 · 원인 단정 · 값 키워 미루기).

### 블록배치 길이 스펙트럼

| 버킷 | 사양 | 배정 |
|---|---|---|
| 짧음 | 1~2줄 · 빈칸 1 · 3문항 | #3 구조화 출력(2줄/1) · #12 가드레일(2줄/1) · #18 LoRA 설정(2줄/1) |
| 중간 | 3~5줄 · 빈칸 2 · 2문항 | #7 function schema(4줄/2) · #5 인젝션 방어 조립(5줄/2) |
| 김 | 5~8줄 · 빈칸 2~3 · 2문항 | #10 RAG 파이프라인(7줄/3) · #14 reason-act 루프(**9줄**/3 — §4 편차 5) |

### 오답 블록(실무 오류 재현)

| 문항 | 오답 블록 | 재현하는 실무 오류 |
|---|---|---|
| #3 | `temperature=0.9` · `top_p=0.95` | 구조화 출력에 샘플링 폭을 넓게 두기 |
| #5 | 정책과 사용자 입력을 이어 붙인 system 메시지 · 경계 없이 이어 붙인 user 메시지 | 사용자 입력을 시스템 지시 자리에 넣어 인젝션 노출 / 데이터 경계 없이 연결 |
| #7 | `"주문 번호입니다."` · `"주문 조회"` | 인자 설명에 형식 정보 없음 / 도구 설명이 짧아 호출 시점 판단 불가 |
| #10 | `split_by_chars(document, size=400)` · `index.search(query_vector, top_k=5)` · `candidates[:5]` | 의미 경계 무시 청킹 / 후보 폭이 좁아 리랭커 무력화 / 검색 결과를 리랭킹 없이 상위 k개 그대로 |
| #12 | `True` · `is_high_risk(tool_call)` | 승인 절차 무력화 / 위험 판정 조건 반전 |
| #14 | `while True:` · `(step.tool, step.args)` · `if step.is_final:` | 반복 상한 없음 / **dict를 그대로 `set`에 담아 `TypeError`** / 종료 신호만 보고 중복 호출 미감지 |
| #18 | `target_modules=["lm_head"]` · `target_modules=["q_proj"]` | 출력 헤드만 덧대 도메인 적응 얕음 / **설정을 복사하다 `v_proj`를 빠뜨려 적응 폭이 반쪽** (rev3 교체 — §7-1 [중대 C]) |

### 다음 프롬프트 5문항의 장애 상황

| 문항 | 장애 | 정답 프롬프트의 성격 |
|---|---|---|
| #4 | 구조화 출력 파싱이 간헐적으로(3%) 실패 | 실패 응답 원문·종료 사유 로깅 확장 → 잘림/스키마 위반/코드펜스 갈래 분류 |
| #6 | 컨텍스트 예산 초과로 하네스가 앞 대화를 절삭 | 블록별 토큰 점유 분해 → 컴팩션 방안 비교 |
| #11 | 근거 문서에 없는 내용을 답함(환각) | 실제 투입 컨텍스트 덤프 → 근거 미포함 / 근거 무시 분류 |
| #15 | 에이전트가 같은 도구를 동일 인자로 12회 반복 호출 | turn별 관찰·추론 덤프 → 도구/하네스/프롬프트 원인 분리 |
| #19 | RAG 검색은 맞는데(`recall@5`=0.92) 최종 정확도 0.58 | 단계별 근거 추적 → 안 실림/무시됨/청크 손상 분류 |

## 3. 사용 `concept_tags` 전체 목록 (32개)

향후 `curriculum.json`의 `key_concepts` 승격 입력입니다.

```
llm.bert-lineage            llm.chunking                llm.compaction
llm.context-assembly        llm.context-budget          llm.embedding-search
llm.evaluation-pipeline     llm.failure-mode-design     llm.fine-tuning-decision
llm.function-schema         llm.golden-set              llm.grounding
llm.guardrails              llm.hallucination           llm.human-checkpoint
llm.instruction-tuning      llm.loop-termination        llm.lora
llm.mcp                     llm.observability-logging   llm.open-weight-license
llm.permission-boundary     llm.prompt-injection        llm.rag
llm.rag-evaluation          llm.reason-act-loop         llm.reranking
llm.rlhf                    llm.sampling-parameters     llm.structured-output
llm.tool-calling            llm.tool-design
```

## 4. 사양서 대비 편차와 근거

### 편차 1 — 단일 슬롯 블록배치 3문항의 `distractors`가 2개 (정답 블록 1개)

`docs/content-schema.md` 게이트 단언 7(`distractors` 수 == 정답 블록 수)과
`backend/app/domains/curriculum/service.py`의 V14가 요구하는 동수 규칙에서 벗어납니다.

- 대상: `quiz-llm-working-with-llms-4-001` · `quiz-llm-harness-design-4-001` · `quiz-llm-lora-qlora-2-002`
- 근거: 사양서 §2 "N=1인 단일 슬롯 문항은 2지선다가 되어 변별이 죽으므로 **2개**를 둔다
  (참조 UI가 정답 1 + 오답 2)"의 명시적 지시입니다.
- 영향: 이 3문항은 노트북 셀 변형 단언을 그대로 재사용하는 검증기에서 V14 위반으로 잡힙니다.
  레슨 저작 후 각 레슨 `assessment.json`으로 이관할 때, 문항 경로에 한해 V14를
  "N==1이면 오답 2개 허용"으로 완화하거나 슬롯을 2개로 늘리는 재저작 중 하나를 택해야 합니다.
  **사람 검수 시 판단이 필요한 지점입니다.**

### 편차 2 — 장별 문항 수가 "척추 장 2 / 나머지 1" 기준과 다름

- 기준대로면 4×2 + 7×1 = 15문항이라 20에 5문항이 모자랍니다.
- 조정: 1·2·4·9장에 각 1문항씩 추가하고, 5장 RAG에 3문항을 배정했습니다.
  8장(오픈 웨이트, 목차 절 3개로 가장 얇음)·10장·11장은 1문항으로 두었습니다.
- 근거: 5장 RAG는 절이 6개이고 "왜 RAG인가 / 파이프라인 / 실무 장애" 세 층이 모두
  독립적으로 출제 가치가 있습니다. 반대로 8장은 목차상 소재가 얇아 억지 확장을 피했습니다.
- 10장 LLM 평가는 1문항이지만, 11장 통합 문항(#20)이 골든셋·평가 파이프라인을
  다시 다루므로 평가 소재 자체는 2문항이 덮습니다.

### 편차 3 — 11장 `bound_section`을 목차 없이 지정

11장 "통합: 도메인 Q&A 에이전트 서비스"는 `subs[]`가 없습니다.
`bound_section: "qa-agent-service-integration"`, 절번호 `1`로 예약했습니다.
레슨 저작 시 이 장의 첫 절 id를 같은 slug로 맞춰야 게이트 20을 통과합니다.

### 편차 4 — 블록배치 문항의 `options`가 빈 배열

사양서 §공통 스키마 계약은 `options`를 필수로 열거하지만,
`block_placement`는 슬롯 매칭으로 채점되어 선택지 개념이 없습니다.
필드 존재 요구를 지키면서 허위 선택지를 만들지 않기 위해 `"options": []`로 두었습니다
(게이트 18의 정답 유일성 검사는 `single_choice`/`multi_choice`에만 적용됩니다).

### 편차 5 [rev2 신설] — `quiz-llm-loop-engineering-1-001`이 9줄 (버킷 상한 8줄)

심사 [치명 2]를 고치면서 인자 정규화 단계
(`key = (step.tool, json.dumps(step.args, sort_keys=True))`)를 코드 위로 끌어올려야 했고,
그 결과 8줄에서 9줄이 되었습니다. 정규화를 숨기면 반려 사유가 그대로 남으므로
(모범 답안이 `TypeError`로 죽는 코드가 됨) 길이 버킷을 1줄 초과하는 쪽을 택했습니다.
빈칸 3개는 "5~8줄·빈칸 2~3개" 버킷 안입니다.

### 편차 6 [rev2 신설] — 벤더 고유 표기 2건을 일반형으로 교체

심사 [판단 3]에서 검수자 판단으로 넘긴 항목이지만, 잘못 외울 소지를 없애는 쪽이 비용이 낮아
저작 단계에서 처리했습니다. 이 판단 자체는 검수자가 되돌릴 수 있습니다.

| 위치 | rev1 | rev2 | 이유 |
|---|---|---|---|
| `quiz-llm-working-with-llms-5-002` 정답 d | "응답이 끊긴 사유(finish_reason)" | "응답이 끊긴 사유" | `finish_reason`은 특정 제공자 필드명(다른 곳은 `stop_reason`) |
| `quiz-llm-rag-2-002` 코드 | `model="text-embedding-small"` | `model=EMBED_MODEL` | 실제 모델명과 한 글자 차이라 실명으로 오인될 소지 |

## 5. 자체 검증 결과 (rev3)

- 게이트 17(형식·enum·태그·어체) / 18(정답 유일성·전 오답 해설·종합 해설) /
  19(`stimulus.code` AST) / 20(`lesson_quiz` 바인딩 필드) / 21(OX `o`·`x` 2개) 통과.
- 블록배치 7문항: `full_solution` 전부 `ast.parse` 통과 ·
  `block_split.blocks == slots[].answer`(순서 포함) · 슬롯 앵커 순차 탐색 성공 ·
  `distractors ∩ blocks == ∅` · `static_output` + `reveal_on_complete: true` 존재.
- **실행 검증(rev2 신설 · rev3 확장)**: 고친 문항의 `full_solution`을 목(mock) 환경에서
  실제로 실행해 `static_output`과 대조했습니다.
  - `quiz-llm-loop-engineering-1-001` → 출력 `4 3` (선언값과 일치).
    같은 코드에서 오답 블록 `(step.tool, step.args)`로 바꾸면
    `TypeError: unhashable type: 'dict'`가 재현됩니다 — 반려 사유였던 결함이 이제
    **모범 답안이 아니라 오답 블록**에 들어가 학습 포인트가 되었습니다.
  - `quiz-llm-tool-protocols-2-001` → 출력 `search_orders 56 43 ['order_id']` (선언값과 일치).
    **rev3에서 `print`에 `len(ORDER_ID["description"])`를 추가**해 두 슬롯이 모두 출력에
    반응합니다 — s1에 오답을 넣으면 `… 56 9 …` / `… 56 5 …`, s2에 넣으면 `… 9 43 …` /
    `… 5 43 …`. rev2 서술("[경미 7] 부수 지적 해소")은 s2에만 해당해 과했으므로 정정합니다
    (심사 [경미 D]).
  - `quiz-llm-lora-qlora-2-002` **파라미터 수 독립 재계산**(rev3 신설 — 32층·hidden 4096·
    FFN 11008·r=16 기준): `["q_proj","v_proj"]` 8,388,608 (`static_output` 선언값과 일치) ·
    `["q_proj"]` 4,194,304 (정확히 절반) · `"all-linear"` 39,976,960(q+v 대비 **4.77배**,
    전체의 **0.59%**). rev2 해설의 "수십 배"가 틀렸음을 확인하고 실측치로 정정했습니다.
- 편차 1(3문항 오답 수)과 편차 5(1줄 초과)만 의도적 위반으로 남습니다.
- `stimulus`를 단 3문항(#5·#12·#14)은 전부 구문상 정상이며 의미상 결함입니다
  (인젝션 노출 조립 · 실행 후 검사 · 종료 조건 부재). `intentional_error: true` 표기 완료.

## 6. 절 단위 커버리지 — 실제 출제 내역 [rev2 정정]

> **rev1 정정**: rev1 노트는 "RAG 검색 평가·LLM-as-judge·에이전트 평가 → 이 과목 전담(#11·#19·#20)"이라
> 적었으나 **LLM-as-judge는 출제되지 않았습니다**. 심사 [중대 6] 지적에 따라 아래로 정정합니다.
> 후속 저작자가 이 노트를 근거로 "이미 문항이 있다"고 판단하지 않도록 미커버 절을 명시합니다.

### 실제로 출제된 평가·검색 소재

| 소재 | 문항 |
|---|---|
| 환각 원인 분류(근거 미포함 vs 근거 무시) | #11 `quiz-llm-rag-6-003` |
| 검색 지표와 최종 지표의 격차 진단 | #19 `quiz-llm-llm-evaluation-4-001` |
| 골든셋·평가 파이프라인의 우선순위 | #20 `quiz-llm-capstone-qa-agent-1-001` |
| 리랭킹(BERT 계보의 생존) | #1 `quiz-llm-pretraining-evolution-5-001` · #10 코드의 `reranker.rerank` |

### 미커버 절 — 차기 확장 대상

20문항으로 11장을 덮는 총량 제약상 모든 절을 담지 못했습니다. 아래 두 절은
**출제 가치가 높은데 이번 뱅크에 없습니다.** 레슨 저작 시 문항 신설 대상으로 둡니다.

| 미커버 절 | 장 | 비고 |
|---|---|---|
| "하이브리드 검색 — BM25+벡터" | 5 RAG `subs[3]` | #10이 RAG 파이프라인을 코드로 훑으면서 벡터 검색만 넣고 지나갔습니다 |
| "LLM-as-judge와 그 한계" | 10 LLM 평가 `subs[1]` | 10장은 `subs[3]`(RAG·에이전트 평가) 1문항만 배정됐습니다 |

그 밖에 문항이 걸리지 않은 절(1장 1~3, 2장 1~3, 3장 1~3·6, 4장 1·4·5, 5장 3·5,
6장 1~3·6, 7장 2~5, 8장 2·3, 9장 3~5, 10장 1·3·5)은 총량 배분의 결과이며,
위 두 절과 달리 인접 문항이 소재를 부분적으로 덮습니다.

**총량을 늘릴지, 기존 문항과 교체할지, 차기로 미룰지는 사양 결정이라 검수자 영역입니다**
(심사 [판단 2]). 심사자가 교체 후보로 지목한 것은 #11 `quiz-llm-rag-6-003`으로,
#19와 진단 구조("실제 투입 컨텍스트를 확보해 근거 유무로 갈래를 나눈다")가 유사합니다.

## 7. 사전 심사 반려 8건 대응 내역 [rev2]

심사서: `_workspace/content/qa/review-mvp-llm-agent.md` (1차 판정 FAIL)

> **읽는 법**: 이 표는 rev2 시점의 대응 기록입니다. 재심사에서 8건 전부 해소 판정을 받았으나
> **[치명 3]·[경미 7] 행의 조치는 rev3에서 다시 수정됐습니다**(각각 [중대 C]·[경미 D]).
> 현재 상태는 §7-1을 보십시오.

| 반려 | 대상 | 조치 |
|---|---|---|
| [치명 1] 길이 텔레그래핑 | 4지선다 10문항 | 오답 `body_md`를 정답과 같은 층위로 재작성(해설에만 있던 근거를 본문으로 승격). `next_prompt_choice` 오답 4개도 3단 복문으로 통일. 배율 최악 5.0 → 1.47, 10/10 목표 충족 (§2 측정표) |
| [치명 2] 실행 불가 모범 답안 | #14 loop-engineering | `key = (step.tool, json.dumps(step.args, sort_keys=True))` 정규화 단계를 신설해 **슬롯으로 승격**. 미정규화 `(step.tool, step.args)`는 오답 블록으로 강등 → `TypeError`가 학습 포인트가 됨. stem에 "`step.args`는 dict"를 명시하고 해설에 실패 사유와 정규화 이유를 추가. 실행 검증 완료(§5) |
| [치명 3] 존재하지 않는 `"all"` | #18 lora-qlora | ~~`target_modules="all-linear"`(PEFT 실재 값)로 교체하고 "파라미터가 불어나 이점이 사라진다"로 기각~~ → **rev3에서 재수정.** `"all-linear"`는 실무 권장 설정이라 기각이 통설과 충돌했고 "수십 배"도 실측 4.77배와 어긋났습니다(§7-1 [중대 C]) |
| [중대 4] `temperature=0` 결정론 과장 | #3 working-with-llms | 주장을 "결정론"에서 "분포 폭 축소"로 낮춤. 해설에 "같은 출력을 보장하지 않는다 — 그래서 `seed`가 따로 있다"를 명시. `hint_md`를 "두 번 다 같은 JSON"에서 "형식이 흔들릴 여지를 남길 이유가 있는지"로 교체 |
| [중대 5] 자리 분리의 방어 효과 과장 | #5 context-engineering | 효과 주장을 **성공 확률** 축에 한정하고 "피해 범위를 묶는 일은 하네스의 권한 경계가 따로 맡는다"를 명시. 짝이 되는 #13의 해설도 "성공 확률=컨텍스트 조립 / 피해 범위=권한 경계, 두 층은 겹쳐 쌓는 관계"로 맞춰 상호 보강하도록 정리 |
| [중대 6] 노트 커버리지 주장 불일치 | notes §6 | LLM-as-judge 커버 주장 철회. 실제 출제 소재표와 미커버 절 2건을 차기 확장 대상으로 분리 명시 (§6) |
| [경미 7] 슬롯 타입 이질로 실질 2지선다 | #7 tool-protocols | 슬롯 2개를 **둘 다 설명문 문자열**로 재설계(도구 수준 `description` + 인자 수준 `description`). 오답 2개도 같은 타입이라 타입만으로 좁힐 수 없음(타입 이질 문제는 해소 확정). `print` 보강은 s2에만 반응해 결손이 s1으로 옮겨졌고 **rev3에서 두 슬롯 모두 반응하도록 재수정**(§7-1 [경미 D]) |
| [경미 8] 허수 오답 | #1 pretraining-evolution 옵션 a | "BERT가 GPT보다 최신 데이터"를 심사자가 제안한 실제 오개념 "리랭커도 결국 생성 모델로 대체되는 것이 시간문제"로 교체. 해설도 "계보를 신형이 구형을 흡수한다로 읽는 오독"으로 재작성 |

심사 [판단 3](벤더 고유 표기)은 저작 단계에서 일반형으로 처리했습니다(§4 편차 6).
[판단 1](절삭 주체)은 stem에 "하네스의 절삭 로직이"를 넣어 API 자동 절삭으로 읽힐 여지를
없앴습니다. [판단 4](오픈 웨이트 라이선스 조항)는 세대별로 빠르게 바뀌는 "출력물 학습 금지"
항목을 해설에서 빼고, 대신 "조항은 모델과 세대마다 다르고 개정도 잦으므로 그 시점의
라이선스 본문을 직접 확인한다"로 바꿔 시점 종속성을 없앴습니다.
[판단 2](미커버 절 보충)는 총량 사양과 충돌하므로 검수자 결정으로 남깁니다.

## 7-1. 재심사 잔여 반려 대응 내역 [rev3]

재심사에서 1차 반려 8건은 전부 해소 판정을 받았고, 잔여 3건은 모두 **rev2에서 오답 본문을
승격하면서 파생된 부작용**입니다("오답이 부분적으로 참이 됨" 또는 "해설이 새 본문을 못 덮음").

| 반려 | 대상 | 조치 |
|---|---|---|
| [중대 A] 오답 d 후반부가 참인데 해설이 그 절을 다루지 않음 | #1 pretraining-evolution | 본문은 유지하고 **해설이 참인 절을 정면으로 인정**하도록 재작성 — "뒷부분은 사실입니다(샘플링을 쓰는 한 출력은 흔들리고 `temperature=0`도 재현을 보장하지 않습니다). 그러나 그것은 리랭킹에 못 쓴다는 근거가 아니라 온도를 낮추고 점수만 받으면 다룰 수 있는 문제이고, 틀린 것은 앞부분이며 실제로 갈리는 지점은 비용과 지연입니다." #3의 `temperature=0` 서술과 이어져 두 문항이 상충하지 않습니다 |
| [중대 B] 오답 c 기각 사유가 짝 문항의 모범 답안을 부정 | #15 loop-engineering-6-002 ↔ #14 loop-engineering-1-001 | 기각의 축을 **규칙의 설계 결함 → 진단 순서**로 옮겼습니다. c 해설은 이제 "중복 감지 규칙 자체는 나쁘지 않습니다 — 오히려 처음부터 갖췄어야 할 안전장치이고, 열두 번을 돈 것은 그것이 없었다는 뜻이기도 합니다. 기각 사유는 규칙이 아니라 순서와 뒤처리입니다"로 열고, 본문의 "그때까지 모은 정보만으로 답을 만들게"를 실제 기각 지점으로 삼습니다. 짝인 #14 해설에도 "이 장치는 사고를 막는 안전장치이지 원인을 알려 주는 도구가 아니다"를 덧붙여 **두 문항이 서로를 보강**하도록 맞췄습니다([중대 5]에서 통한 방식과 같은 처리) |
| [중대 C] 수치 오류 + 기각 근거가 통설과 충돌 | #18 lora-qlora-2-002 | 심사자 권고 (가)를 택해 **`"all-linear"`를 오답 자리에서 내리고 `["q_proj"]`로 교체**했습니다. `v_proj`를 빠뜨리는 것은 설정 복사 시 흔한 실수이고 "적응 폭이 반쪽"이라는 기각 사유가 논쟁적이지 않습니다. 해설은 "수십 배"를 지우고 실측치로 재작성했으며, `"all-linear"`는 오답이 아니라 **참고 문단**으로 옮겨 "실무에서 널리 쓰이는 선택지 — 약 4.8배(전체의 0.6% 수준)로 늘고 데이터가 충분하면 적응 폭이 넓어진다"고 인정한 뒤, 이 문항의 물음은 그 우열이 아니라 어텐션 투영 중 무엇을 빠뜨리면 안 되는가임을 명시했습니다. 정답 블록이 그대로라 `static_output`은 불변이며 재계산으로 정합을 재확인했습니다(§5) |
| [경미 D] 출력 피드백 결손이 s2 → s1으로 이동 | #7 tool-protocols | `print`에 `len(ORDER_ID["description"])` 추가 → `search_orders 56 43 ['order_id']`. 두 슬롯 모두 출력에 반응함을 실행으로 확인. 노트 §5의 과한 "해소" 서술도 함께 정정 |
| [경미 E] "5에서 20으로"가 #10의 교훈과 충돌 | #11 rag-6-003 | 숫자를 빼고 "지금의 네 배로"로 바꿔 `top_k=5`를 결함으로 가르치는 #10과 부딪히지 않게 했습니다. 해설도 "검색이 원인일 **가능성 자체는 열려 있습니다** — 문제는 확인하기 전에 값부터 올린다는 순서입니다"로 고쳐, 이 문항이 아직 모른다고 전제한 것을 해설이 단정하지 않도록 정리했습니다 |

### rev3에서 새로 넣은 오답의 자기 검토 — "부분적으로 참" 재발 여부

리더 지시에 따라 이번에 손댄 오답·해설이 다시 부분적으로 참이 되지 않았는지 점검했습니다.

| 손댄 곳 | 새 주장 | 검토 |
|---|---|---|
| #18 오답 `["q_proj"]` | "값 투영을 빠뜨려 적응 폭이 반쪽" | **안전.** 파라미터가 정확히 절반(4,194,304)이고, 질의만 조정하면 "가져오는 내용"이 기반 모델 그대로라는 서술은 구조적 사실입니다. `"all-linear"`처럼 "권장 설정"으로 반박될 여지가 없습니다 |
| #18 해설의 `"all-linear"` 참고 문단 | "널리 쓰이는 선택지 · 약 4.8배 · 전체의 0.6%" | **안전.** 오답이 아니라 참고 서술이라 정답 유일성에 영향이 없고, 수치는 독립 재계산으로 확인했습니다(§5). 통설을 부정하지 않고 인정합니다 |
| #1 오답 d 해설 | "뒷부분은 사실" 인정 후 앞부분만 기각 | **안전.** 오답을 참으로 만드는 것이 아니라, 참인 절이 **기각 사유가 되지 못한다**는 점을 논증합니다. 정답 b는 여전히 유일하게 옳습니다 |
| #15 오답 c 해설 | "규칙 자체는 나쁘지 않다" 인정 후 순서로 기각 | **안전.** 같은 구조입니다. c가 부분적으로 타당함을 인정하되 정답 b(진단 우선)에 밀리는 이유를 순서로 세웠으므로, 정답의 우월성이 오히려 선명해집니다 |
| #11 오답 d 해설 | "검색이 원인일 가능성은 열려 있다" 인정 | **안전.** 정답 c의 기각 논리(진단 없이 한 갈래를 단정)가 그대로 살아 있고, 심사자도 "정답 c는 여전히 유일하게 우월"로 확인했습니다 |

공통 원리: 이번 5건은 전부 **오답을 더 틀리게 만드는 대신, 오답의 참인 부분을 해설이
명시적으로 인정하고 기각 사유를 다른 축(순서·비용·범위)으로 옮기는** 방식으로 처리했습니다.
오답의 매력도를 낮추지 않으면서 정답 유일성을 지키는 쪽이라, 길이 균형([치명 1])도
건드리지 않습니다.

## 8. 타 과목과의 소재 중복 회피

- 드리프트·배포 후 회귀·지연 급증 → `mlops` 전담. 이 파일에 없습니다.
- 어텐션 내부 구조·스케일링 법칙·토크나이저 원리 → `deep-learning` 전담.
  1장은 "왜 갈아탔는가"의 판단(리랭커 생존, RLHF의 역할)만 다뤘습니다.
- 인접 주의: `mlops.json`의 `quiz-mlops-guardrails-safety-1-016`이 LLM 입출력 필터와
  로그 PII를 다룹니다. 이 파일 #5는 프롬프트 조립 단계의 지시·데이터 자리 분리라
  각도가 다르지만, 검수 시 나란히 보는 편이 좋습니다.
