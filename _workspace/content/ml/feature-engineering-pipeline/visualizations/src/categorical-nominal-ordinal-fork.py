#!/usr/bin/env python3
"""categorical-nominal-ordinal-fork — 명목/순서 인코딩 갈림길.

난점: 학습자는 범주형이면 무조건 정수로 매핑하려 하지만, 명목(job)에 순서를 부여하면
      존재하지 않는 크기 관계가 모델에 새어 들어간다. 순서(education grade)만 ordinal이 정당하다.
표현: 왼쪽 두 소스 카드(job=무순서, education grade=합의된 순서)가 오른쪽 두 인코딩 경로
      (one-hot 독립 스위치 / ordinal 오름 계단)로 갈라지고, 선택된 경로만 PRIMARY로 켠다.
출처: feature-engineering-pipeline / categorical-encoding 섹션.
자산 텍스트는 한국어 기본(tools/viz/DESIGN.md §3-1) — 영어 원문은 L(ko, en)에 보존.
"""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import matplotlib
matplotlib.use("Agg")
from matplotlib.patches import Rectangle, FancyBboxPatch  # noqa: E402
import tableframe as T  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parents[6] / "tools" / "viz"))
from fonts import L  # noqa: E402

VIZ_ID = "categorical-nominal-ordinal-fork"
OUT = Path(__file__).resolve().parent.parent / "frames" / VIZ_ID


def source_card(ax, x, y, w, h, name, sub, active):
    edge = T.PRIMARY if active else T.FAINT
    face = T.PRIMARY_FILL if active else T.CANVAS
    tcol = T.INK if active else T.MUTED
    lw = 3.2 if active else 2.0
    ax.add_patch(Rectangle((x, y), w, h, facecolor=face, edgecolor=edge,
                           linewidth=lw, zorder=2, joinstyle="miter"))
    ax.text(x + w / 2, y + h * 0.62, name, ha="center", va="center", fontsize=17,
            color=tcol, fontfamily=T.SANS, fontweight="bold", zorder=3)
    ax.text(x + w / 2, y + h * 0.28, sub, ha="center", va="center", fontsize=12.5,
            color=T.MUTED if active else T.FAINT, fontfamily=T.MONO, zorder=3)


def draw_onehot(ax, active):
    edge = T.PRIMARY if active else T.FAINT
    hcol = T.PRIMARY if active else T.MUTED
    x, y, w, h = 40, 51, 56, 33
    ax.add_patch(Rectangle((x, y), w, h, facecolor=T.CANVAS, edgecolor=edge,
                           linewidth=3.0 if active else 1.8, zorder=2, joinstyle="miter"))
    ax.text(x + w / 2, y + h - 4.5, L("one-hot : 독립 스위치",
                                      "one-hot : independent switches"),
            ha="center", va="center", fontsize=14.5, color=hcol,
            fontfamily=T.SANS, fontweight="bold", zorder=4)
    # three switches admin/service/tech; representative admin=1
    labels = ["admin", "service", "tech"]
    bits = [1, 0, 0]
    sx = [45.5, 62.5, 79.5]
    for lab, bit, bx in zip(labels, bits, sx):
        ax.text(bx + 6, y + 22.5, lab, ha="center", va="center", fontsize=12.5,
                color=T.INK if active else T.FAINT, fontfamily=T.MONO,
                fontweight="bold", zorder=4)
        # two-cell toggle: 0 | 1
        for ci, cval in enumerate(["0", "1"]):
            on = (str(bit) == cval)
            cx = bx + ci * 6
            cface = (T.PRIMARY if active else T.FAINT) if on else T.CANVAS
            ctxt = T.CANVAS if on else (T.MUTED if active else T.FAINT)
            ax.add_patch(Rectangle((cx, y + 8), 6, 8,
                                   facecolor=cface,
                                   edgecolor=edge if active else T.FAINT,
                                   linewidth=2.2, zorder=3, joinstyle="miter"))
            ax.text(cx + 3, y + 12, cval, ha="center", va="center", fontsize=13,
                    color=ctxt, fontfamily=T.MONO, fontweight="bold", zorder=4)
    if active:
        ax.text(x + w / 2, y + 3.0, L("스위치 사이에 순서가 없습니다",
                                      "no order between switches"),
                ha="center", va="center", fontsize=11.5, color=T.MUTED,
                fontfamily=T.MONO, zorder=4)


def draw_ordinal(ax, active):
    edge = T.PRIMARY if active else T.FAINT
    hcol = T.PRIMARY if active else T.MUTED
    x, y, w, h = 40, 12, 56, 33
    ax.add_patch(Rectangle((x, y), w, h, facecolor=T.CANVAS, edgecolor=edge,
                           linewidth=3.0 if active else 1.8, zorder=2, joinstyle="miter"))
    ax.text(x + w / 2, y + h - 4.5, L("ordinal : 오름 계단",
                                      "ordinal : ascending stairs"),
            ha="center", va="center", fontsize=14.5, color=hcol,
            fontfamily=T.SANS, fontweight="bold", zorder=4)
    steps = [("low", 0, 7.5), ("med", 1, 13.0), ("high", 2, 18.5)]
    bx = [46, 61, 76]
    sw = 13
    fill = T.PRIMARY_FILL if active else T.CANVAS
    for (lab, val, sh), x0 in zip(steps, bx):
        ax.add_patch(Rectangle((x0, y + 4.5), sw, sh, facecolor=fill,
                               edgecolor=edge if active else T.FAINT,
                               linewidth=2.4, zorder=3, joinstyle="miter"))
        ax.text(x0 + sw / 2, y + 4.5 + sh - 3, str(val), ha="center", va="center",
                fontsize=15, color=T.PRIMARY if active else T.FAINT,
                fontfamily=T.MONO, fontweight="bold", zorder=4)
        ax.text(x0 + sw / 2, y + 2.2, lab, ha="center", va="center", fontsize=12,
                color=T.INK if active else T.FAINT, fontfamily=T.MONO,
                fontweight="bold", zorder=4)


def render(state):
    fig, ax = T.canvas()
    T.title(ax, L("명목(nominal) vs ordinal : 인코딩 경로를 고릅니다",
                  "Nominal vs ordinal : pick the encoding path"))
    nominal = state == "nominal"
    source_card(ax, 5, 55, 24, 16, "job", L("(순서 없음)", "(no order)"), nominal)
    source_card(ax, 5, 26, 24, 16, "education grade",
                L("(합의된 순서)", "(agreed order)"), not nominal)
    draw_onehot(ax, nominal)
    draw_ordinal(ax, not nominal)
    # fork arrows from active card to active path
    if nominal:
        T.arrow(ax, (29, 63), (40, 67), color=T.PRIMARY, lw=3.0)
    else:
        T.arrow(ax, (29, 34), (40, 28), color=T.PRIMARY, lw=3.0)
    T.save(fig, OUT, state)


if __name__ == "__main__":
    for s in ["nominal", "ordinal"]:
        render(s)
