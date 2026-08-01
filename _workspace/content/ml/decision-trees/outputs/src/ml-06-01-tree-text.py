"""셀 출력 재현 소스 — ml-06-01-tree-text (계약 §5).

산출: outputs/ml-06-01-tree-text/sklearn-1.webp  (dpi=200)
셀의 full_solution과 동일한 계산이며 plt.show() 대신 savefig로 굽는다.

    tools/viz/.venv/bin/python <this file>
"""
from __future__ import annotations

import matplotlib

matplotlib.use("Agg")

from pathlib import Path

DPI = 200
OUT = Path(__file__).resolve().parents[1] / "ml-06-01-tree-text" / "sklearn-1.webp"

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.tree import DecisionTreeClassifier, export_text, plot_tree

# 사전 접촉 대상 8건입니다. 통화가 끝나야 알 수 있는 duration은 처음부터 넣지 않습니다.
X = pd.DataFrame({
    "age": [25, 35, 45, 55, 30, 40, 50, 60],
    "prior": [0, 0, 1, 1, 2, 2, 3, 3],
    "balance": [100, 900, 200, 1200, 300, 1500, 500, 1800],
})
y = np.array([0, 0, 0, 1, 0, 1, 1, 1])

# 심의 자리에서 소리 내어 읽을 트리라 깊이를 2로 묶습니다.
# random_state는 이득이 동률인 후보들 사이에서 같은 선택을 재현하기 위한 것입니다.
model = DecisionTreeClassifier(max_depth=2, random_state=42).fit(X, y)

# feature_names를 넘겨야 규칙이 feature_2가 아니라 balance로 나옵니다.
rules = export_text(model, feature_names=list(X.columns), decimals=0)
print(rules.strip())

# 텍스트 규칙과 같은 트리를 그림으로도 냅니다 — 심의 자료에는 둘 다 들어갑니다.
fig, ax = plt.subplots(figsize=(7.6, 4.2))
plot_tree(model, feature_names=list(X.columns), class_names=["skip", "call"],
          filled=True, rounded=True, fontsize=8, ax=ax)
plt.tight_layout()

OUT.parent.mkdir(parents=True, exist_ok=True)
fig.savefig(OUT, dpi=DPI, facecolor="white")
print(f"wrote {OUT}")
