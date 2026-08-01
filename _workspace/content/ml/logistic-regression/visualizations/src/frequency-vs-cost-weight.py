import sys; from pathlib import Path
sys.path.insert(0,"/Users/hobongs/Desktop/SsenbAI/tools/viz")
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from vizstyle import CANVAS, INK, PRIMARY, MUTED, FAINT, ORANGE, PRIMARY_FILL, ORANGE_FILL, L
OUT = Path("/Users/hobongs/Desktop/SsenbAI/_workspace/content/ml/logistic-regression/visualizations")
from PIL import Image
from matplotlib.patches import Rectangle, Circle
import numpy as np

VID = "frequency-vs-cost-weight"

def render(state):
    fig, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    fig.patch.set_facecolor(CANVAS); ax.set_facecolor(CANVAS)
    ax.axis("off")
    ax.set_xlim(0, 12.8); ax.set_ylim(0, 7.2)

    ax.text(6.4, 6.85, L("빈도 균형은 비즈니스 비용이 아닙니다",
                         "Frequency balance is not business cost"),
            ha="center", va="center", fontsize=22, color=INK, fontweight="bold")

    # divider
    ax.plot([6.4, 6.4], [0.7, 6.2], color=FAINT, lw=2.0, ls="--", zorder=1)

    # ---------------- LEFT: class-frequency balance beam ----------------
    ax.text(3.1, 6.15, L("근거 A: 클래스 빈도", "Source A: class frequency"), ha="center", va="center",
            fontsize=18, color=INK, fontweight="bold")

    piv_x, piv_y = 3.1, 3.15
    beam_hw = 2.35
    # tilt: negatives (8) heavier -> left side down. Small deterministic tilt.
    ang = np.radians(-9)
    dx = beam_hw * np.cos(ang); dy = beam_hw * np.sin(ang)
    lx, ly = piv_x - dx, piv_y - dy
    rx, ry = piv_x + dx, piv_y + dy
    # beam
    ax.plot([lx, rx], [ly, ry], color=INK, lw=3.0, zorder=3, solid_capstyle="round")
    # pivot triangle
    ax.add_patch(plt.Polygon([[piv_x - 0.35, piv_y - 0.9], [piv_x + 0.35, piv_y - 0.9],
                              [piv_x, piv_y]], closed=True, facecolor=MUTED,
                             edgecolor=INK, linewidth=1.6, zorder=2))
    # pans
    for px, py, n, face, edge, name in [
        (lx, ly, 8, FAINT, INK, L("음성", "negatives")),
        (rx, ry, 2, ORANGE_FILL, ORANGE, L("양성", "positives")),
    ]:
        ax.plot([px, px], [py, py - 0.55], color=INK, lw=1.6, zorder=3)
        pan_y = py - 0.55
        ax.plot([px - 0.55, px + 0.55], [pan_y, pan_y], color=INK, lw=2.4, zorder=3)
        # stack disks for count
        for j in range(n):
            row = j // 4; col = j % 4
            cxj = px - 0.42 + col * 0.28
            cyj = pan_y - 0.22 - row * 0.34
            ax.add_patch(Circle((cxj, cyj), 0.13, facecolor=face, edgecolor=edge,
                                linewidth=1.8, zorder=4))
        ax.text(px, py + 0.35, L("%s: %d개", "%s: %d") % (name, n), ha="center", va="center",
                fontsize=16, color=edge, fontweight="bold")

    ax.text(3.1, 1.35, L("balanced 가중치", "balanced weights"), ha="center", va="center",
            fontsize=15, color=MUTED)
    ax.text(1.7, 0.85, "neg  0.625", ha="center", va="center",
            fontsize=22, color=INK, fontweight="bold")
    ax.text(4.5, 0.85, "pos  2.5", ha="center", va="center",
            fontsize=22, color=ORANGE, fontweight="bold")

    # ---------------- RIGHT: FP/FN business cost table ----------------
    ax.text(9.7, 6.15, L("근거 B: 비즈니스 비용", "Source B: business cost"), ha="center", va="center",
            fontsize=18, color=INK, fontweight="bold")

    tx0, ty0 = 7.55, 4.65          # table top-left
    lw_col, vw_col, ch = 2.7, 1.2, 0.85    # label col width, value col width, row height
    rows = [(L("오류 유형", "error type"), L("비용", "cost")),
            (L("거짓 양성", "false positive"), "1"),
            (L("거짓 음성", "false negative"), "8")]
    for r, (a, b) in enumerate(rows):
        y = ty0 - r * ch
        header = (r == 0)
        fillA = FAINT if header else CANVAS
        ax.add_patch(Rectangle((tx0, y - ch), lw_col, ch, facecolor=fillA,
                               edgecolor=INK, linewidth=1.8, zorder=3, joinstyle="miter"))
        ax.add_patch(Rectangle((tx0 + lw_col, y - ch), vw_col, ch, facecolor=fillA,
                               edgecolor=INK, linewidth=1.8, zorder=3, joinstyle="miter"))
        ax.text(tx0 + 0.18, y - ch/2, a, ha="left", va="center",
                fontsize=16, color=INK, fontweight="bold" if header else "normal", zorder=4)
        bcol = INK if header else (ORANGE if b == "8" else INK)
        ax.text(tx0 + lw_col + vw_col/2, y - ch/2, b, ha="center", va="center",
                fontsize=16 if header else 24, color=bcol,
                fontweight="bold", zorder=4)

    ax.text(9.55, 1.15, "FP : FN  =  1 : 8", ha="center", va="center",
            fontsize=22, color=PRIMARY, fontweight="bold")

    ax.text(6.4, 0.28,
            L("클래스 빈도와 오류 비용은 서로 독립적인 입력입니다 — 혼동하지 마십시오.",
              "Class frequency and error cost are independent inputs -- do not conflate them."),
            ha="center", va="center", fontsize=16, color=INK)

    p = OUT / "frames" / VID / f"{state}.webp"
    p.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(p, format="webp", facecolor=CANVAS, dpi=100); plt.close(fig)
    assert Image.open(p).size == (1280, 720)
    print(str(p), Image.open(p).size)

render("panels")
