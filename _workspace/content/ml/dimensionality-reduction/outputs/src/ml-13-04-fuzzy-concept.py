import numpy as np
import pandas as pd
from pandas.api.types import is_float_dtype, is_integer_dtype
from pathlib import Path
from sklearn.neighbors import NearestNeighbors

# 교육용 다섯 점을 CSV에서 읽고 UMAP 전체가 아닌 kNN 단계만 분리합니다.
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
model = NearestNeighbors(n_neighbors=3).fit(P)
dist, index = model.kneighbors(P)
# exp(-d)는 거리 감소 직관용이며 UMAP 공식 membership은 아닙니다.
weights = np.exp(-dist[0, 1:])
# query 0의 이웃 ID·거리·가중치를 함께 확인합니다.
print(index[0].tolist())
print(dist[0].round(3).tolist())
print(weights.round(3).tolist())
