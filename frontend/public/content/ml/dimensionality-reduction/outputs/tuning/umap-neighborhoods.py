"""Recompute the three measured kNN configurations in the UMAP boundary table."""

from pathlib import Path

import pandas as pd
from pandas.api.types import is_float_dtype, is_integer_dtype
from sklearn.neighbors import NearestNeighbors


# UMAP 전체가 아니라 CSV에 고정한 sklearn kNN 단계만 재현합니다.
data_path = Path("data/umap-neighborhood-points.csv")
required_columns = ["point_id", "x", "y"]
fixture = pd.read_csv(data_path)
if fixture.columns.tolist() != required_columns:
    raise ValueError("UMAP 직관 fixture 열 계약이 달라졌습니다.")
if not is_integer_dtype(fixture["point_id"]) or not all(
    is_float_dtype(fixture[name]) for name in ["x", "y"]
):
    raise TypeError("point_id는 정수, x와 y는 float dtype이어야 합니다.")
if fixture[required_columns].isna().any().any():
    raise ValueError("UMAP 직관 fixture에 결측값이 있습니다.")
points = fixture[["x", "y"]].to_numpy(dtype=float)
# query와 metric을 고정하고 이웃 수만 바꿉니다.
configs = [("local", 2), ("balanced", 3), ("broad", 4)]
for name, neighbors in configs:
    model = NearestNeighbors(n_neighbors=neighbors, metric="euclidean").fit(points)
    distances, indices = model.kneighbors(points[:1])
    print(
        f'{name} NearestNeighbors(n_neighbors={neighbors}, metric="euclidean") '
        f"ids={indices[0].tolist()} radius={distances[0, -1]:.3f} "
        f"non_self_edges={neighbors - 1}"
    )

# 세 측정 가운데 실제로 채택한 중간 계약을 코드 한 줄로 남깁니다.
chosen = NearestNeighbors(n_neighbors=3, metric="euclidean")
chosen_distances, chosen_indices = chosen.fit(points).kneighbors(points[:1])
print('chosen = NearestNeighbors(n_neighbors=3, metric="euclidean")')
print(
    f"chosen ids={chosen_indices[0].tolist()} "
    f"radius={chosen_distances[0, -1]:.3f} non_self_edges=2"
)
