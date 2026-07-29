#!/usr/bin/env python3
"""threshold-capacity-cost — 사람 검토 폭은 데이터가 아니라 용량이 정한다 (섹션 baselines-and-success-criteria).

난점: 3절이 검토 폭 ±0.05 를 "교육용 가정"으로 두고 "실제로는 검토 인원이 하루에 처리할 수 있는
      건수로 정한다 — 그 계산은 이 장 마지막 절에서 다룬다"고 미뤄 두었다. 그 계산이 여기다.
      학습자가 막히는 지점은 "폭을 왜 하필 0.05로 두는가"이고, 답은 점수 분포에 있는 것이 아니라
      **용량선과 만나는 자리**에 있다.

경로 C(tools/viz/mplsvg.py): 축·눈금이 있는 정렬 점수 곡선이므로 플롯이다. 손좌표 SVG 금지
(visualization-standard §2). 상태 셋은 폭 ±0.02 / ±0.05 / ±0.10 이며 연속 슬라이더로 두지 않았다 —
세 자리만 견주면 결론이 나오고, 이산 상태가 임의 순서 점프·복귀를 보장한다(§5).

fixture: 한 번의 월요일 목록 240명의 무구매 위험 점수(교육용 합성, 내림차순).
  s(i) = 1 / (1 + exp((i - 111) / 23.6)),  i = 1..240   → 소수 넷째 자리에서 반올림해 고정
  폭 안 건수 = 6 / 15 / 32,  경계 0.20 위쪽 143명,  하루 검토 용량 15건(교육용 가정)
240명은 이 절 12행 fixture 와도, `overall-vs-subgroup` 의 200건과도 다른 판이다(숫자 충돌 회피).

실행: tools/viz/.venv/bin/python threshold-capacity-cost.py
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "..", "..", "..", "tools", "viz"))

from mplsvg import P, write2d_mpl  # noqa: E402

OUT = os.path.join(HERE, "..", "threshold-capacity-cost.html")

N = 240
A = 111.0
B = 23.6
THRESH = 0.20
CAPACITY = 15                       # 교육용 가정 — 검토 담당자가 하루에 볼 수 있는 건수
WIDTHS = [0.02, 0.05, 0.10]

SCORES = [round(1.0 / (1.0 + math.exp((i - A) / B)), 4) for i in range(1, N + 1)]


def band_count(w):
    return sum(1 for v in SCORES if abs(v - THRESH) <= w + 1e-12)


def band_ranks(w):
    idx = [i for i, v in enumerate(SCORES, start=1) if abs(v - THRESH) <= w + 1e-12]
    return idx[0], idx[-1]


ABOVE = sum(1 for v in SCORES if v > THRESH)

assert [band_count(w) for w in WIDTHS] == [6, 15, 32], [band_count(w) for w in WIDTHS]
assert ABOVE == 143, ABOVE
assert band_count(0.05) == CAPACITY, "±0.05 가 용량과 정확히 맞아야 3절의 값이 여기서 닫힌다"


def draw_for(w):
    lo_r, hi_r = band_ranks(w)
    cnt = hi_r - lo_r + 1

    def draw(ax, state):
        xs = list(range(1, N + 1))
        ax.set_xlim(0, N + 6)
        ax.set_ylim(-0.03, 1.13)

        # 검토 폭 띠
        ax.axhspan(THRESH - w, THRESH + w, facecolor=P.ORANGE_SOFT, edgecolor=P.ORANGE,
                   linewidth=1.0, zorder=1)
        # 행동 경계
        ax.axhline(THRESH, color=P.PRIMARY, linewidth=1.8, zorder=3)
        ax.text(N + 2, THRESH, "경계 0.20", color=P.PRIMARY_DEEP, fontsize=9,
                fontweight="bold", ha="right", va="bottom", zorder=6)

        # 정렬된 점수 곡선
        ax.plot(xs, SCORES, color=P.INK, linewidth=2.0, zorder=4)

        # 폭 안 구간을 곡선 위에서 굵게
        ax.plot(xs[lo_r - 1:hi_r], SCORES[lo_r - 1:hi_r], color=P.ORANGE,
                linewidth=4.0, solid_capstyle="butt", zorder=5)
        for r in (lo_r, hi_r):
            ax.plot([r, r], [-0.03, THRESH + w], color=P.ORANGE, linewidth=1.0,
                    linestyle=(0, (3, 2)), zorder=3)

        # 용량 막대와 검토 건수 막대 — 같은 축(순위 = 사람 수)에서 길이를 직접 견준다
        y_cap, y_need = 1.04, 0.94
        ax.plot([12, 12 + CAPACITY], [y_cap, y_cap], color=P.PRIMARY, linewidth=7.0,
                solid_capstyle="butt", zorder=5)
        ax.text(12 + CAPACITY + 5, y_cap, "하루 검토 용량 15명", color=P.PRIMARY_DEEP,
                fontsize=9, fontweight="bold", va="center", zorder=6)
        over = cnt > CAPACITY
        ax.plot([12, 12 + cnt], [y_need, y_need],
                color=(P.MAGENTA if over else P.ORANGE), linewidth=7.0,
                solid_capstyle="butt", zorder=5)
        ax.text(12 + max(cnt, CAPACITY) + 5, y_need,
                "폭 안 %d명 — %s" % (cnt, "용량 초과" if over else "용량 안"),
                color=(P.MAGENTA if over else P.ORANGE), fontsize=9, fontweight="bold",
                va="center", zorder=6)

        # 경계 위쪽 인원
        ax.plot([ABOVE, ABOVE], [-0.03, THRESH], color=P.PRIMARY, linewidth=1.0,
                linestyle=(0, (3, 2)), zorder=3)
        ax.text(ABOVE - 4, 0.03, "경계 위 143명 (쿠폰 대상)", color=P.PRIMARY_DEEP,
                fontsize=8.5, fontweight="bold", ha="right", va="bottom", zorder=6)

        ax.set_xlabel("위험이 높은 순서 (240명)", fontsize=9.5, color=P.MUTED)
        ax.set_ylabel("무구매 위험 점수", fontsize=9.5, color=P.MUTED)
        ax.set_yticks([0.0, 0.2, 0.4, 0.6, 0.8, 1.0])
        ax.set_xticks([1, 60, 120, 180, 240])
        ax.tick_params(colors=P.MUTED, labelsize=8.5, length=3)
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)
        for side in ("left", "bottom"):
            ax.spines[side].set_color(P.HAIRLINE)
        ax.grid(axis="y", color=P.HAIRLINE, linewidth=0.8, zorder=0)
        ax.set_axisbelow(True)

    return draw


MATH = {
    "kind": "numeric",
    "fixture": {
        "scores": SCORES,
        "thresh": THRESH,
        "capacity": CAPACITY,
        "widths": WIDTHS,
    },
    "claims": [
        {"id": "band_002",
         "shown_as": "폭 ±0.02 안에 들어오는 사람 수",
         "js": "VIZMATH.bandCount(scores, thresh, 0.02)",
         "ref": "sum([1 for v in scores if abs(v - thresh) <= 0.02 + 1e-12])",
         "value": 6, "tol": 1e-9, "in_asset": "6명"},
        {"id": "band_005",
         "shown_as": "폭 ±0.05 안에 들어오는 사람 수",
         "js": "VIZMATH.bandCount(scores, thresh, 0.05)",
         "ref": "sum([1 for v in scores if abs(v - thresh) <= 0.05 + 1e-12])",
         "value": 15, "tol": 1e-9, "in_asset": "15명"},
        {"id": "band_010",
         "shown_as": "폭 ±0.10 안에 들어오는 사람 수",
         "js": "VIZMATH.bandCount(scores, thresh, 0.10)",
         "ref": "sum([1 for v in scores if abs(v - thresh) <= 0.10 + 1e-12])",
         "value": 32, "tol": 1e-9, "in_asset": "32명"},
        {"id": "above",
         "shown_as": "경계 0.20 위쪽 인원(쿠폰 대상)",
         "js": "VIZMATH.aboveCount(scores, thresh)",
         "ref": "len([v for v in scores if v > thresh])",
         "value": 143, "tol": 1e-9, "in_asset": "143명"},
        {"id": "fit",
         "shown_as": "용량과 정확히 맞는 폭(폭 안 인원 - 용량)",
         "js": "VIZMATH.bandCount(scores, thresh, 0.05) - capacity",
         "ref": "sum([1 for v in scores if abs(v - thresh) <= 0.05 + 1e-12]) - capacity",
         "value": 0, "tol": 1e-9, "in_asset": False},
    ],
}

MATH_JS = """
var VIZMATH=(function(){
  function bandCount(s,t,w){ var n=0,i;
    for(i=0;i<s.length;i++) if(Math.abs(s[i]-t)<=w+1e-12) n++;
    return n; }
  function aboveCount(s,t){ var n=0,i;
    for(i=0;i<s.length;i++) if(s[i]>t) n++;
    return n; }
  return {bandCount:bandCount, aboveCount:aboveCount};
})();
"""

NOTE = (
    "폭을 정하는 것은 점수 분포가 아니라 <b>용량선</b>입니다. 세 폭을 차례로 눌러 "
    "<b>주황 막대와 파란 막대의 길이를 견주어 보십시오</b> — 두 길이가 같아지는 자리가 이 판에서 "
    "쓸 수 있는 폭입니다. 경계 0.20 위쪽 143명에게 나가는 쿠폰은 담당자가 한 명씩 확인하지 않고 "
    "발송되므로 이 용량과 무관합니다 — 용량이 걸리는 것은 <b>사람이 직접 들여다보는 건수</b>뿐입니다. "
    "240명의 점수와 하루 15건은 교육용 합성 값입니다."
)

write2d_mpl(
    OUT,
    title="Capacity, not the data, fixes the review band",
    purpose="검토 폭은 점수 분포가 아니라 하루 처리 용량이 정한다 — 3절이 미룬 ±0.05 의 계산.",
    kicker="1장 · 기준선과 성공 기준",
    h1="검토 폭은 용량이 정합니다",
    states=[
        ("w002", "폭 ±0.02", "폭 ±0.02 상태 — 폭 안 6명으로 하루 검토 용량 15명보다 적다.",
         draw_for(0.02)),
        ("w005", "폭 ±0.05", "폭 ±0.05 상태 — 폭 안 15명으로 하루 검토 용량과 정확히 같다.",
         draw_for(0.05)),
        ("w010", "폭 ±0.10", "폭 ±0.10 상태 — 폭 안 32명으로 하루 검토 용량 15명의 두 배를 넘는다.",
         draw_for(0.10)),
    ],
    legend=[("무구매 위험 점수(내림차순)", "var(--viz-ink)"),
            ("사람 검토 폭", "var(--viz-orange)"),
            ("행동 경계·용량", "var(--viz-primary)")],
    readout=[("경계 위 인원", "143명"), ("하루 검토 용량", "15명"),
             ("눌러 볼 폭", "±0.02 · ±0.05 · ±0.10")],
    note=NOTE,
    math=MATH, math_js=MATH_JS, seed="n/a", w=7.2, h=3.4,
)
