#!/usr/bin/env python3
"""regularization-variance-states — 정칙화 유무에 따른 fit variance 2상태 프레임 (content-schema §6.1).

상태:
  no-reg   : weight decay 없음 — 같은 추세에서 노이즈만 바꿔 뽑은 여러 표본에 9차 다항식을
             적합하면, fit마다 크게 요동친다(high variance). §2의 '복잡한 모델' 상태와 같은 그림.
  with-reg : weight decay 있음 — 같은 복잡도(9차)의 모델인데도 fit들이 훨씬 일관되게 겹친다
             (variance 감소). regularization = variance를 줄이는 장치.

여러 개의 반투명 파란 곡선(각각 하나의 표본에 대한 fit)을 겹쳐 그려 '요동 정도'를 시각화한다.
실제 계산 기반(고정 시드) — 가짜 데이터 아님. 개념 flow의 code 블록과 동일한 실험 설정.

렌더 도구: matplotlib (기하 Scene이 아닌 단순 플롯 — math-track.md §5 renderer 허용).
실행: python3 regularization-variance-states.py  → ../frames/regularization-variance-states/{state}.webp
한글 텍스트 없음(렌더 폰트 안정성 — 캡션/해설은 flow의 body_md가 담당).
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

OUT = Path(__file__).resolve().parent.parent / "frames" / "regularization-variance-states"

# --- flow의 code 블록과 동일한 실험 설정 (고정 시드) ---
SEED = 7
N, DEG, M, LAM = 12, 9, 40, 1.0

STATES = {
    "no-reg": {"lam": 0.0, "note": "no weight decay", "sub": r"high variance"},
    "with-reg": {"lam": LAM, "note": r"with weight decay ($\lambda=1.0$)", "sub": r"variance reduced"},
}


def make_datasets():
    rng = np.random.default_rng(SEED)
    x = np.linspace(-1.0, 1.0, N)
    true_trend = np.sin(1.5 * x)
    # code 블록과 동일하게, 두 상태가 똑같은 표본 40벌을 공유하도록 미리 생성
    datasets = [true_trend + rng.normal(0, 0.18, N) for _ in range(M)]
    return x, true_trend, datasets


def render(state: str, lam: float, note: str, sub: str, x, true_trend, datasets) -> None:
    X = np.vander(x, DEG + 1, increasing=True)
    xt = np.linspace(-1.0, 1.0, 200)
    Xt = np.vander(xt, DEG + 1, increasing=True)
    A = X.T @ X + lam * np.eye(DEG + 1)

    preds = np.array([Xt @ np.linalg.solve(A, X.T @ y) for y in datasets])
    var = preds.var(axis=0).mean()

    fig, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    fig.patch.set_facecolor(CANVAS)
    ax.set_facecolor(CANVAS)

    # 반투명 파란 fit 곡선 40개 겹치기 — 겹침의 두께가 곧 variance
    for p in preds:
        ax.plot(xt, p, color=PRIMARY, linewidth=1.3, alpha=0.16, zorder=2)
    # 감춰진 실제 추세(정답) — 잉크색 기준선
    ax.plot(xt, np.sin(1.5 * xt), color=INK, linewidth=2.4, zorder=3)
    # 표본 점 하나(대표) — 회색 동그라미로 데이터 위치 감 잡기
    ax.scatter(x, datasets[0], s=42, facecolor="white", edgecolor=MUTED,
               linewidth=1.4, zorder=4)

    ax.text(0.03, 0.95, note, transform=ax.transAxes, fontsize=21,
            color=PRIMARY, fontweight="bold", va="top")
    ax.text(0.03, 0.88, sub, transform=ax.transAxes, fontsize=14, color=MUTED, va="top")
    ax.text(0.03, 0.06, f"fit variance = {var:.3f}", transform=ax.transAxes,
            fontsize=15, color=INK, va="bottom")

    ax.set_xlim(-1.05, 1.05)
    ax.set_ylim(-2.2, 2.2)  # 두 상태 동일 축 — 요동 크기를 눈으로 직접 비교
    ax.set_xlabel("x", fontsize=13, color=INK)
    ax.set_ylabel("model output", fontsize=13, color=INK)
    for spine in ["top", "right"]:
        ax.spines[spine].set_visible(False)
    for spine in ["left", "bottom"]:
        ax.spines[spine].set_color(MUTED)
    ax.tick_params(colors=MUTED, labelsize=10)

    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / f"{state}.webp", format="webp", bbox_inches="tight",
                facecolor=CANVAS, dpi=100)
    plt.close(fig)
    print(f"rendered {state}.webp (lam={lam}, fit variance={var:.3f})")


if __name__ == "__main__":
    x, true_trend, datasets = make_datasets()
    for name, cfg in STATES.items():
        render(name, cfg["lam"], cfg["note"], cfg["sub"], x, true_trend, datasets)
