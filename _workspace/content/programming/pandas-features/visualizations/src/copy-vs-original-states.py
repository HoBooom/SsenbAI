#!/usr/bin/env python3
"""copy-vs-original-states — 대입이 원본에 닿는가 3상태 (섹션 missing-values).

난점: 학습자는 "필터한 결과에 값을 채웠으니 원본도 바뀌었다"고 믿는다. 실제로는
      필터 결과가 사본이라 원본은 그대로이고(조용한 실패), 반대로 이름만 다시 붙인
      경우에는 원본이 함께 바뀐다(조용한 오염).
표현: 이름(변수) 상자 -> 데이터 상자 화살표 다이어그램으로 "어느 데이터에 쓰였는가"를 분해.

상태: chained(사본에만 쓰임) / loc(원본에 쓰임) / alias(이름 두 개, 데이터 하나).
수치 출처: 본문 code 블록 s1d·s1e·s1f의 static_output.
실행: tools/viz/.venv/bin/python copy-vs-original-states.py
"""
from pathlib import Path

from tableframe import (CANVAS, FAINT, INK, MUTED, ORANGE, ORANGE_FILL, PRIMARY,
                        PRIMARY_FILL, arrow, box, canvas, note, save, title)

OUT = Path(__file__).resolve().parent.parent / "frames" / "copy-vs-original-states"


def data_box(ax, x, y, values, face=CANVAS, edge=INK, tcol=INK, label=None,
             label_color=INK):
    """세로 3칸짜리 amount 열 상자."""
    w, h = 20.0, 8.0
    for i, v in enumerate(values):
        box(ax, x, y - i * h, w, h, v, face=face, edge=edge, tcol=tcol, fs=16,
            family="DejaVu Sans Mono")
    if label:
        note(ax, x + w / 2, y + h + 3.5, label, color=label_color, size=16, ha="center")
    return x, y - 2 * h, x + w, y + h


def draw(state):
    fig, ax = canvas()

    if state == "chained":
        title(ax, "Chained assignment writes into a temporary copy")
        data_box(ax, 12, 62, ["12000", "9500", "NaN"], label="orders  (original)")
        arrow(ax, (34, 58), (56, 58), color=MUTED)
        note(ax, 45, 63, 'orders[mask]', color=MUTED, size=14, ha="center",
             family="DejaVu Sans Mono")
        note(ax, 45, 53, "makes a copy", color=MUTED, size=13, ha="center",
             weight="normal")
        data_box(ax, 58, 62, ["0.0"], face=ORANGE_FILL, edge=ORANGE, tcol=ORANGE,
                 label="temporary copy", label_color=ORANGE)
        note(ax, 68, 47, '["amount"] = 0  ->  NaN becomes 0.0', color=ORANGE, size=15, ha="center",
             family="DejaVu Sans Mono")
        note(ax, 68, 41, "value lands here,", color=ORANGE, size=14, ha="center")
        note(ax, 68, 36, "then is thrown away", color=ORANGE, size=14, ha="center")
        arrow(ax, (56, 30), (34, 30), color=FAINT, lw=2.4)
        note(ax, 45, 25, "X   never reaches the original", color=ORANGE, size=15,
             ha="center")
        note(ax, 50, 12, "ChainedAssignmentError warning  ->  orders is unchanged",
             color=INK, size=15, ha="center")

    elif state == "loc":
        title(ax, ".loc assigns in a single step")
        data_box(ax, 12, 62, ["12000", "9500"], label="orders  (original)")
        box(ax, 12, 46, 20.0, 8.0, "0.0", face=PRIMARY_FILL, edge=PRIMARY,
            tcol=PRIMARY, fs=16, family="DejaVu Sans Mono")
        note(ax, 22, 33, "row 3 updated", color=PRIMARY, size=14, ha="center")
        arrow(ax, (58, 58), (34, 58), color=PRIMARY, lw=3.0)
        note(ax, 62, 62, '.loc[mask, "amount"] = 0', color=PRIMARY, size=15,
             family="DejaVu Sans Mono")
        note(ax, 62, 55, "one indexer, one step:", color=MUTED, size=14, weight="normal")
        note(ax, 62, 50, "no intermediate copy exists", color=MUTED, size=14,
             weight="normal")
        note(ax, 50, 12, "no warning, and the value is really there",
             color=INK, size=15, ha="center")

    else:  # alias
        title(ax, "Two names, one table")
        box(ax, 10, 66, 22, 9, "orders", face=CANVAS, edge=INK, fs=17,
            family="DejaVu Sans Mono")
        box(ax, 10, 44, 22, 9, "backup", face=CANVAS, edge=ORANGE, tcol=ORANGE, fs=17,
            family="DejaVu Sans Mono")
        arrow(ax, (32, 70.5), (56, 62), color=INK)
        arrow(ax, (32, 48.5), (56, 56), color=ORANGE)
        data_box(ax, 58, 62, ["12000", "9500", "0.0"], face=ORANGE_FILL, edge=ORANGE,
                 tcol=INK, label="one DataFrame in memory", label_color=ORANGE)
        note(ax, 50, 24, 'backup = orders  copies the name, not the data',
             color=INK, size=15, ha="center", family="DejaVu Sans Mono")
        note(ax, 50, 17, "editing backup edits orders", color=ORANGE, size=15,
             ha="center")
        note(ax, 50, 10, "orders.copy()  is what actually duplicates the table",
             color=PRIMARY, size=15, ha="center", family="DejaVu Sans Mono")

    save(fig, OUT, state)


for s in ("chained", "loc", "alias"):
    draw(s)
