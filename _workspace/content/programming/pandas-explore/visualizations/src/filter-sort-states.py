#!/usr/bin/env python3
"""filter-sort-states — 조건이 행을 고르고 정렬이 순서를 바꾸는 과정 (섹션 filtering-and-sorting).

난점: df[df["minutes"] > 100]에서 대괄호 안이 먼저 True/False 열이 된다는 중간 단계가 코드에
      보이지 않는다. 또 걸러낸 표와 정렬한 표에서 인덱스가 0부터 다시 매겨지지 않는다는 점을
      학습자가 놓쳐 이후 위치 기반 접근에서 사고가 난다.
표현: 같은 격자를 유지한 채 (1) 마스크 열이 생기고 (2) 행이 걸러지고 (3) 순서가 바뀌는
      과정을 상태로 분해한다(programming-data-track §6 "DataFrame 결과").

상태: table(원본 10행) / mask(조건 -> True/False 열) / filtered(선택된 3행) / sorted(내림차순).

원본 수치: 본문 code 블록 s4-mask / s4-filter / s4-sort의 실행 출력.
실행: tools/viz/.venv/bin/python filter-sort-states.py
"""
from tableframe import (FAINT, INK, MONO, MUTED, ORANGE, ORANGE_FILL, PRIMARY,
                        PRIMARY_FILL, Path, Rectangle, canvas, note, save,
                        table, title)

OUT = Path(__file__).resolve().parent.parent / "frames" / "filter-sort-states"

HEAD = ["user_id", "plan", "sessions", "minutes"]
ROWS = [
    [1, "free", 3, 24.0],
    [2, "pro", 12, 138.5],
    [3, "free", 5, 41.0],
    [4, "basic", 7, 62.5],
    [5, "pro", 15, 980.0],
    [6, "Free", 4, 33.0],
    [7, "free", 2, "NaN"],
    [8, "pro", 9, 105.0],
    [9, "basic", 6, 58.0],
    [10, "free", 1, 12.5],
]
KEEP = [1, 4, 7]                       # minutes > 100 인 행 위치
SORTED = [4, 1, 7, 3, 8, 2, 5, 0, 9, 6]  # minutes 내림차순(NaN 마지막)

X0, YTOP, CW, CH = 18.0, 76.0, 12.0, 5.0
MX = X0 + 4 * CW + 2.0                 # 마스크 열 x
MW = 14.0


def mask_col(ax, order):
    ax.add_patch(Rectangle((MX, YTOP), MW, CH, facecolor="#f1f3f6",
                           edgecolor=INK, linewidth=2.2, zorder=2,
                           joinstyle="miter"))
    ax.text(MX + MW / 2, YTOP + CH / 2, "> 100", ha="center", va="center",
            fontsize=13, color=INK, fontfamily=MONO, fontweight="bold", zorder=4)
    for r, src in enumerate(order):
        y = YTOP - (r + 1) * CH
        hit = src in KEEP
        ax.add_patch(Rectangle((MX, y), MW, CH,
                               facecolor=PRIMARY_FILL if hit else "#ffffff",
                               edgecolor=PRIMARY if hit else FAINT,
                               linewidth=2.4 if hit else 1.8, zorder=2,
                               joinstyle="miter"))
        ax.text(MX + MW / 2, y + CH / 2, "True" if hit else "False",
                ha="center", va="center", fontsize=13,
                color=PRIMARY if hit else MUTED, fontfamily=MONO,
                fontweight="bold" if hit else "normal", zorder=4)


def draw(state):
    fig, ax = canvas()

    if state == "sorted":
        order = SORTED
    else:
        order = list(range(10))
    rows = [ROWS[i] for i in order]
    idx = order

    if state == "table":
        title(ax, "the table before any selection")
        table(ax, HEAD, rows, x0=X0, y_top=YTOP, cw=CW, ch=CH, index=idx)
        note(ax, X0, 14.0, "10 rows,  index 0..9", color=INK, size=15)

    elif state == "mask":
        title(ax, 'step 1  —  df["minutes"] > 100 becomes a True / False column')
        table(ax, HEAD, rows, x0=X0, y_top=YTOP, cw=CW, ch=CH, index=idx,
              hi_cols=[3], hi_color=MUTED, hi_fill="#ffffff")
        mask_col(ax, order)
        note(ax, X0, 14.0, "a boolean Series, one value per row  ->  3 True",
             color=INK, size=15)

    elif state == "filtered":
        title(ax, "step 2  —  df[mask] keeps only the True rows")
        table(ax, HEAD, rows, x0=X0, y_top=YTOP, cw=CW, ch=CH, index=idx,
              hi_rows=KEEP, faint_rows=[i for i in range(10) if i not in KEEP])
        mask_col(ax, order)
        note(ax, X0, 14.0, "3 rows left  -  index stays 1, 4, 7  (not 0, 1, 2)",
             color=PRIMARY, size=15)

    else:
        title(ax, "sort_values  —  same rows, new order, index travels with them")
        table(ax, HEAD, rows, x0=X0, y_top=YTOP, cw=CW, ch=CH, index=idx,
              hi_rows=[0], hi_color=ORANGE, hi_fill=ORANGE_FILL)
        note(ax, MX, YTOP - CH * 1.2, "largest", color=ORANGE, size=14)
        note(ax, MX, YTOP - CH * 10.2, "NaN goes last", color=MUTED, size=14)
        note(ax, X0, 14.0,
             "descending by minutes  -  980.0 on top,  missing value at the bottom",
             color=INK, size=15)

    save(fig, OUT, state)


for s in ("table", "mask", "filtered", "sorted"):
    draw(s)
