#!/usr/bin/env python3
"""Path C: one query token across token, vector, and QK^T matrix views."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]
sys.path.insert(0, str(ROOT / "tools" / "viz"))

import matplotlib.patches as patches
import numpy as np
from mplsvg import L, P, write2d_mpl
from frame_geometry import lock_frame_geometry

OUT = str(Path(__file__).resolve().parent.parent / "attention-token-vector-matrix-states.html")
Q = np.array([1.0, 0.0])
KEYS = np.array([[1.0, 0.0], [np.sqrt(0.5), np.sqrt(0.5)], [0.0, 1.0]])
TOKENS = ["cat", "ate", "it"]
SCORES = (Q @ KEYS.T) / np.sqrt(2.0)


def blank(ax):
    ax.set_xlim(-.5, 4.8)
    ax.set_ylim(-.65, 3.2)
    ax.set_aspect("equal", adjustable="box")
    ax.axis("off")
    # mplsvg uses a tight bounding box. This shared paper-coloured boundary keeps
    # every finite state on exactly the same viewBox without adding visible ink.
    ax.add_patch(patches.Rectangle((-.49, -.64), 5.28, 3.83, fill=False,
                                   edgecolor=P.PAPER, linewidth=.01))


def box(ax, x, y, w, h, text, face, edge=P.FAINT, color=P.INK):
    ax.add_patch(patches.Rectangle((x, y), w, h, facecolor=face, edgecolor=edge, linewidth=1.5))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", color=color,
            fontsize=10, fontweight="bold")


def draw_tokens(ax, _state):
    blank(ax)
    box(ax, .05, 1.15, 1.0, .62, "Query\nit", P.PRIMARY_SOFT, P.PRIMARY)
    for i, token in enumerate(TOKENS):
        x = 2.05 + i * .9
        box(ax, x, 1.15, .72, .62, f"Key\n{token}", P.PAPER)
        ax.annotate("", xy=(x, 1.46), xytext=(1.05, 1.46),
                    arrowprops=dict(arrowstyle="->", color=P.PRIMARY if i < 2 else P.MUTED,
                                    linewidth=2.2 if i < 2 else 1.4))
    ax.text(.05, 2.45, L("텍스트 관점: 누가 누구를 비교하나요?", "text view"),
            color=P.INK, fontsize=12, fontweight="bold")
    ax.text(.05, .45, L("하나의 Query에서 세 Key로 동시에 fan-out합니다.",
                        "one Query fans out to three Keys at once"),
            color=P.MUTED, fontsize=10)


def draw_vectors(ax, _state):
    blank(ax)
    origin = np.array([.35, .25])
    scale = 1.65
    ax.plot([origin[0], origin[0] + 2.15], [origin[1], origin[1]], color=P.FAINT, linewidth=1)
    ax.plot([origin[0], origin[0]], [origin[1], origin[1] + 2.15], color=P.FAINT, linewidth=1)
    for tick in (.5, 1.0):
        px = origin[0] + scale * tick
        py = origin[1] + scale * tick
        ax.plot([px, px], [origin[1] - .04, origin[1] + .04], color=P.FAINT, linewidth=1)
        ax.plot([origin[0] - .04, origin[0] + .04], [py, py], color=P.FAINT, linewidth=1)
        ax.text(px, origin[1] - .13, f"{tick:g}", ha="center", va="top", color=P.MUTED, fontsize=10)
        ax.text(origin[0] - .10, py, f"{tick:g}", ha="right", va="center", color=P.MUTED, fontsize=10)
    ax.text(2.58, .05, L("Q/K 좌표 1", "Q/K coordinate 1"), ha="right", color=P.MUTED, fontsize=10)
    ax.text(.08, 2.52, L("Q/K 좌표 2", "Q/K coordinate 2"), rotation=90,
            va="top", color=P.MUTED, fontsize=10)
    q_xy = origin + scale * Q
    ax.annotate("", xy=q_xy, xytext=origin,
                arrowprops=dict(arrowstyle="->", color=P.ACCENT, linewidth=3.2))
    ax.text(q_xy[0] + .05, q_xy[1] - .12, "Q_it=[1,0]", color=P.ACCENT,
            fontsize=10, fontweight="bold")
    colors = [P.PRIMARY, P.TEAL, P.ORANGE]
    offsets = [(0.01, .08), (-.22, .08), (.04, .02)]
    for token, key, color, (dx, dy) in zip(TOKENS, KEYS, colors, offsets):
        key_xy = origin + scale * key
        ax.annotate("", xy=key_xy, xytext=origin,
                    arrowprops=dict(arrowstyle="->", color=color, linewidth=2.0))
        ax.text(key_xy[0] + dx, key_xy[1] + dy, f"K_{token}", color=color,
                fontsize=10, fontweight="bold")
    ax.text(2.90, 2.72, L("Key 길이=1: 같은 방향일수록 큼", "unit keys: larger when aligned"),
            color=P.INK, fontsize=10.5, fontweight="bold")


def draw_score_row(ax, _state):
    blank(ax)
    ax.text(.05, 2.55, L("행렬 관점: QK^T/√2의 it 한 행", "matrix view: one it row of QK^T"),
            color=P.INK, fontsize=12, fontweight="bold")
    box(ax, .05, 1.15, 1.0, .72, "Query row\nit", P.PRIMARY_SOFT, P.PRIMARY)
    for i, (token, score) in enumerate(zip(TOKENS, SCORES)):
        x = 1.55 + i * 1.0
        face = P.ACCENT_SOFT if score > .5 else P.PAPER
        edge = P.ACCENT if score > .5 else P.FAINT
        box(ax, x, 1.15, .82, .72, f"{token}\n{score:.3f}", face, edge)
    ax.text(.05, .55, L("이 score 행은 다음 상태에서 행별 softmax weight로 바뀝니다.",
                        "this score row becomes row-softmax weights next"),
            color=P.MUTED, fontsize=10)


MATH = {
    "kind": "numeric",
    "fixture": {"q": Q.tolist(), "keys": KEYS.tolist(), "scale": float(np.sqrt(2.0))},
    "claims": [
        {"id": "cat", "js": "VIZMATH.dot(q,keys[0])/scale", "ref": "(Matrix([q])*Matrix(keys).T)[0,0]/sqrt(2)", "value": float(SCORES[0]), "tol": 1e-9, "in_asset": "0.707"},
        {"id": "ate", "js": "VIZMATH.dot(q,keys[1])/scale", "ref": "(Matrix([q])*Matrix(keys).T)[0,1]/sqrt(2)", "value": float(SCORES[1]), "tol": 1e-9, "in_asset": "0.500"},
        {"id": "it", "js": "VIZMATH.dot(q,keys[2])/scale", "ref": "(Matrix([q])*Matrix(keys).T)[0,2]/sqrt(2)", "value": 0, "in_asset": "0.000"},
    ],
}
MATH_JS = "var VIZMATH={dot:function(a,b){return a.reduce(function(s,v,i){return s+v*b[i]},0)}};"

write2d_mpl(
    OUT,
    title="token vector matrix attention bridge",
    purpose="같은 it Query를 텍스트 관계, Q/K 방향, QK^T 한 행으로 이어 보기",
    h1="같은 it Query를 세 관점으로 추적합니다",
    states=[
        ("token-relation", L("① 텍스트 토큰 관계", "text token relation"), "it query와 cat·ate·it key의 관계", draw_tokens),
        ("vector-direction", L("② Q·K 방향과 내적", "Q K direction and dot product"), "같은 it query의 Q와 세 key 방향", draw_vectors),
        ("score-row", L("③ QKᵀ의 it 행", "it row of QK transpose"), "동일 내적을 score row [0.707,0.500,0.000]으로 배치", draw_score_row),
    ],
    readout=[
        (L("입력", "input"), "Q_it:(2,), K:(3,2)"),
        (L("출력", "output"), "score row:(1,3)"),
        (L("다음 전달", "next"), "row-softmax → weights·V"),
    ],
    note='공용 문장의 it Query를 골라 세 Key 방향을 동시에 비교합니다. Key 길이를 1로 맞췄으므로 <math display="inline"><mi>Q</mi><msup><mi>K</mi><mi>T</mi></msup><mo>/</mo><msqrt><mn>2</mn></msqrt></math>의 순서는 방향 정렬 차이에서 나옵니다.',
    math=MATH,
    math_js=MATH_JS,
    w=7.2,
    h=3.7,
    seed="n/a",
)
lock_frame_geometry(OUT, 7.2, 3.7)
