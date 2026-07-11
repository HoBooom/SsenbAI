#!/usr/bin/env python3
"""cosine-angle-states — 코사인 유사도는 각도가 결정, 길이는 무관 (content-schema §6.1).

상태:
  same      — 같은 방향, 길이 다름 (b = 1.5a) → cos = +1.00
  orthogonal— 직각 (서로 무관한 방향)          → cos =  0.00
  opposite  — 정반대 방향 (b = -1.5a)          → cos = -1.00

세 상태 모두 기준 벡터 a = (3, 1)은 그대로 두고, 비교 벡터 b의 "방향"만 바꾼다.
b의 길이는 늘 a의 1.5배로 고정해 "길이가 달라도 cos는 각도만으로 정해진다"를 눈으로 보인다.
모든 cos 값은 a·b / (|a||b|)를 실제로 계산한 결과(가짜 라벨 아님).

렌더 도구: matplotlib (기하 Scene 아닌 단순 벡터 플롯 — math-track.md §5 renderer 허용).
프레임 안에 한글 텍스트를 넣지 않는다(폰트 이슈 — 숫자·기호만, 한글 라벨은 index.json label/alt).
실행: python3 cosine-angle-states.py  → ../frames/cosine-angle-states/{state}.webp
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Arc

# SsenbAI math viz 팔레트 (design.md / apple-design-system 정합 — math-track.md §5)
CANVAS = "#ffffff"
INK = "#1d1d1f"
PRIMARY = "#0066cc"
MUTED = "#86868b"

OUT = Path(__file__).resolve().parent.parent / "frames" / "cosine-angle-states"

A = np.array([3.0, 1.0])  # 기준 벡터 — 세 상태 공통
STATES = {
    "same": np.array([4.5, 1.5]),       # 1.5 * A  → 같은 방향
    "orthogonal": np.array([-1.5, 4.5]),  # A 에 수직  → 직각
    "opposite": np.array([-4.5, -1.5]),   # -1.5 * A → 정반대
}


def cosine(u: np.ndarray, v: np.ndarray) -> float:
    return float(u @ v / (np.linalg.norm(u) * np.linalg.norm(v)))


def arrow(ax, vec, color, label):
    ax.annotate("", xy=(vec[0], vec[1]), xytext=(0, 0),
                arrowprops=dict(arrowstyle="-|>", color=color, lw=3.0,
                                mutation_scale=26), zorder=4)
    # 라벨: 화살표 끝 살짝 바깥
    off = vec / (np.linalg.norm(vec) + 1e-9) * 0.55
    ax.text(vec[0] + off[0], vec[1] + off[1], label, fontsize=24,
            color=color, fontweight="bold", ha="center", va="center", zorder=5)


def render(state: str, b: np.ndarray) -> None:
    cos = cosine(A, b)
    ang_a = np.degrees(np.arctan2(A[1], A[0]))
    ang_b = np.degrees(np.arctan2(b[1], b[0]))
    theta = abs(((ang_b - ang_a) + 180) % 360 - 180)  # 0~180 사이 각도

    fig, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    fig.patch.set_facecolor(CANVAS)
    ax.set_facecolor(CANVAS)

    # 원점 좌표축(연한 회색)
    ax.axhline(0, color=MUTED, lw=1.0, alpha=0.5, zorder=1)
    ax.axvline(0, color=MUTED, lw=1.0, alpha=0.5, zorder=1)

    # 두 벡터 (a = INK 기준, b = PRIMARY 비교 — 단일 블루 액센트 원칙)
    arrow(ax, A, INK, "a")
    arrow(ax, b, PRIMARY, "b")

    # 두 벡터 사이 각도 호
    if theta > 1.0:
        ax.add_patch(Arc((0, 0), 2.4, 2.4, angle=0, theta1=min(ang_a, ang_b),
                         theta2=max(ang_a, ang_b), color=MUTED, lw=2.0, zorder=3))
        mid = np.radians((ang_a + ang_b) / 2)
        ax.text(1.7 * np.cos(mid), 1.7 * np.sin(mid), f"{theta:.0f}°",
                fontsize=17, color=MUTED, ha="center", va="center", zorder=3)

    # cos 값 — 우상단 크게(학습 포인트). 벡터 b가 좌상단으로 향하는 상태와 겹치지 않게 우측 정렬.
    ax.text(0.97, 0.94, f"cos = {cos:+.2f}", transform=ax.transAxes,
            fontsize=26, color=PRIMARY, fontweight="bold", ha="right")
    ax.text(0.97, 0.86, f"angle = {theta:.0f}°", transform=ax.transAxes,
            fontsize=17, color=MUTED, ha="right")

    ax.set_xlim(-6.2, 6.2)
    ax.set_ylim(-3.4, 5.6)
    ax.set_aspect("equal")
    ax.axis("off")

    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / f"{state}.webp", format="webp", bbox_inches="tight",
                facecolor=CANVAS, dpi=100)
    plt.close(fig)
    print(f"rendered {state}.webp  (b={b.tolist()}, cos={cos:+.4f}, angle={theta:.1f})")


if __name__ == "__main__":
    for name, b in STATES.items():
        render(name, b)
