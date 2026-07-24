#!/usr/bin/env python3
"""first-impression-panels — head / info / describe는 서로 다른 질문에 답한다 (섹션 first-impression).

난점: 세 함수를 "요약 함수"로 묶어 외우면, head에 결측이 안 보인다고 결측이 없다고 읽거나
      describe의 count를 전체 행 수로 읽는 오독이 생긴다. 각 창이 답하는 질문이 다르다.
표현: 같은 8행 스냅샷이 세 창을 차례로 통과하는 고정폭 텍스트 패널. 각 패널에서 그 창만
      대답할 수 있는 줄을 강조 띠로 짚고, 아래에 그 창이 답하는 질문 한 줄을 놓는다.

상태: head(값의 생김새) / info(구조·결측) / describe(범위).

원본 출력: 노트북 셀 nb-s3-build / nb-s3-info / nb-s3-describe 실측 출력 발췌.
실행: tools/viz/.venv/bin/python first-impression-panels.py
"""
from textframe import (CANVAS, FAINT, INK, MONO, MUTED, ORANGE, ORANGE_FILL,
                       PRIMARY, PRIMARY_FILL, Path, Rectangle, band, canvas,
                       lines, note, save, title)

OUT = Path(__file__).resolve().parent.parent / "frames" / "first-impression-panels"

HEAD_ROWS = [
    "species    island  bill_length_mm  body_mass_g    sex",
    " Adelie Torgersen            39.1       3750.0   male",
    " Adelie Torgersen            39.5       3800.0 female",
    " Adelie Torgersen            40.3       3250.0 female",
    "",
    "rows 4..7 are not on screen",
]

INFO_ROWS = [
    "RangeIndex: 8 entries, 0 to 7",
    " #   Column             Non-Null Count  Dtype",
    " 0   species            8 non-null      str",
    " 1   island             8 non-null      str",
    " 2   bill_length_mm     7 non-null      float64",
    " 3   bill_depth_mm      7 non-null      float64",
    " 4   flipper_length_mm  7 non-null      float64",
    " 5   body_mass_g        7 non-null      float64",
    " 6   sex                7 non-null      str",
]

DESC_ROWS = [
    "       bill_length_mm  body_mass_g",
    "count            7.00         7.00",
    "mean            39.00      3742.86",
    "min             36.70      3250.00",
    "25%             39.00      3537.50",
    "50%             39.20      3650.00",
    "75%             39.40      3775.00",
    "max             40.30      4675.00",
]

PANEL = {
    "head": ("penguins.head(3)", HEAD_ROWS, [5],
             ("this window answers", "what do the values", "look like?"),
             "3 of 8 rows  ->  a sample, not a summary"),
    "info": ("penguins.info(memory_usage=False)", INFO_ROWS, [4, 5, 6, 7, 8],
             ("this window answers", "how is the table", "built?"),
             "8 entries, five columns show 7 non-null  ->  something is missing"),
    "describe": ("penguins[[...]].describe()", DESC_ROWS, [1, 7],
                 ("this window answers", "where do the numbers", "sit?"),
                 "count 7 is not the row count;  max 4675 sits far above 75%"),
}

X0, YTOP, DY = 8.0, 74.0, 6.2
ORDER = ("head", "info", "describe")


def draw(state):
    fig, ax = canvas()
    call, rows, hi, question, takeaway = PANEL[state]
    title(ax, call)

    # 진행 표시 — head -> info -> describe
    for i, name in enumerate(ORDER):
        x = 26.0 + i * 24.0
        on = name == state
        ax.add_patch(Rectangle((x, 82.0), 18.0, 5.4,
                               facecolor=PRIMARY_FILL if on else CANVAS,
                               edgecolor=PRIMARY if on else FAINT,
                               linewidth=2.6 if on else 1.8, zorder=2,
                               joinstyle="miter"))
        ax.text(x + 9.0, 84.7, name, ha="center", va="center", fontsize=13,
                fontfamily=MONO, fontweight="bold" if on else "normal",
                color=PRIMARY if on else MUTED, zorder=4)

    ys = []
    for i in range(len(rows)):
        ys.append(YTOP - i * DY)

    for i in hi:
        band(ax, X0 - 1.5, ys[i] - 2.6, 62.0, 5.2, PRIMARY_FILL, PRIMARY, lw=2.2)

    lines(ax, [(t, INK if i in hi else MUTED, "bold" if i in hi else "normal")
               for i, t in enumerate(rows)],
          x=X0, y_top=YTOP, dy=DY, size=13.5)

    ax.add_patch(Rectangle((X0 - 3.0, 24.0), 66.0, YTOP - 20.0,
                           facecolor="none", edgecolor=FAINT, linewidth=1.6,
                           zorder=0))

    ax.add_patch(Rectangle((70.0, 56.0), 26.0, 16.0, facecolor=ORANGE_FILL,
                           edgecolor=ORANGE, linewidth=2.6, zorder=2,
                           joinstyle="miter"))
    for i, line in enumerate(question):
        ax.text(83.0, 67.0 - i * 5.0, line, ha="center", va="center",
                fontsize=12.5 if i else 11.5, color=ORANGE, fontfamily=MONO,
                fontweight="bold" if i else "normal", zorder=4)

    note(ax, X0 - 3.0, 17.0, takeaway, color=INK, size=14)
    note(ax, X0 - 3.0, 11.0,
         "three windows, three kinds of evidence  ->  none of them fixes the table",
         color=MUTED, size=13.5)
    save(fig, OUT, state)


for s in ORDER:
    draw(s)
