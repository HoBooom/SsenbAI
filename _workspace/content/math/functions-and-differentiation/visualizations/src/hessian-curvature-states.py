#!/usr/bin/env python3
"""hessian-curvature-states — Hessian 곡률 3상태 프레임 렌더 (content-schema §6.1).

상태: convex(볼록한 그릇, 최소점) / saddle(안장점, 한 방향 오목·한 방향 볼록) /
      concave(오목한 봉우리, 최대점).
실제 이차함수 z=f(x,y) 위에 3D 곡면 + 바닥 등고선 + 임계점 마커를 그린다.
Hessian(상수 행렬)과 그 고유값 부호를 수식으로 표기(한글 없음 — 숫자·기호만).

렌더 도구: matplotlib (기하 Scene이 아닌 단순 플롯 — math-track.md §5 renderer 허용).
실행: python3 hessian-curvature-states.py → ../frames/hessian-curvature-states/{state}.webp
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

# 단일 블루 원칙 — 흰색에서 PRIMARY 블루로 가는 모노크롬 곡면 컬러맵
BLUE_CMAP = LinearSegmentedColormap.from_list("ssenb_blue", ["#eaf2fb", PRIMARY])

OUT = Path(__file__).resolve().parent.parent / "frames" / "hessian-curvature-states"

# 각 상태 = 실제 이차함수 z=f(x,y). H는 상수 Hessian, eig는 고유값 부호.
STATES = {
    "convex": {
        "f": lambda x, y: x**2 + y**2,
        "z_expr": r"$z = x^2 + y^2$",
        "H_rows": ("H = [  2   0  ]", "    [  0   2  ]"),
        "eig_expr": r"$\lambda_1=+2,\ \lambda_2=+2$",
        "crit_label": "min",
    },
    "saddle": {
        "f": lambda x, y: x**2 - y**2,
        "z_expr": r"$z = x^2 - y^2$",
        "H_rows": ("H = [  2   0  ]", "    [  0  -2  ]"),
        "eig_expr": r"$\lambda_1=+2,\ \lambda_2=-2$",
        "crit_label": "saddle",
    },
    "concave": {
        "f": lambda x, y: -(x**2 + y**2),
        "z_expr": r"$z = -(x^2 + y^2)$",
        "H_rows": ("H = [ -2   0  ]", "    [  0  -2  ]"),
        "eig_expr": r"$\lambda_1=-2,\ \lambda_2=-2$",
        "crit_label": "max",
    },
}

LIM = 2.0


def render(state: str, cfg: dict) -> None:
    f = cfg["f"]
    xs = np.linspace(-LIM, LIM, 80)
    ys = np.linspace(-LIM, LIM, 80)
    X, Y = np.meshgrid(xs, ys)
    Z = f(X, Y)

    fig = plt.figure(figsize=(12.8, 7.2), dpi=100)
    fig.patch.set_facecolor(CANVAS)
    ax = fig.add_subplot(111, projection="3d")
    ax.set_facecolor(CANVAS)

    # 곡면 — 모노크롬 블루(높이에 따른 명도만)
    ax.plot_surface(
        X, Y, Z, cmap=BLUE_CMAP, linewidth=0, antialiased=True,
        alpha=0.9, rcount=60, ccount=60, zorder=1,
    )

    # 바닥면 등고선 — 곡면 아래로 투영해 곡률 형태를 평면에서도 읽게
    zfloor = Z.min() - (Z.max() - Z.min()) * 0.35
    ax.contour(X, Y, Z, levels=10, colors=[MUTED], linewidths=0.7,
               offset=zfloor, alpha=0.7, zorder=0)

    # 임계점(원점) 마커
    z0 = float(f(0.0, 0.0))
    ax.scatter([0], [0], [z0], color=INK, s=60, depthshade=False, zorder=5)
    ax.text(0, 0, z0 + (Z.max() - Z.min()) * 0.08, cfg["crit_label"],
            color=INK, fontsize=13, fontweight="bold", ha="center")

    # 수식 주석(figure 좌표 — 한글 없음)
    fig.text(0.05, 0.90, cfg["z_expr"], fontsize=22, color=PRIMARY, fontweight="bold")
    fig.text(0.05, 0.82, cfg["H_rows"][0], fontsize=15, color=INK, family="monospace")
    fig.text(0.05, 0.78, cfg["H_rows"][1], fontsize=15, color=INK, family="monospace")
    fig.text(0.05, 0.70, cfg["eig_expr"], fontsize=15, color=MUTED)

    ax.set_xlabel("x", fontsize=12, color=INK, labelpad=6)
    ax.set_ylabel("y", fontsize=12, color=INK, labelpad=6)
    ax.set_zlabel("z", fontsize=12, color=INK, labelpad=2)
    ax.set_zlim(zfloor, Z.max() + (Z.max() - Z.min()) * 0.15 + 1e-6)
    ax.tick_params(colors=MUTED, labelsize=8)
    ax.view_init(elev=22, azim=-52)

    # 패널 배경 흰색 유지
    ax.xaxis.set_pane_color((1, 1, 1, 1))
    ax.yaxis.set_pane_color((1, 1, 1, 1))
    ax.zaxis.set_pane_color((1, 1, 1, 1))
    for axis in (ax.xaxis, ax.yaxis, ax.zaxis):
        axis.line.set_color(MUTED)

    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / f"{state}.webp", format="webp", bbox_inches="tight",
                facecolor=CANVAS, dpi=100)
    plt.close(fig)
    print(f"rendered {state}.webp")


if __name__ == "__main__":
    for name, cfg in STATES.items():
        render(name, cfg)
