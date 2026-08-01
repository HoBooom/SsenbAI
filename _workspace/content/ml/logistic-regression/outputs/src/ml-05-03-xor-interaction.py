"""셀 출력 재현 소스 — ml-05-03-xor-interaction (계약 §5).

산출: outputs/ml-05-03-xor-interaction/sklearn-1.webp  (1280x640, dpi=200)
셀의 full_solution과 동일한 계산이며 plt.show() 대신 savefig로 굽는다.

    tools/viz/.venv/bin/python <this file>
"""
from __future__ import annotations

import matplotlib

matplotlib.use("Agg")

from pathlib import Path

DPI = 200
OUT = Path(__file__).resolve().parents[1] / "ml-05-03-xor-interaction" / "sklearn-1.webp"

import matplotlib.pyplot as plt
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score

# XOR — 두 입력이 서로 다를 때만 1입니다. 대각선끼리 같은 클래스입니다.
X = np.array([[0.0, 0.0], [0.0, 1.0], [1.0, 0.0], [1.0, 1.0]])
y = np.array([0, 1, 1, 0])

# 규제를 거의 풀어(C=100) 최선을 다하게 해도 직선 하나로는 못 나눕니다.
linear = LogisticRegression(C=100.0, solver="lbfgs", random_state=0).fit(X, y)
linear_prediction = linear.predict(X)

# 모델을 바꾸지 않고 축을 하나 더 만듭니다 — x1*x2가 확장 공간의 세 번째 좌표입니다.
X_interaction = np.column_stack([X, X[:, 0] * X[:, 1]])
expanded = LogisticRegression(C=100.0, solver="lbfgs", random_state=0).fit(X_interaction, y)
expanded_prediction = expanded.predict(X_interaction)

print("linear prediction:", linear_prediction.tolist())
print(f"linear accuracy={accuracy_score(y, linear_prediction):.2f}")
print("with interaction:", expanded_prediction.tolist())
print(f"interaction accuracy={accuracy_score(y, expanded_prediction):.2f}")

# 같은 네 점을 before/after로 나란히 둡니다. 테두리가 정답, 채움이 예측입니다.
fig, axes = plt.subplots(1, 2, figsize=(6.4, 3.2), sharey=True)
for ax, prediction, title in zip(axes, (linear_prediction, expanded_prediction), ("linear", "with x1*x2")):
    for (x1, x2), true_label, predicted in zip(X, y, prediction):
        ax.plot([x1], [x2], "o", markersize=16,
                color="tab:red" if predicted == 1 else "tab:blue",
                markeredgecolor="black" if true_label == 1 else "gray", markeredgewidth=2.5)
    ax.set_title(title)
    ax.set_xlim(-0.5, 1.5)
    ax.set_ylim(-0.5, 1.5)
    ax.set_xlabel("x1")
axes[0].set_ylabel("x2")
fig.text(0.5, 0.02, "fill = prediction, edge = true label (black y=1, gray y=0)", ha="center", fontsize=9)
plt.tight_layout(rect=(0.0, 0.07, 1.0, 1.0))

OUT.parent.mkdir(parents=True, exist_ok=True)
fig.savefig(OUT, dpi=DPI, facecolor="white")
print(f"wrote {OUT}")
