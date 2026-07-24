#!/usr/bin/env python3
"""log-triage-states — 로그에서 무엇을 남기고 무엇을 버리는가 3상태 (섹션 reading-logs).

난점: 학습자는 로그 전체를 통째로 복사해 붙여넣는다. "어디를 자르는가"가 보이지 않기 때문.
표현: 실제 실행 로그를 고정폭 텍스트로 그린 뒤, 남길 구간을 상태로 분해한다.

상태: all(로그 전체) / failure(첫 실패 지점) / excerpt(실패 + 직전 단서 = 실제로 붙여넣을 발췌).

원본 출력: 본문 code 블록 train.py의 static_output과 동일(경로만 일반화).
실행: tools/viz/.venv/bin/python log-triage-states.py
"""
from pathlib import Path

from matplotlib.patches import Rectangle

from textframe import (FAINT, INK, MUTED, ORANGE, ORANGE_FILL, PRIMARY,
                       PRIMARY_FILL, band, canvas, lines, note, save, title)

OUT = Path(__file__).resolve().parent.parent / "frames" / "log-triage-states"

LOG = [
    'INFO pipeline: config loaded',
    'INFO pipeline: rows loaded: 3',
    'INFO pipeline: processing id=1',
    'INFO pipeline: processing id=2',
    'WARNING pipeline: empty score at id=2',
    'Traceback (most recent call last):',
    '  File "/home/user/project/train.py", line 15, in <module>',
    '    scores.append(float(r["score"]))',
    '                  ~~~~~^^^^^^^^^^^^',
    "ValueError: could not convert string to float: ''",
]

ROUTINE = (0, 1, 2, 3)   # 남기지 않아도 되는 정상 진행 기록
CLUE = 4                 # 실패 직전 단서
FAILURE = (5, 6, 7, 8, 9)  # 첫 실패 지점

X0, Y_TOP, DY, FS = 6.0, 74.0, 5.8, 14.5
BAND_X, BAND_W = 4.5, 68.0


def y_of(i):
    return Y_TOP - i * DY


def draw(state):
    fig, ax = canvas()
    colors = {}

    if state == "all":
        title(ax, "Most of a log is routine progress")
        note(ax, 50, 86, "the failure is only the last few lines",
             color=MUTED, size=15, ha="center", weight="normal")
    elif state == "failure":
        title(ax, "Keep  —  the first failure")
        colors = {i: FAINT for i in list(ROUTINE) + [CLUE]}
        band(ax, BAND_X, y_of(FAILURE[-1]) - 2.7, BAND_W,
             y_of(FAILURE[0]) - y_of(FAILURE[-1]) + 5.4, PRIMARY_FILL, PRIMARY)
    else:
        title(ax, "Keep  —  and the clue right before it")
        colors = {i: FAINT for i in ROUTINE}
        band(ax, BAND_X, y_of(FAILURE[-1]) - 2.7, BAND_W,
             y_of(FAILURE[0]) - y_of(FAILURE[-1]) + 5.4, PRIMARY_FILL, PRIMARY)
        band(ax, BAND_X, y_of(CLUE) - 2.7, BAND_W, 5.4, ORANGE_FILL, ORANGE)

    rows = []
    for i, text in enumerate(LOG):
        col, weight = colors.get(i, INK), "normal"
        if state == "failure" and i in FAILURE:
            col, weight = PRIMARY, "bold"
        elif state == "excerpt" and i in FAILURE:
            col, weight = PRIMARY, "bold"
        elif state == "excerpt" and i == CLUE:
            col, weight = ORANGE, "bold"
        elif state == "all" and i == CLUE:
            col, weight = ORANGE, "bold"
        rows.append((text, col, weight))
    lines(ax, rows, x=X0, y_top=Y_TOP, dy=DY, size=FS)

    if state == "all":
        note(ax, 76, y_of(1), "routine", color=MUTED, size=14, weight="normal")
        note(ax, 76, y_of(CLUE), "warning", color=ORANGE, size=14)
        note(ax, 76, y_of(7), "failure", color=INK, size=14)
    elif state == "failure":
        note(ax, 76, y_of(7), "what broke", color=PRIMARY, size=15)
        note(ax, 6, 12, "start from the bottom: the last traceback is the real failure",
             color=INK, size=15)
    else:
        note(ax, 76, y_of(CLUE), "why id=2", color=ORANGE, size=15)
        note(ax, 76, y_of(7), "what broke", color=PRIMARY, size=15)
        note(ax, 6, 12, "paste these 6 lines, not all 300", color=INK, size=15)

    ax.add_patch(Rectangle((3.0, 8.0), 94.0, 73.0, facecolor="none",
                           edgecolor=FAINT, linewidth=2.0, zorder=0))
    save(fig, OUT, state)


for s in ("all", "failure", "excerpt"):
    draw(s)
