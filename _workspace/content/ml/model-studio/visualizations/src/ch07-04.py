#!/usr/bin/env python3
"""7.4 SVM — 최대 마진과 support vector — frames 렌더.
viz: margin-boundaries / decision-score-distance / c-violation / wnorm-margin / c-fold.
toy 2D 좌표는 고정(schematic geometry), 경계·margin·위반은 실제 SVC fit 결과.
자산 텍스트는 한국어(전문어 영문 병기) — tools/viz/DESIGN.md §3-1. VIZ_LANG=en 이면 영어 원문. 실행: tools/viz/.venv/bin/python ch07-04.py
"""
import sys, os
import matplotlib
matplotlib.use("Agg")
sys.path.insert(0, "/Users/hobongs/Desktop/SsenbAI/tools/viz")
from vizstyle import CANVAS, INK, PRIMARY, PRIMARY_FILL, ORANGE, ORANGE_FILL, MUTED, FAINT, L
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle
import numpy as np
from sklearn.svm import SVC

BASE = "/Users/hobongs/Desktop/SsenbAI/_workspace/content/ml/model-studio/visualizations/frames"
def outdir(v): d = os.path.join(BASE, v); os.makedirs(d, exist_ok=True); return d
def save(fig, v, s):
    p = os.path.join(outdir(v), s + ".webp")
    fig.savefig(p, format="webp", bbox_inches="tight", facecolor=CANVAS, dpi=110)
    plt.close(fig); print("saved", v, s)
def base_ax():
    fig, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    fig.patch.set_facecolor(CANVAS); ax.set_facecolor(CANVAS); return fig, ax

M = np.array([[1.2, 1.6], [1.8, 1.1], [2.2, 2.0], [1.5, 2.4], [2.6, 1.4], [0.9, 2.2], [2.0, 0.8], [0.3, 0.6]])
B = np.array([[-1.4, -1.2], [-1.9, -1.7], [-2.2, -0.9], [-1.1, -2.1], [-2.5, -1.5], [-0.8, -1.9], [-2.0, -0.8], [-0.3, -0.5]])
XT = np.vstack([M, B]); yt = np.array([1] * len(M) + [0] * len(B))
XL = (-3.4, 3.4); YL = (-3.0, 3.0)

def draw_points(ax, sv_idx=frozenset()):
    for i, (px, py) in enumerate(XT):
        col = ORANGE if yt[i] == 1 else PRIMARY
        mk = "o" if yt[i] == 1 else "s"
        ax.scatter([px], [py], marker=mk, s=230, facecolor=CANVAS, edgecolor=col, linewidth=2.6, zorder=4)
        if i in sv_idx:
            ax.scatter([px], [py], marker=mk, s=470, facecolor="none", edgecolor=INK, linewidth=2.2, zorder=5)

def line_from_wb(ax, w, b, col, lw, ls="-", label=None):
    xs = np.array(XL)
    if abs(w[1]) > 1e-9:
        ys = -(w[0] * xs + b) / w[1]
        ax.plot(xs, ys, color=col, lw=lw, ls=ls, zorder=3, label=label)

def margins(ax, w, b, col):
    xs = np.array(XL); nw = np.linalg.norm(w)
    for sign in (1, -1):
        ys = -(w[0] * xs + b - sign) / w[1]
        ax.plot(xs, ys, color=col, lw=1.6, ls=(0, (5, 4)), zorder=2, alpha=0.8)

# ================= V1 margin-boundaries =================
def margin_boundaries():
    viz = "ml-07-04-margin-boundaries"
    clf = SVC(kernel="linear", C=1.0).fit(XT, yt)
    w = clf.coef_[0]; b = clf.intercept_[0]
    # narrow candidate: separates but hugs one side
    wn = np.array([1.0, 1.0]); bn = 1.2
    fig, ax = base_ax(); draw_points(ax)
    line_from_wb(ax, wn, bn, ORANGE, 3.0, label=L("분리하는 직선 하나 (좁은 margin)", "a separating line (narrow margin)"))
    ax.text(0.02, 0.97, L("겨우 분리", "just separates"), transform=ax.transAxes, fontsize=15, color=ORANGE,
            fontweight="bold", va="top")
    ax.legend(loc="lower right", fontsize=12, framealpha=0.9, edgecolor=FAINT)
    _finish(ax, L("같은 점들을 분리하는 직선은 여럿입니다", "many lines separate the same points"))
    save(fig, viz, "narrow")
    fig, ax = base_ax(); draw_points(ax, set(clf.support_))
    line_from_wb(ax, w, b, PRIMARY, 3.0, label=L("최대 margin 경계", "max-margin boundary"))
    margins(ax, w, b, PRIMARY)
    ax.text(0.02, 0.97, L("가장 가까운 점까지의 간격이 최대\n(동그라미 = support vector)",
                          "widest gap to nearest points\n(circled = support vectors)"),
            transform=ax.transAxes, fontsize=14, color=PRIMARY, fontweight="bold", va="top")
    ax.legend(loc="lower right", fontsize=12, framealpha=0.9, edgecolor=FAINT)
    _finish(ax, L("최대 margin이 작은 흔들림에 가장 강합니다", "max margin resists small perturbations best"))
    save(fig, viz, "max-margin")

def _finish(ax, title):
    ax.set_xlim(*XL); ax.set_ylim(*YL); ax.set_aspect("equal"); ax.axis("off")
    ax.text(0, YL[1] - 0.05, title, ha="center", va="top", fontsize=17, color=INK, fontweight="bold")

# ================= V2 decision-score-distance =================
def decision_score_distance():
    viz = "ml-07-04-decision-score-distance"
    fig, ax = base_ax()
    ax.axhline(0, color=INK, lw=2.4, zorder=2)
    ax.text(9.6, 0.18, L("경계  f(x)=0", "boundary  f(x)=0"), ha="right", fontsize=13, color=INK)
    ax.axvline(5, color=PRIMARY, lw=2.8, zorder=1)
    ax.text(5.18, 3.3, L("결정 경계", "decision boundary"), ha="left", fontsize=14, color=PRIMARY, fontweight="bold")
    pts = [(2.2, "f(x) = -2.1", ORANGE, L("클래스 B 쪽", "class B side")), (3.6, "f(x) = -0.7", ORANGE, ""),
           (6.4, "f(x) = +0.7", PRIMARY, ""), (7.8, "f(x) = +2.1", PRIMARY, L("클래스 M 쪽", "class M side"))]
    for x, lab, col, side in pts:
        ax.scatter([x], [0], s=260, color=col, zorder=4, edgecolor=CANVAS, linewidth=1.4)
        ax.annotate("", xy=(x, 0), xytext=(5, 0), arrowprops=dict(arrowstyle="-", color=col, lw=1.6, alpha=0.6))
        ax.text(x, 0.4, lab, ha="center", fontsize=12.5, color=col, fontweight="bold")
        if side: ax.text(x, -0.5, side, ha="center", fontsize=12, color=col)
    ax.text(5, 4.3, L(r"$f(x)=w^{T}x+b$의 부호 = 클래스,   크기 = 부호 있는 거리 방향",
                      r"sign of $f(x)=w^{T}x+b$ = class,   magnitude = signed distance direction"),
            ha="center", fontsize=16, color=INK, fontweight="bold")
    ax.text(5, -1.4, L("점수는 순위이지 확률이 아닙니다: +2.1은 '90%' 같은 값이 아닙니다",
                       "score gives ranking, NOT probability: +2.1 is not '2.1% ... 90%'"),
            ha="center", fontsize=13, color=ORANGE, fontweight="bold")
    ax.set_xlim(0.5, 9.7); ax.set_ylim(-2.0, 4.8); ax.axis("off")
    save(fig, viz, "score")

# ================= V3 c-violation =================
def c_violation():
    viz = "ml-07-04-c-violation"
    for state, C in {"C-0_1": 0.1, "C-1": 1.0, "C-10": 10.0}.items():
        clf = SVC(kernel="linear", C=C).fit(XT, yt)
        w = clf.coef_[0]; b = clf.intercept_[0]; marg = 1 / np.linalg.norm(w)
        f = XT @ w + b; signed = np.where(yt == 1, 1, -1) * f
        viol = int((signed < 1 - 1e-9).sum())
        fig, ax = base_ax(); draw_points(ax, set(clf.support_))
        line_from_wb(ax, w, b, PRIMARY, 3.0); margins(ax, w, b, PRIMARY)
        # mark violations
        for i in range(len(XT)):
            if signed[i] < 1 - 1e-9:
                ax.scatter([XT[i, 0]], [XT[i, 1]], marker="x", s=180, color=ORANGE, linewidth=3.0, zorder=6)
        ax.text(0, YL[1] - 0.05, L(r"$C = %s$   margin $1/\|w\| = %.2f$   위반 = %d",
                                   r"$C = %s$   margin $1/\|w\| = %.2f$   violations = %d") % (C, marg, viol),
                ha="center", va="top", fontsize=16, color=INK, fontweight="bold")
        ax.text(0, YL[0] + 0.15, L("C가 클수록 -> margin은 좁아지고 위반(x)은 줄어듭니다",
                                   "larger C -> narrower margin, fewer violations (x)"), ha="center",
                va="bottom", fontsize=12, color=MUTED)
        ax.set_xlim(*XL); ax.set_ylim(*YL); ax.set_aspect("equal"); ax.axis("off")
        save(fig, viz, state)

# ================= V4 wnorm-margin =================
def wnorm_margin():
    viz = "ml-07-04-wnorm-margin"
    data = []
    for C in (0.1, 1.0, 10.0):
        clf = SVC(kernel="linear", C=C).fit(XT, yt)
        nw = float(np.linalg.norm(clf.coef_[0])); data.append((C, nw, 1 / nw))
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(12.8, 7.2), dpi=100)
    fig.patch.set_facecolor(CANVAS)
    labels = [r"$C=%s$" % C for C, _, _ in data]
    norms = [n for _, n, _ in data]; margs = [m for _, _, m in data]
    a1.set_facecolor(CANVAS); a2.set_facecolor(CANVAS)
    a1.bar(range(3), norms, color=ORANGE, edgecolor=INK, linewidth=2.0, width=0.55, zorder=3)
    for i, n in enumerate(norms): a1.text(i, n + max(norms) * 0.02, "%.2f" % n, ha="center", fontsize=15, fontweight="bold", color=ORANGE)
    a1.set_title(L(r"가중치 norm  $\|w\|$", r"weight norm  $\|w\|$"), fontsize=17, fontweight="bold", color=INK)
    a2.bar(range(3), margs, color=PRIMARY, edgecolor=INK, linewidth=2.0, width=0.55, zorder=3)
    for i, m in enumerate(margs): a2.text(i, m + max(margs) * 0.02, "%.2f" % m, ha="center", fontsize=15, fontweight="bold", color=PRIMARY)
    a2.set_title(L(r"margin 대용값  $1/\|w\|$", r"margin proxy  $1/\|w\|$"), fontsize=17, fontweight="bold", color=INK)
    for a in (a1, a2):
        a.set_xticks(range(3)); a.set_xticklabels(labels, fontsize=14); a.tick_params(length=0)
        for s in ("top", "right"): a.spines[s].set_visible(False)
    fig.suptitle(L(r"$\|w\|$가 클수록  $\rightarrow$  margin 대용값은 작아집니다  (학습 오차와 함께 읽습니다)",
                   r"larger $\|w\|$  $\rightarrow$  smaller margin proxy  (read together with training error)"),
                 fontsize=15, color=INK, fontweight="bold", y=0.98)
    fig.tight_layout(rect=[0, 0, 1, 0.94])
    save(fig, viz, "bars")

# ================= V5 c-fold =================
def c_fold():
    viz = "ml-07-04-c-fold"
    folds = {0.1: [0.985, 0.953, 0.957, 0.991], 1.0: [0.978, 0.953, 0.966, 0.991],
             10.0: [0.963, 0.953, 0.957, 0.991]}
    means = {0.1: 0.971, 1.0: 0.972, 10.0: 0.966}
    fig, ax = base_ax()
    xs = {0.1: 2.0, 1.0: 5.0, 10.0: 8.0}
    for C, x in xs.items():
        for f in folds[C]:
            ax.scatter([x], [f], s=150, facecolor=CANVAS, edgecolor=PRIMARY, linewidth=2.2, zorder=3)
        ax.plot([x - 0.6, x + 0.6], [means[C], means[C]], color=ORANGE, lw=3.2, zorder=4)
        ax.text(x, 0.9945, L("평균 %.3f", "mean %.3f") % means[C], ha="center", fontsize=13, color=ORANGE, fontweight="bold")
        ax.text(x, 0.9455, r"$C=%s$" % C, ha="center", fontsize=15, color=INK, fontweight="bold")
    ax.text(5, 0.9975, L("fold 간 퍼짐이 C별 평균 차이보다 큽니다",
                         "fold spread is larger than the mean gap across C"), ha="center",
            fontsize=17, color=INK, fontweight="bold")
    ax.scatter([], [], s=120, facecolor=CANVAS, edgecolor=PRIMARY, linewidth=2.2, label=L("fold 점수", "fold score"))
    ax.plot([], [], color=ORANGE, lw=3.0, label=L("평균", "mean"))
    ax.legend(loc="lower right", fontsize=13, framealpha=0.9, edgecolor=FAINT)
    ax.set_xlim(0.5, 9.5); ax.set_ylim(0.945, 0.999)
    ax.set_ylabel(L("균형 정확도(balanced accuracy)", "balanced accuracy"), fontsize=13, color=MUTED)
    ax.set_xticks([]);
    for s in ("top", "right", "bottom"): ax.spines[s].set_visible(False)
    ax.tick_params(length=0)
    save(fig, viz, "folds")

if __name__ == "__main__":
    margin_boundaries(); decision_score_distance(); c_violation(); wnorm_margin(); c_fold()
