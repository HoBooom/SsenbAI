#!/usr/bin/env python3
"""residual-stability-states — residual 유무에 따른 활성화 안정성 2상태 프레임 렌더.

상태:
  without-residual : residual 없이 선형층을 깊게 쌓으면 활성화 norm이
                     층마다 불안정하게 폭발/소실한다(경로가 제각기 흩어짐).
  with-residual    : residual + layer norm 을 넣으면 층을 아무리 쌓아도
                     활성화 norm이 좁은 띠 안에서 안정적으로 유지된다.

x축 = 층 번호, y축 = 활성화 norm(로그 스케일 — 폭발/소실 폭이 크므로).
실제 계산 기반(고정 시드 랜덤 선형층 스택 시뮬레이션 — 가짜 데이터 아님).

렌더 도구: matplotlib (단순 플롯 — math-track.md §5 renderer 허용).
실행: python3 residual-stability-states.py
       → ../frames/residual-stability-states/{state}.webp
한글 텍스트 없음(렌더 이미지에는 영문 라벨만).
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

OUT = Path(__file__).resolve().parent.parent / "frames" / "residual-stability-states"

D = 16          # 활성화 벡터 차원(hidden size)
N_LAYERS = 40   # 쌓는 층 수
N_PATHS = 5     # 서로 다른 초기값/가중치 시드로 여러 경로를 겹쳐 흩어짐을 보인다
SEED = 7


def layer_norm(x: np.ndarray) -> np.ndarray:
    return (x - x.mean()) / (x.std() + 1e-8)


def run_paths(residual: bool) -> np.ndarray:
    """각 경로의 층별 활성화 norm 궤적을 계산한다. shape=(N_PATHS, N_LAYERS+1)."""
    rng = np.random.default_rng(SEED)
    # gain*sqrt(D)≈1 근처에서 로그-norm이 랜덤워크처럼 크게 흩어진다(폭발·소실 공존).
    sigma = 1.06 / np.sqrt(D)
    norms = np.zeros((N_PATHS, N_LAYERS + 1))
    for p in range(N_PATHS):
        h = rng.standard_normal(D)
        h = h / np.linalg.norm(h) * np.sqrt(D)  # 모든 경로 같은 출발 norm(=sqrt(D))
        norms[p, 0] = np.linalg.norm(h)
        for L in range(1, N_LAYERS + 1):
            W = rng.standard_normal((D, D)) * sigma
            f = W @ h  # 하위층(선형 변환)
            if residual:
                h = layer_norm(h + f)  # residual + layer norm
            else:
                h = f                  # residual 없음 — 변환 결과가 곧 다음 입력
            norms[p, L] = np.linalg.norm(h)
    return norms


def render(state: str, residual: bool, title: str) -> None:
    norms = run_paths(residual)
    xs = np.arange(N_LAYERS + 1)

    fig, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    fig.patch.set_facecolor(CANVAS)
    ax.set_facecolor(CANVAS)

    # 출발 norm 기준선
    ax.axhline(np.sqrt(D), color=MUTED, linewidth=1.0, linestyle="--", zorder=1)
    ax.text(N_LAYERS * 0.80, np.sqrt(D) * 0.45, "start norm",
            color=MUTED, fontsize=11)

    for p in range(N_PATHS):
        ax.plot(xs, norms[p], color=PRIMARY, linewidth=2.0,
                alpha=0.55, marker="o", markersize=4, zorder=2)

    ax.text(0.03, 0.95, title, transform=ax.transAxes, fontsize=21,
            color=PRIMARY, fontweight="bold", va="top")
    ax.text(0.03, 0.88, f"{N_PATHS} paths, {N_LAYERS} layers, hidden dim = {D}",
            transform=ax.transAxes, fontsize=13, color=MUTED, va="top")

    ax.set_yscale("log")
    ax.set_ylim(1e-2, 1e4)   # 두 상태 공통 축 — 버튼 전환 시 대비가 드러난다
    ax.set_xlim(0, N_LAYERS)
    ax.set_xlabel("layer index", fontsize=14, color=INK)
    ax.set_ylabel("activation norm  (log scale)", fontsize=14, color=INK)
    for spine in ["top", "right"]:
        ax.spines[spine].set_visible(False)
    for spine in ["left", "bottom"]:
        ax.spines[spine].set_color(MUTED)
    ax.tick_params(colors=MUTED, labelsize=11)
    ax.grid(True, which="both", axis="y", color=MUTED, alpha=0.15, linewidth=0.6)

    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / f"{state}.webp", format="webp", bbox_inches="tight",
                facecolor=CANVAS, dpi=100)
    plt.close(fig)
    final = norms[:, -1]
    print(f"rendered {state}.webp  final norms = "
          f"[{', '.join(f'{v:.3g}' for v in final)}]")


if __name__ == "__main__":
    render("without-residual", residual=False, title="without residual")
    render("with-residual", residual=True, title="with residual + layer norm")
