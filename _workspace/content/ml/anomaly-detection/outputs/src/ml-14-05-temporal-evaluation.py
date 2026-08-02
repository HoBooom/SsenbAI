"""ml-14-05-temporal-evaluation 셀의 결정론적 그림을 재현합니다."""
from __future__ import annotations

import matplotlib

matplotlib.use("Agg")

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest

DPI = 150
OUT = Path(__file__).resolve().parents[1] / "ml-14-05-temporal-evaluation" / "sklearn-1.webp"

plt.rcParams["font.family"] = ["AppleGothic", "NanumGothic", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

DATA_PATH = Path(__file__).resolve().parents[2] / "data" / "14-05-evaluation-windows.csv"
REQUIRED_COLUMNS = [
    "fixture", "event_id", "event_time", "machine",
    "feature_1", "feature_2", "fault", "label_available_at",
]
data = pd.read_csv(DATA_PATH, float_precision="round_trip")
missing = sorted(set(REQUIRED_COLUMNS) - set(data.columns))
if missing:
    raise ValueError(f"missing columns: {missing}")
data["event_time"] = pd.to_datetime(data["event_time"], utc=True, errors="raise")
past = data.loc[data["fixture"].eq("past_normal"), REQUIRED_COLUMNS].copy()
future = data.loc[data["fixture"].eq("future_locked"), REQUIRED_COLUMNS].copy()
if len(past) != 200 or len(future) != 100:
    raise ValueError("expected 200 past rows and 100 future rows")
if past[["event_time", "machine", "feature_1", "feature_2"]].isna().any().any():
    raise ValueError("past_normal fixture contains missing inputs")
if future[REQUIRED_COLUMNS].isna().any().any():
    raise ValueError("future_locked fixture contains missing values")
for col in ["feature_1", "feature_2"]:
    if not pd.api.types.is_numeric_dtype(data[col]):
        raise TypeError(f"{col} must be numeric")
if not past["label_available_at"].eq("not_applicable").all():
    raise ValueError("past_normal labels must remain not_applicable")
X_past_normal = past[["feature_1", "feature_2"]].to_numpy(dtype=float)
X_future = future[["feature_1", "feature_2"]].to_numpy(dtype=float)
if not np.isfinite(X_past_normal).all() or not np.isfinite(X_future).all():
    raise ValueError("temporal feature values must be finite")
# detector는 과거 정상 window에만 fit해 미래 label이 경계에 새지 않게 합니다.
model = IsolationForest(
    n_estimators=100, max_samples=128, contamination="auto",
    random_state=0, n_jobs=1
).fit(X_past_normal)
future_score = -model.score_samples(X_future)
# score가 큰 열 건을 먼저 조사하고 순위를 잠근 뒤에만 CSV의 성숙 label 열을 엽니다.
selected = np.argsort(-future_score)[:10]
label_time = pd.to_datetime(
    future["label_available_at"], utc=True, errors="raise"
)
if not (label_time > future["event_time"]).all():
    raise ValueError("future labels must become available after event_time")
if not pd.api.types.is_numeric_dtype(future["fault"]):
    raise TypeError("fault must be numeric")
fault = future["fault"].to_numpy(dtype=float)
if not np.isfinite(fault).all():
    raise ValueError("future fault labels must be finite")
y_future = fault.astype(int)
print("top10 faults:", int(y_future[selected].sum()))
print("precision@10:", f"{y_future[selected].mean():.3f}")
print("recall@10:", f"{y_future[selected].sum() / y_future.sum():.3f}")
print("selected indices:", selected.tolist())

# 미래 score·잠긴 top-10·성숙 label 구간만 한 축에서 검산합니다.
fig, ax = plt.subplots(figsize=(8.0, 4.0))
future_index = np.arange(len(X_future))
ax.scatter(future_index, future_score, s=24, color="#8792A2", label="future score")
ax.scatter(selected, future_score[selected], s=68, facecolors="none", edgecolors="#F06B4F",
           linewidths=1.8, label="top-10 review")
ax.axvspan(89.5, 99.5, color="#FDE1DA", alpha=0.75, label="성숙 fault label 10건")
ax.set(xlabel="잠긴 미래 window의 행 index", ylabel="anomaly score (확률 아님)", title="과거에 fit하고 미래 순위를 잠근 뒤 label을 엽니다")
ax.legend(frameon=False, loc="upper left")
ax.grid(axis="y", color="#E8E1D8", linewidth=0.8)
fig.tight_layout()

OUT.parent.mkdir(parents=True, exist_ok=True)
fig.savefig(OUT, dpi=DPI, facecolor="white")
print(f"wrote {OUT}")
