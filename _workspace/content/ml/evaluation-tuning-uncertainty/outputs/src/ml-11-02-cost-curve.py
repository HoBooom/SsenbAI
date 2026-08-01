"""셀 출력 재현 소스 — ml-11-02-cost-curve (계약 §5).

산출: outputs/ml-11-02-cost-curve/sklearn-1.webp  (1280x720, dpi=200)
셀의 full_solution과 동일한 계산·동일한 플롯이며, plt.show() 대신 savefig로 굽는다.
난수는 셀과 같은 고정 시드를 쓴다.

    tools/viz/.venv/bin/python <this file>
"""
from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # 백엔드 고정(계약 §5.1)

import matplotlib.pyplot as plt
import numpy as np
from sklearn.metrics import confusion_matrix

rng = np.random.default_rng(11)
y_true = rng.binomial(1, 0.20, size=500)
probability = np.clip(rng.normal(0.30 + 0.42 * y_true, 0.12), 0.01, 0.99)
cost_fn, cost_fp, capacity = 30_000, 3_000, 100

# threshold 후보 격자는 실험 '전에' 등록합니다. 결과를 보고 격자를 넓히면
# 같은 validation을 여러 번 훑는 셈이 되어 그 표본에 맞춰집니다.
grid = np.round(np.arange(0.35, 0.81, 0.05), 2)
rows = []
for threshold in grid:
    prediction = (probability >= threshold).astype(int)
    tn, fp, fn, tp = confusion_matrix(y_true, prediction, labels=[0, 1]).ravel()
    rows.append((float(threshold), int(prediction.sum()), int(fp * cost_fp + fn * cost_fn)))

thresholds = np.array([row[0] for row in rows])
contacts = np.array([row[1] for row in rows])
costs = np.array([row[2] for row in rows])

# 전역 최소와 '실행 가능한 최소'는 다른 자리에 있고, 배포하는 것은 뒤쪽입니다.
feasible = contacts <= capacity
global_best = int(np.argmin(costs))
feasible_best = int(np.flatnonzero(feasible)[np.argmin(costs[feasible])])
for threshold, contact, cost in rows:
    print(f"t={threshold:.2f} contacts={contact:3d} cost={cost:>9,}")
print(f"global min : t={thresholds[global_best]:.2f} cost={costs[global_best]:,} contacts={contacts[global_best]}")
print(f"feasible   : t={thresholds[feasible_best]:.2f} cost={costs[feasible_best]:,} contacts={contacts[feasible_best]}")

fig, ax = plt.subplots(figsize=(6.4, 3.6))
ax.axvspan(thresholds.min(), thresholds[feasible].min(), color="tab:red", alpha=0.10,
           label=f"contacts > {capacity} (infeasible)")
ax.plot(thresholds, costs, marker="o", color="tab:blue")
ax.scatter([thresholds[global_best]], [costs[global_best]], s=110, facecolors="none",
           edgecolors="tab:red", linewidths=2, zorder=3, label="global min")
ax.scatter([thresholds[feasible_best]], [costs[feasible_best]], s=110, color="tab:green",
           zorder=3, label="feasible min")
ax.set_xlabel("threshold")
ax.set_ylabel("total cost (KRW)")
ax.legend(fontsize=8)
plt.tight_layout()

OUT = Path(__file__).resolve().parents[1] / "ml-11-02-cost-curve" / "sklearn-1.webp"
OUT.parent.mkdir(parents=True, exist_ok=True)
fig.savefig(OUT, dpi=200, facecolor="white")  # bbox_inches="tight" 금지(크기 흔들림)
print(f"wrote {OUT}")
