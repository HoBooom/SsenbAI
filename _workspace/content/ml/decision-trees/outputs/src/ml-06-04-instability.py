"""셀 출력 재현 소스 — ml-06-04-instability (계약 §5).

산출: outputs/ml-06-04-instability/sklearn-1.webp  (dpi=200)
셀의 full_solution과 동일한 계산이며 plt.show() 대신 savefig로 굽는다.

    tools/viz/.venv/bin/python <this file>
"""
from __future__ import annotations

import matplotlib

matplotlib.use("Agg")

from pathlib import Path

DPI = 200
OUT = Path(__file__).resolve().parents[1] / "ml-06-04-instability" / "sklearn-1.webp"

import matplotlib.pyplot as plt
import numpy as np
from sklearn.tree import DecisionTreeClassifier, export_text, plot_tree

# 열은 하나, 행은 여덟입니다. 원인을 하나로 좁히려고 일부러 최소 크기로 만들었습니다.
X = np.arange(8).reshape(-1, 1)
y_original = np.array([0, 0, 0, 0, 1, 1, 1, 1])

# 실제로 일어나는 일입니다 — 지난달 캠페인 한 건의 결과 라벨이 뒤늦게 정정됩니다.
y_changed = y_original.copy()
y_changed[3] = 1

models = {}
for name, labels in (("original", y_original), ("one_row_changed", y_changed)):
    model = DecisionTreeClassifier(max_depth=2, random_state=42).fit(X, labels)
    models[name] = model
    root = export_text(model, feature_names=["x"], decimals=1).splitlines()[0]
    print(f"{name:<16} root={root.strip('|- ')} leaves={model.get_n_leaves()}")

# 구조가 바뀌어도 예측은 거의 그대로일 수 있습니다. 둘을 따로 재야 하는 이유입니다.
pred_a = models["original"].predict(X)
pred_b = models["one_row_changed"].predict(X)
print(f"prediction agreement={np.mean(pred_a == pred_b):.3f}")
print(f"root threshold moved {models['original'].tree_.threshold[0]:.1f}"
      f" -> {models['one_row_changed'].tree_.threshold[0]:.1f}")

fig, axes = plt.subplots(1, 2, figsize=(9.6, 3.6))
for ax, (name, model) in zip(axes, models.items()):
    plot_tree(model, feature_names=["x"], class_names=["0", "1"],
              filled=True, rounded=True, fontsize=7, ax=ax)
    ax.set_title(name, fontsize=10)
plt.tight_layout()

OUT.parent.mkdir(parents=True, exist_ok=True)
fig.savefig(OUT, dpi=DPI, facecolor="white")
print(f"wrote {OUT}")
