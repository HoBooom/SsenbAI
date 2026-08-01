#!/usr/bin/env python3
"""multi-head-roles-states — head마다 서로 다른 관계 패턴을 잡는다는 것을 3상태 히트맵으로.

8.4 md 설계 메모: 같은 6토큰 문장에 대해 head A는 대각선 주변이 진한 heatmap,
head B는 대명사와 명사 연결 칸이 진한 heatmap, head C는 동사와 목적어(논항) 연결이
진한 heatmap — multi-head가 복제가 아니라 서로 다른 관계의 병렬 포착임을 보여줌.
설계: 문장 "cat ate fish then it slept"(6토큰). 각 head의 점수 행렬은 설명용으로
설계한 고정값이며 softmax는 numpy 실계산(각 행 합 = 1).
  head-a : 인접(국소) 관계 — s = -1.5|i-j| -> 대각선 띠
  head-b : 대명사 -> 명사 — it(4) 행이 cat(0)에 강하게
  head-c : 동사 -> 논항 — ate(1) -> fish(2), slept(5) -> it(4)
3상태 공통 캔버스(xlim/ylim 고정, bbox_inches 미사용 — 크기 고정 1280x720). 프레임 안 한글 없음.
실행: tools/viz/.venv/bin/python _workspace/content/math/transformer-math/visualizations/src/multi-head-roles-states.py
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]
sys.path.insert(0, str(ROOT / "tools" / "viz"))
import matplotlib
matplotlib.use("Agg")
import matplotlib.colors as mcolors
import matplotlib.pyplot as plt
import numpy as np
from vizstyle import CANVAS, FAINT, INK, MUTED, ORANGE, PRIMARY, sq

OUT = Path(__file__).resolve().parent.parent / "frames" / "multi-head-roles-states"
OUT.mkdir(parents=True, exist_ok=True)

TOK = ["cat", "ate", "fish", "then", "it", "slept"]
N = len(TOK)


def softmax_rows(s):
    e = np.exp(s - s.max(axis=1, keepdims=True))
    return e / e.sum(axis=1, keepdims=True)


# head A: adjacency band
SA = np.array([[-1.5 * abs(i - j) for j in range(N)] for i in range(N)], float)
WA = softmax_rows(SA)

# head B: pronoun -> noun (it -> cat), others mostly self
SB = np.full((N, N), 0.0)
for i in range(N):
    SB[i, i] = 2.0
SB[4, 0] = 4.0          # it -> cat (stronger than self)
SB[3, :] = 0.0          # "then" has no clear referent -> near uniform
WB = softmax_rows(SB)

# head C: verb -> argument (ate -> fish, slept -> it)
SC = np.full((N, N), 0.0)
for i in range(N):
    SC[i, i] = 2.0
SC[1, 2] = 4.2          # ate -> fish
SC[5, 4] = 3.6          # slept -> it
WC = softmax_rows(SC)

CELL = 0.78
X0 = 4.2
Y0 = 0.72
CMAP = mcolors.LinearSegmentedColormap.from_list("blues", ["#ffffff", PRIMARY])


def render(name, W, main, sub, hl=None):
    f, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    f.patch.set_facecolor(CANVAS)
    ax.set_facecolor(CANVAS)
    ax.axis("off")
    ax.set_aspect("equal")
    ax.set_xlim(0, 12.8)
    ax.set_ylim(0, 7.2)
    ax.text(6.4, 6.85, main, ha="center", va="center", fontsize=22,
            color=PRIMARY, fontweight="bold")
    ax.text(6.4, 6.34, sub, ha="center", va="center", fontsize=14.5, color=MUTED)
    for j, t in enumerate(TOK):
        ax.text(X0 + j * CELL + CELL / 2, Y0 + N * CELL + 0.26, t, ha="center",
                va="center", fontsize=12.5, color=MUTED, fontweight="bold")
        ax.text(X0 - 0.28, Y0 + (N - 1 - j) * CELL + CELL / 2, TOK[j],
                ha="right", va="center", fontsize=12.5, color=MUTED,
                fontweight="bold")
    ax.text(X0 + N * CELL / 2, Y0 + N * CELL + 0.72, "key (attended to)",
            ha="center", va="center", fontsize=12.5, color=MUTED)
    ax.text(X0 - 1.55, Y0 + N * CELL / 2, "query\n(from)", ha="center",
            va="center", fontsize=12.5, color=MUTED)
    for i in range(N):
        for j in range(N):
            w = W[i, j]
            face = CMAP(min(w / 0.75, 1.0))
            tcol = "#ffffff" if w > 0.42 else (INK if w >= 0.15 else MUTED)
            edge = FAINT if (hl is None or (i, j) not in hl) else ORANGE
            lw = 1.2 if (hl is None or (i, j) not in hl) else 3.2
            sq(ax, X0 + j * CELL, Y0 + (N - 1 - i) * CELL, f"{w:.2f}", s=CELL,
               face=face, edge=edge, tcol=tcol, lw=lw, fs=11,
               bold=(w >= 0.15))
    ax.text(10.35, Y0 + N * CELL / 2 + 0.4, "each row\nsums to 1", ha="left",
            va="center", fontsize=12.5, color=MUTED)
    f.savefig(OUT / f"{name}.webp", format="webp", facecolor=CANVAS, dpi=100)
    plt.close(f)
    print(f"rendered {name}.webp")


if __name__ == "__main__":
    render("head-a", WA,
           "head A  |  neighbors  (grammar / word order)",
           '"cat ate fish then it slept"  —  bright band on the diagonal')
    render("head-b", WB,
           "head B  |  pronoun -> noun  (it -> cat)",
           "same sentence, same formula — different learned weights",
           hl={(4, 0)})
    render("head-c", WC,
           "head C  |  verb -> argument  (ate -> fish)",
           "a third head links each verb to what it acts on",
           hl={(1, 2), (5, 4)})
