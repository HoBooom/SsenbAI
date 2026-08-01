#!/usr/bin/env python3
"""outer-inner-cv (V11-23) — inner search를 품은 outer CV.

난점: inner validation과 outer validation의 역할이 헷갈린다. inner는 parameter를
      고르고 outer는 선택 절차 전체를 평가한다.
표현: outer 4fold(각 train 블록 + val 블록) 스트립. fold-expanded는 outer fold 1의
      train을 inner 3fold(train/val)로 펼친다.
출처: scikit-learn nested cross-validation example. assignment 고정.
자산 텍스트는 한국어 기본(DESIGN §3-1) — 영어 원문은 L(ko, en) 두 번째 인자로 보존.

실행: /Users/hobongs/Desktop/SsenbAI/tools/viz/.venv/bin/python outer-inner-cv.py
"""
from pathlib import Path

from matplotlib.patches import Rectangle

from tableframe import (FAINT, INK, MUTED, ORANGE, ORANGE_FILL, PRIMARY,
                        PRIMARY_FILL, SANS, L, canvas, note, save, table, title)

OUT = Path(__file__).resolve().parent.parent / "frames" / "outer-inner-cv"

# 4 outer fold: val 블록이 있는 칸 인덱스(0..3), 나머지는 train
OUTER_VAL = [3, 2, 1, 0]


def cell(ax, x, y, w, h, face, edge, text, tcol, fs=11, lw=2.0):
    ax.add_patch(Rectangle((x, y), w, h, facecolor=face, edgecolor=edge,
                           linewidth=lw, zorder=3, joinstyle="miter"))
    if text:
        ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs,
                color=tcol, fontfamily=SANS, fontweight="bold", zorder=4)


def render(state):
    expanded = state == "fold-expanded"
    fig, ax = canvas()
    title(ax, L("nested CV: inner가 parameter를 고르고 outer가 그 선택을 평가합니다",
                "nested CV: inner search picks params, outer evaluates the choice"),
          y=93.0, size=16)

    strip_x0 = 22.0
    strip_w = 56.0
    cw = strip_w / 4.0
    row_h = 5.2 if expanded else 6.2
    row_gap = 1.8 if expanded else 2.4
    top = 82.0
    for f in range(4):
        y = top - f * (row_h + row_gap)
        highlight = expanded and f == 0
        note(ax, strip_x0 - 3.0, y + row_h / 2, f"outer {f + 1}",
             color=PRIMARY if highlight else INK, size=11.5, ha="right")
        for c in range(4):
            x = strip_x0 + c * cw
            if c == OUTER_VAL[f]:
                cell(ax, x, y, cw, row_h, ORANGE_FILL, ORANGE, "val", ORANGE,
                     fs=10.5, lw=2.4)
            else:
                dim = expanded and f != 0
                face = FAINT if dim else PRIMARY_FILL
                edge = FAINT if dim else PRIMARY
                cell(ax, x, y, cw, row_h, face, edge,
                     "train" if not dim else "", MUTED if dim else PRIMARY,
                     fs=10.5, lw=1.8)

    if not expanded:
        note(ax, 50, 47.0,
             L("각 outer train 안에 inner 3-fold 탐색이 접혀 들어 있습니다",
               "each outer-train holds an inner 3-fold search (folded inside)"),
             color=MUTED, size=13, ha="center")
        header = [L("행 역할", "row role"), L("parameter를 고름?", "picks params?"),
                  L("평가함?", "evaluates?")]
        rows = [
            ["outer train", L("예 (inner 경유)", "yes (via inner)"), L("아니오", "no")],
            ["outer val", L("절대 아님", "never"), L("예 (절차 전체)", "yes (procedure)")],
            ["inner train", L("예 (fit)", "yes (fit)"), L("아니오", "no")],
            ["inner val", L("예 (순위)", "yes (rank)"), L("아니오", "no")],
        ]
        style = {(1, 1): (ORANGE_FILL, ORANGE, ORANGE, "bold")}
        table(ax, 26.0, 40.0, header, rows, col_w=[18, 16, 16], row_h=5.0,
              fs=11.5, cell_style=style, label=L("행 역할", "row roles"))
    else:
        note(ax, 50, 54.0, L("outer fold 1의 train을 inner 3-fold 탐색으로 펼쳤습니다",
                             "outer fold 1 train expanded into inner 3-fold search"),
             color=PRIMARY, size=13, ha="center")
        # inner 3fold(왼쪽)
        in_x0 = 14.0
        in_w = 34.0
        in_cell = in_w / 3.0
        inner_val = [2, 1, 0]
        in_top = 46.0
        in_rh = 5.0
        for f in range(3):
            y = in_top - f * (in_rh + 1.6)
            note(ax, in_x0 - 2.5, y + in_rh / 2, f"inner {f + 1}", color=INK,
                 size=10.5, ha="right")
            for c in range(3):
                x = in_x0 + c * in_cell
                if c == inner_val[f]:
                    cell(ax, x, y, in_cell, in_rh, PRIMARY_FILL, PRIMARY,
                         L("inner val", "in val"), PRIMARY, fs=9.5, lw=2.0)
                else:
                    cell(ax, x, y, in_cell, in_rh, "#ffffff", INK,
                         L("inner train", "in train"),
                         INK, fs=9.5, lw=1.8)
        # 역할 표(오른쪽)
        header = [L("행 역할", "row role"), L("고름?", "picks?"), L("평가?", "evals?")]
        rows = [
            ["outer train", L("예", "yes"), L("아니오", "no")],
            ["outer val", L("절대 아님", "never"), L("예", "yes")],
            ["inner train", L("예", "yes"), L("아니오", "no")],
            ["inner val", L("예", "yes"), L("아니오", "no")],
        ]
        style = {(1, 1): (ORANGE_FILL, ORANGE, ORANGE, "bold")}
        table(ax, 54.0, 44.0, header, rows, col_w=[18, 13, 13], row_h=5.0,
              fs=11, cell_style=style, label=L("행 역할", "row roles"))

    note(ax, 50, 4.0,
         L("outer validation 행은 parameter를 고르는 데 절대 쓰이지 않습니다",
           "outer validation rows are never used to pick parameters"),
         color=INK, size=13, ha="center")
    save(fig, OUT, state)


for name in ("nested-overview", "fold-expanded"):
    render(name)
