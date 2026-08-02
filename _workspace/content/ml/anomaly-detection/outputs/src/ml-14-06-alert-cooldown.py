"""ml-14-06-alert-cooldown 셀의 결정론적 그림을 재현합니다."""
from __future__ import annotations

import matplotlib

matplotlib.use("Agg")

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

DPI = 150
OUT = Path(__file__).resolve().parents[1] / "ml-14-06-alert-cooldown" / "pandas-1.webp"

plt.rcParams["font.family"] = ["AppleGothic", "NanumGothic", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

DATA_PATH = Path(__file__).resolve().parents[2] / "data" / "14-06-ops-events.csv"
REQUIRED_COLUMNS = [
    "fixture", "event_id", "event_time", "machine",
    "minute", "score", "label_available_at",
]
data = pd.read_csv(DATA_PATH, float_precision="round_trip")
missing = sorted(set(REQUIRED_COLUMNS) - set(data.columns))
if missing:
    raise ValueError(f"missing columns: {missing}")
data["event_time"] = pd.to_datetime(data["event_time"], utc=True, errors="raise")
frame = (
    data.loc[data["fixture"].eq("episode"), REQUIRED_COLUMNS]
    .sort_values("event_time")
    .copy()
)
if len(frame) != 7 or frame[REQUIRED_COLUMNS].isna().any().any():
    raise ValueError("episode fixture must contain 7 complete rows")
if not all(pd.api.types.is_numeric_dtype(frame[col]) for col in ["minute", "score"]):
    raise TypeError("minute and score must be numeric")
if not frame["label_available_at"].eq("unavailable").all():
    raise ValueError("episode labels must remain unavailable")
numeric = frame[["minute", "score"]].to_numpy(dtype=float)
if not np.isfinite(numeric).all():
    raise ValueError("episode numeric inputs must be finite")
frame["minute"] = frame["minute"].astype(int)
threshold = 0.90
cooldown = 4

# event time 순서로만 판단해 재처리해도 같은 episode 경계를 만듭니다.
emitted = []
last = -10**9
for row in frame.itertuples(index=False):
    if row.score >= threshold and row.minute - last >= cooldown:
        emitted.append(int(row.minute))
        last = row.minute
raw_hits = frame.loc[frame["score"] >= threshold, "minute"].tolist()
suppressed = sorted(set(raw_hits) - set(emitted))
print("raw threshold hits:", raw_hits)
print("emitted alerts:", emitted)
print("suppressed:", int(len(raw_hits) - len(emitted)))

# 발행 ticket과 억제 hit만 다른 표식으로 보여 episode 정책을 확인합니다.
fig, ax = plt.subplots(figsize=(7.2, 4.0))
ax.plot(frame["minute"], frame["score"], color="#8792A2", marker="o", label="sensor score")
ax.axhline(threshold, color="#171717", linestyle="--", linewidth=1.3, label="threshold 0.90")
emit_rows = frame[frame["minute"].isin(emitted)]
suppressed_rows = frame[frame["minute"].isin(suppressed)]
ax.scatter(emit_rows["minute"], emit_rows["score"], s=100, color="#2F6FED", zorder=4, label="발행 ticket")
ax.scatter(suppressed_rows["minute"], suppressed_rows["score"], s=100, facecolors="none",
           edgecolors="#F06B4F", linewidths=1.8, zorder=4, label="cooldown 억제")
ax.set(xlabel="event time (분)", ylabel="anomaly score (확률 아님)", ylim=(0.84, 0.99), title="원시 hit 5건을 검토 episode 3건으로 묶습니다")
ax.legend(frameon=False, ncol=2)
ax.grid(axis="y", color="#E8E1D8", linewidth=0.8)
fig.tight_layout()

OUT.parent.mkdir(parents=True, exist_ok=True)
fig.savefig(OUT, dpi=DPI, facecolor="white")
print(f"wrote {OUT}")
