"""regression-error-numberline — 회귀의 오차는 숫자선 위의 거리이고 단위(GBP)를 갖는다.
그리고 그 거리들을 하나로 합치는 방법이 바뀌면 '누구의 오차가 이 요약을 지배하는가'가 바뀐다.

v3.1 이관(2026-07-29): frames(webp 2상태) → 경로 C(tools/viz/mplsvg.py).
  숫자선·눈금·막대가 본질인 수치 플롯이므로 경로 C. 손좌표 SVG로 그리면 반려 대상이다.

데이터 보존(§9): 구 자산의 다섯 쌍 (실제, 예측) 을 그대로 쓴다 —
  (40,30) (80,92) (120,112) (60,70) (150,90) → 오차 10 · 12 · 8 · 10 · 60 GBP.
  MAE = 20 GBP, RMSE = sqrt(4008/5) = 28.31 GBP. 교육용 합성 값이다. Seed: n/a — 난수 없음.

표현을 다시 본 것(§9 "다시 본다"):
  ① 구 자산은 오차를 '면적 = e²' 인 정사각형으로 그렸다. 정사각형은 x·y 축척이 같아야 하는데
     x 는 GBP 숫자선이고 y 는 고객 레인이라 두 축의 단위가 달랐다 — 면적 비교가 성립하지 않았다.
     아래 패널을 **기여 비중(%)** 막대로 바꿨다. 두 상태의 y 축이 0~100% 로 같아 눈금 라벨 폭이
     변하지 않고(= 상태 간 viewBox 동일), 학습 포인트인 '한 건이 요약을 얼마나 지배하는가' 가
     60% → 89.8% 라는 숫자로 직접 읽힌다.
  ② 위 패널(숫자선·거리)은 두 상태에서 완전히 동일하게 두었다. 거리는 그대로인데 합치는 방법만
     달라진다는 것이 이 자료의 논지이기 때문이다.
  ③ 색: 정답 = green(확정된 값), 예측 = ink(모델이 낸 답), 오차 = accent(얻지 못한 양).
     같은 레슨 3절의 색 문법(green=확정, ink=모델이 낸 답, accent=여기서 얻지 못한 것)의 연장이다.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "..", "..", "..", "..", "..", "tools", "viz"))
from mplsvg import P, write2d_mpl, L  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "regression-error-numberline.html")

# (고객, 실제, 예측) — 향후 30일 순매출 GBP. 교육용 합성.
PAIRS = [
    ("C201", 40, 30),
    ("C202", 80, 92),
    ("C203", 120, 112),
    ("C204", 60, 70),
    ("C205", 150, 90),
]
ERRS = [abs(a - p) for _, a, p in PAIRS]
SUM_ABS = sum(ERRS)
SUM_SQ = sum(e * e for e in ERRS)
MAE = SUM_ABS / len(ERRS)
RMSE = (SUM_SQ / len(ERRS)) ** 0.5

# 본문·readout 이 주장하는 수치를 소스에서 고정한다(1절 선례).
assert ERRS == [10, 12, 8, 10, 60], ERRS
assert SUM_ABS == 100 and SUM_SQ == 4008, (SUM_ABS, SUM_SQ)
assert MAE == 20.0, MAE
assert abs(RMSE - 28.3125) < 1e-3, RMSE
assert abs(ERRS[4] / SUM_ABS - 0.60) < 1e-9
assert abs(ERRS[4] ** 2 / SUM_SQ - 0.898203592814371) < 1e-12

XMIN, XMAX = 0, 200


def draw(ax, state):
    fig = ax.figure
    # 위 패널 = 숫자선(거리). 두 상태에서 동일하다.
    ax.set_position([0.085, 0.50, 0.885, 0.44])
    ax.set_xlim(XMIN, XMAX)
    ax.set_ylim(0.35, 5.75)
    ax.set_facecolor("none")
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_color(P.INK)
    ax.spines["bottom"].set_linewidth(1.3)
    ax.set_xticks([0, 50, 100, 150, 200])
    ax.set_xticklabels([str(v) for v in (0, 50, 100, 150, 200)],
                       fontsize=9, color=P.MUTED)
    ax.tick_params(axis="x", colors=P.MUTED, length=4, width=1.0)
    ax.set_yticks([])
    ax.set_xlabel(L("향후 30일 순매출 (GBP)", "net spend over the next 30 days (GBP)"),
                  fontsize=9.5, color=P.MUTED, labelpad=3)

    for i, (cid, actual, pred) in enumerate(PAIRS):
        y = len(PAIRS) - i          # C201 이 맨 위
        ax.plot([XMIN, XMAX], [y, y], color=P.HAIRLINE, linewidth=1.0, zorder=1)
        ax.text(XMIN - 4, y, cid, fontsize=9.5, fontweight="bold", color=P.INK,
                ha="right", va="center")
        ax.plot([actual, pred], [y, y], color=P.ACCENT, linewidth=3.0,
                solid_capstyle="butt", zorder=2)
        ax.plot([actual], [y], marker="o", markersize=7, color=P.GREEN,
                markeredgecolor=P.PAPER, markeredgewidth=1.4, zorder=3)
        ax.plot([pred], [y], marker="o", markersize=7, color=P.INK,
                markeredgecolor=P.PAPER, markeredgewidth=1.4, zorder=3)
        ax.text(max(actual, pred) + 5, y, "%d GBP" % ERRS[i], fontsize=9,
                fontweight="bold", color=P.ACCENT, ha="left", va="center")

    # 아래 패널 = 이 오차가 요약값에서 차지하는 비중(%). 상태에 따라 합치는 방법이 바뀐다.
    ax2 = fig.add_axes([0.085, 0.09, 0.885, 0.30])
    ax2.set_facecolor("none")
    if state == "absolute":
        shares = [e / SUM_ABS * 100 for e in ERRS]
        ylab = L("절대 오차의 비중 (%)", "share of absolute error (%)")
    else:
        shares = [e * e / SUM_SQ * 100 for e in ERRS]
        ylab = L("제곱 오차의 비중 (%)", "share of squared error (%)")

    xs = list(range(len(PAIRS)))
    biggest = max(range(len(shares)), key=lambda i: shares[i])
    colors = [P.ACCENT if i == biggest else P.FAINT for i in xs]
    ax2.bar(xs, shares, width=0.52, color=colors, edgecolor=P.PAPER, linewidth=0.8, zorder=2)
    for i, s in enumerate(shares):
        ax2.text(i, s + 3.2, "%.1f%%" % s, fontsize=9, fontweight="bold",
                 color=(P.ACCENT if i == biggest else P.MUTED), ha="center", va="bottom")
    ax2.set_ylim(0, 100)
    ax2.set_xlim(-0.7, len(PAIRS) - 0.3)
    ax2.set_xticks(xs)
    ax2.set_xticklabels([c for c, _, _ in PAIRS], fontsize=9, color=P.MUTED)
    ax2.set_yticks([0, 50, 100])
    ax2.set_yticklabels(["0", "50", "100"], fontsize=9, color=P.MUTED)
    ax2.tick_params(colors=P.MUTED, length=4, width=1.0)
    for side in ("top", "right"):
        ax2.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax2.spines[side].set_color(P.HAIRLINE)
        ax2.spines[side].set_linewidth(1.0)
    ax2.set_ylabel(ylab, fontsize=9.5, color=P.MUTED, labelpad=3)


MATH = {
    "kind": "numeric",
    "fixture": {
        "actual": [40, 80, 120, 60, 150],
        "pred": [30, 92, 112, 70, 90],
    },
    "claims": [
        {"id": "mae",
         "shown_as": "다섯 건의 평균 절대 오차 MAE (GBP)",
         "js": "VIZMATH.mae(actual, pred)",
         "ref": "sum([sp.Abs(actual[i]-pred[i]) for i in range(len(actual))])/len(actual)",
         "value": 20, "tol": 1e-9, "in_asset": True},
        {"id": "rmse",
         "shown_as": "다섯 건의 제곱평균제곱근 오차 RMSE (GBP)",
         "js": "VIZMATH.rmse(actual, pred)",
         "ref": "sp.sqrt(sum([(actual[i]-pred[i])**2 for i in range(len(actual))])/len(actual))",
         "value": 28.312541, "tol": 1e-4, "in_asset": True},
        {"id": "share_abs_last",
         "shown_as": "절대 오차에서 C205 한 건이 차지하는 비중 (%)",
         "js": "VIZMATH.shareAbs(actual, pred, 4)",
         "ref": "100*sp.Abs(actual[4]-pred[4])/sum([sp.Abs(actual[i]-pred[i]) for i in range(len(actual))])",
         "value": 60, "tol": 1e-6, "in_asset": True},
        {"id": "share_sq_last",
         "shown_as": "제곱 오차에서 C205 한 건이 차지하는 비중 (%)",
         "js": "VIZMATH.shareSq(actual, pred, 4)",
         "ref": "100*(actual[4]-pred[4])**2/sum([(actual[i]-pred[i])**2 for i in range(len(actual))])",
         "value": 89.820359, "tol": 1e-4, "in_asset": True},
        {"id": "share_abs_third",
         "shown_as": "절대 오차에서 C203 한 건이 차지하는 비중 (%)",
         "js": "VIZMATH.shareAbs(actual, pred, 2)",
         "ref": "100*sp.Abs(actual[2]-pred[2])/sum([sp.Abs(actual[i]-pred[i]) for i in range(len(actual))])",
         "value": 8, "tol": 1e-6, "in_asset": True},
        {"id": "share_sq_third",
         "shown_as": "제곱 오차에서 C203 한 건이 차지하는 비중 (%)",
         "js": "VIZMATH.shareSq(actual, pred, 2)",
         "ref": "100*(actual[2]-pred[2])**2/sum([(actual[i]-pred[i])**2 for i in range(len(actual))])",
         "value": 1.596806, "tol": 1e-4, "in_asset": True},
    ],
}

MATH_JS = """/* 순수 함수만 — DOM 접근 금지(mathcheck 가 node 로 단독 실행한다) */
var VIZMATH=(function(){
  function errs(a,p){ var e=[]; for(var i=0;i<a.length;i++) e.push(Math.abs(a[i]-p[i])); return e; }
  function mae(a,p){ var e=errs(a,p), s=0; for(var i=0;i<e.length;i++) s+=e[i]; return s/e.length; }
  function rmse(a,p){ var e=errs(a,p), s=0; for(var i=0;i<e.length;i++) s+=e[i]*e[i];
    return Math.sqrt(s/e.length); }
  function shareAbs(a,p,k){ var e=errs(a,p), s=0; for(var i=0;i<e.length;i++) s+=e[i];
    return 100*e[k]/s; }
  function shareSq(a,p,k){ var e=errs(a,p), s=0; for(var i=0;i<e.length;i++) s+=e[i]*e[i];
    return 100*e[k]*e[k]/s; }
  return {errs:errs, mae:mae, rmse:rmse, shareAbs:shareAbs, shareSq:shareSq};
})();"""

write2d_mpl(
    os.path.abspath(OUT),
    title="Regression error is a distance on a number line",
    purpose="회귀의 오차는 정답과 예측 사이의 거리이고 단위를 갖는다. 그 거리들을 합치는 방법이 바뀌면 한 건이 요약을 지배하는 정도가 달라진다.",
    kicker=L("1장 · 회귀·분류·순위", "ch.1 · regression, classification, ranking"),
    h1=L("오차는 한 건이 아니라 거리입니다", "an error is a distance, not a count"),
    states=[
        ("absolute", L("절대 오차", "absolute error"),
         "위 패널은 다섯 고객의 실제 순매출과 예측 순매출을 같은 숫자선에 놓고 그 사이를 오차 선분으로 이은 그림이다. 아래 패널은 각 건의 절대 오차가 다섯 건 합계에서 차지하는 비중을 막대로 보여 준다. C205 한 건이 60퍼센트를 차지한다.",
         draw),
        ("squared", L("제곱 오차", "squared error"),
         "위 패널은 앞 상태와 완전히 같다. 아래 패널만 각 건의 제곱 오차가 합계에서 차지하는 비중으로 바뀐다. C205 한 건의 비중이 89.8퍼센트로 뛰고 나머지 네 건은 1.6에서 3.6퍼센트까지 눌린다.",
         draw),
    ],
    legend=[
        (L("실제값 (확정된 정답)", "actual (confirmed label)"), "var(--viz-green)"),
        (L("모델의 예측", "model prediction"), "var(--viz-ink)"),
        (L("오차 = 둘 사이의 거리", "error = the distance between them"), "var(--viz-accent)"),
    ],
    readout=[
        (L("최대 오차", "largest error"), "60 GBP (C205)"),
        (L("MAE", "MAE"), "20 GBP"),
        (L("RMSE", "RMSE"), "28.31 GBP"),
    ],
    note='<math display="inline"><mtext>MAE</mtext><mo>=</mo><mfrac><mn>1</mn><mi>n</mi></mfrac>'
         '<mo>&#8721;</mo><mo>|</mo><msub><mi>y</mi><mi>i</mi></msub><mo>&#8722;</mo>'
         '<msub><mover><mi>y</mi><mo>^</mo></mover><mi>i</mi></msub><mo>|</mo></math>'
         ' &#8212; 두 요약 모두 같은 다섯 거리를 씁니다. 다른 것은 합치는 방법뿐입니다.',
    math=MATH, math_js=MATH_JS, w=7.2, h=4.2, seed="n/a")
