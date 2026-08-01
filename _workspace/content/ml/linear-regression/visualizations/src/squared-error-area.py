"""squared-error-area — 잔차가 제곱 넓이가 되고, 그 평균이 MSE가 되는 장면.

v2(matplotlib → frames/*.webp) → v3 생성 경로(matplotlib → 토큰화 SVG → 자체완결 HTML).
그리기는 matplotlib이 하고(축·눈금·막대 레이아웃 품질), 내보내기는 mplsvg가 v3 규격으로 한다.
v2 프레임 렌더러는 squared-error-area.v2-frames.py.bak 으로 보존(DESIGN v3 §9).

    tools/viz/.venv/bin/python _workspace/content/ml/linear-regression/visualizations/src/squared-error-area.py
    python3 tools/viz/mathcheck.py _workspace/content/ml/linear-regression/visualizations/squared-error-area.html
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "..", "..", "..", "..", "..", "tools", "viz"))
from mplsvg import P, write2d_mpl, L                                 # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "squared-error-area.html")

# fixture — 검증용 다섯 행의 잔차(truth - prediction) — 같은 챕터의
# residual-diagnostic-dashboard(y - fitted)·straight-line-misses-curve(y - predict)와 같은 방향
RES = [7.986, -3.457, -4.700, 3.299, 6.801]
SQ = [r * r for r in RES]
SSE = sum(SQ)
MSE = SSE / len(RES)
RMSE = MSE ** 0.5
XS = list(range(len(RES)))
LBL = [L("%d번" % (i + 1), "obs %d" % (i + 1)) for i in XS]


def _col(r):
    return P.PRIMARY if r >= 0 else P.ORANGE


def _soft(r):
    return P.PRIMARY_SOFT if r >= 0 else P.ORANGE_SOFT


def _frame(ax):
    """무대는 물러나고 데이터가 앞으로(§3-3) — 축은 두 변만, 격자는 hairline."""
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color(P.FAINT)
        ax.spines[side].set_linewidth(1.2)
    ax.tick_params(colors=P.MUTED, labelsize=9.5, length=3, width=1.1)
    ax.grid(axis="y", color=P.HAIRLINE, linewidth=1, zorder=0)
    ax.set_axisbelow(True)


def draw_residual(ax, state):
    ax.bar(XS, RES, width=.52, color=[_soft(r) for r in RES],
           edgecolor=[_col(r) for r in RES], linewidth=2, zorder=3)
    ax.axhline(0, color=P.INK, linewidth=1.6, zorder=4)
    for x, r in zip(XS, RES):
        ax.annotate(f"{r:+.2f}", (x, r), textcoords="offset points",
                    xytext=(0, 6 if r >= 0 else -14), ha="center",
                    fontsize=10.5, fontweight="bold", color=_col(r))
    ax.set_xticks(XS)
    ax.set_xticklabels(LBL)
    ax.set_ylabel(L("잔차 = 실제 - 예측", "residual = truth - prediction"), fontsize=10, color=P.MUTED)
    ax.set_ylim(-8.6, 10.4)
    _frame(ax)


def draw_square(ax, state):
    ax.bar(XS, SQ, width=.52, color=[_soft(r) for r in RES],
           edgecolor=[_col(r) for r in RES], linewidth=2, zorder=3)
    for x, r, s in zip(XS, RES, SQ):
        ax.annotate(f"{s:.2f}", (x, s), textcoords="offset points", xytext=(0, 6),
                    ha="center", fontsize=10.5, fontweight="bold", color=_col(r))
        ax.annotate(f"({r:+.2f})²", (x, 0), textcoords="offset points", xytext=(0, -20),
                    ha="center", fontsize=9, color=P.MUTED)
    ax.set_xticks(XS)
    ax.set_xticklabels([])
    ax.set_ylabel(L("제곱 오차", "squared error"), fontsize=10, color=P.MUTED)
    ax.set_ylim(0, 76)
    ax.annotate(L("부호는 사라지고 크기만 남습니다", "sign is gone - only magnitude is left"),
                (2, 68), ha="center",
                fontsize=10, color=P.MUTED, style="italic")
    _frame(ax)


def draw_mean(ax, state):
    ax.bar(XS, SQ, width=.52, color=[_soft(r) for r in RES],
           edgecolor=[_col(r) for r in RES], linewidth=2, zorder=3)
    ax.axhline(MSE, color=P.ACCENT, linewidth=2.6, linestyle=(0, (6, 4)), zorder=5)
    # 라벨은 막대가 낮은 obs2~obs3 구간 위 빈 공간에 둔다(막대와 겹치지 않게)
    ax.annotate(f"MSE = {MSE:.2f}", (1.5, MSE), textcoords="offset points",
                xytext=(0, 8), ha="center", fontsize=11.5, fontweight="bold", color=P.ACCENT)
    for x, r, s in zip(XS, RES, SQ):
        ax.annotate(f"{s:.2f}", (x, s), textcoords="offset points", xytext=(0, 6),
                    ha="center", fontsize=10.5, fontweight="bold", color=_col(r))
    ax.set_xticks(XS)
    ax.set_xticklabels(LBL)
    ax.set_ylabel(L("제곱 오차", "squared error"), fontsize=10, color=P.MUTED)
    ax.set_ylim(0, 76)
    ax.annotate(L("두 행이 평균보다 훨씬 위에 있고, 그 둘이 평균을 끌어올립니다",
                  "two rows sit far above the mean - they drive it"),
                (2, 68), ha="center", fontsize=10, color=P.MUTED, style="italic")
    _frame(ax)


MATH_JS = """
var VIZMATH=(function(){
  function sq(res){var o=[];for(var i=0;i<res.length;i++)o.push(res[i]*res[i]);return o;}
  function sse(res){var s=0,q=sq(res);for(var i=0;i<q.length;i++)s+=q[i];return s;}
  function mse(res){return sse(res)/res.length;}
  return {sq:sq,sse:sse,mse:mse};
})();
"""

MATH = {
    "kind": "numeric",
    "fixture": {"res": RES},
    "claims": [
        {"id": "square-0", "shown_as": "squared error of obs 1",
         "js": "VIZMATH.sq(res)[0]", "ref": "res[0]**2",
         "value": round(SQ[0], 2), "tol": 5e-3, "in_asset": f"{SQ[0]:.2f}"},
        {"id": "sse", "shown_as": "sum of the five squared errors",
         "js": "VIZMATH.sse(res)", "ref": "sum([r**2 for r in res])",
         "value": round(SSE, 2), "tol": 5e-3, "in_asset": f"{SSE:.2f}"},
        {"id": "mse", "shown_as": "mean squared error on the dashed line",
         "js": "VIZMATH.mse(res)", "ref": "sum([r**2 for r in res]) / len(res)",
         "value": round(MSE, 2), "tol": 5e-3, "in_asset": f"{MSE:.2f}"},
        {"id": "rmse", "shown_as": "root mean squared error",
         "js": "Math.sqrt(VIZMATH.mse(res))", "ref": "sqrt(sum([r**2 for r in res]) / len(res))",
         "value": round(RMSE, 2), "tol": 5e-3, "in_asset": f"{RMSE:.2f}"},
    ],
}

_MATHML = ('<math display="inline"><mrow><mi>MSE</mi><mo>=</mo><mfrac><mn>1</mn><mi>n</mi></mfrac>'
           '<munderover><mo>&#8721;</mo><mrow><mi>i</mi><mo>=</mo><mn>1</mn></mrow><mi>n</mi>'
           '</munderover><msup><mrow><mo>(</mo><msub><mi>r</mi><mi>i</mi></msub><mo>)</mo></mrow>'
           '<mn>2</mn></msup></mrow></math>')
NOTE = _MATHML + L(
    ' &#8212; 제곱은 부호를 지우고 크기에 상을 줍니다: 잔차가 두 배가 되면 기여는 네 배가 되므로 '
    'MSE는 가장 나쁜 행 쪽으로 끌려갑니다. RMSE는 제곱근을 취해 원래 단위로 돌아옵니다.',
    ' &#8212; squaring drops the sign and rewards magnitude: '
    'doubling a residual quadruples its contribution, so MSE is pulled toward the worst rows. '
    'RMSE takes the square root to return to the original units.')

write2d_mpl(
    OUT,
    title=L("잔차가 제곱 오차가 되는 장면", "Residuals becoming squared error"),
    purpose="a residual is signed, its square is an area, and MSE is the mean of those areas",
    kicker=L("MSE와 최소제곱", "mse and least squares"),
    h1=L("잔차를 제곱하면 넓이가 되고, MSE는 그 넓이들의 평균입니다",
         "A residual, squared, is an area - and MSE is their mean"),
    states=[
        ("residual", L("잔차 막대", "residual bars"),
         L("부호가 있는 잔차 다섯 개를 0 위아래 막대로 그렸습니다: +7.99, -3.46, -4.70, +3.30, +6.80.",
           "Five signed residuals as bars above and below zero: plus 7.99, minus 3.46, "
           "minus 4.70, plus 3.30, plus 6.80."), draw_residual),
        ("square", L("제곱", "squared"),
         L("각 잔차를 제곱한 값: 63.78, 11.95, 22.09, 10.88, 46.25. 부호는 사라지고 큰 잔차가 지배합니다.",
           "Each residual squared: 63.78, 11.95, 22.09, 10.88, 46.25. The sign is gone and "
           "the largest residuals dominate."), draw_square),
        ("mean", L("평균 = MSE", "mean = MSE"),
         L("30.99 위치의 점선이 다섯 제곱 오차의 평균, 즉 MSE입니다. 두 행이 그보다 훨씬 위에 있습니다.",
           "A dashed coral line at 30.99 marks the mean of the five squared errors, the MSE. "
           "Two rows sit far above it."), draw_mean),
    ],
    legend=[(L("양의 잔차", "positive residual"), "var(--viz-primary-soft)"),
            (L("음의 잔차", "negative residual"), "var(--viz-orange-soft)"),
            (L("MSE = 제곱의 평균", "MSE = mean square"), "var(--viz-accent)")],
    readout=[(L("제곱합", "sum of squares"), f"{SSE:.2f}"), ("MSE", f"{MSE:.2f}"),
             ("RMSE = √MSE", f"{RMSE:.2f}")],
    note=NOTE,
    math=MATH, math_js=MATH_JS, w=7.0, h=3.3,
)
