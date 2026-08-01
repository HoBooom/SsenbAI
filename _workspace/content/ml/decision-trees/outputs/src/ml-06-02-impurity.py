"""셀 출력 재현 소스 — ml-06-02-impurity (계약 §5).

산출: outputs/ml-06-02-impurity/numpy-1.webp  (dpi=200)
셀의 full_solution과 동일한 계산이며 plt.show() 대신 savefig로 굽는다.

    tools/viz/.venv/bin/python <this file>
"""
from __future__ import annotations

import matplotlib

matplotlib.use("Agg")

from pathlib import Path

DPI = 200
OUT = Path(__file__).resolve().parents[1] / "ml-06-02-impurity" / "numpy-1.webp"

import matplotlib.pyplot as plt
import numpy as np

# balance 오름차순으로 정렬한 12건입니다. y는 접촉 성공 여부입니다.
balance = np.array([100, 150, 200, 300, 500, 700, 900, 1100, 1200, 1500, 1700, 1800])
y = np.array([0, 0, 0, 0, 0, 1, 0, 1, 1, 1, 1, 1])


def impurity(labels):
    """한 노드의 Gini와 entropy를 클래스 비율만으로 계산합니다."""
    p = np.bincount(labels, minlength=2) / len(labels)
    gini = 1.0 - (p * p).sum()
    entropy = -sum(x * np.log2(x) for x in p if x > 0)
    return gini, entropy


# 후보 임계값은 정렬된 이웃 값의 중간점입니다. 12건이면 후보는 11개뿐입니다.
cutoffs = (balance[:-1] + balance[1:]) / 2.0
parent_gini, parent_entropy = impurity(y)
print(f"parent gini={parent_gini:.3f} entropy={parent_entropy:.3f}")

weighted_gini, weighted_entropy = [], []
for k in range(1, len(y)):
    left, right = y[:k], y[k:]
    # 자식은 크기로 가중합니다 — 한 건짜리 순수한 자식이 열한 건짜리 자식을 이기지 못하게 합니다.
    w_left, w_right = len(left) / len(y), len(right) / len(y)
    weighted_gini.append(w_left * impurity(left)[0] + w_right * impurity(right)[0])
    weighted_entropy.append(w_left * impurity(left)[1] + w_right * impurity(right)[1])
    print(f"cutoff={cutoffs[k - 1]:>6.1f} gini={weighted_gini[-1]:.3f} "
          f"entropy={weighted_entropy[-1]:.3f} gain={parent_gini - weighted_gini[-1]:.3f}")

best = int(np.argmin(weighted_gini))
print(f"best cutoff={cutoffs[best]:.1f} gain={parent_gini - weighted_gini[best]:.3f}")

# 표 열한 줄보다 곡선이 빠릅니다 — 두 척도의 최저점이 같은 자리인지 봅니다.
fig, ax = plt.subplots(figsize=(6.8, 3.4))
ax.plot(cutoffs, weighted_gini, "o-", color="tab:blue", label="weighted gini")
ax.plot(cutoffs, weighted_entropy, "s-", color="tab:orange", label="weighted entropy")
ax.axvline(cutoffs[best], color="gray", linewidth=0.8, linestyle="--")
ax.set_xlabel("cutoff on balance")
ax.set_ylabel("weighted child impurity")
ax.set_ylim(0.0, 1.18)
ax.legend(loc="upper center", ncol=2)
plt.tight_layout()

OUT.parent.mkdir(parents=True, exist_ok=True)
fig.savefig(OUT, dpi=DPI, facecolor="white")
print(f"wrote {OUT}")
