"""셀 출력 재현 소스 — ml-04-05-collinearity-jitter (계약 §5).

산출: outputs/ml-04-05-collinearity-jitter/sklearn-1.webp  (1600×600, dpi=200)
셀의 full_solution과 동일한 계산이며 plt.show() 대신 savefig로 굽는다.

    tools/viz/.venv/bin/python <this file>
"""
from __future__ import annotations

import matplotlib

matplotlib.use("Agg")

from pathlib import Path

DPI = 200
OUT = Path(__file__).resolve().parents[1] / "ml-04-05-collinearity-jitter" / "sklearn-1.webp"

import numpy as np
import matplotlib.pyplot as plt
from sklearn.linear_model import LinearRegression

# UCI 실제 20행: cement, slag, fly_ash, strength
rows = np.array([
    [540,0,0,79.986111], [427.5,47.5,0,41.542997], [439,177,0,39.300132],
    [362.6,189,0,71.298713], [286.3,200.9,0,76.800732], [166.09,0,163.27,33.543007],
    [212,0,124.78,47.815161], [295.71,0,95.64,52.041648], [277.19,97.82,24.46,66.824014],
    [285,190,0,53.579180], [178.03,129.8,118.6,48.587374], [387,20,94,45.898417],
    [393,0,0,39.604880], [181.9,272.8,0,12.372647], [236,0,0,9.990507],
    [236,157,0,20.416074], [141.3,212,0,39.662107], [350,0,0,29.978416],
    [393,0,0,48.794217], [156,243,0,37.362704],
], dtype=float)
base, y = rows[:, :3], rows[:, 3]

# 업무에서 흔히 요청되는 '총 결합재' 열입니다. 세 열의 정확한 합이라 새 정보가 0입니다.
binder = base.sum(axis=1, keepdims=True)
X_exact = np.c_[base, binder]
# 반올림 오차 정도의 아주 작은 교란입니다. 난수가 아니라 결정론적 값입니다.
X_jitter = np.c_[base, binder + np.linspace(-0.01, 0.01, len(base))[:, None]]

exact = LinearRegression().fit(X_exact, y)
jitter = LinearRegression().fit(X_jitter, y)

# rank가 열 수보다 작으면 '독립 방향'이 모자란다는 뜻입니다.
rank = np.linalg.matrix_rank(X_exact)
print("rank", rank, "of", X_exact.shape[1])
print("rank_deficient", rank < X_exact.shape[1])
print("coef_exact", np.round(exact.coef_, 3).tolist())
print("coef_jitter", np.round(jitter.coef_, 3).tolist())
print("prediction_shift_max", f"{np.max(np.abs(exact.predict(X_exact) - jitter.predict(X_jitter))):.3f}")

# 계수와 예측이 같은 폭으로 흔들리지 않는다는 것이 이 절의 핵심입니다.
# 왼쪽은 log 축이어야 둘이 한 화면에 들어옵니다 — 그 사실 자체가 격차의 크기입니다.
fig, (ax_coef, ax_pred) = plt.subplots(1, 2, figsize=(8.0, 3.0))
labels = ["cement", "slag", "fly_ash", "binder"]
pos = np.arange(len(labels))
ax_coef.bar(pos - 0.2, np.abs(exact.coef_), width=0.4, label="exact binder")
ax_coef.bar(pos + 0.2, np.abs(jitter.coef_), width=0.4, label="jittered binder")
ax_coef.set_yscale("log")
ax_coef.set_xticks(pos)
ax_coef.set_xticklabels(labels, fontsize=8)
ax_coef.set_ylabel("|coefficient| (log)")
ax_coef.set_ylim(1e-3, 1e5)
ax_coef.legend(loc="upper left", fontsize=8)

ax_pred.plot(exact.predict(X_exact), marker="o", linestyle="none", label="exact binder")
ax_pred.plot(jitter.predict(X_jitter), marker="x", linestyle="none", label="jittered binder")
ax_pred.set_xlabel("row")
ax_pred.set_ylabel("prediction (MPa)")
ax_pred.legend(loc="upper right", fontsize=8)
plt.tight_layout()
# figure는 아래에서 파일로 굽는다.

OUT.parent.mkdir(parents=True, exist_ok=True)
fig.savefig(OUT, dpi=DPI, facecolor="white")
print(f"wrote {OUT}")
