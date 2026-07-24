#!/usr/bin/env python3
"""dtype-mismatch-states — 같은 sum(), 다른 결과 2상태 (섹션 type-conversion).

난점: 타입이 어긋난 열은 에러를 내지 않는다. `sum()`이 정상적으로 값을 돌려주기 때문에
      학습자는 그 값이 합계라고 믿는다. "무엇이 더해졌는가"를 눈으로 봐야 감이 잡힌다.
표현: 같은 열을 문자열 상태와 숫자 상태로 나란히 그리고, sum()의 결과 상자를 대비.

상태: text(str dtype -> 이어붙이기) / numeric(float64 -> 진짜 합계).
수치 출처: 본문 code 블록 s3a·s3b의 static_output.
실행: tools/viz/.venv/bin/python dtype-mismatch-states.py
"""
from pathlib import Path

from tableframe import (CANVAS, INK, MUTED, ORANGE, ORANGE_FILL, PRIMARY,
                        PRIMARY_FILL, arrow, box, canvas, note, save, title)

OUT = Path(__file__).resolve().parent.parent / "frames" / "dtype-mismatch-states"

TEXT_VALS = ['"12,000"', '"9,500"', '""', '"990,000"', '"15,000"']
NUM_VALS = ["12000.0", "9500.0", "NaN", "990000.0", "15000.0"]

COL_X, COL_W, CELL_H, TOP = 14.0, 24.0, 8.4, 76.0


def column(ax, values, face, edge, tcol, header):
    box(ax, COL_X, TOP, COL_W, CELL_H, header, face="#f2f4f7", edge=INK, tcol=INK,
        fs=15, family="DejaVu Sans Mono")
    for i, v in enumerate(values):
        box(ax, COL_X, TOP - (i + 1) * CELL_H, COL_W, CELL_H, v, face=face, edge=edge,
            tcol=tcol, fs=15, family="DejaVu Sans Mono", weight="normal")


def draw(state):
    fig, ax = canvas()

    if state == "text":
        title(ax, "sum() on a text column glues the pieces together")
        column(ax, TEXT_VALS, ORANGE_FILL, ORANGE, INK, "amount")
        note(ax, 26, TOP + CELL_H + 4.0, "dtype: str", color=ORANGE, size=15, ha="center",
             family="DejaVu Sans Mono")
        arrow(ax, (40, 46), (54, 46), color=ORANGE, lw=3.0)
        note(ax, 47, 51, ".sum()", color=ORANGE, size=15, ha="center",
             family="DejaVu Sans Mono")
        box(ax, 56, 40, 40, 12, "12,0009,500990,00015,000", face=ORANGE_FILL,
            edge=ORANGE, tcol=INK, fs=14, family="DejaVu Sans Mono", weight="normal")
        note(ax, 76, 34, "len = 24 characters", color=ORANGE, size=15, ha="center",
             family="DejaVu Sans Mono")
        note(ax, 76, 27, "no error, no warning", color=MUTED, size=14, ha="center",
             weight="normal")
        note(ax, 50, 12, "a wrong answer that arrives on time",
             color=INK, size=16, ha="center")

    else:  # numeric
        title(ax, "After conversion the same call really adds")
        column(ax, NUM_VALS, PRIMARY_FILL, PRIMARY, INK, "amount")
        note(ax, 26, TOP + CELL_H + 4.0, "dtype: float64", color=PRIMARY, size=15, ha="center",
             family="DejaVu Sans Mono")
        arrow(ax, (40, 46), (54, 46), color=PRIMARY, lw=3.0)
        note(ax, 47, 51, ".sum()", color=PRIMARY, size=15, ha="center",
             family="DejaVu Sans Mono")
        box(ax, 56, 40, 40, 12, "1026500.0", face=PRIMARY_FILL, edge=PRIMARY, tcol=INK,
            fs=20, family="DejaVu Sans Mono")
        note(ax, 76, 34, 'to_numeric(..., errors="coerce")', color=PRIMARY, size=14,
             ha="center", family="DejaVu Sans Mono")
        note(ax, 76, 27, 'the empty string became NaN, not 0', color=MUTED, size=14,
             ha="center", weight="normal")
        note(ax, 50, 12, "check dtype first, then trust the number",
             color=INK, size=16, ha="center")

    save(fig, OUT, state)


for s in ("text", "numeric"):
    draw(s)
