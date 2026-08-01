#!/usr/bin/env python3
"""pipeline-raw-transformed-monitor
난점: 입력 데이터가 멀쩡해 보여도(RAW 지표 안정) 인코더 사전 오류로 변환 출력이 조용히
      깨질 수 있다 — RAW 모니터만으로는 못 잡고 TRANSFORMED 지표를 함께 봐야 한다.
표현: RAW(missing% / unknown%)와 TRANSFORMED(all-zero% / imputed%) 두 패널 막대.
      normal은 둘 다 baseline 근처, encoder-bug는 RAW 안정인데 all-zero%가 35%로 급등(ORANGE).
출처: OneHotEncoder handle_unknown 사전 불일치 -> 전 범주 0 벡터 급증 모니터링.
자산 텍스트는 한국어 기본(tools/viz/DESIGN.md §3-1) — 영어 원문은 L(ko, en)에 보존.
"""
from pathlib import Path

import sys

from matplotlib.patches import Rectangle, FancyArrowPatch

from tableframe import (canvas, title, note, save, MONO, SANS,
                        CANVAS, INK, PRIMARY, PRIMARY_FILL, ORANGE, ORANGE_FILL,
                        MUTED, FAINT)

sys.path.insert(0, str(Path(__file__).resolve().parents[6] / "tools" / "viz"))
from fonts import L  # noqa: E402

BASE = Path(__file__).resolve().parent.parent
VIZ = "pipeline-raw-transformed-monitor"

Y0 = 22          # baseline (0%)
SCALE = 1.4      # coord units per percent (0..50% -> 0..70)


def bar(ax, x, pct, face, edge, label, lblctr=None):
    h = pct * SCALE
    ax.add_patch(Rectangle((x, Y0), 9, h, facecolor=face, edgecolor=edge,
                           linewidth=2.4, zorder=3, joinstyle="miter"))
    ax.text(x + 4.5, Y0 + h + 3, f"{pct:.0f}%", ha="center", va="bottom",
            fontsize=13, color=edge, fontfamily=SANS, fontweight="bold",
            zorder=4)
    ax.text(x + 4.5, Y0 - 4, label, ha="center", va="center", fontsize=11.5,
            color=MUTED, fontfamily=MONO, fontweight="bold", zorder=4)


def frame(ax, x0, x1, label):
    ax.add_patch(Rectangle((x0, Y0), x1 - x0, 62, facecolor=CANVAS, edgecolor=FAINT,
                           linewidth=1.6, zorder=1, joinstyle="miter"))
    note(ax, (x0 + x1) / 2, 88, label, color=INK, size=15, ha="center")


def draw(state, missing, unknown, allzero, imputed, bug):
    fig, ax = canvas()
    title(ax, L("Pipeline 모니터: RAW 입력 vs TRANSFORMED 출력",
                "Pipeline monitor: RAW inputs vs TRANSFORMED outputs"))

    # baseline reference line
    ax.plot([6, 94], [Y0, Y0], color=INK, lw=2.0, zorder=2)
    # train baseline marker (~5%)
    by = Y0 + 5 * SCALE
    ax.plot([6, 94], [by, by], color=FAINT, lw=1.6, linestyle=(0, (5, 4)), zorder=2)
    note(ax, 95, by, L("train baseline ~5%", "train baseline ~5%"), color=MUTED,
         size=10.5, ha="right", weight="normal")

    frame(ax, 8, 46, "RAW")
    frame(ax, 54, 92, "TRANSFORMED")

    bar(ax, 15, missing, PRIMARY_FILL, PRIMARY, "missing")
    bar(ax, 31, unknown, PRIMARY_FILL, PRIMARY, "unknown")

    if bug:
        bar(ax, 61, allzero, ORANGE_FILL, ORANGE, "all-zero")
    else:
        bar(ax, 61, allzero, PRIMARY_FILL, PRIMARY, "all-zero")
    bar(ax, 77, imputed, PRIMARY_FILL, PRIMARY, "imputed")

    if bug:
        # connector: raw unknown stable -> transformed all-zero broken
        ax.add_patch(FancyArrowPatch((36, Y0 + unknown * SCALE + 6), (61, Y0 + allzero * SCALE),
                                     arrowstyle="-|>", mutation_scale=18, linewidth=2.6,
                                     color=ORANGE, zorder=5,
                                     connectionstyle="arc3,rad=-0.3"))
        note(ax, 50, 78, L("RAW는 안정, TRANSFORMED는 깨짐",
                           "RAW stable, TRANSFORMED broken"),
             color=ORANGE, size=12.5, ha="center")
        note(ax, 50, 74, L("encoder 사전 오류 -> all-zero 벡터",
                           "encoder dictionary error -> all-zero vectors"),
             color=ORANGE, size=11.5, ha="center", weight="normal")
    else:
        note(ax, 50, 78, L("네 지표 모두 baseline 근처입니다",
                           "all four metrics near baseline"),
             color=MUTED, size=12, ha="center", weight="normal")

    save(fig, BASE / "frames" / VIZ, state)


draw("normal",      missing=4, unknown=3, allzero=5,  imputed=4, bug=False)
draw("encoder-bug", missing=4, unknown=3, allzero=35, imputed=4, bug=True)
