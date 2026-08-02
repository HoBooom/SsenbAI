import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from pandas.api.types import is_float_dtype, is_integer_dtype
from pathlib import Path

plt.rcParams["font.family"] = "Apple SD Gothic Neo"
plt.rcParams["axes.unicode_minus"] = False

# sklearn 1.9에서 측정·검수한 perplexity 비교를 CSV에서 읽습니다.
data_path = Path("data/tsne-perplexity-sklearn-1.9.csv")
required_columns = ["perplexity", "first_x", "first_y", "trustworthiness_at_5"]
rows = pd.read_csv(data_path)
if rows.columns.tolist() != required_columns or len(rows) != 2:
    raise ValueError("t-SNE perplexity fixture 계약이 달라졌습니다.")
if not is_integer_dtype(rows["perplexity"]) or not all(
    is_float_dtype(rows[name]) for name in required_columns[1:]
):
    raise TypeError("perplexity는 정수, 좌표와 trust는 float dtype이어야 합니다.")
if rows[required_columns].isna().any().any():
    raise ValueError("t-SNE perplexity fixture에 결측값이 있습니다.")
# 현재 환경 재학습값과 섞지 않고 보호 출력만 그대로 냅니다.
for row in rows.itertuples(index=False):
    print(row.perplexity, [row.first_x, row.first_y], f"trust={row.trustworthiness_at_5:.3f}")
# 첫 좌표 이동과 trust 차이를 분리해 읽도록 두 패널로 표시합니다.
fig, axes = plt.subplots(1, 2, figsize=(9.6, 5.6), dpi=100)
axes[0].scatter(rows["first_x"], rows["first_y"], s=90, color=["#2a6fdb", "#e07b16"])
for row in rows.itertuples(index=False):
    offset = (7, 7) if row.perplexity == 10 else (-28, -16)
    axes[0].annotate(f"p={row.perplexity}", (row.first_x, row.first_y), xytext=offset, textcoords="offset points")
axes[0].set(xlabel="첫 점 x", ylabel="첫 점 y", title="동결 좌표 지문")
axes[0].margins(x=0.14, y=0.14)
axes[1].bar([f"p={value}" for value in rows["perplexity"]], rows["trustworthiness_at_5"], color=["#2a6fdb", "#e07b16"])
axes[1].set(ylim=(0.99, 1.0), ylabel="trustworthiness@5", title="동결 이웃 보존값")
fig.suptitle("sklearn 1.9 동결 측정값 — 1.6.1 재학습 결과가 아님")
fig.subplots_adjust(wspace=0.32, top=0.82)
fig.patch.set_facecolor("white")
out_path = Path("outputs/ml-13-03-perplexity/sklearn-1.webp")
out_path.parent.mkdir(parents=True, exist_ok=True)
fig.savefig(out_path, format="webp", facecolor="white")
plt.close(fig)
