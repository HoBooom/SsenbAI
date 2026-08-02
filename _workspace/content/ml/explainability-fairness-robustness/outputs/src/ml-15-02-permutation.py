# held-out 열을 반복해 섞고 성능 하락의 평균과 변동을 함께 봅니다.
# 작은 음수는 유해한 특징이 아니라 이 fixture의 측정 변동으로 읽습니다.
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.inspection import permutation_importance
from sklearn.model_selection import train_test_split

data_path = Path("data/permutation_train.csv")
if not data_path.is_file():
    raise FileNotFoundError(f"missing data file: {data_path}")
frame = pd.read_csv(data_path, float_precision="round_trip")
feature_columns = [f"feature_{index}" for index in range(5)]
required_columns = [*feature_columns, "target"]
if frame.columns.tolist() != required_columns:
    raise ValueError(f"expected columns {required_columns}, got {frame.columns.tolist()}")
if frame[required_columns].isna().any().any():
    raise ValueError("permutation CSV contains missing values")
if not all(pd.api.types.is_numeric_dtype(frame[column]) for column in feature_columns):
    raise TypeError("feature columns must be numeric")
if not pd.api.types.is_integer_dtype(frame["target"]):
    raise TypeError("target must use an integer dtype")
numeric_columns = [*feature_columns, "target"]
if not np.isfinite(frame[numeric_columns].to_numpy(dtype=float)).all():
    raise ValueError("permutation CSV contains non-finite values")
X = frame[feature_columns].to_numpy(dtype=float)
y = frame["target"].to_numpy(dtype=int)
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.35, stratify=y, random_state=2
)
model = RandomForestClassifier(
    n_estimators=80, max_depth=5, random_state=0, n_jobs=1
).fit(X_train, y_train)
result = permutation_importance(
    model, X_test, y_test, n_repeats=8,
    random_state=0, n_jobs=1, scoring="accuracy"
)
print("baseline:", f"{model.score(X_test, y_test):.3f}")
print("importance mean:", [
    round(float(value), 3) for value in result.importances_mean
])
print("importance std:", [
    round(float(value), 3) for value in result.importances_std
])
print("fixture scope: measured held-out synthetic; not causal importance")
