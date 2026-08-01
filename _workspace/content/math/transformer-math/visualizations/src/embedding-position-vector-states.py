#!/usr/bin/env python3
"""Path C: an illustrative 2D semantic projection plus exact PE vector sums."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]
sys.path.insert(0, str(ROOT / "tools" / "viz"))

import numpy as np
from mplsvg import L, P, write2d_mpl
from frame_geometry import lock_frame_geometry

OUT = str(Path(__file__).resolve().parent.parent / "embedding-position-vector-states.html")
E = np.array([0.5, -0.2])
P0 = np.array([0.0, 1.0])
P2 = np.array([0.909, -0.416])


def base(ax):
    ax.set_xlim(-1.4, 2.0)
    ax.set_ylim(-1.25, 1.55)
    ax.axhline(0, color=P.FAINT, linewidth=1)
    ax.axvline(0, color=P.FAINT, linewidth=1)
    ax.set_aspect("equal", adjustable="box")
    ax.set_xlabel(L("설명용 좌표 1", "illustrative coordinate 1"), color=P.MUTED)
    ax.set_ylabel(L("설명용 좌표 2", "illustrative coordinate 2"), color=P.MUTED)
    ax.tick_params(colors=P.MUTED)
    ax.grid(color=P.HAIRLINE, linewidth=.7)
    ax.spines[["top", "right"]].set_visible(False)
    ax.spines[["left", "bottom"]].set_color(P.FAINT)


def draw_semantic(ax, _state):
    base(ax)
    points = {"cat": (.72, .58), "dog": (.48, .78), "the": (-.45, .06), "banana": (-.72, -.72)}
    for token, (x, y) in points.items():
        color = P.PRIMARY if token in {"cat", "dog"} else P.ORANGE
        ax.scatter([x], [y], color=color, s=58, zorder=3)
        ax.text(x + .06, y + .06, token, color=P.INK, fontsize=10, fontweight="bold")
    ax.plot([points["cat"][0], points["dog"][0]], [points["cat"][1], points["dog"][1]],
            color=P.PRIMARY, linewidth=1.5, linestyle="--")
    ax.text(-1.39, 1.42, L("설명용 2D 투영", "illustrative 2D projection"),
            color=P.ACCENT, fontsize=10, fontweight="bold", va="top")
    ax.text(-1.39, 1.10, L("실제 embedding은", "actual embedding has"),
            color=P.ACCENT, fontsize=10, fontweight="bold", va="top")
    ax.text(-1.39, .78, L("4D 이상", "4+ dimensions"),
            color=P.ACCENT, fontsize=10, fontweight="bold", va="top")


def draw_sum(ax, p, pos_label):
    base(ax)
    x = E + p
    ax.annotate("", xy=E, xytext=(0, 0), arrowprops=dict(arrowstyle="->", color=P.PRIMARY, linewidth=2.4))
    ax.annotate("", xy=p, xytext=(0, 0), arrowprops=dict(arrowstyle="->", color=P.ORANGE, linewidth=2.4))
    ax.annotate("", xy=x, xytext=(0, 0), arrowprops=dict(arrowstyle="->", color=P.ACCENT, linewidth=3.0))
    ax.plot([E[0], x[0], p[0]], [E[1], x[1], p[1]], color=P.FAINT, linewidth=1.5, linestyle="--")
    ax.text(E[0] + .04, E[1] - .16, "e=[0.5,-0.2]", color=P.PRIMARY, fontsize=10, fontweight="bold")
    ax.text(p[0] + .04, p[1] + .06, f"PE({pos_label})=[{p[0]:.3g},{p[1]:.3g}]", color=P.ORANGE, fontsize=10, fontweight="bold")
    result_x = x[0] + .04
    result_ha = "left"
    if x[0] > 1.2:
        result_x = x[0] - .04
        result_ha = "right"
    ax.text(result_x, x[1] - .18, f"x=[{x[0]:.3f},{x[1]:.3f}]", ha=result_ha,
            color=P.ACCENT, fontsize=10, fontweight="bold")


def draw_pos0(ax, _state):
    draw_sum(ax, P0, 0)


def draw_pos2(ax, _state):
    draw_sum(ax, P2, 2)


MATH = {
    "kind": "numeric",
    "fixture": {"embedding": E.tolist(), "pe0": P0.tolist(), "pe2": P2.tolist()},
    "claims": [
        {"id": "pos0_y", "js": "VIZMATH.add(embedding,pe0)[1]", "ref": "embedding[1]+pe0[1]", "value": .8, "in_asset": "x=[0.500,0.800]"},
        {"id": "pos2_x", "js": "VIZMATH.add(embedding,pe2)[0]", "ref": "embedding[0]+pe2[0]", "value": 1.409, "in_asset": "x=[1.409,-0.616]"},
    ],
}
MATH_JS = "var VIZMATH={add:function(a,b){return a.map(function(v,i){return v+b[i]})}};"

write2d_mpl(
    OUT,
    title="embedding and position vectors",
    purpose="의미공간은 설명용 투영으로, 위치 덧셈은 실제 fixture의 첫 두 성분으로 구분",
    h1="의미의 위치와 자리의 이동은 서로 다른 정보를 담습니다",
    states=[
        ("semantic", L("의미공간 — 설명용 2D 투영", "semantic space — illustrative 2D projection"), "cat과 dog가 가까운 설명용 2D embedding 투영", draw_semantic),
        ("pos0", L("pos 0 — 벡터 덧셈", "position 0 — vector addition"), "e와 PE(0)의 첫 두 성분을 더하는 평행사변형", draw_pos0),
        ("pos2", L("pos 2 — 벡터 덧셈", "position 2 — vector addition"), "같은 e에 다른 PE(2)를 더해 입력 방향이 달라짐", draw_pos2),
    ],
    readout=[
        (L("입력", "input"), "embedding row + PE row"),
        (L("출력", "output"), "X row:(1,4)"),
        (L("다음 전달", "next"), "문장 X:(3,4)"),
    ],
    note="첫 상태는 고차원 의미공간을 이해하기 위한 설명용 2D 투영입니다. 둘째·셋째 상태만 본문 d=4 fixture의 첫 두 성분을 정확히 그리며, 나머지 두 성분은 숫자판에서 확인합니다.",
    math=MATH,
    math_js=MATH_JS,
    w=7.2,
    h=3.7,
    seed="n/a",
)
lock_frame_geometry(OUT, 7.2, 3.7)
