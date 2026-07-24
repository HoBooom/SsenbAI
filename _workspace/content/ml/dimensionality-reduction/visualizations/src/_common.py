"""ML v2 viz 공통 헬퍼 — Paper & Ink 팔레트 · 1280×720 고정 프레임 · 프레임 내 한글 금지.
content-schema §6.1 frames. 결정론(하드코딩 데이터). 상태 간 크기 고정을 위해 bbox_inches 미사용.
"""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyArrowPatch, FancyBboxPatch, Circle
import numpy as np

plt.rcParams["font.family"] = "DejaVu Sans"
plt.rcParams["axes.unicode_minus"] = False

CANVAS = "#ffffff"; INK = "#1a1a1a"
PRIMARY = "#0066cc"; PRIMARY_FILL = "#dbe9fb"
ORANGE = "#e8730c"; ORANGE_FILL = "#fce4cf"
GREEN = "#128a3a"; GREEN_FILL = "#d6f0de"
RED = "#c0392b"; RED_FILL = "#f7dedb"
MUTED = "#6b7280"; FAINT = "#d3d8e0"

W, H = 12.8, 7.2  # 1280×720 @ dpi=100


def blank_ax(title=None):
    fig = plt.figure(figsize=(W, H), dpi=100)
    fig.patch.set_facecolor(CANVAS)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_facecolor(CANVAS)
    ax.axis("off")
    ax.set_xlim(0, 12.8); ax.set_ylim(0, 7.2)
    if title:
        ax.text(6.4, 6.85, title, ha="center", va="center", fontsize=20,
                color=INK, fontweight="bold")
    return fig, ax


def chart_fig():
    fig = plt.figure(figsize=(W, H), dpi=100)
    fig.patch.set_facecolor(CANVAS)
    return fig


def save(fig, viz_id, state_id):
    out = Path(__file__).resolve().parent.parent / "frames" / viz_id
    out.mkdir(parents=True, exist_ok=True)
    fig.savefig(out / f"{state_id}.webp", format="webp", dpi=100,
                facecolor=CANVAS)
    plt.close(fig)


def box(ax, x, y, w, h, text, face=CANVAS, edge=INK, tcol=INK, lw=2.4, fs=15, bold=True):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.08",
                                facecolor=face, edgecolor=edge, linewidth=lw, zorder=2))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs,
            color=tcol, fontweight="bold" if bold else "normal", zorder=3)


def arrow(ax, x0, y0, x1, y1, color=MUTED, lw=2.4, style="-|>", ls="-"):
    ax.add_patch(FancyArrowPatch((x0, y0), (x1, y1), arrowstyle=style,
                                 mutation_scale=18, color=color, linewidth=lw,
                                 linestyle=ls, zorder=1))
