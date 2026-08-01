#!/usr/bin/env python3
"""one-hot-mask-grid — one-hot 정답에서 한 항만 살아남는 계산 격자 (정적 1상태, content-schema §6.1).

내용: q = [0.05, 0.10, 0.80, 0.05], p = [0, 0, 1, 0] (정답 class 2).
행 1: 예측 q(x) / 행 2: -ln q(x) / 행 3: 정답 p(x) (one-hot) / 행 4: 곱 p(x)*(-ln q(x)).
정답 열(class 2)만 파랗게 살아남고 나머지 열은 0으로 사라짐 → sum = 0.2231 = -ln q(y).
값은 전부 실제 계산값(-ln 0.05 = 3.00, -ln 0.10 = 2.30, -ln 0.80 = 0.2231).

렌더 도구: matplotlib + vizstyle(정사각 격자 sq). 단일 상태 → recenter + tight 저장 허용.
실행: tools/viz/.venv/bin/python one-hot-mask-grid.py → ../frames/one-hot-mask-grid/grid.webp
프레임 안 텍스트는 전부 영문/수식(한글 금지).
"""
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

_HERE = Path(__file__).resolve()
sys.path.insert(0, str(_HERE.parents[6] / "tools" / "viz"))
from vizstyle import *  # noqa: E402,F401,F403 — CANVAS/INK/PRIMARY/... + fig/sq/recenter

OUT = _HERE.parent.parent / "frames" / "one-hot-mask-grid"

Q = np.array([0.05, 0.10, 0.80, 0.05])
NEGLOG_Q = -np.log(Q)                      # [3.00, 2.30, 0.22, 3.00]
P = np.array([0.0, 0.0, 1.0, 0.0])         # one-hot, 정답 class 2
PROD = P * NEGLOG_Q                         # [0, 0, 0.2231, 0]
CORRECT = 2

S = 1.5          # 셀 한 변
GAP = 0.22       # 셀 간격
ROW_GAP = 0.75   # 행 간격(연산 기호 들어갈 자리)


def render() -> None:
    f, ax = fig(12.8, 8.6)

    def col_x(j: int) -> float:
        return j * (S + GAP)

    rows = [
        (r"$q(x)$",                    [f"{v:.2f}" for v in Q],        "plain"),
        (r"$-\ln q(x)$",               [f"{v:.2f}" for v in NEGLOG_Q], "plain"),
        (r"$p(x)$  one-hot",           [f"{v:.0f}" for v in P],        "onehot"),
        (r"$p(x)\cdot(-\ln q(x))$",    [f"{v:.4f}" if v > 0 else "0" for v in PROD], "result"),
    ]

    n_rows = len(rows)
    total_h = n_rows * S + (n_rows - 1) * ROW_GAP

    # 열 헤더
    top_y = total_h + 0.55
    for j in range(4):
        tag = f"class {j}" + ("\n(correct)" if j == CORRECT else "")
        ax.text(col_x(j) + S / 2, top_y, tag, ha="center", va="bottom",
                fontsize=15, color=PRIMARY if j == CORRECT else MUTED,
                fontweight="bold" if j == CORRECT else "normal")

    for i, (label, vals, kind) in enumerate(rows):
        y = total_h - (i + 1) * S - i * ROW_GAP
        # 행 라벨(좌측)
        ax.text(-0.55, y + S / 2, label, ha="right", va="center",
                fontsize=18, color=INK, fontweight="bold")
        for j, v in enumerate(vals):
            is_c = j == CORRECT
            if kind == "plain":
                face = PRIMARY_FILL if is_c else "#ffffff"
                edge = PRIMARY if is_c else INK
                tcol = INK
            elif kind == "onehot":
                face = PRIMARY_FILL if is_c else "#ffffff"
                edge = PRIMARY if is_c else INK
                tcol = PRIMARY if is_c else MUTED
            else:  # result
                face = PRIMARY_FILL if is_c else "#ffffff"
                edge = PRIMARY if is_c else FAINT
                tcol = PRIMARY if is_c else FAINT
            sq(ax, col_x(j), y, v, s=S, face=face, edge=edge, tcol=tcol,
               lw=2.8 if is_c else 2.4, fs=19)

    # 행 사이 연산 기호(격자 가로 중앙): -ln q 행과 p 행 사이 ×, p 행과 결과 행 사이 =
    grid_cx = (col_x(3) + S) / 2
    ymul = total_h - 2 * (S + ROW_GAP) + ROW_GAP / 2   # p(x) 행 바로 위 간격 중앙
    ax.text(grid_cx, ymul, r"$\times$", ha="center", va="center",
            fontsize=24, color=MUTED, fontweight="bold")
    yeq = total_h - 3 * (S + ROW_GAP) + ROW_GAP / 2    # 결과 행 바로 위 간격 중앙
    ax.text(grid_cx, yeq, r"$=$", ha="center", va="center",
            fontsize=24, color=MUTED, fontweight="bold")

    # 우측 — 합계
    sum_x = col_x(3) + S + 1.15
    y_last = total_h - n_rows * S - (n_rows - 1) * ROW_GAP
    ax.annotate("", xy=(sum_x + 0.05, y_last + S / 2),
                xytext=(col_x(3) + S + 0.12, y_last + S / 2),
                arrowprops=dict(arrowstyle="-|>", color=INK, lw=2.2, mutation_scale=20))
    ax.text(sum_x + 0.25, y_last + S / 2 + 0.32, "sum over x",
            ha="left", va="center", fontsize=14, color=MUTED)
    ax.text(sum_x + 0.25, y_last + S / 2 - 0.18,
            r"$H(p,q) = 0.2231 = -\ln q(y)$",
            ha="left", va="center", fontsize=19, color=PRIMARY, fontweight="bold")

    recenter(f, ax, pad=0.16)
    OUT.mkdir(parents=True, exist_ok=True)
    save(f, str(OUT / "grid.webp"))


if __name__ == "__main__":
    render()
