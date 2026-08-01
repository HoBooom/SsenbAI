#!/usr/bin/env python3
"""chain-rule-relay-states — 연쇄법칙 민감도 릴레이 3상태 (2026-07-16 재작성).

수학 우선 구성(빵 공장 비유 제거 — 사용자 지시): 합성 y = f(g(x))를
x --g--> u --f--> y 릴레이로 그리고, 각 구간의 민감도(du/dx = 2, dy/du = 3)가
곱해져 전체 dy/dx = 6이 됨을 보인다. 구체 함수 g(x) = 2x, f(u) = 3u
(상수 기울기 — 배율이 그대로 미분값). 노드 아래 단위 변화 점(Δx=1 → Δu=2 →
Δy=6)이 증폭을 시각화한다(실제 곱셈, 가짜 아님).

주의: 안쪽 함수가 g(첫 구간), 바깥 함수가 f(둘째 구간) — 본문·formula 블록
표기(f(g(x)) = f'(g(x))·g'(x))와 정확히 일치시킨다. (구 ch3-a.py 렌더는
x→f→y→g→z로 표기가 반대였음 — 본 스크립트가 유일 렌더러.)

상태: stage1 / stage2 / total. 3상태 공통 캔버스(풀블리드·bbox 미사용).
vizstyle 팔레트, 프레임 안 한글 없음. 실행(레포 루트에서):
  tools/viz/.venv/bin/python _workspace/content/math/functions-and-differentiation/visualizations/src/chain-rule-relay-states.py
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]  # SsenbAI/
sys.path.insert(0, str(ROOT / "tools" / "viz"))

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from vizstyle import CANVAS, FAINT, INK, MUTED, ORANGE, PRIMARY

OUT = Path(__file__).resolve().parent.parent / "frames" / "chain-rule-relay-states"

# 실제 계산 — g(x)=2x, f(u)=3u
G_SLOPE, F_SLOPE = 2, 3
TOTAL = F_SLOPE * G_SLOPE
assert TOTAL == 6

NODES = [(2.0, "x"), (6.5, "u"), (11.0, "y")]
EDGES = [("g", 4.25, PRIMARY, f"du/dx = {G_SLOPE}"),
         ("f", 8.75, ORANGE, f"dy/du = {F_SLOPE}")]
DOTS = {2.0: 1, 6.5: G_SLOPE, 11.0: TOTAL}  # Δx=1 → Δu=2 → Δy=6


def frame(state):
    f = plt.figure(figsize=(12.0, 5.6), dpi=110)
    f.patch.set_facecolor(CANVAS)
    ax = f.add_axes([0.01, 0.01, 0.98, 0.98])  # 풀블리드 — 상태 간 크기 고정
    ax.set_facecolor(CANVAS)
    ax.axis("off")
    ax.set_aspect("equal")

    # 노드 + 함수 화살표
    for cx, lab in NODES:
        ax.add_patch(Rectangle((cx - 0.55, 2.7), 1.1, 1.1, fc="#ffffff",
                               ec=INK, lw=2.6, joinstyle="miter", zorder=3))
        ax.text(cx, 3.25, lab, ha="center", va="center", fontsize=24,
                color=INK, fontweight="bold", style="italic")
    for (name, mx, col, _), (a, b) in zip(EDGES, [(2.6, 5.9), (7.1, 10.4)]):
        ax.annotate("", xy=(b, 3.25), xytext=(a, 3.25),
                    arrowprops=dict(arrowstyle="-|>", color=INK, lw=2.6))
        ax.text(mx, 3.78, name, ha="center", fontsize=19, color=MUTED,
                fontweight="bold", style="italic")

    show1 = state in ("stage1", "total")
    show2 = state in ("stage2", "total")

    # 구간 민감도 라벨
    if show1:
        ax.text(EDGES[0][1], 2.24, EDGES[0][3], ha="center", fontsize=17,
                color=PRIMARY, fontweight="bold")
    if show2:
        ax.text(EDGES[1][1], 2.24, EDGES[1][3], ha="center", fontsize=17,
                color=ORANGE, fontweight="bold")

    # 단위 변화 점 — Δx=1 이 릴레이를 지나며 2배·3배로 증폭
    def dots(cx, n, col):
        for i in range(n):
            row, k = divmod(i, 3)
            x = cx - 0.36 * (min(n - row * 3, 3) - 1) / 2 * 1.0 + k * 0.36
            ax.plot(x, 1.55 - row * 0.34, marker="o", markersize=9,
                    color=col, markeredgecolor=INK, markeredgewidth=1.2,
                    zorder=4)

    labels = {2.0: (r"$\Delta x = 1$", INK),
              6.5: (rf"$\Delta u = {G_SLOPE}$", PRIMARY),
              11.0: (rf"$\Delta y = {TOTAL}$", ORANGE)}
    visible = [2.0] + ([6.5] if (show1 or show2) else []) + ([11.0] if show2 else [])
    colmap = {2.0: "#ffffff", 6.5: PRIMARY, 11.0: ORANGE}
    for cx in visible:
        dots(cx, DOTS[cx], colmap[cx])
        txt, tcol = labels[cx]
        ax.text(cx, 0.55, txt, ha="center", fontsize=15.5, color=tcol,
                fontweight="bold")

    if state == "total":
        ax.text(6.5, -0.55,
                r"$\dfrac{dy}{dx} = \dfrac{dy}{du} \times \dfrac{du}{dx} = 3 \times 2 = 6$",
                ha="center", fontsize=19, color=INK, fontweight="bold")

    ax.set_xlim(-0.2, 13.2)
    ax.set_ylim(-1.5, 4.7)
    OUT.mkdir(parents=True, exist_ok=True)
    f.savefig(OUT / f"{state}.webp", format="webp", facecolor=CANVAS, dpi=110)
    plt.close(f)
    print(f"rendered {state}.webp")


if __name__ == "__main__":
    for s in ("stage1", "stage2", "total"):
        frame(s)
