#!/usr/bin/env python3
"""4.5 — 임곗값 0.70에서 > 와 >= 가 갈라놓는 영역.

상태: gt(score > threshold) / ge(score >= threshold).
본문 결속: route_transaction의 0.69 / 0.70 / 0.71 경계 테스트(노트북 nb-s5-boundary).
"""
from pathlib import Path

from textframe import (FAINT, INK, MUTED, ORANGE, ORANGE_FILL, PRIMARY,
                       PRIMARY_FILL, band, canvas, note, save, title)

OUT = Path(__file__).resolve().parents[1] / "frames" / "threshold-boundary-states"

X0, X1 = 12.0, 88.0
LO, HI = 0.67, 0.73
Y = 48.0
POINTS = [("T-302", 0.69), ("T-303", 0.70), ("T-304", 0.71)]


def px(v):
    return X0 + (v - LO) / (HI - LO) * (X1 - X0)


def draw(state):
    fig, ax = canvas()
    title(ax, {
        "gt": 'Implementation:  score > threshold   (boundary excluded)',
        "ge": 'Policy:  "0.70 and above"  ->  score >= threshold',
    }[state])

    cut = px(0.70)
    # approve 구역 / review 구역
    edge = cut + 1.2 if state == "gt" else cut - 1.2
    approve_x1 = review_x0 = edge
    band(ax, X0, Y - 4.0, approve_x1 - X0, 8.0, "#ffffff", FAINT, lw=1.6)
    band(ax, review_x0, Y - 4.0, X1 - review_x0, 8.0, PRIMARY_FILL, PRIMARY, lw=2.6)
    note(ax, (X0 + approve_x1) / 2, Y + 10.0, "approve", MUTED, size=16, ha="center")
    note(ax, (review_x0 + X1) / 2, Y + 10.0, "review", PRIMARY, size=16, ha="center")

    ax.plot([X0, X1], [Y, Y], color=INK, linewidth=2.6, zorder=3)
    ax.plot([cut, cut], [Y - 11.0, Y + 6.0], color=ORANGE, linewidth=3.0, zorder=4)
    note(ax, cut, Y + 20.0, "threshold = 0.70", ORANGE, size=15, ha="center")

    for label, value in POINTS:
        x = px(value)
        routed = (value > 0.70) if state == "gt" else (value >= 0.70)
        col = PRIMARY if routed else MUTED
        ax.plot([x], [Y], marker="s", markersize=13, color=col, zorder=6)
        note(ax, x, Y - 8.0, f"{value:.2f}", INK, size=14, ha="center")
        note(ax, x, Y - 15.0, label, MUTED, size=12.5, ha="center", weight="normal")
        note(ax, x, Y - 22.0, "review" if routed else "approve", col, size=13.5, ha="center")

    if state == "gt":
        note(ax, 50.0, 18.0, "0.70 lands in approve — the policy says it must be review",
             ORANGE, size=16, ha="center")
        note(ax, 50.0, 10.0, "0.91 and 0.24 pass either way: they cannot tell > from >=",
             INK, size=14.5, ha="center", weight="normal")
    else:
        note(ax, 50.0, 18.0, "one character moves exactly one row across the line",
             PRIMARY, size=16, ha="center")
        note(ax, 50.0, 10.0, "after the fix, re-check 0.69 and 0.71 too (regression)",
             INK, size=14.5, ha="center", weight="normal")
    save(fig, OUT, state)


for s in ("gt", "ge"):
    draw(s)
