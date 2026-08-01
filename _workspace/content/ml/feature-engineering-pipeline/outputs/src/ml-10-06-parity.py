"""셀 출력 재현 소스 — ml-10-06-parity (계약 §5).

산출: outputs/ml-10-06-parity/sklearn-1.webp  (1320×680, dpi=200)
셀의 full_solution과 동일한 계산이며 plt.show() 대신 savefig로 굽는다.

    tools/viz/.venv/bin/python <this file>
"""
from __future__ import annotations

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
from pathlib import Path

DPI = 200
OUT = Path(__file__).resolve().parents[1] / "ml-10-06-parity" / "sklearn-1.webp"

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

train = pd.DataFrame({
    "age": [25, 40, 55, 35],
    "hours": [40, 50, 60, 45],
    "job": ["admin", "tech", "admin", "service"],
})
y = np.array([0, 1, 1, 0])
pre = ColumnTransformer([
    ("num", StandardScaler(), ["age", "hours"]),
    ("cat", OneHotEncoder(handle_unknown="ignore", sparse_output=False), ["job"]),
])
pipeline = make_pipeline(pre, LogisticRegression(random_state=42)).fit(train, y)

base = pd.DataFrame({"age": [38], "hours": [40], "job": ["admin"]})
# 같은 요청인데 JSON 키 순서만 다릅니다. 이름으로 고르므로 vector가 같아야 합니다.
request = pd.DataFrame([{"job": "admin", "hours": 40, "age": 38}])
v_base = pipeline[:-1].transform(base)
v_request = pipeline[:-1].transform(request[train.columns])
print("base   ", v_base.round(3).tolist())
print("request", v_request.round(3).tolist())
print("vector parity", bool(np.allclose(v_base, v_request)))

# 서빙이 DataFrame 대신 위치 배열을 넘기면 age와 hours가 자리를 바꿉니다.
swapped = pd.DataFrame([[40, 38, "admin"]], columns=train.columns)
v_swapped = pipeline[:-1].transform(swapped)
print("swapped", v_swapped.round(3).tolist())
# 최종 class만 비교하면 통과합니다. 그래서 단계별 vector를 함께 봅니다.
print("class 같음", pipeline.predict(base).tolist() == pipeline.predict(swapped).tolist())
print("vector parity", bool(np.allclose(v_base, v_swapped)))

# 두 막대가 갈라지는 자리가 곧 모델이 다르게 읽은 자리입니다.
names = pipeline[:-1].get_feature_names_out()
x = range(len(names))
fig, ax = plt.subplots(figsize=(6.6, 3.4))
ax.bar([i - 0.2 for i in x], v_base[0], width=0.4, label="named DataFrame")
ax.bar([i + 0.2 for i in x], v_swapped[0], width=0.4, label="positional array")
ax.axhline(0, color="black", linewidth=0.8)
ax.set_xticks(list(x))
ax.set_xticklabels(names, rotation=20, ha="right")
ax.set_ylabel("transformed value")
ax.legend()
plt.tight_layout()

OUT.parent.mkdir(parents=True, exist_ok=True)
fig.savefig(OUT, dpi=DPI, facecolor="white")
print(f"wrote {OUT}")
