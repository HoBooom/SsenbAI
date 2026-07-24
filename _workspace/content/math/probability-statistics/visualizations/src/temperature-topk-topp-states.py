#!/usr/bin/env python3
"""temperature-topk-topp-states — 같은 logit, temperature·top-k·top-p 4상태 프레임.

상태: t-low(T=0.5 뾰족) / t-base(T=1.0 기본) / t-high(T=2.0 평평) / cutoff(top-k=3,
top-p=0.9로 후보가 잘리는 영역). 학습 포인트: temperature는 '창의성 버튼'이 아니라
분포의 뾰족함을, top-k/top-p는 후보 선택 폭을 바꾸는 장치. 8개 토큰 logit은 고정:
[3.0, 2.4, 2.0, 1.2, 0.8, 0.4, 0.1, -0.3]. 전 상태 동일 ylim, 고정 캔버스 저장.

실행: tools/viz/.venv/bin/python temperature-topk-topp-states.py
"""
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
sys.path.insert(0, str(Path(__file__).resolve().parents[6] / "tools" / "viz"))
from vizstyle import CANVAS, INK, PRIMARY, PRIMARY_FILL, MUTED, FAINT, plt  # noqa: E402
import numpy as np  # noqa: E402

OUT = Path(__file__).resolve().parents[1] / "frames" / "temperature-topk-topp-states"
OUT.mkdir(parents=True, exist_ok=True)

LOGITS = np.array([3.0, 2.4, 2.0, 1.2, 0.8, 0.4, 0.1, -0.3])
TOKENS = [f"t{i+1}" for i in range(8)]
X = np.arange(8)
YLIM = (0.0, 0.88)


def softmax_t(z, t):
    e = np.exp(z / t)
    return e / e.sum()


def base_axes():
    f, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    f.patch.set_facecolor(CANVAS)
    ax.set_facecolor(CANVAS)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(MUTED)
    ax.tick_params(colors=MUTED, labelsize=11)
    ax.set_xticks(X)
    ax.set_xticklabels(TOKENS)
    ax.set_xlim(-0.7, 7.7)
    ax.set_ylim(*YLIM)
    ax.set_xlabel("next-token candidates  (same logits in all states)",
                  fontsize=13, color=INK)
    ax.set_ylabel("P(token)", fontsize=13, color=INK)
    return f, ax


def save(f, name):
    f.savefig(OUT / f"{name}.webp", format="webp", facecolor=CANVAS, dpi=100)
    plt.close(f)
    print("saved", name + ".webp")


def bar_labels(ax, p, keep=None):
    for i, v in enumerate(p):
        col = INK if (keep is None or keep[i]) else MUTED
        ax.text(i, v + 0.012, f"{v:.3f}", ha="center", va="bottom",
                fontsize=11.5, color=col)


def render_temp(name, t, title, note):
    f, ax = base_axes()
    p = softmax_t(LOGITS, t)
    ax.bar(X, p, width=0.62, color=PRIMARY, edgecolor=INK, linewidth=2.2)
    bar_labels(ax, p)
    ax.text(0.03, 0.94, title, transform=ax.transAxes, fontsize=20,
            color=PRIMARY, fontweight="bold")
    ax.text(0.03, 0.87, note, transform=ax.transAxes, fontsize=14, color=MUTED)
    save(f, name)


def render_cutoff():
    f, ax = base_axes()
    p = softmax_t(LOGITS, 1.0)
    keep_k = X < 3                      # top-k = 3
    cum = np.cumsum(p)
    keep_p = np.zeros(8, dtype=bool)    # top-p = 0.9 -> 누적 0.9 도달까지
    keep_p[: int(np.searchsorted(cum, 0.9) + 1)] = True
    colors = [PRIMARY if k else FAINT for k in keep_k]
    edges = [INK if k else MUTED for k in keep_k]
    ax.bar(X, p, width=0.62, color=colors, edgecolor=edges, linewidth=2.2)
    bar_labels(ax, p, keep=keep_k)

    # top-k 경계
    ax.plot([2.5, 2.5], [0, 0.50], color=INK, linewidth=2.4, linestyle="--", zorder=4)
    ax.annotate("top-k = 3\nkeep 3 best, cut the rest",
                xy=(2.5, 0.42), xytext=(3.4, 0.55),
                fontsize=14, color=INK, fontweight="bold",
                arrowprops=dict(arrowstyle="->", color=INK, lw=1.8))
    # top-p 경계 (누적 0.9 -> 5개)
    kp = keep_p.sum() - 0.5
    ax.plot([kp, kp], [0, 0.28], color=PRIMARY, linewidth=2.4,
            linestyle=":", zorder=4)
    ax.annotate("top-p = 0.9\ncumulative 0.930 at t5 -> keep 5",
                xy=(kp, 0.22), xytext=(5.1, 0.36),
                fontsize=14, color=PRIMARY, fontweight="bold",
                arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=1.8))
    ax.text(0.03, 0.94, "cut the tail:  top-k  /  top-p",
            transform=ax.transAxes, fontsize=20, color=PRIMARY, fontweight="bold")
    ax.text(0.03, 0.87, "T = 1.0 distribution - faint bars are removed candidates",
            transform=ax.transAxes, fontsize=14, color=MUTED)
    save(f, "cutoff")


if __name__ == "__main__":
    render_temp("t-low", 0.5, "temperature = 0.5   (peaked)",
                "top token takes 0.673 - stable, repetitive answers")
    render_temp("t-base", 1.0, "temperature = 1.0   (default)",
                "softmax of raw logits - top token 0.424")
    render_temp("t-high", 2.0, "temperature = 2.0   (flat)",
                "tail tokens rise - diverse but riskier answers")
    render_cutoff()
