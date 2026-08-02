"""ml-14-04-alert-budget 셀의 결정론적 그림을 재현합니다."""
from __future__ import annotations

import matplotlib

matplotlib.use("Agg")

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

DPI = 150
OUT = Path(__file__).resolve().parents[1] / "ml-14-04-alert-budget" / "numpy-1.webp"

plt.rcParams["font.family"] = ["AppleGothic", "NanumGothic", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

DATA_PATH = Path(__file__).resolve().parents[2] / "data" / "14-04-score-policy.csv"
REQUIRED_COLUMNS = [
    "fixture", "event_id", "event_time", "machine",
    "anomaly_score", "fault", "label_available_at",
]
data = pd.read_csv(DATA_PATH, float_precision="round_trip")
missing = sorted(set(REQUIRED_COLUMNS) - set(data.columns))
if missing:
    raise ValueError(f"missing columns: {missing}")
data["event_time"] = pd.to_datetime(data["event_time"], utc=True, errors="raise")
queue = data.loc[data["fixture"].eq("queue"), REQUIRED_COLUMNS].copy()
if len(queue) != 12:
    raise ValueError("queue fixture must contain 12 rows")
score_columns = ["event_time", "machine", "anomaly_score"]
if queue[score_columns].isna().any().any():
    raise ValueError("queue score inputs contain missing values")
if not pd.api.types.is_numeric_dtype(queue["anomaly_score"]):
    raise TypeError("anomaly_score must be numeric")
anomaly_score = queue["anomaly_score"].to_numpy(dtype=float)
if not np.isfinite(anomaly_score).all():
    raise ValueError("queue anomaly scores must be finite")
# score는 확률로 바꾸지 않고 label을 열기 전에 조사 순위만 고정합니다.
order = np.argsort(-anomaly_score)
if queue[["fault", "label_available_at"]].isna().any().any():
    raise ValueError("locked retrospective labels contain missing values")
label_time = pd.to_datetime(
    queue["label_available_at"], utc=True, errors="raise"
)
if not (label_time > queue["event_time"]).all():
    raise ValueError("locked labels must become available after event_time")
if not pd.api.types.is_numeric_dtype(queue["fault"]):
    raise TypeError("fault must be numeric")
fault = queue["fault"].to_numpy(dtype=float)
if not np.isfinite(fault).all():
    raise ValueError("locked fault labels must be finite")
y_fault = fault.astype(int)
for budget in (2, 4, 6):
    selected = order[:budget]
    precision = y_fault[selected].mean()
    captured = y_fault[selected].sum()
    threshold = anomaly_score[selected[-1]]
    print(
        f"budget={budget} threshold={threshold:.2f} "
        f"captured={int(captured)} precision={precision:.3f}"
    )

# 세 예산만 보지 않고 가능한 모든 k를 계산해 용량을 늘릴 때의 대가를 확인합니다.
budgets = np.arange(1, len(order) + 1)
cutoffs = anomaly_score[order]
precisions = np.array([y_fault[order[:k]].mean() for k in budgets])
captured = np.array([y_fault[order[:k]].sum() for k in budgets])

# 같은 0~1 축에서 cutoff·precision·recall의 trade-off만 비교합니다.
fig, ax = plt.subplots(figsize=(9.2, 4.0))
ax.plot(budgets, cutoffs, marker="o", label="queue cutoff")
ax.plot(budgets, precisions, marker="o", label="precision")
ax.plot(budgets, captured / y_fault.sum(), marker="s", label="known-fault recall")
ax.set(xlabel="하루 검토 예산 k", ylabel="score 또는 비율", ylim=(0, 1.08),
       title="검토 예산을 늘리면 cutoff와 precision은 내려가고 recall은 올라갑니다")
ax.legend(frameon=False)
ax.grid(axis="y", color="#E8E1D8", linewidth=0.8)
fig.tight_layout()

OUT.parent.mkdir(parents=True, exist_ok=True)
fig.savefig(OUT, dpi=DPI, facecolor="white")
print(f"wrote {OUT}")
