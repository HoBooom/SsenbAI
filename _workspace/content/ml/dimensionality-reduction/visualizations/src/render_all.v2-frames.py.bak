#!/usr/bin/env python3
"""13장 차원축소 — 30개 시각자료(설계안 V1~V5 × 6절) 전량 렌더 + index.json 생성.
프레임 내 한글 금지(영문·수식·숫자만) · 1280×720 고정 · 결정론. Korean 해설은 concept.visual.body_md.
실행: tools/viz/.venv/bin/python render_all.py
"""
import json
from pathlib import Path
import numpy as np
from sklearn.datasets import load_digits
from sklearn.decomposition import PCA
from _common import (blank_ax, chart_fig, save, box, arrow, CANVAS, INK, PRIMARY,
                     PRIMARY_FILL, ORANGE, ORANGE_FILL, GREEN, GREEN_FILL, RED,
                     RED_FILL, MUTED, FAINT)
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, FancyArrowPatch, Ellipse

ITEMS = []   # index.json items
np.random.seed(0)

def reg(viz_id, title, section, states):
    ITEMS.append({
        "id": viz_id, "title": title, "type": "frames", "bound_section": section,
        "frames": {"default_state": states[0][0], "aspect_ratio": "16:9",
                   "source": f"src/render_all.py", "renderer": "matplotlib",
                   "states": [{"id": s, "label": l, "frame": f"frames/{viz_id}/{s}.webp", "alt": a}
                              for s, l, a in states]},
    })

# ============================================================ 13.1 pca-axis
def pca_v1():
    vid = "pca-axis-v1"
    for state, keep in [("pc1", 1), ("pc1-pc2", 2)]:
        fig, ax = blank_ax("64 block-count features  ->  low-dim axes")
        # 64 input cells as an 8x8 grid on the left
        for i in range(8):
            for j in range(8):
                ax.add_patch(Rectangle((0.7 + j * 0.34, 5.2 - i * 0.34), 0.3, 0.3,
                             facecolor=PRIMARY_FILL, edgecolor=PRIMARY, linewidth=0.8))
        ax.text(2.06, 5.75, "input: 64 cells (8x8)", ha="center", fontsize=13, color=MUTED, fontweight="bold")
        # arrows to output axes
        for k in range(keep):
            arrow(ax, 3.6, 4.0 - k * 0.0, 6.4, 4.3 - k * 1.6, color=PRIMARY, lw=3)
            box(ax, 6.5, 3.8 - k * 1.6, 2.2, 0.9, f"PC{k+1}", face=PRIMARY_FILL, edge=PRIMARY, tcol=PRIMARY, fs=20)
        # residual (dropped) shown dashed
        if keep == 1:
            arrow(ax, 3.6, 3.2, 6.4, 1.3, color=MUTED, lw=2, style="-|>", ls="--")
            box(ax, 6.5, 0.9, 2.2, 0.9, "residual\n(PC2..64 dropped)", face=CANVAS, edge=FAINT, tcol=MUTED, fs=12)
        else:
            box(ax, 6.5, 0.9, 2.2, 0.9, "residual\n(PC3..64 dropped)", face=CANVAS, edge=FAINT, tcol=MUTED, fs=12)
        ax.text(9.9, 3.0, f"kept axes = {keep}\nnot fully\nreconstructible",
                ha="left", va="center", fontsize=14, color=INK, fontweight="bold")
        save(fig, vid, state)
    reg(vid, "64차원에서 평면으로", "pca-axis", [
        ("pc1", "PC1 only", "64개 입력 칸에서 첫 주성분 1개만 남기고 나머지를 잔차로 버린 상태"),
        ("pc1-pc2", "PC1 + PC2", "첫 두 주성분을 남기고 PC3 이후를 잔차로 버린 상태 — 두 좌표만으로는 완전 복원 불가")])

def pca_v2():
    vid = "pca-axis-v2"
    # elliptical cloud (Penguins-motif synthetic, fixed)
    rng = np.random.default_rng(7)
    t = rng.normal(size=(24,))
    pts = np.c_[t * 2.2 + rng.normal(0, 0.4, 24), t * 0.9 + rng.normal(0, 0.4, 24)]
    pts -= pts.mean(0)
    for state, deg, lab in [("deg0", 0, "0 deg"), ("deg30", 30, "30 deg"), ("pc", None, "PC angle")]:
        fig, ax = blank_ax("First principal component = max projection variance")
        cx, cy, sc = 4.4, 3.4, 0.6
        # axis direction
        if deg is None:
            v = np.linalg.eigh(np.cov(pts.T))[1][:, -1]
            ang = np.degrees(np.arctan2(v[1], v[0]))
        else:
            ang = deg
            v = np.array([np.cos(np.radians(ang)), np.sin(np.radians(ang))])
        # projected variance
        proj = pts @ v
        var = proj.var()
        # draw points
        for p in pts:
            ax.add_patch(Circle((cx + p[0] * sc, cy + p[1] * sc), 0.08, facecolor=PRIMARY, edgecolor="none"))
        # candidate axis line
        L = 3.2
        ax.plot([cx - v[0] * L, cx + v[0] * L], [cy - v[1] * L, cy + v[1] * L],
                color=ORANGE, lw=3.2, zorder=4)
        # projection ticks
        for p in pts:
            s = (p @ v)
            fx, fy = cx + s * v[0] * sc, cy + s * v[1] * sc
            ax.plot([cx + p[0] * sc, fx], [cy + p[1] * sc, fy], color=FAINT, lw=0.8, zorder=1)
        ax.text(6.4, 6.0, f"candidate axis: {lab}", ha="center", fontsize=16, color=ORANGE, fontweight="bold")
        ax.text(6.4, 0.6, f"projection variance = {var:.2f}", ha="center", fontsize=18, color=PRIMARY, fontweight="bold")
        save(fig, vid, state)
    reg(vid, "회전하는 주성분 축", "pca-axis", [
        ("deg0", "0 deg", "후보 축이 0도일 때의 투영 분산"),
        ("deg30", "30 deg", "후보 축이 30도일 때의 투영 분산"),
        ("pc", "PC angle", "주성분 각도에서 투영 분산이 최대가 되는 상태")])

def pca_v3():
    vid = "pca-axis-v3"
    P = np.array([[3000., 39.], [3800., 42.], [3300., 35.], [4200., 48.]])  # mass(g), bill(mm)
    ids = ["A", "B", "C", "D"]
    for state in ["raw", "zscore"]:
        fig, ax = blank_ax("Scaling changes the PCA axis direction")
        if state == "raw":
            Q = P.copy(); xlab, ylab = "mass (g)", "bill (mm)"; panel = "raw units (g, mm)"
        else:
            Q = (P - P.mean(0)) / P.std(0); xlab, ylab = "z(mass)", "z(bill)"; panel = "z-score"
        # normalize to panel coords
        q = (Q - Q.min(0)) / (Q.max(0) - Q.min(0) + 1e-9)
        for (px, py), lid in zip(q, ids):
            X, Y = 2.5 + px * 6.5, 1.4 + py * 3.8
            ax.add_patch(Circle((X, Y), 0.16, facecolor=PRIMARY, edgecolor=INK, lw=1.5))
            ax.text(X + 0.28, Y + 0.2, lid, fontsize=15, color=INK, fontweight="bold")
        # dominant covariance axis
        C = np.cov(Q.T); w = np.linalg.eigh(C)[1][:, -1]
        ax.text(6.4, 6.05, panel, ha="center", fontsize=17, color=ORANGE, fontweight="bold")
        ax.text(2.5, 0.7, xlab, fontsize=14, color=MUTED, fontweight="bold")
        ax.text(1.4, 5.2, ylab, fontsize=14, color=MUTED, fontweight="bold", rotation=90)
        ax.text(9.6, 3.2, f"PC1 dir\n[{w[0]:+.2f}, {w[1]:+.2f}]", ha="left", va="center",
                fontsize=15, color=PRIMARY, fontweight="bold")
        save(fig, vid, state)
    reg(vid, "원 스케일과 표준화 비교", "pca-axis", [
        ("raw", "raw units", "원 단위(g, mm)에서 큰 단위가 축을 지배하는 상태"),
        ("zscore", "z-score", "표준화 뒤 축이 상관 구조를 따르는 상태")])

def pca_v4():
    vid = "pca-axis-v4"
    for state, sign in [("plus-v", 1), ("minus-v", -1)]:
        fig, ax = blank_ax("Component sign is arbitrary: +v and -v are the same axis")
        cx, cy = 6.4, 3.4
        v = np.array([0.8, 0.55]) * sign
        L = 3.6
        ax.plot([cx - 0.8 * L, cx + 0.8 * L], [cy - 0.55 * L, cy + 0.55 * L],
                color=INK, lw=2.2, zorder=1)
        # data point + reconstruction point (same regardless of sign)
        data = np.array([1.7, -0.6])
        s = data @ (v / np.linalg.norm(v))
        rec = (v / np.linalg.norm(v)) * s
        ax.add_patch(Circle((cx + data[0], cy + data[1]), 0.16, facecolor=ORANGE, edgecolor=INK, lw=1.5))
        ax.text(cx + data[0] + 0.25, cy + data[1] - 0.3, "data", fontsize=14, color=ORANGE, fontweight="bold")
        ax.add_patch(Circle((cx + rec[0], cy + rec[1]), 0.16, facecolor=PRIMARY, edgecolor=INK, lw=1.5))
        ax.text(cx + rec[0] - 0.1, cy + rec[1] + 0.35, "recon", fontsize=14, color=PRIMARY, fontweight="bold")
        ax.plot([cx + data[0], cx + rec[0]], [cy + data[1], cy + rec[1]], color=FAINT, lw=1.6, ls="--")
        # loading arrow
        style = "-|>" if sign > 0 else "-|>"
        ax.add_patch(FancyArrowPatch((cx, cy), (cx + v[0] * 2, cy + v[1] * 2), arrowstyle=style,
                     mutation_scale=22, color=PRIMARY, lw=3, linestyle="-" if sign > 0 else (0, (4, 2))))
        ax.text(6.4, 6.0, f"loading = {'+v' if sign>0 else '-v'}", ha="center", fontsize=17, color=PRIMARY, fontweight="bold")
        ax.text(6.4, 0.7, f"coordinate = {s*sign:+.2f}   |   recon distance = {np.linalg.norm(data-rec):.2f} (unchanged)",
                ha="center", fontsize=15, color=INK, fontweight="bold")
        save(fig, vid, state)
    reg(vid, "부호가 뒤집힌 같은 축", "pca-axis", [
        ("plus-v", "loading +v", "loading이 +v일 때 — 좌표 부호와 복원 거리"),
        ("minus-v", "loading -v", "loading을 -v로 뒤집어도 복원 거리는 동일한 상태")])

def pca_v5():
    vid = "pca-axis-v5"
    nodes = [("schema", "v3"), ("scaler", "a91c.."), ("PCA", "7f20.."), ("coords", "ok")]
    checks = {"pass": (None, None), "fail-order": (0, "col order"), "fail-comp": (2, "component hash")}
    for state, (bad, msg) in checks.items():
        fig, ax = blank_ax("PCA artifact contract: one mismatch closes the gate")
        x = 1.0
        for i, (nm, hh) in enumerate(nodes):
            ok = not (bad == i)
            face = GREEN_FILL if ok else RED_FILL
            edge = GREEN if ok else RED
            box(ax, x, 3.0, 2.2, 1.4, f"{nm}\n{hh}\n{'PASS' if ok else 'FAIL'}",
                face=face, edge=edge, tcol=(GREEN if ok else RED), fs=14)
            if i < 3:
                arrow(ax, x + 2.2, 3.7, x + 2.85, 3.7, color=(MUTED if bad is None or i < bad else FAINT), lw=2.6)
            x += 3.05
        gate = bad is None
        ax.text(6.4, 1.6, ("GATE OPEN — deploy" if gate else f"GATE CLOSED — {msg} mismatch"),
                ha="center", fontsize=19, color=(GREEN if gate else RED), fontweight="bold")
        save(fig, vid, state)
    reg(vid, "PCA artifact 계약", "pca-axis", [
        ("pass", "all PASS", "네 노드가 모두 일치해 gate가 열린 상태"),
        ("fail-order", "col order FAIL", "열 순서 hash가 달라 gate가 닫힌 상태"),
        ("fail-comp", "component FAIL", "component hash가 달라 gate가 닫힌 상태")])

# ============================================================ 13.2 explained-variance-reconstruction
def _digits_scaled():
    X, y = load_digits(return_X_y=True)
    return X / 16.0, y

def ev_v1():
    vid = "explained-variance-reconstruction-v1"
    X, _ = _digits_scaled()
    ratios = PCA(random_state=42).fit(X).explained_variance_ratio_
    cum = np.cumsum(ratios)
    for state, k in [("k5", 5), ("k10", 10), ("k20", 20), ("k40", 40)]:
        fig = chart_fig(); ax = fig.add_axes([0.09, 0.12, 0.86, 0.76])
        n = 45
        ax.bar(range(1, n + 1), ratios[:n], color=PRIMARY_FILL, edgecolor=PRIMARY, linewidth=0.8, label="per-component")
        ax.plot(range(1, n + 1), cum[:n], color=ORANGE, lw=2.6, marker="o", ms=3, label="cumulative")
        ax.axvline(k, color=INK, lw=2, ls="--")
        ax.text(k + 0.6, 0.9, f"k={k}\ncum={cum[k-1]:.3f}", fontsize=15, color=INK, fontweight="bold")
        ax.set_xlabel("component index", fontsize=13); ax.set_ylabel("variance ratio", fontsize=13)
        ax.set_title("Scree plot — per-component and cumulative variance", fontsize=17, color=INK, fontweight="bold")
        ax.set_ylim(0, 1.02); ax.legend(fontsize=12, loc="center right")
        ax.spines[["top", "right"]].set_visible(False)
        fig.savefig(Path(__file__).resolve().parent.parent / "frames" / vid / f"{state}.webp", dpi=100, facecolor=CANVAS) if (Path(__file__).resolve().parent.parent / "frames" / vid).exists() else None
        (Path(__file__).resolve().parent.parent / "frames" / vid).mkdir(parents=True, exist_ok=True)
        fig.savefig(Path(__file__).resolve().parent.parent / "frames" / vid / f"{state}.webp", dpi=100, facecolor=CANVAS)
        plt.close(fig)
    reg(vid, "고유값 계단", "explained-variance-reconstruction", [
        ("k5", "k=5", "누적 지점 k=5에서의 scree plot"),
        ("k10", "k=10", "누적 지점 k=10"),
        ("k20", "k=20", "누적 지점 k=20 — 누적 분산 약 0.894"),
        ("k40", "k=40", "누적 지점 k=40 — 누적 분산 약 0.988")])

def ev_v2():
    vid = "explained-variance-reconstruction-v2"
    # 3D point, plane, projection — schematic 2D rendering
    pts = {"A": np.array([2.2, 3.4]), "B": np.array([4.1, 4.6]), "C": np.array([1.4, 2.1])}
    for state, key in [("pA", "A"), ("pB", "B"), ("pC", "C")]:
        fig, ax = blank_ax("PCA reconstruction: point -> plane -> approx point")
        # plane as a slanted band
        ax.plot([1.5, 10.5], [2.0, 4.4], color=PRIMARY, lw=3)
        ax.text(9.6, 4.7, "PCA plane", color=PRIMARY, fontsize=14, fontweight="bold")
        for k, p in pts.items():
            px, py = 2.0 + p[0], 1.2 + p[1]
            active = (k == key)
            ax.add_patch(Circle((px, py), 0.16, facecolor=(ORANGE if active else FAINT),
                         edgecolor=INK, lw=1.4, zorder=4))
            ax.text(px + 0.2, py + 0.24, k, fontsize=14, color=INK, fontweight="bold")
            if active:
                # foot on plane (project onto line)
                a = np.array([1.5, 2.0]); b = np.array([10.5, 4.4]); d = (b - a) / np.linalg.norm(b - a)
                foot = a + np.dot(np.array([px, py]) - a, d) * d
                ax.add_patch(Circle(foot, 0.16, facecolor=PRIMARY, edgecolor=INK, lw=1.4, zorder=4))
                ax.text(foot[0] + 0.15, foot[1] - 0.35, "R (recon)", fontsize=13, color=PRIMARY, fontweight="bold")
                ax.plot([px, foot[0]], [py, foot[1]], color=RED, lw=2.4, ls="--")
                resid = np.linalg.norm(np.array([px, py]) - foot)
                ax.text(6.4, 0.7, f"residual length = {resid:.2f}  (dropped direction = reconstruction error)",
                        ha="center", fontsize=15, color=RED, fontweight="bold")
        save(fig, vid, state)
    reg(vid, "점에서 평면으로, 다시 근사점으로", "explained-variance-reconstruction", [
        ("pA", "point A", "점 A의 평면 투영과 잔차"),
        ("pB", "point B", "점 B의 평면 투영과 잔차"),
        ("pC", "point C", "점 C의 평면 투영과 잔차")])

def ev_v3():
    vid = "explained-variance-reconstruction-v3"
    X, y = _digits_scaled()
    idx = np.where(y == 3)[0][0]
    sample = X[idx].reshape(8, 8)
    for state, k in [("k5", 5), ("k20", 20), ("k40", 40)]:
        pca = PCA(n_components=k, random_state=42).fit(X)
        rec = pca.inverse_transform(pca.transform(X[idx:idx + 1]))[0].reshape(8, 8)
        resid = np.abs(sample - rec)
        fig = chart_fig()
        for col, (mat, ttl, cmap) in enumerate([(sample, "input", "Blues"), (rec, f"recon k={k}", "Blues"), (resid, "abs residual", "Oranges")]):
            ax = fig.add_axes([0.04 + col * 0.32, 0.14, 0.28, 0.66])
            ax.imshow(mat, cmap=cmap, vmin=0, vmax=1)
            for i in range(8):
                for j in range(8):
                    ax.text(j, i, f"{mat[i, j]*16:.0f}", ha="center", va="center", fontsize=7,
                            color=INK)
            ax.set_title(ttl, fontsize=14, color=INK, fontweight="bold"); ax.axis("off")
        fig.text(0.5, 0.9, "8x8 block-count: input / reconstruction / residual", ha="center", fontsize=17, color=INK, fontweight="bold")
        (Path(__file__).resolve().parent.parent / "frames" / vid).mkdir(parents=True, exist_ok=True)
        fig.savefig(Path(__file__).resolve().parent.parent / "frames" / vid / f"{state}.webp", dpi=100, facecolor=CANVAS)
        plt.close(fig)
    reg(vid, "원본 표현과 복원 잔차 격자", "explained-variance-reconstruction", [
        ("k5", "k=5", "성분 5개 복원의 입력·복원·잔차 8x8 격자"),
        ("k20", "k=20", "성분 20개 복원"),
        ("k40", "k=40", "성분 40개 복원 — 잔차가 크게 줄어든 상태")])

def ev_v4():
    vid = "explained-variance-reconstruction-v4"
    X, _ = _digits_scaled()
    ks = [5, 10, 20, 40]; var = []; mse = []
    for k in ks:
        pca = PCA(n_components=k, random_state=42); Z = pca.fit_transform(X)
        var.append(pca.explained_variance_ratio_.sum())
        mse.append(np.mean((X - pca.inverse_transform(Z)) ** 2))
    lat = [1.0, 1.9, 3.6, 7.0]  # frozen synthetic latency units
    for state, focus in [("mse", "reconstruction MSE"), ("latency", "latency")]:
        fig = chart_fig(); ax = fig.add_axes([0.1, 0.13, 0.85, 0.74])
        ax.plot(ks, mse, color=PRIMARY, marker="o", lw=2.6, ms=8, label="reconstruction MSE")
        ax2 = ax.twinx()
        ax2.plot(ks, lat, color=ORANGE, marker="s", lw=2.6, ms=8, ls="--", label="latency (frozen)")
        ax.set_xlabel("number of components k", fontsize=13)
        ax.set_ylabel("reconstruction MSE", color=PRIMARY, fontsize=13)
        ax2.set_ylabel("latency (frozen units)", color=ORANGE, fontsize=13)
        hi = "MSE" if focus.startswith("recon") else "latency"
        ax.set_title(f"Pareto view — cost vs components  (focus: {focus})", fontsize=16, color=INK, fontweight="bold")
        for k, m, v in zip(ks, mse, var):
            ax.annotate(f"var={v:.3f}", (k, m), textcoords="offset points", xytext=(0, 12), fontsize=10, color=MUTED)
        ax.spines[["top"]].set_visible(False); ax2.spines[["top"]].set_visible(False)
        (Path(__file__).resolve().parent.parent / "frames" / vid).mkdir(parents=True, exist_ok=True)
        fig.savefig(Path(__file__).resolve().parent.parent / "frames" / vid / f"{state}.webp", dpi=100, facecolor=CANVAS)
        plt.close(fig)
    reg(vid, "성분 수 Pareto 전면", "explained-variance-reconstruction", [
        ("mse", "focus MSE", "차원 수 대비 복원 오차를 강조한 Pareto 화면"),
        ("latency", "focus latency", "차원 수 대비 지연을 강조한 상태 — 20→40의 작은 이득 대 비용 증가")])

def ev_v5():
    vid = "explained-variance-reconstruction-v5"
    X, _ = _digits_scaled()
    base = X[:300]
    pca = PCA(n_components=20, random_state=42).fit(base)
    for state, shift in [("shift0", 0.0), ("shift05", 0.05)]:
        cur = np.clip(base + shift, 0, 1)
        def mse_rows(B): return ((B - pca.inverse_transform(pca.transform(B))) ** 2).mean(1)
        b0 = mse_rows(base); b1 = mse_rows(cur)
        fig = chart_fig(); ax = fig.add_axes([0.08, 0.13, 0.6, 0.74])
        bins = np.linspace(0, max(b0.max(), b1.max()), 30)
        ax.hist(b0, bins=bins, color=FAINT, edgecolor=MUTED, label="baseline", alpha=0.9)
        ax.hist(b1, bins=bins, histtype="step", color=ORANGE, lw=2.6, label=f"current (+{shift})")
        ax.set_xlabel("per-sample reconstruction MSE", fontsize=13); ax.set_ylabel("count", fontsize=13)
        ax.set_title(f"Reconstruction-error monitor (shift={shift})", fontsize=16, color=INK, fontweight="bold")
        ax.legend(fontsize=12); ax.spines[["top", "right"]].set_visible(False)
        # top residual feature list panel
        resid_feat = ((base - pca.inverse_transform(pca.transform(base))) ** 2).mean(0)
        resid_feat_c = ((cur - pca.inverse_transform(pca.transform(cur))) ** 2).mean(0)
        top = np.argsort(resid_feat_c - resid_feat)[::-1][:5]
        ax2 = fig.add_axes([0.72, 0.13, 0.25, 0.74]); ax2.axis("off")
        ax2.text(0, 1.0, "top residual features", fontsize=13, color=INK, fontweight="bold", transform=ax2.transAxes)
        for i, f in enumerate(top):
            ax2.text(0, 0.9 - i * 0.12, f"feat[{f:02d}]  d={resid_feat_c[f]-resid_feat[f]:+.4f}",
                     fontsize=12, color=PRIMARY, transform=ax2.transAxes, family="monospace")
        (Path(__file__).resolve().parent.parent / "frames" / vid).mkdir(parents=True, exist_ok=True)
        fig.savefig(Path(__file__).resolve().parent.parent / "frames" / vid / f"{state}.webp", dpi=100, facecolor=CANVAS)
        plt.close(fig)
    reg(vid, "복원 오차 모니터", "explained-variance-reconstruction", [
        ("shift0", "shift=0", "기준과 현재 batch의 복원 오차 분포가 겹친 상태"),
        ("shift05", "shift=0.05", "현재 batch가 +0.05 이동해 오차 분포가 오른쪽으로 밀린 상태")])

# ============================================================ 13.3 tsne-neighbor-map
def ts_v1():
    vid = "tsne-neighbor-map-v1"
    rng = np.random.default_rng(3)
    q = np.array([6.4, 3.4])
    nb = q + np.array([[1.0, 0.4], [-1.6, 0.8], [0.6, -1.8], [2.6, 1.6], [-2.4, -1.5]])
    dist = np.linalg.norm(nb - q, axis=1)
    prob = np.exp(-dist ** 2 / 2); prob /= prob.sum()
    for state, sel in [("near", 0), ("far", 4)]:
        fig, ax = blank_ax("From distance to neighbor probability")
        ax.add_patch(Circle(q, 0.2, facecolor=ORANGE, edgecolor=INK, lw=1.6, zorder=5))
        ax.text(q[0], q[1] + 0.4, "q", fontsize=15, color=ORANGE, fontweight="bold", ha="center")
        for i, (p, d, pr) in enumerate(zip(nb, dist, prob)):
            hl = (i == sel)
            ax.plot([q[0], p[0]], [q[1], p[1]], color=(PRIMARY if hl else FAINT),
                    lw=(1 + pr * 22) if hl else (1 + pr * 10), zorder=2)
            ax.add_patch(Circle(p, 0.16, facecolor=(PRIMARY if hl else MUTED), edgecolor=INK, lw=1.2, zorder=5))
            ax.text(p[0] + 0.2, p[1] + 0.2, f"n{i}", fontsize=12, color=INK, fontweight="bold")
            if hl:
                ax.text(6.4, 0.7, f"neighbor n{i}: dist={d:.2f}  ->  prob={pr:.3f}",
                        ha="center", fontsize=16, color=PRIMARY, fontweight="bold")
        save(fig, vid, state)
    reg(vid, "거리에서 이웃 확률로", "tsne-neighbor-map", [
        ("near", "near neighbor", "가까운 이웃을 선택해 확률 연결선이 굵어진 상태"),
        ("far", "far neighbor", "먼 이웃을 선택해 확률 연결선이 얇은 상태")])

def ts_v2():
    vid = "tsne-neighbor-map-v2"
    # two panels, precomputed synthetic 2D layouts (deterministic) for perplexity 10 / 30
    rng = np.random.default_rng(11)
    base = np.repeat(np.arange(3), 12)
    def layout(spread):
        c = np.array([[0, 0], [6, 1], [3, 5]], float)
        return c[base] + rng.normal(0, spread, (36, 2))
    L10, L30 = layout(0.6), layout(1.3)
    for state, (Z, p) in [("perp10", (L10, 10)), ("perp30", (L30, 30))]:
        fig, ax = blank_ax(f"t-SNE map — perplexity = {p}")
        marks = ["o", "^", "s"]
        for cls in range(3):
            m = base == cls
            ax.scatter(2 + Z[m, 0] * 0.7, 1.5 + Z[m, 1] * 0.7, marker=marks[cls],
                       s=90, facecolor=PRIMARY_FILL, edgecolor=PRIMARY, linewidth=1.4, label=f"class {cls}")
        for i in range(0, 36, 6):
            ax.text(2 + Z[i, 0] * 0.7 + 0.1, 1.5 + Z[i, 1] * 0.7 + 0.1, str(i), fontsize=9, color=MUTED)
        ax.legend(fontsize=12, loc="upper right")
        save(fig, vid, state)
    reg(vid, "perplexity 작은값·큰값", "tsne-neighbor-map", [
        ("perp10", "perplexity 10", "작은 perplexity에서 국소 무리가 더 조밀한 상태"),
        ("perp30", "perplexity 30", "큰 perplexity에서 넓은 주변이 반영된 상태")])

def ts_v3():
    vid = "tsne-neighbor-map-v3"
    rng = np.random.default_rng(5)
    base = np.repeat(np.arange(3), 8)
    c = np.array([[0, 0], [5, 0], [2.5, 4]], float)
    def layout(rot):
        pts = c[base] + rng.normal(0, 0.5, (24, 2))
        th = np.radians(rot); R = np.array([[np.cos(th), -np.sin(th)], [np.sin(th), np.cos(th)]])
        return pts @ R.T
    for state, rot in [("seed1", 0), ("seed2", 120), ("seed3", 240)]:
        Z = layout(rot)
        fig, ax = blank_ax(f"seed small multiples — seed rotation {rot} deg")
        for cls in range(3):
            m = base == cls
            ax.scatter(6.4 + Z[m, 0] * 0.6, 3.4 + Z[m, 1] * 0.6, s=100,
                       facecolor=PRIMARY_FILL, edgecolor=PRIMARY, lw=1.4)
        # common neighbor edges (within-cluster) shown thick
        for i in range(24):
            for j in range(i + 1, 24):
                if base[i] == base[j] and np.linalg.norm(Z[i] - Z[j]) < 1.2:
                    ax.plot([6.4 + Z[i, 0] * 0.6, 6.4 + Z[j, 0] * 0.6],
                            [3.4 + Z[i, 1] * 0.6, 3.4 + Z[j, 1] * 0.6], color=ORANGE, lw=1.6, zorder=1)
        ax.text(6.4, 0.7, "island positions rotate, but common local edges (orange) repeat",
                ha="center", fontsize=14, color=ORANGE, fontweight="bold")
        save(fig, vid, state)
    reg(vid, "seed별 small multiples", "tsne-neighbor-map", [
        ("seed1", "seed 1", "seed 1 배치와 공통 이웃 edge"),
        ("seed2", "seed 2", "seed 2 — 회전됐지만 반복되는 국소 연결"),
        ("seed3", "seed 3", "seed 3 — 반복되는 국소 구조 확인")])

def ts_v4():
    vid = "tsne-neighbor-map-v4"
    orig = [12, 7, 41, 33, 5]
    proj = {"match": [12, 7, 41, 88, 5], "mismatch": [12, 90, 91, 33, 5]}
    for state in ["match", "mismatch"]:
        fig, ax = blank_ax("Original-space vs projected kNN (k=5)  for query 12")
        pj = proj[state]
        ax.text(2.2, 5.2, "original kNN", fontsize=15, color=PRIMARY, fontweight="bold")
        ax.text(2.2, 3.0, "projected kNN", fontsize=15, color=ORANGE, fontweight="bold")
        for i, (o, p) in enumerate(zip(orig, pj)):
            box(ax, 4.4 + i * 1.5, 4.6, 1.2, 0.9, str(o), face=PRIMARY_FILL, edge=PRIMARY, tcol=PRIMARY, fs=16)
            common = o in orig and p in orig
            sym = "=" if p == o else ("+" if p not in orig else "±")
            col = GREEN if p == o else ORANGE
            box(ax, 4.4 + i * 1.5, 2.4, 1.2, 0.9, f"{p}\n{sym}", face=ORANGE_FILL if p != o else GREEN_FILL,
                edge=col, tcol=col, fs=15)
        miss = [o for o in orig if o not in pj]
        ax.text(6.4, 1.1, f"= common,  + new false neighbor,  missed: {miss if miss else 'none'}",
                ha="center", fontsize=14, color=INK, fontweight="bold")
        save(fig, vid, state)
    reg(vid, "원공간 이웃과 투영 이웃 대조", "tsne-neighbor-map", [
        ("match", "high overlap", "원공간과 투영 이웃이 대부분 겹치는 상태"),
        ("mismatch", "false neighbors", "투영에서 거짓 이웃이 새로 들어온 상태")])

def ts_v5():
    vid = "tsne-neighbor-map-v5"
    fields = [("data hash", "9f2a1c"), ("scale", "0..1"), ("perplexity", "30"),
              ("seed", "42"), ("max_iter", "500"), ("coords file", "coords.npy"), ("trust@5", "0.994")]
    changed = {"base": None, "perp-changed": 2, "seed-changed": 3}
    for state, ci in changed.items():
        fig, ax = blank_ax("t-SNE exploration artifact card")
        for i, (k, v) in enumerate(fields):
            row_y = 5.6 - i * 0.66
            hot = (ci == i)
            if state == "perp-changed" and i == 2: v = "20"
            if state == "seed-changed" and i == 3: v = "7"
            box(ax, 3.0, row_y, 3.0, 0.55, k, face=CANVAS, edge=(RED if hot else FAINT),
                tcol=(RED if hot else MUTED), fs=13)
            box(ax, 6.1, row_y, 3.6, 0.55, v + ("  CHANGE" if hot else ""),
                face=(RED_FILL if hot else CANVAS), edge=(RED if hot else INK),
                tcol=(RED if hot else INK), fs=13)
        ah = "a1b2c3" if state == "base" else ("d4e5f6" if state == "perp-changed" else "77aa99")
        ax.text(6.4, 0.55, f"artifact hash = {ah}", ha="center", fontsize=16, color=PRIMARY, fontweight="bold")
        save(fig, vid, state)
    reg(vid, "탐색 artifact 카드", "tsne-neighbor-map", [
        ("base", "base config", "재현에 필요한 설정 전체를 담은 기준 카드"),
        ("perp-changed", "perplexity changed", "perplexity를 바꿔 artifact hash가 달라진 상태"),
        ("seed-changed", "seed changed", "seed를 바꿔 artifact hash가 달라진 상태")])

for f in [pca_v1, pca_v2, pca_v3, pca_v4, pca_v5,
          ev_v1, ev_v2, ev_v3, ev_v4, ev_v5,
          ts_v1, ts_v2, ts_v3, ts_v4, ts_v5]:
    f(); print("rendered", f.__name__)

# write partial index (part A). Part B appended by render_all_b.py
idx_path = Path(__file__).resolve().parent.parent / "index.json"
doc = {"schema_version": "viz.v1", "items": ITEMS}
idx_path.write_text(json.dumps(doc, ensure_ascii=False, indent=2), encoding="utf-8")
print("wrote index part A items:", len(ITEMS))
