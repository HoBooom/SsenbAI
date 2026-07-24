"""V6 schema diff — expected vs actual, set equal but order different.
states: set-check (fields TRUE), order-check (order FALSE -> HOLD).
data: expected {usage,plan}, actual {plan,usage}. run: python safe-pipeline-assembly-v6.py
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import *
VID = "safe-pipeline-assembly-v6"
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

EXPECTED = [("usage", "float64"), ("plan", "object")]
ACTUAL = [("plan", "object"), ("usage", "float64")]


def col(ax, x, head, rows):
    box(ax, x, 30, 34, 24, face=CANVAS, edge=PRIMARY, lw=2.4, r=1.4)
    text(ax, x + 17, 50, head, size=14, color=PRIMARY, weight="bold")
    for i, (n, d) in enumerate(rows):
        yy = 44 - i * 6
        box(ax, x + 3, yy - 2.6, 28, 5.0, face=FAINT_FILL, edge=FAINT, lw=1.6, r=0.8)
        text(ax, x + 6, yy, n, size=12.5, weight="bold", ha="left")
        text(ax, x + 28, yy, d, size=11.5, color=MUTED, ha="right")


def draw(state):
    f, ax = new_canvas()
    order = (state == "order-check")
    title(ax, "Schema diff  (set vs order vs dtype)",
          "same field set can still differ in order and change score meaning")
    col(ax, 12, "expected", EXPECTED)
    col(ax, 82, "actual", ACTUAL)
    # verdict panel
    sf = "TRUE"; so = "FALSE"
    box(ax, 52, 40, 24, 14, face=CANVAS, edge=INK, lw=2.4, r=1.4)
    text(ax, 64, 51, "same_fields", size=11.5, ha="center")
    text(ax, 64, 47, sf, size=14, color=GREEN, weight="bold")
    text(ax, 64, 44.5, "same_order", size=11.5, ha="center")
    text(ax, 64, 41, so, size=14, color=ORANGE, weight="bold")
    dc, df = status_colors("HOLD")
    box(ax, 52, 30, 24, 7, face=df, edge=dc, lw=2.6, r=1.2)
    text(ax, 64, 33.5, "decision  HOLD", size=13, color=dc, weight="bold")
    msg = ("field set matches (TRUE), but this is not enough on its own"
           if not order else "order differs (FALSE) -> mandatory parity gate returns HOLD")
    text(ax, W / 2, 20, msg, size=13.5, color=(ORANGE if order else MUTED),
         weight="bold" if order else "normal")
    frozen_tag(ax)
    save(f, VID, state, BASE)


def render():
    for s in ["set-check", "order-check"]:
        draw(s)


if __name__ == "__main__":
    render()
