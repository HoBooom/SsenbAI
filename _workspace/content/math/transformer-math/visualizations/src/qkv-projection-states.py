#!/usr/bin/env python3
"""Path C: the same row-vector x projected to Q, K, and V in 2D."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]
sys.path.insert(0, str(ROOT / "tools" / "viz"))

import numpy as np
from mplsvg import L, P, write2d_mpl
from frame_geometry import lock_frame_geometry

OUT = str(Path(__file__).resolve().parent.parent / "qkv-projection-states.html")
X = np.array([1.0, 2.0])
WQ = np.array([[1.0, 0.0], [1.0, 1.0]])
WK = np.array([[0.0, 1.0], [1.0, 0.0]])
WV = np.array([[2.0, 0.0], [0.0, 1.0]])
RESULTS = {"query": X @ WQ, "key": X @ WK, "value": X @ WV}


def base(ax):
    ax.set_xlim(-0.25, 3.55)
    ax.set_ylim(-0.25, 2.65)
    ax.axhline(0, color=P.FAINT, linewidth=1)
    ax.axvline(0, color=P.FAINT, linewidth=1)
    ax.set_aspect("equal", adjustable="box")
    ax.set_xlabel(L("첫째 특징 좌표", "feature coordinate 1"), color=P.MUTED)
    ax.set_ylabel(L("둘째 특징 좌표", "feature coordinate 2"), color=P.MUTED)
    ax.tick_params(colors=P.MUTED)
    ax.grid(color=P.HAIRLINE, linewidth=0.7)
    ax.spines[["top", "right"]].set_visible(False)
    ax.spines[["left", "bottom"]].set_color(P.FAINT)


def draw_vector(ax, vec, label, matrix_name):
    base(ax)
    ax.annotate("", xy=X, xytext=(0, 0),
                arrowprops=dict(arrowstyle="->", color=P.MUTED, linewidth=2.0))
    ax.text(X[0] + .05, X[1] + .08, "x=[1,2]", color=P.MUTED,
            fontsize=10, fontweight="bold")
    ax.annotate("", xy=vec, xytext=(0, 0),
                arrowprops=dict(arrowstyle="->", color=P.PRIMARY, linewidth=3.0))
    ax.scatter([vec[0]], [vec[1]], color=P.ACCENT, s=42, zorder=4)
    ax.text(vec[0] + .06, vec[1] - .16, f"{label}=[{vec[0]:.0f},{vec[1]:.0f}]",
            color=P.INK, fontsize=11, fontweight="bold")
    ax.text(3.45, .12, f"x {matrix_name}", ha="right", color=P.PRIMARY,
            fontsize=10, fontweight="bold")


def draw_q(ax, _state):
    draw_vector(ax, RESULTS["query"], "Q", "W_Q")


def draw_k(ax, _state):
    draw_vector(ax, RESULTS["key"], "K", "W_K")


def draw_v(ax, _state):
    draw_vector(ax, RESULTS["value"], "V", "W_V")


MATH = {
    "kind": "numeric",
    "fixture": {"x": X.tolist(), "wq": WQ.tolist(), "wk": WK.tolist(), "wv": WV.tolist()},
    "claims": [
        {"id": "q0", "js": "VIZMATH.mm(x,wq)[0]", "ref": "(Matrix([x])*Matrix(wq))[0,0]", "value": 3, "in_asset": "Q=[3,2]"},
        {"id": "k1", "js": "VIZMATH.mm(x,wk)[1]", "ref": "(Matrix([x])*Matrix(wk))[0,1]", "value": 1, "in_asset": "K=[2,1]"},
        {"id": "v0", "js": "VIZMATH.mm(x,wv)[0]", "ref": "(Matrix([x])*Matrix(wv))[0,0]", "value": 2, "in_asset": "V=[2,2]"},
    ],
}
MATH_JS = "var VIZMATH={mm:function(x,w){return [x[0]*w[0][0]+x[1]*w[1][0],x[0]*w[0][1]+x[1]*w[1][1]]}};"

write2d_mpl(
    OUT,
    title="QKV projection vector plane",
    purpose="같은 xW 수치를 축 있는 2D 벡터 공간에서 방향으로 확인",
    h1="같은 x도 W가 달라지면 Q·K·V 방향이 달라집니다",
    states=[
        ("query", L("Q — 질문 방향", "Q — query direction"), "x=[1,2]에서 Q=[3,2]로 투영", draw_q),
        ("key", L("K — 열쇠 방향", "K — key direction"), "x=[1,2]에서 K=[2,1]로 투영", draw_k),
        ("value", L("V — 내용 방향", "V — value direction"), "x=[1,2]에서 V=[2,2]로 투영", draw_v),
    ],
    readout=[
        (L("입력", "input"), "x:(1,2)"),
        (L("출력", "output"), "Q/K/V:(1,2)"),
        (L("다음 전달", "next"), "QKᵀ, weights·V"),
    ],
    note='행렬곱을 손으로 확인하기 위해 2×2 숫자만 확대합니다. 화살표는 <math display="inline"><mi>x</mi><msub><mi>W</mi><mi>Q</mi></msub></math>와 같은 행벡터 오른쪽 곱의 결과이며, 공간을 찌그러뜨리는 그림이 아닙니다.',
    math=MATH,
    math_js=MATH_JS,
    w=7.2,
    h=3.7,
    seed="n/a",
)
lock_frame_geometry(OUT, 7.2, 3.7)
