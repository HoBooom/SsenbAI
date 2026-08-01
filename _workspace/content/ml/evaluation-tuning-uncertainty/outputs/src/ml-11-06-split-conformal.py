"""셀 출력 재현 소스 — ml-11-06-split-conformal (계약 §5).

산출: outputs/ml-11-06-split-conformal/sklearn-1.webp  (1440x720, dpi=200)
셀의 full_solution과 동일한 계산·동일한 플롯이며, plt.show() 대신 savefig로 굽는다.
난수는 셀과 같은 고정 시드를 쓴다.

    tools/viz/.venv/bin/python <this file>
"""
from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # 백엔드 고정(계약 §5.1)

import matplotlib.pyplot as plt
import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split

# Concrete(1,030행)를 본뜬 배합 데이터입니다. 강한 배합일수록 강도의 절대 편차가 큽니다
# — 실제 재료 데이터의 성질이고, 고정 폭 구간의 한계가 여기서 드러납니다.
rng = np.random.default_rng(5)
n = 1030
cement = rng.uniform(100, 500, n)
water = rng.uniform(120, 240, n)
age = rng.uniform(3, 120, n)
strength = 8 + 0.11 * cement - 0.045 * water + 0.09 * age
X = np.column_stack([cement, water, age])
y = strength * (1 + 0.25 * rng.normal(0, 1, n))

# 세 역할로 나눕니다 — 학습 / 분위수 계산(calibration) / 검증.
X_fit, X_rest, y_fit, y_rest = train_test_split(X, y, test_size=0.5, random_state=1)
X_calibration, X_test, y_calibration, y_test = train_test_split(
    X_rest, y_rest, test_size=0.5, random_state=2
)
model = RandomForestRegressor(n_estimators=200, max_depth=8, random_state=0, n_jobs=1)
model.fit(X_fit, y_fit)

# conformity score는 calibration에서 잰 '절대 잔차'입니다. 모델의 자신감이 아니라 실패 기록입니다.
calibration_residual = np.abs(y_calibration - model.predict(X_calibration))
alpha = 0.10
# n이 아니라 n+1을 곱합니다 — 아직 보지 못한 새 예측 하나를 셈에 넣기 위해서입니다.
k = int(np.ceil((len(calibration_residual) + 1) * (1 - alpha)))
q = float(np.sort(calibration_residual)[k - 1])

prediction = model.predict(X_test)
lower, upper = prediction - q, prediction + q
covered = (y_test >= lower) & (y_test <= upper)
print(f"calibration rows={len(y_calibration)} alpha={alpha:.2f} k={k} q={q:.2f}")
print(f"empirical coverage={covered.mean():.3f} mean width={np.mean(upper - lower):.2f}")

# 평균 coverage 90%가 모든 구간에서 90%라는 뜻은 아닙니다. slice에서 다시 잽니다.
low_cement = X_test[:, 0] < 300
print(f"cement<300 : coverage={covered[low_cement].mean():.3f} n={int(low_cement.sum())}")
print(f"cement>=300: coverage={covered[~low_cement].mean():.3f} n={int((~low_cement).sum())}")

# 예측값 전 구간에서 고르게 60건만 뽑아 그립니다(낮은 쪽만 보면 폭 문제가 안 보입니다).
sorted_order = np.argsort(prediction)
order = sorted_order[:: max(1, len(sorted_order) // 60)][:60]
fig, ax = plt.subplots(figsize=(7.2, 3.6))
ax.fill_between(range(60), lower[order], upper[order], color="tab:blue", alpha=0.20,
                label=f"90% interval (+-{q:.1f})")
ax.plot(range(60), prediction[order], color="tab:blue", linewidth=1, label="prediction")
ax.scatter(range(60), y_test[order], s=14, color="tab:gray", label="actual")
missed = ~covered[order]
ax.scatter(np.flatnonzero(missed), y_test[order][missed], s=40, color="tab:red",
           zorder=3, label="outside interval")
ax.set_xlabel("test rows (sorted by prediction)")
ax.set_ylabel("strength (MPa)")
ax.legend(fontsize=8, ncol=2)
plt.tight_layout()

OUT = Path(__file__).resolve().parents[1] / "ml-11-06-split-conformal" / "sklearn-1.webp"
OUT.parent.mkdir(parents=True, exist_ok=True)
fig.savefig(OUT, dpi=200, facecolor="white")  # bbox_inches="tight" 금지(크기 흔들림)
print(f"wrote {OUT}")
