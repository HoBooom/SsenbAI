from pathlib import Path
import pandas as pd

data_path = Path("data/ordered_categorical_fixture.csv")
required_columns = ["row_id", "tariff_plan", "tariff_plan_code", "age_group", "churn"]
if not data_path.is_file():
    raise FileNotFoundError(f"required lesson data not found: {data_path}")
data = pd.read_csv(data_path)
if data.columns.tolist() != required_columns:
    raise ValueError(f"columns must be {required_columns}")
integer_columns = ["row_id", "tariff_plan_code", "age_group", "churn"]
if not all(pd.api.types.is_integer_dtype(data[name]) for name in integer_columns):
    raise TypeError("row ids, category codes, age groups, and labels must be integer dtype")
if not pd.api.types.is_string_dtype(data["tariff_plan"]):
    raise TypeError("tariff_plan must be a string column")
if data.isna().any().any():
    raise ValueError("ordered categorical fixture must not contain missing values")
if data["row_id"].tolist() != [1, 2, 3, 4, 5, 6] or not data["churn"].isin([0, 1]).all():
    raise ValueError("expected six ordered binary-label rows")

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
output_root = Path(globals().get("__file__", "outputs/src/ml-09-04-ordered-statistic.py")).resolve().parents[1]
output_path = output_root / "ml-09-04-ordered-statistic" / "python-1.webp"
output_path.parent.mkdir(parents=True, exist_ok=True)

from collections import defaultdict

categories = data["tariff_plan"].tolist()
y = data["churn"].astype(int).tolist()
positive_so_far = defaultdict(float)
count_so_far = defaultdict(int)
ordered = []
prior = 0.5

for category, target in zip(categories, y):
    ordered.append((positive_so_far[category] + prior) / (count_so_far[category] + 1.0))
    positive_so_far[category] += target
    count_so_far[category] += 1

full_mean = {
    category: sum(target for value, target in zip(categories, y) if value == category)
    / sum(value == category for value in categories)
    for category in sorted(set(categories))
}
print("ordered", [f"{value:.3f}" for value in ordered])
print("full_mean", {key: f"{value:.3f}" for key, value in full_mean.items()})
print("first_payg_uses_own_target", False)
print("library_executed", False)

# 행 순서 위에서 현재 label을 보지 않은 값과 전체 평균을 비교합니다.
full_by_row = [full_mean[category] for category in categories]
fig, ax = plt.subplots(figsize=(6.4, 3.2), dpi=200)
positions = list(range(1, len(categories) + 1))
ax.plot(positions, ordered, marker="o", color="#377dff", label="순서 기반 통계")
ax.plot(positions, full_by_row, marker="s", color="#de7557", label="전체 평균")
ax.set(xlabel="행 순서", ylabel="범주 통계", ylim=(0, 1.05), title="이전 행만 본 통계와 전체 평균")
ax.set_xticks(positions, categories, rotation=25)
ax.legend(frameon=False)
ax.grid(color="#dedbd3", linewidth=0.6)
fig.tight_layout()
fig.savefig(output_path, dpi=200, facecolor="white")
plt.close(fig)
