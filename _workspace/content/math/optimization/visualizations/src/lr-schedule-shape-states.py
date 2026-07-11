#!/usr/bin/env python3
"""lr-schedule-shape-states — 학습률 곡선 모양 2상태 프레임 렌더 (content-schema §6.1).

상태:
  constant      — 일정한 보폭. 골짜기 근처에서 좌우로 계속 넘나들며 정착 못함.
  warmup-cosine — warmup으로 서서히 올렸다가 cosine으로 부드럽게 줄여 정확히 안착.

각 상태는 두 패널로 그린다:
  왼쪽 = 실제 lr(t) 곡선(스텝별 학습률).
  오른쪽 = 그 lr(t)로 계산한 실제 경사하강 경로(L(w)=w^2, gradient=2w).
둘 다 가짜 데이터가 아니라 아래 함수로 실제 계산한 값이다.

렌더 도구: matplotlib (단순 플롯 — math-track.md §5 renderer 허용).
실행: python3 lr-schedule-shape-states.py  → ../frames/lr-schedule-shape-states/{state}.webp
한글 금지(렌더 이미지에는 한글 폰트 미보장) — 모든 라벨은 영문/수식.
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

OUT = Path(__file__).resolve().parent.parent / "frames" / "lr-schedule-shape-states"

# 스케줄 설정 — flow의 code 블록과 동일한 값(warmup=5, total=30, peak=0.48)
WARMUP = 5
TOTAL = 30
PEAK = 0.48
W0 = 4.5  # 경사하강 시작 위치


def warmup_cosine_lr(step: int) -> float:
    """warmup(선형 상승) 후 cosine decay(부드러운 하강) 학습률."""
    if step < WARMUP:
        return PEAK * (step + 1) / WARMUP
    progress = (step - WARMUP) / (TOTAL - WARMUP)
    return 0.5 * PEAK * (1.0 + np.cos(np.pi * progress))


def gd_path(lrs: np.ndarray) -> np.ndarray:
    """스텝별 학습률 배열 lrs로 L(w)=w^2 위 실제 경사하강 경로 계산."""
    w = W0
    path = [w]
    for lr in lrs:
        w = w - lr * 2.0 * w  # dL/dw = 2w
        path.append(w)
    return np.array(path)


def lr_schedule(state: str) -> np.ndarray:
    if state == "constant":
        return np.full(TOTAL, 0.98)  # 일정한 큰 보폭 — 오실레이션 영역(1-2*0.98=-0.96)
    return np.array([warmup_cosine_lr(t) for t in range(TOTAL)])


def render(state: str, note: str) -> None:
    lrs = lr_schedule(state)
    path = gd_path(lrs)
    steps = np.arange(TOTAL)

    fig, (axL, axR) = plt.subplots(1, 2, figsize=(12.8, 7.2), dpi=100)
    fig.patch.set_facecolor(CANVAS)

    # ---- 왼쪽 패널: lr(t) 곡선 ----
    axL.set_facecolor(CANVAS)
    axL.plot(steps, lrs, color=PRIMARY, linewidth=2.6, marker="o", markersize=5, zorder=3)
    axL.axhline(0.0, color=MUTED, linewidth=0.8, zorder=1)
    if state == "warmup-cosine":
        axL.axvline(WARMUP - 0.5, color=MUTED, linewidth=1.0, linestyle="--", zorder=2)
        axL.text(WARMUP - 0.5, PEAK * 1.02, "warmup end", color=MUTED, fontsize=11,
                 ha="center", va="bottom")
    axL.set_title("learning rate schedule", fontsize=15, color=INK, pad=10)
    axL.set_xlabel("step t", fontsize=12, color=INK)
    axL.set_ylabel(r"$\eta_t$  (learning rate)", fontsize=12, color=INK)
    axL.set_ylim(-0.05, 1.05)
    note_y = 0.52 if state == "constant" else 0.93  # constant lr 선이 상단을 차지 → 아래로
    axL.text(0.04, note_y, note, transform=axL.transAxes, fontsize=15,
             color=PRIMARY, fontweight="bold")

    # ---- 오른쪽 패널: 그 lr로 실제 경사하강 경로 ----
    axR.set_facecolor(CANVAS)
    lim = 5.2
    xs = np.linspace(-lim, lim, 400)
    axR.plot(xs, xs**2, color=INK, linewidth=2.2, zorder=1)
    axR.plot(path, path**2, color=PRIMARY, linewidth=1.4, alpha=0.55,
             marker="o", markersize=5, zorder=2)
    axR.plot(path[0], path[0] ** 2, marker="o", markersize=11, color=PRIMARY, zorder=4)
    for i in range(len(path) - 1):
        axR.annotate(
            "", xy=(path[i + 1], path[i + 1] ** 2), xytext=(path[i], path[i] ** 2),
            arrowprops=dict(arrowstyle="-|>", color=PRIMARY, lw=1.3, alpha=0.7),
            zorder=3,
        )
    # 마지막 도착점 강조
    axR.plot(path[-1], path[-1] ** 2, marker="*", markersize=18, color=PRIMARY, zorder=5)
    axR.text(path[-1], path[-1] ** 2 + lim**2 * 0.05,
             f"end  w={path[-1]:.2f}", color=PRIMARY, fontsize=12,
             ha="center", va="bottom", fontweight="bold")
    axR.set_title("resulting descent path   L(w) = w^2", fontsize=15, color=INK, pad=10)
    axR.set_xlabel("w", fontsize=12, color=INK)
    axR.set_ylabel("L(w)", fontsize=12, color=INK)
    axR.set_xlim(-lim, lim)
    axR.set_ylim(-lim**2 * 0.06, lim**2 * 1.05)

    for ax in (axL, axR):
        for spine in ["top", "right"]:
            ax.spines[spine].set_visible(False)
        for spine in ["left", "bottom"]:
            ax.spines[spine].set_color(MUTED)
        ax.tick_params(colors=MUTED, labelsize=10)

    fig.tight_layout(pad=2.0)
    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / f"{state}.webp", format="webp", bbox_inches="tight",
                facecolor=CANVAS, dpi=100)
    plt.close(fig)
    print(f"rendered {state}.webp  (final w={path[-1]:.4f}, min|w| reached={np.abs(path).min():.4f})")


if __name__ == "__main__":
    render("constant", note="constant lr = 0.98")
    render("warmup-cosine", note="warmup + cosine decay")
