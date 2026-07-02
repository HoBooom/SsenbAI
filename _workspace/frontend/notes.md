# Frontend Prototype Notes — Learner Core Journey (mock)

Front-only prototype validating the SsenbAI product shape (home → curriculum → learning page with concept + block-placement notebook). All data is mock fixtures behind a one-layer seam.

## How to run

```bash
cd frontend
npm install
npm run build      # production build (passes)
npm run dev        # http://localhost:3000
```

Routes:
- `/` — value hero + 3 track cards (ml/nlp/cv) from curriculum.
- `/curriculum` — tracks × levels × lessons, prerequisite lock badges.
- `/lessons/cv.image-classifier-cnn` — THE core screen (concept left, block notebook right). Other lesson ids render a "준비 중" state (only this lesson has authored content).

## Tech
- Next.js 15 (App Router) + TypeScript, React 19.
- Tailwind v4; design.md tokens encoded as CSS variables in `src/app/globals.css` (`@theme`). Single blue `#0066cc`, 17px body, 8px grid, SF Pro/Inter stack, radii (lg 18px cards, pill CTAs), one product-shadow token.
- `react-markdown` + `remark-math` + `rehype-katex` (+ katex CSS) for concept `body_md`.

## Structure

```
src/
  app/
    globals.css                     # design tokens — ONLY file with raw hex
    layout.tsx                      # global nav (black bar) + footer
    page.tsx                        # home (server)
    curriculum/page.tsx             # curriculum browse (server)
    lessons/[lessonId]/page.tsx     # learning page (server shell + client panes)
  components/
    ui/        Button, ButtonLink, Pill, Card, Tile
    curriculum/ TrackCard, LessonList
    concept/   ConceptPane, DepthToggle, MarkdownKatex
    notebook/  BlockNotebook, FrameworkTabs, GraduationBar, BlockCell,
               CodeSkeleton, BlockPalette, OutputPanel
    architecture/ ArchitectureDiagram
  lib/
    types.ts    # mirrors content-schema + verify API
    api.ts      # THE single data entry point (fixtures now, fetch later)
    verify.ts   # deterministic slot matching → BlockVerifyResponse
    cell.ts     # shared drop-position/palette geometry (UI + verify share it)
  content/      # fixtures: curriculum.json + cv/image-classifier-cnn/*
```

## Data seam design (the important part)

- **`lib/api.ts` is the only data entry point.** Components never import fixtures (verified by grep: only `api.ts` imports `@/content/`). Functions: `getCurriculum / getLesson / getConcept / getNotebook / getApplied / verifyCell`. All `async`, returning the exact future-REST shapes — backend swap = replace bodies with `fetch`, keep types.
- **`lib/verify.ts`** mirrors `POST /notebooks/{id}/cells/{cid}/verify`. Pure, deterministic, no execution/LLM. Returns `{ cell_id, difficulty, framework, correct, slot_results[], outputs[], reveal_on_complete, meta:{deterministic:true, llm_cost_usd:0} }`. `api.verifyCell` looks up the cell fixture and delegates — same contract a server would honor.
- **`lib/cell.ts`** derives drop positions + palette from a variant and is shared by the UI and verify, so rendering and matching can't drift.

## Block-placement mechanics (content-schema §4)

- Click-to-place: clicking a palette block fills the first empty slot; clicking a filled slot clears it (returns the block to the palette). Auto-verifies when all slots are filled.
- **Two render modes from one schema:**
  - inline (easy/medium): `slots` are interleaved inside the `full_solution` code skeleton; each slot expects one block.
  - whole-cell (hard): the single `slots[0].answer === full_solution`, so positions are derived from `block_split.blocks` and the learner orders the line-group blocks vertically to reconstruct the cell.
- **Palette**: `block_split.blocks` + `distractors` (medium only), seeded-shuffled (stable per cell/framework/difficulty). A palette note states "정답 블록만 (오답 없음은 의도된 설계)" for easy/hard so reviewers don't read missing distractors as a bug.
- **Output reveal**: `reveal_on_complete=false` (easy) → `static_output` always visible; `=true` (medium/hard) → revealed only after correct. Output type inferred (stream/table/chart/error); the intentional-error cell renders its static traceback in the error surface.
- **Graduation**: notebook-level, system-driven. Start at easy (only easy unlocked). Solving every code cell at the active difficulty unlocks the next (easy→medium→hard). The GraduationBar locks not-yet-earned levels (not a free user toggle). This is a SEPARATE axis from the concept Easy/Master depth toggle.

## Product-shape decisions a reviewer should confirm

1. **Graduation granularity = notebook-level** (solve all code cells at a difficulty → next unlocks), framework-agnostic. Faithful to "system sequential graduation" but the exact unlock rule (all cells vs. a threshold) is a product call.
2. **Code skeleton uses styled `<pre>` monospace, not CodeMirror.** Slots are inline substrings of `full_solution`, so interactive regions must interleave with code; a single editor would fragment. Plain read-only `<pre>` + custom slot/block layer is cleaner and lighter. (Deviation from the "CodeMirror optional" suggestion — documented intentionally.)
3. **Prerequisite locking uses `MOCK_COMPLETED`** (a hardcoded progress set in `api.ts`) since there's no auth/progress. Tuned so `cv.image-classifier-cnn` is unlocked and some L4 lessons stay locked to demonstrate gating. Real impl: `GET /me/progress`.
4. **Verify is synchronous** (MVP block matching). The response carries `meta.deterministic:true` and `meta.llm_cost_usd:0`, ready for the future AI-compiler async/streaming path without shape changes.
5. **Framework default = PyTorch** on the notebook (arbitrary; all three are authored and switchable).

## Verification results
- `npm run build`: PASS (Next 15.5.19; 6 routes; lesson page SSG via `generateStaticParams`).
- `npm run dev`: starts, all routes return HTTP 200 (`/`, `/curriculum`, `/lessons/cv.image-classifier-cnn`).
- Inline hex: 0 in `src/components`; all hex confined to `src/app/globals.css` (tokens file).
- Seam: only `lib/api.ts` imports `@/content/`; components depend solely on `lib/api.ts` + `lib/types.ts`.

## Deviations summary
- CodeMirror dropped in favor of styled `<pre>` skeleton (see decision #2).
- Console/login/builder screens out of scope (learner core journey only, per plan).

---

# v2 design-comp rebuild (2026-07) — screen layouts

Faithful rebuild against `frontend/design-ref/BRIEF.md` + `ssenbai-v2-app.dc.html`. Data seam,
`lib/verify`, `lib/cell`, and block mechanics above are UNCHANGED — this pass is look/layout +
new screens (Home, News) + Study mode. Tokens rewritten in globals.css (single blue `#3b5bff`,
Black Han Sans + Noto Sans KR); no inline hex in `src/app`/`src/components`.

## Screens
1. **Home `/`** (`app/page.tsx`) — `components/home/`: `Hero` (mascot via `MASCOT`, floating code
   cards, doodle arrow), `PopularLessons` (scroller from `getCurriculum`), `WhyCards`,
   `Testimonials` (client carousel), `CtaBanner`, shared `primitives.tsx`.
2. **Curriculum `/curriculum`** — `components/curriculum/CurriculumBrowser.tsx` (client): subject
   sidebar (math/ml/nlp/cv) + chapter rows with progress dots + legend + prerequisite locks;
   `math` = coming-soon. Replaces v1 TrackCard/LessonList (deleted).
3. **Lesson `/lessons/[lessonId]`** — breadcrumb + title/☆/`CV · L3` pill + statement; two sticky
   panes. LEFT `ConceptPane` restyled (sections stacked, no section-nav, Easy/Master kept, Master
   citations, arch diagram kept for model lessons). RIGHT `PracticePane` (client) = framework tabs +
   Study↔Problem switch: `StudyView` (In/Out full_solution + `PyCode` highlight + static_output) and
   `ProblemView` (graduation + `BlockCell` placement, verify seam intact). New: `PyCode` (dep-free
   Python highlighter → `.tok-*` classes).
4. **News `/news`** (NEW route) — `app/news/page.tsx` (server) + `components/news/NewsGrid.tsx`
   (client): category chips + 3-col cards from `getNews()`, related_lesson link.

## Chrome
`layout.tsx` now wires done `GlobalNav`+`SubNav`+`Footer` and loads fonts via `next/font/google`
(`--font-black-han` / `--font-noto`, consumed by globals.css).

## Approximations vs comp
- Hero absolute-pixel mascot/cards → responsive relative layout.
- Progress dots derived from `MOCK_COMPLETED` (comp has finer per-lesson progress not in fixtures).
- PopularLessons shows 6 lessons (openable first) with thumb/card alternation.
- "내 정보" → `/me` stub (no screen designed, as in comp).

## v2 verification (this run)
- `npm run build`: PASS (Next 15.5.19; 7 routes incl. `/news`; lesson SSG).
- curl 200: `/`, `/curriculum`, `/lessons/cv.image-classifier-cnn`, `/news` (+ coming-soon lesson).
- `grep hex` src/app+src/components (excl globals.css) → 0; `grep @/content` src/components → 0.
- Removed superseded v1 files: `ui/Tile`, `curriculum/TrackCard`, `curriculum/LessonList`,
  `notebook/BlockNotebook`.

## Responsive pass (2026-07-02)
Scope: home + global nav. Goal: no layout breakage on narrow viewports, centered
stacking, and hero mascot+cards scaling as one image.

- **Hero** (`home/Hero.tsx`): explicit `flex-col → min-[1200px]:flex-row` (1200 because
  the 60px nowrap headline needs ~600px). Stacked mode centers copy/buttons; headline
  uses `clamp(28px,8.5vw,60px)`. Added missing `px-6` to the container.
- **Mascot stage = one image**: stage is now a `@container` wrapper + fixed
  `aspect-[560/620]` canvas (the desktop rendering). Children positioned in % and
  sized in `cqw` (1cqw = 5.6px at full width) — arrow, card widths, and
  `FloatingCodeCard` internals (radius/padding/type/dots, `primitives.tsx`) all scale
  proportionally. `WindowDots` now accepts CSS-length size/gap (other callers unchanged).
- **GlobalNav**: wordmark hidden <480px (`Logo wordClassName` prop), links 13px <sm,
  "내 정보" hidden <md, CTA compact <sm — fits 375px.
- **WhyCards / PopularLessons / CtaBanner**: stack + center below lg/md/lg with
  desktop order preserved (WhyCards text first on mobile via `order-*`).
- **Testimonials**: tighter card padding/quote size <sm.

Verification: `npm run build` PASS; Playwright(Chrome) screenshots at
1440/1200/1024/768/480/375 — `scrollWidth - clientWidth = 0` at every width;
visual check confirms hero composition scales uniformly (375·768·1024·1200·1440).

## Responsive pass 2 (2026-07-02)
- **Hero↔Lessons gap** (`Hero.tsx`, `PopularLessons.tsx`): mascot canvas trimmed
  560×620 → 560×570 (bottom dead space −50px; top-% remapped so pixel positions are
  identical: men 7.6%, arrow 21.8%, cards 47.9/41.3/31.5/52.2%, alphabet bottom 2.1%).
  Hero container `pb-5` on stacked mode; PopularLessons `pt-[86px]` → `pt-10`.
  Result: at 1440×800 the LESSONS eyebrow + card tops are visible above the fold.
- **Mobile hamburger nav** (`GlobalNav.tsx`): <md collapses to logo + 44px hamburger
  (aria-label/aria-expanded, ☰↔✕); links+actions move to an opaque `bg-canvas`
  dropdown under the header (vertical ITEMS list + 내 정보/학습하기 buttons,
  closes on navigation). ≥md desktop nav unchanged; previous <md shrink hacks and
  `Logo wordClassName` prop reverted.
- **Curriculum tracks horizontal** (`CurriculumBrowser.tsx`): <lg the subject
  sidebar becomes a horizontal `overflow-x-auto` card row (cards `w-[208px]
  shrink-0`), chapters stack below full-width without the left border; ≥lg
  two-column sticky layout unchanged.

Verification: build PASS; Playwright(Chrome) — home 1200/768/375 & curriculum
768/1280 hOverflow=0; fold shot 1440×800 shows next-section content; nav closed
(logo+hamburger) / open (opaque dropdown) at 375; curriculum 768 horizontal
tracks vs 1280 desktop unchanged — all visually confirmed.
