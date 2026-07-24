#!/usr/bin/env python3
"""figure-axes-anatomy — matplotlib의 Figure/Axes 구조와 다듬음 정도 (9.5).

상태: parts(한 Axes의 구성요소) → grid(한 Figure 안 2x2 Axes)
      → polish(탐색용 맨 그림 vs 공유용 다듬은 그림).
데이터는 penguins_data.load()(노트북과 동일한 CSV)이고 수치는 본문 출력과 같다.
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from penguins_data import load
from textframe import (CANVAS, INK, PRIMARY, PRIMARY_FILL, ORANGE, MUTED, FAINT,
                       MONO, SANS, W, H, DPI)

OUT = Path(__file__).resolve().parent.parent / "frames" / "figure-axes-anatomy"

plt.rcParams["font.family"] = "DejaVu Sans"
plt.rcParams["axes.unicode_minus"] = False

penguins = load()
mass = penguins["body_mass_g"].dropna()
NUM = ["bill_length_mm", "bill_depth_mm", "flipper_length_mm", "body_mass_g"]
SPECIES = [("Adelie", PRIMARY, "o"), ("Chinstrap", ORANGE, "s"), ("Gentoo", INK, "^")]


def style_axes(ax):
    ax.set_facecolor(CANVAS)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_linewidth(2.4)
        ax.spines[side].set_color(INK)
    ax.tick_params(labelsize=11, colors=INK, width=1.8, length=5)


def suptitle(fig, text, sub):
    fig.text(0.5, 0.955, text, ha="center", va="center", fontsize=20, color=INK,
             fontfamily=SANS, fontweight="bold")
    fig.text(0.5, 0.905, sub, ha="center", va="center", fontsize=13.5, color=MUTED,
             fontfamily=MONO)


def save(fig, state):
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / ("%s.webp" % state)
    fig.savefig(path, format="webp", facecolor=CANVAS, dpi=DPI)
    plt.close(fig)
    print("saved", path.name)


def callout(ax, x, y, text, xytext):
    ax.annotate(text, xy=(x, y), xycoords="axes fraction",
                xytext=xytext, textcoords="axes fraction",
                fontsize=13, color=PRIMARY, fontfamily=MONO, fontweight="bold",
                ha="left", va="center", zorder=6,
                arrowprops=dict(arrowstyle="-|>", color=PRIMARY, linewidth=2.2))


def parts():
    fig, ax = plt.subplots(figsize=(W, H), dpi=DPI)
    fig.patch.set_facecolor(CANVAS)
    fig.subplots_adjust(left=0.34, right=0.72, bottom=0.16, top=0.80)
    suptitle(fig, "One Figure holds one Axes", "the parts a chart is built from")
    style_axes(ax)
    for sp, color, marker in SPECIES:
        d = penguins[penguins["species"].eq(sp)]
        ax.scatter(d["flipper_length_mm"], d["body_mass_g"], s=24, marker=marker,
                   facecolor="none", edgecolor=color, linewidth=1.7, label=sp, zorder=3)
    ax.set_xlabel("flipper length (mm)", fontsize=13, color=INK, fontfamily=MONO)
    ax.set_ylabel("body mass (g)", fontsize=13, color=INK, fontfamily=MONO)
    ax.set_title("flipper length vs body mass", fontsize=14, color=INK,
                 fontfamily=SANS, fontweight="bold", pad=10)
    leg = ax.legend(fontsize=11, frameon=True, loc="upper left")
    leg.get_frame().set_edgecolor(INK)
    leg.get_frame().set_linewidth(1.8)
    # 프레임 바깥에서 Axes의 각 부분을 화살표로 지목합니다(ASCII 라벨).
    callout(ax, 0.5, 1.0, "title", (-0.44, 1.05))
    callout(ax, -0.03, 0.5, "y-label", (-0.44, 0.60))
    callout(ax, 0.5, -0.02, "x-label", (-0.44, 0.12))
    callout(ax, 0.16, 0.86, "legend", (1.05, 0.88))
    callout(ax, 0.72, 0.5, "AXES\n(plot area)", (1.05, 0.5))
    fig.text(0.02, 0.06, "FIGURE = whole canvas\n(what savefig writes to a file)",
             ha="left", va="center", fontsize=12.5, color=INK, fontfamily=MONO,
             fontweight="bold")
    save(fig, "parts")


def grid():
    fig, axes = plt.subplots(2, 2, figsize=(W, H), dpi=DPI)
    fig.patch.set_facecolor(CANVAS)
    fig.subplots_adjust(left=0.09, right=0.96, bottom=0.10, top=0.82,
                        hspace=0.45, wspace=0.28)
    suptitle(fig, "One Figure holds a 2x2 Axes grid",
             "subplots(2, 2): four Axes, one variable each")
    for ax, col in zip(axes.ravel(), NUM):
        style_axes(ax)
        ax.hist(penguins[col].dropna(), bins=15, color=PRIMARY_FILL,
                edgecolor=PRIMARY, linewidth=1.6)
        ax.set_title(col, fontsize=12.5, color=INK, fontfamily=MONO, fontweight="bold")
    save(fig, "grid")


def polish():
    fig, (axl, axr) = plt.subplots(1, 2, figsize=(W, H), dpi=DPI)
    fig.patch.set_facecolor(CANVAS)
    fig.subplots_adjust(left=0.08, right=0.97, bottom=0.16, top=0.80, wspace=0.24)
    suptitle(fig, "Exploratory chart vs shareable chart",
             "same data, one is readable without you next to it")
    # 왼쪽: 탐색용 맨 그림(라벨·범례 없음).
    style_axes(axl)
    axl.hist(mass, bins=20, color=FAINT, edgecolor=MUTED, linewidth=1.4)
    axl.set_title("exploratory", fontsize=13, color=MUTED, fontfamily=SANS,
                  fontweight="bold", pad=8)
    # 오른쪽: 공유용 다듬은 그림(제목·축 라벨·범례).
    style_axes(axr)
    for sp, color, _ in SPECIES:
        d = penguins[penguins["species"].eq(sp)]
        axr.hist(d["body_mass_g"].dropna(), bins=15, alpha=0.55, color=color, label=sp)
    axr.set_xlabel("body mass (g)", fontsize=12.5, color=INK, fontfamily=MONO)
    axr.set_ylabel("penguins", fontsize=12.5, color=INK, fontfamily=MONO)
    axr.set_title("shareable: body mass by species", fontsize=13, color=INK,
                  fontfamily=SANS, fontweight="bold", pad=8)
    leg = axr.legend(fontsize=11, frameon=True, loc="upper right")
    leg.get_frame().set_edgecolor(INK)
    leg.get_frame().set_linewidth(1.8)
    save(fig, "polish")


if __name__ == "__main__":
    parts()
    grid()
    polish()
