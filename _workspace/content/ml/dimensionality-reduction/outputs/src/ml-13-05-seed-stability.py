import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from pandas.api.types import is_float_dtype, is_string_dtype
from pathlib import Path

plt.rcParams["font.family"] = "Apple SD Gothic Neo"
plt.rcParams["axes.unicode_minus"] = False

# sklearn 1.9에서 측정·검수한 seed 안정성 수치를 CSV에서 읽습니다.
data_path = Path("data/tsne-seed-stability-sklearn-1.9.csv")
required_columns = ["seed_pair", "neighbor_overlap", "seed_1_trustworthiness_at_5", "seed_2_trustworthiness_at_5"]
rows = pd.read_csv(data_path)
if rows.columns.tolist() != required_columns or len(rows) != 1:
    raise ValueError("t-SNE seed 안정성 fixture 계약이 달라졌습니다.")
if not is_string_dtype(rows["seed_pair"]) or not all(
    is_float_dtype(rows[name]) for name in required_columns[1:]
):
    raise TypeError("seed_pair는 문자열, overlap과 trust는 float dtype이어야 합니다.")
if rows[required_columns].isna().any().any():
    raise ValueError("t-SNE seed 안정성 fixture에 결측값이 있습니다.")
overlap = float(rows["neighbor_overlap"].iloc[0])
trust = [float(rows[name].iloc[0]) for name in required_columns[2:]]
# 현재 환경에서 t-SNE를 다시 fit하지 않고 보호 출력만 그대로 냅니다.
print(f"overlap {overlap:.3f}")
print("trust", *[f"{value:.3f}" for value in trust])
# 그림 모양 대신 이웃 overlap과 원공간 trust를 같은 축에서 비교합니다.
fig, ax = plt.subplots(figsize=(9.6, 5.6), dpi=100)
labels = ["쌍별 겹침", "seed 1 trust", "seed 2 trust"]
values = [overlap, *trust]
bars = ax.bar(labels, values, color=["#6b7280", "#2a6fdb", "#e07b16"])
ax.bar_label(bars, fmt="%.3f")
ax.set(ylim=(0.9, 1.0), ylabel="점수", title="sklearn 1.9 동결 안정성 측정값")
fig.patch.set_facecolor("white")
out_path = Path("outputs/ml-13-05-seed-stability/sklearn-1.webp")
out_path.parent.mkdir(parents=True, exist_ok=True)
fig.savefig(out_path, format="webp", facecolor="white")
plt.close(fig)
