# 검증 환경: python 3.13.3 · scikit-learn 1.9.0 · numpy 2.5.1 · pandas 3.0.3 (tools/viz/.venv)
"""6.6 `-tuning` 판정 근거 — 이 절에는 `-tuning` 셀을 만들지 않았습니다.

이 절의 조정 후보 `alpha`는 실습 ②(ml-04-06-lasso-path)가 이미 네 값으로 돌립니다.
남은 후보 `l1_ratio`를 같은 fixture·같은 cv로 돌려 본 기록입니다.
nb-06-06-reading 말미의 한 줄이 인용하는 수치를 찍습니다.
실행: tools/viz/.venv/bin/python outputs/tuning/06-06.py
"""
import numpy as np
import pandas as pd
from sklearn.linear_model import ElasticNet
from sklearn.metrics import mean_squared_error
from sklearn.model_selection import KFold, cross_val_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

features = ["cement", "slag", "fly_ash", "water", "superplasticizer", "coarse", "fine", "age"]
# ml-04-06-regularizer-comparison과 같은 24행입니다.
rows = np.array([
    [540, 0, 0, 162, 2.5, 1040, 676, 28, 79.986111], [427.5, 47.5, 0, 228, 0, 932, 594, 90, 41.542997],
    [439, 177, 0, 186, 11.1, 884.9, 707.9, 3, 39.300132], [362.6, 189, 0, 164.9, 11.6, 944.7, 755.8, 28, 71.298713],
    [286.3, 200.9, 0, 144.7, 11.2, 1004.6, 803.7, 91, 76.800732], [166.09, 0, 163.27, 176.46, 4.49, 1058.6, 780.09, 100, 33.543007],
    [212, 0, 124.78, 159, 7.84, 1085.4, 799.54, 100, 47.815161], [295.71, 0, 95.64, 171.54, 8.87, 955.14, 859.2, 100, 52.041648],
    [277.19, 97.82, 24.46, 160.7, 11.19, 1061.7, 782.46, 56, 66.824014], [285, 190, 0, 163, 7.6, 1031, 685, 28, 53.579180],
    [178.03, 129.8, 118.6, 179.94, 3.57, 1007.3, 746.8, 56, 48.587374], [387, 20, 94, 157, 13.93, 938, 845, 7, 45.898417],
    [393, 0, 0, 192, 0, 940.6, 785.6, 28, 39.604880], [181.9, 272.8, 0, 185.7, 0, 1012.4, 714.3, 7, 12.372647],
    [236, 0, 0, 193, 0, 968, 885, 7, 9.990507], [236, 157, 0, 192, 0, 972.6, 749.1, 7, 20.416074],
    [141.3, 212, 0, 203.5, 0, 971.8, 748.5, 90, 39.662107], [350, 0, 0, 203, 0, 974, 775, 56, 29.978416],
    [393, 0, 0, 192, 0, 940, 758, 90, 48.794217], [156, 243, 0, 180, 11, 1022, 698, 28, 37.362704],
    [143, 169, 143, 191, 8, 967, 643, 28, 29.723310], [145.9, 230.5, 0, 202.5, 3.4, 827, 871.8, 28, 32.720463],
    [154.8, 0, 142.8, 193.3, 9.1, 877.2, 867.7, 28, 9.738159], [260.9, 100.5, 78.3, 200.6, 8.6, 864.5, 761.5, 28, 32.401235],
], dtype=float)
X, y = rows[:, :8], rows[:, 8]

# 실습 ②와 같은 cv 객체입니다.
cv = KFold(n_splits=4, shuffle=True, random_state=42)

print("=== ElasticNet(alpha=1.0)의 l1_ratio를 돌리면 ===")
report = []
for l1_ratio in (0.1, 0.5, 0.9, 1.0):
    pipe = make_pipeline(StandardScaler(),
                         ElasticNet(alpha=1.0, l1_ratio=l1_ratio, max_iter=100000))
    cv_rmse = -cross_val_score(pipe, X, y, cv=cv,
                               scoring="neg_root_mean_squared_error").mean()
    model = pipe.fit(X, y)
    coef = model[-1].coef_
    report.append({"l1_ratio": l1_ratio,
                   "cv_rmse": round(cv_rmse, 3),
                   "train_rmse": round(mean_squared_error(y, model.predict(X)) ** 0.5, 3),
                   "nonzero": int(np.sum(np.abs(coef) > 1e-8)),
                   "coef_norm": round(float(np.linalg.norm(coef)), 3),
                   "zeroed": ",".join(features[i] for i, c in enumerate(coef) if abs(c) <= 1e-8) or "-"})
print(pd.DataFrame(report).to_string(index=False))
print("cv_rmse가 한 방향으로만 좋아지고, 끝점 l1_ratio=1.0은 Lasso(alpha=1.0)와 같은 모델입니다.")
print("실습 ② 표의 alpha=1.0 줄(cv_rmse 11.749 · nonzero 7)과 같은 값이어야 맞습니다.")

print("\n=== 표준화를 빼면 이 조정값은 효과를 내지 않습니다 ===")
for l1_ratio in (0.1, 0.5, 0.9):
    model = ElasticNet(alpha=1.0, l1_ratio=l1_ratio, max_iter=100000).fit(X, y)
    print(f"l1_ratio {l1_ratio}  train_rmse "
          f"{mean_squared_error(y, model.predict(X)) ** 0.5:.3f}  "
          f"coef_norm {float(np.linalg.norm(model.coef_)):.3f}")
