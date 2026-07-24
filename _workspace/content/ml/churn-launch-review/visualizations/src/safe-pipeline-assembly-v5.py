"""V5 feature lineage — source columns to output feature names with model index.
states: usage (num__usage edge), plan (plan one-hot edges).
data: get_feature_names_out fixed output. run: python safe-pipeline-assembly-v5.py
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import *
VID = "safe-pipeline-assembly-v5"
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# output feature, model index, source key
OUT = [("num__usage", 0, "usage"), ("cat__plan_A", 1, "plan"),
       ("cat__plan_B", 2, "plan"), ("cat__plan_C", 3, "plan")]


def draw(state):
    f, ax = new_canvas()
    title(ax, "Feature lineage  (source column -> output name -> model index)",
          "names travel from training into explanation, monitoring, and incident review")
    # source
    src = {"usage": 46, "plan": 30}
    for k, y in src.items():
        box(ax, 12, y, 20, 9, face=CANVAS, edge=INK, lw=2.4, r=1.2)
        text(ax, 22, y + 4.5, k, size=13.5, weight="bold")
    # outputs
    for name, idx, source in OUT:
        y = 50 - idx * 6.2
        active = (state == "usage" and source == "usage") or (state == "plan" and source == "plan")
        edge, face = (PRIMARY, PRIMARY_FILL) if active else (MUTED, CANVAS)
        box(ax, 72, y - 2.6, 40, 5.2, face=face, edge=edge, lw=(3.0 if active else 2.0), r=1.0)
        text(ax, 76, y, name, size=12, weight="bold", ha="left")
        text(ax, 108, y, "idx %d" % idx, size=11.5, color=MUTED, ha="right")
        if active:
            arrow(ax, 32, src[source] + 4.5, 72, y, color=PRIMARY, lw=2.2)
    msg = ("num__usage traces back to the raw usage column and its train statistics"
           if state == "usage" else "plan one-hot columns A/B/C all trace back to the plan column")
    text(ax, W / 2, 15, msg, size=13.5, color=MUTED)
    frozen_tag(ax)
    save(f, VID, state, BASE)


def render():
    for s in ["usage", "plan"]:
        draw(s)


if __name__ == "__main__":
    render()
