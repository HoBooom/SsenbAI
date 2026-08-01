#!/usr/bin/env python3
"""7.6 2026 모델 선택 — 언제 여전히 합리적인가 — frames 렌더.
viz: np-map / fit-serve-scale / score-vote-prob / model-card / evidence-ledger.
model-card 는 실측 CV 값(cell11), 나머지는 본 장 정성 비교표. 자산 텍스트는 한국어(전문어 영문 병기) — tools/viz/DESIGN.md §3-1. VIZ_LANG=en 이면 영어 원문.
실행: tools/viz/.venv/bin/python ch07-06.py
"""
import sys, os
import matplotlib
matplotlib.use("Agg")
sys.path.insert(0, "/Users/hobongs/Desktop/SsenbAI/tools/viz")
from vizstyle import CANVAS, INK, PRIMARY, PRIMARY_FILL, ORANGE, ORANGE_FILL, MUTED, FAINT, L
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyArrowPatch
import numpy as np

BASE = "/Users/hobongs/Desktop/SsenbAI/_workspace/content/ml/model-studio/visualizations/frames"
def outdir(v): d = os.path.join(BASE, v); os.makedirs(d, exist_ok=True); return d
def save(fig, v, s):
    p = os.path.join(outdir(v), s + ".webp")
    fig.savefig(p, format="webp", bbox_inches="tight", facecolor=CANVAS, dpi=110)
    plt.close(fig); print("saved", v, s)
def base_ax():
    fig, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    fig.patch.set_facecolor(CANVAS); ax.set_facecolor(CANVAS); return fig, ax

# ================= V1 np-map =================
def np_map():
    viz = "ml-07-06-np-map"
    fig, ax = base_ax()
    # regions
    ax.add_patch(Rectangle((0.15, 0.6), 0.45, 0.28, transform=ax.transAxes, fc=PRIMARY_FILL, ec=PRIMARY, lw=2.0, alpha=0.5))
    ax.text(1.5, 5.2, L("kNN\n(중소 규모 dense,\n유사 사례)", "kNN\n(small-mid dense,\nsimilar cases)"), fontsize=12, color=PRIMARY, fontweight="bold", ha="center")
    ax.add_patch(Rectangle((0.15, 0.12), 0.35, 0.4, transform=ax.transAxes, fc=ORANGE_FILL, ec=ORANGE, lw=2.0, alpha=0.5))
    ax.text(1.4, 1.9, L("kernel SVM\n(중소 규모 dense,\nmargin 경계)", "kernel SVM\n(small-mid dense,\nmargin boundary)"), fontsize=12, color=ORANGE, fontweight="bold", ha="center")
    ax.add_patch(Rectangle((0.55, 0.5), 0.4, 0.42, transform=ax.transAxes, fc="#eef7ee", ec="#2e7d32", lw=2.0, alpha=0.6))
    ax.text(7.0, 5.1, L("MultinomialNB\n(고차원 sparse 텍스트,\n빠른 갱신)", "MultinomialNB\n(high-dim sparse text,\nfast update)"), fontsize=12, color="#2e7d32", fontweight="bold", ha="center")
    # data points
    ax.scatter([1.2], [1.3], marker="*", s=460, color=INK, zorder=5)
    ax.text(1.2, 1.0, L("WDBC 569x30 dense", "WDBC 569x30 dense"), ha="center", fontsize=11, color=INK)
    ax.scatter([7.8], [6.2], marker="*", s=460, color=INK, zorder=5)
    ax.text(7.8, 6.5, L("SMS 5574 x sparse 어휘", "SMS 5574 x sparse vocab"), ha="center", fontsize=11, color=INK)
    ax.scatter([8.6], [3.0], marker="*", s=460, color=INK, zorder=5)
    ax.text(8.6, 2.7, L("임베딩 1e6 x 768 -> ANN", "embedding 1e6 x 768 -> ANN"), ha="center", fontsize=11, color=INK)
    ax.set_xlabel(L("특징 수 / 희소성  (dense -> sparse)", "feature count / sparsity  (dense -> sparse)"), fontsize=13, color=MUTED)
    ax.set_ylabel(L("표본 수 n", "sample count n"), fontsize=13, color=MUTED)
    ax.text(5, 7.4, L("n x p와 희소성이 후보를 좁힙니다 (출발점이지 확정된 경계는 아닙니다)",
                      "n x p and sparsity narrow the candidate set (a starting point, not a hard border)"),
            ha="center", fontsize=14, color=INK, fontweight="bold")
    ax.set_xlim(0, 10); ax.set_ylim(0, 7.1)
    ax.set_xticks([]); ax.set_yticks([])
    for s in ("top", "right"): ax.spines[s].set_visible(False)
    ax.spines["left"].set_color(MUTED); ax.spines["bottom"].set_color(MUTED)
    save(fig, viz, "map")

def _cards(viz, state, title, headers, rows, note):
    fig, ax = base_ax()
    ncol = len(headers)
    x0 = 2.2; w = 1.9; y0 = 1.2; rh = 0.95
    ax.text(5, 6.7, title, ha="center", fontsize=17, color=INK, fontweight="bold")
    for c, h in enumerate(headers):
        ax.text(x0 + c * w + w / 2, y0 + len(rows) * rh + 0.25, h, ha="center", fontsize=13.5, color=INK, fontweight="bold")
    palette = [PRIMARY, ORANGE, "#2e7d32"]
    for r, (name, cells) in enumerate(rows):
        yy = y0 + (len(rows) - 1 - r) * rh
        col = palette[r % 3]
        ax.text(x0 - 0.2, yy + rh / 2, name, ha="right", va="center", fontsize=13, color=col, fontweight="bold")
        for c, val in enumerate(cells):
            ax.add_patch(Rectangle((x0 + c * w, yy), w - 0.12, rh - 0.12, fc=CANVAS, ec=col, lw=1.8, joinstyle="miter"))
            ax.text(x0 + c * w + (w - 0.12) / 2, yy + (rh - 0.12) / 2, val, ha="center", va="center",
                    fontsize=12, color=INK)
    ax.text(5, 0.5, note, ha="center", fontsize=13, color=MUTED)
    ax.set_xlim(0, 10); ax.set_ylim(0, 7.1); ax.axis("off")
    save(fig, viz, state)

# ================= V2 fit-serve-scale =================
def fit_serve_scale():
    _cards("ml-07-06-fit-serve-scale", "cards",
           L("fit 비용과 serve 비용 (빨리 학습된다고 빨리 응답하지는 않습니다)",
             "fit vs serve cost (fast to fit is not fast to serve)"),
           ["fit", L("메모리", "memory"), L("질의", "query"), L("갱신", "update")],
           [("kNN", [L("저렴", "cheap"), L("전부 저장", "store all"), L("높음", "HIGH"), L("추가 쉬움", "easy add")]),
            ("MultinomialNB", [L("저렴", "cheap"), L("작음", "small"), L("저렴", "cheap"), "partial_fit"]),
            ("kernel SVM", [L("높음", "HIGH"), L("n^2 위험", "n^2 risk"), "~ #SV", L("온라인 취약", "poor online")])],
           L("kNN 비용은 질의에, SVM 비용은 학습과 support vector에 놓입니다",
             "kNN cost sits on query; SVM cost sits on fit and support vectors"))

# ================= V3 score-vote-prob =================
def score_vote_prob():
    viz = "ml-07-06-score-vote-prob"
    fig, ax = base_ax()
    ax.text(5, 6.7, L("세 출력은 서로 다른 세 가지를 뜻합니다", "three outputs mean three different things"), ha="center", fontsize=17, color=INK, fontweight="bold")
    cols = [("kNN", L("이웃 투표 VOTE", "neighbor VOTE"), L("5개 중 3개 = M", "3 of 5 = M"),
             L("비율은 확률이 아닙니다", "ratio is not probability"), PRIMARY, PRIMARY_FILL),
            ("Naive Bayes", L("사후 점수 SCORE", "posterior SCORE"), "log P(y)+sum log P(x|y)",
             L("predict_proba는 확인 필요", "predict_proba needs check"), "#2e7d32", "#eef7ee"),
            ("SVM", L("결정 점수 SCORE", "decision SCORE"), L("f(x)=+2.1  (순위)", "f(x)=+2.1  (rank)"),
             L("-> 확률은 calibration 필요", "-> calibration for probability"), ORANGE, ORANGE_FILL)]
    for i, (name, kind, ex, warn, col, fill) in enumerate(cols):
        x = 0.5 + i * 3.2
        ax.add_patch(Rectangle((x, 1.4), 2.9, 4.4, fc=fill, ec=col, lw=2.6, joinstyle="miter"))
        ax.text(x + 1.45, 5.4, name, ha="center", fontsize=16, color=col, fontweight="bold")
        ax.text(x + 1.45, 4.6, kind, ha="center", fontsize=14, color=INK, fontweight="bold")
        ax.text(x + 1.45, 3.7, ex, ha="center", fontsize=12, color=INK)
        ax.text(x + 1.45, 2.6, warn, ha="center", fontsize=11.5, color=col, fontweight="bold")
    ax.text(5, 0.7, L("0~1 범위라는 것만으로 보정된 확률이 되지는 않습니다",
                      "a 0..1 range alone does not make a calibrated probability"), ha="center",
            fontsize=13, color=MUTED)
    ax.set_xlim(0, 10); ax.set_ylim(0.3, 7.1); ax.axis("off")
    save(fig, viz, "outputs")

# ================= V4 model-card =================
def model_card():
    viz = "ml-07-06-model-card"
    data = [("kNN", 0.954, 0.017, PRIMARY, [L("질의 비용 높음", "query HIGH"), L("추가 쉬움", "easy add")]),
            ("GaussianNB", 0.926, 0.028, "#2e7d32", [L("학습 저렴", "fit cheap"), "partial_fit"]),
            ("RBF SVM", 0.967, 0.017, ORANGE, [L("학습 n^2", "fit n^2"), L("온라인 취약", "poor online")])]
    fig, ax = base_ax()
    ax.text(5, 6.7, L("같은 4-fold: 점수만이 아니라 평균 +/- 퍼짐과 비용을 함께 읽습니다",
                      "same 4-fold: read mean +/- spread with cost, not score alone"), ha="center",
            fontsize=16, color=INK, fontweight="bold")
    for i, (name, m, sd, col, attrs) in enumerate(data):
        x = 0.5 + i * 3.2
        ax.add_patch(Rectangle((x, 1.3), 2.9, 4.5, fc=CANVAS, ec=col, lw=2.6, joinstyle="miter"))
        ax.text(x + 1.45, 5.35, name, ha="center", fontsize=16, color=col, fontweight="bold")
        ax.text(x + 1.45, 4.35, "%.3f" % m, ha="center", fontsize=26, color=col, fontweight="bold")
        ax.text(x + 1.45, 3.65, "+/- %.3f" % sd, ha="center", fontsize=14, color=INK)
        ax.text(x + 1.45, 3.15, L("균형 정확도(balanced accuracy)", "balanced accuracy"), ha="center", fontsize=10.5, color=MUTED)
        for k, a in enumerate(attrs):
            ax.text(x + 1.45, 2.5 - k * 0.5, a, ha="center", fontsize=12, color=INK)
    ax.text(5, 0.7, L("점수가 가장 높다고 운영 결정이 끝나지는 않습니다",
                      "highest score does not finish the operational decision"), ha="center", fontsize=13, color=MUTED)
    ax.set_xlim(0, 10); ax.set_ylim(0.3, 7.1); ax.axis("off")
    save(fig, viz, "cards")

# ================= V5 evidence-ledger =================
def evidence_ledger():
    viz = "ml-07-06-evidence-ledger"
    fig, ax = base_ax()
    ax.text(5, 6.8, L("모델 선택 evidence ledger (탈락 이유도 기록합니다)",
                      "model-selection evidence ledger (record rejects too)"), ha="center",
            fontsize=16, color=INK, fontweight="bold")
    headers = [L("사례", "case"), L("선택", "chosen"), L("지표", "metric"), L("비용", "cost"),
               L("핵심 위험", "key risk"), L("재검토", "review")]
    rows = [
        ("WDBC", "SVM", "bal.acc 0.967", L("n^2 학습", "n^2 fit"), L("임상용 아님", "not clinical"),
         L("90일", "90d"), PRIMARY),
        ("SMS", "MultinomialNB", L("빠른 baseline", "fast baseline"), L("저렴", "cheap"), "PII / drift",
         L("30일", "30d"), "#2e7d32"),
        (L("임베딩", "embedding"), "kNN-index", "recall@k", L("ANN 메모리", "ANN memory"),
         L("encoder drift", "encoder drift"), L("30일", "30d"), ORANGE),
    ]
    x0 = 0.4; ws = [1.3, 1.9, 1.9, 1.5, 1.9, 1.0]
    xpos = [x0 + sum(ws[:i]) for i in range(len(ws))]
    for c, h in enumerate(headers):
        ax.text(xpos[c] + ws[c] / 2, 5.55, h, ha="center", fontsize=12.5, color=INK, fontweight="bold")
    for r, row in enumerate(rows):
        *cells, col = row
        yy = 4.4 - r * 1.1
        for c, val in enumerate(cells):
            ax.add_patch(Rectangle((xpos[c], yy), ws[c] - 0.08, 0.95, fc=CANVAS, ec=col, lw=1.7, joinstyle="miter"))
            ax.text(xpos[c] + ws[c] / 2, yy + 0.48, val, ha="center", va="center", fontsize=11, color=INK)
    ax.text(5, 0.7, L("같은 모델도 맥락이 다르면 선택이 달라집니다 -> 재현 가능한 기록",
                      "same model, different context -> different choice; reproducible record"), ha="center",
            fontsize=13, color=MUTED)
    ax.set_xlim(0, 10); ax.set_ylim(0.3, 7.2); ax.axis("off")
    save(fig, viz, "ledger")

if __name__ == "__main__":
    np_map(); fit_serve_scale(); score_vote_prob(); model_card(); evidence_ledger()
