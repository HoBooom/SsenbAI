# PDP의 강제 조합과 ALE의 관측 구간 조작을 같은 축에서 비교합니다.
# 두 곡선은 조건부 모델 반응이며 특징의 인과 효과가 아닙니다.
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor

data_path = Path("data/pdp_ale.csv")
if not data_path.is_file():
    raise FileNotFoundError(f"missing data file: {data_path}")
frame = pd.read_csv(data_path, float_precision="round_trip")
required_columns = ["feature_0", "feature_1", "target"]
if frame.columns.tolist() != required_columns:
    raise ValueError(f"expected columns {required_columns}, got {frame.columns.tolist()}")
if frame[required_columns].isna().any().any():
    raise ValueError("PDP/ALE CSV contains missing values")
if not all(pd.api.types.is_numeric_dtype(frame[column]) for column in required_columns):
    raise TypeError("PDP/ALE columns must be numeric")
if not np.isfinite(frame[required_columns].to_numpy(dtype=float)).all():
    raise ValueError("PDP/ALE CSV contains non-finite values")
x1 = frame["feature_0"].to_numpy(dtype=float)
X = frame[["feature_0", "feature_1"]].to_numpy(dtype=float)
y = frame["target"].to_numpy(dtype=float)
model = RandomForestRegressor(
    n_estimators=80, max_depth=5, random_state=0, n_jobs=1
).fit(X, y)
grid = np.array([-1.0, 0.0, 1.0])
pd_values = []
for grid_value in grid:
    changed = X.copy()
    changed[:, 0] = grid_value
    pd_values.append(model.predict(changed).mean())
edges = np.quantile(x1, [0, 0.333333, 0.666667, 1])
effects = []
counts = []
for lower_edge, upper_edge in zip(edges[:-1], edges[1:]):
    mask = (x1 >= lower_edge) & (
        x1 <= upper_edge if upper_edge == edges[-1] else x1 < upper_edge
    )
    low = X[mask].copy()
    high = X[mask].copy()
    low[:, 0] = lower_edge
    high[:, 0] = upper_edge
    effects.append((model.predict(high) - model.predict(low)).mean())
    counts.append(mask.sum())
ale = np.cumsum(effects)
ale = ale - np.average(ale, weights=counts)
print("pdp:", [round(float(value), 3) for value in pd_values])
print("ale edges:", [round(float(value), 3) for value in edges])
print("ale effects:", [round(float(value), 3) for value in effects])
print("ale centered:", [round(float(value), 3) for value in ale])
print("fixture scope: measured synthetic operators; not causal effects")

# 같은 축에 겹치지 않고 조작 범위가 다른 두 결과를 나란히 확인합니다.
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

font_path = "/System/Library/Fonts/Supplemental/AppleGothic.ttf"
font_manager.fontManager.addfont(font_path)
plt.rcParams["font.family"] = font_manager.FontProperties(fname=font_path).get_name()
plt.rcParams["axes.unicode_minus"] = False
output_root = Path(globals().get("__file__", "outputs/src/ml-15-02-pdp-ale.py")).resolve().parents[1]
output_path = output_root / "ml-15-02-pdp-ale" / "sklearn-1.webp"
output_path.parent.mkdir(parents=True, exist_ok=True)
fig, axes = plt.subplots(1, 2, figsize=(6.4, 3.2))
axes[0].plot(grid, pd_values, marker="o", color="#4472C4")
axes[0].set_title("PDP: 모든 행을 grid로 변경")
axes[0].set_xlabel("f1 grid")
axes[0].set_ylabel("평균 예측")
axes[1].plot(edges[1:], ale, marker="o", color="#D95F59")
axes[1].axhline(0, color="#666666", linewidth=0.8)
axes[1].set_title("ALE: 관측 구간 안에서 변경")
axes[1].set_xlabel("f1 구간 상단")
axes[1].set_ylabel("centered effect")
fig.tight_layout()
fig.savefig(output_path, format="webp", dpi=200, facecolor="white")
plt.close(fig)
print("[matplotlib figure] ml-15-02-pdp-ale/sklearn-1.webp")
