#!/usr/bin/env python3
"""information-surprise-states — 확률과 정보량(놀라움)의 반비례 3상태 프레임 (content-schema §6.1).

상태: p-100(확률 1.0, I=0) / p-050(확률 0.5, I=0.69) / p-001(확률 0.01, I=4.61).
좌측 = 사건의 확률 막대 p(x), 우측 = 그 사건의 정보량 막대 I(x) = -ln p(x) (nats).
세 상태에서 좌측 막대는 줄고 우측 막대는 커진다 — "확률이 큰데 왜 정보가 작나요?" 혼동 해소.
값은 전부 실제 계산값(-ln 1 = 0, -ln 0.5 = 0.6931, -ln 0.01 = 4.6052).

렌더 도구: matplotlib. 다중 상태 → bbox_inches 미사용, 고정 캔버스 1280x720 (스펙 §6.1).
실행: tools/viz/.venv/bin/python information-surprise-states.py
  → ../frames/information-surprise-states/{state}.webp
프레임 안 텍스트는 전부 영문/수식(한글 금지).
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

# SsenbAI math viz 팔레트 (tools/viz/DESIGN.md)
CANVAS = "#ffffff"
INK = "#1d1d1f"
PRIMARY = "#0066cc"
MUTED = "#86868b"
FAINT = "#d3d8e0"

OUT = Path(__file__).resolve().parent.parent / "frames" / "information-surprise-states"

STATES = {
    "p-100": {"p": 1.0, "title": "certain event", "sub": "\"the sun will rise tomorrow\""},
    "p-050": {"p": 0.5, "title": "coin flip", "sub": "\"the coin landed heads\""},
    "p-001": {"p": 0.01, "title": "rare event", "sub": "\"snow fell in midsummer\""},
}

I_MAX = 5.0  # 우측 축 공통 상한 (-ln 0.01 = 4.61이 최대)


def render(state: str, p: float, title: str, sub: str) -> None:
    info = float(-np.log(p)) + 0.0  # -0.0 → 0.0 (음수 0 표기 방지)

    fig, (axl, axr) = plt.subplots(1, 2, figsize=(12.8, 7.2), dpi=100)
    fig.patch.set_facecolor(CANVAS)
    fig.subplots_adjust(left=0.09, right=0.95, top=0.80, bottom=0.12, wspace=0.38)

    fig.suptitle(f"{title}   {sub}", fontsize=20, color=INK, fontweight="bold", y=0.95)
    fig.text(0.5, 0.865,
             rf"$I(x) = -\ln\, p(x)$   (surprise, in nats)     $-\ln\, {p:g} = {info:.2f}$",
             ha="center", fontsize=16, color=MUTED)

    # 좌측 — 확률 막대
    axl.set_facecolor(CANVAS)
    axl.bar([0], [p], width=0.5, color=PRIMARY, zorder=3)
    axl.text(0, p + 0.03, f"{p:.2f}", ha="center", va="bottom",
             fontsize=22, color=INK, fontweight="bold")
    axl.set_ylim(0, 1.12)
    axl.set_xlim(-0.7, 0.7)
    axl.set_xticks([0])
    axl.set_xticklabels(["event x"], fontsize=14, color=INK)
    axl.set_ylabel("probability  p(x)", fontsize=15, color=INK)
    axl.set_title("how likely?", fontsize=15, color=MUTED, pad=10)

    # 우측 — 정보량(놀라움) 막대
    axr.set_facecolor(CANVAS)
    if info > 0:
        axr.bar([0], [info], width=0.5, color=PRIMARY, zorder=3)
    else:
        # I = 0 — 높이 0: 바닥선만 강조
        axr.plot([-0.25, 0.25], [0, 0], color=PRIMARY, lw=4.0, zorder=3)
    axr.text(0, info + 0.14, f"{info:.2f} nats", ha="center", va="bottom",
             fontsize=22, color=PRIMARY, fontweight="bold")
    axr.set_ylim(0, I_MAX * 1.12)
    axr.set_xlim(-0.7, 0.7)
    axr.set_xticks([0])
    axr.set_xticklabels(["event x"], fontsize=14, color=INK)
    axr.set_ylabel(r"information  $I(x) = -\ln p(x)$", fontsize=15, color=INK)
    axr.set_title("how surprising?", fontsize=15, color=MUTED, pad=10)

    for ax in (axl, axr):
        for spine in ["top", "right"]:
            ax.spines[spine].set_visible(False)
        for spine in ["left", "bottom"]:
            ax.spines[spine].set_color(MUTED)
        ax.tick_params(colors=MUTED, labelsize=11)

    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / f"{state}.webp", format="webp", facecolor=CANVAS, dpi=100)
    plt.close(fig)
    print(f"rendered {state}.webp  (p = {p}, I = {info:.4f})")


if __name__ == "__main__":
    for name, cfg in STATES.items():
        render(name, cfg["p"], cfg["title"], cfg["sub"])
