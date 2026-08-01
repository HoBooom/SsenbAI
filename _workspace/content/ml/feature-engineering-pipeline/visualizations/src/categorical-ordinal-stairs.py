#!/usr/bin/env python3
"""categorical-ordinal-stairs — 순서를 수치 거리로 옮긴 계단.

난점: ordinal 인코딩에서 unknown=-1은 low보다 낮은 등급이 아니라 순서 밖의 값이다.
      이를 계단의 한 칸으로 오해하면 모델이 가짜 거리(-1<0<1<2)를 학습한다.
표현: low=0, medium=1, high=2를 오름 계단으로 두고 선택 값을 PRIMARY로 강조하며,
      unknown=-1은 계단 밖 점선 상자에 분리해 순서 밖임을 못박는다.
출처: feature-engineering-pipeline / categorical-encoding 섹션.
자산 텍스트는 한국어 기본(tools/viz/DESIGN.md §3-1) — 영어 원문은 L(ko, en)에 보존.
"""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import matplotlib
matplotlib.use("Agg")
from matplotlib.patches import Rectangle  # noqa: E402
import tableframe as T  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parents[6] / "tools" / "viz"))
from fonts import L  # noqa: E402

VIZ_ID = "categorical-ordinal-stairs"
OUT = Path(__file__).resolve().parent.parent / "frames" / VIZ_ID
STEPS = [("low", 0), ("medium", 1), ("high", 2)]


def render(state):
    fig, ax = T.canvas()
    T.title(ax, L("ordinal 계단 : 순서가 수치 거리로 바뀝니다",
                  "ordinal stairs : order becomes numeric distance"))

    base_y = 18
    step_x = [22, 42, 62]
    sw = 16
    heights = [16, 26, 36]
    for (lab, val), x0, sh in zip(STEPS, step_x, heights):
        sel = (state == lab)
        face = T.PRIMARY_FILL if sel else T.CANVAS
        edge = T.PRIMARY if sel else T.FAINT
        tcol = T.PRIMARY if sel else T.MUTED
        ax.add_patch(Rectangle((x0, base_y), sw, sh, facecolor=face, edgecolor=edge,
                               linewidth=3.4 if sel else 2.0, zorder=3,
                               joinstyle="miter"))
        ax.text(x0 + sw / 2, base_y + sh - 5.0, str(val), ha="center", va="center",
                fontsize=22, color=tcol, fontfamily=T.MONO, fontweight="bold",
                zorder=4)
        ax.text(x0 + sw / 2, base_y - 4.0, lab, ha="center", va="center",
                fontsize=14, color=T.INK if sel else T.MUTED, fontfamily=T.MONO,
                fontweight="bold", zorder=4)
    # ground line under stairs
    ax.plot([20, 82], [base_y, base_y], color=T.INK, linewidth=2.2, zorder=2)
    ax.annotate("", xy=(80, base_y + 42), xytext=(80, base_y + 2),
                arrowprops=dict(arrowstyle="-|>", color=T.MUTED, lw=1.8), zorder=2)
    ax.text(83, base_y + 22, L("등급 상승", "grade up"), ha="left", va="center", fontsize=11.5,
            color=T.MUTED, fontfamily=T.MONO, rotation=90, zorder=4)

    # unknown = -1 dashed off-stairs box
    ub = (state == "unknown")
    ux, uy, uw, uh = 6, 62, 22, 14
    ax.add_patch(Rectangle((ux, uy), uw, uh, facecolor=T.PRIMARY_FILL if ub else T.CANVAS,
                           edgecolor=T.PRIMARY if ub else T.MUTED,
                           linewidth=3.2 if ub else 2.0, linestyle="--",
                           zorder=3, joinstyle="miter"))
    ax.text(ux + uw / 2, uy + uh * 0.62, "unknown = -1", ha="center", va="center",
            fontsize=14, color=T.PRIMARY if ub else T.MUTED, fontfamily=T.MONO,
            fontweight="bold", zorder=4)
    ax.text(ux + uw / 2, uy + uh * 0.24, L("순서 밖", "outside the order"), ha="center",
            va="center", fontsize=11, color=T.MUTED, fontfamily=T.MONO, zorder=4)

    if ub:
        T.note(ax, 32, 68, L("낮은 등급이 아니라  ->  순서 밖입니다",
                             "not a lower grade  ->  outside the order"),
               color=T.PRIMARY, size=14)
    T.save(fig, OUT, state)


if __name__ == "__main__":
    for s in ["low", "medium", "high", "unknown"]:
        render(s)
