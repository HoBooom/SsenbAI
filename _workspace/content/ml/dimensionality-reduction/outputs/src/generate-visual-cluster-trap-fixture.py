"""Regenerate the synthetic projection-trap rows committed for ML chapter 13.

The learner cells load the materialized CSV. This source records how the
educational fixture was produced; it is not an observed real-world dataset.
"""

from pathlib import Path

import numpy as np
import pandas as pd


rng = np.random.default_rng(42)
original = rng.normal(size=(100, 8))
labels = np.repeat([0, 1], 50)
pretty = np.c_[
    labels * 5 + rng.normal(0, 0.2, 100),
    rng.normal(0, 0.2, 100),
]

fixture = pd.DataFrame(
    original,
    columns=[f"original_{column}" for column in range(8)],
)
fixture.insert(0, "point_id", np.arange(len(fixture)))
fixture["label"] = labels
fixture["map_x"] = pretty[:, 0]
fixture["map_y"] = pretty[:, 1]

output_path = Path("data/visual-cluster-trap.csv")
output_path.parent.mkdir(parents=True, exist_ok=True)
fixture.to_csv(output_path, index=False, float_format="%.17g")
print(f"wrote {len(fixture)} rows to {output_path}")
