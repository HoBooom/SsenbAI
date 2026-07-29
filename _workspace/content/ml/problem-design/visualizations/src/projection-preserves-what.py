"""projection-preserves-what — 2차원 지도는 원래 공간의 무엇을 지키고 무엇을 버리는가.

v3.1 이관(2026-07-29): frames(webp 3상태) → 경로 C(tools/viz/mplsvg.py).
  산점도이므로 경로 C. 손좌표 SVG로 그리면 반려 대상이다.

**데이터를 다시 만든 이유(§9 예외 — 근거를 notes.md 에 남김).**
  구 자산은 PCA·t-SNE 를 **돌리지 않았다.** "투영이 대충 이렇게 생겼을 것"이라는 위치에
  손으로 점을 뿌린 그림이었고(blob 함수로 좌표를 직접 배치), 그런데도 해설은
  "같은 원공간 이웃이 두 투영에서 얼마나 유지되는지" 를 관찰하라고 요구했다.
  화면에 이웃 유지 정도를 판단할 근거가 하나도 없었으므로(브리프 §6-2 1·4번) 손 배치를 버리고
  **실제로 계산한 투영**으로 다시 만들었다. 상태 구성 셋(PCA · t-SNE · seed 비교)과 학습 의도는
  그대로다.

데이터: 같은 절 clustering-assumptions 와 **완전히 같은 구름**에 두 열을 더한 45마리 × 4열이다.
  `np.random.default_rng(7)` 로 부리 길이·부리 깊이를 먼저 뽑고(= clustering-assumptions 와
  비트 단위로 같은 값), 이어서 날개 길이·몸무게를 뽑는다. 교육용 합성 값이며 실제 관측이 아니다.
  표준화 뒤 PCA(2) 와 t-SNE(perplexity=10, init="random") 를 실제로 돌린다.
  재현 환경: tools/viz/.venv — scikit-learn 1.9.0 · numpy 2.5.1.

표현(§9 "다시 본다"):
  · 정답 색으로 무리를 칠하지 않는다. 이 절은 정답 열이 없는 자리를 다루므로, 화면에서 색이
    가리키는 것은 **기준 개체 하나와 그 원공간 이웃 열 마리**뿐이다. 섬처럼 갈라져 보이는 것은
    좌표가 만드는 것이지 이름표가 만드는 것이 아니라는 점이 그대로 드러난다.
  · 축 눈금을 지웠다. PCA 축은 단위가 있는 양이 아니고 t-SNE 축은 값 자체에 뜻이 없다.
  · 세 상태의 캔버스 크기를 고정했다(투명 앵커 사각형).
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "..", "..", "..", "..", "..", "tools", "viz"))
import numpy as np  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402
from mplsvg import P, write2d_mpl, L  # noqa: E402
from sklearn.decomposition import PCA  # noqa: E402
from sklearn.manifold import TSNE  # noqa: E402
from sklearn.preprocessing import StandardScaler  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "projection-preserves-what.html")

K = 10          # 이웃 몇 마리를 기준으로 볼 것인가
REF = 24        # 기준 개체 — 투영에 따라 이웃이 가장 크게 흔들리는 개체 하나
SEEDS = (7, 42, 99)


def cloud4():
    rng = np.random.default_rng(7)
    ax_ = rng.normal(39.0, 1.8, 15); ay = rng.normal(18.4, 1.0, 15)
    bx = rng.normal(47.5, 2.2, 15); by = rng.normal(15.0, 0.8, 15)
    cx = rng.normal(49.0, 1.8, 15); cy = rng.normal(18.4, 0.9, 15)
    fl = np.concatenate([rng.normal(190, 6, 15), rng.normal(217, 6, 15),
                         rng.normal(196, 7, 15)])
    ms = np.concatenate([rng.normal(3700, 400, 15), rng.normal(5080, 450, 15),
                         rng.normal(3730, 380, 15)])
    return np.column_stack([np.concatenate([ax_, bx, cx]),
                            np.concatenate([ay, by, cy]), fl, ms])


X4 = cloud4()
XS = np.round(StandardScaler().fit_transform(X4), 6)
N = len(XS)

ZP = np.round(PCA(n_components=2, random_state=0).fit_transform(XS), 6)
ZT = {s: np.round(TSNE(n_components=2, perplexity=10, random_state=s,
                       init="random", max_iter=1000).fit_transform(XS), 6)
      for s in SEEDS}


def knn(M, i, k=K):
    d = ((M - M[i]) ** 2).sum(1)
    return [j for j in np.argsort(d) if j != i][:k]


def kept(M, i):
    return len(set(knn(XS, i)) & set(knn(M, i)))


def preserve(M):
    return 100.0 * sum(kept(M, i) for i in range(N)) / (K * N)


PRES = {"pca": preserve(ZP)}
PRES.update({"t%d" % s: preserve(ZT[s]) for s in SEEDS})
KEPT = {"pca": kept(ZP, REF)}
KEPT.update({"t%d" % s: kept(ZT[s], REF) for s in SEEDS})

# 본문·readout 이 주장하는 수치를 소스에서 고정한다(1·4절 선례).
assert round(PRES["pca"], 1) == 84.0, PRES
assert round(PRES["t7"], 1) == 88.0, PRES
assert round(PRES["t42"], 1) == 88.0, PRES
assert round(PRES["t99"], 1) == 87.3, PRES
assert (KEPT["pca"], KEPT["t7"], KEPT["t42"], KEPT["t99"]) == (7, 10, 9, 10), KEPT
# t-SNE 는 이웃 유지율이 서로 비슷한데도 배치가 크게 다르다 — 이 자료의 논지
assert max(abs(PRES["t%d" % a] - PRES["t%d" % b]) for a in SEEDS for b in SEEDS) < 1.0

NEIGH = set(knn(XS, REF))

COLS_LINE = L("줄이기 전 네 열: 부리 길이 · 부리 깊이 · 날개 길이 · 몸무게 (표준화 뒤)",
              "the four columns before reduction: bill length, bill depth, flipper, mass (standardised)")


def panel(ax, M, small=False):
    ax.set_facecolor("none")
    ax.set_xticks([]); ax.set_yticks([])
    for side in ("top", "right", "left", "bottom"):
        ax.spines[side].set_color(P.HAIRLINE)
        ax.spines[side].set_linewidth(1.0)
    pad = (M.max(0) - M.min(0)) * 0.12
    ax.set_xlim(M[:, 0].min() - pad[0], M[:, 0].max() + pad[0])
    ax.set_ylim(M[:, 1].min() - pad[1], M[:, 1].max() + pad[1])
    ms = 4.2 if small else 5.6
    for i in range(N):
        if i == REF or i in NEIGH:
            continue
        ax.plot([M[i, 0]], [M[i, 1]], marker="o", markersize=ms, color=P.FAINT,
                markeredgecolor=P.PAPER, markeredgewidth=0.6, zorder=2)
    for i in sorted(NEIGH):
        ax.plot([M[i, 0]], [M[i, 1]], marker="o", markersize=ms + 1.2,
                color=P.PRIMARY, markeredgecolor=P.PAPER, markeredgewidth=0.7, zorder=3)
    ax.plot([M[REF, 0]], [M[REF, 1]], marker="o", markersize=ms + 4.5,
            color=P.ACCENT, markeredgecolor=P.PAPER, markeredgewidth=1.2, zorder=4)


def draw(ax, state):
    fig = ax.figure
    fig.add_artist(Rectangle((0, 0), 1, 1, transform=fig.transFigure,
                             facecolor="none", edgecolor="none", linewidth=0))

    if state == "tsne-seeds":
        ax.set_axis_off()
        for i, s in enumerate(SEEDS):
            a = fig.add_axes([0.045 + i * 0.322, 0.155, 0.285, 0.645])
            panel(a, ZT[s], small=True)
            a.set_title("seed %d  ·  %.1f%%" % (s, PRES["t%d" % s]), fontsize=9.5,
                        fontweight="bold", color=P.INK, pad=6)
            a.text(0.5, -0.055, L("기준 개체의 이웃 %d / 10 유지",
                                  "reference keeps %d / 10") % KEPT["t%d" % s],
                   transform=a.transAxes, ha="center", va="top", fontsize=8.5,
                   color=P.MUTED)
        fig.text(0.5, 0.985,
                 L("같은 데이터·같은 방법, seed 만 다름 — 유지율은 1퍼센트포인트 안에서 같은데 배치는 매번 다릅니다",
                   "same data, same method, different seed - similar neighbour retention, different layout"),
                 ha="center", va="top", fontsize=9.5, fontweight="bold", color=P.INK)
        # 세 상태 모두 같은 줄을 갖게 한다(2026-07-29 R4 — 단일 패널 두 상태에만 있었다)
        fig.text(0.5, 0.03, COLS_LINE, ha="center", va="bottom",
                 fontsize=8.5, color=P.MUTED)
        return

    M = ZP if state == "pca" else ZT[7]
    key = "pca" if state == "pca" else "t7"
    ax.set_position([0.045, 0.075, 0.925, 0.705])
    panel(ax, M)
    head = (L("PCA — 분산이 큰 두 방향으로 눌러 편 지도",
              "PCA - flattened along the two highest-variance directions")
            if state == "pca" else
            L("t-SNE (perplexity 10 · seed 7) — 가까운 것끼리 뭉치게 만든 지도",
              "t-SNE (perplexity 10, seed 7) - built to keep near things near"))
    fig.text(0.5, 0.985, head, ha="center", va="top", fontsize=10,
             fontweight="bold", color=P.INK)
    fig.text(0.5, 0.905,
             L("전체 이웃 유지율 %.1f%% (k = 10) · 기준 개체(빨강)의 원공간 이웃 10 가운데 이 지도에서도 이웃인 것 %d",
               "neighbour retention %.1f%% (k = 10) - the reference keeps %d of its 10 original neighbours")
             % (PRES[key], KEPT[key]), ha="center", va="top", fontsize=9,
             fontweight="bold", color=P.INK)
    ax.text(0.99, 0.02, L("축 1 · 축 2 — 단위 없음", "axis 1 · axis 2 - no unit"),
            transform=ax.transAxes, ha="right", va="bottom", fontsize=8.5,
            color=P.MUTED)
    # 줄여 넣은 네 열이 무엇인지 화면에 남긴다(검수 지적 2026-07-29 — 두 열이 화면에 없었다).
    ax.text(0.01, 0.02, COLS_LINE, transform=ax.transAxes, ha="left", va="bottom",
            fontsize=8.5, color=P.MUTED)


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
    "fixture": {
        "orig": [[float(v) for v in r] for r in XS],
        "pca": [[float(v) for v in r] for r in ZP],
        "t7": [[float(v) for v in r] for r in ZT[7]],
        "t42": [[float(v) for v in r] for r in ZT[42]],
        "t99": [[float(v) for v in r] for r in ZT[99]],
        "ref": REF,
    },
    "claims": [
        {"id": "preserve_pca",
         "shown_as": "PCA 지도의 전체 이웃 유지율 (%)",
         "js": "VIZMATH.preserve(orig, pca, 10)",
         "ref": "100.0*sum([len([j for j in sorted([m for m in range(len(orig)) if m != i], "
                "key=lambda m: sum([(pca[m][t]-pca[i][t])**2 for t in range(2)]))[:10] "
                "if j in sorted([m for m in range(len(orig)) if m != i], "
                "key=lambda m: sum([(orig[m][t]-orig[i][t])**2 for t in range(4)]))[:10]]) "
                "for i in range(len(orig))])/(10*len(orig))",
         "value": 84.0, "tol": 1e-6, "in_asset": "84.0%"},
        {"id": "preserve_t7",
         "shown_as": "t-SNE(seed 7) 지도의 전체 이웃 유지율 (%)",
         "js": "VIZMATH.preserve(orig, t7, 10)",
         "ref": "100.0*sum([len([j for j in sorted([m for m in range(len(orig)) if m != i], "
                "key=lambda m: sum([(t7[m][t]-t7[i][t])**2 for t in range(2)]))[:10] "
                "if j in sorted([m for m in range(len(orig)) if m != i], "
                "key=lambda m: sum([(orig[m][t]-orig[i][t])**2 for t in range(4)]))[:10]]) "
                "for i in range(len(orig))])/(10*len(orig))",
         "value": 88.0, "tol": 1e-6, "in_asset": "88.0%"},
        {"id": "preserve_t42",
         "shown_as": "t-SNE(seed 42) 지도의 전체 이웃 유지율 (%)",
         "js": "VIZMATH.preserve(orig, t42, 10)",
         "ref": "100.0*sum([len([j for j in sorted([m for m in range(len(orig)) if m != i], "
                "key=lambda m: sum([(t42[m][t]-t42[i][t])**2 for t in range(2)]))[:10] "
                "if j in sorted([m for m in range(len(orig)) if m != i], "
                "key=lambda m: sum([(orig[m][t]-orig[i][t])**2 for t in range(4)]))[:10]]) "
                "for i in range(len(orig))])/(10*len(orig))",
         "value": 88.0, "tol": 1e-6, "in_asset": "88.0%"},
        {"id": "preserve_t99",
         "shown_as": "t-SNE(seed 99) 지도의 전체 이웃 유지율 (%)",
         "js": "VIZMATH.preserve(orig, t99, 10)",
         "ref": "100.0*sum([len([j for j in sorted([m for m in range(len(orig)) if m != i], "
                "key=lambda m: sum([(t99[m][t]-t99[i][t])**2 for t in range(2)]))[:10] "
                "if j in sorted([m for m in range(len(orig)) if m != i], "
                "key=lambda m: sum([(orig[m][t]-orig[i][t])**2 for t in range(4)]))[:10]]) "
                "for i in range(len(orig))])/(10*len(orig))",
         "value": 87.333333, "tol": 1e-5, "in_asset": "87.3%"},
        {"id": "kept_ref_pca",
         "shown_as": "PCA 지도에서 기준 개체가 지킨 원공간 이웃 수(10 중)",
         "js": "VIZMATH.kept(orig, pca, ref, 10)",
         "ref": "len([j for j in sorted([m for m in range(len(orig)) if m != ref], "
                "key=lambda m: sum([(pca[m][t]-pca[ref][t])**2 for t in range(2)]))[:10] "
                "if j in sorted([m for m in range(len(orig)) if m != ref], "
                "key=lambda m: sum([(orig[m][t]-orig[ref][t])**2 for t in range(4)]))[:10]])",
         "value": 7, "tol": 1e-9, "in_asset": False},
        {"id": "kept_ref_t7",
         "shown_as": "t-SNE(seed 7) 지도에서 기준 개체가 지킨 원공간 이웃 수(10 중)",
         "js": "VIZMATH.kept(orig, t7, ref, 10)",
         "ref": "len([j for j in sorted([m for m in range(len(orig)) if m != ref], "
                "key=lambda m: sum([(t7[m][t]-t7[ref][t])**2 for t in range(2)]))[:10] "
                "if j in sorted([m for m in range(len(orig)) if m != ref], "
                "key=lambda m: sum([(orig[m][t]-orig[ref][t])**2 for t in range(4)]))[:10]])",
         "value": 10, "tol": 1e-9, "in_asset": False},
    ],
}

MATH_JS = """/* 순수 함수만 — DOM 접근 금지(mathcheck 가 node 로 단독 실행한다) */
var VIZMATH=(function(){
  function d2(a,b){ var s=0,t; for(t=0;t<a.length;t++){ var d=a[t]-b[t]; s+=d*d; } return s; }
  function nb(M,i,k){
    var arr=[],j;
    for(j=0;j<M.length;j++) if(j!==i) arr.push([d2(M[i],M[j]), j]);
    arr.sort(function(x,y){ return x[0]-y[0]; });
    return arr.slice(0,k).map(function(p){ return p[1]; });
  }
  function kept(A,B,i,k){
    var a=nb(A,i,k), b=nb(B,i,k), n=0, x;
    for(x=0;x<a.length;x++) if(b.indexOf(a[x])>=0) n++;
    return n;
  }
  function preserve(A,B,k){
    var s=0,i; for(i=0;i<A.length;i++) s+=kept(A,B,i,k);
    return 100.0*s/(k*A.length);
  }
  return {kept:kept, preserve:preserve};
})();"""

write2d_mpl(
    os.path.abspath(OUT),
    title="What a 2-D map keeps and what it drops",
    purpose="네 열을 두 축으로 줄인 지도는 원공간의 이웃 관계를 일부만 지킨다. 그리고 t-SNE 는 seed 를 바꾸면 이웃 유지율은 거의 그대로인데 배치가 매번 달라진다.",
    kicker=L("1장 · 레이블이 없을 때", "ch.1 · learning without labels"),
    h1=L("지도는 영토가 아닙니다 — 무엇이 남았는지를 세어 봅니다",
         "the map is not the territory - count what survived"),
    states=[
        ("pca", L("PCA", "PCA"),
         "네 열을 표준화한 뒤 PCA 로 두 축에 옮긴 마흔다섯 마리의 산점도다. 기준 개체가 빨간 점, 원래 네 열 공간에서 그와 가장 가까웠던 열 마리가 파란 점이다. 전체 이웃 유지율은 84.0퍼센트이고, 기준 개체의 이웃 열 마리 가운데 일곱 마리만 이 지도에서도 이웃으로 남는다.",
         draw),
        ("tsne", L("t-SNE", "t-SNE"),
         "같은 데이터를 t-SNE 로 옮긴 산점도다. 점들이 몇 개의 뭉치로 갈라져 보인다. 전체 이웃 유지율은 88.0퍼센트로 PCA 보다 높고, 기준 개체는 열 마리를 모두 지킨다. 축에는 눈금이 없다.",
         draw),
        ("tsne-seeds", L("seed 비교", "seed comparison"),
         "같은 데이터에 t-SNE 를 seed 7, 42, 99 로 각각 돌린 작은 그림 세 개다. 이웃 유지율은 88.0, 88.0, 87.3퍼센트로 1퍼센트포인트 안에서 같은데 뭉치의 위치와 방향은 세 그림에서 모두 다르다.",
         draw),
    ],
    legend=[
        (L("기준 개체", "reference row"), "var(--viz-accent)"),
        (L("원래 네 열 공간에서의 이웃 10", "its 10 neighbours in the original 4 columns"),
         "var(--viz-primary)"),
        (L("나머지", "the rest"), "var(--viz-faint)"),
    ],
    readout=[
        (L("PCA 이웃 유지율", "PCA retention"), "84.0%"),
        (L("t-SNE seed 7", "t-SNE seed 7"), "88.0%"),
        (L("t-SNE seed 42", "t-SNE seed 42"), "88.0%"),
        (L("t-SNE seed 99", "t-SNE seed 99"), "87.3%"),
    ],
    note="이웃 유지율 = 원래 네 열 공간에서 가장 가까운 열 마리 가운데 이 지도에서도 "
         "가장 가까운 열 마리 안에 남은 비율(마흔다섯 마리 평균)입니다. 좌표는 교육용 합성 "
         "값이며 실제 관측이 아닙니다. 두 지도 모두 원래 네 열을 되돌려 주지는 못합니다 "
         "&#8212; 지도에서 원래 표로 돌아가는 길은 없습니다.",
    math=MATH, math_js=MATH_JS, w=7.2, h=3.5, seed="numpy default_rng(7) · TSNE seed 7/42/99")

_narrow(os.path.abspath(OUT))
