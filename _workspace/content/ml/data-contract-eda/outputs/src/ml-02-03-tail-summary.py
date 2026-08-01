"""재현 소스 — 셀 `ml-02-03-tail-summary`의 그림 출력.

셀 `full_solution`과 동일한 데이터·동일한 그리기 호출을 쓰고 `plt.show()` 자리에서
`savefig`만 한다. 결정론: 난수 없음(고정 배열), figsize·dpi 상수, bbox_inches 미사용.

    tools/viz/.venv/bin/python _workspace/content/ml/data-contract-eda/outputs/src/ml-02-03-tail-summary.py
"""
from __future__ import annotations

import pathlib

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

# 셀 코드와 같은 줄 — 한글 라벨을 그릴 폰트 후보를 순서대로 시도한다.
plt.rcParams["font.family"] = ["AppleGothic", "Malgun Gothic", "NanumGothic", "DejaVu Sans"]

OUT = pathlib.Path(__file__).resolve().parents[1] / "ml-02-03-tail-summary" / "numpy-1.webp"
FIGSIZE = (7.2, 2.8)
DPI = 150

counts = np.array([0, 1, 2, 3, 4, 5, 8, 13, 21, 144])
median = float(np.median(counts))
p90 = float(np.quantile(counts, 0.90))
mean = float(counts.mean())

fig, ax = plt.subplots(figsize=FIGSIZE, dpi=DPI)
ax.scatter(counts, np.zeros_like(counts), s=70, color="tab:blue", zorder=3, label="관측값 10건")
ax.axvline(median, color="tab:green", linestyle="-", linewidth=2, label=f"중앙값 {median:.1f}")
ax.axvline(mean, color="tab:red", linestyle="--", linewidth=2, label=f"평균 {mean:.1f}")
ax.axvline(p90, color="tab:orange", linestyle=":", linewidth=2, label=f"p90 {p90:.1f}")
ax.set_yticks([])
ax.set_ylim(-1, 1)
ax.set_xlim(-8, 155)
ax.set_xlabel("시간당 대여 수")
ax.legend(loc="upper center", bbox_to_anchor=(0.5, 1.32), ncol=4, fontsize=9, frameon=False)
fig.subplots_adjust(left=0.04, right=0.98, top=0.78, bottom=0.26)

OUT.parent.mkdir(parents=True, exist_ok=True)
fig.savefig(OUT, dpi=DPI, facecolor="white")
print(OUT, fig.get_size_inches() * DPI)
