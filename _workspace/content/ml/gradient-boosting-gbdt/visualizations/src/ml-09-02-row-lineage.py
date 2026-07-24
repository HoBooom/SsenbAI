import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from ch9common import *

# V9-2-5 · Source row vs durability fixture lineage.
# Fixed: UCI row 2297, original Seconds of Use = 9318, transformed = NaN,
# reason = missing-route fixture.
VIZ = "ml-09-02-row-lineage"
COLS = ["source row ID", "original value", "transformed value", "reason"]
CX = [8.0, 36.0, 64.0, 92.0]   # column left edges
CW = 28.0
HEAD_Y, HEAD_H = 46.0, 6.5
DATA_Y, DATA_H = 26.0, 19.0


def hatch(ax, x, y, w, h, color=ORANGE):
    # diagonal pattern from helper hairlines only
    step = 3.0
    n = int((w + h) / step) + 1
    for i in range(n):
        d = i * step
        x1, y1 = x + d, y
        x2, y2 = x, y + d
        if x1 > x + w:
            y1 = y + (x1 - (x + w))
            x1 = x + w
        if y2 > y + h:
            x2 = x + (y2 - (y + h))
            y2 = y + h
        hairline(ax, x1, y1, x2, y2, color=color, lw=1.8)


def render(state):
    missing = state == "missing-fixture"
    f, ax = new_fig()
    title(ax, "Row lineage: real value vs durability fixture",
          sub="UCI Iranian Churn -- source row 2297")

    # header row
    for x, name in zip(CX, COLS):
        box(ax, x, HEAD_Y, CW, HEAD_H, face=INK, edge=INK, lw=2.4)
        text(ax, x + CW / 2, HEAD_Y + HEAD_H / 2, name, size=13, color="#ffffff")

    # data cells
    for x in CX:
        box(ax, x, DATA_Y, CW, DATA_H, face=CANVAS, edge=INK, lw=2.4)

    # col 1 : source row ID
    text(ax, CX[0] + CW / 2, DATA_Y + DATA_H / 2 + 1.5, "2297", size=20, color=INK, mono=True)
    text(ax, CX[0] + CW / 2, DATA_Y + 3.4, "UCI CSV row", size=12, color=MUTED)

    # col 2 : original value
    text(ax, CX[1] + CW / 2, DATA_Y + DATA_H / 2 + 2.5, "Seconds of Use", size=13, color=MUTED)
    text(ax, CX[1] + CW / 2, DATA_Y + DATA_H / 2 - 2.5, "9318", size=20, color=INK, mono=True)

    # col 3 : transformed value
    cx3 = CX[2] + CW / 2
    if missing:
        hatch(ax, CX[2] + 1.2, DATA_Y + 1.2, CW - 2.4, DATA_H - 2.4)
        box(ax, CX[2], DATA_Y, CW, DATA_H, face="none", edge=ORANGE, lw=2.8, dashed=True)
        text(ax, cx3, DATA_Y + DATA_H / 2 + 2.5, "NaN", size=22, color=ORANGE, mono=True)
        badge(ax, cx3, DATA_Y + 4.2, "fixture", face=ORANGE, size=12)
    else:
        text(ax, cx3, DATA_Y + DATA_H / 2 + 2.0, "9318", size=20, color=INK, mono=True)
        text(ax, cx3, DATA_Y + 4.2, "(unchanged)", size=12.5, color=MUTED)

    # col 4 : reason
    cx4 = CX[3] + CW / 2
    if missing:
        text(ax, cx4, DATA_Y + DATA_H / 2 + 2.5, "missing-route", size=14, color=ORANGE)
        text(ax, cx4, DATA_Y + DATA_H / 2 - 1.5, "fixture", size=14, color=ORANGE)
        text(ax, cx4, DATA_Y + 3.6, "(author-injected)", size=12, color=MUTED)
    else:
        text(ax, cx4, DATA_Y + DATA_H / 2 + 2.5, "UCI actual", size=14, color=INK)
        text(ax, cx4, DATA_Y + DATA_H / 2 - 1.5, "value", size=14, color=INK)
        text(ax, cx4, DATA_Y + 3.6, "known route", size=12, color=MUTED)

    # state badge
    badge(ax, 98, 57, f"state: {state}", face=ORANGE if missing else PRIMARY,
          size=13, pad_w=54)

    # legend for pattern
    hatch(ax, 10, 15, 8, 4, color=ORANGE)
    box(ax, 10, 15, 8, 4, face="none", edge=ORANGE, lw=1.8, dashed=True)
    text(ax, 20, 17, "hatch = injected fixture, not real data", size=13,
         color=INK, ha="left")

    caption(ax, "The transform is a model-contract test, not data cleaning.")
    save(f, VIZ, state)


if __name__ == "__main__":
    render("original")
    render("missing-fixture")
