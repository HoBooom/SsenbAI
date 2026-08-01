"""셀 출력 재현 소스 — ml-06-06-monitor (계약 §5).

산출: outputs/ml-06-06-monitor/pandas-1.webp  (dpi=200)
셀의 full_solution과 동일한 계산이며 plt.show() 대신 savefig로 굽는다.

    tools/viz/.venv/bin/python <this file>
"""
from __future__ import annotations

import matplotlib

matplotlib.use("Agg")

from pathlib import Path

DPI = 200
OUT = Path(__file__).resolve().parents[1] / "ml-06-06-monitor" / "pandas-1.webp"

import matplotlib.pyplot as plt
import pandas as pd

# 어제 하루치 서빙 로그입니다. 캠페인 결과 라벨은 몇 주 뒤에야 돌아옵니다.
# leaf 는 위 정책 트리의 잎 번호입니다 — 1(접촉 안 함) · 3(젊은 층 제외) · 4(접촉 권장).
logs = pd.DataFrame({
    "leaf": [1, 4, 4, 3, 4, 1],
    "prediction": [0, 1, 1, 0, 1, 0],
    "human_override": [0, 0, 1, 0, 1, 0],
    "missing_required": [0, 0, 0, 1, 0, 0],
    "age": [31, 44, 52, 29, 61, 38],
})
# 승인 시점의 잎 점유율입니다. 오늘 값과 견줄 기준선이라 artifact에 저장해 둡니다.
baseline = pd.Series({1: 0.33, 3: 0.42, 4: 0.25})

print("requests", len(logs))
print("override_rate", f"{logs['human_override'].mean():.3f}")
print("invalid_rate", f"{logs['missing_required'].mean():.3f}")
print("age_mean", f"{logs['age'].mean():.1f}")

# 라벨이 없어도 오늘 볼 수 있는 구조 지표입니다.
today = logs["leaf"].value_counts(normalize=True).reindex(baseline.index).fillna(0.0)
for leaf in baseline.index:
    print(f"leaf {leaf} baseline={baseline[leaf]:.2f} today={today[leaf]:.2f} "
          f"shift={today[leaf] - baseline[leaf]:+.2f}")
print("max_shift", f"{float((today - baseline).abs().max()):.2f}")

fig, ax = plt.subplots(figsize=(6.4, 3.2))
positions = range(len(baseline))
ax.bar([p - 0.2 for p in positions], baseline.values, width=0.4, color="tab:blue", label="baseline")
ax.bar([p + 0.2 for p in positions], today.values, width=0.4, color="tab:orange", label="today")
ax.set_xticks(list(positions))
ax.set_xticklabels([f"leaf {i}" for i in baseline.index])
ax.set_ylabel("share of requests")
ax.set_ylim(0, 0.72)
ax.legend(loc="upper left")
plt.tight_layout()

OUT.parent.mkdir(parents=True, exist_ok=True)
fig.savefig(OUT, dpi=DPI, facecolor="white")
print(f"wrote {OUT}")
