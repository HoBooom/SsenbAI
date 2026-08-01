"""셀 출력 재현 소스 — ml-07-01-scale-neighbors (contracts/notebook-cell-outputs.md §5).

산출: outputs/ml-07-01-scale-neighbors/sklearn-1.webp (dpi=200)
셀의 full_solution과 동일한 계산이며 plt.show() 대신 savefig로 굽는다.

    tools/viz/.venv/bin/python <this file>
"""
from __future__ import annotations

import matplotlib

matplotlib.use("Agg")

from pathlib import Path

DPI = 200
OUT = Path(__file__).resolve().parents[1] / "ml-07-01-scale-neighbors" / "sklearn-1.webp"

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.datasets import load_breast_cancer
from sklearn.preprocessing import StandardScaler

# WDBC 오프라인 복사본입니다. 알고리즘 교육용이며 진단 주장에는 쓰지 않습니다.
data = load_breast_cancer()
X, names = data.data, data.feature_names
# 화면이 요구하는 것은 "이 사례와 가장 비슷한 과거 사례 5건"입니다.
query, candidates = X[0], X[1:6]

# ① 지금 화면이 쓰는 방식 — 원 단위 그대로 유클리드 거리를 잽니다.
raw = np.linalg.norm(candidates - query, axis=1)

# ② 같은 거리를 표준화 좌표에서 다시 잽니다.
#    평가 주장이 없는 기하 측정이라 표 전체로 fit합니다(9.1 하네스의 선언 예외).
scaler = StandardScaler().fit(X)
scaled = np.linalg.norm(scaler.transform(candidates) - scaler.transform(query.reshape(1, -1)), axis=1)

report = pd.DataFrame({
    "row": [f"row_{i}" for i in range(1, 6)],
    "raw_distance": raw.round(1),
    "raw_rank": raw.argsort().argsort() + 1,
    "scaled_distance": scaled.round(3),
    "scaled_rank": scaled.argsort().argsort() + 1,
})
print(report.to_string(index=False))
print("top1", "raw:", report.loc[int(raw.argmin()), "row"], "scaled:", report.loc[int(scaled.argmin()), "row"])

# 순위가 왜 뒤집혔는지는 거리 제곱을 어느 열이 가져갔는지에 있습니다.
raw_gap = ((candidates - query) ** 2).sum(axis=0)
scaled_gap = ((scaler.transform(candidates) - scaler.transform(query.reshape(1, -1))) ** 2).sum(axis=0)
raw_share, scaled_share = raw_gap / raw_gap.sum(), scaled_gap / scaled_gap.sum()
lead = int(raw_share.argmax())
print("raw_lead_feature", names[lead], f"share={raw_share[lead]:.3f}")
print("same_feature_after_scaling", f"share={scaled_share[lead]:.3f}")

# 상위 6개 열만 보면 "한 열이 거리를 독점하는지"가 한눈에 보입니다.
order = np.argsort(raw_share)[::-1][:6]
fig, axes = plt.subplots(1, 2, figsize=(9.0, 3.2), sharey=True)
for ax, share, title in zip(axes, (raw_share, scaled_share), ("raw units", "standardized")):
    ax.barh(range(len(order)), share[order], color="tab:blue")
    ax.set_yticks(range(len(order)))
    ax.set_yticklabels([names[i] for i in order], fontsize=8)
    ax.invert_yaxis()
    ax.set_xlim(0, 1.0)
    ax.set_xlabel("share of squared distance")
    ax.set_title(title)
plt.tight_layout()
OUT.parent.mkdir(parents=True, exist_ok=True)
fig.savefig(OUT, dpi=DPI, facecolor="white")
print(f"wrote {OUT}")
