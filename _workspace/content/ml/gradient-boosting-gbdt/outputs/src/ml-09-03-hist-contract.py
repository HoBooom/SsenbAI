from pathlib import Path
import pandas as pd

data_path = Path("data/iranian_churn_24.csv")
required_columns = [
    "source_row", "call_failure", "complains", "subscription_length",
    "seconds_of_use", "age", "churn",
]
if not data_path.is_file():
    raise FileNotFoundError(f"required lesson data not found: {data_path}")
data = pd.read_csv(data_path)
if data.columns.tolist() != required_columns:
    raise ValueError(f"columns must be {required_columns}")
if not all(pd.api.types.is_integer_dtype(data[name]) for name in required_columns):
    raise TypeError("Iranian Churn extract columns must all be integer dtype")
if data.isna().any().any():
    raise ValueError("UCI extract must not contain missing values")
if len(data) != 24 or data["churn"].value_counts().to_dict() != {0: 12, 1: 12}:
    raise ValueError("expected the documented 24-row stratified extract")

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

font_family = None
for candidate in ("AppleGothic", "Noto Sans CJK KR", "Noto Sans KR", "Arial Unicode MS"):
    try:
        font_manager.findfont(candidate, fallback_to_default=False)
    except ValueError:
        continue
    font_family = candidate
    break
if font_family is None:
    raise RuntimeError("Korean font required: AppleGothic or Noto Sans CJK KR")
plt.rcParams["font.family"] = font_family
plt.rcParams["axes.unicode_minus"] = False

# 고정 크기와 경로로 같은 교육 그림을 다시 만듭니다.
output_root = Path(globals().get("__file__", "outputs/src/ml-09-03-hist-contract.py")).resolve().parents[1]
output_path = output_root / "ml-09-03-hist-contract" / "numpy-1.webp"
output_path.parent.mkdir(parents=True, exist_ok=True)

import numpy as np

# UCI Iranian Churn 실제 24행의 Seconds of Use와 Churn을 CSV에서 읽습니다.
seconds = data["seconds_of_use"].to_numpy(dtype=int)
y = data["churn"].to_numpy(dtype=int)
edges = np.array([0, 1000, 3000, 6000, 10000, 20000])
bin_id = np.clip(np.searchsorted(edges, seconds, side="right") - 1, 0, len(edges) - 2)

for index in range(len(edges) - 1):
    mask = bin_id == index
    if mask.any():
        rate = y[mask].mean()
        print(f"[{edges[index]},{edges[index + 1]}) n={mask.sum()} churn={rate:.3f}")
    else:
        print(f"[{edges[index]},{edges[index + 1]}) n=0 churn=NA")
print("library_executed", False)

# support와 이탈률을 분리해 작은 bin의 비율을 과대해석하지 않습니다.
support = np.array([(bin_id == i).sum() for i in range(len(edges) - 1)])
rates = np.array([y[bin_id == i].mean() if (bin_id == i).any() else np.nan for i in range(len(edges) - 1)])
labels = [f"{edges[i]}–{edges[i + 1]}" for i in range(len(edges) - 1)]
fig, axes = plt.subplots(1, 2, figsize=(6.4, 3.2), dpi=200)
axes[0].barh(labels, support, color="#377dff")
axes[0].set(xlabel="표본 수", title="구간별 표본 수")
axes[1].barh(labels, rates, color="#de7557")
axes[1].set(xlabel="이탈률", xlim=(0, 1), title="교육 fixture 이탈률")
for ax in axes:
    ax.grid(axis="x", color="#dedbd3", linewidth=0.6)
fig.tight_layout()
fig.savefig(output_path, dpi=200, facecolor="white")
plt.close(fig)
