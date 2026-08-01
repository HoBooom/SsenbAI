---
name: content-refinement
description: "Standard for the improve↔verify loop that raises already-authored, already-human-reviewed SsenbAI lesson content. Defines volume budget (avg 10–15 min/section), collapse usage, downstream-citation anchor protection, shared-file accident prevention, and regression-test direction. All tracks (math/programming/ml/nlp/cv). MUST load for: improving existing lessons, 분량 압축, 접기 도입, 품질 끌어올리기, 2차 개선, verification-rejection fixes, refactors of published content. First-time lesson authoring is curriculum-authoring, not this skill."
---

# Content Refinement Standard

For reworking content that already passed authoring + review. New authoring risks *omission*; refinement risks **reverting what was already right**. Every rule below came from a real rejection or accident.

## Roles

| Role | Agent | Reads |
|---|---|---|
| Improver — edits the manuscript | `curriculum-author` | this doc |
| Critic — states only why something falls short | `refinement-critic` | this doc + `references/critique-protocol.md` |

They never talk directly; the leader relays and decides out-of-scope issues (practice cells, section boundaries, licenses, standard-interpretation conflicts).

## 1. First principle — don't bulldoze

A reviewed manuscript has its pass reasons baked in sentence by sentence. Sentences added to satisfy review look short and incidental — deleting them for volume resurrects the original rejection. Before working:

1. Read this section's review history in `notes.md`.
2. Extract the "do not revert" list.
3. Pin those sentences as a `REVIEW_FIXES` list enforced by build asserts (§4).

## 2. Volume budget — one section ≈ 10–15 min average

```
minutes = main-flow chars / 600 + visuals × 1.0 + practice cells × 2.5
```

- Collapse-internal chars are excluded from main flow but counted separately and reported.
- Target: main flow 3,000–5,000 chars · 3–5 visuals · 2 cells ≈ 10–15 min.
- **Check fixed costs first** — 6 visuals + 2 cells is already 11 min; no amount of prose-cutting reaches the band. Then re-examine visual placement (§3).
- Falling short of the band is reportable, not punishable. A "can't cut further" claim needs: fixed-cost arithmetic, remaining-prose breakdown, available levers with the price of each, and whether that price breaks protected items (§1·§4).

## 3. Trimming — delete first, then collapse

Collapse used as a trash can just relocates volume. Order:

1. **Delete**: repeated points, restating what an earlier section established, conclusion-repeating wrap-ups, prose duplicating what an asset already says on screen. *Verify the asset actually says it by opening the asset* — "it has a note so it probably overlaps" caused a real learning loss.
2. **Collapse**: second/third examples of one thesis, derivations, edge cases, "why this exact value" arithmetic, practice tips, term history, recap tables.
3. **Re-examine visual placement**: each viz costs 1.0 min. If you can't answer "what does the learner decide after seeing this," unplacing is legitimate (keep the index entry). After unplacing, remove every sentence citing that screen's values — grep to 0.

Collapse hard rules (`docs/content-schema.md` §3.2 is canonical): never collapse the section's thesis or core concepts; a reader opening zero collapses must still reach the learning goal (run this "collapsed read-through" and report it). No block outside a collapse may depend on collapsed content — this holds **across section boundaries** too. Depth 1 only. Title must preview contents ("더 보기"-style empty labels rejected).

## 4. Downstream-citation protection — a contract, not detection

Sections cite each other. Deleting a sentence upstream breaks an argument three sections later. **Automatic detection fails**: downstream summarizes rather than copies (measured string similarity 0.322 — no threshold catches it). So fail the build instead:

```python
CITED_BY_DOWNSTREAM = ["...", ...]   # annotate: which section calls it, with what wording
REVIEW_FIXES        = ["...", ...]   # from §1
main = "".join(main_flow_body_md + explanation_md)   # collapse excluded
for s in CITED_BY_DOWNSTREAM + REVIEW_FIXES:
    assert s in main, f"anchor lost: {s}"
```

**Build the list BEFORE editing** — built afterward, already-deleted anchors never make the list (a real incident turned a downstream direct quote into a falsehood). Find anchors by grepping downstream sections for back-references (`N절에서`, `앞 절이`) and by mining `notes.md` review fixes.

## 5. Shared-file accident prevention

- **Never revert with `git checkout`/`git restore`** — `_workspace/content/**` is mostly uncommitted; checkout wipes others' uncommitted work (happened: 19 migrated items destroyed). Revert only from your own pre-edit backup: `cp <target> /tmp/mybak-...` before editing.
- **Never treat `git diff --stat` size as an integrity signal** — if the baseline already collapsed, a small diff proves nothing. Count invariants directly.
- **Never rewrite a shared index wholesale** (e.g. viz `index.json`): read → modify only your section's entries → write. Count type distribution + item count before and after; on mismatch stop and report.
- Values you declare in reports must be re-read from the file, not from your intent.
- Match each file's serialization exactly (indent, trailing newline) — verify round-trip byte equality before writing; a bloated diff means wrong formatting, not changed content.

## 6. Regression-test direction

A gate "working" is proven by **rejected versions failing**, not by the current draft passing. A real gate passed its own target (one path never invoked, one structurally unreachable). Three cases:

| Input | Expect |
|---|---|
| previously rejected version | **fail** |
| current draft with one line/value mutated | **fail** (whole-paragraph deletion proves nothing) |
| current draft | pass (0 false positives) |

## 7. Reporting discipline

- Before reporting "applied": confirm the string in source, generated artifact, **and render**. A patch script that dies on an assert saves nothing — re-read the file after running (3 real incidents).
- Count changes by mechanical diff, not intent ("4 deletions" was actually 7; one missed was critical).
- Verify any cited standard clause actually exists — `notes.md` is read as ground truth by the next author.

## 8. The ten defect types

What the critic checks and the improver self-checks after writing. All from real rejections; details and cases in **`references/defect-taxonomy.md`**:

1. Body claims false in the figure · 2. List-version mismatch across body/asset/cell · 3. Quoted string absent from screen · 4. Decision-driving variable not on screen · 5. Responsive height/asset size creates whitespace, clipping, or internal scroll · 6. Same string different colors across assets · 7. Unsourced frequency/superlative claims · 8. Order claimed where none exists · 9. Asset-pair interactions (check all N(N−1)/2 pairs) · 10. "Applied" not actually applied (§7)

## 9. Relationship to track standards

This skill defines *procedure* only. What good content is stays with: `curriculum-authoring` (+ `references/visualization-standard.md`, track refs), `docs/content-schema.md`, `content-pipeline/references/quality-gates.md`. On conflict the canon wins — but verify the clause exists (§7).
