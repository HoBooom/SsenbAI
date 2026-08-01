---
name: ssenbai-refine
description: "Orchestrator that raises already-authored SsenbAI lesson content through an [improver] ↔ [critic] loop, section by section, repeating rounds until PASS. Covers 분량 압축 (10–15 min/section), 접기 도입, visual improvements, notebook-cell improvements. MUST use for: 기존 레슨 개선, 품질 끌어올리기, 2차 개선, 분량 조정, 접기 활용, 챕터 개선, and follow-ups (다시 개선, 재실행, 특정 절만 다시, 검증 반려분 수정). First-time authoring is ssenbai-content; platform features are ssenbai-dev."
---

# SsenbAI Content Refinement Orchestrator

Raises lessons that already passed authoring + review via a **per-section improve↔verify loop**. All tracks.

## Execution mode: subagents + leader relay

The two agents **never talk directly** — the leader relays, because (1) a critic speaking to the improver drifts into fix prescriptions, breaking the "causality only" discipline; (2) the leader owns out-of-scope decisions (practice-cell edits, section boundaries, licenses, standard-interpretation conflicts, accepting volume shortfalls); (3) the leader watches cross-section consistency (downstream citations, color conventions, terminology) invisible inside one section.

| Member | Type | Skills |
|---|---|---|
| Improver | `curriculum-author` | `content-refinement` + `curriculum-authoring` (+track refs) |
| Critic | `refinement-critic` | `content-refinement` + `references/critique-protocol.md` |

Every Agent call passes `model: "opus"`.

## Phase 0: Context

1. `_workspace/refine/{lesson}/BRIEF.md` exists → follow-up run; absent → initial run.
2. Read lesson state: `concept.json`, `notebook.json` (if any), `visualizations/index.json`, and `notes.md` review history (the "do not revert" lists live there).
3. Branch: initial → Phase 1 · partial rerun → resume only that section, inheriting accumulated brief rules · new goal → add rules to the brief and re-walk all sections.

## Phase 1: Baseline + brief + staging

1. **Measure**: `min = main chars/600 + visuals×1.0 + cells×2.5` per section (collapse chars counted separately).
2. **Write the brief** — `_workspace/refine/{lesson}/BRIEF.md`, the single doc both agents share. Must contain: target learner · this round's user-confirmed goal · volume budget/formula · section list with what each establishes/hands downstream · fixed conventions (color grammar, terms, shared fixtures) · defect-type self-check list · unresolved cross-section items. **The brief is a living document** — add each round's newly learned rules; that's what kept later sections from repeating earlier accidents.
3. **Stage**: split each section to `_workspace/refine/{lesson}/sections/{NN}-{id}.json` (+ a read-only `.baseline.json` copy). Concurrent edits to `concept.json` collide — **merging is leader-only**.

## Phase 2: Per-section loop (sequential — earlier confirmed sections are later sections' premises)

```
[leader] improve briefing → [improver] edits → self-report to leader
   ├─ out-of-scope requests → leader decides
   └→ [critic] diff vs confirmed → 10 defect types → verdict
 FAIL → leader relays findings verbatim (no summarizing, no fixes) → next improve round
 PASS → leader merges + gates → next section
```

Improve briefing must include: brief path + clauses to watch this round · staging file path · what previous confirmed sections established/handed over (no re-lecturing) · the notes.md "do not revert" list verbatim · forbidden actions (other sections' files, `concept.json`, `notebook.json`, `id`/`title` changes).

Verify briefing must include: improved path + previous confirmed path (control) · the author's self-report **in full, labeled as claims not facts** · items to specifically check · instruction to judge every self-flagged item · if a prior round exists, "write the resolution table first."

When relaying FAIL, pass findings unchanged; the leader adds only: interpretation calls on ambiguous standards, out-of-scope authorizations, or corrections when the critic itself is wrong (with evidence, told to both sides).

## Phase 3: Merge + gates (leader only, per PASS)

1. Staging → `concept.json` merge (keep original section `id`·`title`·`binds_cells`).
2. `backend/.venv/bin/python` `validate_concept`/`validate_notebook` → 0 violations; `python3 tools/viz/mathcheck.py <visualizations>` → exit 0.
3. Shared-index invariants: `index.json` type distribution + item count match expectations.
4. Mirror sync + reseed happen **once, after the whole chapter**.

## Phase 4: Chapter close

1. All sections gated + final before/after volume table.
2. `python3 scripts/sync-viz-assets.py` → frontend mirror → backend reseed (`cd backend && .venv/bin/python scripts/seed.py`) — screens don't update without this.
3. Verify via API (roundtrip deep-diff=0, block counts/bindings).
4. Sweep cross-section leftovers: term conflicts, color-convention mismatches, downstream debts.
5. Append the refinement record to `notes.md`.
6. **Ask the user before committing.** `_workspace/content/**` is mostly uncommitted — recommend a recovery point before long runs (`git checkout` accidents are unrecoverable).

## Phase 5: Harness evolution

Add each round's new rules to the brief; promote recurring ones into `content-refinement`. Ask the user: "루프 구조나 규율에서 바꾸고 싶은 점이 있나요?"

## Error handling

| Situation | Strategy |
|---|---|
| Improver misses target (volume etc.) | Demand arithmetic/levers/costs; have the critic independently reproduce the claim. Accept structural necessity and record it |
| 3+ consecutive FAILs | Re-anchor the verdict to "only what actually breaks learning"; demote residue to 남은 관찰 |
| Critic is wrong | Leader corrects with evidence, informs both sides |
| Agent dies mid-run | Staging files are checkpoints; resume from them |
| Suspected shared-file revert | Stop immediately; count invariants; restore against the frontend mirror or other known-good copy |
| Out-of-scope edit request | Leader verifies the rationale, grants narrowly; cell edits get re-checked against earlier confirmed sections |

## Test scenarios

Normal: "3장 분량 줄여줘, 접기 활용" → Phase 0 (no brief → initial) → measure/brief/stage → §2 loop (FAIL on lost downstream citation → relay → PASS) → merge/gates → … → chapter close with final table.
Error: improver builds an anchor gate and reports "it works" → critic feeds a previously rejected version, gets exit 0 → leader splits manuscript (0 defects) from tool (1 defect), orders tool fix + 3 regression cases → re-verify shows rejected version exits 1 → PASS.
