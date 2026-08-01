#!/usr/bin/env python3
"""reliability-bins-support (V11-29) — reliability bin과 support.

난점: reliability curve 한 점이 어떤 표본에서 만들어지는지, 작은 bin은 관측률
      변동이 크고 비어 있을 수 있다는 점이 잘 안 보인다.
표현: prob 축 0..1 위에 bin 경계를 긋고 bar 높이=count, bin별 observed rate를
      PRIMARY 사각 마커로 표시. equal-width vs equal-frequency를 전환한다.
출처: scikit-learn calibration curve documentation. 경계 포함·동률 규칙 고정.
결정론: count·mean score·event rate 하드코딩, 합 100. RNG 없음.
자산 텍스트는 한국어 기본(DESIGN §3-1) — 영어 원문은 L(ko, en) 두 번째 인자로 보존.

실행: /Users/hobongs/Desktop/SsenbAI/tools/viz/.venv/bin/python reliability-bins-support.py
"""
from pathlib import Path

from tableframe import (CANVAS, FAINT, INK, MONO, MUTED, ORANGE, PRIMARY,
                        PRIMARY_FILL, SANS, L, Rectangle, canvas, note, save,
                        table, title)

OUT = Path(__file__).resolve().parent.parent / "frames" / "reliability-bins-support"

# 각 상태: bin (lower, upper, count, mean_score, event_rate)
STATES = {
    "equal-width": dict(
        title=L("등폭 bin: 폭 0.2 고정 · 양 끝 bin은 거의 비어 있습니다",
                "equal-width: fixed 0.2 bins, extremes nearly empty"),
        bins=[
            (0.00, 0.20, 2, 0.14, 0.50),
            (0.20, 0.40, 30, 0.31, 0.30),
            (0.40, 0.60, 44, 0.50, 0.52),
            (0.60, 0.80, 22, 0.69, 0.68),
            (0.80, 1.00, 2, 0.88, 1.00),
        ],
    ),
    "equal-frequency": dict(
        title=L("등빈도 bin: bin마다 약 20건 · 폭은 서로 다릅니다",
                "equal-frequency: ~20 per bin, unequal widths"),
        bins=[
            (0.00, 0.28, 20, 0.21, 0.25),
            (0.28, 0.40, 20, 0.34, 0.35),
            (0.40, 0.52, 20, 0.46, 0.50),
            (0.52, 0.66, 20, 0.59, 0.60),
            (0.66, 1.00, 20, 0.79, 0.80),
        ],
    ),
}

PX0, PX1 = 10.0, 50.0    # prob 축 0..1
BY0, BY1 = 22.0, 66.0    # bar 영역 (count 0..MAXCOUNT)
MAXCOUNT = 50


def PX(v):
    return PX0 + v * (PX1 - PX0)


def render(state, cfg):
    fig, ax = canvas()
    title(ax, cfg["title"], y=93.0, size=17)
    note(ax, 50, 85.5,
         L("막대 = 건수(왼쪽 축) · 사각 표식 = 관측률(오른쪽 축, 0..1)",
           "bar = count (left) ; square = observed rate (right, 0..1)"),
         color=MUTED, size=12.5, ha="center")

    bins = cfg["bins"]

    # 축
    ax.plot([PX0, PX0], [BY0, BY1], color=INK, lw=2.0, zorder=3)
    ax.plot([PX0, PX1], [BY0, BY0], color=INK, lw=2.0, zorder=3)
    for t in [0.0, 0.5, 1.0]:
        ax.text(PX(t), BY0 - 3.0, "%.1f" % t, ha="center", va="center",
                fontsize=11.5, color=INK, fontfamily=MONO, zorder=3)
    note(ax, (PX0 + PX1) / 2, BY0 - 6.5, L("예측 확률", "predicted probability"), color=MUTED,
         size=12, ha="center")
    ax.text(PX0 - 3.4, (BY0 + BY1) / 2, L("건수", "count"), ha="center", va="center",
            fontsize=12, color=MUTED, fontfamily=SANS, rotation=90, zorder=3)

    # bin 경계 세로선 (FAINT)
    for (lo, hi, c, ms, er) in bins:
        for edge in (lo, hi):
            ax.plot([PX(edge), PX(edge)], [BY0, BY1], color=FAINT, lw=1.4,
                    zorder=1)

    # bar + observed rate 마커
    for (lo, hi, c, ms, er) in bins:
        h = (BY1 - BY0) * c / MAXCOUNT
        small = c <= 5
        face = ORANGE_FILL_local(small)
        edge = ORANGE if small else MUTED
        ax.add_patch(Rectangle((PX(lo) + 0.4, BY0), PX(hi) - PX(lo) - 0.8, h,
                               facecolor=face, edgecolor=edge, linewidth=2.2,
                               zorder=2, joinstyle="miter"))
        cx = (PX(lo) + PX(hi)) / 2
        ax.text(cx, BY0 + h + 2.2, "n=%d" % c, ha="center", va="center",
                fontsize=11, color=ORANGE if small else INK,
                fontfamily=MONO, fontweight="bold", zorder=4)
        # observed rate 마커 (오른쪽 0..1 스케일에 매핑)
        ry = BY0 + (BY1 - BY0) * er
        ax.scatter([cx], [ry], marker="s", s=80, facecolor=PRIMARY_FILL,
                   edgecolor=PRIMARY, linewidths=2.2, zorder=5)

    # 우측 rate 축 눈금
    for t in [0.0, 0.5, 1.0]:
        ry = BY0 + (BY1 - BY0) * t
        ax.text(PX1 + 2.6, ry, "%.1f" % t, ha="center", va="center",
                fontsize=11, color=PRIMARY, fontfamily=MONO, zorder=3)
    ax.text(PX1 + 6.5, (BY0 + BY1) / 2, L("관측률", "obs rate"), ha="center", va="center",
            fontsize=12, color=PRIMARY, fontfamily=SANS, rotation=90,
            zorder=3)

    # 표
    header = ["bin", "lo", "up", "n", L("평균", "mean"), L("관측률", "rate")]
    rows = []
    style = {}
    for i, (lo, hi, c, ms, er) in enumerate(bins):
        rows.append(["b%d" % (i + 1), "%.2f" % lo, "%.2f" % hi, str(c),
                     "%.2f" % ms, "%.2f" % er])
        if c <= 5:
            for cc in range(6):
                style[(i, cc)] = (ORANGE_FILL_local(True), ORANGE, ORANGE, "bold")
    table(ax, 61.0, 74.0, header, rows, col_w=[6, 6.5, 6.5, 5, 7, 7], row_h=6.0,
          fs=11, cell_style=style,
          label=L("표본 수가 적은 bin(n<=5)은 주황", "small support (n<=5) in orange"))

    note(ax, 50, 5.0,
         L("bin을 어떻게 나누느냐가 신뢰도 곡선의 모양을 바꿉니다 · 적은 표본을 주의하십시오",
           "bin scheme changes the reliability shape; watch small support"),
         color=INK, size=14, ha="center")
    save(fig, OUT, state)


def ORANGE_FILL_local(small):
    return "#fce4cf" if small else CANVAS


for name, cfg in STATES.items():
    render(name, cfg)
