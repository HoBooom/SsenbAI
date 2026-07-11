#!/usr/bin/env python3
"""pca-principal-axes-states — PCA 주성분 축/투영 2상태 프레임 렌더 (content-schema §6.1).

상태: axes(원본 산점도 + PC1/PC2 주성분 축 화살표) / projected(데이터를 PC1 하나로 투영).
상관관계 있는 2D 인공 데이터(고정 시드)에 실제 PCA(공분산 고유분해)를 적용해 그린다.

렌더 도구: matplotlib (기하 Scene이 아닌 단순 산점도 플롯 — math-track.md §5 renderer 허용).
텍스트 라벨은 영문만 사용(렌더 이미지 한글 폰트 의존 회피).
실행: python3 pca-principal-axes-states.py  → ../frames/pca-principal-axes-states/{state}.webp
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

# SsenbAI math viz 팔레트 (design.md / apple-design-system 정합 — math-track.md §5)
CANVAS = "#ffffff"
INK = "#1d1d1f"
PRIMARY = "#0066cc"
MUTED = "#86868b"

OUT = Path(__file__).resolve().parent.parent / "frames" / "pca-principal-axes-states"


def make_data() -> np.ndarray:
    """상관관계 있는 2D 인공 데이터(고정 시드)."""
    rng = np.random.default_rng(1)
    n = 180
    mean = np.array([4.0, 3.0])
    u1 = np.array([1.0, 0.8])
    u1 = u1 / np.linalg.norm(u1)          # 주 퍼짐 방향
    u2 = np.array([-u1[1], u1[0]])        # 직교 방향
    t = rng.normal(0.0, 2.2, n)           # 주 방향 성분(크게 퍼짐)
    s = rng.normal(0.0, 0.55, n)          # 직교 방향 성분(작게 퍼짐)
    return mean + t[:, None] * u1 + s[:, None] * u2


def pca(X: np.ndarray):
    mean = X.mean(axis=0)
    Xc = X - mean
    cov = np.cov(Xc, rowvar=False)
    eigvals, eigvecs = np.linalg.eigh(cov)   # 오름차순
    order = np.argsort(eigvals)[::-1]
    eigvals = eigvals[order]
    eigvecs = eigvecs[:, order]
    # PC1 방향을 오른쪽(+x)을 향하도록 부호 통일(그림 일관성)
    if eigvecs[0, 0] < 0:
        eigvecs[:, 0] *= -1
    if eigvecs[0, 1] > 0:
        eigvecs[:, 1] *= -1
    return mean, eigvals, eigvecs


def base_ax():
    fig, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    fig.patch.set_facecolor(CANVAS)
    ax.set_facecolor(CANVAS)
    ax.set_aspect("equal", adjustable="box")
    ax.set_xlim(-3.5, 11.5)
    ax.set_ylim(-3.0, 9.5)
    ax.set_xlabel("feature 1", fontsize=13, color=INK)
    ax.set_ylabel("feature 2", fontsize=13, color=INK)
    for spine in ["top", "right"]:
        ax.spines[spine].set_visible(False)
    for spine in ["left", "bottom"]:
        ax.spines[spine].set_color(MUTED)
    ax.tick_params(colors=MUTED, labelsize=10)
    return fig, ax


def save(fig, state: str) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / f"{state}.webp", format="webp", bbox_inches="tight",
                facecolor=CANVAS, dpi=100)
    plt.close(fig)
    print(f"rendered {state}.webp")


def render_axes(X, mean, eigvals, eigvecs) -> None:
    fig, ax = base_ax()
    ax.scatter(X[:, 0], X[:, 1], s=26, color=PRIMARY, alpha=0.45,
               edgecolors="none", zorder=2)

    # 각 주성분 축을 sqrt(고유값)에 비례한 길이로 화살표 표시
    for i, (col, lw, alpha) in enumerate([(0, 3.0, 1.0), (1, 2.4, 0.9)]):
        d = eigvecs[:, col]
        length = 2.6 * np.sqrt(eigvals[col])
        tip = mean + d * length
        ax.annotate("", xy=tip, xytext=mean,
                    arrowprops=dict(arrowstyle="-|>", color=INK if i else PRIMARY,
                                    lw=lw, alpha=alpha), zorder=5)
        label = f"PC{col + 1}"
        off = d * (length + 0.6)
        ax.text(mean[0] + off[0], mean[1] + off[1], label, fontsize=17,
                color=PRIMARY if col == 0 else INK, fontweight="bold",
                ha="center", va="center", zorder=6)

    ax.scatter([mean[0]], [mean[1]], s=70, color=INK, zorder=6)
    ax.text(0.03, 0.94, "State 1  -  original data + principal axes",
            transform=ax.transAxes, fontsize=18, color=PRIMARY, fontweight="bold")
    ax.text(0.03, 0.88, "arrows point along the directions of largest spread",
            transform=ax.transAxes, fontsize=13, color=MUTED)
    save(fig, "axes")


def render_projected(X, mean, eigvals, eigvecs) -> None:
    fig, ax = base_ax()
    Xc = X - mean
    pc1 = eigvecs[:, 0]
    coords = Xc @ pc1                       # PC1 위의 1D 좌표
    proj = mean + np.outer(coords, pc1)     # 다시 2D 좌표로

    # PC1 직선
    ends = np.array([coords.min() - 0.8, coords.max() + 0.8])
    line = mean + np.outer(ends, pc1)
    ax.plot(line[:, 0], line[:, 1], color=MUTED, lw=1.6, alpha=0.9, zorder=1)

    # 원본 점(흐리게) + 투영 연결선 + 투영된 점(PC1 위)
    ax.scatter(X[:, 0], X[:, 1], s=22, color=MUTED, alpha=0.28,
               edgecolors="none", zorder=2)
    for p0, p1 in zip(X, proj):
        ax.plot([p0[0], p1[0]], [p0[1], p1[1]], color=PRIMARY, lw=0.7,
                alpha=0.25, zorder=2)
    ax.scatter(proj[:, 0], proj[:, 1], s=28, color=PRIMARY, alpha=0.85,
               edgecolors="none", zorder=4)

    evr = eigvals[0] / eigvals.sum()
    ax.text(0.03, 0.94, "State 2  -  projected onto PC1",
            transform=ax.transAxes, fontsize=18, color=PRIMARY, fontweight="bold")
    ax.text(0.03, 0.88,
            f"2D squeezed to 1D along PC1  -  keeps {evr * 100:.1f}% of the variance",
            transform=ax.transAxes, fontsize=13, color=MUTED)
    save(fig, "projected")


if __name__ == "__main__":
    X = make_data()
    mean, eigvals, eigvecs = pca(X)
    print("eigenvalues:", np.round(eigvals, 4))
    print("PC1:", np.round(eigvecs[:, 0], 4), "PC2:", np.round(eigvecs[:, 1], 4))
    print("explained variance ratio:", np.round(eigvals / eigvals.sum(), 4))
    render_axes(X, mean, eigvals, eigvecs)
    render_projected(X, mean, eigvals, eigvecs)
