#!/usr/bin/env python3
"""target-self-label-leak-loop — naive target encoding self-leak cycle.

난점: 학습자는 "카테고리 평균으로 인코딩하면 왜 누수인가"를 직관하기 어렵다.
      한 행의 라벨 y가 그 행이 속한 카테고리 평균에 들어가고, 그 평균이 다시
      같은 행의 feature 로 되돌아오는 자기-누수 고리가 보이지 않는다.
표현: row.y -> category mean -> same row.feature 삼각 고리로 그린다.
      count=1 카테고리(C)는 평균이 곧 그 행의 라벨을 그대로 복사한다(ORANGE).
      count=3 카테고리(A)는 자기 기여가 1/3 로 희석되지만 0 은 아니다(PRIMARY).
출처: feature-engineering-pipeline 레슨 — target encoding leakage.
"""
from pathlib import Path

import tableframe as tf
from matplotlib.patches import FancyArrowPatch

OUT = Path(__file__).resolve().parents[1] / "frames" / "target-self-label-leak-loop"


def dashed(ax, p0, p1, color, lw=2.4, rad=0.0):
    ax.add_patch(FancyArrowPatch(p0, p1, arrowstyle="-|>", mutation_scale=16,
                                 linewidth=lw, color=color, zorder=5, linestyle=(0, (5, 3)),
                                 shrinkA=2, shrinkB=2,
                                 connectionstyle=f"arc3,rad={rad}"))


def draw(state):
    fig, ax = tf.canvas()

    if state == "cat-c":
        tf.title(ax, "Naive target encoding — category C (count = 1)")
        rows = [["r0", "1"]]
        sel = 0
        mean_txt = "cat mean = 1.0"
        y_txt = "row.y = 1"
        feat_txt = "feature = 1.0"
        accent = tf.ORANGE
        fill = tf.ORANGE_FILL
        note1 = "count = 1  ->  feature copies label"
        note2 = "mean(y) = 1 / 1 = 1.0  (pure self-copy)"
    else:
        tf.title(ax, "Naive target encoding — category A (count = 3)")
        rows = [["r0", "1"], ["r1", "1"], ["r2", "0"]]
        sel = 0
        mean_txt = "cat mean = 0.667"
        y_txt = "row.y = 1"
        feat_txt = "feature = 0.667"
        accent = tf.PRIMARY
        fill = tf.PRIMARY_FILL
        note1 = "larger category dilutes but never 0"
        note2 = "mean(y) = (1+1+0) / 3 = 0.667"

    # left: category rows table, selected row = accent
    style = {(sel, 0): (fill, accent, accent, "bold"),
             (sel, 1): (fill, accent, accent, "bold")}
    tf.table(ax, 7, 74, ["row", "y"], rows, [14, 12], row_h=6.4,
             cell_style=style, label="category rows")

    # right: the self-leak triangle
    # nodes (x, y, w, h)
    n_mean = (54, 60, 30, 12)      # top
    n_y = (40, 24, 24, 11)         # bottom-left
    n_feat = (72, 24, 26, 11)      # bottom-right

    tf.box(ax, *n_y, y_txt, face=fill, edge=accent, tcol=accent, fs=15)
    tf.box(ax, *n_mean, mean_txt, face=tf.CANVAS, edge=tf.INK, tcol=tf.INK, fs=15)
    tf.box(ax, *n_feat, feat_txt, face=fill, edge=accent, tcol=accent, fs=15)

    c_y = (n_y[0] + n_y[2] / 2, n_y[1] + n_y[3])
    c_mean_l = (n_mean[0] + 6, n_mean[1])
    c_mean_r = (n_mean[0] + n_mean[2] - 6, n_mean[1])
    c_feat_top = (n_feat[0] + n_feat[2] / 2, n_feat[1] + n_feat[3])
    c_feat_l = (n_feat[0], n_feat[1] + n_feat[3] / 2)
    c_y_r = (n_y[0] + n_y[2], n_y[1] + n_y[3] / 2)

    # row.y -> category mean
    tf.arrow(ax, c_y, c_mean_l, color=accent, lw=3.0)
    tf.note(ax, 40, 47, "contributes y", color=tf.MUTED, size=12, ha="left")
    # category mean -> row.feature
    tf.arrow(ax, c_mean_r, c_feat_top, color=accent, lw=3.0)
    tf.note(ax, 88, 47, "becomes feature", color=tf.MUTED, size=12, ha="right")
    # feature -> row.y : same-row leak closer (bold dashed)
    lw_leak = 4.0 if state == "cat-c" else 3.0
    dashed(ax, c_feat_l, c_y_r, color=accent, lw=lw_leak)
    tf.note(ax, 62, 22, "same row  (LEAK)", color=accent, size=13, ha="center")

    tf.note(ax, 50, 11, note1, color=accent, size=15, ha="center")
    tf.note(ax, 50, 5.5, note2, color=tf.MUTED, size=13, ha="center", family=tf.MONO)

    tf.save(fig, OUT, state)


for s in ["cat-c", "cat-a"]:
    draw(s)
