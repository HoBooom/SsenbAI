#!/usr/bin/env python3
"""advantage-baseline-states — advantage = 결과 - 기준선 3상태 프레임 렌더 (content-schema §6.1).

같은 총보상 8이라도 critic의 예상값(기준선 V)에 따라 advantage가 달라진다:
상태: return-only(총보상 8만 — 좋은지 나쁜지 모름) / low-v(V=5 → A=+3) / high-v(V=9 → A=-1).
음수 advantage는 보조 accent(ORANGE — DESIGN.md 대비강조)로 구분.

다중 상태 → 고정 캔버스 1280x720, 모든 상태 동일 limits (conversion-spec §6.1).
렌더: tools/viz/.venv/bin/python advantage-baseline-states.py → ../frames/advantage-baseline-states/{state}.webp
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve()
ROOT = HERE.parents[6]
sys.path.insert(0, str(ROOT / "tools" / "viz"))
from vizstyle import *  # noqa: E402,F403

OUT = HERE.parent.parent / "frames" / "advantage-baseline-states"
OUT.mkdir(parents=True, exist_ok=True)

RETURN = 8.0
BAR_X, BAR_W = 0.0, 1.4
Y_MAX = 10.8
X_LO, X_HI = -1.6, 5.2


def render(state_id, title, baseline=None):
    f, ax = fig(12.8, 7.2)
    ax.set_aspect("auto")
    ax.plot([X_LO, X_HI], [0, 0], color=INK, linewidth=2.4, zorder=1)
    # 총보상 막대
    ax.add_patch(Rectangle((BAR_X, 0), BAR_W, RETURN, facecolor=PRIMARY, edgecolor=INK,
                           linewidth=2.4, zorder=2, joinstyle="miter"))
    ax.text(BAR_X + BAR_W / 2, RETURN + 0.25, "return = 8", ha="center", va="bottom",
            fontsize=19, color=INK, fontweight="bold", zorder=4)
    ax.text(BAR_X + BAR_W / 2, -0.55, "one episode", ha="center", va="center",
            fontsize=13, color=MUTED, zorder=4)

    if baseline is None:
        ax.text(2.9, RETURN / 2, "good or bad?", ha="center", va="center",
                fontsize=18, color=MUTED, fontweight="bold", zorder=4)
    else:
        adv = RETURN - baseline
        acc = PRIMARY if adv >= 0 else ORANGE
        # critic 기준선
        ax.plot([X_LO + 0.25, X_HI - 0.25], [baseline, baseline], color=MUTED,
                linewidth=2.2, linestyle="--", zorder=3)
        ax.text(X_HI - 0.25, baseline + 0.18, f"critic:  V(s) = {baseline:.0f}",
                ha="right", va="bottom", fontsize=15, color=MUTED,
                fontweight="bold", zorder=4)
        # advantage 화살표: V -> return
        ax_x = BAR_X + BAR_W + 0.75
        ax.add_patch(FancyArrowPatch((ax_x, baseline), (ax_x, RETURN),
                                     arrowstyle="-|>", mutation_scale=24, color=acc,
                                     linewidth=3.4, zorder=4))
        sign = "+" if adv >= 0 else "-"
        ax.text(ax_x + 0.35, (baseline + RETURN) / 2,
                f"A = 8 - {baseline:.0f} = {sign}{abs(adv):.0f}",
                ha="left", va="center", fontsize=19, color=acc,
                fontweight="bold", zorder=4)
    ax.text(X_LO, Y_MAX - 0.1, title, fontsize=21, color=PRIMARY, fontweight="bold",
            ha="left", va="top", zorder=5)
    ax.text(X_LO, Y_MAX - 0.75, r"$\hat{A} = $ return $ - \ V(s)$", fontsize=14,
            color=MUTED, ha="left", va="top", zorder=5)
    ax.set_xlim(X_LO - 0.2, X_HI + 0.2)
    ax.set_ylim(-1.1, Y_MAX)
    f.savefig(OUT / f"{state_id}.webp", format="webp", facecolor=CANVAS, dpi=100)
    plt.close(f)
    print("saved", state_id + ".webp")


if __name__ == "__main__":
    render("return-only", "the score alone says little")
    render("low-v", "expected 5, got 8", baseline=5.0)
    render("high-v", "expected 9, got 8", baseline=9.0)
