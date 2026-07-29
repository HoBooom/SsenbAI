#!/usr/bin/env python3
"""program-rules-vs-learned-rules — 규칙 작성 프로그래밍 vs 데이터 학습 (frames, 2 states).

학습 포인트(Chollet의 고전적 대비): 전통적 프로그래밍은 사람이 [Rules]+[Data]를 넣어
프로그램이 [Answers]를 내지만, 기계학습은 [Data]+[Answers](예시)를 넣어 학습이
[Rules/Model]을 거꾸로 찾아낸다. 입력과 출력의 자리가 뒤바뀌는 것이 핵심.

레이아웃: 위/아래 두 레인을 항상 함께 그리되, 상태에 따라 한 레인을 진하게(PRIMARY),
다른 레인을 옅게(FAINT) 표시해 비교를 강조한다. 프레임 안 한글 없음 — 영문/기호만.
두 상태 모두 정확히 1280x720(set_position 전체 채움 + bbox_inches 미사용).

상태:
  classical: 위 레인(Traditional programming) 강조.
  learning:  아래 레인(Machine learning) 강조.

실행: ../../../../tools/viz/.venv/bin/python src/program-rules-vs-learned-rules.py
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

OUT = Path(__file__).resolve().parent.parent / "frames" / "program-rules-vs-learned-rules"

STATES = ["classical", "learning"]


def box(ax, x, y, w, h, title, sub, active, accent=PRIMARY, fill=PRIMARY_FILL):
    if active:
        edge, lw, face, tcol, scol = accent, 2.8, fill, INK, INK
    else:
        edge, lw, face, tcol, scol = FAINT, 1.6, CANVAS, MUTED, MUTED
    ax.add_patch(Rectangle((x, y), w, h, facecolor=face, edgecolor=edge,
                           linewidth=lw, zorder=2, joinstyle="miter"))
    if sub:
        ax.text(x + w / 2, y + h * 0.63, title, ha="center", va="center",
                fontsize=16, color=tcol, fontweight="bold", zorder=3)
        ax.text(x + w / 2, y + h * 0.30, sub, ha="center", va="center",
                fontsize=10.5, color=scol, zorder=3)
    else:
        ax.text(x + w / 2, y + h / 2, title, ha="center", va="center",
                fontsize=16, color=tcol, fontweight="bold", zorder=3)


def arrow(ax, x0, x1, y, active, accent=PRIMARY):
    col = accent if active else FAINT
    lw = 2.8 if active else 1.5
    ax.add_patch(FancyArrowPatch((x0, y), (x1, y), arrowstyle="-|>",
                                 mutation_scale=20, color=col, lw=lw, zorder=1))


def plus(ax, x, y, active):
    col = INK if active else MUTED
    ax.text(x, y, "+", ha="center", va="center", fontsize=22,
            color=col, fontweight="bold", zorder=3)


def lane(ax, y_mid, lane_name, in1, in2, proc, out, active, accent, fill):
    h = 0.9
    y = y_mid - h / 2
    # lane tag on far left
    ax.text(0.35, y_mid, lane_name, ha="left", va="center", fontsize=12.5,
            color=(accent if active else MUTED), fontweight="bold", rotation=90)
    # two stacked input boxes
    ix = 1.05
    box(ax, ix, y_mid + 0.08, 2.05, 0.78, in1, None, active, accent, fill)
    box(ax, ix, y_mid - 0.86, 2.05, 0.78, in2, None, active, accent, fill)
    plus(ax, ix + 1.02, y_mid, active)
    arrow(ax, ix + 2.15, 4.55, y_mid, active, accent)
    # process box
    box(ax, 4.65, y, 2.7, h, proc, None, active, accent, fill)
    arrow(ax, 7.45, 8.55, y_mid, active, accent)
    # output box
    box(ax, 8.65, y, 3.0, h, out[0], out[1], active, accent, fill)


def render(state):
    active_top = state == "classical"

    fig, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    fig.patch.set_facecolor(CANVAS)
    ax.set_facecolor(CANVAS)
    ax.set_position([0, 0, 1, 1])
    ax.set_xlim(0, 12.8)
    ax.set_ylim(0, 7.2)
    ax.set_aspect("equal")
    ax.axis("off")

    # title
    if active_top:
        t = "Traditional programming: a person writes the rules"
    else:
        t = "Machine learning: the rules are learned from data"
    ax.text(0.4, 6.82, t, ha="left", va="center", fontsize=20,
            color=INK, fontweight="bold")

    # top lane: CLASSICAL   Rules + Data -> Program -> Answers
    lane(ax, 5.05, "CLASSICAL",
         "Rules", "Data", "Classical\nprogram",
         ("Answers", "output"), active_top, PRIMARY, PRIMARY_FILL)

    # bottom lane: MACHINE LEARNING   Data + Answers -> Learning -> Rules/Model
    lane(ax, 2.25, "MACHINE\nLEARNING",
         "Data", "Answers", "Learning\nalgorithm",
         ("Model", "learned rules"), not active_top, ORANGE, ORANGE_FILL)

    # note strip
    if active_top:
        note = "Inputs = Rules + Data.  The program applies the given rules to make Answers."
        ncol = PRIMARY
    else:
        note = "Inputs = Data + Answers (examples).  Training searches for the Model (the rules)."
        ncol = ORANGE
    ax.add_patch(Rectangle((0.4, 0.2), 12.0, 0.5, facecolor=CANVAS,
                           edgecolor=FAINT, lw=1.4, zorder=1, joinstyle="miter"))
    ax.text(0.6, 0.45, note, ha="left", va="center", fontsize=13,
            color=ncol, fontweight="bold", zorder=2)

    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / f"{state}.webp", format="webp", facecolor=CANVAS, dpi=100)
    plt.close(fig)
    print(f"rendered {state}.webp")


if __name__ == "__main__":
    for s in STATES:
        render(s)
