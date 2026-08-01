"""Shared render helpers for 6장 결정트리 frames.
Guarantees exactly 1280x720 webp (figsize 12.8x7.2, dpi=100, no bbox crop).
자산 안 텍스트는 한국어가 기본이다(tools/viz/DESIGN.md §3-1, 2026-07-28 전환).
화면 문자열은 `L("한국어", "english")`로 감싸 영어 원문을 숨겨 보존한다 — `VIZ_LANG=en`이면 영어.
분기 조건(`age <= 37.5`)·API 인자·순수 수치는 번역하지 않는다.
White canvas + single blue palette.
Each src/{viz_id}.py imports this and renders its states into frames/{viz_id}/{state}.webp.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[6] / "tools" / "viz"))
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyArrowPatch, Circle
from vizstyle import CANVAS, INK, PRIMARY, PRIMARY_FILL, ORANGE, ORANGE_FILL, MUTED, FAINT
from fonts import L, use_korean_font  # noqa: F401  (re-exported for src/*.py)

ROOT = Path(__file__).resolve().parent.parent  # visualizations/
use_korean_font()  # 한글 글리프 폰트 등록 — 없으면 두부(□) + 폭 계산 붕괴
plt.rcParams["axes.unicode_minus"] = False


def diagram():
    """16x9 equal-aspect diagram canvas that fills the whole 1280x720 frame."""
    fig, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    fig.patch.set_facecolor(CANVAS)
    ax.set_facecolor(CANVAS)
    ax.set_xlim(0, 16)
    ax.set_ylim(0, 9)
    ax.set_aspect("equal")
    ax.axis("off")
    fig.subplots_adjust(left=0, right=1, bottom=0, top=1)
    return fig, ax


def plot():
    """Normal labelled axes; figure is still exactly 1280x720."""
    fig, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    fig.patch.set_facecolor(CANVAS)
    ax.set_facecolor(CANVAS)
    ax.tick_params(labelsize=15, colors=INK)
    for sp in ax.spines.values():
        sp.set_color(INK)
        sp.set_linewidth(1.6)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    return fig, ax


def save(fig, viz_id, state):
    out = ROOT / "frames" / viz_id
    out.mkdir(parents=True, exist_ok=True)
    p = out / f"{state}.webp"
    fig.savefig(p, format="webp", facecolor=CANVAS, dpi=100)
    plt.close(fig)
    from PIL import Image
    w, h = Image.open(p).size
    assert (w, h) == (1280, 720), f"{viz_id}/{state} is {w}x{h}, not 1280x720"
    print(f"  {viz_id}/{state}.webp {w}x{h}")


def box(ax, x, y, w, h, face="white", edge=INK, lw=2.2, z=2):
    ax.add_patch(Rectangle((x, y), w, h, facecolor=face, edgecolor=edge,
                           linewidth=lw, zorder=z, joinstyle="miter"))


def label(ax, x, y, s, fs=16, color=INK, ha="center", va="center", bold=False, z=4):
    ax.text(x, y, s, fontsize=fs, color=color, ha=ha, va=va,
            fontweight="bold" if bold else "normal", zorder=z)


def arrow(ax, x0, y0, x1, y1, color=INK, lw=2.4, style="-|>", dashed=False, z=3):
    ap = FancyArrowPatch((x0, y0), (x1, y1), arrowstyle=style, mutation_scale=20,
                         color=color, linewidth=lw, zorder=z,
                         linestyle=(0, (5, 4)) if dashed else "solid")
    ax.add_patch(ap)


def node(ax, cx, cy, w, h, title, sub, face="white", edge=INK, dim=False):
    """Small tree node card centered at (cx,cy). 좁은 자리이므로 짧은 라벨만."""
    a = 0.35 if dim else 1.0
    box(ax, cx - w / 2, cy - h / 2, w, h, face=face, edge=edge, lw=2.4)
    ax.patches[-1].set_alpha(a)
    label(ax, cx, cy + h * 0.18, title, fs=15, bold=True,
          color=(MUTED if dim else INK))
    if sub:
        label(ax, cx, cy - h * 0.24, sub, fs=13, color=(MUTED if dim else INK))
