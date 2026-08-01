"""셀 출력 재현 소스 — ml-05-04-threshold-table (계약 §5).

산출: outputs/ml-05-04-threshold-table/sklearn-1.webp  (1280x640, dpi=200)
셀의 full_solution과 동일한 계산이며 plt.show() 대신 savefig로 굽는다.

    tools/viz/.venv/bin/python <this file>
"""
from __future__ import annotations

import matplotlib

matplotlib.use("Agg")

from pathlib import Path

DPI = 200
OUT = Path(__file__).resolve().parents[1] / "ml-05-04-threshold-table" / "sklearn-1.webp"

import matplotlib.pyplot as plt
import numpy as np
from sklearn.metrics import confusion_matrix

# 모델이 이미 낸 확률 여덟 건과 정답입니다. 아래에서 모델은 한 번도 다시 학습하지 않습니다.
y_true = np.array([1, 0, 1, 0, 1, 0, 1, 0])
probability = np.array([0.90, 0.80, 0.70, 0.60, 0.55, 0.40, 0.20, 0.10])

for threshold in (0.30, 0.50, 0.70):
    # 바뀌는 것은 이 한 줄뿐입니다 — 자르는 위치가 곧 정책입니다.
    prediction = (probability >= threshold).astype(int)
    tn, fp, fn, tp = confusion_matrix(y_true, prediction, labels=[0, 1]).ravel()
    precision = tp / (tp + fp)
    recall = tp / (tp + fn)
    print(f"t={threshold:.2f} TN={tn} FP={fp} FN={fn} TP={tp} precision={precision:.2f} recall={recall:.2f}")

# 같은 확률축 위에 세 정책을 겹쳐 둡니다. 문이 왼쪽으로 갈수록 더 많이 부릅니다.
fig, ax = plt.subplots(figsize=(6.4, 3.2))
for label, marker in ((1, "o"), (0, "x")):
    mask = y_true == label
    ax.plot(probability[mask], np.zeros(int(mask.sum())) + label, marker,
            color="tab:red" if label == 1 else "tab:blue", markersize=10,
            linestyle="none", label=f"y={label}")
for threshold, style in ((0.30, ":"), (0.50, "--"), (0.70, "-.")):
    ax.axvline(threshold, color="black", linewidth=1.0, linestyle=style, label=f"t={threshold:.2f}")
ax.set_yticks([0, 1])
ax.set_ylim(-0.6, 1.6)
ax.set_xlim(0.0, 1.0)
ax.set_xlabel("predicted probability")
ax.set_ylabel("true label")
ax.legend(loc="lower right", fontsize=8, ncol=5)
plt.tight_layout()

OUT.parent.mkdir(parents=True, exist_ok=True)
fig.savefig(OUT, dpi=DPI, facecolor="white")
print(f"wrote {OUT}")
