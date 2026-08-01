"""셀 출력 재현 소스 — ml-10-03-crossfit (계약 §5).

산출: outputs/ml-10-03-crossfit/sklearn-1.webp  (1280×640, dpi=200)
셀의 full_solution과 동일한 계산이며 plt.show() 대신 savefig로 굽는다.

    tools/viz/.venv/bin/python <this file>
"""
from __future__ import annotations

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
from pathlib import Path

DPI = 200
OUT = Path(__file__).resolve().parents[1] / "ml-10-03-crossfit" / "sklearn-1.webp"

import pandas as pd
from sklearn.model_selection import KFold

# 범주 C는 행이 하나뿐입니다 — naive 평균이 그 행의 정답을 그대로 베끼는 자리입니다.
df = pd.DataFrame({"cat": ["A", "A", "A", "B", "B", "C"], "y": [1, 1, 0, 0, 1, 1]})
global_mean = df["y"].mean()
print(f"global mean {global_mean:.3f}")

# 틀린 순서 — development train 전체로 범주 평균을 만들어 같은 행에 붙입니다.
naive = df["cat"].map(df.groupby("cat")["y"].mean())

# 올바른 순서 — 각 행은 자기가 빠진 fold에서 계산한 통계만 받습니다.
oof = pd.Series(index=df.index, dtype=float)
for train_idx, valid_idx in KFold(3, shuffle=True, random_state=42).split(df):
    stats = df.iloc[train_idx].groupby("cat")["y"].agg(["sum", "count"])
    # smoothing — 관측이 적은 범주의 0·1을 전체 평균 쪽으로 당깁니다(m=2).
    encoded = (stats["sum"] + 2 * global_mean) / (stats["count"] + 2)
    # 그 fold에 없던 범주는 전체 평균으로 fallback합니다.
    oof.iloc[valid_idx] = df.iloc[valid_idx]["cat"].map(encoded).fillna(global_mean)

out = df.assign(naive=naive.round(3), oof=oof.round(3))
# 점수가 아니라 이 열이 판정 근거입니다 — naive가 y를 그대로 복사한 행을 찾습니다.
out["copied_y"] = (out["naive"] == out["y"]).map({True: "yes", False: ""})
print(out.to_string(index=False))

# 표의 세로줄보다 이 그림이 빠릅니다 — naive 막대만 별(y)에 붙어 있습니다.
x = range(len(out))
fig, ax = plt.subplots(figsize=(6.4, 3.2))
ax.bar([i - 0.2 for i in x], out["naive"], width=0.4, label="naive")
ax.bar([i + 0.2 for i in x], out["oof"], width=0.4, label="out-of-fold")
ax.plot(list(x), out["y"], "k*", markersize=13, linestyle="none", label="y (label)")
ax.set_xticks(list(x))
ax.set_xticklabels(out["cat"])
ax.set_xlabel("category")
ax.set_ylabel("encoded value")
ax.set_ylim(0, 1.35)
ax.legend(loc="upper center", ncol=3)
plt.tight_layout()

OUT.parent.mkdir(parents=True, exist_ok=True)
fig.savefig(OUT, dpi=DPI, facecolor="white")
print(f"wrote {OUT}")
