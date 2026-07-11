#!/usr/bin/env python3
"""multi-head-pattern-states — multi-head attention 두 head의 패턴 대비 (content-schema §6.1).

같은 문장 하나에 대해, d_model=4 임베딩을 앞 2차원(head 1)과 뒤 2차원(head 2)으로
쪼갠 뒤 각 head가 독립적으로 계산하는 attention weight 히트맵을 렌더한다.
- head 1 = 앞 2차원(위치 성분: cos/sin 위치 인코딩) → 인접 토큰에 집중하는 '국소' 패턴.
- head 2 = 뒤 2차원(의미 성분: 개체/행위 그룹) → 멀리 떨어진 의미 짝에 집중하는 '의미' 패턴.
같은 X를 쓰되 head마다 보는 차원이 달라 자연히 서로 다른 패턴이 나온다(작위 아님).

상태: head-1(국소) / head-2(의미). 2개 프레임 — GIF 금지, 개별 webp.
렌더 도구: matplotlib (단순 히트맵 — math-track.md §5 renderer 허용).
실행: python3 multi-head-pattern-states.py  → ../frames/multi-head-pattern-states/{state}.webp
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
import numpy as np

# SsenbAI math viz 팔레트 (design.md / apple-design-system 정합 — math-track.md §5)
CANVAS = "#ffffff"
INK = "#1d1d1f"
PRIMARY = "#0066cc"
MUTED = "#86868b"

# 단일 블루 시퀀셜 컬러맵 (화이트 → PRIMARY) — 단일 블루 액센트 원칙
BLUE_CMAP = LinearSegmentedColormap.from_list("ssenb_blue", ["#ffffff", PRIMARY])

OUT = Path(__file__).resolve().parent.parent / "frames" / "multi-head-pattern-states"

# 6개 토큰의 예시 문장 (한글 금지 — 영문 라벨)
TOKENS = ["The", "cat", "sat", "then", "it", "slept"]
N = len(TOKENS)

# d_model=4 임베딩 X.
#   dims 0,1 = 위치 성분  [cos(w*i), sin(w*i)],  w=0.6 (0..5 구간에서 단조 감소 → 깔끔한 국소 밴드)
#   dims 2,3 = 의미 성분  개체 그룹 {cat, it} / 행위 그룹 {sat, slept} / 기능어 {The, then}
W_POS = 0.6
AMP_POS = 2.4   # 위치 성분 진폭 — 국소 밴드를 또렷하게(softmax 온도 조절 효과)
AMP_SEM = 2.4   # 의미 성분 진폭 — 개체/행위 블록을 또렷하게
pos = AMP_POS * np.array([[np.cos(W_POS * i), np.sin(W_POS * i)] for i in range(N)])
sem = AMP_SEM * np.array([
    [0.30, 0.30],   # The   (function word)
    [1.00, 0.10],   # cat   (entity)
    [0.10, 1.00],   # sat   (action)
    [0.35, 0.35],   # then  (function word)
    [0.95, 0.15],   # it    (entity — cat과 정렬)
    [0.15, 0.95],   # slept (action — sat와 정렬)
])
X = np.concatenate([pos, sem], axis=1)   # (6, 4)

D_HEAD = 2


def softmax_rows(s: np.ndarray) -> np.ndarray:
    s = s - s.max(axis=1, keepdims=True)
    e = np.exp(s)
    return e / e.sum(axis=1, keepdims=True)


def head_attention(x_head: np.ndarray) -> np.ndarray:
    # Q=K=x_head (W_Q=W_K=I인 최소 형태), scaled dot-product
    scores = x_head @ x_head.T / np.sqrt(D_HEAD)
    return softmax_rows(scores)


STATES = {
    "head-1": {"cols": (0, 2), "note": "head 1  |  dims 0-1 (position)"},
    "head-2": {"cols": (2, 4), "note": "head 2  |  dims 2-3 (meaning)"},
}


def render(state: str, cols: tuple, note: str) -> None:
    attn = head_attention(X[:, cols[0]:cols[1]])   # (6, 6) attention weights

    fig, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    fig.patch.set_facecolor(CANVAS)
    ax.set_facecolor(CANVAS)

    im = ax.imshow(attn, cmap=BLUE_CMAP, vmin=0.0, vmax=1.0, aspect="equal")

    # 각 셀에 attention weight 값 표기 (진한 칸은 흰 글씨)
    for i in range(N):
        for j in range(N):
            v = attn[i, j]
            ax.text(j, i, f"{v:.2f}", ha="center", va="center", fontsize=12,
                    color=("#ffffff" if v > 0.5 else INK))

    ax.set_xticks(range(N))
    ax.set_yticks(range(N))
    ax.set_xticklabels(TOKENS, fontsize=13, color=INK)
    ax.set_yticklabels(TOKENS, fontsize=13, color=INK)
    ax.set_xlabel("key (attended to)", fontsize=13, color=MUTED)
    ax.set_ylabel("query (from)", fontsize=13, color=MUTED)

    ax.set_title(note, fontsize=20, color=PRIMARY, fontweight="bold", pad=16)
    ax.tick_params(length=0)
    for spine in ax.spines.values():
        spine.set_visible(False)

    cbar = fig.colorbar(im, ax=ax, fraction=0.046, pad=0.03)
    cbar.set_label("attention weight", fontsize=11, color=MUTED)
    cbar.outline.set_visible(False)
    cbar.ax.tick_params(colors=MUTED, labelsize=9)

    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / f"{state}.webp", format="webp", bbox_inches="tight",
                facecolor=CANVAS, dpi=100)
    plt.close(fig)
    # 콘솔에 실제 수치 출력 — 저작 시 해설/축 대조용
    print(f"=== {state} ({note}) ===")
    np.set_printoptions(precision=2, suppress=True)
    print(attn)


if __name__ == "__main__":
    for name, cfg in STATES.items():
        render(name, cfg["cols"], cfg["note"])
