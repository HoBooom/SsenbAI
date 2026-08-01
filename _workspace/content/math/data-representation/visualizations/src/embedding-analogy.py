#!/usr/bin/env python3
"""Path C: deterministic geometric construction for the embedding analogy."""
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[6]
sys.path.insert(0, str(ROOT / "tools" / "viz"))
from mplsvg import L, P, write2d_mpl  # noqa: E402

OUT = Path(__file__).resolve().parent.parent / "embedding-analogy.html"
V = {
    "king": np.array([0.99, 0.02]),
    "man": np.array([0.02, 0.03]),
    "woman": np.array([0.01, 0.98]),
    "queen": np.array([0.97, 0.95]),
    "apple": np.array([0.10, 0.55]),
}
MID = V["king"] - V["man"]
RESULT = MID + V["woman"]
FULL_SPAN = 1.34
ZOOM_SPAN = FULL_SPAN / 8

assert np.allclose(MID, [0.97, -0.01])
assert np.allclose(RESULT, [0.98, 0.97])
assert np.isclose(np.linalg.norm(RESULT - V["queen"]), 0.022360679775)
assert np.allclose(V["woman"] - V["man"], RESULT - V["king"])


def arrow(ax, start, end, color, *, style="-", width=2.5, zorder=4):
    """Draw one directed displacement in data coordinates."""
    ax.annotate(
        "",
        xy=end,
        xytext=start,
        arrowprops={
            "arrowstyle": "-|>",
            "color": color,
            "lw": width,
            "linestyle": style,
            "mutation_scale": 17,
            "shrinkA": 1,
            "shrinkB": 1,
        },
        zorder=zorder,
    )


def dot(ax, xy, label, color, *, offset=(0.025, 0.025), ring=False):
    """Draw a coordinate point with a short label."""
    if ring:
        ax.scatter(
            [xy[0]],
            [xy[1]],
            s=150,
            facecolor="none",
            edgecolor=color,
            linewidth=2.2,
            zorder=7,
        )
    else:
        ax.scatter([xy[0]], [xy[1]], s=58, color=color, zorder=7)
    if label:
        dx, dy = offset
        ax.text(
            xy[0] + dx,
            xy[1] + dy,
            label,
            color=color,
            fontsize=8.6,
            weight="bold",
            ha="left" if dx >= 0 else "right",
            va="bottom" if dy >= 0 else "top",
            zorder=8,
        )


def stage(ax):
    """Keep the geometric space identical in every state."""
    ax.set_xlim(-0.12, 1.22)
    ax.set_ylim(-0.12, 1.22)
    ax.set_aspect("equal")
    ticks = [0, 0.25, 0.50, 0.75, 1.00]
    ax.set_xticks(ticks)
    ax.set_yticks(ticks)
    ax.grid(color=P.HAIRLINE, linewidth=0.8)
    ax.axhline(0, color=P.MUTED, linewidth=1.15)
    ax.axvline(0, color=P.MUTED, linewidth=1.15)
    for spine in ax.spines.values():
        spine.set_color(P.FAINT)
    ax.tick_params(colors=P.MUTED, labelsize=7)
    ax.scatter([0], [0], s=24, color=P.INK, zorder=6)
    ax.text(-0.025, -0.035, "O", color=P.INK, fontsize=8.5, weight="bold", ha="right", va="top")
    ax.set_xlabel(L("의미 좌표 1", "semantic coordinate 1"), color=P.MUTED, fontsize=9)
    ax.set_ylabel(L("의미 좌표 2", "semantic coordinate 2"), color=P.MUTED, fontsize=9)


def subtract_inset(ax):
    """Show the protected displacement using one eighth of the full coordinate span."""
    center = (V["king"] + MID) / 2
    half = ZOOM_SPAN / 2

    # The dashed square marks the exact region enlarged in the inset.
    xs = [center[0] - half, center[0] + half, center[0] + half, center[0] - half, center[0] - half]
    ys = [center[1] - half, center[1] - half, center[1] + half, center[1] + half, center[1] - half]
    ax.plot(xs, ys, color=P.MUTED, linewidth=1.0, linestyle="--", zorder=3)

    inset = ax.inset_axes([0.07, 0.28, 0.52, 0.48])
    inset.set_xlim(center[0] - half, center[0] + half)
    inset.set_ylim(center[1] - half, center[1] + half)
    inset.set_aspect("equal")
    inset.set_facecolor(P.PAPER)
    inset.set_xticks([])
    inset.set_yticks([])
    inset.grid(color=P.HAIRLINE, linewidth=0.7)
    inset.axhline(0, color=P.FAINT, linewidth=0.8)
    for spine in inset.spines.values():
        spine.set_color(P.MUTED)
        spine.set_linewidth(1.0)

    arrow(inset, V["king"], MID, P.ACCENT, width=3.0, zorder=6)
    inset.scatter([V["king"][0]], [V["king"][1]], s=34, color=P.INK, zorder=7)
    inset.scatter([MID[0]], [MID[1]], s=34, color=P.ACCENT, zorder=7)
    inset.text(
        center[0],
        center[1] + half * 0.80,
        L("국소 확대 · 좌표 범위 1/8", "local zoom · 1/8 coordinate span"),
        color=P.INK,
        fontsize=6.7,
        weight="bold",
        ha="center",
    )
    inset.text(
        V["king"][0] + 0.010,
        V["king"][1] + 0.012,
        L("시작 king", "start king"),
        color=P.INK,
        fontsize=6.5,
        weight="bold",
        ha="left",
        va="bottom",
    )
    inset.text(
        MID[0] - 0.010,
        MID[1] - 0.012,
        L("도착 king−man", "end king−man"),
        color=P.ACCENT,
        fontsize=6.5,
        weight="bold",
        ha="right",
        va="top",
    )
    inset.text(
        center[0] + 0.010,
        center[1] - 0.002,
        "−man  ↙",
        color=P.ACCENT,
        fontsize=7.0,
        weight="bold",
        ha="left",
        va="center",
    )


def draw(ax, state):
    stage(ax)

    if state == "king":
        arrow(ax, np.zeros(2), V["king"], P.PRIMARY, width=3.0)
        dot(ax, V["king"], "king", P.PRIMARY, offset=(-0.025, 0.05))
        ax.text(
            0.52,
            1.10,
            "king = (0.99, 0.02)",
            color=P.PRIMARY,
            fontsize=9,
            weight="bold",
            ha="center",
        )
        ax.text(
            0.47,
            0.40,
            L("O → king = 위치벡터", "O → king = position vector"),
            color=P.PRIMARY,
            fontsize=9,
            weight="bold",
            ha="center",
        )
        return

    # The king position vector remains as the fixed starting point.
    arrow(ax, np.zeros(2), V["king"], P.FAINT, width=1.5)
    dot(ax, V["king"], "", P.INK)

    if state == "subtract":
        arrow(ax, np.zeros(2), V["man"], P.ORANGE, width=2.2)
        dot(ax, V["man"], "man", P.ORANGE, offset=(0.03, 0.035))
        arrow(ax, V["king"], MID, P.ACCENT, width=3.2)
        dot(ax, MID, "", P.ACCENT)
        ax.text(
            0.52,
            1.10,
            "−man = (−0.02, −0.03)",
            color=P.ACCENT,
            fontsize=8.6,
            weight="bold",
            ha="center",
        )
        ax.text(
            0.52,
            1.01,
            "king − man  (0.97, −0.01)",
            color=P.ACCENT,
            fontsize=8.6,
            weight="bold",
            ha="center",
        )
        ax.text(
            0.91,
            0.09,
            "−man",
            color=P.ACCENT,
            fontsize=8.2,
            weight="bold",
            ha="center",
        )
        subtract_inset(ax)
        return

    # The first translated step is now established.
    arrow(ax, V["king"], MID, P.ACCENT, width=2.6)
    dot(ax, MID, "", P.ACCENT)

    if state == "add":
        dot(ax, V["king"], "king", P.INK, offset=(-0.03, 0.045))
        arrow(ax, np.zeros(2), V["woman"], P.ORANGE, width=2.0, style="--")
        dot(ax, V["woman"], "woman", P.ORANGE, offset=(0.03, -0.035))
        arrow(ax, MID, RESULT, P.PRIMARY, width=3.0)
        dot(ax, RESULT, "result", P.PRIMARY, offset=(-0.04, 0.05), ring=True)
        ax.text(
            0.52,
            1.10,
            "result  (0.98, 0.97)",
            color=P.PRIMARY,
            fontsize=9,
            weight="bold",
            ha="center",
        )
        ax.text(
            0.54,
            0.49,
            L("+woman = (+0.01, +0.98)", "+woman = (+0.01, +0.98)"),
            color=P.PRIMARY,
            fontsize=9,
            weight="bold",
            ha="center",
        )
        return

    # Final state: show the exact parallelogram and then reveal queen.
    dot(ax, V["king"], "king", P.INK, offset=(-0.035, 0.045))
    dot(ax, V["man"], "man", P.INK, offset=(0.025, 0.025))
    dot(ax, V["woman"], "woman", P.INK, offset=(0.025, -0.035))
    arrow(ax, V["man"], V["woman"], P.PRIMARY, width=2.7)
    arrow(ax, V["king"], RESULT, P.PRIMARY, width=2.7)
    ax.plot(
        [V["man"][0], V["king"][0]],
        [V["man"][1], V["king"][1]],
        color=P.FAINT,
        linewidth=1.4,
        linestyle="--",
        zorder=2,
    )
    ax.plot(
        [V["woman"][0], RESULT[0]],
        [V["woman"][1], RESULT[1]],
        color=P.FAINT,
        linewidth=1.4,
        linestyle="--",
        zorder=2,
    )
    dot(ax, RESULT, "", P.PRIMARY, ring=True)
    dot(ax, V["queen"], "", P.ACCENT)
    ax.plot(
        [RESULT[0], V["queen"][0]],
        [RESULT[1], V["queen"][1]],
        color=P.ACCENT,
        linewidth=3.0,
        zorder=6,
    )
    ax.text(
        0.51,
        0.55,
        L("같은 변위  Δ = woman − man", "same displacement  Δ = woman − man"),
        color=P.PRIMARY,
        fontsize=9,
        weight="bold",
        ha="center",
    )
    ax.text(
        0.52,
        1.12,
        "result  (0.98, 0.97)",
        color=P.PRIMARY,
        fontsize=8.5,
        weight="bold",
        ha="center",
    )
    ax.text(
        0.52,
        1.04,
        "queen  (0.97, 0.95)",
        color=P.ACCENT,
        fontsize=8.5,
        weight="bold",
        ha="center",
    )
    ax.text(
        0.52,
        0.96,
        L("result와 queen 사이 오차 = 0.022", "result-to-queen error = 0.022"),
        color=P.ACCENT,
        fontsize=8.5,
        weight="bold",
        ha="center",
    )


fixture = {key: [float(x) for x in vector] for key, vector in V.items()}
MATH = {
    "kind": "numeric",
    "fixture": {"vectors": fixture, "full_span": FULL_SPAN, "zoom_span": ZOOM_SPAN},
    "claims": [
        {
            "id": "inset_span_ratio",
            "shown_as": "inset 좌표 범위 = 전체의 1/8",
            "js": "VIZMATH.ratio(zoom_span,full_span)",
            "ref": "zoom_span/full_span",
            "value": 0.125,
            "tol": 1e-9,
            "in_asset": "국소 확대 · 좌표 범위 1/8",
        },
        {
            "id": "mid_x",
            "shown_as": "king − man x = 0.97",
            "js": "VIZMATH.subtract(vectors.king,vectors.man)[0]",
            "ref": "vectors['king'][0]-vectors['man'][0]",
            "value": 0.97,
            "tol": 1e-9,
            "in_asset": "king − man  (0.97, −0.01)",
        },
        {
            "id": "mid_y",
            "shown_as": "king − man y = −0.01",
            "js": "VIZMATH.subtract(vectors.king,vectors.man)[1]",
            "ref": "vectors['king'][1]-vectors['man'][1]",
            "value": -0.01,
            "tol": 1e-9,
            "in_asset": "king − man  (0.97, −0.01)",
        },
        {
            "id": "result_x",
            "shown_as": "result x = 0.98",
            "js": "VIZMATH.result(vectors)[0]",
            "ref": "vectors['king'][0]-vectors['man'][0]+vectors['woman'][0]",
            "value": 0.98,
            "tol": 1e-9,
            "in_asset": "result  (0.98, 0.97)",
        },
        {
            "id": "result_y",
            "shown_as": "result y = 0.97",
            "js": "VIZMATH.result(vectors)[1]",
            "ref": "vectors['king'][1]-vectors['man'][1]+vectors['woman'][1]",
            "value": 0.97,
            "tol": 1e-9,
            "in_asset": "result  (0.98, 0.97)",
        },
        {
            "id": "queen_distance",
            "shown_as": "result와 queen 사이 오차 = 0.022",
            "js": "VIZMATH.dist(VIZMATH.result(vectors),vectors.queen)",
            "ref": "sqrt((vectors['king'][0]-vectors['man'][0]+vectors['woman'][0]-vectors['queen'][0])**2+(vectors['king'][1]-vectors['man'][1]+vectors['woman'][1]-vectors['queen'][1])**2)",
            "value": 0.0223606798,
            "tol": 0.000001,
            "in_asset": "result와 queen 사이 오차 = 0.022",
        },
        {
            "id": "shared_displacement_y",
            "shown_as": "woman − man과 result − king의 y 변위가 같음",
            "js": "VIZMATH.subtract(vectors.woman,vectors.man)[1]",
            "ref": "(vectors['king'][1]-vectors['man'][1]+vectors['woman'][1])-vectors['king'][1]",
            "value": 0.95,
            "tol": 1e-9,
            "in_asset": "같은 변위",
        },
    ],
}
JS = """var VIZMATH=(function(){function subtract(a,b){return[a[0]-b[0],a[1]-b[1]]}function result(v){var m=subtract(v.king,v.man);return[m[0]+v.woman[0],m[1]+v.woman[1]]}function dist(a,b){return Math.hypot(a[0]-b[0],a[1]-b[1])}function ratio(a,b){return a/b}return{subtract:subtract,result:result,dist:dist,ratio:ratio}})();"""

write2d_mpl(
    str(OUT),
    title="임베딩 벡터 유추",
    purpose="king 위치벡터에서 man을 빼고 woman을 더하는 기하적 이동을 단계별로 검산",
    kicker=L("벡터 산술을 좌표 위의 이동으로 읽습니다", "READ VECTOR ARITHMETIC AS MOVEMENT"),
    h1=L("king − man + woman은 왜 queen을 가리킬까요?", "Why does king − man + woman point to queen?"),
    states=[
        (
            "king",
            L("① king 위치벡터", "1. king position vector"),
            L("원점에서 king 좌표까지 향하는 위치벡터", "Position vector from the origin to king"),
            draw,
        ),
        (
            "subtract",
            L("② −man 이동", "2. subtract man"),
            L("king 끝점에서 음의 man 벡터만큼 이동해 중간점에 도달", "Translate negative man from king to the intermediate point"),
            draw,
        ),
        (
            "add",
            L("③ +woman 이동", "3. add woman"),
            L("중간점에서 woman 벡터만큼 이동해 결과에 도달", "Translate woman from the intermediate point to the result"),
            draw,
        ),
        (
            "queen",
            L("④ queen 확인", "4. check queen"),
            L("평행사변형의 결과가 queen에서 거리 0.022에 놓임", "The parallelogram result lands 0.022 from queen"),
            draw,
        ),
    ],
    math=MATH,
    math_js=JS,
    w=6.8,
    h=4.8,
)
OUT.write_text(
    OUT.read_text(encoding="utf-8").replace('<html lang="en">', '<html lang="ko">', 1),
    encoding="utf-8",
)
