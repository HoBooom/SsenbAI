"""셀 출력 재현 소스 — ml-04-03-gd-steps (계약 §5).

산출: outputs/ml-04-03-gd-steps/sklearn-1.webp  (1280×640, dpi=200)
셀의 full_solution과 동일한 계산이며 plt.show() 대신 savefig로 굽는다.

    tools/viz/.venv/bin/python <this file>
"""
from __future__ import annotations

import matplotlib

matplotlib.use("Agg")

from pathlib import Path

DPI = 200
OUT = Path(__file__).resolve().parents[1] / "ml-04-03-gd-steps" / "sklearn-1.webp"

import numpy as np
import matplotlib.pyplot as plt

# UCI Concrete 원본 행 1,45,90,135,179,224,269,314의 cement와 strength입니다.
x = np.array([540.0, 427.5, 439.0, 362.6, 286.3, 166.09, 212.0, 295.71])
y = np.array([79.986111, 41.542997, 39.300132, 71.298713,
              76.800732, 33.543007, 47.815161, 52.041648])

# 원단위 그대로면 경사 크기가 특징마다 크게 달라 학습률 하나를 고르기 어렵습니다.
# 표준화는 여기서 '보기 쉽게 만드는 장치'이며, 실무 표준화는 6.3 실습 2에서 다룹니다.
xs = (x - x.mean()) / x.std()
ys = (y - y.mean()) / y.std()
w = b = 0.0
lr = 0.2

history = []
for step in range(6):
    prediction = w * xs + b
    loss = np.mean((prediction - ys) ** 2)
    error = prediction - ys
    history.append(loss)
    if step in (0, 1, 5):
        # 출력은 '갱신 전' 상태입니다 — 아래 두 줄이 아직 실행되지 않았습니다.
        print(step, f"w={w:.4f}", f"b={b:.4f}", f"loss={loss:.4f}")
    # 경사는 오르막을 가리키므로 그 반대로 갑니다. 이 빼기가 방향을 정합니다.
    w -= lr * 2 * np.mean(error * xs)
    b -= lr * 2 * np.mean(error)

# 세 줄만 찍었지만 판단은 추세로 합니다. 여섯 스텝을 전부 그려 둡니다.
fig, ax = plt.subplots(figsize=(6.4, 3.2))
ax.plot(range(6), history, marker="o")
for step in (0, 1, 5):
    ax.annotate(f"{history[step]:.4f}", (step, history[step]), fontsize=8,
                xytext=(0, 8), textcoords="offset points", ha="center")
ax.set_xlabel("step")
ax.set_ylabel("MSE (standardized target)")
ax.set_ylim(0.80, 1.05)
plt.tight_layout()
# figure는 아래에서 파일로 굽는다.

OUT.parent.mkdir(parents=True, exist_ok=True)
fig.savefig(OUT, dpi=DPI, facecolor="white")
print(f"wrote {OUT}")
