import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from pathlib import Path
from sklearn.datasets import load_digits
from sklearn.decomposition import PCA

plt.rcParams["font.family"] = "Apple SD Gothic Neo"
plt.rcParams["axes.unicode_minus"] = False

# 실제 digits 열 계약을 검사한 같은 0~1 입력에서 k만 바꿉니다.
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
rows = []
# 누적 분산과 복원 MSE를 같은 반복에서 모읍니다.
for k in [5, 10, 20, 40]:
    pca = PCA(n_components=k, random_state=42)
    Z = pca.fit_transform(X)
    mse = np.mean((X - pca.inverse_transform(Z)) ** 2)
    variance = pca.explained_variance_ratio_.sum()
    rows.append((k, variance, mse))
    print(f"{k} var={variance:.3f} mse={mse:.4f}")
# 개선 폭이 둔해지는 지점을 두 기준으로 함께 판단합니다.
ks, variances, mses = map(np.asarray, zip(*rows))
fig, axes = plt.subplots(1, 2, figsize=(9.6, 5.6), dpi=100)
axes[0].plot(ks, variances, marker="o", color="#2a6fdb")
axes[0].set(xlabel="성분 수 k", ylabel="누적 설명분산", ylim=(0.45, 1.02))
axes[1].plot(ks, mses, marker="o", color="#e07b16")
axes[1].set(xlabel="성분 수 k", ylabel="복원 MSE")
fig.suptitle("PCA의 정보 보존과 복원 오차")
fig.patch.set_facecolor("white")
out_path = Path("outputs/ml-13-02-component-table/sklearn-1.webp")
out_path.parent.mkdir(parents=True, exist_ok=True)
fig.savefig(out_path, format="webp", facecolor="white")
plt.close(fig)
