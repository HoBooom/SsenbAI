#!/usr/bin/env python3
"""latent-to-data-mapping-states — latent 공간 → data 공간 매핑 2상태 프레임 렌더 (content-schema §6.1).

상태: latent(단순한 2D 정규분포 점 구름) / data(같은 점들이 결정론적 비선형 decode를 거쳐
초승달(crescent) 모양으로 변형된 모습). 학습 포인트 = "단순한 latent 분포에서 복잡한 데이터
분포로 변환하는 것이 생성"이라는 직관.

같은 점(고정 시드)이 두 상태에서 같은 색을 유지하므로, 버튼으로 상태를 오가면 어느 점이 어디로
갔는지 대응이 보인다. 색은 단일 블루 계열(연한 블루 → PRIMARY)로만 변주(단일 블루 팔레트 원칙).

렌더 도구: matplotlib (기하 Scene이 아닌 산점도 — math-track.md §5 renderer 허용). 한글 미사용.
실행: python3 latent-to-data-mapping-states.py  → ../frames/latent-to-data-mapping-states/{state}.webp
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

# 단일 블루 계열 시퀀셜 컬러맵 (연한 블루 → PRIMARY) — 점 대응 표시용, 단일 블루 원칙 유지
BLUE_SEQ = LinearSegmentedColormap.from_list("blue_seq", ["#bcd7f2", PRIMARY, "#0a3f7a"])

OUT = Path(__file__).resolve().parent.parent / "frames" / "latent-to-data-mapping-states"

# --- 고정 시드로 latent 점 구름 샘플 (단순한 2D 표준정규분포) ---
rng = np.random.default_rng(0)
Z = rng.normal(size=(400, 2))
z1, z2 = Z[:, 0], Z[:, 1]
COLOR = z1  # 점마다 색을 z1로 고정 → 두 상태에서 같은 점은 같은 색


def decode(z1: np.ndarray, z2: np.ndarray):
    """결정론적 비선형 decode: 단순한 정규분포 구름을 초승달 모양으로 휘게 만든다."""
    x1 = 1.5 * z1
    x2 = 0.6 * z2 + 0.8 * (z1**2 - 1.0)
    return x1, x2


def style_axes(ax, xlabel: str, ylabel: str, note: str, sub: str) -> None:
    ax.text(0.03, 0.95, note, transform=ax.transAxes, fontsize=20,
            color=PRIMARY, fontweight="bold", va="top")
    ax.text(0.03, 0.885, sub, transform=ax.transAxes, fontsize=13, color=MUTED, va="top")
    ax.set_xlabel(xlabel, fontsize=13, color=INK)
    ax.set_ylabel(ylabel, fontsize=13, color=INK)
    for spine in ["top", "right"]:
        ax.spines[spine].set_visible(False)
    for spine in ["left", "bottom"]:
        ax.spines[spine].set_color(MUTED)
    ax.tick_params(colors=MUTED, labelsize=10)
    ax.set_aspect("equal", adjustable="box")


def render(state: str) -> None:
    fig, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    fig.patch.set_facecolor(CANVAS)
    ax.set_facecolor(CANVAS)

    if state == "latent":
        ax.scatter(z1, z2, c=COLOR, cmap=BLUE_SEQ, s=34,
                   edgecolors="white", linewidths=0.4, zorder=3)
        style_axes(ax, "z1", "z2", "latent space",
                   "z ~ N(0, I)  ->  simple round cloud")
        ax.set_xlim(-4.2, 4.2)
        ax.set_ylim(-4.0, 4.0)
    else:  # data
        x1, x2 = decode(z1, z2)
        ax.scatter(x1, x2, c=COLOR, cmap=BLUE_SEQ, s=34,
                   edgecolors="white", linewidths=0.4, zorder=3)
        style_axes(ax, "x1", "x2", "data space",
                   "x = decode(z)  ->  crescent-shaped distribution")
        ax.set_xlim(-6.3, 6.3)
        ax.set_ylim(-3.0, 9.0)

    OUT.mkdir(parents=True, exist_ok=True)
    # 2026-07-18 재렌더: 다중 상태 고정 캔버스 1280x720 — bbox_inches="tight" 금지
    # (conversion-spec §6.1: 상태 간 픽셀 크기 흔들림 방지)
    fig.savefig(OUT / f"{state}.webp", format="webp", facecolor=CANVAS, dpi=100)
    plt.close(fig)
    print(f"rendered {state}.webp")


if __name__ == "__main__":
    for name in ["latent", "data"]:
        render(name)
