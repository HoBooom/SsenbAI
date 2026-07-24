#!/usr/bin/env python3
"""axis-honesty-states — 잘린 축이 만드는 착시와 정직한 축 (9.7).

상태: truncated(AI 초안, y를 3500부터 잘라 Gentoo가 몇 배로 보임)
      → honest(y를 0부터, 높이 비율 = 값의 비율).
같은 종별 평균 체중(3700.7 / 3733.1 / 5076.0)을 두 축으로 그려 비교한다.
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from penguins_data import load
from textframe import (CANVAS, INK, PRIMARY, PRIMARY_FILL, ORANGE, MUTED, MONO, SANS,
                       W, H, DPI)

OUT = Path(__file__).resolve().parent.parent / "frames" / "axis-honesty-states"

plt.rcParams["font.family"] = "DejaVu Sans"
plt.rcParams["axes.unicode_minus"] = False

penguins = load()
means = penguins.dropna(subset=["body_mass_g"]).groupby("species")["body_mass_g"].mean()
ORDER = ["Adelie", "Chinstrap", "Gentoo"]
VALUES = [float(means[s]) for s in ORDER]
FLOOR = 3500


def frame():
    fig, ax = plt.subplots(figsize=(W, H), dpi=DPI)
    fig.patch.set_facecolor(CANVAS)
    ax.set_facecolor(CANVAS)
    fig.subplots_adjust(left=0.12, right=0.95, bottom=0.14, top=0.82)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_linewidth(2.4)
        ax.spines[side].set_color(INK)
    ax.tick_params(labelsize=12, colors=INK, width=1.9, length=6)
    return fig, ax


def title(fig, text, sub, color=INK):
    fig.text(0.5, 0.945, text, ha="center", va="center", fontsize=20, color=color,
             fontfamily=SANS, fontweight="bold")
    fig.text(0.5, 0.895, sub, ha="center", va="center", fontsize=13.5, color=MUTED,
             fontfamily=MONO)


def save(fig, state):
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / ("%s.webp" % state)
    fig.savefig(path, format="webp", facecolor=CANVAS, dpi=DPI)
    plt.close(fig)
    print("saved", path.name)


def bars(ax, edge, fill):
    b = ax.bar(ORDER, VALUES, width=0.55, color=fill, edgecolor=edge, linewidth=2.4)
    for rect, val in zip(b, VALUES):
        ax.text(rect.get_x() + rect.get_width() / 2, rect.get_height(),
                "%.0f" % val, ha="center", va="bottom", fontsize=13, color=INK,
                fontfamily=MONO, fontweight="bold")
    ax.set_ylabel("mean body mass (g)", fontsize=13, color=INK, fontfamily=MONO)


def truncated():
    fig, ax = frame()
    title(fig, "AI draft: y-axis starts at 3500", "Gentoo looks ~8x taller than Adelie",
          color=ORANGE)
    bars(ax, ORANGE, "#fce4cf")
    ax.set_ylim(FLOOR, 5200)
    ax.text(0.985, 0.05, "visual ratio ~ 7.85\nnot the real ratio",
            transform=ax.transAxes, ha="right", va="bottom", fontsize=14, color=ORANGE,
            fontfamily=MONO, fontweight="bold",
            bbox=dict(boxstyle="square,pad=0.6", facecolor=CANVAS, edgecolor=ORANGE,
                      linewidth=2.4))
    save(fig, "truncated")


def honest():
    fig, ax = frame()
    title(fig, "Fixed: y-axis starts at 0", "bar height ratio = value ratio (1.37x)",
          color=PRIMARY)
    bars(ax, PRIMARY, PRIMARY_FILL)
    ax.set_ylim(0, 5500)
    ax.text(0.985, 0.05, "true ratio = 1.37\nn = 342 (missing 2 dropped)",
            transform=ax.transAxes, ha="right", va="bottom", fontsize=14, color=PRIMARY,
            fontfamily=MONO, fontweight="bold",
            bbox=dict(boxstyle="square,pad=0.6", facecolor=CANVAS, edgecolor=PRIMARY,
                      linewidth=2.4))
    save(fig, "honest")


if __name__ == "__main__":
    truncated()
    honest()
