#!/usr/bin/env python3
"""condition-number-ellipsoid — 단위 공 → 타원체(특이값 늘림/누름) 2상태 3D 프레임.

본문 2.5 "조건수의 수학적 정의" 직관화: 행렬 A 는 모든 방향의 단위 입력(반지름 1 공)을
방향마다 다른 배율로 늘리거나 누른다. 결과 타원체의
  · 가장 긴 반지름  = σ_max (가장 크게 늘리는 배율)
  · 가장 짧은 반지름 = σ_min (가장 세게 누르는 배율)
이고 κ = σ_max/σ_min 이 두 배율의 격차다.

상태:
  balanced : σ=(1.4, 1.2, 1.0), κ=1.4 — 공이 여전히 공에 가까움(건강한 문제)
  squashed : σ=(2.5, 1.2, 0.1), κ=25  — 한 방향 2.5배 늘고 다른 방향 0.1배로 눌려
             종잇장 원반(뭉개지는 방향 = 오차가 뻥튀기되는 방향, σ_min→0 이면 rank 붕괴)

κ=25 는 같은 섹션 loss-landscape-conditioning(길쭉한 골짜기)과 수치 일치 — 서사 연결.
두 상태 공통 캔버스(동일 figsize·limits·시점, bbox_inches=None). 프레임 안 한글 없음.
렌더: matplotlib 3D (정적 기하 — DESIGN.md 도구 매핑). 실행(레포 루트에서):
  tools/viz/.venv/bin/python _workspace/content/math/linear-algebra-numerics/visualizations/src/condition-number-ellipsoid.py
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]  # SsenbAI/
sys.path.insert(0, str(ROOT / "tools" / "viz"))

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from vizstyle import CANVAS, FAINT, INK, MUTED, ORANGE, PRIMARY, PRIMARY_FILL

OUT = Path(__file__).resolve().parent.parent / "frames" / "condition-number-ellipsoid"

STATES = {
    "balanced": {
        "sigma": (1.4, 1.2, 1.0),
        "note": r"balanced transform: $\kappa = 1.4/1.0 = 1.4$",
    },
    "squashed": {
        "sigma": (2.5, 1.2, 0.1),
        "note": r"squashing transform: $\kappa = 2.5/0.1 = 25$",
    },
}

LIM = 2.05


def sphere(n=48):
    u = np.linspace(0, 2 * np.pi, n)
    v = np.linspace(0, np.pi, n)
    x = np.outer(np.cos(u), np.sin(v))
    y = np.outer(np.sin(u), np.sin(v))
    z = np.outer(np.ones_like(u), np.cos(v))
    return x, y, z


def render(state, cfg):
    s1, s2, s3 = cfg["sigma"]
    f = plt.figure(figsize=(9.6, 7.2), dpi=110)
    f.patch.set_facecolor(CANVAS)
    ax = f.add_axes([0.0, 0.0, 1.0, 1.0], projection="3d")  # 풀블리드 — 3D 기본 여백 제거
    ax.set_facecolor(CANVAS)

    x, y, z = sphere()
    # 단위 공(입력) — 회색 그물
    ax.plot_wireframe(x, y, z, color=MUTED, linewidth=0.6, alpha=0.35,
                      rstride=4, cstride=4)
    # A 를 통과한 타원체(출력) — 파란 면 (축 정렬: 배율만 보이도록 회전 없음)
    ax.plot_surface(s1 * x, s2 * y, s3 * z, color=PRIMARY_FILL, alpha=0.32,
                    linewidth=0.5, edgecolor=PRIMARY, rstride=4, cstride=4,
                    shade=False)

    # σ_max(주황) · σ_min(검정) 반지름 화살표 + 라벨
    ax.quiver(0, 0, 0, s1, 0, 0, color=ORANGE, lw=3.5, arrow_length_ratio=0.10)
    ax.text(s1 + 0.18, 0.06, 0.0, rf"$\sigma_{{\max}} = {s1}$", fontsize=16,
            color=ORANGE, fontweight="bold")
    ax.quiver(0, 0, 0, 0, 0, s3, color=INK, lw=3.5, arrow_length_ratio=0.22)
    z_lab = s3 + 0.28 if state == "balanced" else 0.85
    ax.text(0.12, 0.0, z_lab, rf"$\sigma_{{\min}} = {s3}$", fontsize=16,
            color=INK, fontweight="bold")
    if state == "squashed":
        ax.text(0.75, 0.0, -1.35, "almost crushed flat", fontsize=13,
                color=MUTED, fontweight="bold")

    ax.set_xlim(-LIM, LIM)
    ax.set_ylim(-LIM, LIM)
    ax.set_zlim(-LIM, LIM)
    ax.set_box_aspect((1, 1, 1), zoom=1.35)
    ax.view_init(elev=20, azim=-56)
    ax.set_axis_off()
    ax.text2D(0.5, 0.96, cfg["note"], transform=ax.transAxes, ha="center",
              fontsize=17, color=INK, fontweight="bold")
    ax.text2D(0.5, 0.045,
              "gray net = all unit inputs   /   blue = after passing through $A$",
              transform=ax.transAxes, ha="center", fontsize=12.5, color=MUTED)

    OUT.mkdir(parents=True, exist_ok=True)
    f.savefig(OUT / f"{state}.webp", format="webp", facecolor=CANVAS, dpi=110)
    plt.close(f)
    print(f"rendered {state}.webp")


if __name__ == "__main__":
    for name, cfg in STATES.items():
        s = cfg["sigma"]
        kappa = max(s) / min(s)
        print(f"{name}: sigma={s} kappa={kappa:g}")
    for name, cfg in STATES.items():
        render(name, cfg)
