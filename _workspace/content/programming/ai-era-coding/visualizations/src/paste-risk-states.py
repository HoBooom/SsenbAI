#!/usr/bin/env python3
"""paste-risk-states — 붙여넣기 위험과 대체 방법 3상태 (섹션 what-not-to-paste).

난점: "비밀값·개인정보를 넣지 말라"는 금지 목록만으로는 그럼 무엇을 넣어야 맥락이 전달되는지가
      안 보인다. 위험 → 마스킹 → 스키마·합성 행으로 옮겨 가는 과정을 눈으로 보여 준다.
표현: 고정폭 텍스트 프레임 3단계(programming-data-track §6 텍스트 프레임 계보)
      + 위험/안전 마커.

상태: raw(그대로 붙여넣기) / masked(자리표시자 치환) / schema(스키마 + 직접 만든 예시 행).

실행: tools/viz/.venv/bin/python paste-risk-states.py
"""
from pathlib import Path

from matplotlib.patches import Rectangle

from textframe import (FAINT, INK, MONO, MUTED, ORANGE, ORANGE_FILL, PRIMARY,
                       PRIMARY_FILL, band, canvas, lines, note, save, title)

OUT = Path(__file__).resolve().parent.parent / "frames" / "paste-risk-states"

X, Y_TOP, DY = 9.0, 68.0, 7.0
BAND_X, BAND_W = 6.0, 86.0

RAW = [
    ("config.py", False),
    ("  API_KEY = \"sk-live-9f2c7b41d8e0a63f\"", True),
    ("  DB_URL  = \"postgres://prod:Pa55w0rd@10.2.7.14/app\"", True),
    ("", False),
    ("customers.csv  (row 1)", False),
    ("  1021, Kim Minji, 010-2345-6789, minji@corp.co.kr", True),
]

MASKED = [
    ("config.py", False),
    ("  API_KEY = \"<API_KEY>\"", False),
    ("  DB_URL  = \"postgres://prod:<password>@<host>/app\"", False),
    ("", False),
    ("customers.csv  (row 1)", False),
    ("  1021, <name>, <phone>, <email>", False),
]

SCHEMA = [
    ("schema only", False),
    ("  customer_id : int   unique", False),
    ("  amount      : int   0..5,000,000   missing 3%", False),
    ("  last_order  : date  2023-01 .. 2024-06", False),
    ("", False),
    ("  example row (made up):  1, 4200000, 2024-03-05", False),
]


def draw(state):
    fig, ax = canvas()

    if state == "raw":
        title(ax, "Raw paste  —  cannot be undone")
        rows_src, accent, fill = RAW, ORANGE, ORANGE_FILL
    elif state == "masked":
        title(ax, "Masked  —  shape kept, secrets removed")
        rows_src, accent, fill = MASKED, PRIMARY, PRIMARY_FILL
    else:
        title(ax, "Schema and synthetic rows  —  make this the default")
        rows_src, accent, fill = SCHEMA, PRIMARY, PRIMARY_FILL

    for i, (_, risky) in enumerate(rows_src):
        if risky:
            y = Y_TOP - i * DY
            band(ax, BAND_X, y - 3.1, BAND_W, 6.2, fill, accent)

    rows = []
    for text, risky in rows_src:
        if state == "raw":
            color = ORANGE if risky else INK
        else:
            color = INK if text.strip() else INK
        rows.append((text, color, "bold"))
    lines(ax, rows, x=X, y_top=Y_TOP, dy=DY, size=13.5)

    for i, (_, risky) in enumerate(rows_src):
        if risky:
            ax.text(BAND_X - 2.5, Y_TOP - i * DY, "!", ha="center", va="center",
                    fontsize=17, color=ORANGE, fontfamily="DejaVu Sans",
                    fontweight="bold", zorder=5)

    if state == "raw":
        note(ax, X, 19.0, "key, password, host, name, phone, email",
             color=ORANGE, size=16)
        note(ax, X, 12.5, "sent once  =  treat the key as leaked, rotate it",
             color=MUTED, size=15, weight="normal")
    elif state == "masked":
        note(ax, X, 19.0, "structure is enough to explain the problem",
             color=PRIMARY, size=16)
        note(ax, X, 12.5, "use when you must show the real shape of a log",
             color=MUTED, size=15, weight="normal")
    else:
        note(ax, X, 19.0, "columns, types, size, quality  ->  what AI needs",
             color=PRIMARY, size=16)
        note(ax, X, 12.5, "safer and more useful than 10 real rows",
             color=MUTED, size=15, weight="normal")

    ax.add_patch(Rectangle((2.0, 5.0), 96.0, 79.0, facecolor="none",
                           edgecolor=FAINT, linewidth=2.0, zorder=0))
    save(fig, OUT, state)


for s in ("raw", "masked", "schema"):
    draw(s)
