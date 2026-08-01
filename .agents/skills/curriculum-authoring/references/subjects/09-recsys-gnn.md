# Subject Guide ⑨: RecSys·GNN (subject.v1)

Read before authoring. Common specs: SKILL.md §5 + `docs/content-schema.md`.

## Goal & reader
The principles of personalization (matrix factorization, embeddings) + practical recommender-system structure sense.

## Stack profile
- Practice: `numpy` (MF) · `pandas` (behavior-log handling — links to ①) · `pytorch` (embedding training).
- Principle cells (owned): **matrix factorization (user×item → latent factors) · embedding dot product = preference score.**
- Specialist libraries: **PyG/implicit NOT adopted** (confirmed — weight outweighs utility; branch stays thin). Not in the stack enum.
- Tabs banned. Execution fully STATIC.

## Cells
User-item matrix construction (pandas pivot from behavior logs) · MF update step (numpy: error → latent-factor update) · embedding training loop (pytorch: lookup → dot → loss → update) · Top-K generation (score → sort → **exclude already-consumed items** — the missing-exclusion block makes a good problem).

## Outputs
Recommendation lists = table · similarity matrices = table · training logs = stream. Measured, seed/data fixed.

## Distractor veins (medium)
Missing consumed-item exclusion · popularity-score summing without normalization (popularity bias intact) · looking up users absent from train (cold start unhandled).

## Assessment points
`data_eval_judgment`: popularity bias (recommendations = bestsellers only), offline precision@K vs online outcome gaps. `pipeline_judgment`: cold-start fallbacks (content-based vs popularity), retraining cadence.

## Production Lens
**Batch-inference recommender architecture** (strategy-named) — "precompute all users nightly" (batch vs realtime). General ops practice → ⑩.

## Graph links
MF → math (linear algebra; multi-view). Embeddings ↔ ④⑤. Behavior logs → ①. GNN starts as concept-level intro (graph = relational data); depth deferred.

## Rejection causes
Unadopted libraries (PyG/implicit) · popularity-bias pattern in an answer · unreproducible recommendations.

## Timing
Post-v1 branch. Diagnostic-tag coverage constraint applies.
