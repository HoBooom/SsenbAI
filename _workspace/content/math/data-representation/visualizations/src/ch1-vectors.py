"""embedding-analogy — 2D 벡터 연산: king 벡터에서 man을 빼고 woman을 더하면 queen 벡터.
tip-to-tail(성분별 벡터 뺄셈·덧셈)을 정지 상태 3개로. 프레임 안 텍스트는 ASCII만.

§6 code 블록과 좌표 100% 공유(가짜 그림 아님):
  king=(3,1)  man=(1,1)  woman=(1,3)  queen=(3,3)  apple=(0.5,2.4)
  king - man + woman = (3,3) = queen  (정확히 일치, 거리 0)
상태:
  words    — 네 단어(+apple) 위치. 위치 = 의미.
  subtract — king 벡터(원점→king)에서 man 벡터를 뺌(-man 화살표) → 중간점.
  add      — 이어서 woman 벡터를 더함(+woman 화살표) → queen 에 착지.
"""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch
import numpy as np

plt.rcParams["font.family"] = "DejaVu Sans"

CANVAS="#ffffff"; INK="#1a1a1a"; PRIMARY="#0066cc"; ORANGE="#e8730c"
MUTED="#6b7280"; FAINT="#d3d8e0"

OUT = Path(__file__).resolve().parent.parent / "frames" / "embedding-analogy"
VEC = {
    "king":  np.array([3.0, 1.0]),
    "man":   np.array([1.0, 1.0]),
    "woman": np.array([1.0, 3.0]),
    "queen": np.array([3.0, 3.0]),
    "apple": np.array([0.5, 2.4]),
}
RESULT = VEC["king"] - VEC["man"] + VEC["woman"]   # (3,3) = queen

def _axes(axis_labels=False):
    fig, ax = plt.subplots(figsize=(12.8, 7.2), dpi=110)
    fig.patch.set_facecolor(CANVAS); ax.set_facecolor(CANVAS)
    ax.set_xlim(-0.5, 4.3); ax.set_ylim(-0.7, 3.9); ax.set_aspect("equal")
    # 정사각 격자(연한)
    for g in range(0, 5):
        ax.axhline(g, color=FAINT, lw=1.0, zorder=0)
        ax.axvline(g, color=FAINT, lw=1.0, zorder=0)
    # 원점 축(진하게) — 벡터가 원점에서 나감을 강조
    ax.axhline(0, color=MUTED, lw=1.8, zorder=1)
    ax.axvline(0, color=MUTED, lw=1.8, zorder=1)
    if axis_labels:
        ax.text(4.24, 0.06, "royalty", fontsize=17, color=MUTED, ha="right", va="bottom",
                style="italic", fontweight="bold")
        ax.text(0.08, 3.84, "gender", fontsize=17, color=MUTED, ha="left", va="top",
                style="italic", fontweight="bold")
    ax.axis("off")
    return fig, ax

def _dot(ax, name, color=INK, r=150, lab=True, dy=0.16):
    p = VEC[name]
    ax.scatter([p[0]], [p[1]], s=r, color=color, zorder=6,
               edgecolors=CANVAS, linewidths=2.0)
    if lab:
        ax.text(p[0], p[1] + dy, name, fontsize=21, color=color,
                fontweight="bold", ha="center", va="bottom", zorder=7)

def _arrow(ax, a, b, color, lw=3.4, label=None, loff=(0.0, 0.0), fs=19, ls="-"):
    ax.add_patch(FancyArrowPatch(
        (a[0], a[1]), (b[0], b[1]), arrowstyle="-|>", mutation_scale=26,
        color=color, lw=lw, linestyle=ls, shrinkA=0, shrinkB=0, zorder=5,
        joinstyle="miter", capstyle="butt"))
    if label:
        mid = (a + b) / 2
        ax.text(mid[0] + loff[0], mid[1] + loff[1], label, fontsize=fs, color=color,
                fontweight="bold", ha="center", va="center", zorder=8)

def _ref_dots(ax, names=("king", "man", "woman", "queen")):
    """연산 상태에서 단어를 옅은 앵커로 유지 (지도 감각 유지)"""
    for name in names:
        p = VEC[name]
        ax.scatter([p[0]], [p[1]], s=90, color=FAINT, zorder=2, edgecolors="none")
        ax.text(p[0], p[1] + 0.14, name, fontsize=14, color=MUTED,
                fontweight="bold", ha="center", va="bottom", zorder=2)

def _save(fig, state):
    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / f"{state}.webp", format="webp", bbox_inches="tight",
                facecolor=CANVAS, dpi=110)
    plt.close(fig)
    print(f"saved {state}.webp")

O = np.array([0.0, 0.0])

def render_words():
    fig, ax = _axes(axis_labels=True)
    for name in ("king", "man", "woman", "queen"):
        _dot(ax, name)
    _dot(ax, "apple", color=MUTED)
    _save(fig, "words")

def render_subtract():
    fig, ax = _axes(axis_labels=True)
    _ref_dots(ax, ("man", "woman", "queen"))
    # man 벡터(원점→man) 옅은 회색 — "무엇을 빼는지"
    _arrow(ax, O, VEC["man"], FAINT, lw=2.4, ls="-")
    # king 벡터(원점→king) 굵은 검정
    _arrow(ax, O, VEC["king"], INK, lw=3.6, label="king", loff=(0.28, -0.22), fs=20)
    inter = VEC["king"] - VEC["man"]   # (2,0)
    # -man (king tip 에서 man 반대 방향) 주황
    _arrow(ax, VEC["king"], inter, ORANGE, lw=3.6, label="- man", loff=(0.18, 0.26), fs=20)
    ax.scatter([inter[0]], [inter[1]], s=110, facecolors=CANVAS, edgecolors=ORANGE,
               linewidths=2.6, zorder=6)
    _save(fig, "subtract")

def render_add():
    fig, ax = _axes(axis_labels=True)
    _ref_dots(ax, ("man", "woman"))
    # woman 벡터(원점→woman) 옅은 — "무엇을 더하는지"
    _arrow(ax, O, VEC["woman"], FAINT, lw=2.4)
    inter = VEC["king"] - VEC["man"]
    # king · -man 맥락 유지(약간 얇게)
    _arrow(ax, O, VEC["king"], INK, lw=3.0, label="king", loff=(0.28, -0.22), fs=18)
    _arrow(ax, VEC["king"], inter, ORANGE, lw=3.0, label="- man", loff=(0.16, 0.24), fs=18)
    # +woman (inter → queen) 파랑
    _arrow(ax, inter, RESULT, PRIMARY, lw=3.8, label="+ woman", loff=(0.42, 0.0), fs=20)
    # queen 착지 강조
    ax.scatter([RESULT[0]], [RESULT[1]], s=430, facecolors="none",
               edgecolors=PRIMARY, linewidths=3.0, zorder=7)
    _dot(ax, "queen", color=PRIMARY, r=170, dy=0.20)
    # 하단 식(ASCII) — 하단 중앙(빈 공간), 상단 라벨과 충돌 없음
    ax.text(0.5, 0.015, "king  -  man  +  woman  =  queen", transform=ax.transAxes,
            fontsize=20, color=PRIMARY, fontweight="bold", ha="center", va="bottom")
    _save(fig, "add")

if __name__ == "__main__":
    render_words(); render_subtract(); render_add()
    print("result = king - man + woman =", RESULT.tolist(),
          "| dist to queen =", float(np.linalg.norm(RESULT - VEC["queen"])))
