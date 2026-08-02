import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Circle
from sklearn.cluster import DBSCAN

OUT = Path(__file__).resolve().parents[1] / "ml-12-04-dbscan-density" / "sklearn-1.webp"
OUT.parent.mkdir(parents=True, exist_ok=True)

# 셀과 같은 두 점 구름과 외곽점을 커밋한 CSV에서 읽습니다.
DATA_PATH = Path(__file__).resolve().parents[2] / "data" / "dbscan_points_12.csv"
REQUIRED_COLUMNS = ["x", "y"]
with DATA_PATH.open(encoding="utf-8", newline="") as handle:
    reader = csv.DictReader(handle)
    assert reader.fieldnames == REQUIRED_COLUMNS
    rows = list(reader)
assert len(rows) == 12 and all(row["x"] != "" and row["y"] != "" for row in rows)
X = np.array([[float(row["x"]), float(row["y"])] for row in rows], dtype=float)
assert np.isfinite(X).all()

# 셀과 같은 이웃 계약으로 core와 noise를 재현합니다.
model = DBSCAN(
    eps=0.25, min_samples=3, metric="euclidean", algorithm="brute", n_jobs=1
).fit(X)
core_mask = np.zeros(len(X), dtype=bool)
core_mask[model.core_sample_indices_] = True
noise_mask = model.labels_ == -1

# core 이웃 원과 noise 위치를 같은 화면에 남깁니다.
fig, ax = plt.subplots(figsize=(7.2, 4.2), dpi=120)
ax.scatter(X[core_mask, 0], X[core_mask, 1], s=72, label="core")
ax.scatter(X[noise_mask, 0], X[noise_mask, 1], marker="x", s=80, label="noise (-1)")
for point in X[model.core_sample_indices_[:2]]:
    ax.add_patch(Circle(point, 0.25, fill=False, linestyle="--", color="0.5"))
ax.set_aspect("equal", adjustable="box")
ax.set(xlabel="feature 1", ylabel="feature 2")
ax.legend(frameon=False)
fig.tight_layout()
fig.savefig(OUT, format="webp", dpi=120, facecolor="white")
plt.close(fig)
