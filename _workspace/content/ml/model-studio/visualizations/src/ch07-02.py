#!/usr/bin/env python3
"""7.2 kNN 사례 — 차원의 저주·검색 비용·임베딩 이웃 — frames 렌더.
viz: distance-strip / signal-noise-dims / exact-cost-ledger / exact-vs-approx / embedding-contract.
자산 텍스트는 한국어(전문어 영문 병기) — tools/viz/DESIGN.md §3-1. VIZ_LANG=en 이면 영어 원문. 실행: tools/viz/.venv/bin/python ch07-02.py
"""
import sys, os
import matplotlib
matplotlib.use("Agg")
sys.path.insert(0, "/Users/hobongs/Desktop/SsenbAI/tools/viz")
from vizstyle import CANVAS, INK, PRIMARY, PRIMARY_FILL, ORANGE, ORANGE_FILL, MUTED, FAINT, L
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyArrowPatch
import numpy as np
from sklearn.datasets import load_breast_cancer
from sklearn.preprocessing import StandardScaler

BASE = "/Users/hobongs/Desktop/SsenbAI/_workspace/content/ml/model-studio/visualizations/frames"
def outdir(v): d = os.path.join(BASE, v); os.makedirs(d, exist_ok=True); return d
def save(fig, v, s):
    p = os.path.join(outdir(v), s + ".webp")
    fig.savefig(p, format="webp", bbox_inches="tight", facecolor=CANVAS, dpi=110)
    plt.close(fig); print("saved", v, s)
def base_ax():
    fig, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    fig.patch.set_facecolor(CANVAS); ax.set_facecolor(CANVAS); return fig, ax

X, _ = load_breast_cancer(return_X_y=True)
Z = StandardScaler().fit_transform(X); q = Z[0]

# ================= V1 distance-strip =================
def distance_strip():
    viz = "ml-07-02-distance-strip"
    fig, ax = base_ax()
    rng = np.random.RandomState(0)
    rows = [(2, 6.0), (10, 3.6), (30, 1.2)]
    xmax = 20
    for dims, yc in rows:
        dist = np.linalg.norm(Z[1:, :dims] - q[:dims], axis=1)
        near = dist.min(); med = np.median(dist); ratio = near / med
        jit = yc + (rng.rand(len(dist)) - 0.5) * 0.7
        ax.scatter(dist, jit, s=14, color=FAINT, zorder=2, edgecolor="none")
        ax.scatter([near], [yc], s=200, marker="v", color=PRIMARY, zorder=4, edgecolor=CANVAS, linewidth=1.2)
        ax.scatter([med], [yc], s=200, marker="D", color=ORANGE, zorder=4, edgecolor=CANVAS, linewidth=1.2)
        ax.plot([near, med], [yc - 0.55, yc - 0.55], color=INK, lw=2.0, zorder=3)
        ax.text(-0.5, yc, r"$p=%d$" % dims, ha="right", va="center", fontsize=17, color=INK, fontweight="bold")
        ax.text(xmax * 0.62, yc + 0.55,
                L(r"최근접 %.2f  중앙값 %.2f   비율 %.3f", r"nearest %.2f  median %.2f   ratio %.3f") % (near, med, ratio),
                fontsize=13, color=PRIMARY if ratio < 0.35 else ORANGE, fontweight="bold", va="center")
    ax.scatter([], [], marker="v", s=140, color=PRIMARY, label=L("최근접", "nearest"))
    ax.scatter([], [], marker="D", s=140, color=ORANGE, label=L("중앙값", "median"))
    ax.legend(loc="lower right", fontsize=13, framealpha=0.9, edgecolor=FAINT)
    ax.text(xmax / 2, 7.4, L("p가 커지면 최근접/중앙값 비율이 1에 가까워집니다",
                             "as p grows, nearest/median ratio rises toward 1"), ha="center",
            fontsize=18, color=INK, fontweight="bold")
    ax.set_xlim(-3.5, xmax); ax.set_ylim(0.0, 8.0)
    ax.set_yticks([]);
    for s in ("top", "right", "left"): ax.spines[s].set_visible(False)
    ax.set_xlabel(L("질의점(row 0)까지 표준화한 거리", "standardized distance from query (row 0)"), fontsize=13, color=MUTED)
    ax.tick_params(length=0)
    save(fig, viz, "strip")

# ================= V2 signal-noise-dims =================
def signal_noise():
    viz = "ml-07-02-signal-noise-dims"
    # 6 points, 2 signal dims (fixed schematic) + 8 fixed noise dims
    P = np.array([[0., 0.], [0.5, 0.2], [0.3, 0.9], [-0.7, 0.5], [1.6, 1.2], [0.4, -1.0]])
    noise = np.array([  # 6 x 8 fixed noise coordinates
        [0, 0, 0, 0, 0, 0, 0, 0],
        [0.9, -0.8, 0.7, 0.6, -0.9, 0.8, -0.7, 0.9],
        [0.1, 0.2, -0.1, 0.0, 0.1, -0.2, 0.1, 0.0],
        [0.2, -0.1, 0.1, -0.2, 0.0, 0.1, -0.1, 0.2],
        [-0.1, 0.0, 0.1, 0.0, -0.1, 0.1, 0.0, -0.1],
        [0.3, -0.2, 0.2, -0.3, 0.2, -0.2, 0.3, -0.2],
    ])
    def ranks(mat):
        d = np.linalg.norm(mat[1:] - mat[0], axis=1)
        o = (np.argsort(d) + 1).tolist()
        return d, o
    d_s, o_s = ranks(P)
    full = np.hstack([P, noise])
    d_f, o_f = ranks(full)
    print("signal ranks", o_s, "full ranks", o_f)
    for state, (dd, oo, title, use_noise) in {
        "signal": (d_s, o_s, L("신호 축 2개만", "2 signal axes only"), False),
        "with-noise": (d_f, o_f, L("신호 축 2개 + 고정 잡음 축 8개", "2 signal + 8 fixed noise axes"), True)}.items():
        fig, ax = base_ax()
        # scatter signal plane (points 1..5) with query
        ax.scatter([P[0, 0]], [P[0, 1]], marker="*", s=520, color=INK, zorder=5, edgecolor=CANVAS, linewidth=1.2)
        for i in range(1, 6):
            ax.scatter([P[i, 0]], [P[i, 1]], s=230, facecolor=PRIMARY_FILL, edgecolor=PRIMARY, linewidth=2.4, zorder=4)
            ax.text(P[i, 0] + 0.06, P[i, 1] + 0.06, str(i), fontsize=13, color=PRIMARY, fontweight="bold")
        ax.text(P[0, 0], P[0, 1] - 0.2, L("질의점", "query"), ha="center", va="top", fontsize=12, color=INK, fontweight="bold")
        ax.text(0.35, 1.72, title, ha="center", fontsize=18, color=INK, fontweight="bold")
        # rank table
        tx = 2.6
        ax.text(tx, 1.5, L("거리 순위 (가까움 -> 멂)", "distance rank (near -> far)"), fontsize=14, color=INK, fontweight="bold")
        for k, cid in enumerate(oo):
            changed = use_noise and (o_s.index(cid) != o_f.index(cid))
            col = ORANGE if changed else MUTED
            ax.text(tx, 1.1 - k * 0.34, L("#%d   점 %d   d=%.2f", "#%d   point %d   d=%.2f") % (k + 1, cid, dd[cid - 1]),
                    fontsize=14, color=col, fontweight="bold" if changed else "normal")
        if use_noise:
            ax.text(tx, 1.1 - 5 * 0.34 - 0.15, L("주황 = 잡음 때문에 순위가 바뀜", "orange = rank shifted by noise"), fontsize=12, color=ORANGE)
        ax.set_xlim(-1.4, 5.2); ax.set_ylim(-1.4, 2.0); ax.set_aspect("equal"); ax.axis("off")
        save(fig, viz, state)

# ================= V3 exact-cost-ledger =================
def exact_cost_ledger():
    viz = "ml-07-02-exact-cost-ledger"
    fig, ax = base_ax()
    ax.text(5, 6.7, L(r"exact 검색 비용  $=$  질의 수 $\times$ 행 수 $\times$ 차원 수",
                      r"exact search cost  $=$  queries $\times$ rows $\times$ dims"), ha="center",
            fontsize=19, color=INK, fontweight="bold")
    cards = [
        (L("WDBC (이 레슨)", "WDBC (this lesson)"), 1, 569, 30, PRIMARY, PRIMARY_FILL),
        (L("임베딩 저장소", "embedding store"), 1000, 1000000, 768, ORANGE, ORANGE_FILL),
    ]
    for r, (name, qn, rows, dims, col, fill) in enumerate(cards):
        y0 = 4.2 - r * 2.4
        ax.add_patch(Rectangle((0.6, y0), 8.8, 1.8, fc=fill, ec=col, lw=2.6, joinstyle="miter"))
        ax.text(1.0, y0 + 1.45, name, fontsize=16, color=col, fontweight="bold")
        ax.text(1.0, y0 + 0.85, L("질의 %s   행 %s   차원 %s", "queries %s   rows %s   dims %s") % (f"{qn:,}", f"{rows:,}", f"{dims:,}"),
                fontsize=13, color=INK)
        ops = qn * rows * dims
        mb = rows * dims * 8 / 1024 ** 2
        ax.text(1.0, y0 + 0.30, L("거리 계산 %s회     행렬 %.1f MB", "distance evals %s     matrix %.1f MB") % (f"{ops:,}", mb),
                fontsize=13, color=col, fontweight="bold")
    ax.text(5, 0.4, L("서빙 검색 비용이 모델 학습 비용보다 먼저 지배할 수 있습니다",
                      "serving search can dominate cost long before model fit does"), ha="center",
            fontsize=13, color=MUTED)
    ax.set_xlim(0, 10); ax.set_ylim(0, 7.2); ax.axis("off")
    save(fig, viz, "ledger")

# ================= V4 exact-vs-approx =================
def exact_vs_approx():
    viz = "ml-07-02-exact-vs-approx"
    fig, ax = base_ax()
    def lane(x0, title, col, fill, steps, foot):
        ax.add_patch(Rectangle((x0, 0.8), 4.0, 5.6, fc=CANVAS, ec=col, lw=2.4, joinstyle="miter"))
        ax.text(x0 + 2.0, 6.05, title, ha="center", fontsize=17, color=col, fontweight="bold")
        for i, s in enumerate(steps):
            yy = 5.2 - i * 1.05
            ax.add_patch(Rectangle((x0 + 0.4, yy - 0.35), 3.2, 0.72, fc=fill, ec=col, lw=1.8, joinstyle="miter"))
            ax.text(x0 + 2.0, yy, s, ha="center", va="center", fontsize=12.5, color=INK)
            if i < len(steps) - 1:
                ax.annotate("", xy=(x0 + 2.0, yy - 0.55), xytext=(x0 + 2.0, yy - 0.35),
                            arrowprops=dict(arrowstyle="-|>", color=col, lw=1.8))
        ax.text(x0 + 2.0, 1.05, foot, ha="center", fontsize=12, color=col, fontweight="bold")
    lane(0.6, L("exact (전수 비교)", "exact (brute force)"), PRIMARY, PRIMARY_FILL,
         [L("569행 전부 비교", "compare ALL 569 rows"), L("거리로 정렬", "sort by distance"),
          "top-k = [0,77,25,108]"],
         L("recall 1.00 | 느림", "recall 1.00 | slower"))
    lane(5.4, L("approximate (ANN, 근사)", "approximate (ANN)"), ORANGE, ORANGE_FILL,
         [L("일부 bucket만 탐색", "probe a few buckets"), L("후보 집합 (부분집합)", "candidate set (subset)"),
          "rerank -> top-k [0,77,108]"],
         L("recall 0.75 | 빠름", "recall 0.75 | faster"))
    ax.annotate("", xy=(5.3, 3.6), xytext=(4.7, 3.6), arrowprops=dict(arrowstyle="-|>", color=MUTED, lw=2.0))
    ax.text(5.0, 3.85, L("교환", "trade"), ha="center", fontsize=11, color=MUTED)
    ax.text(5.0, 6.85, L("ANN은 분류기가 아니라 후보 검색 전략입니다",
                         "ANN is a candidate-search strategy, not a classifier"), ha="center",
            fontsize=15, color=INK, fontweight="bold")
    ax.text(5.0, 0.35, L("빠른 경로는 이웃 id 25를 놓칠 수 있습니다 (recall 격차)",
                         "fast path may miss neighbor id 25 (recall gap)"), ha="center", fontsize=12, color=ORANGE)
    ax.set_xlim(0, 10); ax.set_ylim(0, 7.2); ax.axis("off")
    save(fig, viz, "paths")

# ================= V5 embedding-contract =================
def embedding_contract():
    viz = "ml-07-02-embedding-contract"
    fig, ax = base_ax()
    ax.text(5, 6.6, L("임베딩 검색 계약 사슬", "embedding search contract chain"), ha="center", fontsize=19, color=INK, fontweight="bold")
    steps = [(L("encoder\n버전", "encoder\nversion"), "e5-v2"), (L("정규화", "normalize"), "L2 unit"),
             ("metric", "cosine"), (L("색인", "index"), "HNSW v7"),
             ("rerank", L("exact top-k 재정렬", "exact top-k"))]
    n = len(steps); w = 1.68; gap = 0.24; x = 0.5
    for i, (name, val) in enumerate(steps):
        col = PRIMARY if i % 2 == 0 else ORANGE
        fill = PRIMARY_FILL if i % 2 == 0 else ORANGE_FILL
        ax.add_patch(Rectangle((x, 3.4), w, 1.5, fc=fill, ec=col, lw=2.4, joinstyle="miter"))
        ax.text(x + w / 2, 4.35, name, ha="center", va="center", fontsize=13.5, color=col, fontweight="bold")
        ax.text(x + w / 2, 3.7, val, ha="center", va="center", fontsize=11.5, color=INK)
        if i < n - 1:
            ax.annotate("", xy=(x + w + gap, 4.15), xytext=(x + w, 4.15),
                        arrowprops=dict(arrowstyle="-|>", color=MUTED, lw=2.0))
        x += w + gap
    ax.text(5, 2.4, L("사슬 한 곳만 바뀌어도  ->  이웃이 달라집니다",
                      "change any link  ->  neighbors change"), ha="center", fontsize=15, color=INK, fontweight="bold")
    ax.text(5, 1.7, L("index drift(재구축 필요)는 data drift와 다릅니다",
                      "index drift (rebuild needed) is distinct from data drift"), ha="center", fontsize=13, color=MUTED)
    ax.text(5, 1.1, L("벡터만 저장해서는 검색의 의미를 재현할 수 없습니다",
                      "storing vectors alone cannot reproduce the search meaning"), ha="center", fontsize=13, color=ORANGE, fontweight="bold")
    ax.set_xlim(0, 10); ax.set_ylim(0.6, 7.2); ax.axis("off")
    save(fig, viz, "chain")

if __name__ == "__main__":
    distance_strip(); signal_noise(); exact_cost_ledger(); exact_vs_approx(); embedding_contract()
