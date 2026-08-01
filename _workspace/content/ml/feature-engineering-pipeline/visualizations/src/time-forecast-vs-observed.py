#!/usr/bin/env python3
"""time-forecast-vs-observed — 예보 스냅샷 vs 사후 관측.

난점: 내일 09:00 을 예측할 때, 모델 입력에는 '예측 시점 이전에 발행된 예보
     스냅샷'만 넣을 수 있다. API 에서 나중에 받은 '실제 관측값'은 사건 이후에
     측정되므로 입력에 넣으면 리크다 — 사후 분석용으로만 쓴다.
표현: 위 레일=모델 입력(issued_at <= cutoff), 아래 레일=사후 관측(나중에 도착).
     forecast 상태는 입력 예보만 PRIMARY. observed 상태는 최신 관측값이 입력 레일로
     들어가려다 ORANGE X 로 차단되고 'post-hoc analysis only' 박스로 이동.
출처: forecast issued_at vs measured-after-the-fact leakage (feature-engineering-pipeline 레슨).
자산 텍스트는 한국어 기본(tools/viz/DESIGN.md §3-1) — 영어 원문은 L(ko, en)에 보존.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import textframe as tf  # noqa: E402
from matplotlib.patches import FancyArrowPatch, Rectangle  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parents[6] / "tools" / "viz"))
from fonts import L  # noqa: E402

VIZ_ID = "time-forecast-vs-observed"
OUT = Path(__file__).resolve().parent.parent / "frames" / VIZ_ID

CUTOFF = 55
TARGET = 66  # next-day 09:00 event time
FCST = [8, 22, 36, 50]           # issued_at (all before cutoff)
OBS = [70, 84]                   # observed weather, measured after the event
IN_Y = 60.0
OBS_Y = 26.0


def X(t):
    return 16.0 + t * 0.66  # 0..100 -> 16..82


def sq(ax, cx, cy, face, edge, w=2.6, lw=2.4, z=4):
    h = w * 1.777
    ax.add_patch(Rectangle((cx - w / 2, cy - h / 2), w, h, facecolor=face,
                           edgecolor=edge, linewidth=lw, zorder=z,
                           joinstyle="miter"))


def xmark(ax, cx, cy, color, s=3.0, lw=3.4):
    h = s * 1.777
    ax.plot([cx - s, cx + s], [cy - h, cy + h], color=color, lw=lw, zorder=7)
    ax.plot([cx - s, cx + s], [cy + h, cy - h], color=color, lw=lw, zorder=7)


def render(state):
    fig, ax = tf.canvas()
    tf.title(ax, L("예보 스냅샷은 모델 입력이 되고, 관측 날씨는 너무 늦게 도착합니다",
                   "Forecast snapshots feed the model; observed weather arrives too late"))

    xc = X(CUTOFF)
    # cutoff line
    ax.plot([xc, xc], [OBS_Y - 12, IN_Y + 14], color=tf.PRIMARY, lw=3.0, zorder=3)
    tf.note(ax, xc, IN_Y + 17.5, L("예측 시점", "prediction cutoff"), size=12.5,
            color=tf.PRIMARY, ha="center")
    # target event marker
    ax.plot([X(TARGET), X(TARGET)], [OBS_Y - 6, IN_Y + 8], color=tf.MUTED, lw=1.6,
            linestyle=(0, (4, 3)), zorder=2)
    tf.note(ax, X(TARGET), IN_Y + 11, L("타깃: D+1 09:00", "target: D+1 09:00"),
            size=11.5, color=tf.MUTED, ha="center")

    # rails
    ax.plot([X(0), X(100)], [IN_Y, IN_Y], color=tf.MUTED, lw=1.6, zorder=1)
    ax.plot([X(0), X(100)], [OBS_Y, OBS_Y], color=tf.MUTED, lw=1.6, zorder=1)
    tf.note(ax, X(0) - 2, IN_Y + 6, L("모델 입력 레일 (issued_at <= 예측 시점)",
                                      "model input rail (issued_at <= cutoff)"),
            size=12, color=tf.INK)
    tf.note(ax, X(0) - 2, OBS_Y - 8, L("관측 날씨 레일 (사건 이후에 측정)",
                                       "observed weather rail (measured after the event)"),
            size=12, color=tf.MUTED)

    # forecast snapshots on input rail
    for i, t in enumerate(FCST):
        sq(ax, X(t), IN_Y, tf.PRIMARY_FILL, tf.PRIMARY)
        tf.note(ax, X(t), IN_Y - 6.5, f"fcst{i + 1}", size=10.5, color=tf.PRIMARY, ha="center")

    # observed points on lower rail
    for i, t in enumerate(OBS):
        last = (i == len(OBS) - 1)
        if state == "observed" and last:
            sq(ax, X(t), OBS_Y, tf.ORANGE_FILL, tf.ORANGE)
            tf.note(ax, X(t), OBS_Y - 6.5, L("obs (최신)", "obs (latest)"), size=10.5,
                    color=tf.ORANGE, ha="center")
        else:
            sq(ax, X(t), OBS_Y, tf.CANVAS, tf.FAINT)
            tf.note(ax, X(t), OBS_Y - 6.5, f"obs{i + 1}", size=10.5, color=tf.MUTED, ha="center")

    if state == "forecast":
        tf.note(ax, 50, 8.0,
                L("예측 시점 이전에 발행된 예보 스냅샷만 모델 입력으로 들어갑니다",
                  "only forecast snapshots issued before the cutoff enter the model input"),
                size=13, color=tf.PRIMARY, ha="center")
    else:  # observed
        # latest observed tries to jump up to the input rail -> blocked
        src = (X(OBS[-1]), OBS_Y + 5.5)
        dst = (xc + 3, IN_Y - 5)
        ax.add_patch(FancyArrowPatch(src, dst, arrowstyle="-|>", mutation_scale=16,
                                     linewidth=2.6, color=tf.ORANGE, zorder=5,
                                     linestyle=(0, (4, 3)), shrinkA=2, shrinkB=6))
        xmark(ax, (src[0] + dst[0]) / 2, (src[1] + dst[1]) / 2, tf.ORANGE)
        # post-hoc box
        bx, by, bw, bh = 62, 76, 34, 12
        ax.add_patch(Rectangle((bx, by), bw, bh, facecolor=tf.ORANGE_FILL,
                               edgecolor=tf.ORANGE, linewidth=2.4, zorder=4,
                               joinstyle="miter"))
        tf.note(ax, bx + bw / 2, by + bh - 4.2, L("사후 분석 전용", "post-hoc analysis only"),
                size=12.5, color=tf.ORANGE, ha="center")
        tf.note(ax, bx + bw / 2, by + 3.6, L("최신 관측값", "latest observed value"),
                size=11, color=tf.ORANGE, ha="center")
        tf.note(ax, 50, 8.0,
                L("관측값은 사건 이후에 측정됩니다 -> 모델 입력에서 차단",
                  "observed value is measured after the event -> blocked from model input"),
                size=13, color=tf.ORANGE, ha="center")

    tf.save(fig, OUT, state)


if __name__ == "__main__":
    for s in ["forecast", "observed"]:
        render(s)
