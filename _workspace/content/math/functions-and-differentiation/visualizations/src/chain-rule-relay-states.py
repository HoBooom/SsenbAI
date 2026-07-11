#!/usr/bin/env python3
"""chain-rule-relay-states — 연쇄법칙 민감도 릴레이 3상태 프레임 렌더 (content-schema §6.1).

빵 공장 릴레이: 밀가루(x) -> 반죽(u) -> 빵(y).
각 단계의 민감도(미분값)를 곱하면 전체 민감도가 된다.
  g'(x) = 2  (밀가루 1 -> 반죽 2)
  f'(u) = 3  (반죽 1 -> 빵 3)
  전체 = f'(u) * g'(x) = 3 * 2 = 6

상태: stage1(x->u, x2) / stage2(u->y, x3) / total(x->y, x6).
입력의 작은 변화(Δ=1 단위 점)가 단계를 거치며 1 -> 2 -> 6 으로 증폭되는 것을
'단위 점 개수'로 시각화한다(실제 곱셈 계산 기반, 가짜 데이터 아님).

한글 없음 — 숫자/기호(x,u,y)/화살표/× 만 사용.
렌더 도구: matplotlib (단순 다이어그램 — math-track.md §5 renderer 허용).
실행: python3 chain-rule-relay-states.py  → ../frames/chain-rule-relay-states/{state}.webp
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Circle

# SsenbAI math viz 팔레트 (design.md / apple-design-system 정합 — math-track.md §5)
CANVAS = "#ffffff"
INK = "#1d1d1f"
PRIMARY = "#0066cc"
MUTED = "#86868b"
FAINT = "#d2d2d7"  # 비활성 요소(단일 블루 원칙 유지 — 회색 계열만 보조)

OUT = Path(__file__).resolve().parent.parent / "frames" / "chain-rule-relay-states"

# 노드: (letter, x중심). 밀가루 x -> 반죽 u -> 빵 y.
NODES = [("x", 2.4), ("u", 6.0), ("y", 9.6)]
NODE_Y = 5.4
NODE_W, NODE_H = 1.7, 1.15

# 각 노드에 도달하는 변화량(단위 점 개수): Δx=1, Δu=2, Δy=6.
DELTA = {"x": 1, "u": 2, "y": 6}

# 단계별 민감도(미분값) 배지.
EDGE1 = {"mid": 4.2, "label": r"$g'(x)=2$", "mult": r"$\times 2$"}
EDGE2 = {"mid": 7.8, "label": r"$f'(u)=3$", "mult": r"$\times 3$"}

# 상태 정의: 어떤 단계가 활성인지, 상단 진행 배지, 하단 공식.
STATES = {
    "stage1": {
        "active_nodes": {"x", "u"},
        "active_edges": {1},
        "badge": "1 / 2",
        "formula": r"$\Delta x = 1 \;\;\longrightarrow\;\; \Delta u = 1 \times 2 = 2$",
    },
    "stage2": {
        "active_nodes": {"u", "y"},
        "active_edges": {2},
        "badge": "2 / 2",
        "formula": r"$\Delta u = 2 \;\;\longrightarrow\;\; \Delta y = 2 \times 3 = 6$",
    },
    "total": {
        "active_nodes": {"x", "u", "y"},
        "active_edges": {1, 2},
        "badge": r"$\times 2 \cdot \times 3 = \times 6$",
        "formula": r"$\dfrac{dy}{dx} = f'(u)\,g'(x) = 3 \times 2 = 6$",
    },
}


def draw_dots(ax, cx, count, active):
    """노드 아래에 변화량(count)만큼 단위 점을 세로로 쌓아 증폭을 시각화."""
    color = PRIMARY if active else FAINT
    top = NODE_Y - NODE_H / 2 - 0.45
    for i in range(count):
        row, col = divmod(i, 3)          # 한 줄에 최대 3개
        n_in_row = min(3, count - row * 3)
        x0 = cx - (n_in_row - 1) * 0.28 / 1 - 0  # 가운데 정렬
        x0 = cx - (n_in_row - 1) * 0.28
        cx_dot = x0 + col * 0.56
        cy_dot = top - row * 0.5
        ax.add_patch(Circle((cx_dot, cy_dot), 0.16, facecolor=color,
                             edgecolor="none", zorder=5))


def render(state: str, cfg: dict) -> None:
    fig, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    fig.patch.set_facecolor(CANVAS)
    ax.set_facecolor(CANVAS)
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 8)
    ax.axis("off")

    # 상단 진행 배지 (오른쪽 위)
    ax.text(11.7, 7.5, cfg["badge"], ha="right", va="center", fontsize=20,
            color=PRIMARY, fontweight="bold")

    # 엣지(화살표) — 노드보다 먼저 그려 노드가 위에 오도록
    edges = [(1, NODES[0], NODES[1], EDGE1), (2, NODES[1], NODES[2], EDGE2)]
    for eid, (l1, x1), rest in [(e[0], e[1], (e[2], e[3])) for e in edges]:
        (_, x2), edge = rest
        active = eid in cfg["active_edges"]
        col = PRIMARY if active else FAINT
        lw = 3.2 if active else 1.8
        arr = FancyArrowPatch(
            (x1 + NODE_W / 2, NODE_Y), (x2 - NODE_W / 2, NODE_Y),
            arrowstyle="-|>", mutation_scale=26, lw=lw, color=col, zorder=2,
        )
        ax.add_patch(arr)
        # 민감도 배지(작은 원 안에 ×n)
        badge_col = PRIMARY if active else MUTED
        ax.add_patch(Circle((edge["mid"], NODE_Y + 0.9), 0.5, facecolor=CANVAS,
                             edgecolor=badge_col, lw=2.2, zorder=3))
        ax.text(edge["mid"], NODE_Y + 0.9, edge["mult"], ha="center", va="center",
                fontsize=17, color=badge_col, fontweight="bold", zorder=4)
        # 미분값 라벨(배지 위)
        ax.text(edge["mid"], NODE_Y + 1.85, edge["label"], ha="center", va="center",
                fontsize=15, color=badge_col)

    # 노드(박스 + 글자) + 변화량 점
    for letter, cx in NODES:
        active = letter in cfg["active_nodes"]
        edge_col = PRIMARY if active else FAINT
        text_col = INK if active else MUTED
        box = FancyBboxPatch(
            (cx - NODE_W / 2, NODE_Y - NODE_H / 2), NODE_W, NODE_H,
            boxstyle="round,pad=0.02,rounding_size=0.18",
            facecolor=CANVAS, edgecolor=edge_col, lw=2.6, zorder=4,
        )
        ax.add_patch(box)
        ax.text(cx, NODE_Y, f"${letter}$", ha="center", va="center",
                fontsize=30, color=text_col, fontweight="bold", zorder=5)
        # 변화량 점(증폭 시각화)
        draw_dots(ax, cx, DELTA[letter], active)
        # 변화량 수치 라벨
        dc = PRIMARY if active else FAINT
        ax.text(cx, NODE_Y - NODE_H / 2 - 2.15, rf"$\Delta {letter} = {DELTA[letter]}$",
                ha="center", va="center", fontsize=16, color=dc)

    # 하단 공식 스트립
    ax.add_patch(FancyBboxPatch(
        (1.3, 0.55), 9.4, 1.0, boxstyle="round,pad=0.02,rounding_size=0.12",
        facecolor="#f5f5f7", edgecolor="none", zorder=1))
    ax.text(6.0, 1.05, cfg["formula"], ha="center", va="center",
            fontsize=21, color=INK, zorder=2)

    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / f"{state}.webp", format="webp", bbox_inches="tight",
                facecolor=CANVAS, dpi=100)
    plt.close(fig)
    print(f"rendered {state}.webp  (active_edges={cfg['active_edges']})")


if __name__ == "__main__":
    for name, cfg in STATES.items():
        render(name, cfg)
