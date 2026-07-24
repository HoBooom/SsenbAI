#!/usr/bin/env python3
"""next-token-temperature-states — 다음 토큰 분포와 temperature, 3상태 프레임 (content-schema §6.1).

상태: base(T = 1.0 — 원래 분포 [0.6, 0.3, 0.1])
      sharp(T = 0.5 — 더 날카로운 분포, 1등 토큰에 확률 집중)
      soft(T = 2.0 — 더 평평한 분포, 낮은 확률 토큰의 기회 증가)
학습 포인트: LLM 의 생성은 "정답 단어 하나 맞히기"가 아니라 다음 토큰
확률분포에서의 샘플링이고, temperature 는 그 분포의 모양을 바꾼다. (9.6 memo ②)

수치는 실측: p_T ∝ p^(1/T) 정규화 —
  T=0.5: [0.783, 0.196, 0.022]  /  T=2.0: [0.473, 0.334, 0.193]
본문 code 블록의 [0.6, 0.3, 0.1] 확률과 결속(문맥 예시는 프레임 한글 금지로 영어 문장).

렌더 도구: matplotlib(vizstyle). 다중 상태 — 고정 캔버스 1280x720(conversion-spec §6.1),
모든 상태 동일 limits. 프레임 안 한글 없음.
실행(레포 루트에서):
  tools/viz/.venv/bin/python _workspace/content/math/generative-ai-math/visualizations/src/next-token-temperature-states.py
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]  # SsenbAI/
sys.path.insert(0, str(ROOT / "tools" / "viz"))

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from vizstyle import CANVAS, FAINT, INK, MUTED, PRIMARY, PRIMARY_FILL

OUT = Path(__file__).resolve().parent.parent / "frames" / "next-token-temperature-states"
OUT.mkdir(parents=True, exist_ok=True)

TOKENS = ['"nice"', '"cloudy"', '"cold"']
P = np.array([0.6, 0.3, 0.1])

STATES = [
    ("base", 1.0, "T = 1.0 — the original distribution"),
    ("sharp", 0.5, "T = 0.5 — sharper: the top token dominates"),
    ("soft", 2.0, "T = 2.0 — flatter: rare tokens get a chance"),
]


def temp_probs(p, T):
    q = p ** (1.0 / T)
    return q / q.sum()


def render(state, T, title):
    q = temp_probs(P, T)

    f = plt.figure(figsize=(12.8, 7.2), dpi=100)
    f.patch.set_facecolor(CANVAS)
    ax = f.add_axes([0.13, 0.13, 0.74, 0.62])
    ax.set_facecolor(CANVAS)

    xs = np.arange(len(TOKENS))
    ax.bar(xs, q, width=0.56, color=PRIMARY_FILL, edgecolor=PRIMARY,
           linewidth=2.8, zorder=3)
    for x, v in zip(xs, q):
        ax.text(x, v + 0.03, f"{v:.2f}", ha="center", fontsize=17,
                color=INK, fontweight="bold")

    ax.set_xticks(xs)
    ax.set_xticklabels(TOKENS, fontsize=16, color=INK, fontweight="bold")
    ax.set_ylim(0, 1.0)
    ax.set_ylabel("probability of next token", fontsize=13.5, color=INK)
    for spine in ["top", "right"]:
        ax.spines[spine].set_visible(False)
    for spine in ["left", "bottom"]:
        ax.spines[spine].set_color(MUTED)
    ax.tick_params(colors=MUTED, labelsize=11)
    ax.grid(axis="y", color=FAINT, linewidth=0.8, alpha=0.6)

    f.text(0.5, 0.945, 'context:  "today the weather is ..."',
           ha="center", fontsize=19, color=INK, fontweight="bold")
    f.text(0.5, 0.885, title, ha="center", fontsize=17, color=PRIMARY,
           fontweight="bold")

    f.savefig(OUT / f"{state}.webp", format="webp", facecolor=CANVAS, dpi=100)
    plt.close(f)
    print("saved", state, np.round(q, 3))


if __name__ == "__main__":
    for name, T, title in STATES:
        render(name, T, title)
