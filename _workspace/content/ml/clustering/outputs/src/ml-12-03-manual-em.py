import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

OUT = Path(__file__).resolve().parents[1] / "ml-12-03-manual-em" / "numpy-1.webp"
OUT.parent.mkdir(parents=True, exist_ok=True)

# 셀과 같은 일곱 점을 커밋한 CSV에서 읽고 평균·분산·가중치는 상수로 둡니다.
DATA_PATH = Path(__file__).resolve().parents[2] / "data" / "manual_em_points_7.csv"
REQUIRED_COLUMNS = ["x"]
with DATA_PATH.open(encoding="utf-8", newline="") as handle:
    reader = csv.DictReader(handle)
    assert reader.fieldnames == REQUIRED_COLUMNS
    rows = list(reader)
assert len(rows) == 7 and all(row["x"] != "" for row in rows)
X = np.array([float(row["x"]) for row in rows], dtype=float)
assert np.isfinite(X).all()
means = np.array([0.0, 4.0])
variance = np.array([1.44, 1.44])
weights = np.array([0.5, 0.5])

# 밀도에 가중치를 곱하고 행별로 정규화합니다.
density = np.exp(-0.5 * (X[:, None] - means) ** 2 / variance)
density /= np.sqrt(2 * np.pi * variance)
weighted = density * weights
responsibility = weighted / weighted.sum(axis=1, keepdims=True)

# 두 책임도 곡선과 0.5 경계를 고정 캔버스에 그립니다.
fig, ax = plt.subplots(figsize=(7.2, 4.2), dpi=120)
ax.plot(X, responsibility[:, 0], marker="o", label="component 0")
ax.plot(X, responsibility[:, 1], marker="s", label="component 1")
ax.axhline(0.5, color="0.6", linestyle="--", linewidth=1)
ax.set(xlabel="x", ylabel="responsibility", ylim=(-0.03, 1.03))
ax.legend(frameon=False)
fig.tight_layout()
fig.savefig(OUT, format="webp", dpi=120, facecolor="white")
plt.close(fig)
