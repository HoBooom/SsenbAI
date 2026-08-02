# 합성 데이터에서 측정한 계수와 한 행의 기여를 분리해 봅니다.
# 로짓 합의 일치는 모델 산술 검산일 뿐 인과나 사용 승인이 아닙니다.
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

data_path = Path("data/global_local_train.csv")
if not data_path.is_file():
    raise FileNotFoundError(f"missing data file: {data_path}")
frame = pd.read_csv(data_path, float_precision="round_trip")
feature_columns = [f"feature_{index}" for index in range(4)]
required_columns = [*feature_columns, "target"]
if frame.columns.tolist() != required_columns:
    raise ValueError(f"expected columns {required_columns}, got {frame.columns.tolist()}")
if frame[required_columns].isna().any().any():
    raise ValueError("training CSV contains missing values")
if not all(pd.api.types.is_numeric_dtype(frame[column]) for column in feature_columns):
    raise TypeError("feature columns must be numeric")
if not pd.api.types.is_integer_dtype(frame["target"]):
    raise TypeError("target must use an integer dtype")
numeric_columns = [*feature_columns, "target"]
if not np.isfinite(frame[numeric_columns].to_numpy(dtype=float)).all():
    raise ValueError("training CSV contains non-finite values")
X = frame[feature_columns].to_numpy(dtype=float)
y = frame["target"].to_numpy(dtype=int)
pipeline = make_pipeline(
    StandardScaler(),
    LogisticRegression(max_iter=500, random_state=0),
).fit(X, y)
scaler = pipeline.named_steps["standardscaler"]
model = pipeline.named_steps["logisticregression"]
scaled_row = scaler.transform(X[:1])[0]
contribution = scaled_row * model.coef_[0]
logit = model.intercept_[0] + contribution.sum()
print("global abs coef:", [round(float(value), 3) for value in np.abs(model.coef_[0])])
print("local contributions:", [round(float(value), 3) for value in contribution])
print("intercept:", f"{model.intercept_[0]:.3f}")
print("sum logit:", f"{logit:.3f}")
print("model logit:", f"{pipeline.decision_function(X[:1])[0]:.3f}")
print("fixture scope: measured synthetic; not causal or use approval")

# 표와 그림을 함께 보면 전역 크기와 사례별 방향을 혼동하지 않게 됩니다.
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

font_path = "/System/Library/Fonts/Supplemental/AppleGothic.ttf"
font_manager.fontManager.addfont(font_path)
plt.rcParams["font.family"] = font_manager.FontProperties(fname=font_path).get_name()
plt.rcParams["axes.unicode_minus"] = False
output_root = Path(globals().get("__file__", "outputs/src/ml-15-01-global-local-linear.py")).resolve().parents[1]
output_path = output_root / "ml-15-01-global-local-linear" / "sklearn-1.webp"
output_path.parent.mkdir(parents=True, exist_ok=True)
fig, axes = plt.subplots(1, 2, figsize=(6.4, 3.2))
features = ["f1", "f2", "f3", "f4"]
axes[0].bar(features, np.abs(model.coef_[0]), color="#4472C4")
axes[0].set_title("전역 |계수|")
axes[0].set_ylabel("크기")
colors = ["#D95F59" if value < 0 else "#2A9D8F" for value in contribution]
axes[1].bar(features, contribution, color=colors)
axes[1].axhline(0, color="#666666", linewidth=0.8)
axes[1].set_title("한 사례의 국소 기여")
axes[1].set_ylabel("로짓 기여")
fig.tight_layout()
fig.savefig(output_path, format="webp", dpi=200, facecolor="white")
plt.close(fig)
print("[matplotlib figure] ml-15-01-global-local-linear/sklearn-1.webp")
