#!/usr/bin/env python3
"""embedding-analogy — 임베딩 공간에서 "이동 방향에도 의미가 실린다" (content-schema §6.1).

§6(ai-link-embeddings)의 code 블록과 좌표를 100% 공유한다(가짜 그림 아님):
  king  = (0.99, 0.02)   man   = (0.02, 0.03)   woman = (0.01, 0.98)
  queen = (0.97, 0.95)   apple = (0.10, 0.55, 관계없는 단어)
  result = king - man + woman = (0.98, 0.97)  → queen 과 거리 0.022 (코드 출력과 일치)

상태(2~4개 권장):
  words   — 다섯 단어를 2D 지도 위 점으로. "위치 = 의미"의 밑그림.
  gender  — man→woman 이동(성별 축)과 king→queen 이동이 평행함을 강조.
            "이 방향으로 가면 성별이 바뀐다"는 이동의 의미를 눈으로.
  analogy — king 에서 (woman-man) 이동을 그대로 적용 → result 가 queen 에 착지.
            평행사변형으로 king-man+woman ≈ queen 을 완성.

렌더 도구: matplotlib (단순 2D 벡터 플롯 — math-track.md §5 renderer 허용, cosine-angle-states 와 동형).
프레임 안 텍스트는 ASCII 단어/기호만(한글 라벨은 index.json label/alt — 폰트 이슈 회피).
실행: python3 embedding-analogy.py  → ../frames/embedding-analogy/{state}.webp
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
# 착지 지점(result) 강조용 연한 블루 — 단일 블루 계열 내 톤 차이만 사용
PRIMARY_SOFT = "#5aa0e6"

OUT = Path(__file__).resolve().parent.parent / "frames" / "embedding-analogy"

# §6 code 블록과 동일 좌표 (진실 원천 공유)
VEC = {
    "king": np.array([0.99, 0.02]),
    "man": np.array([0.02, 0.03]),
    "woman": np.array([0.01, 0.98]),
    "queen": np.array([0.97, 0.95]),
    "apple": np.array([0.10, 0.55]),
}
RESULT = VEC["king"] - VEC["man"] + VEC["woman"]  # (0.98, 0.97)


def _base_axes(axis_labels: bool = False):
    fig, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    fig.patch.set_facecolor(CANVAS)
    ax.set_facecolor(CANVAS)
    # 연한 격자(지도 느낌)
    ax.set_xlim(-0.18, 1.18)
    ax.set_ylim(-0.18, 1.18)
    ax.set_aspect("equal")
    for g in (0.0, 0.5, 1.0):
        ax.axhline(g, color=MUTED, lw=0.8, alpha=0.25, zorder=0)
        ax.axvline(g, color=MUTED, lw=0.8, alpha=0.25, zorder=0)
    ax.axhline(0, color=MUTED, lw=1.2, alpha=0.5, zorder=1)
    ax.axvline(0, color=MUTED, lw=1.2, alpha=0.5, zorder=1)
    # 개념 축 라벨(ASCII) — 지도를 처음 소개하는 words 상태에만(벡터 상태에선 방해).
    if axis_labels:
        ax.text(1.16, 0.03, "royalty", fontsize=14, color=MUTED, ha="right", va="bottom", style="italic")
        ax.text(0.03, 1.16, "gender", fontsize=14, color=MUTED, ha="left", va="top", style="italic")
    return fig, ax


def _point(ax, name, color=INK, big=False):
    p = VEC[name]
    ax.scatter([p[0]], [p[1]], s=190 if big else 130, color=color, zorder=5,
               edgecolors=CANVAS, linewidths=1.8)
    # 라벨 위치 — 점 위/옆 살짝
    dy = 0.06 if p[1] < 0.9 else -0.08
    ax.text(p[0], p[1] + dy, name, fontsize=20, color=color,
            fontweight="bold", ha="center", va="bottom" if dy > 0 else "top", zorder=6)


def _move_arrow(ax, a, b, color, lw=3.0, label=None, dashed=False):
    ax.annotate("", xy=(b[0], b[1]), xytext=(a[0], a[1]),
                arrowprops=dict(arrowstyle="-|>", color=color, lw=lw,
                                mutation_scale=24,
                                linestyle="--" if dashed else "-"), zorder=4)
    if label:
        mid = (a + b) / 2
        ax.text(mid[0] + 0.05, mid[1], label, fontsize=16, color=color,
                fontweight="bold", ha="left", va="center", zorder=6)


def render_words():
    fig, ax = _base_axes(axis_labels=True)
    for name in ("king", "man", "woman", "queen"):
        _point(ax, name)
    _point(ax, "apple", color=MUTED)
    ax.axis("off")
    _save(fig, "words")


def render_gender():
    # apple 제외 — 성별 축 이야기에 방해. 네 단어만.
    fig, ax = _base_axes()
    for name in ("king", "man", "woman", "queen"):
        _point(ax, name)
    # 성별 이동 벡터: man→woman, king→queen (평행). 라벨은 화살표 왼쪽(빈 공간).
    _move_arrow(ax, VEC["man"], VEC["woman"], PRIMARY, lw=3.4)
    _move_arrow(ax, VEC["king"], VEC["queen"], PRIMARY_SOFT, lw=3.0, dashed=True)
    mid = (VEC["man"] + VEC["woman"]) / 2
    ax.text(mid[0] - 0.05, mid[1], "+gender", fontsize=17, color=PRIMARY,
            fontweight="bold", ha="right", va="center", zorder=6)
    ax.axis("off")
    _save(fig, "gender")


def render_analogy():
    fig, ax = _base_axes()
    for name in ("king", "man", "woman", "queen"):
        _point(ax, name)
    # 평행사변형: king 에서 (woman - man) 이동을 그대로 적용. 라벨은 화살표 왼쪽.
    _move_arrow(ax, VEC["man"], VEC["woman"], PRIMARY, lw=2.6, dashed=True)
    _move_arrow(ax, VEC["king"], RESULT, PRIMARY, lw=3.4)
    mid = (VEC["king"] + RESULT) / 2
    ax.text(mid[0] - 0.05, mid[1], "king - man + woman", fontsize=15, color=PRIMARY,
            fontweight="bold", ha="right", va="center", zorder=6)
    # 착지 지점 result (queen 위에 거의 겹침)
    ax.scatter([RESULT[0]], [RESULT[1]], s=340, facecolors="none",
               edgecolors=PRIMARY, linewidths=2.6, zorder=7)
    ax.text(RESULT[0] + 0.05, RESULT[1] + 0.03, "= result", fontsize=17,
            color=PRIMARY, fontweight="bold", ha="left", va="bottom", zorder=7)
    # 거리 주석(코드 출력과 일치) — 상단 중앙, 축 라벨과 충돌 없음
    d = float(np.linalg.norm(RESULT - VEC["queen"]))
    ax.text(0.5, 0.98, f"|result - queen| = {d:.3f}", transform=ax.transAxes,
            fontsize=15, color=MUTED, ha="center", va="top")
    ax.axis("off")
    _save(fig, "analogy")


def _save(fig, state):
    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / f"{state}.webp", format="webp", bbox_inches="tight",
                facecolor=CANVAS, dpi=100)
    plt.close(fig)
    print(f"rendered {state}.webp")


if __name__ == "__main__":
    render_words()
    render_gender()
    render_analogy()
    print(f"result = king - man + woman = {RESULT.tolist()}")
    print(f"|result - queen| = {np.linalg.norm(RESULT - VEC['queen']):.4f}")
