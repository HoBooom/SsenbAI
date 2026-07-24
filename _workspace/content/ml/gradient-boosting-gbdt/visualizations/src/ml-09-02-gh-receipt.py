import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from ch9common import *

# V9-2-2 · gradient-hessian gain receipt.
# structure(G,H)=G^2/(H+lambda), lambda=2. Exact values from practice 1.
VIZ = "ml-09-02-gh-receipt"

# receipt rows: (label, value, revealed_at_level)   level 1..4
ROWS = [
    ("L  score   36/6", "+6.0000", 1),
    ("R  score   4/5", "+0.8000", 2),
    ("P  score   16/9", "-1.7778", 3),
    ("sum of scores", " 5.0222", 3),
    ("x 1/2  (half)", " 2.5111", 4),
    ("cost  -gamma", "-0.5000", 4),
    ("GAIN", " 2.0111", 4),
]
ROW_Y = [46.5, 41.5, 36.5, 30.5, 25.5, 20.5, 14.5]
STEPS = {
    "left": (1, "step 1 / 4 : left leaf score"),
    "right": (2, "step 2 / 4 : right leaf score"),
    "parent": (3, "step 3 / 4 : subtract parent"),
    "final": (4, "step 4 / 4 : cost + final gain"),
}


def render(state):
    level, step_label = STEPS[state]
    f, ax = new_fig()
    title(ax, "Gradient-Hessian gain receipt",
          sub=r"$structure(G,H)=G^2/(H+\lambda),\ \ \lambda=2$")

    # receipt body
    box(ax, 12, 10, 66, 46, face=CANVAS, edge=INK, lw=2.8)
    box(ax, 12, 50, 66, 6, face=INK, edge=INK, lw=2.8)
    text(ax, 45, 53, "SPLIT GAIN RECEIPT", size=16, color="#ffffff")

    for (lab, val, at), y in zip(ROWS, ROW_Y):
        shown = level >= at
        is_gain = lab == "GAIN"
        if shown:
            col = PRIMARY if is_gain else INK
            text(ax, 16, y, lab, size=13.5, color=col, ha="left",
                 mono=True, weight="bold")
            text(ax, 74, y, val, size=14, color=col, ha="right",
                 mono=True, weight="bold")
        else:
            hairline(ax, 16, y, 74, y, color=FAINT, lw=1.6, dashed=True)

    # separators
    hairline(ax, 14, 33.5, 76, 33.5, color=MUTED, lw=1.8)   # before sum
    if level >= 4:
        hairline(ax, 14, 17.6, 76, 17.6, color=INK, lw=2.2)  # before GAIN

    # step label (top-left, clear of centered sub-title)
    text(ax, 12, 57.8, step_label, size=14, color=ORANGE, ha="left")

    # right panel: leaf weights
    box(ax, 84, 26, 40, 30, face=FAINT_FILL, edge=INK, lw=2.4)
    text(ax, 104, 52, "leaf weights", size=15, color=INK)
    text(ax, 104, 46.5, r"$w^{*}=-G/(H+\lambda)$", size=14, color=MUTED)
    text(ax, 104, 40, r"$w_L=-(-6)/(4+2)$", size=14, color=INK)
    text(ax, 104, 36, r"$=\ 1.0000$", size=15, color=PRIMARY)
    text(ax, 104, 31, r"$w_R=-(2)/(3+2)$", size=14, color=INK)
    text(ax, 104, 27, r"$=\ -0.4000$", size=15, color=PRIMARY)

    # right panel: subtract-parent warning
    box(ax, 84, 10, 40, 13, face=CANVAS, edge=ORANGE, lw=2.4, dashed=True)
    text(ax, 104, 19.2, "subtract P score", size=13, color=ORANGE)
    text(ax, 104, 15.6, "= pre-split baseline", size=13, color=ORANGE)
    text(ax, 104, 12.2, "skip it -> overestimate", size=12.5, color=MUTED)

    caption(ax, "Not subtracting the parent score loses the baseline and overstates the gain.")
    save(f, VIZ, state)


if __name__ == "__main__":
    for s in ["left", "right", "parent", "final"]:
        render(s)
