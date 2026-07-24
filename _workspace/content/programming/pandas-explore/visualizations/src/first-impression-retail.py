#!/usr/bin/env python3
"""first-impression-retail — head / info / describe는 서로 다른 질문에 답한다 (섹션 first-impression).

난점: 세 함수를 "요약 함수"로 묶어 외우면, head에 결측이 안 보인다고 결측이 없다고 읽거나
      describe의 count를 전체 행 수로, 큰 음수를 곧바로 오류로 읽는 오독이 생긴다.
표현: 6.2에서 만든 8행 loaded(Online Retail II) 스냅샷이 세 창을 통과하는 고정폭 텍스트 패널.
      각 패널에서 그 창만 답하는 줄을 강조 띠로 짚고, 아래에 그 창이 답하는 질문을 놓는다.

상태: head(값의 생김새) / info(구조·결측: Customer ID 6/8) / describe(범위: -240 ~ 48, 중앙값 3)

원본 출력: 노트북 셀 nb-s3-head / nb-s3-info / nb-s3-describe 실측 발췌(폭 축약).
실행: tools/viz/.venv/bin/python first-impression-retail.py
"""
from textframe import (CANVAS, FAINT, INK, MONO, MUTED, ORANGE, ORANGE_FILL,
                       PRIMARY, PRIMARY_FILL, Path, Rectangle, band, canvas,
                       lines, note, save, title)

OUT = Path(__file__).resolve().parent.parent / "frames" / "first-impression-retail"

HEAD_ROWS = [
    "line_id Invoice StockCode  Quantity  Price  Customer ID",
    "      1  489434     85048        12   6.95        13085",
    "      2  489434    79323P        12   6.75        13085",
    "      3  489434    79323W        12   6.75        13085",
    "",
    "rows 3..7 are not on screen",
]

INFO_ROWS = [
    "RangeIndex: 8 entries, 0 to 7",
    " #   Column       Non-Null Count  Dtype",
    " 0   line_id      8 non-null      int64",
    " 1   Invoice      8 non-null      string",
    " 3   Quantity     8 non-null      int64",
    " 4   InvoiceDate  8 non-null      datetime64[us]",
    " 6   Customer ID  6 non-null      Int64",
    " 7   Country      8 non-null      string",
]

DESC_ROWS = [
    "       Quantity  Price",
    "count      8.00   8.00",
    "mean     -33.75   3.39",
    "std       93.06   3.00",
    "min     -240.00   0.00",
    "50%        3.00   2.53",
    "75%       12.00   6.75",
    "max       48.00   6.95",
]

PANEL = {
    "head": ("loaded.head(3)", HEAD_ROWS, [5],
             ("this window answers", "what do the values", "look like?"),
             "3 of 8 rows  ->  a sample, not a summary"),
    "info": ("loaded.info(memory_usage=False)", INFO_ROWS, [6],
             ("this window answers", "how is the table", "built?"),
             "8 entries, Customer ID shows 6 non-null  ->  2 rows are missing"),
    "describe": ("loaded[[...]].describe()", DESC_ROWS, [4, 5],
                 ("this window answers", "where do the numbers", "sit?"),
                 "min -240 sits far below median 3  ->  a risk to check, not delete"),
}

X0, YTOP, DY = 8.0, 74.0, 6.2
ORDER = ("head", "info", "describe")


def draw(state):
    fig, ax = canvas()
    call, rows, hi, question, takeaway = PANEL[state]
    title(ax, call)

    for i, name in enumerate(ORDER):
        x = 26.0 + i * 24.0
        on = name == state
        ax.add_patch(Rectangle((x, 82.0), 18.0, 5.4,
                               facecolor=PRIMARY_FILL if on else CANVAS,
                               edgecolor=PRIMARY if on else FAINT,
                               linewidth=2.6 if on else 1.8, zorder=2, joinstyle="miter"))
        ax.text(x + 9.0, 84.7, name, ha="center", va="center", fontsize=13,
                fontfamily=MONO, fontweight="bold" if on else "normal",
                color=PRIMARY if on else MUTED, zorder=4)

    ys = [YTOP - i * DY for i in range(len(rows))]
    for i in hi:
        band(ax, X0 - 1.5, ys[i] - 2.6, 56.0, 5.2, PRIMARY_FILL, PRIMARY, lw=2.2)

    lines(ax, [(t, INK if i in hi else MUTED, "bold" if i in hi else "normal")
               for i, t in enumerate(rows)],
          x=X0, y_top=YTOP, dy=DY, size=13.5)

    ax.add_patch(Rectangle((X0 - 3.0, 24.0), 60.0, YTOP - 20.0,
                           facecolor="none", edgecolor=FAINT, linewidth=1.6, zorder=0))

    ax.add_patch(Rectangle((68.0, 56.0), 27.0, 16.0, facecolor=ORANGE_FILL,
                           edgecolor=ORANGE, linewidth=2.6, zorder=2, joinstyle="miter"))
    for i, line in enumerate(question):
        ax.text(81.5, 67.0 - i * 5.0, line, ha="center", va="center",
                fontsize=12.5 if i else 11.5, color=ORANGE, fontfamily=MONO,
                fontweight="bold" if i else "normal", zorder=4)

    note(ax, X0 - 3.0, 17.0, takeaway, color=INK, size=14)
    note(ax, X0 - 3.0, 11.0,
         "three windows, three kinds of evidence  ->  none of them fixes the table",
         color=MUTED, size=13.5)
    save(fig, OUT, state)


for s in ORDER:
    draw(s)
