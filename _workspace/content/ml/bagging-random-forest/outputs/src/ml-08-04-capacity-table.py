# -*- coding: utf-8 -*-
"""ml-08-04-capacity-table 셀 출력 이미지 재현 소스.

결정론: make_classification(random_state=9) · RandomForestClassifier(random_state=2, n_jobs=1)
· Agg · figsize/dpi 상수 · facecolor="white".
"""
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402
from sklearn.datasets import make_classification  # noqa: E402
from sklearn.ensemble import RandomForestClassifier  # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                   "ml-08-04-capacity-table")
FIGSIZE = (6.4, 3.2)
DPI = 200

X, y = make_classification(
    n_samples=240, n_features=8, n_informative=5,
    n_redundant=1, random_state=9
)
rows = []
for tree_count, depth in ((40, 3), (80, 3), (80, None)):
    forest = RandomForestClassifier(
        n_estimators=tree_count, max_depth=depth,
        oob_score=True, random_state=2, n_jobs=1
    )
    forest.fit(X, y)
    nodes = sum(int(tree.tree_.node_count) for tree in forest.estimators_)
    rows.append({"trees": tree_count, "depth": str(depth),
                 "oob": round(forest.oob_score_, 3), "nodes": nodes})

budget = pd.DataFrame(rows)
fig, ax = plt.subplots(figsize=FIGSIZE, dpi=DPI)
ax.plot(budget["nodes"], budget["oob"], marker="o")
# 마지막 점은 라벨을 왼쪽으로 붙입니다 — 오른쪽으로 두면 그림 밖으로 잘립니다.
for (_, row), offset, align in zip(budget.iterrows(), [(8, 6), (8, 6), (-8, 6)],
                                   ["left", "left", "right"]):
    ax.annotate(f"trees={row['trees']}, depth={row['depth']}",
                (row["nodes"], row["oob"]), textcoords="offset points",
                xytext=offset, ha=align)
ax.set_xlabel("total nodes")
ax.set_ylabel("oob accuracy")
ax.set_xlim(0, 6200)
ax.set_ylim(0.775, 0.870)
plt.tight_layout()
os.makedirs(OUT, exist_ok=True)
fig.savefig(os.path.join(OUT, "sklearn-1.webp"), dpi=DPI, facecolor="white")
