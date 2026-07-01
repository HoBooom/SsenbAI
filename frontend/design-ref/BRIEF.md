# SsenbAI v2 — Design Comp Implementation Brief

Source comp: `frontend/design-ref/ssenbai-v2-app.dc.html` (a Claude `.dc.html` mockup — real
markup + inline CSS live in `<x-dc>`; `support.js` is just the comp runtime and is NOT part of
the app). This brief drives a faithful React/Next.js rebuild of the existing v1 prototype.

**Non‑negotiable constraint:** the data seam stays. All screens keep flowing data through
`src/lib/api.ts` (`getCurriculum` / `getLesson` / `getConcept` / `getNotebook` / `getApplied` /
`verifyCell`) and `src/lib/types.ts` / `verify.ts` / `cell.ts`. v2 is a **look/layout replacement
plus new screens**, not a data-layer change.

---

## 1. Screens / routes

The comp is a **single-page tab switcher** driven by a `route` state (`home | curriculum |
lesson | news`) — see comp `renderVals()` (comp lines ~907-922) and the `startScreen` enum
(`home`, `curriculum`, `lesson`, `news`) in the props block (comp line 626). In the Next.js
rebuild these become **real routes** (the App Router already splits them; we keep that).

| Screen | Purpose | Route (Next.js) | How the user gets there |
|---|---|---|---|
| **Home / Landing** | Marketing landing: hero + value + popular lessons + testimonials + CTA | `/` | Logo click; default screen |
| **Curriculum** | Subject sidebar (수학·ML·NLP·CV) → chapter list with per-lesson progress | `/curriculum` | Nav "커리큘럼"; hero "커리큘럼 보기"; sub-nav appears |
| **Lesson** | Concept (left) + block-placement notebook (right), study/problem modes | `/lessons/[lessonId]` | Curriculum chapter "학습하기 →" (only openable lessons); nav "학습하기" & hero "학습하기" both point at the model lesson `cv.image-classifier-cnn` |
| **News** | AI news feed with category filter + 3-col card grid | `/news` (**NEW**) | Nav "뉴스"; sub-nav appears; news card "관련 레슨 →" jumps to a lesson |
| **My info** | Nav has a black **"내 정보"** button but it has **no route/handler** in the comp | `/me` (**NOT designed — stub/omit**) | Nav button (dead in comp) |

**About "~15 routes":** those are the **17 curriculum lessons** (comp `seedCurriculum`, lines
1136-1169) that each map to `/lessons/{track}.{slug}`. Only `cv.image-classifier-cnn` is
`openable`/authored today (matches v1 `hasContent` + `MOCK_COMPLETED`). There is **no**
onboarding, dashboard, auth, or teacher-console screen in this comp.

**Nav model (comp lines 144-158):**
- Left: logo (gradient rounded square + spark SVG + "SsenbAI" in Black Han Sans 21px) → home.
- Center: `홈 · 커리큘럼 · 학습하기 · 뉴스` — active item colored accent `#3B5BFF`, inactive `#15171C`.
- Right: **"내 정보"** button (bg `#000000`, white) + **"학습하기"** button (bg `#3B5BFF`, white).
- **Sub-nav** (frosted, sticky `top:72px`, height 52px) shows **only** on curriculum & news
  (`showSub = route==='curriculum' || route==='news'`), displaying a Black-Han-Sans page label.

---

## 2. v2 Design Tokens (EXACT values from the comp `<style>` + inline styles)

These **replace** the current Apple tokens in `globals.css` (drop `#0066cc`, `system-ui/Inter`,
`#1d1d1f`, parchment `#f5f5f7`, etc.). Drop the following into `@theme` / `globals.css`.

### Fonts (comp lines 18, 22-24)
```
Google Fonts: Black+Han+Sans  +  Noto+Sans+KR:wght@400;500;700;900
--font-heading: 'Black Han Sans', sans-serif;   /* h1,h2 only; weight 400; letter-spacing 0 */
--font-sans:    'Noto Sans KR', system-ui, -apple-system, sans-serif;
--font-mono:    ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
```
Body base: `font-size:17px; line-height:1.47; letter-spacing:-0.374px`; `-webkit-font-smoothing:antialiased`.
KaTeX is loaded (katex 0.16.9) — keep `katex/dist/katex.min.css` import.

### Color palette (all values that appear in the comp)
```
/* Ink / text */
--color-ink:            #14161B   /* primary text, headings */
--ink-nav-inactive:     #15171C
--ink-2:                #1f2733   /* testimonial quote */
--text-strong:          #2C333F
--text-body-muted:      #3d4552
--text-secondary:       #4B5563   /* also #4b5563 */
--text-muted:           #5B6472
--text-muted-2:         #6B7280
--text-faint:           #8A93A3   /* labels, metadata, placeholders */

/* Brand */
--color-primary:        #3B5BFF   /* THE accent (was #0066cc) */
--brand-violet:         #7C4DFF   /* logo/icon gradient partner: linear-gradient(150deg,#3B5BFF,#7C4DFF) */
--footer-blue:          #2B49E6   /* footer bg */
--cta-blue-2:           #5B78F0   /* CTA banner gradient: linear-gradient(120deg,#3B5BFF,#5B78F0) */
--accent-alt (props):   #4F46E5,#2563EB,#0EA5A5  /* selectable brand alts, default #3B5BFF */

/* Surfaces / backgrounds */
--color-canvas:         #ffffff
--surface-muted:        #F4F6FA   /* md-cell bg, muted panels, incorrect-slot bg */
--surface-code:         #F7F8FA   /* study-mode code block bg */
--accent-surface:       #E7ECFF   /* correct/filled slot bg, level tag bg */

/* Borders / hairlines */
--color-hairline:       #E6E9F0   /* main border (was #e0e0e0) */
--border-nav:           #EEF0F4
--border-soft:          #F0F2F6
--border-chip:          #DFE4EE
--border-input:         #D8DDE8
--border-arrow:         #E3E8F2
--divider:              #F0F0F0
--dot-idle:             #D0D5DD

/* Section gradients (home) */
hero/why:   linear-gradient(180deg,#E9F0FF 0%,#F3F0FF 46%,#FFFFFF 100%)
why-cards:  linear-gradient(180deg,#FFFFFF 0%,#FBF3E9 100%)
testimonial bg: #E9F1FF   ; quote-mark: #C7D8FB

/* Pastel card fills (course cards / why cards / chips) */
--pastel-amber:  #FBE7BC   --pastel-green: #D3E8C5   --pastel-blue: #D9E6FF
--pastel-amber-surface:#FBEFD6/#E5A83B  --pastel-green-surface:#E1F0DA/#3FA45B

/* Dark decorative surfaces (course thumb / why-card header) */
#1F2430  #2B3550  #3A2B50  #20242E

/* Semantic / status */
--success-green:  #22C55E   /* curriculum progress dots (done/tested/started border) */
--status-correct-bg: #3B5BFF (white text)       /* 정답 pill / filled-correct slot */
--status-wrong-border: #14161B (bg #fff)        /* 오답 pill, incorrect slot border */
window dots: #ff5f57  #febc2e  #28c840

/* Error output panel (study mode) */
err-text:#B42318  err-border:#F0C0BA  err-bg:#FDF3F2

/* Python syntax highlight (study-mode code) */
comment:#3FA45B  string:#C77D2A  keyword:#3B5BFF  builtin:#7C4DFF

::selection: rgba(59,91,255,0.16)
scrollbar thumb: #E6E9F0 (3px white border, radius 9999px)
```

### Type scale (sizes actually used)
```
hero h1        60px / lh 1.08 / -0.5px  (Black Han Sans 400)
why-heading    42px / lh 1.14           (Black Han Sans)
CTA heading    36px
section head   34px  (커리큘럼 h1, "체계적인 커리큘럼", "수강 후기")   [news h1 34px weight 600 -0.6px]
lesson title   30px
prose h1       24px / 600 / -0.4px
chapters h2    22px
logo / tagline 21px  (Black Han Sans logo; also 21px)
prose h2 / testimonial quote  20px
course card title / subnav / footer logo  19px
concept-section h3 / news title / chapter title / pane h2   18px  (700)
body / prose h3 / why-card title / bullets   17px
nav item / hero sub / most buttons   15-16px
caption / news meta   14px
labels / tabs / fine / badges   11-13px
code   12.5px / lh 1.7
eyebrow label ("LESSONS","WHY SSENBAI","TESTIMONIALS"):  12px / weight 700 / letter-spacing 1.5px / color accent
```

### Radii
```
7px  inline slot          8px  block/code/sm      9px  small button
10px 11px  button/panel(md)   13px   14px card    16px floating card
18px card(lg)/news article    26px testimonial    28px CTA banner
9999px pill    50% circle
```

### Shadows
```
hero floating cards:  0 18px 40px rgba(20,30,80,0.24)
why cards:            0 12px 30px rgba(20,30,60,0.06)
testimonial avatar:   0 6px 16px rgba(0,0,0,0.12)
carousel arrow (prev):0 8px 20px rgba(20,30,60,0.10)
carousel arrow (next):0 8px 20px rgba(59,91,255,0.3)
CTA icon chip:        0 16px 34px rgba(0,0,0,0.22)
curriculum card SEL:  0 12px 26px rgba(59,91,255,0.32)
curriculum card idle: 0 1px 2px rgba(20,30,60,0.04)
```

### Layout / spacing
```
container max-widths:  1200px (nav/home/curriculum)   1280px (lesson)   1100px (news)
horizontal padding:    0 24px
nav height 72px; sub-nav height 52px (sticky top:72px)
frosted bars: background rgba(255,255,255,0.85); backdrop-filter: saturate(180%) blur(14px); border-bottom 1px #EEF0F4
home section vertical padding: 60-96px (86px / 90px common)
sticky offsets: lesson panes top:84px, max-height calc(100vh - 104px);
                curriculum columns top:138px, max-height calc(100vh - 158px)
interaction: buttons use active:scale(0.95-0.985); float keyframe v2float translateY -9px; fade keyframe ssbFade
```
Prose styling class `ssb-prose` (comp lines 25-34): p margin `0 0 0.85em`; h1 24/600, h2 20/600,
h3 17/600; blockquote `border-left:3px solid #3B5BFF; color:#4B5563`; inline code
`background:#eef0f3; padding:0.1em 0.36em; radius 6px`. Port to `.concept-prose`.

---

## 3. Per-screen layout & components

### 3.1 Home `/` (comp lines 174-360)
Sections top→bottom (note: several are stubbed empty in the comp but implied by data/labels):
1. **Hero / "WHY SSENBAI intro"** — gradient bg `#E9F0FF→#F3F0FF→#FFFFFF`. Left: Black-Han-Sans
   60px headline "SsenbAI가 알려주는 / 가장 효율적인 AI공부", sub copy, `heroBullets` (3 bullets,
   comp line 936), primary "학습하기" + secondary "커리큘럼 보기". Right: **mascot images**
   `ssenbai_men-*.png` + `ssenbai_alphabet-*.png` (absolutely positioned) + a hand-drawn arrow
   SVG + floating "code window" cards (Computer Vision / Machine Learning / LLM / All about AI —
   traffic-light dots + title). Doodles gated by `showDoodles` prop.
2. **Popular lessons — "체계적인 커리큘럼"** (comp 238-275): left eyebrow "LESSONS" + 34px head +
   filter pills (`popularFilters` ML/NLP/CV). Right: horizontal scroller (`courseRow`, comp
   938-945) alternating **code-thumb tiles** (dark tone, fake code lines) and **pastel course
   cards** (tag pill, meta, title, sub, black "레슨 시작 →" button).
3. **Why SsenbAI** (comp 276-304): `whyCards` (3 cards: dark faux-terminal header + pastel body,
   title/desc/"더 보기 →") + right column eyebrow "WHY SSENBAI" + 42px head with inline
   highlighted "SsenbAI" chip + icon cluster.
4. **Testimonials** (comp 313-327): centered `#E9F1FF` rounded-26px card, big quote glyph, avatar,
   italic quote, name/role, **prev/next carousel arrows** (state `tIndex`, 3 testimonials line 928).
5. **CTA banner** (comp 330-359): full-width gradient `#3B5BFF→#5B78F0` rounded-28px, dotted
   radial overlay, "지금 실력을 끌어올리세요", white CTA button, avatar stack "15,000+ 학습자".

Components (NEW): `Hero`, `HeroMascot`, `FloatingCodeCard`, `Doodle`, `SectionEyebrow`,
`CourseScroller` + `CourseThumb` + `CourseCard`, `WhyCard`, `TestimonialCarousel`, `CtaBanner`.

### 3.2 Curriculum `/curriculum` (comp lines 364-407)
`max-width:1200px`, `padding:40px 24px 96px`. Header h1 34px + description. Two columns:
- **Subject sidebar** (`flex:0 0 340px`, sticky top:138px): `curr.trails` cards (comp 1024-1037).
  4 subjects: 수학 / ML / NLP / CV (comp 997-1002). Selected card = filled `#3B5BFF`, white text,
  shadow `0 12px26px rgba(59,91,255,0.32)`; idle = white, border `#E6E9F0`. Shows "EN · N개 레슨".
- **Chapters panel** (`flex:1`, `border-left:1px solid #E6E9F0`, sticky): "Chapters" h2 + context
  line + **legend** (완료됨/테스트완료/시작됨/시작하지않음, comp 1025). Chapter rows (comp 390-402):
  num + title, level tag pill (`#E7ECFF`/`#3B5BFF`), openable CTA "학습하기 →" or "복습", desc,
  and a row of **progress dots** per lesson (`dotFields`, comp 1004-1009): done=solid green,
  tested=green+inner-white, started=white+green-border, todo=`#D0D5DD`. Clicking an openable
  chapter → lesson.

Components: `SubjectSidebar` + `SubjectCard`, `ChapterList` + `ChapterRow`, `ProgressDots`,
`Legend`. (Replaces v1 `TrackCard` + `LessonList`.)

### 3.3 Lesson `/lessons/[id]` (comp lines 438-605) — the core screen
`max-width:1280px`. **Header block:** breadcrumb (`딥러닝 › 컴퓨터 비전 › CNN 이미지 분류기`,
last crumb accent), title 30px + star (☆ bookmark) + track/level pill (`CV · L3`, bg accent),
one-line problem statement.

**Two panes** (`display:flex; gap:36px`), each sticky `top:84px`, own scroll:

**LEFT — Concept** (comp 456-477):
- Sticky sub-header "개념" + **depth tabs pill** (Easy / Master, `nb.depthTabs`) with
  `border-bottom:2px solid #14161B`.
- Body: **all concept sections stacked** (`nb.conceptAll`, comp 466-472) — each `<article>` = h3
  "N. title" + `ssb-prose` body (KaTeX). Optional citation line (Master only). Ends with a
  "↗ 관련 논문·자료 보기" chip.
- **DIFF vs v1:** v1 `ConceptPane` shows ONE section at a time via a **section-nav pill row**;
  v2 stacks every section and drops the section nav. Depth (Easy/Master) toggle is KEPT and now
  applies globally to the stacked list. Note v2 labels are just "Easy"/"Master" (v1 uses
  "Easy · 직관" / "Master · 심화").

**RIGHT — Practice** (comp 480-602): sticky sub-header "실습 · {modeLabel}" + **framework tabs**
(NumPy / PyTorch / TensorFlow). Two modes (state `mode`):

- **STUDY mode** (`nb.isStudy`, default; comp 491-521) — **NEW in v2, no v1 equivalent.** Reads
  the full solutions: intro text, then `studyList` = markdown cells (gray `#F4F6FA` boxes) + code
  cells rendered as Jupyter-style `In [n]` + objective + **syntax-highlighted full code** (uses
  `full_solution`) + optional **Out** panel (`static_output`; error variant uses red palette).
  Footer CTA **"문제 풀기 →"** switches to problem mode.

- **PROBLEM mode** (`nb.isProblem`; comp 523-601) — the v1 block-placement notebook, restyled:
  - "← 코드 학습으로" back button + `solvedSummary` (N/총 해결).
  - **Graduation bar** ("난이도 졸업": Easy → Medium → Hard pills, locked pills show "· 잠김",
    system-unlocks next after all cells solved; `progressText`). Same semantics as v1
    `GraduationBar`.
  - Per code cell card (`#fff`, border `#E6E9F0`, radius 18): header (셀 N, short id, optional
    **"의도적 에러 셀"** badge, **status pill**), objective, then the placement UI:
    - **easy / medium** → `inline` slots: `full_solution` rendered as `<pre>` with clickable
      **blanks inline** in the code (`⬚ 빈칸`). medium adds distractor blocks.
    - **hard** → `whole` mode: numbered **ordered block slots** ("1. / 2. / 3." — reassemble the
      whole cell from `block_split.blocks`; placeholder "여기에 블록을 배치").
    - Optional **hints** ("힌트: …").
    - **Block palette** (`#F4F6FA`): "코드 블록 팔레트" + label ("오답 블록 포함 (medium)" /
      "정답 블록만"); placed blocks leave the palette; empty-state message.
    - "다시 풀기" reset + `okNote` ("결정론 검증 통과 · llm_cost $0.00").
    - **Output panel** (`reveal_on_complete`): hidden dashed placeholder until correct (medium/
      hard); easy always visible. Same rule as v1 `OutputPanel`.

Slot color tones (comp `slotView`, 795-814) — reuse exactly:
`correct` border `#3B5BFF`/bg `#E7ECFF`; `incorrect` border `#14161B`/bg `#F4F6FA`;
`filled` border `#3B5BFF`/bg `#fff`; `empty` dashed `#3B5BFF`.
Status pill: 정답 = accent solid; 오답·다시 시도 = white/ink border `#14161B`; 배치중/확인중/대기 = faint.

**No architecture diagram** is rendered in the comp lesson (v1 shows `ArchitectureDiagram` at the
top of the lesson) — see Gaps #2.

### 3.4 News `/news` (comp lines 410-436) — NEW
`max-width:1100px`. h1 34px "AI 뉴스" + sub. **Category filter pills** (전체/연구/산업/정책/오픈소스;
active = accent). **3-col grid** of `<article>` cards (border `#E6E9F0`, radius 18): category label
(accent) + level, 18px title, summary, footer (source · date, "관련 레슨 →" / "자세히 →" linking to
lesson/curriculum). Data = comp `seedNews` (8 items, comp 1171-1183).

Components: `NewsFilter`, `NewsCard`.

### 3.5 Footer (comp 610-619) — restyle
Blue `#2B49E6`, centered: logo, tagline "GPU 없이 체화하는 AI 교육 플랫폼 · 홈 · 커리큘럼 · …",
copyright "© 2026 SsenbAI · 블록 검증은 결정론적 슬롯 매칭(LLM 0)". Replaces v1 parchment footer.

---

## 4. Interactions & states

- **Global nav route highlight** — active item accent `#3B5BFF`, inactive `#15171C`. Sub-nav
  frosted bar only on curriculum/news.
- **Depth toggle** (concept): Easy ↔ Master pill; Master reveals citations. **Kept.**
- **Framework tabs**: numpy/pytorch/tensorflow; default `pytorch` (prop `defaultFramework`).
- **Study ↔ Problem mode**: right-pane mode switch via "문제 풀기 →" / "← 코드 학습으로".
- **Block placement**: click palette block → fills next empty slot; click a filled slot → removes;
  auto-judge when all slots filled; "다시 풀기" resets. Deterministic slot match (LLM 0) — reuse
  `lib/verify.ts`.
- **Difficulty graduation**: system-sequential (easy→medium→hard). Solving every code cell at a
  level unlocks the next; locked pills are disabled ("· 잠김").
- **reveal_on_complete**: easy output always visible; medium/hard hidden until correct.
- **Intentional error cells**: "의도적 에러 셀" badge; output panel styled as red traceback.
- **Hover/active**: buttons `active:scale(0.95-0.985)`; palette block `hover: border-color #3B5BFF`.
- **Testimonial carousel**: prev/next cycle `tIndex`.
- **Curriculum**: subject select swaps chapter list; openable rows are `cursor:pointer` → lesson,
  locked rows inert; progress dots reflect completion.
- **Locked/empty states**: locked lessons (not openable) show no CTA; palette-empty message;
  output-hidden dashed placeholder.
- **Mascot / branding**: gradient logo mark (`linear-gradient(150deg,#3B5BFF,#7C4DFF)`) + spark
  SVG in nav & footer; hero mascot PNGs; float animation `v2float`; hand-drawn accent arrows
  (doodles) gated by `showDoodles`.

---

## 5. Reuse mapping

### KEEP unchanged — the data seam (MUST NOT break)
- `src/lib/api.ts` — all screens still call `getCurriculum/getLesson/getConcept/getNotebook/
  getApplied/verifyCell`. New News screen needs a new seam fn (see Gaps).
- `src/lib/types.ts`, `src/lib/verify.ts`, `src/lib/cell.ts` — verification logic is identical to
  the comp's slot-match (`norm` compare, medium distractors, hard whole-block).
- `src/content/**` fixtures (`curriculum.json`, `cv/image-classifier-cnn/*.json`) — the comp's
  seed data mirrors these; keep the JSON as the source.
- Next.js App Router structure (`app/page.tsx`, `app/curriculum/page.tsx`,
  `app/lessons/[lessonId]/page.tsx`) + `generateStaticParams`.

### REPLACE / restyle (same role, new v2 look)
- `app/globals.css` — **rewrite the `@theme` token block entirely** (Section 2). This supersedes
  `design.md` / apple-design-system (`#0066cc`, Inter/SF, parchment `#f5f5f7`). NOTE: the
  `apple-design-system` skill + `design.md` are now stale for v2 and should be re-pointed.
- `app/layout.tsx` — new `GlobalNav` (72px frosted, gradient logo, 4 items + 내정보/학습하기
  buttons), new blue `Footer`, add sub-nav.
- `components/ui/*` (`Button`, `Card`, `Pill`, `Tile`) — restyle to v2 radii/colors; add eyebrow
  label + pastel-card variants.
- `app/page.tsx` — full v2 landing (currently a 3-Tile placeholder).
- `app/curriculum/page.tsx` + `components/curriculum/*` — subject-sidebar layout replaces the
  track-section stack; `TrackCard`→`SubjectCard`, `LessonList`→`ChapterRow`/`ProgressDots`.
- `components/concept/ConceptPane.tsx` + `DepthToggle.tsx` — stack all sections (drop section-nav);
  keep depth toggle; restyle. `MarkdownKatex.tsx` reused (feed `ssb-prose`).
- `components/notebook/*` (`BlockNotebook`, `BlockCell`, `BlockPalette`, `FrameworkTabs`,
  `GraduationBar`, `OutputPanel`, `CodeSkeleton`) — keep logic/state machine, restyle to v2 tokens;
  add inline-slot (easy/medium) vs whole-block (hard) rendering and the status pill.

### NEW
- Home: `Hero`, `HeroMascot`, `FloatingCodeCard`, `Doodle`, `SectionEyebrow`, `CourseScroller`/
  `CourseThumb`/`CourseCard`, `WhyCard`, `TestimonialCarousel`, `CtaBanner`.
- Lesson: **Study mode** (`StudyView` + Jupyter-style `In/Out` + Python highlighter) + mode
  switcher + `Breadcrumb`. (Comp uses a client `highlightPy` — port or use a lib.)
- News: `app/news/page.tsx`, `NewsFilter`, `NewsCard`, and a data seam fn `getNews()`.
- Sub-nav component; `内 정보`/dashboard is undefined (stub).

---

## 6. Gaps / risks (need mock data we don't have, or a human decision)

1. **Mascot & doodle assets missing.** Comp references `./ssenbai_men-mr203uz4.png` and
   `./ssenbai_alphabet-photoroom-mr205sxv.png`; neither exists in the repo (no `public/`). Need
   the actual PNGs (or placeholders) before the hero is faithful. Confirm mascot usage/placement.
2. **Architecture diagram dropped in v2 lesson.** v1 renders `ArchitectureDiagram` from
   `applied.json` at the top of the lesson; the comp lesson shows **no** diagram. Decision: drop
   it, relocate it (e.g. into study mode or an "applied" tab), or keep v1 behavior? `applied.json`
   still carries the graph.
3. **Study/Problem two-mode flow is NEW.** The comp adds a "코드 학습(study)" mode that displays
   `full_solution` + `static_output` before the block problems. This exposes full answers up-front
   — pedagogically a real change from v1 (which goes straight to placement). Confirm we adopt it,
   and whether study mode should gate/precede problem mode.
4. **News has no data seam.** Comp `seedNews` is hardcoded (8 items, categories 연구/산업/정책/
   오픈소스). Need a `content/news.json` + `getNews()` in `lib/api.ts` to stay within the seam,
   plus a decision on whether news is real product scope or marketing filler.
5. **Curriculum "math" subject not in fixtures.** Comp adds a 4th subject 인공지능 필수 수학
   (`math`, 4 lessons, comp 972-977) that does **not** exist in `curriculum.json` (only ml/nlp/cv,
   and `types.ts` `TrackId = "ml"|"nlp"|"cv"`). Adding it means extending the curriculum fixture +
   `TrackId` union. Confirm scope.
6. **Per-lesson descriptions & progress granularity.** Comp has a `lessonDesc` map and per-lesson
   "N-dot" progress (model lessons=5 dots, else 3) not present in fixtures. Need to source
   descriptions and a progress model (currently only `MOCK_COMPLETED` set exists).
7. **"내 정보" / dashboard / auth** — nav button with no screen. Not designed; decide stub vs omit.
8. **Concept section-nav removed.** v2 stacks all sections; confirm we drop the v1 section-tab
   navigation (affects long lessons’ scannability).
9. **Depth toggle retained** — comp keeps Easy/Master (`depthTabs`), so the easy/master concept
   toggle is NOT dropped (contrary to a possible assumption). Just relabeled to "Easy"/"Master".

---

## Top 3 decisions a human must confirm
1. **Study mode**: adopt the new "코드 학습" full-solution view before block problems (reveals
   answers up-front) — yes/no, and does it gate problem mode?
2. **Architecture diagram**: keep it (relocate where?) or drop it from the v2 lesson as the comp does?
3. **Scope of new data**: provide/stub the missing assets & fixtures — mascot PNGs, `math`
   curriculum track (+ `TrackId` extension), and News content/`getNews()` seam — or descope
   News / math for MVP?
