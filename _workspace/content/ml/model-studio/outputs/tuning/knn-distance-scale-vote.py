# 검증 환경: python 3.13.3 · scikit-learn 1.9.0 · numpy 2.5.1 · pandas 3.0.3 (tools/viz/.venv)
"""9.1 knn-distance-scale-vote — `-tuning` 비교표 재현 스크립트.

nb-knn-distance-scale-vote-tuning 의 표에 적힌 숫자를 전부 여기서 찍습니다.
fixture·분할·seed 는 ml-07-01-knn-pipeline 셀과 글자 그대로 같습니다.
실행: MPLBACKEND=Agg tools/viz/.venv/bin/python outputs/tuning/knn-distance-scale-vote.py
"""
import numpy as np
from sklearn.datasets import load_breast_cancer
from sklearn.metrics import accuracy_score, balanced_accuracy_score, confusion_matrix
from sklearn.model_selection import StratifiedKFold, cross_val_score, train_test_split
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

# ---- ml-07-01-knn-pipeline 셀과 동일한 fixture·분할 ----
X, y = load_breast_cancer(return_X_y=True)
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, stratify=y, random_state=42)
print(f"train={len(y_train)}행 test={len(y_test)}행 (셀과 동일한 분할)")

# 셀이 쓰는 4-fold 프로토콜(9.4·9.6과 같은 cv 객체)로 같은 손잡이를 다시 잽니다.
cv = StratifiedKFold(n_splits=4, shuffle=True, random_state=42)

print()
header = ("k", "acc", "hits", "bacc", "confusion", "fn", "fp", "kth_dist", "cv_mean", "cv_spread")
print(f"{header[0]:<5}{header[1]:>7}{header[2]:>9}{header[3]:>7}{header[4]:>18}"
      f"{header[5]:>5}{header[6]:>5}{header[7]:>10}{header[8]:>9}{header[9]:>10}")
for k in (1, 5, 25, 51):
    model = make_pipeline(StandardScaler(),
                          KNeighborsClassifier(n_neighbors=k, weights="distance"))
    model.fit(X_train, y_train)
    prediction = model.predict(X_test)
    matrix = confusion_matrix(y_test, prediction)
    hits = int((prediction == y_test).sum())
    # 서빙이 화면에 실어야 하는 "비슷한 사례 목록"의 끝자락 — k번째 이웃까지의 평균 거리입니다.
    distance, _ = model[-1].kneighbors(model[0].transform(X_test))
    kth = float(distance[:, -1].mean())
    score = cross_val_score(model, X, y, cv=cv, scoring="balanced_accuracy")
    print(f"{k:<5}{accuracy_score(y_test, prediction):>7.3f}"
          f"{str(hits) + '/' + str(len(y_test)):>9}"
          f"{balanced_accuracy_score(y_test, prediction):>7.3f}{str(matrix.tolist()):>18}"
          f"{int(matrix[1, 0]):>5}{int(matrix[0, 1]):>5}{kth:>10.3f}"
          f"{score.mean():>9.3f}{score.std():>10.3f}")

print()
# weights 도 후보였습니다. 같은 분할에서 두 값이 실제로 갈리는지 봅니다.
for k in (1, 3, 5, 11, 25, 51):
    out = []
    for w in ("uniform", "distance"):
        model = make_pipeline(StandardScaler(),
                              KNeighborsClassifier(n_neighbors=k, weights=w)).fit(X_train, y_train)
        out.append(f"{accuracy_score(y_test, model.predict(X_test)):.3f}")
    print(f"weights k={k:<3} uniform={out[0]} distance={out[1]} "
          f"{'같음' if out[0] == out[1] else '다름'}")

print()
# 9.6 실습 ①의 kNN 행과 같은 값인지 — 그 셀은 weights 기본값(uniform)을 씁니다.
# 이 표는 distance 쪽이므로, 두 weights 가 4-fold 에서 언제 갈리는지를 k별로 함께 찍습니다.
for k in (1, 5, 25, 51):
    line = []
    for w in ("uniform", "distance"):
        s = cross_val_score(make_pipeline(StandardScaler(), KNeighborsClassifier(k, weights=w)),
                            X, y, cv=cv, scoring="balanced_accuracy")
        line.append(f"{w}={s.mean():.3f}(spread {s.std():.3f})")
    print(f"k={k:<3} 4-fold " + "  ".join(line)
          + ("  같음" if line[0].split("=")[1][:5] == line[1].split("=")[1][:5] else "  다름"))
