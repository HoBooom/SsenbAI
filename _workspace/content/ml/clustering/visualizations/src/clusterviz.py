#!/usr/bin/env python3
"""clusterviz — 12장 군집 시각자료 공용 헬퍼 (ml-track §6 / tools/viz/DESIGN.md).

frames 규격: 프레임 안 한글 금지(ASCII·수식 mathtext $...$만) · 각진 형태 · 고대비 ·
다중 상태 고정 캔버스 1280x720(bbox_inches 미사용). 팔레트는 DESIGN.md 상수를 그대로 쓴다.

두 좌표계를 제공한다:
- canvas(): xlim/ylim 0..100 다이어그램·표·schema 카드용(tableframe 계열).
- scatter_fig(): 실제 데이터 좌표 산점도용 axes(등거리 원/타원/경계 등).
모든 상태 프레임은 save(fig, out_dir, state)로 저장 → 정확히 1280x720 webp.
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyArrowPatch, Rectangle, Polygon, Ellipse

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
plt.rcParams["font.family"] = SANS

W, H = 12.8, 7.2
DPI = 100


# ---------------------------------------------------------------- 다이어그램 좌표계
def canvas():
    """xlim 0..100, ylim 0..100 좌표계의 빈 프레임(고정 캔버스 1280x720)."""
    fig, ax = plt.subplots(figsize=(W, H), dpi=DPI)
    fig.patch.set_facecolor(CANVAS)
    ax.set_facecolor(CANVAS)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis("off")
    fig.subplots_adjust(left=0, right=1, bottom=0, top=1)
    return fig, ax


def title(ax, text, y=93.0, x=50.0, size=19, color=INK):
    ax.text(x, y, text, ha="center", va="center", fontsize=size, color=color,
            fontfamily=SANS, fontweight="bold", zorder=8)


def note(ax, x, y, text, color=INK, size=14, ha="left", weight="bold", family=SANS):
    ax.text(x, y, text, ha=ha, va="center", fontsize=size, color=color,
            fontfamily=family, fontweight=weight, zorder=8)


def box(ax, x, y, w, h, text="", face=CANVAS, edge=INK, tcol=INK, fs=14, lw=2.4,
        family=SANS, weight="bold"):
    ax.add_patch(Rectangle((x, y), w, h, facecolor=face, edgecolor=edge,
                           linewidth=lw, zorder=2, joinstyle="miter"))
    if text:
        ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs,
                color=tcol, fontfamily=family, fontweight=weight, zorder=3)


def arrow(ax, p0, p1, color=INK, lw=2.6, style="-|>", ms=16):
    ax.add_patch(FancyArrowPatch(p0, p1, arrowstyle=style, mutation_scale=ms,
                                 linewidth=lw, color=color, zorder=5,
                                 shrinkA=0, shrinkB=0))


def table(ax, x, y_top, header, rows, col_w, row_h=5.4, fs=12.5,
          cell_style=None, header_fill="#f2f4f7", label=None, label_color=INK,
          dim=False):
    """표 하나. cell_style={(r,c):(face,edge,text_color,weight)}. 반환 bbox."""
    cell_style = cell_style or {}
    total_w = sum(col_w)
    base_edge = FAINT if dim else INK
    base_text = MUTED if dim else INK
    lw = 1.6 if dim else 2.2
    if label is not None:
        ax.text(x, y_top + 4.0, label, ha="left", va="center", fontsize=14,
                color=MUTED if dim else label_color, fontfamily=SANS,
                fontweight="bold", zorder=6)
    cx = x
    for j, name in enumerate(header):
        ax.add_patch(Rectangle((cx, y_top - row_h), col_w[j], row_h,
                               facecolor=CANVAS if dim else header_fill,
                               edgecolor=base_edge, linewidth=lw, zorder=2,
                               joinstyle="miter"))
        ax.text(cx + col_w[j] / 2, y_top - row_h / 2, name, ha="center", va="center",
                fontsize=fs, color=base_text, fontfamily=MONO, fontweight="bold",
                zorder=3)
        cx += col_w[j]
    for i, row in enumerate(rows):
        cy = y_top - row_h * (i + 2)
        cx = x
        for j, val in enumerate(row):
            face, edge, tcol, weight = CANVAS, base_edge, base_text, "normal"
            if (i, j) in cell_style:
                face, edge, tcol, weight = cell_style[(i, j)]
            ax.add_patch(Rectangle((cx, cy), col_w[j], row_h, facecolor=face,
                                   edgecolor=edge,
                                   linewidth=lw + (0.6 if (i, j) in cell_style else 0),
                                   zorder=2, joinstyle="miter"))
            ax.text(cx + col_w[j] / 2, cy + row_h / 2, val, ha="center", va="center",
                    fontsize=fs, color=tcol, fontfamily=MONO, fontweight=weight,
                    zorder=3)
            cx += col_w[j]
    y_bottom = y_top - row_h * (len(rows) + 1)
    return (x, y_bottom, x + total_w, y_top)


def textlines(ax, rows, x=7.0, y_top=80.0, dy=6.0, size=14.0):
    """고정폭 텍스트 줄 목록. rows=[(text,color,weight)]. 반환 y 좌표 리스트."""
    ys = []
    for i, (text, color, weight) in enumerate(rows):
        y = y_top - i * dy
        ys.append(y)
        ax.text(x, y, text, ha="left", va="center", fontsize=size, color=color,
                fontfamily=MONO, fontweight=weight, zorder=3)
    return ys


# ---------------------------------------------------------------- 산점도 좌표계
def scatter_fig(rect=(0.10, 0.09, 0.84, 0.74), equal=True):
    """실제 데이터 좌표 산점도용 fig+ax(1280x720). rect=(l,b,w,h) figure fraction.

    상단 여백(0.74 top ≈ y>0.83)에 title()을 figure 좌표로 얹는다.
    """
    fig = plt.figure(figsize=(W, H), dpi=DPI)
    fig.patch.set_facecolor(CANVAS)
    ax = fig.add_axes(rect)
    ax.set_facecolor(CANVAS)
    for s in ax.spines.values():
        s.set_edgecolor(INK)
        s.set_linewidth(2.0)
    ax.tick_params(colors=INK, labelsize=12, width=1.6)
    if equal:
        ax.set_aspect("equal", adjustable="box")
    return fig, ax


def fig_title(fig, text, y=0.945, x=0.5, size=19, color=INK):
    fig.text(x, y, text, ha="center", va="center", fontsize=size, color=color,
             fontfamily=SANS, fontweight="bold")


def fig_note(fig, x, y, text, color=INK, size=13, ha="left", weight="bold", family=SANS):
    fig.text(x, y, text, ha=ha, va="center", fontsize=size, color=color,
             fontfamily=family, fontweight=weight)


# ---------------------------------------------------------------- 저장
def save(fig, out_dir: Path, state: str):
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / f"{state}.webp"
    fig.savefig(path, format="webp", facecolor=CANVAS, dpi=DPI)  # bbox_inches 미사용 → 1280x720 고정
    plt.close(fig)
    print("saved", out_dir.name + "/" + path.name)
    return path
