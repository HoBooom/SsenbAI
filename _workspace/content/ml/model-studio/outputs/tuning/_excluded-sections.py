# 검증 환경: python 3.13.3 · scikit-learn 1.9.0 · numpy 2.5.1 · pandas 3.0.3 (tools/viz/.venv)
"""9장에서 `-tuning` 셀을 만들지 **않기로** 한 절(9.2 · 9.4 · 9.6)의 실측 근거.

각 절 `-reading` 말미의 "왜 조정 대상이 아닌가" 한 줄이 인용하는 숫자를 여기서 찍습니다.
fixture·분할·seed 는 각 절의 code cell과 글자 그대로 같습니다.
실행: MPLBACKEND=Agg tools/viz/.venv/bin/python outputs/tuning/_excluded-sections.py
"""
import numpy as np
from sklearn.datasets import load_breast_cancer
from sklearn.model_selection import StratifiedKFold, cross_val_score, train_test_split
from sklearn.naive_bayes import GaussianNB
from sklearn.neighbors import KNeighborsClassifier, NearestNeighbors
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC

X, y = load_breast_cancer(return_X_y=True)

# ---------- 9.2 metric·algorithm — ml-07-02-exact-neighbor-audit 과 동일 ----------
print("[9.2] metric / algorithm")
Z = StandardScaler().fit_transform(X)
base_ids = NearestNeighbors(n_neighbors=4, algorithm="brute",
                            metric="euclidean").fit(Z).kneighbors(Z)[1][:, 1:]
for metric in ("euclidean", "manhattan", "cosine"):
    ids = NearestNeighbors(n_neighbors=4, algorithm="brute",
                           metric=metric).fit(Z).kneighbors(Z)[1][:, 1:]
    same = int(sum(set(a) == set(b) for a, b in zip(base_ids, ids)))
    print(f"  metric={metric:<10} row0_top3={ids[0].tolist()} "
          f"euclidean과 상위 3건 집합이 같은 행={same}/{len(Z)}")
for algorithm in ("brute", "kd_tree", "ball_tree"):
    ids = NearestNeighbors(n_neighbors=4, algorithm=algorithm).fit(Z).kneighbors(Z[[0]])[1][0][1:]
    print(f"  algorithm={algorithm:<10} row0_top3={ids.tolist()}")

# ---------- 9.4 C — ml-07-04-c-validation 이 이미 돌린 격자 ----------
print("\n[9.4] C — 셀이 이미 세 값을 같은 fold로 돌립니다")
cv = StratifiedKFold(n_splits=4, shuffle=True, random_state=42)
for C in (0.1, 1.0, 10.0):
    score = cross_val_score(make_pipeline(StandardScaler(), SVC(kernel="linear", C=C)),
                            X, y, cv=cv, scoring="balanced_accuracy")
    print(f"  C={C:<6} mean={score.mean():.3f} spread={score.std():.3f}")

# ---------- 9.6 C·gamma·k — ml-07-06-studio-benchmark 과 동일한 cv ----------
print("\n[9.6] 후보 안쪽 설정 vs 후보 사이 간격")
for name, model in (("kNN(k=5)", make_pipeline(StandardScaler(), KNeighborsClassifier(5))),
                    ("GaussianNB", GaussianNB()),
                    ("RBF_SVM(C=1)", make_pipeline(StandardScaler(), SVC(C=1.0, gamma="scale")))):
    score = cross_val_score(model, X, y, cv=cv, scoring="balanced_accuracy")
    print(f"  {name:<14} mean={score.mean():.3f} spread={score.std():.3f}")
for C in (0.1, 1.0, 10.0):
    score = cross_val_score(make_pipeline(StandardScaler(), SVC(C=C, gamma="scale")),
                            X, y, cv=cv, scoring="balanced_accuracy")
    print(f"  RBF_SVM C={C:<6} mean={score.mean():.3f} spread={score.std():.3f}")
for k in (1, 5, 25):
    score = cross_val_score(make_pipeline(StandardScaler(), KNeighborsClassifier(k)),
                            X, y, cv=cv, scoring="balanced_accuracy")
    print(f"  kNN k={k:<10} mean={score.mean():.3f} spread={score.std():.3f}")

# 9.6 표의 separable 판정이 C에 따라 실제로 뒤집히는지 — seed 42와 seed 0~19 전수.
print("\n[9.6] separable 판정이 C에 반응합니다 (그리고 그 반응이 seed 잡음입니다)")


def verdict(C, seed):
    folds = {}
    split = StratifiedKFold(n_splits=4, shuffle=True, random_state=seed)
    for name, model in (("kNN", make_pipeline(StandardScaler(), KNeighborsClassifier(5))),
                        ("GaussianNB", GaussianNB()),
                        ("RBF_SVM", make_pipeline(StandardScaler(), SVC(C=C, gamma="scale")))):
        folds[name] = cross_val_score(model, X, y, cv=split, scoring="balanced_accuracy")
    order = sorted(folds, key=lambda k: folds[k].mean(), reverse=True)
    gap = folds[order[0]].mean() - folds[order[1]].mean()
    spread = folds[order[0]].std()
    return order, gap, spread, bool(gap > spread)


for C in (0.1, 1.0, 10.0):
    order, gap, spread, separable = verdict(C, 42)
    print(f"  C={C:<6} rank={order} gap_1_2={gap:.3f} spread_of_top={spread:.3f} "
          f"separable={separable}")
flips = sum(verdict(1.0, seed)[3] != verdict(10.0, seed)[3] for seed in range(20))
print(f"  seed 0~19에서 C=1.0과 C=10의 separable 판정이 갈리는 횟수: {flips}/20 (양방향)")

# ---------- 9.4 여유 띠 — pitfalls 가 이미 인용하는 16 / 7 ----------
print("\n[9.4] margin 띠 안의 test 행 수 (ml-07-04-linear-margin 의 분할)")
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, stratify=y, random_state=42)
for C in (0.1, 1.0):
    model = make_pipeline(StandardScaler(), SVC(kernel="linear", C=C)).fit(X_train, y_train)
    inside = int((np.abs(model.decision_function(X_test)) < 1).sum())
    print(f"  C={C:<6} test_inside_margin={inside} of {len(y_test)}")
