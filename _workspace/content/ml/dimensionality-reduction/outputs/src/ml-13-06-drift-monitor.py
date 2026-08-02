import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from pathlib import Path
from sklearn.datasets import load_digits
from sklearn.decomposition import PCA

plt.rcParams["font.family"] = "Apple SD Gothic Neo"
plt.rcParams["axes.unicode_minus"] = False

# 실제 digits 열 계약을 검사한 뒤 기준 300행에만 PCA를 fit합니다.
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
base = (X / 16.0)[:300]
pca = PCA(n_components=20, random_state=42).fit(base)
new = np.clip(base + 0.05, 0, 1)

# 평균과 분포를 함께 보려고 표본별 복원 MSE를 반환합니다.
def reconstruction_mse(batch: np.ndarray) -> np.ndarray:
    restored = pca.inverse_transform(pca.transform(batch))
    return np.mean((batch - restored) ** 2, axis=1)

base_errors = reconstruction_mse(base)
new_errors = reconstruction_mse(new)
base_mse = float(base_errors.mean())
new_mse = float(new_errors.mean())
# 비율 상승을 경보 후보로 보고 원인 판정은 다른 지표와 결합합니다.
print(f"base_mse {base_mse:.5f}")
print(f"new_mse {new_mse:.5f}")
print(f"ratio {new_mse / base_mse:.3f}")
fig, ax = plt.subplots(figsize=(9.6, 5.6), dpi=100)
bins = np.linspace(0, max(base_errors.max(), new_errors.max()), 24)
ax.hist(base_errors, bins=bins, alpha=0.62, label="기준", color="#2a6fdb")
ax.hist(new_errors, bins=bins, alpha=0.62, label="신규 +0.05", color="#e07b16")
ax.set(xlabel="행별 복원 MSE", ylabel="행 수", title="복원 오차 drift")
ax.legend()
fig.patch.set_facecolor("white")
out_path = Path("outputs/ml-13-06-drift-monitor/sklearn-1.webp")
out_path.parent.mkdir(parents=True, exist_ok=True)
fig.savefig(out_path, format="webp", facecolor="white")
plt.close(fig)
