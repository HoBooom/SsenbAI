#!/usr/bin/env python3
"""condition-number-sensitivity — 거의 평행한 두 직선의 교점 민감도 3상태 프레임 (content-schema §6.1).

연립방정식
    x +      y = 2
    x + 1.0001y = 2.0001   → 해 (1, 1)
우변의 마지막 숫자를 0.0001만 바꿔 2.0002로 하면 해가 (0, 2)로 점프한다.
두 직선이 거의 평행(거의 겹침)이라 직선을 아주 살짝 밀어도 교점이 멀리 미끄러진다.

상태: original(원래 교점 1,1) / perturbed(우변 살짝 바꾼 후 교점 0,2) / overlay(겹쳐보기 — 직선은 거의 그대로, 교점만 멀리 튐).

왼쪽 큰 그림은 실제 축척(두 직선이 한 줄처럼 겹쳐 보임 — 그 자체가 ill-conditioned의 모습).
오른쪽 확대창은 세로 차이(y-(2-x))만 크게 늘려, 실제로 두 직선이 얕은 각으로 갈라져 교차함을 드러낸다.

렌더 도구: matplotlib (기하 Scene이 아닌 단순 플롯 — math-track.md §5 renderer 허용).
한글 없음(이미지 안에는 숫자·기호만). 실행: python3 condition-number-sensitivity.py → ../frames/condition-number-sensitivity/{state}.webp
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

OUT = Path(__file__).resolve().parent.parent / "frames" / "condition-number-sensitivity"

A = np.array([[1.0, 1.0], [1.0, 1.0001]])
RHS_ORIG = np.array([2.0, 2.0001])
RHS_PERT = np.array([2.0, 2.0002])


def line1(x):  # x + y = 2
    return 2.0 - x


def line2(x, rhs_last):  # x + 1.0001 y = rhs_last
    return (rhs_last - x) / 1.0001


def residual2(x, rhs_last):  # 세로 차이: line2 - line1 (확대창 y축)
    return line2(x, rhs_last) - line1(x)


def draw_main(ax, states):
    """왼쪽 실제 축척 그림 — 두 직선은 한 줄처럼 겹쳐 보이고, 교점 점만 크게 튄다."""
    xs = np.linspace(-1.5, 3.5, 400)
    # 배경 격자
    ax.grid(True, color=MUTED, alpha=0.18, linewidth=0.8)
    # 두 직선(실제 축척에서는 거의 완전히 겹침 → 한 줄로 보임)
    ax.plot(xs, line1(xs), color=INK, linewidth=2.4, zorder=2)
    for rhs, style in states["lines"]:
        ax.plot(xs, line2(xs, rhs), color=PRIMARY, linewidth=1.6,
                linestyle=style, alpha=0.9, zorder=3)
    # 교점 점 + 좌표 라벨
    for (px, py), tag in states["points"]:
        ax.plot(px, py, marker="o", markersize=15, color=PRIMARY,
                markeredgecolor=CANVAS, markeredgewidth=2.0, zorder=5)
        ax.annotate(f"({px:.0f}, {py:.0f})", xy=(px, py),
                    xytext=(px + 0.28, py + 0.28), fontsize=17, color=INK,
                    fontweight="bold", zorder=6)
    # 교점 이동 화살표(overlay 전용)
    if states.get("jump"):
        (ax0, ay0), (ax1, ay1) = states["jump"]
        ax.annotate("", xy=(ax1 + 0.05, ay1 - 0.12), xytext=(ax0 - 0.05, ay0 + 0.12),
                    arrowprops=dict(arrowstyle="-|>", color=INK, lw=2.2,
                                    connectionstyle="arc3,rad=-0.25"), zorder=4)

    ax.set_xlim(-1.5, 3.5)
    ax.set_ylim(-1.5, 3.5)
    ax.set_aspect("equal")
    ax.set_xlabel("x", fontsize=14, color=INK)
    ax.set_ylabel("y", fontsize=14, color=INK, rotation=0, labelpad=12)
    for spine in ["top", "right"]:
        ax.spines[spine].set_visible(False)
    for spine in ["left", "bottom"]:
        ax.spines[spine].set_color(MUTED)
    ax.tick_params(colors=MUTED, labelsize=11)
    # 방정식 표기(숫자·기호만)
    ax.text(0.03, 0.96, states["eq_top"], transform=ax.transAxes, fontsize=15,
            color=INK, va="top")
    ax.text(0.03, 0.895, states["eq_bot"], transform=ax.transAxes, fontsize=15,
            color=PRIMARY, va="top", fontweight="bold")
    ax.set_title(states["title"], fontsize=15, color=INK, pad=10)


def draw_inset(ax, states):
    """오른쪽 확대창 — 세로 차이 y-(2-x)만 크게 늘려 두 직선이 얕은 각으로 교차함을 드러낸다."""
    xs = np.linspace(-2.0, 4.0, 400)
    ax.axhline(0.0, color=INK, linewidth=2.4, zorder=2)  # line1 은 residual=0 (수평)
    for rhs, style in states["lines"]:
        ax.plot(xs, residual2(xs, rhs), color=PRIMARY, linewidth=1.8,
                linestyle=style, alpha=0.95, zorder=3)
    for (px, py), tag in states["points"]:
        ax.plot(px, 0.0, marker="o", markersize=13, color=PRIMARY,
                markeredgecolor=CANVAS, markeredgewidth=2.0, zorder=5)
        ax.annotate(f"x = {px:.0f}", xy=(px, 0.0), xytext=(px + 0.15, 0.00016),
                    fontsize=13, color=INK, fontweight="bold", zorder=6)

    ax.set_xlim(-2.0, 4.0)
    ax.set_ylim(-0.00045, 0.00045)
    ax.grid(True, color=MUTED, alpha=0.18, linewidth=0.8)
    ax.set_xlabel("x", fontsize=13, color=INK)
    ax.set_ylabel("y - (2 - x)", fontsize=12, color=MUTED)
    ax.ticklabel_format(axis="y", style="sci", scilimits=(0, 0))
    for spine in ["top", "right"]:
        ax.spines[spine].set_visible(False)
    for spine in ["left", "bottom"]:
        ax.spines[spine].set_color(MUTED)
    ax.tick_params(colors=MUTED, labelsize=9)
    ax.set_title("zoom: vertical gap", fontsize=13, color=MUTED, pad=10)


def render(state: str, cfg: dict) -> None:
    fig, (axL, axR) = plt.subplots(
        1, 2, figsize=(12.8, 7.2), dpi=100,
        gridspec_kw={"width_ratios": [1.35, 1.0]},
    )
    fig.patch.set_facecolor(CANVAS)
    for a in (axL, axR):
        a.set_facecolor(CANVAS)
    draw_main(axL, cfg)
    draw_inset(axR, cfg)
    fig.tight_layout(pad=1.5)

    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / f"{state}.webp", format="webp", bbox_inches="tight",
                facecolor=CANVAS, dpi=100)
    plt.close(fig)
    print(f"rendered {state}.webp")


if __name__ == "__main__":
    # 실제 좌표 검증(가짜 데이터 아님)
    x1 = np.linalg.solve(A, RHS_ORIG)
    x2 = np.linalg.solve(A, RHS_PERT)
    print(f"solve(A, b1) = {x1}   solve(A, b2) = {x2}   cond(A) = {np.linalg.cond(A)}")

    p1 = ((1.0, 1.0), "orig")
    p2 = ((0.0, 2.0), "pert")
    states = {
        "original": {
            "title": "original system",
            "eq_top": "x + y = 2",
            "eq_bot": "x + 1.0001 y = 2.0001",
            "lines": [(2.0001, "-")],
            "points": [p1],
        },
        "perturbed": {
            "title": "RHS nudged by 0.0001",
            "eq_top": "x + y = 2",
            "eq_bot": "x + 1.0001 y = 2.0002",
            "lines": [(2.0002, "-")],
            "points": [p2],
        },
        "overlay": {
            "title": "lines barely move, crossing leaps",
            "eq_top": "x + y = 2",
            "eq_bot": "x + 1.0001 y = 2.0001  ->  2.0002",
            "lines": [(2.0001, "-"), (2.0002, "--")],
            "points": [p1, p2],
            "jump": ((1.0, 1.0), (0.0, 2.0)),
        },
    }
    for name, cfg in states.items():
        render(name, cfg)
