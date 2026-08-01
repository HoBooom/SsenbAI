#!/usr/bin/env python3
"""qkv-matmul-grid — 같은 X에 서로 다른 가중치를 곱해 Q·K·V가 갈라지는 숫자 격자(정적 1상태).

8.2 md 설계 메모: 작은 2x2 입력 행렬 X가 세 개의 서로 다른 2x2 가중치와 곱해져
Q, K, V 행렬 세 개로 나뉘는 숫자 격자 — 손계산 예시와 행렬곱 구조를 동시에 확인.
본문 결속: X=[[1,2],[0,1]], W_Q=[[1,0],[1,1]] -> Q=[[3,2],[1,1]],
W_K=[[0,1],[1,0]] -> K=[[2,1],[1,0]], W_V=[[2,0],[0,1]] -> V=[[2,2],[0,1]]
(§2 code 블록 실측 출력과 동일).
단일 상태 — 16:9 고정 캔버스(1280x720)로 저장(챕터 내 프레임 크기 통일). 프레임 안 한글 없음.
실행: tools/viz/.venv/bin/python _workspace/content/math/transformer-math/visualizations/src/qkv-matmul-grid.py
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]
sys.path.insert(0, str(ROOT / "tools" / "viz"))
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.pyplot as plt
from vizstyle import (CANVAS, FAINT, INK, MUTED, ORANGE, ORANGE_FILL, PRIMARY,
                      PRIMARY_FILL, sq)

OUT = Path(__file__).resolve().parent.parent / "frames" / "qkv-matmul-grid"
OUT.mkdir(parents=True, exist_ok=True)

X = [[1, 2], [0, 1]]
ROWS = [
    ("Q", [[1, 0], [1, 1]], [[3, 2], [1, 1]]),
    ("K", [[0, 1], [1, 0]], [[2, 1], [1, 0]]),
    ("V", [[2, 0], [0, 1]], [[2, 2], [0, 1]]),
]
S = 0.78


def mat(ax, x0, y0, m, face="#fff", edge=INK, lw=2.4, fs=17, bold=True, tcol=INK):
    for r in range(2):
        for c in range(2):
            sq(ax, x0 + c * S, y0 + (1 - r) * S, f"{m[r][c]:g}", s=S, face=face,
               edge=edge, tcol=tcol, lw=lw, fs=fs, bold=bold)


def main():
    f, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    f.patch.set_facecolor(CANVAS)
    ax.set_facecolor(CANVAS)
    ax.axis("off")
    ax.set_aspect("equal")
    ax.set_xlim(0.4, 12.4)
    ax.set_ylim(-0.6, 9.4)
    ax.text(6.1, 8.55, "same X,  three different weights,  three different results",
            ha="center", va="center", fontsize=21, color=PRIMARY, fontweight="bold")
    for i, (name, W, R) in enumerate(ROWS):
        y0 = 5.9 - i * 2.55
        ax.text(0.55, y0 + S, f"${name} = X\\,W_{name}$", ha="left", va="center",
                fontsize=18, color=INK, fontweight="bold")
        mat(ax, 3.6, y0, X, face="#fff", edge=INK)
        ax.text(3.6 + S, y0 + 2 * S + 0.32, "X", ha="center", va="center",
                fontsize=14, color=MUTED)
        ax.text(5.65, y0 + S, "@", ha="center", va="center", fontsize=22,
                color=INK, fontweight="bold")
        mat(ax, 6.15, y0, W, face="#fff", edge=MUTED, lw=2.0, tcol=MUTED)
        ax.text(6.15 + S, y0 + 2 * S + 0.32, f"$W_{name}$", ha="center",
                va="center", fontsize=14, color=MUTED)
        ax.text(8.2, y0 + S, "=", ha="center", va="center", fontsize=22,
                color=INK, fontweight="bold")
        mat(ax, 8.7, y0, R, face=PRIMARY_FILL, edge=PRIMARY, lw=2.8)
        ax.text(8.7 + S, y0 + 2 * S + 0.32, name, ha="center", va="center",
                fontsize=15, color=PRIMARY, fontweight="bold")
    ax.text(6.1, 0.3, "X never changes — only the weight matrix does",
            ha="center", va="center", fontsize=15, color=MUTED)
    f.savefig(OUT / "grid.webp", format="webp", facecolor=CANVAS, dpi=100)
    plt.close(f)
    print("rendered grid.webp")


if __name__ == "__main__":
    main()
