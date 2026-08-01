#!/usr/bin/env python3
"""full-vs-asof-aggregate — 집계 종료 시점에 따른 누수 2상태 프레임 (leakage-catalog).

상태: full / as-of.
같은 이름 total_spend 라도 "집계 종료 시점"이 예측 시점을 넘는지에 따라 누수가 갈린다.
12개월(M01..M12) 거래 타임라인 + M03 예측 게이트. 거래액은 하드코딩(결정론).
 - full : 집계 범위 M01..M12 (게이트를 넘어 미래로) — ORANGE, sum=141, LEAK
 - as-of: 집계 범위 M01..M02 (< M03) — PRIMARY, sum=20, safe
자산 텍스트는 한국어 기본(DESIGN §3-1) — 영어 원문은 L(ko, en)의 두 번째 인자로 보존하며
VIZ_LANG=en으로 재실행하면 영어 자산이 나온다.
1280x720, bbox_inches 미사용.
실행: .venv/bin/python full-vs-asof-aggregate.py -> ../frames/full-vs-asof-aggregate/{state}.webp
"""
from pathlib import Path

import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyArrowPatch

sys.path.insert(0, str(Path(__file__).resolve().parents[6] / "tools" / "viz"))
from fonts import L, use_korean_font  # noqa: E402

use_korean_font()
plt.rcParams["axes.unicode_minus"] = False

CANVAS = "#ffffff"
INK = "#37352f"
PRIMARY = "#2a6fdb"; PRIMARY_FILL = "#e3ecfb"
ORANGE = "#e07b16"; ORANGE_FILL = "#f8e8d4"
MUTED = "#787774"; FAINT = "#D3D1CB"

OUT = Path(__file__).resolve().parent.parent / "frames" / "full-vs-asof-aggregate"

# 하드코딩 거래액 (결정론)
AMT = [12, 8, 15, 6, 20, 9, 14, 7, 18, 11, 5, 16]
X0, DX = 1.7, 1.12                 # M01 x, 월 간격
BASE = 2.9                         # 막대 바닥
HS = 0.13                          # 금액->높이 스케일
GATE_X = X0 + 1.5 * DX            # M02와 M03 사이 (예측 게이트, before M03)


def month_x(m):                    # m: 1..12
    return X0 + (m - 1) * DX


def render(state):
    fig, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    fig.patch.set_facecolor(CANVAS)
    ax.set_facecolor(CANVAS)
    ax.set_position([0, 0, 1, 1])

    if state == "full":
        included = set(range(1, 13))            # M01..M12
        acc, acc_fill = ORANGE, ORANGE_FILL
        shade_x0, shade_x1 = month_x(1) - 0.45, month_x(12) + 0.45
        note = L(r"$total\_spend = sum(M01{\ldots}M12) = 141$   $\rightarrow$   누수",
                 r"$total\_spend = sum(M01{\ldots}M12) = 141$   $\rightarrow$   LEAK")
    else:  # as-of
        included = {1, 2}                        # M01..M02
        acc, acc_fill = PRIMARY, PRIMARY_FILL
        shade_x0, shade_x1 = month_x(1) - 0.45, GATE_X
        note = L(r"$total\_spend@asof = sum(M01{\ldots}M02) = 20$   $\rightarrow$   안전",
                 r"$total\_spend@asof = sum(M01{\ldots}M02) = 20$   $\rightarrow$   safe")

    # 집계 범위 음영
    ax.add_patch(Rectangle((shade_x0, BASE - 0.12), shade_x1 - shade_x0, 4.9,
                           facecolor=acc, alpha=0.10, edgecolor=acc,
                           linewidth=2.2, joinstyle="miter", zorder=0))

    # 막대
    for m in range(1, 13):
        cx = month_x(m)
        h = AMT[m - 1] * HS
        if m in included:
            face, edge, lw = acc_fill, acc, 2.6
        else:
            face, edge, lw = FAINT, MUTED, 1.6
        ax.add_patch(Rectangle((cx - 0.34, BASE), 0.68, h, facecolor=face,
                               edgecolor=edge, linewidth=lw, joinstyle="miter", zorder=2))
        ax.text(cx, BASE - 0.30, "M%02d" % m, ha="center", va="top",
                fontsize=12, color=(INK if m in included else MUTED),
                fontweight="bold")

    # 기준선
    ax.plot([month_x(1) - 0.6, month_x(12) + 0.6], [BASE, BASE],
            color=INK, linewidth=2.4, zorder=1)

    # 예측 게이트
    ax.plot([GATE_X, GATE_X], [BASE - 0.15, 6.7], color=INK, linewidth=2.6,
            linestyle=(0, (5, 3)), zorder=3)
    ax.text(GATE_X, 6.95, L("M03에서 예측", "predict @ M03"), ha="center", va="bottom",
            fontsize=15, color=INK, fontweight="bold")
    ax.text(GATE_X - 0.12, 6.55, L("게이트", "gate"), ha="right", va="top",
            fontsize=12, color=MUTED, fontweight="bold")

    # full 상태: 게이트를 넘어 미래를 참조함을 화살표로 표시
    if state == "full":
        ax.add_patch(FancyArrowPatch((GATE_X + 0.15, 6.15), (month_x(12) + 0.2, 6.15),
                                     arrowstyle="-|>", mutation_scale=20,
                                     color=ORANGE, linewidth=2.8, zorder=4))
        ax.text((GATE_X + month_x(12)) / 2 + 0.1, 6.35,
                L("집계가 미래로 넘어갑니다", "aggregation crosses into the future"),
                ha="center", va="bottom",
                fontsize=13, color=ORANGE, fontweight="bold")

    # 제목 + 노트
    ax.text(8.0, 8.35, L("같은 이름  total_spend  --  누수는 집계 종료 시점이 결정합니다",
                         "same name  total_spend  --  leakage depends on aggregation end"),
            ha="center", va="center", fontsize=19, color=INK, fontweight="bold")
    ax.text(8.0, 1.35, note, ha="center", va="center", fontsize=20,
            color=acc, fontweight="bold")

    ax.set_xlim(0, 16)
    ax.set_ylim(0, 9)
    ax.axis("off")

    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / f"{state}.webp", format="webp", dpi=100, facecolor=CANVAS)
    plt.close(fig)
    print(f"rendered {state}.webp")


if __name__ == "__main__":
    for s in ["full", "as-of"]:
        render(s)
