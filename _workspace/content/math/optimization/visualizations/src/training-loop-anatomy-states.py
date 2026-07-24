#!/usr/bin/env python3
"""training-loop-anatomy-states — 공통 학습 루프 4칸 + 기법 부착 위치 4상태 (4.6).

본문 "모든 학습은 같은 네 박자로 움직입니다": 최적화 용어를 따로 외우는 학습자가
전체 조립 구조를 놓치는 난점 해소 — predict / loss·reward / gradient /
optimizer step 네 칸 루프를 그리고, mini-batch·clipping·AdamW·schedule·
weight decay가 각각 어느 칸에 붙는지 상태를 넘기며 누적 표시.
상태(누적):
  loop   : 네 박자 루프만
  data   : + mini-batch(batch_size)가 손실 계산 칸에
  clip   : + gradient clipping(grad_clip)이 기울기 칸에
  optim  : + AdamW / lr schedule / weight decay가 갱신 칸에
4상태 공통 캔버스(동일 xlim/ylim, bbox_inches 미사용 — 크기 고정 1280x720).
프레임 안 한글 없음.
실행(레포 루트에서):
  tools/viz/.venv/bin/python _workspace/content/math/optimization/visualizations/src/training-loop-anatomy-states.py
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]  # SsenbAI/
sys.path.insert(0, str(ROOT / "tools" / "viz"))

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

from vizstyle import CANVAS, FAINT, INK, MUTED, PRIMARY, PRIMARY_FILL

OUT = Path(__file__).resolve().parent.parent / "frames" / "training-loop-anatomy-states"
OUT.mkdir(parents=True, exist_ok=True)

BOX_Y, BOX_W, BOX_H = 4.55, 2.55, 1.15
CENTERS = [1.85, 4.9, 7.95, 11.0]
LABELS = ["1. predict", "2. loss / reward", "3. gradient", "4. optimizer\nstep"]
TAG_W, TAG_H = 2.75, 0.62


def canvas():
    f, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    f.patch.set_facecolor(CANVAS)
    ax.set_facecolor(CANVAS)
    ax.axis("off")
    ax.set_xlim(0, 12.8)
    ax.set_ylim(0, 7.2)
    return f, ax


def arrow(ax, x0, y0, x1, y1, color=INK, lw=2.8, style="-|>"):
    ax.annotate("", xy=(x1, y1), xytext=(x0, y0),
                arrowprops=dict(arrowstyle=style, color=color, lw=lw,
                                shrinkA=3, shrinkB=3, mutation_scale=22),
                zorder=4)


def loop(ax, title):
    ax.text(0.55, 6.9, title, fontsize=19, color=PRIMARY, fontweight="bold",
            va="top")
    for cx, lab in zip(CENTERS, LABELS):
        ax.add_patch(Rectangle((cx - BOX_W / 2, BOX_Y - BOX_H / 2), BOX_W,
                               BOX_H, facecolor="#ffffff", edgecolor=INK,
                               linewidth=2.8, zorder=3, joinstyle="miter"))
        ax.text(cx, BOX_Y, lab, ha="center", va="center", fontsize=15,
                color=INK, fontweight="bold", zorder=4)
    for a, b in zip(CENTERS[:-1], CENTERS[1:]):
        arrow(ax, a + BOX_W / 2, BOX_Y, b - BOX_W / 2, BOX_Y)
    # 되돌아가는 루프 (위쪽 경로)
    top = 6.15
    ax.plot([CENTERS[3], CENTERS[3]], [BOX_Y + BOX_H / 2, top], color=INK,
            lw=2.4, zorder=2)
    ax.plot([CENTERS[3], CENTERS[0]], [top, top], color=INK, lw=2.4, zorder=2)
    arrow(ax, CENTERS[0], top, CENTERS[0], BOX_Y + BOX_H / 2 + 0.05, lw=2.4)
    ax.text((CENTERS[0] + CENTERS[3]) / 2, top + 0.18,
            "repeat  x 100,000+", ha="center", fontsize=13, color=MUTED)


def tag(ax, cx, row, text):
    y = 3.35 - row * (TAG_H + 0.22)
    ax.add_patch(Rectangle((cx - TAG_W / 2, y - TAG_H / 2), TAG_W, TAG_H,
                           facecolor=PRIMARY_FILL, edgecolor=PRIMARY,
                           linewidth=2.4, zorder=3, joinstyle="miter"))
    ax.text(cx, y, text, ha="center", va="center", fontsize=13, color=PRIMARY,
            fontweight="bold", zorder=4)
    if row == 0:
        arrow(ax, cx, y + TAG_H / 2, cx, BOX_Y - BOX_H / 2 - 0.06,
              color=PRIMARY, lw=2.2)


def render(name, title, n_stage, note):
    f, ax = canvas()
    loop(ax, title)
    if n_stage >= 1:
        tag(ax, CENTERS[1], 0, "mini-batch\n(batch_size)")
    if n_stage >= 2:
        tag(ax, CENTERS[2], 0, "gradient clipping\n(grad_clip)")
    if n_stage >= 3:
        tag(ax, CENTERS[3], 0, "AdamW\n(optimizer)")
        tag(ax, CENTERS[3], 1, "lr schedule\n(warmup + cosine)")
        tag(ax, CENTERS[3], 2, "weight decay")
    ax.text(0.55, 0.35, note, fontsize=14, color=MUTED)
    f.savefig(OUT / f"{name}.webp", format="webp", facecolor=CANVAS, dpi=100)
    plt.close(f)
    print(f"rendered {name}.webp")


if __name__ == "__main__":
    render("loop", "every training run beats the same four-count rhythm", 0,
           "LLM, diffusion, RL, recommender  -  all share this exact loop")
    render("data", "mini-batch plugs into the loss computation", 1,
           "the loss is computed on a small random batch, not the whole dataset")
    render("clip", "gradient clipping guards the gradient stage", 2,
           "if |g| explodes on a hard batch, only its length is cut  -  direction kept")
    render("optim", "AdamW, lr schedule and weight decay live in the update", 3,
           "one optimizer.step() call applies all three at once")
