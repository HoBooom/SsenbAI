#!/usr/bin/env python3
"""sigmoid-preference-states — 보상 차이 → 선호 확률(시그모이드) 3상태 프레임 렌더 (content-schema §6.1).

Bradley-Terry: P(A > B) = sigmoid(r(A) - r(B)). 실제 시그모이드를 계산해 그린다(가짜 데이터 아님).
상태: gap0(차이 0 → P=0.5) / gap1(차이 1 → P=0.731, 본문 손 예시와 동일) / gap3(차이 3 → P=0.953).

다중 상태 → 고정 캔버스 1280x720, 모든 상태 동일 limits (conversion-spec §6.1).
렌더: tools/viz/.venv/bin/python sigmoid-preference-states.py → ../frames/sigmoid-preference-states/{state}.webp
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve()
ROOT = HERE.parents[6]
sys.path.insert(0, str(ROOT / "tools" / "viz"))
from vizstyle import *  # noqa: E402,F403

OUT = HERE.parent.parent / "frames" / "sigmoid-preference-states"
OUT.mkdir(parents=True, exist_ok=True)

X_LO, X_HI = -4.0, 4.0


def sigmoid(x):
    return 1.0 / (1.0 + np.exp(-x))


def render(state_id, gap):
    p = float(sigmoid(np.array(gap)))
    f, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    f.patch.set_facecolor(CANVAS)
    ax.set_facecolor(CANVAS)

    x = np.linspace(X_LO, X_HI, 400)
    ax.plot(x, sigmoid(x), color=PRIMARY, linewidth=3.0, zorder=2)
    ax.axhline(0.5, color=FAINT, linewidth=1.4, linestyle="--", zorder=1)
    ax.axvline(0.0, color=FAINT, linewidth=1.2, linestyle=":", zorder=1)
    # 현재 gap의 점 + 안내선
    ax.plot([gap, gap], [0, p], color=MUTED, linewidth=1.8, linestyle="--", zorder=2)
    ax.plot([X_LO, gap], [p, p], color=MUTED, linewidth=1.8, linestyle="--", zorder=2)
    ax.plot([gap], [p], marker="s", markersize=13, color=PRIMARY,
            markeredgecolor=INK, markeredgewidth=2.0, zorder=4)
    ax.text(0.03, 0.93, f"gap = {gap:g}", transform=ax.transAxes, fontsize=21,
            color=PRIMARY, fontweight="bold", zorder=5)
    ax.text(0.03, 0.85, rf"$P(A \succ B) = \sigma({gap:g}) = {round(p, 3):g}$",
            transform=ax.transAxes, fontsize=16, color=INK, zorder=5)

    ax.set_xlim(X_LO, X_HI)
    ax.set_ylim(-0.04, 1.06)
    ax.set_xlabel(r"reward gap  $r(A) - r(B)$", fontsize=13, color=INK)
    ax.set_ylabel(r"preference probability  $P(A \succ B)$", fontsize=13, color=INK)
    for spine in ["top", "right"]:
        ax.spines[spine].set_visible(False)
    for spine in ["left", "bottom"]:
        ax.spines[spine].set_color(MUTED)
    ax.tick_params(colors=MUTED, labelsize=10)

    f.savefig(OUT / f"{state_id}.webp", format="webp", facecolor=CANVAS, dpi=100)
    plt.close(f)
    print("saved", state_id + ".webp", "P =", round(p, 3))


if __name__ == "__main__":
    render("gap0", 0.0)
    render("gap1", 1.0)
    render("gap3", 3.0)
