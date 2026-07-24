#!/usr/bin/env python3
"""pg-formula-code-map — policy gradient 수식 ↔ 코드 대응 표, 정적 1상태 (content-schema §6.1).

위: 기대 기울기 공식, 아래: 본문 코드(10.3 손 예시)의 갱신 줄.
가운데 세 쌍의 박스가 기대값 E · 보상 R(a) · log-확률 기울기를 코드 조각에 1:1로 잇는다.
단일 상태 → recenter + tight 저장 허용 (conversion-spec §3).

렌더: tools/viz/.venv/bin/python pg-formula-code-map.py → ../frames/pg-formula-code-map/main.webp
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve()
ROOT = HERE.parents[6]
sys.path.insert(0, str(ROOT / "tools" / "viz"))
from vizstyle import *  # noqa: E402,F403

OUT = HERE.parent.parent / "frames" / "pg-formula-code-map"
OUT.mkdir(parents=True, exist_ok=True)

ROW_W, ROW_H = 4.6, 0.95
RIGHT_W = 6.6        # 코드 열은 더 넓게(문자열 길이)
GAP_X = 1.5          # math 열 ↔ code 열 사이 간격
LEFT_X = -ROW_W - GAP_X / 2 - 1.0
RIGHT_X = GAP_X / 2 - 1.0

ROWS = [
    (r"$\mathbb{E}_{a\sim\pi_\theta}[\ \cdot\ ]$", "for a in ...: grad += p[a]*(...)"),
    (r"$R(a)$", "reward[a]"),
    (r"$\nabla_\theta \log \pi_\theta(a\mid s)$", "onehot - p"),
]


def row_box(ax, x, y, text, mono=False, w=ROW_W):
    ax.add_patch(Rectangle((x, y), w, ROW_H, facecolor="#ffffff", edgecolor=INK,
                           linewidth=2.4, zorder=2, joinstyle="miter"))
    ax.text(x + w / 2, y + ROW_H / 2, text, ha="center", va="center",
            fontsize=13 if mono else 17, color=INK,
            family="monospace" if mono else None,
            fontweight="normal" if mono else "bold", zorder=3)


if __name__ == "__main__":
    f, ax = fig(12.8, 7.2)
    ax.set_aspect("auto")

    # 상단: 공식 전체
    ax.text(0, 3.35, r"$\nabla_\theta J(\theta) \;=\; \mathbb{E}_{a\sim\pi_\theta}"
                     r"\left[\, R(a)\, \nabla_\theta \log \pi_\theta(a\mid s) \,\right]$",
            ha="center", va="center", fontsize=21, color=PRIMARY, fontweight="bold", zorder=3)
    ax.text(0, 2.72, "math: expected gradient", ha="center", va="center",
            fontsize=12.5, color=MUTED, zorder=3)

    # 가운데: 세 쌍 대응
    ys = [1.35, 0.1, -1.15]
    for (mth, code), y in zip(ROWS, ys):
        row_box(ax, LEFT_X, y, mth)
        row_box(ax, RIGHT_X, y, code, mono=True, w=RIGHT_W)
        ax.add_patch(FancyArrowPatch((LEFT_X + ROW_W + 0.12, y + ROW_H / 2),
                                     (RIGHT_X - 0.12, y + ROW_H / 2),
                                     arrowstyle="<|-|>", mutation_scale=20,
                                     color=PRIMARY, linewidth=2.6, zorder=3))

    # 하단: 코드 전체 줄
    ax.text(0, -2.1, "code: same expectation, written as a sum", ha="center",
            va="center", fontsize=12.5, color=MUTED, zorder=3)
    ax.text(0, -2.7, "grad += p[a] * reward[a] * (onehot - p)", ha="center",
            va="center", fontsize=17, color=INK, family="monospace",
            fontweight="bold", zorder=3)

    recenter(f, ax, pad=0.14)
    save(f, str(OUT / "main.webp"))
