#!/usr/bin/env python3
"""reshape-preserves-count — reshape 3상태 프레임 렌더 (content-schema §6.1).

핵심 학습 포인트: "모양은 바뀌어도 총 칸 수는 그대로."
같은 12개 숫자(0..11, row-major)를 세 가지 shape로 배치해 대응시킨다.

상태:
  grid2d — 2 x 6 격자 (원본 2D),  shape (2, 6)
  flat   — 1 x 12 일렬 (펼침),    shape (12,)
  grid3d — 3 x 4 격자 (재배열),    shape (3, 4)

세 상태 모두 numpy로 실제 arange(12)를 reshape 한 값·배치를 그린다(가짜 아님).
프레임 안에 한글을 넣지 않는다(폰트 이슈 — 숫자/ascii 라벨만; 한글 설명은 index.json alt).
렌더 도구: matplotlib (기하 Scene 아닌 셀 배치 — math-track.md §5 renderer 허용).
실행: python3 reshape-preserves-count.py  → ../frames/reshape-preserves-count/{state}.webp
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import FancyBboxPatch

# SsenbAI math viz 팔레트 (design.md / apple-design-system 정합 — math-track.md §5)
CANVAS = "#ffffff"
INK = "#1d1d1f"
PRIMARY = "#0066cc"
MUTED = "#86868b"

OUT = Path(__file__).resolve().parent.parent / "frames" / "reshape-preserves-count"

# 12개의 실제 값 (0..11), 어느 상태에서든 row-major 로 채운다 → "같은 12개 숫자"
VALUES = np.arange(12)

CELL = 1.0      # 셀 한 변
GAP = 0.14      # 셀 간격
CX, CY = 7.0, 3.0   # 축 중심(격자를 여기 중심으로 배치 — 1x12 도 안 잘리게 폭 확보)


def draw_grid(ax, rows: int, cols: int) -> None:
    """rows x cols 격자를 축 중앙에 그린다. 값은 row-major(VALUES 순서)."""
    grid = VALUES.reshape(rows, cols)
    step = CELL + GAP
    total_w = cols * step - GAP
    total_h = rows * step - GAP
    x0 = CX - total_w / 2
    y0 = CY + total_h / 2  # 위쪽부터 아래로(행 0 이 맨 위)
    for r in range(rows):
        for c in range(cols):
            v = int(grid[r, c])
            x = x0 + c * step
            y = y0 - (r + 1) * step + GAP
            ax.add_patch(
                FancyBboxPatch(
                    (x, y), CELL, CELL,
                    boxstyle="round,pad=0.0,rounding_size=0.14",
                    linewidth=0, facecolor=PRIMARY, zorder=2,
                )
            )
            ax.text(
                x + CELL / 2, y + CELL / 2, str(v),
                ha="center", va="center", fontsize=22, color=CANVAS,
                fontweight="bold", zorder=3,
            )


def base_ax():
    fig, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    fig.patch.set_facecolor(CANVAS)
    ax.set_facecolor(CANVAS)
    ax.set_xlim(0, 14.0)
    ax.set_ylim(0, 6.0)
    ax.set_aspect("equal")
    ax.axis("off")
    return fig, ax


def render(state: str, rows: int, cols: int, shape_label: str) -> None:
    fig, ax = base_ax()
    draw_grid(ax, rows, cols)
    # 상단: shape 라벨 (튜플 표기 그대로)
    ax.text(CX, 5.72, f"shape = {shape_label}", ha="center", va="center",
            fontsize=26, color=PRIMARY, fontweight="bold")
    # 하단: 총 칸 수 — 세 상태 모두 동일(12)
    ax.text(CX, 0.34, "total = 12  (same values, rearranged)", ha="center",
            va="center", fontsize=17, color=MUTED)
    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / f"{state}.webp", format="webp", bbox_inches="tight",
                facecolor=CANVAS, dpi=100)
    plt.close(fig)
    print(f"rendered {state}.webp  shape={shape_label}  n={rows * cols}")


if __name__ == "__main__":
    render("grid2d", 2, 6, "(2, 6)")
    render("flat", 1, 12, "(12,)")
    render("grid3d", 3, 4, "(3, 4)")
