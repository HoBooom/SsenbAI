#!/usr/bin/env python3
"""same-recall-different-support (V11-8) — 같은 recall, 다른 표본 크기.

난점: recall 0.8이라는 point estimate만 보면 그 뒤의 support(표본 크기)에 따라
      불확실성이 크게 다르다는 사실을 놓친다.
표현: 0..1 수평 축에 recall=0.80 marker를 고정하고, 표본 크기에 따른 두꺼운
      interval bar를 두 상태로 비교한다. small(support 10)은 넓고, large
      (support 1000)은 좁다. interval은 approx (illustrative)로 표기.
출처: scikit-learn metric reporting. interval은 예시용 근사값.
자산 텍스트는 한국어 기본(DESIGN §3-1) — 영어 원문은 L(ko, en) 두 번째 인자로 보존.

실행: /Users/hobongs/Desktop/SsenbAI/tools/viz/.venv/bin/python same-recall-different-support.py
"""
from pathlib import Path

from tableframe import (INK, MONO, MUTED, PRIMARY, PRIMARY_FILL, SANS, L,
                        Rectangle, canvas, note, save, table, title)

OUT = Path(__file__).resolve().parent.parent / "frames" / "same-recall-different-support"

# 고정 값: recall point estimate = 0.80
DATA = {
    "small": dict(tp=8, fn=2, support=10, low=0.49, high=0.94),
    "large": dict(tp=800, fn=200, support=1000, low=0.775, high=0.825),
}

AX_X0, AX_X1 = 14.0, 88.0   # value 0..1 -> x
AX_Y = 54.0
RECALL = 0.80


def xv(v):
    return AX_X0 + v * (AX_X1 - AX_X0)


def render(state):
    fig, ax = canvas()
    d = DATA[state]
    title(ax, L("같은 재현율 0.80, 다른 표본 수(support)",
                "Same recall 0.80, different support"), y=93.0, size=18)
    note(ax, 50, 85.5, L("점 추정값 고정: 재현율 = 0.80   (구간은 예시용 근사값)",
                          "point estimate fixed: recall = 0.80   (interval: approx, illustrative)"),
         color=MUTED, size=13, ha="center")

    # 축 선 + 눈금
    ax.plot([AX_X0, AX_X1], [AX_Y, AX_Y], color=INK, lw=2.4, zorder=2,
            solid_capstyle="butt")
    for v in (0.0, 0.2, 0.4, 0.6, 0.8, 1.0):
        ax.plot([xv(v), xv(v)], [AX_Y - 1.4, AX_Y + 1.4], color=INK, lw=1.6, zorder=2)
        ax.text(xv(v), AX_Y - 4.6, f"{v:.1f}", ha="center", va="center",
                fontsize=12, color=MUTED, fontfamily=MONO, zorder=3)
    ax.text(xv(0.5), AX_Y - 9.5, L("재현율", "recall"), ha="center", va="center", fontsize=13,
            color=INK, fontfamily=SANS, fontweight="bold", zorder=3)

    # interval bar (두꺼운 각진 띠)
    x_lo, x_hi = xv(d["low"]), xv(d["high"])
    ax.add_patch(Rectangle((x_lo, AX_Y - 2.6), x_hi - x_lo, 5.2,
                           facecolor=PRIMARY_FILL, edgecolor=PRIMARY, linewidth=2.8,
                           zorder=3, joinstyle="miter"))
    # interval 끝 표시
    for xx in (x_lo, x_hi):
        ax.plot([xx, xx], [AX_Y - 4.0, AX_Y + 4.0], color=PRIMARY, lw=2.6, zorder=4)
    # point estimate marker
    ax.plot([xv(RECALL)], [AX_Y], marker="s", markersize=13, color=PRIMARY,
            markeredgecolor=INK, markeredgewidth=1.4, zorder=6)
    ax.text(xv(RECALL), AX_Y + 8.5, L("재현율 = 0.80", "recall = 0.80"), ha="center",
            va="center",
            fontsize=13, color=PRIMARY, fontfamily=SANS, fontweight="bold",
            zorder=6)

    width = d["high"] - d["low"]
    label = L("넓음", "wide") if state == "small" else L("좁음", "narrow")
    ax.text((x_lo + x_hi) / 2, AX_Y - 2.6 - 4.6,
            L("구간 폭 ~ %.2f (%s)", "interval width ~ %.2f (%s)") % (width, label),
            ha="center", va="center",
            fontsize=12.5, color=INK, fontfamily=SANS, fontweight="bold",
            zorder=6)

    # 접근성 표
    header = [L("사례", "case"), "TP", "FN", "support", L("구간 하한", "int.low"),
              L("구간 상한", "int.high")]
    rows = [[L("표본 10", "small") if state == "small" else L("표본 1000", "large"),
             str(d["tp"]), str(d["fn"]), str(d["support"]),
             f"{d['low']:.3f}", f"{d['high']:.3f}"]]
    style = {(0, c): (PRIMARY_FILL, PRIMARY, PRIMARY, "bold") for c in range(6)}
    table(ax, 16.0, 30.0, header, rows, col_w=[12, 10, 10, 14, 14, 14], row_h=6.0,
          fs=12.5, cell_style=style,
          label=L("TP / FN / support / 구간 (근사)", "TP / FN / support / interval (approx)"))

    note(ax, 50, 8.0,
         L("표본이 적으면 구간이 넓고, 표본이 많으면 구간이 좁아집니다.",
           "Small support -> wide interval; large support -> narrow interval."),
         color=INK, size=13, ha="center")
    save(fig, OUT, state)


for name in ("small", "large"):
    render(name)
