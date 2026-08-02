import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from sklearn.cluster import KMeans
from sklearn.metrics import adjusted_rand_score

OUT = Path(__file__).resolve().parents[1] / "ml-12-05-kmeans-stability" / "sklearn-1.webp"
OUT.parent.mkdir(parents=True, exist_ok=True)

# 셀과 같은 seed 12의 90행 fixture를 커밋한 CSV에서 읽습니다.
DATA_PATH = Path(__file__).resolve().parents[2] / "data" / "kmeans_stability_points_90.csv"
REQUIRED_COLUMNS = ["x", "y"]
with DATA_PATH.open(encoding="utf-8", newline="") as handle:
    reader = csv.DictReader(handle)
    assert reader.fieldnames == REQUIRED_COLUMNS
    rows = list(reader)
assert len(rows) == 90 and all(row["x"] != "" and row["y"] != "" for row in rows)
X = np.array([[float(row["x"]), float(row["y"])] for row in rows], dtype=float)
assert np.isfinite(X).all()

# 데이터는 고정하고 초기화 seed만 네 값으로 바꿉니다.
seeds = [1, 2, 3, 4]
labels = [
    KMeans(3, init="random", n_init=1, random_state=seed, algorithm="lloyd")
    .fit(X).labels_
    for seed in seeds
]
ari_matrix = np.array([
    [adjusted_rand_score(left, right) for right in labels]
    for left in labels
])

# 모든 seed 쌍을 한 행렬에 그려 가장 약한 비교를 드러냅니다.
fig, ax = plt.subplots(figsize=(7.2, 4.2), dpi=120)
image = ax.imshow(ari_matrix, vmin=0, vmax=1, cmap="Blues")
for row in range(len(seeds)):
    for col in range(len(seeds)):
        color = "white" if ari_matrix[row, col] > 0.93 else "black"
        ax.text(
            col, row, f"{ari_matrix[row, col]:.3f}",
            ha="center", va="center", color=color,
        )
ax.set(xticks=range(4), yticks=range(4), xticklabels=seeds, yticklabels=seeds, xlabel="seed", ylabel="seed")
fig.colorbar(image, ax=ax, label="ARI")
fig.tight_layout()
fig.savefig(OUT, format="webp", dpi=120, facecolor="white")
plt.close(fig)
