# -*- coding: utf-8 -*-
"""ml-08-01-oob-sets 셀 출력 이미지 재현 소스.

셀 `full_solution`과 같은 코드로 같은 figure를 굽는다(plt.show() 대신 savefig).
결정론: 고정 seed(1·2·3) · Agg · figsize/dpi 상수 · facecolor="white" · bbox_inches 미사용.
라벨은 전부 ASCII이므로 한글 폰트 등록이 필요 없다.
"""
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                   "ml-08-01-oob-sets")
FIGSIZE = (6.4, 2.4)
DPI = 200

rows = 6
membership = np.zeros((3, rows), dtype=int)
for position, seed in enumerate((1, 2, 3)):
    sample = np.random.default_rng(seed).integers(0, rows, size=rows)
    membership[position] = np.bincount(sample, minlength=rows)

fig, ax = plt.subplots(figsize=FIGSIZE, dpi=DPI)
ax.imshow(membership, cmap="Blues", vmin=0, vmax=3, aspect="auto")
for t in range(3):
    for r in range(rows):
        ax.text(r, t, membership[t, r], ha="center", va="center")
ax.set_xticks(range(rows))
ax.set_xlabel("row index")
ax.set_yticks(range(3))
ax.set_yticklabels(["tree seed=1", "tree seed=2", "tree seed=3"])
ax.set_title("in-bag count per (tree, row) — 0 means OOB")
plt.tight_layout()
os.makedirs(OUT, exist_ok=True)
fig.savefig(os.path.join(OUT, "numpy-1.webp"), dpi=DPI, facecolor="white")
