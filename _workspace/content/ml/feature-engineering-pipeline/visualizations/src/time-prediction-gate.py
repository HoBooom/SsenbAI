#!/usr/bin/env python3
"""time-prediction-gate — 예측 시점 게이트 시각화.

난점: 학습자는 "이벤트가 과거에 일어났으면 그 값을 써도 된다"고 착각한다.
     실제로는 데이터가 사용 가능해진 시각(available_time)이 예측 시각보다
     늦으면(우측) 쓸 수 없다 — 리크 방지의 핵심.
표현: 6개 레코드를 (event, available) 쌍으로 놓고, 예측 시점 수직선(PRIMARY)
     기준으로 available_time <= prediction_time 인 레코드만 통과(PRIMARY).
     event 는 과거지만 available 이 우측인 함정 레코드는 ORANGE X 로 차단.
출처: point-in-time correctness / feature availability (feature-engineering-pipeline 레슨).
자산 텍스트는 한국어 기본(tools/viz/DESIGN.md §3-1) — 영어 원문은 L(ko, en)에 보존.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import textframe as tf  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parents[6] / "tools" / "viz"))
from fonts import L  # noqa: E402

VIZ_ID = "time-prediction-gate"
OUT = Path(__file__).resolve().parent.parent / "frames" / VIZ_ID

# (event_time, available_time) on a 0..100 time scale — fixed values
RECORDS = [
    (8, 14),
    (18, 22),
    (30, 52),   # trap: event in the past but available is far to the right
    (42, 48),
    (60, 66),
    (78, 84),
]
PRED = {"cutoff-early": 25, "cutoff-mid": 50, "cutoff-late": 88}

ROW_TOP = 68.0
ROW_STEP = 8.3


def X(t):
    return 15.0 + t * 0.66  # 0..100 -> 15..81


def sq(ax, cx, cy, face, edge, w=1.7, lw=2.2, z=4):
    h = w * 1.777
    ax.add_patch(Rectangle((cx - w / 2, cy - h / 2), w, h, facecolor=face,
                           edgecolor=edge, linewidth=lw, zorder=z,
                           joinstyle="miter"))


def xmark(ax, cx, cy, color, s=2.2, lw=3.0):
    h = s * 1.777
    ax.plot([cx - s, cx + s], [cy - h, cy + h], color=color, lw=lw, zorder=6,
            solid_capstyle="round")
    ax.plot([cx - s, cx + s], [cy + h, cy - h], color=color, lw=lw, zorder=6,
            solid_capstyle="round")


def render(state):
    pred = PRED[state]
    fig, ax = tf.canvas()
    tf.title(ax, L("시간 게이트: available_time <= prediction_time 인 레코드만 남깁니다",
                   "Time gate: keep a record only if available_time <= prediction_time"))

    # legend
    sq(ax, 18, 84, tf.CANVAS, tf.INK, w=1.6, lw=2.0)
    tf.note(ax, 20.5, 84, "event_time", size=12.5, color=tf.MUTED)
    sq(ax, 42, 84, tf.INK, tf.INK, w=1.6, lw=2.0)
    tf.note(ax, 44.5, 84, L("available_time (사용 가능)", "available_time (usable)"),
            size=12.5, color=tf.MUTED)

    # prediction vertical line
    xp = X(pred)
    ax.plot([xp, xp], [ROW_TOP - 5 * ROW_STEP - 5, ROW_TOP + 5.5], color=tf.PRIMARY,
            lw=3.0, zorder=3)
    tf.note(ax, xp, ROW_TOP + 8.5, "prediction_time", size=13.5, color=tf.PRIMARY,
            ha="center")

    n_pass = 0
    for i, (ev, av) in enumerate(RECORDS):
        cy = ROW_TOP - i * ROW_STEP
        passed = av <= pred
        trap = (not passed) and (ev <= pred)  # looks past, but available is future
        if passed:
            col, ecol, lab, lcol = tf.PRIMARY, tf.PRIMARY, "PASS", tf.PRIMARY
            n_pass += 1
        elif trap:
            col, ecol, lab, lcol = tf.ORANGE, tf.ORANGE, L("차단", "BLOCK"), tf.ORANGE
        else:
            col, ecol, lab, lcol = tf.FAINT, tf.FAINT, L("차단", "BLOCK"), tf.MUTED

        # guide rail
        ax.plot([X(0), X(100)], [cy, cy], color=tf.FAINT, lw=1.0, zorder=1)
        # connecting latency segment event -> available
        ax.plot([X(ev), X(av)], [cy, cy], color=ecol, lw=2.4, zorder=2)
        # event marker (open) + available marker (filled)
        sq(ax, X(ev), cy, tf.CANVAS, ecol)
        sq(ax, X(av), cy, col if passed or trap else tf.CANVAS, ecol)
        if trap:
            xmark(ax, X(av), cy, tf.ORANGE)
        # row label + verdict
        tf.note(ax, X(0) - 3.5, cy, f"r{i + 1}", size=12.5, color=tf.MUTED, ha="right")
        tf.note(ax, 90.5, cy, lab, size=13, color=lcol, ha="left")

    summary = L("prediction_time = %s   ->   게이트 통과 레코드 %s / %s",
                "prediction_time = %s   ->   %s of %s records pass the gate") % (
        pred, n_pass, len(RECORDS))
    tf.note(ax, 50, 8.5, summary, size=14, color=tf.INK, ha="center")
    if any((av > pred and ev <= pred) for ev, av in RECORDS):
        tf.note(ax, 50, 3.8,
                L("주황: event는 과거지만 데이터가 예측 시점 이후에 도착 -> 그래도 차단(누수 위험)",
                  "orange: event is past but data arrives after cutoff -> still blocked (leak risk)"),
                size=11.5, color=tf.ORANGE, ha="center")

    tf.save(fig, OUT, state)


if __name__ == "__main__":
    for s in PRED:
        render(s)
