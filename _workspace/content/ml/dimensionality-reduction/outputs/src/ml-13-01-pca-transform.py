import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from pathlib import Path
from sklearn.datasets import load_digits
from sklearn.decomposition import PCA
from sklearn.preprocessing import StandardScaler

plt.rcParams["font.family"] = "Apple SD Gothic Neo"
plt.rcParams["axes.unicode_minus"] = False

# 이 셀은 실제 digits 열 계약을 검증하고 앞 셀 artifact 없이 다시 독립 fit합니다.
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
X_scaled = StandardScaler().fit_transform(X)
pca = PCA(n_components=2, random_state=42).fit(X_scaled)
# 첫 다섯 학습행은 재현 지문이고 새 표본 serving 증거는 아닙니다.
Z = pca.transform(X_scaled)
print(np.round(Z[:5], 3).tolist())
# 두 축에서 label별 겹침이 남는지 그림으로 판단합니다.
fig, ax = plt.subplots(figsize=(9.6, 5.6), dpi=100)
scatter = ax.scatter(Z[:500, 0], Z[:500, 1], c=y[:500], cmap="tab10", s=18, alpha=0.72)
ax.set(xlabel="PC1 점수", ylabel="PC2 점수", title="학습행 500개의 PCA 투영")
fig.colorbar(scatter, ax=ax, label="숫자 label")
fig.patch.set_facecolor("white")
out_path = Path("outputs/ml-13-01-pca-transform/sklearn-1.webp")
out_path.parent.mkdir(parents=True, exist_ok=True)
fig.savefig(out_path, format="webp", facecolor="white")
plt.close(fig)
