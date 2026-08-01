#!/usr/bin/env python3
"""loss-family-pipeline — 로짓→softmax→q→손실→calibration 파이프라인 지도 (정적 1상태, §6.1).

내용: 6장의 다섯 도구가 학습·배포 흐름 어디에 놓이는지 한눈에:
  [logits z] --softmax(6.4)--> [probabilities q] --+ [target p] --> [loss H(p,q) / D_KL (6.2, 6.3)]
  --> gradient updates,  q --> [calibration check (6.5)] (deployment).
2.5D 대신 각진 박스+화살표의 평면 지도(계산 구조 표현 — math-track §4.1).

렌더 도구: matplotlib + vizstyle. 단일 상태 → recenter + tight 저장 허용.
실행: tools/viz/.venv/bin/python loss-family-pipeline.py
  → ../frames/loss-family-pipeline/pipeline.webp
프레임 안 텍스트는 전부 영문/수식(한글 금지).
"""
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

_HERE = Path(__file__).resolve()
sys.path.insert(0, str(_HERE.parents[6] / "tools" / "viz"))
from vizstyle import *  # noqa: E402,F401,F403
from matplotlib.patches import Rectangle  # noqa: E402

OUT = _HERE.parent.parent / "frames" / "loss-family-pipeline"


def box(ax, x, y, w, h, lines, edge=INK, face="#ffffff", tcol=INK, lw=2.6, fs=15, sub=None):
    ax.add_patch(Rectangle((x, y), w, h, facecolor=face, edgecolor=edge,
                           linewidth=lw, zorder=2, joinstyle="miter"))
    cy = y + h / 2 + (0.22 if sub else 0.0)
    ax.text(x + w / 2, cy, lines, ha="center", va="center", fontsize=fs,
            color=tcol, fontweight="bold", zorder=3)
    if sub:
        ax.text(x + w / 2, y + h / 2 - 0.32, sub, ha="center", va="center",
                fontsize=11.5, color=MUTED, zorder=3)


def harrow(ax, x0, y, x1, label=None, color=INK, lw=2.8, dy=0.16):
    ax.annotate("", xy=(x1, y), xytext=(x0, y),
                arrowprops=dict(arrowstyle="-|>", color=color, lw=lw,
                                mutation_scale=22), zorder=4)
    if label:
        ax.text((x0 + x1) / 2, y + dy, label, ha="center", va="bottom",
                fontsize=13, color=color, fontweight="bold", zorder=4)


def render():
    f, ax = fig(12.8, 7.2)
    BW, BH = 3.6, 1.5      # 기본 박스 크기(텍스트가 넉넉히 들어가게)
    LW = 5.0               # loss/target 넓은 박스
    GAPX = 2.9             # 박스 사이 화살표 길이
    ytop = 4.2             # 메인(학습) 행의 y
    ytgt = ytop + BH + 1.5  # target p 행
    ycal = ytop - BH - 1.7  # calibration(배포) 행

    x_logit = 0.0
    x_q = x_logit + BW + GAPX
    x_loss = x_q + BW + GAPX
    x_end = x_loss + LW + GAPX

    # 메인 행: logits -> q -> loss -> updates
    box(ax, x_logit, ytop, BW, BH, "logits  z", sub="raw scores")
    harrow(ax, x_logit + BW + 0.06, ytop + BH / 2, x_q - 0.06,
           label="softmax  (6.4)", color=PRIMARY, dy=0.22)
    box(ax, x_q, ytop, BW, BH, "probabilities  q", sub="sums to 1",
        edge=PRIMARY, face=PRIMARY_FILL)
    harrow(ax, x_q + BW + 0.06, ytop + BH / 2, x_loss - 0.06)
    box(ax, x_loss, ytop, LW, BH, r"loss  $H(p,q)$ / $D_{KL}$",
        sub="cross-entropy (6.2), KL (6.3)", edge=PRIMARY, face=PRIMARY_FILL)
    harrow(ax, x_loss + LW + 0.06, ytop + BH / 2, x_end - 0.06,
           label="gradient", color=INK, dy=0.22)
    ax.text(x_end + 0.1, ytop + BH / 2, "update\nweights", ha="left",
            va="center", fontsize=13, color=INK, fontweight="bold")

    # target p (위에서 loss로)
    box(ax, x_loss, ytgt, LW, BH, "target  p",
        sub="labels / teacher / original policy")
    ax.annotate("", xy=(x_loss + LW / 2, ytop + BH + 0.08),
                xytext=(x_loss + LW / 2, ytgt - 0.08),
                arrowprops=dict(arrowstyle="-|>", color=INK, lw=2.8,
                                mutation_scale=22), zorder=4)

    # calibration (q에서 아래로 — 배포 시 점검)
    qcx = x_q + BW / 2
    ax.annotate("", xy=(qcx, ycal + BH + 0.08), xytext=(qcx, ytop - 0.08),
                arrowprops=dict(arrowstyle="-|>", color=MUTED, lw=2.4,
                                mutation_scale=20), zorder=4)
    box(ax, qcx - LW / 2, ycal, LW, BH, "calibration check  (6.5)",
        sub="is q honest?  (deployment)", edge=MUTED, tcol=MUTED, lw=2.4)

    # 흐름 제목
    ax.text((x_end + 1.6) / 2, ytgt + BH + 0.8,
            "one family: entropy tools along the training / deployment path",
            ha="center", va="bottom", fontsize=17, color=INK, fontweight="bold")

    recenter(f, ax, pad=0.10)
    OUT.mkdir(parents=True, exist_ok=True)
    save(f, str(OUT / "pipeline.webp"))


if __name__ == "__main__":
    render()
