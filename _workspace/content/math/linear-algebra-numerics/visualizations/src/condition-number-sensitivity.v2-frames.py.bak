#!/usr/bin/env python3
"""condition-number-sensitivity — 조건수 민감도 2상태 프레임 (2026-07-16 2차 개편).

연립방정식 (본문 2.5 수치와 정확히 일치)
    x +       y = 2
    x + 1.0001 y = 2.0001   -> 해 (1, 1)
우변 끝자리만 0.0001 바꿔 2.0002 로 하면 해가 (0, 2) 로 점프한다.

설계(사용자 확정 — 확대창 패널 제거, 2상태):
  상태 1 solution-jump : 실제 좌표계 한 화면. 두 직선(+바뀐 직선)이 한 줄처럼 겹쳐
        보이는 그대로 두고, 원래 해 (1,1)과 변경 후 해 (0,2)를 함께 찍고 화살표로
        연결한다. 핵심 메시지 = "직선은 거의 그대로인데 교점은 크게 이동한다".
  상태 2 input-vs-output : 입력 변화 vs 출력 변화 크기 비교. 같은 눈금 위에서
        |Δb| = 0.0001 은 보이지도 않는 눈금, |Δx| = 1.41 은 화면을 가로지르는
        화살표 — 약 14,000배 증폭(1.4142/0.0001)을 막대 길이 대비로 체감시킨다.

두 상태 모두 xlim/ylim 고정(공통 캔버스 — 크기·정렬 일치, DESIGN.md 표준).
렌더: tools/viz/.venv 의 python + tools/viz/vizstyle.py (matplotlib).
프레임 안 한글 없음. 실행(레포 루트에서):
  tools/viz/.venv/bin/python _workspace/content/math/linear-algebra-numerics/visualizations/src/condition-number-sensitivity.py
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

OUT = Path(__file__).resolve().parent.parent / "frames" / "condition-number-sensitivity"

A = np.array([[1.0, 1.0], [1.0, 1.0001]])
RHS_ORIG = np.array([2.0, 2.0001])
RHS_PERT = np.array([2.0, 2.0002])

P_ORIG = (1.0, 1.0)
P_PERT = (0.0, 2.0)
D_IN = 0.0001                      # |Δb| — 입력(우변) 변화
D_OUT = float(np.hypot(1.0, 1.0))  # |Δx| — 해의 이동 거리 √2


def line1(x):  # x + y = 2
    return 2.0 - x


def line2(x, rhs_last):  # x + 1.0001 y = rhs_last
    return (rhs_last - x) / 1.0001


# 두 상태 공통 캔버스 비율 3:2 (상태 전환 시 프레임 크기 고정 — DESIGN.md 표준)
XLIM = (-2.6, 4.6)
YLIM = (-1.4, 3.4)


def new_fig():
    f, ax = plt.subplots(figsize=(9.6, 7.2), dpi=100)
    f.patch.set_facecolor(CANVAS)
    ax.set_facecolor(CANVAS)
    ax.axis("off")
    ax.set_aspect("equal")
    return f, ax


def save(f, state):
    OUT.mkdir(parents=True, exist_ok=True)
    f.savefig(OUT / f"{state}.webp", format="webp", bbox_inches="tight",
              facecolor=CANVAS, dpi=110)
    plt.close(f)
    print(f"rendered {state}.webp")


def dot(ax, xy, color, label=None, dx=0.22, dy=0.16):
    ax.plot(*xy, marker="o", markersize=16, color=color, markeredgecolor=INK,
            markeredgewidth=2.0, zorder=6)
    if label:
        ax.text(xy[0] + dx, xy[1] + dy, label, fontsize=18, color=INK,
                fontweight="bold", zorder=7)


def render_solution_jump():
    """상태 1 — 실제 좌표계: 직선은 한 줄처럼 겹침, 해만 (1,1) -> (0,2) 점프."""
    f, ax = new_fig()
    for g in range(-2, 5):
        ax.axvline(g, color=FAINT, lw=1.0, zorder=0)
        if g <= 3:
            ax.axhline(g, color=FAINT, lw=1.0, zorder=0)
    ax.axhline(0, color=MUTED, lw=1.8, zorder=1)
    ax.axvline(0, color=MUTED, lw=1.8, zorder=1)

    xs = np.linspace(XLIM[0] - 0.3, XLIM[1] + 0.3, 200)
    ax.plot(xs, line1(xs), color=INK, lw=3.0, zorder=2)                    # line 1
    ax.plot(xs, line2(xs, RHS_ORIG[1]), color=PRIMARY, lw=2.0, zorder=3)   # line 2
    ax.plot(xs, line2(xs, RHS_PERT[1]), color=ORANGE, lw=2.0,              # line 2'
            ls=(0, (5, 3)), zorder=4)

    dot(ax, P_ORIG, PRIMARY, "(1, 1)", dx=0.24, dy=-0.52)
    dot(ax, P_PERT, ORANGE, "(0, 2)")
    ax.annotate("", xy=(P_PERT[0] + 0.10, P_PERT[1] - 0.10),
                xytext=(P_ORIG[0] - 0.10, P_ORIG[1] + 0.10),
                arrowprops=dict(arrowstyle="-|>", color=INK, lw=3.2,
                                connectionstyle="arc3,rad=-0.35"), zorder=5)

    ax.text(XLIM[0] + 0.15, YLIM[0] + 0.62, "x + y = 2",
            fontsize=15, color=INK, fontweight="bold")
    ax.text(XLIM[0] + 0.15, YLIM[0] + 0.12, "x + 1.0001y = 2.0001 -> 2.0002",
            fontsize=15, color=ORANGE, fontweight="bold")
    ax.text((XLIM[0] + XLIM[1]) / 2, YLIM[1] - 0.32,
            "lines look identical, solution jumps", ha="center",
            fontsize=16, color=INK, fontweight="bold")

    ax.set_xlim(*XLIM)
    ax.set_ylim(*YLIM)
    save(f, "solution-jump")


def render_input_vs_output():
    """상태 2 — 입력 변화 vs 출력 변화: 같은 눈금 위 막대 길이 대비(증폭 체감)."""
    f, ax = new_fig()
    # 캔버스 좌표(데이터 좌표를 자체 정의) — aspect equal 유지: 10.8×7.2 = 상태 1과 동일 3:2
    X0, X1 = 1.0, 9.0          # 공통 눈금 트랙(같은 스케일: 길이 8 = √2)
    UNIT = (X1 - X0) / D_OUT   # 데이터 1.0 당 캔버스 길이

    # ---- 위 행: 입력(우변) 변화 ----
    y_in = 5.0
    ax.text(X0, y_in + 0.85, "input change (RHS)", fontsize=16, color=INK,
            fontweight="bold")
    ax.plot([X0, X1], [y_in, y_in], color=FAINT, lw=2.0, zorder=1)  # 트랙
    w_in = D_IN * UNIT  # 0.0001 * UNIT ≈ 0.00057 — 같은 눈금에선 안 보임
    ax.plot([X0, X0 + w_in], [y_in, y_in], color=PRIMARY, lw=8.0,
            solid_capstyle="butt", zorder=3)
    ax.plot([X0], [y_in], marker="|", markersize=22, color=PRIMARY,
            markeredgewidth=3.5, zorder=4)
    ax.text(X0 + 0.28, y_in - 0.62, "2.0001 -> 2.0002   ( = 0.0001, too small to see)",
            fontsize=14, color=PRIMARY, fontweight="bold")

    # ---- 아래 행: 출력(해) 변화 ----
    y_out = 2.2
    ax.text(X0, y_out + 0.85, "solution change", fontsize=16, color=INK,
            fontweight="bold")
    ax.plot([X0, X1], [y_out, y_out], color=FAINT, lw=2.0, zorder=1)
    ax.annotate("", xy=(X1, y_out), xytext=(X0, y_out),
                arrowprops=dict(arrowstyle="-|>", color=ORANGE, lw=6.0), zorder=3)
    ax.text(X0 + 0.28, y_out - 0.62, "(1, 1) -> (0, 2)   ( = 1.41, same scale)",
            fontsize=14, color=ORANGE, fontweight="bold")

    # ---- 증폭 배율 ----
    ax.annotate("", xy=(5.0, y_out + 0.95), xytext=(5.0, y_in - 0.95),
                arrowprops=dict(arrowstyle="-|>", color=INK, lw=2.6), zorder=2)
    ax.text(5.35, (y_in + y_out) / 2, "x 14,000", fontsize=21, color=INK,
            fontweight="bold", va="center")

    ax.text(5.0, 6.85, "same ruler: tiny input, huge output", ha="center",
            fontsize=16, color=INK, fontweight="bold")

    ax.set_xlim(0.0, 10.8)
    ax.set_ylim(0.4, 7.6)
    save(f, "input-vs-output")


if __name__ == "__main__":
    # 실제 좌표 검증(가짜 데이터 아님)
    x1 = np.linalg.solve(A, RHS_ORIG)
    x2 = np.linalg.solve(A, RHS_PERT)
    assert np.allclose(x1, [1.0, 1.0]) and np.allclose(x2, [0.0, 2.0])
    amp = D_OUT / D_IN
    print(f"solve(b1) = {x1}  solve(b2) = {x2}")
    print(f"|dx|/|db| = {amp:,.0f}  cond(A) = {np.linalg.cond(A):,.0f}")
    render_solution_jump()
    render_input_vs_output()
