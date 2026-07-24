#!/usr/bin/env python3
"""secant-h-shrink-states — f(x)=x^2 위 x=1에서 h를 줄이며 할선이 접선에 다가가는 3상태.

본문 3.6 "왜 미분을 검산해야 할까요?": "함수를 조금 밀어 본다"는 말을 실제 기울기
비교로 연결 — x=1에서 h=1.0 / 0.2 / 0.05만큼 오른쪽으로 이동한 점을 찍고, 두 점을
잇는 할선(PRIMARY)이 접선(MUTED 점선, 기울기 2.00)에 가까워지는 과정.
할선 기울기는 해석적으로 정확히 2 + h: h=1.0 -> 3.00, h=0.2 -> 2.20, h=0.05 -> 2.05.
상태:
  h-10  : h = 1.0  — 할선 기울기 3.00, 접선과 뚜렷이 벌어짐
  h-02  : h = 0.2  — 할선 기울기 2.20, 접선에 접근
  h-005 : h = 0.05 — 할선 기울기 2.05, 접선과 거의 포개짐
3상태 공통 캔버스(동일 xlim/ylim, bbox_inches 미사용 — 크기 고정). 프레임 안 한글 없음.
실행(레포 루트에서):
  tools/viz/.venv/bin/python _workspace/content/math/functions-and-differentiation/visualizations/src/secant-h-shrink-states.py
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]  # SsenbAI/
sys.path.insert(0, str(ROOT / "tools" / "viz"))

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from vizstyle import CANVAS, FAINT, INK, MUTED, ORANGE, PRIMARY

OUT = (Path(__file__).resolve().parent.parent / "frames"
       / "secant-h-shrink-states")
OUT.mkdir(parents=True, exist_ok=True)

X0 = 1.0
XLIM = (-0.55, 2.75)
YLIM = (-0.75, 5.0)
STATES = [("h-10", 1.0), ("h-02", 0.2), ("h-005", 0.05)]


def render(name, h):
    f, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    f.patch.set_facecolor(CANVAS)
    ax.set_facecolor(CANVAS)
    ax.axis("off")
    ax.set_xlim(*XLIM)
    ax.set_ylim(*YLIM)
    # 옅은 축
    ax.axhline(0, color=FAINT, lw=1.4, zorder=1)
    ax.axvline(0, color=FAINT, lw=1.4, zorder=1)
    # 곡선 f(x) = x^2
    t = np.linspace(XLIM[0] + 0.12, 2.2, 300)
    ax.plot(t, t**2, color=INK, lw=3.2, zorder=3)
    ax.text(2.02, 2.02**2 + 0.16, r"$f(x) = x^2$", ha="right", va="bottom",
            fontsize=17, color=INK, fontweight="bold")
    # 접선(참값): 기울기 2, x=1 접점
    s = np.linspace(-0.35, 2.5, 2)
    ax.plot(s, 1 + 2 * (s - X0), color=MUTED, lw=2.4, ls=(0, (6, 4)), zorder=2)
    ax.text(2.52, 1 + 2 * (2.52 - X0) - 0.06, "tangent\nslope = 2.00",
            ha="left", va="center", fontsize=14, color=MUTED)
    # 할선: (1, 1) - (1+h, (1+h)^2), 기울기 2+h
    slope = 2 + h
    ax.plot(s, 1 + slope * (s - X0), color=PRIMARY, lw=3.4, zorder=4)
    x1 = X0 + h
    ax.scatter([X0, x1], [X0**2, x1**2], s=90, color=ORANGE, edgecolor=INK,
               linewidth=1.8, zorder=6)
    ax.text(X0 - 0.09, X0**2 + 0.05, r"$x = 1$", ha="right", va="bottom",
            fontsize=15, color=INK)
    ax.text(x1 + 0.09, x1**2 - 0.02, rf"$x = 1 + h$", ha="left", va="top",
            fontsize=15, color=ORANGE, fontweight="bold")
    # 상태 텍스트
    ax.text(-0.42, 4.62, rf"$h = {h}$", fontsize=22, color=ORANGE,
            fontweight="bold")
    ax.text(-0.42, 4.10, rf"secant slope $= {slope:.2f}$", fontsize=18,
            color=PRIMARY, fontweight="bold")
    ax.text(-0.42, 3.66, r"true tangent slope $= 2.00$", fontsize=14,
            color=MUTED)
    f.savefig(OUT / f"{name}.webp", format="webp", facecolor=CANVAS, dpi=100)
    plt.close(f)
    print(f"rendered {name}.webp")


if __name__ == "__main__":
    for name, h in STATES:
        render(name, h)
