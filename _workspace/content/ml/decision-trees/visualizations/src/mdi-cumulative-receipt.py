"""6.5 V1 · mdi-cumulative-receipt — per-node impurity reductions sum to feature MDI.
Real fitted tree from cell ml-06-05-global-local (max_depth=2 on signal/noise_id).
Node-weighted impurity decreases are read straight from the tree and summed per feature;
the totals equal model.feature_importances_ (signal 0.971, noise_id 0.029).
MDI·열 이름·수치는 원문 유지.
"""
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier
from _dtviz import diagram, save, box, label, L, INK, PRIMARY, PRIMARY_FILL, ORANGE, MUTED


def _receipt_rows():
    rng = np.random.default_rng(42); n = 500
    signal = rng.integers(0, 2, n); noise_id = np.arange(n); y = signal.copy()
    y[rng.choice(n, 80, replace=False)] ^= 1
    X = pd.DataFrame({"signal": signal, "noise_id": noise_id})
    Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=.35, stratify=y, random_state=42)
    m = DecisionTreeClassifier(max_depth=2, random_state=42).fit(Xtr, ytr)
    t = m.tree_
    N = t.n_node_samples[0]
    rows = []
    for i in range(t.node_count):
        if t.children_left[i] == -1:
            continue
        imp, nl, nr = t.impurity[i], t.n_node_samples[t.children_left[i]], t.n_node_samples[t.children_right[i]]
        ni = t.n_node_samples[i]
        dec = (ni / N) * (imp - (nl / ni) * t.impurity[t.children_left[i]]
                          - (nr / ni) * t.impurity[t.children_right[i]])
        rows.append((i, X.columns[t.feature[i]], dec))
    return rows, m.feature_importances_, list(X.columns)


def render():
    rows, mdi, cols = _receipt_rows()
    fig, ax = diagram()
    label(ax, 8, 8.5, L("MDI 영수증: 노드별 감소량이 특성별로 합산됩니다",
                        "MDI receipt: node reductions add up per feature"), fs=17, bold=True)
    label(ax, 3.2, 7.5, L("노드", "node"), fs=14, bold=True, color=MUTED)
    label(ax, 8.0, 7.5, L("특성", "feature"), fs=14, bold=True, color=MUTED)
    label(ax, 12.8, 7.5, L("가중 감소량", "weighted reduction"), fs=14, bold=True, color=MUTED)
    for r, (nid, feat, dec) in enumerate(rows):
        y = 6.7 - r * 0.75
        label(ax, 3.2, y, L("노드 %d", "node %d") % nid, fs=14)
        label(ax, 8.0, y, feat, fs=14, color=(PRIMARY if feat == "signal" else ORANGE))
        label(ax, 12.8, y, f"{dec:.3f}", fs=14)
    yb = 6.7 - len(rows) * 0.75 - 0.5
    ax.plot([2.0, 14.5], [yb + 0.4, yb + 0.4], color=INK, lw=1.4)
    for c, col in enumerate(cols):
        box(ax, 2.5 + c * 6.3, yb - 1.1, 5.6, 1.1,
            face=(PRIMARY_FILL if col == "signal" else "white"),
            edge=(PRIMARY if col == "signal" else ORANGE), lw=2.2)
        label(ax, 2.5 + c * 6.3 + 2.8, yb - 0.55, f"MDI({col}) = {mdi[c]:.3f}",
              fs=16, bold=True, color=INK)
    label(ax, 8, 1.35, L("특성별 합계를 총합 1로 정규화한 값이 → MDI 입니다",
                         "per-feature sums are normalized to total 1 -> MDI"),
          fs=12, color=MUTED)
    label(ax, 8, 0.6, L("MDI는 학습 구조 안의 값이며, 홀드아웃에서의 가치를 증명하지 않습니다.",
                        "MDI stays inside train structure; it does not prove holdout value."),
          fs=13, color=MUTED)
    save(fig, "mdi-cumulative-receipt", "receipt")


if __name__ == "__main__":
    render()
