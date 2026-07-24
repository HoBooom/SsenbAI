#!/usr/bin/env python3
"""V9-5-3 keys of train.validation.test.

train = gradient GEAR, validation = stop SWITCH, test = sealed vault (LOCK).
3 fixed partitions, best round 5, stop round 7, evaluate-once rule.
States: training, validation-stop, test-sealed. train/val arrows move; test stays
locked. Icon-like box shapes + ASCII labels. No CJK inside frame.
"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from ch9common import *

VIZ = "ml-09-05-partition-keys"

# fixed geometry
TRAIN = (7.0, 41.0, 30.0, 16.0)
VALID = (7.0, 17.0, 30.0, 16.0)
MODEL = (52.0, 29.0, 26.0, 18.0)
TEST = (95.0, 27.0, 26.0, 22.0)


def icon(ax, geo, tag, name, sub, active, edge_on):
    x, y, w, h = geo
    face = ORANGE_FILL if active else FAINT_FILL
    edge = ORANGE if active else INK
    box(ax, x, y, w, h, face=face, edge=edge, lw=3.4 if active else 2.4)
    text(ax, x + w / 2, y + h - 3.4, tag, size=15,
         color=ORANGE if active else INK, mono=True)
    text(ax, x + w / 2, y + h - 8.4, name, size=15, color=INK)
    text(ax, x + w / 2, y + 3.0, sub, size=11, color=MUTED, weight="normal")


def render(state):
    f, ax = new_fig()
    title(ax, "Early stopping uses validation, never test",
          sub="train=GEAR  validation=SWITCH  test=LOCK  |  evaluate test once")

    icon(ax, TRAIN, "[ GEAR ]", "train", "gradient updates", state == "training", True)
    icon(ax, VALID, "[SWITCH]", "validation", "stop signal", state == "validation-stop",
         True)

    # model box (always present)
    mx, my, mw, mh = MODEL
    box(ax, mx, my, mw, mh, face=CANVAS, edge=PRIMARY, lw=2.8)
    text(ax, mx + mw / 2, my + mh - 4.0, "MODEL", size=17, color=PRIMARY)
    text(ax, mx + mw / 2, my + mh / 2 - 1.0, "best r=5", size=13, color=INK)
    text(ax, mx + mw / 2, my + 3.2, "stop r=7", size=13, color=MUTED, weight="normal")

    # test vault — always LOCKED (sealed)
    tx, ty, tw, th = TEST
    box(ax, tx, ty, tw, th, face=FAINT_FILL, edge=INK, lw=2.8)
    box(ax, tx + tw / 2 - 3.0, ty + th - 8.0, 6.0, 4.0, face=CANVAS, edge=INK, lw=2.2)
    text(ax, tx + tw / 2, ty + th - 12.0, "[ LOCK ]", size=15, color=INK, mono=True)
    text(ax, tx + tw / 2, ty + th - 16.5, "test", size=15, color=INK)
    text(ax, tx + tw / 2, ty + 2.8, "SEALED - open once", size=10, color=MUTED,
         weight="normal")

    # arrows: train -> model, validation -> model
    train_hot = state == "training"
    val_hot = state == "validation-stop"
    arrow(ax, TRAIN[0] + TRAIN[2], TRAIN[1] + TRAIN[3] / 2, mx, my + mh * 0.68,
          color=ORANGE if train_hot else FAINT, lw=3.0 if train_hot else 2.0)
    text(ax, 44.5, 50.5, "grad", size=11, color=ORANGE if train_hot else MUTED,
         weight="normal")
    arrow(ax, VALID[0] + VALID[2], VALID[1] + VALID[3] / 2, mx, my + mh * 0.28,
          color=ORANGE if val_hot else FAINT, lw=3.0 if val_hot else 2.0)
    text(ax, 44.5, 22.5, "stop?", size=11, color=ORANGE if val_hot else MUTED,
         weight="normal")

    if state == "test-sealed":
        # forbidden connection test -> eval_set
        arrow(ax, tx, ty + th / 2, mx + mw, my + mh / 2, color="#b23b3b", lw=2.6,
              dashed=True)
        text(ax, 85.5, my + mh / 2 + 3.0, "X", size=20, color="#b23b3b")
        text(ax, 85.5, my + mh / 2 - 3.4, "eval_set", size=10, color="#b23b3b",
             weight="normal")
        caption(ax, "Connect test to eval_set and the final report is no longer independent")
    elif state == "training":
        caption(ax, "Each round the GEAR applies gradient updates to add one tree")
    else:  # validation-stop
        caption(ax, "The SWITCH watches validation: best at round 5, stops at round 7")

    save(f, VIZ, state)


if __name__ == "__main__":
    for st in ["training", "validation-stop", "test-sealed"]:
        render(st)
