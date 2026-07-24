#!/usr/bin/env python3
"""diff-review-states — AI가 보낸 diff에서 무엇을 확인하는가 3상태 (섹션 reading-diffs).

난점: 학습자는 diff를 "새 코드"로만 읽고, 요청하지 않은 변경이 섞여 들어온 줄을 못 본다.
표현: 실제 difflib 출력을 인라인 diff로 그린 뒤, 요청한 변경/요청하지 않은 변경을 상태로 분해.

상태: raw(diff 그대로) / requested(요청한 변경) / unrequested(요청하지 않은 변경).

원본 출력: 본문 code 블록 difflib.unified_diff의 static_output과 동일.
실행: tools/viz/.venv/bin/python diff-review-states.py
"""
from pathlib import Path

from matplotlib.patches import Rectangle

from textframe import (FAINT, INK, MUTED, ORANGE, ORANGE_FILL, PRIMARY,
                       PRIMARY_FILL, band, canvas, lines, note, save, title)

OUT = Path(__file__).resolve().parent.parent / "frames" / "diff-review-states"

DIFF = [
    '--- a/clean.py',
    '+++ b/clean.py',
    '@@ -1,2 +1,5 @@',
    '-def to_score(row):',
    '-    return float(row["score"])',
    '+def to_score(row, default=0.0):',
    '+    raw = row.get("score", "")',
    '+    if raw == "":',
    '+        return default',
    '+    return float(raw)',
]

HEADER = (0, 1, 2)
REMOVED = (3, 4)
REQUESTED = (5, 7, 8)      # 빈 문자열이면 기본값 — 실제로 요청한 변경
UNREQUESTED = (4, 6)       # [] -> .get() — 요청하지 않은 동작 변경

X0, Y_TOP, DY, FS = 8.0, 74.0, 5.6, 15.5
BAND_X, BAND_W = 6.0, 60.0


def y_of(i):
    return Y_TOP - i * DY


def draw(state):
    fig, ax = canvas()
    colors = {i: MUTED for i in HEADER}

    if state == "raw":
        title(ax, "A diff is a pair: what left, what arrived")
        note(ax, 50, 86, "minus lines are the old code, plus lines are the new code",
             color=MUTED, size=15, ha="center", weight="normal")
        for i in REMOVED:
            colors[i] = MUTED
    elif state == "requested":
        title(ax, "1. What you asked for")
        for i in range(len(DIFF)):
            if i not in REQUESTED:
                colors[i] = FAINT
        for i in REQUESTED:
            band(ax, BAND_X, y_of(i) - 2.6, BAND_W, 5.2, PRIMARY_FILL, PRIMARY)
    else:
        title(ax, "2. What you did not ask for")
        for i in range(len(DIFF)):
            if i not in UNREQUESTED:
                colors[i] = FAINT
        for i in UNREQUESTED:
            band(ax, BAND_X, y_of(i) - 2.6, BAND_W, 5.2, ORANGE_FILL, ORANGE)

    rows = []
    for i, text in enumerate(DIFF):
        col, weight = colors.get(i, INK), "normal"
        if state == "requested" and i in REQUESTED:
            col, weight = PRIMARY, "bold"
        elif state == "unrequested" and i in UNREQUESTED:
            col, weight = ORANGE, "bold"
        rows.append((text, col, weight))
    lines(ax, rows, x=X0, y_top=Y_TOP, dy=DY, size=FS)

    if state == "raw":
        note(ax, 70, y_of(3.5), "old", color=MUTED, size=15)
        note(ax, 70, y_of(7), "new", color=INK, size=15)
        note(ax, 8, 12, "read the minus and plus lines as one pair, not as new code alone",
             color=INK, size=15)
    elif state == "requested":
        note(ax, 70, y_of(7), "empty  ->  default", color=PRIMARY, size=15)
        note(ax, 8, 12, "the request was: return a default when the score is empty",
             color=INK, size=15)
    else:
        note(ax, 70, y_of(5), '[ ]  ->  .get( )', color=ORANGE, size=15)
        note(ax, 8, 12, "a missing key no longer raises KeyError  —  nobody asked for that",
             color=INK, size=15)

    ax.add_patch(Rectangle((3.0, 8.0), 94.0, 73.0, facecolor="none",
                           edgecolor=FAINT, linewidth=2.0, zorder=0))
    save(fig, OUT, state)


for s in ("raw", "requested", "unrequested"):
    draw(s)
