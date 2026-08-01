#!/usr/bin/env python3
"""generative-common-map — 생성 AI 공통 뼈대 지도, 1상태 프레임 (content-schema §6.1).

중앙에 "실제 분포 -> (learn) -> 모델 분포 -> (sample) -> 새 데이터" 흐름을 두고,
위에는 분포를 배우는 세 가지 방법(VAE / GAN / DIFFUSION), 아래에는 데이터
종류별 대표 조합(TEXT-LLM / AUDIO-TTS / VIDEO)을 가지처럼 연결한다.
학습 포인트: 모델 이름은 달라도 모두 "분포를 배우고 그 분포에서 뽑는다"는
같은 두 질문을 푼다. (9.6 memo ①)

렌더 도구: matplotlib(vizstyle) 다이어그램. 단일 상태 — 고정 캔버스 1280x720.
프레임 안 한글 없음.
실행(레포 루트에서):
  tools/viz/.venv/bin/python _workspace/content/math/generative-ai-math/visualizations/src/generative-common-map.py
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

OUT = Path(__file__).resolve().parent.parent / "frames" / "generative-common-map"
OUT.mkdir(parents=True, exist_ok=True)

f = plt.figure(figsize=(12.8, 7.2), dpi=100)
f.patch.set_facecolor(CANVAS)
ax = f.add_axes([0.0, 0.0, 1.0, 1.0])
ax.set_facecolor(CANVAS)
ax.set_xlim(0, 16)
ax.set_ylim(0, 9)
ax.set_aspect("equal")
ax.axis("off")

ax.text(8.0, 8.55, "every generative AI answers the same two questions",
        ha="center", fontsize=22, color=PRIMARY, fontweight="bold")
ax.text(8.0, 8.0, "1) how to represent the distribution     2) how to sample from it",
        ha="center", fontsize=15, color=MUTED)


def box(x, y, w, h, lines, edge=INK, face=CANVAS, lw=2.4, tcol=INK, fs=14.5):
    ax.add_patch(Rectangle((x, y), w, h, facecolor=face, edgecolor=edge,
                           linewidth=lw, joinstyle="miter", zorder=2))
    ax.text(x + w / 2, y + h / 2, lines, ha="center", va="center",
            fontsize=fs, color=tcol, fontweight="bold", zorder=3)
    return (x, y, w, h)


def arrow(p0, p1, color=INK, lw=3.0, label=None, dy=0.35, mut=24):
    a = FancyArrowPatch(p0, p1, arrowstyle="-|>", mutation_scale=mut, color=color,
                        linewidth=lw, zorder=4)
    ax.add_patch(a)
    if label:
        ax.text((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2 + dy, label, ha="center",
                fontsize=14.5, color=color, fontweight="bold")


def line(p0, p1):
    ax.plot([p0[0], p1[0]], [p0[1], p1[1]], color=FAINT, linewidth=1.8, zorder=1)


# 중앙 흐름
A = box(0.7, 3.6, 4.0, 1.8, "real data\ndistribution\n$p_{data}(x)$", fs=13.5)
B = box(6.2, 3.6, 3.9, 1.8, "model\ndistribution\n$p_\\theta(x)$",
        edge=PRIMARY, face=PRIMARY_FILL, lw=3.0, tcol=PRIMARY, fs=13.5)
C = box(11.6, 3.6, 3.8, 1.8, "new sample\n$x \\sim p_\\theta(x)$", fs=13.5)
arrow((4.7, 4.5), (6.2, 4.5), PRIMARY, label="learn")
arrow((10.1, 4.5), (11.6, 4.5), PRIMARY, label="sample")

# 위: 분포를 배우는 세 가지 방법
t1 = box(0.9, 6.1, 4.3, 1.15, "VAE — ELBO + latent space", fs=13)
t2 = box(5.9, 6.1, 4.3, 1.15, "GAN — adversarial game", fs=13)
t3 = box(10.9, 6.1, 4.3, 1.15, "DIFFUSION — denoising steps", fs=13)
ax.text(8.0, 7.56, "ways to learn the distribution", ha="center",
        fontsize=12.5, color=MUTED)
for t in (t1, t2, t3):
    line((t[0] + t[2] / 2, t[1]), (8.15, 5.4))

# 아래: 데이터 종류별 대표 조합
b1 = box(0.9, 0.7, 4.3, 1.15, "TEXT (LLM) — next-token dist.", fs=13)
b2 = box(5.9, 0.7, 4.3, 1.15, "AUDIO (TTS) — waveform", fs=13)
b3 = box(10.9, 0.7, 4.3, 1.15, "VIDEO — frames over time", fs=13)
ax.text(8.0, 2.25, "same skeleton, different data shapes", ha="center",
        fontsize=13, color=MUTED)
for b in (b1, b2, b3):
    line((b[0] + b[2] / 2, b[1] + b[3]), (13.5, 3.6))

f.savefig(OUT / "map.webp", format="webp", facecolor=CANVAS, dpi=100)
plt.close(f)
print("saved map")
