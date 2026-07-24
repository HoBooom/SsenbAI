"""exposure-vs-purchase-log — purchase ledger != exposure log; ranking needs
shown-candidates + position logs.
A session screen shows 5 product cards A..E in positions 1..5; product C is clicked+purchased.
2 states:
  transaction-ledger : only the 1 purchased product (C) is a row; the other 4 candidates are
                       dashed "unknown / not logged" ghost cards.
  exposure-log       : same session as an exposure/click/purchase log -> all 5 candidates
                       with position and action recorded.
Each 1280x720, no Hangul, deterministic.
"""
import sys, os
sys.path.insert(0, "/Users/hobongs/Desktop/SsenbAI/tools/viz")
from vizstyle import CANVAS, INK, PRIMARY, PRIMARY_FILL, ORANGE, ORANGE_FILL, MUTED, FAINT
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
plt.rcParams["font.family"] = "DejaVu Sans"

OUT = "/Users/hobongs/Desktop/SsenbAI/_workspace/content/ml/problem-design/visualizations/frames/exposure-vs-purchase-log"
os.makedirs(OUT, exist_ok=True)

# product, position, action
PRODUCTS = [
    ("A", 1, "shown"),
    ("B", 2, "shown"),
    ("C", 3, "click+purchase"),
    ("D", 4, "shown"),
    ("E", 5, "shown"),
]
PURCHASED = "C"


def canvas():
    f = plt.figure(figsize=(12.8, 7.2), dpi=100)
    f.patch.set_facecolor(CANVAS)
    ax = f.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 1280); ax.set_ylim(0, 720)
    ax.set_facecolor(CANVAS); ax.axis("off")
    return f, ax


def save(f, name):
    p = os.path.join(OUT, name)
    f.savefig(p, format="webp", dpi=100, facecolor=CANVAS)
    plt.close(f)
    print("saved", p)


def render(active):
    f, ax = canvas()
    ax.text(640, 686, "One session, two different logs",
            ha="center", va="center", fontsize=25, fontweight="bold", color=INK)

    # ---- left: the session screen with 5 product cards ----
    ax.text(80, 640, "Session screen", ha="left", va="center",
            fontsize=17, fontweight="bold", color=INK)
    ax.add_patch(Rectangle((70, 150), 470, 470, facecolor="#f7f8fa",
                           edgecolor=INK, linewidth=2.4, joinstyle="miter"))
    cy = 540
    for pid, pos, act in PRODUCTS:
        purchased = (pid == PURCHASED)
        edge = PRIMARY if purchased else INK
        face = PRIMARY_FILL if purchased else "#ffffff"
        ax.add_patch(Rectangle((100, cy - 32), 410, 64, facecolor=face, edgecolor=edge,
                               linewidth=(3.0 if purchased else 2.0), joinstyle="miter"))
        ax.text(120, cy, "pos %d" % pos, ha="left", va="center", fontsize=14,
                fontweight="bold", color=MUTED)
        ax.text(215, cy, "product %s" % pid, ha="left", va="center", fontsize=17,
                fontweight="bold", color=INK)
        tag = "PURCHASED" if purchased else "shown"
        ax.text(495, cy, tag, ha="right", va="center", fontsize=13,
                fontweight="bold", color=(PRIMARY if purchased else MUTED))
        cy -= 78

    # ---- right: the log ----
    TX = 620
    if active == "transaction-ledger":
        title = "Transaction ledger"
        sub = "records only completed purchases"
    else:
        title = "Exposure log"
        sub = "records every shown candidate + position + action"
    ax.text(TX, 640, title, ha="left", va="center", fontsize=18,
            fontweight="bold", color=PRIMARY)
    ax.text(TX, 612, sub, ha="left", va="center", fontsize=13, color=MUTED)

    # header
    ax.text(TX + 20, 560, "product", ha="left", va="center", fontsize=14,
            fontweight="bold", color=INK)
    ax.text(TX + 200, 560, "position", ha="left", va="center", fontsize=14,
            fontweight="bold", color=INK)
    ax.text(TX + 360, 560, "action", ha="left", va="center", fontsize=14,
            fontweight="bold", color=INK)
    ax.plot([TX, TX + 590], [542, 542], color=INK, linewidth=1.6)

    ry = 512
    if active == "transaction-ledger":
        for pid, pos, act in PRODUCTS:
            if pid == PURCHASED:
                ax.add_patch(Rectangle((TX, ry - 26), 590, 52, facecolor=PRIMARY_FILL,
                                       edgecolor=PRIMARY, linewidth=2.4, joinstyle="miter"))
                ax.text(TX + 20, ry, "product C", ha="left", va="center", fontsize=16,
                        fontweight="bold", color=INK)
                ax.text(TX + 200, ry, "-", ha="left", va="center", fontsize=16, color=MUTED)
                ax.text(TX + 360, ry, "purchase", ha="left", va="center", fontsize=16,
                        fontweight="bold", color=PRIMARY)
                ry -= 66
        # ghost dashed unknown cards for the other 4
        ry -= 6
        ax.text(TX, ry + 4, "the other 4 candidates: no row -> unknown", ha="left",
                va="center", fontsize=13, color=ORANGE, fontweight="bold")
        ry -= 40
        gx = TX
        for pid, pos, act in PRODUCTS:
            if pid == PURCHASED:
                continue
            ax.add_patch(Rectangle((gx, ry - 26), 135, 52, facecolor="#ffffff",
                                   edgecolor=FAINT, linewidth=2.0, linestyle=(0, (4, 3)),
                                   joinstyle="miter"))
            ax.text(gx + 67, ry + 6, pid, ha="center", va="center", fontsize=15,
                    fontweight="bold", color=FAINT)
            ax.text(gx + 67, ry - 12, "unknown", ha="center", va="center", fontsize=11,
                    color=FAINT)
            gx += 150
    else:
        for pid, pos, act in PRODUCTS:
            purchased = (pid == PURCHASED)
            if purchased:
                ax.add_patch(Rectangle((TX, ry - 26), 590, 52, facecolor=PRIMARY_FILL,
                                       edgecolor=PRIMARY, linewidth=2.2, joinstyle="miter"))
            col = PRIMARY if purchased else INK
            ax.text(TX + 20, ry, "product %s" % pid, ha="left", va="center", fontsize=16,
                    fontweight="bold", color=INK)
            ax.text(TX + 200, ry, "pos %d" % pos, ha="left", va="center", fontsize=16, color=INK)
            ax.text(TX + 360, ry, act, ha="left", va="center", fontsize=16,
                    fontweight="bold", color=col)
            ry -= 62
        ax.text(TX, ry + 2, "all 5 candidates logged -> ranking is learnable",
                ha="left", va="center", fontsize=13, color=PRIMARY, fontweight="bold")
    save(f, active + ".webp")


for st in ["transaction-ledger", "exposure-log"]:
    render(st)
