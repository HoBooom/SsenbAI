#!/usr/bin/env python3
"""7.1 kNN 거리·스케일·이웃 투표 — frames 렌더 (content-schema §6.1).

viz: distance-circle / scale-rank-slope / uniform-vs-weighted / vote-to-confusion.
(k-vote 는 결정론 SVG interactive — ml-07-01-k-vote.html)
팔레트·규칙: tools/viz/vizstyle.py, math-track §4~§5.
자산 텍스트는 한국어(전문어 영문 병기) — tools/viz/DESIGN.md §3-1. VIZ_LANG=en 이면 영어 원문.
클래스 색: M(malignant,0)=ORANGE, B(benign,1)=PRIMARY. 실행: tools/viz/.venv/bin/python ch07-01.py
"""
import sys, os
import matplotlib
matplotlib.use("Agg")
sys.path.insert(0, "/Users/hobongs/Desktop/SsenbAI/tools/viz")
from vizstyle import CANVAS, INK, PRIMARY, PRIMARY_FILL, ORANGE, ORANGE_FILL, MUTED, FAINT, L
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle
import numpy as np
from sklearn.datasets import load_breast_cancer
from sklearn.preprocessing import StandardScaler

BASE = "/Users/hobongs/Desktop/SsenbAI/_workspace/content/ml/model-studio/visualizations/frames"

def outdir(viz):
    d = os.path.join(BASE, viz); os.makedirs(d, exist_ok=True); return d

def save(fig, viz, state):
    p = os.path.join(outdir(viz), state + ".webp")
    fig.savefig(p, format="webp", bbox_inches="tight", facecolor=CANVAS, dpi=110)
    plt.close(fig); print("saved", viz, state)

def base_ax():
    fig, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    fig.patch.set_facecolor(CANVAS); ax.set_facecolor(CANVAS)
    return fig, ax

# ---------- data ----------
X, y = load_breast_cancer(return_X_y=True)
Z = StandardScaler().fit_transform(X)
q = Z[0, :2]
d2 = np.linalg.norm(Z[:, :2] - q, axis=1)
# real neighbourhood: 4 nearest malignant(0) + 4 nearest benign(1), excluding self
order = np.argsort(d2)
mal = [i for i in order if y[i] == 0 and i != 0][:4]
ben = [i for i in order if y[i] == 1][:4]
NB = mal + ben  # 8 real rows

# ================= V1 distance-circle =================
def distance_circle():
    viz = "ml-07-01-distance-circle"
    radii = {"r-small": 1.6, "r-mid": 2.4, "r-large": 3.2}
    for state, R in radii.items():
        fig, ax = base_ax()
        # circles (three faint rings + active ring)
        for rr in (1.6, 2.4, 3.2):
            ax.add_patch(Circle(q, rr, fill=False, ec=FAINT, lw=1.6, ls=(0, (4, 4)), zorder=1))
        ax.add_patch(Circle(q, R, fill=True, fc=PRIMARY_FILL, ec=PRIMARY, lw=2.6, alpha=0.35, zorder=1))
        # query
        ax.scatter([q[0]], [q[1]], marker="*", s=620, color=INK, zorder=5, edgecolor=CANVAS, linewidth=1.5)
        ax.text(q[0], q[1] - 0.32, L("질의점 (row 0)", "query (row 0)"), ha="center", va="top", fontsize=13,
                color=INK, fontweight="bold")
        for i in NB:
            inside = np.linalg.norm(Z[i, :2] - q) <= R
            col = ORANGE if y[i] == 0 else PRIMARY
            mk = "o" if y[i] == 0 else "s"
            face = col if inside else CANVAS
            ax.scatter([Z[i, 0]], [Z[i, 1]], marker=mk, s=260, facecolor=face, edgecolor=col,
                       linewidth=2.6, zorder=4)
            ax.text(Z[i, 0] + 0.12, Z[i, 1] + 0.12, str(i), fontsize=12, color=col, fontweight="bold")
        n_in = sum(1 for i in NB if np.linalg.norm(Z[i, :2] - q) <= R)
        ax.text(q[0], 3.15, L(r"$r = %.1f$   (원 안: %d)", r"$r = %.1f$   (inside: %d)") % (R, n_in), ha="center", va="center",
                fontsize=20, color=PRIMARY, fontweight="bold")
        # legend
        ax.scatter([], [], marker="o", s=200, facecolor=CANVAS, edgecolor=ORANGE, linewidth=2.6, label=L("클래스 M", "class M"))
        ax.scatter([], [], marker="s", s=200, facecolor=CANVAS, edgecolor=PRIMARY, linewidth=2.6, label=L("클래스 B", "class B"))
        ax.legend(loc="lower right", fontsize=13, framealpha=0.9, edgecolor=FAINT)
        ax.set_xlim(q[0] - 4.0, q[0] + 4.0); ax.set_ylim(q[1] - 1.2, q[1] + 5.6)
        ax.set_aspect("equal"); ax.axis("off")
        ax.text(q[0] - 3.8, q[1] - 1.0, L("축: 표준화한 radius / texture", "axes: standardized radius / texture"), fontsize=12,
                color=MUTED, ha="left")
        save(fig, viz, state)

# ================= V2 scale-rank-slope =================
def scale_rank_slope():
    viz = "ml-07-01-scale-rank-slope"
    raw_order = [1, 2, 4, 5, 3]     # nearest -> farthest by raw distance (candidate ids)
    scaled_order = [2, 5, 4, 1, 3]
    fig, ax = base_ax()
    xL, xR = 2.5, 7.5
    yv = {1: 5, 2: 4, 3: 3, 4: 2, 5: 1}  # rank slot -> y
    # left ranks
    posL = {cid: 5 - k for k, cid in enumerate(raw_order)}   # rank1 top
    posR = {cid: 5 - k for k, cid in enumerate(scaled_order)}
    for cid in range(1, 6):
        crossed = raw_order.index(cid) != scaled_order.index(cid)
        col = ORANGE if crossed else MUTED
        lw = 3.0 if crossed else 1.6
        ax.plot([xL, xR], [posL[cid], posR[cid]], color=col, lw=lw, zorder=2,
                alpha=0.9 if crossed else 0.55)
        for x, pos in ((xL, posL[cid]), (xR, posR[cid])):
            ax.add_patch(Circle((x, pos), 0.26, fc=CANVAS, ec=col, lw=2.4, zorder=3))
            ax.text(x, pos, str(cid), ha="center", va="center", fontsize=15, color=col, fontweight="bold")
    ax.text(xL, 5.9, L("원단위 거리 순위", "raw distance rank"), ha="center", fontsize=16, color=INK, fontweight="bold")
    ax.text(xR, 5.9, L("z-score 거리 순위", "z-score distance rank"), ha="center", fontsize=16, color=INK, fontweight="bold")
    for k in range(5):
        ax.text(xL - 0.75, 5 - k, "#%d" % (k + 1), ha="right", va="center", fontsize=12, color=MUTED)
        ax.text(xR + 0.75, 5 - k, "#%d" % (k + 1), ha="left", va="center", fontsize=12, color=MUTED)
    ax.text(5.0, 0.1, L(r"원단위 $[1,2,4,5,3]$  $\rightarrow$  스케일 후 $[2,5,4,1,3]$   (주황 = 순위 바뀜)",
                        r"raw $[1,2,4,5,3]$  $\rightarrow$  scaled $[2,5,4,1,3]$   (orange = rank changed)"),
            ha="center", fontsize=15, color=PRIMARY, fontweight="bold")
    ax.set_xlim(0.6, 9.4); ax.set_ylim(-0.4, 6.4); ax.axis("off")
    save(fig, viz, "slope")

# ================= V3 uniform-vs-weighted =================
def uniform_vs_weighted():
    viz = "ml-07-01-uniform-vs-weighted"
    dist = np.array([0.4, 0.5, 1.5, 1.8, 2.0])
    lab = ["M", "M", "B", "B", "B"]
    w = 1.0 / dist
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(12.8, 7.2), dpi=100)
    fig.patch.set_facecolor(CANVAS)
    def bars(ax, vals, title, note):
        ax.set_facecolor(CANVAS)
        vm = sum(v for v, l in zip(vals, lab) if l == "M")
        vb = sum(v for v, l in zip(vals, lab) if l == "B")
        ax.bar([0, 1], [vm, vb], color=[ORANGE, PRIMARY], edgecolor=INK, linewidth=2.2, width=0.55, zorder=3)
        for x, v in ((0, vm), (1, vb)):
            ax.text(x, v + max(vm, vb) * 0.03, "%.2f" % v, ha="center", fontsize=16, fontweight="bold",
                    color=ORANGE if x == 0 else PRIMARY)
        win = "M" if vm > vb else "B"
        ax.set_xticks([0, 1]); ax.set_xticklabels([L("M 표", "M vote"), L("B 표", "B vote")], fontsize=14)
        ax.set_title(title, fontsize=17, fontweight="bold", color=INK, pad=12)
        ax.text(0.5, -0.16, note + L("  ->  최종: %s", "  ->  winner: %s") % win, transform=ax.transAxes, ha="center",
                fontsize=13, color=PRIMARY, fontweight="bold")
        for s in ("top", "right"): ax.spines[s].set_visible(False)
        ax.set_ylim(0, max(vm, vb) * 1.25)
        ax.tick_params(length=0)
    bars(a1, [1, 1, 1, 1, 1], L("균등 투표 (개수)", "uniform vote (count)"), "3 B vs 2 M")
    bars(a2, w.tolist(), L(r"거리 가중 투표 ($1/d$)", r"distance-weighted vote ($1/d$)"),
         L("가장 가까운 M 둘이 지배", "two nearest M dominate"))
    fig.suptitle(L(r"이웃  d=[0.4, 0.5, 1.5, 1.8, 2.0]  라벨=[M, M, B, B, B]",
                   r"neighbors  d=[0.4, 0.5, 1.5, 1.8, 2.0]  labels=[M, M, B, B, B]"),
                 fontsize=14, color=MUTED, y=0.99)
    fig.tight_layout(rect=[0, 0.04, 1, 0.95])
    save(fig, viz, "compare")

# ================= V4 vote-to-confusion =================
def vote_to_confusion():
    viz = "ml-07-01-vote-to-confusion"
    # state: single vote card
    fig, ax = base_ax()
    ax.text(5, 6.4, L("질의 한 건의 투표", "one query vote"), ha="center", fontsize=20, color=INK, fontweight="bold")
    labs = ["M", "M", "B", "M", "B"]
    for i, l in enumerate(labs):
        col = ORANGE if l == "M" else PRIMARY
        ax.add_patch(Rectangle((1.6 + i * 1.35, 4.2), 1.0, 1.0, fc=CANVAS, ec=col, lw=2.6, joinstyle="miter"))
        ax.text(2.1 + i * 1.35, 4.7, l, ha="center", va="center", fontsize=22, color=col, fontweight="bold")
        ax.text(2.1 + i * 1.35, 3.95, "#%d" % (i + 1), ha="center", va="top", fontsize=11, color=MUTED)
    ax.text(5, 2.7, L(r"k=5 투표: 3 M, 2 B  $\rightarrow$  예측 M",
                      r"k=5 vote: 3 M, 2 B  $\rightarrow$  predict M"), ha="center", fontsize=17,
            color=PRIMARY, fontweight="bold")
    ax.text(5, 1.7, L("예측 한 건이 집계 행렬의 한 칸입니다", "one prediction is one cell of the aggregate matrix"), ha="center", fontsize=13, color=MUTED)
    ax.set_xlim(0, 10); ax.set_ylim(1, 7); ax.axis("off")
    save(fig, viz, "vote")
    # state: confusion matrix
    cm = np.array([[39, 3], [2, 70]])
    fig, ax = base_ax()
    ax.text(5, 6.6, L("테스트 confusion matrix (114행, k=5)", "test set confusion matrix (114 rows, k=5)"), ha="center", fontsize=19,
            color=INK, fontweight="bold")
    x0, y0, s = 3.0, 1.6, 1.7
    labels = ["M", "B"]
    for r in range(2):
        for c in range(2):
            diag = (r == c)
            face = PRIMARY_FILL if diag else ORANGE_FILL
            ec = PRIMARY if diag else ORANGE
            ax.add_patch(Rectangle((x0 + c * s, y0 + (1 - r) * s), s, s, fc=face, ec=ec, lw=2.8, joinstyle="miter"))
            ax.text(x0 + c * s + s / 2, y0 + (1 - r) * s + s / 2, str(cm[r, c]), ha="center", va="center",
                    fontsize=30, color=ec, fontweight="bold")
    for c in range(2):
        ax.text(x0 + c * s + s / 2, y0 + 2 * s + 0.25, L("예측 ", "pred ") + labels[c], ha="center", fontsize=14, color=INK)
    for r in range(2):
        ax.text(x0 - 0.25, y0 + (1 - r) * s + s / 2, L("실제 ", "true ") + labels[r], ha="right", va="center", fontsize=14, color=INK)
    ax.text(5, 0.8, L("정확도 0.956은 두 오류 유형을 가립니다: 3 (FN), 2 (FP)",
                      "accuracy 0.956 hides two error types: 3 (FN) and 2 (FP)"), ha="center", fontsize=13,
            color=MUTED)
    ax.set_xlim(0, 10); ax.set_ylim(0.3, 7.2); ax.axis("off")
    save(fig, viz, "confusion")

if __name__ == "__main__":
    distance_circle()
    scale_rank_slope()
    uniform_vs_weighted()
    vote_to_confusion()
