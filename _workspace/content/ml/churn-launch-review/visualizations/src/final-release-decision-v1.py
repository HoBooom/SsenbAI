"""V1 evidence index — five prior packets with version / hash / freshness, links only.
states: ok (all links OK), broken (one link BROKEN, mixed hash).
data: problem/data/pipeline/model/incident packets. run: python final-release-decision-v1.py
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import *
VID = "final-release-decision-v1"
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

PACKETS = [("problem", "v1", "a91f"), ("data", "v1", "3c9a"), ("pipeline", "v1", "7be0"),
           ("model", "v1", "618b"), ("incident", "v1", "d40b")]


def draw(state):
    f, ax = new_canvas()
    broken = (state == "broken")
    title(ax, "Final evidence index  (links, not new numbers)",
          "the final table references prior evidence; all links must point to one packet root")
    headers = ["packet", "version", "hash", "link"]
    col_w = [26, 20, 24, 22]; row_h = 7.0; x0 = 18; y0 = 55
    rows = []; hl = {}
    for i, (p, v, h) in enumerate(PACKETS):
        bad = broken and i == 2
        stat = "BROKEN" if bad else "OK"
        sc, sf = status_colors("MISSING" if bad else "OK")
        rows.append([(p, INK, "bold"), (("v2" if bad else v), (ORANGE if bad else INK), "bold" if bad else "normal"),
                     h, (stat, sc, "bold")])
        if bad:
            hl[i] = (sc, sf)
    grid_table(ax, x0, y0, col_w, row_h, headers, rows, hl_rows=hl, cell_size=13, align="left")
    msg = ("pipeline link points to a different version (v2) -> HOLD, regenerate from one packet root"
           if broken else "all five links share one packet root and version")
    text(ax, W / 2, 7.5, msg, size=13, color=(ORANGE if broken else MUTED),
         weight="bold" if broken else "normal")
    frozen_tag(ax)
    save(f, VID, state, BASE)


def render():
    for s in ["ok", "broken"]:
        draw(s)


if __name__ == "__main__":
    render()
