"""셀 출력 재현 소스 — ml-05-03-boundary-points (계약 §5).

산출: outputs/ml-05-03-boundary-points/numpy-1.webp  (1280x640, dpi=200)
셀의 full_solution과 동일한 계산이며 plt.show() 대신 savefig로 굽는다.

    tools/viz/.venv/bin/python <this file>
"""
from __future__ import annotations

import matplotlib

matplotlib.use("Agg")

from pathlib import Path

DPI = 200
OUT = Path(__file__).resolve().parents[1] / "ml-05-03-boundary-points" / "numpy-1.webp"

import matplotlib.pyplot as plt
import numpy as np

# 특징 두 개짜리 좌표 네 점과, 이미 학습이 끝났다고 가정한 계수·절편입니다.
points = {"A": (-1.0, 1.0), "B": (0.0, 0.0), "C": (1.0, 0.0), "D": (0.0, 1.0)}
w = np.array([1.0, -1.0])
b = 0.2

for name, coordinates in points.items():
    # 점수는 경계까지의 방향 있는 거리입니다 — 부호가 곧 어느 쪽인지입니다.
    score = float(np.dot(w, coordinates) + b)
    probability = 1.0 / (1.0 + np.exp(-score))
    prediction = int(probability >= 0.5)
    print(f"{name}: score={score:+.1f} p={probability:.3f} class={prediction}")

# 경계 w·x + b = 0을 x2에 대해 풀면 x2 = x1 + 0.2인 직선 하나입니다.
line_x = np.linspace(-1.8, 1.8, 2)
fig, ax = plt.subplots(figsize=(6.4, 3.2))
ax.plot(line_x, line_x + 0.2, color="black", linewidth=1.2, label="boundary (p=0.5)")
for name, (x1, x2) in points.items():
    p = 1.0 / (1.0 + np.exp(-(float(np.dot(w, (x1, x2))) + b)))
    ax.plot([x1], [x2], "o", color="tab:red" if p >= 0.5 else "tab:blue")
    ax.annotate(f"{name} p={p:.2f}", (x1, x2), textcoords="offset points", xytext=(8, 6))
ax.set_xlim(-1.8, 1.8)
ax.set_ylim(-0.8, 1.9)
ax.set_xlabel("x1")
ax.set_ylabel("x2")
ax.legend(loc="lower right")
plt.tight_layout()

OUT.parent.mkdir(parents=True, exist_ok=True)
fig.savefig(OUT, dpi=DPI, facecolor="white")
print(f"wrote {OUT}")
