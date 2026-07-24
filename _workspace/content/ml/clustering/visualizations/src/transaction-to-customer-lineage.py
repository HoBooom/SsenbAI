#!/usr/bin/env python3
"""transaction-to-customer-lineage — 12.6 거래행 -> 고객 RFM 계보 DAG.

난점: 학습자는 원본 거래 파일에서 "제외 규칙 4개의 건수를 더하면 곧 삭제된 행 수"라고
      오해한다. 실제로는 한 행이 여러 규칙(취소이면서 수량<=0 등)에 동시에 걸려
      중복 계상되므로, 네 건수의 합은 참 삭제량이 아니다.
표현: 두 엑셀 시트 -> 스키마 점검 -> 4개 배제 플래그 노드(취소 접두 C / 수량<=0 /
      단가<=0 / 고객ID 결측) -> 유효행 -> 인보이스 -> 고객 RFM 으로 좌->우 흐르는 DAG.
      상태마다 한 플래그 노드만 PRIMARY로 강조하고 해당 고정 건수를 보인다.
출처: https://archive.ics.uci.edu/dataset/502/online+retail+ii
"""
import sys
from pathlib import Path

SRC = "/Users/hobongs/Desktop/SsenbAI/_workspace/content/ml/clustering/visualizations/src"
if SRC not in sys.path:
    sys.path.insert(0, SRC)
import clusterviz as cv  # noqa: E402

OUT = Path(SRC).parent / "frames" / "transaction-to-customer-lineage"

# 결정론 고정 건수 (Online Retail II)
RAW = "1,067,371"
VALID = "805,549"
INVOICES = "36,969"
CUSTOMERS = "5,878"

# 4개 배제 플래그: (state, label, count)
FLAGS = [
    ("cancel", "invoice prefix = C", "19,494"),
    ("quantity", "Quantity <= 0", "22,950"),
    ("price", "Price <= 0", "6,207"),
    ("id-missing", "Customer ID missing", "243,007"),
]

NOTE = ("adding the four exclusion counts double-counts overlapping rows "
        "-> not the true removed count")


def render(state):
    fig, ax = cv.canvas()
    cv.title(ax, "Transaction rows to customer RFM: lineage and exclusions", y=94)

    # --- main pipeline row (center) ---
    ymid = 56.0
    hh = 12.0
    # two excel sheets
    cv.box(ax, 3, ymid + 3, 12, 8, "sheet 2009-2010", face=cv.CANVAS, edge=cv.INK,
           fs=9.5, lw=2.2)
    cv.box(ax, 3, ymid - 8, 12, 8, "sheet 2010-2011", face=cv.CANVAS, edge=cv.INK,
           fs=9.5, lw=2.2)
    cv.note(ax, 9, ymid + 15, "raw " + RAW + " rows", color=cv.MUTED, size=11,
            ha="center", family=cv.MONO)

    # schema check
    cv.box(ax, 20, ymid - 1, 13, hh, "schema\ncheck", face=cv.CANVAS, edge=cv.INK,
           fs=11, lw=2.4)
    # valid line
    cv.box(ax, 40, ymid - 1, 15, hh, "valid rows\n" + VALID, face=cv.CANVAS,
           edge=cv.INK, fs=10.5, lw=2.4)
    cv.note(ax, 47.5, ymid + 14, "positive, identified", color=cv.MUTED, size=10,
            ha="center", family=cv.MONO)
    # invoices
    cv.box(ax, 62, ymid - 1, 15, hh, "invoices\n" + INVOICES, face=cv.CANVAS,
           edge=cv.INK, fs=10.5, lw=2.4)
    # customers RFM
    cv.box(ax, 84, ymid - 1, 14, hh, "customers\nRFM\n" + CUSTOMERS,
           face=cv.PRIMARY_FILL, edge=cv.PRIMARY, tcol=cv.PRIMARY, fs=10, lw=2.6)

    # main horizontal arrows
    cv.arrow(ax, (15, ymid + 5), (20, ymid + 5), color=cv.INK, lw=2.4, ms=13)
    cv.arrow(ax, (33, ymid + 5), (40, ymid + 5), color=cv.INK, lw=2.6, ms=14)
    cv.arrow(ax, (55, ymid + 5), (62, ymid + 5), color=cv.INK, lw=2.6, ms=14)
    cv.arrow(ax, (77, ymid + 5), (84, ymid + 5), color=cv.INK, lw=2.6, ms=14)

    # --- exclusion flag nodes (bottom row) ---
    fy = 14.0
    fh = 12.0
    fw = 20.0
    fx = [5, 28, 51, 74]
    schema_bottom = (26.5, ymid - 1)
    for (st, label, count), x in zip([f for f in FLAGS], fx):
        active = (st == state)
        face = cv.PRIMARY_FILL if active else cv.CANVAS
        edge = cv.PRIMARY if active else cv.FAINT
        tcol = cv.PRIMARY if active else cv.MUTED
        lw = 3.0 if active else 2.0
        cv.box(ax, x, fy, fw, fh, label, face=face, edge=edge, tcol=tcol,
               fs=10, lw=lw)
        cv.note(ax, x + fw / 2, fy - 3.2, "excluded: " + count,
                color=(cv.PRIMARY if active else cv.MUTED), size=10.5,
                ha="center", family=cv.MONO)
        acol = cv.PRIMARY if active else cv.FAINT
        cv.arrow(ax, schema_bottom, (x + fw / 2, fy + fh),
                 color=acol, lw=(2.6 if active else 1.6), ms=(13 if active else 10))

    cv.note(ax, 50, 6.0, NOTE, color=cv.ORANGE, size=12, ha="center", family=cv.MONO)
    cv.note(ax, 50, 2.2, "source: UCI Online Retail II (dataset 502)",
            color=cv.MUTED, size=9.5, ha="center", family=cv.MONO)

    cv.save(fig, OUT, state)


for st in ("cancel", "quantity", "price", "id-missing"):
    render(st)
