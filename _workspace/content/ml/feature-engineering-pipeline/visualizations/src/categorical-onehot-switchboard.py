#!/usr/bin/env python3
"""categorical-onehot-switchboard — one-hot은 한 열만 켜진다.

난점: one-hot 벡터를 볼 때 열 순서가 고정이라는 점과 정확히 하나만 1이라는 점을 놓치면
      디코딩·정합 검증에서 혼란이 온다.
표현: [admin, service, tech] 순서가 고정된 전구판에서 상태마다 한 열만 채운 원(on)을,
      나머지는 빈 원(off)으로 두고 결과 벡터를 함께 보인다.
출처: feature-engineering-pipeline / categorical-encoding 섹션.
자산 텍스트는 한국어 기본(tools/viz/DESIGN.md §3-1) — 영어 원문은 L(ko, en)에 보존.
"""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import matplotlib
matplotlib.use("Agg")
from matplotlib.patches import Rectangle, Circle  # noqa: E402
import tableframe as T  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parents[6] / "tools" / "viz"))
from fonts import L  # noqa: E402

VIZ_ID = "categorical-onehot-switchboard"
OUT = Path(__file__).resolve().parent.parent / "frames" / VIZ_ID
COLS = ["admin", "service", "tech"]


def render(state):
    fig, ax = T.canvas()
    T.title(ax, L("one-hot 스위치판 : 정확히 한 열만 켜집니다",
                  "one-hot switchboard : exactly one column is lit"))
    on_idx = COLS.index(state)
    vec = [1 if i == on_idx else 0 for i in range(3)]

    # board frame
    bx, by, bw, bh = 14, 40, 72, 34
    ax.add_patch(Rectangle((bx, by), bw, bh, facecolor=T.CANVAS, edgecolor=T.INK,
                           linewidth=2.6, zorder=2, joinstyle="miter"))
    ax.text(bx + bw / 2, by + bh + 3.2, L("열 순서 고정", "fixed column order"),
            ha="center", va="center", fontsize=12.5, color=T.MUTED,
            fontfamily=T.MONO, zorder=4)

    col_cx = [bx + bw * f for f in (0.1667, 0.5, 0.8333)]
    for i, (lab, cx) in enumerate(zip(COLS, col_cx)):
        on = (i == on_idx)
        # column divider cell
        cell_w = bw / 3
        cx0 = bx + i * cell_w
        ax.add_patch(Rectangle((cx0, by), cell_w, bh, facecolor=T.CANVAS,
                               edgecolor=T.FAINT, linewidth=1.4, zorder=2,
                               joinstyle="miter"))
        # header label
        ax.text(cx, by + bh - 5.0, lab, ha="center", va="center", fontsize=15,
                color=T.PRIMARY if on else T.MUTED, fontfamily=T.MONO,
                fontweight="bold", zorder=4)
        # lamp circle
        ax.add_patch(Circle((cx, by + bh * 0.42), 5.6,
                            facecolor=T.PRIMARY if on else T.CANVAS,
                            edgecolor=T.PRIMARY if on else T.FAINT,
                            linewidth=3.0 if on else 2.2, zorder=3))
        ax.text(cx, by + 5.0, L("켜짐", "on") if on else L("꺼짐", "off"),
                ha="center", va="center",
                fontsize=12.5, color=T.PRIMARY if on else T.FAINT,
                fontfamily=T.MONO, fontweight="bold", zorder=4)

    # result vector
    vy = 20
    ax.text(24, vy + 3.5, L("벡터", "vector"), ha="right", va="center", fontsize=14,
            color=T.MUTED, fontfamily=T.SANS, fontweight="bold", zorder=4)
    vx0 = 30
    cw = 12
    ax.text(vx0 - 2.5, vy + 3.5, "[", ha="center", va="center", fontsize=26,
            color=T.INK, fontfamily=T.MONO, zorder=4)
    for i, v in enumerate(vec):
        on = (v == 1)
        cx0 = vx0 + i * cw
        ax.add_patch(Rectangle((cx0, vy), cw - 2, 7,
                               facecolor=T.PRIMARY_FILL if on else T.CANVAS,
                               edgecolor=T.PRIMARY if on else T.INK,
                               linewidth=2.8 if on else 2.0, zorder=3,
                               joinstyle="miter"))
        ax.text(cx0 + (cw - 2) / 2, vy + 3.5, str(v), ha="center", va="center",
                fontsize=17, color=T.PRIMARY if on else T.INK, fontfamily=T.MONO,
                fontweight="bold", zorder=4)
    ax.text(vx0 + 3 * cw + 0.5, vy + 3.5, "]", ha="center", va="center", fontsize=26,
            color=T.INK, fontfamily=T.MONO, zorder=4)
    T.save(fig, OUT, state)


if __name__ == "__main__":
    for s in COLS:
        render(s)
