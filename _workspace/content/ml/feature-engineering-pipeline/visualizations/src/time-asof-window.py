#!/usr/bin/env python3
"""time-asof-window — as-of 누적 집계 창.

난점: 고객 이력 피처(누적 거래수·평균)를 만들 때, 예측 시점 '이후'의 거래를
     포함하면 미래 정보 리크가 된다. as-of join 은 예측 시점 이전(과거) 거래만
     누적한다.
표현: 고객 A 의 거래 7건을 타임라인에 놓고, 예측 시점 수직선이 누적 창을 닫는다.
     포함된 거래는 채운 사각형(PRIMARY), 제외는 외곽선(FAINT). running count/mean 표시.
출처: as-of / point-in-time aggregation (feature-engineering-pipeline 레슨).
자산 텍스트는 한국어 기본(tools/viz/DESIGN.md §3-1) — 영어 원문은 L(ko, en)에 보존.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import textframe as tf  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parents[6] / "tools" / "viz"))
from fonts import L  # noqa: E402

VIZ_ID = "time-asof-window"
OUT = Path(__file__).resolve().parent.parent / "frames" / VIZ_ID

TXN_T = [8, 16, 26, 38, 50, 64, 80]
AMT = [20, 40, 30, 50, 10, 60, 25]
PRED = {"t1": 30, "t2": 58, "t3": 88}
RAIL_Y = 46.0


def X(t):
    return 14.0 + t * 0.68  # 0..100 -> 14..82


def sq(ax, cx, cy, face, edge, w=2.4, lw=2.4, z=4):
    h = w * 1.777
    ax.add_patch(Rectangle((cx - w / 2, cy - h / 2), w, h, facecolor=face,
                           edgecolor=edge, linewidth=lw, zorder=z,
                           joinstyle="miter"))


def render(state):
    pred = PRED[state]
    fig, ax = tf.canvas()
    tf.title(ax, L("as-of 창: prediction_time 이전 거래만 누적합니다",
                   "As-of window: cumulate only transactions before prediction_time"))

    included = [i for i, t in enumerate(TXN_T) if t < pred]
    cnt = len(included)
    mean = sum(AMT[i] for i in included) / cnt if cnt else 0.0

    xp = X(pred)
    # shaded past window
    ax.add_patch(Rectangle((X(0) - 3, RAIL_Y - 14), xp - (X(0) - 3), 28,
                           facecolor=tf.PRIMARY_FILL, edgecolor="none", zorder=0))
    # rail
    ax.plot([X(0) - 3, X(100)], [RAIL_Y, RAIL_Y], color=tf.MUTED, lw=1.6, zorder=1)
    # prediction line
    ax.plot([xp, xp], [RAIL_Y - 18, RAIL_Y + 20], color=tf.PRIMARY, lw=3.0, zorder=3)
    # prediction_time 라벨 — 예측선이 오른쪽 통계 박스(x>=66, y>=68) 아래로 오면
    # 기본 위치가 박스와 겹치므로 선 오른쪽 아래로 옮긴다(좌표만 조정).
    if xp > 60:
        tf.note(ax, xp + 1.5, RAIL_Y + 17, "prediction_time", size=13.5,
                color=tf.PRIMARY, ha="left")
    else:
        tf.note(ax, xp, RAIL_Y + 23, "prediction_time", size=13.5, color=tf.PRIMARY,
                ha="center")

    tf.note(ax, X(0) - 3, RAIL_Y + 17, L("포함되는 창(과거)", "included window (past)"),
            size=12, color=tf.PRIMARY)

    for i, t in enumerate(TXN_T):
        cx = X(t)
        inc = i in included
        if inc:
            sq(ax, cx, RAIL_Y, tf.PRIMARY_FILL, tf.PRIMARY)
        else:
            sq(ax, cx, RAIL_Y, tf.CANVAS, tf.FAINT)
        amt_col = tf.PRIMARY if inc else tf.MUTED
        tf.note(ax, cx, RAIL_Y - 8, str(AMT[i]), size=11.5, color=amt_col, ha="center")
        tf.note(ax, cx, RAIL_Y + 8, f"A{i + 1}", size=10.5,
                color=tf.PRIMARY if inc else tf.FAINT, ha="center")

    # running stats box
    bx, by, bw, bh = 66, 68, 30, 16
    tf.band(ax, bx, by, bw, bh, tf.CANVAS, tf.INK, lw=2.4)
    tf.note(ax, bx + bw / 2, by + bh - 3.5, f"prediction_time = {pred}", size=12.5,
            color=tf.INK, ha="center")
    tf.note(ax, bx + bw / 2, by + bh - 8.2, f"count = {cnt}", size=13.5,
            color=tf.PRIMARY, ha="center")
    tf.note(ax, bx + bw / 2, by + bh - 12.6, f"mean = {mean:.1f}", size=13.5,
            color=tf.PRIMARY, ha="center")

    if state == "t3":
        tf.note(ax, 50, 8.0,
                L("창 안의 미래 거래 = 0  (as-of는 앞을 보지 않습니다)",
                  "future transactions in window = 0  (as-of never looks ahead)"),
                size=13, color=tf.PRIMARY, ha="center")
    else:
        tf.note(ax, 50, 8.0,
                L("외곽선만 있는 사각형은 미래 거래 -> 제외됩니다",
                  "outlined squares are future transactions -> excluded"),
                size=12.5, color=tf.MUTED, ha="center")

    tf.save(fig, OUT, state)


if __name__ == "__main__":
    for s in PRED:
        render(s)
