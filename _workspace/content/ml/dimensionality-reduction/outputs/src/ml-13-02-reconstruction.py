import numpy as np
from sklearn.datasets import load_digits
from sklearn.decomposition import PCA

# 실제 digits 열·target·dtype·결측을 검사한 뒤 block count를 0~1로 맞춥니다.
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
X = X / 16.0
# 같은 PCA에서 보존 분산과 복원 오차를 함께 계산합니다.
pca = PCA(n_components=20, random_state=42)
Z = pca.fit_transform(X)
X_hat = pca.inverse_transform(Z)
# 높은 누적 분산이 낮은 원공간 오차와 이어지는지 확인합니다.
print(f"variance {pca.explained_variance_ratio_.sum():.4f}")
print(f"mse {np.mean((X - X_hat) ** 2):.5f}")
