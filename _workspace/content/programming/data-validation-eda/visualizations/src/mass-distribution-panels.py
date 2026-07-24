#!/usr/bin/env python3
"""mass-distribution-panels — 같은 342행이 답하는 두 질문 (9.4).

상태: distribution(체중 히스토그램) → relation(종별 산점도 + 전체 r)
      → within-groups(종 내부 상관 병기).
데이터는 penguins_data.load()(노트북과 동일한 CSV)이고 수치는 본문 출력과 같다.
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

from penguins_data import load
from textframe import (CANVAS, INK, PRIMARY, PRIMARY_FILL, ORANGE, MUTED, FAINT,
                       MONO, SANS, W, H, DPI)

OUT = Path(__file__).resolve().parent.parent / "frames" / "mass-distribution-panels"

plt.rcParams["font.family"] = "DejaVu Sans"
plt.rcParams["axes.unicode_minus"] = False

penguins = load()
PAIR = ["flipper_length_mm", "body_mass_g"]
mass = penguins["body_mass_g"].dropna()
n_missing = int(penguins["body_mass_g"].isna().sum())
overall = penguins[PAIR].corr().iloc[0, 1]
within = {sp: float(d[PAIR].corr().iloc[0, 1]) for sp, d in penguins.groupby("species")}
scatter_rows = penguins[PAIR].dropna().shape[0]

SPECIES = [("Adelie", PRIMARY, "o"), ("Chinstrap", ORANGE, "s"), ("Gentoo", INK, "^")]


def frame():
    fig, ax = plt.subplots(figsize=(W, H), dpi=DPI)
    fig.patch.set_facecolor(CANVAS)
    ax.set_facecolor(CANVAS)
    fig.subplots_adjust(left=0.09, right=0.97, bottom=0.13, top=0.86)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_linewidth(2.4)
        ax.spines[side].set_color(INK)
    ax.tick_params(labelsize=13, colors=INK, width=2.0, length=6)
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


def distribution():
    fig, ax = frame()
    title(fig, "Body mass distribution", "one variable: where the values sit")
    ax.hist(mass, bins=20, color=PRIMARY_FILL, edgecolor=PRIMARY, linewidth=2.0)
    ax.set_xlabel("body mass (g)", fontsize=14, color=INK, fontfamily=MONO)
    ax.set_ylabel("penguins", fontsize=14, color=INK, fontfamily=MONO)
    ax.text(0.98, 0.94, "n = %d,  missing = %d" % (len(mass), n_missing),
            transform=ax.transAxes, ha="right", va="center", fontsize=14,
            color=INK, fontfamily=MONO, fontweight="bold",
            bbox=dict(boxstyle="square,pad=0.5", facecolor=CANVAS, edgecolor=INK, linewidth=2.2))
    save(fig, "distribution")


def scatter(state):
    fig, ax = frame()
    if state == "relation":
        title(fig, "Flipper length and body mass",
              "two variables: how they move together")
    else:
        title(fig, "Overall r is not the within-species r",
              "the gap between clusters inflates the overall number")
    for sp, color, marker in SPECIES:
        d = penguins[penguins["species"].eq(sp)]
        ax.scatter(d["flipper_length_mm"], d["body_mass_g"], s=26, marker=marker,
                   facecolor="none", edgecolor=color, linewidth=1.8, label=sp, zorder=3)
    ax.set_xlabel("flipper length (mm)", fontsize=14, color=INK, fontfamily=MONO)
    ax.set_ylabel("body mass (g)", fontsize=14, color=INK, fontfamily=MONO)
    leg = ax.legend(fontsize=13, frameon=True, loc="upper left")
    leg.get_frame().set_edgecolor(INK)
    leg.get_frame().set_linewidth(2.0)

    if state == "relation":
        rows = ["overall r = %.3f" % overall, "rows used = %d" % scatter_rows,
                "no trend line drawn"]
        color = INK
    else:
        rows = ["overall      r = %.3f" % overall]
        rows += ["%-10s r = %.3f" % (sp, within[sp]) for sp, _, _ in SPECIES]
        color = ORANGE
    txt = "\n".join(rows)
    ax.text(0.985, 0.05, txt, transform=ax.transAxes, ha="right", va="bottom",
            fontsize=14, color=color, fontfamily=MONO, fontweight="bold", zorder=5,
            bbox=dict(boxstyle="square,pad=0.6", facecolor=CANVAS, edgecolor=color,
                      linewidth=2.4))
    save(fig, state)


if __name__ == "__main__":
    distribution()
    scatter("relation")
    scatter("within-groups")
