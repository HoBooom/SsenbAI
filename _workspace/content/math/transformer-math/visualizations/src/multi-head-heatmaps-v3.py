"""8.2 attention 패턴 2종 — DESIGN v3.1 Route C(mplsvg), 고정 fixture."""
from pathlib import Path
import math
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[5]
sys.path.insert(0, str(ROOT / "tools" / "viz"))
from fonts import L  # noqa: E402
from mplsvg import P, write2d_mpl  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402

OUT = HERE.parent
TOK1 = ["The", "cat", "sat", "then", "it", "slept"]
TOK2 = ["cat", "ate", "fish", "then", "it", "slept"]


def softmax_rows(a):
    a = np.asarray(a, float)
    e = np.exp(a - a.max(axis=1, keepdims=True))
    return e / e.sum(axis=1, keepdims=True)


pos = 2.4 * np.array([[math.cos(.6 * i), math.sin(.6 * i)] for i in range(6)])
sem = 2.4 * np.array([[.30, .30], [1, .10], [.10, 1], [.35, .35], [.95, .15], [.15, .95]])
W_LOCAL = softmax_rows(pos @ pos.T / math.sqrt(2))
W_MEANING = softmax_rows(sem @ sem.T / math.sqrt(2))

SA = np.array([[-1.5 * abs(i - j) for j in range(6)] for i in range(6)], float)
SB = np.zeros((6, 6)); SC = np.zeros((6, 6))
for i in range(6):
    SB[i, i] = 2; SC[i, i] = 2
SB[4, 0] = 4; SB[3, :] = 0
SC[1, 2] = 4.2; SC[5, 4] = 3.6
WA, WB, WC = softmax_rows(SA), softmax_rows(SB), softmax_rows(SC)


def shade(v):
    if v >= .55: return P.PRIMARY_DEEP, P.PAPER
    if v >= .30: return P.PRIMARY, P.PAPER
    if v >= .12: return P.PRIMARY_SOFT, P.INK
    return P.PAPER, P.MUTED


def draw_matrix(ax, W, tokens, highlights=()):
    ax.set_xlim(-1.65, 6.45); ax.set_ylim(-1.35, 6.5); ax.set_aspect("equal"); ax.axis("off")
    for j, tok in enumerate(tokens):
        ax.text(j + .5, 6.18, tok, ha="center", va="center", color=P.MUTED, fontsize=9.4, fontweight="bold")
        ax.text(-.18, 5.5 - j, tok, ha="right", va="center", color=P.MUTED, fontsize=9.4, fontweight="bold")
    ax.text(3, 6.48, L("참조받는 토큰 key", "key attended to"), ha="center", color=P.MUTED, fontsize=9.8)
    ax.text(-1.35, 3, L("질문 토큰\nquery", "query token"), ha="center", va="center", color=P.MUTED, fontsize=9.8)
    for i in range(6):
        for j in range(6):
            face, tcol = shade(float(W[i, j]))
            edge = P.ORANGE if (i, j) in highlights else P.HAIRLINE
            lw = 2.5 if (i, j) in highlights else 1.1
            ax.add_patch(Rectangle((j, 5-i), 1, 1, facecolor=face, edgecolor=edge, linewidth=lw))
            ax.text(j+.5, 5.5-i, f"{W[i,j]:.2f}", ha="center", va="center", color=tcol,
                    fontsize=9.2, fontweight="bold" if W[i,j] >= .12 else "normal")
    ax.text(3, -.62, L("각 행의 합 = 1.00", "each row sums to 1.00"), ha="center", color=P.INK, fontsize=10.2, fontweight="bold")


def pattern_draw(which):
    def draw(ax, state):
        draw_matrix(ax, W_LOCAL if which == "head-1" else W_MEANING, TOK1,
                    highlights=() if which == "head-1" else ((4, 1), (2, 5), (5, 2)))
    return draw


def roles_draw(which):
    def draw(ax, state):
        W = {"head-a": WA, "head-b": WB, "head-c": WC}[which]
        hl = {"head-a": (), "head-b": ((4, 0),), "head-c": ((1, 2), (5, 4))}[which]
        draw_matrix(ax, W, TOK2, highlights=hl)
    return draw


MATH_JS = """var VIZMATH=(function(){
  function flat(a){return a.reduce(function(o,r){return o.concat(r);},[]);}
  function softmax(s){return s.map(function(r){var m=Math.max.apply(null,r),e=r.map(function(v){return Math.exp(v-m);}),z=e.reduce(function(a,b){return a+b;},0);return e.map(function(v){return v/z;});});}
  function attention(x){var d=Math.sqrt(x[0].length),s=x.map(function(q){return x.map(function(k){return q.reduce(function(a,v,i){return a+v*k[i];},0)/d;});});return softmax(s);}
  return{flat:flat,softmax:softmax,attention:attention};})();"""


def pattern_spec():
    fixture = {"X0": pos.tolist(), "X1": sem.tolist()}
    ref = ("(lambda S: [exp(S[i,j]-max([S[i,k] for k in range(S.cols)]))/"
           "sum([exp(S[i,k]-max([S[i,t] for t in range(S.cols)])) for k in range(S.cols)]) "
           "for i in range(S.rows) for j in range(S.cols)])"
           "(Matrix({x})*Matrix({x}).T/sqrt(2))")
    return {"kind": "numeric", "fixture": fixture, "claims": [
        {"id": "head0-cells-from-dot-product", "shown_as": "head 0 weights from scaled dot product",
         "js": "VIZMATH.flat(VIZMATH.attention(X0))", "ref": ref.format(x="X0"), "tol": 1e-9, "in_asset": False},
        {"id": "head1-cells-from-dot-product", "shown_as": "head 1 weights from scaled dot product",
         "js": "VIZMATH.flat(VIZMATH.attention(X1))", "ref": ref.format(x="X1"), "tol": 1e-9, "in_asset": False},
    ]}


def roles_spec():
    fixture = {"SA": SA.tolist(), "SB": SB.tolist(), "SC": SC.tolist()}
    ref = ("(lambda S: [exp(S[i][j]-max(S[i]))/sum([exp(v-max(S[i])) for v in S[i]]) "
           "for i in range(len(S)) for j in range(len(S[i]))])({s})")
    return {"kind": "numeric", "fixture": fixture, "claims": [
        {"id": name.lower()+"-cells-from-softmax", "shown_as": name+" weights from row softmax",
         "js": f"VIZMATH.flat(VIZMATH.softmax({name}))", "ref": ref.format(s=name),
         "tol": 1e-9, "in_asset": False} for name in ("SA", "SB", "SC")
    ]}


write2d_mpl(
    str(OUT / "multi-head-pattern-states.html"),
    title=L("같은 입력에서 나타난 두 attention 패턴", "Two attention patterns from the same input"),
    purpose="같은 문장과 같은 attention 공식이 표현 부분공간에 따라 다른 가중치 패턴을 만들 수 있음을 비교",
    kicker=L("multi-head · 패턴 비교", "multi-head pattern comparison"),
    h1=L("같은 문장도 head가 보는 표현 부분공간에 따라 패턴이 달라집니다", "The same sentence can yield different patterns across representation subspaces"),
    states=[
        ("head-1", "head 0 — 인접 토큰에 집중(국소)", L("head 0에서 대각선 주변이 진한 국소 attention 패턴", "head 0 local attention pattern around the diagonal"), pattern_draw("head-1")),
        ("head-2", "head 1 — 의미 짝에 집중(it→cat 등)", L("head 1에서 멀리 떨어진 의미 짝 칸이 강조된 attention 패턴", "head 1 attention pattern highlighting distant semantic pairs"), pattern_draw("head-2")),
    ],
    readout=[(L("입력", "input"), "The cat sat then it slept"), (L("행", "rows"), "query"), (L("열", "columns"), "key")],
    note=L("이 두 패턴은 가능한 학습 결과의 예시입니다. 모든 head가 사람이 이름 붙일 수 있는 역할로 분화한다는 뜻은 아닙니다.",
           "These are possible learned patterns, not a guarantee that every head has a human-readable role."),
    math=pattern_spec(), math_js=MATH_JS, seed="fixed-two-subspaces", w=6.6, h=5.8)

write2d_mpl(
    str(OUT / "multi-head-roles-states.html"),
    title=L("세 가지 attention 패턴 후보", "Three candidate attention patterns"),
    purpose="동일 문장에서 관찰될 수 있는 국소·대명사·논항 attention 패턴을 후보 예시로 비교",
    kicker=L("multi-head · 후보 자산", "multi-head candidate asset"),
    h1=L("관찰 가능한 패턴은 다양하지만 역할이 자동 보장되지는 않습니다", "Observable patterns vary, but roles are not automatically guaranteed"),
    states=[
        ("head-a", "head A — 인접 관계", L("대각선 주변이 진한 인접 관계 패턴", "adjacency pattern around the diagonal"), roles_draw("head-a")),
        ("head-b", "head B — 대명사→명사", L("it 행에서 cat 열이 강조된 대명사 참조 패턴", "pronoun reference pattern with it attending to cat"), roles_draw("head-b")),
        ("head-c", "head C — 동사→논항", L("동사 행에서 관련 논항 열이 강조된 패턴", "verb-to-argument attention pattern"), roles_draw("head-c")),
    ],
    readout=[(L("입력", "input"), "cat ate fish then it slept"), (L("해석", "interpretation"), L("가능한 사례", "possible example"))],
    note=L("해석 가능한 칸을 관찰할 수는 있지만, 학습된 모든 head가 이런 역할을 하나씩 맡는다고 단정할 수는 없습니다.",
           "Interpretable cells can appear, but not every learned head is guaranteed to take one such role."),
    math=roles_spec(), math_js=MATH_JS, seed="fixed-three-patterns", w=6.6, h=5.8)
