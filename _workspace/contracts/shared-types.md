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
| `CellVariant{full_solution,slots,block_split,distractors?,static_output,reveal_on_complete,hints?}` | backend·engine 공용 | slots.answer 포함(MVP 계약 — 리댁션은 후속) |
| `AppliedDoc` | backend | lessons.applied JSONB 그대로 |
| `NewsDoc/NewsItem` | backend | news_items 직렬화 |
| `VerifyRequest{notebook_id,cell_id,framework,difficulty,placements[]}` | backend validate 요청 | notebook_id = lesson_id |
| `BlockVerifyResponse{cell_id,difficulty,framework,correct,slot_results[],outputs[],reveal_on_complete,meta}` | engine 응답 = backend 패스스루 | `meta={deterministic:true, llm_cost_usd:0}` 고정 |
| `SlotResult{slot_id,placed,correct}` | engine | whole-cell 모드 slot_id는 `cell#i` |
| `VerifyOutput{type: stream\|table\|chart\|error, text}` | engine | correct일 때만 1건 |

## 판정 시맨틱 (engine이 포팅해야 할 정본: `frontend/src/lib/verify.ts` + `cell.ts`)

- `normalize(s)`: 연속 공백(개행 포함)→단일 공백, trim. 슬롯 판정은 normalize 후 완전 일치.
- `isWholeCell(variant)`: `slots.length==1 && slots[0].answer.trim()==full_solution.trim()`.
- `getPositions`: whole-cell이면 block_split.blocks 순서(키 `cell#{i}`), 아니면 slots(키 id).
- `correct = positions.length>0 && 모든 슬롯 correct`.
- `outputs`: correct일 때만 `[{type: classifyOutput(static_output, intentional_error), text: static_output}]`.
- `classifyOutput`: intentional_error→`error`; lower에 "traceback"|"error"→`error`;
  "[matplotlib figure]"|"chart"|"곡선"→`chart`; 비어있지 않은 줄 2+개가 전부 `|` 포함→`table`; else `stream`.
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
