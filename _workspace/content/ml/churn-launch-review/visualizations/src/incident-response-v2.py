"""V2 immediate-signal board — p95 latency / error rate / traffic, baseline vs current vs limit.
states: baseline (all within limit), breach (current crosses limit).
data: measured practice (p95 145, error 0.04). run: python incident-response-v2.py
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import *
VID = "incident-response-v2"
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# signal, baseline, current(breach), limit, unit
SIG = [
    ("p95 latency", "80", "145", "120", "ms"),
    ("error rate", "0.01", "0.04", "0.03", ""),
    ("traffic", "1.0x", "2.4x", "2.0x", ""),
]


def draw(state):
    f, ax = new_canvas()
    breach = (state == "breach")
    title(ax, "Immediate-signal board  (no label needed)",
          "compare baseline / current / limit in the same window and unit")
    x0 = 12; w = 36; gap = 4; y = 24; h = 30
    for i, (name, base, cur, lim, unit) in enumerate(SIG):
        x = x0 + i * (w + gap)
        val = cur if breach else base
        over = breach and float(cur.rstrip("x")) > float(lim.rstrip("x"))
        edge = ORANGE if over else PRIMARY
        box(ax, x, y, w, h, face=CANVAS, edge=edge, lw=2.6, r=1.4)
        text(ax, x + w / 2, y + h - 4, name, size=13.5, weight="bold", color=edge)
        text(ax, x + w / 2, y + h - 13, "%s %s" % (val, unit), size=22, weight="bold",
             color=(ORANGE if over else INK))
        text(ax, x + 3, y + 6.5, "baseline %s" % base, size=10.5, color=MUTED, ha="left")
        text(ax, x + w - 3, y + 6.5, "limit %s" % lim, size=10.5, color=MUTED, ha="right")
        if over:
            box(ax, x + w / 2 - 12, y + 1.6, 24, 4.6, face=ORANGE_FILL, edge=ORANGE, lw=1.8, r=1.0)
            text(ax, x + w / 2, y + 3.9, "BREACH", size=12, color=ORANGE, weight="bold")
    msg = ("all three breach at once -> stop new actions and start triage (values are synthetic)"
           if breach else "current equals baseline: signals sit inside their limits")
    text(ax, W / 2, 13, msg, size=13.5, color=(ORANGE if breach else MUTED),
         weight="bold" if breach else "normal")
    frozen_tag(ax)
    save(f, VID, state, BASE)


def render():
    for s in ["baseline", "breach"]:
        draw(s)


if __name__ == "__main__":
    render()
