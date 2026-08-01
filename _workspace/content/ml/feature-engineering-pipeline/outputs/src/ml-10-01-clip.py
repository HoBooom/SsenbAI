"""셀 출력 재현 소스 — ml-10-01-clip (계약 §5).

산출: outputs/ml-10-01-clip/sklearn-1.webp  (1280×600, dpi=200)
셀의 full_solution과 동일한 계산이며 plt.show() 대신 savefig로 굽는다.

    tools/viz/.venv/bin/python <this file>
"""
from __future__ import annotations

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
from pathlib import Path

DPI = 200
OUT = Path(__file__).resolve().parents[1] / "ml-10-01-clip" / "sklearn-1.webp"

import pandas as pd

# train 6행. 100은 심의에서 '현실 가능한 희귀값'으로 판정돼 삭제 대신 제한 대상이 됐습니다.
train = pd.Series([10, 12, 14, 16, 18, 100])

# 경계는 train 분위수에서만 정합니다. test를 보고 고르면 평가 분포가 변환 상태에 들어갑니다.
low, high = train.quantile([0.1, 0.9])
print(f"clip bounds  low={low:.1f}  high={high:.1f}")

# 새 행에는 저장된 경계를 적용만 합니다 — 여기서 분위수를 다시 계산하지 않습니다.
test = pd.Series([8, 20, 200])
print("test clipped", test.clip(low, high).round(1).tolist())

# 같은 상한 15와 같은 중앙값 20인데, 순서를 바꾸면 마지막 칸이 갈립니다.
raw = pd.Series([10, 20, 30, None])
print("impute -> clip", raw.fillna(20).clip(upper=15).astype(int).tolist())
print("clip -> impute", raw.clip(upper=15).fillna(20).astype(int).tolist())

# 잘린 행 수만으로는 안전을 말할 수 없습니다 — 어디가 잘렸는지는 분포에서 읽힙니다.
fig, ax = plt.subplots(figsize=(6.4, 3.0))
ax.scatter(train, [1.0] * len(train), label="train")
ax.scatter(test, [0.6] * len(test), marker="x", label="test raw")
ax.scatter(test.clip(low, high), [0.2] * len(test), marker="o", facecolors="none",
           edgecolors="C1", label="test clipped")
ax.axvline(low, linestyle="--", color="gray")
ax.axvline(high, linestyle="--", color="gray")
ax.set_ylim(0, 1.4)
ax.set_yticks([])
ax.set_xlabel("capital-gain")
ax.legend(loc="upper center", ncol=3)
plt.tight_layout()

OUT.parent.mkdir(parents=True, exist_ok=True)
fig.savefig(OUT, dpi=DPI, facecolor="white")
print(f"wrote {OUT}")
