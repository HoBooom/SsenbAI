"""Rebuild `routing_cases.csv`, the deterministic routing fixture used by ML 15.7.

Educational audit fixture only. These rows are NOT an extract of Adult, WDBC or any
real support-ticket corpus; they exist so that the 15.7 cells can practise
`pd.read_csv` -> schema check -> policy evaluation without network access.

Rebuild from the repository root with:

    python3 _workspace/content/ml/explainability-fairness-robustness/data/src/build_routing_cases.py
"""

from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]

rng = np.random.default_rng(15007)
n = 240

ml_risk = np.round(rng.beta(2.0, 3.2, size=n), 3)
rule_blocked = rng.random(n) < 0.06
retrieval_ok = rng.random(n) < 0.88
p_high = 1.0 / (1.0 + np.exp(-6.0 * (ml_risk - 0.55)))
high_risk_actual = (rng.random(n) < p_high).astype(int)
channel = rng.choice(["web", "app", "email"], size=n, p=[0.45, 0.35, 0.20])

frame = pd.DataFrame(
    {
        "case_id": [f"case_{index:03d}" for index in range(n)],
        "channel": channel,
        "rule_blocked": rule_blocked,
        "ml_risk": ml_risk,
        "retrieval_ok": retrieval_ok,
        "high_risk_actual": high_risk_actual,
    }
)
frame.to_csv(ROOT / "routing_cases.csv", index=False)
print("wrote", ROOT / "routing_cases.csv", frame.shape)
