# 결정: 섹션 점검 문제(F-QUIZ-001) 계약

확정 2026-08-03(사용자 지시). `assessment.v1`(content-schema §10)을 **확장 없이 재사용**하되
enum 2개를 넓히고 `bound_section`을 저장 계층까지 관통시킨다.

## 1. 사용자 확정 사양

- 수학 for 인공지능 11장 67개 섹션. 섹션당 2~5문항(분량 기준 저자 판단).
- 개념 이해 문항 + "이 수학이 AI와 어떻게 연결되는가" 문항. **지엽적 문항 금지.**
- 채점: 문항마다 **즉시 정답 공개** 후 다음 문항(전체 제출형 아님).
- 해설: 정답 근거 + **고른 오답이 왜 틀렸는지**.
- 검수 통과분만 DB 저장 → 화면 노출.
- UI: 섹션 하단 "문제 풀기" 버튼 → 모달. 1/N 진행, 보기 A~D, 힌트, 다음. X → "포기하시겠습니까?" 확인.
- admin 콘솔에서 제작 문항 열람.

## 2. 계약 변경 3건

### 2-1. `item_type`에 `concept_check` 추가

기존 6종은 전부 AI 엔지니어링 **판단형**(코드 읽기·프롬프트 선택·파이프라인 판단)이라
"이 개념을 이해했는가"를 담을 그릇이 없다. 수학 트랙 점검 문제의 절반이 여기 해당한다.

- `concept_check` — 개념 이해 확인(정의·성질·계산 규칙의 의미).
- AI 연결 문항은 기존 `math_model_link`를 그대로 쓴다(원래 그 용도다).

영향: `docs/content-schema.md` §10 · DB check constraint · seed enum · 프론트 타입/칩.

### 2-2. `answer_format`에 `true_false` 추가

OX를 `single_choice`의 2선택지로 위장하면 UI가 O/X 2버튼인지 일반 보기인지 구분할 근거가
없다(선택지 문안을 문자열 매칭하는 건 계약이 아니다). 형식을 명시한다.

- `true_false` — `options`는 정확히 2개, `id`는 `"o"`(참)·`"x"`(거짓) 고정.
- 검증은 `single_choice`와 동일: `correct:true` 정확히 1개, 오답에 `explanation_md` 필수.

### 2-3. `bound_section` 저장 계층 관통

스키마에는 이미 있으나 `diagnostic_items` 테이블·seed 적재에 빠져 있어 섹션 바인딩이
DB까지 도달하지 못한다. 컬럼을 추가하고 게이트를 건다.

## 3. 저작 데이터 계약 (ssenbai-content 입력)

- **위치**: `_workspace/content/{track}/{slug}/assessment.json` (content-schema §10의 "레슨 퀴즈" 위치).
  진단 뱅크(`_workspace/content/assessments/*.json`)와 별개 경로이며 seed가 **둘 다** 스캔한다.
- **형식**: `{"schema_version": "assessment.v1", "items": [...]}`.
- **필수 필드**(레슨 퀴즈): `id`(전역 유일) · `usage: ["lesson_quiz"]` · `item_type` · `difficulty` ·
  `concept_tags`(1개+) · `binds_lesson`(= `{track}.{slug}`) · `bound_section` · `stem_md` ·
  `answer_format` · `options` · `explanation_md` · `status`.
- **선택**: `hint_md`(모달의 "힌트" 접기 — 부재 시 힌트 버튼을 렌더하지 않는다) ·
  `viz_ref`(문항 전용 시각자료 — 해당 레슨 `visualizations/index.json`의 `items[].id`).

> **[개정 2026-08-04 — 시각자료 사용 중단]** 문항은 **그림을 참조하지 않고 상황을 텍스트로 준다.**
> 처음에는 절의 기존 시각자료를 `viz_ref`로 재사용했으나, 그 자산은 **본문 설명용으로 만들어진 것**이라
> 문항이 요구하는 상황과 어긋났다(사용자 판단 2026-08-04). "그림에서 …", "**[상태]** 상태에서 …" 같은
> 문면도 함께 걷어내고, 좌표·수치·조건을 문두에 직접 적어 문항만으로 상황이 성립하게 한다.
> 필드와 렌더 경로(`SectionQuizModal`·검수 콘솔)는 남겨 둔다 — 나중에 **문항 전용으로 저작한** 그림이
> 생기면 그때 쓴다. 기존 본문 자산을 다시 끌어다 쓰는 용도로는 쓰지 않는다.
- **id 관례**: `quiz-{track}-{chapter-slug}-{section-no}-{nnn}`
  (예: `quiz-math-advanced-linalg-dimreduction-5-001`).
- **status**: 저작 직후 `draft`. 검수 통과 시 `approved` → 발행 시 `published`.
  **`published`만 학습자 화면에 나간다**(§5 API).

### 게이트(seed에서 강제, 위반 시 시드 중단)

기존 17~19에 더해:

- G20. `usage`에 `lesson_quiz`가 있으면 `bound_section` 필수이고,
  `binds_lesson` 레슨의 `concept.json` `sections[].id`에 실재해야 한다.
- G21. `true_false`는 `options` 정확히 2개, id가 `o`/`x`.
- G22. `viz_ref`가 있으면 해당 레슨 `visualizations/index.json`의 `items[].id`에 실재.

## 4. DB (data 레이어)

마이그레이션 `0022_lesson_quiz_binding`:

- `diagnostic_items.bound_section VARCHAR(120) NULL` 추가.
- `ck_diagnostic_items_item_type`에 `concept_check` 추가.
- `ck_diagnostic_items_answer_format`에 `true_false` 추가.
- `ck_diagnostic_items_lesson_quiz_binding` 신설 —
  `NOT (usage @> '["lesson_quiz"]'::jsonb) OR bound_section IS NOT NULL`.
- `ix_diagnostic_items_lesson_section` on `(binds_lesson, bound_section)` — 섹션 조회 경로.
- `hint_md TEXT NULL` · `viz_ref VARCHAR(120) NULL` 추가.

## 5. API (backend 레이어)

### `GET /lessons/{lesson_id}/quiz` — 학습자용

- 응답: `{"schema_version": "lesson-quiz.v1", "sections": {"{section_id}": [item, ...]}}`
- **`status = published` + `usage`에 `lesson_quiz` 포함**만 반환. 정렬은 `item_key` 오름차순.
- 항목에 **`correct`와 모든 `explanation_md`를 포함**한다. 채점이 결정론이고 즉시 공개가
  사양이므로 클라이언트가 그대로 판정한다(제출 왕복 없음). 시험이 아니라 학습 점검이라
  정답 노출은 위협 모델 밖이다 — 이 판단을 뒤집으려면 서버 채점 엔드포인트가 필요하다.
- 인증: 레슨 조회와 동일(공개 GET).

### `GET /admin/diagnostics/items` — 확장

- 응답 항목에 `bound_section`·`hint_md`·`viz_ref` 추가.
- 쿼리 필터 `usage`(diagnostic|lesson_quiz)·`binds_lesson` 추가.
- 상태 전이 API는 그대로 재사용 — **레슨 퀴즈 검수도 같은 큐에서 한다**(별도 화면 없음).

## 6. 프론트 (frontend 레이어)

- `SectionView` 하단: 해당 섹션 문항이 1개 이상이면 "문제 풀기" 버튼.
- `SectionQuizModal`: 1/N 진행 · 보기 A~D(또는 O/X) · 선택 즉시 정오 표시 + 해설 ·
  힌트 접기(`hint_md` 있을 때만) · 다음 · X → 포기 확인 다이얼로그.
- 피드백(만족/불만족) 버튼 없음.
- admin `DiagItemsPanel`: usage 필터 + `bound_section` 열.

## 7. 이 계약이 뒤집히는 조건

- 정답을 클라이언트로 내리는 게 문제가 되면(예: 점수가 성적에 반영) §5의 판단을 되돌리고
  `POST /lessons/{id}/quiz/responses` 서버 채점으로 바꾼다. 그 전까지는 왕복이 순손실이다.
