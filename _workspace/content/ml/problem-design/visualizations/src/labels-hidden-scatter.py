"""labels-hidden-scatter — 이름표를 떼면 사라지는 것과 남는 것.

v3.1 이관(2026-07-29): frames(webp 2상태) → 경로 C(tools/viz/mplsvg.py).
  산점도이므로 경로 C.

**배치 상태: 이 자산은 6절 본문 flow 에 놓지 않는다(index.json 에는 남긴다).**
  1절 `supervised-vs-unsupervised` 가 이미 같은 비교(같은 점 · 라벨 있음 / 없음)를 하고,
  거기에 더해 "정답을 본 경계와 정답을 못 본 군집이 한 점을 서로 다르게 처리한다" 까지 보인다.
  6절에서 같은 그림을 다시 놓으면 재강의가 된다(2절 `adoption-value-map` 배치 해제 선례).
  이관은 마쳐 두어 재배치 여지를 남긴다.

데이터 보존(§9): 구 자산과 같은 구름 — `np.random.default_rng(7)` 로 세 무리 15마리씩,
  부리 길이·부리 깊이. 같은 절 clustering-assumptions·projection-preserves-what 과 같은 값이다.
  교육용 합성 값이며 실제 관측이 아니다. 상태 구성 둘(라벨 있음 / 없음)도 그대로다.

표현(§9 "다시 본다"): [R3] 무리를 **모양**으로만 구분하고 색은 ink 하나로 통일했다(위 GROUPS 주석).
  라벨을 지운 상태에서는 모양과 이름을 모두 지운다 — 구 자산도 모양까지 지웠고 그대로 따른다.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "..", "..", "..", "..", "..", "tools", "viz"))
import numpy as np  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402
from mplsvg import P, write2d_mpl, L  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "labels-hidden-scatter.html")

# [2026-07-29 R3] 세 종을 **색이 아니라 모양**으로 구분한다.
# 처음에는 clustering-assumptions 의 묶음 색(teal·primary·purple)을 그대로 썼는데,
# 두 자산이 같은 45점을 쓰고 KMeans k=3 이 생성 무리를 정확히 되찾기 때문에
# **모든 점이 두 화면에서 같은 색을 받아** "묶음 = 정답 클래스" 라는 등식이 화면에 생겼다
# (2026-07-29 검수 치명 지적). 정답 열은 모양 채널, 모델이 제안한 묶음은 색 채널로 갈라
# 두 화면이 물리적으로 다른 축을 쓰게 했다. 그래서 두 화면이 일치하는지 보려면 학습자가
# 모양↔색을 직접 대조해야 하고, 그 대조가 곧 "정답 열을 꺼내 보는 일"이다 — 이 절의 논지다.
GROUPS = [
    (L("종 A", "species A"), "o", (-1.9, 1.5)),
    (L("종 B", "species B"), "s", (0.0, -1.9)),
    (L("종 C", "species C"), "^", (1.6, 1.6)),
]
XLIM, YLIM = (35.5, 53.0), (13.0, 20.5)


def make_cloud():
    rng = np.random.default_rng(7)
    ax_ = rng.normal(39.0, 1.8, 15); ay = rng.normal(18.4, 1.0, 15)
    bx = rng.normal(47.5, 2.2, 15); by = rng.normal(15.0, 0.8, 15)
    cx = rng.normal(49.0, 1.8, 15); cy = rng.normal(18.4, 0.9, 15)
    return [np.column_stack([ax_, ay]), np.column_stack([bx, by]),
            np.column_stack([cx, cy])]


G = make_cloud()
SIZES = [len(g) for g in G]
assert SIZES == [15, 15, 15], SIZES


def draw(ax, state):
    fig = ax.figure
    fig.add_artist(Rectangle((0, 0), 1, 1, transform=fig.transFigure,
                             facecolor="none", edgecolor="none", linewidth=0))
    ax.set_position([0.098, 0.14, 0.882, 0.78])
    ax.set_facecolor("none")
    ax.set_xlim(*XLIM)
    ax.set_ylim(*YLIM)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color(P.HAIRLINE)
        ax.spines[side].set_linewidth(1.0)
    ax.grid(True, color=P.HAIRLINE, linewidth=0.6)
    ax.set_axisbelow(True)
    ax.set_xticks([36, 40, 44, 48, 52])
    ax.set_yticks([14, 16, 18, 20])
    ax.tick_params(colors=P.MUTED, labelsize=9, length=3, width=0.9)
    ax.set_xlabel(L("부리 길이 (mm)", "bill length (mm)"), fontsize=9,
                  color=P.MUTED, labelpad=3)
    ax.set_ylabel(L("부리 깊이 (mm)", "bill depth (mm)"), fontsize=9,
                  color=P.MUTED, labelpad=3)

    for gi, pts in enumerate(G):
        name, mk, off = GROUPS[gi]
        for x, y in pts:
            if state == "labeled":
                ax.plot([x], [y], marker=mk, markersize=6.2, color=P.INK,
                        markeredgecolor=P.PAPER, markeredgewidth=0.7, zorder=3)
            else:
                ax.plot([x], [y], marker="o", markersize=6.0, color=P.FAINT,
                        markeredgecolor=P.PAPER, markeredgewidth=0.7, zorder=3)
        if state == "labeled":
            cx, cy = pts.mean(0)
            ax.text(cx + off[0], cy + off[1], name, fontsize=10, fontweight="bold",
                    color=P.INK, ha="center", va="center", zorder=5)

    head = (L("① 타깃 열: 종(species) — 이 모양이 그 열입니다",
              "target column: species - the marker shape is that column")
            if state == "labeled" else
            L("① 타깃 열: 없습니다 — 남은 것은 좌표뿐입니다",
              "target column: none - only the coordinates remain"))
    ax.text(0.015, 0.97, head, transform=ax.transAxes, ha="left", va="top",
            fontsize=9.5, fontweight="bold",
            color=P.INK if state == "labeled" else P.ACCENT)


NARROW_CSS = """
@media (max-width:470px){
 body{padding:10px 10px 14px}
 .kicker{font-size:10px}
 h1{font-size:15px;margin:0 0 8px}
 .steps{gap:6px;margin-bottom:8px}
 .steps button{font-size:11.5px;padding:6px 9px}
 .legend{gap:8px;font-size:11px;margin-bottom:6px}
 .stage{padding:8px}
 .readout{grid-template-columns:1fr;gap:6px;margin-top:8px}
 .cell{padding:6px 9px}
 .cell .k{font-size:11px;margin-bottom:2px}
 .cell .v{font-size:14px}
 .note{font-size:11.5px;margin-top:8px}
}
"""


def _narrow(path):
    """좁은 폭에서 문서가 세로로 늘어나는 것을 줄인다(브리프 §5-1 — 선언값만 올리지 않는다).
    공용 mplsvg 는 미디어 쿼리를 넣지 않으므로 생성된 파일에 이 절에서만 덧붙인다."""
    with open(path, encoding="utf-8") as fh:
        doc = fh.read()
    doc = doc.replace("</style></head><body>", NARROW_CSS + "</style></head><body>", 1)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(doc)


MATH = {
    "kind": "numeric",
    "fixture": {"sizes": SIZES},
    "claims": [
        {"id": "total",
         "shown_as": "구름 전체의 점 수",
         "js": "VIZMATH.total(sizes)",
         "ref": "sum(sizes)",
         "value": 45, "tol": 1e-9, "in_asset": "45"},
        {"id": "per_group",
         "shown_as": "한 무리의 점 수",
         "js": "VIZMATH.first(sizes)",
         "ref": "sizes[0]",
         "value": 15, "tol": 1e-9, "in_asset": "15"},
    ],
}

MATH_JS = """/* 순수 함수만 — DOM 접근 금지(mathcheck 가 node 로 단독 실행한다) */
var VIZMATH=(function(){
  function total(a){ var s=0,i; for(i=0;i<a.length;i++) s+=a[i]; return s; }
  function first(a){ return a[0]; }
  return {total:total, first:first};
})();"""

write2d_mpl(
    os.path.abspath(OUT),
    title="Hide the labels: what disappears and what stays",
    purpose="정답 열을 가리면 이름은 사라지지만 점의 위치와 밀도는 그대로 남는다 — 모델이 볼 수 있는 것은 후자뿐이다.",
    kicker=L("1장 · 레이블이 없을 때", "ch.1 · learning without labels"),
    h1=L("이름표를 떼도 좌표는 남습니다", "hide the names and the coordinates remain"),
    states=[
        ("labeled", L("정답 열 있음", "target column present"),
         "부리 길이와 부리 깊이 두 축에 마흔다섯 마리가 찍혀 있고, 세 무리가 동그라미·네모·세모 세 가지 모양으로 구분되어 종 A, 종 B, 종 C 라는 이름이 붙어 있다. 색은 셋 다 같은 먹색이다. 한 무리는 열다섯 마리씩이다.",
         draw),
        ("hidden", L("정답 열 없음", "target column absent"),
         "같은 마흔다섯 마리가 모두 같은 회색 동그라미로 바뀌고 종 이름 세 개도 사라졌다. 점의 위치는 하나도 달라지지 않았다.",
         draw),
    ],

    readout=[
        (L("점의 수", "points"), "45"),
        (L("한 무리", "per group"), "15"),
        (L("두 상태에서 달라지는 것", "what changes"),
         L("모양과 이름뿐", "shape and names only")),
    ],
    note="두 상태의 점 마흔다섯 개는 좌표까지 완전히 같습니다 &#8212; 달라지는 것은 "
         "<b>정답 열이 함께 주어졌는가</b> 하나뿐입니다. 정답 열은 <b>모양</b>으로 그렸습니다 "
         "&#8212; 뒤에 나오는 묶음 화면이 <b>색</b>을 쓰므로, 둘을 견주려면 모양과 색을 직접 "
         "맞춰 봐야 합니다. 좌표는 교육용 합성 값이며 실제 관측이 아닙니다.",
    math=MATH, math_js=MATH_JS, w=7.2, h=3.4, seed="numpy default_rng(7)")

_narrow(os.path.abspath(OUT))
