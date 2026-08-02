from pathlib import Path
import pandas as pd

data_path = Path("data/early_stopping_trace.csv")
required_columns = ["round", "validation_loss"]
if not data_path.is_file():
    raise FileNotFoundError(f"required lesson data not found: {data_path}")
data = pd.read_csv(data_path)
if data.columns.tolist() != required_columns:
    raise ValueError(f"columns must be {required_columns}")
if not pd.api.types.is_integer_dtype(data["round"]):
    raise TypeError("round must be an integer column")
if not pd.api.types.is_float_dtype(data["validation_loss"]):
    raise TypeError("validation_loss must be a float column")
if data.isna().any().any():
    raise ValueError("early-stopping trace must not contain missing values")
if data["round"].tolist() != list(range(1, 8)):
    raise ValueError("trace must contain observed rounds 1..7 only")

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
output_root = Path(globals().get("__file__", "outputs/src/ml-09-05-early-stop-state.py")).resolve().parents[1]
output_path = output_root / "ml-09-05-early-stop-state" / "python-1.webp"
output_path.parent.mkdir(parents=True, exist_ok=True)

losses = data["validation_loss"].astype(float).tolist()
patience = 2
min_delta = 0.0005
best = float("inf")
best_round = 0
stale = 0
stop_round = None

for round_no, loss in enumerate(losses, start=1):
    if loss < best - min_delta:
        best, best_round, stale = loss, round_no, 0
    else:
        stale += 1
    if stale >= patience:
        stop_round = round_no
        break

print("trace", [f"{value:.3f}" for value in losses[:stop_round]])
print("best_round", best_round, "best_loss", f"{best:.3f}")
print("stop_round", stop_round, "patience", patience)
print("test_consulted", False)

# best와 stop을 다른 표식으로 남겨 복원 round를 혼동하지 않습니다.
fig, ax = plt.subplots(figsize=(6.4, 3.2), dpi=200)
rounds_axis = list(range(1, len(losses) + 1))
ax.plot(rounds_axis, losses, marker="o", color="#377dff")
ax.scatter([best_round], [best], color="#23856d", s=55, zorder=3, label=f"최적={best_round}")
ax.axvline(stop_round, color="#de7557", linestyle="--", label=f"정지={stop_round}")
ax.set(xlabel="라운드", ylabel="검증 손실", title="조기 정지 상태")
ax.legend(frameon=False)
ax.grid(color="#dedbd3", linewidth=0.6)
fig.tight_layout()
fig.savefig(output_path, dpi=200, facecolor="white")
plt.close(fig)
