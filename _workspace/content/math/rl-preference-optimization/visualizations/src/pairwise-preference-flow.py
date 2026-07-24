#!/usr/bin/env python3
"""pairwise-preference-flow — 쌍 비교 선호 데이터 흐름, 정적 1상태 (content-schema §6.1).

하나의 프롬프트에서 답변 A와 B가 나뉘고, 사람이 A를 선택해
chosen/rejected 라벨이 붙어 학습 데이터가 되는 흐름.
단일 상태 → recenter + tight 저장 허용 (conversion-spec §3).

렌더: tools/viz/.venv/bin/python pairwise-preference-flow.py → ../frames/pairwise-preference-flow/main.webp
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve()
ROOT = HERE.parents[6]
sys.path.insert(0, str(ROOT / "tools" / "viz"))
from vizstyle import *  # noqa: E402,F403

OUT = HERE.parent.parent / "frames" / "pairwise-preference-flow"
OUT.mkdir(parents=True, exist_ok=True)


def box(ax, x, y, w, h, lines, edge=INK, face="#ffffff", tcol=INK, lw=2.4, fs=16):
    ax.add_patch(Rectangle((x, y), w, h, facecolor=face, edgecolor=edge, linewidth=lw,
                           zorder=2, joinstyle="miter"))
    n = len(lines)
    for i, (t, kw) in enumerate(lines):
        yy = y + h * (n - i - 0.5) / n
        ax.text(x + w / 2, yy, t, ha="center", va="center", zorder=3,
                fontsize=kw.get("fs", fs), color=kw.get("c", tcol),
                fontweight=kw.get("w", "bold"))


def arr(ax, p0, p1, color=INK, lw=2.6, rad=0.0):
    ax.add_patch(FancyArrowPatch(p0, p1, arrowstyle="-|>", mutation_scale=22,
                                 color=color, linewidth=lw,
                                 connectionstyle=f"arc3,rad={rad}", zorder=1))


if __name__ == "__main__":
    f, ax = fig(12.8, 7.2)
    ax.set_aspect("auto")

    # 1) 프롬프트
    box(ax, -1.9, 4.2, 3.8, 1.0, [("prompt  x", {})])
    # 2) 두 답변
    box(ax, -5.6, 2.1, 4.0, 1.1, [("answer  A", {"c": PRIMARY})],
        edge=PRIMARY, face=PRIMARY_FILL, lw=2.8)
    box(ax, 1.6, 2.1, 4.0, 1.1, [("answer  B", {"c": MUTED})], edge=MUTED)
    arr(ax, (-0.85, 4.2), (-3.1, 3.2))
    arr(ax, (0.85, 4.2), (3.1, 3.2))
    # 3) 사람 비교
    box(ax, -2.3, 0.0, 4.6, 1.05, [("human judge:  A  >  B", {})])
    arr(ax, (-3.1, 2.1), (-1.1, 1.05))
    arr(ax, (3.1, 2.1), (1.1, 1.05))
    # 4) 라벨 부착
    ax.text(-3.6, 1.62, "chosen", ha="center", va="center", fontsize=15,
            color=PRIMARY, fontweight="bold", zorder=4)
    ax.text(3.6, 1.62, "rejected", ha="center", va="center", fontsize=15,
            color=MUTED, fontweight="bold", zorder=4)
    # 5) 학습 데이터
    box(ax, -3.4, -2.15, 6.8, 1.05,
        [("training pair  (x,  chosen,  rejected)", {"fs": 15})])
    arr(ax, (0, 0.0), (0, -1.1))
    ax.text(4.0, -0.55, "no absolute score,\nonly a comparison", ha="left",
            va="center", fontsize=13, color=MUTED, zorder=4)

    recenter(f, ax, pad=0.14)
    save(f, str(OUT / "main.webp"))
