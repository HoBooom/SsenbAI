#!/usr/bin/env python3
"""pipeline-fold-fit-transform
난점: 교차검증에서 fit 통계는 train fold에서만 배우고, val fold에는 transform만 적용해야
      하는데(leakage 방지) 어떤 데이터가 FIT 상자에 연결되는지 헷갈린다.
표현: 3-fold. 한 fold는 validation(PRIMARY)이라 FIT 상자에 선이 없고 TRANSFORM 화살표만
      받는다. 나머지 두 fold만 실선(fit)으로 FIT 상자에 연결. fit=실선, transform=점선.
출처: sklearn Pipeline.fit(train folds) -> transform(val fold), fold별 hold-out.
자산 텍스트는 한국어 기본(tools/viz/DESIGN.md §3-1) — 영어 원문은 L(ko, en)에 보존.
"""
from pathlib import Path

import sys

from matplotlib.patches import FancyArrowPatch

from tableframe import (canvas, title, note, box, arrow, save,
                        CANVAS, INK, PRIMARY, PRIMARY_FILL, MUTED, FAINT)

sys.path.insert(0, str(Path(__file__).resolve().parents[6] / "tools" / "viz"))
from fonts import L  # noqa: E402

BASE = Path(__file__).resolve().parent.parent
VIZ = "pipeline-fold-fit-transform"

FOLD_Y = {0: 64, 1: 42, 2: 20}   # box bottom y
FOLD_CY = {k: v + 6 for k, v in FOLD_Y.items()}


def dashed(ax, p0, p1, color, rad=0.0):
    ax.add_patch(FancyArrowPatch(p0, p1, arrowstyle="-|>", mutation_scale=18,
                                 linewidth=2.6, color=color, zorder=5,
                                 linestyle=(0, (4, 3)), shrinkA=2, shrinkB=2,
                                 connectionstyle=f"arc3,rad={rad}"))


def draw(state, val):
    fig, ax = canvas()
    title(ax, L("교차검증: train fold에서 fit, 남겨 둔 fold에는 transform",
                "Cross-validation: fit on train folds, transform the held-out fold"))

    # FIT box
    box(ax, 54, 40, 34, 26, L("FIT\n(median / scale /\n범주 목록)",
                              "FIT\n(median / scale /\ncategories)"),
        face=CANVAS, edge=INK, tcol=INK, fs=14)
    note(ax, 71, 63, L("train fold에서만 학습됩니다", "learned only from train folds"),
         color=MUTED, size=11.5, ha="center", weight="normal")

    trains = [f for f in (0, 1, 2) if f != val]

    for f in (0, 1, 2):
        is_val = (f == val)
        if is_val:
            style = dict(face=PRIMARY_FILL, edge=PRIMARY, tcol=INK)
            tag, tagc = L("validation (남겨 둠)", "validation (held out)"), PRIMARY
        else:
            style = dict(face=CANVAS, edge=INK, tcol=INK)
            tag, tagc = "train", MUTED
        box(ax, 6, FOLD_Y[f], 20, 12, f"fold {f}", fs=15, **style)
        note(ax, 16, FOLD_Y[f] - 2.4, tag, color=tagc, size=11.5, ha="center")

    # fit arrows (solid black) from train folds -> FIT box left edge
    fit_targets = {trains[0]: 58, trains[1]: 48}
    for f in trains:
        arrow(ax, (26, FOLD_CY[f]), (54, fit_targets[f]), color=INK, lw=2.6)
    note(ax, 40, FOLD_CY[trains[0]] - 3, "fit", color=INK, size=13, ha="center")

    # transform arrow (dashed PRIMARY) FIT -> validation fold
    rad = -0.25 if val == 0 else (0.25 if val == 2 else 0.0)
    dashed(ax, (54, 45), (26, FOLD_CY[val]), color=PRIMARY, rad=rad)
    note(ax, 40, FOLD_CY[val] + (5 if val != 0 else -5),
         "TRANSFORM", color=PRIMARY, size=12.5, ha="center")

    # legend
    ax.plot([8, 16], [8, 8], color=INK, lw=2.6, solid_capstyle="butt")
    note(ax, 18, 8, L("fit = train fold이 통계를 만듭니다",
                      "fit  = train folds build the statistics"), color=INK,
         size=12, ha="left", weight="normal")
    ax.plot([56, 64], [8, 8], color=PRIMARY, lw=2.6, linestyle=(0, (4, 3)))
    note(ax, 66, 8, L("transform = 남겨 둔 fold에 적용합니다",
                      "transform = apply to held-out fold"), color=PRIMARY,
         size=12, ha="left", weight="normal")

    save(fig, BASE / "frames" / VIZ, state)


for s, v in (("fold-0", 0), ("fold-1", 1), ("fold-2", 2)):
    draw(s, v)
