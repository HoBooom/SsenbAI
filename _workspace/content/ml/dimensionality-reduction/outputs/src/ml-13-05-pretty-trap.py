import pandas as pd
from pandas.api.types import is_float_dtype, is_integer_dtype
from pathlib import Path
from sklearn.manifold import trustworthiness
from sklearn.metrics import silhouette_score

# 원공간과 인위적 2D 배치를 교육용 CSV에서 함께 읽습니다.
data_path = Path("data/visual-cluster-trap.csv")
feature_columns = [f"original_{column}" for column in range(8)]
required_columns = ["point_id", *feature_columns, "label", "map_x", "map_y"]
fixture = pd.read_csv(data_path)
if fixture.columns.tolist() != required_columns:
    raise ValueError("시각 함정 fixture 열 계약이 달라졌습니다.")
if not is_integer_dtype(fixture["point_id"]) or not is_integer_dtype(fixture["label"]):
    raise TypeError("point_id와 label은 정수 dtype이어야 합니다.")
if not all(is_float_dtype(fixture[name]) for name in [*feature_columns, "map_x", "map_y"]):
    raise TypeError("원공간 특성과 2D 좌표는 float dtype이어야 합니다.")
if fixture[required_columns].isna().any().any():
    raise ValueError("시각 함정 fixture에 결측값이 있습니다.")
X_original = fixture[feature_columns].to_numpy(dtype=float)
labels = fixture["label"].to_numpy()
# 2차원에만 분리가 있는지 CSV의 두 좌표 열로 검산합니다.
Z_pretty = fixture[["map_x", "map_y"]].to_numpy(dtype=float)
# 같은 그림을 2D 분리와 원공간 이웃 보존으로 따로 판정합니다.
print(f"silhouette {silhouette_score(Z_pretty, labels):.3f}")
print(f"trust {trustworthiness(X_original, Z_pretty, n_neighbors=5):.3f}")
