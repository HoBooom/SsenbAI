#!/usr/bin/env python3
"""csv-loading-contract — 같은 CSV를 옵션 없이/선언해서 읽으면 dtype이 갈린다 (섹션 loading-files).

난점: "파일이 에러 없이 열렸다"와 "열의 의미가 보존됐다"는 다른 판정이다. 옵션 없는 read_csv는
      날짜를 문자열로, 결측 있는 식별자를 float64로 추론해도 예외를 내지 않는다.
표현: 같은 8행 CSV 텍스트를 두 경로로 읽었을 때 위험 열 4개의 dtype 전후 격자. 옵션 없는 경로에서
      의미가 어긋난 dtype은 ORANGE, 선언 경로에서 보존된 dtype은 PRIMARY로 대비한다.

상태: naive(옵션 없는 read_csv) / typed(dtype·parse_dates 선언)

측정 근거: pandas 3.0.3 실측 — 노트북 셀 nb-s2-naive / nb-s2-typed dtypes 발췌.
  naive: Invoice=str, StockCode=str, InvoiceDate=str, Customer ID=float64
  typed: Invoice=string, StockCode=string, InvoiceDate=datetime64[us], Customer ID=Int64
실행: tools/viz/.venv/bin/python csv-loading-contract.py
"""
from tableframe import (CANVAS, FAINT, INK, MONO, MUTED, ORANGE, ORANGE_FILL,
                        PRIMARY, PRIMARY_FILL, Path, Rectangle, box, canvas,
                        note, save, title)

OUT = Path(__file__).resolve().parent.parent / "frames" / "csv-loading-contract"

COLUMN = ["Invoice", "StockCode", "InvoiceDate", "Customer ID"]
NAIVE = ["str", "str", "str", "float64"]
TYPED = ["string", "string", "datetime64[us]", "Int64"]
# 의미가 어긋난 위험 행(옵션 없는 경로) — 날짜가 텍스트로, 식별자가 float로 추론
DRIFT = [False, False, True, True]

CAPTION = {
    "naive": "no options: dates stay text, missing id becomes float64 (13085.0)",
    "typed": "declared: dates parse to datetime, id stays nullable Int64",
}

CX0, CW = 8.0, [26.0, 24.0, 30.0]
GRID_TOP = 60.0
RH = 7.0


def draw(state):
    fig, ax = canvas()
    title(ax, "same CSV text  ->  two read paths  ->  different dtypes")

    box(ax, 34.0, 78.0, 32.0, 9.0, "8-row CSV text", sub="on read", color=MUTED)

    xs = [CX0, CX0 + CW[0], CX0 + CW[0] + CW[1]]
    heads = ["column", "naive read", "typed read"]
    for c, name in enumerate(heads):
        hi = (c == 1 and state == "naive") or (c == 2 and state == "typed")
        hc = ORANGE if (c == 1) else PRIMARY
        ax.add_patch(Rectangle((xs[c], GRID_TOP), CW[c], RH,
                               facecolor=(ORANGE_FILL if c == 1 else PRIMARY_FILL) if hi else "#f1f3f6",
                               edgecolor=hc if hi else INK, linewidth=2.8 if hi else 2.2,
                               zorder=2, joinstyle="miter"))
        ax.text(xs[c] + CW[c] / 2, GRID_TOP + RH / 2, name, ha="center", va="center",
                fontsize=14, color=hc if hi else INK, fontfamily=MONO, fontweight="bold", zorder=4)

    for r in range(4):
        y = GRID_TOP - (r + 1) * RH
        cells = [COLUMN[r], NAIVE[r], TYPED[r]]
        for c in range(3):
            if c == 1 and state == "naive":
                bad = DRIFT[r]
                edge = ORANGE if bad else INK
                face = ORANGE_FILL if bad else CANVAS
                hi = True
            elif c == 2 and state == "typed":
                edge, face, hi = PRIMARY, PRIMARY_FILL, True
            else:
                edge, face, hi = INK, CANVAS, False
            ax.add_patch(Rectangle((xs[c], y), CW[c], RH, facecolor=face, edgecolor=edge,
                                   linewidth=2.4 if hi else 1.8, zorder=2, joinstyle="miter"))
            ax.text(xs[c] + CW[c] / 2, y + RH / 2, cells[c], ha="center", va="center",
                    fontsize=13.5, fontfamily=MONO, color=edge if hi else INK,
                    fontweight="bold" if hi else "normal", zorder=4)
        if state == "naive" and DRIFT[r]:
            ax.text(xs[2] + CW[2] + 2.0, y + RH / 2, "DRIFTED", ha="left", va="center",
                    fontsize=12.5, fontfamily=MONO, fontweight="bold", color=ORANGE, zorder=4)
        if state == "typed":
            ax.text(xs[2] + CW[2] + 2.0, y + RH / 2, "KEPT", ha="left", va="center",
                    fontsize=12.5, fontfamily=MONO, fontweight="bold", color=PRIMARY, zorder=4)

    note(ax, CX0, 20.0, CAPTION[state], color=INK, size=14)
    note(ax, CX0, 13.5, "read succeeds either way  ->  check the dtypes, not the exception",
         color=MUTED, size=13.5)
    save(fig, OUT, state)


for s in ("naive", "typed"):
    draw(s)
