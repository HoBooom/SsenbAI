# 검증 환경: python 3.13.3 · scikit-learn 1.9.0 · numpy 2.5.1 · pandas 3.0.3 (tools/viz/.venv)
"""6.7 `-tuning` 재현 재현 — Ridge의 alpha.

nb-06-07-tuning 표의 모든 수치를 그대로 찍습니다.
fixture·분할(random_state=42, 13/5/6)·분위수(0.8, method="higher")는
ml-04-07-e2e-uncertainty 답안과 동일합니다.
실행: tools/viz/.venv/bin/python outputs/tuning/06-07.py
"""
import numpy as np
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error, mean_squared_error
from sklearn.model_selection import KFold, cross_val_score, train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

# ml-04-07-e2e-uncertainty와 같은 24행입니다. UCI Concrete: 8 features + strength.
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

X_dev, X_test, y_dev, y_test = train_test_split(X, y, test_size=6, random_state=42)
X_train, X_cal, y_train, y_cal = train_test_split(X_dev, y_dev, test_size=5, random_state=42)
print(f"rows {len(y_train)} {len(y_cal)} {len(y_test)}")
print(f"타깃 범위 {y.min():.3f} ~ {y.max():.3f}  (폭 {y.max() - y.min():.3f})")

# alpha 선택에 쓰는 자는 train 13행 안의 교차검증뿐입니다. n_splits 4는 6.4와 같은 프로토콜입니다.
cv = KFold(n_splits=4, shuffle=True, random_state=42)

print("\n=== 표: alpha 세 설정 ===")
print(f"{'alpha':>6} {'cv_rmse':>8} {'half_width':>11} {'test_rmse':>10} {'coverage':>9} {'test_mae':>9} {'coef_norm':>10}")
detail = {}
for alpha in (0.1, 1.0, 10.0):
    pipe = make_pipeline(StandardScaler(), Ridge(alpha=alpha))
    folds = -cross_val_score(pipe, X_train, y_train, cv=cv,
                             scoring="neg_root_mean_squared_error")
    model = pipe.fit(X_train, y_train)
    cal_abs = np.abs(y_cal - model.predict(X_cal))
    half_width = float(np.quantile(cal_abs, 0.8, method="higher"))
    prediction = model.predict(X_test)
    coverage = float(np.mean((y_test >= prediction - half_width)
                             & (y_test <= prediction + half_width)))
    detail[alpha] = (folds, np.sort(cal_abs), prediction, half_width)
    print(f"{alpha:>6} {folds.mean():>8.3f} {half_width:>11.3f} "
          f"{mean_squared_error(y_test, prediction) ** 0.5:>10.3f} {coverage:>9.3f} "
          f"{mean_absolute_error(y_test, prediction):>9.3f} "
          f"{float(np.linalg.norm(model[-1].coef_)):>10.3f}")

print("\n=== 평균을 열어 보면 (train 13행 4-fold) ===")
for alpha, (folds, _, _, _) in detail.items():
    print(f"alpha {alpha:>5}  folds {[round(float(v), 3) for v in folds]}  mean {folds.mean():.3f}")

print("\n=== half_width는 calibration 5행 중 어느 행에서 오는가 ===")
for alpha, (_, cal_abs, _, half_width) in detail.items():
    print(f"alpha {alpha:>5}  |잔차| 오름차순 {[round(float(v), 3) for v in cal_abs]}"
          f"  -> half_width {half_width:.3f} (= 최댓값 {bool(np.isclose(half_width, cal_abs[-1]))})")

print("\n=== 구간을 벗어난 test 행 ===")
for alpha, (_, _, prediction, half_width) in detail.items():
    miss = np.where(~((y_test >= prediction - half_width)
                      & (y_test <= prediction + half_width)))[0]
    print(f"alpha {alpha:>5}  구간 밖 행 번호 {(miss + 1).tolist()} / {len(y_test)}건")

print("\n=== 폭이 타깃 범위에서 차지하는 비율 ===")
for alpha, (_, _, _, half_width) in detail.items():
    print(f"alpha {alpha:>5}  구간 전체 폭 {2 * half_width:.3f}  "
          f"타깃 범위 대비 {100 * 2 * half_width / (y.max() - y.min()):.1f}%")
