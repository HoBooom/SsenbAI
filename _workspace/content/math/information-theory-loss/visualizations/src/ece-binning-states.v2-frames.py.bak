#!/usr/bin/env python3
"""ece-binning-states — 구간(bin)별 확신도·정답률·gap과 ECE 가중합 3상태 프레임 (content-schema §6.1).

상태: conf-vs-acc(구간별 평균 확신도 vs 실제 정답률 쌍막대) /
      gaps(구간별 gap = |conf - acc| 강조) /
      weighted-sum(gap × 구간 비중의 합 = ECE 0.174 계산 흐름).
데이터는 본문 code 블록과 동일한 결정론 시뮬레이션(seed 7, N=4000, 과신 모델 conf-0.18):
  bin 0.5-0.6: conf 0.551 acc 0.380 / ... / bin 0.9-1.0: conf 0.949 acc 0.778 → ECE 0.174.
ECE 공식의 |B_m|/n 가중치가 왜 필요한지(큰 구간이 더 크게 반영) 보여줌.

렌더 도구: matplotlib. 다중 상태 → bbox_inches 미사용, 고정 캔버스 1280x720 (스펙 §6.1).
실행: tools/viz/.venv/bin/python ece-binning-states.py
  → ../frames/ece-binning-states/{state}.webp
프레임 안 텍스트는 전부 영문/수식(한글 금지). gap 강조는 DESIGN.md 보조 accent(ORANGE)만 사용.
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

# SsenbAI math viz 팔레트 (tools/viz/DESIGN.md)
CANVAS = "#ffffff"
INK = "#1d1d1f"
PRIMARY = "#0066cc"
PRIMARY_FILL = "#dbe9fb"
ORANGE = "#e8730c"
MUTED = "#86868b"
FAINT = "#d3d8e0"

OUT = Path(__file__).resolve().parent.parent / "frames" / "ece-binning-states"

# ---- 본문 code 블록과 동일한 결정론 시뮬레이션 (seed 7) ----
rng = np.random.default_rng(7)
N = 4000
conf = rng.uniform(0.5, 1.0, size=N)
p_true = np.clip(conf - 0.18, 0.0, 1.0)
correct = (rng.uniform(0.0, 1.0, size=N) < p_true).astype(float)
edges = np.array([0.5, 0.6, 0.7, 0.8, 0.9, 1.0])

BINS = []
ece = 0.0
for i in range(len(edges) - 1):
    lo, hi = edges[i], edges[i + 1]
    in_bin = (conf >= lo) & (conf < hi) if i < len(edges) - 2 else (conf >= lo) & (conf <= hi)
    mc = float(conf[in_bin].mean())
    acc = float(correct[in_bin].mean())
    w = float(in_bin.sum() / N)
    gap = abs(mc - acc)
    ece += gap * w
    BINS.append({"lo": lo, "hi": hi, "conf": mc, "acc": acc, "w": w,
                 "n": int(in_bin.sum()), "gap": gap, "contrib": gap * w})
# ece = 0.174 (본문 static_output과 동일)


def base_bars(show_gaps: bool):
    fig, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    fig.patch.set_facecolor(CANVAS)
    ax.set_facecolor(CANVAS)
    fig.subplots_adjust(left=0.09, right=0.96, top=0.84, bottom=0.12)

    x = np.arange(len(BINS))
    wbar = 0.34
    confs = [b["conf"] for b in BINS]
    accs = [b["acc"] for b in BINS]

    ax.bar(x - wbar / 2, confs, width=wbar, facecolor=PRIMARY_FILL,
           edgecolor=PRIMARY, linewidth=2.4, zorder=3, label="mean confidence")
    ax.bar(x + wbar / 2, accs, width=wbar, color=PRIMARY, zorder=3,
           label="actual accuracy")

    for xi, b in zip(x, BINS):
        ax.text(xi - wbar / 2, b["conf"] + 0.015, f"{b['conf']:.3f}", ha="center",
                va="bottom", fontsize=12, color=PRIMARY, fontweight="bold")
        ax.text(xi + wbar / 2, b["acc"] + 0.015, f"{b['acc']:.3f}", ha="center",
                va="bottom", fontsize=12, color=INK, fontweight="bold")
        if show_gaps:
            gx = xi + wbar / 2
            ax.annotate("", xy=(gx + wbar / 2 + 0.06, b["conf"]),
                        xytext=(gx + wbar / 2 + 0.06, b["acc"]),
                        arrowprops=dict(arrowstyle="<->", color=ORANGE, lw=2.6,
                                        mutation_scale=14), zorder=4)
            ax.text(gx + wbar / 2 + 0.11, (b["conf"] + b["acc"]) / 2,
                    f"gap\n{b['gap']:.3f}", ha="left", va="center",
                    fontsize=11.5, color=ORANGE, fontweight="bold")

    ax.set_xticks(x)
    ax.set_xticklabels([f"{b['lo']:.1f}-{b['hi']:.1f}\n(n={b['n']})" for b in BINS],
                       fontsize=12, color=INK)
    ax.set_xlabel("confidence bin", fontsize=13, color=INK)
    ax.set_ylabel("value", fontsize=13, color=INK)
    ax.set_ylim(0, 1.05)
    ax.set_xlim(-0.6, len(BINS) - 0.4 + (0.55 if show_gaps else 0.0))
    ax.legend(loc="upper left", fontsize=13, frameon=False)
    for spine in ["top", "right"]:
        ax.spines[spine].set_visible(False)
    for spine in ["left", "bottom"]:
        ax.spines[spine].set_color(MUTED)
    ax.tick_params(colors=MUTED, labelsize=11)
    return fig, ax


def save(fig, state: str):
    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / f"{state}.webp", format="webp", facecolor=CANVAS, dpi=100)
    plt.close(fig)
    print(f"rendered {state}.webp")


def render_conf_vs_acc():
    fig, ax = base_bars(show_gaps=False)
    ax.set_title("per-bin mean confidence vs actual accuracy\n"
                 "(overconfident model, seed 7, N = 4000)",
                 fontsize=17, color=INK, pad=14)
    save(fig, "conf-vs-acc")


def render_gaps():
    fig, ax = base_bars(show_gaps=True)
    ax.set_title("gap = | accuracy - confidence |  per bin\n"
                 "accuracy is lower in every bin -> all gaps positive",
                 fontsize=17, color=INK, pad=14)
    save(fig, "gaps")


def render_weighted_sum():
    fig, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    fig.patch.set_facecolor(CANVAS)
    ax.set_facecolor(CANVAS)
    ax.axis("off")
    fig.subplots_adjust(left=0.06, right=0.96, top=0.90, bottom=0.08)

    ax.text(0.5, 0.97, r"ECE $= \sum_m \frac{|B_m|}{n}\,|\mathrm{acc}(B_m) - \mathrm{conf}(B_m)|$",
            ha="center", va="top", fontsize=20, color=INK, transform=ax.transAxes)

    header_y = 0.78
    cols = {"bin": 0.10, "gap": 0.34, "x": 0.455, "w": 0.56, "eq": 0.70, "contrib": 0.82}
    ax.text(cols["bin"], header_y, "bin", ha="center", fontsize=15, color=MUTED,
            transform=ax.transAxes)
    ax.text(cols["gap"], header_y, "gap", ha="center", fontsize=15, color=MUTED,
            transform=ax.transAxes)
    ax.text(cols["w"], header_y, r"weight $|B_m|/n$", ha="center", fontsize=15,
            color=MUTED, transform=ax.transAxes)
    ax.text(cols["contrib"], header_y, "contribution", ha="center", fontsize=15,
            color=MUTED, transform=ax.transAxes)

    for i, b in enumerate(BINS):
        y = 0.70 - i * 0.095
        ax.text(cols["bin"], y, f"{b['lo']:.1f}-{b['hi']:.1f}", ha="center",
                fontsize=16, color=INK, transform=ax.transAxes)
        ax.text(cols["gap"], y, f"{b['gap']:.3f}", ha="center", fontsize=16,
                color=ORANGE, fontweight="bold", transform=ax.transAxes)
        ax.text(cols["x"], y, r"$\times$", ha="center", fontsize=16, color=MUTED,
                transform=ax.transAxes)
        ax.text(cols["w"], y, f"{b['n']}/4000 = {b['w']:.3f}", ha="center",
                fontsize=16, color=INK, transform=ax.transAxes)
        ax.text(cols["eq"], y, r"$=$", ha="center", fontsize=16, color=MUTED,
                transform=ax.transAxes)
        ax.text(cols["contrib"], y, f"{b['contrib']:.4f}", ha="center", fontsize=16,
                color=PRIMARY, fontweight="bold", transform=ax.transAxes)

    line_y = 0.70 - 5 * 0.095 + 0.03
    ax.plot([0.70, 0.94], [line_y, line_y], color=INK, lw=2.2,
            transform=ax.transAxes)
    ax.text(cols["contrib"], line_y - 0.05, f"ECE = {ece:.3f}", ha="center",
            fontsize=22, color=PRIMARY, fontweight="bold", transform=ax.transAxes)
    ax.text(0.30, line_y - 0.055,
            "bins with more samples count more", ha="center",
            fontsize=14, color=MUTED, transform=ax.transAxes)
    save(fig, "weighted-sum")


if __name__ == "__main__":
    render_conf_vs_acc()
    render_gaps()
    render_weighted_sum()
