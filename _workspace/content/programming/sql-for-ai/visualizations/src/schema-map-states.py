#!/usr/bin/env python3
"""schema-map-states — 8장 공통 SQLite 스키마 지도 3상태 (섹션 select-and-where).

난점: 8장은 하나의 합성 DB를 6절 내내 이어 쓴다. 학습자가 먼저 잡아야 할 것은 문법이 아니라
"네 테이블이 어떤 키로 이어지고, 어디에 경계 사례가 있는가"다. 미등록 상품(item 999)과
행동 없는 사용자(user 5)는 8.2 JOIN·8.3 복원의 판단 대상이므로 스키마 단계에서 표식으로 남긴다.
표현: 테이블 구조 격자 + 키 연결 화살표(트랙 표준 §6 "DataFrame·SQL 결과" 격자 표). 기하 은유 없음.

상태 근거(8.1.md 시각자료 메모 + INSERT 값):
- tables     : users 6 / items 5 / events 14 / item_tags 7 네 테이블의 열·타입.
- keys       : events.user_id -> users.user_id, events.item_id -> items.item_id,
               items.item_id -> item_tags.item_id 세 관계.
- boundaries : event 6 = user 2(등록) + item 999(미등록) 경계, user 5 = events 무행동.

실행: /Users/hobongs/Desktop/SsenbAI/tools/viz/.venv/bin/python schema-map-states.py
"""
from pathlib import Path

from sqlframe import (CANVAS, FAINT, INK, MUTED, ORANGE, ORANGE_FILL, PRIMARY,
                      PRIMARY_FILL, arrow, canvas, note, save, table)

OUT = Path(__file__).resolve().parent.parent / "frames" / "schema-map-states"

USERS = [["user_id", "INTEGER"], ["country", "TEXT"]]
ITEMS = [["item_id", "INTEGER"], ["price", "INTEGER"]]
EVENTS = [["event_id", "INTEGER"], ["user_id", "INTEGER"], ["item_id", "INTEGER"],
          ["event_type", "TEXT"], ["ts", "TEXT"]]
TAGS = [["item_id", "INTEGER"], ["tag", "TEXT"]]

W = [17.0, 13.0]
RH = 5.4
YLIM = (4.0, 100.0)
HL = (PRIMARY_FILL, PRIMARY, INK, "bold")
WARN = (ORANGE_FILL, ORANGE, INK, "bold")

# anchor coordinates
UX, UY = 4.0, 87.0     # users
IX, IY = 62.0, 87.0    # items
EX, EY = 4.0, 56.0     # events
TX, TY = 62.0, 52.0    # item_tags


def tables(ax, ev_rows=None, it_rows=None):
    table(ax, UX, UY, ["column", "type"], USERS, W, rh=RH, label="users    6 rows",
          row_styles={})
    table(ax, IX, IY, ["column", "type"], ITEMS, W, rh=RH, label="items    5 rows",
          row_styles=it_rows or {})
    table(ax, EX, EY, ["column", "type"], EVENTS, W, rh=RH, label="events   14 rows",
          row_styles=ev_rows or {})
    table(ax, TX, TY, ["column", "type"], TAGS, W, rh=RH, label="item_tags   7 rows",
          row_styles={})


def draw(state):
    fig, ax = canvas(ylim=YLIM)

    if state == "tables":
        note(ax, 50, 95.5, "One database, four tables, all chapter long", size=19,
             ha="center")
        tables(ax)
        note(ax, 50, 8.0, "users and items describe things; events records what "
             "happened; item_tags is 1:N", size=15, ha="center", color=MUTED,
             weight="normal")

    elif state == "keys":
        note(ax, 50, 95.5, "events points back with two keys; items fans out to tags",
             size=19, ha="center", color=PRIMARY)
        tables(ax, ev_rows={1: HL, 2: HL}, it_rows={0: HL})
        # events.user_id -> users.user_id
        arrow(ax, EX + 8.0, EY - RH * 3 + 2.7, UX + 8.0, UY - RH * 2 - 1.0,
              color=PRIMARY, lw=2.6)
        note(ax, 32.0, 74.0, "events.user_id = users.user_id", color=PRIMARY, size=13)
        # events.item_id -> items.item_id
        arrow(ax, EX + 30.0 + 2.0, EY - RH * 4 + 2.7, IX - 1.0, IY - RH * 2 - 1.0,
              color=PRIMARY, lw=2.6)
        note(ax, 34.0, 68.0, "events.item_id = items.item_id", color=PRIMARY, size=13)
        # items.item_id -> item_tags.item_id
        arrow(ax, IX + 8.0, IY - RH * 3 - 1.0, TX + 8.0, TY + 2.7,
              color=PRIMARY, lw=2.6)
        note(ax, IX + 20.0, 70.0, "items.item_id", color=PRIMARY, size=13, ha="right")
        note(ax, IX + 20.0, 66.0, "= item_tags.item_id", color=PRIMARY, size=13,
             ha="right")
        note(ax, 50, 8.0, "the JOIN keys are decided here, before any query is written",
             size=15, ha="center", color=MUTED, weight="normal")

    else:  # boundaries
        note(ax, 50, 95.5, "Two boundary cases live in the seed data", size=19,
             ha="center", color=ORANGE)
        tables(ax, ev_rows={2: WARN}, it_rows={0: WARN})
        note(ax, 37.0, 78.0, "event 6:", color=ORANGE, size=15)
        note(ax, 37.0, 73.0, "user 2 is known,", color=INK, size=14, weight="normal")
        note(ax, 37.0, 68.0, "item 999 is NOT", color=ORANGE, size=14)
        note(ax, 37.0, 63.5, "in items", color=ORANGE, size=14)
        note(ax, 37.0, 58.0, "-> dropped by", color=MUTED, size=13, weight="normal")
        note(ax, 37.0, 53.5, "   INNER JOIN (8.2)", color=MUTED, size=13, weight="normal")
        note(ax, 62.0, 30.0, "user 5:  no row in events", color=ORANGE, size=15)
        note(ax, 62.0, 24.5, "-> LEFT JOIN from users", color=MUTED, size=13,
             weight="normal")
        note(ax, 62.0, 20.0, "   restores it as 0 (8.3)", color=MUTED, size=13,
             weight="normal")
        note(ax, 4.0, 12.0, "a boundary case is not a bug; it is what the query "
             "policy has to decide", size=15, color=INK, weight="normal")

    save(fig, OUT, state)


for s in ("tables", "keys", "boundaries"):
    draw(s)
