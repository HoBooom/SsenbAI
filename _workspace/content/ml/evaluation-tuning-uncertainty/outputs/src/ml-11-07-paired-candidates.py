"""셀 출력 재현 소스 — ml-11-07-paired-candidates (계약 §5).

산출: outputs/ml-11-07-paired-candidates/numpy-1.webp  (1200x720, dpi=200)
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

# 같은 스냅샷·같은 fold manifest·같은 예산에서 나온 out-of-fold 점수만 한 표에 올립니다.
# 계약이 다른 실행은 아무리 점수가 좋아도 이 표에 들어오지 못합니다.
folds = np.arange(1, 6)
candidate_a = np.array([0.79, 0.82, 0.81, 0.83, 0.80])
candidate_b = np.array([0.85, 0.83, 0.68, 0.87, 0.87])

for name, scores in (("A", candidate_a), ("B", candidate_b)):
    print(
        f"{name}: folds={scores.tolist()} mean={scores.mean():.3f} "
        f"std={scores.std(ddof=1):.3f} min={scores.min():.3f}"
    )

# paired 비교 — 같은 fold에서 빼면 fold 자체의 난이도 차이가 상쇄됩니다.
difference = candidate_b - candidate_a
print("paired diff (B-A):", [round(float(value), 2) for value in difference])
print(f"mean diff={difference.mean():+.3f} wins={int((difference > 0).sum())}/5 worst={difference.min():+.2f}")
# 평균은 B가 높지만, guardrail은 최악 fold에 걸립니다.
guardrail = 0.75
for name, scores in (("A", candidate_a), ("B", candidate_b)):
    print(f"{name}: worst fold={scores.min():.2f} guardrail={guardrail} pass={bool(scores.min() >= guardrail)}")

fig, ax = plt.subplots(figsize=(6.0, 3.6))
for fold, a_score, b_score in zip(folds, candidate_a, candidate_b):
    ax.plot([0, 1], [a_score, b_score],
            color="tab:red" if b_score < a_score else "tab:blue", marker="o", linewidth=1.2)
    ax.annotate(f"fold {fold}", xy=(-0.03, a_score), fontsize=8, va="center", ha="right")
ax.axhline(guardrail, linestyle="--", color="gray", linewidth=1)
ax.text(0.35, guardrail + 0.005, "guardrail 0.75", fontsize=8, color="gray")
ax.set_xticks([0, 1])
ax.set_xticklabels(["candidate A", "candidate B"])
ax.set_xlim(-0.35, 1.15)
ax.set_ylabel("average precision")
plt.tight_layout()

OUT = Path(__file__).resolve().parents[1] / "ml-11-07-paired-candidates" / "numpy-1.webp"
OUT.parent.mkdir(parents=True, exist_ok=True)
fig.savefig(OUT, dpi=200, facecolor="white")  # bbox_inches="tight" 금지(크기 흔들림)
print(f"wrote {OUT}")
