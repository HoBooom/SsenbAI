#!/usr/bin/env python3
"""time-window-states — 반개방 구간이 14건을 피처·라벨·무소속으로 가르는 3상태
(섹션 time-windows).

난점: "미래 데이터가 섞인다"는 문장은 질의문만 봐서는 와닿지 않는다. 어떤 행이 어느
창에 속하는지는 시간축 위에서만 분명해지고, 특히 끝을 제외하는 `)`가 왜 필요한지는
경계에 놓인 행을 직접 봐야 납득된다. 또 어떤 창에도 속하지 않는 행이 존재한다는 사실이
학습자에게는 가장 낯설다.
표현: 가로 시간축 + 정사각 마커 + 반개방 구간 막대(트랙 표준 §6 "파이프라인·분리 설계").
기하 은유 없음.

데이터: 8.5.md events 14행. 3월 조회 9 / 3월 구매 1 / 4월 조회 2 / 4월 구매 2.

상태 근거(8.5.md 시각자료 메모):
- all     : 14건 전부 동일하게. 본문 `events 14`.
- feature : `2026-03-01 <= ts < 2026-04-01`의 view 9건만 PRIMARY.
            본문 검증 출력 `feature_events 9`와 결속.
- label   : `2026-04-01 <= ts < 2026-04-08`의 purchase 2건만 ORANGE.
            본문 검증 출력 `label_events 2`. 4월 조회 2건(user 6 / user 1)은 피처도
            라벨도 아님을 FAINT + ASCII 주석으로 명시.

실행: /Users/hobongs/Desktop/SsenbAI/tools/viz/.venv/bin/python time-window-states.py
"""
from pathlib import Path

from sqlframe import (FAINT, INK, MUTED, ORANGE, ORANGE_FILL, PRIMARY,
                      PRIMARY_FILL, band, canvas, cell, note, save)

OUT = Path(__file__).resolve().parent.parent / "frames" / "time-window-states"

# (day offset from 2026-03-01, user_id) — 8.5.md INSERT INTO events
VIEWS = [(4, 1), (5, 2), (7, 1), (8, 2), (9, 1), (11, 3), (14, 4), (17, 4),
         (21, 3), (32, 6), (36, 1)]          # 11 views: 9 in March, 2 in April
PURCHASES = [(19, 2), (33, 1), (35, 4)]      # 1 in March, 2 in the label window

CUT, END = 31, 38                            # 2026-04-01, 2026-04-08
X0, X1 = 8.0, 93.0
AXIS_Y = 53.0
VIEW_Y = [68.0, 61.5]
PUR_Y = 42.0
MK = 3.4
BAR_Y = 84.0
YLIM = (14.0, 97.0)

TICKS = [(0, "03-01"), (7, "03-08"), (14, "03-15"), (21, "03-22"),
         (31, "04-01"), (38, "04-08")]


def x_of(d):
    return X0 + d * (X1 - X0) / 38.0


def marker(ax, d, uid, y, face, edge, tcol=INK):
    cell(ax, x_of(d) - MK / 2, y - MK / 2, MK, MK, str(uid), face=face, edge=edge,
         tcol=tcol, fs=12.0, weight="bold", lw=2.2)


def axis(ax):
    ax.plot([X0 - 3, X1 + 3], [AXIS_Y, AXIS_Y], color=INK, linewidth=2.8, zorder=3)
    for d, lab in TICKS:
        ax.plot([x_of(d), x_of(d)], [AXIS_Y - 1.4, AXIS_Y + 1.4], color=INK,
                linewidth=2.4, zorder=3)
        note(ax, x_of(d), AXIS_Y - 4.8, lab, color=MUTED, size=12, ha="center",
             weight="normal")


def spans(ax, state):
    f_on = state == "feature"
    l_on = state == "label"
    f_col = PRIMARY if f_on else FAINT
    l_col = ORANGE if l_on else FAINT
    band(ax, x_of(0), BAR_Y - 1.6, x_of(CUT) - x_of(0), 3.2,
         PRIMARY_FILL if f_on else "none", f_col, lw=3.0, zorder=2)
    band(ax, x_of(CUT), BAR_Y - 1.6, x_of(END) - x_of(CUT), 3.2,
         ORANGE_FILL if l_on else "none", l_col, lw=3.0, zorder=2)
    note(ax, x_of(0) + 1.0, BAR_Y, "[", color=f_col, size=17, family="DejaVu Sans Mono")
    note(ax, x_of(CUT) - 1.0, BAR_Y, ")", color=f_col, size=17, ha="right",
         family="DejaVu Sans Mono")
    note(ax, x_of(CUT) + 1.0, BAR_Y, "[", color=l_col, size=17,
         family="DejaVu Sans Mono")
    note(ax, x_of(END) - 1.0, BAR_Y, ")", color=l_col, size=17, ha="right",
         family="DejaVu Sans Mono")
    note(ax, (x_of(0) + x_of(CUT)) / 2, BAR_Y + 5.0,
         "feature  [ 2026-03-01 , 2026-04-01 )", color=f_col, size=14, ha="center")
    note(ax, x_of(END), BAR_Y + 5.0, "label  [ 04-01 , 04-08 )", color=l_col, size=14,
         ha="right")


def cutlines(ax):
    for d in (CUT, END):
        for y0, y1 in ((18.0, 46.5), (56.0, 79.0)):
            ax.plot([x_of(d), x_of(d)], [y0, y1], color=INK, linewidth=2.6,
                    linestyle=(0, (5, 3)), zorder=1)
    note(ax, x_of(CUT), 80.5, "cutoff", color=INK, size=13, ha="center")
    note(ax, x_of(END) + 1.0, 80.5, "label end", color=INK, size=13, ha="right")


def draw(state):
    fig, ax = canvas(ylim=YLIM)

    if state == "all":
        note(ax, 50, 92.5, "14 events on one timeline", size=19, ha="center")
    elif state == "feature":
        note(ax, 50, 92.5, "Feature window keeps 9 views before the cutoff", size=19,
             ha="center", color=PRIMARY)
    else:
        note(ax, 50, 92.5, "Label window keeps 2 purchases after the cutoff", size=19,
             ha="center", color=ORANGE)

    spans(ax, state)
    cutlines(ax)
    axis(ax)

    for i, (d, uid) in enumerate(VIEWS):
        y = VIEW_Y[i % 2]
        if state == "feature" and d < CUT:
            marker(ax, d, uid, y, PRIMARY_FILL, PRIMARY)
        elif state == "all":
            marker(ax, d, uid, y, "#ffffff", INK)
        else:
            marker(ax, d, uid, y, "#ffffff", FAINT, tcol=FAINT)

    for d, uid in PURCHASES:
        if state == "label" and CUT <= d < END:
            marker(ax, d, uid, PUR_Y, ORANGE_FILL, ORANGE)
        elif state == "all":
            marker(ax, d, uid, PUR_Y, "#ffffff", INK)
        else:
            marker(ax, d, uid, PUR_Y, "#ffffff", FAINT, tcol=FAINT)

    note(ax, X0 - 4.0, VIEW_Y[0], "view", size=13, ha="right")
    note(ax, X0 - 4.0, PUR_Y, "buy", size=13, ha="right")
    note(ax, X0 - 4.0, VIEW_Y[0] - 4.0, "user", color=MUTED, size=11, ha="right",
         weight="normal")

    if state == "all":
        note(ax, X0, 33.0, "11 views + 3 purchases = 14 rows", size=16)
        note(ax, X0, 27.0, "no window yet, so every row still looks usable", size=15)
        note(ax, X0, 20.0, "the half open bar reads: start included, end excluded",
             color=MUTED, size=14, weight="normal")
    elif state == "feature":
        note(ax, X0, 33.0, "feature_events = 9", color=PRIMARY, size=17)
        note(ax, X0, 27.0, "ts >= '2026-03-01' AND ts < '2026-04-01'", color=PRIMARY,
             size=15)
        note(ax, X0, 20.0, "user 1 drops from 4 views to 3; the 04-06 view was not "
             "knowable on 04-01", size=14)
    else:
        note(ax, X0, 33.0, "label_events = 2", color=ORANGE, size=17)
        note(ax, X0, 27.0, "the 03-20 purchase by user 2 is before the cutoff, "
             "so y = 0", size=15)
        note(ax, X0, 20.0, "the two April views (user 6 on 04-02, user 1 on 04-06) "
             "are neither feature nor label", color=MUTED, size=14, weight="normal")

    save(fig, OUT, state)


for s in ("all", "feature", "label"):
    draw(s)
