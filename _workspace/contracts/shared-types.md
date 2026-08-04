# 공유 타입 계약 (FE / Core API / Engine)

> **정본 = `frontend/src/lib/types.ts`** — 프로토타입이 "미래 API와 동일 shape"으로 설계된 seam.
> 백엔드 Pydantic 스키마와 engine 스키마는 이 파일의 인터페이스와 1:1 대응해야 한다.
> 케이스: snake_case. 아래는 대응표와 규칙 요약(전체 필드는 types.ts 참조).

## 대응표

| types.ts | 서비스 측 대응 | 비고 |
|---|---|---|
| `Curriculum/Track/Level/LessonRef` | backend `domains/curriculum/schemas.py` | GET /curriculum — DB(tracks/courses/lessons)에서 tree 재조립 |
| `Lesson/LessonMetadata` | backend | GET /lessons/{id} — manifest는 API 경로 기준으로 재작성 가능하나 MVP는 픽스처 값 유지 |
| `ConceptDoc/ConceptSection` | backend | lessons.concept JSONB 그대로 |
| `Notebook/NotebookCell/CodeCell/MarkdownCell` | backend | notebooks+cells+cell_variants에서 재조립(cells.position 순) |
| `CellVariant{full_solution,slots,block_split,distractors?,static_output,outputs?,reveal_on_complete,hints?}` | backend·engine 공용 | slots.answer 포함(MVP 계약 — 리댁션은 후속). `outputs?`는 additive typed output(2026-07-29, `contracts/notebook-cell-outputs.md` 정본) |
| `AppliedDoc` | backend | lessons.applied JSONB 그대로 |
| `NewsDocV2/NewsItemV2/NewsTldr` | backend | `news.v2` 주간 뉴스 직렬화(TL;DR 3~5개) |
| `PaperTrendResponse/PaperTrendItem/PaperPrimaryPublication/PaperAlternateLink` | backend `domains/papers/schemas.py` | GET /papers v2 — 수집 provenance와 표시 출판물을 분리한 발행 snapshot |
| `VerifyRequest{notebook_id,cell_id,framework,difficulty,placements[]}` | backend validate 요청 | notebook_id = lesson_id |
| `BlockVerifyResponse{cell_id,difficulty,framework,correct,slot_results[],outputs[],reveal_on_complete,meta}` | engine 응답 = backend 패스스루 | `meta={deterministic:true, llm_cost_usd:0}` 고정 |
| `SlotResult{slot_id,placed,correct}` | engine | whole-cell 모드 slot_id는 `cell#i` |
| `CellOutputItem` = `StreamOutput\|TableOutput\|ImageOutput\|ErrorOutput` | engine | correct일 때만 비어있지 않음. 구 `VerifyOutput{type,text}`는 `StreamOutput`/`ErrorOutput`으로 흡수(구조 동형). `chart` 폐기·`image` 신설 — `contracts/notebook-cell-outputs.md` §8 정본 |

## Tech 뉴스 공개 타입 (`news.v2`, F-NEWS-001)

```ts
type NewsTldr =
  | [string, string, string]
  | [string, string, string, string]
  | [string, string, string, string, string];

interface NewsItemV2 {
  id: string;
  week_start: string;
  rank: number;
  tags: string[];
  title: string;
  tldr: NewsTldr;
  source_name: string;
  original_url: string;
  source_published_at: string;
}
interface NewsDocV2 {
  schema_version: "news.v2";
  items: NewsItemV2[];
}
```

- `tldr`는 비어 있지 않은 자체 작성 핵심 포인트 3~5개다. 정확히 3개로 고정하지 않는다.
- 주차당 항목은 10개이고 rank는 1~10을 중복 없이 사용한다. 응답 정렬은 `week_start DESC, rank ASC`다.
- URL은 HTTPS 공식 원문 landing이며 본문·사진·도표는 공개 wire나 프론트 fixture에 저장하지 않는다.

## 판정 시맨틱 (engine이 포팅해야 할 정본: `frontend/src/lib/verify.ts` + `cell.ts`)

- `normalize(s)`: 연속 공백(개행 포함)→단일 공백, trim. 슬롯 판정은 normalize 후 완전 일치.
- `isWholeCell(variant)`: `slots.length==1 && slots[0].answer.trim()==full_solution.trim()`.
- `getPositions`: whole-cell이면 block_split.blocks 순서(키 `cell#{i}`), 아니면 slots(키 id).
- `correct = positions.length>0 && 모든 슬롯 correct`.
- `outputs`: correct일 때만 `resolveOutputs(variant, intentional_error)`
  (**갱신 2026-07-29 — `contracts/notebook-cell-outputs.md` §8 정본**):
  - `variant.outputs`가 비어있지 않으면 그대로 반환(typed output — 렌더 정본).
  - 아니면 `static_output`이 비었으면 `[]`, 아니면 `[{type: classifyOutput(...), text: static_output}]`.
- `classifyOutput` **(교정 2026-07-29 — 반환 `"stream" | "error"`)**:
  `intentional_error` → `error`; `"Traceback (most recent call last)"` 포함 → `error`;
  어떤 줄이 `^\s*[A-Za-z_][A-Za-z0-9_]*(Error|Exception|Warning): ` 매칭 → `error`; else `stream`.
  - 구 `"error"` **부분문자열** 매칭 폐기 — 정상 출력 38변형이 붉은 에러 프레임으로 오탐 렌더 중이었다
    (예: `relation max error: 0.000000`). 셋째 절에 **정당하게** 걸리는 9변형(출력이 진짜 예외인데
    `intentional_error=false`인 programming 트랙 3셀 × 3난이도)은 `error`로 남는다 — 정탐이며,
    해소는 규칙이 아니라 콘텐츠 플래그 정정 소관(`contracts/notebook-cell-outputs.md` §0·§11).
  - 구 `chart` 분기 폐기 — 저작 불가 타입이고, 유일한 효과가 placeholder 문장에 "출력 (차트)"
    라벨을 잘못 붙이는 것이었다(6변형). 진짜 그림은 `outputs[].type=="image"`로만 표현한다.
  - 구 파이프 `table` 판정 폐기 — 렌더가 어차피 `<pre>`라 라벨만 틀렸다(5변형). 진짜 표는
    구조화 `outputs[].type=="table"`로만.
- 팔레트(참고, FE 소관): 정답 블록 + medium만 distractors, `seededShuffle(hashString(...))`.

## 콘텐츠 정합 규칙 (engine 422 CONTENT_INVALID)

모드에 따라 분기한다(콘텐츠 스키마 §4·§8 규칙 6 — 실제 픽스처 기준으로 확정, 2026-07-02):
- **whole-cell 모드(hard)**: `" ".join(normalize(b) for b in blocks)` == `normalize(full_solution)`
- **slot 모드(easy/medium)**: `blocks == [slot.answer ...]`(정규화 비교) + 각 블록이 full_solution에 포함
- medium: `len(distractors) == len(block_split.blocks)` (2N 규칙의 N=N)
- easy/hard: distractors 부재(None 또는 빈 배열)

## 진도 shape (신규 — F-LEARN-001에서 types.ts에 추가)

```ts
interface ProgressDoc {
  completed_lessons: string[];                      // lesson_id[]
  cell_states: Record<string, {                     // key = "{lesson_id}::{cell_id}"
    framework: Framework; difficulty: Difficulty; correct_at: string;
  }>;
}
interface ProgressUpdate {
  lesson_id: string; cell_id: string;
  framework: Framework; difficulty: Difficulty; correct: true;
}
```

## 콘텐츠 인라인 편집 (신규 — F-CONTENT-001 슬라이스1, api-spec §7)

정본 = `frontend/src/lib/types.ts`. 백엔드 Pydantic은 1:1 대응. 전체 근거 = `decision-inline-editor.md`.

```ts
// PUT /lessons/{lesson_key}/concept 요청
interface ConceptEditRequest {
  concept: ConceptDoc;              // concept.v1 전체 문서(전체 교체 PUT)
  expected_updated_at?: string;     // 선택 — 낙관적 잠금(advisory). lesson.v1 metadata.updated_at / 직전 응답 updated_at
}
// 200 응답
interface ConceptEditResponse {
  lesson_id: string;
  status: LessonStatus;             // 편집으로 불변(draft|in_review 중 하나)
  content_version: number;          // 편집은 미증분 — 발행 시에만 ++
  updated_at: string;               // 다음 저장의 expected_updated_at 토큰
  concept: ConceptDoc;              // 저장된 문서 에코(서버 정규화 반영)
}
type LessonStatus = "draft" | "in_review" | "approved" | "published";
```

- **lesson.v1 metadata 확장**: `metadata.updated_at?: string` 추가(낙관적 잠금 기준 토큰). 선택 필드 — 콘솔/편집기만 사용, 학습자 렌더 무관.
- **편집 대상 텍스트 필드**(1차): flow `text.body_md`·`visual.body_md`·`code.explanation_md`·`formula.note`·`formula.plain`, 레거시 `body.body_md`, `summary.one_liner`·`summary.narrative.*_md`. 비대상(1차 잠금): `formula.katex`·`code.code`·`visual.viz`.

### 에러 코드 (인라인 편집)

| 코드 | HTTP | 조건 |
|---|---|---|
| `LESSON_NOT_FOUND` | 404 | 레슨 부재/비가시(미발행 열람 권한 필요) |
| `FORBIDDEN` | 403 | `content.edit` 미보유(learner) |
| `EDIT_FORBIDDEN_STATUS` | 409 | status ∈ {published, approved} (편집 가능 = draft, in_review) |
| `EDIT_CONFLICT` | 409 | expected_updated_at 불일치(다른 세션 선저장) — detail에 현재 updated_at |
| `CONCEPT_INVALID` | 422 | 서버 최소 구조 단언(api-spec §7.2) 위반 — detail에 위반 항목·섹션 id |
| `CONTENT_EXPORT_FAILED` | 500/507 | git 파일 dual-write 실패 → DB 트랜잭션 롤백(저장 원자성) |

### 왕복 무손실 규칙 (WYSIWYG ↔ markdown+KaTeX)

- **1차**: 볼드=`**..**`, 문단=`\n\n`, 강제 줄바꿈=`  \n`(렌더러 `<br>` — remark-breaks/gfm 필수). 수식`$..$`·코드스팬·링크·이미지·원시HTML = 원자 보호 토큰(문자 편집 불가·원본 복원). 안전 노드만이면 WYSIWYG, 아니면 원시 마크다운 소스 모드. 불변식: 미편집 필드 `serialize(parse(x))==x`, 위배 시 소스 모드(조용한 재작성 금지).
- **2차(계약만)**: `data-*` 제한 인라인 HTML — `<span data-color>`·`<span data-size>`·`<p data-align>`(값=design.md 토큰 enum), rehype-raw + 엄격 허용목록 sanitizer. 원시 hex/`style=` 반려. 1차 원자 토큰이 자동 보호(전방호환).

## 진단(diagnostics) 타입 (신규 — F-DIAG-001, api-spec §8)

정본 = `frontend/src/lib/types.ts`. 백엔드 Pydantic 스키마와 1:1 대응. **문항 리댁션 원칙**: 세션 시작 응답의 `DiagnosisItem.options`에는 `correct`·`explanation_md`가 절대 없다 — 해설은 `DiagnosisResult.review`에서만 노출. mock 모드(`DATA_SOURCE=mock`)는 정적 뱅크+로컬 채점으로 동일 shape를 생성한다.

```ts
type DiagnosticItemType =
  | "math_model_link"        // 수학-모델 연결
  | "code_reading"           // 코드 읽기
  | "data_eval_judgment"     // 데이터·평가 판단
  | "ai_code_verification"   // AI 코드 검증
  | "next_prompt_choice"     // 다음 프롬프트 선택
  | "pipeline_judgment";     // 실무 파이프라인 판단

interface DiagnosisItem {                       // 세션 시작 응답 문항(리댁션됨)
  id: string;                                   // diagnostic_items.id(UUID) — DiagnosisAnswer.item_id로 회신
  item_key: string;                             // assessment.v1 items[].id
  item_type: DiagnosticItemType;
  difficulty: Difficulty;                       // "easy" | "medium" | "hard" (기존 타입 재사용)
  stem_md: string;                              // markdown+KaTeX $..$
  stimulus: { code: string; language: string; intentional_error?: boolean } | null;
  options: { id: string; body_md: string }[];   // correct·explanation_md 미포함(리댁션)
}

interface DiagnosisSession {                    // POST /diagnostics/sessions → 201
  session_id: string;
  anon_token: string | null;                    // 비로그인만 1회 발급 — localStorage 보관, 이후 X-Diagnostic-Token 헤더
  items: DiagnosisItem[];                       // 출제 순서 고정(sessions.item_ids)
}

interface DiagnosisAnswer {                     // POST …/responses 요청 원소(전 문항 일괄)
  item_id: string;
  option_id: string;
}

interface DiagnosisAreaScore {                  // 6영역 고정(뱅크에 없는 유형은 total:0, pct:0)
  item_type: DiagnosticItemType;
  label: string;                                // 한글 영역명(서버 제공 — 프론트 하드코딩 금지)
  correct: number;
  total: number;
  pct: number;                                  // round(100*correct/total)
}

interface DiagnosisReviewItem {                 // 문항별 리뷰 — 해설 최초 노출 지점
  item_id: string;
  item_type: DiagnosticItemType;
  stem_md: string;
  correct: boolean;
  chosen_option: { id: string; body_md: string; explanation_md: string };  // 오답이면 "왜 아닌지"
  correct_option: { id: string; body_md: string };
  explanation_md: string;                       // 종합 해설
  gap_tag: string | null;                       // 오답 문항의 뱅크 gap_tag 문안(부재 시 concept_tags[0] 폴백), 정답이면 null
  recommended_lesson: { lesson_id: string; title: string } | null;  // 학습 가능한 레슨만(draft 스텁 제외 — 없으면 null)
}

interface DiagnosisResult {                     // GET …/result = POST …/responses 응답 = claim 응답
  readiness_pct: number;                        // round(100*정답/전체) 균등 가중(영역 가중치는 열린 결정 — 명세 §17)
  areas: DiagnosisAreaScore[];                  // 항상 6원소
  review: DiagnosisReviewItem[];
  recommended_start: { lesson_id: string; title: string; track: string; level: string } | null;
                                                // 오답 binds_lesson(폴백 concept_tags→key_concepts) 중 커리큘럼 순서 최선두.
                                                // 후보는 학습 가능한 레슨만(draft 스텁 제외).
                                                // 전부 정답이면 null — 프론트는 커리큘럼 첫 레슨 폴백
  claimed: boolean;                             // user 귀속 여부(가입 유도 UI 분기)
  completed_at: string;
}

type FunnelEventType =                          // POST /events — 명세 §9 퍼널 지표 8종
  | "diag_start" | "diag_complete" | "signup" | "recommended_chapter_start"
  | "roadmap_visit" | "chapter_complete" | "pro_cta_click" | "payment";
```

### F-DIAG-002 확장 (api-spec §8.7, 2026-08-04)

위 `DiagnosisSession`·`DiagnosisResult`는 아래 필드를 갖도록 확장됐다. **정본은 `frontend/src/lib/types.ts`** — 여기서는 변경점만 적는다.

- 신규 타입: `DiagnosisScope`(`"full" | 과목key`)·`DiagnosisLength`(15|30)·`DiagnosisSubjectKey`·`DiagnosisSubjectInfo`·`DiagnosisSubjectsResponse`·`DiagnosisSubjectScore`·`DiagnosisGroupScore`·`DiagnosisRoadmapStep`·`DiagnosisHistoryEntry`
- `DiagnosisSession` += `scope`·`scope_label`·`item_count`
- `DiagnosisResult` += `scope`·`scope_label`·`item_count`·`subjects`·`strengths`·`weaknesses`·`roadmap`·`locked`·`locked_fields`·`locked_counts`
- 신규 타입(2026-08-05 블록 배치): `RedactedBlockPlacement`(masked_solution·slots[{id,token,note}]·blocks·has_distractors)·`DiagnosisBlockReview`
- `DiagnosisItem` += `answer_format`·`block_placement`, `DiagnosisAnswer` += `slot_values`, `DiagnosisReviewItem` += `answer_format`·`block_review`
- `DiagnosisReviewItem`의 `correct_option`·`explanation_md`·`chosen_option.explanation_md`는 **optional**이 됐다 — 잠금(비귀속) 세션에서 오답 문항은 서버가 지우고 보낸다(§8.7.4). 프론트는 부재를 모자이크로 렌더한다.

### 에러 코드 (진단 — api-spec §8.5·§8.7.6 정본)

`BANK_NOT_FOUND`/`SESSION_NOT_FOUND`/`DIAG_POOL_EMPTY`(404 — 접근 불일치도 404 은닉) · `SESSION_ALREADY_COMPLETED`/`SESSION_NOT_COMPLETED`(409) · `ANSWERS_INVALID`/`DIAG_SCOPE_INVALID`/`DIAG_LENGTH_INVALID`(422) · `RATE_LIMITED`(429)

폐지(F-DIAG-002): ~~`DIAG_LIMIT_REACHED`(403)~~ · ~~`DIAG_ALREADY_CLAIMED`(409)~~ — 무료 1회 제한 해제, 계정당 다중 세션 허용.

## 관리 콘솔 진단 문항 타입 (F-CONTENT-001 검수 큐 슬라이스 — api-spec §8.6, 2026-07-13)

**관리자 뷰 전용** — `DiagnosisItem`(리댁션 스키마)과 별도 타입. options에 `correct`·`explanation_md`를 포함한다. RBAC = `content.edit`(instructor+).

```ts
type AssessmentItemStatus = "draft" | "in_review" | "approved" | "published";
                                                // content-pipeline 상태머신. 전이:
                                                // draft→in_review→approved→published,
                                                // 반려 in_review|approved→draft, 회수 published→draft

interface AdminDiagnosticItem {                 // GET /admin/diagnostics/items → { items: AdminDiagnosticItem[] }
  id: string;                                   // diagnostic_items.id(UUID)
  item_key: string;                             // assessment.v1 items[].id — PUT 경로 파라미터
  item_type: DiagnosticItemType;
  difficulty: Difficulty;
  status: AssessmentItemStatus;
  usage: string[];                              // ["diagnostic" | "lesson_quiz"]
  concept_tags: string[];
  gap_tag: string | null;
  binds_lesson: string | null;
  stem_md: string;
  stimulus: { code: string; language: string; intentional_error?: boolean } | null;
  answer_format: "single_choice" | "multi_choice" | "block_placement";
  options: { id: string; body_md: string; correct: boolean; explanation_md: string | null }[];
  explanation_md: string | null;                // 종합 해설
  content_version: number;
  updated_at: string;                           // ISO …Z
}

// PUT /admin/diagnostics/items/{item_key}/status
// 요청: { status: AssessmentItemStatus } → 200: { item_key: string; status: AssessmentItemStatus }
```

### 에러 코드 (관리 콘솔 진단 문항 — api-spec §8.6 정본)

`ITEM_NOT_FOUND`(404) · `INVALID_STATUS_TRANSITION`(409, detail `{from, to}`) · `CONTENT_EXPORT_FAILED`(507 — dual-write 쓰기 실패, DB 롤백)

## 셀 typed output 타입 (신규 — F-CONTENT-001 additive 슬라이스, 2026-07-29)

> **정본**: `_workspace/contracts/notebook-cell-outputs.md`. 아래는 대응표·요약이며 전체 규격·
> 검증 단언·재현성 규율은 그 문서를 본다.
> **하위호환 하드 요구**: `outputs`는 optional. 기존 저작분 1037 변형은 한 글자도 바뀌지 않는다.

```ts
export type OutputType = "stream" | "table" | "image" | "error";   // chart 폐기, image 신설
export type TableCellValue = string | number | boolean | null;

export interface StreamOutput { type: "stream"; text: string; }
export interface ErrorOutput  { type: "error"; text: string; ename?: string; evalue?: string; }

export interface TableOutput {
  type: "table";
  columns: string[];                 // 1개 이상
  rows: TableCellValue[][];          // 각 행 길이 == columns.length (직사각 — 게이트 V20)
  index?: string[];                  // 길이 == rows.length
  dtypes?: string[];                 // 길이 == columns.length
  caption?: string;
  truncated?: { rows_total: number; cols_total?: number };
}

export interface ImageOutput {
  type: "image";
  src: string;     // 레슨 outputs/ 기준 상대 경로 (.webp | .png)
  alt: string;     // 필수 — 빈 문자열 반려(접근성)
  width: number;   // 내재 픽셀 — <img width height>로 박스 예약(CLS 0)
  height: number;
  source: string;  // 재현 소스 "src/{cell_id}.py" — 커밋 필수
  caption?: string;
}

export type CellOutputItem = StreamOutput | TableOutput | ImageOutput | ErrorOutput;
```

`CellVariant` **additive 확장**(기존 필드 전부 불변, 키 순서는 `static_output` 직후):

```ts
export interface CellVariant {
  full_solution: string;
  slots: Slot[];
  block_split: BlockSplit;
  distractors?: string[];
  static_output: string;             // 불변 — 항상 필수(평문 표현·폴백·alt 소스·P-Gate 골든 기준)
  outputs?: CellOutputItem[];        // [additive] 존재하면 렌더 정본, 부재면 static_output 폴백
  reveal_on_complete: boolean;
  hints?: string[];
}
```

`BlockVerifyResponse.outputs`의 원소 타입이 `VerifyOutput{type,text}` → `CellOutputItem`으로
**확대**된다. `stream`/`error` 원소는 `{type,text}` 그대로라 기존 소비자가 깨지지 않는다.

### 자산 경로 해석 (문서에 base URL을 싣지 않는다)

`ImageOutput.src`/`source`는 레슨 `outputs/` 기준 상대 경로다. base는 `lessonId`에서 파생한다 —
`Notebook` 문서에 필드를 더하면 시드 왕복 `deep_diff == 0`이 깨지기 때문이다(`VizBundle.assetBaseUrl`이
필드인 것은 viz가 조립된 번들이고 노트북은 원본 문서라서 생기는 차이).

```ts
outputsBase("ml.problem-design") === "/content/ml/problem-design/outputs"
```

MVP는 mock/api 모드 모두 Next `public/`에서 서빙한다(`scripts/sync-viz-assets.py`가 `outputs/`를
복사, `src/*.py` 제외). 백엔드 `GET /lessons/{key}/outputs/{path}`는 P-Gate 유예 — 이미지는 git
커밋 자산이고 `outputs`는 편집기 **잠금 필드**라 DB 경유 이유가 없다.

### 잠금 필드 (인라인 편집)

`_LOCKED_VARIANT_FIELDS`에 **`outputs` 추가 필수**. 빠뜨리면 인라인 편집기가 이미지 경로·표
데이터를 무가드로 덮어쓸 수 있다.
## Paper 경향 (`paper-trends.v2`, F-PAPER-001)

정본 케이스는 snake_case다. 프론트 `src/lib/types.ts`와 백엔드 Pydantic을 아래와 1:1로 둔다.

```ts
type PaperPeriod = "week" | "month" | "year";
type PaperSourceProvider = "arxiv" | "openalex" | "crossref" | "publisher" | "manual" | "other";
type PaperPublicationType = "journal" | "conference" | "preprint" | "other";
type PaperReviewStatus = "peer_reviewed" | "preprint" | "unknown";
type PaperAccessStatus = "free" | "open_access" | "subscription" | "unknown";
type PaperLinkKind = "arxiv" | "publisher" | "repository" | "openalex" | "crossref" | "other";

interface PaperIdentifiers {
  doi: string | null;               // lowercase, doi:/https://doi.org prefix 제거
  openalex_id: string | null;       // W123...
  arxiv_id: string | null;          // arXiv: prefix와 vN suffix 제거
}

// DOI/OpenAlex/arXiv가 모두 null일 수 있다. 이 경우 primary_publication.landing_url은
// CVF/PMLR/ACL Anthology 같은 공식 publisher proceedings landing이어야 하며,
// metadata_source는 publisher/manual 계열로 둔다.

interface PaperPrimaryPublication {
  publication_type: PaperPublicationType;
  review_status: PaperReviewStatus;
  venue: string | null;
  publisher: string | null;
  publication_date: string | null;  // YYYY-MM-DD; 최초 공개일과 별개
  doi: string | null;               // 값이 있으면 identifiers.doi와 동일
  landing_url: string;              // 공식 landing > 검증 DOI resolver > arXiv
  landing_url_kind: "official" | "doi_resolver" | "arxiv";
  access_status: PaperAccessStatus;
  license_code: string | null;
  license_url: string | null;
  license_checked_at: string | null;
  metadata_source: PaperSourceProvider;
  metadata_checked_at: string;
  review_evidence_url: string | null;
}

interface PaperAlternateLink {
  kind: PaperLinkKind;
  label: string;
  url: string;
  access_status: PaperAccessStatus;
  license_code: string | null;
  license_url: string | null;
  license_checked_at: string | null;
}

/** DB/수집 worker 내부 provenance. 공개 PaperTrendItem에 직렬화하지 않는다. */
interface PaperIngestionRecord {
  provider: PaperSourceProvider;
  external_id: string;
  source_url: string;
  candidate_state: "discovered" | "matched" | "merged" | "rejected" | "identity_conflict";
  paper_id: string | null;
  fetched_at: string;
}

interface PaperRankingBasis {
  citation_count: number;           // 해당 순위 버전 생성 시점 snapshot
  metrics_source: "openalex" | "crossref" | "arxiv" | "manual";
  citation_checked_at: string;
  venue_tier: string;               // 예: A*, A, unranked
  venue_score: number;              // 0..100
  influence_score: number;          // 0..100
  editorial_score: number;          // 0..100
  total_score: number;              // 0..100; policy_version 공식 결과
  policy_version: string;
  rationale: string;
}

interface PaperTrendItem {
  id: string;                       // 불변 papers.paper_key; source/display 의미 없음
  title: string;                    // 원문 제목
  title_ko: string;                 // 자체 작성 한글 제목
  authors: string[];
  paper_published_at: string;       // YYYY-MM-DD, 최초 공개일/주간 귀속 기준
  identifiers: PaperIdentifiers;
  primary_publication: PaperPrimaryPublication;
  alternate_links: PaperAlternateLink[];
  issue_key: string;                // YYYY-Www
  weekly_rank: 1 | 2 | 3 | 4 | 5;
  weekly_rationale: string;
  period_rank: number | null;       // month/year만 값 존재
  ranking_basis: PaperRankingBasis | null;
  tldr: [string, string, string, string]; // 문제·접근·결과·의미 순서의 자체 한국어 요약
  related_lesson: string | null;
}

interface PaperTrendResponse {
  schema_version: "paper-trends.v2";
  content_status: "draft" | "in_review" | "approved" | "published";
  period: PaperPeriod;
  period_key: string;               // 2026-W01 | 2026-01 | 2026
  range: { start: string; end: string };
  ranking_version: number | null;   // week=null
  ranking_as_of: string | null;     // week=null, YYYY-MM-DD
  items: PaperTrendItem[];
  total: number;
  page: number;
  page_size: number;
  updated_at: string;
}
```

### 불변식

- `period=week`: `items.length===5`, `page===1`, `page_size===5`, `weekly_rank`가 정확히 1..5,
  `period_rank/ranking_basis/ranking_version/ranking_as_of`는 null이다.
- 프로덕션 기본값의 공개 Core API `content_status`는 항상 `published`다. 로컬 mock 또는 명시적
  `SSENBAI_PAPER_INCLUDE_IN_REVIEW=true` 개발 API가 비발행 문서를 미리 볼 때는 원본 상태를 보존하고
  UI가 검수 전 미리보기임을 명시한다.
- `period=month|year`: 모든 item의 `paper_published_at`이 `range` 안에 있고 `period_rank`는 양의 정수,
  `ranking_basis`는 null이 아니다. 정렬은 `period_rank ASC`다.
- `title_ko`와 `tldr`는 자체 작성 한국어이며 빈 문자열을 허용하지 않는다. `tldr.length===4`이고
  위치 의미는 `[문제·배경, 핵심 접근, 실험·결과, 의미·활용]`으로 고정한다. 원문 abstract는 공개 wire에 포함하지 않는다.
- `identifiers`의 DOI/OpenAlex/arXiv 중 하나 이상은 non-null이다. exact hard-ID만 자동 병합하고 fuzzy
  title/author/year match는 review 후보만 만든다. 충돌은 `identity_conflict`로 격리한다.
- `primary_publication`은 정확히 하나이며 수집 `PaperIngestionRecord`와 별개다. `peer_reviewed`이면
  `publication_type`이 journal/conference이고 `review_evidence_url`이 필수다. `preprint`이면
  `publication_type/review_status`가 모두 preprint이고 `landing_url_kind=arxiv`다.
- DOI가 있으면 `primary_publication.doi === identifiers.doi`다. `landing_url`과 모든 alternate URL은 HTTPS
  landing이며 PDF 직접 링크를 금지한다. OpenAlex/Crossref metadata URL은 대표 landing이 될 수 없다.
- peer-reviewed 대표 출판물에 `identifiers.arxiv_id`가 있으면 `alternate_links`에 같은 arXiv landing을
  `kind=arxiv, access_status=free`로 반드시 제공한다. 대표 URL과 alternate URL은 중복할 수 없다.
- `access_status=free`는 무료 접근 신호일 뿐 재배포 권리가 아니다. 라이선스 미확인 시 세 license 필드는
  모두 null이고, code/url이 있으면 `license_checked_at`이 필수다.
- UI badge는 publication type(`Journal|Conference|Preprint|Other`)과 review status
  (`Peer-reviewed|Preprint|Review status unverified`)를 함께 사용하되 preprint 중복 라벨은 하나로 합친다.
- 월간·연간 `ranking_basis`는 순위 생성 시점의 immutable snapshot이다. 이후 citation 수집이 바뀌어도
  과거 응답 버전을 소급 변경하지 않는다.
- `weekly_rank`, `period_rank`, `ranking_basis`는 편집·버전 재현용 내부 호환 필드다. 학습자 UI는
  숫자 순번·순위·점수 배지를 노출하지 않고 선정 목록과 선정 맥락만 제공한다.
- 리스트 envelope를 벗어난 순수 배열 응답은 금지한다. `total/page/page_size`는 DB 조회 결과와 일치해야 한다.
- 공개 응답의 `updated_at`은 source 문서 `review.published_at`의 발행 시각이며 DB import 실행 시각이 아니다.
