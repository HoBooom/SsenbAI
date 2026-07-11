#!/usr/bin/env python3
"""sgd-noise-tradeoff-states — full-batch vs mini-batch(SGD) 상태 프레임 렌더 (content-schema §6.1).

같은 손실 지형 L(w)=w^2 위에서 두 걸음 방식을 비교한다:
  full-batch : 정확한 기울기로 매끈하게 몇 걸음(하지만 걸음마다 전체 데이터 채점).
  mini-batch : 무작위 배치로 어림한 기울기 → 비틀거리며 많은 걸음(하지만 걸음당 비용이 쌈).
학습 포인트 = "노이즈가 있어도 걸음당 비용이 훨씬 싸 총 계산은 SGD가 적다(= 총 시간이 빠르다)".

노이즈는 np.random.default_rng(SEED) 고정 시드로 생성 → 매 렌더 결정론적 재현.
렌더 도구: matplotlib (기하 Scene이 아닌 단순 손실-지형 플롯 — math-track.md §5 renderer 허용).
실행: python3 sgd-noise-tradeoff-states.py  → ../frames/sgd-noise-tradeoff-states/{state}.webp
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

OUT = Path(__file__).resolve().parent.parent / "frames" / "sgd-noise-tradeoff-states"

# --- 실험 설정(현실적 비용 서사) ---------------------------------------------
W0 = 4.5                 # 공통 시작 위치
DATASET = 1_000_000      # 전체 훈련 예시 수(실무 규모 감각)
BATCH = 128              # mini-batch 크기

FULL_LR = 0.3            # full-batch: 정확한 기울기라 큰 보폭도 안정
FULL_STEPS = 6

SGD_LR = 0.1             # mini-batch: 어림 기울기라 작은 보폭
SGD_STEPS = 40
SGD_SIGMA = 2.6          # 배치 어림에서 오는 기울기 노이즈 크기
SEED = 42                # 고정 시드 — 결정론적 노이즈


def full_batch_path() -> np.ndarray:
    """정확한 기울기 dL/dw = 2w 로 매끈하게 내려가는 경로."""
    w = W0
    path = [w]
    for _ in range(FULL_STEPS):
        w = w - FULL_LR * 2 * w
        path.append(w)
    return np.array(path)


def sgd_path() -> np.ndarray:
    """배치 어림 기울기(2w + 노이즈)로 비틀거리며 내려가는 경로(고정 시드)."""
    rng = np.random.default_rng(SEED)      # 전역 상태 오염 없음 — 지역 Generator
    w = W0
    path = [w]
    for _ in range(SGD_STEPS):
        grad_est = 2 * w + rng.normal(0.0, SGD_SIGMA)   # 배치가 어림한 기울기
        w = w - SGD_LR * grad_est
        path.append(w)
    return np.array(path)


def _base_ax():
    lim = 5.2
    xs = np.linspace(-lim, lim, 400)
    fig, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    fig.patch.set_facecolor(CANVAS)
    ax.set_facecolor(CANVAS)
    ax.plot(xs, xs**2, color=INK, linewidth=2.2, zorder=1)
    ax.set_xlim(-lim, lim)
    ax.set_ylim(-lim**2 * 0.06, lim**2 * 1.02)
    ax.set_xlabel("w  (parameter)", fontsize=13, color=INK)
    ax.set_ylabel("L(w)  (loss)", fontsize=13, color=INK)
    for spine in ["top", "right"]:
        ax.spines[spine].set_visible(False)
    for spine in ["left", "bottom"]:
        ax.spines[spine].set_color(MUTED)
    ax.tick_params(colors=MUTED, labelsize=10)
    ax.text(0.97, 0.90, r"$L(w) = w^2$", transform=ax.transAxes, fontsize=15,
            color=MUTED, ha="right")
    return fig, ax


def _draw_path(ax, path, *, alpha, lw, ms, arrows):
    ax.plot(path, path**2, color=PRIMARY, linewidth=lw, alpha=alpha,
            marker="o", markersize=ms, zorder=2)
    ax.plot(path[0], path[0] ** 2, marker="o", markersize=11, color=PRIMARY, zorder=4)
    if arrows:
        for i in range(len(path) - 1):
            ax.annotate(
                "", xy=(path[i + 1], path[i + 1] ** 2),
                xytext=(path[i], path[i] ** 2),
                arrowprops=dict(arrowstyle="-|>", color=PRIMARY, lw=1.6, alpha=0.85),
                zorder=3,
            )


def _cost_lines(kind: str):
    if kind == "full":
        steps, per = FULL_STEPS, DATASET
        head = "full-batch GD"
        detail = f"{steps} steps  x  {per:,} examples/step"
    else:
        steps, per = SGD_STEPS, BATCH
        head = f"mini-batch SGD  (batch = {BATCH})"
        detail = f"{steps} steps  x  {per} examples/step"
    total = steps * per
    return head, detail, f"= {total:,} gradient evals", total


def render_full():
    fig, ax = _base_ax()
    _draw_path(ax, full_batch_path(), alpha=0.9, lw=1.8, ms=8, arrows=True)
    head, detail, total, _ = _cost_lines("full")
    ax.text(0.03, 0.94, head, transform=ax.transAxes, fontsize=20,
            color=PRIMARY, fontweight="bold")
    ax.text(0.03, 0.88, detail, transform=ax.transAxes, fontsize=13, color=INK)
    ax.text(0.03, 0.83, total, transform=ax.transAxes, fontsize=14,
            color=INK, fontweight="bold")
    ax.text(0.03, 0.76, "smooth path, but every step reads the whole dataset",
            transform=ax.transAxes, fontsize=12, color=MUTED)
    _save("full-batch", fig)


def render_sgd():
    fig, ax = _base_ax()
    _draw_path(ax, sgd_path(), alpha=0.7, lw=1.2, ms=4, arrows=False)
    head, detail, total, _ = _cost_lines("sgd")
    ax.text(0.03, 0.94, head, transform=ax.transAxes, fontsize=20,
            color=PRIMARY, fontweight="bold")
    ax.text(0.03, 0.88, detail, transform=ax.transAxes, fontsize=13, color=INK)
    ax.text(0.03, 0.83, total, transform=ax.transAxes, fontsize=14,
            color=INK, fontweight="bold")
    ax.text(0.03, 0.76, "jittery path, but each step reads only a tiny batch",
            transform=ax.transAxes, fontsize=12, color=MUTED)
    _save("mini-batch", fig)


def render_compare():
    fig, ax = _base_ax()
    # full-batch: 옅게(참조), sgd: 진하게(주인공)
    fp = full_batch_path()
    ax.plot(fp, fp**2, color=MUTED, linewidth=1.6, alpha=0.9, marker="o",
            markersize=6, zorder=2)
    _draw_path(ax, sgd_path(), alpha=0.7, lw=1.2, ms=4, arrows=False)
    _, _, _, full_total = _cost_lines("full")
    _, _, _, sgd_total = _cost_lines("sgd")
    ratio = full_total / sgd_total
    ax.text(0.03, 0.94, "same valley, far less compute",
            transform=ax.transAxes, fontsize=20, color=PRIMARY, fontweight="bold")
    ax.text(0.03, 0.87, f"full-batch  =  {full_total:,} evals",
            transform=ax.transAxes, fontsize=13, color=MUTED)
    ax.text(0.03, 0.82, f"mini-batch  =  {sgd_total:,} evals",
            transform=ax.transAxes, fontsize=13, color=INK, fontweight="bold")
    ax.text(0.03, 0.75, f"SGD reaches the bottom with about {ratio:,.0f}x less compute",
            transform=ax.transAxes, fontsize=12.5, color=INK)
    ax.text(0.03, 0.70, "-> fewer total operations = faster in wall-clock time",
            transform=ax.transAxes, fontsize=12, color=MUTED)
    _save("compare", fig)


def _save(state: str, fig):
    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / f"{state}.webp", format="webp", bbox_inches="tight",
                facecolor=CANVAS, dpi=100)
    plt.close(fig)
    print(f"rendered {state}.webp")


if __name__ == "__main__":
    render_full()
    render_sgd()
    render_compare()
    # 참고용 수치 출력(재현 검증)
    fp = full_batch_path()
    sp = sgd_path()
    print(f"full-batch end w = {fp[-1]:.4f}")
    print(f"sgd end w = {sp[-1]:.4f}, min|w| = {np.abs(sp).min():.4f}, max|w| = {np.abs(sp).max():.4f}")
