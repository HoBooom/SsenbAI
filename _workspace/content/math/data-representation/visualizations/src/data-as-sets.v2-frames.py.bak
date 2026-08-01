#!/usr/bin/env python3
"""data-as-sets — 현실 데이터를 집합으로 담기 3상태 프레임 렌더 (content-schema §6.1).

상태:
  whole  — 전체 데이터셋 D (원소들의 한 모임)
  split  — 훈련/시험 부분집합으로 분할 (D = D_train ∪ D_test, 서로 겹치지 않음)
  filter — 조건으로 골라낸 부분집합 S ⊂ D

동일한 120개 점(seed 고정)을 세 상태가 공유한다 — "같은 집합 D"의 정체성을 유지하며
색/채움만 바꿔 분할·부분집합을 보여준다. 가짜 장식 아님(모든 점·개수는 실제 계산).

렌더 도구: matplotlib (기하 Scene 아닌 단순 산점 — math-track.md §5 renderer 허용).
프레임 안에 한글 텍스트를 넣지 않는다(폰트 이슈 — 라벨은 index.json label/alt).
실행: python3 data-as-sets.py  → ../frames/data-as-sets/{state}.webp
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Ellipse

# SsenbAI math viz 팔레트 (design.md / apple-design-system 정합 — math-track.md §5)
CANVAS = "#ffffff"
INK = "#1d1d1f"
PRIMARY = "#0066cc"
MUTED = "#86868b"

OUT = Path(__file__).resolve().parent.parent / "frames" / "data-as-sets"

# --- 데이터: 타원 안에 균일하게 흩뿌린 120개 점(고정 seed) ---
A, B = 3.2, 1.9  # 집합 경계 타원 반경(가로/세로)
N = 120
rng = np.random.default_rng(7)
pts = []
while len(pts) < N:
    x = rng.uniform(-A, A)
    y = rng.uniform(-B, B)
    if (x / A) ** 2 + (y / B) ** 2 <= 0.92:  # 경계 안쪽만
        pts.append((x, y))
P = np.array(pts)

# 분할: 섞어서 80% 훈련 / 20% 시험 (겹치지 않는 부분집합)
order = rng.permutation(N)
n_train = int(N * 0.8)
train_idx = order[:n_train]
test_idx = order[n_train:]

# 조건 부분집합 S: 오른쪽 위 방향 성분이 큰 원소 (x + 0.5y > 1.1)
mask_S = (P[:, 0] + 0.5 * P[:, 1]) > 1.1
n_S = int(mask_S.sum())


def base_ax():
    fig, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    fig.patch.set_facecolor(CANVAS)
    ax.set_facecolor(CANVAS)
    ax.set_xlim(-4.6, 4.6)
    ax.set_ylim(-3.0, 3.4)
    ax.set_aspect("equal")
    ax.axis("off")
    return fig, ax


def boundary(ax, a=A + 0.35, b=B + 0.35, ls="-", color=INK, lw=2.2):
    ax.add_patch(Ellipse((0, 0), 2 * a, 2 * b, fill=False,
                         edgecolor=color, linewidth=lw, linestyle=ls, zorder=1))


def render_whole():
    fig, ax = base_ax()
    boundary(ax)
    ax.scatter(P[:, 0], P[:, 1], s=70, color=PRIMARY, zorder=3)
    ax.text(-A - 0.2, B + 0.75, r"$D$", fontsize=30, color=INK, fontweight="bold")
    ax.text(0, -B - 0.95, rf"$n = {N}$", fontsize=19, color=MUTED, ha="center")
    save(fig, "whole")


def render_split():
    fig, ax = base_ax()
    boundary(ax)
    # 훈련: 채운 원 / 시험: 속 빈 원 — 같은 자리, 채움만 다름(같은 집합의 두 부분집합)
    ax.scatter(P[train_idx, 0], P[train_idx, 1], s=70, color=PRIMARY, zorder=3)
    ax.scatter(P[test_idx, 0], P[test_idx, 1], s=78, facecolors=CANVAS,
               edgecolors=PRIMARY, linewidths=2.0, zorder=4)
    ax.text(-A - 0.2, B + 0.75, r"$D_{\mathrm{train}} \cup D_{\mathrm{test}}$",
            fontsize=26, color=INK, fontweight="bold")
    ax.scatter([1.15], [-B - 0.9], s=70, color=PRIMARY)
    ax.text(1.45, -B - 0.9, rf"$D_{{\mathrm{{train}}}}\ (n={n_train})$",
            fontsize=17, color=INK, va="center")
    ax.scatter([-3.0], [-B - 0.9], s=78, facecolors=CANVAS,
               edgecolors=PRIMARY, linewidths=2.0)
    ax.text(-2.7, -B - 0.9, rf"$D_{{\mathrm{{test}}}}\ (n={N - n_train})$",
            fontsize=17, color=INK, va="center")
    save(fig, "split")


def render_filter():
    fig, ax = base_ax()
    boundary(ax)
    # 조건 불만족: 회색 작은 점 / 만족(부분집합 S): 파란 큰 점
    ax.scatter(P[~mask_S, 0], P[~mask_S, 1], s=48, color=MUTED, alpha=0.55, zorder=2)
    ax.scatter(P[mask_S, 0], P[mask_S, 1], s=95, color=PRIMARY, zorder=4)
    # S를 감싸는 점선 경계
    cx, cy = P[mask_S].mean(axis=0)
    ax.add_patch(Ellipse((cx, cy), 3.3, 2.7, fill=False, edgecolor=PRIMARY,
                         linewidth=2.0, linestyle="--", zorder=3))
    ax.text(-A - 0.2, B + 0.75, r"$S \subset D$", fontsize=28,
            color=INK, fontweight="bold")
    ax.text(0, -B - 0.95, rf"$|S| = {n_S}$", fontsize=19, color=MUTED, ha="center")
    save(fig, "filter")


def save(fig, state):
    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / f"{state}.webp", format="webp", bbox_inches="tight",
                facecolor=CANVAS, dpi=100)
    plt.close(fig)
    print(f"rendered {state}.webp  (n_train={n_train}, n_test={N - n_train}, n_S={n_S})")


if __name__ == "__main__":
    render_whole()
    render_split()
    render_filter()
