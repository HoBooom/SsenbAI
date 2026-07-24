#!/usr/bin/env python3
"""schema-tables-states — 스키마·키·SELECT/WHERE 3상태 (섹션 select-and-where).

난점: SQL 학습의 첫 장벽은 문법이 아니라 "지금 어떤 테이블에 무엇이 들어 있는지"가
머릿속에 없다는 것이다. 또한 SELECT는 열을, WHERE는 행을 고른다는 두 축의 분업이
문장으로만 읽으면 남지 않는다.
표현: 테이블 구조 격자 + 키 연결 화살표 + 원본표 -> 결과표 이동(트랙 표준 §6
"DataFrame·SQL 결과" 격자 표). 기하 은유 없음.

상태 근거(8.1.md 시각자료 메모):
- tables : users/items/events 세 테이블을 카드로 놓는다. 행 수는 본문 실행 출력
           `users 6 / items 5 / events 14`와 결속한다.
- keys   : events.user_id -> users.user_id, events.item_id -> items.item_id.
- select-where : items 5행에서 `WHERE price >= 5000`을 통과한 3행(202/201/203)만
           남고 SELECT가 고른 세 열이 결과표로 이동. 본문 출력 `(3 rows)`와 결속.
           탈락한 204(4500)·205(3000)는 FAINT.

실행: /Users/hobongs/Desktop/SsenbAI/tools/viz/.venv/bin/python schema-tables-states.py
"""
from pathlib import Path

from sqlframe import (CANVAS, FAINT, INK, MUTED, ORANGE, PRIMARY, PRIMARY_FILL,
                      arrow, canvas, note, save, table)

OUT = Path(__file__).resolve().parent.parent / "frames" / "schema-tables-states"

USERS = [["user_id", "INTEGER"], ["signup_date", "TEXT"], ["country", "TEXT"]]
ITEMS = [["item_id", "INTEGER"], ["category", "TEXT"], ["price", "INTEGER"]]
EVENTS = [["event_id", "INTEGER"], ["user_id", "INTEGER"], ["item_id", "INTEGER"],
          ["event_type", "TEXT"], ["ts", "TEXT"]]

# items 원본 5행 (8.1.md INSERT INTO items)
ITEM_ROWS = [["201", "book", "12000"],
             ["202", "book", "30000"],
             ["203", "toy", "9000"],
             ["204", "toy", "4500"],
             ["205", "food", "3000"]]
# WHERE price >= 5000 ORDER BY price DESC  -> 3 rows
KEPT = [["202", "book", "30000"],
        ["201", "book", "12000"],
        ["203", "toy", "9000"]]

RH = 5.6
W = [18.0, 14.0]
YLIM = (6.0, 97.0)


def draw_schema(ax, state):
    if state == "tables":
        note(ax, 50, 92.5, "Three tables you will use all chapter", size=19, ha="center")
        key_rows, ev_rows = {}, {}
    else:
        note(ax, 50, 92.5, "events carries the keys that point back", size=19,
             ha="center", color=PRIMARY)
        key_rows = {0: (PRIMARY_FILL, PRIMARY, INK, "bold")}
        ev_rows = {1: (PRIMARY_FILL, PRIMARY, INK, "bold"),
                   2: (PRIMARY_FILL, PRIMARY, INK, "bold")}

    table(ax, 3.0, 85.0, ["column", "type"], USERS, W, rh=RH,
          label="users    6 rows", row_styles=key_rows)
    table(ax, 65.0, 85.0, ["column", "type"], ITEMS, W, rh=RH,
          label="items    5 rows", row_styles=key_rows)
    table(ax, 34.0, 52.0, ["column", "type"], EVENTS, W, rh=RH,
          label="events   14 rows", row_styles=ev_rows)

    if state == "keys":
        arrow(ax, 33.5, 38.0, 21.5, 62.5, color=PRIMARY, lw=2.8)
        arrow(ax, 66.5, 32.4, 78.5, 62.5, color=PRIMARY, lw=2.8)
        note(ax, 3.0, 52.0, "events.user_id", color=PRIMARY, size=13)
        note(ax, 3.0, 47.5, "=  users.user_id", color=PRIMARY, size=13)
        note(ax, 97.0, 52.0, "events.item_id", color=PRIMARY, size=13, ha="right")
        note(ax, 97.0, 47.5, "=  items.item_id", color=PRIMARY, size=13, ha="right")
        note(ax, 50, 11.0, "one row per action, pointing at who did it and to what",
             size=16, ha="center")
    else:
        note(ax, 50, 11.0, "users and items describe things; events records what happened",
             size=16, ha="center")


def draw_select_where(ax):
    note(ax, 50, 92.5, "WHERE picks rows, SELECT picks columns", size=19, ha="center")

    heads = ["item_id", "category", "price"]
    widths = [13.0, 15.0, 13.0]
    faint = (CANVAS, FAINT, FAINT, "normal")
    keep = (PRIMARY_FILL, PRIMARY, INK, "bold")
    src_styles = {0: keep, 1: keep, 2: keep, 3: faint, 4: faint}

    table(ax, 4.0, 78.0, heads, ITEM_ROWS, widths, rh=6.0,
          label="items   ( 5 rows )", row_styles=src_styles)
    table(ax, 55.0, 78.0, heads, KEPT, widths, rh=6.0,
          label="result  ( 3 rows )", row_styles={0: keep, 1: keep, 2: keep},
          label_color=PRIMARY)

    arrow(ax, 46.5, 60.0, 53.5, 60.0, color=PRIMARY, lw=3.0)

    note(ax, 4.0, 33.0, "WHERE price >= 5000", color=PRIMARY, size=17)
    note(ax, 4.0, 27.0, "5 rows in  ->  3 rows out", color=PRIMARY, size=15)
    note(ax, 4.0, 20.0, "204 = 4500 and 205 = 3000 fail the test", color=MUTED,
         size=14, weight="normal")
    note(ax, 55.0, 33.0, "SELECT item_id, category, price", color=INK, size=17)
    note(ax, 55.0, 27.0, "ORDER BY price DESC", color=INK, size=15)
    note(ax, 55.0, 20.0, "the three asked columns, largest price first", color=MUTED,
         size=14, weight="normal")
    note(ax, 50, 11.0, "row count is the first evidence that a condition means "
         "what you think", size=16, ha="center", color=ORANGE)


def draw(state):
    fig, ax = canvas(ylim=YLIM)
    if state == "select-where":
        draw_select_where(ax)
    else:
        draw_schema(ax, state)
    save(fig, OUT, state)


for s in ("tables", "keys", "select-where"):
    draw(s)
