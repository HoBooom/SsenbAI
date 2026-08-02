# 같은 계수도 사례 값과 기준점이 바뀌면 기여 방향이 달라집니다.
# 고정 fixture의 합을 비교하며 개인의 원인으로 일반화하지 않습니다.
from pathlib import Path

import numpy as np
import pandas as pd

data_path = Path("data/local_cases.csv")
if not data_path.is_file():
    raise FileNotFoundError(f"missing data file: {data_path}")
frame = pd.read_csv(data_path, float_precision="round_trip")
feature_columns = ["feature_0", "feature_1", "feature_2"]
required_columns = ["case_id", *feature_columns]
if frame.columns.tolist() != required_columns:
    raise ValueError(f"expected columns {required_columns}, got {frame.columns.tolist()}")
if frame[required_columns].isna().any().any():
    raise ValueError("case CSV contains missing values")
if not pd.api.types.is_string_dtype(frame["case_id"]):
    raise TypeError("case_id must use a string dtype")
if not all(pd.api.types.is_numeric_dtype(frame[column]) for column in feature_columns):
    raise TypeError("feature columns must be numeric")
if not np.isfinite(frame[feature_columns].to_numpy(dtype=float)).all():
    raise ValueError("case CSV contains non-finite values")
cases = frame[feature_columns].to_numpy(dtype=float)
coefficient = np.array([0.8, -0.5, 0.3])
background = np.array([0.5, 0.5, 0.5])
contributions = (cases - background) * coefficient
for index, row in enumerate(contributions):
    print(
        f"case={index} "
        f"contributions={[round(float(value), 2) for value in row]} "
        f"total={row.sum():.2f}"
    )
print("global abs:", np.abs(coefficient).tolist())
print("fixture scope: explicit linear cases; not causal or use approval")
