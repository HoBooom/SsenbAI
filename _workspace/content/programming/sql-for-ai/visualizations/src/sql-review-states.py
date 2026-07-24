#!/usr/bin/env python3
"""sql-review-states — AI SQL의 결함 세 가지를 줄 단위로 짚는 4상태 (섹션 reviewing-ai-sql).

난점: 결과가 나오는 질의는 "맞아 보인다". 결함이 문법이 아니라 데이터 의미에 있으므로
에러도 없다. 학습자는 어느 줄을 어떤 숫자와 대조해야 하는지 순서를 갖지 못한다.
표현: 왼쪽 고정폭 SQL 8줄(모든 상태에서 같은 자리) + 오른쪽 실행 결과 표. 상태마다
강조 줄과 대조할 숫자만 바뀐다(트랙 표준 §6 "diff 읽기"의 확인 포인트 마커 계보).
기하 은유 없음.

원문: 8.6.md code 블록의 결함 SQL 8줄과 동일.
결과: 8.6.md 실행 출력 5행 — 1(5,1) 2(3,1) 3(2,0) 4(3,1) 6(1,0).

상태 근거(8.6.md 시각자료 메모 + 결함 목록 3가지):
- query : 전체 표시 + 결과 5행.
- join  : `INNER JOIN` 줄 강조 -> "6 users -> 5 rows, user 5 dropped".
- name  : `COUNT(e.event_id) AS n_view` 줄 강조 -> "user 1: views are 3, n_view says 5".
- time  : `MAX(CASE WHEN ... 'purchase' ...)` 줄 강조 + no ts anywhere ->
          "user 2 purchased 2026-03-20 (before cutoff) but y = 1".

실행: /Users/hobongs/Desktop/SsenbAI/tools/viz/.venv/bin/python sql-review-states.py
"""
from pathlib import Path

from sqlframe import (FAINT, INK, MUTED, ORANGE, ORANGE_FILL, PRIMARY,
                      PRIMARY_FILL, band, box, canvas, lines, note, save, table)

OUT = Path(__file__).resolve().parent.parent / "frames" / "sql-review-states"

SQL = [
    "SELECT",
    "  u.user_id,",
    "  COUNT(e.event_id) AS n_view,",
    "  MAX(CASE WHEN e.event_type = 'purchase' THEN 1 ELSE 0 END) AS y",
    "FROM users AS u",
    "INNER JOIN events AS e ON u.user_id = e.user_id",
    "GROUP BY u.user_id",
    "ORDER BY u.user_id;",
]
HILITE = {"join": 5, "name": 2, "time": 3}

RESULT = [["1", "5", "1"], ["2", "3", "1"], ["3", "2", "0"],
          ["4", "3", "1"], ["6", "1", "0"]]

X0, Y_TOP, DY, FS = 3.5, 82.0, 6.6, 11.0
BAND_X, BAND_W = 2.0, 55.0
R_X, R_Y, RH = 62.0, 80.0, 5.6
R_W = [14.0, 12.0, 8.0]
YLIM = (10.0, 97.0)


def y_of(i):
    return Y_TOP - i * DY


def draw(state):
    fig, ax = canvas(ylim=YLIM)

    titles = {
        "query": ("It runs, and it returns rows", INK),
        "join": ("Check 1  —  did the population survive?", ORANGE),
        "name": ("Check 2  —  does the name match the formula?", ORANGE),
        "time": ("Check 3  —  when did each row happen?", ORANGE),
    }
    text, col = titles[state]
    note(ax, 50, 92.0, text, size=19, ha="center", color=col)

    hi = HILITE.get(state)
    if hi is not None:
        band(ax, BAND_X, y_of(hi) - 3.1, BAND_W, 6.2, ORANGE_FILL, ORANGE, lw=2.6)

    rows = []
    for i, line in enumerate(SQL):
        if hi is None:
            rows.append((line, INK, "normal"))
        elif i == hi:
            rows.append((line, ORANGE, "bold"))
        else:
            rows.append((line, FAINT, "normal"))
    lines(ax, rows, x=X0, y_top=Y_TOP, dy=DY, size=FS)

    r_styles = {}
    if state == "time":
        r_styles = {1: (ORANGE_FILL, ORANGE, INK, "bold")}
    elif state == "name":
        r_styles = {0: (ORANGE_FILL, ORANGE, INK, "bold")}
    table(ax, R_X, R_Y, ["user_id", "n_view", "y"], RESULT, R_W, rh=RH,
          label="result   ( 5 rows )", row_styles=r_styles,
          label_color=ORANGE if state != "query" else INK, label_size=15)

    if state == "name":
        band(ax, R_X + R_W[0], R_Y - RH * 6, R_W[1], RH * 6, "none", ORANGE, lw=3.0,
             zorder=5)
    if state == "time":
        band(ax, R_X + R_W[0] + R_W[1], R_Y - RH * 6, R_W[2], RH * 6, "none", ORANGE,
             lw=3.0, zorder=5)

    if state == "query":
        note(ax, X0, 22.0, "no error, no warning, five tidy rows", size=16)
        note(ax, X0, 16.0, "read it as three separate questions, not as one block",
             color=MUTED, size=14, weight="normal")
    elif state == "join":
        box(ax, R_X, 34.0, sum(R_W), 6.0, "5     --     --", face=ORANGE_FILL,
            edge=ORANGE, tcol=ORANGE, fs=12.5, lw=2.6, family="DejaVu Sans Mono")
        note(ax, R_X, 29.0, "user 5 never reaches the result", color=ORANGE, size=13)
        note(ax, X0, 28.0, "6 users  ->  5 rows, user 5 dropped", color=ORANGE, size=17)
        note(ax, X0, 22.0, "INNER JOIN keeps only users that have an event", size=15)
        note(ax, X0, 16.0, "a user with no action is still a case to predict",
             color=MUTED, size=14, weight="normal")
    elif state == "name":
        note(ax, X0, 28.0, "user 1: views are 3, n_view says 5", color=ORANGE, size=17)
        note(ax, X0, 22.0, "COUNT(e.event_id) counts every event, purchases included",
             size=15)
        note(ax, X0, 16.0, "the column name is a promise the formula does not keep",
             color=MUTED, size=14, weight="normal")
    else:
        note(ax, X0, 28.0, "no ts anywhere in this query", color=ORANGE, size=17)
        note(ax, X0, 22.0,
             "user 2 purchased 2026-03-20 (before cutoff) but y = 1", size=15)
        note(ax, X0, 16.0, "features and label each need their own time window",
             color=MUTED, size=14, weight="normal")

    save(fig, OUT, state)


for s in ("query", "join", "name", "time"):
    draw(s)
