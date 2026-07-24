#!/usr/bin/env python3
"""file-roundtrip-states — 파일을 거치면 무엇이 남고 무엇이 사라지는가 (섹션 loading-files).

난점: 학습자는 "저장했다가 다시 읽으면 그대로 돌아온다"고 가정한다. 실제로는 형식마다
      보존되는 정보가 달라서, csv 왕복에서는 열의 타입(dtype)이 조용히 문자열로 되돌아간다.
표현: 파이프라인 박스-화살표 다이어그램(programming-data-track §6) — 저장 전 dtype과
      읽은 뒤 dtype을 같은 자리에 놓고 상태로 형식을 바꾼다.

상태: csv(타입 유실) / parquet(타입 보존) / csv-parsed(parse_dates로 복구).

원본 수치: 본문 code 블록 s2-typed / s2-roundtrip / s2-parsedates의 실행 출력.
실행: tools/viz/.venv/bin/python file-roundtrip-states.py
"""
from tableframe import (FAINT, INK, MONO, MUTED, ORANGE, ORANGE_FILL, PRIMARY,
                        PRIMARY_FILL, Path, Rectangle, arrow, box, canvas,
                        note, save, title)

OUT = Path(__file__).resolve().parent.parent / "frames" / "file-roundtrip-states"

BEFORE = [
    ("user_id", "int64", False),
    ("plan", "str", False),
    ("sessions", "int64", False),
    ("minutes", "float64", False),
    ("signup", "datetime64[us]", True),
]

AFTER = {
    "csv": [
        ("user_id", "int64", False),
        ("plan", "str", False),
        ("sessions", "int64", False),
        ("minutes", "float64", False),
        ("signup", "str", True),
    ],
    "parquet": BEFORE,
    "csv-parsed": BEFORE,
}

FMT = {"csv": "users.csv", "parquet": "users.parquet", "csv-parsed": "users.csv"}
READER = {
    "csv": 'pd.read_csv(path)',
    "parquet": 'pd.read_parquet(path)',
    "csv-parsed": 'pd.read_csv(path, parse_dates=["signup"])',
}
TITLES = {
    "csv": "csv round trip  —  the dtype is gone",
    "parquet": "parquet round trip  —  the dtype survives",
    "csv-parsed": "csv + parse_dates  —  tell the reader what it is",
}

BX, BW, BY, BH = 6.0, 26.0, 52.0, 14.0
MX, MW = 40.0, 20.0
AX_, AW = 68.0, 26.0


def dtypes(ax, x, y_top, items, mark_color):
    for i, (name, dt, mark) in enumerate(items):
        y = y_top - i * 5.2
        col = mark_color if mark else MUTED
        if mark:
            ax.add_patch(Rectangle((x - 1.5, y - 2.4), 29.0, 4.8,
                                   facecolor=ORANGE_FILL if mark_color == ORANGE
                                   else PRIMARY_FILL,
                                   edgecolor=mark_color, linewidth=2.2,
                                   zorder=1, joinstyle="miter"))
        ax.text(x, y, name, ha="left", va="center", fontsize=13,
                color=col, fontfamily=MONO,
                fontweight="bold" if mark else "normal", zorder=3)
        ax.text(x + 27.0, y, dt, ha="right", va="center", fontsize=13,
                color=col, fontfamily=MONO,
                fontweight="bold" if mark else "normal", zorder=3)


def draw(state):
    fig, ax = canvas()
    title(ax, TITLES[state])

    keep = state != "csv"
    mark = PRIMARY if keep else ORANGE

    box(ax, BX, BY, BW, BH, "DataFrame", sub="in memory", color=INK)
    arrow(ax, BX + BW + 2.0, BY + BH / 2, 8.0, color=MUTED)
    box(ax, MX, BY, MW, BH, FMT[state], sub="on disk", color=INK)
    arrow(ax, MX + MW + 2.0, BY + BH / 2, 4.0, color=MUTED)
    box(ax, AX_, BY, AW, BH, "DataFrame", sub="read back", color=mark)

    note(ax, BX + 1.0, BY + BH + 4.5, "before", color=MUTED, size=14)
    note(ax, AX_ + 1.0, BY + BH + 4.5, "after", color=mark, size=14)

    ax.text(MX + MW / 2, BY - 5.0, "to_csv / to_parquet", ha="center",
            va="center", fontsize=12, color=MUTED, fontfamily=MONO, zorder=3)

    dtypes(ax, BX + 1.0, BY - 12.0, BEFORE, PRIMARY)
    dtypes(ax, AX_ + 1.0, BY - 12.0, AFTER[state], mark)

    ax.text(50.0, 14.0, "reader", ha="center", va="center", fontsize=13,
            color=MUTED, fontfamily=MONO, zorder=3)
    ax.text(50.0, 8.0, READER[state], ha="center", va="center", fontsize=15,
            color=mark, fontfamily=MONO, fontweight="bold", zorder=3)
    save(fig, OUT, state)


for s in ("csv", "parquet", "csv-parsed"):
    draw(s)
