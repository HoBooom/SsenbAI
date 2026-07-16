#!/usr/bin/env python3
"""activation-necessity-states — 활성화 필요성 3상태 (2026-07-16 2차: 수식 in-frame + 진짜 3층).

핵심 통찰: 활성화가 없으면 선형층을 **3개** 쌓아도 하나의 직선으로 붕괴한다.
같은 가중치에 ReLU만 끼우면 꺾인 곡선이 된다. 각 상태 프레임 상단에 해당
수식을 크게 넣어 "쌓은 식 → 붕괴한 식"과 "ReLU 삽입식"을 비교하게 한다(사용자 지시).

모델(실제 계산 — 가짜 곡선 아님): x(1) → h1(3) → h2(3) → y(1), 선형층 3개.
  linear : y = W3(W2(W1 x + b1) + b2) + b3  =  a x + b  (붕괴 — 유효 기울기/절편 실측)
  relu   : y = W3 ReLU(W2 ReLU(W1 x + b1) + b2) + b3    (조각별 직선 곡선)
  compare: 두 곡선 + 두 수식 색 대응 겹침(같은 가중치, 차이는 ReLU뿐)

3상태 공통 캔버스(동일 xlim/ylim — 전환 시 크기 고정). vizstyle 팔레트,
프레임 안 한글 없음. 실행(레포 루트에서):
  tools/viz/.venv/bin/python _workspace/content/math/functions-and-differentiation/visualizations/src/activation-necessity-states.py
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

OUT = Path(__file__).resolve().parent.parent / "frames" / "activation-necessity-states"

# ---- 진짜 3층 가중치 (고정) ----
W1 = np.array([[1.0], [1.0], [1.0]])          # (3,1)
B1 = np.array([2.0, 0.0, -2.0])               # 1층 kink 후보 x = -2, 0, 2
W2 = np.array([[0.6, 0.5, -0.4],
               [-0.7, 0.6, 0.5],
               [0.4, -0.3, 0.8]])              # (3,3)
B2 = np.array([-0.5, 0.4, 0.3])
W3 = np.array([[0.9, -1.0, 0.7]])             # (1,3)
B3 = np.array([-0.8])
# 위 값은 수치 탐색으로 선정 — 붕괴 직선 기울기 0.86(수평 아님), ReLU 곡선 꺾임 2~3개,
# 두 곡선이 같은 창에서 또렷이 갈라짐(최대 차 1.6)

XS = np.linspace(-4.0, 4.0, 801)


def forward(xs, act):
    h1 = W1 @ xs[None, :] + B1[:, None]
    if act:
        h1 = np.maximum(0.0, h1)
    h2 = W2 @ h1 + B2[:, None]
    if act:
        h2 = np.maximum(0.0, h2)
    return (W3 @ h2 + B3[:, None])[0]


Y_LIN = forward(XS, act=False)
Y_RELU = forward(XS, act=True)

# 붕괴 검증: 활성화 없으면 y = a x + b 정확히 한 직선
A_EFF = float((W3 @ W2 @ W1)[0, 0])
B_EFF = float((W3 @ (W2 @ B1 + B2) + B3)[0])
assert np.allclose(Y_LIN, A_EFF * XS + B_EFF), "선형 붕괴 검증 실패"

YMIN = float(min(Y_LIN.min(), Y_RELU.min())) - 0.8
YMAX = float(max(Y_LIN.max(), Y_RELU.max())) + 3.2  # 상단 수식 영역 확보


def base_axes():
    f, ax = plt.subplots(figsize=(12.0, 7.0), dpi=100)
    f.patch.set_facecolor(CANVAS)
    ax.set_facecolor(CANVAS)
    ax.axis("off")
    for gx in range(-4, 5):
        ax.axvline(gx, color=FAINT, lw=1.0, zorder=0)
    yg = int(np.floor(YMIN))
    while yg <= YMAX - 2.5:  # 수식 영역엔 가로 격자 생략
        ax.axhline(yg, color=FAINT, lw=1.0, zorder=0)
        yg += 1
    ax.axhline(0, color=MUTED, lw=1.8, zorder=1)
    ax.axvline(0, color=MUTED, lw=1.8, zorder=1)
    ax.set_xlim(-4.3, 4.3)
    ax.set_ylim(YMIN, YMAX)
    return f, ax


def formula_lines(ax, lines):
    """상단 수식 영역 — (text, color, size) 목록을 위에서부터 쌓는다."""
    y = YMAX - 0.55
    for txt, col, fs in lines:
        ax.text(0.0, y, txt, ha="center", va="top", fontsize=fs, color=col,
                fontweight="bold")
        y -= 1.05


def save(f, state):
    OUT.mkdir(parents=True, exist_ok=True)
    f.savefig(OUT / f"{state}.webp", format="webp", bbox_inches="tight",
              facecolor=CANVAS, dpi=100)
    plt.close(f)
    print(f"rendered {state}.webp")


F_LIN = r"$y = W_3\,(\,W_2\,(\,W_1 x + b_1) + b_2) + b_3$"
F_COLLAPSE = rf"$= \; {A_EFF:.2f}\,x {'+' if B_EFF >= 0 else '-'} {abs(B_EFF):.2f}$  (ONE straight line)"
F_RELU = r"$y = W_3\,\mathrm{ReLU}(\,W_2\,\mathrm{ReLU}(\,W_1 x + b_1) + b_2) + b_3$"


def render_linear():
    f, ax = base_axes()
    formula_lines(ax, [
        (F_LIN, PRIMARY, 19),
        (F_COLLAPSE, INK, 17),
    ])
    ax.plot(XS, Y_LIN, color=PRIMARY, lw=3.4, zorder=3)
    ax.text(0.0, YMIN + 0.35, "3 linear layers stacked -> still one line",
            ha="center", fontsize=14.5, color=MUTED, fontweight="bold")
    save(f, "linear")


def render_relu():
    f, ax = base_axes()
    formula_lines(ax, [
        (F_RELU, ORANGE, 19),
        ("bends where each ReLU switches on", MUTED, 14),
    ])
    ax.plot(XS, Y_RELU, color=ORANGE, lw=3.4, zorder=3)
    # 꺾임점(수치로 검출 — 2계 차분이 큰 곳)
    d2 = np.abs(np.diff(Y_RELU, 2))
    kinks = XS[1:-1][d2 > 1e-3]
    if len(kinks):
        groups = np.split(kinks, np.where(np.diff(kinks) > 0.05)[0] + 1)
        for g in groups:
            kx = float(g.mean())
            ky = float(forward(np.array([kx]), act=True)[0])
            ax.plot(kx, ky, marker="o", markersize=10, color=ORANGE,
                    markeredgecolor=INK, markeredgewidth=1.6, zorder=4)
    save(f, "relu")


def render_compare():
    f, ax = base_axes()
    formula_lines(ax, [
        (F_LIN + r"$\;=\;$" + rf"${A_EFF:.2f}x{'+' if B_EFF>=0 else '-'}{abs(B_EFF):.2f}$", PRIMARY, 16.5),
        (F_RELU, ORANGE, 16.5),
        ("same weights - the only difference is ReLU", INK, 14.5),
    ])
    ax.plot(XS, Y_LIN, color=PRIMARY, lw=2.6, ls=(0, (6, 3)), zorder=2)
    ax.plot(XS, Y_RELU, color=ORANGE, lw=3.4, zorder=3)
    save(f, "compare")


if __name__ == "__main__":
    print(f"collapsed: y = {A_EFF:.4f} x + {B_EFF:.4f}")
    render_linear()
    render_relu()
    render_compare()
