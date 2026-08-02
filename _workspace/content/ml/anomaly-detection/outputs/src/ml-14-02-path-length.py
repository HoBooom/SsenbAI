"""ml-14-02-path-length 셀의 결정론적 그림을 재현합니다."""
from __future__ import annotations

import matplotlib

matplotlib.use("Agg")

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest

DPI = 150
OUT = Path(__file__).resolve().parents[1] / "ml-14-02-path-length" / "sklearn-1.webp"

plt.rcParams["font.family"] = ["AppleGothic", "NanumGothic", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

DATA_PATH = Path(__file__).resolve().parents[2] / "data" / "14-02-isolation-reference.csv"
REQUIRED_COLUMNS = [
    "fixture", "event_id", "event_time", "machine",
    "feature_1", "probe_role", "label_available_at",
]
data = pd.read_csv(DATA_PATH, float_precision="round_trip")
missing = sorted(set(REQUIRED_COLUMNS) - set(data.columns))
if missing:
    raise ValueError(f"missing columns: {missing}")
data["event_time"] = pd.to_datetime(data["event_time"], utc=True, errors="raise")
train = data.loc[data["fixture"].eq("train"), REQUIRED_COLUMNS].copy()
probe_rows = data.loc[data["fixture"].eq("probe"), REQUIRED_COLUMNS].copy()
if len(train) != 8 or len(probe_rows) != 3:
    raise ValueError("expected 8 train rows and 3 probe rows")
if train[REQUIRED_COLUMNS].isna().any().any() or probe_rows[REQUIRED_COLUMNS].isna().any().any():
    raise ValueError("isolation fixtures contain missing values")
if not pd.api.types.is_numeric_dtype(data["feature_1"]):
    raise TypeError("feature_1 must be numeric")
if (
    not train["label_available_at"].eq("unavailable").all()
    or not probe_rows["label_available_at"].eq("unavailable").all()
):
    raise ValueError("isolation labels must remain unavailable")
X = train[["feature_1"]].to_numpy(dtype=float)
probes = probe_rows[["feature_1"]].to_numpy(dtype=float)
if not np.isfinite(X).all() or not np.isfinite(probes).all():
    raise ValueError("isolation feature values must be finite")
# 경로 검산은 배포 모델과 섞이지 않도록 tree 수와 seed를 고정한 별도 모델로 만듭니다.
model = IsolationForest(
    n_estimators=5, max_samples=8, contamination=0.125,
    random_state=2, n_jobs=1
)
model.fit(X)

depths = []
for tree in model.estimators_:
    path = tree.decision_path(probes)
    # 방문 node 수에서 root 하나를 빼야 실제로 지나온 edge 수가 됩니다.
    depths.append(
        np.asarray(path.sum(axis=1)).ravel().astype(int) - 1
    )
depth_matrix = np.vstack(depths)
means = depth_matrix.mean(axis=0)
print("tree depths:", depth_matrix.tolist())
print("mean depths:", [round(float(value), 2) for value in means])
print("forest labels:", model.predict(probes).tolist())

# probe별 평균을 한 축에 놓아 외곽점이 빨리 고립되는지만 비교합니다.
fig, ax = plt.subplots(figsize=(7.2, 4.0))
ax.bar(["중심 0.0", "경계 0.18", "외곽 3.0"], means,
       color=["#9BB8F4", "#9BB8F4", "#F49780"])
ax.set(ylabel="평균 path 깊이(edge)", ylim=(0, 3.8),
       title="외곽점은 더 적은 분할만으로 고립됩니다")
ax.grid(axis="y", color="#E8E1D8", linewidth=0.8)
fig.tight_layout()

OUT.parent.mkdir(parents=True, exist_ok=True)
fig.savefig(OUT, dpi=DPI, facecolor="white")
print(f"wrote {OUT}")
