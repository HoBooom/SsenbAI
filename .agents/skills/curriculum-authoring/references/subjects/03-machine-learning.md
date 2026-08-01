# Subject Guide ③: Machine Learning (subject.v1)

Read before authoring. Common specs: SKILL.md §5 + `docs/content-schema.md`. Track standard: `ml-track.md` (v2 — note its single-variant override for `ml.*` lessons).

## Goal & reader
Understanding "learning as a problem" + internalizing the practitioner workflow (preprocess→train→evaluate→improve). **Home turf of diagnostic judgment items** — the strategy doc's flagship example (train 98% / val 61%) belongs here. Personas A/B's core gap.

## Stack profile
- Practice: `sklearn` (primary) + `xgboost`.
- Principle cells (owned): **gradient-descent step · loss computation (numpy)**. Tree families: no scratch — "read the split logic" cells instead.
- Tabs: **banned** — principle vs practice cells have different goals (no cell-level 1:1). **Reproducing sklearn in numpy = rejection.**
- Execution fully STATIC.

## Cells
Standard rhythm: concept (principle) → principle cell (numpy one step) → concept (practice uses libraries) → practice cell (sklearn) → practice cell (pipeline).
Representative: `ColumnTransformer`+`Pipeline` assembly · **train_test_split → fit → transform ordering** ("fit preprocessing on train only" — the invariant IS the problem) · CV setup · XGBoost params + early stopping (eval_set = val) · GD update assembly (`w -= lr * grad`).

## Outputs
Metrics = **measured, seed-fixed, reproduction command required** (plausible invented numbers rejected) · confusion matrix = table · feature importance = numbers. Realistic-range gate applies.

## Distractor veins (medium) — richest in the program
Scaler fit **before** split (leakage) · early stopping / tuning on test · accuracy on imbalanced data · `fit_transform` on test. Practice mistakes ARE the distractors — reuse the same veins for error cells (fix it) and items (spot it). **Leakage in an answer block = critical rejection.**

## Assessment points
`next_prompt_choice`: the flagship train-98/val-61 scenario. `data_eval_judgment`: leakage, metric choice under imbalance, random split on time series. `ai_code_verification`: flaws in GPT training code. Expect this subject's tags to dominate the diagnostic bank.

## Production Lens
**XGBoost credit-scoring/churn pipeline** (strategy-named) — feature pipeline + batch inference. Preview of ⑩; general ops practice belongs to ⑩ (no duplication).

## Graph links
GD/loss → math (calculus·optimization; multi-view). Evaluation/validation ← referenced by ④⑤⑥.

## Rejection causes
sklearn-in-numpy · tab pairing · unreproducible metrics · leakage in answer blocks (critical) · tree scratch implementations.

## Timing
MVP Beta (2026.08): ⑩ learning-as-problem · ⑪ linear/logistic · ⑫ evaluation/validation · ⑬ XGBoost/LightGBM.
