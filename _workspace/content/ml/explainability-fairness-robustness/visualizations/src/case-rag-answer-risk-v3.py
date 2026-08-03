"""ML 15.11 — recall@5 by retrieval config and query language (path C, mplsvg).

Purpose: the learner compares three retrieval configurations on the only question that
matters before generation — did the required evidence document actually arrive in the
top 5 — and sees that the average hides a language slice.

Values are the measured output of the 15.11 practice cell over
data/rag_retrieval_eval.csv (60 queries x 3 configs). Nothing here is estimated.
Rebuild:
    tools/viz/.venv/bin/python _workspace/content/ml/explainability-fairness-robustness/visualizations/src/case-rag-answer-risk-v3.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[5]
sys.path.insert(0, str(ROOT / "tools" / "viz"))
from mplsvg import P, write2d_mpl, L  # noqa: E402

OUT = str(HERE.parent / "case-rag-answer-risk-v3.html")

CONFIGS = ["bm25", "dense", "dense_rerank"]
# measured hit counts / group sizes from data/rag_retrieval_eval.csv
HITS = {"all": [31, 49, 53], "ko": [26, 34, 35], "en": [5, 15, 18]}
SIZES = {"all": 60, "ko": 37, "en": 23}
SERIES = [
    ("all", L("전체 60건", "all 60"), P.PRIMARY),
    ("ko", L("한국어 37건", "Korean 37"), P.TEAL),
    ("en", L("영어 23건", "English 23"), P.ORANGE),
]


def draw(ax, state):
    width = 0.26
    for index, (key, _label, color) in enumerate(SERIES):
        xs = [i + (index - 1) * width for i in range(len(CONFIGS))]
        ys = [HITS[key][i] / SIZES[key] for i in range(len(CONFIGS))]
        ax.bar(xs, ys, width=width * 0.92, color=color, edgecolor=color, linewidth=0.0)
        for x, y in zip(xs, ys):
            ax.annotate(f"{y:.3f}", (x, y + 0.018), ha="center", va="bottom",
                        fontsize=8.2, color=P.INK, fontweight="bold")
    ax.set_xticks(range(len(CONFIGS)))
    ax.set_xticklabels(CONFIGS, fontsize=10, color=P.INK)
    ax.set_ylim(0.0, 1.12)
    ax.set_yticks([0.0, 0.25, 0.5, 0.75, 1.0])
    ax.set_ylabel(L("recall@5 (근거 문서 적중률)", "recall@5"), fontsize=10, color=P.MUTED)
    ax.tick_params(axis="y", labelsize=9, colors=P.MUTED)
    ax.grid(axis="y", color=P.HAIRLINE, linewidth=0.8)
    ax.set_axisbelow(True)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color(P.HAIRLINE)


MATH = {
    "kind": "numeric",
    "fixture": {"hits_en": [5, 15, 18], "hits_ko": [26, 34, 35], "n_en": 23, "n_ko": 37},
    "claims": [
        {"id": "recall-en-bm25", "shown_as": "영어 bm25 recall@5",
         "js": "VIZMATH.recall(hits_en[0], n_en)", "ref": "Rational(hits_en[0], n_en)",
         "value": 0.21739130434782608, "tol": 5e-04, "in_asset": "0.217"},
        {"id": "recall-ko-bm25", "shown_as": "한국어 bm25 recall@5",
         "js": "VIZMATH.recall(hits_ko[0], n_ko)", "ref": "Rational(hits_ko[0], n_ko)",
         "value": 0.7027027027027027, "tol": 5e-04, "in_asset": "0.703"},
        {"id": "recall-en-rerank", "shown_as": "영어 dense_rerank recall@5",
         "js": "VIZMATH.recall(hits_en[2], n_en)", "ref": "Rational(hits_en[2], n_en)",
         "value": 0.782608695652174, "tol": 5e-04, "in_asset": "0.783"},
        {"id": "gap-rerank", "shown_as": "dense_rerank의 한국어-영어 격차",
         "js": "VIZMATH.recall(hits_ko[2], n_ko) - VIZMATH.recall(hits_en[2], n_en)",
         "ref": "Rational(hits_ko[2], n_ko) - Rational(hits_en[2], n_en)",
         "value": 0.16332046332046332, "tol": 5e-04, "in_asset": "0.163"},
    ],
}
MATH_JS = """var VIZMATH=(function(){
function recall(h,n){return h/n;}
return {recall:recall};
})();"""

write2d_mpl(
    OUT,
    title="검색 설정과 언어별 recall@5",
    purpose="compare three retrieval configurations on whether the required evidence document reached the top 5, and expose the Korean-English slice the average hides",
    kicker="검색 품질",
    h1="검색 설정과 언어별 recall@5",
    states=[("recall", L("recall@5", "recall@5"), "검색 설정과 언어별 recall@5 막대그래프", draw)],
    legend=[(label, {"all": "var(--viz-primary)", "ko": "var(--viz-teal)",
                     "en": "var(--viz-orange)"}[key]) for key, label, _ in SERIES],
    readout=[(L("전체 최고 recall@5", "best recall@5"), "0.883"),
             (L("한국어 · 영어 격차", "ko - en gap"), "0.163"),
             (L("평가 질문 수", "queries"), "60")],
    note="reranker까지 붙인 설정도 영어 질문에서는 0.783입니다. 격차 0.163은 평균 0.883 안에서 보이지 않습니다.",
    math=MATH, math_js=MATH_JS, w=7.0, h=3.2, seed="n/a",
)
