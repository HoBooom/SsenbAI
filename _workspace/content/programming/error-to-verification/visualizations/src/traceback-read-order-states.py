#!/usr/bin/env python3
"""4.1 — traceback을 아래에서 위로 읽는 세 단계.

상태: what(마지막 줄) → where(가장 깊은 내 코드) → how(호출 흐름).
본문 결속: prepare_features.py의 ValueError traceback(노트북 nb-s1-fail 실측).
프레임 내 한글 금지 규칙에 따라 실패 값 '확인중'은 '...'로 줄여 표기한다(본문에서 원문 제시).
"""
from pathlib import Path

from textframe import (FAINT, INK, MUTED, ORANGE, ORANGE_FILL, PRIMARY,
                       PRIMARY_FILL, band, canvas, lines, note, save, title)

OUT = Path(__file__).resolve().parents[1] / "frames" / "traceback-read-order-states"

TB = [
    'Traceback (most recent call last):',
    '  File "prepare_features.py", line 16, in <module>',
    '    print(make_features(shipments))',
    '  File "prepare_features.py", line 7, in make_features',
    '    features.append(to_distance(row))',
    '  File "prepare_features.py", line 2, in to_distance',
    '    return float(row["distance_km"])',
    "ValueError: could not convert string to float: '...'",
]

Y_TOP, DY, X = 78.0, 7.2, 8.0


def draw(state):
    fig, ax = canvas()
    heads = {
        "what": "Step 1  —  the last line says WHAT failed",
        "where": "Step 2  —  your deepest frame says WHERE it stopped",
        "how": "Step 3  —  the File lines say HOW the value arrived",
    }
    title(ax, heads[state])

    rows = []
    for i, text in enumerate(TB):
        hot = (
            (state == "what" and i == 7)
            or (state == "where" and i in (5, 6))
            or (state == "how" and i in (1, 3, 5))
        )
        color = INK if hot else FAINT
        rows.append((text, color, "bold" if hot else "normal"))
    ys = lines(ax, rows, x=X, y_top=Y_TOP, dy=DY, size=15.0)

    if state == "what":
        band(ax, X - 1.5, ys[7] - 3.0, 74, 6.0, ORANGE_FILL, ORANGE)
        note(ax, 84.0, ys[7], "what broke", ORANGE, ha="left")
        note(ax, 50.0, 14.0, "exception type + the offending value", INK, size=16, ha="center")
    elif state == "where":
        band(ax, X - 1.5, ys[6] - 3.0, 74, 13.2, PRIMARY_FILL, PRIMARY)
        note(ax, 84.0, ys[5] - 3.6, "your code", PRIMARY, ha="left")
        note(ax, 50.0, 14.0, "the innermost frame you own is where it stopped", INK, size=16, ha="center")
    else:
        for i, label in zip((1, 3, 5), ("call 3", "call 2", "call 1")):
            band(ax, X - 1.5, ys[i] - 3.0, 74, 6.0, PRIMARY_FILL, PRIMARY)
            note(ax, 84.0, ys[i], label, PRIMARY, ha="left")
        ax.annotate("", xy=(5.0, ys[1] + 1.0), xytext=(5.0, ys[7]),
                    arrowprops=dict(arrowstyle="-|>", color=INK, linewidth=2.4,
                                    mutation_scale=22))
        note(ax, 50.0, 14.0, "read bottom-up: which call carried the bad value", INK, size=16, ha="center")

    note(ax, 50.0, 6.5, "read from the bottom", MUTED, size=14, ha="center", weight="normal")
    save(fig, OUT, state)


for s in ("what", "where", "how"):
    draw(s)
