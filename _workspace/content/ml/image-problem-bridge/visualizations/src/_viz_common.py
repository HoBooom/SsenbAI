"""16장 이미지 문제 브리지 — 시각자료 공용 헬퍼 (matplotlib frames).

- 크기 고정 1280x720: figsize=(12.8,7.2), dpi=100, savefig(webp, dpi=100), bbox_inches 미지정.
- 좌표계: xlim(0,16)·ylim(0,9)·aspect equal → 정사각형이 정사각형으로, 프레임을 정확히 채움.
- 팔레트(tools/viz/vizstyle.py 정합): 화이트 캔버스·잉크·단일 블루/오렌지.
- 프레임 안 한글 금지 — ASCII·수식($..$ mathtext)·영문 도메인어만. 한글 해설은 visual.body_md(HTML).
- 데이터는 각 viz 파일 내 하드코딩(결정론). 이 모듈은 팔레트·그리기 원시요소만 제공.
실행: 각 {viz_id}.py를 직접 실행하면 frames/{viz_id}/{state}.webp가 재생성된다.
"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyArrowPatch, Circle, Polygon

plt.rcParams["font.family"] = "DejaVu Sans"
plt.rcParams["axes.unicode_minus"] = False

CANVAS = "#ffffff"; INK = "#1a1a1a"
PRIMARY = "#0066cc"; PRIMARY_FILL = "#dbe9fb"
ORANGE = "#e8730c"; ORANGE_FILL = "#fce4cf"
MUTED = "#6b7280"; FAINT = "#d3d8e0"


def newfig():
    f, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    f.patch.set_facecolor(CANVAS); ax.set_facecolor(CANVAS)
    ax.set_xlim(0, 16); ax.set_ylim(0, 9)
    ax.set_aspect("equal"); ax.axis("off")
    return f, ax


def save(f, viz_id, state):
    d = os.path.join(os.path.dirname(__file__), "..", "frames", viz_id)
    os.makedirs(d, exist_ok=True)
    p = os.path.join(d, state + ".webp")
    f.savefig(p, format="webp", dpi=100, facecolor=CANVAS)
    plt.close(f)
    print("saved", viz_id, state)


def box(ax, x, y, w, h, edge=INK, face="none", lw=2.6, ls="-", z=2, alpha=1.0):
    ax.add_patch(Rectangle((x, y), w, h, facecolor=face, edgecolor=edge,
                 linewidth=lw, linestyle=ls, zorder=z, alpha=alpha, joinstyle="miter"))


def cell(ax, x, y, val, s=1.0, face="#ffffff", edge=INK, tcol=INK, lw=2.0, fs=20, bold=True):
    ax.add_patch(Rectangle((x, y), s, s, facecolor=face, edgecolor=edge,
                 linewidth=lw, zorder=2, joinstyle="miter"))
    if val is not None and val != "":
        ax.text(x + s / 2, y + s / 2, str(val), ha="center", va="center",
                fontsize=fs, color=tcol, fontweight="bold" if bold else "normal", zorder=3)


def text(ax, x, y, s, fs=20, col=INK, ha="left", va="center", bold=False, z=4, mono=False):
    kw = {}
    if mono:
        kw["family"] = "monospace"
    ax.text(x, y, s, fontsize=fs, color=col, ha=ha, va=va,
            fontweight="bold" if bold else "normal", zorder=z, **kw)


def title(ax, s, sub=None):
    ax.text(0.4, 8.55, s, fontsize=25, color=INK, ha="left", va="center", fontweight="bold", zorder=5)
    if sub:
        ax.text(0.4, 7.95, sub, fontsize=16, color=MUTED, ha="left", va="center", zorder=5)


def arrow(ax, x1, y1, x2, y2, col=INK, lw=2.4, z=3, style="-|>", ms=14):
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle=style,
                 mutation_scale=ms, color=col, lw=lw, zorder=z, shrinkA=0, shrinkB=0))


def chip(ax, x, y, label, face=PRIMARY_FILL, edge=PRIMARY, tcol=INK, w=2.6, h=0.7, fs=16, bold=True):
    ax.add_patch(Rectangle((x, y), w, h, facecolor=face, edgecolor=edge, linewidth=2.0,
                 zorder=3, joinstyle="miter"))
    ax.text(x + w / 2, y + h / 2, label, ha="center", va="center", fontsize=fs,
            color=tcol, fontweight="bold" if bold else "normal", zorder=4)


def bar(ax, x, y, w, h, face=PRIMARY, edge=INK, lw=1.6):
    ax.add_patch(Rectangle((x, y), w, h, facecolor=face, edgecolor=edge, linewidth=lw,
                 zorder=2, joinstyle="miter"))
