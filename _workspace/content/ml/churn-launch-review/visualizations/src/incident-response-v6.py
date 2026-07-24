"""V6 rollback state machine — healthy -> degraded -> rollback -> verify with triggers.
states: healthy, degraded, rollback, verify (highlight current state).
data: 4 states, error trigger 0.03. run: python incident-response-v6.py
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import *
VID = "incident-response-v6"
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

STATES = [("healthy", "error < 0.03"), ("degraded", "error >= 0.03"),
          ("rollback", "healthy artifact"), ("verify", "error back under limit")]
TRIG = ["error trigger", "trigger + artifact ok", "verify pass"]


def draw(state):
    f, ax = new_canvas()
    title(ax, "Rollback state machine  (pre-set triggers, no live negotiation)",
          "rollback runs on the error/latency/security trigger set before launch")
    n = 4; w, h, gap = 24, 14, 8
    x0 = (W - (n * w + (n - 1) * gap)) / 2; y = 36; xs = []
    for i, (name, cond) in enumerate(STATES):
        x = x0 + i * (w + gap); xs.append(x)
        active = (name == state)
        edge, face = (ORANGE, ORANGE_FILL) if active else (PRIMARY, CANVAS)
        lw = 3.4 if active else 2.4
        box(ax, x, y, w, h, face=face, edge=edge, lw=lw, r=1.4)
        if active:
            box(ax, x - 1.2, y - 1.2, w + 2.4, h + 2.4, face="none", edge=edge, lw=1.6, r=1.6)
        text(ax, x + w / 2, y + h - 4, name, size=13.5, weight="bold",
             color=(ORANGE if active else PRIMARY))
        text(ax, x + w / 2, y + 4, cond, size=10.5, color=MUTED)
        if i > 0:
            arrow(ax, xs[i - 1] + w, y + h / 2, x, y + h / 2, color=INK, lw=2.4)
            text(ax, (xs[i - 1] + w + x) / 2, y + h / 2 + 3.2, TRIG[i - 1], size=9.5,
                 color=MUTED, weight="bold")
    text(ax, W / 2, 18, "current state: %s   (verify fail -> block traffic + escalate)" % state,
         size=13.5, color=ORANGE if state != "healthy" else PRIMARY, weight="bold")
    frozen_tag(ax)
    save(f, VID, state, BASE)


def render():
    for s in ["healthy", "degraded", "rollback", "verify"]:
        draw(s)


if __name__ == "__main__":
    render()
