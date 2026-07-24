"""V5 feature availability ledger — name/available_at/source/privacy/eligibility.
states: listed (raw), cutoff (post-cutoff cols -> NO), privacy (sensitive -> HOLD).
data: 5 fixed features. run: python problem-contract-v5.py
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import *
VID = "problem-contract-v5"
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# feature, available_at, source, privacy, elig(listed, cutoff, privacy)
FEATS = [
    ("tenure_9mo",       "month 9",  "billing", "none",      ("?", "?", "YES")),
    ("avg_usage_3mo",    "month 9",  "usage",   "none",      ("?", "?", "YES")),
    ("call_center_code", "month 10", "support", "none",      ("?", "NO", "NO")),
    ("age_band",         "month 0",  "profile", "sensitive", ("?", "?", "HOLD")),
    ("payment_m10",      "month 10", "billing", "none",      ("?", "NO", "NO")),
]
IDX = {"listed": 0, "cutoff": 1, "privacy": 2}


def draw(state):
    f, ax = new_canvas()
    title(ax, "Feature availability ledger",
          "high predictive power alone does not grant eligibility (time + privacy + policy)")
    headers = ["feature", "available_at", "source", "privacy", "eligibility"]
    col_w = [30, 20, 18, 20, 22]; row_h = 6.6; x0 = 9; y0 = 52
    k = IDX[state]
    rows = []; hl = {}
    for i, (name, av, src, pv, elig) in enumerate(FEATS):
        e = elig[k]
        ec, ef = status_colors(e)
        rows.append([(name, INK, "bold"), av, src,
                     (pv, (ORANGE if pv == "sensitive" else INK), "bold" if pv == "sensitive" else "normal"),
                     (e, ec, "bold")])
        if e in ("NO", "HOLD"):
            hl[(i, 4)] = (ec, ef)
    grid_table(ax, x0, y0, col_w, row_h, headers, rows, hl_cells=hl, cell_size=12.5, align="left")
    msg = {
        "listed": "raw ledger: eligibility still open (?) until time and privacy checks run",
        "cutoff": "columns created after cutoff (month 10) drop out even if accurate -> NO",
        "privacy": "sensitive age_band needs a privacy owner and purpose -> HOLD, not silent use",
    }[state]
    text(ax, W / 2, 9.5, msg, size=13.5, color=(ORANGE if state != "listed" else MUTED), weight="bold")
    frozen_tag(ax)
    save(f, VID, state, BASE)


def render():
    for s in ["listed", "cutoff", "privacy"]:
        draw(s)


if __name__ == "__main__":
    render()
