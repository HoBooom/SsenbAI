#!/usr/bin/env python3
"""svd-rotate-stretch-rotate-states — A=UΣV^T의 세 단계(회전-늘리기-회전) 3상태.

본문 7.3 도입: U, Σ, V^T가 추상 기호가 아니라 "입력 회전 → 축별 늘리기 →
출력 회전"의 역할임을 단위원의 변형 과정으로 보인다.
행렬 A = [[2.0, 1.0], [0.0, 1.2]] (비대칭 — U 회전과 V 회전이 다름),
sigma1 = 2.32, sigma2 = 1.04.
상태:
  after-vt    : V^T 적용 — 회전만, 여전히 원 (v1, v2가 e1, e2로 정렬)
  after-sigma : Σ까지 적용 — 축 방향으로 sigma1, sigma2배 늘어난 타원
  after-u     : U까지 적용 — 최종 방향으로 회전된 타원 (= A의 상)
3상태 공통 캔버스(동일 xlim/ylim, 고정 1280x720 — bbox tight 미사용).
실행(레포 루트에서):
  tools/viz/.venv/bin/python _workspace/content/math/advanced-linalg-dimreduction/visualizations/src/svd-rotate-stretch-rotate-states.py
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]  # SsenbAI/
sys.path.insert(0, str(ROOT / "tools" / "viz"))

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import FancyArrowPatch

from vizstyle import CANVAS, FAINT, INK, MUTED, ORANGE, PRIMARY, fig

OUT = Path(__file__).resolve().parent.parent / "frames" / "svd-rotate-stretch-rotate-states"
OUT.mkdir(parents=True, exist_ok=True)


def save_fixed(f, path):
    """고정 캔버스 저장(1280x720) — 상태 간 크기 흔들림 방지(bbox tight 미사용)."""
    f.savefig(path, format="webp", facecolor=CANVAS, dpi=100)
    plt.close(f)
    print("saved", path.split("/")[-1])


A = np.array([[2.0, 1.0], [0.0, 1.2]])
U, s, Vt = np.linalg.svd(A)
# 이 환경(numpy 2.5)에서 s = [2.317, 1.036]; 라벨은 실측값으로 포맷
t = np.linspace(0, 2 * np.pi, 241)
circle = np.vstack([np.cos(t), np.sin(t)])          # 단위원 (2 x N)
v1, v2 = Vt[0], Vt[1]                                # 오른쪽 특이벡터(입력 특별 방향)

XL, YL = (-3.2, 3.2), (-1.8, 1.8)                    # 16:9 공통 캔버스


def arrow(ax, p0, p1, color, lw=3.4, ls="-", ms=24, z=4):
    ax.add_patch(FancyArrowPatch(tuple(p0), tuple(p1), arrowstyle="-|>",
                                 mutation_scale=ms, color=color, lw=lw,
                                 linestyle=ls, zorder=z))


def base(title, sub):
    f, ax = fig()
    ax.plot(XL, [0, 0], color=FAINT, lw=1.2, zorder=1)
    ax.plot([0, 0], YL, color=FAINT, lw=1.2, zorder=1)
    ax.text(0, 1.62, title, fontsize=25, fontweight="bold", color=INK,
            ha="center", va="center", zorder=6)
    ax.text(0, 1.30, sub, fontsize=16, color=MUTED, ha="center", va="center",
            zorder=6)
    ax.set_xlim(*XL)
    ax.set_ylim(*YL)
    return f, ax


# ── 상태 1: V^T 적용 — 회전만, 여전히 원 ─────────────────────────────
f, ax = base("Step 1  |  V^T rotates the input",
             "still a circle - v1, v2 are lined up with the axes")
pts = Vt @ circle
ax.plot(circle[0], circle[1], color=FAINT, lw=2.0, ls="--", zorder=2)
arrow(ax, (0, 0), v1, MUTED, lw=2.6, ls=(0, (5, 3)), z=3)
arrow(ax, (0, 0), v2, MUTED, lw=2.6, ls=(0, (5, 3)), z=3)
ax.text(v1[0] * 1.28, v1[1] * 1.28 - 0.05, "v1", fontsize=17, color=MUTED,
        ha="center", va="center")
ax.text(v2[0] * 1.3, v2[1] * 1.3, "v2", fontsize=17, color=MUTED,
        ha="center", va="center")
ax.plot(pts[0], pts[1], color=INK, lw=3.2, zorder=3)
arrow(ax, (0, 0), Vt @ v1, PRIMARY)     # = e1
arrow(ax, (0, 0), Vt @ v2, PRIMARY)     # = e2
ax.text(1.3, -0.18, "V$^T$v1 = e1", fontsize=18, fontweight="bold",
        color=PRIMARY, ha="center", va="center")
ax.text(0.52, 1.14, "V$^T$v2 = e2", fontsize=18, fontweight="bold",
        color=PRIMARY, ha="center", va="center")
save_fixed(f, str(OUT / "after-vt.webp"))

# ── 상태 2: Σ까지 적용 — 축별로 늘어난 타원 ──────────────────────────
f, ax = base("Step 2  |  Sigma stretches each axis",
             "an axis-aligned ellipse - the amounts are the singular values")
pts = np.diag(s) @ Vt @ circle
ax.plot(circle[0], circle[1], color=FAINT, lw=2.0, ls="--", zorder=2)
ax.plot(pts[0], pts[1], color=INK, lw=3.2, zorder=3)
arrow(ax, (0, 0), (s[0], 0), PRIMARY)
arrow(ax, (0, 0), (0, s[1]), PRIMARY)
ax.text(s[0] * 0.62, -0.26, f"sigma1 = {s[0]:.2f}", fontsize=18,
        fontweight="bold", color=PRIMARY, ha="center", va="center")
ax.text(-0.85, s[1] * 0.62, f"sigma2 = {s[1]:.2f}", fontsize=18,
        fontweight="bold", color=PRIMARY, ha="center", va="center")
save_fixed(f, str(OUT / "after-sigma.webp"))

# ── 상태 3: U까지 적용 — 출력 방향으로 회전된 최종 타원 ──────────────
f, ax = base("Step 3  |  U rotates to the output directions",
             "the final ellipse is exactly the image of the circle under A")
prev = np.diag(s) @ Vt @ circle
pts = U @ prev                                        # = A @ circle
ax.plot(prev[0], prev[1], color=FAINT, lw=2.0, ls="--", zorder=2)
ax.plot(pts[0], pts[1], color=INK, lw=3.2, zorder=3)
u1, u2 = U[:, 0], U[:, 1]
arrow(ax, (0, 0), s[0] * u1, PRIMARY)
arrow(ax, (0, 0), s[1] * u2, PRIMARY)
p = s[0] * u1
ax.text(p[0] * 0.72, p[1] * 0.72 - 0.30, f"sigma1 u1", fontsize=18,
        fontweight="bold", color=PRIMARY, ha="center", va="center")
q = s[1] * u2
ax.text(q[0] - 0.75, q[1] * 0.55, f"sigma2 u2", fontsize=18,
        fontweight="bold", color=PRIMARY, ha="center", va="center")
save_fixed(f, str(OUT / "after-u.webp"))
