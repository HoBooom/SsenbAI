#!/usr/bin/env python3
"""categorical-unknown-empty-vector — 처음 보는 범주를 어떻게 인코딩하나.

난점: 학습 때 없던 'artist' 요청을 ignore 정책으로 처리하면 [0,0,0]이 되어 known
      baseline과 구분되지 않는다(정보 소실). explicit unknown bucket은 별도 비트로 미지 여부를 남긴다.
표현: 같은 요청 artist를 두 정책에 통과시켜 결과 벡터를 비교한다. ignore는 all-zero에
      FAINT 경고를, bucket은 unknown 비트를 PRIMARY로 켜고 "unseen flagged"를 붙인다.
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

VIZ_ID = "categorical-unknown-empty-vector"
OUT = Path(__file__).resolve().parent.parent / "frames" / VIZ_ID
KNOWN = ["admin", "service", "tech"]


def vector(ax, cy, headers, vals, lit_idx, cw=12):
    n = len(vals)
    total = n * cw
    x0 = 50 - total / 2
    cell = cw - 2.5
    ax.text(x0 - 3.5, cy + 4.5, "[", ha="center", va="center", fontsize=32,
            color=T.INK, fontfamily=T.MONO, zorder=4)
    for i, (hd, v) in enumerate(zip(headers, vals)):
        lit = (i == lit_idx)
        cx = x0 + i * cw
        ax.add_patch(Rectangle((cx, cy), cell, 9,
                               facecolor=T.PRIMARY_FILL if lit else T.CANVAS,
                               edgecolor=T.PRIMARY if lit else T.INK,
                               linewidth=3.2 if lit else 2.0, zorder=3,
                               joinstyle="miter"))
        ax.text(cx + cell / 2, cy + 4.5, str(v), ha="center", va="center",
                fontsize=19, color=T.PRIMARY if lit else T.INK, fontfamily=T.MONO,
                fontweight="bold", zorder=4)
        ax.text(cx + cell / 2, cy - 4.5, hd, ha="center", va="center",
                fontsize=11.5, color=T.PRIMARY if lit else T.MUTED,
                fontfamily=T.MONO, fontweight="bold", zorder=4)
    ax.text(x0 + total + 1.0, cy + 4.5, "]", ha="center", va="center",
            fontsize=32, color=T.INK, fontfamily=T.MONO, zorder=4)


def render(state):
    fig, ax = T.canvas()
    ignore = state == "ignore"
    T.title(ax, L("처음 보는 범주 : ignore는 버리고, unknown 전용 칸은 표시합니다",
                  "unseen category : ignore drops it, bucket flags it"))

    # top flow row: input card -> policy box
    py = 66
    ax.add_patch(Rectangle((10, py), 26, 14, facecolor=T.ORANGE_FILL,
                           edgecolor=T.ORANGE, linewidth=2.8, zorder=2,
                           joinstyle="miter"))
    ax.text(23, py + 9.2, L("새 요청", "new request"), ha="center", va="center", fontsize=12,
            color=T.MUTED, fontfamily=T.SANS, fontweight="bold", zorder=3)
    ax.text(23, py + 4.0, "job = artist", ha="center", va="center", fontsize=15,
            color=T.ORANGE, fontfamily=T.MONO, fontweight="bold", zorder=3)

    pcol = T.PRIMARY if not ignore else T.MUTED
    ax.add_patch(Rectangle((62, py), 28, 14, facecolor=T.CANVAS,
                           edgecolor=pcol, linewidth=3.0, zorder=2,
                           joinstyle="miter"))
    ax.text(76, py + 9.2, L("인코더 정책", "encoder policy"), ha="center", va="center", fontsize=12,
            color=T.MUTED, fontfamily=T.SANS, fontweight="bold", zorder=3)
    ax.text(76, py + 4.0, "ignore" if ignore else L("unknown 전용 칸", "unknown bucket"),
            ha="center", va="center", fontsize=15, color=pcol, fontfamily=T.MONO,
            fontweight="bold", zorder=3)
    T.arrow(ax, (36, py + 7), (62, py + 7), color=T.MUTED, lw=2.6)
    ax.text(49, py + 10, "known: [admin, service, tech]", ha="center",
            va="center", fontsize=10.5, color=T.MUTED, fontfamily=T.MONO, zorder=3)

    # arrow down to centered vector
    T.arrow(ax, (76, py - 1), (76, 52), color=pcol, lw=2.8)

    if ignore:
        vector(ax, 44, KNOWN, [0, 0, 0], -1)
        ax.add_patch(Rectangle((26, 18), 48, 15, facecolor=T.CANVAS,
                               edgecolor=T.FAINT, linewidth=2.0, linestyle="--",
                               zorder=2, joinstyle="miter"))
        ax.text(50, 28, L("전부 0", "all-zero"), ha="center", va="center", fontsize=15,
                color=T.MUTED, fontfamily=T.MONO, fontweight="bold", zorder=3)
        ax.text(50, 22.5, L("known baseline과 구분되지 않습니다 (정보 소실)",
                            "looks like known baseline (info lost)"), ha="center",
                va="center", fontsize=12, color=T.MUTED, fontfamily=T.MONO,
                zorder=3)
    else:
        vector(ax, 44, KNOWN + ["unknown"], [0, 0, 0, 1], 3)
        ax.add_patch(Rectangle((26, 18), 48, 15, facecolor=T.PRIMARY_FILL,
                               edgecolor=T.PRIMARY, linewidth=2.6, zorder=2,
                               joinstyle="miter"))
        ax.text(50, 28, L("unknown 비트 = 1", "unknown bit = 1"), ha="center", va="center",
                fontsize=15, color=T.PRIMARY, fontfamily=T.MONO, fontweight="bold",
                zorder=3)
        ax.text(50, 22.5, L("처음 보는 범주로 표시됩니다 (baseline과 구별)",
                            "unseen flagged (distinct from baseline)"), ha="center",
                va="center", fontsize=12, color=T.INK, fontfamily=T.MONO,
                zorder=3)
    T.save(fig, OUT, state)


if __name__ == "__main__":
    for s in ["ignore", "bucket"]:
        render(s)
