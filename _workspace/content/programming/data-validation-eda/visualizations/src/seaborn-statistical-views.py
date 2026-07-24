#!/usr/bin/env python3
"""seaborn-statistical-views — seaborn 통계 그래프 세 종 (9.6).

상태: histplot(종별 분포) → boxplot(종별 요약) → heatmap(상관 행렬).
seaborn 한 번의 호출이 그룹·색·범례를 처리한다. 데이터는 penguins_data.load()이고
수치는 본문 코드 출력(종별 표본 수·사분위·상관)과 같다.
팔레트는 tools/viz/DESIGN.md 상수(단일 블루 + 오렌지 대비 + 잉크)로 고정한다.
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns

from penguins_data import load
from textframe import (CANVAS, INK, PRIMARY, ORANGE, MUTED, MONO, SANS, W, H, DPI)

OUT = Path(__file__).resolve().parent.parent / "frames" / "seaborn-statistical-views"

plt.rcParams["font.family"] = "DejaVu Sans"
plt.rcParams["axes.unicode_minus"] = False
sns.set_theme(style="white", font="DejaVu Sans")

penguins = load()
NUM = ["bill_length_mm", "bill_depth_mm", "flipper_length_mm", "body_mass_g"]
ORDER = ["Adelie", "Chinstrap", "Gentoo"]
PALETTE = {"Adelie": PRIMARY, "Chinstrap": ORANGE, "Gentoo": INK}


def frame():
    fig, ax = plt.subplots(figsize=(W, H), dpi=DPI)
    fig.patch.set_facecolor(CANVAS)
    ax.set_facecolor(CANVAS)
    fig.subplots_adjust(left=0.10, right=0.96, bottom=0.14, top=0.84)
    for side in ("left", "bottom"):
        ax.spines[side].set_linewidth(2.4)
        ax.spines[side].set_color(INK)
    ax.tick_params(labelsize=12, colors=INK, width=1.9, length=6)
    return fig, ax


def title(fig, text, sub):
    fig.text(0.5, 0.945, text, ha="center", va="center", fontsize=20, color=INK,
             fontfamily=SANS, fontweight="bold")
    fig.text(0.5, 0.895, sub, ha="center", va="center", fontsize=13.5, color=MUTED,
             fontfamily=MONO)


def save(fig, state):
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / ("%s.webp" % state)
    fig.savefig(path, format="webp", facecolor=CANVAS, dpi=DPI)
    plt.close(fig)
    print("saved", path.name)


def histplot():
    fig, ax = frame()
    title(fig, "sns.histplot(hue=species)",
          "one call: split by species, colored, with a legend")
    sns.histplot(data=penguins, x="body_mass_g", hue="species", hue_order=ORDER,
                 palette=PALETTE, bins=20, ax=ax, multiple="stack",
                 edgecolor=CANVAS, linewidth=1.0)
    ax.set_xlabel("body mass (g)", fontsize=13, color=INK, fontfamily=MONO)
    ax.set_ylabel("count", fontsize=13, color=INK, fontfamily=MONO)
    save(fig, "histplot")


def boxplot():
    fig, ax = frame()
    title(fig, "sns.boxplot(x=species, y=body_mass_g)",
          "median, quartiles and spread per group at a glance")
    sns.boxplot(data=penguins, x="species", y="body_mass_g", order=ORDER,
                hue="species", hue_order=ORDER, palette=PALETTE, legend=False,
                width=0.55, linecolor=INK, linewidth=2.0, ax=ax)
    ax.set_xlabel("species", fontsize=13, color=INK, fontfamily=MONO)
    ax.set_ylabel("body mass (g)", fontsize=13, color=INK, fontfamily=MONO)
    save(fig, "boxplot")


def heatmap():
    fig, ax = frame()
    fig.subplots_adjust(left=0.24, right=0.98, bottom=0.22, top=0.84)
    title(fig, "sns.heatmap(corr, annot=True)",
          "sign and size of every pairwise correlation")
    corr = penguins[NUM].corr()
    labels = ["bill_len", "bill_dep", "flipper", "mass"]
    sns.heatmap(corr, annot=True, fmt=".2f", cmap="Blues", vmin=-1, vmax=1,
                square=True, linewidths=2.0, linecolor=INK,
                xticklabels=labels, yticklabels=labels,
                cbar_kws={"shrink": 0.8}, annot_kws={"fontsize": 13}, ax=ax)
    ax.tick_params(labelsize=12, colors=INK)
    for t in ax.get_xticklabels():
        t.set_fontfamily(MONO)
    for t in ax.get_yticklabels():
        t.set_fontfamily(MONO)
        t.set_rotation(0)
    save(fig, "heatmap")


if __name__ == "__main__":
    histplot()
    boxplot()
    heatmap()
