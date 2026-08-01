#!/usr/bin/env python3
"""gan-two-player-states — GAN 생성자/판별자 구조, 3상태 프레임 (content-schema §6.1).

상태: generator(노이즈 z -> 생성자 G -> 가짜 G(z))
      discriminator(진짜 x와 가짜 G(z)가 판별자 D로 들어가 점수 0~1을 받음)
      loop(D 업데이트와 G 업데이트가 번갈아 반복되는 훈련 루프)
학습 포인트: GAN은 하나의 모델이 아니라, 목표가 반대인 두 신경망이
서로에게 신호를 주며 배우는 구조다. (9.3 memo ①)

렌더 도구: matplotlib(vizstyle) 다이어그램. 다중 상태 — 고정 캔버스 1280x720
(conversion-spec §6.1), 모든 상태 동일 배치(활성 경로만 강조). 프레임 안 한글 없음.
실행(레포 루트에서):
  tools/viz/.venv/bin/python _workspace/content/math/generative-ai-math/visualizations/src/gan-two-player-states.py
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]  # SsenbAI/
sys.path.insert(0, str(ROOT / "tools" / "viz"))

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, Rectangle

from vizstyle import (CANVAS, FAINT, INK, MUTED, ORANGE, ORANGE_FILL, PRIMARY,
                      PRIMARY_FILL)

OUT = Path(__file__).resolve().parent.parent / "frames" / "gan-two-player-states"
OUT.mkdir(parents=True, exist_ok=True)

# 고정 배치 (xlim 0..16, ylim 0..9)
BOXES = {
    "z":    (0.6, 5.9, 2.6, 1.4, "noise  z"),
    "G":    (4.4, 5.7, 3.0, 1.8, "G\ngenerator"),
    "fake": (8.6, 5.9, 2.9, 1.4, "fake  G(z)"),
    "real": (8.6, 1.7, 2.9, 1.4, "real  x"),
    "D":    (12.4, 3.6, 3.0, 1.8, "D\ndiscriminator"),
}
SCORE_XY = (13.9, 2.3)   # D 출력 점수 텍스트 위치


def box(ax, key, active, fill=None):
    x, y, w, h, label = BOXES[key]
    edge = INK if active else FAINT
    tcol = INK if active else FAINT
    face = fill if (active and fill) else CANVAS
    ax.add_patch(Rectangle((x, y), w, h, facecolor=face, edgecolor=edge,
                           linewidth=2.8 if active else 2.0, joinstyle="miter", zorder=2))
    ax.text(x + w / 2, y + h / 2, label, ha="center", va="center",
            fontsize=16, color=tcol, fontweight="bold", zorder=3)


def edge_pt(key, side):
    x, y, w, h, _ = BOXES[key]
    return {"l": (x, y + h / 2), "r": (x + w, y + h / 2),
            "t": (x + w / 2, y + h), "b": (x + w / 2, y)}[side]


def arrow(ax, p0, p1, active, color=INK, lw=3.0, curve=0.0, label=None,
          label_dxy=(0, 0.4), ls="-"):
    c = color if active else FAINT
    a = FancyArrowPatch(p0, p1, arrowstyle="-|>", mutation_scale=24, color=c,
                        linewidth=lw if active else 1.6, zorder=4, linestyle=ls,
                        connectionstyle=f"arc3,rad={curve}")
    ax.add_patch(a)
    if label and active:
        mx, my = (p0[0] + p1[0]) / 2 + label_dxy[0], (p0[1] + p1[1]) / 2 + label_dxy[1]
        ax.text(mx, my, label, ha="center", fontsize=14.5, color=c, fontweight="bold")


def base(title, subtitle):
    f = plt.figure(figsize=(12.8, 7.2), dpi=100)
    f.patch.set_facecolor(CANVAS)
    ax = f.add_axes([0.0, 0.0, 1.0, 1.0])
    ax.set_facecolor(CANVAS)
    ax.set_xlim(0, 16)
    ax.set_ylim(0, 9)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.text(8.0, 8.5, title, ha="center", fontsize=24, color=PRIMARY, fontweight="bold")
    ax.text(8.0, 7.95, subtitle, ha="center", fontsize=15, color=MUTED)
    return f, ax


def save(f, name):
    f.savefig(OUT / f"{name}.webp", format="webp", facecolor=CANVAS, dpi=100)
    plt.close(f)
    print("saved", name)


def score_text(ax, active):
    c = INK if active else FAINT
    ax.text(SCORE_XY[0], SCORE_XY[1], "score  D(x)\n0 = fake   1 = real",
            ha="center", va="center", fontsize=14, color=c, fontweight="bold")


# 상태 1 — generator 경로
f, ax = base("generator:  z  ->  G  ->  fake sample",
             "the generator turns simple noise into a fake data sample")
box(ax, "z", True)
box(ax, "G", True, PRIMARY_FILL)
box(ax, "fake", True)
box(ax, "real", False)
box(ax, "D", False)
arrow(ax, edge_pt("z", "r"), edge_pt("G", "l"), True, PRIMARY)
arrow(ax, edge_pt("G", "r"), edge_pt("fake", "l"), True, PRIMARY)
arrow(ax, edge_pt("fake", "r"), edge_pt("D", "t"), False, curve=-0.25)
arrow(ax, edge_pt("real", "r"), edge_pt("D", "b"), False, curve=0.25)
arrow(ax, edge_pt("D", "b"), (SCORE_XY[0], SCORE_XY[1] + 0.55), False)
score_text(ax, False)
save(f, "generator")

# 상태 2 — discriminator 경로
f, ax = base("discriminator:  real or fake?",
             "D sees real x and fake G(z), and scores each between 0 and 1")
box(ax, "z", False)
box(ax, "G", False)
box(ax, "fake", True)
box(ax, "real", True)
box(ax, "D", True, ORANGE_FILL)
arrow(ax, edge_pt("z", "r"), edge_pt("G", "l"), False)
arrow(ax, edge_pt("G", "r"), edge_pt("fake", "l"), False)
arrow(ax, edge_pt("fake", "r"), edge_pt("D", "t"), True, ORANGE, curve=-0.25)
arrow(ax, edge_pt("real", "r"), edge_pt("D", "b"), True, ORANGE, curve=0.25)
arrow(ax, edge_pt("D", "b"), (SCORE_XY[0], SCORE_XY[1] + 0.55), True, ORANGE)
score_text(ax, True)
save(f, "discriminator")

# 상태 3 — 번갈아 업데이트 루프
f, ax = base("training loop:  update D, then update G, repeat",
             "step 1: train D (G frozen)   |   step 2: train G (D frozen)")
box(ax, "z", True)
box(ax, "G", True, PRIMARY_FILL)
box(ax, "fake", True)
box(ax, "real", True)
box(ax, "D", True, ORANGE_FILL)
arrow(ax, edge_pt("z", "r"), edge_pt("G", "l"), True, INK, lw=2.2)
arrow(ax, edge_pt("G", "r"), edge_pt("fake", "l"), True, INK, lw=2.2)
arrow(ax, edge_pt("fake", "r"), edge_pt("D", "t"), True, INK, lw=2.2, curve=-0.25)
arrow(ax, edge_pt("real", "r"), edge_pt("D", "b"), True, INK, lw=2.2, curve=0.25)
# step 1: D 업데이트 (자기 루프 — 박스 위로 아치, 텍스트 겹침 방지)
arrow(ax, (14.7, 5.5), (13.1, 5.5), True, ORANGE, lw=3.2, curve=0.9,
      label="step 1: update D", label_dxy=(0.1, 1.35))
# step 2: G 업데이트 (D의 기울기 신호가 G로 돌아감)
arrow(ax, edge_pt("D", "l"), edge_pt("G", "b"), True, PRIMARY, lw=3.2, curve=-0.35,
      label="step 2: update G", label_dxy=(0.4, -1.15))
save(f, "loop")
