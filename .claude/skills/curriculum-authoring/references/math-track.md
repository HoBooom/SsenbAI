# Math Track Standard (math-track)

For authoring/revising/reviewing math concept-only lessons. Load `visualization-standard.md` alongside for any visual work — §4 here adds only math-specific rules. Schema canon: `docs/content-schema.md` §3.2 (flow) · §6.2 (self-contained HTML).

## 1. Depth criteria (2026-07-07)

- **No research-level depth** — rigorous proof chains, paper details, generalized theorem systems are out of scope (review rejection; resist the urge to "go deep").
- Target = enough for practice/AI-engineering use: read the formula, translate to code, apply to data.
- Core value = **mathematical/geometric intuition as an experience** — the goal state is "I can picture what this operation does," not memorized definitions. Target feel: "watching a video that explains math gently" — visuals lead, text explains beneath.
- Tone/kindness inherits SKILL.md §3 (~습니다체, one-line term glosses, no logical leaps).

## 2. Body structure — [visual → explanation] alternating flow

Author section bodies as `body.flow[]`. Single body (no easy/master); long single-prose `body_md` is legacy (banned for new work).

- Default rhythm: [visual → explanation → visual → explanation …]. No walls of text (a text block ≈ 2–5 paragraphs max — more means a visual is missing) and no walls of visuals.
- `visual.body_md` (commentary directly under the visual) is **required** and must actually explain that visual (unrelated prose = rejection).
- 0-visual sections are a gate warning — rare pure-narrative sections allowed, reviewer judges.

**Section skeleton (order fixed, 2026-07-16):** intro hook → intuition (### subheading) → mathematical definition → depth/connections (if needed) → `### 코드로 확인하기` (only if code exists) → practice/AI connection.

- Mixed subheadings like "수학 표기 vs 코드 표기" are banned — concepts finish first, code goes under `### 코드로 확인하기`; notation correspondence (e.g. $\kappa(A)$ ↔ `np.linalg.cond(A)`) is one line at the code section's start.
- 0-code sections are fine (narrative/connection sections; no forced code).
- Visuals go wherever the difficulty scan says — per subheading, 0–N; "one per section" mechanical placement is rejected.
- **No self-check question subheadings** (`### 스스로 확인하기` — removed project-wide 2026-07-19; questions belong to assessment). Close with `### 흔한 오해` (if any) → `### 마무리`.

**Block rules** (schema/gates in content-schema §3.2·§8-13): `text` prose with `$...$` inline math · `visual` viz id + required commentary + optional caption · `formula` pure KaTeX (no `$`), `note`/`plain` (honest plain-language rendering only, no forced metaphor)/`vars[]` short phrase-level; reserve for headline formulas only · `collapse` title must preview contents, blocks ≥1, depth 1, only for depth/asides/long derivations — a reader skipping collapses must still reach the goal; 0–2 per section (more = split the section) · `code` small deterministic hand-followable code; `static_output` byte-matches an actual run; `explanation_md` maps code↔formula (e.g. "`W @ x`가 곧 $y=Wx$").

## 2b. Readability rhythm — hook, subheadings, recap callouts, metaphor rules (2026-07-09)

Prevents "article-like unbroken prose." Uses plain markdown (`###`, `>`) inside flow text blocks.

1. **Intro hook (first block, required)** — one callout compressing TL;DR + axes ①②, labels fixed in this order:
   ```
   > <span data-color="emphasis">**TL;DR**</span> — {이 절의 결론 1~2문장}
   >
   > <span data-color="emphasis">**왜 배우나요?**</span> — {이 개념이 없으면 무엇이 안 되는지}
   >
   > <span data-color="emphasis">**AI 어디에 쓰이나요?**</span> — {구체적 AI 사용 장면}
   ```
   TL;DR is the **conclusion**, not a learning-objectives preview; consistent with the closing recap; no separate 학습목표 block (abolished 2026-07-19).
2. **Subheadings** — split body into 2–4 (long: 5) meaning units, each `### 소제목` in its **own standalone text block**. Concept-centered; question/colloquial OK; metaphor-dependent subheadings banned.
3. **Recap callouts** — `> **한 줄 정리** — {짧게 1문장}` standalone blocks, ~2 per section (0–1 in synthesis sections; no spamming).

**Hard rule**: subheading/callout blocks stay standalone — never mixed into prose blocks (preserves WYSIWYG editing; violation = rejection).

**Metaphor rules** (purpose = accurate transfer): precise definition first (or immediately after); 1 metaphor per section, 1–2 sentences; explicit 1:1 mapping ("상자의 각 치수 = shape 괄호 안의 각 숫자"); landing sentence translating the image back into math terms; no personification/story expansion; exception — a section covering two distinct techniques under separate subheadings may have one metaphor each.

**Bold/emphasis**: `**bold**` renders black; red emphasis requires `<span data-color="emphasis">**…**</span>`. Volume principle: rhythm ≠ more text — offset hook additions by deleting duplicated prose.

## 3. Content-axis checklist (①–⑤)

Check per section; not enforced by block types. Record where each axis was covered / why skipped, one line per section, in `notes.md`:

① what the concept is (always; plain language intro) · ② how it connects to AI (always; concrete model/pipeline scene) · ③ math vs code notation differences (only when they exist — e.g. $\sum$ vs vectorized ops, 1-based vs 0-based; else note "표기 차이 없음") · ④ show in code when honestly code-expressible (no forced code) · ⑤ how practitioners use it on real data (when applicable).

## 4. Visuals — math-specific rules on top of the common standard

- **Geometric-bias correction (core rule)**: left alone, math track draws everything as vectors/planes/surfaces — usually wrong for AI. Matrix multiplication is NOT drawn as grid shear ("how features combine" — number-grid computation structure — is the point, not "how space bends"). Tensors = number blocks with real values, not abstract arrows. Pure geometric transforms only when truly optimal (record rationale in notes.md).
- **No continuous controls (hard rule)**: sliders, free parameter input, rAF animations, canvas simulators banned in new math work — discretize to 2–4 button states. Exception only with notes.md rationale + review approval. The ban is on continuity, not HTML.
- Math-frequent mappings (beyond common §3): matmul computation structure → number grid with filling cells (A) · tensor shape/axes → 2/2.5D value blocks (A) · architecture/dataflow → isometric shape stacks (A) · distributions/loss surface sections → histogram/density/contour (**C**) · 3D surfaces → `plotly3d.py`.

## 5. Legacy → flow migration (when re-authoring)

| Legacy | Flow destination |
|---|---|
| long `body_md` prose | split by subheading into `text` blocks + interleaved `visual` blocks |
| `media[]` (end-attached) | each viz becomes a `visual` block beside its prose + new commentary |
| `summary.one_liner`/`narrative.what_md` | first paragraph of intro text block |
| `summary.formulas[]` | headline formulas only → `formula` blocks (katex/note/plain/vars as-is) |
| `summary.cautions[]`/`symbols[]` | adjacent formula `note`/`vars[]` or nearby prose |
| `narrative.why_md`/`when_md`/`how_md` | AI-connection / axis-⑤ / derivation prose (keep etymology; cut research-depth) |
| `code_illustration` | `code` block (fields identical) |
| continuous-control HTML viz | re-design as finite states (e.g. lr slider → [수렴]/[진동]/[발산] 3 states) |
| legacy frames viz | re-author as self-contained HTML when touching that section (keep `.webp`, swap index ref) |

After migration remove legacy fields from that section (flow-legacy exclusivity gate §8-13-1).
