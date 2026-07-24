#!/usr/bin/env python3
"""file-format-roundtrip — 형식마다 살아남는 타입이 다르다 (섹션 loading-files).

난점: "파일이 에러 없이 열렸다"와 "열의 의미가 보존됐다"는 다른 말인데, 코드만 보면 구분되지
      않는다. 같은 표를 네 형식으로 내보냈다 다시 읽으면 어떤 열의 dtype이 무너지는지 보인다.
표현: 메모리 표 -> 파일 -> 다시 읽은 표의 3단 박스 흐름 + 추적 열 3개의 dtype 전후 격자.
      보존된 dtype은 PRIMARY, 무너진 dtype은 ORANGE로 대비한다.

상태: csv / json / excel / parquet (형식 4종 전환).

측정 근거: pandas 3.0.3에서 to_csv/to_json(orient=records)/to_excel/to_parquet 왕복 실측.
실행: tools/viz/.venv/bin/python file-format-roundtrip.py
"""
from tableframe import (CANVAS, FAINT, INK, MONO, MUTED, ORANGE, ORANGE_FILL,
                        PRIMARY, PRIMARY_FILL, Path, Rectangle, arrow, box,
                        canvas, note, save, title)

OUT = Path(__file__).resolve().parent.parent / "frames" / "file-format-roundtrip"

TRACKED = ["InvoiceDate", "Customer ID", "StockCode"]
ORIGINAL = ["datetime64[us]", "Int64", "string"]

# pandas 3.0.3 실측 왕복 결과 (옵션 없이 다시 읽었을 때)
AFTER = {
    "csv": ["str", "float64", "str"],
    "json": ["int64", "float64", "str"],
    "excel": ["datetime64[us]", "float64", "str"],
    "parquet": ["datetime64[us]", "Int64", "string"],
}
CAPTION = {
    "csv": "text rows: every dtype is guessed again on read",
    "json": "records: dates arrive as epoch integers",
    "excel": "cells keep dates, but nullable Int64 is lost",
    "parquet": "column schema travels with the file",
}

RX, RH = 6.0, 6.0                          # dtype 격자 기하
COLW = [26.0, 26.0, 26.0]
BOXY, BOXH = 62.0, 12.0
GRID_TOP = 46.0                            # 헤더 행 하단 y


def draw(state):
    fig, ax = canvas()
    after = AFTER[state]
    title(ax, f"same table  ->  .{state}  ->  read back")

    # 3단 흐름 박스
    box(ax, 6.0, BOXY, 24.0, BOXH, "DataFrame", sub="in memory", color=INK)
    arrow(ax, 31.5, BOXY + BOXH / 2, 5.5, color=INK)
    box(ax, 38.0, BOXY, 24.0, BOXH, f"{state} file", sub="on disk", color=MUTED)
    arrow(ax, 63.5, BOXY + BOXH / 2, 5.5, color=INK)
    kept_all = after == ORIGINAL
    box(ax, 70.0, BOXY, 24.0, BOXH, "DataFrame", sub="read back",
        color=PRIMARY if kept_all else ORANGE)

    note(ax, 50.0, BOXY - 6.5, CAPTION[state], color=MUTED, size=14, ha="center")

    # dtype 전후 격자
    heads = ["column", "before", f"after .{state}"]
    widths = COLW
    xs = [RX, RX + widths[0], RX + widths[0] + widths[1]]
    ytop = GRID_TOP
    for c, name in enumerate(heads):
        ax.add_patch(Rectangle((xs[c], ytop), widths[c], RH,
                               facecolor="#f1f3f6", edgecolor=INK,
                               linewidth=2.2, zorder=2, joinstyle="miter"))
        ax.text(xs[c] + widths[c] / 2, ytop + RH / 2, name, ha="center",
                va="center", fontsize=13.5, color=INK, fontfamily=MONO,
                fontweight="bold", zorder=4)

    for r in range(3):
        y = ytop - (r + 1) * RH
        kept = after[r] == ORIGINAL[r]
        cells = [TRACKED[r], ORIGINAL[r], after[r]]
        for c in range(3):
            hi = c == 2
            edge = INK if not hi else (PRIMARY if kept else ORANGE)
            face = CANVAS if not hi else (PRIMARY_FILL if kept else ORANGE_FILL)
            ax.add_patch(Rectangle((xs[c], y), widths[c], RH, facecolor=face,
                                   edgecolor=edge, linewidth=2.4 if hi else 1.8,
                                   zorder=2, joinstyle="miter"))
            ax.text(xs[c] + widths[c] / 2, y + RH / 2, cells[c], ha="center",
                    va="center", fontsize=13.5, fontfamily=MONO,
                    color=edge if hi else INK,
                    fontweight="bold" if hi else "normal", zorder=4)
        mark = "KEPT" if kept else "LOST"
        ax.text(xs[2] + widths[2] + 2.5, y + RH / 2, mark, ha="left",
                va="center", fontsize=13, fontfamily=MONO, fontweight="bold",
                color=PRIMARY if kept else ORANGE, zorder=4)

    note(ax, RX, 15.0,
         "no error is raised in any of the four  ->  read the dtypes, not the exception",
         color=INK, size=14)
    save(fig, OUT, state)


for s in ("csv", "json", "excel", "parquet"):
    draw(s)
