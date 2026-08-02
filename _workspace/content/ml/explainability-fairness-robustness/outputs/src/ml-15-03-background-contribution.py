# SHAP did not run: 설치되지 않은 패키지 결과를 흉내 내지 않습니다.
# 두 background의 명시적 선형 기여를 계산한 결정론적 시뮬레이션입니다.
from pathlib import Path

import numpy as np
import pandas as pd

# Explicit linear contribution simulation; SHAP did not run.
data_path = Path("data/background_cases.csv")
if not data_path.is_file():
    raise FileNotFoundError(f"missing data file: {data_path}")
frame = pd.read_csv(data_path, float_precision="round_trip")
feature_columns = ["feature_0", "feature_1", "feature_2"]
required_columns = ["row_type", *feature_columns]
if frame.columns.tolist() != required_columns:
    raise ValueError(f"expected columns {required_columns}, got {frame.columns.tolist()}")
if frame[required_columns].isna().any().any():
    raise ValueError("background CSV contains missing values")
if not pd.api.types.is_string_dtype(frame["row_type"]):
    raise TypeError("row_type must use a string dtype")
if not all(pd.api.types.is_numeric_dtype(frame[column]) for column in feature_columns):
    raise TypeError("feature columns must be numeric")
if not np.isfinite(frame[feature_columns].to_numpy(dtype=float)).all():
    raise ValueError("background CSV contains non-finite values")
x = frame.loc[frame["row_type"] == "case", feature_columns].to_numpy(dtype=float)[0]
backgrounds = frame.loc[frame["row_type"].str.startswith("background_"), feature_columns].to_numpy(dtype=float)
coefficient = np.array([1.2, -0.7, 0.4])
for index, background in enumerate(backgrounds):
    contribution = coefficient * (x - background)
    print(
        f"background={index} "
        f"contributions={[round(float(value), 2) for value in contribution]} "
        f"delta={contribution.sum():.2f}"
    )
print("prediction:", f"{coefficient @ x:.2f}")
print("execution boundary: SHAP did not run; explicit deterministic simulation")
