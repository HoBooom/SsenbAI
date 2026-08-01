"""셀 출력 재현 소스 — ml-05-06-calibration-bins (계약 §5).

산출: outputs/ml-05-06-calibration-bins/numpy-1.webp  (1280x640, dpi=200)
셀의 full_solution과 동일한 계산이며 plt.show() 대신 savefig로 굽는다.

    tools/viz/.venv/bin/python <this file>
"""
from __future__ import annotations

import matplotlib

matplotlib.use("Agg")

from pathlib import Path

DPI = 200
OUT = Path(__file__).resolve().parents[1] / "ml-05-06-calibration-bins" / "numpy-1.webp"

import matplotlib.pyplot as plt
import numpy as np

# 여덟 건의 예측 확률과 실제 결과입니다. 보정은 행 하나로는 확인할 수 없습니다.
probability = np.array([0.10, 0.20, 0.30, 0.40, 0.60, 0.70, 0.80, 0.90])
y_true = np.array([0, 0, 1, 0, 1, 1, 1, 1])
bins = {"low": probability < 0.5, "high": probability >= 0.5}

for name, mask in bins.items():
    # 가로 좌표 — 이 묶음에서 우리가 말한 값의 평균입니다.
    mean_probability = probability[mask].mean()
    # 세로 좌표 — 실제로 일어난 비율입니다. 둘의 거리가 곧 보정 오차입니다.
    observed_rate = y_true[mask].mean()
    print(f"{name}: n={mask.sum()} mean_p={mean_probability:.2f} observed={observed_rate:.2f}")

# 대각선이 "말한 대로 일어났다"는 선입니다. 점이 위에 있으면 과소신입니다.
fig, ax = plt.subplots(figsize=(6.4, 3.2))
ax.plot([0, 1], [0, 1], color="gray", linestyle="--", linewidth=0.8, label="perfect calibration")
for name, mask in bins.items():
    ax.plot([probability[mask].mean()], [y_true[mask].mean()], "o", markersize=11, label=f"{name} (n={int(mask.sum())})")
ax.set_xlim(0.0, 1.05)
ax.set_ylim(0.0, 1.15)
ax.set_xlabel("mean predicted probability")
ax.set_ylabel("observed positive rate")
ax.legend(loc="upper left", fontsize=8)
plt.tight_layout()

OUT.parent.mkdir(parents=True, exist_ok=True)
fig.savefig(OUT, dpi=DPI, facecolor="white")
print(f"wrote {OUT}")
