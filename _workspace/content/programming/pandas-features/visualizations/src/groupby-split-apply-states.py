#!/usr/bin/env python3
"""groupby-split-apply-states — groupby가 하는 세 가지 일 3상태 (섹션 groupby).

난점: `groupby(...).agg(...)` 한 줄이 결과 표를 내놓는 동안 무슨 일이 일어났는지 보이지
      않는다. 특히 행 수가 10에서 4로 줄어드는 이유와, 결측이 있는 그룹에서 size와
      count가 갈리는 이유가 코드만으로는 잡히지 않는다.
표현: 원본 격자 -> 그룹별 조각 -> 결과 격자의 3단 상태 전환(split-apply-combine).

상태: split(그룹으로 나누기) / apply(그룹마다 계산) / combine(한 줄씩 쌓기).
수치 출처: 본문 code 블록 s4a·s4b의 static_output.
실행: tools/viz/.venv/bin/python groupby-split-apply-states.py
"""
from pathlib import Path

from tableframe import (CANVAS, FAINT, INK, MUTED, ORANGE, ORANGE_FILL, PRIMARY,
                        PRIMARY_FILL, arrow, box, canvas, note, save, table, title)

OUT = Path(__file__).resolve().parent.parent / "frames" / "groupby-split-apply-states"

ROWS = [
    ["u1", "12000"], ["u2", "9500"], ["u1", "NaN"], ["u3", "9900"], ["u2", "15000"],
    ["u1", "8000"], ["u4", "21000"], ["u3", "NaN"], ["u2", "11000"], ["u4", "30000"],
]
GROUPS = {
    "u1": ["12000", "NaN", "8000"],
    "u2": ["9500", "15000", "11000"],
    "u3": ["9900", "NaN"],
    "u4": ["21000", "30000"],
}
MEANS = {"u1": "10000.0", "u2": "11833.3", "u3": "9900.0", "u4": "25500.0"}
SIZES = {"u1": ("3", "2"), "u2": ("3", "3"), "u3": ("2", "1"), "u4": ("2", "2")}

ROW_H = 5.4


def draw(state):
    fig, ax = canvas()

    if state == "split":
        title(ax, "Split: 10 rows become 4 groups")
        style = {(i, 0): (PRIMARY_FILL, PRIMARY, PRIMARY, "bold")
                 for i in range(len(ROWS))}
        for i, r in enumerate(ROWS):
            if r[1] == "NaN":
                style[(i, 1)] = (ORANGE_FILL, ORANGE, ORANGE, "bold")
        table(ax, 20.0, 82.0, ["user_id", "amount"], ROWS, [17.0, 20.0], row_h=ROW_H,
              fs=13, cell_style=style)
        note(ax, 62, 66, 'groupby("user_id")', color=PRIMARY, size=16,
             family="DejaVu Sans Mono")
        note(ax, 62, 58, "u1  ->  rows 1, 3, 6", color=INK, size=14,
             family="DejaVu Sans Mono")
        note(ax, 62, 53, "u2  ->  rows 2, 5, 9", color=INK, size=14,
             family="DejaVu Sans Mono")
        note(ax, 62, 48, "u3  ->  rows 4, 8", color=INK, size=14,
             family="DejaVu Sans Mono")
        note(ax, 62, 43, "u4  ->  rows 7, 10", color=INK, size=14,
             family="DejaVu Sans Mono")
        note(ax, 62, 33, "the key column decides", color=MUTED, size=14, weight="normal")
        note(ax, 62, 28, "how many output rows you get", color=MUTED, size=14,
             weight="normal")
        note(ax, 50, 12, "one group = one row of the result", color=INK, size=16,
             ha="center")

    elif state == "apply":
        title(ax, "Apply: each group is reduced on its own")
        x = 8.0
        for key in ("u1", "u2", "u3", "u4"):
            vals = GROUPS[key]
            box(ax, x, 66, 20, 8, key, face=PRIMARY_FILL, edge=PRIMARY, tcol=PRIMARY,
                fs=17, family="DejaVu Sans Mono")
            for i, v in enumerate(vals):
                na = v == "NaN"
                box(ax, x, 58 - i * 8, 20, 8, v,
                    face=ORANGE_FILL if na else CANVAS,
                    edge=ORANGE if na else INK,
                    tcol=ORANGE if na else INK, fs=15, family="DejaVu Sans Mono",
                    weight="bold" if na else "normal")
            arrow(ax, (x + 10, 30), (x + 10, 24), color=PRIMARY, lw=2.6)
            size, cnt = SIZES[key]
            note(ax, x + 10, 20, f"size {size} / count {cnt}", color=MUTED, size=13,
                 ha="center", weight="normal", family="DejaVu Sans Mono")
            box(ax, x, 6, 20, 8, MEANS[key], face=PRIMARY_FILL, edge=PRIMARY, tcol=INK,
                fs=15, family="DejaVu Sans Mono")
            x += 23
        note(ax, 50, 38, "mean() skips NaN, so size and count part ways",
             color=ORANGE, size=16, ha="center")

    else:  # combine
        title(ax, "Combine: one row per group")
        rows = [
            ["u1", "3", "20000.0", "10000.0"],
            ["u2", "3", "35500.0", "11833.3"],
            ["u3", "2", "9900.0", "9900.0"],
            ["u4", "2", "51000.0", "25500.0"],
        ]
        style = {(i, 0): (PRIMARY_FILL, PRIMARY, PRIMARY, "bold") for i in range(4)}
        table(ax, 12.0, 64.0, ["user_id", "n_orders", "total_amount", "mean_amount"],
              rows, [17.0, 18.0, 22.0, 21.0], row_h=6.4, fs=13, cell_style=style)
        note(ax, 50, 22, "10 order rows  ->  4 user rows", color=INK, size=17,
             ha="center", family="DejaVu Sans Mono")
        note(ax, 50, 15, "this table is already a feature table: the index is the",
             color=MUTED, size=14, ha="center", weight="normal")
        note(ax, 50, 10, "unit you predict for, and every column is a feature",
             color=MUTED, size=14, ha="center", weight="normal")

    save(fig, OUT, state)


for s in ("split", "apply", "combine"):
    draw(s)
