"""ml-14-03-novelty-boundary 셀의 결정론적 그림을 재현합니다."""
from __future__ import annotations

import matplotlib

matplotlib.use("Agg")

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.neighbors import LocalOutlierFactor
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import OneClassSVM

DPI = 150
OUT = Path(__file__).resolve().parents[1] / "ml-14-03-novelty-boundary" / "sklearn-1.webp"

plt.rcParams["font.family"] = ["AppleGothic", "NanumGothic", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

DATA_PATH = Path(__file__).resolve().parents[2] / "data" / "14-03-density-reference.csv"
REQUIRED_COLUMNS = [
    "fixture", "event_id", "event_time", "machine",
    "feature_1", "feature_2", "label_available_at",
]
data = pd.read_csv(DATA_PATH, float_precision="round_trip")
missing = sorted(set(REQUIRED_COLUMNS) - set(data.columns))
if missing:
    raise ValueError(f"missing columns: {missing}")
data["event_time"] = pd.to_datetime(data["event_time"], utc=True, errors="raise")
reference = data.loc[data["fixture"].eq("reference"), REQUIRED_COLUMNS].copy()
probe_rows = data.loc[data["fixture"].eq("probe"), REQUIRED_COLUMNS].copy()
if len(reference) != 100 or len(probe_rows) != 3:
    raise ValueError("expected 100 reference rows and 3 probe rows")
if reference[REQUIRED_COLUMNS].isna().any().any() or probe_rows[REQUIRED_COLUMNS].isna().any().any():
    raise ValueError("density fixtures contain missing values")
for col in ["feature_1", "feature_2"]:
    if not pd.api.types.is_numeric_dtype(data[col]):
        raise TypeError(f"{col} must be numeric")
if (
    not reference["label_available_at"].eq("unavailable").all()
    or not probe_rows["label_available_at"].eq("unavailable").all()
):
    raise ValueError("density labels must remain unavailable")
X_train = reference[["feature_1", "feature_2"]].to_numpy(dtype=float)
probes = probe_rows[["feature_1", "feature_2"]].to_numpy(dtype=float)
if not np.isfinite(X_train).all() or not np.isfinite(probes).all():
    raise ValueError("density feature values must be finite")
# LOF는 새 점용 artifact로 fit하고, OCSVM은 단위 차이를 없애는 scaler와 묶습니다.
lof = LocalOutlierFactor(
    n_neighbors=15, contamination=0.1, novelty=True
).fit(X_train)
ocsvm = make_pipeline(
    StandardScaler(),
    OneClassSVM(kernel="rbf", gamma=0.1, nu=0.05),
).fit(X_train)

lof_scores = lof.decision_function(probes)
ocsvm_scores = ocsvm.decision_function(probes)
print("LOF labels:", lof.predict(probes).tolist())
print("LOF scores:", [round(float(value), 3) for value in lof_scores])
print("OCSVM labels:", ocsvm.predict(probes).tolist())
print("OCSVM scores:", [round(float(value), 3) for value in ocsvm_scores])

# 두 score의 0 경계와 probe 판정만 비교해 detector별 단위 차이에 집중합니다.
x = np.arange(len(probes))
fig, ax = plt.subplots(figsize=(10.0, 4.2))
ax.bar(x - 0.18, lof_scores, 0.36, color="#2F6FED", label="LOF novelty")
ax.bar(x + 0.18, ocsvm_scores, 0.36, color="#F06B4F", label="scaled OCSVM")
ax.axhline(0, color="#171717", linewidth=1.2, label="decision 경계 0")
ax.set(xticks=x, xticklabels=["P0 [0, 0]", "P1 [1.5, 1.5]", "P2 [4, 4]"],
       ylabel="decision score (확률 아님)", title="같은 판정이어도 detector별 score 단위는 다릅니다")
ax.legend(frameon=False)
fig.tight_layout()

OUT.parent.mkdir(parents=True, exist_ok=True)
fig.savefig(OUT, dpi=DPI, facecolor="white")
print(f"wrote {OUT}")
