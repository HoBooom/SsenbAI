#!/usr/bin/env python3
"""random-variable-mapping-states — 확률변수 = '결과를 숫자로 바꾸는 규칙' 3상태 프레임.

상태: dice(주사위 눈 → 1..6) / coin(앞·뒤 → 1/0) / label(cat·dog·bird → 0/1/2).
학습 포인트: 확률변수는 '랜덤한 숫자 자체'가 아니라 결과를 숫자로 읽는 규칙(함수)이다.
디자인: DESIGN.md — 각진 사각 셀, 프레임 안 한글 금지, 다중 상태는 고정 캔버스 저장
(bbox_inches 미사용 — 상태 간 픽셀 크기 고정, conversion-spec §6.1).

실행: tools/viz/.venv/bin/python random-variable-mapping-states.py
"""
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
sys.path.insert(0, str(Path(__file__).resolve().parents[6] / "tools" / "viz"))
from vizstyle import *  # noqa: E402,F403  (팔레트·rcParams)
from matplotlib.patches import FancyArrowPatch, Rectangle  # noqa: E402

OUT = Path(__file__).resolve().parents[1] / "frames" / "random-variable-mapping-states"
OUT.mkdir(parents=True, exist_ok=True)

# 모든 상태 공통 레이아웃(고정 캔버스 1280x720, 동일 limits)
XLIM = (0.0, 12.8)
YLIM = (0.0, 7.2)

PIP = {  # 주사위 눈 위치(셀 내부 상대좌표, 0~1)
    1: [(0.5, 0.5)],
    2: [(0.28, 0.72), (0.72, 0.28)],
    3: [(0.25, 0.75), (0.5, 0.5), (0.75, 0.25)],
    4: [(0.28, 0.72), (0.72, 0.72), (0.28, 0.28), (0.72, 0.28)],
    5: [(0.25, 0.75), (0.75, 0.75), (0.5, 0.5), (0.25, 0.25), (0.75, 0.25)],
    6: [(0.28, 0.78), (0.72, 0.78), (0.28, 0.5), (0.72, 0.5), (0.28, 0.22), (0.72, 0.22)],
}


def base_axes():
    f, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    f.patch.set_facecolor(CANVAS)
    ax.set_facecolor(CANVAS)
    ax.axis("off")
    ax.set_aspect("equal")
    ax.set_xlim(*XLIM)
    ax.set_ylim(*YLIM)
    return f, ax


def outcome_box(ax, x, y, s=1.0):
    ax.add_patch(Rectangle((x, y), s, s, facecolor="#ffffff", edgecolor=INK,
                           linewidth=2.4, zorder=2, joinstyle="miter"))


def pip_square(ax, cx, cy, r=0.075):
    ax.add_patch(Rectangle((cx - r, cy - r), 2 * r, 2 * r, facecolor=INK,
                           edgecolor=INK, linewidth=0, zorder=3, joinstyle="miter"))


def number_box(ax, x, y, val, s=1.0):
    ax.add_patch(Rectangle((x, y), s, s, facecolor=PRIMARY_FILL, edgecolor=PRIMARY,
                           linewidth=2.8, zorder=2, joinstyle="miter"))
    ax.text(x + s / 2, y + s / 2, str(val), ha="center", va="center",
            fontsize=24, color=PRIMARY, fontweight="bold", zorder=3)


def header(ax, title, sub):
    ax.text(6.4, 6.75, title, ha="center", va="center", fontsize=23,
            color=PRIMARY, fontweight="bold")
    ax.text(6.4, 6.2, sub, ha="center", va="center", fontsize=15, color=MUTED)


def render_dice():
    f, ax = base_axes()
    header(ax, "Dice:  X(face) = 1, 2, ..., 6",
           "a random variable reads each outcome as a number")
    xs = [1.05 + i * 1.85 for i in range(6)]
    y_out, y_num = 4.1, 1.6
    for i, x in enumerate(xs):
        outcome_box(ax, x, y_out)
        for (px, py) in PIP[i + 1]:
            pip_square(ax, x + px, y_out + py)
    # 세로 화살표 + 숫자 상자
    for i, x in enumerate(xs):
        ax.add_patch(FancyArrowPatch((x + 0.5, y_out - 0.15), (x + 0.5, y_num + 1.15),
                                     arrowstyle="-|>", mutation_scale=20,
                                     linewidth=2.2, color=INK, zorder=4))
        number_box(ax, x, y_num, i + 1)
    ax.text(6.4, 0.7, "X = 3  means:  'the face with 3 pips came up'",
            ha="center", va="center", fontsize=14, color=MUTED)
    f.savefig(OUT / "dice.webp", format="webp", facecolor=CANVAS, dpi=100)
    plt.close(f)
    print("saved dice.webp")


def render_coin():
    f, ax = base_axes()
    header(ax, "Coin:  X(heads) = 1,   X(tails) = 0",
           "same coin, but now every toss is a number we can compute with")
    pairs = [("HEADS", 1, 3.3), ("TAILS", 0, 7.7)]
    y_out, y_num = 3.9, 1.5
    for name, num, x in pairs:
        outcome_box(ax, x, y_out, s=1.4)
        ax.text(x + 0.7, y_out + 0.7, name[0], ha="center", va="center",
                fontsize=30, color=INK, fontweight="bold", zorder=3)
        ax.text(x + 0.7, y_out + 1.62, name, ha="center", va="center",
                fontsize=13, color=MUTED)
        ax.add_patch(FancyArrowPatch((x + 0.7, y_out - 0.15), (x + 0.7, y_num + 1.55),
                                     arrowstyle="-|>", mutation_scale=20,
                                     linewidth=2.2, color=INK, zorder=4))
        number_box(ax, x + 0.0, y_num, num, s=1.4)
    ax.text(6.4, 0.6, "0 / 1 coding  ->  Bernoulli random variable",
            ha="center", va="center", fontsize=14, color=MUTED)
    f.savefig(OUT / "coin.webp", format="webp", facecolor=CANVAS, dpi=100)
    plt.close(f)
    print("saved coin.webp")


def render_label():
    f, ax = base_axes()
    header(ax, "Labels:  X(cat) = 0,   X(dog) = 1,   X(bird) = 2",
           "AI datasets map non-numeric outcomes to class indices")
    names = ["cat", "dog", "bird"]
    xs = [2.0, 5.5, 9.0]
    y_out, y_num = 3.9, 1.5
    for name, x, num in zip(names, xs, range(3)):
        outcome_box(ax, x, y_out, s=1.8)
        ax.text(x + 0.9, y_out + 0.9, name, ha="center", va="center",
                fontsize=22, color=INK, fontweight="bold", zorder=3)
        ax.add_patch(FancyArrowPatch((x + 0.9, y_out - 0.15), (x + 0.9, y_num + 1.35),
                                     arrowstyle="-|>", mutation_scale=20,
                                     linewidth=2.2, color=INK, zorder=4))
        number_box(ax, x + 0.3, y_num, num, s=1.2)
    ax.text(6.4, 0.6, "class index  ->  the label becomes a discrete random variable",
            ha="center", va="center", fontsize=14, color=MUTED)
    f.savefig(OUT / "label.webp", format="webp", facecolor=CANVAS, dpi=100)
    plt.close(f)
    print("saved label.webp")


if __name__ == "__main__":
    render_dice()
    render_coin()
    render_label()
