#!/usr/bin/env python3
"""traceback-layers-states — traceback을 읽는 순서 4상태 (섹션 anatomy-of-an-error).

난점: 학습자는 traceback을 위에서 아래로 읽다가 첫 줄에서 길을 잃는다.
표현: 실제 실행으로 얻은 traceback을 고정폭 텍스트로 그린 뒤, 읽는 순서를 상태로 분해한다.

상태: full(전문) / cause(마지막 줄 = 무엇이) / location(가장 깊은 프레임 = 어디서) /
      flow(File 줄 3개 = 어떻게 도달했나).

원본 출력: 본문 code 블록 preprocess.py의 static_output과 동일(경로만 일반화).
실행: tools/viz/.venv/bin/python traceback-layers-states.py
"""
from pathlib import Path

from matplotlib.patches import Rectangle

from textframe import (FAINT, INK, MUTED, ORANGE, ORANGE_FILL, PRIMARY,
                       PRIMARY_FILL, band, canvas, lines, note, save, title)

OUT = Path(__file__).resolve().parent.parent / "frames" / "traceback-layers-states"

TB = [
    'Traceback (most recent call last):',
    '  File "/home/user/project/preprocess.py", line 8, in <module>',
    '    print(clean(rows))',
    '          ~~~~~^^^^^^',
    '  File "/home/user/project/preprocess.py", line 5, in clean',
    '    return [to_score(r) for r in rows]',
    '            ~~~~~~~~^^^',
    '  File "/home/user/project/preprocess.py", line 2, in to_score',
    '    return float(row["score"])',
    '                 ~~~^^^^^^^^^',
    "KeyError: 'score'",
]

FILE_LINES = (1, 4, 7)      # File ... 줄 인덱스
DEEPEST = (7, 8, 9)         # 가장 깊은 프레임(내 코드의 실제 실패 지점)
LAST = 10                   # 예외 타입 + 메시지

X0, Y_TOP, DY, FS = 6.0, 76.0, 5.6, 14.0
BAND_X, BAND_W = 4.5, 71.0


def draw(state):
    fig, ax = canvas()

    if state == "full":
        title(ax, "A traceback has three layers")
        colors = {}
    elif state == "cause":
        title(ax, "Step 1  —  the last line says WHAT")
        colors = {i: MUTED for i in range(len(TB)) if i != LAST}
    elif state == "location":
        title(ax, "Step 2  —  your deepest frame says WHERE")
        colors = {i: MUTED for i in range(len(TB)) if i not in DEEPEST}
    else:
        title(ax, "Step 3  —  the File lines say HOW IT GOT THERE")
        colors = {i: MUTED for i in range(len(TB)) if i not in FILE_LINES}

    # 강조 띠는 텍스트보다 먼저(뒤에) 그린다
    if state == "cause":
        band(ax, BAND_X, Y_TOP - LAST * DY - 2.6, BAND_W, 5.2, PRIMARY_FILL, PRIMARY)
    elif state == "location":
        y_hi = Y_TOP - DEEPEST[0] * DY + 2.6
        y_lo = Y_TOP - DEEPEST[-1] * DY - 2.6
        band(ax, BAND_X, y_lo, BAND_W, y_hi - y_lo, ORANGE_FILL, ORANGE)
    elif state == "flow":
        for i in FILE_LINES:
            band(ax, BAND_X, Y_TOP - i * DY - 2.6, BAND_W, 5.2, PRIMARY_FILL, PRIMARY)

    rows = []
    for i, text in enumerate(TB):
        col, weight = colors.get(i, INK), "normal"
        if state == "full" and i == LAST:
            weight = "bold"
        elif state == "cause" and i == LAST:
            col, weight = PRIMARY, "bold"
        elif state == "location" and i in DEEPEST:
            col, weight = ORANGE, "bold"
        elif state == "flow" and i in FILE_LINES:
            col, weight = PRIMARY, "bold"
        rows.append((text, col, weight))
    lines(ax, rows, x=X0, y_top=Y_TOP, dy=DY, size=FS)

    # 우측 주석
    if state == "full":
        note(ax, 50, 86, "read it bottom-up, not top-down", color=MUTED, size=15, ha="center", weight="normal")
        note(ax, 79, Y_TOP - LAST * DY, "WHAT", color=PRIMARY)
        note(ax, 79, Y_TOP - DEEPEST[1] * DY, "WHERE", color=ORANGE)
        note(ax, 79, Y_TOP - FILE_LINES[0] * DY, "HOW", color=MUTED)
    elif state == "cause":
        note(ax, 79, Y_TOP - LAST * DY, "type  +  message", color=PRIMARY)
        note(ax, 6, 12, "'score' key is missing  ->  the WHAT is settled here", color=INK, size=15)
    elif state == "location":
        note(ax, 79, Y_TOP - DEEPEST[1] * DY, "your code, line 2", color=ORANGE)
        note(ax, 6, 12, "the innermost frame you own is the place to fix", color=INK, size=15)
    else:
        for k, i in enumerate(FILE_LINES):
            note(ax, 79, Y_TOP - i * DY, f"call {k + 1}", color=PRIMARY)
        note(ax, 6, 12, "outer call at the top,  actual failure at the bottom", color=INK, size=15)

    # 프레임 테두리
    ax.add_patch(Rectangle((3.0, 8.0), 94.0, 75.0, facecolor="none",
                           edgecolor=FAINT, linewidth=2.0, zorder=0))

    save(fig, OUT, state)


for s in ("full", "cause", "location", "flow"):
    draw(s)
