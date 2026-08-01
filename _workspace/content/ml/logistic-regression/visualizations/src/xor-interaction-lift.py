import sys; from pathlib import Path
sys.path.insert(0,"/Users/hobongs/Desktop/SsenbAI/tools/viz")
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from vizstyle import CANVAS, INK, PRIMARY, MUTED, FAINT, ORANGE, PRIMARY_FILL, ORANGE_FILL, L
OUT = Path("/Users/hobongs/Desktop/SsenbAI/_workspace/content/ml/logistic-regression/visualizations")
from PIL import Image
import numpy as np
from mpl_toolkits.mplot3d import Axes3D  # noqa: F401

VID = "xor-interaction-lift"

# XOR points, labels, and interaction coordinate x1*x2
PTS = np.array([[0, 0], [0, 1], [1, 0], [1, 1]], dtype=float)
LAB = np.array([0, 1, 1, 0])
INTER = PTS[:, 0] * PTS[:, 1]  # -> [0, 0, 0, 1]


def render_flat():
    fig, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    fig.patch.set_facecolor(CANVAS); ax.set_facecolor(CANVAS)

    c1 = LAB == 1; c0 = LAB == 0
    ax.scatter(PTS[c1, 0], PTS[c1, 1], s=560, facecolor=PRIMARY, edgecolors=INK,
               linewidths=2, zorder=5, label=L("클래스 1", "class 1"))
    ax.scatter(PTS[c0, 0], PTS[c0, 1], s=560, facecolor="white", edgecolors=INK,
               linewidths=2, zorder=5, label=L("클래스 0", "class 0"))

    ax.set_xlim(-0.6, 1.6); ax.set_ylim(-0.6, 1.6); ax.set_aspect("equal")
    ax.set_xlabel("$x_1$", fontsize=18, color=INK)
    ax.set_ylabel("$x_2$", fontsize=18, color=INK)
    ax.set_xticks([0, 1]); ax.set_yticks([0, 1])
    ax.tick_params(labelsize=15, colors=INK)
    ax.grid(True, color=FAINT, lw=0.9, zorder=0)
    ax.legend(fontsize=15, loc="upper right", framealpha=0.95)
    ax.set_title(L("평평한 $(x_1,x_2)$ 평면: 직선으로는 XOR를 나눌 수 없습니다",
                   "Flat $(x_1,x_2)$ plane: no straight line separates XOR"),
                 fontsize=20, color=INK, fontweight="bold", pad=12)
    ax.text(-0.5, 1.42, L("2D에서:  선형 분리 불가능", "in 2D:  not linearly separable"),
            fontsize=22, fontweight="bold", color=INK,
            bbox=dict(boxstyle="round,pad=0.3", fc="white", ec=INK, lw=1.6), zorder=8)

    p = OUT / "frames" / VID / "flat.webp"
    p.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(p, format="webp", facecolor=CANVAS, dpi=100); plt.close(fig)
    assert Image.open(p).size == (1280, 720)
    print(str(p), Image.open(p).size)


def render_lifted():
    fig = plt.figure(figsize=(12.8, 7.2), dpi=100)
    fig.patch.set_facecolor(CANVAS)
    ax = fig.add_subplot(111, projection="3d")
    ax.set_facecolor(CANVAS)
    fig.subplots_adjust(left=0.0, right=0.97, top=0.90, bottom=0.10)

    # Translucent separating plane in the expanded (x1, x2, x1*x2) space.
    # A purely horizontal plane cannot separate the x1*x2 lift of XOR, so we use
    # the true separating sheet z = (x1 + x2 - 0.5)/3  (from w=(1,1,-3), b=-0.5):
    # class 1 points fall below it, class 0 points sit above it.
    gx = np.linspace(-0.25, 1.25, 12)
    GX, GY = np.meshgrid(gx, gx)
    GZ = (GX + GY - 0.5) / 3.0
    ax.plot_surface(GX, GY, GZ, color=PRIMARY, alpha=0.20, zorder=1,
                    edgecolor=PRIMARY, linewidth=0.4, shade=False)

    # stems from floor to each point
    for (x, y), zi in zip(PTS, INTER):
        ax.plot([x, x], [y, y], [0, zi], color=FAINT, lw=1.6, zorder=2)

    c1 = LAB == 1; c0 = LAB == 0
    ax.scatter(PTS[c1, 0], PTS[c1, 1], INTER[c1], s=340, facecolor=PRIMARY,
               edgecolors=INK, linewidths=2, depthshade=False, zorder=6,
               label=L("클래스 1", "class 1"))
    ax.scatter(PTS[c0, 0], PTS[c0, 1], INTER[c0], s=340, facecolor="white",
               edgecolors=INK, linewidths=2, depthshade=False, zorder=6,
               label=L("클래스 0", "class 0"))

    ax.set_xlabel("$x_1$", fontsize=17, color=INK, labelpad=10)
    ax.set_ylabel("$x_2$", fontsize=17, color=INK, labelpad=10)
    ax.set_zlabel(L("$x_1 x_2$ (상호작용)", "$x_1 x_2$ (interaction)"),
                  fontsize=16, color=INK, labelpad=10)
    ax.set_xticks([0, 1]); ax.set_yticks([0, 1]); ax.set_zticks([0, 0.5, 1])
    ax.tick_params(labelsize=13, colors=INK)
    ax.set_zlim(0, 1.05)
    ax.view_init(elev=22, azim=-52)
    ax.legend(fontsize=15, loc="upper left", bbox_to_anchor=(0.02, 0.82),
              framealpha=0.95)

    fig.text(0.5, 0.95, L("$x_1 x_2$로 올리면: 이제 평면 하나가 두 클래스를 나눕니다",
                          "Lift to $x_1 x_2$: now a plane separates the two classes"),
             ha="center", va="top", fontsize=20, color=INK, fontweight="bold")
    fig.text(0.04, 0.12,
             L("클래스 1은 면 아래, 클래스 0은 면 위\n$\\Rightarrow$ 선형 분리 가능",
               "class 1 below the sheet, class 0 above\n$\\Rightarrow$ linearly separable"),
             ha="left", va="bottom", fontsize=15, fontweight="bold", color=INK,
             bbox=dict(boxstyle="round,pad=0.35", fc="white", ec=INK, lw=1.4))

    p = OUT / "frames" / VID / "lifted.webp"
    p.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(p, format="webp", facecolor=CANVAS, dpi=100); plt.close(fig)
    assert Image.open(p).size == (1280, 720)
    print(str(p), Image.open(p).size)


render_flat()
render_lifted()
