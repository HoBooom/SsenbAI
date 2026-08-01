"""재현 소스 — 셀 `ml-02-05-slice-report`의 그림 출력.

셀 `full_solution`과 동일한 fixture·동일한 그리기 호출을 쓰고 `plt.show()` 자리에서
`savefig`만 한다. 결정론: 난수 없음(고정 fixture), figsize·dpi 상수, bbox_inches 미사용.

    tools/viz/.venv/bin/python _workspace/content/ml/data-contract-eda/outputs/src/ml-02-05-slice-report.py
"""
from __future__ import annotations

import pathlib

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

plt.rcParams["font.family"] = ["AppleGothic", "Malgun Gothic", "NanumGothic", "DejaVu Sans"]

OUT = pathlib.Path(__file__).resolve().parents[1] / "ml-02-05-slice-report" / "pandas-1.webp"
FIGSIZE = (6.6, 3.4)
DPI = 150

audit = pd.DataFrame(
    {
        "group": ["Group-A"] * 4 + ["Group-B"] * 4,
        "actual": [1, 0, 1, 0, 1, 1, 0, 0],
        "selected": [1, 1, 0, 0, 1, 0, 0, 0],
    }
)

rows = []
for group_name, group_rows in audit.groupby("group", sort=True):
    positives = group_rows[group_rows["actual"] == 1]
    rows.append(
        {
            "group": group_name,
            "n": len(group_rows),
            "n_positive": len(positives),
            "selection_rate": round(group_rows["selected"].mean(), 2),
            "tpr": round(positives["selected"].mean(), 2),
        }
    )
report = pd.DataFrame(rows)

x = np.arange(len(report))
width = 0.34
fig, ax = plt.subplots(figsize=FIGSIZE, dpi=DPI)
ax.bar(x - width / 2, report["selection_rate"], width, color="tab:blue", label="선택률")
ax.bar(x + width / 2, report["tpr"], width, color="tab:orange", label="TPR")
for i, row in report.iterrows():
    ax.text(i - width / 2, row["selection_rate"] + 0.02, f"{row['selection_rate']:.2f}", ha="center", fontsize=9)
    ax.text(i + width / 2, row["tpr"] + 0.02, f"{row['tpr']:.2f}", ha="center", fontsize=9)
ax.set_xticks(x)
ax.set_xticklabels([f"{r.group}\nn={r.n} (양성 {r.n_positive})" for r in report.itertuples()])
ax.set_ylim(0, 0.75)
ax.set_ylabel("비율")
ax.legend(loc="upper right", frameon=False)
fig.subplots_adjust(left=0.11, right=0.97, top=0.94, bottom=0.2)

OUT.parent.mkdir(parents=True, exist_ok=True)
fig.savefig(OUT, dpi=DPI, facecolor="white")
print(OUT, fig.get_size_inches() * DPI)
