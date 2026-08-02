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
output_root = Path(globals().get("__file__", "outputs/src/ml-09-07-artifact-roundtrip.py")).resolve().parents[1]
output_path = output_root / "ml-09-07-artifact-roundtrip" / "sklearn-1.webp"
output_path.parent.mkdir(parents=True, exist_ok=True)

import json
import pickle
import numpy as np
from sklearn.ensemble import GradientBoostingClassifier

# UCI Iranian Churn 실제 24행을 CSV에서 읽어 교육용 API 계약 표본으로 씁니다.
X = data[feature_columns].to_numpy(dtype=float)
y = data["churn"].to_numpy(dtype=int)
train = np.r_[0:8, 12:20]
serve = np.r_[8:12, 20:24]

model = GradientBoostingClassifier(
    n_estimators=12, learning_rate=0.1, max_depth=2, random_state=7
).fit(X[train], y[train])
manifest = {
    "excluded": ["anonymous_customer_id", "status"],
    "feature_order": [
        "call_failure", "complains", "subscription_length", "seconds_of_use"
    ],
    "label": "churn_at_month_12",
    "observation": "months_1_9",
    "planning_gap": "months_10_12",
}
p_before = model.predict_proba(X[serve])[:, 1]
loaded = pickle.loads(pickle.dumps(model, protocol=5))
p_after = loaded.predict_proba(X[serve])[:, 1]

print("manifest", json.dumps(manifest, sort_keys=True, separators=(",", ":")))
print("roundtrip_equal", np.array_equal(p_before, p_after))
print("serve_prob", [f"{v:.4f}" for v in p_after])
print("serve_class", (p_after >= 0.5).astype(int).tolist())

# 같은 serve 행의 직렬화 전후 확률을 겹쳐 bundle 동등성을 확인합니다.
fig, ax = plt.subplots(figsize=(6.4, 3.2), dpi=200)
positions = np.arange(len(serve))
ax.plot(positions, p_before, marker="o", linewidth=3, color="#97a1ae", label="저장 전")
ax.plot(positions, p_after, marker=".", linewidth=1, color="#377dff", label="불러온 후")
ax.set(xlabel="서빙 행 위치", ylabel="이탈 확률", ylim=(0, 1), title="아티팩트 왕복 확률 일치")
ax.legend(frameon=False)
ax.grid(color="#dedbd3", linewidth=0.6)
fig.tight_layout()
fig.savefig(output_path, dpi=200, facecolor="white")
plt.close(fig)
