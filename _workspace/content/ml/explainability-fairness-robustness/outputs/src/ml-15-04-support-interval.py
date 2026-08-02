# 같은 80%라도 support가 다르면 Wilson 구간의 폭이 달라집니다.
# 점 추정값보다 불확실성 범위를 함께 보고 다음 수집 판단을 내립니다.
from pathlib import Path

import numpy as np
import pandas as pd

def wilson_interval(success, total, z=1.96):
    proportion = success / total
    denominator = 1 + z**2 / total
    center = (proportion + z**2 / (2 * total)) / denominator
    half = z * np.sqrt(
        proportion * (1 - proportion) / total
        + z**2 / (4 * total**2)
    ) / denominator
    return center - half, center + half

data_path = Path("data/support_counts.csv")
if not data_path.is_file():
    raise FileNotFoundError(f"missing data file: {data_path}")
frame = pd.read_csv(data_path, float_precision="round_trip")
required_columns = ["slice", "success", "total"]
if frame.columns.tolist() != required_columns:
    raise ValueError(f"expected columns {required_columns}, got {frame.columns.tolist()}")
if frame[required_columns].isna().any().any():
    raise ValueError("support CSV contains missing values")
if not pd.api.types.is_string_dtype(frame["slice"]):
    raise TypeError("slice must use a string dtype")
if not all(pd.api.types.is_integer_dtype(frame[column]) for column in ["success", "total"]):
    raise TypeError("count columns must use integer dtypes")
if not np.isfinite(frame[["success", "total"]].to_numpy(dtype=float)).all():
    raise ValueError("support CSV contains non-finite values")

for name, success, total in frame[required_columns].itertuples(index=False, name=None):
    lower, upper = wilson_interval(success, total)
    print(
        f"{name} rate={success / total:.3f} "
        f"interval=({lower:.3f},{upper:.3f}) width={upper - lower:.3f}"
    )
print("fixture scope: illustrative Wilson intervals; not population approval")

# 같은 비율의 구간 폭을 그려 support 차이가 판단 확신에 미치는 영향을 봅니다.
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

font_path = "/System/Library/Fonts/Supplemental/AppleGothic.ttf"
font_manager.fontManager.addfont(font_path)
plt.rcParams["font.family"] = font_manager.FontProperties(fname=font_path).get_name()
plt.rcParams["axes.unicode_minus"] = False
output_root = Path(globals().get("__file__", "outputs/src/ml-15-04-support-interval.py")).resolve().parents[1]
output_path = output_root / "ml-15-04-support-interval" / "numpy-1.webp"
output_path.parent.mkdir(parents=True, exist_ok=True)
intervals = [wilson_interval(8, 10), wilson_interval(800, 1000)]
rates = np.array([0.8, 0.8])
errors = np.array([[rates[i] - intervals[i][0] for i in range(2)], [intervals[i][1] - rates[i] for i in range(2)]])
fig, ax = plt.subplots(figsize=(6.4, 3.2))
ax.errorbar(rates, [0, 1], xerr=errors, fmt="o", color="#4472C4", capsize=6)
ax.set_yticks([0, 1], ["small n=10", "large n=1000"])
ax.set_xlim(0.4, 1.0)
ax.set_xlabel("성공률과 Wilson 95% 구간")
ax.set_title("80%가 같아도 근거 폭은 다릅니다")
fig.tight_layout()
fig.savefig(output_path, format="webp", dpi=200, facecolor="white")
plt.close(fig)
print("[matplotlib figure] ml-15-04-support-interval/numpy-1.webp")
