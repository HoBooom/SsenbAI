#!/usr/bin/env python3
"""secant-to-tangent-states — 시컨트(할선)가 h가 작아질수록 탄젠트(접선)로 수렴하는
고전적 그림을 상태 프레임으로 렌더 (content-schema §6.1).

상태: large-h(h 큼 — 할선이 접선과 눈에 띄게 다름) /
      medium-h(h 중간 — 가까워지는 중) /
      small-h(h 아주 작음 — 할선이 접선에 거의 겹침).

함수 f(x) = x^2, 기준점 x0 = 1. 접선 기울기 f'(1) = 2 (참값, 고정).
각 상태는 유한차분 (f(x0+h) - f(x0)) / h 로 시컨트 기울기를 실제 계산해 그린다.

렌더 도구: matplotlib (단순 플롯 — math-track.md §5 renderer 허용, Manim 미설치).
한글 없음(숫자·기호만).
실행: python3 secant-to-tangent-states.py  → ../frames/secant-to-tangent-states/{state}.webp
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

# SsenbAI math viz 팔레트 (design.md / apple-design-system 정합 — math-track.md §5)
CANVAS = "#ffffff"
INK = "#1d1d1f"
PRIMARY = "#0066cc"
MUTED = "#86868b"

OUT = Path(__file__).resolve().parent.parent / "frames" / "secant-to-tangent-states"

X0 = 1.0


def f(x):
    return x**2


def fprime(x):
    return 2.0 * x


STATES = {
    "large-h": {"h": 1.5},
    "medium-h": {"h": 0.6},
    "small-h": {"h": 0.15},
}


def render(state: str, h: float) -> None:
    x0, y0 = X0, f(X0)
    x1, y1 = X0 + h, f(X0 + h)
    secant_slope = (y1 - y0) / h            # 유한차분 근사 기울기
    tangent_slope = fprime(X0)             # 참 기울기 = 2.0

    xs = np.linspace(-0.4, 3.1, 400)

    fig, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    fig.patch.set_facecolor(CANVAS)
    ax.set_facecolor(CANVAS)

    # 곡선 f(x) = x^2
    ax.plot(xs, f(xs), color=INK, linewidth=2.4, zorder=2)

    # 접선(참값) — 회색 점선, 항상 같은 기준선
    tan = y0 + tangent_slope * (xs - x0)
    ax.plot(xs, tan, color=MUTED, linewidth=1.8, linestyle=(0, (6, 5)), zorder=3)

    # 시컨트(할선) — 블루 실선, 두 점을 지나 화면 끝까지 연장
    sec = y0 + secant_slope * (xs - x0)
    ax.plot(xs, sec, color=PRIMARY, linewidth=2.2, zorder=4)

    # 두 표본점
    ax.plot([x0], [y0], marker="o", markersize=11, color=PRIMARY, zorder=6)
    ax.plot([x1], [y1], marker="o", markersize=11, color=PRIMARY, zorder=6)

    # h 구간 표시(가로 브래킷)
    y_br = -0.55
    ax.annotate("", xy=(x1, y_br), xytext=(x0, y_br),
                arrowprops=dict(arrowstyle="<->", color=INK, lw=1.4), zorder=5)
    ax.text((x0 + x1) / 2, y_br - 0.42, f"h = {h:g}",
            ha="center", va="top", fontsize=15, color=INK)
    for xv in (x0, x1):
        ax.plot([xv, xv], [f(xv), y_br], color=MUTED, linewidth=0.9,
                linestyle=(0, (2, 3)), zorder=1)

    # 점 라벨
    ax.text(x0 - 0.05, y0 + 0.35, r"$(x_0,\ f(x_0))$", ha="right", va="bottom",
            fontsize=13, color=INK)
    ax.text(x1 + 0.06, y1, r"$(x_0+h,\ f(x_0+h))$", ha="left", va="center",
            fontsize=13, color=INK)

    # 기울기 값 패널
    ax.text(0.035, 0.94, f"secant slope = {secant_slope:.3f}", transform=ax.transAxes,
            fontsize=19, color=PRIMARY, fontweight="bold")
    ax.text(0.035, 0.865, f"tangent slope = {tangent_slope:.3f}", transform=ax.transAxes,
            fontsize=16, color=MUTED)
    ax.text(0.035, 0.80, r"$f(x) = x^2,\quad x_0 = 1$", transform=ax.transAxes,
            fontsize=14, color=MUTED)

    ax.set_xlim(-0.4, 3.1)
    ax.set_ylim(-1.2, 9.6)
    ax.set_xlabel("x", fontsize=13, color=INK)
    ax.set_ylabel("f(x)", fontsize=13, color=INK)
    for spine in ["top", "right"]:
        ax.spines[spine].set_visible(False)
    for spine in ["left", "bottom"]:
        ax.spines[spine].set_color(MUTED)
    ax.tick_params(colors=MUTED, labelsize=10)

    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / f"{state}.webp", format="webp", bbox_inches="tight",
                facecolor=CANVAS, dpi=100)
    plt.close(fig)
    print(f"rendered {state}.webp (h={h}, secant={secant_slope:.3f}, tangent={tangent_slope:.3f})")


if __name__ == "__main__":
    for name, cfg in STATES.items():
        render(name, cfg["h"])
