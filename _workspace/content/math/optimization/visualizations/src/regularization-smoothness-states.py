#!/usr/bin/env python3
"""regularization-smoothness-states — weight decay 유무 2상태 프레임 렌더 (content-schema §6.1).

상태:
  no-decay   : weight decay 없이 고차 다항식을 fit — 모든 점을 지나가려다 삐죽삐죽(과적합)
  with-decay : weight decay(=L2 벌점, ridge)를 걸고 fit — 대체 추세만 따르는 매끄러운 곡선

노이즈 낀 데이터는 고정 시드로 재현 가능하게 생성하고, 실제 numpy 다항식 fit을 계산해 그린다.
weight decay 있음/없음은 손실에 lambda*||w||^2 항을 더하느냐(정규방정식 대각 보정)의 차이다.

렌더 도구: matplotlib (기하 Scene이 아닌 단순 플롯 — math-track.md §5 renderer 허용).
실행: python3 regularization-smoothness-states.py  → ../frames/regularization-smoothness-states/{state}.webp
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

OUT = Path(__file__).resolve().parent.parent / "frames" / "regularization-smoothness-states"

DEGREE = 9          # 9차 다항식 — 데이터 점 수(10)와 가까워 과적합이 극적으로 드러남
LAMBDA = 1.0        # weight decay 세기(손실에 더하는 lambda*||w||^2 의 lambda)


def make_data() -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """고정 시드로 노이즈 낀 관측 데이터 생성. 진짜 추세는 완만한 직선."""
    rng = np.random.default_rng(0)
    x = np.linspace(-1.0, 1.0, 10)
    y_true = 0.5 * x                       # 감춰진 실제 추세(완만)
    y = y_true + rng.normal(0.0, 0.22, size=x.shape)   # 관측 = 추세 + 노이즈
    return x, y, y_true


def fit_plain(x: np.ndarray, y: np.ndarray) -> np.ndarray:
    """weight decay 없음 — 보통 최소제곱(정규방정식)."""
    X = np.vander(x, DEGREE + 1, increasing=True)
    return np.linalg.solve(X.T @ X, X.T @ y)


def fit_ridge(x: np.ndarray, y: np.ndarray) -> np.ndarray:
    """weight decay 있음 — 손실에 lambda*||w||^2 를 더한 ridge(정규방정식 대각 보정)."""
    X = np.vander(x, DEGREE + 1, increasing=True)
    n = X.shape[1]
    return np.linalg.solve(X.T @ X + LAMBDA * np.eye(n), X.T @ y)


def curve(w: np.ndarray, xs: np.ndarray) -> np.ndarray:
    X = np.vander(xs, DEGREE + 1, increasing=True)
    return X @ w


STATES = {
    "no-decay": {
        "fit": fit_plain,
        "note": "no weight decay",
        "sub": r"loss $=$ prediction error",
    },
    "with-decay": {
        "fit": fit_ridge,
        "note": "with weight decay",
        "sub": r"loss $=$ prediction error $+\ \lambda\,\|w\|^2$",
    },
}


def render(state: str, cfg: dict, x, y) -> None:
    w = cfg["fit"](x, y)
    xs = np.linspace(-1.05, 1.05, 500)
    ys = curve(w, xs)

    fig, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    fig.patch.set_facecolor(CANVAS)
    ax.set_facecolor(CANVAS)

    # 관측 데이터 점(회색)
    ax.plot(x, y, linestyle="none", marker="o", markersize=11,
            markerfacecolor=CANVAS, markeredgecolor=INK, markeredgewidth=2.0, zorder=3)
    # fit 곡선(블루)
    ax.plot(xs, ys, color=PRIMARY, linewidth=3.0, zorder=2)

    ax.text(0.03, 0.94, cfg["note"], transform=ax.transAxes, fontsize=21,
            color=PRIMARY, fontweight="bold")
    ax.text(0.03, 0.86, cfg["sub"], transform=ax.transAxes, fontsize=15, color=MUTED)
    ax.text(0.03, 0.05, f"max |coef| = {np.abs(w).max():.1f}",
            transform=ax.transAxes, fontsize=14, color=MUTED)

    ax.set_xlim(-1.15, 1.15)
    ax.set_ylim(-1.4, 1.4)
    ax.set_xlabel("x  (input)", fontsize=13, color=INK)
    ax.set_ylabel("y  (output)", fontsize=13, color=INK)
    for spine in ["top", "right"]:
        ax.spines[spine].set_visible(False)
    for spine in ["left", "bottom"]:
        ax.spines[spine].set_color(MUTED)
    ax.tick_params(colors=MUTED, labelsize=10)

    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / f"{state}.webp", format="webp", bbox_inches="tight",
                facecolor=CANVAS, dpi=100)
    plt.close(fig)
    print(f"rendered {state}.webp  (max|coef|={np.abs(w).max():.1f})")


if __name__ == "__main__":
    x, y, _ = make_data()
    for name, cfg in STATES.items():
        render(name, cfg, x, y)
