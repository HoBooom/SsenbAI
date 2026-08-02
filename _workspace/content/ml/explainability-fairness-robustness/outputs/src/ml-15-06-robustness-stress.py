# 같은 held-out에 두 고정 stress를 적용해 기준 대비 하락을 측정합니다.
# 합성 stress 통과는 Adult 권리 결정이나 WDBC 임상 사용의 근거가 아닙니다.
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

data_path = Path("data/robustness_stress.csv")
if not data_path.is_file():
    raise FileNotFoundError(f"missing data file: {data_path}")
frame = pd.read_csv(data_path, float_precision="round_trip")
feature_columns = [f"feature_{index}" for index in range(8)]
required_columns = [*feature_columns, "target"]
if frame.columns.tolist() != required_columns:
    raise ValueError(f"expected columns {required_columns}, got {frame.columns.tolist()}")
if frame[required_columns].isna().any().any():
    raise ValueError("stress CSV contains missing values")
if not all(pd.api.types.is_numeric_dtype(frame[column]) for column in feature_columns):
    raise TypeError("feature columns must be numeric")
if not pd.api.types.is_integer_dtype(frame["target"]):
    raise TypeError("target must use an integer dtype")
numeric_columns = [*feature_columns, "target"]
if not np.isfinite(frame[numeric_columns].to_numpy(dtype=float)).all():
    raise ValueError("stress CSV contains non-finite values")
X = frame[feature_columns].to_numpy(dtype=float)
y = frame["target"].to_numpy(dtype=int)
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.35, stratify=y, random_state=3
)
model = make_pipeline(
    StandardScaler(),
    LogisticRegression(max_iter=500, random_state=0),
).fit(X_train, y_train)
baseline_auc = roc_auc_score(y_test, model.predict_proba(X_test)[:, 1])
rng = np.random.default_rng(5)
X_noise = X_test + rng.normal(0, 2.0, size=X_test.shape)
noise_auc = roc_auc_score(y_test, model.predict_proba(X_noise)[:, 1])
X_corrupted = X_test.copy()
X_corrupted[:, 6] = np.roll(X_corrupted[:, 6], 17)
corrupted_auc = roc_auc_score(
    y_test, model.predict_proba(X_corrupted)[:, 1]
)
print("baseline auc:", f"{baseline_auc:.3f}")
print("noise auc:", f"{noise_auc:.3f}")
print("corrupted auc:", f"{corrupted_auc:.3f}")
print("worst drop:", f"{baseline_auc - min(noise_auc, corrupted_auc):.3f}")
print("fixture scope: measured synthetic stress; not deployment approval")

# 기준과 두 stress를 같은 축에서 비교해 최악 조건을 바로 찾습니다.
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

font_path = "/System/Library/Fonts/Supplemental/AppleGothic.ttf"
font_manager.fontManager.addfont(font_path)
plt.rcParams["font.family"] = font_manager.FontProperties(fname=font_path).get_name()
plt.rcParams["axes.unicode_minus"] = False
output_root = Path(globals().get("__file__", "outputs/src/ml-15-06-robustness-stress.py")).resolve().parents[1]
output_path = output_root / "ml-15-06-robustness-stress" / "sklearn-1.webp"
output_path.parent.mkdir(parents=True, exist_ok=True)
max_stress_drop = 0.150
observed_stress_drop = round(baseline_auc - min(noise_auc, corrupted_auc), 3)
fig, ax = plt.subplots(figsize=(6.4, 3.2))
ax.bar(["baseline", "Gaussian noise", "row-roll"], [baseline_auc, noise_auc, corrupted_auc], color=["#4472C4", "#E6A19D", "#D95F59"])
ax.set_ylim(0.5, 0.85)
ax.set_ylabel("ROC AUC")
ax.set_title("고정 stress별 성능")
ax.text(2, corrupted_auc + 0.01, f"-{baseline_auc - corrupted_auc:.3f}", ha="center")
ax.text(1.98, 0.832, f"gate: {observed_stress_drop:.3f} ≤ {max_stress_drop:.3f}", ha="right", va="top")
fig.tight_layout()
fig.savefig(output_path, format="webp", dpi=200, facecolor="white")
plt.close(fig)
print("[matplotlib figure] ml-15-06-robustness-stress/sklearn-1.webp")
