"""events-to-one-row — 2 states (training-row, serving-row).

Learning point: many raw event rows for one trip collapse into ONE prediction
row keyed by trip_id x pickup_time. Post-outcome fields (DOLocationID,
total_amount) are TARGET-only in training and FORBIDDEN as serving inputs.

Deterministic: fixed hardcoded trip, no randomness. English labels only
(NO Hangul inside the rendered image). Each state -> a separate 1280x720 webp.
Render with the viz venv python:
  tools/viz/.venv/bin/python src/events-to-one-row.py
"""
import sys, os
sys.path.insert(0, "/Users/hobongs/Desktop/SsenbAI/tools/viz")
from vizstyle import CANVAS, INK, PRIMARY, PRIMARY_FILL, ORANGE, ORANGE_FILL, MUTED, FAINT
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyArrowPatch

OUT = os.path.join(os.path.dirname(__file__), "..", "frames", "events-to-one-row")
os.makedirs(OUT, exist_ok=True)

# ---- fixed trip (hardcoded, deterministic) -------------------------------
TRIP_ID = "T-8842"
PICKUP_TIME = "08:12"
# left event cards: (header, [ (field, avail_time) ... ] )
EVENTS = [
    ("1  pickup   @ 08:12", [("pickup_time = 08:12", "08:12"),
                             ("PULocationID = 142", "08:12"),
                             ("passenger_count = 2", "08:12")]),
    ("2  ride     (running)", [("(meter running)", "-")]),
    ("3  dropoff  @ 08:31", [("DOLocationID = 236", "08:31")]),
    ("4  payment  @ 08:33", [("total_amount = 18.50", "08:33")]),
]
# which fields are inputs (features) vs outcome (target/blocked)
FEATURE_FIELDS = {"pickup_time = 08:12", "PULocationID = 142", "passenger_count = 2"}
OUTCOME_FIELDS = {"DOLocationID = 236", "total_amount = 18.50"}


def box(ax, x, y, w, h, fc="#ffffff", ec=INK, lw=2.4, hatch=None, z=2):
    ax.add_patch(Rectangle((x, y), w, h, facecolor=fc, edgecolor=ec, linewidth=lw,
                           joinstyle="miter", zorder=z, hatch=hatch))


def render(state):
    train = (state == "training-row")
    f = plt.figure(figsize=(12.8, 7.2), dpi=100)
    f.patch.set_facecolor(CANVAS)
    ax = f.add_axes([0, 0, 1, 1]); ax.axis("off")
    ax.set_xlim(0, 1280); ax.set_ylim(0, 720); ax.invert_yaxis()

    # ---- title ----
    ax.text(640, 44, "Many event rows  ->  ONE prediction row", ha="center",
            va="center", fontsize=27, fontweight="bold", color=INK)
    sub = ("TRAINING: outcome fields become the TARGET"
           if train else
           "SERVING: outcome fields are BLOCKED (future) — only pickup-time inputs remain")
    ax.text(640, 82, sub, ha="center", va="center", fontsize=16,
            color=(PRIMARY if train else ORANGE), fontweight="bold")

    # ---- left: 4 raw event cards ----
    lx, lw = 46, 430
    ax.text(lx, 118, "raw events (one trip)", ha="left", va="center",
            fontsize=15, color=MUTED, fontweight="bold")
    anchors = {}   # field text -> (x_right, y_center) for connectors
    y = 138
    for header, fields in EVENTS:
        ch = 34 + 30 * len(fields) + 12
        box(ax, lx, y, lw, ch, fc="#fbfcfe", ec=INK, lw=2.4)
        ax.text(lx + 14, y + 22, header, ha="left", va="center", fontsize=16,
                fontweight="bold", color=INK)
        fy = y + 52
        for fld, _av in fields:
            is_feat = fld in FEATURE_FIELDS
            is_out = fld in OUTCOME_FIELDS
            chip_ec = PRIMARY if is_feat else (ORANGE if is_out else FAINT)
            chip_fc = PRIMARY_FILL if is_feat else (ORANGE_FILL if is_out else "#ffffff")
            tcol = INK if (is_feat or is_out) else MUTED
            box(ax, lx + 14, fy - 15, lw - 90, 30, fc=chip_fc, ec=chip_ec, lw=2.0)
            ax.text(lx + 24, fy, fld, ha="left", va="center", fontsize=14.5,
                    fontweight="bold", color=tcol)
            if is_feat or is_out:
                anchors[fld] = (lx + lw - 76 + 8, fy)
            fy += 30
        y += ch + 14

    # ---- right: one learning row split into zones ----
    rx, rw = 748, 486
    # KEY zone
    box(ax, rx, 138, rw, 74, fc="#f4f6fb", ec=INK, lw=2.6)
    ax.text(rx + rw / 2, 162, "KEY  (one row)", ha="center", va="center",
            fontsize=14, color=MUTED, fontweight="bold")
    ax.text(rx + rw / 2, 190, "trip_id = %s   x   pickup_time = %s" % (TRIP_ID, PICKUP_TIME),
            ha="center", va="center", fontsize=15, color=INK, fontweight="bold")

    # FEATURES zone (always blue, inputs)
    fzx, fzy, fzh = rx, 246, 186
    box(ax, fzx, fzy, rw, fzh, fc="#ffffff", ec=PRIMARY, lw=3.0)
    ax.text(fzx + 14, fzy + 24, "FEATURES  (model inputs)", ha="left", va="center",
            fontsize=16, color=PRIMARY, fontweight="bold")
    feat_chips = ["pickup_time = 08:12", "PULocationID = 142", "passenger_count = 2"]
    fcy = fzy + 58
    feat_anchor = {}
    for fc_ in feat_chips:
        box(ax, fzx + 22, fcy - 16, rw - 44, 32, fc=PRIMARY_FILL, ec=PRIMARY, lw=2.0)
        ax.text(fzx + 34, fcy, fc_, ha="left", va="center", fontsize=15,
                fontweight="bold", color=INK)
        feat_anchor[fc_] = (fzx, fcy)
        fcy += 40

    # OUTCOME zone: TARGET (blue) in training / BLOCKED (orange hatch) in serving
    ozx, ozy, ozh = rx, 470, 186
    if train:
        box(ax, ozx, ozy, rw, ozh, fc="#eef4fc", ec=PRIMARY, lw=3.0)
        ax.text(ozx + 14, ozy + 24, "TARGET  (label — training only)", ha="left",
                va="center", fontsize=16, color=PRIMARY, fontweight="bold")
        o_ec, o_fc = PRIMARY, PRIMARY_FILL
    else:
        box(ax, ozx, ozy, rw, ozh, fc=ORANGE_FILL, ec=ORANGE, lw=3.0, hatch="////")
        box(ax, ozx, ozy, rw, ozh, fc="none", ec=ORANGE, lw=3.0)  # crisp border over hatch
        ax.text(ozx + 14, ozy + 24, "BLOCKED  (future — unknown now)", ha="left",
                va="center", fontsize=15.5, color=ORANGE, fontweight="bold")
        o_ec, o_fc = ORANGE, "#ffffff"
    out_chips = ["DOLocationID = 236", "total_amount = 18.50"]
    ocy = ozy + 62
    out_anchor = {}
    for oc in out_chips:
        box(ax, ozx + 22, ocy - 16, rw - 44, 32, fc=o_fc, ec=o_ec, lw=2.2)
        ax.text(ozx + 34, ocy, oc, ha="left", va="center", fontsize=15,
                fontweight="bold", color=INK)
        out_anchor[oc] = (ozx, ocy)
        ocy += 44

    # ---- connectors from left field chips to right zones ----
    def connect(src, dst, col):
        ax.add_patch(FancyArrowPatch(src, dst, arrowstyle="-|>", mutation_scale=16,
                     lw=2.4, color=col, zorder=1,
                     connectionstyle="arc3,rad=0.0"))

    for fld, a in anchors.items():
        if fld in FEATURE_FIELDS:
            connect(a, feat_anchor[fld], PRIMARY)
        else:  # outcome
            connect(a, out_anchor[fld], PRIMARY if train else ORANGE)

    # footnote
    note = ("Outcome fields = supervision signal." if train else
            "Outcome as input = time leak  ->  blocked.")
    ax.text(rx + rw / 2, 696, note, ha="center", va="center", fontsize=14.5,
            color=(PRIMARY if train else ORANGE), fontweight="bold")

    p = os.path.join(OUT, state + ".webp")
    f.savefig(p, format="webp", dpi=100, facecolor=CANVAS)
    plt.close(f)
    print("saved", p)


if __name__ == "__main__":
    for s in ("training-row", "serving-row"):
        render(s)
