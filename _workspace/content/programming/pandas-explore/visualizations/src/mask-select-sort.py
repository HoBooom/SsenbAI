#!/usr/bin/env python3
"""mask-select-sort — 조건은 마스크가 되고, 선택은 행을 줄이고, 정렬은 순서만 바꾼다
(섹션 filtering-and-sorting).

난점: 필터 결과만 보면 어느 행이 왜 빠졌는지 알 수 없고, 필터와 정렬이 모두 "표가 달라지는
      일"로 뭉뚱그려진다. 선택은 행 수를 바꾸고 정렬은 바꾸지 않는다는 차이가 핵심이다.
표현: 같은 8행 거래표의 상태 전환. 조건 -> True/False 열 -> 통과 행만 -> line_total 내림차순.
      화살표 위에 행 수 변화(8 -> 8 -> 4 -> 4)를 적어 두 연산의 차이를 못 박는다.

상태: table(원본 8행) / mask(마스크 열) / selected(통과 4행) / sorted(판매액 내림차순).

원본 데이터: 노트북 셀 nb-s4-build / nb-s4-mask / nb-s4-rank 실측 값.
실행: tools/viz/.venv/bin/python mask-select-sort.py
"""
from tableframe import (CANVAS, FAINT, INK, MONO, MUTED, ORANGE, ORANGE_FILL,
                        PRIMARY, PRIMARY_FILL, Path, Rectangle, canvas, note,
                        save, table, title)

OUT = Path(__file__).resolve().parent.parent / "frames" / "mask-select-sort"

HEAD = ["Invoice", "StockCode", "Quantity", "Price"]
ROWS = [
    ["489434", "85048", 12, "6.95"],
    ["489434", "79323P", 12, "6.75"],
    ["489434", "79323W", 12, "6.75"],
    ["489434", "22041", 48, "2.10"],
    ["C489449", "22087", -12, "2.95"],
    ["C489449", "85206A", -6, "1.65"],
    ["489464", "21733", -96, "0.00"],
    ["489463", "71477", -240, "0.00"],
]
MASK = [True, True, True, True, False, False, False, False]

# nb-s4-rank 실측 순서: 100.80 / 83.40 / 81.00(79323P) / 81.00(79323W)
SORTED_ROWS = [
    ["489434", "22041", 48, "2.10", "100.80"],
    ["489434", "85048", 12, "6.95", "83.40"],
    ["489434", "79323P", 12, "6.75", "81.00"],
    ["489434", "79323W", 12, "6.75", "81.00"],
]
SORTED_IDX = [3, 0, 1, 2]

X0, YTOP, CW, CH = 14.0, 72.0, 13.5, 5.8
MX = X0 + 4 * CW + 3.0
MW = 12.0

TITLES = {
    "table": "step 0  —  8 line rows, nothing dropped yet",
    "mask": 'step 1  —  ~startswith("C") & Quantity>0 & Price>0  becomes True/False',
    "selected": "step 2  —  .loc[mask, cols]  keeps only the True rows",
    "sorted": "step 3  —  sort_values(line_total, descending)  reorders, drops nothing",
}
FOOT = {
    "table": "8 rows in  ->  which of them is a sale?",
    "mask": "one boolean per row  ->  4 True,  mask.sum() = 4",
    "selected": "row count 8 -> 4,  original index 0..3 is kept",
    "sorted": "row count 4 -> 4,  biggest line_total first: quantity 48 beats price 6.95",
}


def draw(state):
    fig, ax = canvas()
    title(ax, TITLES[state])

    if state == "sorted":
        table(ax, HEAD + ["line_total"], SORTED_ROWS, x0=X0, y_top=YTOP,
              cw=CW, ch=CH, size=13.0, index=SORTED_IDX, hi_cols=[4])
        note(ax, X0 - 8.0, YTOP + 3.0, "index", color=MUTED, size=13)
        note(ax, X0, YTOP + 8.0, "ranked", color=PRIMARY, size=16)
        note(ax, X0, YTOP - 4 * CH - 6.0,
             "index 3, 0, 1, 2  ->  the labels travelled with their rows",
             color=INK, size=14)
        note(ax, X0, 14.0, FOOT[state], color=INK, size=14.5)
        note(ax, X0, 8.0,
             "same 4 rows, same total 346.20  ->  sorting is a reading order",
             color=MUTED, size=13.5)
        save(fig, OUT, state)
        return

    if state == "selected":
        rows = [r for r, keep in zip(ROWS, MASK) if keep]
        table(ax, HEAD, rows, x0=X0, y_top=YTOP, cw=CW, ch=CH, size=13.0,
              index=[0, 1, 2, 3])
        note(ax, X0, YTOP + 8.0, "sales", color=PRIMARY, size=16)
        for i, r in enumerate(ROWS):
            if MASK[i]:
                continue
            y = YTOP - (4 + (i - 4) + 1) * CH - 4.0
            ax.text(X0, y + CH / 2,
                    f"  dropped: {r[0]:<8} qty {r[2]:>5}  price {r[3]}",
                    ha="left", va="center", fontsize=13, color=FAINT,
                    fontfamily=MONO, zorder=4)
        note(ax, X0, 14.0, FOOT[state], color=INK, size=14.5)
        note(ax, X0, 8.0,
             "dropped rows are not deleted from retail  ->  keep a review table",
             color=MUTED, size=13.5)
        save(fig, OUT, state)
        return

    hi_rows = tuple(i for i, m in enumerate(MASK) if m) if state == "mask" else ()
    table(ax, HEAD, ROWS, x0=X0, y_top=YTOP, cw=CW, ch=CH, size=13.0,
          index=list(range(8)), hi_rows=hi_rows)
    note(ax, X0, YTOP + 8.0, "retail", color=INK if state == "table" else MUTED,
         size=16)

    if state == "mask":
        ax.add_patch(Rectangle((MX, YTOP), MW, CH, facecolor="#f1f3f6",
                               edgecolor=INK, linewidth=2.2, zorder=2,
                               joinstyle="miter"))
        ax.text(MX + MW / 2, YTOP + CH / 2, "sale_mask", ha="center",
                va="center", fontsize=12, color=INK, fontfamily=MONO,
                fontweight="bold", zorder=4)
        for i, m in enumerate(MASK):
            y = YTOP - (i + 1) * CH
            ax.add_patch(Rectangle((MX, y), MW, CH,
                                   facecolor=PRIMARY_FILL if m else CANVAS,
                                   edgecolor=PRIMARY if m else FAINT,
                                   linewidth=2.4 if m else 1.8, zorder=2,
                                   joinstyle="miter"))
            ax.text(MX + MW / 2, y + CH / 2, "True" if m else "False",
                    ha="center", va="center", fontsize=12.5,
                    color=PRIMARY if m else MUTED, fontfamily=MONO,
                    fontweight="bold" if m else "normal", zorder=4)
        ax.add_patch(Rectangle((MX - 1.0, YTOP - 8 * CH - 7.0), MW + 2.0, 6.0,
                               facecolor=ORANGE_FILL, edgecolor=ORANGE,
                               linewidth=2.4, zorder=2, joinstyle="miter"))
        ax.text(MX + MW / 2, YTOP - 8 * CH - 4.0, "sum() = 4", ha="center",
                va="center", fontsize=13, color=ORANGE, fontfamily=MONO,
                fontweight="bold", zorder=4)

    note(ax, X0, 14.0, FOOT[state], color=INK, size=14.5)
    if state == "table":
        note(ax, X0, 8.0,
             "cancellations, zero prices and negative quantities are all mixed in",
             color=MUTED, size=13.5)
    else:
        note(ax, X0, 8.0,
             "print the mask before the result  ->  you can read why each row passed",
             color=MUTED, size=13.5)
    save(fig, OUT, state)


for s in ("table", "mask", "selected", "sorted"):
    draw(s)
