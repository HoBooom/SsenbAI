#!/usr/bin/env python3
"""7.5 SVM 사례 — kernel·튜닝·calibration·비용 — frames 렌더.
viz: gamma-radius / c-gamma-table / score-to-prob / calibration-fold / n2-cost.
c-gamma-table·n2-cost 는 실측값, 나머지는 공식 기반 schematic. 자산 텍스트는 한국어(전문어 영문 병기) — tools/viz/DESIGN.md §3-1. VIZ_LANG=en 이면 영어 원문.
실행: tools/viz/.venv/bin/python ch07-05.py
"""
import sys, os
import matplotlib
matplotlib.use("Agg")
sys.path.insert(0, "/Users/hobongs/Desktop/SsenbAI/tools/viz")
from vizstyle import CANVAS, INK, PRIMARY, PRIMARY_FILL, ORANGE, ORANGE_FILL, MUTED, FAINT, L
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle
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

# ================= V1 gamma-radius =================
def gamma_radius():
    viz = "ml-07-05-gamma-radius"
    svs = np.array([[-1.0, 0.0], [1.0, 0.0]])
    gx, gy = np.meshgrid(np.linspace(-3, 3, 400), np.linspace(-2, 2, 300))
    for state, g in {"gamma-small": 0.3, "gamma-mid": 1.0, "gamma-large": 4.0}.items():
        fig, ax = base_ax()
        Zc = np.zeros_like(gx)
        for sx, sy in svs:
            Zc = np.maximum(Zc, np.exp(-g * ((gx - sx) ** 2 + (gy - sy) ** 2)))
        ax.contourf(gx, gy, Zc, levels=np.linspace(0.05, 1.0, 9), cmap="Blues", alpha=0.85)
        cs = ax.contour(gx, gy, Zc, levels=[0.2, 0.5, 0.8], colors=[MUTED], linewidths=1.4)
        ax.clabel(cs, inline=True, fontsize=10, fmt="%.1f")
        for sx, sy in svs:
            ax.scatter([sx], [sy], marker="o", s=260, facecolor=CANVAS, edgecolor=ORANGE, linewidth=3.0, zorder=5)
        ax.text(0, 1.75, L(r"$K(x,z)=\exp(-\gamma\|x-z\|^2)$   ($\gamma=%s$)",
                           r"$K(x,z)=\exp(-\gamma\|x-z\|^2)$   with   $\gamma=%s$") % g, ha="center",
                fontsize=17, color=INK, fontweight="bold")
        ax.text(0, -1.8, L("gamma가 클수록 -> 영향 반경이 좁아지고 -> 경계가 국소적이 됩니다",
                           "larger gamma -> narrower influence radius -> more local boundary"),
                ha="center", fontsize=12, color=MUTED)
        ax.set_xlim(-3, 3); ax.set_ylim(-2, 2); ax.set_aspect("equal"); ax.axis("off")
        save(fig, viz, state)

# ================= V2 c-gamma-table =================
def c_gamma_table():
    viz = "ml-07-05-c-gamma-table"
    # real GridSearchCV mean_test_score (balanced accuracy), rows C, cols gamma
    vals = {("C=1", "gamma=scale"): 0.969, ("C=1", "gamma=0.01"): 0.963,
            ("C=10", "gamma=scale"): 0.961, ("C=10", "gamma=0.01"): 0.974}
    best = ("C=10", "gamma=0.01")
    fig, ax = base_ax()
    rows = ["C=1", "C=10"]; cols = ["gamma=scale", "gamma=0.01"]
    x0, y0, s = 3.0, 1.8, 2.0
    for ci, c in enumerate(cols):
        ax.text(x0 + ci * s + s / 2, y0 + 2 * s + 0.25, c, ha="center", fontsize=15, color=INK, fontweight="bold")
    for ri, r in enumerate(rows):
        ax.text(x0 - 0.2, y0 + (1 - ri) * s + s / 2, r, ha="right", va="center", fontsize=15, color=INK, fontweight="bold")
        for ci, c in enumerate(cols):
            v = vals[(r, c)]; is_best = (r, c) == best
            fill = ORANGE_FILL if is_best else PRIMARY_FILL
            ec = ORANGE if is_best else PRIMARY
            ax.add_patch(Rectangle((x0 + ci * s, y0 + (1 - ri) * s), s, s, fc=fill, ec=ec,
                                   lw=3.4 if is_best else 2.2, joinstyle="miter"))
            ax.text(x0 + ci * s + s / 2, y0 + (1 - ri) * s + s / 2, "%.3f" % v, ha="center", va="center",
                    fontsize=26, color=ec, fontweight="bold")
            if is_best:
                ax.text(x0 + ci * s + s / 2, y0 + (1 - ri) * s + 0.28, L("선택", "selected"), ha="center",
                        fontsize=12, color=ORANGE, fontweight="bold")
    ax.text(5, 6.65, L("train 기준 3-fold 균형 정확도 (이 표에 test는 없습니다)",
                       "3-fold balanced accuracy on train (test is NOT in this table)"), ha="center",
            fontsize=17, color=INK, fontweight="bold")
    ax.text(5, 0.9, L("평균 CV 점수로 C=10, gamma=0.01 선택", "picked C=10, gamma=0.01 by mean CV score"), ha="center", fontsize=13, color=ORANGE, fontweight="bold")
    ax.set_xlim(0, 10); ax.set_ylim(0.4, 7.2); ax.axis("off")
    save(fig, viz, "table")

# ================= V3 score-to-prob =================
def score_to_prob():
    viz = "ml-07-05-score-to-prob"
    fig, ax = base_ax()
    s = np.linspace(-4, 4, 300); p = 1 / (1 + np.exp(-1.3 * s))
    ax.plot(s, p, color=PRIMARY, lw=3.0, zorder=3)
    for sc in (-2.0, 0.0, 2.0, 3.0):
        pr = 1 / (1 + np.exp(-1.3 * sc))
        ax.plot([sc, sc], [0, pr], color=ORANGE, lw=1.4, ls=(0, (4, 3)), zorder=2)
        ax.plot([sc, -4], [pr, pr], color=ORANGE, lw=1.4, ls=(0, (4, 3)), zorder=2)
        ax.scatter([sc], [pr], s=120, color=ORANGE, zorder=4, edgecolor=CANVAS, linewidth=1.2)
        ax.text(sc, -0.06, "%.1f" % sc, ha="center", va="top", fontsize=12, color=INK)
        ax.text(-4.15, pr, "%.2f" % pr, ha="right", va="center", fontsize=12, color=ORANGE, fontweight="bold")
    ax.text(0, 1.16, L("결정 점수  ->  sigmoid  ->  보정된 확률(calibrated probability)",
                       "decision score  ->  sigmoid  ->  calibrated probability"), ha="center",
            fontsize=17, color=INK, fontweight="bold")
    ax.set_xlabel(L("결정 점수 (순위)", "decision score (ranking)"), fontsize=13, color=MUTED)
    ax.set_ylabel(L("확률", "probability"), fontsize=13, color=MUTED)
    ax.text(0, -0.28, L("순서는 유지되지만 간격은 달라집니다: 점수 0.9는 90%가 아닙니다",
                        "order is preserved, but spacing changes: 0.9 score is not 90%"),
            ha="center", fontsize=13, color=ORANGE, fontweight="bold")
    ax.set_xlim(-4.4, 4.2); ax.set_ylim(-0.1, 1.2)
    for sp in ("top", "right"): ax.spines[sp].set_visible(False)
    ax.spines["left"].set_color(MUTED); ax.spines["bottom"].set_color(MUTED)
    ax.set_yticks([0, 0.5, 1.0]); ax.tick_params(colors=MUTED)
    save(fig, viz, "map")

# ================= V4 calibration-fold =================
def calibration_fold():
    viz = "ml-07-05-calibration-fold"
    fig, ax = base_ax()
    ax.text(5, 6.7, L("train 내부 calibration fold (바깥 test는 잠금 유지)",
                      "train-internal calibration folds (outer test stays locked)"), ha="center",
            fontsize=17, color=INK, fontweight="bold")
    # outer test locked
    ax.add_patch(Rectangle((7.6, 2.4), 2.0, 2.6, fc="#f0f1f4", ec=MUTED, lw=2.2, ls=(0, (5, 4)), joinstyle="miter"))
    ax.text(8.6, 4.7, L("바깥 test", "outer test"), ha="center", fontsize=13, color=MUTED, fontweight="bold")
    ax.text(8.6, 3.0, L("잠김\n(매핑에 라벨을\n쓰지 않음)", "LOCKED\n(no label used\nfor mapping)"), ha="center", va="center", fontsize=11, color=MUTED)
    # three folds
    roles = [["base", "base", "calib"], ["base", "calib", "base"], ["calib", "base", "base"]]
    for r, row in enumerate(roles):
        y0 = 4.3 - r * 1.35
        ax.text(0.5, y0 + 0.35, "fold %d" % (r + 1), fontsize=12, color=INK, fontweight="bold")
        for c, role in enumerate(row):
            x = 1.6 + c * 1.7
            base = role == "base"
            fill = PRIMARY_FILL if base else ORANGE_FILL
            ec = PRIMARY if base else ORANGE
            ax.add_patch(Rectangle((x, y0), 1.5, 0.72, fc=fill, ec=ec, lw=2.0, joinstyle="miter"))
            ax.text(x + 0.75, y0 + 0.36, role, ha="center", va="center", fontsize=12, color=ec, fontweight="bold")
    ax.text(3.2, 0.7, L("base가 SVC를 학습하고, calib fold가 매핑용 out-of-fold 점수를 줍니다",
                        "base fits the SVC; calib fold gives out-of-fold scores for the mapping"),
            ha="center", fontsize=12.5, color=INK, fontweight="bold")
    ax.set_xlim(0, 10); ax.set_ylim(0.3, 7.2); ax.axis("off")
    save(fig, viz, "folds")

# ================= V5 n2-cost =================
def n2_cost():
    viz = "ml-07-05-n2-cost"
    ns = [569, 5000, 50000]
    mb = [2.5, 190.7, 19073.5]; pairs = [323761, 25000000, 2500000000]
    fig, ax = base_ax()
    heights = [1.2, 3.0, 5.4]
    xs = [1.8, 5.0, 8.2]
    for i, (n, m, pr, h, x) in enumerate(zip(ns, mb, pairs, heights, xs)):
        ax.add_patch(Rectangle((x - 0.9, 0.8), 1.8, h, fc=PRIMARY_FILL, ec=PRIMARY, lw=2.6, joinstyle="miter"))
        ax.text(x, 0.8 + h + 0.25, "n = %s" % f"{n:,}", ha="center", fontsize=15, color=INK, fontweight="bold")
        ax.text(x, 0.8 + h / 2 + 0.25, "%s MB" % (f"{m:,.1f}"), ha="center", fontsize=15, color=PRIMARY, fontweight="bold")
        ax.text(x, 0.8 + h / 2 - 0.3, L("%s쌍", "%s pairs") % f"{pr:,}", ha="center", fontsize=11, color=MUTED)
    ax.text(5, 6.7, L(r"데이터가 10$\times$  $\rightarrow$  kernel 쌍은 100$\times$ ($n^2$)",
                      r"10$\times$ more data  $\rightarrow$  100$\times$ more kernel pairs ($n^2$)"), ha="center",
            fontsize=18, color=INK, fontweight="bold")
    ax.text(5, 0.4, L("표본 수 n이 특징 수 p보다 먼저 병목이 될 수 있습니다",
                      "sample count n can bottleneck before feature count p does"), ha="center",
            fontsize=13, color=MUTED)
    ax.set_xlim(0, 10); ax.set_ylim(0, 7.2); ax.axis("off")
    save(fig, viz, "wall")

if __name__ == "__main__":
    gamma_radius(); c_gamma_table(); score_to_prob(); calibration_fold(); n2_cost()
