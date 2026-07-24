#!/usr/bin/env python3
"""split-design-states — 같은 데이터를 세 가지 기준으로 나눴을 때 (§3).

상태: random(무작위) → time(시간 순) → group(유저 단위).
본문 code 블록과 같은 데이터(chapter_data.build)를 그대로 쓴다.
"""
from pathlib import Path

import numpy as np
import pandas as pd
from matplotlib.patches import Rectangle

from chapter_data import build
from textframe import (INK, PRIMARY, PRIMARY_FILL, ORANGE, ORANGE_FILL,
                       MUTED, FAINT, MONO, SANS, canvas, save)

OUT = Path(__file__).resolve().parent.parent / "frames" / "split-design-states"

clean = build()
cut = clean["order_ts"].quantile(0.8)

# 세 가지 분할의 test 마스크
time_test = clean["order_ts"] >= cut
shuffled = clean.sample(frac=1, random_state=0)
rand_test = clean.index.isin(shuffled.iloc[160:].index)
time_test_users = set(clean.loc[time_test, "user_id"])
group_test_users = sorted(clean["user_id"].unique())[:12]
group_test = clean["user_id"].isin(group_test_users)


def overlap(mask):
    tr = set(clean.loc[~mask, "user_id"])
    te = set(clean.loc[mask, "user_id"])
    return len(tr & te)


STATES = {
    "random": {
        "mask": pd.Series(rand_test, index=clean.index),
        "title": "Random split",
        "rule": "shuffle all rows, take 20% as test",
        "flag": ("FUTURE LEAKS INTO TRAIN", ORANGE),
        "note": "test rows sit inside the train period, week by week",
    },
    "time": {
        "mask": time_test,
        "title": "Time-based split",
        "rule": "train = before the cut date, test = after",
        "flag": ("NO FUTURE IN TRAIN", PRIMARY),
        "note": "no train row is dated after the cut",
    },
    "group": {
        "mask": group_test,
        "title": "Group split (by user)",
        "rule": "every order of a user goes to one side only",
        "flag": ("NO USER ON BOTH SIDES", PRIMARY),
        "note": "a user is either fully in train or fully in test",
    },
}

X0, X1 = 9.0, 91.0
Y_BAND = 52.0
t0 = clean["order_ts"].min()
span = (clean["order_ts"].max() - t0).days


def xpos(ts):
    return X0 + (ts - t0).days / span * (X1 - X0)


def draw(state):
    cfg = STATES[state]
    mask = np.asarray(cfg["mask"])
    fig, ax = canvas()

    ax.text(50, 92, "One dataset, three ways to split it", ha="center", va="center",
            fontsize=20, color=INK, fontfamily=SANS, fontweight="bold")
    ax.text(50, 84.5, cfg["title"], ha="center", va="center", fontsize=16,
            color=PRIMARY, fontfamily=SANS, fontweight="bold")
    ax.text(50, 78.5, cfg["rule"], ha="center", va="center", fontsize=14,
            color=MUTED, fontfamily=SANS)

    # 타임라인 축
    ax.plot([X0, X1], [Y_BAND - 9.0, Y_BAND - 9.0], color=INK, linewidth=2.4, zorder=2)
    for m, lab in ((pd.Timestamp("2025-01-01"), "Jan"), (pd.Timestamp("2025-02-01"), "Feb"),
                   (pd.Timestamp("2025-03-01"), "Mar"), (pd.Timestamp("2025-03-31"), "Mar 31")):
        x = xpos(m)
        ax.plot([x, x], [Y_BAND - 10.6, Y_BAND - 9.0], color=INK, linewidth=2.0, zorder=2)
        ax.text(x, Y_BAND - 13.4, lab, ha="center", va="center", fontsize=13,
                color=MUTED, fontfamily=MONO)

    rng = np.random.default_rng(7)
    ys = Y_BAND + rng.uniform(-7.5, 7.5, len(clean))
    xs = np.array([xpos(t) for t in clean["order_ts"]])
    ax.scatter(xs[~mask], ys[~mask], s=26, color=PRIMARY, zorder=3, edgecolors="none")
    ax.scatter(xs[mask], ys[mask], s=34, color=ORANGE, zorder=4, edgecolors="none")

    if state == "time":
        xc = xpos(cut)
        ax.plot([xc, xc], [Y_BAND - 12.0, Y_BAND + 13.0], color=INK, linewidth=3.0,
                linestyle="--", zorder=5)
        ax.text(xc, Y_BAND + 15.5, "cut  2025-03-16", ha="center", va="center",
                fontsize=13.5, color=INK, fontfamily=MONO, fontweight="bold", zorder=5)

    ax.add_patch(Rectangle((X0, Y_BAND + 19.0), 14, 5.0, facecolor=PRIMARY_FILL,
                           edgecolor=PRIMARY, linewidth=2.0, zorder=3, joinstyle="miter"))
    ax.text(X0 + 7, Y_BAND + 21.5, "train", ha="center", va="center", fontsize=13,
            color=PRIMARY, fontfamily=MONO, fontweight="bold", zorder=5)
    ax.add_patch(Rectangle((X0 + 16, Y_BAND + 19.0), 14, 5.0, facecolor=ORANGE_FILL,
                           edgecolor=ORANGE, linewidth=2.0, zorder=3, joinstyle="miter"))
    ax.text(X0 + 23, Y_BAND + 21.5, "test", ha="center", va="center", fontsize=13,
            color=ORANGE, fontfamily=MONO, fontweight="bold", zorder=5)

    # 판정 박스
    flag, fc = cfg["flag"]
    ax.add_patch(Rectangle((9, 12.0), 82, 18.0, facecolor="#ffffff", edgecolor=fc,
                           linewidth=3.0, zorder=3, joinstyle="miter"))
    ax.text(12, 25.0, flag, ha="left", va="center", fontsize=16, color=fc,
            fontfamily=SANS, fontweight="bold", zorder=5)
    ax.text(12, 20.0, cfg["note"], ha="left", va="center", fontsize=13.5, color=INK,
            fontfamily=SANS, zorder=5)
    n_over = overlap(np.asarray(cfg["mask"], dtype=bool))
    ax.text(12, 15.5, f"users appearing on both sides: {n_over}", ha="left", va="center",
            fontsize=14, color=ORANGE if n_over else PRIMARY, fontfamily=MONO,
            fontweight="bold", zorder=5)
    save(fig, OUT, state)


for s in STATES:
    draw(s)
