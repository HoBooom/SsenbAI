# 상관된 두 특징은 하나씩 섞을 때 서로의 정보를 대신할 수 있습니다.
# 단독 하락과 묶음 하락의 차이는 이 합성 fixture에서 측정한 값입니다.
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.inspection import permutation_importance
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split

data_path = Path("data/correlated_masking.csv")
if not data_path.is_file():
    raise FileNotFoundError(f"missing data file: {data_path}")
frame = pd.read_csv(data_path, float_precision="round_trip")
feature_columns = ["feature_0", "feature_1", "noise"]
required_columns = [*feature_columns, "target"]
if frame.columns.tolist() != required_columns:
    raise ValueError(f"expected columns {required_columns}, got {frame.columns.tolist()}")
if frame[required_columns].isna().any().any():
    raise ValueError("masking CSV contains missing values")
if not all(pd.api.types.is_numeric_dtype(frame[column]) for column in feature_columns):
    raise TypeError("feature columns must be numeric")
if not pd.api.types.is_integer_dtype(frame["target"]):
    raise TypeError("target must use an integer dtype")
numeric_columns = [*feature_columns, "target"]
if not np.isfinite(frame[numeric_columns].to_numpy(dtype=float)).all():
    raise ValueError("masking CSV contains non-finite values")
X = frame[feature_columns].to_numpy(dtype=float)
y = frame["target"].to_numpy(dtype=int)
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.4, stratify=y, random_state=0
)
model = LogisticRegression(max_iter=500, random_state=0).fit(X_train, y_train)
baseline = model.score(X_test, y_test)
individual = permutation_importance(
    model, X_test, y_test, n_repeats=10,
    random_state=0, n_jobs=1, scoring="accuracy"
)
joint_rng = np.random.default_rng(0)
drops = []
for _ in range(10):
    permutation = joint_rng.permutation(len(X_test))
    changed = X_test.copy()
    changed[:, [0, 1]] = changed[permutation][:, [0, 1]]
    drops.append(baseline - model.score(changed, y_test))
print("baseline:", f"{baseline:.3f}")
print("individual:", [
    round(float(value), 3) for value in individual.importances_mean
])
print("joint correlated drop:", f"{np.mean(drops):.3f}")
print("coefficients:", [round(float(value), 3) for value in model.coef_[0]])
print("execution boundary: SHAP did not run; measured masking fixture")

# 상관 pair의 단독·묶음 하락을 한 화면에서 비교해 대체 효과를 봅니다.
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

font_path = "/System/Library/Fonts/Supplemental/AppleGothic.ttf"
font_manager.fontManager.addfont(font_path)
plt.rcParams["font.family"] = font_manager.FontProperties(fname=font_path).get_name()
plt.rcParams["axes.unicode_minus"] = False
output_root = Path(globals().get("__file__", "outputs/src/ml-15-03-correlated-masking.py")).resolve().parents[1]
output_path = output_root / "ml-15-03-correlated-masking" / "sklearn-1.webp"
output_path.parent.mkdir(parents=True, exist_ok=True)
labels = ["f1 단독", "f2 단독", "noise 단독", "f1+f2 묶음"]
values = [*individual.importances_mean, np.mean(drops)]
fig, ax = plt.subplots(figsize=(6.4, 3.2))
ax.bar(labels, values, color=["#4472C4", "#4472C4", "#999999", "#D95F59"])
ax.axhline(0, color="#666666", linewidth=0.8)
ax.set_ylabel("정확도 하락")
ax.set_title("상관 특징 masking: 단독과 묶음")
fig.tight_layout()
fig.savefig(output_path, format="webp", dpi=200, facecolor="white")
plt.close(fig)
print("[matplotlib figure] ml-15-03-correlated-masking/sklearn-1.webp")
