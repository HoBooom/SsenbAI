#!/usr/bin/env python3
"""overall-vs-subgroup — 전체 한 숫자가 가리는 두 가지 (섹션 baselines-and-success-criteria).

난점: 전체 재현율 0.820 한 막대는 합격으로 보인다. 쪼개 보면 두 가지가 드러나는데, 학습자는
      보통 첫째만 떠올린다 — ① 어떤 집단은 점수가 낮다(신규 0.600) ② 어떤 집단은 표본이 너무
      적어 **점수가 높든 낮든 결론을 낼 수 없다**(지역 C, 8명). 둘 다 조치가 필요하고, 조치는
      서로 다르다.

v3.1 이관(2026-07-29): frames(webp 2상태) -> 경로 C(tools/viz/mplsvg.py). 막대 + 신뢰구간
오차막대이므로 플롯이고, 손좌표 SVG 로 그리면 반려다(visualization-standard §2).
데이터 보존(§9): 여섯 칸의 TP/n 과 두 상태 구성이 그대로다.
  전체 164/200 · 신규 24/40 · 기존 140/160 · 지역 A 104/120 · 지역 B 54/72 · 지역 C 6/8
  (두 갈래 모두 전체와 합이 맞는다: 24+140=164, 104+54+6=164, 40+160=120+72+8=200)
  Wilson 95% 구간, 표본 하한 30명.
표현을 다시 본 것 —
  (1) 재현율의 **분모를 이 장의 계약으로 못 박았다**: 실제로 떠난 고객 가운데 쿠폰을 받은 비율.
      [2라운드] 같은 절 `twelve-customer-strip` 의 정답 극성을 장 규약(1 = 30일 무구매)으로
      되돌렸으므로 두 화면의 재현율은 이제 **같은 방향**이다. 축 라벨에는 계속 기준을 밝힌다.
  (2) 색을 하나 줄였다. 구 자산은 표본 부족을 orange 로 칠했는데, 이 절에서 orange 는
      '거짓 경고' 한 뜻으로 묶여 있다. 표본 부족은 색이 아니라 **넓은 신뢰구간**과 회색 빗금으로
      드러낸다 — 결론을 낼 수 없다는 사실 자체가 구간의 폭이다.
  (3) 성공 기준에 적어 두는 **하위 집단 최저선 0.70**(교육용 가정)을 화면에 넣었다. 구 자산은
      전체 평균선만 있어서 "무엇을 넘어야 하는가"를 화면이 말하지 못했다.
색: ink = 잰 값(막대·구간), magenta = 최저선을 밑도는 집단, primary = 사람이 적어 둔 최저선.

실행: tools/viz/.venv/bin/python overall-vs-subgroup.py
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "..", "..", "..", "tools", "viz"))

from mplsvg import P, write2d_mpl  # noqa: E402

OUT = os.path.join(HERE, "..", "overall-vs-subgroup.html")

Z = 1.96
MIN_N = 30
FLOOR = 0.70                     # 성공 기준에 적어 두는 하위 집단 최저선(교육용 가정)

OVERALL = ("전체", 164, 200)
SUB = [("신규", 24, 40), ("기존", 140, 160),
       ("지역 A", 104, 120), ("지역 B", 54, 72), ("지역 C", 6, 8)]

assert SUB[0][1] + SUB[1][1] == OVERALL[1] and SUB[0][2] + SUB[1][2] == OVERALL[2]
assert SUB[2][1] + SUB[3][1] + SUB[4][1] == OVERALL[1]
assert SUB[2][2] + SUB[3][2] + SUB[4][2] == OVERALL[2]


def wilson(x, n, z=Z):
    p = x / n
    den = 1 + z * z / n
    c = (p + z * z / (2 * n)) / den
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return p, max(0.0, c - h), min(1.0, c + h)


XLIM = (-0.85, 5.05)
YLIM = (-0.42, 1.14)


def frame(ax):
    ax.set_xlim(*XLIM)
    ax.set_ylim(*YLIM)
    ax.set_ylabel("재현율 — 떠난 고객 기준", fontsize=9.5, color=P.MUTED)
    ax.set_yticks([0.0, 0.25, 0.5, 0.75, 1.0])
    ax.tick_params(colors=P.MUTED, labelsize=8.5, length=3)
    ax.set_xticks([])
    for side in ("top", "right", "bottom"):
        ax.spines[side].set_visible(False)
    ax.spines["left"].set_color(P.HAIRLINE)
    ax.spines["left"].set_bounds(0.0, 1.0)
    ax.grid(axis="y", color=P.HAIRLINE, linewidth=0.8, zorder=0)
    ax.set_axisbelow(True)
    # 성공 기준에 적어 둔 최저선
    ax.plot(list(XLIM), [FLOOR, FLOOR], color=P.PRIMARY, linewidth=1.6,
            linestyle=(0, (5, 3)), zorder=2)
    ax.text(XLIM[0] + 0.02, FLOOR + 0.02, "최저선 0.70", color=P.PRIMARY_DEEP,
            fontsize=8.5, fontweight="bold", ha="left", va="bottom", zorder=6)


def one_bar(ax, x, label, tp, n, width=0.46, small_ok=True):
    p, lo, hi = wilson(tp, n)
    small = n < MIN_N
    below = hi < FLOOR or p < FLOOR
    col = P.MAGENTA if (below and not small) else P.INK
    ax.bar([x], [p], width=width, color=P.PAPER, edgecolor=col, linewidth=2.0,
           hatch=("////" if small else None), zorder=3)
    ax.plot([x, x], [lo, hi], color=col, linewidth=2.0, zorder=5)
    for yy in (lo, hi):
        ax.plot([x - width * 0.28, x + width * 0.28], [yy, yy], color=col,
                linewidth=2.0, zorder=5)
    ax.text(x, hi + 0.035, "%.3f" % p, ha="center", va="bottom", fontsize=10.5,
            fontweight="bold", color=col, zorder=6,
            bbox=dict(boxstyle="square,pad=0.12", fc=P.PAPER, ec=P.PAPER, lw=0))
    ax.text(x, -0.09, label, ha="center", va="center", fontsize=9.5,
            fontweight="bold", color=P.INK, zorder=6)
    ax.text(x, -0.18, "%d / %d명" % (tp, n), ha="center", va="center", fontsize=8.5,
            color=P.MUTED, zorder=6)
    ax.text(x, -0.26, "[%.2f, %.2f]" % (lo, hi), ha="center", va="center", fontsize=8,
            color=P.MUTED, zorder=6)
    if small and small_ok:
        ax.text(x, -0.36, "표본 8명 — 결론 불가", ha="center", va="center", fontsize=8,
                fontweight="bold", color=P.MUTED, zorder=6)


def draw_overall(ax, state):
    frame(ax)
    one_bar(ax, 2.1, "전체", OVERALL[1], OVERALL[2], width=0.9)
    ax.text(-0.7, 1.06, "한 판에 막대 하나 — 이 화면에서 판단할 수 있는 것은 여기까지입니다.",
            fontsize=9.5, color=P.MUTED, ha="left", va="center", zorder=6)


def draw_sub(ax, state):
    frame(ax)
    p_all, _, _ = wilson(OVERALL[1], OVERALL[2])
    ax.plot(list(XLIM), [p_all, p_all], color=P.INK, linewidth=1.2,
            linestyle=(0, (2, 3)), zorder=2)
    ax.text(XLIM[1] - 0.05, p_all + 0.02, "전체 0.820", color=P.INK, fontsize=8.5,
            fontweight="bold", ha="right", va="bottom", zorder=6)
    for i, (lab, tp, n) in enumerate(SUB):
        one_bar(ax, i, lab, tp, n)
    ax.plot([1.5, 1.5], [-0.30, 1.02], color=P.HAIRLINE, linewidth=1.0,
            linestyle=(0, (3, 3)), zorder=1)
    ax.text(0.5, 1.06, "고객 구분", fontsize=9, color=P.MUTED, ha="center",
            va="center", zorder=6)
    ax.text(3.0, 1.06, "지역", fontsize=9, color=P.MUTED, ha="center",
            va="center", zorder=6)


MATH = {
    "kind": "numeric",
    "fixture": {
        "tp": [164, 24, 140, 104, 54, 6],
        "n": [200, 40, 160, 120, 72, 8],
        "z": 1.96,
    },
    "claims": [
        {"id": "recall_overall",
         "shown_as": "전체 재현율",
         "js": "VIZMATH.recall(tp, n, 0)",
         "ref": "tp[0] / n[0]",
         "value": 0.82, "tol": 1e-9, "in_asset": "0.820"},
        {"id": "recall_new",
         "shown_as": "신규 고객 재현율",
         "js": "VIZMATH.recall(tp, n, 1)",
         "ref": "tp[1] / n[1]",
         "value": 0.6, "tol": 1e-9, "in_asset": "0.600"},
        {"id": "wilson_new_lo",
         "shown_as": "신규 고객 재현율의 Wilson 95% 하한",
         "js": "VIZMATH.wilson(tp[1], n[1], z)[0]",
         "ref": "((tp[1]/n[1] + z**2/(2*n[1])) - z*sqrt((tp[1]/n[1])*(1-tp[1]/n[1])/n[1] + z**2/(4*n[1]**2))) / (1 + z**2/n[1])",
         "value": 0.44595619827393507, "tol": 1e-9, "in_asset": "0.45"},
        {"id": "wilson_c_width",
         "shown_as": "지역 C 신뢰구간의 폭 — 표본 8명일 때",
         "js": "VIZMATH.wilson(tp[5], n[5], z)[1] - VIZMATH.wilson(tp[5], n[5], z)[0]",
         "ref": "2*z*sqrt((tp[5]/n[5])*(1-tp[5]/n[5])/n[5] + z**2/(4*n[5]**2)) / (1 + z**2/n[5])",
         "value": 0.5192524320393832, "tol": 1e-9, "in_asset": False},
        {"id": "pooled_seg",
         "shown_as": "고객 구분 두 칸을 합쳐 다시 잰 재현율 — 전체와 같아야 한다",
         "js": "VIZMATH.pooled(tp, n, [1, 2])",
         "ref": "tp[0] / n[0]",
         "value": 0.82, "tol": 1e-9, "in_asset": "0.820"},
        {"id": "pooled_reg",
         "shown_as": "지역 세 칸을 합쳐 다시 잰 재현율 — 전체와 같아야 한다",
         "js": "VIZMATH.pooled(tp, n, [3, 4, 5])",
         "ref": "tp[0] / n[0]",
         "value": 0.82, "tol": 1e-9, "in_asset": "0.820"},
    ],
}

MATH_JS = """
var VIZMATH=(function(){
  function recall(tp,n,i){ return tp[i]/n[i]; }
  /* 하위 집단을 다시 합치면 전체가 나와야 한다 — 두 갈래를 각각 확인한다 */
  function pooled(tp,n,idx){
    var a=0,b=0,i;
    for(i=0;i<idx.length;i++){ a+=tp[idx[i]]; b+=n[idx[i]]; }
    return a/b;
  }
  function wilson(x,n,z){
    var p=x/n, den=1+z*z/n,
        c=(p+z*z/(2*n))/den,
        h=z*Math.sqrt(p*(1-p)/n + z*z/(4*n*n))/den;
    return [Math.max(0,c-h), Math.min(1,c+h)];
  }
  return {recall:recall, pooled:pooled, wilson:wilson};
})();
"""

NOTE = (
    "이 화면의 재현율은 <b>떠난 고객 기준</b>입니다 &#8212; 실제로 떠난 고객 가운데 쿠폰을 받은 비율. "
    "이 절의 열두 명 화면과 <b>같은 방향</b>이므로(양성 = 30일 무구매) 두 화면의 재현율은 같은 것을 "
    "가리킵니다. 다만 판이 다르므로 값 자체를 견주지는 마십시오. "
    "세로 막대 위아래로 뻗은 선은 <b>Wilson 95% 구간</b>이고, "
    "그 폭이 좁을수록 표본이 많다는 뜻입니다. 지역 C 의 막대에 빗금이 있는 것은 표본이 8명이라 "
    "0.750 이라는 값 자체를 근거로 쓸 수 없기 때문입니다. 여섯 칸은 교육용 합성 건수이고 "
    "두 갈래(고객 구분 · 지역)는 각각 전체와 합이 맞습니다."
)

write2d_mpl(
    OUT,
    title="One number hides two different problems",
    purpose="전체 재현율 하나는 '점수가 낮은 집단'과 '결론을 낼 수 없는 집단'을 함께 덮는다.",
    kicker="1장 · 기준선과 성공 기준",
    h1="전체 한 숫자가 가리는 것은 두 가지입니다",
    states=[
        ("overall", "전체",
         "전체 재현율 한 막대만 있는 상태 — 0.820 으로 최저선 0.70 위에 있다.",
         draw_overall),
        ("subgroups", "하위 집단",
         "같은 결과를 고객 구분 둘과 지역 셋으로 나눈 상태 — 신규 고객이 0.600 으로 최저선 아래이고, "
         "지역 C 는 표본 8명이라 신뢰구간이 넓어 결론을 낼 수 없다.",
         draw_sub),
    ],
    legend=[("잰 값과 95% 구간", "var(--viz-ink)"),
            ("최저선을 밑도는 집단", "var(--viz-magenta)"),
            ("성공 기준의 최저선", "var(--viz-primary)")],
    readout=[("전체 재현율", "0.820"), ("하위 집단 최저선", "0.70"),
             ("결론을 내는 데 필요한 표본", "30명 이상")],
    note=NOTE,
    math=MATH, math_js=MATH_JS, seed="n/a", w=7.2, h=3.6,
)
