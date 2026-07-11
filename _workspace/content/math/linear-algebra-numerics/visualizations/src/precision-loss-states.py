#!/usr/bin/env python3
"""precision-loss-states — 부동소수점 눈금자 2상태 프레임 렌더 (content-schema §6.1).

컴퓨터의 실수는 실수선 전체가 아니라 '간격이 있는 눈금(표현 가능한 값)' 위에만 놓인다.
간격(ULP)은 수의 크기에 비례해 커진다 — 작은 수 근처는 촘촘하고, 큰 수 근처는 성기다.

상태:
  dense-small  : 작은 수 근처(촘촘한 눈금). +1 이 눈금 여러 칸을 건너 정확히 다른 눈금에 안착 → 보존.
  sparse-large : 큰 수(≈10^16) 근처(성긴 눈금, 간격 ≈ 2). +1 이 반 칸(1<간격/2=1... 경계) 안에
                 떨어져 가장 가까운 눈금으로 반올림 → 제자리 → 사라짐(1e16 + 1 == 1e16, float64 실화).

수치 정직성: float64 의 ULP 는 2^52 ≈ 4.5e15 부근에서 1 을 넘고, 1e16 부근에서 간격 ≈ 2 다.
  그래서 1e16 + 1 은 가장 가까운 표현값(=1e16)으로 반올림된다 → 코드 시연과 바이트 일치.

프레임 안에는 한글을 넣지 않는다 — 숫자·기호·영문만(matmul-structure-frames 관례 준수).
렌더 도구: matplotlib (수직선 도식 — math-track.md §5 renderer 허용).
실행: python3 precision-loss-states.py  → ../frames/precision-loss-states/{state}.webp
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyArrowPatch

# SsenbAI math viz 팔레트 (design.md / apple-design-system 정합 — math-track.md §5)
CANVAS = "#ffffff"
INK = "#1d1d1f"
PRIMARY = "#0066cc"
MUTED = "#86868b"

OUT = Path(__file__).resolve().parent.parent / "frames" / "precision-loss-states"

# 공통 수직선 기하 (화면 좌표). 값 → x 좌표 매핑은 상태별로 다르되 눈금 픽셀 간격만 바꾼다.
Y = 3.4          # 수직선 높이
X0, X1 = 1.0, 12.0   # 수직선 좌우 끝(화면 좌표)


def base_axes():
    fig, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    fig.patch.set_facecolor(CANVAS)
    ax.set_facecolor(CANVAS)
    ax.set_xlim(0, 13)
    ax.set_ylim(0, 7)
    ax.axis("off")
    return fig, ax


def draw_line_with_ticks(ax, tick_xs, tick_labels, tick_color=MUTED):
    """수직선 + 표현 가능한 값(눈금)을 그린다. tick_xs=화면 x 좌표들."""
    ax.plot([X0, X1], [Y, Y], color=INK, lw=2.2, zorder=2, solid_capstyle="round")
    # 오른쪽 화살촉(수직선이 계속 이어짐을 암시)
    ax.add_patch(FancyArrowPatch((X1 - 0.02, Y), (X1 + 0.35, Y),
                                 arrowstyle="-|>", mutation_scale=18,
                                 color=INK, lw=2.2, zorder=2))
    for x, lab in zip(tick_xs, tick_labels):
        ax.plot([x, x], [Y - 0.22, Y + 0.22], color=tick_color, lw=2.0, zorder=3)
        if lab is not None:
            ax.text(x, Y - 0.5, lab, ha="center", va="top", fontsize=13.5,
                    color=MUTED, zorder=3)


def value_dot(ax, x, label, color=PRIMARY):
    ax.add_patch(Circle((x, Y), 0.17, facecolor=color, edgecolor=CANVAS,
                        lw=2.0, zorder=5))
    ax.text(x, Y + 0.55, label, ha="center", va="bottom", fontsize=16,
            color=color, fontweight="bold", zorder=5)


def coin_arrow(ax, x_from, x_to, label, color, dashed=False):
    """'+1' 동전이 이동을 시도하는 화살표(수직선 위쪽 호)."""
    style = "dashed" if dashed else "solid"
    ax.add_patch(FancyArrowPatch((x_from, Y + 0.95), (x_to, Y + 0.95),
                                 arrowstyle="-|>", mutation_scale=20,
                                 color=color, lw=2.4, linestyle=style,
                                 connectionstyle="arc3,rad=-0.35", zorder=4))
    ax.text((x_from + x_to) / 2, Y + 2.05, label, ha="center", va="center",
            fontsize=17, color=color, fontweight="bold", zorder=4)


def render(state):
    fig, ax = base_axes()

    if state == "dense-small":
        # 촘촘한 눈금: 화면상 간격 좁게(0.6). 값 3.00 → +1 → 4.00 이 정확히 눈금.
        gap = 0.6
        xs = [X0 + 0.6 + gap * i for i in range(16)]
        # 라벨은 몇 개만(가독성): 0,1,...  실제 값 축은 3 근방을 확대한 느낌
        labels = []
        for i in range(16):
            labels.append(f"{3.0 + 0.25 * (i - 4):.2f}" if i % 2 == 0 else None)
        draw_line_with_ticks(ax, xs, labels)
        x_val = xs[4]        # 3.00
        x_new = xs[8]        # 4.00 (정확히 눈금 위)
        value_dot(ax, x_val, "3.00")
        # 목적지 눈금 강조
        ax.add_patch(Circle((x_new, Y), 0.17, facecolor=PRIMARY, edgecolor=CANVAS,
                            lw=2.0, zorder=5))
        ax.text(x_new, Y + 0.55, "4.00", ha="center", va="bottom", fontsize=16,
                color=PRIMARY, fontweight="bold", zorder=5)
        coin_arrow(ax, x_val, x_new, "coin  + 1", PRIMARY)
        ax.text(6.5, 6.35, "small numbers  ->  fine grid  (gap << 1)",
                ha="center", va="center", fontsize=20, color=INK, fontweight="bold")
        ax.text(6.5, 1.35, "+1  lands exactly on a tick   ->   KEPT",
                ha="center", va="center", fontsize=18, color=PRIMARY, fontweight="bold")

    else:  # sparse-large
        # 성긴 눈금: 화면상 간격 넓게(2.6). 값 = 1e16(눈금), +1 은 반 칸 이내 → 반올림 → 제자리.
        gap = 2.6
        xs = [X0 + 1.0 + gap * i for i in range(4)]
        labels = ["1e16 - 2", "1e16", "1e16 + 2", "1e16 + 4"]
        draw_line_with_ticks(ax, xs, labels)
        x_val = xs[1]                    # 1e16 (눈금 위)
        x_mid = (xs[1] + xs[2]) / 2      # 1e16 + 1 (두 눈금 사이 = 간격의 절반)
        value_dot(ax, x_val, "1e16")
        # +1 이 떨어지는 지점(사이) — 회색 X
        ax.plot([x_mid], [Y], marker="x", markersize=13, markeredgewidth=3,
                color=MUTED, zorder=5)
        ax.text(x_mid, Y - 0.5, "1e16 + 1", ha="center", va="top", fontsize=13.5,
                color=MUTED, zorder=3)
        # 시도 화살표(점선) — 사이로 떨어짐
        coin_arrow(ax, x_val, x_mid, "coin  + 1", MUTED, dashed=True)
        # 반올림 되돌림 화살표 — 제자리로
        ax.add_patch(FancyArrowPatch((x_mid, Y - 0.95), (x_val, Y - 0.95),
                                     arrowstyle="-|>", mutation_scale=18,
                                     color=INK, lw=2.0,
                                     connectionstyle="arc3,rad=-0.35", zorder=4))
        ax.text((x_mid + x_val) / 2, Y - 1.75, "round to nearest tick",
                ha="center", va="center", fontsize=13.5, color=INK, zorder=4)
        ax.text(6.5, 6.35, "large numbers  ->  coarse grid  (gap ~ 2)",
                ha="center", va="center", fontsize=20, color=INK, fontweight="bold")
        ax.text(6.5, 1.05, "+1  falls in the gap   ->   LOST   ( 1e16 + 1  ==  1e16 )",
                ha="center", va="center", fontsize=17, color=INK, fontweight="bold")

    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / f"{state}.webp", format="webp", bbox_inches="tight",
                facecolor=CANVAS, dpi=100)
    plt.close(fig)
    print(f"rendered {state}.webp")


if __name__ == "__main__":
    for s in ["dense-small", "sparse-large"]:
        render(s)
