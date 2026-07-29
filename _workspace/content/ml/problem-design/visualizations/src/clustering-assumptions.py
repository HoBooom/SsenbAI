"""clustering-assumptions — 같은 점 구름에 서로 다른 '비슷함의 가정'을 주면 다른 답이 나온다.

v3.1 이관(2026-07-29): frames(webp 3상태) → 경로 C(tools/viz/mplsvg.py).
  산점도이므로 경로 C. 손좌표 SVG로 그리면 반려 대상이다.

데이터 보존(§9): 구 자산과 **완전히 같은 구름** — `np.random.default_rng(7)` 로 세 무리 15마리씩,
  부리 길이·부리 깊이 두 열. 교육용 합성 값이다(실제 관측이 아니다). 상태 구성도 셋 그대로:
  거리 중심(KMeans) · 밀도(DBSCAN) · 묶음 수 비교.

표현을 다시 본 것(§9 "다시 본다"):
  ① 구 자산 소스는 DBSCAN 을 **eps=0.6** 으로 돌렸는데 제목·docstring 과 6절 본문 해설은
     **eps=0.9** 라고 적고 있었다. eps=0.9 로 돌리면 이상 후보가 0개라 "밀도로 묶으면 이상 후보가
     함께 나온다" 는 해설이 화면에서 거짓이 된다(브리프 §6-2 1·3번). 실제로 돌아간 값인
     **eps=0.6 · min_samples=6** 으로 통일하고, 그 값을 화면에 적었다.
  ② 세 상태의 캔버스 크기를 고정했다(투명 앵커 사각형). 구 자산은 3분할 상태만 다른 크기여서
     상태를 바꿀 때 레이아웃이 튀었다.
  ③ 색: 묶음 색(primary·teal·purple·magenta)은 **순서 없는 이름표**다. 이 자산에서 결론을
     가리키는 accent 는 '이상 후보' 한 곳뿐이다(같은 절 scaling-changes-neighbor 의 '최근접'과
     같은 배정 — accent = 이 화면이 판단을 요구하는 지점).
  ④ 1절 supervised-vs-unsupervised 가 이미 accent 로 쓴 문자열 `묶음 1`·`묶음 2` 는 쓰지 않는다.
     여기서는 `cluster_id 0/1/2` 로 적는다(6절 본문의 ④ 응답 필드 이름과도 같아진다).
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "..", "..", "..", "..", "..", "tools", "viz"))
import numpy as np  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402
from mplsvg import P, write2d_mpl, L  # noqa: E402
from sklearn.cluster import DBSCAN, KMeans  # noqa: E402
from sklearn.preprocessing import StandardScaler  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "clustering-assumptions.html")

EPS, MIN_SAMPLES = 0.6, 6
CLR = [P.PRIMARY, P.TEAL, P.PURPLE, P.MAGENTA]
XLIM, YLIM = (35.5, 53.0), (13.0, 20.5)


def make_cloud():
    rng = np.random.default_rng(7)
    ax_ = rng.normal(39.0, 1.8, 15); ay = rng.normal(18.4, 1.0, 15)
    bx = rng.normal(47.5, 2.2, 15); by = rng.normal(15.0, 0.8, 15)
    cx = rng.normal(49.0, 1.8, 15); cy = rng.normal(18.4, 0.9, 15)
    return np.column_stack([np.concatenate([ax_, bx, cx]),
                            np.concatenate([ay, by, cy])])


X = make_cloud()
XS = StandardScaler().fit_transform(X)
KM = {k: KMeans(n_clusters=k, random_state=0, n_init=10).fit(XS) for k in (2, 3, 4)}
DB = DBSCAN(eps=EPS, min_samples=MIN_SAMPLES).fit(XS)

KM3 = [int(v) for v in KM[3].labels_]

# 묶음 번호에는 뜻이 없으므로(이 절의 논지 중 하나), KMeans·DBSCAN·k별 실행이 각자 붙인 번호는
# 서로 무관하다. 그대로 색을 칠하면 상태를 바꿀 때 **그대로 남은 묶음의 색까지 자리를 바꿔**
# "묶음이 통째로 재편됐다" 로 오독된다. 실제로 k=3 → k=4 에서 크기 15 로 남은 두 묶음이 둘 다
# 색을 바꾸고, 쪼개진 조각 하나가 반대편 묶음의 색을 가져갔다(2026-07-29 검수 지적).
# 그래서 **KMeans k=3 을 기준 배색으로 두고 모든 상태의 색을 거기에 맞춘다.** 소속은 불변이고
# 바뀌는 것은 색 배정뿐이다.
N_COLOR = len(CLR)


def align_colors(labels, ref):
    """labels 의 각 묶음에 ref(기준 배색)의 색 번호를 붙인다.

    · 겹침이 큰 순으로(동률이면 묶음 번호 순) 기준 색을 먼저 가져간다.
    · 이미 쓰인 색이면 남는 색을 새로 받는다 — 한 묶음이 둘로 쪼개지면
      큰 조각이 부모 색을 지키고 작은 조각만 새 색을 받는다.
    """
    groups = sorted({v for v in labels if v >= 0})
    scored = []
    for c in groups:
        ov = [sum(1 for i, v in enumerate(labels) if v == c and ref[i] == r)
              for r in range(max(ref) + 1)]
        scored.append((-max(ov), c, ov.index(max(ov))))
    used, out = {}, {}
    for _, c, want in sorted(scored):
        if want not in used.values():
            out[c] = want
        else:
            out[c] = next(i for i in range(N_COLOR) if i not in used.values())
        used[c] = out[c]
    return [(out[v] if v >= 0 else -1) for v in labels]


_raw_db = [int(v) for v in DB.labels_]
DBL = align_colors(_raw_db, KM3)
KMC = {k: align_colors([int(v) for v in KM[k].labels_], KM3) for k in (2, 3, 4)}
assert KMC[3] == KM3                                  # 기준 상태는 그대로여야 한다
assert len({(KMC[4][i], KM3[i]) for i in range(45) if KM3[i] != 1}) == 2
# k=4 에서 크기 15 로 남은 두 묶음은 색이 그대로이고, 쪼개진 묶음만 두 색으로 갈린다
_split = {KMC[4][i] for i in range(45) if KM3[i] == 1}
assert len(_split) == 2 and 1 in _split, _split
assert all(KMC[4][i] == KM3[i] for i in range(45) if KM3[i] != 1)
SIZES = {k: sorted((np.bincount(KM[k].labels_)).tolist(), reverse=True) for k in (2, 3, 4)}
N_OUT = int(sum(1 for v in DBL if v == -1))
N_IN = len(DBL) - N_OUT
PAIRS = len({(KM3[i], DBL[i]) for i in range(len(DBL)) if DBL[i] >= 0})

# 본문·readout 이 주장하는 수치를 소스에서 고정한다(1·4절 선례).
assert SIZES[2] == [30, 15], SIZES[2]
assert SIZES[3] == [15, 15, 15], SIZES[3]
assert SIZES[4] == [15, 15, 9, 6], SIZES[4]
assert N_OUT == 2 and N_IN == 43, (N_OUT, N_IN)
assert PAIRS == 3, PAIRS          # 두 방식의 묶음이 43개 점에서 정확히 겹친다
# 본문(덫 해체 문단)이 주장하는 사실: k=3 이 생성 무리 셋을 한 마리도 어긋나지 않고 되찾는다.
TRUTH = [0] * 15 + [1] * 15 + [2] * 15
assert len({(TRUTH[i], KM3[i]) for i in range(45)}) == 3
assert all(sum(1 for i in range(45) if TRUTH[i] == g) == 15 for g in (0, 1, 2))


def frame(ax, small=False):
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
    ax.tick_params(colors=P.MUTED, labelsize=8 if small else 9, length=3, width=0.9)


def scatter(ax, labels, size=52, edge=0.8):
    for i, (x, y) in enumerate(X):
        lab = labels[i]
        if lab < 0:
            continue
        ax.plot([x], [y], marker="o", markersize=size ** 0.5, color=CLR[lab % 4],
                markeredgecolor=P.PAPER, markeredgewidth=edge, zorder=3)


def draw(ax, state):
    fig = ax.figure
    fig.add_artist(Rectangle((0, 0), 1, 1, transform=fig.transFigure,
                             facecolor="none", edgecolor="none", linewidth=0))

    if state == "k-compare":
        ax.set_axis_off()
        for i, k in enumerate((2, 3, 4)):
            a = fig.add_axes([0.085 + i * 0.313, 0.155, 0.268, 0.66])
            frame(a, small=True)
            scatter(a, KMC[k], size=30, edge=0.6)
            a.set_title("k = %d  ·  %s" % (k, " · ".join(str(v) for v in SIZES[k])),
                        fontsize=10, fontweight="bold", color=P.INK, pad=6)
            a.set_xlabel(L("부리 길이 (mm)", "bill length (mm)"), fontsize=8,
                         color=P.MUTED, labelpad=2)
            if i > 0:
                a.set_yticklabels([])
        fig.axes[1].set_ylabel(L("부리 깊이 (mm)", "bill depth (mm)"), fontsize=8,
                               color=P.MUTED, labelpad=2)
        fig.text(0.5, 0.955, L("묶음 수 k 는 사람이 정하는 값입니다 — 같은 구름, 세 개의 답",
                               "k is a human choice - one cloud, three answers"),
                 ha="center", va="top", fontsize=9.5, fontweight="bold", color=P.INK)
        return

    ax.set_position([0.098, 0.135, 0.882, 0.79])
    frame(ax)
    ax.set_xlabel(L("부리 길이 (mm)", "bill length (mm)"), fontsize=9,
                  color=P.MUTED, labelpad=3)
    ax.set_ylabel(L("부리 깊이 (mm)", "bill depth (mm)"), fontsize=9,
                  color=P.MUTED, labelpad=3)

    if state == "distance-kmeans":
        scatter(ax, KM3)
        cent = StandardScaler().fit(X).inverse_transform(KM[3].cluster_centers_)
        for j, (cxp, cyp) in enumerate(cent):
            ax.plot([cxp], [cyp], marker="X", markersize=13, color=P.INK,
                    markeredgecolor=P.PAPER, markeredgewidth=1.4, zorder=5)
            ax.annotate("cluster_id %d" % j, (cxp, cyp), textcoords="offset points",
                        xytext=(0, 16), ha="center", fontsize=8.5, fontweight="bold",
                        color=P.INK, zorder=6)
        ax.text(0.015, 0.97, L("자: 중심까지의 거리 · 묶음 수 k = 3 (사람이 정함)",
                               "ruler: distance to centroid · k = 3 (chosen by a human)"),
                transform=ax.transAxes, ha="left", va="top", fontsize=9,
                fontweight="bold", color=P.INK)
        ax.text(0.015, 0.905, L("X = 묶음의 평균 위치(실제 점이 아님)",
                                "X = cluster mean, not a data point"),
                transform=ax.transAxes, ha="left", va="top", fontsize=8.5, color=P.MUTED)
    else:
        scatter(ax, DBL)
        for i, (x, y) in enumerate(X):
            if DBL[i] < 0:
                ax.plot([x], [y], marker="x", markersize=10, color=P.ACCENT,
                        markeredgewidth=2.4, zorder=5)
                ax.annotate(L("이상 후보", "outlier candidate"), (x, y),
                            textcoords="offset points", xytext=(0, 12), ha="center",
                            fontsize=8.5, fontweight="bold", color=P.ACCENT, zorder=6)
        ax.text(0.015, 0.97,
                L("자: 반경 0.6 안의 이웃 수 (표준화 뒤) · 묶음 수는 사람이 정하지 않음",
                  "ruler: neighbours within 0.6 after standardising · k not chosen"),
                transform=ax.transAxes, ha="left", va="top", fontsize=9,
                fontweight="bold", color=P.INK)
        ax.text(0.015, 0.905,
                L("DBSCAN eps = 0.6 · min_samples = 6 → 묶음 3개 + 이상 후보 2개",
                  "DBSCAN eps = 0.6 · min_samples = 6 -> 3 clusters + 2 candidates"),
                transform=ax.transAxes, ha="left", va="top", fontsize=8.5, color=P.MUTED)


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
    "fixture": {"km2": [int(v) for v in KM[2].labels_], "km3": KM3,
                "km4": [int(v) for v in KM[4].labels_], "db": DBL},
    "claims": [
        {"id": "k3_sizes",
         "shown_as": "k = 3 일 때 세 묶음의 크기(내림차순)",
         "js": "VIZMATH.sizes(km3)",
         "ref": "sorted([len([x for x in km3 if x==c]) for c in range(3)], reverse=True)",
         "value": 15, "tol": 1e-9, "in_asset": "15 · 15 · 15"},
        {"id": "k2_sizes",
         "shown_as": "k = 2 일 때 두 묶음의 크기(내림차순)",
         "js": "VIZMATH.sizes(km2)",
         "ref": "sorted([len([x for x in km2 if x==c]) for c in range(2)], reverse=True)",
         "value": 30, "tol": 1e-9, "in_asset": "30 · 15"},
        {"id": "k4_sizes",
         "shown_as": "k = 4 일 때 네 묶음의 크기(내림차순)",
         "js": "VIZMATH.sizes(km4)",
         "ref": "sorted([len([x for x in km4 if x==c]) for c in range(4)], reverse=True)",
         "value": 15, "tol": 1e-9, "in_asset": "15 · 15 · 9 · 6"},
        {"id": "db_outliers",
         "shown_as": "DBSCAN eps = 0.6 이 어느 묶음에도 넣지 않은 점의 수",
         "js": "VIZMATH.countOutliers(db)",
         "ref": "len([x for x in db if x < 0])",
         "value": 2, "tol": 1e-9, "in_asset": "이상 후보 2개"},
        {"id": "db_assigned",
         "shown_as": "DBSCAN 이 묶음에 넣은 점의 수",
         "js": "VIZMATH.countAssigned(db)",
         "ref": "len([x for x in db if x >= 0])",
         "value": 43, "tol": 1e-9, "in_asset": False},
        {"id": "overlap_pairs",
         "shown_as": "묶음에 들어간 43개 점에서 (KMeans 묶음, DBSCAN 묶음) 짝의 가짓수",
         "js": "VIZMATH.pairKinds(km3, db)",
         "ref": "sum([1 for a in range(3) for b in range(3) if "
                "len([i for i in range(len(db)) if db[i]==b and km3[i]==a]) > 0])",
         "value": 3, "tol": 1e-9, "in_asset": False},
        {"id": "n_points",
         "shown_as": "구름 전체의 점 수",
         "js": "km3.length",
         "ref": "len(km3)",
         "value": 45, "tol": 1e-9, "in_asset": False},
    ],
}

MATH_JS = """/* 순수 함수만 — DOM 접근 금지(mathcheck 가 node 로 단독 실행한다) */
var VIZMATH=(function(){
  function sizes(lab){
    var m={}, i;
    for(i=0;i<lab.length;i++){ if(lab[i]<0) continue; m[lab[i]]=(m[lab[i]]||0)+1; }
    return Object.keys(m).map(function(k){return m[k];}).sort(function(a,b){return b-a;});
  }
  function countOutliers(lab){ var n=0,i;
    for(i=0;i<lab.length;i++) if(lab[i]<0) n++; return n; }
  function countAssigned(lab){ return lab.length-countOutliers(lab); }
  function pairKinds(a,b){
    var seen={}, n=0, i, key;
    for(i=0;i<b.length;i++){ if(b[i]<0) continue; key=a[i]+"|"+b[i];
      if(!seen[key]){ seen[key]=1; n++; } }
    return n;
  }
  return {sizes:sizes, countOutliers:countOutliers, countAssigned:countAssigned,
          pairKinds:pairKinds};
})();"""

write2d_mpl(
    os.path.abspath(OUT),
    title="Same cloud, different similarity assumptions",
    purpose="같은 점 구름이라도 무엇을 비슷하다고 볼지(거리 중심인가 밀도인가, 묶음을 몇 개로 둘 것인가)를 사람이 바꾸면 묶음과 이상 후보가 함께 바뀐다.",
    kicker=L("1장 · 레이블이 없을 때", "ch.1 · learning without labels"),
    h1=L("묶음은 데이터가 정하지 않습니다 — 자가 정합니다",
         "the grouping is set by the ruler, not by the data"),
    states=[
        ("distance-kmeans", L("거리 중심 (KMeans)", "distance (KMeans)"),
         "부리 길이와 부리 깊이 두 축에 마흔다섯 마리가 찍혀 있고 KMeans k=3 이 만든 세 묶음이 서로 다른 색으로 칠해져 있다. 각 묶음의 평균 위치가 X 로 표시되고 cluster_id 0, 1, 2 라는 이름이 붙어 있다. 세 묶음의 크기는 각각 15다.",
         draw),
        ("density-dbscan", L("밀도 (DBSCAN)", "density (DBSCAN)"),
         "같은 마흔다섯 마리에 DBSCAN eps=0.6 을 적용한 상태다. 세 묶음의 색은 앞 상태와 같지만, 어느 묶음에도 들어가지 않은 점 두 개가 빨간 가위표와 이상 후보 라벨로 따로 표시된다.",
         draw),
        ("k-compare", L("묶음 수 비교", "how many groups"),
         "같은 구름을 k=2, k=3, k=4 로 각각 나눈 작은 그림 세 개가 나란히 있다. 세 그림의 색은 k=3 배색에 맞춰져 있다. k=2 에서는 오른쪽 두 묶음이 한 색으로 합쳐져 크기가 30과 15가 되고, k=4 에서는 왼쪽 묶음만 9와 6 두 색으로 갈리고 오른쪽 두 묶음은 색이 그대로다.",
         draw),
    ],
    legend=[
        (L("모델이 제안한 묶음", "proposed cluster"), "var(--viz-primary)"),
        ("", "var(--viz-teal)"),
        ("", "var(--viz-purple)"),
        (L("k = 4 의 넷째 묶음", "the fourth cluster at k = 4"), "var(--viz-magenta)"),
        (L("이상 후보", "outlier candidate"), "var(--viz-accent)"),
    ],
    readout=[
        (L("거리 중심 k = 3", "KMeans k = 3"), "15 · 15 · 15"),
        (L("밀도 eps = 0.6", "density eps = 0.6"),
         L("묶음 3 · 후보 2", "3 clusters · 2 candidates")),
        (L("k = 2 로 두면", "if k = 2"), "30 · 15"),
        (L("k = 4 로 두면", "if k = 4"), "15 · 15 · 9 · 6"),
    ],
    note="세 상태의 점 마흔다섯 개는 좌표까지 완전히 같습니다 &#8212; 바뀌는 것은 "
         "<b>무엇을 비슷하다고 볼 것인가</b> 하나뿐입니다. 좌표는 교육용 합성 값입니다. "
         "묶음 번호(cluster_id)에는 순서도 우열도 없어서 각 실행이 붙인 번호는 서로 "
         "무관합니다 &#8212; 그대로 두면 색이 매번 뒤바뀌어 읽을 수 없으므로, <b>모든 상태의 색을 k = 3 배색에 맞춰</b> 다시 붙였습니다(소속은 그대로입니다). 그래서 <b>색이 바뀐 점은 소속이 바뀐 점</b>입니다 &#8212; 다만 반대는 성립하지 않습니다. 색이 그대로여도 그 묶음의 크기는 달라질 수 있습니다(k = 4 에서 왼쪽 묶음은 15에서 9로 줄었습니다). 이상 후보는 어느 묶음에도 넣지 않은 점입니다.",
    math=MATH, math_js=MATH_JS, w=7.2, h=3.5, seed="numpy default_rng(7)")

_narrow(os.path.abspath(OUT))
