#!/usr/bin/env python3
"""group-by-states — 로그 14행이 사용자 6행 피처가 되기까지 4상태 (섹션 group-by).

난점: "GROUP BY로 묶는다"는 말은 짧지만, 학습자가 실제로 놓치는 것은 (1) 묶음이 무엇을
기준으로 생기는가와 (2) 원본에 행이 없는 사용자는 묶음 자체가 생기지 않는다는 점이다.
후자는 결과 표만 보면 영원히 보이지 않는다.
표현: 이벤트 카드 격자 -> 사용자별 테두리 묶음 -> 숫자 두 개짜리 사용자 카드 -> 결과 표
(트랙 표준 §6 격자 표·박스 도식). 기하 은유 없음.

데이터: 8.3.md events 14행. 사용자 5는 행동이 없고 사용자 6은 4월 조회 1건뿐이다.

상태 근거(8.3.md 시각자료 메모):
- rows    : 14개 이벤트 카드(event_id 순).
- buckets : 같은 user_id끼리 테두리로 묶음. 묶음은 1(5건)/2(3건)/3(2건)/4(3건)/6(1건).
            user 5는 묶음이 없다.
- agg     : 각 묶음이 n_view/n_purchase 한 장으로 접힘 -> 5행.
            본문 per_user 출력의 n_view/n_purchase와 결속: 1(4,1) 2(2,1) 3(2,0)
            4(2,1) 6(1,0).
- restore : users 6행 기준 LEFT JOIN + COALESCE -> 6행. 본문 최종 출력과 결속하며
            user 5가 (0,0)으로 복원된다.

실행: /Users/hobongs/Desktop/SsenbAI/tools/viz/.venv/bin/python group-by-states.py
"""
from pathlib import Path

from sqlframe import (FAINT, INK, MUTED, ORANGE, ORANGE_FILL, PRIMARY,
                      PRIMARY_FILL, band, box, canvas, note, save, table)

OUT = Path(__file__).resolve().parent.parent / "frames" / "group-by-states"

# (event_id, user_id, kind) — 8.3.md INSERT INTO events 순서 그대로
EVENTS = [(1, 1, "view"), (2, 1, "view"), (3, 1, "view"), (4, 2, "view"),
          (5, 2, "view"), (6, 2, "buy"), (7, 3, "view"), (8, 4, "view"),
          (9, 4, "view"), (10, 1, "buy"), (11, 4, "buy"), (12, 6, "view"),
          (13, 1, "view"), (14, 3, "view")]

GROUPS = [1, 2, 3, 4, 6]                       # 이벤트가 있는 사용자
AGG = {1: (4, 1), 2: (2, 1), 3: (2, 0), 4: (2, 1), 6: (1, 0)}

COL_X = [6.0, 24.0, 42.0, 60.0, 78.0]          # 5개 열 (묶음 = 사용자)
CW, CH = 14.0, 8.5
ROW_Y = [74.0, 64.0, 54.0, 44.0, 34.0]         # 5개 행
YLIM = (16.0, 97.0)


def card(ax, x, y, uid, kind, face="#ffffff", edge=INK, tcol=INK):
    box(ax, x, y, CW, CH, f"u{uid}\n{kind}", face=face, edge=edge, tcol=tcol,
        fs=12.5, lw=2.4, family="DejaVu Sans Mono")


def draw(state):
    fig, ax = canvas(ylim=YLIM)

    if state == "rows":
        note(ax, 50, 92.5, "14 event rows, one action each", size=19, ha="center")
        for i, (_eid, uid, kind) in enumerate(EVENTS):
            card(ax, COL_X[i % 5], ROW_Y[i // 5], uid, kind)
        note(ax, 6.0, 46.0, "one row = one action by one user on one item", size=16)
        note(ax, 6.0, 40.0, "a model that scores users cannot eat this table directly",
             color=MUTED, size=14, weight="normal")
        note(ax, 6.0, 20.0, "next: fold these 14 rows down by user_id", color=PRIMARY,
             size=15)

    elif state == "buckets":
        note(ax, 50, 92.5, "GROUP BY user_id  —  same key, same bucket", size=19,
             ha="center", color=PRIMARY)
        for gi, uid in enumerate(GROUPS):
            mine = [e for e in EVENTS if e[1] == uid]
            band(ax, COL_X[gi] - 1.5, ROW_Y[len(mine) - 1] - 2.0, CW + 3.0,
                 len(mine) * 10.0 + 4.5, "none", PRIMARY, lw=3.0, zorder=1)
            note(ax, COL_X[gi] + CW / 2, 84.0, f"user {uid}", color=PRIMARY, size=15,
                 ha="center")
            for k, (_eid, u, kind) in enumerate(mine):
                card(ax, COL_X[gi], ROW_Y[k], u, kind, face=PRIMARY_FILL, edge=PRIMARY)
        note(ax, 6.0, 26.0, "5 buckets from 14 rows:  5 + 3 + 2 + 3 + 1", color=PRIMARY,
             size=17)
        note(ax, 6.0, 20.0, "user 5 has no row here, so user 5 gets no bucket",
             color=ORANGE, size=15)

    elif state == "agg":
        note(ax, 50, 92.5, "Each bucket folds into two numbers", size=19, ha="center",
             color=PRIMARY)
        for gi, uid in enumerate(GROUPS):
            n_view, n_buy = AGG[uid]
            box(ax, COL_X[gi], 64.0, CW, 20.0,
                f"user {uid}\n\nn_view    {n_view}\nn_purchase {n_buy}",
                face=PRIMARY_FILL, edge=PRIMARY, tcol=INK, fs=11.5, lw=3.0,
                family="DejaVu Sans Mono")
        note(ax, 6.0, 52.0, "14 rows in  ->  5 rows out", color=PRIMARY, size=17)
        note(ax, 6.0, 43.0,
             "n_view     = SUM(CASE WHEN event_type = 'view'     THEN 1 ELSE 0 END)",
             size=14)
        note(ax, 6.0, 36.0,
             "n_purchase = SUM(CASE WHEN event_type = 'purchase' THEN 1 ELSE 0 END)",
             size=14)
        note(ax, 6.0, 20.0, "one row = one user who acted; user 5 is still missing",
             color=ORANGE, size=15)

    else:  # restore
        note(ax, 50, 92.5, "LEFT JOIN from users  —  the silent user comes back",
             size=19, ha="center", color=ORANGE)
        rows = []
        styles = {}
        for i, uid in enumerate([1, 2, 3, 4, 5, 6]):
            n_view, n_buy = AGG.get(uid, (0, 0))
            rows.append([str(uid), str(n_view), str(n_buy)])
            styles[i] = ((ORANGE_FILL, ORANGE, INK, "bold") if uid == 5
                         else (PRIMARY_FILL, PRIMARY, INK, "bold"))
        table(ax, 28.0, 84.0, ["user_id", "n_view", "n_purchase"], rows,
              [14.0, 14.0, 18.0], rh=5.8,
              label="FROM users LEFT JOIN per_user   ( 6 rows )", row_styles=styles,
              label_color=ORANGE, label_size=15)
        note(ax, 6.0, 32.0, "5 aggregated rows  ->  6 rows", color=ORANGE, size=17)
        note(ax, 6.0, 26.0, "COALESCE turns the unmatched NULL into 0", size=15)
        note(ax, 6.0, 20.0, "one row = one user in the population, acted or not",
             color=MUTED, size=14, weight="normal")

    save(fig, OUT, state)


for s in ("rows", "buckets", "agg", "restore"):
    draw(s)
