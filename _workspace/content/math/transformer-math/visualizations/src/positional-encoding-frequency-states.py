"""Positional encoding frequencies — DESIGN v3.1 Route C (mplsvg)."""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "..", "..", "..", "tools", "viz"))
from fonts import L  # noqa: E402
from mplsvg import P, write2d_mpl  # noqa: E402

OUT = os.path.join(HERE, "..", "positional-encoding-frequency-states.html")
OMEGAS = [1.0, 0.35, 0.12]
DELTA = 3.0


def base(ax):
    ax.set_xlim(-1.5, 13.5); ax.set_ylim(-1.35, 1.35)
    ax.spines[["top", "right"]].set_visible(False)
    ax.spines[["left", "bottom"]].set_color(P.FAINT)
    ax.tick_params(colors=P.MUTED, labelsize=9)
    ax.grid(color=P.HAIRLINE, linewidth=1)
    ax.set_xlabel(L("위치 p", "position p"), color=P.MUTED, fontsize=10)
    ax.set_ylabel(L("신호 값", "signal value"), color=P.MUTED, fontsize=10)


def draw_pair(ax, state):
    base(ax)
    ps = [i / 40 for i in range(0, 481)]
    ax.plot(ps, [math.sin(p) for p in ps], color=P.PRIMARY, linewidth=2.6, label="sin(p)")
    ax.plot(ps, [math.cos(p) for p in ps], color=P.ORANGE, linewidth=2.6, label="cos(p)")
    p = 2.4
    ax.scatter([p, p], [math.sin(p), math.cos(p)], s=58, color=[P.PRIMARY, P.ORANGE], zorder=5)
    ax.annotate(L("두 값은 원 위 한 점의 x·y 좌표", "the two values are x-y coordinates on a circle"),
                (p, math.sin(p)), xytext=(4.7, 1.04), color=P.INK, fontsize=10,
                arrowprops=dict(arrowstyle="->", color=P.MUTED, linewidth=1.4))
    ax.legend(frameon=False, loc="lower right", fontsize=10)


def draw_freq(ax, state):
    base(ax)
    ps = [i / 40 for i in range(0, 481)]
    colors = [P.PRIMARY, P.ORANGE, P.TEAL]
    names = [L("빠른 시계", "fast clock"), L("중간 시계", "medium clock"), L("느린 시계", "slow clock")]
    for w, c, name in zip(OMEGAS, colors, names):
        ax.plot(ps, [math.sin(w * p) for p in ps], color=c, linewidth=2.3, label=f"{name}  ω={w:g}")
    ax.axvline(12, color=P.ACCENT, linewidth=2, linestyle=(0, (5, 4)))
    ax.annotate(L("같은 위치를 서로 다른 속도로 읽습니다", "the same position is read at different speeds"),
                (12, 0), xytext=(6.1, 1.05), color=P.INK, fontsize=10,
                arrowprops=dict(arrowstyle="->", color=P.ACCENT, linewidth=1.4))
    ax.legend(frameon=False, loc="lower left", fontsize=9)


def draw_delta(ax, state):
    base(ax)
    ps = [i / 40 for i in range(0, 481)]
    ax.plot(ps, [math.sin(0.35 * p) for p in ps], color=P.PRIMARY, linewidth=2.6)
    for p, c in [(2, P.ORANGE), (5, P.ORANGE), (7, P.TEAL), (10, P.TEAL)]:
        ax.scatter([p], [math.sin(0.35 * p)], s=60, color=c, zorder=5)
    ax.annotate("Δ=3 → 1.05 rad", (3.5, .98), ha="center", color=P.ORANGE, fontsize=10, fontweight="bold")
    ax.annotate("Δ=3 → 1.05 rad", (8.5, .98), ha="center", color=P.TEAL, fontsize=10, fontweight="bold")
    ax.plot([2, 5], [1.17, 1.17], color=P.ORANGE, linewidth=2)
    ax.plot([7, 10], [1.17, 1.17], color=P.TEAL, linewidth=2)
    ax.text(6, -1.12, L("출발점이 달라도 같은 거리 Δ는 같은 위상 차이를 만듭니다", "the same distance delta creates the same phase shift"),
            ha="center", color=P.INK, fontsize=10)


MATH_JS = """
var VIZMATH=(function(){return {
 radius:function(p){return Math.sin(p)*Math.sin(p)+Math.cos(p)*Math.cos(p);},
 phase:function(omega,delta){return omega*delta;}
};})();
"""
MATH = {"kind": "numeric", "fixture": {"p": 2.4, "omega": 0.35, "delta": DELTA}, "claims": [
    {"id": "unit-circle", "shown_as": "sin²+cos²=1", "js": "VIZMATH.radius(p)",
     "ref": "sin(p)**2+cos(p)**2", "value": 1, "tol": 1e-9, "in_asset": "1"},
    {"id": "same-delta", "shown_as": "Δ=3 gives 1.05 rad at ω=.35", "js": "VIZMATH.phase(omega,delta)",
     "ref": "omega*delta", "value": 1.05, "tol": 1e-9, "in_asset": "1.05"}
]}

NOTE = ('<math display="inline"><mrow><mi>PE</mi><mo>(</mo><mi>p</mi><mo>)</mo><mo>=</mo>'
        '<mo>(</mo><mi>sin</mi><mo>(</mo><mi>ωp</mi><mo>)</mo><mo>,</mo><mi>cos</mi><mo>(</mo><mi>ωp</mi><mo>)</mo><mo>)</mo></mrow></math>'
        ' — sin·cos를 함께 쓰면 크기는 유지되고 방향만 회전합니다. 여러 ω는 짧은 거리와 긴 거리를 동시에 구분합니다.')

write2d_mpl(
    OUT, title=L("위치 인코딩의 sin·cos와 여러 주파수", "Sine, cosine, and multiple frequencies in positional encoding"),
    purpose="sin-cos pairs encode position as phase; multiple frequencies cover several distance scales",
    kicker=L("위치 인코딩 · positional encoding", "positional encoding"),
    h1=L("순서를 숫자 하나가 아니라 여러 속도의 시계로 기록합니다", "Position is recorded by clocks with several speeds"),
    states=[
        ("pair", "sin·cos 쌍 — 원 위의 좌표", L("sin과 cos 곡선이 한 위치의 두 좌표를 이룹니다", "sine and cosine form two coordinates"), draw_pair),
        ("frequencies", "여러 주파수 — 빠른·느린 시계", L("같은 위치를 세 주파수의 파동이 다르게 표시합니다", "three frequencies mark the same position differently"), draw_freq),
        ("delta", "같은 Δ — 같은 회전", L("두 출발점에서 같은 세 칸 이동은 같은 위상 차이를 만듭니다", "the same three-step move creates the same phase difference"), draw_delta),
    ], legend=[(L("내용 곡선", "signal curve"), "var(--viz-primary)"), (L("비교 지점", "comparison point"), "var(--viz-accent)")],
    readout=[(L("원 위 크기", "radius squared"), "sin²+cos² = 1"), (L("예시 거리", "example distance"), "Δ = 3"), (L("위상 차이", "phase shift"), "0.35×3 = 1.05 rad")],
    note=NOTE, math=MATH, math_js=MATH_JS, seed="fixed-positional-fixture", w=7.6, h=3.5)
