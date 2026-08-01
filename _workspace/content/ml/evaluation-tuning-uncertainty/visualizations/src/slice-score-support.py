#!/usr/bin/env python3
"""slice-score-support (V11-37) — slice score와 표본 크기 지도.

난점: slice 평균 metric만 보면 support가 작은 slice의 극단값을 신뢰구간 없이 그대로
      믿게 된다. score·support·interval을 함께 읽어야 한다.
표현: slice별 정사각 marker를 metric 축(0.6..0.95)에 배치. marker 크기 ~ support,
      가로 whisker는 support가 작을수록 넓어진다. guardrail(>=0.70) 세로선 표시.
      slice 값은 교육용 illustrative 고정값(라벨로 명시).
출처: UCI Iranian Churn metadata와 통계적 평가 원칙.
결정론: 아래 metric·support·interval 반폭은 하드코딩. RNG 없음.
자산 텍스트는 한국어 기본(DESIGN §3-1) — 영어 원문은 L(ko, en) 두 번째 인자로 보존.

실행: /Users/hobongs/Desktop/SsenbAI/tools/viz/.venv/bin/python slice-score-support.py
"""
from pathlib import Path

from tableframe import (CANVAS, FAINT, INK, MONO, MUTED, ORANGE, ORANGE_FILL,
                        PRIMARY, PRIMARY_FILL, SANS, L, Rectangle, canvas, note,
                        save, table, title)

OUT = Path(__file__).resolve().parent.parent / "frames" / "slice-score-support"

SLICES = ["urban", "rural", "new_customer", "high_value", "low_activity"]
SUPPORT = [900, 400, 120, 300, 80]
# support -> interval 반폭(작을수록 넓다), 교육용 고정값
HALF = {900: 0.02, 400: 0.03, 300: 0.035, 120: 0.06, 80: 0.07}

METRIC = {
    "forest":   [0.86, 0.81, 0.72, 0.88, 0.69],
    "logistic": [0.78, 0.75, 0.70, 0.80, 0.66],
}
GUARD = 0.70

# metric 축 0.6..0.95 -> 화면 x 20..52 (왼쪽 절반, 오른쪽엔 표)
X0, X1 = 20.0, 52.0
M0, M1 = 0.60, 0.95


def mx(m):
    return X0 + (m - M0) / (M1 - M0) * (X1 - X0)


def render(state):
    fig, ax = canvas()
    metric = METRIC[state]
    title(ax, L("slice별 점수와 표본 수(support)·구간: 후보 %s",
                "slice scores with support and interval: candidate %s") % state,
          y=93.0, size=17)
    note(ax, 50, 86.0,
         L("예시용 사전 등록 slice · 표식 크기 ~ 표본 수, 오차 막대 폭 ~ 1/표본 수",
           "illustrative pre-registered slices; marker size ~ support, whisker ~ 1/support"),
         color=MUTED, size=12, ha="center")

    # metric 축
    axis_y = 20.0
    ax.plot([X0, X1], [axis_y, axis_y], color=INK, lw=2.0, zorder=2)
    for m in [0.60, 0.70, 0.80, 0.90]:
        x = mx(m)
        ax.plot([x, x], [axis_y, axis_y - 1.0], color=INK, lw=1.6, zorder=2)
        ax.text(x, axis_y - 3.2, "%.2f" % m, ha="center", va="center",
                fontsize=10.5, color=MUTED, fontfamily=MONO,
                zorder=3)
    ax.text((X0 + X1) / 2, 13.5, L("주지표", "primary metric"), ha="center",
            va="center", fontsize=11.5, color=MUTED, fontfamily=SANS)

    # guardrail 세로선
    gx = mx(GUARD)
    ax.plot([gx, gx], [axis_y, 78.0], color=ORANGE, lw=2.2, linestyle="--",
            zorder=3)
    ax.text(gx, 80.0, L("가드레일 0.70", "guardrail 0.70"), ha="center",
            va="center", fontsize=11.5, color=ORANGE, fontfamily=SANS,
            fontweight="bold")

    ys = [72.0, 62.0, 52.0, 42.0, 32.0]
    for i, sl in enumerate(SLICES):
        m = metric[i]
        n = SUPPORT[i]
        half = HALF[n]
        y = ys[i]
        cx = mx(m)
        # whisker (interval)
        wx0, wx1 = mx(m - half), mx(m + half)
        ax.plot([wx0, wx1], [y, y], color=MUTED, lw=2.0, zorder=3)
        ax.plot([wx0, wx0], [y - 1.4, y + 1.4], color=MUTED, lw=2.0, zorder=3)
        ax.plot([wx1, wx1], [y - 1.4, y + 1.4], color=MUTED, lw=2.0, zorder=3)
        # marker (정사각, 크기 ~ support)
        side = 1.6 + (n / 900.0) * 4.0
        passed = m >= GUARD
        face = PRIMARY_FILL if passed else ORANGE_FILL
        edge = PRIMARY if passed else ORANGE
        ax.add_patch(Rectangle((cx - side / 2, y - side / 2), side, side,
                               facecolor=face, edgecolor=edge, linewidth=2.4,
                               zorder=5, joinstyle="miter"))
        ax.text(X0 - 2.0, y, sl, ha="right", va="center", fontsize=11,
                color=INK, fontfamily=MONO, zorder=5)
        ax.text(cx, y + side / 2 + 2.0, "n=%d" % n, ha="center", va="center",
                fontsize=10, color=MUTED, fontfamily=MONO, zorder=5)

    # 표
    header = ["slice", "n", L("지표", "metric"), L("구간", "interval"),
              L("판정", "gate")]
    rows = []
    style = {}
    for i, sl in enumerate(SLICES):
        m = metric[i]
        n = SUPPORT[i]
        half = HALF[n]
        gate = L("통과", "pass") if m >= GUARD else L("실패", "FAIL")
        rows.append([sl[:9], str(n), "%.2f" % m,
                     "+/-%.2f" % half, gate])
        if m < GUARD:
            style[(i, 4)] = (ORANGE_FILL, ORANGE, ORANGE, "bold")
        else:
            style[(i, 4)] = (PRIMARY_FILL, PRIMARY, PRIMARY, "bold")
    table(ax, 54.0, 74.0, header, rows, col_w=[13, 6, 9, 9, 7], row_h=6.2,
          fs=10.5, cell_style=style,
          label=L("slice · n · 지표 · 구간 · 판정 기준 0.70",
                  "slice, n, metric, interval, gate>=0.70"))

    note(ax, 50, 5.0,
         L("작은 slice는 넓은 구간과 함께 극단값을 보여줍니다",
           "small slices show extreme values with wide intervals"),
         color=INK, size=14, ha="center")
    save(fig, OUT, state)


for s in ["forest", "logistic"]:
    render(s)
