#!/usr/bin/env python3
"""modality-shapes — 텍스트/이미지/음성/영상의 데이터 모양, 1상태 프레임 (content-schema §6.1).

텍스트 = 토큰 시퀀스, 이미지 = 2D 픽셀 격자, 음성 = 시간 파형,
영상 = 시간축으로 쌓인 프레임 블록 — 데이터 모양은 달라도 전부 하나의
표본 x 로 묶인다는 것을 한 프레임에 담는다. (9.6 memo ③)

렌더 도구: matplotlib(vizstyle) 다이어그램(2.5D 프레임 스택 포함). 단일 상태 —
고정 캔버스 1280x720. 프레임 안 한글 없음.
실행(레포 루트에서):
  tools/viz/.venv/bin/python _workspace/content/math/generative-ai-math/visualizations/src/modality-shapes.py
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]  # SsenbAI/
sys.path.insert(0, str(ROOT / "tools" / "viz"))

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Rectangle

from vizstyle import CANVAS, FAINT, INK, MUTED, PRIMARY, PRIMARY_FILL

OUT = Path(__file__).resolve().parent.parent / "frames" / "modality-shapes"
OUT.mkdir(parents=True, exist_ok=True)

f = plt.figure(figsize=(12.8, 7.2), dpi=100)
f.patch.set_facecolor(CANVAS)
ax = f.add_axes([0.0, 0.0, 1.0, 1.0])
ax.set_facecolor(CANVAS)
ax.set_xlim(0, 16)
ax.set_ylim(0, 9)
ax.set_aspect("equal")
ax.axis("off")

ax.text(8.0, 8.5, "different shapes — all just samples  $x$",
        ha="center", fontsize=23, color=PRIMARY, fontweight="bold")
ax.text(8.0, 7.95, "text / image / audio / video are drawn from some data distribution p(x)",
        ha="center", fontsize=14.5, color=MUTED)

# 중앙 허브
ax.text(8.0, 4.35, r"$x \sim p(x)$", ha="center", va="center", fontsize=26,
        color=INK, fontweight="bold", zorder=5,
        bbox=dict(boxstyle="square,pad=0.55", facecolor=PRIMARY_FILL,
                  edgecolor=PRIMARY, linewidth=2.8))


def hub_line(p):
    ax.plot([p[0], 8.0], [p[1], 4.35], color=FAINT, linewidth=1.8, zorder=1)


# --- TEXT (좌상): 토큰 시퀀스 -------------------------------------------
words = ["the", "cat", "sat", "on", "a", "mat"]
tx, ty, s = 1.0, 5.9, 0.82
for i, w in enumerate(words):
    ax.add_patch(Rectangle((tx + i * (s + 0.1), ty), s, s, facecolor=CANVAS,
                           edgecolor=INK, linewidth=2.2, joinstyle="miter", zorder=2))
    ax.text(tx + i * (s + 0.1) + s / 2, ty + s / 2, w, ha="center", va="center",
            fontsize=11.5, color=INK, fontweight="bold")
ax.text(tx + 2.7, ty + 1.35, "TEXT — token sequence  (L,)", fontsize=13.5,
        color=MUTED, ha="center", fontweight="bold")
hub_line((tx + 2.7, ty - 0.05))

# --- IMAGE (우상): 픽셀 격자 --------------------------------------------
gx0, gy0, cs, n = 11.0, 4.6, 0.42, 6
rng = np.random.default_rng(4)
shade = rng.uniform(0.25, 0.95, size=(n, n))
for i in range(n):
    for j in range(n):
        g = shade[i, j]
        ax.add_patch(Rectangle((gx0 + j * cs, gy0 + i * cs), cs, cs,
                               facecolor=(g, g, g), edgecolor=INK,
                               linewidth=1.1, joinstyle="miter", zorder=2))
ax.text(gx0 + n * cs / 2, gy0 + n * cs + 0.42, "IMAGE — pixel grid  (H, W)",
        fontsize=13.5, color=MUTED, ha="center", fontweight="bold")
hub_line((gx0 + n * cs / 2, gy0 - 0.05))

# --- AUDIO (좌하): 파형 --------------------------------------------------
wx0, wx1, wy = 1.0, 6.2, 1.9
tt = np.linspace(0, 1, 400)
wave = 0.55 * np.sin(2 * np.pi * 6 * tt) * (0.4 + 0.6 * np.abs(np.sin(2 * np.pi * 1.5 * tt)))
ax.add_patch(Rectangle((wx0, wy - 0.95), wx1 - wx0, 1.9, facecolor=CANVAS,
                       edgecolor=INK, linewidth=2.2, joinstyle="miter", zorder=2))
ax.plot(wx0 + 0.15 + (wx1 - wx0 - 0.3) * tt, wy + wave, color=PRIMARY,
        linewidth=2.4, zorder=3)
ax.text((wx0 + wx1) / 2, wy + 1.35, "AUDIO — waveform  (T,)", fontsize=13.5,
        color=MUTED, ha="center", fontweight="bold")
hub_line(((wx0 + wx1) / 2, wy + 0.95))

# --- VIDEO (우하): 프레임 스택(2.5D) ------------------------------------
vx0, vy0, vw, vh = 10.6, 0.75, 2.6, 1.9
for k in [2, 1, 0]:
    off = 0.38 * k
    front = k == 0
    ax.add_patch(Rectangle((vx0 + off, vy0 + off), vw, vh,
                           facecolor=CANVAS if front else CANVAS,
                           edgecolor=INK if front else FAINT,
                           linewidth=2.4 if front else 1.8,
                           joinstyle="miter", zorder=3 - k))
ax.text(vx0 + vw / 2 + 0.05, vy0 + vh / 2, "frame 1", ha="center", va="center",
        fontsize=12.5, color=INK, fontweight="bold", zorder=4)
ax.text(vx0 + vw / 2 + 0.4, vy0 + vh + 1.0, "VIDEO — frame stack  (T, H, W)",
        fontsize=13.5, color=MUTED, ha="center", fontweight="bold")
hub_line((vx0 + vw / 2, vy0 + vh + 0.4))

f.savefig(OUT / "shapes.webp", format="webp", facecolor=CANVAS, dpi=100)
plt.close(f)
print("saved shapes")
