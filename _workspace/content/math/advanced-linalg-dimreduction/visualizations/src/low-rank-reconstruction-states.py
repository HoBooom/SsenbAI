#!/usr/bin/env python3
"""low-rank-reconstruction-states — 저랭크 근사 3상태 프레임 렌더 (content-schema §6.1).

상태: original(원본, 전체 랭크) / rank-1(가장 큰 특이값 1개) / rank-3(상위 3개).
36x36 실제 행렬을 히트맵으로 그리고, SVD 상위 k개 조각만으로 복원한 근사를
같은 색 스케일에서 비교한다. 학습 포인트: 적은 정보(작은 k)로도 원본의 핵심 패턴이
재현된다 — rank-1은 거칠지만 큰 덩어리를 잡고, rank-3은 원본과 거의 구분되지 않는다.

렌더 도구: matplotlib (기하 Scene이 아닌 히트맵 — math-track.md §5 renderer 허용).
색: 단일 블루 순차 컬러맵('Blues', 화이트→#0066cc 계열)로 팔레트 정합.
텍스트: 렌더 이미지에는 토큰/한글 주입 불가 → 영문 주석만(한글 금지).
실행: python3 low-rank-reconstruction-states.py
  → ../frames/low-rank-reconstruction-states/{state}.webp
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import LinearSegmentedColormap

# SsenbAI math viz 팔레트 (design.md / apple-design-system 정합 — math-track.md §5)
CANVAS = "#ffffff"
INK = "#1d1d1f"
PRIMARY = "#0066cc"
MUTED = "#86868b"

# 화이트 -> 단일 블루 순차 컬러맵(단일 블루 액센트 원칙)
BLUES = LinearSegmentedColormap.from_list("ssenb_blues", [CANVAS, "#cfe0f4", PRIMARY])

OUT = Path(__file__).resolve().parent.parent / "frames" / "low-rank-reconstruction-states"

N = 36


def build_matrix() -> np.ndarray:
    """구조 있는 36x36 행렬 — 두 개의 밝은 덩어리 + 완만한 그라데이션 + 미세 텍스처.

    큰 특이값 2~3개가 전체 패턴을, 미세 텍스처(고정 시드)가 참랭크를 36으로 채운다.
    """
    x = np.linspace(-3, 3, N)
    X, Y = np.meshgrid(x, x)
    img = (
        2.0 * np.exp(-((X + 1.1) ** 2 + (Y + 1.1) ** 2) / 1.6)   # 큰 덩어리
        + 1.4 * np.exp(-((X - 1.3) ** 2 + (Y - 1.0) ** 2) / 0.5)  # 작고 진한 덩어리
        + 0.35 * (X + 3) / 6                                      # 가로 그라데이션
        + 0.6 * np.exp(-((X - 1.4) ** 2 + (Y + 1.6) ** 2) / 0.35)  # 점 하나
    )
    rng = np.random.default_rng(0)
    img += 0.045 * rng.standard_normal((N, N))  # 미세 디테일(참랭크 채우기)
    return img


def render(state: str, A: np.ndarray, k: int | None, U, S, Vt, vmin: float, vmax: float) -> None:
    if k is None:  # 원본
        M = A
        title = "Original   36 x 36   (full rank 36)"
        sub = "stored: 36 x 36 = 1296 numbers"
    else:
        M = U[:, :k] @ np.diag(S[:k]) @ Vt[:k, :]
        relerr = np.linalg.norm(A - M) / np.linalg.norm(A)
        stored = k * (N + N)
        title = f"rank-{k} approximation"
        sub = f"stored: {k} x (36+36) = {stored} numbers    |    relative error {relerr*100:.0f}%"

    fig, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    fig.patch.set_facecolor(CANVAS)
    ax.set_facecolor(CANVAS)

    im = ax.imshow(M, cmap=BLUES, vmin=vmin, vmax=vmax, interpolation="nearest")
    ax.set_xticks([])
    ax.set_yticks([])
    for spine in ax.spines.values():
        spine.set_edgecolor(MUTED)
        spine.set_linewidth(0.8)

    ax.set_title(title, fontsize=22, color=INK, fontweight="bold", pad=16)
    ax.text(0.5, -0.06, sub, transform=ax.transAxes, fontsize=15, color=MUTED,
            ha="center", va="top")

    cbar = fig.colorbar(im, ax=ax, fraction=0.046, pad=0.03)
    cbar.outline.set_edgecolor(MUTED)
    cbar.ax.tick_params(colors=MUTED, labelsize=9)

    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / f"{state}.webp", format="webp", bbox_inches="tight",
                facecolor=CANVAS, dpi=100)
    plt.close(fig)
    print(f"rendered {state}.webp")


if __name__ == "__main__":
    A = build_matrix()
    U, S, Vt = np.linalg.svd(A, full_matrices=False)
    vmin, vmax = float(A.min()), float(A.max())
    render("original", A, None, U, S, Vt, vmin, vmax)
    render("rank-1", A, 1, U, S, Vt, vmin, vmax)
    render("rank-3", A, 3, U, S, Vt, vmin, vmax)
