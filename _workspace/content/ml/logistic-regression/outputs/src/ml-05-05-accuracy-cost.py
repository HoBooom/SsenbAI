"""셀 출력 재현 소스 — ml-05-05-accuracy-cost (계약 §5).

산출: outputs/ml-05-05-accuracy-cost/numpy-1.webp  (1280x640, dpi=200)
셀의 full_solution과 동일한 계산이며 plt.show() 대신 savefig로 굽는다.

    tools/viz/.venv/bin/python <this file>
"""
from __future__ import annotations

import matplotlib

matplotlib.use("Agg")

from pathlib import Path

DPI = 200
OUT = Path(__file__).resolve().parents[1] / "ml-05-05-accuracy-cost" / "numpy-1.webp"

import matplotlib.pyplot as plt
import numpy as np

# 열두 건 중 양성이 두 건입니다. 아무것도 안 하는 정책과 실제 후보를 나란히 놓습니다.
y_true = np.array([1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0])
all_negative = np.zeros_like(y_true)
candidate = np.array([1, 0, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0])
miss_cost = 8
false_alarm_cost = 1
summary = {}

def report(name, prediction):
    accuracy = (prediction == y_true).mean()
    # 정확도 하나로는 어느 쪽을 틀렸는지가 지워집니다. 그래서 두 종류를 따로 셉니다.
    fn = int(((y_true == 1) & (prediction == 0)).sum())
    fp = int(((y_true == 0) & (prediction == 1)).sum())
    cost = fn * miss_cost + fp * false_alarm_cost
    print(f"{name}: accuracy={accuracy:.3f} FN={fn} FP={fp} cost={cost}")
    summary[name] = (accuracy, cost)

report("all_negative", all_negative)
report("candidate", candidate)

# 두 막대의 높낮이가 서로 반대로 뒤집히는 것이 이 절의 전부입니다.
names = list(summary)
fig, axes = plt.subplots(1, 2, figsize=(6.4, 3.2))
axes[0].bar(names, [summary[n][0] for n in names], color="tab:blue")
axes[0].set_ylabel("accuracy")
axes[0].set_ylim(0.0, 1.0)
axes[1].bar(names, [summary[n][1] for n in names], color="tab:red")
axes[1].set_ylabel("business cost")
axes[1].set_ylim(0, 20)
for ax in axes:
    ax.tick_params(axis="x", labelsize=9)
plt.tight_layout()

OUT.parent.mkdir(parents=True, exist_ok=True)
fig.savefig(OUT, dpi=DPI, facecolor="white")
print(f"wrote {OUT}")
