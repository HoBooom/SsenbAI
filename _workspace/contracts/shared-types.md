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
