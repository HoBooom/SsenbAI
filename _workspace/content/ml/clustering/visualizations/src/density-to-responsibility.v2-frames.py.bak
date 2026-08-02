#!/usr/bin/env python3
"""density-to-responsibility — 12.3 GMM 밀도에서 책임(responsibility)까지 계산 영수증.

난점: 학습자는 "가까운 평균 = 그 성분"이라 믿고 혼합가중치·분산의 역할을 건너뛴다.
      책임이 density x weight 를 행 합으로 나눈 정규화 결과임을 손으로 못 따라간다.
표현: 성분0/성분1 두 행, density -> x weight(0.5) -> weighted -> / row_sum ->
      responsibility 다섯 열의 '계산 영수증' 표. 단계 1..4(곱·곱·합·나눗셈)를 번호로
      찍어 선택된 x의 정확한 수치를 채운다. 상태 x1/x2/x3.
출처: https://scikit-learn.org/stable/modules/mixture.html
"""
import sys
from pathlib import Path

import numpy as np

SRC = "/Users/hobongs/Desktop/SsenbAI/_workspace/content/ml/clustering/visualizations/src"
if SRC not in sys.path:
    sys.path.insert(0, SRC)
import clusterviz as cv

OUT = Path("/Users/hobongs/Desktop/SsenbAI/_workspace/content/ml/clustering/visualizations/frames/density-to-responsibility")

MU = np.array([0.0, 4.0])
VAR = np.array([1.44, 1.44])
WT = np.array([0.5, 0.5])


def gauss(x, mu, var):
    return float(np.exp(-0.5 * (x - mu) ** 2 / var) / np.sqrt(2 * np.pi * var))


def render(state):
    x = {"x1": 1, "x2": 2, "x3": 3}[state]

    d0 = gauss(x, MU[0], VAR[0])
    d1 = gauss(x, MU[1], VAR[1])
    w0 = d0 * WT[0]
    w1 = d1 * WT[1]
    rs = w0 + w1
    r0 = w0 / rs
    r1 = w1 / rs

    fig, ax = cv.canvas()
    cv.title(ax, f"from density to responsibility   (x = {x})")

    header = ["density", "x weight(0.5)", "weighted", "/ row_sum", "responsibility"]
    col_w = [15.0, 17.0, 14.0, 14.0, 18.0]
    total_w = sum(col_w)
    x0 = (100 - total_w - 8.0)  # 왼쪽 라벨열 공간 확보
    x0 = 16.0
    y_top = 70.0

    rows = [
        [f"{d0:.3f}", "0.5", f"{w0:.3f}", f"{rs:.3f}", f"{r0:.3f}"],
        [f"{d1:.3f}", "0.5", f"{w1:.3f}", f"{rs:.3f}", f"{r1:.3f}"],
    ]

    # 책임 셀 강조(선택 성분 색)
    cell_style = {
        (0, 4): (cv.PRIMARY_FILL, cv.PRIMARY, cv.PRIMARY, "bold"),
        (1, 4): (cv.ORANGE_FILL, cv.ORANGE, cv.ORANGE, "bold"),
    }
    if state == "x2":
        cell_style[(0, 2)] = (cv.FAINT, cv.INK, cv.INK, "bold")
        cell_style[(1, 2)] = (cv.FAINT, cv.INK, cv.INK, "bold")

    bbox = cv.table(ax, x0, y_top, header, rows, col_w, row_h=8.0, fs=13,
                    cell_style=cell_style)

    # 행 라벨(성분)
    row_h = 8.0
    ax.text(x0 - 2.0, y_top - row_h * 1.5, "component0", ha="right", va="center",
            fontsize=12.5, color=cv.PRIMARY, fontweight="bold", family=cv.MONO)
    ax.text(x0 - 2.0, y_top - row_h * 2.5, "component1", ha="right", va="center",
            fontsize=12.5, color=cv.ORANGE, fontweight="bold", family=cv.MONO)

    # 단계 번호 1..4 (곱·곱·합·나눗셈)
    col_x = [x0 + sum(col_w[:j]) + col_w[j] / 2 for j in range(len(col_w))]
    step_y = y_top + 6.5
    steps = [
        (col_x[2], "1", "mult"),   # weighted (comp0 곱)
        (col_x[2], "2", "mult"),   # weighted (comp1 곱) — 같은 열, 아래 표기
        (col_x[3], "3", "sum"),    # row_sum (합)
        (col_x[4], "4", "divide"),  # responsibility (나눗셈)
    ]
    # 열별 상단 스텝 배지
    badge = [(col_x[2], "1,2  mult"), (col_x[3], "3  sum"), (col_x[4], "4  divide")]
    for bx, label in badge:
        ax.text(bx, step_y, label, ha="center", va="center", fontsize=11.5,
                color=cv.INK, fontweight="bold", family=cv.MONO)
    ax.text(col_x[0], step_y, "given", ha="center", va="center", fontsize=11.5,
            color=cv.MUTED, fontweight="bold", family=cv.MONO)

    # 하단 설명
    if state == "x2":
        cv.note(ax, 16.0, 26.0,
                "x=2: the two weighted values are equal  ->  responsibility 0.500 / 0.500",
                color=cv.INK, size=13.5)
    cv.note(ax, 16.0, 17.0,
            "distance is not the whole story:",
            color=cv.INK, size=13.5)
    cv.note(ax, 16.0, 11.0,
            "variance and mixture weight also shift membership",
            color=cv.MUTED, size=13)

    cv.save(fig, OUT, state)


for st in ("x1", "x2", "x3"):
    render(st)
