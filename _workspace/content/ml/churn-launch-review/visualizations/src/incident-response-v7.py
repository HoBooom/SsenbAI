"""V7 security escalation — suspect PII/credential -> contain -> notify security owner.
states: suspect, contain, notify (advance the escalation flow).
data: PII + credential suspect types. run: python incident-response-v7.py
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import *
VID = "incident-response-v7"
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

STEPS = [("1  suspect", "PII / credential exposure", "security owner"),
         ("2  contain", "block access, freeze scope", "security owner"),
         ("3  notify", "notify + record scope", "security owner")]
IDX = {"suspect": 0, "contain": 1, "notify": 2}


def draw(state):
    f, ax = new_canvas()
    title(ax, "Security escalation  (independent mandatory path)",
          "a suspected PII/credential exposure is a security breach, separate from a perf incident")
    cur = IDX[state]
    n = 3; w, h, gap = 32, 16, 10
    x0 = (W - (n * w + (n - 1) * gap)) / 2; y = 34; xs = []
    for i, (name, desc, owner) in enumerate(STEPS):
        x = x0 + i * (w + gap); xs.append(x)
        done = i <= cur
        edge, face = (ORANGE, ORANGE_FILL) if i == cur else ((GREEN, CANVAS) if done else (MUTED, CANVAS))
        box(ax, x, y, w, h, face=face, edge=edge, lw=(3.4 if i == cur else 2.2), r=1.4)
        text(ax, x + w / 2, y + h - 4.5, name, size=13.5, weight="bold",
             color=(ORANGE if i == cur else (GREEN if done else INK)))
        text(ax, x + w / 2, y + h - 10, desc, size=11, color=MUTED)
        text(ax, x + w / 2, y + 3, "owner: %s" % owner, size=10.5, color=MUTED)
        if i > 0:
            arrow(ax, xs[i - 1] + w, y + h / 2, x, y + h / 2, color=INK, lw=2.4)
    text(ax, W / 2, 18, "security gate is independent and mandatory; a plain rollback does not close leaked access",
         size=12.5, color=MUTED)
    text(ax, W / 2, 12.5, "current step: %s  (evidence undecided -> HOLD)" % STEPS[cur][0],
         size=13.5, color=ORANGE, weight="bold")
    frozen_tag(ax)
    save(f, VID, state, BASE)


def render():
    for s in ["suspect", "contain", "notify"]:
        draw(s)


if __name__ == "__main__":
    render()
