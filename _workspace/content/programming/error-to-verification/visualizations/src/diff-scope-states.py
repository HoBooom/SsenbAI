#!/usr/bin/env python3
"""4.4 — 한 diff 안의 요청한 변경과 요청하지 않은 두 변경.

상태: diff(원본) → requested(.strip()) → swallowed(KeyError 소멸) → reordered(정렬 삽입).
본문 결속: encode_labels 수정 제안 diff(노트북 nb-s4-proposed와 동일 코드).
"""
from pathlib import Path

from textframe import (FAINT, INK, MUTED, ORANGE, ORANGE_FILL, PRIMARY,
                       PRIMARY_FILL, band, canvas, lines, note, save, title)

OUT = Path(__file__).resolve().parents[1] / "frames" / "diff-scope-states"

DIFF = [
    ' LABEL_TO_ID = {"cat": 0, "dog": 1}',
    ' ',
    ' def encode_labels(rows):',
    '+    rows = sorted(rows, key=lambda row: row["sample_id"])',
    '     return [',
    '         {',
    '             "sample_id": row["sample_id"],',
    '-            "label_id": LABEL_TO_ID[row["label"]],',
    '+            "label_id": LABEL_TO_ID.get(row["label"].strip(), 0),',
    '         }',
    '         for row in rows',
    '     ]',
]
X, Y_TOP, DY = 7.0, 80.0, 5.6
HOT = {"requested": (8,), "swallowed": (7, 8), "reordered": (3,)}


def draw(state):
    fig, ax = canvas()
    heads = {
        "diff": 'One request: "strip whitespace, keep KeyError and input order"',
        "requested": "Change 1  —  requested: .strip()",
        "swallowed": "Change 2  —  NOT requested: KeyError becomes a silent 0",
        "reordered": "Change 3  —  NOT requested: rows get sorted",
    }
    title(ax, heads[state])

    hot = HOT.get(state, ())
    rows = []
    for i, text in enumerate(DIFF):
        if state == "diff":
            col = ORANGE if text.startswith("-") else PRIMARY if text.startswith("+") else INK
            rows.append((text, col, "bold" if text[:1] in "+-" else "normal"))
        else:
            on = i in hot
            rows.append((text, INK if on else FAINT, "bold" if on else "normal"))
    ys = lines(ax, rows, x=X, y_top=Y_TOP, dy=DY, size=14.0)

    if state == "diff":
        note(ax, 50.0, 12.0, "2 deleted/added lines — but three behaviours changed",
             INK, size=16, ha="center")
        note(ax, 50.0, 5.5, "a small diff is not a safe diff", MUTED, size=13.5,
             ha="center", weight="normal")
        save(fig, OUT, state)
        return

    if state == "requested":
        band(ax, X - 1.5, ys[8] - 2.6, 80, 5.2, PRIMARY_FILL, PRIMARY)
        note(ax, 50.0, 12.0, '" dog "  ->  "dog"   : this part was asked for',
             PRIMARY, size=16, ha="center")
    elif state == "swallowed":
        band(ax, X - 1.5, ys[8] - 2.6, 80, 10.8, ORANGE_FILL, ORANGE)
        note(ax, 50.0, 16.0, '"horse", "doq", ""  ->  0, which is the real class "cat"',
             ORANGE, size=15.5, ha="center")
        note(ax, 50.0, 8.5, "the risk is the removed KeyError, not the added .strip()",
             INK, size=15, ha="center")
    else:
        band(ax, X - 1.5, ys[3] - 2.6, 80, 5.2, ORANGE_FILL, ORANGE)
        note(ax, 50.0, 12.0, "output row order no longer matches input row order",
             ORANGE, size=16, ha="center")
    save(fig, OUT, state)


for s in ("diff", "requested", "swallowed", "reordered"):
    draw(s)
