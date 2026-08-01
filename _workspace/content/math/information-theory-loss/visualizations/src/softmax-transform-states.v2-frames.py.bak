#!/usr/bin/env python3
"""softmax-transform-states — 점수(로짓) → 확률 변환 2상태 프레임 렌더 (content-schema §6.1).

상태: raw-scores(원시 점수 — 임의 실수, 음수 포함, 합이 1이 아님)
      probabilities(softmax 후 확률 — 전부 양수, 합이 1, 큰 점수가 더 크게 부풀려짐).

같은 로짓 z에 실제 softmax를 적용해 두 막대그래프를 그린다(가짜 데이터 아님).
막대 색: 최댓값(승자) = PRIMARY, 나머지 = MUTED — '승자독식' 성향을 눈으로.

렌더 도구: matplotlib (기하 Scene이 아닌 단순 막대 플롯 — math-track.md §5 renderer 허용).
실행: python3 softmax-transform-states.py  → ../frames/softmax-transform-states/{state}.webp
한글 금지(렌더 이미지 — 폰트 의존 제거).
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

OUT = Path(__file__).resolve().parent.parent / "frames" / "softmax-transform-states"

# 4개 클래스의 원시 점수(로짓) — 음수 하나 포함, 합이 1이 아님
Z = np.array([2.0, 1.0, 0.3, -1.0])
LABELS = ["class A", "class B", "class C", "class D"]


def softmax(z: np.ndarray) -> np.ndarray:
    e = np.exp(z - z.max())  # 안정화: 최댓값을 빼도 결과 동일
    return e / e.sum()


def bar_colors(values: np.ndarray) -> list:
    top = int(np.argmax(values))
    return [PRIMARY if i == top else MUTED for i in range(len(values))]


def style_axes(ax) -> None:
    for spine in ["top", "right"]:
        ax.spines[spine].set_visible(False)
    for spine in ["left", "bottom"]:
        ax.spines[spine].set_color(MUTED)
    ax.tick_params(colors=MUTED, labelsize=11)
    ax.axhline(0, color=INK, linewidth=1.0, zorder=1)


def render_raw() -> None:
    fig, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    fig.patch.set_facecolor(CANVAS)
    ax.set_facecolor(CANVAS)

    bars = ax.bar(LABELS, Z, color=bar_colors(Z), width=0.62, zorder=2)
    for rect, v in zip(bars, Z):
        off = 0.10 if v >= 0 else -0.10
        va = "bottom" if v >= 0 else "top"
        ax.text(rect.get_x() + rect.get_width() / 2, v + off, f"{v:+.1f}",
                ha="center", va=va, fontsize=14, color=INK, fontweight="bold")

    ax.set_title("raw scores (logits)", fontsize=22, color=INK,
                 fontweight="bold", pad=16)
    ax.text(0.5, 0.93, f"sum = {Z.sum():.1f}   (not 1, has negatives)",
            transform=ax.transAxes, ha="center", fontsize=16, color=MUTED)
    ax.set_ylabel("score", fontsize=13, color=INK)
    ax.set_ylim(-1.8, 2.9)
    style_axes(ax)

    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / "raw-scores.webp", format="webp", bbox_inches="tight",
                facecolor=CANVAS, dpi=100)
    plt.close(fig)
    print("rendered raw-scores.webp  (sum=%.4f)" % Z.sum())


def render_prob() -> None:
    p = softmax(Z)
    fig, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    fig.patch.set_facecolor(CANVAS)
    ax.set_facecolor(CANVAS)

    bars = ax.bar(LABELS, p, color=bar_colors(p), width=0.62, zorder=2)
    for rect, v in zip(bars, p):
        ax.text(rect.get_x() + rect.get_width() / 2, v + 0.015, f"{v:.2f}",
                ha="center", va="bottom", fontsize=14, color=INK, fontweight="bold")

    ax.set_title("softmax  ->  probabilities", fontsize=22, color=INK,
                 fontweight="bold", pad=16)
    ax.text(0.5, 0.93, f"sum = {p.sum():.2f}   (all positive, add up to 1)",
            transform=ax.transAxes, ha="center", fontsize=16, color=PRIMARY)
    ax.set_ylabel("probability", fontsize=13, color=INK)
    ax.set_ylim(0, 0.82)
    style_axes(ax)

    fig.savefig(OUT / "probabilities.webp", format="webp", bbox_inches="tight",
                facecolor=CANVAS, dpi=100)
    plt.close(fig)
    print("rendered probabilities.webp  (sum=%.4f, argmax=%d)"
          % (p.sum(), int(np.argmax(p))))


if __name__ == "__main__":
    render_raw()
    render_prob()
