# -*- coding: utf-8 -*-
"""ml-08-02-variance-formula 셀 출력 이미지 재현 소스.

난수를 쓰지 않는 순수 공식 그림이다. Agg · figsize/dpi 상수 · facecolor="white".
"""
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                   "ml-08-02-variance-formula")
FIGSIZE = (6.4, 3.2)
DPI = 200


def averaged_variance(trees, rho):
    return (1.0 / trees) * (1.0 + (trees - 1) * rho)


correlations = (0.0, 0.25, 0.75)
fig, ax = plt.subplots(figsize=FIGSIZE, dpi=DPI)
curve_range = range(1, 26)
for rho in correlations:
    ax.plot(list(curve_range), [averaged_variance(t, rho) for t in curve_range],
            marker="", label=f"rho={rho:.2f}")
    ax.axhline(rho, linestyle="--", linewidth=0.8, color="gray")
ax.set_xlabel("number of trees (T)")
ax.set_ylabel("variance of the average")
ax.set_ylim(0, 1.05)
ax.legend(loc="upper right")
plt.tight_layout()
os.makedirs(OUT, exist_ok=True)
fig.savefig(os.path.join(OUT, "python-1.webp"), dpi=DPI, facecolor="white")
