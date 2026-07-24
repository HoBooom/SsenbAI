#!/usr/bin/env python3
"""question-shapes-evidence — 질문이 바뀌면 필요한 증거도 바뀐다 (frames, 3 states).

학습 포인트: summarize(요약) vs effect-estimate(효과 추정) vs predict(예측)는
서로 다른 데이터/출력/검증을 요구한다.

레이아웃: 3열 데이터 흐름 도식. 각 열 = 카드 스택 [Question] -> [Data shape] -> [Output]
-> [Validation]. 선택된 상태의 열은 PRIMARY로 강조, 나머지 열은 FAINT.
프레임 안 한글 없음 — 영문/숫자만. 3상태 모두 정확히 1280x720.

상태: summarize / effect-estimate / predict (각자 자기 열을 파랑 강조).
실행: .venv/bin/python src/question-shapes-evidence.py
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyArrowPatch

plt.rcParams["font.family"] = "DejaVu Sans"
plt.rcParams["axes.unicode_minus"] = False

CANVAS = "#ffffff"
INK = "#1a1a1a"
PRIMARY = "#0066cc"; PRIMARY_FILL = "#dbe9fb"
ORANGE = "#e8730c"; ORANGE_FILL = "#fce4cf"
MUTED = "#6b7280"; FAINT = "#d3d8e0"

OUT = Path(__file__).resolve().parent.parent / "frames" / "question-shapes-evidence"

ROW_LABELS = ["Question", "Data shape", "Output", "Validation"]

COLUMNS = [
    {
        "id": "summarize", "header": "Summarize",
        "cards": ["What happened?", "Observational rollup",
                  "Estimates by channel / region", "Sample / breakdown"],
    },
    {
        "id": "effect-estimate", "header": "Effect estimate",
        "cards": ["Did it cause?", "Randomized / comparison groups",
                  "Effect + interval", "Identification design"],
    },
    {
        "id": "predict", "header": "Predict",
        "cards": ["Who will?", "Repeated labeled rows",
                  "Score / probability", "Holdout performance"],
    },
]

# geometry (units = 0.1 inch; frame is 12.8 x 7.2)
COL_CX = [4.05, 7.35, 10.65]      # column centers
CARD_W = 2.75
CARD_H = 0.92
ROW_CY = [5.05, 3.75, 2.45, 1.15]  # card center y, top to bottom


def render(state):
    fig, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    fig.patch.set_facecolor(CANVAS)
    ax.set_facecolor(CANVAS)
    ax.set_position([0, 0, 1, 1])
    ax.set_xlim(0, 12.8)
    ax.set_ylim(0, 7.2)
    ax.set_aspect("equal")
    ax.axis("off")

    # ---- Title ----
    ax.text(0.5, 6.82, "Question shapes the evidence",
            ha="left", va="center", fontsize=25, color=INK, fontweight="bold")
    ax.text(0.5, 6.36, "Same request, three shapes: the data, output and validation "
                       "all change with the question.",
            ha="left", va="center", fontsize=13, color=MUTED)

    # ---- Row labels (left rail) ----
    for lbl, cy in zip(ROW_LABELS, ROW_CY):
        ax.text(1.05, cy, lbl, ha="center", va="center", fontsize=13.5,
                color=INK, fontweight="bold", rotation=0)
    ax.add_patch(Rectangle((0.4, ROW_CY[-1] - CARD_H / 2 - 0.05), 1.3,
                           (ROW_CY[0] + CARD_H / 2) - (ROW_CY[-1] - CARD_H / 2) + 0.05,
                           facecolor="#f6f7f9", edgecolor=FAINT, lw=1.2, zorder=0,
                           joinstyle="miter"))

    for col in COLUMNS:
        active = (col["id"] == state)
        cx = COL_CX[COLUMNS.index(col)]

        if active:
            edge, face, tcol, lw = PRIMARY, PRIMARY_FILL, INK, 3.0
            hcol = PRIMARY
        else:
            edge, face, tcol, lw = FAINT, CANVAS, MUTED, 1.8
            hcol = MUTED

        # column header
        ax.text(cx, 6.02, col["header"], ha="center", va="center",
                fontsize=17, color=hcol, fontweight="bold")
        if active:
            ax.add_patch(Rectangle((cx - CARD_W / 2, 5.78), CARD_W, 0.42,
                                   facecolor=PRIMARY, edgecolor="none", zorder=0,
                                   alpha=0.10))

        # cards + connecting arrows
        for i, (txt, cy) in enumerate(zip(col["cards"], ROW_CY)):
            # arrow from previous card down to this one
            if i > 0:
                y0 = ROW_CY[i - 1] - CARD_H / 2 - 0.02
                y1 = cy + CARD_H / 2 + 0.02
                ax.add_patch(FancyArrowPatch((cx, y0), (cx, y1),
                             arrowstyle="-|>", mutation_scale=14,
                             color=(PRIMARY if active else FAINT),
                             lw=(2.6 if active else 1.6), zorder=1))
            # first row question card gets a stronger tint
            f = face
            if active and i == 0:
                f = "#c9def8"
            ax.add_patch(Rectangle((cx - CARD_W / 2, cy - CARD_H / 2), CARD_W, CARD_H,
                                   facecolor=f, edgecolor=edge, lw=lw, zorder=2,
                                   joinstyle="miter"))
            # wrap text if long
            words = txt.split(" ")
            if len(txt) > 20 and len(words) > 2:
                mid = len(words) // 2
                # balance split at slash if present
                if "/" in txt:
                    parts = [p.strip() for p in txt.split("/")]
                    disp = parts[0] + " /\n" + " / ".join(parts[1:])
                else:
                    disp = " ".join(words[:mid]) + "\n" + " ".join(words[mid:])
            else:
                disp = txt
            fs = 13.5 if active else 12
            ax.text(cx, cy, disp, ha="center", va="center", fontsize=fs,
                    color=tcol, fontweight="bold" if active else "normal", zorder=3,
                    linespacing=1.2)

    # ---- Bottom emphasis caption ----
    active_col = next(c for c in COLUMNS if c["id"] == state)
    cap = (f"Selected: {active_col['header']}  ->  needs "
           f"{active_col['cards'][1].lower()} + {active_col['cards'][3].lower()}.")
    ax.add_patch(Rectangle((0.4, 0.18), 12.0, 0.42, facecolor=CANVAS,
                           edgecolor=FAINT, lw=1.4, zorder=1, joinstyle="miter"))
    ax.text(0.58, 0.39, cap, ha="left", va="center", fontsize=13,
            color=PRIMARY, fontweight="bold")

    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / f"{state}.webp", format="webp", facecolor=CANVAS, dpi=100)
    plt.close(fig)
    print(f"rendered {state}.webp")


if __name__ == "__main__":
    for s in ["summarize", "effect-estimate", "predict"]:
        render(s)
