#!/usr/bin/env python3
"""merge-rows-states — merge 뒤 행 수가 어떻게 달라지는가 4상태 (섹션 merge-and-concat).

난점: how와 키 중복이 결과 행 수를 바꾸는데, 코드만 보면 "옆으로 붙었다"는 인상만 남는다.
      특히 오른쪽 표에 키가 중복될 때 행이 늘어나는 현상은 표로 봐야 납득된다.
표현: 두 입력 표 -> 결과 표 상태 전환(트랙 표준 §6 JOIN 표현).

상태: tables(두 입력 표) / inner(교집합) / left(왼쪽 보존) / dup(키 중복으로 행 증가).
수치 출처: 본문 code 블록 s5a·s5b의 static_output.
실행: tools/viz/.venv/bin/python merge-rows-states.py
"""
from pathlib import Path

from tableframe import (CANVAS, FAINT, INK, MUTED, ORANGE, ORANGE_FILL, PRIMARY,
                        PRIMARY_FILL, arrow, canvas, note, save, table, title)

OUT = Path(__file__).resolve().parent.parent / "frames" / "merge-rows-states"

LEFT_ROWS = [["u1", "3"], ["u2", "3"], ["u3", "2"], ["u4", "2"]]
RIGHT_ROWS = [["u1", "A"], ["u2", "B"], ["u3", "A"], ["u5", "C"]]
DUP_ROWS = [["u1", "A"], ["u1", "A+"], ["u2", "B"], ["u3", "A"]]

L_X, R_X, TOP = 8.0, 56.0, 84.0
L_W, R_W = [15.0, 18.0], [15.0, 14.0]
RES_X, RES_TOP = 26.0, 46.0
RES_W = [15.0, 18.0, 14.0]
ROW_H = 5.4

KEYSTYLE = {(i, 0): (PRIMARY_FILL, PRIMARY, PRIMARY, "bold") for i in range(4)}


def inputs(ax, right_rows, right_label, dup=False):
    table(ax, L_X, TOP, ["user_id", "n_orders"], LEFT_ROWS, L_W, row_h=ROW_H, fs=13,
          cell_style=KEYSTYLE, label="feat  (left)")
    style = dict(KEYSTYLE)
    if dup:
        style[(0, 0)] = (ORANGE_FILL, ORANGE, ORANGE, "bold")
        style[(1, 0)] = (ORANGE_FILL, ORANGE, ORANGE, "bold")
    table(ax, R_X, TOP, ["user_id", "grade"], right_rows, R_W, row_h=ROW_H, fs=13,
          cell_style=style, label=right_label)


def result(ax, rows, style, label):
    table(ax, RES_X, RES_TOP, ["user_id", "n_orders", "grade"], rows, RES_W,
          row_h=ROW_H, fs=13, cell_style=style, label=label)


def draw(state):
    fig, ax = canvas()

    if state == "tables":
        title(ax, "Two tables, two different key sets")
        inputs(ax, RIGHT_ROWS, "users  (right)")
        note(ax, 50, 42, "shared keys:  u1, u2, u3", color=PRIMARY, size=16,
             ha="center", family="DejaVu Sans Mono")
        note(ax, 50, 34, "only in feat:  u4          only in users:  u5", color=ORANGE,
             size=15, ha="center", family="DejaVu Sans Mono")
        note(ax, 50, 22, "how= decides what happens to the two lonely keys",
             color=INK, size=16, ha="center")
        note(ax, 50, 15, "before merging, know which keys the two sides do not share",
             color=MUTED, size=14, ha="center", weight="normal")

    elif state == "inner":
        title(ax, 'how="inner": only keys present on both sides')
        inputs(ax, RIGHT_ROWS, "users  (right)")
        rows = [["u1", "3", "A"], ["u2", "3", "B"], ["u3", "2", "A"]]
        style = {(i, 0): (PRIMARY_FILL, PRIMARY, PRIMARY, "bold") for i in range(3)}
        result(ax, rows, style, "result:  3 rows")
        note(ax, 50, 12, "4 rows in  ->  3 rows out:  u4 silently disappeared",
             color=ORANGE, size=16, ha="center")

    elif state == "left":
        title(ax, 'how="left": every left row survives')
        inputs(ax, RIGHT_ROWS, "users  (right)")
        rows = [["u1", "3", "A"], ["u2", "3", "B"], ["u3", "2", "A"], ["u4", "2", "NaN"]]
        style = {(i, 0): (PRIMARY_FILL, PRIMARY, PRIMARY, "bold") for i in range(4)}
        style[(3, 2)] = (ORANGE_FILL, ORANGE, ORANGE, "bold")
        result(ax, rows, style, "result:  4 rows")
        note(ax, 50, 12, "4 rows in  ->  4 rows out:  the miss shows up as NaN",
             color=INK, size=16, ha="center")

    else:  # dup
        title(ax, "A duplicated key on the right multiplies rows")
        inputs(ax, DUP_ROWS, "users  (right, u1 twice)", dup=True)
        rows = [["u1", "3", "A"], ["u1", "3", "A+"], ["u2", "3", "B"],
                ["u3", "2", "A"], ["u4", "2", "NaN"]]
        style = {(i, 0): (PRIMARY_FILL, PRIMARY, PRIMARY, "bold") for i in range(5)}
        style[(0, 0)] = (ORANGE_FILL, ORANGE, ORANGE, "bold")
        style[(1, 0)] = (ORANGE_FILL, ORANGE, ORANGE, "bold")
        result(ax, rows, style, "result:  5 rows")
        note(ax, 50, 8, "4 rows in  ->  5 rows out:  u1 was counted twice",
             color=ORANGE, size=16, ha="center")

    save(fig, OUT, state)


for s in ("tables", "inner", "left", "dup"):
    draw(s)
