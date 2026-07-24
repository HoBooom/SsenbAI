#!/usr/bin/env python3
"""mdp-five-pieces — MDP 다섯 조각 (S, A, P, R, gamma) 구조도, 정적 1상태 (content-schema §6.1).

가운데 MDP 튜플 박스 주변에 다섯 조각 박스를 배치하고, 각 조각에
미로·게임(바둑)·챗봇 예시를 한 줄씩(영문 ASCII) 연결한다.
단일 상태 → recenter + tight 저장 허용 (conversion-spec §3).

렌더: tools/viz/.venv/bin/python mdp-five-pieces.py → ../frames/mdp-five-pieces/main.webp
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve()
ROOT = HERE.parents[6]
sys.path.insert(0, str(ROOT / "tools" / "viz"))
from vizstyle import *  # noqa: E402,F403

OUT = HERE.parent.parent / "frames" / "mdp-five-pieces"
OUT.mkdir(parents=True, exist_ok=True)

W, H = 4.9, 1.28


def piece(ax, x, y, title, examples):
    ax.add_patch(Rectangle((x, y), W, H, facecolor="#ffffff", edgecolor=INK,
                           linewidth=2.4, zorder=2, joinstyle="miter"))
    ax.text(x + W / 2, y + H - 0.34, title, fontsize=16, color=PRIMARY,
            fontweight="bold", ha="center", va="center", zorder=3)
    ax.text(x + W / 2, y + 0.36, examples, fontsize=12, color=MUTED,
            ha="center", va="center", zorder=3)


def link(ax, p0, p1):
    ax.add_patch(FancyArrowPatch(p0, p1, arrowstyle="-", color=FAINT,
                                 linewidth=1.8, zorder=1))


if __name__ == "__main__":
    f, ax = fig(12.8, 7.2)

    # 가운데: MDP 튜플
    cw, ch = 4.6, 1.5
    cx, cy = -cw / 2, -ch / 2
    ax.add_patch(Rectangle((cx, cy), cw, ch, facecolor=PRIMARY_FILL, edgecolor=PRIMARY,
                           linewidth=3.0, zorder=2, joinstyle="miter"))
    ax.text(0, 0.32, "MDP", fontsize=22, color=PRIMARY, fontweight="bold",
            ha="center", va="center", zorder=3)
    ax.text(0, -0.32, r"$\mathcal{M} = (S,\ A,\ P,\ R,\ \gamma)$", fontsize=18,
            color=INK, ha="center", va="center", zorder=3)

    # 다섯 조각 배치: 위 2, 아래 2, 하단 중앙 1
    pos = {
        "S": (-6.4, 1.6),
        "A": (1.5, 1.6),
        "P": (-6.4, -2.9),
        "R": (1.5, -2.9),
        "G": (-W / 2, -4.85),
    }
    piece(ax, *pos["S"], r"$S$  —  states", "maze cell | go board | chat context")
    piece(ax, *pos["A"], r"$A$  —  actions", "move | next stone | next token")
    piece(ax, *pos["P"], r"$P(s'\mid s,a)$  —  transition", "how the world changes after a")
    piece(ax, *pos["R"], r"$R(s,a)$  —  reward", "+1 at goal | win or lose | thumbs-up")
    piece(ax, *pos["G"], r"$\gamma$  —  discount (0~1)", "how much the future counts now")

    # 연결선: 각 조각 → 중앙 박스
    link(ax, (pos["S"][0] + W - 0.6, pos["S"][1]), (-1.4, ch / 2))
    link(ax, (pos["A"][0] + 0.6, pos["A"][1]), (1.4, ch / 2))
    link(ax, (pos["P"][0] + W - 0.6, pos["P"][1] + H), (-1.4, -ch / 2))
    link(ax, (pos["R"][0] + 0.6, pos["R"][1] + H), (1.4, -ch / 2))
    link(ax, (0, pos["G"][1] + H), (0, -ch / 2))

    recenter(f, ax, pad=0.12)
    save(f, str(OUT / "main.webp"))
