#!/usr/bin/env python3
"""shape-error-read-states — shape 에러 메시지를 읽는 순서 3상태 (섹션 debugging-shape-errors).

난점: matmul 에러의 마지막 줄은 'operand 1', 'core dimension 0', 'gufunc signature'처럼
낯선 말로 가득해 학습자가 어느 배열의 어느 축이 문제인지 못 짚고 통째로 복사해 붙인다.
표현: 실측 traceback을 고정폭 텍스트로 그리고, 결정적 정보 → 수정 지점 순으로 강조.

상태: full(전문) / decode(마지막 줄의 두 숫자와 operand 번호) / fix(내 코드 프레임)

원본 출력: 본문 code 블록 train.py의 static_output과 동일(경로만 일반화 —
programming-data-track §4). 마지막 줄은 프레임 폭에 맞춰 두 줄로 접어 그렸다.
실행: tools/viz/.venv/bin/python shape-error-read-states.py
"""
from pathlib import Path

from matplotlib.patches import Rectangle

from textframe import (FAINT, INK, MUTED, ORANGE, ORANGE_FILL, PRIMARY,
                       PRIMARY_FILL, band, canvas, lines, note, save, title)

OUT = Path(__file__).resolve().parent.parent / "frames" / "shape-error-read-states"

TB = [
    'Traceback (most recent call last):',
    '  File "/home/user/project/train.py", line 8, in <module>',
    '    print(forward(X, W).shape)',
    '          ~~~~~~~^^^^^^',
    '  File "/home/user/project/train.py", line 4, in forward',
    '    return X @ W',
    '           ~~^~~',
    'ValueError: matmul: Input operand 1 has a mismatch in its core',
    '    dimension 0, with gufunc signature (n?,k),(k,m?)->(n?,m?)',
    '    (size 5 is different from 10)',
]

MSG = (7, 8, 9)      # 마지막 줄(접어 그린 3줄)
DEEPEST = (4, 5, 6)  # 내 코드의 가장 깊은 프레임

X0, Y_TOP, DY, FS = 6.0, 80.0, 5.4, 13.0
BAND_X, BAND_W = 4.5, 74.0


def draw(state):
    fig, ax = canvas()

    if state == "full":
        title(ax, "A shape error names the operand, the axis, and the two sizes")
        colors = {}
    elif state == "decode":
        title(ax, "Step 1  —  which operand, which axis, which two sizes")
        colors = {i: MUTED for i in range(len(TB)) if i not in MSG}
    else:
        title(ax, "Step 2  —  the line that owns the two shapes")
        colors = {i: MUTED for i in range(len(TB)) if i not in DEEPEST}

    if state == "decode":
        y_hi = Y_TOP - MSG[0] * DY + 2.7
        y_lo = Y_TOP - MSG[-1] * DY - 2.7
        band(ax, BAND_X, y_lo, BAND_W, y_hi - y_lo, PRIMARY_FILL, PRIMARY)
    elif state == "fix":
        y_hi = Y_TOP - DEEPEST[0] * DY + 2.7
        y_lo = Y_TOP - DEEPEST[-1] * DY - 2.7
        band(ax, BAND_X, y_lo, BAND_W, y_hi - y_lo, ORANGE_FILL, ORANGE)

    rows = []
    for i, text in enumerate(TB):
        col, weight = colors.get(i, INK), "normal"
        if state == "full" and i in MSG:
            weight = "bold"
        elif state == "decode" and i in MSG:
            col, weight = PRIMARY, "bold"
        elif state == "fix" and i in DEEPEST:
            col, weight = ORANGE, "bold"
        rows.append((text, col, weight))
    lines(ax, rows, x=X0, y_top=Y_TOP, dy=DY, size=FS)

    if state == "full":
        note(ax, 82, Y_TOP - DEEPEST[1] * DY, "your code", color=MUTED)
        note(ax, 82, Y_TOP - MSG[1] * DY, "the message", color=MUTED)
        note(ax, 50, 87, "no line number tells you the shapes  —  the message does",
             color=MUTED, size=15, ha="center", weight="normal")
    elif state == "decode":
        note(ax, 6, 23, "operand 1  =  the RIGHT-hand array  ->  W", color=PRIMARY, size=15)
        note(ax, 6, 16.0, "core dimension 0  =  its first axis  ->  W.shape[0] = 5", color=PRIMARY, size=15)
        note(ax, 6, 9, "5 vs 10  =  W.shape[0] against X.shape[1]", color=INK, size=15)
    else:
        note(ax, 6, 20, "print(X.shape, W.shape) right above this line", color=ORANGE, size=15)
        note(ax, 6, 12.5, "then ask: which of the two is wrong  —  not which one to reshape",
             color=INK, size=15)

    ax.add_patch(Rectangle((3.0, 4.0), 94.0, 80.0, facecolor="none",
                           edgecolor=FAINT, linewidth=2.0, zorder=0))

    save(fig, OUT, state)


for s in ("full", "decode", "fix"):
    draw(s)
