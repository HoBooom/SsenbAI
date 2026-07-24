#!/usr/bin/env python3
"""schema-column-order-shuffle — 컬럼 순서를 바꿔도 이름 기반이면 같은 벡터.

난점: 학습자는 DataFrame의 컬럼 순서가 모델 입력에 영향을 준다고 착각한다. 이름 기반
      reindex를 쓰면 순서가 뒤섞여도 같은 벡터·같은 예측이 나오지만, 위치 기반 배열은
      순서가 바뀌면 age<->hours가 뒤바뀌어 잘못된 벡터가 된다.
표현: 같은 한 행을 여러 컬럼 순서로 제시하고, 이름 기반 경로는 항상 canonical 벡터 V로
      수렴(PRIMARY)시킨다. order-3에서 위치 기반 경로(ORANGE)가 뒤섞인 벡터를 만든다.
출처: feature-engineering-pipeline 레슨(컬럼 순서 불변/reindex) 저작 지침.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from tableframe import (  # noqa: E402
    canvas, title, note, table, arrow, save,
    INK, PRIMARY, PRIMARY_FILL, ORANGE, ORANGE_FILL, MUTED, CANVAS,
)

VIZ_ID = "schema-column-order-shuffle"
OUT = Path(__file__).parent.parent / "frames" / VIZ_ID

ORDERS = {
    "order-1": ["age", "hours", "job"],
    "order-2": ["job", "hours", "age"],
    "order-3": ["hours", "job", "age"],
}
VALUE = {"age": "31", "hours": "40", "job": "admin"}


def input_table(ax, cols):
    header = list(cols)
    row = [[VALUE[c] for c in cols]]
    table(ax, 30, 80, header, row, col_w=[13, 13, 13], row_h=5.6, fs=13,
          label="input row (names above values)", label_color=INK)


def canonical(ax):
    header = ["age", "hours", "job"]
    row = [["31", "40", "1"]]
    style = {(0, 0): (PRIMARY_FILL, PRIMARY, PRIMARY, "bold"),
             (0, 1): (PRIMARY_FILL, PRIMARY, PRIMARY, "bold"),
             (0, 2): (PRIMARY_FILL, PRIMARY, PRIMARY, "bold")}
    table(ax, 8, 46, header, row, col_w=[12, 12, 12], row_h=5.6, fs=13,
          cell_style=style, header_fill=PRIMARY_FILL,
          label="vector V (name-based reindex)", label_color=PRIMARY)
    note(ax, 8, 25, "pred = 0", color=PRIMARY, size=16)


def render(state):
    cols = ORDERS[state]
    fig, ax = canvas()
    title(ax, "Column order shuffle: names, not positions")
    input_table(ax, cols)

    arrow(ax, (36, 66), (24, 54), color=INK, lw=2.6)
    if state != "order-1":
        note(ax, 40, 60, "reindex by name", color=MUTED, size=13)
    canonical(ax)

    if state == "order-3":
        # positional array path (bug) mixes age<->hours
        header = ["age", "hours", "job"]
        # positional fill from [hours=40, job=admin, age=31]
        row = [["40", "admin", "31"]]
        style = {(0, 0): (ORANGE_FILL, ORANGE, INK, "bold"),
                 (0, 1): (ORANGE_FILL, ORANGE, INK, "bold"),
                 (0, 2): (ORANGE_FILL, ORANGE, INK, "bold")}
        arrow(ax, (60, 66), (72, 54), color=ORANGE, lw=2.6)
        note(ax, 60, 62, "positional array (bug)", color=ORANGE, size=13)
        table(ax, 60, 46, header, row, col_w=[12, 12, 12], row_h=5.6, fs=13,
              cell_style=style, label="wrong vector Vx (slots swapped)",
              label_color=ORANGE)
        note(ax, 60, 25, "pred = 1  (WRONG)", color=ORANGE, size=16)
        note(ax, 8, 10,
             "name-based -> same V, pred=0; positional -> age<->hours swapped",
             color=INK, size=14)
    else:
        note(ax, 8, 10,
             "different column order, same name-based vector V -> pred=0",
             color=PRIMARY, size=14)

    save(fig, OUT, state)


if __name__ == "__main__":
    for s in ["order-1", "order-2", "order-3"]:
        render(s)
