#!/usr/bin/env python3
"""overfitting-curves-states — 훈련/검증 손실 곡선 상태 프레임 렌더 (content-schema §6.1).

단일 그림에 train/val 두 손실 곡선을 그리고, 버튼으로 강조 영역을 전환한다.
상태: curves(두 곡선만) / sweet-spot(검증 최소점 강조) / overfit(과적합 영역 강조).

x = 모델 복잡도(다항식 차수), y = 손실(MSE). 실제 다항식 fit 계산 기반(고정 시드).
train 오차는 차수가 오를수록 단조 감소, val 오차는 U자형(어느 지점부터 다시 증가).

렌더 도구: matplotlib (기하 Scene이 아닌 단순 플롯 — math-track.md §5 renderer 허용).
실행: python3 overfitting-curves-states.py  → ../frames/overfitting-curves-states/{state}.webp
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

OUT = Path(__file__).resolve().parent.parent / "frames" / "overfitting-curves-states"

DEGREES = np.arange(1, 10)


def fit_curves():
    """실제 다항식 fit — 차수별 train/val MSE를 계산해 반환(고정 시드)."""
    rng = np.random.default_rng(4)
    # 참 함수: 완만한 곡선. 여기에 노이즈를 얹어 데이터를 만든다.
    true_fn = lambda x: np.sin(1.6 * x)
    x_train = np.sort(rng.uniform(-3.0, 3.0, size=18))
    x_val = np.sort(rng.uniform(-3.0, 3.0, size=18))
    y_train = true_fn(x_train) + rng.normal(0, 0.30, size=x_train.size)
    y_val = true_fn(x_val) + rng.normal(0, 0.30, size=x_val.size)

    train_mse, val_mse = [], []
    for d in DEGREES:
        coef = np.polyfit(x_train, y_train, d)
        p = np.poly1d(coef)
        train_mse.append(np.mean((p(x_train) - y_train) ** 2))
        val_mse.append(np.mean((p(x_val) - y_val) ** 2))
    return np.array(train_mse), np.array(val_mse)


TRAIN, VAL = fit_curves()
BEST = int(DEGREES[int(np.argmin(VAL))])  # 검증 손실이 최소가 되는 차수


def base_ax(title):
    fig, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    fig.patch.set_facecolor(CANVAS)
    ax.set_facecolor(CANVAS)

    ax.plot(DEGREES, TRAIN, color=MUTED, linewidth=2.6, marker="o",
            markersize=7, label="train", zorder=3)
    ax.plot(DEGREES, VAL, color=PRIMARY, linewidth=2.6, marker="o",
            markersize=7, label="val", zorder=3)

    ax.set_xlabel("model complexity (polynomial degree)", fontsize=14, color=INK)
    ax.set_ylabel("loss (MSE)", fontsize=14, color=INK)
    ax.set_xlim(0.5, 9.5)
    ax.set_ylim(-0.03, float(VAL.max()) * 1.12)
    ax.set_xticks(DEGREES)
    for spine in ["top", "right"]:
        ax.spines[spine].set_visible(False)
    for spine in ["left", "bottom"]:
        ax.spines[spine].set_color(MUTED)
    ax.tick_params(colors=MUTED, labelsize=11)
    leg = ax.legend(fontsize=15, loc="upper left", frameon=False,
                    bbox_to_anchor=(0.02, 0.98))
    for text in leg.get_texts():
        text.set_color(INK)
    ax.set_title(title, fontsize=19, color=INK, fontweight="bold", pad=16)
    return fig, ax


def render_curves():
    fig, ax = base_ax("train loss keeps dropping,  val loss is U-shaped")
    save(fig, "curves")


def render_sweet_spot():
    fig, ax = base_ax("appropriate complexity — both train and val are low")
    y_best = VAL[BEST - 1]
    ax.axvspan(0.5, BEST + 0.0, color=PRIMARY, alpha=0.06, zorder=0)
    ax.axvline(BEST, color=PRIMARY, linewidth=1.6, linestyle="--", alpha=0.7, zorder=2)
    ax.plot(BEST, y_best, marker="o", markersize=15, markerfacecolor="none",
            markeredgecolor=PRIMARY, markeredgewidth=2.6, zorder=5)
    ax.annotate(f"sweet spot\ndegree = {BEST}",
                xy=(BEST, y_best), xytext=(BEST + 1.6, y_best + 0.55),
                fontsize=16, color=PRIMARY, fontweight="bold",
                arrowprops=dict(arrowstyle="-|>", color=PRIMARY, lw=2.0))
    save(fig, "sweet-spot")


def render_overfit():
    fig, ax = base_ax("overfitting — train keeps dropping but val turns back up")
    ax.axvspan(BEST, 9.5, color=PRIMARY, alpha=0.06, zorder=0)
    # 훈련은 계속 내려가고 검증은 다시 올라가는 벌어짐(gap)을 화살표로.
    d_hi = 9
    y_tr, y_va = TRAIN[d_hi - 1], VAL[d_hi - 1]
    ax.annotate("", xy=(d_hi, y_va), xytext=(d_hi, y_tr),
                arrowprops=dict(arrowstyle="<->", color=INK, lw=1.8), zorder=6)
    ax.text(d_hi - 0.2, (y_tr + y_va) / 2, "gap\n(overfit)", ha="right",
            va="center", fontsize=15, color=INK, fontweight="bold")
    ax.annotate("val rises again",
                xy=(8.05, VAL[7]), xytext=(5.2, float(VAL.max()) * 0.72),
                fontsize=16, color=PRIMARY, fontweight="bold",
                arrowprops=dict(arrowstyle="-|>", color=PRIMARY, lw=2.0))
    save(fig, "overfit")


def save(fig, state):
    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / f"{state}.webp", format="webp", bbox_inches="tight",
                facecolor=CANVAS, dpi=100)
    plt.close(fig)
    print(f"rendered {state}.webp")


if __name__ == "__main__":
    print(f"train MSE by degree: {np.round(TRAIN, 4)}")
    print(f"val   MSE by degree: {np.round(VAL, 4)}")
    print(f"best (min val) degree = {BEST}")
    render_curves()
    render_sweet_spot()
    render_overfit()
