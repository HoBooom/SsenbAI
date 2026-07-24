#!/usr/bin/env python3
"""amount-distribution-states — 같은 amount 열을 세 가지로 그린 히스토그램 (§4).

상태: bins6(굵은 구간) → bins30(기본) → tail(꼬리 강조).
본문 code 블록과 같은 데이터(chapter_data.build)를 쓴다.
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from chapter_data import build

CANVAS = "#ffffff"
INK = "#1a1a1a"
PRIMARY = "#0066cc"
ORANGE = "#e8730c"
MUTED = "#6b7280"

OUT = Path(__file__).resolve().parent.parent / "frames" / "amount-distribution-states"
OUT.mkdir(parents=True, exist_ok=True)

plt.rcParams["font.family"] = "DejaVu Sans"
plt.rcParams["axes.unicode_minus"] = False

clean = build()
amount = clean["amount"].to_numpy()


def base():
    fig, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    fig.patch.set_facecolor(CANVAS)
    ax.set_facecolor(CANVAS)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_linewidth(2.0)
        ax.spines[side].set_color(INK)
    ax.tick_params(labelsize=14, colors=INK, width=2.0)
    ax.set_xlabel("amount", fontsize=16, color=INK)
    ax.set_ylabel("orders", fontsize=16, color=INK)
    ax.set_xlim(0, 120)
    fig.subplots_adjust(left=0.09, right=0.97, bottom=0.13, top=0.86)
    return fig, ax


def save(fig, state):
    fig.savefig(OUT / f"{state}.webp", format="webp", facecolor=CANVAS, dpi=100)
    plt.close(fig)
    print("saved", f"{state}.webp")


def draw_bins6():
    fig, ax = base()
    ax.hist(amount, bins=[0, 20, 40, 60, 80, 100, 120], color=PRIMARY,
            edgecolor=CANVAS, linewidth=1.5)
    ax.set_title("6 wide bins  —  the shape is coarse", fontsize=19, color=INK,
                 fontweight="bold", pad=18)
    ax.set_ylim(0, 95)
    counts, edges = np.histogram(amount, bins=[0, 20, 40, 60, 80, 100, 120])
    for lo, hi, c in zip(edges[:-1], edges[1:], counts):
        if c:
            ax.text((lo + hi) / 2, c + 3, str(c), ha="center", fontsize=13,
                    color=MUTED, fontweight="bold")
    save(fig, "bins6")


def draw_bins30():
    fig, ax = base()
    ax.hist(amount, bins=30, color=PRIMARY, edgecolor=CANVAS, linewidth=1.0)
    ax.set_title("30 bins  —  one hump, a long right tail", fontsize=19, color=INK,
                 fontweight="bold", pad=18)
    ax.set_ylim(0, 26)
    save(fig, "bins30")


def draw_tail():
    fig, ax = base()
    counts, edges, patches = ax.hist(amount, bins=30, color="#c7d7ea",
                                     edgecolor=CANVAS, linewidth=1.0)
    for c, e, p in zip(counts, edges[:-1], patches):
        if e >= 80:
            p.set_facecolor(ORANGE)
    ax.set_ylim(0, 26)
    ax.axvline(80, color=INK, linewidth=2.4, linestyle="--")
    n_tail = int((amount >= 80).sum())
    ax.text(82, 22.5, f"{n_tail} orders above 80\n({n_tail / len(amount):.1%} of rows)",
            fontsize=15, color=ORANGE, fontweight="bold", va="top")
    ax.set_title("The tail is thin but it is real data", fontsize=19, color=INK,
                 fontweight="bold", pad=18)
    save(fig, "tail")


draw_bins6()
draw_bins30()
draw_tail()
