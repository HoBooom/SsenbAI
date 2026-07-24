#!/usr/bin/env python3
"""age-amount-relation-states — 산점도로 두 열의 관계 보기 (§4).

상태: plain(관계만) → by-label(환불 여부로 색 구분).
본문 code 블록과 같은 데이터(chapter_data.build)를 쓴다.
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from chapter_data import build

CANVAS = "#ffffff"
INK = "#1a1a1a"
PRIMARY = "#0066cc"
ORANGE = "#e8730c"
MUTED = "#6b7280"

OUT = Path(__file__).resolve().parent.parent / "frames" / "age-amount-relation-states"
OUT.mkdir(parents=True, exist_ok=True)

plt.rcParams["font.family"] = "DejaVu Sans"
plt.rcParams["axes.unicode_minus"] = False

clean = build()
corr = clean[["age", "amount"]].corr().iloc[0, 1]


def base(title):
    fig, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    fig.patch.set_facecolor(CANVAS)
    ax.set_facecolor(CANVAS)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_linewidth(2.0)
        ax.spines[side].set_color(INK)
    ax.tick_params(labelsize=14, colors=INK, width=2.0)
    ax.set_xlabel("age", fontsize=16, color=INK)
    ax.set_ylabel("amount", fontsize=16, color=INK)
    ax.set_title(title, fontsize=19, color=INK, fontweight="bold", pad=18)
    ax.set_xlim(17, 64)
    ax.set_ylim(0, 115)
    fig.subplots_adjust(left=0.09, right=0.97, bottom=0.13, top=0.86)
    return fig, ax


def save(fig, state):
    fig.savefig(OUT / f"{state}.webp", format="webp", facecolor=CANVAS, dpi=100)
    plt.close(fig)
    print("saved", f"{state}.webp")


def draw_plain():
    fig, ax = base("Older customers tend to spend a bit more")
    ax.scatter(clean["age"], clean["amount"], s=44, color=PRIMARY, alpha=0.85,
               edgecolors="none")
    ax.text(19, 105, f"corr = {corr:.2f}   —   loose, not a line", fontsize=15,
            color=MUTED, fontweight="bold")
    save(fig, "plain")


def draw_by_label():
    fig, ax = base("Refunds cluster near the top, not on the right")
    for label, color, name in ((0, "#c7d7ea", "refunded = 0"), (1, ORANGE, "refunded = 1")):
        sub = clean[clean["is_refunded"] == label]
        ax.scatter(sub["age"], sub["amount"], s=44, color=color, alpha=0.9,
                   edgecolors="none", label=name)
    ax.axhline(60, color=INK, linewidth=2.0, linestyle="--")
    ax.text(19, 63, "amount = 60", fontsize=13.5, color=INK, fontfamily="DejaVu Sans Mono")
    leg = ax.legend(fontsize=14, loc="upper right", frameon=True)
    leg.get_frame().set_edgecolor(INK)
    leg.get_frame().set_linewidth(1.6)
    save(fig, "by-label")


draw_plain()
draw_by_label()
