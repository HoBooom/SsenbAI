#!/usr/bin/env python3
"""noise-schedule-curves-states — linear vs cosine noise schedule, 2상태 프레임 (content-schema §6.1).

상태: linear(linear schedule 의 alpha_bar 곡선 강조 — 원본 정보가 빨리 사라짐)
      cosine(cosine schedule 의 alpha_bar 곡선 강조 — 더 부드럽게 사라짐)
두 곡선을 같은 축에 함께 그리고, 활성 곡선만 진하게 + t = 200/600 지점의
원본 보존 비율(alpha_bar 값)을 점과 수치로 표시. (9.4 memo ②)

수치는 실측: linear 는 betas = linspace(1e-4, 0.02, 1000)의 누적곱(본문 code 블록과
동일), cosine 은 Nichol & Dhariwal (2021)의 s=0.008 cosine 스케줄.

렌더 도구: matplotlib(vizstyle). 다중 상태 — 고정 캔버스 1280x720(conversion-spec §6.1),
모든 상태 동일 limits. 프레임 안 한글 없음.
실행(레포 루트에서):
  tools/viz/.venv/bin/python _workspace/content/math/generative-ai-math/visualizations/src/noise-schedule-curves-states.py
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]  # SsenbAI/
sys.path.insert(0, str(ROOT / "tools" / "viz"))

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from vizstyle import CANVAS, FAINT, INK, MUTED, PRIMARY

OUT = Path(__file__).resolve().parent.parent / "frames" / "noise-schedule-curves-states"
OUT.mkdir(parents=True, exist_ok=True)

T = 1000
t_axis = np.arange(T)

# linear schedule (본문 code 블록과 동일)
betas = np.linspace(1e-4, 0.02, T)
ab_linear = np.cumprod(1.0 - betas)

# cosine schedule (s = 0.008)
s = 0.008
f_t = np.cos((t_axis / T + s) / (1 + s) * np.pi / 2) ** 2
ab_cosine = f_t / f_t[0]

MARK_T = [200, 600]


def render(state, active, inactive, act_name, inact_name, title, subtitle):
    f = plt.figure(figsize=(12.8, 7.2), dpi=100)
    f.patch.set_facecolor(CANVAS)
    ax = f.add_axes([0.09, 0.12, 0.86, 0.66])
    ax.set_facecolor(CANVAS)

    ax.plot(t_axis, inactive, color=FAINT, linewidth=2.4, zorder=2,
            label=f"{inact_name} (for comparison)")
    ax.plot(t_axis, active, color=PRIMARY, linewidth=4.2, zorder=4,
            label=f"{act_name} schedule")

    for tm in MARK_T:
        v = float(active[tm])
        ax.plot([tm], [v], "o", color=PRIMARY, markersize=11, zorder=5,
                markeredgecolor=INK, markeredgewidth=1.4)
        ax.annotate(f"t = {tm}\nalpha_bar = {v:.2f}", xy=(tm, v),
                    xytext=(tm + 45, v + 0.14), fontsize=13.5, color=INK,
                    fontweight="bold",
                    arrowprops=dict(arrowstyle="-|>", color=INK, lw=1.8))

    ax.set_xlim(0, T)
    ax.set_ylim(0, 1.06)
    ax.set_xlabel("t  (diffusion step)", fontsize=13.5, color=INK)
    ax.set_ylabel("alpha_bar  (original signal kept)", fontsize=13.5, color=INK)
    for spine in ["top", "right"]:
        ax.spines[spine].set_visible(False)
    for spine in ["left", "bottom"]:
        ax.spines[spine].set_color(MUTED)
    ax.tick_params(colors=MUTED, labelsize=10.5)
    ax.grid(axis="y", color=FAINT, linewidth=0.8, alpha=0.6)
    leg = ax.legend(loc="upper right", frameon=False, fontsize=13)
    for txt in leg.get_texts():
        txt.set_color(INK)

    f.text(0.5, 0.935, title, ha="center", fontsize=23, color=PRIMARY, fontweight="bold")
    f.text(0.5, 0.875, subtitle, ha="center", fontsize=15, color=MUTED)

    f.savefig(OUT / f"{state}.webp", format="webp", facecolor=CANVAS, dpi=100)
    plt.close(f)
    print("saved", state, {tm: round(float(active[tm]), 3) for tm in MARK_T})


if __name__ == "__main__":
    render("linear", ab_linear, ab_cosine, "linear", "cosine",
           "linear schedule — information fades fast",
           "alpha_bar drops steeply: by t = 600 almost no original signal is left")
    render("cosine", ab_cosine, ab_linear, "cosine", "linear",
           "cosine schedule — information fades gently",
           "alpha_bar stays higher for longer, easing the model's task at early steps")
