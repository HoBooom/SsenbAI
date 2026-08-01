# Quality Gate Assertions

Detailed assertions for the automated gates (the content test suite). [MVP] only stage 2 (Validate) runs — verification is deterministic slot matching. [Future — AI compiler] revives Golden-Gen and Auto-Verify (preserved at the end).

## 1. Stage 2: Validate (structure + block consistency) — [MVP]

**Structural assertions:**
- **Schema**: courses/lessons/cells satisfy the contract; no missing required fields.
- **AST parse**: every `full_solution` parses for its stack — python family via AST, `sql` via SQL parser, `dockerfile`/`yaml`/`cli` via syntax lint (`intentional_error: true` cells exempt).
- **Implementation arrays**: every code cell has `implementations[]` ≥1 · each `stack` in the registered enum · `role` ∈ practice|scratch · 2 implementations (tabs) → **warning + notes.md rationale required** (1:1 judgment is human review) · 3+ → reject · scratch only on whitelisted principle concepts (subject-guide ownership tables) · legacy `frameworks` key → warning (migration target).
- **Concept-body completeness**: every section has non-empty `body.flow` (new standard) or non-empty `body.body_md` (legacy grace). **New authoring with `depth.easy/master` → reject** (dual depth abolished 2026-07-12); legacy `depth`-only → warning flag.
- **Viz sandbox**: every visual asset declares `sandbox` (allow-scripts, no allow-same-origin) and has zero external `http(s)://` references.
- **Viz math accuracy**: `python3 tools/viz/mathcheck.py {…}/visualizations` exit 0 — asset JS (node-run) must match `claims[].ref` (independent sympy recomputation) within `tol`. Legacy-frames-only dirs: `--legacy-ok`.
- **Model lessons**: `is_model_lesson` → `applied.json` has `applied_example` + `architecture` (nodes/edges).
- **Concept↔practice pairing**: lessons have both sides (integrated page unit) unless concept-only.

**Block-placement assertions:**
- `full_solution` present and non-empty in every variant of every implementation. Variant counts: practice = 3 required; scratch = easy·medium (hard omission allowed, noted, medium fallback).
- `block_split` ↔ `full_solution`: joining blocks in answer order reconstructs `full_solution` including slot answers (mismatch → reject).
- `distractors` medium-only: easy/hard have none; medium has wrong = right count (2N total).
- `static_output` + `reveal_on_complete` present in every variant (easy=false, medium/hard=true). **`outputs[]` never relaxes this** — static_output stays required as plain-text fallback/alt/search text.
- **Typed `outputs[]` (when present)** — structural (also enforced by save-API `validate_notebook`): non-empty array · `type ∈ {stream,table,image,error}` · stream/error need non-empty `text` · table: `columns` ≥1 strings, all `rows` rectangular (== columns length), cell values string|number|boolean|null, optional `index` length == rows, `dtypes` length == columns, `truncated.rows_total` ≥0 · image: `src`/`source` relative paths (`^[A-Za-z0-9][A-Za-z0-9._/-]*$`, no `..`), extensions `.webp|.png` / `.py`, non-empty `alt` (**accessibility — empty alt rejects**), positive int `width`/`height`. Publish-gate extras: `outputs/{src}` file exists · declared width/height match actual pixels · `outputs/{source}` reproduction source exists and uses `matplotlib.use("Agg")`, no unseeded randomness, no `datetime.now`/`time.time`. Any `.gif` under `outputs/` → reject. Absent `outputs` passes (optional field). *(Two layers because the save API must not 422 on missing binaries in a dev worktree, while publish must never ship a broken `<img>`. Byte-identical reproduction is discipline, not a gate — matplotlib-version-dependent.)*
- 2-axis difficulty: easy = partial slots, no distractors; medium = more slots, 2N distractors; hard = full-cell slots, no distractors, no hints. (easy/hard having no distractors is by design.)
- Graduation-readiness: `full_solution`+`slots`+`block_split` in every variant (typing-mode expansion guarantee).

**Flow/legacy assertions (content-schema §3.2·§8-13~15):**
- `flow` blocks: `type ∈ text|visual|formula|code|collapse` · non-empty `text.body_md` and `visual.body_md` ([visual→explanation] unit — commentary under every visual required) · `visual.viz` exists in `visualizations/index.json` · `formula.katex` KaTeX-parseable pure expression (no `$`), `note`/`plain`/`vars[].meaning` fragments `$...$`-wrapped, phrase-length · `code.code` AST-parseable + `explanation_md` present · prose in ~습니다체 · collapse: non-empty title + blocks ≥1, depth 1. Sections with 0 visual blocks → warning (reviewer judges).
- **Flow-legacy exclusivity**: a section with `flow` must not also carry `body_md`(outside flow)/`media`/`summary`/`code_illustration` → reject (double-render prevention). Legacy sections (no flow) keep the old assertions: summary/narrative/code_illustration format checks (KaTeX parseable, `$...$` wrapping, phrase-length note/plain/cautions ≤3, narrative 5 fields non-empty ~습니다체, code_illustration python AST + explanation) — **legacy data only; new math authoring with these fields rejects**.
- **frames (frozen legacy)**: `states` ≥1 · `default_state` exists · frame files exist (.webp/.png) · `alt` each · labels when ≥2 states · clips valid (.webm/.mp4) · `frames.source` (src/*.py) exists. New `frames` registrations → warning (self-contained HTML is the standard). Any `.gif` under `visualizations/` → reject. Asset discipline (mathcheck auto): no inline hex outside `:root` · no external `https://` (w3.org exempt) · no `Math.random`/`Date.now`/`new Date(` · `<svg viewBox>` present · state buttons `aria-pressed` · 3D auto-rotates with ⏸.

**Assessment assertions (assessment.v1 — content-schema §10):**
- **17 Format**: globally unique `id` · `usage`/`item_type` (6 types)/`answer_format` (single_choice|multi_choice|block_placement)/`difficulty` in enums · `concept_tags` ≥1, each in the curriculum concept dictionary · non-empty `stem_md` · ~습니다체 + `$...$` wrapping.
- **18 Answer uniqueness & explanations**: single_choice exactly 1 correct (multi_choice ≥1 + "모두 고르세요" in stem) · **every wrong option has `explanation_md`** · overall `explanation_md` present · block_placement reuses notebook.v1 variant assertions.
- **19 Binding & coverage**: `binds_lesson`/`bound_section` exist if given · lesson_quiz usage requires `bound_section` · `stimulus.code` AST-parseable (`intentional_error` exempt) · diagnostic items' tags/binds stay within published content (unpublished-subject tags reject — prevents recommending 404 chapters).

## 2. Gate-failure handling

Stage-2 failures return specific misses to the author (`file/cell:item` granularity in `auto_check_result`); author fixes the named cell/variant and resubmits. Failures are never silent.

## 3. Pre-review scope (content-reviewer, beyond the gates)

The gates check structure; `content-reviewer` pre-reviews **design and educational quality** before humans: natural block decomposition, slots on learning points, graduation-readiness · distractor discrimination (real misconceptions, 2N) · static_output realism + reveal timing · 2-axis appropriateness (easy/hard distractor absence is by design — never reject as missing) · misconception risk · concept↔practice alignment · error-cell teaching value (real traceback form) · flow composition quality ([visual→explanation] rhythm — text walls/visual walls reject; commentary actually explains its visual; depth = practice-sufficient, research depth rejects; content-axis coverage vs notes.md rationale) · readability rhythm (hook callout, `###` standalone subheading blocks, ~2 recap callouts, standalone-block separation, metaphor rules) · section-skeleton rules (no mixed math-vs-code subheadings; forced code rejects; 0-code sections allowed; visuals per difficulty scan, not one-per-section) · visualization design-first + spec (notes.md design items; representation mapping; Korean labels; tokens; MathML; path choice — hand-drawn plots reject to path C, forced-matplotlib diagrams reject to path A; B/C sources re-run byte-identical; `claims[].ref` independently derived, not transcribed; `max_height_px` holds measured height) · assessment items (recall-only, weak distractors, missing explanations, telegraphing options, unmapped tags, bank coverage per assessment-authoring §6).

Findings attach to `review_tasks.notes`. **Final sign-off is human** (100% human review) — agents raise queue quality, never replace approval.

## 4. [Future — AI compiler] Golden-Gen & Auto-Verify (preserved spec)

- **Golden-Gen**: generate goldens per framework × difficulty × fixed seed (SIMULATE cells only) via `ai-compiler-engine`; index by `hash(normalize(code)+vks_digest+seed+difficulty+framework+content_version)`; store only correction-layer-passed output; log cost to `llm_usage_logs`; rebuilds must be byte-identical (else non-determinism bug → build failure).
- **Auto-Verify** (any failure blocks the queue): shape consistency vs conv/pool formulas (no impossible shapes; mismatch only in `intentional_error`) · metrics in [0,1] + dataset-realistic ceilings (CIFAR-10 AlexNet >90% fails) · loss monotone-decreasing with small noise, continuous with VKS history · param counts match layer-formula sums · timing plausible for device/batch/model · meta completeness (`cache_hit`, `llm_cost_usd`, simulation markers). Runs per framework variant; ceilings are dataset-based.
