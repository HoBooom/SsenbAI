"""overfitting-curves-states — 모델 복잡도(다항식 차수)에 따른 훈련/검증 손실 곡선.

v2(matplotlib → frames/*.webp) → v3.1 생성 경로 C(matplotlib → 토큰화 SVG → 자체완결 HTML).
학습곡선은 축·눈금·라벨 레이아웃이 본질이므로 손좌표 SVG가 아니라 mplsvg로 그린다
(visualization-standard §2 경로 C). v2 프레임 렌더러는
overfitting-curves-states.v2-frames.py.bak 으로 보존(DESIGN v3.1 §9).

데이터·상태 구성은 v2를 그대로 보존한다.
  · 참 함수 sin(1.6x) + N(0, 0.30) 잡음, 훈련 18점 / 검증 18점, 고정 시드 rng(4)
  · 차수 1~9 다항식 실적합 → 차수별 train/val MSE (검증 최소 = 차수 6)
  · 상태 3개: curves(두 곡선) / sweet-spot(검증 최소점) / overfit(벌어지는 gap)

v2 대비 표현상 변경 두 가지(둘 다 데이터 불변):
  1) y축 로그 눈금 — 차수 9의 검증 손실 1.85가 선형 축에서는 나머지 구간(0.02~0.7)을
     바닥에 뭉개 U자 저점을 읽을 수 없다. 로그 눈금에서 단조 감소·U자·gap이 모두 보인다.
  2) 색 — v2의 train=회색/val=파랑을 DESIGN v3.1 §2 의미색으로 교체(train=primary).
     검증 곡선은 train과 대등한 대비 계열이므로 orange(대비 범주)를 쓴다. yellow는
     tokens.css에서 '보조'로 정의돼 주 계열 선에 부적합하다.

    tools/viz/.venv/bin/python _workspace/content/math/generalization-high-dim/visualizations/src/overfitting-curves-states.py
    python3 tools/viz/mathcheck.py _workspace/content/math/generalization-high-dim/visualizations/overfitting-curves-states.html
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "..", "..", "..", "..", "..", "tools", "viz"))
from mplsvg import P, write2d_mpl                                    # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "overfitting-curves-states.html")

DEGREES = list(range(1, 10))
SEED = 4


def fit_curves():
    """v2와 동일한 실적합 — 차수별 train/val MSE(고정 시드)."""
    rng = np.random.default_rng(SEED)
    true_fn = lambda x: np.sin(1.6 * x)                              # noqa: E731
    x_train = np.sort(rng.uniform(-3.0, 3.0, size=18))
    x_val = np.sort(rng.uniform(-3.0, 3.0, size=18))
    y_train = true_fn(x_train) + rng.normal(0, 0.30, size=x_train.size)
    y_val = true_fn(x_val) + rng.normal(0, 0.30, size=x_val.size)

    tr, va = [], []
    for d in DEGREES:
        p = np.poly1d(np.polyfit(x_train, y_train, d))
        tr.append(round(float(np.mean((p(x_train) - y_train) ** 2)), 4))
        va.append(round(float(np.mean((p(x_val) - y_val) ** 2)), 4))
    return tr, va


TRAIN, VAL = fit_curves()                # 화면·fixture·claims가 모두 이 반올림 값을 쓴다
BEST = DEGREES[VAL.index(min(VAL))]      # 검증 손실이 최소가 되는 차수
BEST_VAL = min(VAL)
D_HI = DEGREES[-1]
GAP_HI = VAL[-1] - TRAIN[-1]

YLIM = (0.014, 3.2)
XLIM = (0.5, 9.5)
YTICKS = [0.02, 0.05, 0.1, 0.2, 0.5, 1.0, 2.0]


def _frame(ax):
    """무대는 물러나고 데이터가 앞으로(DESIGN §3-3). 모든 상태가 동일한 limits."""
    ax.set_xscale("linear")
    ax.set_yscale("log")
    ax.set_xlim(*XLIM)
    ax.set_ylim(*YLIM)
    ax.set_xticks(DEGREES)
    ax.set_yticks(YTICKS)
    ax.set_yticklabels([f"{t:g}" for t in YTICKS])
    ax.minorticks_off()
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color(P.FAINT)
        ax.spines[side].set_linewidth(1.2)
    ax.tick_params(colors=P.MUTED, labelsize=9.5, length=3, width=1.1)
    ax.grid(axis="y", color=P.HAIRLINE, linewidth=1, zorder=0)
    ax.set_axisbelow(True)
    ax.set_xlabel("model complexity (polynomial degree)", fontsize=10, color=P.MUTED)
    ax.set_ylabel("loss (MSE, log scale)", fontsize=10, color=P.MUTED)


def _curves(ax):
    ax.plot(DEGREES, TRAIN, color=P.PRIMARY, linewidth=2.4, marker="o",
            markersize=5.2, zorder=4)
    ax.plot(DEGREES, VAL, color=P.ORANGE, linewidth=2.4, marker="o",
            markersize=5.2, zorder=4)
    # 직접 라벨링 — 위치는 세 상태에서 동일(레이아웃 점프 방지)
    ax.text(1.30, 1.05, "validation", fontsize=10.5, fontweight="bold",
            color=P.ORANGE, va="center", zorder=6)
    ax.text(1.30, 0.145, "train", fontsize=10.5, fontweight="bold",
            color=P.PRIMARY, va="center", zorder=6)


def draw_curves(ax, state):
    _frame(ax)
    _curves(ax)


def draw_sweet_spot(ax, state):
    _frame(ax)
    ax.axvspan(XLIM[0], BEST, color=P.PRIMARY_SOFT, zorder=0)
    ax.axvline(BEST, color=P.FAINT, linewidth=1.4, linestyle=(0, (5, 4)), zorder=1)
    _curves(ax)
    ax.plot([BEST], [BEST_VAL], linestyle="none", color=P.ACCENT, marker="o",
            markersize=13, markerfacecolor="none", markeredgecolor=P.ACCENT,
            markeredgewidth=2.4, zorder=7)
    ax.annotate(f"sweet spot\ndegree {BEST}, val loss = {BEST_VAL:.3f}",
                xy=(BEST, BEST_VAL), xytext=(2.55, 2.95),
                fontsize=10.5, fontweight="bold", color=P.ACCENT, va="top",
                arrowprops=dict(arrowstyle="-|>", color=P.ACCENT, lw=1.8,
                                shrinkA=6, shrinkB=10))


def draw_overfit(ax, state):
    _frame(ax)
    ax.axvspan(BEST, XLIM[1], color=P.ACCENT_SOFT, zorder=0)
    ax.axvline(BEST, color=P.FAINT, linewidth=1.4, linestyle=(0, (5, 4)), zorder=1)
    _curves(ax)
    # train은 계속 내려가는데 val은 되올라간다 — 그 벌어짐을 세로 화살표 하나로.
    ax.annotate("", xy=(D_HI, VAL[-1]), xytext=(D_HI, TRAIN[-1]),
                arrowprops=dict(arrowstyle="<|-|>", color=P.ACCENT, lw=1.8,
                                shrinkA=3, shrinkB=3), zorder=7)
    ax.text(D_HI - 0.16, 0.062, f"gap = {GAP_HI:.2f}", ha="right", va="center",
            fontsize=10.5, fontweight="bold", color=P.ACCENT, zorder=7)
    ax.annotate("validation turns back up", xy=(8.75, 1.085), xytext=(4.55, 1.05),
                fontsize=10.5, fontweight="bold", color=P.ACCENT, va="center",
                arrowprops=dict(arrowstyle="-|>", color=P.ACCENT, lw=1.8,
                                shrinkA=8, shrinkB=6))


MATH_JS = """
var VIZMATH=(function(){
  function bestDegree(degrees,val){
    var b=0; for(var i=1;i<val.length;i++){ if(val[i]<val[b]) b=i; } return degrees[b];
  }
  function bestVal(val){
    var m=val[0]; for(var i=1;i<val.length;i++){ if(val[i]<m) m=val[i]; } return m;
  }
  function gapAt(degrees,train,val,d){
    var i=degrees.indexOf(d); return val[i]-train[i];
  }
  return {bestDegree:bestDegree,bestVal:bestVal,gapAt:gapAt};
})();
"""

MATH = {
    "kind": "numeric",
    "fixture": {"degrees": DEGREES, "train": TRAIN, "val": VAL},
    "claims": [
        # ref 는 JS 전사가 아니라 정의로부터 재유도: "검증 손실을 최소로 만드는 차수"를
        # (val, degree) 오름차순 정렬의 첫 항으로 독립적으로 구한다.
        {"id": "best-degree", "shown_as": "degree marked as the sweet spot",
         "js": "VIZMATH.bestDegree(degrees, val)",
         "ref": "sorted(zip(val, degrees))[0][1]",
         "value": BEST, "tol": 1e-9, "in_asset": f"degree {BEST}"},
        {"id": "best-val", "shown_as": "validation loss at the sweet spot",
         "js": "VIZMATH.bestVal(val)",
         "ref": "sorted(val)[0]",
         "value": BEST_VAL, "tol": 5e-5, "in_asset": f"{BEST_VAL:.3f}"},
        # gap 의 정의는 같은 차수에서의 (검증 손실 - 훈련 손실). 인덱싱이 아니라
        # 두 수열을 짝지어 차를 만든 뒤 마지막(최고 차수) 항을 취해 재유도한다.
        {"id": "gap-highest-degree",
         "shown_as": "generalization gap at the highest degree",
         "js": "VIZMATH.gapAt(degrees, train, val, 9)",
         "ref": "[v - t for v, t in zip(val, train)][-1]",
         "value": GAP_HI, "tol": 5e-5, "in_asset": f"{GAP_HI:.2f}"},
    ],
}

NOTE = ('<math display="inline"><mrow><mi>gap</mi><mo>=</mo>'
        '<msub><mi>L</mi><mi>val</mi></msub><mo>&#8722;</mo>'
        '<msub><mi>L</mi><mi>train</mi></msub></mrow></math> &#8212; train loss falls '
        'monotonically with complexity, so it alone never tells you when to stop. '
        'The validation curve is U-shaped: the degree at its bottom is the model you keep, '
        'and everything to the right buys a lower train loss with a wider gap.')

write2d_mpl(
    OUT,
    title="Train and validation loss versus model complexity",
    purpose="train loss falls forever while validation loss is U-shaped; the bottom of that "
            "U is the model to keep, and past it the gap is overfitting",
    kicker="overfitting and generalization",
    h1="Train loss keeps falling - validation loss turns back up",
    states=[
        ("curves", "both curves",
         "Two loss curves against polynomial degree 1 to 9 on a log loss axis. Train loss "
         "falls from 0.346 to 0.024 without ever rising. Validation loss falls from 0.691 "
         "to 0.147 at degree 6, then rises again to 1.853 at degree 9.", draw_curves),
        ("sweet-spot", "sweet spot",
         "Degrees 1 to 6 are shaded and the validation minimum at degree 6, loss 0.147, is "
         "ringed: the last point where both train and validation loss are low.",
         draw_sweet_spot),
        ("overfit", "overfitting",
         "Degrees 6 to 9 are shaded. A double arrow at degree 9 spans train loss 0.024 up to "
         "validation loss 1.853, a gap of 1.83, while the validation curve visibly turns "
         "back up.", draw_overfit),
    ],
    readout=[("best degree", f"{BEST}"),
             ("lowest val loss", f"{BEST_VAL:.3f}"),
             (f"gap at degree {D_HI}", f"{GAP_HI:.2f}")],
    note=NOTE,
    math=MATH, math_js=MATH_JS, seed=f"numpy default_rng({SEED})",
    w=7.0, h=3.5,
)
