"""셀 출력 재현 소스 — ml-05-01-sigmoid-table (계약 §5).

산출: outputs/ml-05-01-sigmoid-table/numpy-1.webp  (1280x640, dpi=200)
셀의 full_solution과 동일한 계산이며 plt.show() 대신 savefig로 굽는다.

    tools/viz/.venv/bin/python <this file>
"""
from __future__ import annotations

import matplotlib

matplotlib.use("Agg")

from pathlib import Path

DPI = 200
OUT = Path(__file__).resolve().parents[1] / "ml-05-01-sigmoid-table" / "numpy-1.webp"

import matplotlib.pyplot as plt
import numpy as np

# 검토 모델이 낸 선형 점수 다섯 개입니다. 범위 제한이 없어 그대로는 확률로 못 씁니다.
scores = np.array([-4.0, -1.0, 0.0, 1.0, 4.0])
# odds — 점수를 지수로 되돌리면 "일어남 대 안 일어남"의 비가 됩니다.
odds = np.exp(scores)
# sigmoid — 그 비를 다시 0~1 구간으로 접습니다. 순서는 그대로 보존됩니다.
probabilities = 1.0 / (1.0 + np.exp(-scores))

for z, o, p in zip(scores, odds, probabilities):
    print(f"z={z:+.1f} odds={o:.3f} p={p:.3f}")

# 다섯 줄보다 곡선이 빠릅니다 — z=0이 정확히 p=0.5에 앉는지 눈으로 확인합니다.
grid = np.linspace(-6.0, 6.0, 241)
fig, ax = plt.subplots(figsize=(6.4, 3.2))
ax.plot(grid, 1.0 / (1.0 + np.exp(-grid)), color="tab:blue", label="sigmoid")
ax.plot(scores, probabilities, "o", color="tab:orange", label="five scores")
ax.axhline(0.5, color="gray", linewidth=0.8, linestyle="--")
ax.axvline(0.0, color="gray", linewidth=0.8, linestyle="--")
ax.set_xlabel("z (log-odds)")
ax.set_ylabel("p (positive probability)")
ax.set_ylim(-0.05, 1.05)
ax.legend(loc="upper left")
plt.tight_layout()

OUT.parent.mkdir(parents=True, exist_ok=True)
fig.savefig(OUT, dpi=DPI, facecolor="white")
print(f"wrote {OUT}")
