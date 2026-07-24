#!/usr/bin/env python3
"""arrayframe — 배열 블록(숫자 격자) 공용 헬퍼 (programming-data-track §6 "shape·브로드캐스팅").

textframe이 고정폭 텍스트(터미널·traceback)를 담당한다면, 이 모듈은 실제 숫자가 든
배열 블록을 그린다. 5장(numpy)의 axis 집계·view/copy·브로드캐스팅 확장처럼
"어느 방향으로 무엇이 늘어나고 줄어드는가"가 학습 포인트인 소재용.

규칙(math-track §4.2 상속):
- 프레임 안 한글 금지(ASCII만) · 각진 형태 · 고대비 · 정사각 셀.
- 다중 상태는 고정 캔버스 1280x720 (bbox_inches 사용 안 함 — 상태 간 크기 흔들림 방지).
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, Rectangle

# tools/viz/DESIGN.md 팔레트
CANVAS = "#ffffff"
INK = "#1a1a1a"
PRIMARY = "#0066cc"
PRIMARY_FILL = "#dbe9fb"
ORANGE = "#e8730c"
ORANGE_FILL = "#fce4cf"
MUTED = "#6b7280"
FAINT = "#d3d8e0"

MONO = "DejaVu Sans Mono"
SANS = "DejaVu Sans"

plt.rcParams["axes.unicode_minus"] = False

W, H = 12.8, 7.2
DPI = 100
# 정사각 셀을 유지하면서 1280x720 전체를 쓰기 위한 좌표계(세로 100단위 기준 가로 177.8단위).
XMAX = 100.0 * W / H
CX = XMAX / 2


def canvas():
    """xlim 0..177.8, ylim 0..100 · aspect equal 고정 캔버스(1280x720)."""
    fig, ax = plt.subplots(figsize=(W, H), dpi=DPI)
    fig.patch.set_facecolor(CANVAS)
    ax.set_facecolor(CANVAS)
    ax.set_xlim(0, XMAX)
    ax.set_ylim(0, 100)
    ax.set_aspect("equal")
    ax.axis("off")
    fig.subplots_adjust(left=0, right=1, bottom=0, top=1)
    return fig, ax


def title(ax, text, y=90.0, x=CX, size=19, color=INK):
    ax.text(x, y, text, ha="center", va="center", fontsize=size, color=color,
            fontfamily=SANS, fontweight="bold", zorder=6)


def cell(ax, x, y, val, s=7.0, face="#ffffff", edge=INK, tcol=INK, lw=2.4, fs=17):
    """좌하단 (x, y) 기준 정사각 셀 하나."""
    ax.add_patch(Rectangle((x, y), s, s, facecolor=face, edgecolor=edge,
                           linewidth=lw, zorder=2, joinstyle="miter"))
    if val is not None and val != "":
        ax.text(x + s / 2, y + s / 2, str(val), ha="center", va="center",
                fontsize=fs, color=tcol, fontfamily=MONO, fontweight="bold", zorder=3)


def grid(ax, values, x0, y_top, s=7.0, gap=0.0, styles=None, fs=17):
    """2D 리스트를 격자로 그린다. y_top은 첫 행의 위쪽 y.

    styles: {(r, c): dict(face=..., edge=..., tcol=..., lw=...)} 부분 강조용.
    반환: (x0, y_bottom, width, height)
    """
    styles = styles or {}
    step = s + gap
    for r, row in enumerate(values):
        for c, v in enumerate(row):
            st = styles.get((r, c), {})
            cell(ax, x0 + c * step, y_top - (r + 1) * step + gap, v, s=s, fs=fs, **st)
    h = len(values) * step - gap
    w = len(values[0]) * step - gap
    return x0, y_top - h, w, h


def label(ax, x, y, text, color=INK, size=15, ha="center", mono=False, weight="bold"):
    ax.text(x, y, text, ha=ha, va="center", fontsize=size, color=color,
            fontfamily=MONO if mono else SANS, fontweight=weight, zorder=6)


def arrow(ax, x0, y0, x1, y1, color=INK, lw=2.6):
    ax.add_patch(FancyArrowPatch((x0, y0), (x1, y1), arrowstyle="-|>",
                                 mutation_scale=18, linewidth=lw, color=color,
                                 zorder=4, shrinkA=0, shrinkB=0))


def outline(ax, x, y, w, h, color=PRIMARY, lw=3.4, ls="-"):
    ax.add_patch(Rectangle((x, y), w, h, facecolor="none", edgecolor=color,
                           linewidth=lw, linestyle=ls, zorder=5, joinstyle="miter"))


def save(fig, out_dir: Path, state: str):
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / f"{state}.webp"
    fig.savefig(path, format="webp", facecolor=CANVAS, dpi=DPI)
    plt.close(fig)
    print("saved", path.name)
