#!/usr/bin/env python3
"""positional-encoding-frequency-states — PE 주파수 3상태 프레임 렌더 (content-schema §6.1).

상태:
  high-freq (낮은 차원 인덱스) — 빠르게 진동하는 고주파 사인파
  low-freq  (높은 차원 인덱스) — 느리게 진동하는 저주파 사인파
  combined  (여러 주파수 겹침) — 위치마다 고유한 패턴(지문)이 생김

x축 = 위치(position), y축 = PE 값. 실제 PE 공식으로 계산(가짜 데이터 아님):
  PE(pos, 2i) = sin( pos / 10000^(2i/d) )
차원 인덱스 i가 커질수록 분모가 커져(=주파수가 낮아져) 파형이 느려진다.

렌더 도구: matplotlib (기하 Scene이 아닌 단순 플롯 — math-track.md §5 renderer 허용).
실행: python3 positional-encoding-frequency-states.py
  → ../frames/positional-encoding-frequency-states/{state}.webp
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

OUT = Path(__file__).resolve().parent.parent / "frames" / "positional-encoding-frequency-states"

D_MODEL = 64
POS = np.linspace(0, 50, 500)   # 위치 0~50 (연속 곡선용 촘촘한 표본)

# 차원 쌍 인덱스 i → 각 위치에서의 sin 파형
def pe_sin(pos: np.ndarray, i: int) -> np.ndarray:
    denom = 10000 ** (2 * i / D_MODEL)
    return np.sin(pos / denom)


def wavelength(i: int) -> float:
    return float(2 * np.pi * 10000 ** (2 * i / D_MODEL))


I_HIGH = 0    # 낮은 차원 인덱스 → 파장 ≈ 6.3  (고주파)
I_MID = 4     # 중간
I_LOW = 12    # 높은 차원 인덱스 → 파장 ≈ 198  (저주파)


def base_axes():
    fig, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    fig.patch.set_facecolor(CANVAS)
    ax.set_facecolor(CANVAS)
    ax.axhline(0, color=MUTED, linewidth=0.9, alpha=0.6, zorder=0)
    ax.set_xlim(0, 50)
    ax.set_ylim(-1.25, 1.35)
    ax.set_xlabel("position (which token slot)", fontsize=13, color=INK)
    ax.set_ylabel("PE value", fontsize=13, color=INK)
    for spine in ["top", "right"]:
        ax.spines[spine].set_visible(False)
    for spine in ["left", "bottom"]:
        ax.spines[spine].set_color(MUTED)
    ax.tick_params(colors=MUTED, labelsize=10)
    return fig, ax


def save(fig, state: str) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / f"{state}.webp", format="webp", bbox_inches="tight",
                facecolor=CANVAS, dpi=100)
    plt.close(fig)
    print(f"rendered {state}.webp")


def render_high():
    fig, ax = base_axes()
    ax.plot(POS, pe_sin(POS, I_HIGH), color=PRIMARY, linewidth=2.4, zorder=3)
    ax.text(0.03, 0.94, f"low dim index  (i = {I_HIGH})", transform=ax.transAxes,
            fontsize=20, color=PRIMARY, fontweight="bold")
    ax.text(0.03, 0.87, f"fast wave  ~  wavelength {wavelength(I_HIGH):.1f} positions",
            transform=ax.transAxes, fontsize=14, color=MUTED)
    save(fig, "high-freq")


def render_low():
    fig, ax = base_axes()
    ax.plot(POS, pe_sin(POS, I_LOW), color=PRIMARY, linewidth=2.4, zorder=3)
    ax.text(0.03, 0.94, f"high dim index  (i = {I_LOW})", transform=ax.transAxes,
            fontsize=20, color=PRIMARY, fontweight="bold")
    ax.text(0.03, 0.87, f"slow wave  ~  wavelength {wavelength(I_LOW):.0f} positions",
            transform=ax.transAxes, fontsize=14, color=MUTED)
    save(fig, "low-freq")


def render_combined():
    fig, ax = base_axes()
    # 여러 주파수를 겹쳐 그림 — 단일 블루 원칙: 굵기/투명도로만 구분
    ax.plot(POS, pe_sin(POS, I_HIGH), color=PRIMARY, linewidth=2.2, alpha=0.95, zorder=4)
    ax.plot(POS, pe_sin(POS, I_MID), color=PRIMARY, linewidth=2.0, alpha=0.55, zorder=3)
    ax.plot(POS, pe_sin(POS, I_LOW), color=PRIMARY, linewidth=2.0, alpha=0.30, zorder=2)

    # 한 위치(지문)를 세로선 + 점으로 강조
    p_mark = 12.0
    ax.axvline(p_mark, color=INK, linewidth=1.3, linestyle="--", alpha=0.75, zorder=5)
    for i, a in [(I_HIGH, 0.95), (I_MID, 0.55), (I_LOW, 0.30)]:
        y = float(pe_sin(np.array([p_mark]), i)[0])
        ax.plot(p_mark, y, marker="o", markersize=10, color=PRIMARY, alpha=max(a, 0.5),
                markeredgecolor=INK, markeredgewidth=0.8, zorder=6)

    ax.text(0.03, 0.94, "several dimensions overlaid", transform=ax.transAxes,
            fontsize=20, color=PRIMARY, fontweight="bold")
    ax.text(0.03, 0.87, "each position gets a unique combination = fingerprint",
            transform=ax.transAxes, fontsize=14, color=MUTED)
    ax.text(p_mark + 0.6, -1.16, "position 12", fontsize=12, color=INK)
    save(fig, "combined")


if __name__ == "__main__":
    print(f"wavelengths: i={I_HIGH} -> {wavelength(I_HIGH):.2f}, "
          f"i={I_MID} -> {wavelength(I_MID):.2f}, i={I_LOW} -> {wavelength(I_LOW):.2f}")
    render_high()
    render_low()
    render_combined()
