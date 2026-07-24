#!/usr/bin/env python3
"""review-loop-states — 붙여넣기 vs 검증 루프 2상태 (섹션 read-review-test-ask).

난점: "읽기·검토·테스트·되묻기"가 네 개의 조언 목록으로 읽히고, 그것이 하나의 루프이며
      건너뛴 대가가 뒤로 밀린다는 구조가 안 보인다.
표현: 박스-화살표 다이어그램(programming-data-track §6 — 흐름·구조 유형).

상태: paste(그대로 붙여넣고 배포 — 버그가 뒤로 밀림) / loop(네 동작이 끼어든 루프).

실행: tools/viz/.venv/bin/python review-loop-states.py
"""
from pathlib import Path

from matplotlib.patches import FancyArrowPatch, Rectangle

from textframe import (FAINT, INK, MUTED, ORANGE, ORANGE_FILL, PRIMARY,
                       PRIMARY_FILL, canvas, note, save, title)

OUT = Path(__file__).resolve().parent.parent / "frames" / "review-loop-states"

ROW_Y, BOX_H = 55.0, 13.0


def box(ax, x, y, w, h, label, edge=INK, face="#ffffff", tcol=INK, lw=2.6, fs=14):
    ax.add_patch(Rectangle((x, y), w, h, facecolor=face, edgecolor=edge,
                           linewidth=lw, zorder=2, joinstyle="miter"))
    ax.text(x + w / 2, y + h / 2, label, ha="center", va="center", fontsize=fs,
            color=tcol, fontfamily="DejaVu Sans", fontweight="bold", zorder=3)


def arrow(ax, p0, p1, color=INK, lw=2.6, style="-|>"):
    ax.add_patch(FancyArrowPatch(p0, p1, arrowstyle=style, mutation_scale=16,
                                 linewidth=lw, color=color, zorder=4,
                                 shrinkA=0, shrinkB=0))


def draw(state):
    fig, ax = canvas()

    if state == "paste":
        title(ax, "Paste and ship  —  the problem is not gone, only later")
        xs, w = [6.0, 30.0, 54.0, 78.0], 19.0
        labels = ["ASK", "AI CODE", "PASTE", "SHIP"]
        for x, label in zip(xs, labels):
            edge = ORANGE if label == "PASTE" else INK
            tcol = ORANGE if label == "PASTE" else INK
            box(ax, x, ROW_Y, w, BOX_H, label, edge=edge, tcol=tcol, fs=15)
        for i in range(3):
            arrow(ax, (xs[i] + w, ROW_Y + BOX_H / 2), (xs[i + 1], ROW_Y + BOX_H / 2))
        cx = xs[3] + w / 2
        arrow(ax, (cx, ROW_Y), (cx, 32.0 + BOX_H), color=ORANGE)
        box(ax, xs[3] - 2.0, 32.0, w + 2.0, BOX_H, "BUG FOUND LATER",
            edge=ORANGE, face=ORANGE_FILL, tcol=ORANGE, fs=13)
        note(ax, 45.0, 38.5, "days later, in a report", color=MUTED, size=14,
             ha="center", weight="normal")
        note(ax, 50.0, 14.0, "nothing between AI CODE and SHIP",
             color=ORANGE, size=16, ha="center")
    else:
        title(ax, "Read, review, test, ask  —  one loop before you ship")
        xs, w = [4.0, 20.0, 36.0, 52.0, 68.0, 84.0], 12.0
        labels = ["ASK", "AI CODE", "READ", "REVIEW", "TEST", "SHIP"]
        for x, label in zip(xs, labels):
            if label in ("READ", "REVIEW", "TEST"):
                box(ax, x, ROW_Y, w, BOX_H, label, edge=PRIMARY,
                    face=PRIMARY_FILL, tcol=PRIMARY, fs=13)
            else:
                box(ax, x, ROW_Y, w, BOX_H, label, fs=13)
        for i in range(5):
            arrow(ax, (xs[i] + w, ROW_Y + BOX_H / 2), (xs[i + 1], ROW_Y + BOX_H / 2))
        back_y = 32.0
        cx_test = xs[4] + w / 2
        cx_ask = xs[0] + w / 2
        arrow(ax, (cx_test, ROW_Y), (cx_test, back_y), color=PRIMARY, style="-")
        arrow(ax, (cx_test, back_y), (cx_ask, back_y), color=PRIMARY, style="-")
        arrow(ax, (cx_ask, back_y), (cx_ask, ROW_Y), color=PRIMARY)
        note(ax, 45.0, back_y - 5.0, "ask:  why this choice?", color=PRIMARY,
             size=15, ha="center")
        note(ax, 50.0, 14.0, "one more lap here, no orange box at the end",
             color=INK, size=16, ha="center")

    ax.add_patch(Rectangle((2.0, 5.0), 96.0, 79.0, facecolor="none",
                           edgecolor=FAINT, linewidth=2.0, zorder=0))
    save(fig, OUT, state)


for s in ("paste", "loop"):
    draw(s)
