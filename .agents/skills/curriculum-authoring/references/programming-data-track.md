# Programming·Data Track Standard (programming-data-track)

Concept-body standard for the "프로그래밍·데이터 for AI" track. Practice-cell specs live in `subjects/01-programming-data.md`; flow schema in `docs/content-schema.md` §3.2; this doc **inherits math-track §2/§2b** (hook, subheadings, recap callouts, metaphor rules, `### 흔한 오해` → `### 마무리` closing, no 학습목표/스스로 확인하기 blocks) and records only the deltas.

## 1. Track identity & depth

- Target competency = **a data practitioner working with AI coding agents**: the request-design → read-results → verify → next-request loop. Every chapter is a piece of that loop.
- "Depth" here is edge-case sense, not formulas: silently-wrong code (SettingWithCopy, shallow copies, LEFT/INNER swaps), environment-made errors, leakage.
- Readers are coding novices (persona D included) — gloss tool terms (shell, interpreter, commit) on first use.
- Keep the stance "AI-reliant, human-verified" everywhere; both "AI does it so you needn't know" and "write everything yourself" violate track identity.

## 2. Curriculum alignment

TOC canon: `_workspace/content/00_input/2026-07-19-programming-data-track-toc-v1.md` (10 chapters × 6 sections; order is dependency-designed — no reshuffling). Slugs under `_workspace/content/programming/`: 1 `ai-era-coding` · 2 `python-bridge` · 3 `dev-env-and-git` · 4 `error-to-verification` · 5 `numpy-tensor-sense` · 6 `pandas-explore` · 7 `pandas-features` · 8 `sql-for-ai` · 9 `data-validation-eda` · 10 `ai-data-pipeline`.

- **Math-track division (no duplication)**: the "why" of shape/broadcasting/float/vectorization belongs to math ch.1–2; this track (esp. ch.5) uses only the manipulation/mistake/debug lens with `prerequisites` links. Re-explaining = rejection.
- The leakage spiral (7.6→8.6→9.3) and AI-output-recheck spiral (6.6→9.6→10.6) are intentional repetition — each recap is 1 sentence + a new context. Don't delete as "duplicate."

## 3. Body structure — deltas from math-track

- **Base rhythm is [code → output → explanation]** (vs math's [visual → explanation]). One code block = one concept, ~15 lines; split long code into steps.
- `formula` blocks default to 0 — the "headline formula" slot is a code idiom in an inline-code callout.
- 0-visual sections are more acceptable than in math (code+output serves as the visual) — but still run the difficulty scan (visualization-standard §1); don't default to "code exists, so no figure."
- **Left/right role split for concept+practice lessons**: with a right-side notebook, minimize left-side code blocks — left = "why" (principles, judgment, one-line idioms), right = the actual flowing pipeline. Same code appearing both sides = rejection. Full [code→output→explanation] on the left is for concept-only lessons (1·3·10).
- Recap callouts: up to 3 in sections with 4+ subheadings (tool-procedure sections fragment finely); 0–1 in synthesis sections.

## 4. Code & output rules

`static_output` must byte-match a real run (all tracks). Extras for this track, where environment and errors ARE the content:

- **Only executable-verifiable things become code blocks.** python/numpy/pandas via `tools/viz/.venv/bin/python`; SQL via stdlib `sqlite3` (dialect-neutral; schema-presentation rule per subjects/01 §3). Record verification commands in notes.md.
- **Reproduce errors/tracebacks for real** — never hand-write them; run minimal code that triggers the error and capture it. Error-ending blocks carry the traceback in `static_output`.
- **Traceback path generalization (the one sanctioned edit)**: replace file paths only — `/home/user/project/{name}.py`, stdlib `/usr/lib/python3.13/...`. Line numbers, anchors (`~~~^^^`), messages, frame order stay measured. Note the substitution in notes.md. Version-dependent output (anchors are 3.11+; anchors legitimately vanish when the expression spans the whole line — not a defect) → record the interpreter version.
- **pandas version note**: verification env is pandas 3.x (`str` dtype, `datetime64[us]`). Don't compare dtypes as strings in body code (`== "object"`) — use `pd.api.types.is_string_dtype()`; where dtype prints, gloss the version difference in explanation_md.
- **When measurement contradicts expectation, fix the thesis, not the data.** Manufacturing contrast = invented output.
- **`framework` = the learning target** of the block (`python`/`numpy`/`pandas`/`matplotlib`/`sql` — sqlite-executed Python still counts as `sql` if the query is what's taught). `language` is always `"python"`.
- **Environment-dependent output never goes in code blocks** — `pip install`, `git`, shell sessions, API calls become text-block fenced code (visibly illustrative; generalize versions/hashes as `x.y.z`, `abc1234`) or visuals (§6).
- Seeds fixed; data = small in-code examples (~10 rows); no external files/network — even "reading a file" demos create the file in-code first.
- **Flow comments + type annotations (2026-07-23)**: `full_solution` is never bare code — 2–5 short Korean comments per cell explaining *why this step / what judgment* (`# 취소 행을 빼고 순매출만 남긴다` ○ / `# 변수에 0을 대입` ✕); annotate `def` signatures, plus key variables whose types aren't contextually obvious. Runtime output must not change; re-verify block contracts (slot answers must not re-match inside comments).
- **Cross-section code continuity**: blocks are self-contained by default (readers jump in mid-chapter). Two exceptions, both requiring concatenated-run verification of `static_output` + a notes.md record: (a) *state continuity* between adjacent sections only, first-line comment citing the source (`# 앞 절에서 만든 events를 이어서 씁니다.`); (b) *shared scaffolding* (ch.8 SQL: first section builds `con`·tables·`show()`; whole chapter shares) — requires explicit schema presentation and blocks that read as pure queries. Cross-lesson continuity is always banned.

## 5. AI-collaboration dialogue format

Chapters 1·2·4·6·9·10 use "request AI, verify result" scenes:

- Label + quote-callout inside text blocks: `**[요청]**` then `> …`; AI replies as `**[AI 응답(예시)]**`, **summarized/excerpted only** — never pose as full model output; if the full reply seems needed, the example is over-designed.
- **Block separation**: request example, AI-reply example, and commentary are each standalone text blocks (no prose inside quote callouts). Dialogue-heavy sections legitimately have more blocks.
- Bad-request → good-request comparisons come **as pairs**, with commentary naming what was added (목표/현재 상태/제약/검증 기준).
- Deliberate errors planted in AI replies (verification training) must be unmasked in the commentary — a learner leaving with wrong code memorized = rejection.
- Generalize to "AI 코딩 도구/에이전트"; no product-UI screenshots.

## 6. Visuals — track mapping

Mostly path A (text-diagram track); distributions/quality signals are path C. Mapping: terminal/log/traceback → monospace frame + reading-order emphasis states · diff → 2-column/inline diff frame with checkpoints · DataFrame/SQL/JOIN → number grids (JOIN = two tables → result state transition) · pipelines/environments (venv, dataflow, train/valid/test) → box-arrow diagrams · shape/broadcasting errors → array-block contrast (reuse math assets after opening them to confirm) · distribution/quality (ch.9) → histogram/scatter, **path C**, fixture bound to the body's data.

- No geometric metaphors (vector arrows, surfaces) — link to math lessons instead. git concepts = commit-graph SVG diagrams, not shell captures.
- **One viz = one visual block** (later subheadings recall states in prose via `**[label]**`).
- **0-code sections are legitimate** where environment-dependence is the essence (git, venv): visuals + fenced examples (per §4). Not a review defect.

## 7. Practice-cell placement — notebook-flow composition

Cell authoring spec = subjects/01. The right-side practice reads **like one Jupyter notebook flowing top to bottom**.

- **Continuity (hard rule for flow-type lessons)**: concatenating the lesson's `full_solution`s in order runs as one script; cell N inherits prior state; imports/data-gen in cell 1. Each `static_output` is the measured output of that cell **within the concatenated run** (record the command in notes.md — this enables one-run whole-lesson verification).
- **markdown cells are the glue**: at each scene change, 1–2 sentences of "what's next and why" (no re-explaining left-side concepts). The intro markdown cell states the notebook's data and goal.
- **Intentional-exit cells**: when a cell deliberately ends in error (e.g. validation catching a defect via `AssertionError`), run concatenated up to that cell to fix its output, then continue concatenation excluding the exiting statement; record the split-run method. `intentional_error: true` iff `static_output` deliberately ends in an error (the renderer styles it as a traceback) — includes bug demos AND successful-validation failures.
- Chapter composition (v2 material: **all 10 chapters/60 sections have cells**): flow-type (6·7·9·10 — one dataset, single narrative) · shared-scaffolding (8 SQL) · per-section self-contained (1–5; don't force one narrative).
- Non-runnable snippets (`git`, shell, `__file__`, undefined names) become markdown fenced code, never code cells. Missing input files → prepend a self-contained `tempfile` generation cell (don't touch the original code; record data source). Output-less cells: `static_output: ""` (no forced prints).

## 8. Review checklist (rejection causes)

subjects/01 §9 (forced principle cells, schema-less SQL, unregistered stacks, sourceless images, tab overuse) plus: duplicated math-track explanations (§2) · invented tracebacks / unverified static_output (§4) · environment-dependent output in code blocks (§4) · unresolved deliberate errors in AI replies, product-UI dependence (§5) · "AI does it, skip learning" or AI-exclusion tone (§1) · missing hook TL;DR, reintroduced 학습목표/스스로 확인하기 (math-track §2b) · multi-state viz commentary lumped in one paragraph (visualization-standard §6) · 15+ line code walls, broken code-output-explanation rhythm (§3) · flow-lesson continuity violations — concatenation doesn't run or static_output isn't the concatenated measurement (§7) · left/right code duplication, missing markdown glue cells (§3·§7).
