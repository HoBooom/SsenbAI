#!/usr/bin/env python3
"""type-conversion-pipe — 문자열 7열이 네 가지 역할로 갈라진다 (섹션 type-conversion).

난점: CSV에서 막 읽은 열은 전부 같은 문자열 타입이라 화면만으로는 역할이 구분되지 않는다.
      변환기를 거쳐야 계산·시점·식별자·범주라는 서로 다른 역할이 생기고, coerce 실패는
      "버려지는 것"이 아니라 "세어 두는 것"이라는 점.
표현: 왼쪽 원본 열 -> 가운데 변환기 -> 오른쪽 역할의 박스-화살표 파이프
      (programming-data-track §6 "파이프라인 구조").

상태: as-read / converted / coerce-audit.

측정 근거: pandas 3.0.3 실측 — 읽은 직후 7열 모두 str, 변환 뒤
      string/string/int64/datetime64[us]/float64/Int64/category, 빈 고객 ID 2건이 <NA>.
실행: tools/viz/.venv/bin/python type-conversion-pipe.py
"""
from pathlib import Path

from tableframe import (CANVAS, FAINT, INK, MONO, MUTED, ORANGE, ORANGE_FILL,
                        PRIMARY, PRIMARY_FILL, SANS, Rectangle, arrow, box,
                        canvas, note, save, title)

OUT = Path(__file__).resolve().parent.parent / "frames" / "type-conversion-pipe"

# (열, 변환기, 변환 후 dtype, 역할)
COLS = [
    ("Quantity", "to_numeric", "int64", "number"),
    ("Price", "to_numeric", "float64", "number"),
    ("InvoiceDate", "to_datetime", "datetime64[us]", "time"),
    ("Customer ID", "to_numeric/Int64", "Int64", "identifier"),
    ("Invoice", "astype", "string", "identifier"),
    ("StockCode", "astype", "string", "identifier"),
    ("Country", "astype", "category", "category"),
]

LX, LW = 3.0, 18.0        # 원본 열
MX, MW = 29.0, 23.0       # 변환기
RX, RW = 60.0, 23.0       # 결과 dtype
Y0, RH = 20.0, 8.2

HEAD = {
    "as-read": "read from csv:  seven columns, one dtype",
    "converted": "convert by role:  seven columns, five dtypes",
    "coerce-audit": 'errors="coerce":  failures become <NA>, and <NA> gets counted',
}
FOOT = {
    "as-read": "str everywhere  ->  Quantity.sum() concatenates instead of adding",
    "converted": "the dtype decides what the column can do, not how it looks",
    "coerce-audit": "2 blank Customer ID  ->  2 <NA>   |   unexpected failures: 0",
}


def draw(state):
    fig, ax = canvas()
    title(ax, HEAD[state])
    conv = state != "as-read"
    audit = state == "coerce-audit"

    for i, (col, converter, dtype, role) in enumerate(COLS):
        y = Y0 + (len(COLS) - 1 - i) * RH
        coerce_row = converter.startswith("to_")
        lit = (not audit) or coerce_row

        box(ax, LX, y, LW, RH - 1.6, col,
            face=CANVAS, edge=INK if lit else FAINT,
            tcol=INK if lit else FAINT, fs=13, lw=2.2, family=MONO)
        ax.text(LX + LW + 1.6, y + (RH - 1.6) / 2, "str", ha="left", va="center",
                fontsize=12, color=MUTED if lit else FAINT, fontfamily=MONO, zorder=5)

        if conv:
            arrow(ax, (MX - 3.2, y + (RH - 1.6) / 2), (MX, y + (RH - 1.6) / 2),
                  color=PRIMARY if lit else FAINT, lw=2.4)
            box(ax, MX, y, MW, RH - 1.6, converter,
                face=PRIMARY_FILL if lit else CANVAS,
                edge=PRIMARY if lit else FAINT,
                tcol=PRIMARY if lit else FAINT, fs=12.5, lw=2.4, family=MONO)
            arrow(ax, (MX + MW, y + (RH - 1.6) / 2), (RX, y + (RH - 1.6) / 2),
                  color=INK if lit else FAINT, lw=2.4)
            hot = audit and coerce_row and col == "Customer ID"
            box(ax, RX, y, RW, RH - 1.6, dtype,
                face=ORANGE_FILL if hot else CANVAS,
                edge=ORANGE if hot else (INK if lit else FAINT),
                tcol=ORANGE if hot else (INK if lit else FAINT),
                fs=12.5, lw=2.6 if hot else 2.2, family=MONO)
            ax.text(RX + RW + 1.6, y + (RH - 1.6) / 2, role, ha="left", va="center",
                    fontsize=12, color=MUTED if lit else FAINT,
                    fontfamily=MONO, zorder=5)
        else:
            box(ax, RX, y, RW, RH - 1.6, "?", face=CANVAS, edge=FAINT,
                tcol=FAINT, fs=13, lw=1.6, family=MONO)

    if audit:
        note(ax, MX, 12.0,
             '"" ->  <NA>   counted, not silently dropped',
             color=ORANGE, size=13.5, family=MONO)

    note(ax, 50.0, 6.0, FOOT[state], color=INK, size=14.5, ha="center", family=MONO)
    save(fig, OUT, state)


for s in ("as-read", "converted", "coerce-audit"):
    draw(s)
