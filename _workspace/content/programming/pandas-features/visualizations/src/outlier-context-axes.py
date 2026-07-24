#!/usr/bin/env python3
"""outlier-context-axes — 축을 하나씩 더하면 이상치가 사건 유형으로 갈라진다 (섹션 outliers).

난점: 수량 축 하나에서는 음수 4건이 전부 똑같은 "극단값"으로 보인다. 가격 축과 고객 식별
      여부를 더해야 sale / cancellation / inventory_review 세 사건으로 분리된다는 것.
표현: 축을 1개 -> 2개 -> 3개로 늘려 가는 산점도(programming-data-track §6 "분포·품질 신호").
      3D 좌표 대신 2D 산점 + 표식 구분으로 그린다(기하 은유 금지, 읽기 쉬움 우선).

상태: quantity-only / plus-price / plus-identity (축 추가 3단계).

측정 근거: 7.2 실측 event_type 분리 — sale 4행(84), cancellation 2행(-18), inventory_review 2행(-336).
실행: tools/viz/.venv/bin/python outlier-context-axes.py
"""
from pathlib import Path

from tableframe import (CANVAS, FAINT, INK, MONO, MUTED, ORANGE, ORANGE_FILL,
                        PRIMARY, PRIMARY_FILL, SANS, Rectangle, canvas, note,
                        save, title)

OUT = Path(__file__).resolve().parent.parent / "frames" / "outlier-context-axes"

# (Quantity, Price, identified, event)
PTS = [
    (12, 6.95, True, "sale"),
    (12, 6.75, True, "sale"),
    (12, 6.75, True, "sale"),
    (48, 2.10, True, "sale"),
    (-12, 2.95, True, "cancellation"),
    (-6, 1.65, True, "cancellation"),
    (-96, 0.00, False, "inventory_review"),
    (-240, 0.00, False, "inventory_review"),
]
COLOR = {"sale": PRIMARY, "cancellation": ORANGE, "inventory_review": INK}
FILL = {"sale": PRIMARY_FILL, "cancellation": ORANGE_FILL, "inventory_review": "#e6e8ec"}

PX0, PX1 = 16.0, 88.0
PY0, PY1 = 22.0, 66.0
QMIN, QMAX = -268.0, 80.0
PMIN, PMAX = -0.9, 7.9

HEAD = {
    "quantity-only": "one axis: Quantity",
    "plus-price": "two axes: Quantity x Price",
    "plus-identity": "three signals: Quantity x Price x customer known",
}
FOOT = {
    "quantity-only": "four negative lines, all of them look like the same extreme",
    "plus-price": "the two zero-price lines separate from the cancellations",
    "plus-identity": "sale 4  |  cancellation 2  |  inventory_review 2   ->  three events, not one error",
}


def qx(q):
    return PX0 + (q - QMIN) / (QMAX - QMIN) * (PX1 - PX0)


def py(p):
    return PY0 + (p - PMIN) / (PMAX - PMIN) * (PY1 - PY0)


def draw(state):
    fig, ax = canvas()
    title(ax, HEAD[state])
    flat = state == "quantity-only"
    colored = state == "plus-identity"

    # x축
    ax.plot([PX0, PX1], [PY0, PY0], color=INK, linewidth=2.6, zorder=3)
    for t in (-240, -180, -120, -60, 0, 60):
        ax.plot([qx(t), qx(t)], [PY0 - 1.3, PY0], color=INK, linewidth=1.8, zorder=3)
        ax.text(qx(t), PY0 - 4.0, str(t), ha="center", va="center", fontsize=12.5,
                color=INK, fontfamily=MONO, zorder=4)
    note(ax, PX1, PY0 - 8.5, "Quantity", color=MUTED, size=13, ha="right", family=MONO)

    # y축 (2번째 상태부터)
    yaxis_on = not flat
    ax.plot([PX0, PX0], [PY0, PY1], color=INK if yaxis_on else FAINT,
            linewidth=2.6 if yaxis_on else 1.4, zorder=3)
    if yaxis_on:
        for t in (0, 2, 4, 6):
            ax.plot([PX0 - 1.1, PX0], [py(t), py(t)], color=INK, linewidth=1.8, zorder=3)
            ax.text(PX0 - 3.0, py(t), f"{t:.2f}", ha="right", va="center",
                    fontsize=12.5, color=INK, fontfamily=MONO, zorder=4)
        note(ax, PX0 - 3.0, PY1 + 4.5, "Price", color=MUTED, size=13, ha="left", family=MONO)

    # 점
    for q, price, ident, ev in PTS:
        x = qx(q)
        y = PY0 + 3.0 if flat else py(price)
        col = COLOR[ev] if colored else PRIMARY
        fil = FILL[ev] if colored else PRIMARY_FILL
        if colored and not ident:
            # 고객 미식별 = 속을 비운 각진 표식
            fil = CANVAS
        ax.add_patch(Rectangle((x - 1.3, y - 1.3), 2.6, 2.6, facecolor=fil,
                               edgecolor=col, linewidth=2.8, zorder=5,
                               joinstyle="miter"))

    if colored:
        keys = [("sale", "customer known"), ("cancellation", "customer known"),
                ("inventory_review", "customer <NA>")]
        for i, (ev, sub) in enumerate(keys):
            ly = 15.0 - i * 4.6
            ax.add_patch(Rectangle((44.0, ly - 1.2), 2.4, 2.4,
                                   facecolor=CANVAS if ev == "inventory_review" else FILL[ev],
                                   edgecolor=COLOR[ev], linewidth=2.6, zorder=5,
                                   joinstyle="miter"))
            ax.text(48.5, ly, f"{ev:<18}{sub}", ha="left", va="center",
                    fontsize=13, color=INK, fontfamily=MONO, zorder=5)

    note(ax, 50.0, 78.0 if colored else 12.0, FOOT[state], color=INK, size=14.5,
         ha="center", family=MONO)
    save(fig, OUT, state)


for s in ("quantity-only", "plus-price", "plus-identity"):
    draw(s)
