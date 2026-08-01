"""셀 출력 재현 소스 — ml-10-04-lag (계약 §5).

산출: outputs/ml-10-04-lag/sklearn-1.webp  (1280×640, dpi=200)
셀의 full_solution과 동일한 계산이며 plt.show() 대신 savefig로 굽는다.

    tools/viz/.venv/bin/python <this file>
"""
from __future__ import annotations

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
from pathlib import Path

DPI = 200
OUT = Path(__file__).resolve().parents[1] / "ml-10-04-lag" / "sklearn-1.webp"

import pandas as pd

# 한 대여소의 시간별 수요입니다. 행 순서가 곧 시간 순서입니다.
df = pd.DataFrame({"hour": [1, 2, 3, 4, 5, 6], "demand": [10, 14, 20, 26, 24, 30]})

# lag1은 직전 관측입니다. 첫 행의 NaN은 고장이 아니라 '과거가 없다'는 사실입니다.
df["lag1"] = df["demand"].shift(1)
# rolling 전에 shift — 현재 값을 먼저 밀어내야 집계 창에 지금 맞힐 값이 들어가지 않습니다.
df["roll3_safe"] = df["demand"].shift(1).rolling(3).mean()
# 점 하나 위치만 다릅니다. 이 열에는 현재 demand가 3분의 1만큼 들어 있습니다.
df["roll3_leak"] = df["demand"].rolling(3).mean()
print(df.round(2).to_string(index=False))

# 4시 행 하나만 펴 보면 창에 들어간 값이 다릅니다.
print("safe window", df["demand"][:3].tolist(), "->", round(df.loc[3, "roll3_safe"], 2))
print("leak window", df["demand"][1:4].tolist(), "->", round(df.loc[3, "roll3_leak"], 2))

# 두 창의 위치 차이가 이 절의 전부입니다.
fig, ax = plt.subplots(figsize=(6.4, 3.2))
ax.bar(df["hour"], df["demand"], color="lightgray", edgecolor="black")
ax.axvspan(0.5, 3.5, color="C0", alpha=0.2, label="shift(1).rolling(3) window")
ax.axvspan(1.5, 4.5, color="C3", alpha=0.2, label="rolling(3) window")
ax.axhline(df.loc[3, "roll3_safe"], color="C0", linestyle="--")
ax.axhline(df.loc[3, "roll3_leak"], color="C3", linestyle=":")
ax.annotate("target (hour 4)", xy=(4, 26), xytext=(4.4, 30),
            arrowprops={"arrowstyle": "->"})
ax.set_xlabel("hour")
ax.set_ylabel("demand")
ax.legend(loc="upper left")
plt.tight_layout()

OUT.parent.mkdir(parents=True, exist_ok=True)
fig.savefig(OUT, dpi=DPI, facecolor="white")
print(f"wrote {OUT}")
