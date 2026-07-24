"""V5 incident timeline — T+0 alert -> T+5 triage -> T+12 rollback -> T+30 verify.
states: t0, t5, t12, t30 (highlight one marker with fact/hypothesis/decision type).
data: fixed T+0..T+30 events. run: python incident-response-v5.py
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import *
VID = "incident-response-v5"
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# state, T, label, type, note
EV = [
    ("t0", "T+0", "alert fires", "FACT", "error rate crosses 0.03"),
    ("t5", "T+5", "triage: model drift?", "HYPOTHESIS", "score shift is not yet proven"),
    ("t12", "T+12", "rollback executed", "DECISION", "trigger met, healthy artifact"),
    ("t30", "T+30", "verify recovered", "FACT", "error back under limit"),
]
TCOL = {"FACT": PRIMARY, "HYPOTHESIS": MUTED, "DECISION": ORANGE}


def draw(state):
    f, ax = new_canvas()
    title(ax, "Incident timeline  (separate fact / hypothesis / decision)",
          "a hypothesis must not sit in the fact lane")
    y = 40; x0 = 14; step = 30
    ax.plot([x0, x0 + 3 * step], [y, y], color=FAINT, lw=2.4, zorder=1)
    for i, (key, T, lab, typ, note) in enumerate(EV):
        x = x0 + i * step
        active = (key == state)
        col = TCOL[typ]
        r = 2.4 if active else 1.6
        ax.add_patch(__import__("matplotlib").patches.Circle((x, y), r, facecolor=col, edgecolor=INK,
                     linewidth=1.8, zorder=3))
        text(ax, x, y + 6, T, size=13, weight="bold")
        edge, face = (col, PRIMARY_FILL if col == PRIMARY else (ORANGE_FILL if col == ORANGE else FAINT_FILL)) if active else (MUTED, CANVAS)
        yb = y - 20
        box(ax, x - 13, yb, 26, 14, face=(face if active else CANVAS), edge=edge,
            lw=(3.0 if active else 1.8), r=1.2)
        text(ax, x, yb + 10.4, lab, size=11.5, weight="bold")
        box(ax, x - 10, yb + 5.6, 20, 3.6, face="none", edge=col, lw=1.6, r=0.8)
        text(ax, x, yb + 7.4, typ, size=10, color=col, weight="bold")
        text(ax, x, yb + 2.4, note, size=9.5, color=MUTED)
    k = [e for e in EV if e[0] == state][0]
    text(ax, W / 2, 12, "%s: %s  [%s]" % (k[1], k[2], k[3]), size=14,
         color=TCOL[k[3]], weight="bold")
    frozen_tag(ax)
    save(f, VID, state, BASE)


def render():
    for s in ["t0", "t5", "t12", "t30"]:
        draw(s)


if __name__ == "__main__":
    render()
