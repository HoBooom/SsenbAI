#!/usr/bin/env python3
"""residual-path-states — residual의 순전파 정보 보존과 역전파 지름길을 3상태로.

8.5 md 설계 메모: 프레임1 x가 sublayer만 통과하는 단일 경로, 프레임2 x가 sublayer와
skip path 두 갈래로 흐르는 residual 구조, 프레임3 역전파 gradient가 skip path를 통해
앞층으로 직접 전달되는 화살표 — 순전파 보존과 역전파 지름길을 같은 구조에서 연결.
본문 결속: x=[2,1] + Sublayer(x)=[0.3,-0.2] -> y=[2.3,0.8] (본문 손계산 예시).
상태:
  plain    : x -> Sublayer -> 출력이 Sublayer(x)뿐 — 입력 정보가 통째로 교체됨
  residual : skip path 추가 -> y = x + Sublayer(x)
  gradient : 역전파 — 더하기의 미분 1 덕에 gradient가 skip path로 직접 흐름
3상태 공통 캔버스(xlim/ylim 고정, bbox_inches 미사용 — 크기 고정 1280x720). 프레임 안 한글 없음.
실행: tools/viz/.venv/bin/python _workspace/content/math/transformer-math/visualizations/src/residual-path-states.py
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]
sys.path.insert(0, str(ROOT / "tools" / "viz"))
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, Rectangle
from vizstyle import CANVAS, FAINT, INK, MUTED, ORANGE, ORANGE_FILL, PRIMARY, PRIMARY_FILL

OUT = Path(__file__).resolve().parent.parent / "frames" / "residual-path-states"
OUT.mkdir(parents=True, exist_ok=True)

# shared layout coordinates (identical in all states)
XB = (1.1, 2.6)      # x box (x, y)
SB = (5.0, 2.6)      # sublayer box
PL = (8.9, 2.6)      # plus circle / output junction x
OB = (10.0, 2.6)     # y box
BW, BH = 1.7, 1.1
SKIP_Y = 4.95


def base():
    f, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    f.patch.set_facecolor(CANVAS)
    ax.set_facecolor(CANVAS)
    ax.axis("off")
    ax.set_aspect("equal")
    ax.set_xlim(0, 12.8)
    ax.set_ylim(0, 7.2)
    return f, ax


def title(ax, main, sub):
    ax.text(6.4, 6.78, main, ha="center", va="center", fontsize=22,
            color=PRIMARY, fontweight="bold")
    ax.text(6.4, 6.26, sub, ha="center", va="center", fontsize=14.5, color=MUTED)


def box(ax, xy, text, edge=INK, face="#fff", tcol=INK, fs=16, lw=2.6, w=BW, h=BH):
    ax.add_patch(Rectangle(xy, w, h, facecolor=face, edgecolor=edge,
                           linewidth=lw, zorder=2, joinstyle="miter"))
    ax.text(xy[0] + w / 2, xy[1] + h / 2, text, ha="center", va="center",
            fontsize=fs, color=tcol, fontweight="bold", zorder=3)


def arrow(ax, p0, p1, color=INK, lw=2.8, style="-|>", ls="-"):
    ax.add_patch(FancyArrowPatch(p0, p1, arrowstyle=style, mutation_scale=20,
                                 color=color, lw=lw, zorder=5, linestyle=ls))


def render_plain():
    f, ax = base()
    title(ax, "no residual:  the layer replaces everything",
          "output = Sublayer(x) — the input itself is thrown away")
    box(ax, XB, "x = [2, 1]", fs=15)
    box(ax, SB, "Sublayer", edge=MUTED, tcol=MUTED, w=2.2)
    box(ax, (OB[0], OB[1]), "[0.3, -0.2]", edge=ORANGE, face=ORANGE_FILL, fs=14, w=2.1)
    arrow(ax, (XB[0] + BW, 3.15), (SB[0] - 0.1, 3.15))
    arrow(ax, (SB[0] + 2.2, 3.15), (OB[0] - 0.1, 3.15))
    ax.text(6.4, 1.3, "if the sublayer computes something bad, the old information is gone",
            ha="center", va="center", fontsize=14.5, color=MUTED)
    f.savefig(OUT / "plain.webp", format="webp", facecolor=CANVAS, dpi=100)
    plt.close(f)
    print("rendered plain.webp")


def render_residual():
    f, ax = base()
    title(ax, "residual:  y = x + Sublayer(x)",
          "two paths — the change (below) and the skip path carrying x (above)")
    box(ax, XB, "x = [2, 1]", fs=15)
    box(ax, SB, "Sublayer", edge=MUTED, tcol=MUTED, w=2.2)
    ax.add_patch(plt.Circle((PL[0], 3.15), 0.34, facecolor=PRIMARY_FILL,
                            edgecolor=PRIMARY, linewidth=2.8, zorder=4))
    ax.text(PL[0], 3.15, "+", ha="center", va="center", fontsize=24,
            color=PRIMARY, fontweight="bold", zorder=5)
    box(ax, (10.0, 2.6), "y = [2.3, 0.8]", edge=PRIMARY, face=PRIMARY_FILL,
        fs=13.5, w=2.3)
    arrow(ax, (XB[0] + BW, 3.15), (SB[0] - 0.1, 3.15))
    arrow(ax, (SB[0] + 2.2, 3.15), (PL[0] - 0.44, 3.15))
    ax.text(8.05, 2.75, "[0.3, -0.2]", ha="center", va="center", fontsize=12.5,
            color=MUTED, fontweight="bold")
    # skip path: up, across, down into plus
    arrow(ax, (XB[0] + BW / 2, 3.8), (XB[0] + BW / 2, SKIP_Y), color=PRIMARY, style="-")
    arrow(ax, (XB[0] + BW / 2, SKIP_Y), (PL[0], SKIP_Y), color=PRIMARY, style="-")
    arrow(ax, (PL[0], SKIP_Y), (PL[0], 3.59), color=PRIMARY)
    ax.text((XB[0] + PL[0]) / 2 + 0.4, SKIP_Y + 0.33, "skip path:  x flows through unchanged",
            ha="center", va="center", fontsize=13.5, color=PRIMARY, fontweight="bold")
    arrow(ax, (PL[0] + 0.44, 3.15), (10.0 - 0.1, 3.15), color=PRIMARY)
    ax.text(6.4, 1.3, "the layer only learns the small change to add — x is never lost",
            ha="center", va="center", fontsize=14.5, color=MUTED)
    f.savefig(OUT / "residual.webp", format="webp", facecolor=CANVAS, dpi=100)
    plt.close(f)
    print("rendered residual.webp")


def render_gradient():
    f, ax = base()
    title(ax, "backprop:  gradient takes the shortcut too",
          "$\\partial y/\\partial x = 1 + \\partial\\, \\mathrm{Sublayer}/\\partial x$  —  the '1' is a direct road")
    box(ax, XB, "x", fs=17)
    box(ax, SB, "Sublayer", edge=FAINT, tcol=MUTED, w=2.2, lw=2.0)
    ax.add_patch(plt.Circle((PL[0], 3.15), 0.34, facecolor="#fff",
                            edgecolor=FAINT, linewidth=2.0, zorder=4))
    ax.text(PL[0], 3.15, "+", ha="center", va="center", fontsize=24,
            color=MUTED, fontweight="bold", zorder=5)
    box(ax, (10.0, 2.6), "y", edge=INK, fs=17, w=1.7)
    # faint forward wiring
    for p0, p1 in [((XB[0] + BW, 3.15), (SB[0] - 0.1, 3.15)),
                   ((SB[0] + 2.2, 3.15), (PL[0] - 0.44, 3.15)),
                   ((PL[0] + 0.44, 3.15), (10.0 - 0.1, 3.15))]:
        arrow(ax, p0, p1, color=FAINT, lw=2.0)
    ax.plot([XB[0] + BW / 2, XB[0] + BW / 2], [3.8, SKIP_Y], color=FAINT, lw=2.0)
    ax.plot([XB[0] + BW / 2, PL[0]], [SKIP_Y, SKIP_Y], color=FAINT, lw=2.0)
    ax.plot([PL[0], PL[0]], [SKIP_Y, 3.6], color=FAINT, lw=2.0)
    # gradient arrows (orange, right to left along skip path)
    arrow(ax, (10.85, 3.8), (10.85, SKIP_Y + 0.55), color=ORANGE, style="-")
    arrow(ax, (10.85, SKIP_Y + 0.55), (XB[0] + BW / 2, SKIP_Y + 0.55), color=ORANGE, style="-")
    arrow(ax, (XB[0] + BW / 2, SKIP_Y + 0.55), (XB[0] + BW / 2, 3.95), color=ORANGE, lw=3.2)
    ax.text(6.4, SKIP_Y + 0.88, "gradient x 1  (no shrinking, no exploding)",
            ha="center", va="center", fontsize=13.5, color=ORANGE, fontweight="bold")
    # gradient through sublayer (weaker, dashed)
    arrow(ax, (PL[0] - 0.44, 2.7), (SB[0] + 2.2, 2.7), color=ORANGE, lw=1.8,
          ls=(0, (4, 3)))
    arrow(ax, (SB[0] - 0.1, 2.7), (XB[0] + BW, 2.7), color=ORANGE, lw=1.8,
          ls=(0, (4, 3)))
    ax.text(6.4, 2.22, "gradient through the sublayer (may shrink or grow)",
            ha="center", va="center", fontsize=12.5, color=MUTED)
    ax.text(6.4, 1.1, "even after 96 layers, the loss signal still reaches the first layer",
            ha="center", va="center", fontsize=14.5, color=MUTED)
    f.savefig(OUT / "gradient.webp", format="webp", facecolor=CANVAS, dpi=100)
    plt.close(f)
    print("rendered gradient.webp")


if __name__ == "__main__":
    render_plain()
    render_residual()
    render_gradient()
