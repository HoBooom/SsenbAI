#!/usr/bin/env python3
"""target-crossfit-rotation — out-of-fold(cross-fit) target encoding rotation.

난점: 누수를 막는 out-of-fold 인코딩이 "왜 자기 fold 를 빼는가"를 놓치기 쉽다.
      각 fold 를 검증 fold 로 둘 때, 그 fold 의 인코딩 값은 오직 나머지 두 fold 의
      통계만으로 계산되어야 하고 자기 자신 통계는 빠져야 한다.
표현: fold 0/1/2 를 나란히 두고, 상태마다 하나를 검증 fold(PRIMARY)로 강조한다.
      나머지 두 fold(FAINT)에서 인코딩 박스로 화살표가 들어오고, 검증 fold 의
      self-loop 는 X 로 지워 "self arrow removed" 를 보인다.
출처: feature-engineering-pipeline 레슨 — cross-fitting / out-of-fold encoding.
자산 텍스트는 한국어 기본(tools/viz/DESIGN.md §3-1) — 영어 원문은 L(ko, en)에 보존.
"""
from pathlib import Path

import sys

import tableframe as tf
from matplotlib.patches import FancyArrowPatch

sys.path.insert(0, str(Path(__file__).resolve().parents[6] / "tools" / "viz"))
from fonts import L  # noqa: E402

OUT = Path(__file__).resolve().parents[1] / "frames" / "target-crossfit-rotation"

FOLDS = [
    ("fold 0", ["r0", "r1"]),
    ("fold 1", ["r2", "r3"]),
    ("fold 2", ["r4", "r5"]),
]
FX = [8, 39, 70]     # left x of each fold box
FW = 22
FY = 52
FH = 30


def fold_box(ax, i, val):
    x = FX[i]
    name, rlist = FOLDS[i]
    if i == val:
        face, edge, tcol = tf.PRIMARY_FILL, tf.PRIMARY, tf.PRIMARY
    else:
        face, edge, tcol = tf.CANVAS, tf.FAINT, tf.MUTED
    tf.box(ax, x, FY, FW, FH, "", face=face, edge=edge, lw=2.6)
    role = "validation" if i == val else L("소스", "source")
    ax.text(x + FW / 2, FY + FH - 5, name, ha="center", va="center", fontsize=16,
            color=tcol, fontfamily=tf.SANS, fontweight="bold", zorder=4)
    ax.text(x + FW / 2, FY + FH - 11, role, ha="center", va="center", fontsize=12,
            color=tcol, fontfamily=tf.SANS, fontweight="bold", zorder=4)
    for k, r in enumerate(rlist):
        ax.text(x + FW / 2, FY + 12 - k * 6.5, r, ha="center", va="center", fontsize=13,
                color=tcol, fontfamily=tf.MONO, fontweight="bold", zorder=4)


def draw(state):
    fig, ax = tf.canvas()
    val = int(state.split("-")[1])
    sources = [i for i in range(3) if i != val]
    tf.title(ax, L("out-of-fold target encoding — %s 제외",
                   "Out-of-fold target encoding — %s held out") % FOLDS[val][0])

    for i in range(3):
        fold_box(ax, i, val)

    # encode box for the validation fold
    ebx, eby, ebw, ebh = 30, 20, 40, 12
    src_names = " + ".join(FOLDS[i][0] for i in sources)
    tf.box(ax, ebx, eby, ebw, ebh,
           f"encode({FOLDS[val][0]}) = stats( {src_names} )",
           face=tf.PRIMARY_FILL, edge=tf.PRIMARY, tcol=tf.PRIMARY, fs=13)
    e_top = (ebx + ebw / 2, eby + ebh)

    # arrows from the two source folds into the encode box
    for i in sources:
        p0 = (FX[i] + FW / 2, FY)
        tf.arrow(ax, p0, (e_top[0] + (i - 1) * 6, e_top[1]), color=tf.PRIMARY, lw=2.8)

    # crossed-out self loop on the validation fold
    vx = FX[val] + FW / 2
    loop = FancyArrowPatch((vx - 6, FY), (vx + 6, FY), arrowstyle="-|>",
                           mutation_scale=14, linewidth=2.4, color=tf.FAINT, zorder=4,
                           connectionstyle="arc3,rad=-1.4", shrinkA=2, shrinkB=2)
    ax.add_patch(loop)
    # X mark over the self loop
    xc, yc = vx, FY - 9
    ax.plot([xc - 5, xc + 5], [yc - 5, yc + 5], color=tf.ORANGE, lw=3.4, zorder=6,
            solid_capstyle="round")
    ax.plot([xc - 5, xc + 5], [yc + 5, yc - 5], color=tf.ORANGE, lw=3.4, zorder=6,
            solid_capstyle="round")
    ax.text(xc, FY - 18, L("자기 화살표 제거", "self arrow removed"), ha="center",
            va="center", fontsize=13, color=tf.ORANGE, fontfamily=tf.SANS,
            fontweight="bold", zorder=6)

    tf.note(ax, 50, 6, L("validation fold의 인코딩은 나머지 fold들의 타깃 통계만 사용합니다",
                         "validation fold uses only the other folds' target stats"),
            color=tf.MUTED, size=14, ha="center")

    tf.save(fig, OUT, state)


for s in ["fold-0", "fold-1", "fold-2"]:
    draw(s)
