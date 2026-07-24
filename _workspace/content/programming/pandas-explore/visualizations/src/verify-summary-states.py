#!/usr/bin/env python3
"""verify-summary-states — AI가 준 요약을 원본에서 다시 세어 맞춰 보기 (섹션 ai-link-verify-summary).

난점: AI 요약은 표 형태로 깔끔하게 오기 때문에 "확인할 것이 있다"는 감각 자체가 생기지 않는다.
      어떤 항목을 무엇으로 되짚어야 하는지(주장 <-> 검산 코드)의 1:1 대응을 보여 줘야 한다.
표현: 왼쪽에 AI가 주장한 요약 항목, 오른쪽에 같은 항목을 원본에서 다시 센 결과를 나란히 놓고
      상태로 (1) 주장만 (2) 검산 결과 (3) 어긋난 항목을 드러낸다.

상태: claim(AI 요약) / recount(원본에서 다시 세기) / mismatch(어긋난 두 항목).

원본 수치: 본문 code 블록 s6-summary / s6-recount의 실행 출력(10 / 4 / 161.6 / 3 / 1 / 58.0).
실행: tools/viz/.venv/bin/python verify-summary-states.py
"""
from tableframe import (FAINT, INK, MONO, MUTED, ORANGE, ORANGE_FILL, PRIMARY,
                        PRIMARY_FILL, Path, Rectangle, arrow, canvas, note,
                        save, title)

OUT = Path(__file__).resolve().parent.parent / "frames" / "verify-summary-states"

CLAIMS = [
    ("rows", "10"),
    ("plan types", "4"),
    ("avg minutes", "161.6"),
    ("missing values", "none"),
]
CHECKS = [
    ("len(df)", "10"),
    ('plan.str.lower().nunique()', "3"),
    ("median 58.0  vs  mean 161.6", "skew"),
    ('minutes.isna().sum()', "1"),
]
VERDICT = {0: "match", 1: "wrong", 2: "misleading", 3: "wrong"}

LX, LW = 6.0, 40.0
RX, RW = 52.0, 32.0
YS = [66.0, 55.0, 44.0, 33.0]
RH = 8.4


def row_box(ax, x, w, y, label, value, edge, fill, label_col=None, size=14):
    ax.add_patch(Rectangle((x, y), w, RH, facecolor=fill, edgecolor=edge,
                           linewidth=2.6, zorder=2, joinstyle="miter"))
    ax.text(x + 2.0, y + RH / 2, label, ha="left", va="center", fontsize=size,
            color=label_col or edge, fontfamily=MONO, zorder=4)
    ax.text(x + w - 2.0, y + RH / 2, value, ha="right", va="center",
            fontsize=size, color=label_col or edge, fontfamily=MONO,
            fontweight="bold", zorder=4)


def draw(state):
    fig, ax = canvas()

    if state == "claim":
        title(ax, "what the AI summary claims")
    elif state == "recount":
        title(ax, "count it again from the original table")
    else:
        title(ax, "two claims do not survive the recount")

    note(ax, LX, 78.0, "AI summary", color=MUTED, size=16)
    note(ax, RX, 78.0, "recounted from df", color=MUTED, size=16)

    for i, ((lab, val), (clab, cval)) in enumerate(zip(CLAIMS, CHECKS)):
        y = YS[i]
        wrong = state == "mismatch" and VERDICT[i] in ("wrong", "misleading")
        edge = ORANGE if wrong else INK
        fill = ORANGE_FILL if wrong else "#ffffff"
        row_box(ax, LX, LW, y, lab, val, edge, fill)

        if state == "claim":
            ax.add_patch(Rectangle((RX, y), RW, RH, facecolor="#ffffff",
                                   edgecolor=FAINT, linewidth=2.0, zorder=2,
                                   joinstyle="miter"))
            ax.text(RX + RW / 2, y + RH / 2, "?", ha="center", va="center",
                    fontsize=16, color=FAINT, fontfamily=MONO,
                    fontweight="bold", zorder=4)
            continue

        arrow(ax, LX + LW + 1.0, y + RH / 2, 4.0, color=MUTED)
        if state == "recount":
            row_box(ax, RX, RW, y, clab, cval, INK, "#ffffff",
                    label_col=INK, size=13)
        else:
            ok = VERDICT[i] == "match"
            row_box(ax, RX, RW, y, clab, cval,
                    PRIMARY if ok else ORANGE,
                    PRIMARY_FILL if ok else ORANGE_FILL, size=13)
            ax.text(RX + RW + 2.0, y + RH / 2,
                    "OK" if ok else VERDICT[i].upper(),
                    ha="left", va="center", fontsize=13,
                    color=PRIMARY if ok else ORANGE, fontfamily=MONO,
                    fontweight="bold", zorder=4)

    if state == "claim":
        note(ax, LX, 18.0, "a clean table is not evidence  -  nothing is checked yet",
             color=INK, size=15)
    elif state == "recount":
        note(ax, LX, 18.0, "same four questions, asked to the data instead",
             color=INK, size=15)
    else:
        note(ax, LX, 22.0,
             '"Free" and "free" were counted as two plans  ->  3, not 4',
             color=ORANGE, size=15)
        note(ax, LX, 15.0,
             "one missing value was reported as none;  the mean hides a 980.0 row",
             color=ORANGE, size=15)

    save(fig, OUT, state)


for s in ("claim", "recount", "mismatch"):
    draw(s)
