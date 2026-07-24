#!/usr/bin/env python3
"""config-to-loop-map — 학습 설정표 항목 -> 학습 루프 위치 연결 정적 1상태 (4.6).

본문 "설정표를 읽는 연습": 설정표를 암호처럼 느끼는 난점 해소 — 본문 yaml
설정표의 각 항목(batch_size, lr, optimizer, warmup, schedule, grad_clip,
weight_decay, epochs)을 공통 학습 루프의 네 칸 중 어디에서 작동하는 설정인지
선으로 연결한 주석형 다이어그램. 정적 그림(상태 1개, 버튼 없음).
캔버스 고정 1280x720, bbox_inches 미사용. 프레임 안 한글 없음.
실행(레포 루트에서):
  tools/viz/.venv/bin/python _workspace/content/math/optimization/visualizations/src/config-to-loop-map.py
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

OUT = Path(__file__).resolve().parent.parent / "frames" / "config-to-loop-map"
OUT.mkdir(parents=True, exist_ok=True)

# 오른쪽: 루프 4칸 (세로 스택)
BOX_X, BOX_W, BOX_H = 10.15, 3.3, 0.98
BOX_YS = {"predict": 5.9, "loss": 4.45, "grad": 3.0, "step": 1.55}
BOX_LABELS = {"predict": "1. predict", "loss": "2. loss / reward",
              "grad": "3. gradient", "step": "4. optimizer step"}

# 왼쪽: 설정표 항목 (위 -> 아래) 와 연결 대상
CONFIG = [
    ("batch_size: 256", "loss"),
    ("epochs: 3", "predict"),
    ("lr: 3e-4", "step"),
    ("optimizer: AdamW", "step"),
    ("warmup_steps: 2000", "step"),
    ("schedule: cosine", "step"),
    ("grad_clip: 1.0", "grad"),
    ("weight_decay: 0.1", "step"),
]
CFG_X, CFG_W, CFG_H = 1.05, 3.55, 0.56
CFG_TOP, CFG_DY = 6.15, 0.745


def main():
    f, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    f.patch.set_facecolor(CANVAS)
    ax.set_facecolor(CANVAS)
    ax.axis("off")
    ax.set_xlim(0, 12.8)
    ax.set_ylim(0, 7.2)

    ax.text(0.55, 7.0, "every line of a training config has a home in the loop",
            fontsize=19, color=PRIMARY, fontweight="bold", va="top")

    # 루프 4칸 + 아래로 흐르는 화살표 + 반복 표시
    for k, y in BOX_YS.items():
        ax.add_patch(Rectangle((BOX_X - BOX_W / 2, y - BOX_H / 2), BOX_W,
                               BOX_H, facecolor="#ffffff", edgecolor=INK,
                               linewidth=2.8, zorder=3, joinstyle="miter"))
        ax.text(BOX_X, y, BOX_LABELS[k], ha="center", va="center", fontsize=15,
                color=INK, fontweight="bold", zorder=4)
    ys = list(BOX_YS.values())
    for a, b in zip(ys[:-1], ys[1:]):
        ax.annotate("", xy=(BOX_X, b + BOX_H / 2 + 0.03),
                    xytext=(BOX_X, a - BOX_H / 2 - 0.03),
                    arrowprops=dict(arrowstyle="-|>", color=INK, lw=2.4,
                                    mutation_scale=20), zorder=4)
    # step -> predict 반복(오른쪽 우회 경로)
    rx = BOX_X + BOX_W / 2 + 0.55
    ax.plot([BOX_X + BOX_W / 2, rx], [BOX_YS["step"], BOX_YS["step"]],
            color=MUTED, lw=2.0, zorder=2)
    ax.plot([rx, rx], [BOX_YS["step"], BOX_YS["predict"]], color=MUTED, lw=2.0,
            zorder=2)
    ax.annotate("", xy=(BOX_X + BOX_W / 2 + 0.05, BOX_YS["predict"]),
                xytext=(rx, BOX_YS["predict"]),
                arrowprops=dict(arrowstyle="-|>", color=MUTED, lw=2.0,
                                mutation_scale=18), zorder=2)
    ax.text(rx + 0.16, (BOX_YS["step"] + BOX_YS["predict"]) / 2, "repeat",
            fontsize=12, color=MUTED, rotation=90, ha="left", va="center")

    # 설정표(왼쪽) + 연결선
    for i, (line, target) in enumerate(CONFIG):
        y = CFG_TOP - i * CFG_DY
        ax.add_patch(Rectangle((CFG_X, y - CFG_H / 2), CFG_W, CFG_H,
                               facecolor=PRIMARY_FILL, edgecolor=PRIMARY,
                               linewidth=2.2, zorder=3, joinstyle="miter"))
        ax.text(CFG_X + 0.18, y, line, ha="left", va="center", fontsize=13.5,
                color=INK, fontweight="bold", zorder=4, family="monospace")
        ty = BOX_YS[target]
        ax.plot([CFG_X + CFG_W + 0.06, BOX_X - BOX_W / 2 - 0.06], [y, ty],
                color=PRIMARY, lw=1.9, alpha=0.75, zorder=2)

    f.savefig(OUT / "map.webp", format="webp", facecolor=CANVAS, dpi=100)
    plt.close(f)
    print("rendered map.webp")


if __name__ == "__main__":
    main()
