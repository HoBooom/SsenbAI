#!/usr/bin/env python3
"""rfm-calculation-receipt — 12.6 한 고객의 R/F/M 계산 영수증.

난점: 학습자는 R/F/M 을 "이미 정해진 세그먼트 이름/가치 순위"로 오해한다. 실제로는
      한 고객의 거래 명세에서 기준일 차이(R), 고유 인보이스 수(F), 금액 합(M)을
      결정론적으로 계산해 얻은 수치일 뿐이며, 아직 군집 이름도 순위도 아니다.
표현: 고객 12347 의 두 실제 거래행 표를 놓고, 상태마다 계산에 쓰는 열을 강조한다.
      recency=기준일-마지막구매(날짜열), frequency=고유 인보이스(인보이스열),
      monetary=수량*단가 합(금액열). 마지막에 R,F,M = 3, 2, 35.10 GBP 결과 박스.
출처: https://archive.ics.uci.edu/dataset/502/online+retail+ii
"""
import sys
from pathlib import Path

SRC = "/Users/hobongs/Desktop/SsenbAI/_workspace/content/ml/clustering/visualizations/src"
if SRC not in sys.path:
    sys.path.insert(0, SRC)
import clusterviz as cv  # noqa: E402

OUT = Path(SRC).parent / "frames" / "rfm-calculation-receipt"

HEADER = ["invoice", "date", "qty", "price", "amount(GBP)"]
ROWS = [
    ["529924", "2010-10-31", "6", "2.95", "17.70"],
    ["581180", "2011-12-07", "12", "1.45", "17.40"],
]
COL_W = [16, 20, 9, 11, 18]  # sum 74
X0 = 13.0
YTOP = 66.0

REF_DATE = "2011-12-10"

# 상태별: 강조 열 index, 계산 라인, 강조 결과 문구
STATE_INFO = {
    "recency": (1, "recency = " + REF_DATE + " - 2011-12-07 = 3 days",
                "R = 3"),
    "frequency": (0, "frequency = unique invoices { 529924, 581180 } = 2",
                  "F = 2"),
    "monetary": (4, "monetary = 6*2.95 + 12*1.45 = 17.70 + 17.40 = 35.10 GBP",
                 "M = 35.10 GBP"),
}


def render(state):
    hl_col, calc_line, focus = STATE_INFO[state]
    fig, ax = cv.canvas()
    cv.title(ax, "RFM receipt for one customer: compute, do not rank", y=94)

    cv.note(ax, X0, 78, "customer_id = 12347", color=cv.INK, size=13,
            ha="left", family=cv.MONO)
    cv.note(ax, X0 + 74, 78, "reference_date = " + REF_DATE, color=cv.INK,
            size=13, ha="right", family=cv.MONO)

    # 강조 열: 두 데이터 행 셀 PRIMARY_FILL
    cell_style = {}
    for r in range(len(ROWS)):
        cell_style[(r, hl_col)] = (cv.PRIMARY_FILL, cv.PRIMARY, cv.PRIMARY, "bold")
    cv.table(ax, X0, YTOP, HEADER, ROWS, COL_W, row_h=6.0, fs=12.5,
             cell_style=cell_style)

    # frequency 주석
    if state == "frequency":
        cv.note(ax, X0, YTOP - 6.0 * (len(ROWS) + 1) - 3.0,
                "same-invoice lines are counted once", color=cv.MUTED,
                size=11, ha="left", family=cv.MONO)

    # 계산 라인
    cv.box(ax, 13, 24, 74, 9, face=cv.CANVAS, edge=cv.PRIMARY, lw=2.6)
    cv.note(ax, 15, 28.5, calc_line, color=cv.PRIMARY, size=12.5, ha="left",
            family=cv.MONO)

    # 결과 박스 (모든 상태에 R,F,M 표시, 현재 지표 강조)
    cv.box(ax, 13, 10, 74, 10, face=cv.CANVAS, edge=cv.INK, lw=2.6)
    parts = ["R,F,M", "=", "3,", "2,", "35.10 GBP"]
    cv.note(ax, 15, 17.5, "result:", color=cv.INK, size=12, ha="left",
            family=cv.MONO)
    cv.note(ax, 30, 17.5, "R, F, M  =  3,  2,  35.10 GBP", color=cv.INK,
            size=14, ha="left", family=cv.MONO)
    cv.note(ax, 30, 12.5, "focus: " + focus, color=cv.ORANGE, size=12,
            ha="left", family=cv.MONO)

    cv.note(ax, 50, 5.5,
            "these are not a cluster name or a value rank",
            color=cv.MUTED, size=12, ha="center", family=cv.MONO)
    cv.note(ax, 50, 2.2, "source: UCI Online Retail II (dataset 502)",
            color=cv.MUTED, size=9, ha="center", family=cv.MONO)

    cv.save(fig, OUT, state)


for st in ("recency", "frequency", "monetary"):
    render(st)
