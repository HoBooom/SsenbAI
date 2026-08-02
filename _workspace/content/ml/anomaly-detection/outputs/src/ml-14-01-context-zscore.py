"""ml-14-01-context-zscore 셀의 결정론적 그림을 재현합니다."""
from __future__ import annotations

import matplotlib

matplotlib.use("Agg")

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

DPI = 150
OUT = Path(__file__).resolve().parents[1] / "ml-14-01-context-zscore" / "numpy-1.webp"

plt.rcParams["font.family"] = ["AppleGothic", "NanumGothic", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

DATA_PATH = Path(__file__).resolve().parents[2] / "data" / "14-01-contextual-events.csv"
REQUIRED_COLUMNS = [
    "fixture", "event_id", "event_time", "machine", "mode",
    "feature_value", "label_available_at",
]
data = pd.read_csv(DATA_PATH, float_precision="round_trip")
missing = sorted(set(REQUIRED_COLUMNS) - set(data.columns))
if missing:
    raise ValueError(f"missing columns: {missing}")
data["event_time"] = pd.to_datetime(data["event_time"], utc=True, errors="raise")
fixture = data.loc[data["fixture"].eq("context_z"), REQUIRED_COLUMNS].copy()
if len(fixture) != 10 or fixture[REQUIRED_COLUMNS].isna().any().any():
    raise ValueError("context_z fixture must contain 10 complete rows")
if not pd.api.types.is_numeric_dtype(fixture["feature_value"]):
    raise TypeError("feature_value must be numeric")
if not fixture["label_available_at"].eq("unavailable").all():
    raise ValueError("context_z labels must remain unavailable")
values = fixture["feature_value"].to_numpy(dtype=float)
if not np.isfinite(values).all():
    raise ValueError("context_z feature values must be finite")
groups = fixture["mode"].to_numpy(dtype=str)

# 전역 기준이 서로 다른 운전 mode를 섞는 모습을 먼저 재현합니다.
global_z = (values - values.mean()) / values.std(ddof=0)
context_z = np.empty_like(values)
# 같은 설비 맥락 안에서 다시 표준화해야 50과 140을 같은 잣대로 볼 수 있습니다.
for group in np.unique(groups):
    mask = groups == group
    context_z[mask] = (
        values[mask] - values[mask].mean()
    ) / values[mask].std(ddof=0)

for row in (4, 9):
    print(
        f"row={row} value={values[row]:.0f} "
        f"global_z={global_z[row]:.3f} context_z={context_z[row]:.3f}"
    )
print("context alerts:", np.where(np.abs(context_z) > 1.5)[0].tolist())

# 판정이 달라지는 두 행만 남겨 시각화보다 맥락 비교에 집중합니다.
comparison = np.c_[global_z[[4, 9]], context_z[[4, 9]]]
x = np.arange(2)
fig, ax = plt.subplots(figsize=(7.2, 4.0))
ax.bar(x - 0.18, comparison[:, 0], 0.36, color="#9AA4B2", label="전역 z-score")
ax.bar(x + 0.18, comparison[:, 1], 0.36, color="#2F6FED", label="mode별 z-score")
ax.axhline(1.5, color="#F06B4F", linestyle="--", label="조사 경계 1.5")
ax.set(xticks=x, xticklabels=["low의 50", "high의 140"], ylabel="표준화된 거리",
       title="mode 안에서 비교해야 두 행이 같은 조사 후보가 됩니다")
ax.legend(frameon=False)
fig.tight_layout()

OUT.parent.mkdir(parents=True, exist_ok=True)
fig.savefig(OUT, dpi=DPI, facecolor="white")
print(f"wrote {OUT}")
