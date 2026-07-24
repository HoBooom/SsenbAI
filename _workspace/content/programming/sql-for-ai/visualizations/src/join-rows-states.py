#!/usr/bin/env python3
"""join-rows-states — JOIN이 행을 버리고 복제하는 4상태 (섹션 joins).

난점: JOIN은 "열을 옆으로 붙이는 문법"으로 배우지만 실제로 학습 데이터를 망가뜨리는 것은
행 수의 변화다. 짝 없는 행이 조용히 사라지거나(INNER) 1:N 관계가 기준 행을 복제한다.
에러가 나지 않으므로 행 수를 눈으로 세지 않으면 발견되지 않는다.
표현: 원본 두 표를 왼쪽에 고정하고 오른쪽 결과표의 행 수만 상태로 바꾼다(트랙 표준 §6
"DataFrame·SQL 결과" 격자 표). 기하 은유 없음.

데이터: 8.2.md "코드로 이해하기" — UCI Online Retail II를 학습용으로 정규화한
customers 3행 / transactions 5행. line 5는 customer_id가 NULL이다.

상태 근거(8.2.md 시각자료 메모):
- keys   : customers 3행 · transactions 5행과 두 키 열.
- inner  : transactions 기준 INNER JOIN -> 4행. 본문 출력 `(4 rows)`. line 5 탈락.
- left   : transactions 기준 LEFT JOIN -> 5행. 본문 출력 `(5 rows)`. line 5 country NULL.
- fanout : 기준 표를 customers로 뒤집은 LEFT JOIN -> 5행. 본문 출력 `(5 rows)` 및
           `n_rows 5 / n_customers 3`. 13085·16321이 각각 2행으로 복제.

실행: /Users/hobongs/Desktop/SsenbAI/tools/viz/.venv/bin/python join-rows-states.py
"""
from pathlib import Path

from sqlframe import (CANVAS, FAINT, INK, MUTED, ORANGE, ORANGE_FILL, PRIMARY,
                      PRIMARY_FILL, arrow, band, canvas, note, save, table)

OUT = Path(__file__).resolve().parent.parent / "frames" / "join-rows-states"

CUSTOMERS = [["13085", "United Kingdom"],
             ["16321", "Australia"],
             ["12682", "France"]]
TRANSACTIONS = [["1", "489434", "13085"],
                ["2", "489434", "13085"],
                ["3", "C489449", "16321"],
                ["4", "C489449", "16321"],
                ["5", "489464", "NULL"]]

C_X, C_Y = 4.0, 86.0
C_W = [16.0, 25.0]
T_X, T_Y = 4.0, 58.0
T_W = [10.0, 15.0, 16.0]
R_X, R_Y = 51.0, 79.0
RH = 5.4
YLIM = (14.0, 97.0)

KEEP = (PRIMARY_FILL, PRIMARY, INK, "bold")
DROP = (CANVAS, FAINT, FAINT, "normal")
NULLR = (ORANGE_FILL, ORANGE, INK, "bold")


def sources(ax, c_styles=None, t_styles=None):
    table(ax, C_X, C_Y, ["customer_id", "country"], CUSTOMERS, C_W, rh=RH,
          label="customers   3 rows", row_styles=c_styles or {})
    table(ax, T_X, T_Y, ["line_id", "invoice", "customer_id"], TRANSACTIONS, T_W,
          rh=RH, label="transactions   5 rows", row_styles=t_styles or {})


def draw(state):
    fig, ax = canvas(ylim=YLIM)

    if state == "keys":
        note(ax, 50, 92.5, "One key on both sides, but not the same count", size=19,
             ha="center")
        sources(ax)
        band(ax, C_X, C_Y - RH * 4, C_W[0], RH * 4, "none", PRIMARY, lw=3.0, zorder=5)
        band(ax, T_X + T_W[0] + T_W[1], T_Y - RH * 6, T_W[2], RH * 6, "none", PRIMARY,
             lw=3.0, zorder=5)
        arrow(ax, 46.0, 46.0, 46.0, 68.0, color=PRIMARY, lw=2.8)
        note(ax, 51.0, 78.0, "transactions.customer_id", color=PRIMARY, size=16)
        note(ax, 51.0, 72.0, "=  customers.customer_id", color=PRIMARY, size=16)
        note(ax, 51.0, 62.0, "customers   : one row per customer", size=15)
        note(ax, 51.0, 56.0, "transactions: one row per line", size=15)
        note(ax, 51.0, 46.0, "13085 appears twice", color=ORANGE, size=15)
        note(ax, 51.0, 40.0, "16321 appears twice", color=ORANGE, size=15)
        note(ax, 51.0, 34.0, "line 5 has no customer at all", color=ORANGE, size=15)
        note(ax, 4.0, 19.0, "grain is not decided by the JOIN keyword; "
             "it is decided by you", size=16, color=MUTED, weight="normal")
        save(fig, OUT, state)
        return

    if state == "inner":
        note(ax, 50, 92.5, "INNER JOIN  —  the unmatched line disappears", size=19,
             ha="center", color=ORANGE)
        sources(ax, t_styles={0: KEEP, 1: KEEP, 2: KEEP, 3: KEEP, 4: DROP})
        rows = [["1", "13085", "United Kingdom"],
                ["2", "13085", "United Kingdom"],
                ["3", "16321", "Australia"],
                ["4", "16321", "Australia"]]
        table(ax, R_X, R_Y, ["line_id", "customer_id", "country"], rows,
              [11.0, 16.0, 21.0], rh=RH,
              label="FROM transactions  INNER JOIN customers",
              row_styles={i: KEEP for i in range(4)}, label_color=PRIMARY,
              label_size=14)
        note(ax, R_X, 42.0, "5 rows in  ->  4 rows out", color=ORANGE, size=17)
        note(ax, R_X, 36.0, "line 5 is gone and no error is raised", size=15)
        note(ax, R_X, 30.0, "count the keys that did not match, not just the rows",
             color=MUTED, size=14, weight="normal")

    elif state == "left":
        note(ax, 50, 92.5, "LEFT JOIN  —  every line stays, the gap shows", size=19,
             ha="center", color=PRIMARY)
        t_styles = {i: KEEP for i in range(4)}
        t_styles[4] = NULLR
        sources(ax, t_styles=t_styles)
        rows = [["1", "13085", "United Kingdom"],
                ["2", "13085", "United Kingdom"],
                ["3", "16321", "Australia"],
                ["4", "16321", "Australia"],
                ["5", "NULL", "NULL"]]
        styles = {i: KEEP for i in range(4)}
        styles[4] = NULLR
        table(ax, R_X, R_Y, ["line_id", "customer_id", "country"], rows,
              [11.0, 16.0, 21.0], rh=RH,
              label="FROM transactions  LEFT JOIN customers",
              row_styles=styles, label_color=PRIMARY, label_size=14)
        note(ax, R_X, 42.0, "5 rows in  ->  5 rows out", color=PRIMARY, size=17)
        note(ax, R_X, 36.0, "NULL is the missing key made visible", size=15)
        note(ax, R_X, 30.0, "one row still means one transaction line", color=MUTED,
             size=14, weight="normal")

    else:  # fanout
        note(ax, 50, 92.5, "Flip the base table  —  rows multiply", size=19,
             ha="center", color=ORANGE)
        sources(ax, c_styles={0: NULLR, 1: NULLR, 2: KEEP})
        rows = [["12682", "France", "NULL"],
                ["13085", "United Kingdom", "1"],
                ["13085", "United Kingdom", "2"],
                ["16321", "Australia", "3"],
                ["16321", "Australia", "4"]]
        styles = {0: KEEP, 1: NULLR, 2: NULLR, 3: NULLR, 4: NULLR}
        table(ax, R_X, R_Y, ["customer_id", "country", "line_id"], rows,
              [16.0, 21.0, 11.0], rh=RH,
              label="FROM customers  LEFT JOIN transactions",
              row_styles=styles, label_color=ORANGE, label_size=14)
        note(ax, R_X, 42.0, "3 customers  ->  5 rows", color=ORANGE, size=17)
        note(ax, R_X, 36.0, "13085 and 16321 are each copied twice", size=15)
        note(ax, R_X, 30.0, "COUNT(*) answers 5, and 5 is not the customer count",
             color=MUTED, size=14, weight="normal")

    arrow(ax, 46.0, 60.0, 49.5, 60.0, color=INK, lw=2.8)
    save(fig, OUT, state)


for s in ("keys", "inner", "left", "fanout"):
    draw(s)
