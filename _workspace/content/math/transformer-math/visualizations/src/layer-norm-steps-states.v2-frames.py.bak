#!/usr/bin/env python3
"""layer-norm-steps-states — layer norm이 한 토큰 벡터 내부를 정규화하는 과정을 3상태로.

8.5 md 설계 메모: 프레임1 한 토큰 벡터의 성분 막대가 서로 다른 높이를 갖는 모습,
프레임2 평균을 빼서 0 중심으로 이동한 모습, 프레임3 표준편차로 나누어 분산이 맞춰진
모습 — 배치 전체가 아니라 한 토큰 벡터 내부의 성분 정규화임을 분명히.
본문 결속: x=[2,4,6] -> 평균 4 -> 중심화 [-2,0,2] -> 분산 8/3, 표준편차 1.633 ->
정규화 [-1.225, 0, 1.225] (본문 손계산·§5 code 블록 실측 출력과 동일).
상태:
  raw        : x = [2, 4, 6], 평균 4 표시
  centered   : x - mean = [-2, 0, 2]
  normalized : (x - mean)/std = [-1.225, 0, 1.225]
3상태 공통 캔버스(동일 y축, bbox_inches 미사용 — 크기 고정 1280x720). 프레임 안 한글 없음.
실행: tools/viz/.venv/bin/python _workspace/content/math/transformer-math/visualizations/src/layer-norm-steps-states.py
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]
sys.path.insert(0, str(ROOT / "tools" / "viz"))
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from vizstyle import CANVAS, FAINT, INK, MUTED, ORANGE, PRIMARY, PRIMARY_FILL

OUT = Path(__file__).resolve().parent.parent / "frames" / "layer-norm-steps-states"
OUT.mkdir(parents=True, exist_ok=True)

X = np.array([2., 4., 6.])
C = X - X.mean()
N = C / X.std()
LABELS = ["$x_1$", "$x_2$", "$x_3$"]


def render(name, vals, main, sub, ref_lines, note):
    f, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    f.patch.set_facecolor(CANVAS)
    f.subplots_adjust(left=0.30, right=0.70, top=0.78, bottom=0.14)
    ax.set_facecolor(CANVAS)
    f.text(0.5, 0.90, main, ha="center", va="center", fontsize=22,
           color=PRIMARY, fontweight="bold")
    f.text(0.5, 0.83, sub, ha="center", va="center", fontsize=14.5, color=MUTED)
    ax.set_ylim(-3.7, 6.8)
    ax.set_xlim(-0.7, 2.7)
    ax.axhline(0, color=INK, lw=2.0, zorder=2)
    for spine in ["top", "right", "left"]:
        ax.spines[spine].set_visible(False)
    ax.spines["bottom"].set_visible(False)
    ax.set_xticks([])
    ax.set_yticks([-2, 0, 2, 4, 6])
    ax.tick_params(axis="y", colors=MUTED, labelsize=12)
    ax.grid(axis="y", color=FAINT, lw=0.9, zorder=0)
    for val, ref, col in ref_lines:
        ax.axhline(val, color=col, lw=2.2, ls=(0, (6, 4)), zorder=3)
        ax.text(-0.62, val + 0.18, ref, ha="left", va="bottom", fontsize=13,
                color=col, fontweight="bold", zorder=6)
    for i, v in enumerate(vals):
        ax.bar(i, v, width=0.55, color=PRIMARY_FILL, edgecolor=PRIMARY,
               linewidth=2.8, zorder=4)
        off = 0.28 if v >= 0 else -0.42
        ax.text(i, v + off, f"{v:.3f}".rstrip("0").rstrip("."), ha="center",
                va="bottom" if v >= 0 else "top", fontsize=15, color=INK,
                fontweight="bold", zorder=6)
        ax.text(i, -3.45, LABELS[i], ha="center", va="center", fontsize=14,
                color=MUTED, fontweight="bold")
    f.text(0.5, 0.05, note, ha="center", va="center", fontsize=14, color=MUTED)
    f.savefig(OUT / f"{name}.webp", format="webp", facecolor=CANVAS, dpi=100)
    plt.close(f)
    print(f"rendered {name}.webp")


if __name__ == "__main__":
    render("raw", X,
           "1)  one token vector  x = [2, 4, 6]",
           "components have different sizes — mean = 4",
           [(4.0, "mean = 4", ORANGE)],
           "layer norm works INSIDE this one vector (not across the batch)")
    render("centered", C,
           "2)  subtract the mean:  x - 4 = [-2, 0, 2]",
           "now centered at 0 — only the relative pattern remains",
           [(0.0, "new mean = 0", ORANGE)],
           "shape of the pattern is unchanged — it just moved down")
    render("normalized", N,
           "3)  divide by std 1.633:  [-1.225, 0, 1.225]",
           "spread is squeezed to variance 1 — same pattern, standard size",
           [(0.0, "mean = 0", ORANGE)],
           "every token vector leaves layer norm with mean 0 and variance 1")
