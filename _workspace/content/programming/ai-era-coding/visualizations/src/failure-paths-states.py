#!/usr/bin/env python3
"""1.4 자신 있는 오답의 네 갈래 검증 경로.

md 메모(1.4): 중앙에 동일하게 매끄러운 AI 답변을 두고 네 갈래로
`이름 실재? → 최소 실행`, `스키마 일치? → columns 확인`, `의미 일치? → 작은 반례`,
`환경 일치? → 버전·테스트`를 연결한다. 에러가 즉시 나는 경로와 조용히 숫자가 나오는
경로를 다른 선 모양으로 구분한다.
"""
from pathlib import Path

from textframe import (CANVAS, FAINT, INK, MONO, MUTED, ORANGE, ORANGE_FILL,
                       PRIMARY, PRIMARY_FILL, canvas, note, save, title)
from matplotlib.patches import FancyArrowPatch, Rectangle

OUT = Path(__file__).resolve().parent.parent / "frames" / "failure-paths-states"

# (질문, 확인 방법, 관찰되는 결과, 즉시 에러인가)
BRANCHES = [
    ("NAME EXISTS?", "call it once", "AttributeError, at once", True),
    ("SCHEMA MATCHES?", "print the columns", "KeyError, at once", True),
    ("MEANING MATCHES?", "hand-checkable rows", "0.250 vs 0.130, both run", False),
    ("SAME ENVIRONMENT?", "lock file + tests", "passes here, fails there", False),
]

QX, QW = 30.0, 25.0
RX, RW = 61.0, 36.0
BH = 12.0
YS = [72.0, 55.5, 39.0, 22.5]


def box(ax, x, y, w, h, edge, face, lw=2.6):
    ax.add_patch(Rectangle((x, y), w, h, facecolor=face, edgecolor=edge,
                           linewidth=lw, zorder=3, joinstyle="miter"))


def draw(state):
    fig, ax = canvas()

    titles = {
        "answer": "One tone of voice, four different kinds of wrong",
        "fast-fail": "Some mistakes the interpreter catches for you",
        "silent": "Some mistakes print a perfectly normal number",
    }
    title(ax, titles[state], y=94.0)

    lit = {
        "answer": set(),
        "fast-fail": {0, 1},
        "silent": {2, 3},
    }[state]

    # 중앙(왼쪽) — 매끄러운 AI 답변
    box(ax, 3.0, 36.0, 22.0, 26.0, INK, CANVAS)
    ax.text(14.0, 57.6, "AI ANSWER", ha="center", va="center", fontsize=13.0,
            color=INK, fontfamily="DejaVu Sans", fontweight="bold", zorder=4)
    for i, line in enumerate(["fluent", "confident", "same tone", "either way"]):
        ax.text(14.0, 52.2 - i * 3.6, line, ha="center", va="center", fontsize=10.5,
                color=MUTED, fontfamily=MONO, fontweight="normal", zorder=4)

    for i, (q, how, result, fast) in enumerate(BRANCHES):
        y = YS[i]
        on = i in lit
        color = (ORANGE if fast else PRIMARY) if on else FAINT
        face = (ORANGE_FILL if fast else PRIMARY_FILL) if on else CANVAS
        tcol = color
        rcol = INK if on else FAINT

        # 답변 -> 질문 갈래선 (즉시 에러=실선, 조용한 오답=점선)
        line = ax.plot([25.0, QX], [49.0, y + BH / 2], color=color,
                       linewidth=2.6 if on else 1.4, zorder=2,
                       solid_capstyle="butt")[0]
        if not fast:
            line.set_linestyle((0, (6, 3)))

        box(ax, QX, y, QW, BH, color, face)
        ax.text(QX + QW / 2, y + BH / 2, q, ha="center", va="center", fontsize=12.0,
                color=tcol, fontfamily="DejaVu Sans", fontweight="bold", zorder=4)

        arrow = FancyArrowPatch((QX + QW, y + BH / 2), (RX, y + BH / 2),
                                arrowstyle="-|>", mutation_scale=15,
                                linewidth=2.6 if on else 1.4, color=color, zorder=3)
        if not fast:
            arrow.set_linestyle((0, (6, 3)))
        ax.add_patch(arrow)

        box(ax, RX, y, RW, BH, color if on else FAINT, CANVAS, lw=2.2)
        ax.text(RX + 1.8, y + BH - 4.2, how, ha="left", va="center", fontsize=11.0,
                color=tcol, fontfamily=MONO, fontweight="bold", zorder=4)
        ax.text(RX + 1.8, y + 4.0, result, ha="left", va="center", fontsize=11.0,
                color=rcol, fontfamily=MONO, fontweight="normal", zorder=4)

    legend = {
        "answer": "pick the check before you trust the tone",
        "fast-fail": "solid path:  the run stops and names the problem",
        "silent": "dashed path:  the run finishes and you must decide",
    }[state]
    note(ax, 50.0, 10.0, legend, color=MUTED, size=13.5, ha="center", weight="normal")

    save(fig, OUT, state)


for s in ("answer", "fast-fail", "silent"):
    draw(s)
