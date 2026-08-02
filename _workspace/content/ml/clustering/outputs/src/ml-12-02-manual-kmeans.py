import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

OUT = Path(__file__).resolve().parents[1] / "ml-12-02-manual-kmeans" / "numpy-1.webp"
OUT.parent.mkdir(parents=True, exist_ok=True)

# 셀과 같은 여섯 점을 커밋한 CSV에서 읽고 초기 중심은 상수로 둡니다.
DATA_PATH = Path(__file__).resolve().parents[2] / "data" / "kmeans_iteration_points_6.csv"
REQUIRED_COLUMNS = ["x", "y"]
with DATA_PATH.open(encoding="utf-8", newline="") as handle:
    reader = csv.DictReader(handle)
    assert reader.fieldnames == REQUIRED_COLUMNS
    rows = list(reader)
assert len(rows) == 6 and all(row["x"] != "" and row["y"] != "" for row in rows)
X = np.array([[float(row["x"]), float(row["y"])] for row in rows], dtype=float)
assert np.isfinite(X).all()
centers = np.array([[0.0, 0.0], [8.0, 8.0]])

# 한 번의 거리·할당·평균 계산으로 갱신 중심을 재현합니다.
squared = ((X[:, None, :] - centers[None, :, :]) ** 2).sum(axis=2)
labels = squared.argmin(axis=1)
updated = np.vstack([X[labels == j].mean(axis=0) for j in range(2)])

# 시작과 끝을 함께 그려 이동 원인을 고정 이미지로 남깁니다.
fig, ax = plt.subplots(figsize=(7.2, 4.2), dpi=120)
ax.scatter(X[:, 0], X[:, 1], c=labels, cmap="tab10", s=64)
ax.scatter(centers[:, 0], centers[:, 1], marker="x", s=110, label="initial")
ax.scatter(updated[:, 0], updated[:, 1], marker="P", s=120, label="updated")
for start, end in zip(centers, updated):
    ax.annotate("", xy=end, xytext=start, arrowprops={"arrowstyle": "->"})
ax.set(xlabel="feature 1", ylabel="feature 2")
ax.legend(frameon=False)
fig.tight_layout()
fig.savefig(OUT, format="webp", dpi=120, facecolor="white")
plt.close(fig)
