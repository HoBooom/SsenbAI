#!/usr/bin/env python3
"""quantity-axis-cards — 수량 축 위의 8건, 그리고 각 점이 감춘 사건 (섹션 outliers).

난점: 수량 하나만 보면 -240과 -96은 그냥 "튀는 값"이다. 같은 행의 송장 번호·가격·고객
      결측을 함께 봐야 취소인지 재고 조정인지 갈린다 — 삭제 버튼이 아니라 원인 확인이 먼저다.
표현: -240..48 수량 축에 실제 8행을 찍고, 상태마다 해당 점의 원본 문맥 카드를 연다
      (programming-data-track §6 "DataFrame 결과" 격자 계보).

상태: axis(전체) / cancellation(C 송장 2건) / inventory(고객 결측·0원 2건).

측정 근거: 7.2 실측 — Q1 -33.0, Q3 12.0, IQR 45.0, bounds -100.5 ~ 79.5, IQR 후보는 -240 한 건.
실행: tools/viz/.venv/bin/python quantity-axis-cards.py
"""
from pathlib import Path

from tableframe import (CANVAS, FAINT, INK, MONO, MUTED, ORANGE, ORANGE_FILL,
                        PRIMARY, PRIMARY_FILL, SANS, Rectangle, arrow, box,
                        canvas, note, save, title)

OUT = Path(__file__).resolve().parent.parent / "frames" / "quantity-axis-cards"

# (Quantity, Invoice, StockCode, Price, Customer ID)
ROWS = [
    (12, "489434", "85048", "6.95", "13085"),
    (12, "489434", "79323P", "6.75", "13085"),
    (12, "489434", "79323W", "6.75", "13085"),
    (48, "489434", "22041", "2.10", "13085"),
    (-12, "C489449", "22087", "2.95", "16321"),
    (-6, "C489449", "85206A", "1.65", "16321"),
    (-96, "489464", "21733", "0.00", "<NA>"),
    (-240, "489463", "71477", "0.00", "<NA>"),
]

AXY = 68.0                      # 축 y
VMIN, VMAX = -268.0, 100.0
XL, XR = 9.0, 93.0
LOW, HIGH = -100.5, 79.5        # IQR bounds (실측)

STATE_ROWS = {
    "axis": [],
    "cancellation": [4, 5],
    "inventory": [6, 7],
}
HEAD = {
    "axis": "eight real lines on one Quantity axis",
    "cancellation": "same two points, now with the invoice attached",
    "inventory": "same two points, now with price and customer attached",
}
FOOT = {
    "axis": "IQR bounds  -100.5 ~ 79.5   ->   only  -240  is flagged",
    "cancellation": "C prefix  ->  cancellation event, not a wrong number",
    "inventory": "price 0.00 and no Customer ID  ->  inventory review, ask the source system",
}


def px(v):
    return XL + (v - VMIN) / (VMAX - VMIN) * (XR - XL)


def draw(state):
    fig, ax = canvas()
    title(ax, HEAD[state])
    hot = STATE_ROWS[state]

    # IQR 경계 밖 영역(옅은 띠)
    ax.add_patch(Rectangle((px(VMIN), AXY - 4.0), px(LOW) - px(VMIN), 8.0,
                           facecolor="#f5f6f8", edgecolor="none", zorder=0))
    ax.add_patch(Rectangle((px(HIGH), AXY - 4.0), px(VMAX) - px(HIGH), 8.0,
                           facecolor="#f5f6f8", edgecolor="none", zorder=0))
    for b in (LOW, HIGH):
        ax.plot([px(b), px(b)], [AXY - 4.0, AXY + 4.0], color=FAINT,
                linewidth=2.2, zorder=1)
        ax.text(px(b), AXY + 6.0, f"{b:g}", ha="center", va="center",
                fontsize=12, color=MUTED, fontfamily=MONO, zorder=4)

    # 축
    ax.plot([XL, XR], [AXY, AXY], color=INK, linewidth=2.6, zorder=2)
    for tick in (-240, -180, -120, -60, 0, 60):
        ax.plot([px(tick), px(tick)], [AXY - 1.4, AXY], color=INK,
                linewidth=1.8, zorder=2)
        ax.text(px(tick), AXY - 4.2, str(tick), ha="center", va="center",
                fontsize=12.5, color=INK, fontfamily=MONO, zorder=4)
    note(ax, XL, AXY + 8.0, "Quantity", color=MUTED, size=13, ha="left", family=MONO)

    # 점(같은 값 겹침은 위로 쌓음)
    stack = {}
    for i, (q, inv, code, price, cust) in enumerate(ROWS):
        n = stack.get(q, 0)
        stack[q] = n + 1
        x, y = px(q), AXY + 2.6 + n * 3.2
        on = i in hot
        ax.add_patch(Rectangle((x - 1.1, y - 1.1), 2.2, 2.2,
                               facecolor=ORANGE_FILL if on else (PRIMARY_FILL if not hot else CANVAS),
                               edgecolor=ORANGE if on else (PRIMARY if not hot else FAINT),
                               linewidth=2.8 if on else 2.0, zorder=4, joinstyle="miter"))

    # 문맥 표 — 8행을 항상 그리고, 상태가 지목한 행만 진하게
    heads = ["Quantity", "Invoice", "StockCode", "Price", "Customer ID"]
    colx = [22.0, 36.0, 51.0, 65.0, 79.0]
    ty = 50.0
    ax.add_patch(Rectangle((14.0, 12.6), 76.0, 41.0,
                           facecolor=CANVAS, edgecolor=INK if not hot else ORANGE,
                           linewidth=2.2 if not hot else 2.8, zorder=2,
                           joinstyle="miter"))
    for hx, h in zip(colx, heads):
        ax.text(hx, ty, h, ha="center", va="center", fontsize=12.5,
                color=MUTED, fontfamily=MONO, fontweight="bold", zorder=5)
    for r, (q, inv, code, price, cust) in enumerate(ROWS):
        on = r in hot
        y = ty - 6.6 - r * 4.2
        if on:
            ax.add_patch(Rectangle((15.0, y - 2.1), 74.0, 4.2,
                                   facecolor=ORANGE_FILL, edgecolor=ORANGE,
                                   linewidth=2.0, zorder=3, joinstyle="miter"))
        col = INK if (on or not hot) else FAINT
        for hx, v in zip(colx, [str(q), inv, code, price, cust]):
            ax.text(hx, y, v, ha="center", va="center", fontsize=12.5,
                    color=col, fontfamily=MONO,
                    fontweight="bold" if on else "normal", zorder=5)

    if hot:
        arrow(ax, (px(ROWS[hot[0]][0]), AXY - 6.0), (30.0, ty - 6.6 - hot[0] * 4.2 + 2.4),
              color=ORANGE, lw=2.4)

    note(ax, 50.0, 6.5, FOOT[state], color=INK, size=14.5, ha="center", family=MONO)
    save(fig, OUT, state)


for s in ("axis", "cancellation", "inventory"):
    draw(s)
