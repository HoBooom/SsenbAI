#!/usr/bin/env python3
"""series-vs-dataframe-states — 한 표에서 열을 꺼낼 때 무엇이 나오는가 (섹션 series-and-dataframe).

난점: df["sessions"]와 df[["sessions"]]가 화면에서 비슷해 보여서, 학습자가 "지금 다루는 것이
      1차원 열인지 2차원 표인지"를 놓친다. 대괄호 하나 차이의 결과 타입이 이후 모든 코드를 가른다.
표현: 본문과 같은 표를 격자로 그리고, 꺼낸 결과를 오른쪽에 나란히 두어 구조 차이를 대비한다.

상태: frame(표 전체) / series(대괄호 1개 -> 1-D Series) / subframe(대괄호 2개 -> 여전히 DataFrame).

원본 데이터: 본문 code 블록 s1-create의 df(minutes 열 NaN 1개 포함, 표시는 4개 열 발췌).
실행: tools/viz/.venv/bin/python series-vs-dataframe-states.py
"""
from tableframe import (CANVAS, FAINT, INK, MONO, MUTED, PRIMARY, PRIMARY_FILL,
                        Path, Rectangle, canvas, note, save, table, title)

OUT = Path(__file__).resolve().parent.parent / "frames" / "series-vs-dataframe-states"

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
IDX = list(range(10))
SESS = [r[2] for r in ROWS]

X0, YTOP, CW, CH = 14.0, 76.0, 12.0, 5.0
SX = 70.0          # 오른쪽 결과 열 x
SW = 13.0


def draw(state):
    fig, ax = canvas()

    if state == "frame":
        title(ax, "DataFrame  —  rows x columns, one dtype per column")
        table(ax, HEAD, ROWS, x0=X0, y_top=YTOP, cw=CW, ch=CH, index=IDX)
        note(ax, X0, YTOP + 9.0, "df", color=INK, size=17)
        note(ax, X0 + 4 * CW + 6.0, YTOP - 2.0,
             "4 columns  ->  4 dtypes", color=MUTED, size=14)
        note(ax, X0 + 4 * CW + 6.0, YTOP - 8.0,
             "shared row index  0..9", color=MUTED, size=14)
        note(ax, X0, 16.0, "df.shape  ->  (10, 5)   (signup column not shown here)",
             color=INK, size=14)
        save(fig, OUT, state)
        return

    two = state == "subframe"
    hi = [2]
    table(ax, HEAD, ROWS, x0=X0, y_top=YTOP, cw=CW, ch=CH, index=IDX,
          hi_cols=hi, faint_rows=())
    note(ax, X0, YTOP + 9.0, "df", color=MUTED, size=17)

    if two:
        title(ax, 'df[["sessions"]]  —  two brackets, still a DataFrame')
    else:
        title(ax, 'df["sessions"]  —  one bracket, a 1-D Series')

    # 오른쪽 결과
    ax.add_patch(Rectangle((SX - 4.0, YTOP - 10 * CH - 6.0), SW + 12.0,
                           10 * CH + CH + 13.0, facecolor=CANVAS,
                           edgecolor=FAINT, linewidth=2.0, zorder=0))
    if two:
        table(ax, ["sessions"], [[v] for v in SESS], x0=SX, y_top=YTOP,
              cw=SW, ch=CH, index=IDX, hi_cols=[0])
        note(ax, SX, YTOP + 9.0, "DataFrame", color=PRIMARY, size=16)
        note(ax, SX - 3.0, YTOP - 10 * CH - 3.0,
             "shape (10, 1)  -  header stays", color=INK, size=14)
    else:
        for r, v in enumerate(SESS):
            y = YTOP - (r + 1) * CH
            ax.text(SX - 2.5, y + CH / 2, str(IDX[r]), ha="right", va="center",
                    fontsize=13, color=MUTED, fontfamily=MONO, zorder=4)
            ax.add_patch(Rectangle((SX, y), SW, CH, facecolor=PRIMARY_FILL,
                                   edgecolor=PRIMARY, linewidth=2.4, zorder=2,
                                   joinstyle="miter"))
            ax.text(SX + SW / 2, y + CH / 2, str(v), ha="center", va="center",
                    fontsize=13, color=PRIMARY, fontfamily=MONO,
                    fontweight="bold", zorder=4)
        note(ax, SX, YTOP + 9.0, "Series", color=PRIMARY, size=16)
        note(ax, SX, YTOP + 2.0, "name: sessions", color=MUTED, size=13)
        note(ax, SX - 3.0, YTOP - 10 * CH - 3.0,
             "shape (10,)  -  values + index", color=INK, size=14)

    note(ax, X0, 16.0,
         "same numbers, different container  ->  different methods available",
         color=INK, size=14)
    save(fig, OUT, state)


for s in ("frame", "series", "subframe"):
    draw(s)
