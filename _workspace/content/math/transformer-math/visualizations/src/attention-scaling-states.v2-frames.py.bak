#!/usr/bin/env python3
"""attention-scaling-states — scaling 유무에 따른 attention weight 분포 2상태 프레임 (content-schema §6.1).

상태: unscaled(1/sqrt(d)로 나누지 않음 — 점수 분산이 커 softmax가 한 토큰에 쏠림)
      scaled(1/sqrt(d)로 나눔 — 점수 분산이 안정되어 여러 토큰에 고르게 분산).

하나의 query가 여러 key와 내적한 실제 점수(가짜 데이터 아님)를 softmax에 통과시켜,
스케일링 유무가 attention weight 분포의 '뾰족함'을 어떻게 바꾸는지 막대그래프로 비교한다.
차원 d를 충분히 크게(=64) 잡아 스케일링 효과가 뚜렷이 드러나게 했다.

렌더 도구: matplotlib (기하 Scene이 아닌 단순 플롯 — math-track.md §5 renderer 허용).
실행: python3 attention-scaling-states.py  → ../frames/attention-scaling-states/{state}.webp
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

# SsenbAI math viz 팔레트 (design.md / apple-design-system 정합 — math-track.md §5)
CANVAS = "#ffffff"
INK = "#1d1d1f"
PRIMARY = "#0066cc"
MUTED = "#86868b"

OUT = Path(__file__).resolve().parent.parent / "frames" / "attention-scaling-states"

D = 64                 # key/query 차원 — 크게 잡아 스케일링 효과가 드러나도록
N_KEYS = 6             # query 하나가 바라보는 key 토큰 수
TOKENS = ["tok1", "tok2", "tok3", "tok4", "tok5", "tok6"]


def softmax(x: np.ndarray) -> np.ndarray:
    z = x - x.max()
    e = np.exp(z)
    return e / e.sum()


def compute():
    """고정 seed로 query 1개 · key 6개를 뽑아 실제 내적 점수를 계산한다."""
    rng = np.random.default_rng(88)
    q = rng.standard_normal(D)
    keys = rng.standard_normal((N_KEYS, D))
    scores = keys @ q                      # 내적 점수 6개 (분산 ~ D)
    unscaled_w = softmax(scores)
    scaled_w = softmax(scores / np.sqrt(D))
    return scores, unscaled_w, scaled_w


def render(state: str, weights: np.ndarray, scores: np.ndarray, title: str, note: str) -> None:
    fig, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    fig.patch.set_facecolor(CANVAS)
    ax.set_facecolor(CANVAS)

    x = np.arange(N_KEYS)
    bars = ax.bar(x, weights, width=0.62, color=PRIMARY, zorder=3)

    # 막대 위에 확률값 라벨
    for xi, w in zip(x, weights):
        ax.text(xi, w + 0.018, f"{w*100:.1f}%", ha="center", va="bottom",
                fontsize=13, color=INK, fontweight="bold")

    ax.text(0.02, 0.98, title, transform=ax.transAxes, fontsize=22,
            color=PRIMARY, fontweight="bold", va="top")
    ax.text(0.02, 0.905, note, transform=ax.transAxes, fontsize=14,
            color=MUTED, va="top")

    ax.set_ylim(0, 1.20)
    ax.set_xticks(x)
    ax.set_xticklabels(TOKENS, fontsize=13, color=INK)
    ax.set_ylabel("attention weight", fontsize=13, color=INK)
    ax.set_xlabel("key tokens", fontsize=13, color=INK)
    ax.set_yticks(np.linspace(0, 1.0, 6))
    for spine in ["top", "right"]:
        ax.spines[spine].set_visible(False)
    for spine in ["left", "bottom"]:
        ax.spines[spine].set_color(MUTED)
    ax.tick_params(colors=MUTED, labelsize=11)
    ax.set_axisbelow(True)
    ax.grid(axis="y", color=MUTED, alpha=0.18, zorder=0)

    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / f"{state}.webp", format="webp", bbox_inches="tight",
                facecolor=CANVAS, dpi=100)
    plt.close(fig)
    print(f"rendered {state}.webp  weights={np.round(weights, 4)}  max={weights.max():.4f}")


if __name__ == "__main__":
    scores, unscaled_w, scaled_w = compute()
    print("raw scores (q . k):", np.round(scores, 2))
    render("unscaled", unscaled_w, scores,
           "No scaling", "raw scores / 1  (score variance grows with d)")
    render("scaled", scaled_w, scores,
           "Scaled by 1 / sqrt(d)", "raw scores / sqrt(64)  (variance stabilized)")
