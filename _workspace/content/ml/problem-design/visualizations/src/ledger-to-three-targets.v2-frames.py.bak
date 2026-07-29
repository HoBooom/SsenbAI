"""ledger-to-three-targets — same transaction ledger yields regression & classification
targets, but ranking needs a campaign candidate group.
Left: 4 customers C1..C4 with purchase/return events on a timeline, a "now" line and a
highlighted future-30d window. Right: the target table for the active state.
Note taught: a full return lowers net spend but does NOT erase the purchase event.
3 states: regression, classification, ranking. Each 1280x720, no Hangul, deterministic.
"""
import sys, os
sys.path.insert(0, "/Users/hobongs/Desktop/SsenbAI/tools/viz")
from vizstyle import CANVAS, INK, PRIMARY, PRIMARY_FILL, ORANGE, ORANGE_FILL, MUTED, FAINT
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyArrowPatch
plt.rcParams["font.family"] = "DejaVu Sans"

OUT = "/Users/hobongs/Desktop/SsenbAI/_workspace/content/ml/problem-design/visualizations/frames/ledger-to-three-targets"
os.makedirs(OUT, exist_ok=True)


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


def box(ax, x, y, w, h, edge, face, lw=2.4):
    ax.add_patch(Rectangle((x, y), w, h, facecolor=face, edgecolor=edge,
                           linewidth=lw, joinstyle="miter", zorder=2))


# Fixed ledger. Each customer: past event(s) + future-30d event(s).
# event = (day, amount, kind)  kind: "P"=purchase, "R"=return
# net_spend = future-window net; made_purchase = 1 if any purchase event in window.
CUST = [
    ("C1", [(-18, +50, "P")], [(+8, +120, "P")],            120, 1),
    ("C2", [(-10, +40, "P")], [(+6, +90, "P"), (+20, -90, "R")], 0, 1),  # full return
    ("C3", [(-22, +70, "P")], [],                             0, 0),      # no future purchase
    ("C4", [(-6, +30, "P")],  [(+15, +60, "P")],             60, 1),
]

# timeline geometry
TL_X0, TL_X1 = 90, 620          # timeline pixel span
DAY_MIN, DAY_MAX = -30, 30
NOW_DAY = 0
ROW_Y = {"C1": 560, "C2": 460, "C3": 360, "C4": 260}


def day2x(d):
    return TL_X0 + (d - DAY_MIN) / (DAY_MAX - DAY_MIN) * (TL_X1 - TL_X0)


def render(active):
    f, ax = canvas()
    ax.text(640, 686, "One ledger -> three different targets",
            ha="center", va="center", fontsize=25, fontweight="bold", color=INK)

    # --- left: timeline panel ---
    ax.text(TL_X0, 640, "Event ledger (days)", ha="left", va="center",
            fontsize=17, fontweight="bold", color=INK)
    # future-30d window shading
    fx0, fx1 = day2x(0), day2x(30)
    ax.add_patch(Rectangle((fx0, 210), fx1 - fx0, 380, facecolor="#eef4fb",
                           edgecolor="none", zorder=0))
    ax.text((fx0 + fx1) / 2, 200, "future 30d window", ha="center", va="center",
            fontsize=13, color=PRIMARY, fontweight="bold")
    # now line
    nx = day2x(NOW_DAY)
    ax.plot([nx, nx], [225, 600], color=INK, linewidth=2.2, linestyle=(0, (4, 3)), zorder=1)
    ax.text(nx, 610, "now", ha="center", va="center", fontsize=13, color=INK, fontweight="bold")

    for cid, past, fut, net, mp in CUST:
        y = ROW_Y[cid]
        # baseline
        ax.plot([TL_X0, TL_X1], [y, y], color=FAINT, linewidth=2.0, zorder=1)
        ax.text(TL_X0 - 12, y, cid, ha="right", va="center", fontsize=17,
                fontweight="bold", color=INK)
        for (d, amt, kind) in past + fut:
            x = day2x(d)
            is_future = d > 0
            if kind == "P":
                col = PRIMARY if is_future else MUTED
                fill = PRIMARY_FILL if is_future else "#eeeeee"
                mark = "+%d" % amt
            else:
                col = ORANGE if is_future else MUTED
                fill = ORANGE_FILL if is_future else "#eeeeee"
                mark = "%d" % amt  # already negative
            # highlight logic per state
            emph = False
            if active == "regression" and is_future:
                emph = True
            if active == "classification" and is_future and kind == "P":
                emph = True
            lw = 3.0 if emph else 2.0
            box(ax, x - 20, y - 16, 40, 32, col if is_future else FAINT, fill, lw=lw)
            ax.text(x, y, mark, ha="center", va="center", fontsize=13,
                    fontweight="bold", color=(col if is_future else MUTED))
    # note
    ax.text(TL_X0, 150, "P=purchase  R=return.  A full return lowers net spend",
            ha="left", va="center", fontsize=13, color=MUTED)
    ax.text(TL_X0, 126, "but does NOT erase the purchase event (see C2).",
            ha="left", va="center", fontsize=13, color=MUTED)

    # --- right: target table ---
    TX = 720
    box(ax, TX, 210, 470, 380, INK, "#ffffff", lw=2.8)
    if active == "regression":
        title = "Regression target"
        sub = "future 30d net_spend (GBP)"
        col2 = "net_spend"
        rows = [(c[0], "%d" % c[3]) for c in CUST]
        hi = None
    elif active == "classification":
        title = "Classification target"
        sub = "future 30d valid purchase (0/1)"
        col2 = "made_purchase"
        rows = [(c[0], "%d" % c[4]) for c in CUST]
        hi = None
    else:  # ranking
        title = "Ranking output"
        sub = "candidate group, priority by net_spend"
        col2 = "net_spend"
        # candidate group = C1, C2, C4 (C3 not a campaign candidate)
        grp = [c for c in CUST if c[0] in ("C1", "C2", "C4")]
        grp = sorted(grp, key=lambda c: -c[3])
        rows = [("#%d %s" % (i + 1, c[0]), "%d" % c[3]) for i, c in enumerate(grp)]
        hi = 0

    ax.text(TX + 24, 560, title, ha="left", va="center", fontsize=20,
            fontweight="bold", color=PRIMARY)
    ax.text(TX + 24, 530, sub, ha="left", va="center", fontsize=14, color=MUTED)
    # header row
    ax.text(TX + 40, 490, "customer" if active != "ranking" else "rank",
            ha="left", va="center", fontsize=15, fontweight="bold", color=INK)
    ax.text(TX + 300, 490, col2, ha="left", va="center", fontsize=15,
            fontweight="bold", color=INK)
    ax.plot([TX + 20, TX + 450], [472, 472], color=INK, linewidth=1.6)
    ry = 440
    for i, (a, b) in enumerate(rows):
        emph = (hi is not None and i == hi)
        if emph:
            ax.add_patch(Rectangle((TX + 20, ry - 20), 430, 40, facecolor=PRIMARY_FILL,
                                   edgecolor="none", zorder=1))
        ax.text(TX + 40, ry, a, ha="left", va="center", fontsize=17,
                fontweight="bold", color=INK)
        ax.text(TX + 300, ry, b, ha="left", va="center", fontsize=17,
                fontweight="bold", color=(PRIMARY if emph else INK))
        ry -= 52
    if active == "ranking":
        ax.text(TX + 24, 232, "C3 excluded: not in candidate group",
                ha="left", va="center", fontsize=13, color=ORANGE, fontweight="bold")
    save(f, active + ".webp")


for st in ["regression", "classification", "ranking"]:
    render(st)
