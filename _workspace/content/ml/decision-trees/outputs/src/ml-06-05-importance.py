"""셀 출력 재현 소스 — ml-06-05-importance (계약 §5).

산출: outputs/ml-06-05-importance/sklearn-1.webp  (dpi=200)
셀의 full_solution과 동일한 계산이며 plt.show() 대신 savefig로 굽는다.

    tools/viz/.venv/bin/python <this file>
"""
from __future__ import annotations

import matplotlib

matplotlib.use("Agg")

from pathlib import Path

DPI = 200
OUT = Path(__file__).resolve().parents[1] / "ml-06-05-importance" / "sklearn-1.webp"

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.inspection import permutation_importance
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier

rng = np.random.default_rng(42)
n = 500
# signal은 실제 신호이고, noise_id는 500개가 전부 다른 고유 ID 번호입니다.
signal = rng.integers(0, 2, n)
noise_id = np.arange(n)
y = signal.copy()
# 라벨 80건을 뒤집습니다 — 신호가 완벽하지 않은 현실을 만들기 위한 소음입니다.
y[rng.choice(n, 80, replace=False)] ^= 1
X = pd.DataFrame({"signal": signal, "noise_id": noise_id})
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.35, stratify=y, random_state=42)

model = DecisionTreeClassifier(random_state=42).fit(X_train, y_train)
# MDI는 train에서 분기가 줄인 불순도의 합입니다 — 모델을 다시 돌리지 않습니다.
mdi = model.feature_importances_
# permutation은 holdout에서 열을 섞고 점수가 얼마나 내려가는지 잽니다.
perm = permutation_importance(model, X_test, y_test, n_repeats=20,
                              random_state=42, scoring="accuracy")

for i, column in enumerate(X.columns):
    print(f"{column:<14} mdi={mdi[i]:.3f} perm={perm.importances_mean[i]:.3f}")
print(f"test accuracy={model.score(X_test, y_test):.3f}")

order = np.arange(len(X.columns))
fig, ax = plt.subplots(figsize=(6.8, 3.0))
ax.barh(order + 0.2, mdi, height=0.35, color="tab:blue", label="MDI (train)")
ax.barh(order - 0.2, perm.importances_mean, height=0.35, color="tab:orange",
        label="permutation (holdout)")
ax.set_yticks(order)
ax.set_yticklabels(X.columns)
ax.set_xlabel("importance")
ax.set_ylim(-0.6, 1.9)
ax.axvline(0.0, color="gray", linewidth=0.8)
ax.legend(loc="upper right")
plt.tight_layout()

OUT.parent.mkdir(parents=True, exist_ok=True)
fig.savefig(OUT, dpi=DPI, facecolor="white")
print(f"wrote {OUT}")
