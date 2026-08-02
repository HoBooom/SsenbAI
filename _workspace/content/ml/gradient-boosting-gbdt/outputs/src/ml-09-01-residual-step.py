from pathlib import Path
import pandas as pd

data_path = Path("data/boosting_one_step_fixture.csv")
required_columns = ["task", "row_id", "target"]
if not data_path.is_file():
    raise FileNotFoundError(f"required lesson data not found: {data_path}")
data = pd.read_csv(data_path)
if data.columns.tolist() != required_columns:
    raise ValueError(f"columns must be {required_columns}")
if not pd.api.types.is_string_dtype(data["task"]):
    raise TypeError("task must be a string column")
if not pd.api.types.is_integer_dtype(data["row_id"]):
    raise TypeError("row_id must be an integer column")
if not pd.api.types.is_numeric_dtype(data["target"]):
    raise TypeError("target must be numeric")
if data.isna().any().any():
    raise ValueError("boosting fixture must not contain missing values")
residual_rows = data.loc[data["task"] == "residual"].sort_values("row_id")
if residual_rows["row_id"].tolist() != [1, 2, 3, 4]:
    raise ValueError("residual rows must be ordered 1..4")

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
output_root = Path(globals().get("__file__", "outputs/src/ml-09-01-residual-step.py")).resolve().parents[1]
output_path = output_root / "ml-09-01-residual-step" / "numpy-1.webp"
output_path.parent.mkdir(parents=True, exist_ok=True)

import numpy as np

# 커밋된 저자 교육 fixture에서 네 target을 읽어 한 수정 단계만 관찰합니다.
y = residual_rows["target"].to_numpy(dtype=float)
x = np.arange(1, 5)
pred0 = np.full_like(y, y.mean())
residual = y - pred0
weak_tree = np.where(x < 2.5, -2.5, 2.5)
eta = 0.4
pred1 = pred0 + eta * weak_tree

print("base", pred0.tolist())
print("residual", residual.tolist())
print("weak_tree", weak_tree.tolist())
print("updated", pred1.tolist())
print("mse", f"{np.mean((y - pred0) ** 2):.2f}", "->", f"{np.mean((y - pred1) ** 2):.2f}")

# 행별 원값을 나란히 두어 수정 방향이 타깃 쪽인지 판단합니다.
fig, ax = plt.subplots(figsize=(6.4, 3.2), dpi=200)
width = 0.24
ax.bar(x - width, y, width, label="타깃", color="#de7557")
ax.bar(x, pred0, width, label="기준 예측", color="#97a1ae")
ax.bar(x + width, pred1, width, label="수정 후", color="#377dff")
ax.set(xlabel="행", ylabel="값", xticks=x, title="잔차를 이용한 한 번의 수정")
ax.legend(frameon=False, ncol=3)
ax.grid(axis="y", color="#dedbd3", linewidth=0.6)
fig.tight_layout()
fig.savefig(output_path, dpi=200, facecolor="white")
plt.close(fig)
