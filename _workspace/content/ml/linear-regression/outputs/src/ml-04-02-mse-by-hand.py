"""셀 출력 재현 소스 — ml-04-02-mse-by-hand (계약 §5).

산출: outputs/ml-04-02-mse-by-hand/sklearn-1.webp  (1280×640, dpi=200)
셀의 full_solution과 동일한 계산이며 plt.show() 대신 savefig로 굽는다.

    tools/viz/.venv/bin/python <this file>
"""
from __future__ import annotations

import matplotlib

matplotlib.use("Agg")

from pathlib import Path

DPI = 200
OUT = Path(__file__).resolve().parents[1] / "ml-04-02-mse-by-hand" / "sklearn-1.webp"

import numpy as np
import matplotlib.pyplot as plt

# UCI Concrete 원본 행 1,45,90,135,179의 strength입니다.
y = np.array([79.986111, 41.542997, 39.300132, 71.298713, 76.800732])
# 보고서에 실린 고정 예측입니다. 이 셀은 모델을 학습하지 않습니다.
prediction = np.array([72.0, 45.0, 44.0, 68.0, 70.0])

# 잔차는 부호를 갖습니다 — 양수면 낮게 예측한 것입니다. 먼저 보존해 둡니다.
residual = y - prediction

# 제곱하면 부호가 사라지고 큰 잔차가 더 크게 벌어집니다.
squared = residual ** 2
mse = np.mean(squared)

print("residual", np.round(residual, 3).tolist())
print("squared", np.round(squared, 3).tolist())
print("mse", f"{mse:.3f}")
print("rmse", f"{np.sqrt(mse):.3f}")

# 숫자 두 개(mse, rmse)로 접기 전의 다섯 잔차를 그대로 그려 둡니다.
fig, ax = plt.subplots(figsize=(6.4, 3.2))
rows = np.arange(1, len(y) + 1)
ax.vlines(rows, prediction, y, color="gray", linewidth=2)
ax.scatter(rows, y, label="actual")
ax.scatter(rows, prediction, marker="s", label="prediction")
for r, yy, pp in zip(rows, y, prediction):
    ax.annotate(f"{yy - pp:+.1f}", (r, (yy + pp) / 2), fontsize=8,
                ha="left", va="center", xytext=(4, 0), textcoords="offset points")
ax.set_xticks(rows)
ax.set_xlabel("row")
ax.set_ylabel("strength (MPa)")
ax.legend(loc="lower right")
plt.tight_layout()
# figure는 아래에서 파일로 굽는다.

OUT.parent.mkdir(parents=True, exist_ok=True)
fig.savefig(OUT, dpi=DPI, facecolor="white")
print(f"wrote {OUT}")
