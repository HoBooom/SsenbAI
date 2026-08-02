import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from pandas.api.types import is_float_dtype, is_integer_dtype
from pathlib import Path

plt.rcParams["font.family"] = "Apple SD Gothic Neo"
plt.rcParams["axes.unicode_minus"] = False

# sklearn 1.9에서 측정·검수한 좌표를 CSV에서 읽어 렌더합니다.
data_path = Path("data/tsne-map-sklearn-1.9.csv")
required_columns = ["sample_id", "x", "y", "trustworthiness_at_5"]
rows = pd.read_csv(data_path)
if rows.columns.tolist() != required_columns or len(rows) != 2:
    raise ValueError("t-SNE 좌표 fixture 계약이 달라졌습니다.")
if not is_integer_dtype(rows["sample_id"]) or not all(
    is_float_dtype(rows[name]) for name in required_columns[1:]
):
    raise TypeError("sample_id는 정수, 좌표와 trust는 float dtype이어야 합니다.")
if rows[required_columns].isna().any().any():
    raise ValueError("t-SNE 좌표 fixture에 결측값이 있습니다.")
coords = rows[["x", "y"]].round(3).values.tolist()
trust = float(rows["trustworthiness_at_5"].iloc[0])
# 현재 환경에서 재학습하지 않고 보호된 출력만 그대로 냅니다.
print(coords)
print(f"trust {trust:.3f}")
# 절대 좌표는 환경 지문이므로 두 표본의 값만 감사 가능하게 표시합니다.
fig, ax = plt.subplots(figsize=(9.6, 5.6), dpi=100)
ax.scatter(rows["x"], rows["y"], s=90, color=["#2a6fdb", "#e07b16"])
for row in rows.itertuples(index=False):
    ax.annotate(f"표본 {row.sample_id}: ({row.x:.3f}, {row.y:.3f})", (row.x, row.y), xytext=(8, 8), textcoords="offset points")
ax.set(xlabel="t-SNE x(의미 없는 축)", ylabel="t-SNE y(의미 없는 축)", title="sklearn 1.9 동결 좌표 지문")
ax.grid(alpha=0.2)
ax.margins(x=0.18, y=0.18)
fig.patch.set_facecolor("white")
out_path = Path("outputs/ml-13-03-tsne-map/sklearn-1.webp")
out_path.parent.mkdir(parents=True, exist_ok=True)
fig.savefig(out_path, format="webp", facecolor="white")
plt.close(fig)
