#!/usr/bin/env python3
"""sqlframe — SQL 표·다이어그램 공용 헬퍼 (programming-data-track §6).

4장 `error-to-verification/src/textframe.py`의 고정폭 텍스트 헬퍼를 8장(표 격자·박스 화살표)
용도로 확장한 것이다. JOIN·GROUP BY 결과처럼 "행이 어떻게 늘고 주는가"가 학습 포인트인
소재를 vizstyle 팔레트로 그린다.

규칙(math-track §4.2 상속):
- 프레임 안 한글 금지(ASCII만) · 각진 형태 · 고대비 · 다중 상태 고정 캔버스 1280x720.
- 팔레트는 tools/viz/DESIGN.md 상수를 그대로 쓴다.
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

# 고정 캔버스 1280x720 (다중 상태 프레임 크기 고정 — bbox_inches 사용 안 함)
W, H = 12.8, 7.2
DPI = 100


def canvas(ylim=(0.0, 100.0), xlim=(0.0, 100.0)):
    """xlim/ylim 좌표계의 빈 프레임(기본 0..100).

    다중 상태 viz는 모든 상태에 **같은** limit를 넘겨 프레임 크기·여백을 고정한다
    (math-track §4.2 — bbox_inches 미사용 고정 캔버스).
    """
    fig, ax = plt.subplots(figsize=(W, H), dpi=DPI)
    fig.patch.set_facecolor(CANVAS)
    ax.set_facecolor(CANVAS)
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    ax.axis("off")
    fig.subplots_adjust(left=0, right=1, bottom=0, top=1)
    return fig, ax


def title(ax, text, y=93.0, x=50.0, size=19, color=INK):
    ax.text(x, y, text, ha="center", va="center", fontsize=size, color=color,
            fontfamily=SANS, fontweight="bold", zorder=6)


def note(ax, x, y, text, color=INK, size=14, ha="left", weight="bold", family=SANS):
    ax.text(x, y, text, ha=ha, va="center", fontsize=size, color=color,
            fontfamily=family, fontweight=weight, zorder=6)


def band(ax, x0, y, w, h, face, edge, lw=2.4, zorder=1):
    ax.add_patch(Rectangle((x0, y), w, h, facecolor=face, edgecolor=edge,
                           linewidth=lw, zorder=zorder, joinstyle="miter"))


def lines(ax, rows, x=6.0, y_top=80.0, dy=5.6, size=14.0):
    """고정폭 텍스트 줄 목록. rows: [(text, color, weight)]. 반환: y 좌표 리스트."""
    ys = []
    for i, (text, color, weight) in enumerate(rows):
        y = y_top - i * dy
        ys.append(y)
        ax.text(x, y, text, ha="left", va="center", fontsize=size, color=color,
                fontfamily=MONO, fontweight=weight, zorder=4)
    return ys


def cell(ax, x, y, w, h, text, face="#ffffff", edge=INK, tcol=INK, fs=12.5,
         weight="normal", lw=2.0):
    ax.add_patch(Rectangle((x, y), w, h, facecolor=face, edgecolor=edge,
                           linewidth=lw, joinstyle="miter", zorder=2))
    if text != "":
        ax.text(x + w / 2, y + h / 2, str(text), ha="center", va="center",
                fontsize=fs, color=tcol, fontfamily=MONO, fontweight=weight, zorder=3)


def table(ax, x0, y_top, headers, rows, widths, rh=5.2, fs=12.5, label=None,
          header_face=PRIMARY_FILL, row_styles=None, label_color=INK, label_size=15):
    """격자 표를 그린다.

    row_styles: {row_index: (face, edge, text_color, weight)} — 강조할 행만 지정.
    반환: (오른쪽 x, 아래쪽 y).
    """
    row_styles = row_styles or {}
    xs = [x0]
    for w in widths:
        xs.append(xs[-1] + w)
    for j, h in enumerate(headers):
        cell(ax, xs[j], y_top - rh, widths[j], rh, h, face=header_face, edge=INK,
             tcol=INK, fs=fs, weight="bold", lw=2.2)
    for i, r in enumerate(rows):
        face, edge, tcol, weight = row_styles.get(i, ("#ffffff", INK, INK, "normal"))
        y = y_top - rh * (i + 2)
        for j, v in enumerate(r):
            cell(ax, xs[j], y, widths[j], rh, v, face=face, edge=edge, tcol=tcol,
                 fs=fs, weight=weight)
    if label:
        ax.text(x0, y_top + 2.0, label, ha="left", va="bottom", fontsize=label_size,
                color=label_color, fontfamily=SANS, fontweight="bold", zorder=6)
    return xs[-1], y_top - rh * (len(rows) + 1)


def arrow(ax, x1, y1, x2, y2, color=INK, lw=2.6, style="-|>", ms=16, zorder=5):
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle=style,
                                 mutation_scale=ms, linewidth=lw, color=color,
                                 zorder=zorder, shrinkA=0, shrinkB=0))


def box(ax, x, y, w, h, text, face="#ffffff", edge=INK, tcol=INK, fs=14,
        weight="bold", lw=2.6, family=SANS):
    ax.add_patch(Rectangle((x, y), w, h, facecolor=face, edgecolor=edge,
                           linewidth=lw, joinstyle="miter", zorder=2))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs,
            color=tcol, fontfamily=family, fontweight=weight, zorder=3,
            linespacing=1.5)


def save(fig, out_dir: Path, state: str):
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / f"{state}.webp"
    fig.savefig(path, format="webp", facecolor=CANVAS, dpi=DPI)
    plt.close(fig)
    print("saved", path.name)
