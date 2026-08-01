"""셀 출력 재현 소스 — ml-11-04-fold-distribution (계약 §5).

산출: outputs/ml-11-04-fold-distribution/sklearn-1.webp  (1200x640, dpi=200)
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
from sklearn.datasets import make_classification
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedKFold, cross_val_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

X, y = make_classification(
    n_samples=600, n_features=8, n_informative=4,
    n_redundant=1, weights=[0.8, 0.2], random_state=12,
)
# 스케일러를 Pipeline에 묶어야 fold마다 그 fold의 train에서만 fit됩니다.
model = make_pipeline(StandardScaler(), LogisticRegression(max_iter=500, random_state=0))

# splitter는 취향이 아니라 배포 시나리오의 재현입니다. 여기서는 행이 독립인 경우입니다.
cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=3)
scores = cross_val_score(model, X, y, cv=cv, scoring="average_precision", n_jobs=1)

# fold별 support를 함께 적습니다. 양성이 적은 fold의 점수는 크게 흔들립니다.
for fold, (train_index, valid_index) in enumerate(cv.split(X, y), start=1):
    print(
        f"fold {fold}: train={len(train_index)} valid={len(valid_index)} "
        f"positives={int(y[valid_index].sum())} ap={scores[fold - 1]:.3f}"
    )
# 평균 하나만 보고하면 최악 fold가 사라집니다 — 배포를 막아야 할 정보가 그쪽에 있습니다.
print(f"mean={scores.mean():.3f} std={scores.std(ddof=1):.3f} min={scores.min():.3f} max={scores.max():.3f}")

fig, ax = plt.subplots(figsize=(6.0, 3.2))
ax.axhline(scores.mean(), color="tab:red", linewidth=1, label="mean")
ax.scatter(range(1, 6), scores, s=70, zorder=3, color="tab:blue", label="fold score")
ax.annotate("worst fold", xy=(int(np.argmin(scores)) + 1, scores.min()),
            xytext=(-10, -4), textcoords="offset points", ha="right", fontsize=8)
ax.set_xticks(range(1, 6))
ax.set_xlabel("fold")
ax.set_ylabel("average precision")
ax.set_ylim(scores.min() - 0.08, scores.max() + 0.05)
ax.legend(fontsize=8)
plt.tight_layout()

OUT = Path(__file__).resolve().parents[1] / "ml-11-04-fold-distribution" / "sklearn-1.webp"
OUT.parent.mkdir(parents=True, exist_ok=True)
fig.savefig(OUT, dpi=200, facecolor="white")  # bbox_inches="tight" 금지(크기 흔들림)
print(f"wrote {OUT}")
