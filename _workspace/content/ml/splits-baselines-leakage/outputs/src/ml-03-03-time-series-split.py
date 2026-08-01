"""셀 출력 재현 소스 — ml-03-03-time-series-split (계약 §5).

산출: outputs/ml-03-03-time-series-split/sklearn-1.webp  (1400×560, dpi=200)
셀의 full_solution과 동일한 계산·동일한 플롯이며, plt.show() 대신 savefig로 굽는다.
난수 없음(TimeSeriesSplit은 결정론) — 시드 불필요.

    tools/viz/.venv/bin/python <this file>
"""
from __future__ import annotations

import matplotlib

matplotlib.use("Agg")  # 백엔드 고정(계약 §5.1)

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from sklearn.model_selection import TimeSeriesSplit

FIGSIZE = (7.0, 2.8)
DPI = 200
OUT = Path(__file__).resolve().parents[1] / "ml-03-03-time-series-split" / "sklearn-1.webp"

X = np.arange(12).reshape(-1, 1)
splitter = TimeSeriesSplit(n_splits=3, test_size=2, gap=1)
folds = list(splitter.split(X))

fig, ax = plt.subplots(figsize=FIGSIZE)
for i, (tr, va) in enumerate(folds, start=1):
    ax.barh(i, len(tr), left=tr[0], color="tab:blue", label="train" if i == 1 else None)
    ax.barh(i, 1, left=tr[-1] + 1, color="lightgray", label="gap" if i == 1 else None)
    ax.barh(i, len(va), left=va[0], color="tab:orange", label="valid" if i == 1 else None)
ax.set_xlabel("row index (time order)")
ax.set_ylabel("fold")
ax.set_yticks([1, 2, 3])
ax.set_ylim(0.4, 4.2)  # 범례가 fold 3 막대를 가리지 않도록 위쪽을 비웁니다
ax.legend(loc="upper left", fontsize=8, ncol=3)
plt.tight_layout()

OUT.parent.mkdir(parents=True, exist_ok=True)
fig.savefig(OUT, dpi=DPI, facecolor="white")  # bbox_inches="tight" 금지(크기 흔들림)
print(f"wrote {OUT} ({FIGSIZE[0] * DPI:.0f}x{FIGSIZE[1] * DPI:.0f})")
