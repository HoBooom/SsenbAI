# Notebook authoring — the practice area ("코드로 이해하기")

Load with `curriculum-authoring` whenever authoring or revising `notebook.json`.
The practice area is **not** a code dump. It is where a learner who did not fully follow the
concept still arrives at working competence. Learner-facing prose is Korean (~습니다체).

## Not every section gets one

A practice area exists where **doing** the thing teaches something running prose cannot. Some
sections are concept-only by nature — a contract to write, a decision to weigh, a definition to
settle. **Do not manufacture cells for those.** A section with no `binds_cells` is a valid,
finished section, and whole lessons can be concept-only (ML ch1 is, deliberately). Judge by:
*would a learner who read this be unable to do the thing without practicing it?* If no, skip —
forced practice dilutes the sections where practice actually matters.

## The cell group is a train of thought

Where a section binds practice cells (usually 2), author them as a **group that thinks its way
through one problem**. The learner should be able to follow the reasoning, not just the result:

> this is the problem → which approaches could work, and which do I pick → to run that on *our*
> system and data it has to be wired like this → so this is what I type → this step repeats, is it
> worth hardening? (sometimes: no, hardening it now would be waste) → here is the code and what it
> printed → in the code these are the lines to watch, in the output this is what tells me it
> finished correctly → the first run fell short, so which knob do I turn and what moved when I did.

Write each part as a working decision, not a settled verdict handed down. Order (id suffix):

1. **상황** `-situation` — the work request and the **data situation**: what table/rows arrived,
   what is missing, what the deadline or capacity is. Name the dataset and its shape.
2. **후보와 판단** `-approach` — the approaches actually **weighed**, then the pick. Name at least
   two candidates with what each would cost here; a rejected option that is obviously bad is not a
   candidate. "부분적으로만 맞다" is the best verdict shape — do not belittle the option not taken.
3. **구조** `-structure` — how the chosen method attaches to **this** system: pipeline order,
   folder layout, where the artifact lands, what the serving side sees. A fenced block or table.
4. **프롬프트와 작업 기록** `-prompt` — the prompt shape that fits *this* situation, then the
   **decision record** this step leaves behind (a `.md` a coding agent will read). See below.
   Not every step needs one; when it does not, say so in a line and move on.
5. **코드** (code cell) — commented so a learner can follow line by line. Comments explain *why*.
6. **결과** (`outputs[]`) — see below. A number with no picture is not a result.
7. **읽는 법** `-reading` — after the output is on screen: **which lines of the code carry the risk**
   (where a bug would hide), and **what in the output says it finished correctly**. Point at real
   line content and real printed values, not "확인합니다".
8. **하이퍼파라미터 조정** `-tuning` — the first run is a starting point, not an answer. Quote the
   **exact lines** holding the parameters, say what the first run fell short on, then put **three
   settings and their results side by side** so the learner watches the search happen. See below.
9. **실수** `-pitfalls` — the mistakes that actually recur here, with the symptom.

### 작업 기록 — the `.md` a coding agent reads (`-prompt`, part 4)

"하네스화" here does **not** mean adding a check that runs in CI. It means writing down what a
person decided, so the next reader — increasingly a coding agent working from the repo — does not
undo it. That document is a `.md` under `docs/`, and it carries:

1. **상황** — what the data actually is at this step: table, grain, row count, what is missing.
2. **실험 과정** — what was run and in what order, including the settings that were tried.
3. **후보에 있던 것** — the approaches that were genuinely considered.
4. **고른 것과 그 이유** — the model/method adopted, tied to this situation.
5. **고르지 않은 것과 하지 말아야 할 것** — the rejected options *and the actions that must not be
   taken*. This is the entry that does the work: an agent that reads "이 열은 서빙에 없으므로 쓰지
   않는다" will not quietly add it back.

Write it as the document, not as a description of a document — show the `.md` (headings and the
lines under them) so the learner can copy the shape. Keep it short enough to stay true; five
honest lines beat a template.

**Not every step needs one.** A step whose decision is already carried by a contract file, or one
that is run once and never revisited, does not. Say that in a line — and then no `docs/*.md` for it
may appear in 구조 either. **Do not write "반복되면 하네스로 굳힙니다"**; that phrasing describes
a CI check, not a decision record, and it is banned.

### 하이퍼파라미터 조정 (`-tuning`)

A first run is where the work starts, not where it ends. This part shows the **search**: the
parameters were set, the result was read, and then they were set again. Name it plainly — the
heading says `하이퍼파라미터 조정` (or `파라미터 조정` where the value is not a hyperparameter in the
textbook sense). Never dress it up as a metaphor; the learner is looking for the thing they will
type into a real config.

- **Not every section has one.** A parameter qualifies only if changing it **changes this section's
  output** and there is a real trade to make. `max_iter=1000` guarding convergence, `n_splits=5`
  fixed by the protocol, a threshold the business signed — those are settings, not search space.
  Sections with nothing to search get no `-tuning` cell.
- **Quote the parameter lines.** Show the actual line(s) from `full_solution` in a fenced block so
  the learner can see where to reach. One or two lines, not the whole cell.
- **Show the settings and their results side by side**, so the shape of the search is visible in
  one glance — a table is the default. Add a figure only when the trade has a shape a table cannot
  carry; then it is a real raster under `outputs/tuning/` and you verify it renders.
- **Say what the first run fell short on**, citing the printed value — "0.71은 baseline 0.68과
  0.03 차이라 이 fold 폭(0.05) 안에 들어옵니다".
- **Three settings, measured.** A table: setting → the metric(s) that move → one-line read. The
  numbers must come from **actually running it**, reproduced by `outputs/tuning/<section-id>.py`
  (same discipline as `outputs/src/`: Agg, fixed seed, fixture in the file). Invented tuning numbers
  are the worst failure available here — the learner is being taught to trust measured comparison.
- **Name the pick and its cost.** A knob that only improves things is not a knob; say what got
  worse (fit time, variance across folds, interpretability, a slice that regressed).
- **Do not turn it into a grid search.** Three points chosen to show the *shape* of the trade beat
  twelve points that show a winner. If the shape is "it barely matters here", say that — a parameter
  that does nothing on this data is a real, useful finding.
- **End on the decision, not the maximum.** Say which setting goes into the config and why, in the
  terms this section's work request used. "가장 높은 값" is not a reason.

Do not inflate: a part with nothing true to say is dropped, not padded.

### Fixed form (settled 2026-07-31 after ch2/ch3 diverged — keep every chapter identical)

- **Lead-in before every code cell.** The markdown cell immediately preceding a code cell ends with
  a one-line `**아래 셀** — <what it does, what it prints>`. A code cell must never open cold.
- **`-reading` names lines, not habits.** "결과를 확인합니다" is not a reading. Quote the line
  (`shift(1)` before `rolling`, `fit` on `X_train` only) and the printed value that settles it.
- **The part-4 record has to match the part-3 folder tree.** If no record is written, no
  `docs/…​.md` may appear in 구조 — delete the path and say in one line why it is not there.
- **Situation cell** — `## <N.M> 실습 — <제목>`, then `### 상황 — <한 줄>`, then a `**데이터 상황**`
  table (표/행수/모델/반복 등), then `**요청**` as the literal work request.
- **Mistakes part** — a **three-column** table: `실수 | 코드에서의 모습 | 증상`. The middle column
  is what makes this "how it shows up in code" rather than a restatement of the concept; a row
  with no code form belongs in the concept section, not here. "The report only says X" is a
  reporting artifact, not a code form — it fails this column even though it is a real mistake.
- **Image cells** — `static_output` ends with a `[matplotlib figure] …` line describing the
  figure. Contract §2.1 makes `static_output` the fallback, the screen-reader text and the
  P-Gate golden; without that line the figure vanishes on every non-rendering path.
- **`outputs[]` must cover `static_output`.** Every non-`[matplotlib figure]` line of `static_output`
  has to be recoverable from some `outputs` element — a `stream` carrying it, or a `table` whose
  cells hold those values. `outputs` is the render source of truth (contract §2.1), so a printed
  line absent from it vanishes from the screen. Summary lines (`mean=`, `pass=`, a baseline) are
  the usual casualty, and prose pointing at "the first line" then aims at nothing.
- **Bridge cell between two code cells.** Where a section binds two code cells, put a markdown cell
  between them that turns the axis *after* the first output is visible ("위 셀에서 X는 제 일을
  했습니다 — 그런데 …"). **Mandatory when the two cells use different data**: a fixture swapped with
  no marker reads as one continuous run and every later number is misread. Announcing both cells up
  front in 상황 does not substitute — three markdown cells sit in between.
- **Record part** — vary which of the five entries carries the weight between sections; a section
  whose real risk is the data layout should not read like one whose risk is a rejected model.
- Keep bold for concepts and lead-ins. Do not let verdict labels (`**버립니다.**`) monopolize it.

## Outputs — use the typed contract

`_workspace/contracts/notebook-cell-outputs.md` (schema in `docs/content-schema.md` §4.5) defines
`variants.<v>.outputs[]`, implemented in the frontend and the asset sync.

- `stream` stdout text · `table` `columns`/`rows` (+`dtypes`/`caption`) · `error` traceback ·
  `image` `src`/`alt`/`width`/`height`/`source` all required, `caption` optional.
- `static_output` stays **required and unchanged** — plain-text fallback, screen-reader text and
  P-Gate golden. `outputs` renders on top of it.
- Images are **real matplotlib rasters** from `outputs/src/<name>.py` → `outputs/<name>/<state>.webp`,
  deterministic (fixed seed, fixture in the file).
- Reach for a picture on a distribution, boundary, curve, matrix or before/after. A lone scalar
  stays `stream`.

**Cell outputs are execution artifacts, not designed assets.** Style them the way the learner's own
`plt.show()` would look — default matplotlib is correct here. Do **not** apply the
`visualization-standard.md` tokens; those govern authored concept visuals under `visualizations/`.
A cell output that looks hand-designed misrepresents what running the code gives you. Two
consequences:
- If any label is Korean, register a Korean-capable font (`DejaVu Sans`/`monospace` have none —
  glyphs become 두부 □) and put **the same setup in the cell's `full_solution`**. A figure the
  learner cannot reproduce is worse than none.
- Keep labels in whatever language the chapter already uses for that term. If the chapter keeps
  `train`/`validation` as 원어, the axis says `train` — do not translate against the chapter.

## Never

- Invent a screen. Every claim about the output must match the rendered asset.
- Put the *concept's* definition here. This area applies it; restore a needed term in one line.
- Add a "2026 프롬프트·하네스" tail. Prompts and harness belong **inside** the group (parts 4·9),
  tied to that group's situation, or nowhere.
- Change `cells[].id` — `binds_cells` references them. Adding is fine; renaming or deleting
  requires updating `binds_cells` in the same edit.
- Break block placement: `block_split.blocks == [slot answers]`, each answer a unique contiguous
  substring of `full_solution`, document order preserved.

## Checks before handoff

1. `binds_cells` total set == `notebook.json` cell ids; no duplicates; each cell in one section.
2. Non-empty `static_output` everywhere; every `image.src`/`image.source` resolves under
   `outputs/`; every `static_output` line is covered by some `outputs` element.
3. `python3 scripts/sync-viz-assets.py`, then confirm the files land under
   `frontend/public/content/<track>/<slug>/outputs/`.
4. Open the rendered page and read the outputs. Crop-zoom images: Korean labels clip in ways a
   full-frame view hides.
5. **Run every check the prose proposes against the model answer on the same screen.** A rule like
   "stop if `grep -c \"y_test\"` exceeds 1" that fires on the reference solution teaches the
   learner to distrust the check — and the check was the section's last line of defence.
