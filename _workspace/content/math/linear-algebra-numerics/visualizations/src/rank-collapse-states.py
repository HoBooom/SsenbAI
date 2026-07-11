#!/usr/bin/env python3
"""rank-collapse-states — rank가 보존/뭉개는 정보를 2상태 프레임으로 (content-schema §6.1).

상태: full-rank(정보 보존 — 서로 다른 입력이 서로 다른 출력으로)
      rank-deficient(정보 손실 — 서로 다른 입력이 같은 점으로 뭉개짐).
왼쪽 패널 = 입력 평면(격자 + 두 점 p1,p2), 오른쪽 패널 = 변환 후 출력.
실제 행렬곱으로 격자·점을 변환해 그린다(가짜 데이터 아님).

full-rank  A = [[2,1],[1,1]]  (det=1, rank 2)   → p1,p2가 서로 다른 점으로
rank-def   B = [[1,2],[2,4]]  (2행=1행×2, rank 1) → p1=(1,0),p2=(0,0.5) 모두 (1,2)로

렌더 도구: matplotlib (기하 Scene이 아닌 단순 변환 플롯 — math-track.md §5 renderer 허용).
한글 없음(숫자·기호·영문만 — 렌더 폰트 안전).
실행: python3 rank-collapse-states.py  → ../frames/rank-collapse-states/{state}.webp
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

OUT = Path(__file__).resolve().parent.parent / "frames" / "rank-collapse-states"

# 입력 격자: [0,2]x[0,2] 위 5x5 격자
G = np.linspace(0.0, 2.0, 5)
# 두 특별한 점 (격자 노드와 일치)
P1 = np.array([1.0, 0.0])
P2 = np.array([0.0, 0.5])

STATES = {
    "full-rank": {
        "M": np.array([[2.0, 1.0], [1.0, 1.0]]),
        "mat_label": "A = [[2, 1], [1, 1]]",
        "rank_label": "rank 2",
        "verdict": r"$p_1,\ p_2 \to$ distinct points",
    },
    "rank-deficient": {
        "M": np.array([[1.0, 2.0], [2.0, 4.0]]),
        "mat_label": "B = [[1, 2], [2, 4]]",
        "rank_label": "rank 1",
        "verdict": r"$p_1,\ p_2 \to$ same point",
    },
}


def mesh_lines(pts_x, pts_y):
    """격자 노드 좌표(2D 배열)를 받아 가로/세로 선분 리스트로 반환."""
    lines = []
    n = len(G)
    for i in range(n):  # 가로선(행)
        lines.append((pts_x[i, :], pts_y[i, :]))
    for j in range(n):  # 세로선(열)
        lines.append((pts_x[:, j], pts_y[:, j]))
    return lines


def transform_grid(M):
    gx, gy = np.meshgrid(G, G)  # (n,n)
    stacked = np.stack([gx.ravel(), gy.ravel()])  # (2, n*n)
    out = M @ stacked  # (2, n*n)
    ox = out[0].reshape(gx.shape)
    oy = out[1].reshape(gy.shape)
    return gx, gy, ox, oy


def style_ax(ax, title):
    ax.set_facecolor(CANVAS)
    ax.set_aspect("equal")
    ax.set_title(title, fontsize=17, color=INK, pad=12)
    for spine in ["top", "right"]:
        ax.spines[spine].set_visible(False)
    for spine in ["left", "bottom"]:
        ax.spines[spine].set_color(MUTED)
    ax.tick_params(colors=MUTED, labelsize=9)
    ax.axhline(0, color=MUTED, lw=0.8, alpha=0.5, zorder=0)
    ax.axvline(0, color=MUTED, lw=0.8, alpha=0.5, zorder=0)


def render(state, cfg):
    M = cfg["M"]
    gx, gy, ox, oy = transform_grid(M)
    p1_out = M @ P1
    p2_out = M @ P2

    fig, (axL, axR) = plt.subplots(1, 2, figsize=(12.8, 7.2), dpi=100)
    fig.patch.set_facecolor(CANVAS)

    # ---- 왼쪽: 입력 평면 ----
    style_ax(axL, "input plane")
    for xs, ys in mesh_lines(gx, gy):
        axL.plot(xs, ys, color=MUTED, lw=1.0, alpha=0.6, zorder=1)
    axL.scatter(gx.ravel(), gy.ravel(), s=14, color=MUTED, alpha=0.7, zorder=2)
    axL.scatter(*P1, s=130, color=PRIMARY, edgecolor=CANVAS, linewidth=1.5, zorder=5)
    axL.scatter(*P2, s=130, color=INK, edgecolor=CANVAS, linewidth=1.5, zorder=5)
    axL.annotate(r"$p_1=(1,0)$", P1, textcoords="offset points", xytext=(10, -16),
                 fontsize=13, color=PRIMARY, fontweight="bold")
    axL.annotate(r"$p_2=(0,0.5)$", P2, textcoords="offset points", xytext=(8, 10),
                 fontsize=13, color=INK, fontweight="bold")
    axL.set_xlim(-0.6, 2.6)
    axL.set_ylim(-0.6, 2.6)

    # ---- 오른쪽: 출력 평면 ----
    style_ax(axR, "output = M x")
    for xs, ys in mesh_lines(ox, oy):
        axR.plot(xs, ys, color=PRIMARY, lw=1.2, alpha=0.45, zorder=1)
    axR.scatter(ox.ravel(), oy.ravel(), s=16, color=PRIMARY, alpha=0.6, zorder=2)

    same = np.allclose(p1_out, p2_out)
    if same:
        # 두 점이 같은 자리로 뭉개짐 — 하나의 큰 점 + 강조
        axR.scatter(*p1_out, s=240, color=PRIMARY, edgecolor=CANVAS, linewidth=2, zorder=6)
        axR.annotate(r"$p_1' = p_2' = (1,2)$", p1_out, textcoords="offset points",
                     xytext=(14, -6), fontsize=14, color=PRIMARY, fontweight="bold")
    else:
        axR.scatter(*p1_out, s=150, color=PRIMARY, edgecolor=CANVAS, linewidth=1.5, zorder=6)
        axR.scatter(*p2_out, s=150, color=INK, edgecolor=CANVAS, linewidth=1.5, zorder=6)
        axR.annotate(rf"$p_1'=({p1_out[0]:.0f},{p1_out[1]:.0f})$", p1_out,
                     textcoords="offset points", xytext=(16, -16), ha="left",
                     fontsize=13, color=PRIMARY, fontweight="bold")
        axR.annotate(rf"$p_2'=({p2_out[0]:.1f},{p2_out[1]:.1f})$", p2_out,
                     textcoords="offset points", xytext=(-12, 10), ha="right",
                     fontsize=13, color=INK, fontweight="bold")

    # 행렬·rank 주석
    axR.text(0.03, 0.95, cfg["mat_label"], transform=axR.transAxes,
             fontsize=17, color=INK, va="top")
    axR.text(0.03, 0.82, cfg["rank_label"], transform=axR.transAxes,
             fontsize=15, color=PRIMARY, fontweight="bold", va="top")
    axR.text(0.03, 0.70, cfg["verdict"], transform=axR.transAxes,
             fontsize=14, color=MUTED, va="top")

    # 출력 축 한계: 두 상태 모두 담기게 넉넉히(비교 가능성)
    axR.set_xlim(-0.8, 7.2)
    axR.set_ylim(-0.8, 10.5)

    OUT.mkdir(parents=True, exist_ok=True)
    fig.tight_layout()
    fig.savefig(OUT / f"{state}.webp", format="webp", bbox_inches="tight",
                facecolor=CANVAS, dpi=100)
    plt.close(fig)
    print(f"rendered {state}.webp  (rank={cfg['rank_label']}, "
          f"p1'={tuple(M @ P1)}, p2'={tuple(M @ P2)})")


if __name__ == "__main__":
    for name, cfg in STATES.items():
        render(name, cfg)
