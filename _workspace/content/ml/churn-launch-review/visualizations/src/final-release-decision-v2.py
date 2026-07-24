"""V2 mandatory gate table — gate / mandatory / status / owner / hash, one FAIL forces HOLD.
states: all-pass (APPROVE-eligible), security-fail (security FAIL -> HOLD).
data: measured practice (six gates, security pass=0). run: python final-release-decision-v2.py
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import *
VID = "final-release-decision-v2"
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

GATES = [("schema", "team-data"), ("auc", "team-ml"), ("slice", "team-ml"),
         ("latency", "team-infra"), ("security", "team-sec"), ("rollback", "team-infra")]


def draw(state):
    f, ax = new_canvas()
    fail = (state == "security-fail")
    title(ax, "Mandatory gate table  (not averaged)",
          "one FAIL among mandatory gates makes the outcome HOLD, regardless of the others")
    headers = ["gate", "mandatory", "status", "owner"]
    col_w = [22, 20, 18, 22]; row_h = 6.4; x0 = 12; y0 = 57
    rows = []; hl = {}
    for i, (g, owner) in enumerate(GATES):
        bad = fail and g == "security"
        stat = "FAIL" if bad else "PASS"
        sc, sf = status_colors(stat)
        rows.append([(g, INK, "bold"), "YES", (stat, sc, "bold"), owner])
        if bad:
            hl[i] = (sc, sf)
    grid_table(ax, x0, y0, col_w, row_h, headers, rows, hl_rows=hl, cell_size=13, align="left")
    oc = ORANGE if fail else GREEN
    ox = x0 + sum(col_w) + 6
    box(ax, ox, 30, 20, 16, face=(ORANGE_FILL if fail else GREEN_FILL), edge=oc, lw=2.6, r=1.4)
    text(ax, ox + 10, 41, "outcome", size=12.5, ha="center")
    text(ax, ox + 10, 35, "HOLD" if fail else "eligible", size=15, color=oc, weight="bold", ha="center")
    msg = ("security FAILs -> HOLD even with five PASS gates (do not downgrade to a warning color)"
           if fail else "all six mandatory gates PASS -> the packet is APPROVE-eligible (human sign still required)")
    text(ax, W / 2, 8, msg, size=13, color=oc, weight="bold")
    frozen_tag(ax)
    save(f, VID, state, BASE)


def render():
    for s in ["all-pass", "security-fail"]:
        draw(s)


if __name__ == "__main__":
    render()
