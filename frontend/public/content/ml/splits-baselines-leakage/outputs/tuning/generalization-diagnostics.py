"""3.6 `-tuning` 재현 재현 — ml-03-06-seed-variability의 max_depth·n_estimators.

셀과 동일 조건: WDBC 569행, test_size=0.25, stratify=y, seed 0~9를 분할과 모델에 함께 사용.
셀에서 바꾸는 것은 RandomForestClassifier(...) 괄호 안 인자뿐입니다.
"""

import matplotlib

matplotlib.use("Agg")

import numpy as np
from sklearn.datasets import load_breast_cancer
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score
from sklearn.model_selection import train_test_split

X, y = load_breast_cancer(return_X_y=True)
SEEDS = list(range(10))


def run(n_estimators=80, max_depth=4):
    scores, nodes = [], []
    for seed in SEEDS:
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.25, stratify=y, random_state=seed
        )
        model = RandomForestClassifier(
            n_estimators=n_estimators, max_depth=max_depth, random_state=seed, n_jobs=1
        ).fit(X_train, y_train)
        scores.append(accuracy_score(y_test, model.predict(X_test)))
        nodes.append(sum(t.tree_.node_count for t in model.estimators_))
    return np.array(scores), float(np.mean(nodes))


base, base_nodes = run()

print("max_depth | mean | std | range | vs depth=4 (같은 seed 짝비교) | nodes")
for depth in (1, 4, None):
    s, n = run(max_depth=depth)
    diff = s - base
    paired = f"승 {int((diff > 0).sum())} / 무 {int((diff == 0).sum())} / 패 {int((diff < 0).sum())}"
    print(
        f"{str(depth):>9} | {s.mean():.3f} | {s.std():.3f} | "
        f"{s.min():.3f}..{s.max():.3f} | {paired} | {n:.0f}"
    )

print()
print("n_estimators | mean | std")
for n_est in (5, 80, 300):
    s, _ = run(n_estimators=n_est)
    print(f"{n_est:>12} | {s.mean():.3f} | {s.std():.3f}")
