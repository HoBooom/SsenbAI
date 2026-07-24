"""V4 missing provenance — per-column missing count / reason code / available_at.
states: with-reason (quality PASS path), no-reason (quality gate HOLD).
data: fixture expanded from tenure-missing practice. run: python data-room-audit-v4.py
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import *
VID = "data-room-audit-v4"
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# column, missing count, reason(with / without), available_at
COLS = [
    ("tenure",       "1", ("new customer", "?"), "month 1"),
    ("avg_usage",    "0", ("--", "--"),          "month 9"),
    ("last_topup",   "2", ("collection delay", "?"), "month 8"),
]
IDX = {"with-reason": 0, "no-reason": 1}


def draw(state):
    f, ax = new_canvas()
    title(ax, "Missing provenance  (count / reason / available_at)",
          "the same NaN differs: not collected vs not applicable vs delayed collection")
    k = IDX[state]
    headers = ["column", "missing", "reason code", "available_at", "gate"]
    col_w = [26, 16, 34, 22, 18]; row_h = 8.0; x0 = 8; y0 = 48
    rows = []; hl = {}
    for i, (c, mc, rr, av) in enumerate(COLS):
        reason = rr[k]
        hold = (reason == "?" and mc != "0")
        gate = "HOLD" if hold else "PASS"
        gc, gf = status_colors(gate)
        rows.append([(c, INK, "bold"), mc, (reason, (ORANGE if reason == "?" else INK), "normal"),
                     av, (gate, gc, "bold")])
        if hold:
            hl[(i, 4)] = (gc, gf)
    grid_table(ax, x0, y0, col_w, row_h, headers, rows, hl_cells=hl, cell_size=13, align="left")
    msg = ("reason code present: train-only imputation + serving missing-rate alarm can be designed"
           if state == "with-reason" else "no reason code and non-zero missing -> quality gate HOLD (do not fill 0)")
    text(ax, W / 2, 10, msg, size=13, color=(MUTED if state == "with-reason" else ORANGE),
         weight="normal" if state == "with-reason" else "bold")
    frozen_tag(ax)
    save(f, VID, state, BASE)


def render():
    for s in ["with-reason", "no-reason"]:
        draw(s)


if __name__ == "__main__":
    render()
