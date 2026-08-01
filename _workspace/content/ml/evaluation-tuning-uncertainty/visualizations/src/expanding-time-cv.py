#!/usr/bin/env python3
"""V11-19 · expanding time CV와 label gap.

난점: train이 validation보다 항상 과거여야 하고, horizon과 겹치는 최근 라벨은 빼야 한다.
표현: 12개월 축에 expanding train(PRIMARY), 30일 embargo gap(FAINT), 1개월 val(ORANGE).
출처: scikit-learn TimeSeriesSplit documentation.
자산 텍스트는 한국어 기본(DESIGN §3-1) — 영어 원문은 L(ko, en) 두 번째 인자로 보존.
실행: /Users/hobongs/Desktop/SsenbAI/tools/viz/.venv/bin/python expanding-time-cv.py
"""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from tableframe import (  # noqa: E402
    canvas, title, note, table, save, Rectangle,
    INK, PRIMARY, PRIMARY_FILL, ORANGE, ORANGE_FILL, MUTED, FAINT, MONO, L,
)

OUT = Path(__file__).resolve().parent.parent / "frames" / "expanding-time-cv"
STATES = ["fold-1", "fold-2", "fold-3"]
TRAIN_END = {"fold-1": 6, "fold-2": 8, "fold-3": 10}

X0, MW = 10.0, 6.4
YB, BH = 44.0, 12.0


def mx(m):  # left x of month m (1..12)
    return X0 + (m - 1) * MW


def draw(state):
    fig, ax = canvas()
    tend = TRAIN_END[state]
    vmon = tend + 1
    title(ax, L("expanding time CV: train은 언제나 validation보다 앞 (%s)",
                "Expanding time CV: train precedes validation (%s)") % state)

    # month cells outline + labels
    for m in range(1, 13):
        ax.add_patch(Rectangle((mx(m), YB), MW, BH, facecolor="none",
                     edgecolor=FAINT, linewidth=1.4, joinstyle="miter", zorder=1))
        ax.text(mx(m) + MW / 2, YB - 4.5, f"{m}", ha="center", va="center",
                fontsize=11, color=MUTED, fontfamily=MONO, zorder=3)
    note(ax, X0 + 6 * MW, YB - 10.5, L("월", "month"), color=MUTED, size=12, ha="center")

    # train span (months 1..tend)
    ax.add_patch(Rectangle((mx(1), YB), tend * MW, BH, facecolor=PRIMARY_FILL,
                 edgecolor=PRIMARY, linewidth=2.8, joinstyle="miter", zorder=2))
    ax.text(mx(1) + tend * MW / 2, YB + BH / 2, L("TRAIN (늘어남)", "TRAIN (expanding)"),
            ha="center",
            va="center", fontsize=13, color=PRIMARY, fontfamily=MONO,
            fontweight="bold", zorder=4)

    # gap = first 30% of val month (30-day embargo)
    gw = 0.30 * MW
    ax.add_patch(Rectangle((mx(vmon), YB), gw, BH, facecolor=FAINT,
                 edgecolor=MUTED, linewidth=2.0, joinstyle="miter", zorder=3))
    # val = remainder of val month
    ax.add_patch(Rectangle((mx(vmon) + gw, YB), MW - gw, BH, facecolor=ORANGE_FILL,
                 edgecolor=ORANGE, linewidth=2.8, joinstyle="miter", zorder=3))
    ax.text(mx(vmon) + (MW + gw) / 2, YB + BH / 2, "VAL", ha="center", va="center",
            fontsize=12.5, color=ORANGE, fontfamily=MONO, fontweight="bold", zorder=4)

    # gap callout
    note(ax, mx(vmon) + gw / 2, YB + BH + 8.5, L("간격 30일", "gap 30d"), color=MUTED, size=11,
         ha="center")
    ax.add_patch(Rectangle((mx(vmon), YB + BH), gw, 5.5, facecolor="none",
                 edgecolor=MUTED, linewidth=1.2, joinstyle="miter", zorder=3))

    # table
    header = ["fold", L("train 끝", "train end"), L("간격", "gap"), L("val 월", "val month")]
    trows, style = [], {}
    for i, s in enumerate(STATES):
        te = TRAIN_END[s]
        trows.append([f"f{i + 1}", f"m{te}", L("30일", "30d"), f"m{te + 1}"])
        if s == state:
            for c in range(4):
                style[(i, c)] = (ORANGE_FILL, ORANGE, INK, "bold")
    table(ax, 24.0, 32.0, header, trows, col_w=[9, 15, 9, 15], row_h=6.0, fs=12,
          cell_style=style, label=L("fold별 구간", "fold windows"))

    note(ax, 10.0, 88.0, L("train은 항상 val보다 앞에 있습니다", "train always precedes val"),
         color=INK, size=13, ha="left")
    note(ax, 10.0, 6.5, L("예측 기간과 겹치는 최근 train 라벨은 버립니다(embargo 간격)",
                          "drop recent train labels overlapping the horizon (embargo gap)"),
         color=MUTED, size=12, ha="left")
    save(fig, OUT, state)


for s in STATES:
    draw(s)
