from pathlib import Path
import pandas as pd

data_path = Path("data/model_review_fixture.csv")
required_columns = [
    "source_row", "churn", "age", "complains", "slice_probability",
    "calibration_row", "calibration_target", "calibration_probability",
]
if not data_path.is_file():
    raise FileNotFoundError(f"required lesson data not found: {data_path}")
data = pd.read_csv(data_path)
if data.columns.tolist() != required_columns:
    raise ValueError(f"columns must be {required_columns}")
for name in ["source_row", "churn", "age", "complains"]:
    if not pd.api.types.is_integer_dtype(data[name]):
        raise TypeError(f"{name} must be an integer column")
if not pd.api.types.is_float_dtype(data["slice_probability"]):
    raise TypeError("slice_probability must be a float column")
for name in ["calibration_row", "calibration_target", "calibration_probability"]:
    if not pd.api.types.is_float_dtype(data[name]):
        raise TypeError(f"{name} must be a float column because intentional blanks are allowed")
if data[["source_row", "churn", "age", "complains", "slice_probability"]].isna().any().any():
    raise ValueError("slice columns must not contain missing values")
calibration_mask = data["calibration_row"].notna()
if not data[["calibration_row", "calibration_target", "calibration_probability"]].notna().eq(calibration_mask, axis=0).all().all():
    raise ValueError("calibration fields must be present or missing together")
calibration = data.loc[calibration_mask].sort_values("calibration_row")
if calibration["calibration_row"].astype(int).tolist() != list(range(1, 13)):
    raise ValueError("expected calibration rows 1..12")
if not calibration["calibration_target"].isin([0.0, 1.0]).all():
    raise ValueError("calibration_target must be binary")
if not calibration["calibration_probability"].between(0.0, 1.0).all():
    raise ValueError("calibration_probability must be in [0, 1]")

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
output_root = Path(globals().get("__file__", "outputs/src/ml-09-06-calibration.py")).resolve().parents[1]
output_path = output_root / "ml-09-06-calibration" / "sklearn-1.webp"
output_path.parent.mkdir(parents=True, exist_ok=True)

import numpy as np
from sklearn.calibration import calibration_curve
from sklearn.metrics import brier_score_loss

# 커밋된 저자 교육 fixture이며 특정 GBDT의 성능 출력이 아닙니다.
y = calibration["calibration_target"].to_numpy(dtype=int)
probability = calibration["calibration_probability"].to_numpy(dtype=float)
observed, mean_predicted = calibration_curve(y, probability, n_bins=3, strategy="uniform")

print("mean_pred", [f"{value:.3f}" for value in mean_predicted])
print("observed", [f"{value:.3f}" for value in observed])
print("brier", f"{brier_score_loss(y, probability):.4f}")
print("positive_rate", f"{y.mean():.3f}")

# 완전 보정선과 bin 관측률의 간격을 support와 함께 해석합니다.
fig, ax = plt.subplots(figsize=(6.4, 3.2), dpi=200)
ax.plot([0, 1], [0, 1], color="#616975", linestyle="--", label="완전 보정")
ax.plot(mean_predicted, observed, marker="o", color="#377dff", label="교육 fixture")
ax.set(xlabel="평균 예측 확률", ylabel="관측 빈도", xlim=(0, 1), ylim=(0, 1), title="세 구간의 신뢰도")
ax.legend(frameon=False)
ax.grid(color="#dedbd3", linewidth=0.6)
fig.tight_layout()
fig.savefig(output_path, dpi=200, facecolor="white")
plt.close(fig)
