import csv
import hashlib
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler

OUT = Path(__file__).resolve().parents[1] / "ml-12-06-profile-action-contract" / "sklearn-1.webp"
OUT.parent.mkdir(parents=True, exist_ok=True)

# 셀과 같은 전체 RFM 파생 실제 표본 15행을 커밋한 CSV에서 읽습니다.
DATA_PATH = Path(__file__).resolve().parents[2] / "data" / "online_retail_rfm_sample_15.csv"
REQUIRED_COLUMNS = ["customer_id", "recency_days", "frequency", "monetary_gbp"]
with DATA_PATH.open(encoding="utf-8", newline="") as handle:
    reader = csv.DictReader(handle)
    assert reader.fieldnames == REQUIRED_COLUMNS
    rows = list(reader)
assert len(rows) == 15 and all(all(row[name] != "" for name in REQUIRED_COLUMNS) for row in rows)
profiles = np.array(
    [
        [
            int(row["customer_id"]),
            int(row["recency_days"]),
            int(row["frequency"]),
            float(row["monetary_gbp"]),
        ]
        for row in rows
    ],
    dtype=float,
)
assert np.isfinite(profiles).all()
rfm = profiles[:, 1:]

# 셀과 같은 변환·모델·centroid hash로 중립 ID를 재현합니다.
transformed = np.c_[rfm[:, 0], np.log1p(rfm[:, 1]), np.log1p(rfm[:, 2])]
Z = StandardScaler().fit_transform(transformed)
model = KMeans(
    n_clusters=3, n_init=20, random_state=12, algorithm="lloyd"
).fit(Z)
profile_by_raw: dict[int, str] = {}
for raw_label in range(3):
    center = rfm[model.labels_ == raw_label].mean(axis=0)
    signature = ",".join(f"{value:.2f}" for value in center)
    profile_by_raw[raw_label] = "profile_" + hashlib.sha256(signature.encode()).hexdigest()[:8]
profile_ids = np.array([profile_by_raw[label] for label in model.labels_])

# 중립 profile의 위치를 그리되 가치 순서를 부여하지 않습니다.
fig, ax = plt.subplots(figsize=(7.2, 4.2), dpi=120)
for profile_id in sorted(map(str, set(profile_ids))):
    mask = profile_ids == profile_id
    ax.scatter(rfm[mask, 0], np.log1p(rfm[mask, 2]), s=70, label=profile_id)
ax.set(xlabel="recency days", ylabel="log1p monetary GBP")
ax.legend(frameon=False, fontsize=8)
fig.tight_layout()
fig.savefig(OUT, format="webp", dpi=120, facecolor="white")
plt.close(fig)
