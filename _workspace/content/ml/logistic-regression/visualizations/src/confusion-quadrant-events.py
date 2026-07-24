import sys; from pathlib import Path
sys.path.insert(0,"/Users/hobongs/Desktop/SsenbAI/tools/viz")
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from vizstyle import CANVAS, INK, PRIMARY, MUTED, FAINT, ORANGE, PRIMARY_FILL, ORANGE_FILL
OUT = Path("/Users/hobongs/Desktop/SsenbAI/_workspace/content/ml/logistic-regression/visualizations")
from PIL import Image
from matplotlib.patches import Rectangle

VID = "confusion-quadrant-events"

# The four physical cells never move. Rows = actual, cols = action.
# Each cell keeps the SAME business phrase; only the TP/FP/FN/TN label flips
# when we change which class we call "positive".
#   cell key: (row, col)  row in {needs, not_needed}  col in {review, pass}
PHRASE = {
    ("needs",     "review"): "process the needed case",
    ("needs",     "pass"):   "miss a needed case",
    ("not_needed","review"): "unnecessary extra work",
    ("not_needed","pass"):   "avoid unneeded work",
}
# Off-diagonal cells are the errors in BOTH framings.
IS_ERROR = {
    ("needs","review"): False, ("not_needed","pass"): False,
    ("needs","pass"): True,     ("not_needed","review"): True,
}
# Label mapping per state.
LABEL = {
    "pos-review": {   # positive = "needs review"; predict positive = review
        ("needs","review"): "TP", ("needs","pass"): "FN",
        ("not_needed","review"): "FP", ("not_needed","pass"): "TN",
    },
    "pos-flipped": {  # positive = "not-needed"; predict positive = pass
        ("needs","review"): "TN", ("needs","pass"): "FP",
        ("not_needed","review"): "FN", ("not_needed","pass"): "TP",
    },
}
POS_TEXT = {
    "pos-review":  'positive = "needs review"   (predict positive = REVIEW)',
    "pos-flipped": 'positive = "not-needed"   (predict positive = PASS)',
}

COLS = ["review", "pass"]
ROWS = ["needs", "not_needed"]          # top row = needs
ROW_LABEL = {"needs": "actual:\nNEEDS", "not_needed": "actual:\nNOT needed"}
COL_LABEL = {"review": "REVIEW", "pass": "PASS"}

def wrap(phrase):
    # split into two balanced lines so text stays inside the cell
    words = phrase.split()
    if len(words) <= 2:
        return phrase
    mid = (len(words) + 1) // 2
    return " ".join(words[:mid]) + "\n" + " ".join(words[mid:])

def render(state):
    fig, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    fig.patch.set_facecolor(CANVAS); ax.set_facecolor(CANVAS)
    ax.set_xlim(-1.7, 5.0); ax.set_ylim(-1.9, 4.7)
    ax.set_aspect("equal"); ax.axis("off")

    labels = LABEL[state]
    x0 = {"review": 0.0, "pass": 2.6}     # left edges of columns (wider gap)
    y0 = {"needs": 2.1, "not_needed": 0.0}
    s = 2.0

    for row in ROWS:
        for col in COLS:
            key = (row, col)
            err = IS_ERROR[key]
            face = ORANGE_FILL if err else PRIMARY_FILL
            edge = ORANGE if err else PRIMARY
            lab_col = ORANGE if err else PRIMARY
            ax.add_patch(Rectangle((x0[col], y0[row]), s, s, facecolor=face,
                                   edgecolor=edge, linewidth=2.4, joinstyle="miter",
                                   zorder=2))
            cx = x0[col] + s / 2
            cy = y0[row] + s / 2
            # big classification label (key number-like emphasis)
            ax.text(cx, cy + 0.44, labels[key], ha="center", va="center",
                    fontsize=34, fontweight="bold", color=lab_col, zorder=3)
            # business phrase
            ax.text(cx, cy - 0.42, wrap(PHRASE[key]), ha="center", va="center",
                    fontsize=16, color=INK, zorder=3, linespacing=1.25)

    # column headers (above top row)
    ax.text((x0["review"] + x0["pass"] + s) / 2, y0["needs"] + s + 0.62,
            "predicted action", ha="center", va="bottom", fontsize=15, color=MUTED)
    for col in COLS:
        ax.text(x0[col] + s / 2, y0["needs"] + s + 0.16, COL_LABEL[col],
                ha="center", va="bottom", fontsize=17, fontweight="bold", color=INK)
    # row headers (left of columns)
    for row in ROWS:
        ax.text(x0["review"] - 0.30, y0[row] + s / 2, ROW_LABEL[row],
                ha="right", va="center", fontsize=16, fontweight="bold",
                color=INK, linespacing=1.2)

    ax.set_title(POS_TEXT[state], fontsize=20, fontweight="bold", color=INK, pad=18)
    ax.text((x0["review"] + x0["pass"] + s) / 2, -1.5,
            "Same four cells, same events -- flipping the positive label swaps every TP/FP/FN/TN.",
            ha="center", va="center", fontsize=15, color=MUTED)

    p = OUT / "frames" / VID / f"{state}.webp"
    p.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(p, format="webp", facecolor=CANVAS, dpi=100); plt.close(fig)
    assert Image.open(p).size == (1280, 720)
    print(str(p), Image.open(p).size)

for st in ["pos-review", "pos-flipped"]:
    render(st)
