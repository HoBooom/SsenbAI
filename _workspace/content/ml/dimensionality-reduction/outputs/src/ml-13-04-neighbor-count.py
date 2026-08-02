import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from pandas.api.types import is_float_dtype, is_integer_dtype
from pathlib import Path
from sklearn.neighbors import NearestNeighbors

plt.rcParams["font.family"] = "Apple SD Gothic Neo"
plt.rcParams["axes.unicode_minus"] = False

# 같은 CSV 좌표와 query를 검증해 이웃 수 k의 영향만 봅니다.
data_path = Path("data/umap-neighborhood-points.csv")
required_columns = ["point_id", "x", "y"]
points = pd.read_csv(data_path)
if points.columns.tolist() != required_columns:
    raise ValueError("UMAP 직관 fixture 열 계약이 달라졌습니다.")
if not is_integer_dtype(points["point_id"]) or not all(
    is_float_dtype(points[name]) for name in ["x", "y"]
):
    raise TypeError("point_id는 정수, x와 y는 float dtype이어야 합니다.")
if points[required_columns].isna().any().any():
    raise ValueError("UMAP 직관 fixture에 결측값이 있습니다.")
P = points[["x", "y"]].to_numpy(dtype=float)
rows = []
# k가 늘 때 선택되는 ID와 가장 먼 이웃 반경을 함께 기록합니다.
for k in [2, 3, 4]:
    dist, index = NearestNeighbors(n_neighbors=k).fit(P).kneighbors(P[:1])
    rows.append((k, index[0].tolist(), float(dist[0, -1])))
    print(k, index[0].tolist(), f"radius={dist[0, -1]:.3f}")
# 반경 증가가 넓은 구조를 포함하는 비용임을 그림으로 확인합니다.
fig, ax = plt.subplots(figsize=(9.6, 5.6), dpi=100)
ax.plot([row[0] for row in rows], [row[2] for row in rows], marker="o", linewidth=2, color="#2a6fdb")
ax.set(xticks=[2, 3, 4], xlabel="이웃 수 k", ylabel="query 반경", title="k가 커지면 국소 이웃 범위가 넓어집니다")
ax.grid(alpha=0.25)
fig.patch.set_facecolor("white")
out_path = Path("outputs/ml-13-04-neighbor-count/sklearn-1.webp")
out_path.parent.mkdir(parents=True, exist_ok=True)
fig.savefig(out_path, format="webp", facecolor="white")
plt.close(fig)
