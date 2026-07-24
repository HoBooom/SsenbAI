#!/usr/bin/env python3
"""mean-spread-overlay-states — 같은 평균의 두 정규분포를 '겹쳐' 비교하는 2상태 프레임.

상태: narrow(sigma=0.7 강조, 넓은 곡선은 옅은 윤곽) / wide(sigma=2.1 강조, 좁은 곡선 옅게).
학습 포인트: 두 곡선이 같은 평균선(mu=0)을 공유하는데도 +/-1 sigma 폭이 3배 다르다 —
'평균만 알면 분포를 안다'는 오해 해소. 두 상태 동일 limits, 고정 캔버스 저장.

실행: tools/viz/.venv/bin/python mean-spread-overlay-states.py
"""
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
sys.path.insert(0, str(Path(__file__).resolve().parents[6] / "tools" / "viz"))
from vizstyle import CANVAS, INK, PRIMARY, MUTED, FAINT, plt  # noqa: E402
import numpy as np  # noqa: E402

OUT = Path(__file__).resolve().parents[1] / "frames" / "mean-spread-overlay-states"
OUT.mkdir(parents=True, exist_ok=True)

MU = 0.0
SIGMAS = {"narrow": 0.7, "wide": 2.1}
XLIM = (-7.0, 7.0)
PEAK = 1.0 / (0.7 * np.sqrt(2 * np.pi))
YLIM = (0.0, PEAK * 1.32)   # 위 여백 — 평균 라벨이 제목과 겹치지 않게


def pdf(x, sigma):
    return np.exp(-0.5 * ((x - MU) / sigma) ** 2) / (sigma * np.sqrt(2 * np.pi))


def render(state):
    focus = SIGMAS[state]
    other = SIGMAS["wide" if state == "narrow" else "narrow"]
    xs = np.linspace(*XLIM, 900)

    f, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    f.patch.set_facecolor(CANVAS)
    ax.set_facecolor(CANVAS)

    # 두 곡선을 항상 겹쳐 그림 — 비강조 곡선은 옅은 윤곽만
    ax.plot(xs, pdf(xs, other), color=FAINT, linewidth=2.2, zorder=2)
    ax.fill_between(xs, pdf(xs, focus), color=PRIMARY, alpha=0.14, zorder=1)
    ax.plot(xs, pdf(xs, focus), color=PRIMARY, linewidth=3.2, zorder=3)

    # 공통 평균선 — 두 상태에서 완전히 같은 자리
    ax.plot([MU, MU], [0, PEAK * 1.02], color=INK, linewidth=2.0,
            linestyle="--", zorder=4)
    ax.text(MU, PEAK * 1.06, "same mean  mu = 0", ha="center", va="bottom",
            fontsize=15, color=INK, fontweight="bold")

    # 강조 곡선의 +/- 1 sigma 폭
    y_arrow = pdf(np.array([MU]), focus)[0] * 0.42
    ax.annotate("", xy=(MU - focus, y_arrow), xytext=(MU + focus, y_arrow),
                arrowprops=dict(arrowstyle="<->", color=PRIMARY, lw=2.4), zorder=5)
    ax.text(MU + focus + 0.45, y_arrow, f"+/- 1 sigma  (sigma = {focus})",
            ha="left", va="center", fontsize=14, color=PRIMARY, fontweight="bold")
    for s in (-1, 1):
        ax.plot([MU + s * focus] * 2, [0, y_arrow], color=PRIMARY,
                linewidth=1.2, linestyle=":", alpha=0.8, zorder=2)

    title = ("narrow spread   (sigma = 0.7)" if state == "narrow"
             else "wide spread   (sigma = 2.1)")
    ax.text(0.03, 0.94, title, transform=ax.transAxes, fontsize=21,
            color=PRIMARY, fontweight="bold")
    ax.text(0.03, 0.87, "two normal distributions, same mean 0 - overlaid",
            transform=ax.transAxes, fontsize=14, color=MUTED)

    ax.set_xlim(*XLIM)
    ax.set_ylim(*YLIM)
    ax.set_xlabel("x", fontsize=13, color=INK)
    ax.set_ylabel("probability density  p(x)", fontsize=13, color=INK)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(MUTED)
    ax.tick_params(colors=MUTED, labelsize=11)

    f.savefig(OUT / f"{state}.webp", format="webp", facecolor=CANVAS, dpi=100)
    plt.close(f)
    print("saved", state + ".webp")


if __name__ == "__main__":
    render("narrow")
    render("wide")
