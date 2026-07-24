#!/usr/bin/env python3
"""V11-21 · 전처리 누수 전후 pipeline.

난점: scaler를 전체 데이터에 fit하면 validation 통계가 parameter로 새어 들어간다.
표현: leak은 전체 fit + validation->scaler 역류 화살표(ORANGE), fold-local은 train만 fit.
      고정 수치: train [10,12,14,16] mean=13 std=2.236 vs 전체 [.,40] mean=18.4.
출처: scikit-learn Pipeline & common pitfalls guide.
실행: /Users/hobongs/Desktop/SsenbAI/tools/viz/.venv/bin/python preprocessing-leakage-pipeline.py
"""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from tableframe import (  # noqa: E402
    canvas, title, note, table, save, box, arrow,
    CANVAS, INK, PRIMARY, PRIMARY_FILL, ORANGE, ORANGE_FILL, MUTED,
)

OUT = Path(__file__).resolve().parent.parent / "frames" / "preprocessing-leakage-pipeline"
STATES = ["leak", "fold-local"]


def draw(state):
    fig, ax = canvas()
    leak = (state == "leak")
    title(ax, "Preprocessing leakage: where is the scaler fit?")

    # TRAIN box
    box(ax, 7.0, 58.0, 26.0, 14.0, "TRAIN\n[10,12,14,16]", face=PRIMARY_FILL,
        edge=PRIMARY, tcol=INK, fs=12.5)
    # VALIDATION box
    box(ax, 7.0, 36.0, 26.0, 14.0, "VALIDATION\n[40]", face=ORANGE_FILL,
        edge=ORANGE, tcol=INK, fs=12.5)
    # SCALER box
    sface = ORANGE_FILL if leak else PRIMARY_FILL
    sedge = ORANGE if leak else PRIMARY
    scope = "fit on ALL rows" if leak else "fit on TRAIN only"
    box(ax, 52.0, 47.0, 30.0, 16.0, f"StandardScaler\n{scope}", face=sface,
        edge=sedge, tcol=INK, fs=12.5)

    # arrows: train -> scaler (always used to fit)
    arrow(ax, (33.0, 65.0), (52.0, 58.0), color=PRIMARY, lw=2.6)
    if leak:
        # validation -> scaler (leak)
        arrow(ax, (33.0, 43.0), (52.0, 51.0), color=ORANGE, lw=2.8)
        note(ax, 34.0, 34.5, "validation mean leaks into scaler params",
             color=ORANGE, size=12, ha="left")
    else:
        # scaler -> validation (transform only)
        arrow(ax, (52.0, 50.0), (33.0, 44.5), color=MUTED, lw=2.4)
        note(ax, 34.0, 34.5, "validation is only transformed, never fit",
             color=PRIMARY, size=12, ha="left")

    # numeric table
    header = ["fit scope", "mean", "scale", "T(40)"]
    trows = [
        ["whole (leak)", "18.4", "10.98", "1.97"],
        ["fold-train", "13.0", "2.236", "12.07"],
    ]
    hi = 0 if leak else 1
    style = {(hi, c): ((ORANGE_FILL if leak else PRIMARY_FILL),
                       (ORANGE if leak else PRIMARY), INK, "bold") for c in range(4)}
    table(ax, 20.0, 26.0, header, trows, col_w=[20, 9, 10, 10], row_h=6.0, fs=12,
          cell_style=style, label="scaler params and transformed validation value")

    note(ax, 7.0, 79.0, f"state: {state}", color=MUTED, size=12, ha="left")
    note(ax, 20.0, 6.0, "including validation in the scaler fit is leakage",
         color=INK, size=13.5, ha="left")
    save(fig, OUT, state)


for s in STATES:
    draw(s)
