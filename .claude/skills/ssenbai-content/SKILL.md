---
name: ssenbai-content
description: "Orchestrator for the SsenbAI learning-content authoring team. [MVP] Authors and validates lessons/courses as block-placement fill-in cells + static expected output (static_output), delivering human-review-ready content. Golden output generation/verification is [future — AI compiler]. MUST use for: 레슨 추가·작성, 콘텐츠 업데이트, 커리큘럼 확장, 난이도 보완, applying new papers/news, and follow-ups that WRITE or REWRITE content (부분 재저작, 다시 저작, 검수 반려분 보완). Raising already-reviewed lessons via 분량 압축/접기/구조 개선 is ssenbai-refine. Implementing CMS/state machine/APIs in code is ssenbai-dev."
---

# SsenbAI Content Orchestrator

Runs authoring → structure/block-consistency validation → pre-review as an agent team, producing human-review-ready content (`content-pipeline` MVP gates; publication happens after human approval). Data-format canon: `docs/content-schema.md`. Practice = block-placement (Parsons); verification = deterministic slot matching (zero LLM/golden).

## Execution mode: agent team (generate-verify pattern)

`curriculum-author` (authoring) ↔ `content-reviewer` (block consistency, graduation-readiness, static_output quality, educational pre-review) in a SendMessage feedback loop. `ai-compiler-engineer` (golden generation) joins only in the [future — AI compiler] phase. All members `model: "opus"`.

## Phase 0: Context (follow-up support)

1. Check `_workspace/content/`.
2. Absent → initial authoring (Phase 1). Present + partial-fix/rejection-handling request → **partial re-authoring**: touch only the named lesson/variant/cells (never wholesale rewrites); include prior artifacts + review notes in member prompts. Present + new topic → new lesson directory, preserve existing.

## Phase 1: Scope

Identify topic/track/level/difficulty range; ask the user if ambiguous. Record the request under `_workspace/content/00_input/`.

## Phase 2: Team

```
TeamCreate("ssenbai-content", members: [
  { name: "curriculum-author", agent_type: "curriculum-author", model: "opus",
    prompt: "Author the requested lesson per the curriculum-authoring skill. Concept body =
    single body.flow ([visual→explanation] blocks). Visuals = self-contained
    visualizations/{viz_id}.html (mathcheck exit 0 when numbers appear). Practice cells =
    implementation arrays per subject (READ the subject guide in
    curriculum-authoring/references/subjects/ first): full_solution·slots·block_split·
    distractors(medium only)·static_output·reveal_on_complete, error cells where valuable,
    practice 3 variants / scratch 2. Request review from content-reviewer when a draft is done." },
  { name: "content-reviewer", agent_type: "content-reviewer", model: "opus",
    prompt: "Pre-review with content-pipeline MVP gates: block consistency
    (full_solution↔block_split, distractors medium-only 2N, static_output presence, 2-axis
    difficulty rules), graduation-readiness, educational quality. Reject defects to the author
    with cell/variant:item + direction; report passing lessons as human-review-ready." }
])
```

Tasks via TaskCreate with dependencies: [author] lesson authoring → [reviewer] pre-review (depends_on). Visual assets are one `.html` file each (source == artifact; the pipeline auto-checks self-containment, tokens, mathcheck).

## Phase 3: Author → validate → pre-review (self-coordinating loop)

1. Author writes to `_workspace/content/{track}/{slug}/`.
2. Reviewer checks schema + block consistency; failures bounce straight back (never onto the human queue).
3. Reviewer pre-reviews educational quality (misconceptions, difficulty appropriateness, concept↔practice alignment, distractor discrimination, error-cell value, static_output realism) and writes review notes.

Communication: author→reviewer review requests (stating variant/decomposition intent); reviewer→author rejections as `cell/variant:item + direction`; blocked or scope questions go to the leader. Leader caps rework loops at 2–3 rounds and reassigns idle members.

Artifacts: author → `_workspace/content/{track}/{slug}/`; reviewer → `_workspace/content/qa/review-{lesson}.md`.

## Phase 4: Review-ready delivery

Confirm all lessons pass validation + pre-review (TaskGet). Package per-lesson content + static_output + review notes for the human review queue (`review_tasks`). Report to the user: scope, validation results, and **items requiring human review** (100% human sign-off before publication — publication is handled by content-pipeline/system after approval).

## Phase 5: Cleanup

End members, TeamDelete, keep `_workspace/content/` (review/re-author tracking). Ask for harness feedback.

## Error handling

| Situation | Strategy |
|---|---|
| Block-consistency failure (full_solution↔block_split etc.) | reviewer rejects → author fixes → re-validate (max 2–3) |
| Distractor misplacement (easy/hard has them; medium ≠ 2N) | reject → medium-only, N wrong per N right |
| Unrealistic static_output | reject → adjust to dataset-realistic ceilings |
| Ambiguous educational judgment | don't delete — flag "human judgment needed" on the queue |
| Member failure/stall | leader detects → restart or reassign |
| [future] golden non-determinism | ai-compiler checks normalize/seed |

## Test scenarios

Normal: "CIFAR-10 CNN 분류 레슨 추가해줘" → scope CV/L3 → author (concept flow + block cells) → reviewer (consistency + ~80%-realistic static_output + educational review) → review-ready package + "human review required" notice.
Error: medium cell missing distractors / full_solution↔block_split mismatch → reviewer rejects → author fixes decomposition/distractors → passes; report records "1 rejection, fixed."
