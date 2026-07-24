import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from ch9common import *

VIZ = "ml-09-07-observation-gap"

# Timeline: month m spans [10 + (m-1)*9, 10 + m*9]
def mx(m):
    return 10.0 + m * 9.0

FEAT_X0, FEAT_X1 = mx(0), mx(9)      # months 1-9
GAP_X0, GAP_X1 = mx(9), mx(12)       # months 10-12
LABEL_X = mx(12)                     # month 12 end
BAR_Y, BAR_H = 44.0, 6.0

STATES = {
    "observation": {
        "seg": 1, "seg_c": (FEAT_X0 + FEAT_X1) / 2,
        "allowed": ["call_failure", "complains",
                    "subscription_length", "seconds_of_use"],
        "forbidden": ["Churn (label)", "Status (proxy)",
                      "Age / Age Group", "anonymous_id"],
        "action": "build months 1-9 aggregates",
        "cap": "months 1-9 give the only approved model inputs",
    },
    "planning-gap": {
        "seg": 2, "seg_c": (GAP_X0 + GAP_X1) / 2,
        "allowed": ["approved 1-9 features", "(frozen, already known)"],
        "forbidden": ["any month 10-12 signal", "future outcome", "the label"],
        "action": "plan retention offer; label not ready",
        "cap": "the 3-month gap plans action but adds no new input",
    },
    "label": {
        "seg": 3, "seg_c": LABEL_X,
        "allowed": ["Churn known -> train / eval only"],
        "forbidden": ["Churn as input", "future values as input"],
        "action": "join label at month 12 for delayed eval",
        "cap": "at scoring time Churn and future values cannot be inputs",
    },
}


def frame(state):
    fig, ax = new_fig()
    spec = STATES[state]
    title(ax, "UCI temporal contract: 9-month window, 3-month gap",
          sub="observation months 1-9  |  planning gap 10-12  |  Churn at month 12")

    seg = spec["seg"]
    # feature window bar
    box(ax, FEAT_X0, BAR_Y, FEAT_X1 - FEAT_X0, BAR_H,
        face=PRIMARY_FILL if seg == 1 else CANVAS,
        edge=PRIMARY, lw=3.4 if seg == 1 else 2.2)
    text(ax, (FEAT_X0 + FEAT_X1) / 2, BAR_Y + BAR_H + 2.4,
         "feature window  months 1-9", size=13,
         color=PRIMARY if seg == 1 else MUTED)
    # planning gap bar
    box(ax, GAP_X0, BAR_Y, GAP_X1 - GAP_X0, BAR_H,
        face=FAINT_FILL if seg == 2 else CANVAS,
        edge=MUTED if seg == 2 else FAINT, lw=3.4 if seg == 2 else 2.2, dashed=True)
    text(ax, (GAP_X0 + GAP_X1) / 2, BAR_Y + BAR_H + 2.4,
         "planning gap 10-12", size=13,
         color=INK if seg == 2 else MUTED)
    # month 12 label marker
    lcol = ORANGE if seg == 3 else MUTED
    arrow(ax, LABEL_X, BAR_Y - 1.0, LABEL_X, BAR_Y + BAR_H + 1.0,
          color=lcol, lw=3.4 if seg == 3 else 2.2, style="-")
    text(ax, LABEL_X, BAR_Y + BAR_H + 5.0, "Churn @ m12",
         size=12, color=lcol)

    # active-segment pointer + step number (between bar and panels)
    arrow(ax, spec["seg_c"], 42.4, spec["seg_c"], 43.8, color=INK, lw=2.2)
    slab = "step " + str(seg)
    badge(ax, spec["seg_c"], 39.6, slab, face=INK, size=14,
          pad_w=1.22 * len(slab) + 3.0)

    # allowed panel
    box(ax, 6.0, 12.5, 54.0, 22.0, face=CANVAS, edge=PRIMARY, lw=2.8)
    text(ax, 33.0, 31.6, "allowed as input", size=14, color=PRIMARY)
    hairline(ax, 9.0, 29.4, 57.0, 29.4, color=FAINT)
    for j, s in enumerate(spec["allowed"]):
        text(ax, 33.0, 26.6 - j * 3.4, s, size=11.5, color=INK, mono=True)

    # forbidden panel
    box(ax, 68.0, 12.5, 54.0, 22.0, face=CANVAS, edge=ORANGE, lw=2.8)
    text(ax, 95.0, 31.6, "forbidden as input", size=14, color=ORANGE)
    hairline(ax, 71.0, 29.4, 119.0, 29.4, color=FAINT)
    for j, s in enumerate(spec["forbidden"]):
        text(ax, 95.0, 26.6 - j * 3.4, "x " + s, size=11.5, color=INK, mono=True)

    text(ax, W / 2, 8.6, "action: " + spec["action"], size=13, color=PRIMARY)
    caption(ax, spec["cap"])
    save(fig, VIZ, state)


for s in ("observation", "planning-gap", "label"):
    frame(s)
