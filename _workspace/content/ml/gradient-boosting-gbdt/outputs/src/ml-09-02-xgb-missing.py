from pathlib import Path
import pandas as pd

data_path = Path("data/iranian_churn_24.csv")
feature_columns = ["call_failure", "complains", "subscription_length", "seconds_of_use"]
required_columns = ["source_row", *feature_columns, "age", "churn"]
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
output_root = Path(globals().get("__file__", "outputs/src/ml-09-02-xgb-missing.py")).resolve().parents[1]
output_path = output_root / "ml-09-02-xgb-missing" / "xgboost-1.webp"
output_path.parent.mkdir(parents=True, exist_ok=True)

import numpy as np
from xgboost import XGBClassifier

# UCI 실제 24행의 계보와 값은 CSV에서 함께 읽습니다.
source_rows = data["source_row"].to_numpy(dtype=int)
X = data[feature_columns].to_numpy(dtype=float)
y = data["churn"].to_numpy(dtype=int)
train_index = np.r_[0:8, 12:20]
test_index = np.r_[8:12, 20:24]
X_test = X[test_index].copy()
X_test[0, 3] = np.nan  # UCI row 2297의 원본 9318을 missing route 테스트로만 변형합니다.

model = XGBClassifier(
    n_estimators=20, max_depth=2, learning_rate=0.15,
    subsample=1.0, colsample_bytree=1.0,
    reg_lambda=1.0, reg_alpha=0.0,
    random_state=7, n_jobs=1, tree_method="hist",
    eval_metric="logloss", verbosity=0,
)
model.fit(X[train_index], y[train_index])
probability = model.predict_proba(X_test)[:, 1]

print("test_source_rows", source_rows[test_index].tolist())
print("injected_missing", "UCI row 2297 Seconds of Use")
print("prob", [f"{value:.4f}" for value in probability])
print("pred", (probability >= 0.5).astype(int).tolist())
print("feature_count", model.n_features_in_)

# 원본 행 번호를 보존해 NaN 주입 행과 확률을 함께 추적합니다.
fig, ax = plt.subplots(figsize=(6.4, 3.2), dpi=200)
colors = ["#de7557"] + ["#377dff"] * (len(probability) - 1)
ax.bar(range(len(probability)), probability, color=colors)
ax.axhline(0.5, color="#616975", linestyle="--", linewidth=1)
ax.set(xlabel="UCI 원본 행 번호", ylabel="이탈 확률", ylim=(0, 1), title="XGBoost 결측 경로 내구성 검사")
ax.set_xticks(range(len(probability)), source_rows[test_index], rotation=30)
ax.grid(axis="y", color="#dedbd3", linewidth=0.6)
fig.tight_layout()
fig.savefig(output_path, dpi=200, facecolor="white")
plt.close(fig)
