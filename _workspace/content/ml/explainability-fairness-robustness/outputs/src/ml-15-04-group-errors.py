# 집단별 비율보다 먼저 TP·FP·FN·TN과 실제 분모를 확인합니다.
# 작은 표본에서 보인 차이를 집단의 고정 특성으로 일반화하지 않습니다.
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import confusion_matrix

data_path = Path("data/group_errors.csv")
if not data_path.is_file():
    raise FileNotFoundError(f"missing data file: {data_path}")
frame = pd.read_csv(data_path, float_precision="round_trip")
required_columns = ["group", "y_true", "y_pred"]
if frame.columns.tolist() != required_columns:
    raise ValueError(f"expected columns {required_columns}, got {frame.columns.tolist()}")
if frame[required_columns].isna().any().any():
    raise ValueError("group audit CSV contains missing values")
if not pd.api.types.is_string_dtype(frame["group"]):
    raise TypeError("group must use a string dtype")
if not all(pd.api.types.is_integer_dtype(frame[column]) for column in ["y_true", "y_pred"]):
    raise TypeError("label columns must use integer dtypes")
if not np.isfinite(frame[["y_true", "y_pred"]].to_numpy(dtype=float)).all():
    raise ValueError("group audit CSV contains non-finite values")
sensitive_group = frame["group"].to_numpy()
y_true = frame["y_true"].to_numpy(dtype=int)
y_pred = frame["y_pred"].to_numpy(dtype=int)
for group in ("A", "B"):
    mask = sensitive_group == group
    tn, fp, fn, tp = confusion_matrix(
        y_true[mask], y_pred[mask], labels=[0, 1]
    ).ravel()
    print(
        f"group={group} n={mask.sum()} tp={tp} fp={fp} fn={fn} tn={tn} "
        f"tpr={tp / (tp + fn):.3f} fpr={fp / (fp + tn):.3f}"
    )
print("fixture scope: illustrative group counts; inspect support before judgment")
