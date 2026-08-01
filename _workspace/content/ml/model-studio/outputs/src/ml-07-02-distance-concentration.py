"""셀 출력 재현 소스 — ml-07-02-distance-concentration (contracts/notebook-cell-outputs.md §5).

산출: outputs/ml-07-02-distance-concentration/sklearn-1.webp (dpi=200)
셀의 full_solution과 동일한 계산이며 plt.show() 대신 savefig로 굽는다.

    tools/viz/.venv/bin/python <this file>
"""
from __future__ import annotations

import matplotlib

matplotlib.use("Agg")

from pathlib import Path

DPI = 200
OUT = Path(__file__).resolve().parents[1] / "ml-07-02-distance-concentration" / "sklearn-1.webp"

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.datasets import load_breast_cancer
from sklearn.preprocessing import StandardScaler

X, _ = load_breast_cancer(return_X_y=True)
# 열을 더 넣자는 요청을 판정하는 셀입니다. 성능 주장이 없으므로 표 전체로 fit합니다.
Z = StandardScaler().fit_transform(X)
query = Z[0]

# 같은 표를 앞에서부터 2·10·30열만 써서, 열이 늘 때 이웃이 얼마나 '두드러지는지'를 봅니다.
rows, spreads = [], {}
for dims in (2, 10, 30):
    distance = np.linalg.norm(Z[1:, :dims] - query[:dims], axis=1)
    spreads[dims] = distance
    # ratio가 1에 가까워질수록 '가장 가까운 것'과 '보통 것'의 차이가 사라집니다.
    rows.append([dims, f"{distance.min():.3f}", f"{np.median(distance):.3f}",
                 f"{distance.min() / np.median(distance):.3f}"])

table = pd.DataFrame(rows, columns=["dims", "nearest", "median", "ratio"])
print(table.to_string(index=False))
print("ratio_change", rows[0][3], "->", rows[-1][3])

fig, ax = plt.subplots(figsize=(6.4, 3.2))
for dims, distance in spreads.items():
    # 각 차원의 거리를 자기 median으로 나눠 같은 눈금에 올립니다.
    ax.hist(distance / np.median(distance), bins=40, histtype="step", label=f"dims={dims}")
ax.axvline(1.0, color="gray", linestyle="--", linewidth=0.8)
ax.set_xlabel("distance / median distance")
ax.set_ylabel("rows")
ax.set_xlim(0, 2.5)
ax.legend()
plt.tight_layout()
OUT.parent.mkdir(parents=True, exist_ok=True)
fig.savefig(OUT, dpi=DPI, facecolor="white")
print(f"wrote {OUT}")
