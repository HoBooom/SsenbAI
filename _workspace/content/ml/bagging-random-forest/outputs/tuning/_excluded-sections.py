# 검증 환경: python 3.13.3 · scikit-learn 1.9.0 · numpy 2.5.1 (tools/viz/.venv)
"""10장에서 `-tuning` 셀을 만들지 **않기로** 한 절(10.1 · 10.6)의 실측 근거.

각 절 `-reading` 말미의 "왜 조정 대상이 아닌가" 문단이 인용하는 숫자를 찍습니다.
fixture·seed·분할은 각 절의 code cell과 글자 그대로 같습니다.
실행: tools/viz/.venv/bin/python outputs/tuning/_excluded-sections.py
"""
import numpy as np
from sklearn.datasets import make_classification
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split

print("[10.1] 트리 수를 키우면 둘째 셀의 표제가 사라집니다")
rows = 6
for tree_count in (3, 10, 30):
    membership = np.zeros((tree_count, rows), dtype=int)
    for position, seed in enumerate(range(1, tree_count + 1)):
        sample = np.random.default_rng(seed).integers(0, rows, size=rows)
        membership[position] = np.bincount(sample, minlength=rows)
    oob_trees = (membership == 0).sum(axis=0)
    print(f"  트리 {tree_count:>2}그루 -> oob tree count per row: {oob_trees.tolist()} "
          f"· 0인 칸 {int((oob_trees == 0).sum())}개")
print("  첫 셀 쪽은 그대로입니다 — size 를 키워도 sample size 와 unique rows 는 같은 줄에서 갈립니다.")
for size in (6, 20, 100):
    sample = np.random.default_rng(7).integers(0, size, size=size)
    counts = np.bincount(sample, minlength=size)
    print(f"  size={size:>3} sample size {size} unique rows {int((counts > 0).sum())} "
          f"oob rows {int((counts == 0).sum())}")

print("\n[10.6] large 후보에 깊이를 걸어 본 결과 (held-out 을 후보당 한 번씩만 여는 규율은 아래 참고)")
X, y = make_classification(n_samples=300, n_features=10, n_informative=6,
                           n_redundant=2, random_state=12)
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.30, stratify=y, random_state=4)
for depth in (None, 6, 5, 4, 3):
    forest = RandomForestClassifier(n_estimators=120, max_depth=depth,
                                    random_state=3, n_jobs=1).fit(X_train, y_train)
    nodes = sum(int(tree.tree_.node_count) for tree in forest.estimators_)
    print(f"  max_depth={str(depth):<5} held-out {forest.score(X_test, y_test):.3f} "
          f"nodes {nodes} 실제 도달 깊이 "
          f"{max(int(tree.tree_.max_depth) for tree in forest.estimators_)}")
print("  이 다섯 줄을 만들려면 held-out 을 다섯 번 열어야 합니다. 그것이 10.4가 만든")
print("  holdout_touches 계수기가 세는 바로 그 호출이고, 이 절이 지키기로 한 규율입니다.")
