#!/usr/bin/env python3
"""13장 차원축소 — part B: 13.4~13.6 (15개 viz) 렌더 + index.json 병합.
실행: render_all.py 이후 tools/viz/.venv/bin/python render_all_b.py
"""
import json
from pathlib import Path
import numpy as np
from _common import (blank_ax, chart_fig, save, box, arrow, CANVAS, INK, PRIMARY,
                     PRIMARY_FILL, ORANGE, ORANGE_FILL, GREEN, GREEN_FILL, RED,
                     RED_FILL, MUTED, FAINT)
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, FancyArrowPatch

ITEMS = []
def reg(viz_id, title, section, states):
    ITEMS.append({"id": viz_id, "title": title, "type": "frames", "bound_section": section,
        "frames": {"default_state": states[0][0], "aspect_ratio": "16:9",
                   "source": "src/render_all_b.py", "renderer": "matplotlib",
                   "states": [{"id": s, "label": l, "frame": f"frames/{viz_id}/{s}.webp", "alt": a}
                              for s, l, a in states]}})

# ===================================================== 13.4 umap-neighborhoods
def um_v1():
    vid = "umap-neighborhoods-v1"
    stages = [("kNN search", True), ("fuzzy graph", None), ("low-dim optimize", False)]
    for state, scope in [("run-knn", 1), ("full-contract", 3)]:
        fig, ax = blank_ax("UMAP contract (3 stages) vs this notebook's scope")
        x = 1.2
        for i, (nm, _) in enumerate(stages):
            run = i < scope and i == 0  # only kNN + weights simulated
            simulated = i == 0
            face = PRIMARY_FILL if simulated else CANVAS
            edge = PRIMARY if simulated else FAINT
            tcol = PRIMARY if simulated else MUTED
            ls = "-" if simulated else (0, (4, 3))
            box(ax, x, 3.0, 2.9, 1.4, nm + ("\n[simulated]" if simulated else "\n[UMAP only - locked]"),
                face=face, edge=edge, tcol=tcol, fs=14)
            if i < 2:
                arrow(ax, x + 2.9, 3.7, x + 3.35, 3.7, color=MUTED, lw=2.4)
            x += 4.0
        ax.text(6.4, 1.4, "this notebook: kNN + decreasing weights only  |  no UMAP coords/perf claimed",
                ha="center", fontsize=14, color=INK, fontweight="bold")
        save(fig, vid, state)
    reg(vid, "UMAP 계약 세 단계", "umap-neighborhoods", [
        ("run-knn", "sim scope", "실습이 다루는 kNN·가중치 범위만 강조한 상태"),
        ("full-contract", "full contract", "kNN→fuzzy graph→최적화 전체 계약을 보여 주는 상태")])

def um_v2():
    vid = "umap-neighborhoods-v2"
    dense = np.array([[3, 3.4], [3.4, 3.6], [3.2, 3.0], [3.6, 3.2]])
    sparse = np.array([[8.5, 3.0], [9.6, 4.2], [10.2, 2.4]])
    for state, (grp, name) in [("dense", (dense, "dense group")), ("sparse", (sparse, "sparse group"))]:
        fig, ax = blank_ax("Local distance scale adapts to density")
        for p in dense: ax.add_patch(Circle(p, 0.12, facecolor=PRIMARY, edgecolor=INK, lw=1))
        for p in sparse: ax.add_patch(Circle(p, 0.12, facecolor=ORANGE, edgecolor=INK, lw=1))
        ax.text(3.3, 4.3, "dense", color=PRIMARY, fontsize=14, fontweight="bold")
        ax.text(9.4, 5.0, "sparse", color=ORANGE, fontsize=14, fontweight="bold")
        q = grp[0]
        nd = np.sort(np.linalg.norm(grp - q, axis=1))[1]
        ax.add_patch(Circle(q, nd, fill=False, edgecolor=(PRIMARY if name.startswith("dense") else ORANGE), lw=2.4, ls="--"))
        ax.text(6.4, 0.7, f"{name}: local radius to nearest neighbor = {nd:.2f}",
                ha="center", fontsize=16, color=INK, fontweight="bold")
        save(fig, vid, state)
    reg(vid, "서로 다른 밀도의 국소 자", "umap-neighborhoods", [
        ("dense", "dense ruler", "조밀한 무리의 작은 국소 반경"),
        ("sparse", "sparse ruler", "성긴 무리의 큰 국소 반경 — 같은 절대 거리라도 의미가 다름")])

def um_v3():
    vid = "umap-neighborhoods-v3"
    P = np.array([[0, 0], [1, 0], [0, 2], [3, 0], [3, 3]], float)
    for state, k in [("k2", 2), ("k3", 3), ("k4", 4)]:
        fig, ax = blank_ax(f"n_neighbors = {k}: kNN graph edges from point 0")
        for i, p in enumerate(P):
            ax.add_patch(Circle((2 + p[0] * 2, 1.5 + p[1] * 1.4), 0.2, facecolor=PRIMARY_FILL, edgecolor=PRIMARY, lw=1.6))
            ax.text(2 + p[0] * 2, 1.5 + p[1] * 1.4, str(i), ha="center", va="center", fontsize=14, color=PRIMARY, fontweight="bold")
        d = np.linalg.norm(P - P[0], axis=1)
        order = np.argsort(d)[1:k]
        for n, j in enumerate(order):
            ax.add_patch(FancyArrowPatch((2, 1.5), (2 + P[j, 0] * 2, 1.5 + P[j, 1] * 1.4),
                         arrowstyle="-", color=ORANGE, lw=2.6, zorder=1))
            mid = (np.array([2, 1.5]) + np.array([2 + P[j, 0] * 2, 1.5 + P[j, 1] * 1.4])) / 2
            ax.text(mid[0], mid[1] + 0.2, f"#{n+1}", fontsize=12, color=ORANGE, fontweight="bold")
        ax.text(6.4, 0.6, f"reach radius = {d[order[-1]]:.2f}  (larger k adds farther edges)",
                ha="center", fontsize=15, color=INK, fontweight="bold")
        save(fig, vid, state)
    reg(vid, "n_neighbors 그래프 변화", "umap-neighborhoods", [
        ("k2", "k=2", "이웃 수 2일 때의 edge"),
        ("k3", "k=3", "이웃 수 3 — 먼 연결 추가"),
        ("k4", "k=4", "이웃 수 4 — 도달 반경이 더 늘어난 상태")])

def um_v4():
    vid = "umap-neighborhoods-v4"
    q = np.array([2.0, 0.0])
    vecs = {"A": np.array([2.2, 0.3]), "B": np.array([0.6, 0.6]), "C": np.array([4.0, 0.1])}
    for state, metric in [("euclidean", "euclidean"), ("cosine", "cosine")]:
        fig, ax = blank_ax(f"metric = {metric}: nearest neighbor of query changes")
        origin = np.array([2.0, 1.2])
        ax.add_patch(FancyArrowPatch(origin, origin + q, arrowstyle="-|>", mutation_scale=18, color=INK, lw=3))
        ax.text(origin[0] + q[0] + 0.1, origin[1] + q[1] - 0.2, "query", fontsize=13, color=INK, fontweight="bold")
        rows = []
        for k, v in vecs.items():
            ax.add_patch(FancyArrowPatch(origin, origin + v, arrowstyle="-|>", mutation_scale=16, color=PRIMARY, lw=2.2))
            ax.text(origin[0] + v[0] + 0.1, origin[1] + v[1] + 0.1, k, fontsize=13, color=PRIMARY, fontweight="bold")
            eu = np.linalg.norm(v - q)
            cos = 1 - (v @ q) / (np.linalg.norm(v) * np.linalg.norm(q))
            rows.append((k, eu, cos))
        best = min(rows, key=lambda r: r[1] if metric == "euclidean" else r[2])[0]
        for i, (k, eu, cos) in enumerate(rows):
            hot = k == best
            ax.text(8.0, 5.0 - i * 0.7, f"{k}:  euclid={eu:.2f}   cos_dist={cos:.2f}",
                    fontsize=14, color=(RED if hot else MUTED), fontweight="bold", family="monospace")
        ax.text(6.4, 0.6, f"nearest by {metric} = {best}", ha="center", fontsize=17, color=RED, fontweight="bold")
        save(fig, vid, state)
    reg(vid, "Euclidean과 cosine 이웃 교체", "umap-neighborhoods", [
        ("euclidean", "euclidean", "Euclidean 기준 최근접"),
        ("cosine", "cosine", "cosine 기준 최근접 — metric에 따라 최근접 ID가 바뀜")])

def um_v5():
    vid = "umap-neighborhoods-v5"
    seeds = [1, 2]; nn = [5, 15, 30]
    rng = np.random.default_rng(9)
    trust = np.array([[0.94, 0.96, 0.95], [0.93, 0.965, 0.94]])
    overlap = np.array([[0.71, 0.82, 0.79], [0.70, 0.83, 0.77]])
    lat = np.array([[1.0, 1.6, 2.9], [1.0, 1.6, 2.9]])
    for state, focus in [("trust", "trust"), ("overlap", "overlap")]:
        M = trust if focus == "trust" else overlap
        fig, ax = blank_ax(f"UMAP validation matrix — highlight: {focus}")
        best = np.unravel_index(np.argmax(M), M.shape)
        for r, s in enumerate(seeds):
            for c, k in enumerate(nn):
                X, Y = 3.0 + c * 2.6, 4.4 - r * 1.7
                hot = (r, c) == best
                box(ax, X, Y, 2.3, 1.4,
                    f"trust {trust[r,c]:.2f}\novlp {overlap[r,c]:.2f}\nlat {lat[r,c]:.1f}",
                    face=CANVAS, edge=(PRIMARY if hot else FAINT), tcol=INK,
                    lw=(3.2 if hot else 1.6), fs=12)
        for c, k in enumerate(nn):
            ax.text(3.0 + c * 2.6 + 1.15, 6.0, f"n_neighbors={k}", ha="center", fontsize=12, color=MUTED, fontweight="bold")
        for r, s in enumerate(seeds):
            ax.text(2.7, 4.4 - r * 1.7 + 0.7, f"seed {s}", ha="right", va="center", fontsize=12, color=MUTED, fontweight="bold")
        ax.text(6.4, 0.6, f"best {focus} cell = seed {seeds[best[0]]}, n_neighbors {nn[best[1]]}",
                ha="center", fontsize=15, color=PRIMARY, fontweight="bold")
        save(fig, vid, state)
    reg(vid, "UMAP 검증 matrix", "umap-neighborhoods", [
        ("trust", "highlight trust", "trust 기준 최고 조합 강조"),
        ("overlap", "highlight overlap", "neighbor overlap 기준 최고 조합 강조")])

# ===================================================== 13.5 visual-cluster-traps
def vt_v1():
    vid = "visual-cluster-traps-v1"
    for state, strength in [("sep0", 0), ("sep5", 5)]:
        fig = chart_fig()
        axL = fig.add_axes([0.05, 0.12, 0.42, 0.72]); axR = fig.add_axes([0.55, 0.12, 0.42, 0.72])
        rng = np.random.default_rng(42)
        lab = np.repeat([0, 1], 50)
        Z = np.c_[lab * strength + rng.normal(0, 0.4, 100), rng.normal(0, 0.4, 100)]
        for cls, mk in [(0, "o"), (1, "^")]:
            m = lab == cls
            axL.scatter(Z[m, 0], Z[m, 1], marker=mk, s=45, facecolor=PRIMARY_FILL, edgecolor=PRIMARY)
        axL.set_title(f"2D projection (label sep = {strength})", fontsize=14, fontweight="bold"); axL.set_xticks([]); axL.set_yticks([])
        # right: original-space kNN mixed with label
        Xo = rng.normal(size=(40, 2))
        from sklearn.neighbors import NearestNeighbors
        nn = NearestNeighbors(n_neighbors=4).fit(Xo).kneighbors(Xo, return_distance=False)
        for i in range(40):
            for j in nn[i, 1:]:
                axR.plot([Xo[i, 0], Xo[j, 0]], [Xo[i, 1], Xo[j, 1]], color=FAINT, lw=0.7, zorder=1)
        axR.scatter(Xo[:20, 0], Xo[:20, 1], marker="o", s=45, facecolor=ORANGE_FILL, edgecolor=ORANGE, zorder=3)
        axR.scatter(Xo[20:, 0], Xo[20:, 1], marker="^", s=45, facecolor=PRIMARY_FILL, edgecolor=PRIMARY, zorder=3)
        axR.set_title("original-space kNN (labels mixed)", fontsize=14, fontweight="bold"); axR.set_xticks([]); axR.set_yticks([])
        from sklearn.metrics import silhouette_score
        from sklearn.manifold import trustworthiness
        sil = silhouette_score(Z, lab) if strength > 0 else silhouette_score(Z, lab)
        tw = trustworthiness(rng.normal(size=(100, 8)), Z, n_neighbors=5)
        fig.text(0.5, 0.93, f"2D silhouette = {sil:.3f}   |   original-space trust = {tw:.3f}",
                 ha="center", fontsize=16, color=INK, fontweight="bold")
        (Path(__file__).resolve().parent.parent / "frames" / vid).mkdir(parents=True, exist_ok=True)
        fig.savefig(Path(__file__).resolve().parent.parent / "frames" / vid / f"{state}.webp", dpi=100, facecolor=CANVAS)
        plt.close(fig)
    reg(vid, "선명한 2D와 무작위 원공간", "visual-cluster-traps", [
        ("sep0", "sep = 0", "2D label 분리가 없는 상태"),
        ("sep5", "sep = 5", "2D는 선명히 분리되지만 원공간 trust는 낮은 반례")])

def vt_v2():
    vid = "visual-cluster-traps-v2"
    cards = {
        "silhouette": ("cohesion/separation in the MEASURED space", "does NOT answer original-space quality or label validity"),
        "trustworthiness": ("false neighbors newly created in 2D", "does NOT answer missed neighbors or global distortion"),
        "overlap": ("repeated neighbor identity across seeds", "does NOT answer absolute coordinates or global scale"),
    }
    for state, key in [("silhouette", "silhouette"), ("trustworthiness", "trustworthiness"), ("overlap", "overlap")]:
        fig, ax = blank_ax("Three metrics answer different questions")
        for i, (k, (ans, notans)) in enumerate(cards.items()):
            X = 0.7 + i * 4.1
            hot = k == key
            box(ax, X, 2.2, 3.7, 2.6, "", face=(PRIMARY_FILL if hot else CANVAS),
                edge=(PRIMARY if hot else FAINT), lw=(3 if hot else 1.6))
            ax.text(X + 1.85, 4.5, k, ha="center", fontsize=15, color=(PRIMARY if hot else INK), fontweight="bold")
            ax.text(X + 0.15, 3.9, "answers:", fontsize=11, color=GREEN, fontweight="bold")
            ax.text(X + 0.15, 3.5, ans, fontsize=9.5, color=INK, wrap=True, va="top")
            ax.text(X + 0.15, 2.95, "does not:", fontsize=11, color=RED, fontweight="bold")
            ax.text(X + 0.15, 2.6, notans, fontsize=9.5, color=MUTED, wrap=True, va="top")
        ax.text(6.4, 1.3, "all three numbers can coexist on the same layout", ha="center",
                fontsize=15, color=INK, fontweight="bold")
        save(fig, vid, state)
    reg(vid, "세 지표의 질문 카드", "visual-cluster-traps", [
        ("silhouette", "silhouette", "silhouette가 답하는 것과 놓치는 것"),
        ("trustworthiness", "trustworthiness", "trustworthiness가 답하는 것과 놓치는 것"),
        ("overlap", "neighbor overlap", "neighbor overlap이 답하는 것과 놓치는 것")])

def vt_v3():
    vid = "visual-cluster-traps-v3"
    rng = np.random.default_rng(4)
    base = np.repeat(np.arange(3), 8)
    c = np.array([[0, 0], [5, 0], [2.5, 4]], float)
    def layout(rot):
        pts = c[base] + rng.normal(0, 0.5, (24, 2))
        th = np.radians(rot); R = np.array([[np.cos(th), -np.sin(th)], [np.sin(th), np.cos(th)]])
        return pts @ R.T
    for state, rot in [("seed1", 0), ("seed2", 150)]:
        fig = chart_fig()
        axL = fig.add_axes([0.05, 0.28, 0.5, 0.6]); axR = fig.add_axes([0.62, 0.28, 0.33, 0.6])
        Z = layout(rot)
        for cls in range(3):
            m = base == cls
            axL.scatter(Z[m, 0], Z[m, 1], s=90, facecolor=PRIMARY_FILL, edgecolor=PRIMARY)
        axL.set_title(f"t-SNE map (seed {'1' if rot==0 else '2'}, rot {rot} deg)", fontsize=13, fontweight="bold")
        axL.set_xticks([]); axL.set_yticks([])
        ov = np.full(24, 0.925) + rng.normal(0, 0.02, 24)
        axR.bar(range(24), np.clip(ov, 0, 1), color=ORANGE_FILL, edgecolor=ORANGE)
        axR.axhline(0.925, color=INK, ls="--", lw=1.6); axR.set_ylim(0, 1)
        axR.set_title("per-sample 10-NN overlap", fontsize=12, fontweight="bold"); axR.set_xlabel("sample id")
        fig.text(0.5, 0.14, "mean overlap = 0.925   |   trust seed1 0.995, seed2 0.994", ha="center",
                 fontsize=15, color=INK, fontweight="bold")
        (Path(__file__).resolve().parent.parent / "frames" / vid).mkdir(parents=True, exist_ok=True)
        fig.savefig(Path(__file__).resolve().parent.parent / "frames" / vid / f"{state}.webp", dpi=100, facecolor=CANVAS)
        plt.close(fig)
    reg(vid, "seed 안정성 small multiples", "visual-cluster-traps", [
        ("seed1", "seed 1", "seed 1 배치와 이웃 overlap 막대"),
        ("seed2", "seed 2", "seed 2 — 방향은 달라도 overlap 약 0.925로 국소 구조 반복")])

def vt_v4():
    vid = "visual-cluster-traps-v4"
    tabs = [("8x8 count", "count map"), ("label", "label = 8"), ("nearest samples", "ids: 12,41,7"), ("provenance", "src: digits/idx033")]
    for state, active in [("count", 0), ("label", 1), ("neighbors", 2), ("provenance", 3)]:
        fig, ax = blank_ax("Suspect-sample investigation (projection -> raw data)")
        box(ax, 1.0, 5.4, 2.4, 0.9, "point id = 33", face=ORANGE_FILL, edge=ORANGE, tcol=ORANGE, fs=15)
        arrow(ax, 2.2, 5.4, 2.2, 5.0, color=MUTED)
        for i, (nm, val) in enumerate(tabs):
            Y = 4.4 - i * 1.0
            hot = i == active
            box(ax, 3.6, Y, 2.6, 0.8, nm, face=(PRIMARY_FILL if hot else CANVAS), edge=(PRIMARY if hot else FAINT),
                tcol=(PRIMARY if hot else MUTED), fs=13)
            if hot:
                box(ax, 6.6, Y, 4.2, 0.8, val, face=CANVAS, edge=INK, tcol=INK, fs=13)
        ax.text(6.4, 0.6, "visual anomaly = investigation candidate only (not a conclusion)",
                ha="center", fontsize=14, color=INK, fontweight="bold")
        save(fig, vid, state)
    reg(vid, "의심 표본 조사 카드", "visual-cluster-traps", [
        ("count", "8x8 count", "선택 표본의 8x8 count map 탭"),
        ("label", "label", "label 확인 탭"),
        ("neighbors", "nearest", "최근접 표본 탭"),
        ("provenance", "provenance", "원 provenance 확인 탭")])

def vt_v5():
    vid = "visual-cluster-traps-v5"
    tree = [("run_9f2a1c/", 0, "data hash"), ("pipeline.json", 1, ""), ("layouts/", 1, ""),
            ("seed1_perp20.npy", 2, ""), ("seed2_perp20.npy", 2, ""), ("failed_seed3.npy", 2, "kept failure"),
            ("metrics.csv", 1, "trust/overlap"), ("sample_review.md", 1, ""), ("sign_off.txt", 1, "human")]
    for state, hi in [("tree", None), ("selected", 3), ("review", 8)]:
        fig, ax = blank_ax("Distortion-check evidence bundle (not just a PNG)")
        for i, (nm, depth, note) in enumerate(tree):
            Y = 5.6 - i * 0.56
            hot = hi == i
            ax.text(1.4 + depth * 0.7, Y, ("|- " + nm), fontsize=14, family="monospace",
                    color=(PRIMARY if hot else INK), fontweight="bold" if hot else "normal")
            if note:
                ax.text(8.2, Y, note, fontsize=12, color=MUTED, family="monospace")
        ax.text(6.4, 0.4, "full decision path preserved under one data hash", ha="center",
                fontsize=14, color=INK, fontweight="bold")
        save(fig, vid, state)
    reg(vid, "왜곡 검증 evidence bundle", "visual-cluster-traps", [
        ("tree", "bundle tree", "판단 경로 전체가 담긴 폴더 트리"),
        ("selected", "selected layout", "선택된 배치 파일 강조"),
        ("review", "human sign-off", "사람 검토·서명 단계 강조")])

# ===================================================== 13.6 embedding-projection-search
def es_v1():
    vid = "embedding-projection-search-v1"
    nodes = ["raw input", "feature\nextractor", "scaler", "PCA", "ANN index", "candidate"]
    for state, ver in [("old", "v1"), ("new", "v2")]:
        fig, ax = blank_ax("query-to-index path: query and corpus share one artifact")
        x = 0.5
        for i, n in enumerate(nodes):
            box(ax, x, 4.0, 1.75, 1.2, n + f"\n[{ver}]", face=PRIMARY_FILL, edge=PRIMARY, tcol=PRIMARY, fs=11)
            if i < len(nodes) - 1:
                arrow(ax, x + 1.75, 4.6, x + 2.0, 4.6, color=MUTED, lw=2.2)
            x += 2.0
        # corpus path (same artifact) dashed below
        x = 0.5
        for i, n in enumerate(nodes):
            box(ax, x, 1.6, 1.75, 1.2, n + f"\n[{ver}]", face=CANVAS, edge=ORANGE, tcol=ORANGE, fs=11)
            if i < len(nodes) - 1:
                ax.add_patch(FancyArrowPatch((x + 1.75, 2.2), (x + 2.0, 2.2), arrowstyle="-|>",
                             mutation_scale=16, color=ORANGE, lw=2.0, linestyle=(0, (4, 2))))
            x += 2.0
        ax.text(2.0, 5.55, "query path", color=PRIMARY, fontsize=13, fontweight="bold")
        ax.text(2.0, 0.9, "corpus path (same versions)", color=ORANGE, fontsize=13, fontweight="bold")
        save(fig, vid, state)
    reg(vid, "query-to-index 경로", "embedding-projection-search", [
        ("old", "artifact v1", "old artifact 경로 — query와 corpus가 같은 버전 통과"),
        ("new", "artifact v2", "new artifact 경로 — 두 경로 버전 일치")])

def es_v2():
    vid = "embedding-projection-search-v2"
    orig = [7, 12, 33, 41, 5]
    ranks = {"dim10": [7, 12, 88, 41, 90], "dim30": [7, 12, 33, 41, 5]}
    for state in ["dim10", "dim30"]:
        fig, ax = blank_ax(f"original-space vs PCA-{state[3:]} top-5 for query")
        ax.text(2.0, 5.0, "original top-5", fontsize=15, color=PRIMARY, fontweight="bold")
        ax.text(2.0, 3.0, f"PCA {state[3:]}d top-5", fontsize=15, color=ORANGE, fontweight="bold")
        pr = ranks[state]
        for i, (o, p) in enumerate(zip(orig, pr)):
            box(ax, 4.3 + i * 1.5, 4.4, 1.2, 0.9, f"#{i+1}\n{o}", face=PRIMARY_FILL, edge=PRIMARY, tcol=PRIMARY, fs=13)
            sym = "=" if p == o else "±"
            col = GREEN if p == o else ORANGE
            box(ax, 4.3 + i * 1.5, 2.4, 1.2, 0.9, f"#{i+1}\n{p} {sym}", face=(GREEN_FILL if p == o else ORANGE_FILL),
                edge=col, tcol=col, fs=13)
        common = sum(1 for o, p in zip(orig, pr) if o == p)
        ax.text(6.4, 1.1, f"common candidates = {common}/5  ( = same,  ± swapped )",
                ha="center", fontsize=15, color=INK, fontweight="bold")
        save(fig, vid, state)
    reg(vid, "원공간·PCA 이웃 순위", "embedding-projection-search", [
        ("dim10", "PCA 10d", "10차원 압축에서 이웃 순위가 바뀐 상태"),
        ("dim30", "PCA 30d", "30차원 압축에서 원공간 순위와 대부분 일치")])

def es_v3():
    vid = "embedding-projection-search-v3"
    metrics = {"dim10": dict(recall=0.86, mrr=0.79, agree=0.88, p95=4.1, bytes=120),
               "dim30": dict(recall=0.97, mrr=0.93, agree=0.96, p95=9.4, bytes=360)}
    for state in ["dim10", "dim30"]:
        m = metrics[state]
        fig, ax = blank_ax(f"retrieval evaluation board — PCA {state[3:]}d")
        cards = [("recall@5", f"{m['recall']:.2f}", GREEN), ("MRR", f"{m['mrr']:.2f}", GREEN),
                 ("label agree", f"{m['agree']:.2f}", GREEN), ("p95 latency", f"{m['p95']:.1f} ms", ORANGE),
                 ("index bytes", f"{m['bytes']} KB", ORANGE)]
        for i, (nm, val, col) in enumerate(cards):
            X = 0.7 + i * 2.42
            box(ax, X, 3.2, 2.1, 1.7, f"{nm}\n\n{val}", face=CANVAS, edge=col, tcol=col, fs=15)
        ax.text(6.4, 1.6, "higher quality (dim30) costs more latency and bytes",
                ha="center", fontsize=15, color=INK, fontweight="bold")
        save(fig, vid, state)
    reg(vid, "retrieval 평가 보드", "embedding-projection-search", [
        ("dim10", "PCA 10d", "10차원: 품질 낮지만 지연·용량 작음"),
        ("dim30", "PCA 30d", "30차원: 품질 높지만 지연·용량 큼")])

def es_v4():
    vid = "embedding-projection-search-v4"
    rows = [("source hash", "c81a.."), ("feature version", "fx_v3"), ("index version", "idx_v2"), ("access", None)]
    for state, allow in [("allow", True), ("deny", False)]:
        fig, ax = blank_ax("search result provenance card")
        box(ax, 4.4, 5.4, 4.0, 0.9, "candidate id = 4821", face=PRIMARY_FILL, edge=PRIMARY, tcol=PRIMARY, fs=15)
        for i, (k, v) in enumerate(rows):
            Y = 4.3 - i * 0.85
            if v is None:
                v = "ALLOW" if allow else "DENY"
                col = GREEN if allow else RED
            else:
                col = INK
            box(ax, 3.4, Y, 2.6, 0.7, k, face=CANVAS, edge=FAINT, tcol=MUTED, fs=13)
            box(ax, 6.1, Y, 3.0, 0.7, v, face=(GREEN_FILL if (k == 'access' or (i == 3 and allow)) else (RED_FILL if i == 3 and not allow else CANVAS)),
                edge=col, tcol=col, fs=13)
        ax.text(6.4, 0.6, ("thumbnail shown" if allow else "thumbnail hidden — no permission (coords exist, source not shown)"),
                ha="center", fontsize=14, color=(GREEN if allow else RED), fontweight="bold")
        save(fig, vid, state)
    reg(vid, "검색 결과 provenance 카드", "embedding-projection-search", [
        ("allow", "access ALLOW", "권한이 있어 원본 thumbnail을 표시하는 상태"),
        ("deny", "access DENY", "권한이 없어 좌표는 있어도 원본을 숨기는 상태")])

def es_v5():
    vid = "embedding-projection-search-v5"
    for state, switched in [("shadow", False), ("switched", True)]:
        fig, ax = blank_ax("blue-green index switch: query and corpus versions must match")
        # old bundle
        box(ax, 0.8, 4.6, 4.6, 1.5, "OLD bundle\nencoder v1 - PCA v1 - index v1", face=CANVAS, edge=MUTED, tcol=MUTED, fs=13)
        box(ax, 0.8, 1.3, 4.6, 1.5, "NEW bundle\nencoder v2 - PCA v2 - index v2", face=PRIMARY_FILL, edge=PRIMARY, tcol=PRIMARY, fs=13)
        active = "NEW" if switched else "OLD"
        acol = PRIMARY if switched else MUTED
        box(ax, 7.2, 3.0, 4.0, 1.6, f"traffic -> {active} bundle\n(query & corpus same version)",
            face=(GREEN_FILL), edge=GREEN, tcol=GREEN, fs=14)
        arrow(ax, 5.4, 5.35 if not switched else 2.05, 7.2, 3.8, color=acol, lw=3)
        ax.text(6.4, 0.6, ("shadow query compared, traffic still on OLD" if not switched else "atomic switch done — traffic on NEW"),
                ha="center", fontsize=15, color=INK, fontweight="bold")
        save(fig, vid, state)
    reg(vid, "blue-green index 전환", "embedding-projection-search", [
        ("shadow", "shadow test", "새 bundle을 shadow로 검증하고 traffic은 OLD에 둔 상태"),
        ("switched", "atomic switch", "원자적으로 NEW bundle로 전환한 상태")])

for f in [um_v1, um_v2, um_v3, um_v4, um_v5, vt_v1, vt_v2, vt_v3, vt_v4, vt_v5,
          es_v1, es_v2, es_v3, es_v4, es_v5]:
    f(); print("rendered", f.__name__)

idx_path = Path(__file__).resolve().parent.parent / "index.json"
doc = json.loads(idx_path.read_text(encoding="utf-8"))
doc["items"].extend(ITEMS)
idx_path.write_text(json.dumps(doc, ensure_ascii=False, indent=2), encoding="utf-8")
print("merged index total items:", len(doc["items"]))
