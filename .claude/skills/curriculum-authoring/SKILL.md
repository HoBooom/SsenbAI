---
name: curriculum-authoring
description: "SsenbAI learning-content authoring standard — track×level curriculum alignment, integrated concept+practice lessons, [MVP] block-placement fill-in cells (full_solution+slots+block_split+distractors(medium only)+static_output+reveal_on_complete), block decomposition, 2-axis difficulty with system-sequential graduation, intentional-error cells. For ANY visual (figure/diagram/chart/plot) work in ANY track, ALSO load references/visualization-standard.md (canonical: path A/B/C selection, design tokens, state design, mathcheck). Math lessons: also load references/math-track.md. Programming/data lessons: also load references/programming-data-track.md. ML lessons: also load references/ml-track.md. MUST use when authoring lessons, courses, cells, curriculum content, difficulty variants, or learning-content drafts. curriculum-author agent only. All learner-facing prose is written in Korean (~습니다체)."
---

# Curriculum Authoring Standard

Unit = integrated lesson: **concept (left) + notebook cells (right)**. Content is a loop the learner runs and internalizes, not prose to read — every concept with practice must execute observably in a right-side cell. JSON schema/file layout canon: **`docs/content-schema.md`**. Publishing gates: `content-pipeline`.

## 1. Curriculum alignment

- Structure: common Foundation + 3 recommended routes (AI Engineer ★content MVP / AI Research / Applied domains). Routes are curation, not locks — **free access**: `prerequisites` is advisory display only. Write each lesson self-standing (one-line recall of prior key concepts for mid-entry readers). Storage axis stays `{track}/{slug}`.
- Declare level L1–L5; build incrementally on prior lessons.
- Difficulty easy→medium→hard is **system-sequential graduation** — a separate axis from concept prose.

## 2. Lesson structure

- **Concept (left)**: single `body` per section (easy/master dual depth abolished 2026-07-12). New authoring uses **`body.flow`** block sequence (text/visual/formula/code/collapse — schema §3.2). Concept-only lessons (math default) author no notebook.json at all.
- **Notebook (right)**: cells in learning order; one cell = one concept; `binds_cells` ties sections to cells 1:1.
- **Assessment**: quiz/diagnostic items use `assessment.v1` — read `references/assessment-authoring.md`. Author ≥1 judgment item per quiz-able section when applicable.

## 3. Tone & depth (all tracks)

Reader = aspiring AI engineer, adult, beginner–lower-intermediate incl. non-majors. Depth = enough for practice/engineering use, **research depth excluded**. Open with intuition, land on precise definition/formula, close with AI/practical usage. **All learner-facing prose is Korean, friendly ~습니다체** (2026-07-06; casual declarative "~이다/~한다" rejected; concise noun endings OK in titles/symbol tables). Introduce each term with a one-line plain-language gloss on first use (e.g. "합성곱(convolution) — 필터를 이미지 위에서 밀며 곱해 더하는 연산"). Never skip logical steps ("당연히" is a rejection flag). In derivations, define every symbol at first use and annotate why each term appears.

## 4. Track & subject references (load per task)

| Working on | Load |
|---|---|
| Any visual asset | `references/visualization-standard.md` (canonical, all tracks) |
| Math lesson | `references/math-track.md` |
| Programming/data lesson | `references/programming-data-track.md` (+ `subjects/01`) |
| ML lesson | `references/ml-track.md` (+ `subjects/03`) |
| Items/quizzes | `references/assessment-authoring.md` |
| Notebook / practice area (`notebook.json`) | `references/notebook-authoring.md` (7-part cell group, typed `outputs[]`) |
| Practice cells, any subject | `references/subjects/{01..10}-*.md` (stack profile, cell standards, distractor veins) |

Key viz facts: output is always one self-contained `visualizations/{viz_id}.html`; plots (bars/axes/curves/scatter) must use path C (`tools/viz/mplsvg.py`), hand-coordinate SVG plots are rejected; `type:"frames"` is frozen legacy; Korean text inside assets (English preserved via `L()`/`data-en`/`*_en`); `--viz-*` tokens only; MathML for formulas; determinism; `python3 tools/viz/mathcheck.py` exit 0 is a hard gate. Continuous controls (sliders): ML track only.

## 5. Practice cells — implementations & roles

Fixed axis = **3 roles**, not frameworks: principle (`scratch`, deterministic whitelist concepts only) / practice stack (`practice`, per subject) / Production Lens (applied section). Cell = `implementations[]` ≥1 (schema §4.0; stack from registered enum).

- **Sequential placement is default** (principle cell → practice cell as separate cells). **Tabs only when two implementations are cell-level 1:1** (same goal, same I/O meaning; genuinely different code) — record rationale in notes.md; gate flags it for review.
- Scratch implementations only for whitelisted principle concepts (vectorization ①, gradient/loss ③, backprop/training-loop/attention ④, reparam/noise-schedule ⑦, Q-learning ⑧, matrix factorization ⑨); owned by one subject, others link via `related_lessons`. Forced scratch (e.g. re-implementing sklearn) is rejected.
- **Execution layer is fully STATIC**: every output is authored `static_output` (always required, plain text). Tables/images additionally use typed `outputs[]` (`stream|table|image|error`, schema §4.5): tables as columns+rows; images as committed `.webp/.png` files (no data URI, no GIF) + non-empty `alt` + reproduction source `outputs/src/{cell_id}.py` (Agg backend, fixed seeds, fixed figsize/dpi, no bbox_inches="tight", white facecolor). Variants share the same image `src`. Cell-output rasters keep matplotlib's real colors (unlike tokenized viz) and don't invert in dark mode.

## 6. Block-placement fill-in — 2-axis difficulty + graduation

[MVP] practice = Parsons-style block placement; verification = deterministic slot matching (never call it multiple-choice). Two orthogonal axes: (a) reconstruction amount = slot count, (b) discrimination = distractor presence.

| Difficulty | Slots | Distractors | Hints | reveal_on_complete |
|---|---|---|---|---|
| easy | few, key points | **none** | per-slot comments | `false` (always shown) |
| medium | more | **N wrong per N right (2N)** | reduced | `true` |
| hard | entire cell | **none** | none | `true` |

easy/hard having no distractors is **by design, not omission** (axis b operates only at medium; hard's difficulty is axis a). Variants share one learning goal and one `full_solution` behavior. Variant policy: `practice` = 3 variants required; `scratch` = 2 (easy·medium; note hard omission, medium serves as fallback). Always author `full_solution`+`slots`+`block_split` → future typing-mode graduation costs nothing.

**Block decomposition**: 1) finish deterministic `full_solution` first — it anchors verification and `static_output`; 2) cut block boundaries at meaning units (one learner decision per block; no token-shredding puzzles); 3) choose slots at the learning points (easy 1–2 key slots → hard all blocks); joining `block_split.blocks` in answer order must reconstruct `full_solution` (gate assert); 4) medium distractors reproduce **common misconceptions** (`backward`↔`forward`, `-=`↔`+=`, wrong axis/dim) — plausible-but-wrong, never dummy filler; 5) no distractors at easy/hard; 6) fix `static_output` realistically (dataset-plausible metrics; fantasy numbers are gate-rejected); design consecutive cells so learning curves continue.

## 7. Intentional-error cells

Reproduce common mistakes (shape mismatch, undefined var, wrong loss). Mark `intentional_error: true` (gate exempts AST/error checks). Author the error text as a realistic traceback in `static_output`. The cause and fix must be covered in the concept or a following cell — never leave an error dangling.

## 8. Applied examples (model lessons only)

`is_model_lesson` → author `applied.json`: `applied_example` (problem, dataset w/ source·license·splits, `pipeline[]` with `ref_cells`, realistic `expected_outcome`, references) + `architecture` (structured nodes/edges canonical, mermaid derived). This is the Production Lens — only for chapters with a clear practice connection.

## 9. Output layout (review-ready)

Write to `_workspace/content/{track}/{slug}/`: `lesson.json` (manifest+meta) · `concept.json` · `notebook.json` (unless concept-only) · `outputs/` (typed image assets + src, when present) · `applied.json` (model lessons) · `visualizations/` (index.json + self-contained `{viz_id}.html`) · `notes.md` (design intent: classification, difficulty, flow structure; math flow sections record per-section content-axis apply/skip rationale, one line each). Start new lessons from `_workspace/templates/lesson-template/`.

## 10. Maintenance authoring

Read existing lessons and edit only the delta. "난이도 보완" touches only that variant (decomposition/distractors/static_output); "최신 반영" touches only the affected concept/cells; `content_version` increment handles redeployment. Never rewrite wholesale.
