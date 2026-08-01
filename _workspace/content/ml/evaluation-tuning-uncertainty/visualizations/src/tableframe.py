#!/usr/bin/env python3
"""tableframe — DataFrame 격자 공용 헬퍼 (programming-data-track §6).

pandas 표(행/열 격자)·merge 결과·집계 결과처럼 "표의 모양이 어떻게 변하는가"가
학습 포인트인 소재를 vizstyle 팔레트로 그린다.

규칙(math-track §4.2 상속):
- 자산 텍스트는 한국어 기본(DESIGN §3-1) · 각진 형태 · 고대비 · 다중 상태 고정 캔버스 1280x720.
- 폰트는 tools/viz/fonts.py의 한글 폰트를 쓰고, MONO는 고정폭 우선 + 한글 폴백 목록으로 둔다.
- 팔레트는 tools/viz/DESIGN.md 상수를 그대로 쓴다.
"""
from pathlib import Path

import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, Rectangle

sys.path.insert(0, str(Path(__file__).resolve().parents[6] / "tools" / "viz"))
from fonts import L, korean_font_family, use_korean_font  # noqa: E402,F401

use_korean_font()

# tools/viz/DESIGN.md 팔레트
CANVAS = "#ffffff"
INK = "#1a1a1a"
PRIMARY = "#0066cc"
PRIMARY_FILL = "#dbe9fb"
ORANGE = "#e8730c"
ORANGE_FILL = "#fce4cf"
MUTED = "#6b7280"
FAINT = "#d3d8e0"

# 고정폭 우선 + 한글 폴백 / 한글 우선 + 라틴 폴백 (matplotlib 폰트 폴백 목록)
_KO = korean_font_family()
MONO = ["DejaVu Sans Mono", _KO]
SANS = [_KO, "DejaVu Sans"]

plt.rcParams["axes.unicode_minus"] = False

W, H = 12.8, 7.2
DPI = 100


def canvas():
    """xlim 0..100, ylim 0..100 좌표계의 빈 프레임(고정 캔버스)."""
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
            fontfamily=SANS, fontweight="bold", zorder=6)


def note(ax, x, y, text, color=INK, size=14, ha="left", weight="bold", family=SANS):
    ax.text(x, y, text, ha=ha, va="center", fontsize=size, color=color,
            fontfamily=family, fontweight=weight, zorder=6)


def table(ax, x, y_top, header, rows, col_w, row_h=5.4, fs=13,
          cell_style=None, header_fill="#f2f4f7", label=None, label_color=INK,
          dim=False):
    """표 하나를 그린다.

    x, y_top : 좌상단 좌표
    header   : 열 이름 리스트(ASCII)
    rows     : [[cell, ...], ...] 문자열 격자
    col_w    : 열별 폭 리스트
    cell_style: {(r, c): (face, edge, text_color, weight)} 강조 지정
    dim      : True면 전체를 FAINT 톤으로(비강조 표)
    반환: (x0, y_bottom, x1, y_top) 표 bbox
    """
    cell_style = cell_style or {}
    total_w = sum(col_w)
    base_edge = FAINT if dim else INK
    base_text = MUTED if dim else INK
    lw = 1.6 if dim else 2.2

    if label is not None:
        ax.text(x, y_top + 4.0, label, ha="left", va="center", fontsize=15,
                color=MUTED if dim else label_color, fontfamily=SANS,
                fontweight="bold", zorder=6)

    # 헤더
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

    # 본문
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


def arrow(ax, p0, p1, color=INK, lw=2.6, style="-|>", ms=16):
    ax.add_patch(FancyArrowPatch(p0, p1, arrowstyle=style, mutation_scale=ms,
                                 linewidth=lw, color=color, zorder=5,
                                 shrinkA=0, shrinkB=0))


def box(ax, x, y, w, h, text, face=CANVAS, edge=INK, tcol=INK, fs=15, lw=2.4,
        family=SANS, weight="bold"):
    ax.add_patch(Rectangle((x, y), w, h, facecolor=face, edgecolor=edge,
                           linewidth=lw, zorder=2, joinstyle="miter"))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs,
            color=tcol, fontfamily=family, fontweight=weight, zorder=3)


def save(fig, out_dir: Path, state: str):
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / f"{state}.webp"
    fig.savefig(path, format="webp", facecolor=CANVAS, dpi=DPI)
    plt.close(fig)
    print("saved", out_dir.name + "/" + path.name)
