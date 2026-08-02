# Fairlearn did not run: 명시적 count에서 세 비율을 직접 계산합니다.
# 선택률 차이 0이 TPR·FPR parity나 공정성 승인을 뜻하지 않습니다.
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import confusion_matrix

data_path = Path("data/fairness_gaps.csv")
if not data_path.is_file():
    raise FileNotFoundError(f"missing data file: {data_path}")
frame = pd.read_csv(data_path, float_precision="round_trip")
required_columns = ["group", "y_true", "y_pred"]
if frame.columns.tolist() != required_columns:
    raise ValueError(f"expected columns {required_columns}, got {frame.columns.tolist()}")
if frame[required_columns].isna().any().any():
    raise ValueError("fairness CSV contains missing values")
if not pd.api.types.is_string_dtype(frame["group"]):
    raise TypeError("group must use a string dtype")
if not all(pd.api.types.is_integer_dtype(frame[column]) for column in ["y_true", "y_pred"]):
    raise TypeError("label columns must use integer dtypes")
if not np.isfinite(frame[["y_true", "y_pred"]].to_numpy(dtype=float)).all():
    raise ValueError("fairness CSV contains non-finite values")
group = frame["group"].to_numpy()
y_true = frame["y_true"].to_numpy(dtype=int)
y_pred = frame["y_pred"].to_numpy(dtype=int)
metrics = {}
for name in ("A", "B"):
    mask = group == name
    tn, fp, fn, tp = confusion_matrix(
        y_true[mask], y_pred[mask], labels=[0, 1]
    ).ravel()
    metrics[name] = {
        "selection": y_pred[mask].mean(),
        "tpr": tp / (tp + fn),
        "fpr": fp / (fp + tn),
    }
    print(name, {key: round(float(value), 3) for key, value in metrics[name].items()})
print("dp difference:", f"{metrics['A']['selection'] - metrics['B']['selection']:.3f}")
print("tpr difference:", f"{metrics['A']['tpr'] - metrics['B']['tpr']:.3f}")
print("fpr difference:", f"{metrics['A']['fpr'] - metrics['B']['fpr']:.3f}")
print("execution boundary: Fairlearn did not run; explicit count simulation")
