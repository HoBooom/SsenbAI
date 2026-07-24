#!/usr/bin/env python3
"""missing-meaning-states — 결측 두 종류와 처리 결과 3상태 (섹션 missing-values).

난점: 학습자는 NaN을 한 덩어리로 보고 일괄 평균 대체를 기본값처럼 쓴다.
표현: 본문 예제(주문 로그 10행) 격자에서 amount의 NaN(미기록)과 coupon의 NaN(해당 없음)을
      다른 색으로 구분하고, 평균 대체가 격자에 실제로 무엇을 박아 넣는지 보여 준다.

상태: raw(원본 표 + 두 종류 NaN) / mean(평균 대체 결과) / meaning(의미별 처리).
수치 출처: 본문 code 블록 s1a·s1b의 static_output(mean 137062.5, std 344714.4 -> 304009.5).
실행: tools/viz/.venv/bin/python missing-meaning-states.py
"""
from pathlib import Path

from tableframe import (CANVAS, FAINT, INK, MUTED, ORANGE, ORANGE_FILL, PRIMARY,
                        PRIMARY_FILL, canvas, note, save, table, title)

OUT = Path(__file__).resolve().parent.parent / "frames" / "missing-meaning-states"

HEADER = ["order_id", "amount", "coupon"]
ROWS = [
    ["1", "12000", "NaN"],
    ["2", "9500", "WELCOME"],
    ["3", "NaN", "NaN"],
    ["4", "990000", "NaN"],
    ["5", "15000", "SPRING"],
    ["6", "8000", "NaN"],
    ["7", "21000", "NaN"],
    ["8", "NaN", "NaN"],
    ["9", "11000", "SPRING"],
    ["10", "30000", "NaN"],
]
AMOUNT_NA = (2, 7)                                   # amount 결측 행
COUPON_NA = (0, 2, 3, 5, 6, 7, 9)                    # coupon 결측 행

X, Y_TOP, COL_W, ROW_H = 20.0, 82.0, [16.0, 18.0, 20.0], 5.6


def draw(state):
    fig, ax = canvas()
    rows = [r[:] for r in ROWS]
    style = {}

    if state == "raw":
        title(ax, "Two kinds of NaN in one table")
        for i in AMOUNT_NA:
            style[(i, 1)] = (ORANGE_FILL, ORANGE, ORANGE, "bold")
        for i in COUPON_NA:
            style[(i, 2)] = (PRIMARY_FILL, PRIMARY, PRIMARY, "bold")
        note(ax, 76, 66, "amount NaN", color=ORANGE, size=15)
        note(ax, 76, 61, "= not recorded", color=MUTED, size=13, weight="normal")
        note(ax, 76, 45, "coupon NaN", color=PRIMARY, size=15)
        note(ax, 76, 40, "= not applicable", color=MUTED, size=13, weight="normal")
        note(ax, 50, 12, "same symbol, different meaning", color=INK, size=15,
             ha="center")

    elif state == "mean":
        title(ax, "fillna(mean) writes this into the table")
        for i in AMOUNT_NA:
            rows[i][1] = "137062.5"
            style[(i, 1)] = (ORANGE_FILL, ORANGE, ORANGE, "bold")
        note(ax, 76, 66, "mean = 137062.5", color=ORANGE, size=15)
        note(ax, 76, 61, "pulled up by 990000", color=MUTED, size=13, weight="normal")
        note(ax, 76, 45, "std  344714 -> 304010", color=INK, size=14)
        note(ax, 76, 40, "spread shrinks", color=MUTED, size=13, weight="normal")
        note(ax, 50, 12,
             "two orders now claim a value no customer ever paid", color=ORANGE,
             size=15, ha="center")

    else:  # meaning
        title(ax, "Handle each kind by what it means")
        for i in AMOUNT_NA:
            rows[i][1] = "keep NaN"
            style[(i, 1)] = (CANVAS, ORANGE, ORANGE, "bold")
        for i in COUPON_NA:
            rows[i][2] = "NONE"
            style[(i, 2)] = (PRIMARY_FILL, PRIMARY, PRIMARY, "bold")
        note(ax, 76, 66, "amount", color=ORANGE, size=15)
        note(ax, 76, 61, "keep NaN or drop rows", color=MUTED, size=13, weight="normal")
        note(ax, 76, 56, "-> never invent a price", color=MUTED, size=13, weight="normal")
        note(ax, 76, 42, "coupon", color=PRIMARY, size=15)
        note(ax, 76, 37, "NaN -> 'NONE' category", color=MUTED, size=13, weight="normal")
        note(ax, 76, 32, "+ used_coupon = 0 / 1", color=MUTED, size=13, weight="normal")
        note(ax, 50, 12, "one column, one decision", color=INK, size=15, ha="center")

    table(ax, X, Y_TOP, HEADER, rows, COL_W, row_h=ROW_H, fs=13, cell_style=style)
    save(fig, OUT, state)


for s in ("raw", "mean", "meaning"):
    draw(s)
