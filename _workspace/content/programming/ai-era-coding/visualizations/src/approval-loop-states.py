#!/usr/bin/env python3
"""1.3 승인 전 루프 — AI 초안에서 읽기·검토·테스트·되묻기를 거쳐 다시 읽기로 돌아온다.

md 메모(1.3): `AI 초안 → 읽기 → 위험 지점 표시 → 작은 반례 테스트 → 되묻기 →
수정 diff → 다시 읽기`를 원형 화살표로. 테스트 실패는 루프 밖의 사고가 아니라
수정 근거로 다시 들어오는 신호로 표현한다.
"""
import math
from pathlib import Path

from textframe import (CANVAS, FAINT, INK, MONO, MUTED, ORANGE, ORANGE_FILL,
                       PRIMARY, PRIMARY_FILL, canvas, note, save, title)
from matplotlib.patches import FancyArrowPatch, Rectangle

OUT = Path(__file__).resolve().parent.parent / "frames" / "approval-loop-states"

CX, CY, RX, RY = 50.0, 45.0, 33.0, 27.5
BW, BH = 23.0, 9.0

NODES = [
    ("AI DRAFT", "code arrives"),
    ("READ", "say it in one line"),
    ("MARK RISK", "which rows change"),
    ("TEST", "smallest counterexample"),
    ("ASK OWNER", "rules code cannot decide"),
    ("FIX DIFF", "narrow, evidence-based"),
]


def positions():
    pts = []
    for i in range(len(NODES)):
        ang = math.radians(90.0 - i * 60.0)
        pts.append((CX + RX * math.cos(ang), CY + RY * math.sin(ang)))
    return pts


def rect_edge(cx, cy, dx, dy, pad=1.6):
    """중심에서 (dx,dy) 방향으로 사각형 테두리와 만나는 점(+여백)."""
    norm = math.hypot(dx, dy)
    dx, dy = dx / norm, dy / norm
    tx = (BW / 2 + pad) / abs(dx) if abs(dx) > 1e-9 else 1e9
    ty = (BH / 2 + pad) / abs(dy) if abs(dy) > 1e-9 else 1e9
    t = min(tx, ty)
    return cx + t * dx, cy + t * dy


def node(ax, x, y, label, sub, edge, face, tcolor, scolor):
    ax.add_patch(Rectangle((x - BW / 2, y - BH / 2), BW, BH, facecolor=face,
                           edgecolor=edge, linewidth=2.6, zorder=3,
                           joinstyle="miter"))
    ax.text(x, y + 1.6, label, ha="center", va="center", fontsize=12.5,
            color=tcolor, fontfamily="DejaVu Sans", fontweight="bold", zorder=4)
    ax.text(x, y - 2.4, sub, ha="center", va="center", fontsize=9.5,
            color=scolor, fontfamily=MONO, fontweight="normal", zorder=4)


def draw(state):
    fig, ax = canvas()

    titles = {
        "draft": "Getting the code is the cheap part",
        "loop": "Read, mark, test, ask -- then read again",
        "fail": "A failing test is not an accident, it is input",
    }
    title(ax, titles[state], y=94.5)

    pts = positions()
    active = {
        "draft": [0],
        "loop": [0, 1, 2, 3, 4, 5],
        "fail": [0, 1, 2, 3, 4, 5],
    }[state]

    for i, (x, y) in enumerate(pts):
        on = i in active
        hot = state == "fail" and i in (3, 4)
        if hot:
            edge, face, tcol, scol = ORANGE, ORANGE_FILL, ORANGE, ORANGE
        elif on:
            edge, face, tcol, scol = PRIMARY, PRIMARY_FILL, PRIMARY, MUTED
        else:
            edge, face, tcol, scol = FAINT, CANVAS, FAINT, FAINT
        node(ax, x, y, NODES[i][0], NODES[i][1], edge, face, tcol, scol)

    # 링 화살표 — i -> i+1 (마지막은 다시 READ 로)
    n = len(pts)
    for i in range(n):
        j = (i + 1) % n
        if state == "draft" and i != 0:
            color, lw = FAINT, 1.6
        elif state == "fail" and i == 3:
            color, lw = ORANGE, 3.0
        else:
            color, lw = INK, 2.4
        ax0, ay0 = pts[i]
        ax1, ay1 = pts[j]
        sx, sy = rect_edge(ax0, ay0, ax1 - ax0, ay1 - ay0)
        ex, ey = rect_edge(ax1, ay1, ax0 - ax1, ay0 - ay1)
        ax.add_patch(FancyArrowPatch((sx, sy), (ex, ey), arrowstyle="-|>",
                                     mutation_scale=15, linewidth=lw,
                                     color=color, zorder=2))

    if state == "draft":
        note(ax, 50.0, 45.0, "not approved yet", color=MUTED, size=14.0, ha="center",
             weight="normal")
    elif state == "loop":
        note(ax, 50.0, 47.5, "APPROVE ONLY", color=INK, size=14.0, ha="center")
        note(ax, 50.0, 42.5, "AFTER ONE FULL TURN", color=INK, size=14.0, ha="center")
    else:
        note(ax, 50.0, 47.5, "test fails ->", color=ORANGE, size=13.5, ha="center")
        note(ax, 50.0, 42.5, "ask, then fix", color=ORANGE, size=13.5, ha="center")

    tail = {
        "draft": "a draft you have not read is not a result",
        "loop": "each turn narrows what is still assumed",
        "fail": "the failure names the row, the rule, the fix",
    }[state]
    note(ax, 50.0, 6.0, tail, color=MUTED, size=13.5, ha="center", weight="normal")

    save(fig, OUT, state)


for s in ("draft", "loop", "fail"):
    draw(s)
