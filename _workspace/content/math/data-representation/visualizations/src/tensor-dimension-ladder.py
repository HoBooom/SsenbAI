#!/usr/bin/env python3
"""tensor-dimension-ladder — 차원 사다리 4상태 프레임 렌더 (content-schema §6.1).

같은 성적 데이터가 차원(축)을 한 단계씩 쌓아 올리는 과정을 상태로 보여준다.
  scalar(0D): 점수 하나 85
  vector(1D): 한 학생의 세 과목 [85, 92, 78]
  matrix(2D): 학생 4명 × 3과목 성적표
  tensor(3D): 시험 2회 × (학생 4명 × 3과목)

핵심 학습 포인트 = "같은 데이터가 차원이 쌓이는 방식" — 85가 한 행이 되고,
그 행이 표가 되고, 그 표가 층층이 쌓여 텐서가 된다. 그래서 상태를 관통하는
데이터(첫 행 [85, 92, 78])를 파랑으로 강조해 정체성을 유지한다.
프레임 안 텍스트는 숫자·영문·기호만(한글 금지 — 라벨/해설은 index.json·flow).

렌더 도구: matplotlib (기하 Scene이 아닌 셀 배치도 — math-track.md §5 renderer 허용).
실행: python3 tensor-dimension-ladder.py  → ../frames/tensor-dimension-ladder/{state}.webp
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

# SsenbAI math viz 팔레트 (design.md / apple-design-system 정합 — math-track.md §5)
CANVAS = "#ffffff"
INK = "#1d1d1f"
PRIMARY = "#0066cc"
MUTED = "#86868b"
PRIMARY_FILL = "#e6f0fb"  # PRIMARY의 옅은 채움(강조 셀 배경) — 단일 블루 계열

OUT = Path(__file__).resolve().parent.parent / "frames" / "tensor-dimension-ladder"

# 상태를 관통하는 데이터 — 첫 행이 벡터, 표가 행렬, 표 2장이 텐서
ROW0 = [85, 92, 78]
MATRIX = [
    [85, 92, 78],
    [90, 88, 95],
    [70, 75, 80],
    [60, 100, 85],
]

CW, CH = 1.0, 0.72  # 셀 가로/세로


def draw_grid(ax, data, x0, y0, *, highlight_rows=(), alpha=1.0,
              face=CANVAS, edge=INK, text=INK, hl_face=PRIMARY_FILL,
              hl_edge=PRIMARY, hl_text=PRIMARY, numbers=True, zbase=2):
    """왼쪽 위 (x0, y0)에서 아래로 행을 쌓아 그리드를 그린다."""
    for r, rowvals in enumerate(data):
        for c, val in enumerate(rowvals):
            hl = r in highlight_rows
            cx = x0 + c * CW
            cy = y0 - r * CH
            ax.add_patch(Rectangle(
                (cx, cy - CH), CW, CH,
                facecolor=hl_face if hl else face,
                edgecolor=hl_edge if hl else edge,
                linewidth=2.0 if hl else 1.6, alpha=alpha, zorder=zbase))
            if numbers:
                ax.text(cx + CW / 2, cy - CH / 2, str(val),
                        ha="center", va="center",
                        fontsize=19, color=(hl_text if hl else text),
                        alpha=alpha, fontweight="bold" if hl else "normal",
                        zorder=zbase + 1)


def axis_arrow(ax, x0, y0, x1, y1, label):
    ax.annotate("", xy=(x1, y1), xytext=(x0, y0),
                arrowprops=dict(arrowstyle="-|>", color=MUTED, lw=1.8),
                zorder=1)
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2
    # 라벨을 화살표 바깥쪽에 배치
    if abs(x1 - x0) > abs(y1 - y0):  # 가로 축
        ax.text(mx, my + 0.28, label, ha="center", va="bottom",
                fontsize=13, color=MUTED)
    else:  # 세로 축
        ax.text(mx - 0.28, my, label, ha="right", va="center",
                fontsize=13, color=MUTED)


def new_ax(title, meta):
    fig, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    fig.patch.set_facecolor(CANVAS)
    ax.set_facecolor(CANVAS)
    ax.set_xlim(0, 12.8)
    ax.set_ylim(0, 7.2)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.text(6.4, 6.95, title, ha="center", va="center",
            fontsize=27, color=PRIMARY, fontweight="bold")
    ax.text(6.4, 6.4, meta, ha="center", va="center",
            fontsize=17, color=MUTED)
    return fig, ax


def save(fig, state):
    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / f"{state}.webp", format="webp", bbox_inches="tight",
                facecolor=CANVAS, dpi=100)
    plt.close(fig)
    print(f"rendered {state}.webp")


def render_scalar():
    fig, ax = new_ax("scalar", "shape = ()      ndim = 0")
    draw_grid(ax, [[85]], 5.9, 4.1, highlight_rows=(0,))
    ax.text(6.4, 2.5, "just one number", ha="center", va="center",
            fontsize=15, color=INK)
    save(fig, "scalar")


def render_vector():
    fig, ax = new_ax("vector", "shape = (3,)      ndim = 1")
    x0 = 6.4 - (len(ROW0) * CW) / 2
    draw_grid(ax, [ROW0], x0, 4.3, highlight_rows=(0,))
    axis_arrow(ax, x0, 2.95, x0 + len(ROW0) * CW, 2.95, "axis 0  (3)")
    ax.text(6.4, 2.0, "one student, three subjects", ha="center", va="center",
            fontsize=15, color=INK)
    save(fig, "vector")


def render_matrix():
    fig, ax = new_ax("matrix", "shape = (4, 3)      ndim = 2")
    nrows, ncols = len(MATRIX), len(MATRIX[0])
    x0 = 6.4 - (ncols * CW) / 2
    y0 = 5.0
    draw_grid(ax, MATRIX, x0, y0, highlight_rows=(0,))
    # axis 0 = 행(아래로), axis 1 = 열(오른쪽으로)
    axis_arrow(ax, x0 - 0.55, y0, x0 - 0.55, y0 - nrows * CH, "axis 0  (4)")
    axis_arrow(ax, x0, y0 + 0.32, x0 + ncols * CW, y0 + 0.32, "axis 1  (3)")
    ax.text(6.4, 1.35, "four students, three subjects", ha="center", va="center",
            fontsize=15, color=INK)
    save(fig, "matrix")


def render_tensor():
    fig, ax = new_ax("tensor", "shape = (2, 4, 3)      ndim = 3")
    nrows, ncols = len(MATRIX), len(MATRIX[0])
    # 뒷 슬라이스(시험 2회차) — 윤곽만(숫자 없이) 그려 "표가 한 장 더 쌓임"을 암시
    back = [[0] * ncols for _ in range(nrows)]
    dx, dy = 1.15, 0.9
    fx0, fy0 = 5.7 - (ncols * CW) / 2, 5.0
    bx0, by0 = fx0 + dx, fy0 + dy
    # 뒤 슬라이스: 옅은 윤곽만
    draw_grid(ax, back, bx0, by0, alpha=0.45, edge=MUTED, numbers=False, zbase=1)
    # 연결선(깊이 축 느낌)
    for (cx, cy) in [(0, 0), (ncols, 0), (0, -nrows), (ncols, -nrows)]:
        ax.plot([fx0 + cx * CW, bx0 + cx * CW],
                [fy0 + cy * CH, by0 + cy * CH],
                color=MUTED, lw=1.0, alpha=0.5, zorder=1)
    # 앞 슬라이스: 첫 행 강조(관통 데이터)
    draw_grid(ax, MATRIX, fx0, fy0, highlight_rows=(0,), zbase=3)
    axis_arrow(ax, fx0 - 0.55, fy0, fx0 - 0.55, fy0 - nrows * CH, "axis 1  (4)")
    axis_arrow(ax, fx0, fy0 + 0.32, fx0 + ncols * CW, fy0 + 0.32, "axis 2  (3)")
    axis_arrow(ax, fx0 + ncols * CW + 0.3, fy0 - nrows * CH,
               bx0 + ncols * CW + 0.3, by0 - nrows * CH, "axis 0  (2)")
    ax.text(6.4, 1.2, "two exams stacked", ha="center", va="center",
            fontsize=15, color=INK)
    save(fig, "tensor")


if __name__ == "__main__":
    render_scalar()
    render_vector()
    render_matrix()
    render_tensor()
