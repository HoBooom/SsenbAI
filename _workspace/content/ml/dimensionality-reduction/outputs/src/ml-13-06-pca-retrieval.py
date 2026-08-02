import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from pathlib import Path
from sklearn.datasets import load_digits
from sklearn.decomposition import PCA
from sklearn.neighbors import NearestNeighbors

plt.rcParams["font.family"] = "Apple SD Gothic Neo"
plt.rcParams["axes.unicode_minus"] = False

# 실제 digits 열 계약을 검사해 query와 corpus를 같은 PCA 좌표계에 둡니다.
digits = load_digits(as_frame=True)
frame = digits.frame
feature_columns = list(digits.feature_names)
required_columns = [*feature_columns, "target"]
if len(feature_columns) != 64 or frame.columns.tolist() != required_columns:
    raise ValueError("digits 열 계약이 달라졌습니다.")
if not all(np.issubdtype(frame[name].dtype, np.floating) for name in feature_columns):
    raise TypeError("digits 특성은 float dtype이어야 합니다.")
if not np.issubdtype(frame["target"].dtype, np.integer):
    raise TypeError("digits target은 정수 dtype이어야 합니다.")
if frame[required_columns].isna().any().any():
    raise ValueError("digits 입력에 결측값이 있습니다.")
X = frame[feature_columns].to_numpy()
y = frame["target"].to_numpy()
A = X / 16.0
Z = PCA(n_components=30, random_state=42).fit_transform(A)
index = NearestNeighbors(n_neighbors=6).fit(Z)
distances, neighbors = index.kneighbors(Z[:3])
# 자기 자신을 제외한 후보의 label과 거리를 감사 가능하게 남깁니다.
for query_id, row in enumerate(neighbors):
    print(query_id, "label", int(y[query_id]),
          "neighbors", y[row[1:]].tolist())
# label 일치만 보지 않고 검색 거리의 증가도 함께 판단합니다.
fig, axes = plt.subplots(1, 3, figsize=(9.6, 5.6), dpi=100, sharex=True)
for query_id, ax in enumerate(axes):
    candidate_ids = neighbors[query_id, 1:]
    candidate_distances = distances[query_id, 1:]
    ax.barh(np.arange(5), candidate_distances, color="#2a6fdb")
    ax.set_yticks(np.arange(5), [str(int(v)) for v in candidate_ids])
    ax.invert_yaxis()
    ax.set(title=f"query {query_id}", xlabel="PCA 거리")
axes[0].set_ylabel("후보 ID")
fig.suptitle("PCA 30차원 공간의 top-5 검색 거리")
fig.subplots_adjust(wspace=0.48, top=0.84)
fig.patch.set_facecolor("white")
out_path = Path("outputs/ml-13-06-pca-retrieval/sklearn-1.webp")
out_path.parent.mkdir(parents=True, exist_ok=True)
fig.savefig(out_path, format="webp", facecolor="white")
plt.close(fig)
