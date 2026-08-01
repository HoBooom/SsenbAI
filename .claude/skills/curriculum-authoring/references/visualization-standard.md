# Visualization Authoring Standard (all tracks) — DESIGN v3.1

Canonical for every track (math·ml·programming·nlp·cv). Track refs keep only track-specific deltas. Design canon: `tools/viz/DESIGN.md` v3.1 · registration schema: `docs/content-schema.md` §6.2 · review gates: `content-pipeline/references/quality-gates.md`.

## 1. Design-first — answer before building

The sole purpose is that the learner understands the concept; polish is a means. Record in `notes.md` before making anything:

1. **Difficulty scan of the whole section** — one section ≠ one visual. Several if needed, zero if not. Note where and why learners get stuck.
2. **Representation choice + rationale** (§3 mapping).
3. **Storyboard** — what appears in what order, which misconception it kills, and after which flow text block it sits.
4. **Decision after observation** — what can the learner *judge* after seeing this? No answer → decoration → don't build.

`index.json` may hold multiple viz per `bound_section`; built-but-unplaced candidates stay registered (hidden) for re-placement.

## 2. Path selection — what draws it (v3.1 core)

**Output is always one self-contained `visualizations/{viz_id}.html`** (no inline HTML strings). You only choose the drawing tool:

| Path | When | Tool | Commit |
|---|---|---|---|
| **A. Direct** | box-and-arrow, receipts, matrix grids, terminal/diff frames, state comparisons, interactive — free layout is the essence | copy `tools/viz/template2d.html` | `.html` |
| **B. Computed** | simple shapes where only coordinates need computing | `tools/viz/svgkit.py` | `src/{viz_id}.py` + `.html` |
| **C. Plot** | **bars, axes, ticks, curves, scatter, contours, distributions, regression lines, heatmaps** | **`tools/viz/mplsvg.py`** | `src/{viz_id}.py` + `.html` |
| **3D** | surfaces, spaces | `tools/viz/plotly3d.py` | `.html` (auto-rotate) |

Why path C: hand-reinventing axis alignment/tick spacing/label collision always degrades quality (v3 pilot regressed: axis-less bars, overlapping labels). matplotlib draws; `mplsvg` exports SVG with palette swapped to `--viz-*` tokens — nothing of the HTML asset's nature (token-reactive, vector, accessible text, diffable) is lost.

- **The ban targets webp `frames` output, not matplotlib.** `type:"frames"` is frozen legacy — no new registrations (renderer stays). `vizstyle.py`/Manim are legacy re-render only.
- Path C rules: colors only via `mplsvg.P.*` constants (unmapped colors **fail generation**); multi-state via `states=[...]` (auto step buttons with `aria-pressed`); re-running must reproduce identical output.
- **Never mix A and C in one asset** — annotate plots with matplotlib `annotate`; two coordinate systems diverge responsively.

Path C real failure modes: (1) **default matplotlib colors sneak in** via color-less calls (`marker="o"` → `#1f77b4`) and fail generation — specify every color as `P.*`; (2) **per-state `viewBox` drift** — `bbox_inches="tight"` crops to ink, so state-varying titles/outside-axes annotations shake the canvas; keep annotations inside axes limits, no per-state `title`, and check `grep -o 'viewBox="[^"]*"' {id}.html | sort -u` is one line; (3) **axis scale crushing the learning point** (wide ranges flatten dips) — consider log/split axes and record the rationale in notes.md.

## 3. Representation mapping (common + per track)

Two principles: ① geometric/vector intuition is NOT the default — in AI contexts what matters is usually "how values combine," not "how space bends"; ② magnitude = monochrome shading (rainbow/viridis banned).

| Track | Concept type | Representation | Path |
|---|---|---|---|
| common | computation structure (matmul, weighted sum, aggregation) | number grid + cells filling in | A |
| common | data flow / architecture / pipeline | box-arrow diagram | A |
| common | distribution / scatter / error / learning curve | histogram·scatter·curve | **C** |
| common | 3D surface/space | auto-rotating surface | 3D |
| math | tensor shape/axes | real values in 2D/2.5D number blocks (not abstract arrows) | A |
| math | geometric transforms (angle/distance/direction) | vectors/planes/arcs — **only when truly best** | A |
| ml | decision boundary / threshold scan | boundary + synced metrics | C(+A annotations) |
| ml | confusion matrix / importances | number grid / sorted bars | A / **C** |
| programming | terminal·log·traceback | monospace text frame + reading-order emphasis | A |
| programming | diff / commit graph | 2-column diff · graph diagram | A |
| programming | DataFrame·SQL results·JOIN | number grid (two tables → result, states) | A |
| nlp | tokenization / subwords | string splitting into token boxes | A |
| nlp | attention weights | token×token heatmap (monochrome) | **C** |
| nlp | embedding proximity | scatter + highlighted neighbors | **C** |
| cv | image tensor shape/channels | stacked per-channel number blocks | A |
| cv | convolution/pooling | kernel sliding, values filling (states) | A |
| cv | augmentation before/after · IoU | grid comparison / box overlap | A |

Track refs override this table where more specific.

## 4. Design spec

Canon: `tools/viz/DESIGN.md` §2·§3. Hard requirements:

- **Text inside assets is Korean** (2026-07-28; old English-only rule dead). Technical terms get English in parentheses (`정밀도(precision)`). Labels stay short; long explanation belongs in `visual.body_md`. **English originals preserved hidden** for a future global version: Python generation via `from fonts import L` → `L("손실", "loss")` (`VIZ_LANG=en` regenerates English); hand-authored HTML via `data-en` attributes; state labels/alt via `label_en`/`alt_en` in index.json. matplotlib paths call `use_korean_font()` (auto in vizstyle/mplsvg) — without Korean glyphs, labels overlap or render as □.
- **Formulas are MathML** (`<math>`) — not images, not LaTeX strings, not unicode approximations. Long derivations belong to the body; in-asset math is a figure label.
- **Colors: tokens only** — `--viz-*` in `:root`; inline hex outside `:root` is gate-rejected. Meaning=color fixed (train=primary, test=yellow, fraud=magenta, normal=teal, result/attention=accent). Exception: for **line** series, test/validation uses `--viz-orange` (yellow is low-contrast on paper; yellow only for bars/fills).
- **Angular geometry** — buttons/chips 3px, panels 4px, SVG `rx`≤3; no pills/ellipses (data points exempt).
- **Emphasis hierarchy** — stage (grid/axes) recedes faint; concept = primary; **result/attention = accent in one place only**.
- **Centered + identical `viewBox` across states** — layout jump on button press is an instant rejection.
- **Determinism** — no `Math.random`/`Date.now`/`new Date`.
- **Accessibility** — `<svg role="img" aria-label>`, state buttons `aria-pressed`, `tabular-nums`; SVG text is real `<text>`, not paths.
- Sandbox: iframe `sandbox="allow-scripts"` only (no `allow-same-origin`); **no external network/CDN** — everything inline.

## 5. State design

- Buttons only when comparison/transition/overlay IS the learning point; otherwise one state, no buttons.
- 2–4 states recommended; needing 5+ signals a split.
- **Arbitrary jump and return required.** One long GIF/autoplay sequence = hard rejection.
- CSS transitions (150–250ms) only when motion itself carries intuition; `prefers-reduced-motion` disables transitions but every state stays reachable.
- Each state gets a short `label` + one-line story.
- **Never pre-show the next state's answer** — `opacity` still reads; use `visibility:hidden` (real pilot defect).
- Continuous controls (sliders/free input): banned in math·programming·nlp·cv (discretize to finite states); **ML only**, and only when continuous cause-effect is the learning point. Determinism holds regardless.

## 6. State commentary — one paragraph per state

For multi-state assets, `visual.body_md` = intro paragraph (axes, colors, what's compared) then **one paragraph per state**, led by `**[label]**` at paragraph start (label matches the button text verbatim). Mid-sentence references (`반면 **[Scaled]** 상태에서는`) don't split paragraphs. No state commentary inside the intro. **One viz = one visual block** — wanting per-state placement means the viz should be split.

## 7. Workflow

**Step 0 — choose the path (§2).**

```bash
cp tools/viz/template2d.html _workspace/content/{track}/{slug}/visualizations/{viz_id}.html   # path A
tools/viz/.venv/bin/python _workspace/content/{track}/{slug}/visualizations/src/{viz_id}.py   # paths B·C
```

Path C minimal skeleton — `states` = 4-tuples `(state_id, button label, aria label, draw_fn)`; `draw_fn(ax, state)`; `note` is raw HTML (MathML goes here):

```python
from mplsvg import P, write2d_mpl, L
def draw_a(ax, state):
    ax.plot(xs, ys, color=P.PRIMARY, linewidth=2.4)          # every color explicit
    ax.set_ylabel(L("손실", "loss"), fontsize=10, color=P.MUTED)
write2d_mpl(OUT, title="…", purpose="one-sentence purpose", kicker="…", h1="제목",
            states=[("curves", L("두 곡선","both curves"), "aria …", draw_a)],
            legend=[(L("훈련","train"), "var(--viz-primary)")], readout=[(L("최적 차수","best degree"), "6")],
            note='<math display="inline">…</math> — one-line note', math=MATH, math_js=MATH_JS,
            w=7.0, h=3.3, seed="n/a")
```

1. Draw inside one `<svg viewBox>` (path A: JS state updates; path C: `states=[...]`).
2. **If numbers appear on screen, declare math**: pure functions in `<script id="viz-math-js">` (global `VIZMATH` + `module.exports`) and `<script type="application/json" id="viz-math">` with `fixture` + `claims[]`, each claim having `js` (calls the asset function) and `ref` (sympy). **`ref` must be re-derived from the definition, not transcribed from the JS** — otherwise the cross-check is meaningless. Pure diagrams: `{"kind":"diagram","fixture":{},"claims":[]}`.
3. `python3 tools/viz/mathcheck.py <path>` exit 0 — hard gate.
4. Register in `index.json` and run `python3 scripts/sync-viz-assets.py`:

```json
{ "id": "{viz_id}", "title": "{Korean title}", "type": "interactive",
  "bound_section": "{section_id}", "asset": "{viz_id}.html",
  "sandbox": { "iframe_attrs": "allow-scripts",
    "csp": "default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'",
    "max_height_px": 600 } }
```

`max_height_px` is an SSR/loading hint. After load, `VisualizationFrame` resizes to the asset body's measured height. Do not reserve whitespace with an oversized hint or compress content to fit it. In every state, measure zero horizontal body scroll, iframe outer height ≈ `body.scrollHeight`, and zero page overflow.

5. **Eyeball it**: click every state — 0 console errors, no layout jump, MathML renders, no next-state answer leaks. Only human eyes catch these.

## 8. Verification & review checklist

- [ ] notes.md has the four design-first items (§1), especially "decision after observation"
- [ ] Path is right (§2) — hand-coordinate SVG plot → reject to C; matplotlib-forced free diagram → reject to A
- [ ] Korean labels (terms with English gloss) · English preserved in `L()`/`data-en`/`*_en` · 0 inline hex · 0 external `http(s)://`
- [ ] Identical `viewBox` across states · no layout jump · no next-answer leak
- [ ] `aria-label`/`aria-pressed` · determinism (0 `Math.random`/`Date.now`)
- [ ] `mathcheck` exit 0 — and `ref` visually confirmed as re-derivation, not transcription
- [ ] Paths B·C: re-running `src/{viz_id}.py` reproduces the committed `.html` byte-identical
- [ ] `body_md` one paragraph per state (§6), labels verbatim-match buttons
- [ ] Numbers in body commentary match asset numbers
- [ ] `sandbox.max_height_px` is a reasonable loading hint; after load, narrow and wide widths across all states have no body/page overflow, internal scroll, or baked-in blank canvas

## 9. Legacy frames → v3.1 migration

Migrate `type:"frames"` (webp) assets **per section**, when that section is being revised (no bulk conversion). Preserve: data (fixture values, seed), state set/count, learning intent. Re-examine: axis scales/ticks, color assignment (v3.1 semantic colors), annotation/label placement, canvas ratio. If the old representation crushed the learning point, fixing it is correct — migration is re-authoring, not copying; never change the data, and record representation changes in notes.md. Adding/removing states is out of migration scope (separate revision + review). **Never delete legacy sources**: copy `src/{id}.py` → `src/{id}.v2-frames.py.bak`, keep `frames/*.webp`, swap only the `index.json` reference. Afterwards run `python3 scripts/sync-viz-assets.py`; for on-screen effect also reseed backend (`cd backend && .venv/bin/python scripts/seed.py`).
