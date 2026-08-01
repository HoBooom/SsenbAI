"""셀 출력 재현 소스 — ml-04-04-residual-slices (계약 §5).

산출: outputs/ml-04-04-residual-slices/sklearn-1.webp  (1280×640, dpi=200)
셀의 full_solution과 동일한 계산이며 plt.show() 대신 savefig로 굽는다.

    tools/viz/.venv/bin/python <this file>
"""
from __future__ import annotations

import matplotlib

matplotlib.use("Agg")

from pathlib import Path

DPI = 200
OUT = Path(__file__).resolve().parents[1] / "ml-04-04-residual-slices" / "sklearn-1.webp"

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.linear_model import LinearRegression

# UCI 원본에서 일정 간격으로 고정한 24행의 age와 strength입니다.
rows = np.array([
    [28,79.986111], [90,41.542997], [3,39.300132], [28,71.298713],
    [91,76.800732], [100,33.543007], [100,47.815161], [100,52.041648],
    [56,66.824014], [28,53.579180], [56,48.587374], [7,45.898417],
    [28,39.604880], [7,12.372647], [7,9.990507], [7,20.416074],
    [90,39.662107], [56,29.978416], [90,48.794217], [28,37.362704],
    [28,29.723310], [28,32.720463], [28,9.738159], [28,32.401235],
], dtype=float)
age, y = rows[:, :1], rows[:, 1]
model = LinearRegression().fit(age, y)

# 평균으로 접기 전의 잔차를 그대로 들고 있습니다. 구간 라벨을 여기서 붙입니다.
residual = y - model.predict(age)
labels = np.where(age[:, 0] <= 7, "<=7d", np.where(age[:, 0] <= 28, "8-28d", "29d+"))

report = []
for label in ("<=7d", "8-28d", "29d+"):
    # 같은 residual 배열을 구간으로만 잘라 봅니다.
    values = residual[labels == label]
    report.append({"bucket": label, "n": len(values),
                   "mean_res": round(float(values.mean()), 3),
                   "mae": round(float(np.abs(values).mean()), 3)})

print(pd.DataFrame(report).to_string(index=False))
# 전체 평균은 OLS 성질상 0입니다 — 그래서 이 줄만 보면 아무 문제가 없어 보입니다.
print("overall_mean", f"{residual.mean():.6f}")

fig, ax = plt.subplots(figsize=(6.4, 3.2))
ax.axhline(0, color="gray", linewidth=1)
ax.scatter(age[:, 0], residual)
# 구간 경계(0-7, 7-28, 28+)를 그대로 폭으로 씁니다 — 데이터 min/max로 그리면
# 값이 한 점에 몰린 구간(28일)의 막대가 길이 0이 되어 화면에서 사라집니다.
edges = [(0, 7), (7, 28), (28, 105)]
for row, (left, right) in zip(report, edges):
    ax.hlines(row["mean_res"], left, right, color="C1", linewidth=3)
    ax.annotate(f"{row['mean_res']:+.3f}", ((left + right) / 2, row["mean_res"]),
                fontsize=8, xytext=(0, 8), textcoords="offset points", ha="center", color="C1")
ax.set_xlabel("age (day)")
ax.set_ylabel("residual (MPa)")
plt.tight_layout()
# figure는 아래에서 파일로 굽는다.

OUT.parent.mkdir(parents=True, exist_ok=True)
fig.savefig(OUT, dpi=DPI, facecolor="white")
print(f"wrote {OUT}")
