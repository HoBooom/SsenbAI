import numpy as np
from sklearn.datasets import load_digits
from sklearn.decomposition import PCA
from sklearn.preprocessing import StandardScaler

# 실제 64개 block-count 열과 target 계약을 먼저 검증합니다.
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
# 두 축만 남겨 탐색용 요약의 정보량을 먼저 판단합니다.
pca = PCA(n_components=2, random_state=42).fit(X_scaled)
ratios = pca.explained_variance_ratio_.round(4)
# 좌표보다 분산 비율과 64개 loading 대응을 먼저 확인합니다.
print(ratios.tolist())
print(pca.components_.shape)
