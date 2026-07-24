#!/usr/bin/env python3
"""feature-label-split — 피처 표와 라벨 표를 다른 층에서 만들고 키로만 잇는다 (섹션 label-leakage).

난점: 한 표에서 열만 골라 쓰면 시점이 섞인다. 시간 조건을 첫 단계에 놓고 두 표를 따로 만든 뒤
      예측 단위 키로만 결합해야 역류가 구조적으로 막힌다는 것.
표현: 기준 시점 이전/이후 행이 각각 피처 층·라벨 층으로 접히고, 마지막에 Customer ID로만
      연결되는 층 다이어그램(programming-data-track §6 "파이프라인 구조").

상태: past / future / join.

측정 근거: 7.6 실측 — past 4행(13085), future 4행(C489449 x2 + 고객 결측 2행),
      train 2행: 13085(n_lines_before 4, amount_before 346.2, label 0),
      16321(n_lines_before 0, amount_before 0.0, label 1).
실행: tools/viz/.venv/bin/python feature-label-split.py
"""
from pathlib import Path

from tableframe import (CANVAS, FAINT, INK, MONO, MUTED, ORANGE, ORANGE_FILL,
                        PRIMARY, PRIMARY_FILL, SANS, Rectangle, arrow, box,
                        canvas, note, save, title)

OUT = Path(__file__).resolve().parent.parent / "frames" / "feature-label-split"

HEAD = {
    "past": "before the cutoff  ->  feature layer only",
    "future": "after the cutoff  ->  label layer only",
    "join": "the two layers meet on Customer ID, never on time",
}
FOOT = {
    "past": "4 rows at 07:45  ->  n_lines_before, amount_before",
    "future": "4 rows after 10:00  ->  cancelled_after_10   (2 of them have no Customer ID)",
    "join": "train:  2 customers, 3 feature columns, 1 label   |   no all-day aggregate",
}

RH = 5.4


def rows(ax, x, y_top, items, edge, face, w=30.0, fs=12.5, tcol=INK):
    for i, t in enumerate(items):
        y = y_top - i * RH
        ax.add_patch(Rectangle((x, y), w, RH - 0.6, facecolor=face, edgecolor=edge,
                               linewidth=2.2, zorder=3, joinstyle="miter"))
        ax.text(x + w / 2, y + (RH - 0.6) / 2, t, ha="center", va="center",
                fontsize=fs, color=tcol, fontfamily=MONO, zorder=5)


def draw(state):
    fig, ax = canvas()
    title(ax, HEAD[state])
    lit_past = state in ("past", "join")
    lit_future = state in ("future", "join")

    # events 원본
    note(ax, 6.0, 78.0, "events  (8 rows)", color=MUTED, size=13.5, family=MONO)
    src = [("07:45  489434", True), ("07:45  489434", True),
           ("07:45  489434", True), ("07:45  489434", True),
           ("10:33  C489449", False), ("10:33  C489449", False),
           ("10:52  489464", False), ("10:52  489463", False)]
    for i, (t, before) in enumerate(src):
        on = (before and lit_past and state != "future") or ((not before) and lit_future and state != "past")
        edge = (PRIMARY if before else ORANGE) if on else FAINT
        face = (PRIMARY_FILL if before else ORANGE_FILL) if on else CANVAS
        y = 72.0 - i * RH
        ax.add_patch(Rectangle((6.0, y), 26.0, RH - 0.6, facecolor=face,
                               edgecolor=edge, linewidth=2.2, zorder=3,
                               joinstyle="miter"))
        ax.text(19.0, y + (RH - 0.6) / 2, t, ha="center", va="center", fontsize=12.5,
                color=INK if on else FAINT, fontfamily=MONO, zorder=5)

    # 피처 층
    fx, fy = 50.0, 72.0
    edge_f = PRIMARY if lit_past else FAINT
    note(ax, fx, fy + 6.0, "feature layer   (past)", color=edge_f, size=13.5, family=MONO)
    rows(ax, fx, fy, ["Customer ID  n_lines  amount",
                      "13085          4       346.2",
                      "16321          0         0.0"],
         edge_f, PRIMARY_FILL if lit_past else CANVAS, w=42.0, fs=12,
         tcol=INK if lit_past else FAINT)

    # 라벨 층
    ly = 40.0
    edge_l = ORANGE if lit_future else FAINT
    note(ax, fx, ly + 6.0, "label layer   (future)", color=edge_l, size=13.5, family=MONO)
    rows(ax, fx, ly, ["Customer ID  cancelled_after_10",
                      "13085                 0",
                      "16321                 1"],
         edge_l, ORANGE_FILL if lit_future else CANVAS, w=42.0, fs=12,
         tcol=INK if lit_future else FAINT)

    if state == "past":
        arrow(ax, (33.0, 66.0), (48.0, 66.0), color=PRIMARY, lw=2.8)
    elif state == "future":
        arrow(ax, (33.0, 45.0), (48.0, 45.0), color=ORANGE, lw=2.8)
    else:
        arrow(ax, (33.0, 66.0), (48.0, 66.0), color=PRIMARY, lw=2.8)
        arrow(ax, (33.0, 45.0), (48.0, 45.0), color=ORANGE, lw=2.8)
        # 키 결합
        ax.plot([48.0, 48.0], [58.0, 42.0], color=INK, linewidth=2.6, zorder=4)
        note(ax, 46.0, 50.0, "join on\nCustomer ID", color=INK, size=12.5,
             ha="right", family=MONO)
        # 시간 역류 차단
        ax.plot([50.0, 42.0], [26.0, 26.0], color=ORANGE, linewidth=2.6,
                linestyle=(0, (4, 3)), zorder=4)
        ax.plot([36.0, 42.0], [23.0, 29.0], color=ORANGE, linewidth=3.2, zorder=5)
        ax.plot([36.0, 42.0], [29.0, 23.0], color=ORANGE, linewidth=3.2, zorder=5)
        note(ax, 52.0, 26.0, "no time backflow into features", color=ORANGE,
             size=13, family=MONO)

    note(ax, 50.0, 12.0, FOOT[state], color=INK, size=14, ha="center", family=MONO)
    save(fig, OUT, state)


for s in ("past", "future", "join"):
    draw(s)
