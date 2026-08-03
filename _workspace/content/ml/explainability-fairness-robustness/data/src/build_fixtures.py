"""Rebuild the deterministic CSV fixtures used by ML chapter 15 notebooks."""

from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.datasets import make_classification


ROOT = Path(__file__).resolve().parents[1]


def save(name: str, frame: pd.DataFrame, *, preserve_written_decimals: bool = False) -> None:
    """Write enough float precision to preserve the measured notebook outputs."""
    float_format = None if preserve_written_decimals else "%.17g"
    frame.to_csv(ROOT / name, index=False, float_format=float_format)


X, y = make_classification(
    n_samples=240,
    n_features=4,
    n_informative=3,
    n_redundant=0,
    random_state=3,
)
save(
    "global_local_train.csv",
    pd.DataFrame(X, columns=["feature_0", "feature_1", "feature_2", "feature_3"]).assign(target=y),
)
save(
    "local_cases.csv",
    pd.DataFrame(
        [["case_0", 2.0, 0.0, 1.0], ["case_1", -1.0, 2.0, 1.0]],
        columns=["case_id", "feature_0", "feature_1", "feature_2"],
    ),
)

X, y = make_classification(
    n_samples=360,
    n_features=5,
    n_informative=3,
    n_redundant=0,
    shuffle=False,
    random_state=8,
)
save(
    "permutation_train.csv",
    pd.DataFrame(X, columns=[f"feature_{index}" for index in range(5)]).assign(target=y),
)
rng = np.random.default_rng(2)
x1 = rng.normal(size=300)
x2 = x1 * 0.9 + rng.normal(scale=0.25, size=300)
save("pdp_ale.csv", pd.DataFrame({"feature_0": x1, "feature_1": x2, "target": 2 * x1 + x2**2}))

save(
    "background_cases.csv",
    pd.DataFrame(
        [
            ["case", 2.0, 1.0, 3.0],
            ["background_0", 0.0, 0.0, 0.0],
            ["background_1", 1.0, 1.0, 1.0],
        ],
        columns=["row_type", "feature_0", "feature_1", "feature_2"],
    ),
)
rng = np.random.default_rng(4)
x1 = rng.normal(size=500)
x2 = x1 + rng.normal(scale=0.05, size=500)
noise = rng.normal(size=500)
target = (x1 + rng.normal(scale=0.5, size=500) > 0).astype(int)
save(
    "correlated_masking.csv",
    pd.DataFrame({"feature_0": x1, "feature_1": x2, "noise": noise, "target": target}),
)

save(
    "group_errors.csv",
    pd.DataFrame(
        {
            "group": ["A"] * 8 + ["B"] * 6,
            "y_true": [1, 1, 1, 0, 0, 0, 0, 0, 1, 1, 0, 0, 0, 0],
            "y_pred": [1, 1, 0, 1, 0, 0, 0, 0, 1, 0, 1, 0, 0, 0],
        }
    ),
)
save(
    "support_counts.csv",
    pd.DataFrame([["small", 8, 10], ["large", 800, 1000]], columns=["slice", "success", "total"]),
)

save(
    "fairness_gaps.csv",
    pd.DataFrame(
        {
            "group": ["A"] * 8 + ["B"] * 8,
            "y_true": [1, 1, 1, 1, 0, 0, 0, 0, 1, 1, 1, 1, 0, 0, 0, 0],
            "y_pred": [1, 1, 1, 0, 1, 0, 0, 0, 1, 1, 0, 0, 1, 1, 0, 0],
        }
    ),
)
save(
    "threshold_tradeoff.csv",
    pd.DataFrame(
        {
            "group": ["A"] * 6 + ["B"] * 6,
            "y_true": [1, 1, 1, 0, 0, 0, 1, 1, 1, 0, 0, 0],
            "probability": [0.90, 0.70, 0.55, 0.60, 0.40, 0.20, 0.75, 0.58, 0.42, 0.65, 0.35, 0.10],
        }
    ),
    preserve_written_decimals=True,
)

X, y = make_classification(
    n_samples=500,
    n_features=8,
    n_informative=5,
    n_redundant=1,
    random_state=9,
)
save(
    "robustness_stress.csv",
    pd.DataFrame(X, columns=[f"feature_{index}" for index in range(8)]).assign(target=y),
)

save(
    "harness_change_requests.csv",
    pd.DataFrame(
        {
            "request_id": [
                "REQ-101", "REQ-101",
                "REQ-102", "REQ-102", "REQ-102",
                "REQ-103", "REQ-103",
            ],
            "declared_scope": [
                "features", "features",
                "ai_system", "ai_system", "ai_system",
                "policy", "policy",
            ],
            "changed_path": [
                "features/imputation.py",
                "contracts/data_schema.json",
                "ai_system/prompt.md",
                "ai_system/retrieval_snapshot.json",
                "models/model_config.yaml",
                "serving/routing_policy.yaml",
                "evaluation/slices.yaml",
            ],
        }
    ),
)
save(
    "harness_release_manifest.csv",
    pd.DataFrame(
        {
            "component": [
                "provider_model", "prompt", "tool_schema", "corpus_snapshot",
                "embedding_model", "vector_index", "routing_ml", "eval_cases",
                "guardrail_policy",
            ],
            "champion_version": [
                "pm-2026-04", "prompt-7", "tools-3", "corpus-2026-07-24",
                "emb-2", "idx-114", "router-12", "cases-9", "guard-5",
            ],
            "candidate_version": [
                "pm-2026-04", "prompt-8", "tools-3", "corpus-2026-07-31",
                "emb-2", "idx-118", "router-13", "cases-9", "guard-5",
            ],
            "rerun_eval": [
                "forbidden_actions", "forbidden_actions", "tool_contract",
                "retrieval_recall", "index_parity", "index_parity",
                "slice_guardrail", "eval_regression", "forbidden_actions",
            ],
            "eval_status": [
                "not_required", "pass", "not_required", "pass",
                "not_required", "skipped", "fail", "not_required",
                "not_required",
            ],
        }
    ),
)
