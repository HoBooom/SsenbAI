#!/usr/bin/env python3
"""8.4 residual stability comparison — DESIGN v3.1 Route C (mplsvg)."""

from pathlib import Path
import math
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[5]
sys.path.insert(0, str(ROOT / "tools" / "viz"))
from fonts import L  # noqa: E402
from mplsvg import P, write2d_mpl  # noqa: E402


OUT = HERE.parent / "residual-stability-states.html"
D = 16
N_LAYERS = 40
N_PATHS = 5
SEED = 7


def layer_norm(x: np.ndarray) -> np.ndarray:
    """Population feature normalization for one vector; fixture never has zero variance."""
    return (x - x.mean()) / x.std()


def run_paths(combined: bool) -> np.ndarray:
    rng = np.random.default_rng(SEED)
    sigma = 1.06 / np.sqrt(D)
    norms = np.zeros((N_PATHS, N_LAYERS + 1))
    for p in range(N_PATHS):
        h = rng.standard_normal(D)
        h = h / np.linalg.norm(h) * np.sqrt(D)
        norms[p, 0] = np.linalg.norm(h)
        for layer in range(1, N_LAYERS + 1):
            W = rng.standard_normal((D, D)) * sigma
            f = W @ h
            h = layer_norm(h + f) if combined else f
            norms[p, layer] = np.linalg.norm(h)
    return norms


WITHOUT = run_paths(False)
COMBINED = run_paths(True)


def draw_for(values: np.ndarray):
    def draw(ax, state):
        xs = np.arange(N_LAYERS + 1)
        ax.set_yscale("log")
        ax.set_xlim(0, N_LAYERS)
        ax.set_ylim(1e-2, 1e4)
        ax.set_xlabel(L("층 번호", "layer index"), color=P.INK, fontsize=10.5)
        ax.set_ylabel(L("활성화 norm (로그 축)", "activation norm (log scale)"), color=P.INK, fontsize=10.5)
        ax.axhline(np.sqrt(D), color=P.ORANGE, linewidth=1.8, linestyle="--")
        ax.text(26.5, 5.4, L("시작 norm = 4.00", "start norm = 4.00"), color=P.ORANGE,
                fontsize=9.3, fontweight="bold")
        for path in values:
            ax.plot(xs, path, color=P.PRIMARY, linewidth=1.6, alpha=.68,
                    marker="o", markersize=2.4)
        ax.grid(True, which="both", axis="y", color=P.HAIRLINE, linewidth=.7)
        for spine in ("top", "right"):
            ax.spines[spine].set_visible(False)
        for spine in ("left", "bottom"):
            ax.spines[spine].set_color(P.MUTED)
        ax.tick_params(colors=P.MUTED, labelsize=8.8)
    return draw


without_final = WITHOUT[:, -1].tolist()
combined_final = COMBINED[:, -1].tolist()
without_range = max(without_final) - min(without_final)
combined_range = max(combined_final) - min(combined_final)

MATH_JS = """var VIZMATH=(function(){
  function mean(a){return a.reduce(function(s,v){return s+v;},0)/a.length;}
  function spread(a){return Math.max.apply(null,a)-Math.min.apply(null,a);}
  function startNorm(d){return Math.sqrt(d);}
  return{mean:mean,spread:spread,startNorm:startNorm};})();"""

MATH = {
    "kind": "numeric",
    "fixture": {"d": D, "without_final": without_final, "combined_final": combined_final},
    "claims": [
        {"id": "start-norm", "shown_as": "all paths start at square root of hidden dimension",
         "js": "VIZMATH.startNorm(d)", "ref": "sqrt(d)", "value": 4, "tol": 1e-9,
         "in_asset": "시작 norm = 4.00"},
        {"id": "without-final-range", "shown_as": "range across five no-residual paths at layer 40",
         "js": "VIZMATH.spread(without_final)", "ref": "max(without_final)-min(without_final)",
         "value": without_range, "tol": 1e-9, "in_asset": f"{min(without_final):.3g}~{max(without_final):.3g}"},
        {"id": "combined-final-mean", "shown_as": "combined condition normalizes each final vector to square root d",
         "js": "VIZMATH.mean(combined_final)", "ref": "sqrt(d)", "value": math.sqrt(D),
         "tol": 1e-9, "in_asset": f"{np.mean(combined_final):.2f}"},
        {"id": "combined-final-range", "shown_as": "range across combined paths at layer 40",
         "js": "VIZMATH.spread(combined_final)", "ref": "max(combined_final)-min(combined_final)",
         "value": combined_range, "tol": 1e-9, "in_asset": f"{min(combined_final):.2f}~{max(combined_final):.2f}"},
    ],
}

write2d_mpl(
    str(OUT),
    title=L("residual 없음 vs residual + layer norm", "No residual vs residual plus layer norm"),
    purpose="같은 고정 선형 stack에서 결합 조건의 활성화 norm 거동을 비교하되 residual 단독 인과로 오해하지 않게 함",
    kicker=L("8.4 · 결합 조건 비교", "8.4 combined-condition comparison"),
    h1=L("이 그림은 residual 단독이 아니라 residual + layer norm 결합을 비교합니다",
         "This compares a residual plus layer-normalization combination, not residual alone"),
    states=[
        ("without-residual", "① residual 없음",
         L("residual 없이 40층을 지난 다섯 활성화 norm 경로", "five activation-norm paths without residual over 40 layers"),
         draw_for(WITHOUT)),
        ("combined", "② residual + layer norm",
         L("residual과 layer norm을 함께 적용한 40층 다섯 활성화 norm 경로", "five activation-norm paths with residual and layer norm over 40 layers"),
         draw_for(COMBINED)),
    ],
    readout=[
        (L("조건", "condition"), L("결합 비교", "combined comparison")),
        (L("residual 없음 40층", "no residual at layer 40"), f"{min(without_final):.3g}~{max(without_final):.3g}"),
        (L("residual + LN 40층", "residual + LN at layer 40"), f"{min(combined_final):.2f}~{max(combined_final):.2f}"),
        (L("경로·차원", "paths and dim"), f"{N_PATHS} · {D}"),
    ],
    note=L("고정 seed의 설명용 선형 fixture입니다. 결합 조건의 결과를 residual 하나의 효과로 분리해 해석할 수 없습니다.",
           "This is a fixed-seed illustrative linear fixture; the combined result cannot isolate residual alone."),
    math=MATH,
    math_js=MATH_JS,
    seed=str(SEED),
    w=7.2,
    h=4.0,
)
