#!/usr/bin/env python3
"""5.2 shape의 축 분해 — 같은 shape 표기가 데이터 종류에 따라 다른 뜻을 갖는다.

상태 3개: batch(0번 축을 넘기면 다음 이미지) / channel(마지막 축은 같은 픽셀의 RGB) /
tabular(같은 읽기법을 (batch, features) 표에 적용).
프레임 안 한글 금지 · 고정 캔버스 1280x720.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from arrayframe import (CX, FAINT, INK, MUTED, ORANGE, ORANGE_FILL, PRIMARY,
                        PRIMARY_FILL, arrow, canvas, cell, label, outline, save,
                        title)

OUT = Path(__file__).resolve().parents[1] / "frames" / "axis-meaning-states"

S = 9.0            # 2x2 이미지 한 장의 셀 크기
IMG_W = 2 * S
GAP = 16.0         # 이미지 사이 간격
Y_IMG = 52.0       # 이미지 격자 아래쪽 y
X_START = 24.0


def image_block(ax, x0, y0, vals, edge, tcol, face, lw, fs=15):
    for r in range(2):
        for c in range(2):
            cell(ax, x0 + c * S, y0 + (1 - r) * S, vals[r][c],
                 s=S, face=face, edge=edge, tcol=tcol, lw=lw, fs=fs)


IMGS = [
    [["10", "11"], ["12", "13"]],
    [["20", "21"], ["22", "23"]],
    [["30", "31"], ["32", "33"]],
]


def draw_batch(state):
    fig, ax = canvas()
    title(ax, "images.shape == (3, 2, 2, 3)   read as  (batch, row, col, channel)")

    active = 1          # 두 상태 모두 1번 이미지를 기준으로 읽는다.
    for i in range(3):
        x0 = X_START + i * (IMG_W + GAP)
        hot = (i == active)
        image_block(ax, x0, Y_IMG, IMGS[i],
                    edge=PRIMARY if hot else FAINT,
                    tcol=INK if hot else MUTED,
                    face=PRIMARY_FILL if hot else "#ffffff",
                    lw=3.0 if hot else 1.6)
        label(ax, x0 + IMG_W / 2, Y_IMG - 5.5, f"axis 0  ->  {i}",
              color=PRIMARY if hot else MUTED, size=15, mono=True)

    x_end = X_START + 2 * (IMG_W + GAP) + IMG_W
    arrow(ax, X_START - 6, Y_IMG + IMG_W + 8, x_end + 6, Y_IMG + IMG_W + 8,
          color=INK, lw=2.6)
    label(ax, (X_START + x_end) / 2, Y_IMG + IMG_W + 13.5,
          "moving along axis 0 = the next image", color=INK, size=17)

    if state == "batch":
        label(ax, CX, 22.0,
              "images[1] is one whole picture of shape (2, 2, 3)",
              color=PRIMARY, size=17, mono=True)
        label(ax, CX, 13.0,
              "the first number is how many samples, not how big one is",
              color=INK, size=17)
    else:
        # channel 상태: 강조한 1번 이미지의 픽셀 [0, 1]을 아래로 펼친다(가로 화살표가
        # 뒤 이미지들을 가로지르지 않도록 세로 배치).
        px_x = X_START + 1 * (IMG_W + GAP) + S      # 열 1
        px_y = Y_IMG + S                            # 행 0
        outline(ax, px_x, px_y, S, S, color=ORANGE, lw=3.4)
        cx0 = px_x + S / 2 - 1.5 * S
        y_rgb = 28.0
        for k, (nm, v) in enumerate([("R", "0.9"), ("G", "0.4"), ("B", "0.1")]):
            cell(ax, cx0 + k * S, y_rgb, v, s=S, face=ORANGE_FILL,
                 edge=ORANGE, tcol=INK, lw=2.8, fs=15)
            label(ax, cx0 + k * S + S / 2, y_rgb - 5.0, nm,
                  color=ORANGE, size=15, mono=True)
        arrow(ax, px_x + S / 2, Y_IMG - 10.0, px_x + S / 2, y_rgb + S + 2.0,
              color=ORANGE, lw=2.8)
        label(ax, cx0 + 3 * S + 6, y_rgb + S / 2,
              "images[1, 0, 1]  ->  (3,)", ha="left", color=ORANGE, size=16, mono=True)
        label(ax, CX, 15.0,
              "the last axis is one pixel seen in three channels",
              color=ORANGE, size=17, mono=True)
        label(ax, CX, 6.5,
              "same picture, same pixel  --  only the channel index moves",
              color=INK, size=17)
    save(fig, OUT, state)


def draw_tabular():
    fig, ax = canvas()
    title(ax, "the same reading habit on a table:  X.shape == (4, 4)")

    vals = [
        ["39.1", "18.7", "181", "3750"],
        ["39.5", "17.4", "186", "3800"],
        ["40.3", "18.0", "195", "3250"],
        ["36.7", "19.3", "193", "3450"],
    ]
    s = 11.0
    x0 = CX - 2 * s
    y_top = 70.0
    for r in range(4):
        for c in range(4):
            cell(ax, x0 + c * s, y_top - (r + 1) * s, vals[r][c],
                 s=s, face="#ffffff", edge=INK, tcol=INK, lw=2.4, fs=14)

    arrow(ax, x0 - 8, y_top - 1.5, x0 - 8, y_top - 4 * s + 1.5, color=PRIMARY, lw=2.8)
    label(ax, x0 - 12, y_top - 2 * s, "axis 0", ha="right", color=PRIMARY, size=16, mono=True)
    label(ax, x0 - 12, y_top - 2 * s - 6.0, "4 samples", ha="right", color=PRIMARY, size=15)

    arrow(ax, x0 + 1.5, y_top + 5, x0 + 4 * s - 1.5, y_top + 5, color=ORANGE, lw=2.8)
    label(ax, CX, y_top + 10.5, "axis 1  --  4 features", color=ORANGE, size=16, mono=True)

    label(ax, CX, 16.0,
          "(4, 4) here is 4 samples x 4 features, not 4 images",
          color=INK, size=17, mono=True)
    label(ax, CX, 7.0,
          "write the axis names next to the shape or the two 4s will swap",
          color=MUTED, size=16)
    save(fig, OUT, "tabular")


draw_batch("batch")
draw_batch("channel")
draw_tabular()
