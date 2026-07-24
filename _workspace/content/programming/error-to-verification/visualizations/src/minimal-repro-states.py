#!/usr/bin/env python3
"""4.3 — 최소 재현 예로 줄여 가는 과정.

상태: full(전체 파이프라인) → trimmed(주변 제거) → minimal(함수 하나 + 행 하나).
본문 결속: parse_eta / eta_minutes='unknown'(노트북 nb-s3-repro).
"""
from pathlib import Path

from textframe import (FAINT, INK, MUTED, ORANGE, ORANGE_FILL, PRIMARY,
                       PRIMARY_FILL, band, canvas, note, save, title)

OUT = Path(__file__).resolve().parents[1] / "frames" / "minimal-repro-states"

# (라벨, 보조, 남는 단계인가)
STEPS = [
    ("db query: load 2,400 shipments", "not needed to fail", False),
    ("logging setup", "not needed to fail", False),
    ("for row in rows:", "not needed to fail", False),
    ('parse_eta({"eta_minutes": "unknown"})', "still fails", True),
    ("model input / training", "not needed to fail", False),
]
X0, W, H, GAP = 20.0, 60.0, 10.5, 3.0
Y_TOP = 74.0


def draw(state):
    fig, ax = canvas()
    heads = {
        "full": "The failure as first seen — inside a whole pipeline",
        "trimmed": "Delete one part at a time; does it still fail?",
        "minimal": "Minimal reproducible example — one call, one row",
    }
    title(ax, heads[state])

    for i, (label, sub, keep) in enumerate(STEPS):
        y = Y_TOP - i * (H + GAP)
        if state == "full":
            face, edge, tc, lw = "#ffffff", INK, INK, 2.6
        elif state == "trimmed":
            if keep:
                face, edge, tc, lw = PRIMARY_FILL, PRIMARY, PRIMARY, 2.8
            else:
                face, edge, tc, lw = "#ffffff", FAINT, FAINT, 1.6
        else:
            if keep:
                face, edge, tc, lw = ORANGE_FILL, ORANGE, ORANGE, 3.0
            else:
                face, edge, tc, lw = "#ffffff", FAINT, FAINT, 1.2
        band(ax, X0, y, W, H, face, edge, lw=lw)
        note(ax, X0 + W / 2, y + H / 2 + 1.4, label, tc, size=14.5, ha="center")
        show_sub = state != "full" and (keep or state == "trimmed")
        note(ax, X0 + W / 2, y + 2.8, sub if show_sub else "", tc, size=11.5,
             ha="center", weight="normal")
        if state != "minimal" and i < len(STEPS) - 1:
            ax.annotate("", xy=(X0 + W / 2, y - GAP + 0.4), xytext=(X0 + W / 2, y - 0.4),
                        arrowprops=dict(arrowstyle="-|>",
                                        color=INK if state == "full" else FAINT,
                                        linewidth=2.0, mutation_scale=16))

    if state == "full":
        note(ax, 50.0, 12.0, "ValueError: invalid literal for int(): 'unknown'",
             INK, size=15, ha="center")
    elif state == "trimmed":
        note(ax, 50.0, 12.0, "same exception type, same message  ->  the deleted parts were not the cause",
             PRIMARY, size=14.5, ha="center")
    else:
        note(ax, 50.0, 12.0, "4 lines reproduce it — safe to share, sharp to discuss",
             ORANGE, size=15.5, ha="center")
    note(ax, 50.0, 5.5, "shrink until deleting one more makes the failure disappear",
         MUTED, size=13, ha="center", weight="normal")
    save(fig, OUT, state)


for s in ("full", "trimmed", "minimal"):
    draw(s)
