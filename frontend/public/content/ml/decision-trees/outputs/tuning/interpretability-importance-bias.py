"""8.5 interpretability-importance-bias — `-tuning` 비교표 재현 스크립트.

nb-interpretability-importance-bias-tuning 의 표에 적힌 숫자를 전부 여기서 찍습니다.
fixture·분할·seed 는 ml-06-05-importance / ml-06-05-global-local 셀과 글자 그대로 같습니다.
실행: MPLBACKEND=Agg tools/viz/.venv/bin/python outputs/tuning/interpretability-importance-bias.py
"""
import numpy as np
import pandas as pd
from sklearn.inspection import permutation_importance
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier

# ---- ml-06-05-importance 셀과 동일한 fixture·분할 ----
rng = np.random.default_rng(42)
n = 500
signal = rng.integers(0, 2, n)
noise_id = np.arange(n)
y = signal.copy()
y[rng.choice(n, 80, replace=False)] ^= 1
X = pd.DataFrame({"signal": signal, "noise_id": noise_id})
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.35, stratify=y, random_state=42)

print(f"train={len(X_train)}행 test={len(X_test)}행 "
      f"라벨 뒤집기 80/500 -> 달성 가능한 최대 정확도 {1 - 80 / 500:.3f}")
print()

rows, hits = [], []
for depth in (None, 4, 2, 1):
    model = DecisionTreeClassifier(max_depth=depth, random_state=42).fit(X_train, y_train)
    mdi = model.feature_importances_
    perm = permutation_importance(model, X_test, y_test, n_repeats=20,
                                  random_state=42, scoring="accuracy")
    # holdout 175건이 실제로 밟은 서로 다른 경로의 개수 — local 설명의 해상도입니다.
    paths = {tuple(model.decision_path(X_test.iloc[[i]]).indices.tolist())
             for i in range(len(X_test))}
    hits.append(int((model.predict(X_test) == y_test).sum()))
    rows.append((depth, model.get_n_leaves(), model.score(X_train, y_train),
                 model.score(X_test, y_test), mdi[0], mdi[1],
                 perm.importances_mean[0], perm.importances_mean[1], len(paths)))

header = ("max_depth", "leaves", "train", "test", "mdi_signal", "mdi_noise",
          "perm_signal", "perm_noise", "test_paths")
print(f"{header[0]:<10}{header[1]:>7}{header[2]:>8}{header[3]:>8}"
      f"{header[4]:>12}{header[5]:>11}{header[6]:>13}{header[7]:>12}{header[8]:>12}")
for r in rows:
    print(f"{str(r[0]):<10}{r[1]:>7}{r[2]:>8.3f}{r[3]:>8.3f}"
          f"{r[4]:>12.3f}{r[5]:>11.3f}{r[6]:>13.3f}{r[7]:>12.3f}{r[8]:>12}")
print()

# 표 본문이 인용하는 파생 값들
none_test = rows[0][3]
d2_test = rows[2][3]
d1_test = rows[3][3]
print(f"None -> 2 로 test 이동 {d2_test - none_test:+.3f} "
      f"({hits[2] - hits[0]}건 — {hits[0]}/{len(X_test)} -> {hits[2]}/{len(X_test)})")
print(f"2 -> 1 로 test 이동 {d1_test - d2_test:+.3f} "
      f"({hits[3] - hits[2]}건 — {hits[2]}/{len(X_test)} -> {hits[3]}/{len(X_test)})")
print(f"상한 {1 - 80 / 500:.3f} - 첫 결과 {none_test:.3f} = {1 - 80 / 500 - none_test:.3f}")
print(f"depth=2 의 mdi = ({rows[2][4]:.3f}, {rows[2][5]:.3f}) "
      f"— ml-06-05-global-local 셀의 global 한 줄과 같은 값이어야 합니다")
