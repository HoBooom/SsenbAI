"""셀 출력 재현 소스 — ml-04-06-lasso-path (계약 §5).

산출: outputs/ml-04-06-lasso-path/sklearn-1.webp  (1280×640, dpi=200)
셀의 full_solution과 동일한 계산이며 plt.show() 대신 savefig로 굽는다.

    tools/viz/.venv/bin/python <this file>
"""
from __future__ import annotations

import matplotlib

matplotlib.use("Agg")

from pathlib import Path

DPI = 200
OUT = Path(__file__).resolve().parents[1] / "ml-04-06-lasso-path" / "sklearn-1.webp"

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.linear_model import Lasso
from sklearn.model_selection import KFold, cross_val_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

# UCI Concrete 실제 24행: 8 features + strength
rows = np.array([
 [540,0,0,162,2.5,1040,676,28,79.986111], [427.5,47.5,0,228,0,932,594,90,41.542997],
 [439,177,0,186,11.1,884.9,707.9,3,39.300132], [362.6,189,0,164.9,11.6,944.7,755.8,28,71.298713],
 [286.3,200.9,0,144.7,11.2,1004.6,803.7,91,76.800732], [166.09,0,163.27,176.46,4.49,1058.6,780.09,100,33.543007],
 [212,0,124.78,159,7.84,1085.4,799.54,100,47.815161], [295.71,0,95.64,171.54,8.87,955.14,859.2,100,52.041648],
 [277.19,97.82,24.46,160.7,11.19,1061.7,782.46,56,66.824014], [285,190,0,163,7.6,1031,685,28,53.579180],
 [178.03,129.8,118.6,179.94,3.57,1007.3,746.8,56,48.587374], [387,20,94,157,13.93,938,845,7,45.898417],
 [393,0,0,192,0,940.6,785.6,28,39.604880], [181.9,272.8,0,185.7,0,1012.4,714.3,7,12.372647],
 [236,0,0,193,0,968,885,7,9.990507], [236,157,0,192,0,972.6,749.1,7,20.416074],
 [141.3,212,0,203.5,0,971.8,748.5,90,39.662107], [350,0,0,203,0,974,775,56,29.978416],
 [393,0,0,192,0,940,758,90,48.794217], [156,243,0,180,11,1022,698,28,37.362704],
 [143,169,143,191,8,967,643,28,29.723310], [145.9,230.5,0,202.5,3.4,827,871.8,28,32.720463],
 [154.8,0,142.8,193.3,9.1,877.2,867.7,28,9.738159], [260.9,100.5,78.3,200.6,8.6,864.5,761.5,28,32.401235],
], dtype=float)
X, y = rows[:, :8], rows[:, 8]

# alpha는 test가 아니라 train 내부 교차검증에서 고릅니다.
cv = KFold(n_splits=4, shuffle=True, random_state=42)

report = []
for alpha in (0.1, 1.0, 2.0, 5.0):
    # scaler를 밖에서 미리 fit하지 않고 Pipeline 전체를 fold 안에 넣습니다.
    model = make_pipeline(StandardScaler(), Lasso(alpha=alpha, max_iter=100000))
    rmse = -cross_val_score(model, X, y, cv=cv, scoring="neg_root_mean_squared_error").mean()
    model.fit(X, y)
    nonzero = int(np.sum(np.abs(model[-1].coef_) > 1e-8))
    report.append({"alpha": alpha, "cv_rmse": round(rmse, 3), "nonzero": nonzero})

path = pd.DataFrame(report)
print(path.to_string(index=False))

# 두 숫자가 반대로 움직인다는 사실이 이 절의 결론입니다.
fig, ax = plt.subplots(figsize=(6.4, 3.2))
ax.plot(path["alpha"], path["cv_rmse"], marker="o", color="C0", label="cv_rmse")
ax.set_xlabel("alpha")
ax.set_ylabel("4-fold CV RMSE")
twin = ax.twinx()
twin.plot(path["alpha"], path["nonzero"], marker="s", linestyle="--", color="C1", label="nonzero")
twin.set_ylabel("nonzero coefficients")
twin.set_ylim(0, 9)
# 축이 둘이면 legend도 둘로 갈립니다. 한 상자로 합쳐 두 선을 같이 읽게 합니다.
handles = ax.get_lines() + twin.get_lines()
ax.legend(handles, [h.get_label() for h in handles], loc="center left", fontsize=8)
plt.tight_layout()
# figure는 아래에서 파일로 굽는다.

OUT.parent.mkdir(parents=True, exist_ok=True)
fig.savefig(OUT, dpi=DPI, facecolor="white")
print(f"wrote {OUT}")
