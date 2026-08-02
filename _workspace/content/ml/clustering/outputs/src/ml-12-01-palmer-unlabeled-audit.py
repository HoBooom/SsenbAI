import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler

OUT = Path(__file__).resolve().parents[1] / "ml-12-01-palmer-unlabeled-audit" / "sklearn-1.webp"
OUT.parent.mkdir(parents=True, exist_ok=True)

# 셀과 같은 Palmer 실제 12행을 커밋한 CSV에서 읽습니다.
DATA_PATH = Path(__file__).resolve().parents[2] / "data" / "palmer_penguins_12.csv"
REQUIRED_COLUMNS = [
    "species", "bill_length_mm", "bill_depth_mm", "flipper_length_mm", "body_mass_g"
]
with DATA_PATH.open(encoding="utf-8", newline="") as handle:
    reader = csv.DictReader(handle)
    assert reader.fieldnames == REQUIRED_COLUMNS
    rows = list(reader)
assert len(rows) == 12
assert all(row["species"] and all(row[name] != "" for name in REQUIRED_COLUMNS[1:]) for row in rows)
X = np.array(
    [[float(row[name]) for name in REQUIRED_COLUMNS[1:]] for row in rows],
    dtype=float,
)
assert np.isfinite(X).all()

# 셀과 같은 전처리·모델 설정으로 비서열 cluster ID를 재현합니다.
Z = StandardScaler().fit_transform(X)
labels = KMeans(
    n_clusters=3, n_init=20, random_state=12, algorithm="lloyd"
).fit_predict(Z)

# 두 축에 모델 분할을 그리고 고정 크기의 흰 캔버스로 저장합니다.
fig, ax = plt.subplots(figsize=(7.2, 4.2), dpi=120)
for cluster_id in sorted(set(labels)):
    mask = labels == cluster_id
    ax.scatter(Z[mask, 0], Z[mask, 3], s=64, label=f"cluster {cluster_id}")
ax.set(xlabel="standardized bill length", ylabel="standardized body mass")
ax.legend(frameon=False)
fig.tight_layout()
fig.savefig(OUT, format="webp", dpi=120, facecolor="white")
plt.close(fig)
