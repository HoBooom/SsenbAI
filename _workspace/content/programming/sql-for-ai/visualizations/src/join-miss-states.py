#!/usr/bin/env python3
"""join-miss-states — JOIN이 8장 공통 DB에서 행을 버리고 복제하는 3상태 (섹션 joins).

난점: JOIN은 "열을 옆으로 붙이는 문법"으로 배우지만 학습 데이터를 망가뜨리는 것은 행 수 변화다.
8.2의 핵심은 알려진 사용자(user 2)의 이벤트가 미등록 상품(item 999)만으로 사라지는 경계(event 6)와,
1:N item_tags가 이벤트를 복제하는 팬아웃이다. 8.1 공통 DB(events 14 / item_tags 7)를 그대로 쓴다.
표현: 원본 표를 왼쪽에 고정하고 오른쪽 결과의 행 수/금액만 상태로 바꾼다(트랙 표준 §6). 기하 은유 없음.

상태 근거(8.2.md 코드 출력):
- inner : events INNER JOIN users INNER JOIN items -> 14->13행, 51000->42000. event 6 탈락.
- left  : LEFT JOIN -> event 6 유지, item 열 NULL (missing_item=1).
- tags  : events LEFT JOIN item_tags -> 20행(팬아웃), 선집계 후 14행 보존.

실행: /Users/hobongs/Desktop/SsenbAI/tools/viz/.venv/bin/python join-miss-states.py
"""
from pathlib import Path

from sqlframe import (CANVAS, FAINT, INK, MUTED, ORANGE, ORANGE_FILL, PRIMARY,
                      PRIMARY_FILL, arrow, canvas, note, save, table)

OUT = Path(__file__).resolve().parent.parent / "frames" / "join-miss-states"

# events 14행 중 학습에 필요한 대표 행 (event 6 = 미등록 상품 경계)
EVENTS = [["1", "1", "201", "0"],
          ["6", "2", "999", "9000"],
          ["10", "1", "201", "12000"],
          ["11", "4", "202", "30000"],
          ["...", "...", "...", "..."]]
EH = ["event_id", "user_id", "item_id", "amount"]
EW = [12.0, 12.0, 12.0, 12.0]

RH = 5.4
YLIM = (8.0, 97.0)
KEEP = (PRIMARY_FILL, PRIMARY, INK, "bold")
DROP = (CANVAS, FAINT, FAINT, "normal")
WARN = (ORANGE_FILL, ORANGE, INK, "bold")

EX, EY = 4.0, 82.0
RX, RY = 54.0, 82.0


def source(ax, styles):
    table(ax, EX, EY, EH, EVENTS, EW, rh=RH, label="events   14 rows",
          row_styles=styles)


def draw(state):
    fig, ax = canvas(ylim=YLIM)

    if state == "inner":
        note(ax, 50, 93.5, "INNER JOIN  —  event 6 vanishes with its 9,000", size=19,
             ha="center", color=ORANGE)
        source(ax, {0: KEEP, 1: DROP, 2: KEEP, 3: KEEP, 4: KEEP})
        table(ax, RX, RY, ["input", "joined"], [["rows  14", "13"],
              ["amount  51000", "42000"]], [22.0, 12.0], rh=RH,
              label="events INNER JOIN users AND items",
              row_styles={0: WARN, 1: WARN}, label_color=ORANGE, label_size=13)
        note(ax, RX, 60.0, "event 6: user 2 known, item 999 missing", size=14)
        note(ax, RX, 55.0, "a valid user's purchase is dropped", size=13,
             color=MUTED, weight="normal")
        note(ax, RX, 48.0, "14 -> 13 rows,  51,000 -> 42,000", color=ORANGE, size=16)
        note(ax, 4.0, 16.0, "count the keys that did not match, not just the rows",
             size=15, color=MUTED, weight="normal")

    elif state == "left":
        note(ax, 50, 93.5, "LEFT JOIN  —  event 6 stays, item columns go NULL",
             size=19, ha="center", color=PRIMARY)
        source(ax, {0: KEEP, 1: WARN, 2: KEEP, 3: KEEP, 4: KEEP})
        table(ax, RX, RY, ["event_id", "user", "item", "missing_item"],
              [["6", "2", "NULL", "1"]], [12.0, 8.0, 9.0, 14.0], rh=RH,
              label="events LEFT JOIN items  (unmatched row)",
              row_styles={0: WARN}, label_color=PRIMARY, label_size=13)
        note(ax, RX, 62.0, "the row is kept and the gap is made visible", size=14)
        note(ax, RX, 57.0, "missing_user = 0  and  missing_item = 1", size=14,
             color=PRIMARY)
        note(ax, RX, 50.0, "now the policy can decide: hold, drop, or backfill",
             size=13, color=MUTED, weight="normal")
        note(ax, 4.0, 16.0, "LEFT keeps the population; it does not fix the gap for you",
             size=15, color=MUTED, weight="normal")

    else:  # tags
        note(ax, 50, 93.5, "1:N item_tags fans one event into many rows", size=19,
             ha="center", color=ORANGE)
        source(ax, {0: KEEP, 1: KEEP, 2: KEEP, 3: KEEP, 4: KEEP})
        table(ax, RX, RY, ["join", "rows", "distinct events"],
              [["events x item_tags", "20", "14"],
               ["pre-aggregate tags", "14", "14"]], [18.0, 8.0, 15.0], rh=RH,
              label="one item can carry two tags", row_styles={0: WARN, 1: KEEP},
              label_color=ORANGE, label_size=13)
        note(ax, RX, 58.0, "join first:  14 events -> 20 rows (201, 203 double)",
             color=ORANGE, size=14)
        note(ax, RX, 53.0, "aggregate first:  event keys 14 preserved", color=PRIMARY,
             size=14)
        note(ax, 4.0, 16.0, "COUNT(*) after a 1:N join is not the event count",
             size=15, color=MUTED, weight="normal")

    save(fig, OUT, state)


for s in ("inner", "left", "tags"):
    draw(s)
