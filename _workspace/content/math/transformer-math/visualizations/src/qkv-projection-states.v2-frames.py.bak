#!/usr/bin/env python3
"""qkv-projection-states — 하나의 토큰 벡터가 W_Q·W_K·W_V로 갈라지는 3상태 프레임 (content-schema §6.1).

상태: query(Q로 투영) / key(K로 투영) / value(V로 투영).
같은 입력 벡터 x 에 세 개의 다른 가중치 행렬을 곱해(실제 행렬-벡터 곱) 서로 다른 방향의
출력 벡터 Q, K, V 가 나오는 것을 보인다(가짜 좌표 아님 — W @ x 로 계산).

렌더 도구: matplotlib (Manim 미설치 — 단순 2D 화살표 다이어그램, math-track.md §5 renderer 허용).
단일 블루 원칙: 활성 상태의 출력 벡터만 PRIMARY, 나머지 두 투영은 MUTED 유령선으로.
실행: python3 qkv-projection-states.py  → ../frames/qkv-projection-states/{state}.webp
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

OUT = Path(__file__).resolve().parent.parent / "frames" / "qkv-projection-states"

# 입력 토큰 벡터(2D — 그릴 수 있게 축소한 임베딩 한 개)
X = np.array([2.0, 1.0])

# 세 개의 학습되는 가중치 행렬(예시로 고정) — 같은 x 를 서로 다른 방향으로 보낸다
W = {
    "query": np.array([[0.2, 0.3], [0.4, 1.4]]),
    "key": np.array([[-0.8, -0.3], [0.5, 0.9]]),
    "value": np.array([[1.0, 0.4], [-0.6, -0.8]]),
}
OUT_VEC = {name: M @ X for name, M in W.items()}

META = {
    "query": {"letter": "Q", "role": "Query  (what am I looking for?)", "wname": "W_Q"},
    "key": {"letter": "K", "role": "Key  (what tag do I carry?)", "wname": "W_K"},
    "value": {"letter": "V", "role": "Value  (what do I hand over?)", "wname": "W_V"},
}
ORDER = ["query", "key", "value"]


def draw_arrow(ax, vec, color, lw, label=None, ls="-", alpha=1.0, headw=0.28, fs=19):
    ax.annotate(
        "", xy=(vec[0], vec[1]), xytext=(0, 0),
        arrowprops=dict(arrowstyle="-|>", color=color, lw=lw, ls=ls, alpha=alpha,
                        mutation_scale=22, shrinkA=0, shrinkB=0),
        zorder=5,
    )
    if label:
        off = 0.16 * np.sign(vec) + np.array([0.0, 0.05])
        ax.text(vec[0] + off[0], vec[1] + off[1], label, color=color,
                fontsize=fs, fontweight="bold", zorder=6,
                ha="left" if vec[0] >= 0 else "right",
                va="bottom" if vec[1] >= 0 else "top")


def render(active: str) -> None:
    fig, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    fig.patch.set_facecolor(CANVAS)
    ax.set_facecolor(CANVAS)

    lim = 3.2
    # 좌표축(옅은 십자선)
    ax.axhline(0, color=MUTED, lw=0.8, alpha=0.5, zorder=0)
    ax.axvline(0, color=MUTED, lw=0.8, alpha=0.5, zorder=0)

    # 입력 토큰 벡터 x — 항상 INK로 굵게(모든 상태의 공통 출발점)
    draw_arrow(ax, X, INK, 3.0, label="x", fs=20)
    ax.text(X[0] + 0.05, X[1] - 0.32, "input token", color=INK, fontsize=12,
            style="italic", zorder=6)

    # 비활성 두 투영은 옅은 유령선(같은 x가 다른 곳으로도 갈 수 있음을 암시)
    for name in ORDER:
        if name == active:
            continue
        draw_arrow(ax, OUT_VEC[name], MUTED, 1.4, ls=(0, (4, 3)), alpha=0.55,
                   label=META[name]["letter"], fs=14)

    # 활성 투영 — PRIMARY 굵게
    m = META[active]
    draw_arrow(ax, OUT_VEC[active], PRIMARY, 3.2, label=m["letter"], fs=24)

    # 제목·설명 텍스트(상단)
    ax.text(0.02, 0.96, f"State: {m['letter']}  —  {m['role']}",
            transform=ax.transAxes, fontsize=19, color=PRIMARY, fontweight="bold")
    v = OUT_VEC[active]
    ax.text(0.02, 0.895, f"{m['letter']} = {m['wname']} x   →   "
            f"[{v[0]:.2f}, {v[1]:.2f}]",
            transform=ax.transAxes, fontsize=14, color=MUTED)
    ax.text(0.02, 0.045, "same input x  ·  three learned matrices  ·  three roles",
            transform=ax.transAxes, fontsize=12, color=MUTED, style="italic")

    ax.set_xlim(-lim, lim)
    ax.set_ylim(-lim, lim)
    ax.set_aspect("equal")
    for spine in ["top", "right", "left", "bottom"]:
        ax.spines[spine].set_visible(False)
    ax.set_xticks([])
    ax.set_yticks([])

    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / f"{active}.webp", format="webp", bbox_inches="tight",
                facecolor=CANVAS, dpi=100)
    plt.close(fig)
    print(f"rendered {active}.webp  ->  {m['letter']} = [{v[0]:.2f}, {v[1]:.2f}]")


if __name__ == "__main__":
    for name in ORDER:
        render(name)
