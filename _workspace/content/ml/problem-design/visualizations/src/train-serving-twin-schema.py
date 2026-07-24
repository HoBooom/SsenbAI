"""train-serving-twin-schema — 2 states (aligned, time-violation).

Learning point: the training row (past) and the serving request (now) must share
the SAME feature region, joined field-by-field. The target exists ONLY in the
training row, behind a dashed divider. If someone drags post-decision fields
(dropoff_zone, total_amount) in as inputs, the contract checker cuts those
connections because their available-time > decision_time (a time violation).

Deterministic, hardcoded. English labels only (NO Hangul in the image).
Each state -> a separate 1280x720 webp.
Render: tools/viz/.venv/bin/python src/train-serving-twin-schema.py
"""
import sys, os
sys.path.insert(0, "/Users/hobongs/Desktop/SsenbAI/tools/viz")
from vizstyle import CANVAS, INK, PRIMARY, PRIMARY_FILL, ORANGE, ORANGE_FILL, MUTED, FAINT
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

OUT = os.path.join(os.path.dirname(__file__), "..", "frames", "train-serving-twin-schema")
os.makedirs(OUT, exist_ok=True)

# ---- fixed twin rows (hardcoded) -----------------------------------------
# feature columns available at/ before decision_time (OK inputs)
FEATURES = [
    ("trip_id",           "T-8842",  "T-9107"),
    ("decision_time",     "08:00",   "08:00"),
    ("pickup_zone",       "142",     "142"),
    ("hour",              "8",       "8"),
    ("recent_zone_vol",   "37",      "41"),
]
# intruder columns (available AFTER decision_time) — only shown in violation state
INTRUDERS = [
    ("dropoff_zone",  "236",   "?",   "avail 08:31"),
    ("total_amount",  "18.50", "?",   "avail 08:33"),
]
TARGET = ("duration_minutes", "19", "n/a — not yet known")

CW, CH = 150, 66          # cell width/height
TRAIN_Y = 190             # top row (training, past)
SERVE_Y = 470             # bottom row (serving, now)


def cell(ax, cx, y, top, bot, ec, fc, tcol=INK, lw=2.6):
    ax.add_patch(Rectangle((cx - CW / 2, y - CH / 2), CW, CH, facecolor=fc,
                 edgecolor=ec, linewidth=lw, joinstyle="miter", zorder=3))
    ax.text(cx, y - 12, top, ha="center", va="center", fontsize=13.5,
            color=MUTED, fontweight="bold", zorder=4)
    ax.text(cx, y + 13, bot, ha="center", va="center", fontsize=18,
            color=tcol, fontweight="bold", zorder=4)


def render(state):
    viol = (state == "time-violation")
    f = plt.figure(figsize=(12.8, 7.2), dpi=100)
    f.patch.set_facecolor(CANVAS)
    ax = f.add_axes([0, 0, 1, 1]); ax.axis("off")
    ax.set_xlim(0, 1280); ax.set_ylim(0, 720); ax.invert_yaxis()

    # ---- title ----
    ax.text(640, 44, "Train / Serving twin schema — same feature region",
            ha="center", va="center", fontsize=26, fontweight="bold", color=INK)
    sub = ("VIOLATION: dropoff_zone / total_amount are post-decision -> checker cuts them"
           if viol else
           "ALIGNED: every feature field matches; target exists only in training")
    ax.text(640, 82, sub, ha="center", va="center", fontsize=16,
            color=(ORANGE if viol else PRIMARY), fontweight="bold")

    # ---- column layout (width-fitting so every state stays inside 1280) ----
    global CW
    cols = list(FEATURES)
    if viol:
        cols = FEATURES + [(n, t, s) for (n, t, s, _a) in INTRUDERS]
    ncol = len(cols)
    left_m, right_m = 40, 1244
    usable = right_m - left_m
    div_extra, gap = 30, 10
    n_slots = ncol + 1                      # feature/intruder cols + target col
    CW = min(156, (usable - div_extra - (n_slots - 1) * gap) / n_slots)
    xs = [left_m + CW / 2 + i * (CW + gap) for i in range(ncol)]
    divider_x = xs[-1] + CW / 2 + div_extra / 2 + 4
    target_x = divider_x + CW / 2 + div_extra / 2 + 4
    hdr_fs = 13.5 if not viol else 11.5

    # row band labels (moved above/below to avoid the first column)
    ax.text(left_m, TRAIN_Y - CH / 2 - 44, "TRAINING (past row)", ha="left",
            va="center", fontsize=13, color=MUTED, fontweight="bold")
    ax.text(left_m, SERVE_Y + CH / 2 + 44, "SERVING (now request)", ha="left",
            va="center", fontsize=13, color=MUTED, fontweight="bold")
    # shared-feature banner sits in the empty middle band, centered on feature cols
    feat_mid = (xs[0] + xs[len(FEATURES) - 1]) / 2
    ax.text(feat_mid, (TRAIN_Y + SERVE_Y) / 2, "shared FEATURE region",
            ha="center", va="center", fontsize=15, color=PRIMARY, fontweight="bold")

    intruder_names = {n for (n, *_r) in INTRUDERS}

    for i, (name, tv, sv) in enumerate(cols):
        cx = xs[i]
        bad = viol and name in intruder_names
        ec = ORANGE if bad else PRIMARY
        fc = ORANGE_FILL if bad else PRIMARY_FILL
        # column header (field name)
        ax.text(cx, TRAIN_Y - CH / 2 - 6, name, ha="center", va="bottom",
                fontsize=hdr_fs, color=(ORANGE if bad else INK), fontweight="bold",
                rotation=0)
        # training cell
        cell(ax, cx, TRAIN_Y, "train", tv, ec, fc)
        # serving cell
        cell(ax, cx, SERVE_Y, "serve", sv, ec, ("#ffffff" if bad else fc))
        # vertical connector
        y_top = TRAIN_Y + CH / 2
        y_bot = SERVE_Y - CH / 2
        if bad:
            ax.plot([cx, cx], [y_top, y_bot], color=ORANGE, lw=3.0, zorder=2,
                    linestyle=(0, (4, 3)))
            # red/orange X cut mark at midpoint
            my = (y_top + y_bot) / 2
            d = 18
            ax.plot([cx - d, cx + d], [my - d, my + d], color=ORANGE, lw=4.5, zorder=5)
            ax.plot([cx - d, cx + d], [my + d, my - d], color=ORANGE, lw=4.5, zorder=5)
            ax.text(cx, my + 44, "time\nviolation", ha="center", va="center",
                    fontsize=12.5, color=ORANGE, fontweight="bold", zorder=5)
        else:
            ax.plot([cx, cx], [y_top, y_bot], color=PRIMARY, lw=3.0, zorder=2)

    # available-time note under intruder cells
    if viol:
        for (n, t, s, av) in INTRUDERS:
            cx = xs[[c[0] for c in cols].index(n)]
            ax.text(cx, SERVE_Y + CH / 2 + 18, av, ha="center",
                    va="center", fontsize=11.5, color=ORANGE, fontweight="bold")

    # ---- dashed divider + TARGET (training only) ----
    ax.plot([divider_x, divider_x], [TRAIN_Y - CH / 2 - 40, SERVE_Y + CH / 2 + 40],
            color=INK, lw=2.2, linestyle=(0, (6, 5)), zorder=2)
    ax.text(divider_x, TRAIN_Y - CH / 2 - 54, "TARGET side", ha="center",
            va="center", fontsize=12.5, color=INK, fontweight="bold")

    tname, tval, tserve = TARGET
    ax.text(target_x, TRAIN_Y - CH / 2 - 6, tname, ha="center", va="bottom",
            fontsize=hdr_fs, color=PRIMARY, fontweight="bold")
    cell(ax, target_x, TRAIN_Y, "label", tval, PRIMARY, "#eef4fc", tcol=PRIMARY)
    # serving side of target: none
    ax.add_patch(Rectangle((target_x - CW / 2, SERVE_Y - CH / 2), CW, CH,
                 facecolor="#fbfbfb", edgecolor=FAINT, linewidth=2.0,
                 joinstyle="miter", zorder=3))
    ax.text(target_x, SERVE_Y, "n/a", ha="center", va="center", fontsize=16,
            color=MUTED, fontweight="bold", zorder=4)
    ax.text(target_x, SERVE_Y + CH / 2 + 20, "unknown\nat serving", ha="center",
            va="center", fontsize=11.5, color=MUTED, fontweight="bold")

    # footnote
    note = ("Cut fields' available_time is after decision_time = 08:00."
            if viol else
            "Features present in both rows; target only in training.")
    ax.text(640, 690, note, ha="center", va="center", fontsize=15,
            color=(ORANGE if viol else PRIMARY), fontweight="bold")

    p = os.path.join(OUT, state + ".webp")
    f.savefig(p, format="webp", dpi=100, facecolor=CANVAS)
    plt.close(f)
    print("saved", p)


if __name__ == "__main__":
    for s in ("aligned", "time-violation"):
        render(s)
