# 공통·집단별 임곗값이 선택률과 두 오류율을 함께 움직이는지 봅니다.
# 한 지표의 개선만으로 정책을 자동 승인하지 않고 사람 심의로 넘깁니다.
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import confusion_matrix

data_path = Path("data/threshold_tradeoff.csv")
if not data_path.is_file():
    raise FileNotFoundError(f"missing data file: {data_path}")
frame = pd.read_csv(data_path, float_precision="round_trip")
required_columns = ["group", "y_true", "probability"]
if frame.columns.tolist() != required_columns:
    raise ValueError(f"expected columns {required_columns}, got {frame.columns.tolist()}")
if frame[required_columns].isna().any().any():
    raise ValueError("threshold CSV contains missing values")
if not pd.api.types.is_string_dtype(frame["group"]):
    raise TypeError("group must use a string dtype")
if not pd.api.types.is_integer_dtype(frame["y_true"]):
    raise TypeError("y_true must use an integer dtype")
if not pd.api.types.is_numeric_dtype(frame["probability"]):
    raise TypeError("probability must be numeric")
if not np.isfinite(frame[["y_true", "probability"]].to_numpy(dtype=float)).all():
    raise ValueError("threshold CSV contains non-finite values")
group = frame["group"].to_numpy()
y_true = frame["y_true"].to_numpy(dtype=int)
probability = frame["probability"].to_numpy(dtype=float)
for threshold_a, threshold_b in ((0.5, 0.5), (0.6, 0.4)):
    prediction = np.where(
        group == "A",
        probability >= threshold_a,
        probability >= threshold_b,
    ).astype(int)
    rows = []
    for name in ("A", "B"):
        mask = group == name
        tn, fp, fn, tp = confusion_matrix(
            y_true[mask], prediction[mask], labels=[0, 1]
        ).ravel()
        rows.append(
            f"{name}:sel={prediction[mask].mean():.2f},"
            f"tpr={tp / (tp + fn):.2f},fpr={fp / (fp + tn):.2f}"
        )
    print(
        f"tA={threshold_a:.1f} tB={threshold_b:.1f} " + " ".join(rows)
    )
print("execution boundary: Fairlearn did not run; policy requires human review")

# 여러 지표를 나란히 그려 한 지표 개선이 다른 피해를 숨기지 않게 합니다.
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

font_path = "/System/Library/Fonts/Supplemental/AppleGothic.ttf"
font_manager.fontManager.addfont(font_path)
plt.rcParams["font.family"] = font_manager.FontProperties(fname=font_path).get_name()
plt.rcParams["axes.unicode_minus"] = False
output_root = Path(globals().get("__file__", "outputs/src/ml-15-05-threshold-tradeoff.py")).resolve().parents[1]
output_path = output_root / "ml-15-05-threshold-tradeoff" / "sklearn-1.webp"
output_path.parent.mkdir(parents=True, exist_ok=True)
policy_rows = []
for policy, threshold_a, threshold_b in (("공통", 0.5, 0.5), ("집단별", 0.6, 0.4)):
    prediction = np.where(group == "A", probability >= threshold_a, probability >= threshold_b).astype(int)
    for name in ("A", "B"):
        mask = group == name
        tn, fp, fn, tp = confusion_matrix(y_true[mask], prediction[mask], labels=[0, 1]).ravel()
        policy_rows.append((f"{policy}-{name}", prediction[mask].mean(), tp / (tp + fn), fp / (fp + tn)))
fig, axes = plt.subplots(1, 3, figsize=(6.4, 3.2), sharey=True)
for axis, metric_index, title in zip(axes, (1, 2, 3), ("선택률", "TPR", "FPR")):
    axis.bar([row[0] for row in policy_rows], [row[metric_index] for row in policy_rows], color=["#4472C4", "#83A8D8", "#D95F59", "#E6A19D"])
    axis.set_title(title)
    axis.tick_params(axis="x", rotation=70)
    axis.set_ylim(0, 1.08)
fig.tight_layout()
fig.savefig(output_path, format="webp", dpi=200, facecolor="white")
plt.close(fig)
print("[matplotlib figure] ml-15-05-threshold-tradeoff/sklearn-1.webp")
