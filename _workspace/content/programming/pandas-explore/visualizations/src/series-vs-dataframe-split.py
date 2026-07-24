#!/usr/bin/env python3
"""series-vs-dataframe-split — 표에서 한 열을 꺼낼 때 무엇이 나오는가 (섹션 series-and-dataframe).

난점: retail["Quantity"]와 retail[["Quantity"]]는 화면에 같은 숫자를 보여 주지만 축의 개수가
      다르다. (8,)과 (8, 1)의 차이가 이후 모델 입력 계약을 가르는데 코드만 보면 보이지 않는다.
표현: 본문과 같은 8행 거래표를 격자로 그리고, 꺼낸 결과를 오른쪽에 나란히 두어 구조를 대비한다.

상태: frame(표 전체) / series(대괄호 1개 -> 1-D Series) / subframe(대괄호 2개 -> 2-D DataFrame).

원본 데이터: 노트북 셀 nb-s1-build의 retail(Online Retail II 8행, Customer ID 결측 2개).
실행: tools/viz/.venv/bin/python series-vs-dataframe-split.py
"""
from tableframe import (CANVAS, FAINT, INK, MONO, MUTED, PRIMARY, PRIMARY_FILL,
                        Path, Rectangle, canvas, note, save, table, title)

OUT = Path(__file__).resolve().parent.parent / "frames" / "series-vs-dataframe-split"

HEAD = ["line_id", "Invoice", "StockCode", "Quantity", "Price", "Customer ID"]
ROWS = [
    [1, "489434", "85048", 12, 6.95, 13085],
    [2, "489434", "79323P", 12, 6.75, 13085],
    [3, "489434", "79323W", 12, 6.75, 13085],
    [4, "489434", "22041", 48, 2.10, 13085],
    [5, "C489449", "22087", -12, 2.95, 16321],
    [6, "C489449", "85206A", -6, 1.65, 16321],
    [7, "489464", "21733", -96, 0.00, "<NA>"],
    [8, "489463", "71477", -240, 0.00, "<NA>"],
]
IDX = list(range(8))
QTY = [r[3] for r in ROWS]

X0, YTOP, CW, CH = 6.0, 74.0, 9.6, 5.6
SX, SW = 72.0, 13.0


def draw(state):
    fig, ax = canvas()

    if state == "frame":
        title(ax, "DataFrame  —  8 rows x 6 columns, one shared row index")
        table(ax, HEAD, ROWS, x0=X0, y_top=YTOP, cw=CW, ch=CH, size=12.0, index=IDX)
        note(ax, X0, YTOP + 8.0, "retail", color=INK, size=17)
        note(ax, SX - 4.0, YTOP - 2.0, "6 columns", color=MUTED, size=14)
        note(ax, SX - 4.0, YTOP - 8.0, "6 dtypes", color=MUTED, size=14)
        note(ax, SX - 4.0, YTOP - 14.0, "row index 0..7", color=MUTED, size=14)
        note(ax, X0, 15.0, "retail.shape  ->  (8, 6)", color=INK, size=15)
        note(ax, X0, 9.0,
             "len(retail) = 8 line rows,  not 8 invoices", color=MUTED, size=14)
        save(fig, OUT, state)
        return

    two = state == "subframe"
    table(ax, HEAD, ROWS, x0=X0, y_top=YTOP, cw=CW, ch=CH, size=12.0, index=IDX,
          hi_cols=[3])
    note(ax, X0, YTOP + 8.0, "retail", color=MUTED, size=17)

    if two:
        title(ax, 'retail[["Quantity"]]  —  two brackets, still a DataFrame')
    else:
        title(ax, 'retail["Quantity"]  —  one bracket, a 1-D Series')

    ax.add_patch(Rectangle((SX - 4.5, YTOP - 8 * CH - 7.0), SW + 13.0,
                           9 * CH + 14.0, facecolor=CANVAS,
                           edgecolor=FAINT, linewidth=2.0, zorder=0))
    if two:
        table(ax, ["Quantity"], [[v] for v in QTY], x0=SX, y_top=YTOP,
              cw=SW, ch=CH, size=12.0, index=IDX, hi_cols=[0])
        note(ax, SX, YTOP + 8.0, "DataFrame", color=PRIMARY, size=16)
        note(ax, SX - 3.5, YTOP - 8 * CH - 4.0,
             "shape (8, 1)  -  header row stays", color=INK, size=14)
    else:
        for r, v in enumerate(QTY):
            y = YTOP - (r + 1) * CH
            ax.text(SX - 2.5, y + CH / 2, str(IDX[r]), ha="right", va="center",
                    fontsize=12, color=MUTED, fontfamily=MONO, zorder=4)
            ax.add_patch(Rectangle((SX, y), SW, CH, facecolor=PRIMARY_FILL,
                                   edgecolor=PRIMARY, linewidth=2.4, zorder=2,
                                   joinstyle="miter"))
            ax.text(SX + SW / 2, y + CH / 2, str(v), ha="center", va="center",
                    fontsize=12, color=PRIMARY, fontfamily=MONO,
                    fontweight="bold", zorder=4)
        note(ax, SX, YTOP + 8.0, "Series", color=PRIMARY, size=16)
        note(ax, SX, YTOP + 2.0, "name: Quantity", color=MUTED, size=13)
        note(ax, SX - 3.5, YTOP - 8 * CH - 4.0,
             "shape (8,)  -  values + index", color=INK, size=14)

    note(ax, X0, 15.0,
         "same 8 numbers, different container  ->  different axes, different contract",
         color=INK, size=14)
    note(ax, X0, 9.0,
         "feature matrix X wants 2 axes;  label y wants 1", color=MUTED, size=14)
    save(fig, OUT, state)


for s in ("frame", "series", "subframe"):
    draw(s)
