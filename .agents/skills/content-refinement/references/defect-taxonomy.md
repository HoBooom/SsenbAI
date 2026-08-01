# The Ten Defect Types — details and real cases

Expanded form of `content-refinement` §8. Every type came from a real rejection (ML ch.1 refinement, 2026-07). The critic walks this list in order; the improver self-checks against it after writing.

## 1. Body claims false in the figure

Check: when the body asserts a number/relation, **compute it** and render the figure.
Cases: body said "no single line can separate these points" but the data was perfectly linearly separable (x=4.05 splits all 14). A gate screen showed cost `9` while the body's formula `2(FN+4FP)` is always even. Title said `eps=0.9` while the source used `0.6` — at 0.9 there were zero anomaly candidates, so the explanation itself was false.
Prevention: bake `assert`s into the asset source so touching the data fails generation.

## 2. List-version mismatch

The same list diverging in **count/order/wording/polarity/source** across body, assets, and cells.
Cases: body built "five questions," the asset had 6 boxes with ② missing, and body claimed "five spread into six." A contract's item count went 4→5→7 across the ending with no bridging sentence. Sections 3–4 fixed `1 = no-purchase` but section 7 flipped to `1 = purchase` while stating "the contract is unchanged" — `recall` silently meant two things.
Check: grep **every occurrence** of the list, including `static_output`, and compare count/wording/order/polarity.

## 3. Quoted string absent from screen

Check: extract every backtick quote in the body and find it in both the asset source **and the browser-rendered text** (dynamically assembled strings don't grep).
Cases: body said "drag the threshold slider" — the asset never had a slider; "take these three boxes" — the screen had two plus an unmentioned red warning.
When unplacing an asset, delete every sentence citing its on-screen values (`0.12`, `0.35`, …).

## 4. Decision-driving variable not on screen

If the value that flips the conclusion lives only in the fixture, the figure announces instead of demonstrating.
Case: router showed score 0.27 vs threshold 0.35, so FAQ should win — but the path went to LLM because a third input (`faq` presence) existed only in the fixture. The learner's options reduce to "I misunderstood / the figure breaks its own rule / memorize it."
Check: in each state, is the *reason* the conclusion changes readable on screen?

## 5. Responsive height and asset-size whitespace, clipping, or internal scroll

`max_height_px` is an SSR/loading hint. After load, `VisualizationFrame` receives the sandbox document's measured `body` height and resizes the iframe. Matching the declaration alone no longer proves quality: a fixed-height stage, `min-width`, or a large blank raster/SVG canvas can still produce internal scroll or a tiny drawing surrounded by whitespace.
Measure: the concept pane can go down to `0.30 × (viewport − 40px)` ≈ 260–295px with cells (`ResizableSplit MIN_RATIO=0.3`); 772px fixed without cells. At both ends and in every state, check `body.scrollWidth == body.clientWidth`, iframe outer height ≈ `body.scrollHeight`, and page horizontal overflow = 0. Inspect the actual ink bounding box too — overflow metrics cannot catch whitespace baked into an image.
Legacy case: before auto-height, one asset measured 791px at 250px vs 707px at 840px and another clipped 190px. The same learning loss now tends to reappear inside authored fixed stages, minimum widths, and padded raster canvases.

## 6. Same string, different colors across assets

Once color teaches meaning, the convention must hold across section boundaries.
Case: after unifying judgment wording, `진행 — ML 후보` rendered green in one screen and red in another — after the section trained "read the color" three times.
Check: grep earlier assets for the same string and compare colors; also compare by *concept* (different strings, same concept still conflicts). Rules: one color grammar per asset; no string gets two colors.

## 7. Unsourced frequency/superlative claims

Scan by **bare root**: `대개·보통·가장·상당수·흔·자주·대부분·거의·종종` (searching with context attached missed a bare `대개`).
**Split the target**: the rule hits unsourced claims about the world, not the author's own judgments.

| Rejected | Legitimate |
|---|---|
| `실무에서 가장 비싼 실패는 이쪽입니다` | `가장 먼저 배워야 할 것은…` (author's curriculum-order claim) |
| `대개 몇 달 뒤에야 드러납니다` | `가장 작은 줄이 98.9%` (verified on screen) |

Skipping this split caused second-order damage: an author deleted `가장 먼저 배워야 할 것은` per the rule while a later section quoted it verbatim. One-line summaries and closing lines deserve extra scrutiny — they're what learners store as fact.

## 8. Order claimed where none exists

To say "there is an order," give the argument; otherwise state in the body that there isn't.
Case: "the five questions have an order" — but nothing ordered ③ vs ④; both failing yields the same conclusion. The learner concludes "so it was just a checklist" — exactly the misreading the section tried to block.
Model fix: "회귀를 맨 앞에 두는 데에는 논거가 있습니다 … **그런데 분류와 순위 사이에는 그런 순서가 없습니다.**" Narrowing a claim is strengthening it.

## 9. Asset-pair interactions

Single-asset checks are thorough; pair checks weren't in the procedure — caught three rounds in a row. With N assets, walk **N(N−1)/2 pairs**: same fixture/seed → do color/shape channels collide, does one screen pre-answer the other? Do asset note ↔ `visual.body_md` ↔ body state the same rule? Does a later asset honor the reading convention an earlier one established?
Case (critical): two assets shared seed and axis ranges, so all 45 points kept identical colors — the learner watches an "unsupervised" model *return the answer colors* while the body insists cluster ids aren't classes. Case: an asset note still described the pre-migration asset, contradicting the body one sentence before the figure.

## 10. "Applied" not actually applied

Confirm the string in source, artifact, **and render** before reporting.
Failure modes: (A) patch script died mid-assert, saved nothing, reported success; (B) change landed behind a conditional and rendered in only some states; (C) cited standard clause didn't exist (`DESIGN.md §4` said something else) — `notes.md` gets re-cited by the next author; (D) counting intent, not diff — "4 deletions" was 7, and a missed one was critical.
