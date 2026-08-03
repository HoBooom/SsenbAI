# MVP 문항 저작 요청 — 딥러닝 / LLM·에이전트 / 배포·운영 (2026-08-04)

## 배경

2026-07-13 저작 진단 문항(diag-core-v1.json 30문항 + draft-parts 22건 + notes)은
사용자 지시로 **전량 삭제**했습니다(`_workspace/content/assessments/` 디렉토리 소거).
그 자리에 MVP용 문항을 새로 저작합니다.

세 교과목은 **본문이 아직 저작되지 않았습니다**. `curriculum.json` 트랙에도 없고
레슨 디렉토리·`concept.json`도 없습니다. 따라서 출제 근거는
`frontend/src/content/roadmap.ts`의 **섹션 목차(chapters[].title + hint + subs[])뿐**입니다.
목차에 없는 소재를 지어내지 않습니다.

## 범위

| 과목 | roadmap id | id 접두 | 장 수 | 문항 |
|---|---|---|---|---|
| 딥러닝 | `deep-learning` | `dl` | 9 | 20 |
| LLM·에이전트 엔지니어링 | `llm-agent` | `llm` | 11 | 20 |
| 배포·운영 (MLOps/LLMOps) | `mlops` | `mlops` | 10 | 20 |

## 유형 배분 — 교과목당 20문항

| # | 유형 | 개수 | `item_type` | `answer_format` |
|---|---|---|---|---|
| 1 | 개념·주제 이해 | 8 | `concept_check` | `single_choice` 5 + `true_false` 3 |
| 2 | 코드 블록배치 | 7 | `code_reading` 4 · `ai_code_verification` 3 | `block_placement` |
| 3 | 다음 프롬프트 선택 | 5 | `next_prompt_choice` | `single_choice` |

## 유형별 저작 규칙

### 1) 개념·주제 이해 8문항 — `concept_check`

- **계산 문제 절대 금지.** 수치를 손으로 굴려 답을 얻는 문항은 반려입니다.
  shape 추적·파라미터 수 계산·확률 곱셈 전부 해당합니다.
- 묻는 것은 "이 개념이 **왜** 그렇게 생겼는가 / **무엇을** 해결하려고 나왔는가 /
  **어디에** 쓰이는가"입니다. 정의 암기 재인(recall)도 반려입니다.
- `true_false` 3문항은 **목차에서 얕게 스치는 소재**에 배정합니다(4지선다로 만들면
  오답 3개를 억지로 지어내야 하는 소재). `options`는 id `"o"`(참)·`"x"`(거짓) 정확히 2개.
- 오답은 "그럴듯한 오개념"이어야 합니다 — 계보 장(RNN→어텐션, R-CNN→YOLO 등)의
  "왜 갈아탔는가"를 뒤집은 오답이 좋은 재료입니다.

### 2) 코드 블록배치 7문항 — `answer_format: "block_placement"`

첨부 참조 UI: 코드 영역에 빈칸(슬롯)을 뚫고, 하단 팔레트의 블록을 배치합니다.

- **길이 스펙트럼을 반드시 섞습니다**: 1~2줄·빈칸 1개(3문항) / 3~5줄·빈칸 2개(2문항) /
  5~8줄·빈칸 2~3개(2문항).
- `block_placement` 객체 = notebook.v1 변형 필드 재사용:
  ```jsonc
  "block_placement": {
    "full_solution": "빈칸 없는 전체 정답 코드",
    "slots": [{ "id": "s1", "answer": "정답 토큰" }],
    "block_split": { "blocks": ["정답 블록…"] },
    "distractors": ["오답 블록…"]
  }
  ```
- `block_split.blocks`를 정답 순서로 결합하면 `full_solution`이 재구성되어야 합니다
  (게이트 6). 슬롯 정답 토큰은 blocks에 포함됩니다.
- **난이도는 전부 `medium`으로 고정합니다.** notebook.v1 단언 7이 `distractors`를
  medium에만 허용하기 때문이고, 변별용 오답 블록 없는 블록배치는 문항으로서 무의미합니다.
- `distractors` 개수 = 정답 블록 수 N (단언 7). 단, N=1인 단일 슬롯 문항은
  2지선다가 되어 변별이 죽으므로 **2개**를 둡니다(참조 UI가 정답 1 + 오답 2).
  이 편차는 저작 노트에 명시합니다.
- 오답 블록은 "AI가 실제로 자주 쓰는 틀린 코드"여야 합니다 —
  `optimizer.zero_grad()` 누락, `model.eval()` 자리 착오, `dim` 축 뒤집기,
  fit을 test에 거는 순서 오류, 동기 호출을 async 자리에 놓기 등.
- `full_solution`은 파이썬 AST 파싱을 통과해야 합니다. 의도적 결함 코드를 `stimulus`로
  제시하는 `ai_code_verification` 3문항은 `stimulus.intentional_error: true`를 답니다.

### 3) 다음 프롬프트 선택 5문항 — `next_prompt_choice`

- **문제 상황·결과 상태를 먼저 제시**하고(로그·지표·에러·모니터링 알림),
  "다음에 AI에게 요청할 가장 적절한 프롬프트"를 고르게 합니다.
- 정답 = 원인 가설을 세우고 검증 절차를 요청하는 프롬프트.
  오답 = 진단 없는 "더 좋게 해줘"류, 증상만 지우는 요청, 원인을 이미 단정한 요청,
  범위가 지나치게 넓어 검증 불가능한 요청.
- 과목 성격을 반영합니다 — 딥러닝은 학습 실패(NaN·발산·과적합), LLM은 환각·컨텍스트
  초과·도구 오호출, 배포운영은 지연 급증·드리프트 알림·배포 후 회귀.

## 공통 스키마 계약 (`docs/content-schema.md` §10 · `assessment.v1`)

필수: `id` · `usage` · `item_type` · `difficulty` · `concept_tags`(1개+) ·
`binds_lesson` · `bound_section` · `stem_md` · `answer_format` · `options` ·
`explanation_md` · `status`. 선택: `hint_md` · `stimulus` · `block_placement`.

- `usage`: `["lesson_quiz"]` — 진단 퍼널용이 아니라 **섹션 점검 문제**입니다.
- `status`: 전부 `"draft"` (검수 전).
- `binds_lesson`: `"{접두}.{chapter-slug}"` — 레슨 미저작이므로 **예약 id**입니다.
  향후 레슨 저작 시 이 slug를 그대로 씁니다.
- `bound_section`: 해당 `subs[]` 항목에서 유도한 kebab-case 영문 slug.
- `id`: `quiz-{접두}-{chapter-slug}-{절번호}-{nnn}` (예: `quiz-dl-transformer-3-001`).
  전역 유일. 절번호는 `subs[]` 내 1-기반 순번.
- `concept_tags`: `{접두}.{concept-slug}` 형식, 문항당 1개 이상.
  세 과목은 커리큘럼 미등록이라 태그 사전이 없습니다 — 파일마다
  **사용한 태그 목록을 노트에 정리**해 향후 `key_concepts` 승격 입력으로 씁니다.
- 모든 오답 option에 `explanation_md` 필수("왜 아닌지"). 종합 `explanation_md`도 필수.
- 산문 ~습니다체. 수식 조각은 `$...$` 래핑. 정답 위치(a~d)를 고르게 분산.

## 커버리지 요구

- 20문항이 해당 과목 **전체 장을 고르게** 덮어야 합니다. 한 장에서 3문항을 넘기지 않습니다.
- "통합/졸업" 장은 앞 장들을 잇는 판단 문항 1개 이하로 둡니다.
- 세 과목 사이 소재 중복 금지(예: 드리프트는 mlops 전담, 어텐션은 dl 전담,
  RAG 검색 평가는 llm 전담).

## 출력

- `_workspace/content/assessments/mvp-subjects/deep-learning.json`
- `_workspace/content/assessments/mvp-subjects/llm-agent.json`
- `_workspace/content/assessments/mvp-subjects/mlops.json`
- 형식: `{"schema_version": "assessment.v1", "bank_slug": "mvp-{id}-v1", "items": [...]}`
- 저작 노트: 같은 디렉토리 `notes.md`(과목별 문항-장 매핑표 + 태그 목록 + 편차 기록).

**하위 디렉토리에 두는 이유**: `backend/scripts/seed.py`의
`discover_assessment_banks()`가 `assessments/*.json`을 **비재귀**로만 스캔합니다.
레슨이 없어 `binds_lesson`/`bound_section` 실존 게이트(G20)를 통과할 수 없으므로,
과거 `draft-parts/`와 같은 staging 패턴으로 시드 경로 밖에 둡니다.
레슨 저작 후 각 레슨 디렉토리 `assessment.json`으로 이관합니다.
