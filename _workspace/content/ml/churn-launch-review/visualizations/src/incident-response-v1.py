"""V1 runbook readiness — owner / pager / rollback artifact / last drill checklist.
states: ready (all PASS), missing (artifact MISSING), expired (drill EXPIRED).
data: 4 fixed readiness items. run: python incident-response-v1.py
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import *
VID = "incident-response-v1"
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

ITEMS = ["owner", "pager", "rollback artifact", "last drill"]
STATUS_BY = {
    "ready":   ["PASS", "PASS", "PASS", "PASS"],
    "missing": ["PASS", "PASS", "MISSING", "PASS"],
    "expired": ["PASS", "PASS", "PASS", "EXPIRED"],
}
DETAIL = ["on-call: team-ml", "PagerDuty ok", "model+schema bundle", "drill 2026-04-20"]


def draw(state):
    f, ax = new_canvas()
    title(ax, "Runbook readiness  (prepared before the alert)",
          "readiness is a run date and result, not just a document link")
    st = STATUS_BY[state]
    x, y0, w, h = 20, 48, 88, 8.2
    hold = any(s in ("MISSING", "EXPIRED") for s in st)
    for i, (name, s, det) in enumerate(zip(ITEMS, st, DETAIL)):
        y = y0 - i * (h + 2)
        c, fill = status_colors(s)
        box(ax, x, y, w, h, face=CANVAS, edge=(c if s != "PASS" else FAINT),
            lw=(3.0 if s != "PASS" else 1.8), r=1.2)
        text(ax, x + 3, y + h / 2, name, size=13.5, weight="bold", ha="left")
        text(ax, x + 40, y + h / 2, det, size=12, color=MUTED, ha="left")
        box(ax, x + w - 22, y + 1.4, 20, h - 2.8, face=fill, edge=c, lw=1.8, r=1.0)
        text(ax, x + w - 12, y + h / 2, s, size=12.5, color=c, weight="bold")
    msg = {"ready": "all four ready -> the on-call path can repeat the same decision at night",
           "missing": "rollback artifact missing -> HOLD before launch (rebuild + compatibility replay)",
           "expired": "last drill expired -> HOLD; a stale drill is not 'ready'"}[state]
    text(ax, W / 2, 12, msg, size=13, color=(ORANGE if hold else GREEN), weight="bold")
    frozen_tag(ax)
    save(f, VID, state, BASE)


def render():
    for s in ["ready", "missing", "expired"]:
        draw(s)


if __name__ == "__main__":
    render()
