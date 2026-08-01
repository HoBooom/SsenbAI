#!/usr/bin/env python3
"""transformer-block-pipeline-states — 앞 다섯 절이 한 블록의 계산 파이프라인임을 4상태로.

8.6 md 설계 메모: embedding+position, QKV projection, attention weights와 V 가중합,
multi-head concat과 residual/layer norm으로 이어지는 전체 블록 — 다섯 절을 하나의
계산 파이프라인으로 묶는다.
상태(각 상태 = 파이프라인의 같은 그림에서 해당 단계만 강조):
  embed     : 1) embedding + positional encoding  (n,) -> (n, d)
  qkv       : 2) Q·K·V projection  (n, d) -> 3 x (n, d)
  attention : 3) scaled dot-product attention  softmax(QK^T/sqrt(d)) V
  stack     : 4) multi-head concat + W^O, 5) residual + layer norm -> 반복
4상태 공통 캔버스(같은 레이아웃, bbox_inches 미사용 — 크기 고정 1280x720). 프레임 안 한글 없음.
실행: tools/viz/.venv/bin/python _workspace/content/math/transformer-math/visualizations/src/transformer-block-pipeline-states.py
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]
sys.path.insert(0, str(ROOT / "tools" / "viz"))
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, Rectangle
from vizstyle import CANVAS, FAINT, INK, MUTED, ORANGE, PRIMARY, PRIMARY_FILL

OUT = Path(__file__).resolve().parent.parent / "frames" / "transformer-block-pipeline-states"
OUT.mkdir(parents=True, exist_ok=True)

BOXES = [  # (x, label lines, tag)
    (0.45, "embedding\n+ position", "1"),
    (2.95, "Q K V\nprojection", "2"),
    (5.45, "attention\nsoftmax$\\left(\\frac{QK^T}{\\sqrt{d}}\\right)V$", "3"),
    (7.95, "multi-head\nconcat $\\cdot\\, W^O$", "4"),
    (10.45, "residual +\nlayer norm", "5"),
]
BW, BH, BY = 2.0, 1.5, 2.9


def base():
    f, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    f.patch.set_facecolor(CANVAS)
    ax.set_facecolor(CANVAS)
    ax.axis("off")
    ax.set_aspect("equal")
    ax.set_xlim(0, 12.8)
    ax.set_ylim(0, 7.2)
    return f, ax


def render(name, hl, main, sub, note):
    f, ax = base()
    ax.text(6.4, 6.78, main, ha="center", va="center", fontsize=21,
            color=PRIMARY, fontweight="bold")
    ax.text(6.4, 6.26, sub, ha="center", va="center", fontsize=14.5, color=MUTED)
    for i, (x, lab, tag) in enumerate(BOXES):
        on = i in hl
        ax.add_patch(Rectangle((x, BY), BW, BH,
                               facecolor=PRIMARY_FILL if on else "#fff",
                               edgecolor=PRIMARY if on else FAINT,
                               linewidth=3.0 if on else 1.8, zorder=2,
                               joinstyle="miter"))
        ax.text(x + BW / 2, BY + BH / 2, lab, ha="center", va="center",
                fontsize=11.5, color=INK if on else MUTED,
                fontweight="bold", zorder=3)
        ax.text(x + 0.22, BY + BH - 0.26, tag, ha="center", va="center",
                fontsize=12, color=PRIMARY if on else FAINT,
                fontweight="bold", zorder=3)
        if i < len(BOXES) - 1:
            ax.add_patch(FancyArrowPatch((x + BW + 0.04, BY + BH / 2),
                                         (x + BW + 0.48, BY + BH / 2),
                                         arrowstyle="-|>", mutation_scale=16,
                                         color=INK if (i in hl or i + 1 in hl) else FAINT,
                                         lw=2.4, zorder=5))
    ax.text(0.45, BY - 0.45, "token ids (n,)", ha="left", va="center",
            fontsize=12, color=MUTED, fontweight="bold")
    ax.text(12.45, BY - 0.45, "(n, d) out", ha="right", va="center",
            fontsize=12, color=MUTED, fontweight="bold")
    # repeat arc over blocks 2..5
    ax.plot([2.95, 2.95, 12.45, 12.45],
            [BY + BH + 0.25, BY + BH + 0.75, BY + BH + 0.75, BY + BH + 0.25],
            color=FAINT, lw=1.8)
    ax.text(7.7, BY + BH + 1.05, "repeat x N layers", ha="center", va="center",
            fontsize=12.5, color=MUTED)
    ax.text(6.4, 1.35, note, ha="center", va="center", fontsize=14.5,
            color=MUTED)
    f.savefig(OUT / f"{name}.webp", format="webp", facecolor=CANVAS, dpi=100)
    plt.close(f)
    print(f"rendered {name}.webp")


if __name__ == "__main__":
    render("embed", {0},
           "1)  tokens become vectors with order",
           "embedding lookup + positional encoding   (n,)  ->  (n, d)",
           "meaning vector + position vector — the input every later stage builds on")
    render("qkv", {1},
           "2)  each token splits into three roles",
           "$Q = XW_Q$,   $K = XW_K$,   $V = XW_V$   —   question / tag / content",
           "same X, three learned weight matrices — the raw material of attention")
    render("attention", {2},
           "3)  score, softmax, weighted sum",
           "relevance scores  ->  ratios (rows sum to 1)  ->  blend of V vectors",
           "each token rewrites itself as a mix of the tokens it attends to")
    render("stack", {3, 4},
           "4)  many heads, then keep it stable and repeat",
           "concat head outputs, mix with $W^O$, add x back, normalize — then next layer",
           "multi-head sees many relations at once; residual + layer norm let N layers stack")
