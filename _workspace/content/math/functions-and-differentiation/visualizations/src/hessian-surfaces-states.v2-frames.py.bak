#!/usr/bin/env python3
"""hessian-surfaces-states — 곡률 부호와 공간 모양의 연결(3D 곡면) 3상태.

본문 3.5 "Hessian은 gradient를 다시 미분한 표": 같은 카메라·같은 축 범위에서
z=x^2+y^2 / z=-(x^2+y^2) / z=x^2-y^2 곡면을 비교하고 Hessian 고유값 부호를 표시 —
곡률 부호(모든 +, 모든 -, 엇갈림)가 최소점 후보·최대점 후보·안장점과 연결됨을 해소.
고유값은 실제 Hessian에서: x^2+y^2 -> H=[[2,0],[0,2]] -> (+2,+2),
-(x^2+y^2) -> (-2,-2), x^2-y^2 -> (+2,-2).
상태:
  bowl   : z = x^2 + y^2      — eig (+2, +2), 모든 방향 위로 휨 -> minimum candidate
  dome   : z = -(x^2 + y^2)   — eig (-2, -2), 모든 방향 아래로 휨 -> maximum candidate
  saddle : z = x^2 - y^2      — eig (+2, -2), 방향 따라 엇갈림 -> saddle point
3상태 공통 캔버스(동일 figsize·limits·시점, bbox_inches 미사용 — 크기 고정).
프레임 안 한글 없음. 렌더: matplotlib 3D.
실행(레포 루트에서):
  tools/viz/.venv/bin/python _workspace/content/math/functions-and-differentiation/visualizations/src/hessian-surfaces-states.py
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]  # SsenbAI/
sys.path.insert(0, str(ROOT / "tools" / "viz"))

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from vizstyle import CANVAS, FAINT, INK, MUTED, ORANGE, PRIMARY

OUT = (Path(__file__).resolve().parent.parent / "frames"
       / "hessian-surfaces-states")
OUT.mkdir(parents=True, exist_ok=True)

LIM = 1.5
ZLIM = 4.6
XX, YY = np.meshgrid(np.linspace(-LIM, LIM, 60), np.linspace(-LIM, LIM, 60))

STATES = {
    "bowl": {
        "z": XX**2 + YY**2,
        "z0": 0.0,
        "formula": r"$z = x^2 + y^2$",
        "eig": r"$\lambda_1 = +2,\ \ \lambda_2 = +2$",
        "verdict": "curves up every way  ->  minimum candidate",
        "color": PRIMARY,
    },
    "dome": {
        "z": -(XX**2 + YY**2),
        "z0": 0.0,
        "formula": r"$z = -(x^2 + y^2)$",
        "eig": r"$\lambda_1 = -2,\ \ \lambda_2 = -2$",
        "verdict": "curves down every way  ->  maximum candidate",
        "color": PRIMARY,
    },
    "saddle": {
        "z": XX**2 - YY**2,
        "z0": 0.0,
        "formula": r"$z = x^2 - y^2$",
        "eig": r"$\lambda_1 = +2,\ \ \lambda_2 = -2$",
        "verdict": "up one way, down the other  ->  saddle point",
        "color": ORANGE,
    },
}


def render(name):
    st = STATES[name]
    f = plt.figure(figsize=(12.8, 7.2), dpi=100)
    f.patch.set_facecolor(CANVAS)
    ax = f.add_subplot(111, projection="3d")
    ax.set_facecolor(CANVAS)
    ax.plot_surface(XX, YY, st["z"], color=PRIMARY, alpha=0.22, linewidth=0,
                    antialiased=True, rcount=48, ccount=48, zorder=1)
    ax.plot_wireframe(XX, YY, st["z"], color=PRIMARY, alpha=0.35, lw=0.7,
                      rcount=12, ccount=12, zorder=2)
    # 임계점 (0, 0)
    ax.scatter([0], [0], [st["z0"]], color=INK, s=60, depthshade=False,
               zorder=8)
    # 두 축 방향 단면 곡선(곡률이 보이는 방향) — x축 단면(y=0), y축 단면(x=0)
    t = np.linspace(-LIM, LIM, 200)
    zx = {"bowl": t**2, "dome": -(t**2), "saddle": t**2}[name]
    zy = {"bowl": t**2, "dome": -(t**2), "saddle": -(t**2)}[name]
    ax.plot(t, np.zeros_like(t), zx, color=INK, lw=3.4, zorder=6)
    ax.plot(np.zeros_like(t), t, zy, color=ORANGE, lw=3.4, zorder=6)
    ax.set_xlim(-LIM, LIM)
    ax.set_ylim(-LIM, LIM)
    ax.set_zlim(-ZLIM, ZLIM)
    ax.set_xlabel("$x$", fontsize=14, color=INK)
    ax.set_ylabel("$y$", fontsize=14, color=INK)
    ax.set_zlabel("$z$", fontsize=14, color=INK)
    ax.tick_params(colors=MUTED, labelsize=9)
    ax.view_init(elev=20, azim=-58)
    ax.xaxis.pane.set_facecolor(CANVAS)
    ax.yaxis.pane.set_facecolor(CANVAS)
    ax.zaxis.pane.set_facecolor(CANVAS)
    f.text(0.13, 0.90, st["formula"], fontsize=19, color=INK,
           fontweight="bold")
    f.text(0.13, 0.83, r"$x$-cut (ink),  $y$-cut (orange)", fontsize=13,
           color=MUTED)
    f.text(0.57, 0.90, st["eig"], fontsize=17, color=st["color"],
           fontweight="bold")
    f.text(0.57, 0.84, st["verdict"], fontsize=14, color=MUTED)
    f.savefig(OUT / f"{name}.webp", format="webp", facecolor=CANVAS, dpi=100)
    plt.close(f)
    print(f"rendered {name}.webp")


if __name__ == "__main__":
    for k in STATES:
        render(k)
