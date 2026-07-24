#!/usr/bin/env python3
"""cte-steps-states — CTE 파이프라인의 단계별 행 수·그레인 4상태 (섹션 cte-and-subquery).

난점: 최종 행 수가 기대와 다를 때 한 덩어리 질의에는 짚을 자리가 없다. CTE의 실질적
이득은 문법이 아니라 "단계마다 행 수와 한 행의 뜻을 확인할 경계가 생긴다"는 것이다.
학습자는 3행 -> 3행처럼 숫자가 같아도 뜻이 다르다는 지점에서 특히 미끄러진다.
표현: 왼->오 4상자 박스-화살표 파이프라인. 상자 위치·크기는 모든 상태에서 고정하고
활성 상자만 PRIMARY로 바꾼다(트랙 표준 §6 "파이프라인·분리 설계"). 기하 은유 없음.

데이터: 8.4.md CTE 행 수 흐름 도식 및 검증 출력
`purchase_rows 3 / customer_groups 3 / final_rows 6`, 최종 결과 6행.

상태 근거(8.4.md 시각자료 메모):
- events    : 14행 · 한 행 = 행동 하나.
- purchases : WHERE event_type='purchase' -> 3행 · 한 행 = 구매 이벤트 하나.
- per-user  : GROUP BY user_id -> 3행 · 한 행 = 구매한 사용자 한 명. 숫자는 같지만 뜻이
              다르다는 것을 상자 안 라벨로 못박는다.
- final     : users 기준 LEFT JOIN -> 6행 · 한 행 = 사용자 한 명. 행동이 없는 user 5가
              n_purchase 0으로 추가되는 것을 ORANGE로 강조(본문 최종 출력과 결속).

실행: /Users/hobongs/Desktop/SsenbAI/tools/viz/.venv/bin/python cte-steps-states.py
"""
from pathlib import Path

from sqlframe import (FAINT, INK, MUTED, ORANGE, ORANGE_FILL, PRIMARY,
                      PRIMARY_FILL, arrow, box, canvas, note, save, table)

OUT = Path(__file__).resolve().parent.parent / "frames" / "cte-steps-states"

STEPS = [
    ("events", "14 rows", "one action"),
    ("purchases", "3 rows", "one purchase event"),
    ("per_user", "3 rows", "one purchasing user"),
    ("final", "6 rows", "one user"),
]
EDGES = ["WHERE\nevent_type", "GROUP BY\nuser_id", "LEFT JOIN\nusers"]
ORDER = ["events", "purchases", "per-user", "final"]

BX = [4.0, 28.5, 53.0, 77.5]
BW, BH, BY = 20.0, 22.0, 62.0
YLIM = (4.0, 97.0)

DETAIL = {
    "events": ["every row in the log, view and purchase alike",
               "14 rows, and none of them is a user yet"],
    "purchases": ["only the purchase rows survive the filter",
                  "3 rows: users 1, 2 and 4 each bought once"],
    "per-user": ["3 rows again, but the meaning changed",
                 "same count here is a coincidence, not a rule"],
    "final": ["users is the base table, so all 6 stay",
              "COALESCE writes 0 where the join found nothing"],
}


def draw(state):
    fig, ax = canvas(ylim=YLIM)
    active = ORDER.index(state)

    note(ax, 50, 92.5, "Name each step, then count its rows", size=19, ha="center")

    for i, (name, rows, grain) in enumerate(STEPS):
        if i == active:
            face, edge, tcol = PRIMARY_FILL, PRIMARY, INK
        elif i < active:
            face, edge, tcol = "#ffffff", INK, INK
        else:
            face, edge, tcol = "#ffffff", FAINT, FAINT
        box(ax, BX[i], BY, BW, BH, f"{name}\n\n{rows}\n\n{grain}", face=face,
            edge=edge, tcol=tcol, fs=12.0, lw=3.2 if i == active else 2.4,
            family="DejaVu Sans Mono")

    for i, label in enumerate(EDGES):
        x1 = BX[i] + BW
        x2 = BX[i + 1]
        col = INK if i < active else FAINT
        arrow(ax, x1 + 0.6, BY + BH / 2, x2 - 0.6, BY + BH / 2, color=col, lw=2.8)
        note(ax, (x1 + x2) / 2, BY + BH + 4.5, label, color=col, size=11,
             ha="center", family="DejaVu Sans Mono")

    a, b = DETAIL[state]
    note(ax, 4.0, 52.0, a, color=PRIMARY if state != "final" else ORANGE, size=16)
    note(ax, 4.0, 46.0, b, size=15)

    if state == "final":
        rows = [["1", "1"], ["2", "1"], ["3", "0"], ["4", "1"], ["5", "0"], ["6", "0"]]
        styles = {i: (PRIMARY_FILL, PRIMARY, INK, "bold") for i in range(6)}
        styles[4] = (ORANGE_FILL, ORANGE, INK, "bold")
        table(ax, 60.0, 41.0, ["user_id", "n_purchase"], rows, [15.0, 18.0], rh=4.6,
              label="final   ( 6 rows )", row_styles=styles, label_color=ORANGE,
              label_size=14)
        note(ax, 4.0, 34.0, "user 5 never appears in events,", color=ORANGE, size=15)
        note(ax, 4.0, 28.0, "so only the base table can put it back", color=ORANGE,
             size=15)
        note(ax, 4.0, 20.0, "3 purchasing users  ->  6 population rows", size=16)
    else:
        note(ax, 4.0, 20.0, "a CTE is not a table; it is a checkpoint you can count",
             color=MUTED, size=15, weight="normal")

    note(ax, 4.0, 9.0, "check row count and grain at every arrow, not only at the end",
         color=MUTED, size=14, weight="normal")
    save(fig, OUT, state)


for s in ORDER:
    draw(s)
