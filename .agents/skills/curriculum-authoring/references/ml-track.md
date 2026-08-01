# ML Track Standard (ml-track) — v2 (2026-07-24, user-confirmed)

Load for every `ml.*` lesson. Common specs: SKILL.md + `docs/content-schema.md`; subject depth: `subjects/03-machine-learning.md`; inherits math-track §2/§2b (structure, hook, rhythm), visualization-standard §6 (state paragraphs), programming-data-track §4 (code comments/annotations) · §5 (AI-dialogue format).

## v2 overrides (take precedence below)

1. **Canonical source material** = `/Users/hobongs/Desktop/ssenbai_학습자료/기계학습/` (18 chapters · 113 sections). TOC canon = curriculum.json ml track (the old 10-chapter table is dead).
2. **Single-variant practice cells**: easy/medium/hard variants and distractors abolished for this track. Author the material's `full_solution`·`slots`·`block_split`·`static_output` under the **single `variants.easy` key** (platform fallback + graduation-bar hiding shipped 2026-07-24). `hints` optional, `reveal_on_complete: false`. Block contracts stay in force (inline blocks == slot answers · unique anchors · document order / full-reconstruction: 1 slot, join == full_solution).
3. **Hook label**: sections open with `어디에 쓰이나요?` (replaces `AI 어디에 쓰이나요?`). TL;DR/왜 배우나요? follow the material — don't invent lines the material lacks.
4. **Render ALL designed visuals** (user-confirmed): every section's 5–6 designed visuals get built, following each design's placement/goal/representation/fixed-vs-varying/observation/reproducibility/accessibility/source spec. 2D = self-contained HTML; numeric plots = path C (`mplsvg.py`); hand-coordinate SVG plots rejected; 3D = plotly auto-rotate; `mathcheck` exit 0 when numbers appear; no new `frames`.
5. **No assessment items** in this phase (material policy; separate later stage).
6. **Data follows the material's per-chapter data/license decisions** (e.g. ch.4 California rows withheld → Concrete substitute). No data outside the material.

## 1. Track identity — ownership

- Owns: **"learning as a problem"** — generalization, overfitting, evaluation, validation, model selection, leakage, and practitioner ML-workflow judgment (preprocess→train→evaluate→improve→operate).
- Does not own (link, don't re-teach): calculus/gradient/probability principles → math track; python/numpy/pandas/SQL and verification habits → programming track. Connect via `related_lessons` + one bridging sentence. Neural nets belong to the DL subject (only a "bridge" teaser at ch.9's end).

## 2. Concept narrative standards

- **Formula 6-step (hard rule)** — any section introducing a formula follows: ① problem & intuition → ② geometric/visual meaning (visual block) → ③ formula + symbol meanings (formula block, symbol table) → ④ small hand-computable numeric example → ⑤ code/real-data application → ⑥ common misconceptions & judgment criteria. Formula-only exposition is rejected.
- **Usage-status declaration (chapter intro)** — right after the ch.1-section hook, declare the technique's current standing: `활발히 사용` / `조건부 사용(조건 명시)` / `역사적·교육적`, with 2–4 sentences of grounds (domains, data scale, cost, interpretability, ops). Verify with WebSearch at authoring time; record sources in notes.md. "Old ⇒ unused" assertions are rejected.
- **History narrative** (ch.9 + where relevant): prior approach → arrival → what it solved → its limits → successors → current position. Never reduce evolution to a performance ranking — compare data needs, train/infer cost, interpretability, implementation difficulty, latency, maintainability (table encouraged).
- **Fact vs interpretation** — performance/usage claims need sources; author interpretation is marked ("~로 볼 수 있습니다").

## 3. Real-data standard

Fully STATIC and self-contained, but embed **verified small extracts of public datasets** as in-cell generation code. Approved: Online Retail II (CC BY 4.0), Palmer Penguins (CC0), California Housing (sklearn), UCI Adult (CC BY 4.0), Bike Sharing (CC BY 4.0). New datasets: record source/license/scale/traits/quality-issues/PII risk in notes.md. Extracts must be **actual rows** (tens–hundreds; invented values banned; extraction script+seed in notes.md). The chapter's data-introducing section carries a data card (source, license, extract vs full scale, known quality issues). All metrics are seed-fixed measured values with a reproduction command in notes.md — plausible invented numbers are rejected.

## 4. Pipeline scope

The full 12-step flow completes only in ch.7 and ch.10; other chapters go only as far as their goal needs. Each step pairs code with **the practitioner's decision and why** (options, trade-offs). Ch.10 general-ops depth belongs to subject ⑩ (no duplicate authoring).

## 5. Visuals — ML-specific rules

- **Only track where continuous controls are allowed** — and only when continuous cause-effect IS the learning point (threshold ↔ confusion-matrix sync, decision boundary, GD steps, tree splits). Static comparison → state buttons. Determinism always.
- **Observation spec (hard rule)**: `visual.body_md` states ① what this makes the learner understand ② what varies ③ what to observe; include control instructions.
- Numbers bind to the body — fixtures hardcoded in the asset must match body commentary.
- Metrics/importances as plots → path C (sorted bars, learning curves, ROC, calibration); confusion matrix/contract tables → path A number grids. Chart images as cell outputs stay banned (numeric output instead).

## 6. Practice cells (subjects/03 is canon)

- Stacks: `sklearn` (primary) + `xgboost`; principle cells only `numpy`. **Re-implementing sklearn in numpy = rejection**; no tab pairing; no tree scratch implementations ("read the split logic" cells instead).
- Standard rhythm: concept (principle) → principle cell (numpy one step) → concept (practice uses libraries) → practice cell (sklearn) → practice cell (pipeline).
- Flow comments + type annotations (programming-data-track §4) from the start.
- Flow-style notebooks allowed (data-embedding first cell, later cells inherit state; verify by concatenated execution).
- Outputs: measured metric numbers; confusion matrix = table; feature importance = numbers.

## 7. 2026 AI collaboration

Not a standalone trend section — placed at real problem-solving points (format per programming-data-track §5). Minimum: ch.5 "find leakage in AI-written training code," ch.7 "tuning request + result verification," ch.10 "automate vs human-judge + data leak/bias/copyright/security risks." Generalize product names ("AI 코딩 도구").

## 8. Concept-tag ledger (canonical until a separate dictionary lands)

Mint kebab-case `ml.{slug}`; leader merges after authoring. Ledger: anomaly-detection bagging baseline-comparison baseline-model batch-inference churn-definition class-imbalance cluster-selection clustering coefficient-interpretation confusion-matrix cross-entropy cross-validation data-drift data-leakage decision-boundary decision-tree early-stopping eda-for-modeling ensemble-selection error-analysis feature-importance feature-scaling generalization gradient-boosting gradient-descent imbalanced-metrics impurity information-gain kmeans knn label-delay learning-rate model-monitoring model-selection model-serving mse naive-bayes odds-ratio overfitting pca pipeline pr-auc precision-recall preprocessing-fit-transform probability-output problem-definition problem-types psi random-forest realtime-inference regularization representation-learning responsible-ai retraining roc-pr sigmoid silhouette supervised-learning svm threshold threshold-tuning train-test-split train-val-split training-serving-skew unsupervised-evaluation validation-gate xgboost

## 9. Review checklist (rejection causes)

subjects/03 §9 (sklearn-in-numpy, tab pairing, unreproducible metrics, leakage in answer blocks, tree scratch) + inherited math/programming rules, plus: formula 6-step violations (formula-only, no numeric example) · missing/unsourced usage-status declaration · history reduced to rankings · invented data values or unverified licenses · non-deterministic SVG interactions, external refs, missing observation spec · full deployment pipeline forced into chapters that don't need it · re-teaching math/programming track material (§1).

### Pilot rulings (2026-07-23, override §2–§6 where conflicting)

1. Workflow sections (pipeline assembly, coefficient reading) may have 0 visuals — the 6-step's visual stage binds only to formula-introducing sections.
2. Scratch scope: beyond GD-step/loss, any numpy cell exposing **the learning mechanism itself** (e.g. forward linear combination) qualifies; test = "mechanism exposure, not sklearn API reproduction."
3. Flow-style notebooks allowed (see §6).
