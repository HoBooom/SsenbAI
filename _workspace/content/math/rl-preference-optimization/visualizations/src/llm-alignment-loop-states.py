#!/usr/bin/env python3
"""llm-alignment-loop-states — LLM 정렬을 MDP로 읽는 4상태 프레임 렌더 (content-schema §6.1).

프롬프트 문맥(상태) → 다음 토큰(행동) → 완성 답변 → 사람 선호/reward model(보상)
→ PPO 또는 DPO 업데이트. 게임의 점수판 자리에 사람 선호가 들어간다는 연결.
상태: state / action / reward / update.

다중 상태 → 고정 캔버스 1280x720, 모든 상태 동일 limits (conversion-spec §6.1).
렌더: tools/viz/.venv/bin/python llm-alignment-loop-states.py → ../frames/llm-alignment-loop-states/{state}.webp
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve()
ROOT = HERE.parents[6]
sys.path.insert(0, str(ROOT / "tools" / "viz"))
from vizstyle import *  # noqa: E402,F403

OUT = HERE.parent.parent / "frames" / "llm-alignment-loop-states"
OUT.mkdir(parents=True, exist_ok=True)

TOKENS = [('"helpful"', 0.46), ('"safe"', 0.33), ('"pizza"', 0.02)]


def box(ax, x, y, w, h, lines, active, fs=14.5):
    edge = PRIMARY if active else FAINT
    face = PRIMARY_FILL if active else "#ffffff"
    tcol = PRIMARY if active else MUTED
    ax.add_patch(Rectangle((x, y), w, h, facecolor=face, edgecolor=edge,
                           linewidth=2.8 if active else 1.6, zorder=2, joinstyle="miter"))
    n = len(lines)
    for i, t in enumerate(lines):
        ax.text(x + w / 2, y + h * (n - i - 0.5) / n, t, ha="center", va="center",
                fontsize=fs, color=tcol, fontweight="bold", zorder=3)


def arr(ax, p0, p1, active, rad=0.0):
    ax.add_patch(FancyArrowPatch(p0, p1, arrowstyle="-|>", mutation_scale=22,
                                 color=PRIMARY if active else FAINT,
                                 linewidth=3.0 if active else 1.4,
                                 connectionstyle=f"arc3,rad={rad}", zorder=1))


def tag(ax, x, y, text, active):
    ax.text(x, y, text, ha="center", va="center", fontsize=13,
            color=PRIMARY if active else MUTED, fontweight="bold", zorder=4,
            style="italic")


def render(state_id, title, on):
    f, ax = fig(12.8, 7.2)
    ax.set_aspect("auto")

    # 1) 상태 = 문맥
    box(ax, -7.7, 1.5, 4.2, 1.5,
        ["context so far", '"How do I stay ..."'], on == "state")
    tag(ax, -5.6, 3.35, "state s = prompt + tokens", on == "state")

    # 2) 행동 = 다음 토큰 (정책 = LM)
    box(ax, -1.9, 1.5, 3.4, 1.5, ["policy = LM", r"$\pi_\theta(a\mid s)$"], on == "action")
    arr(ax, (-3.5, 2.25), (-1.95, 2.25), on == "action")
    for i, (tok, p) in enumerate(TOKENS):
        y = 2.62 - i * 0.62
        active = on == "action"
        ax.add_patch(Rectangle((2.3, y), 3.4 * p + 0.35, 0.48,
                               facecolor=PRIMARY if active else FAINT, edgecolor=INK,
                               linewidth=1.4, zorder=2, joinstyle="miter"))
        ax.text(2.3 + 3.4 * p + 0.5, y + 0.24, f"{tok}  {p:.2f}", ha="left",
                va="center", fontsize=12.5, color=INK if active else MUTED,
                fontweight="bold", zorder=3)
    tag(ax, 0.0, 3.35, "action a = next token", on == "action")

    # 3) 보상 = 사람 선호 / reward model
    box(ax, -4.5, -1.15, 3.6, 1.3, ["finished answer y"], on == "reward")
    arr(ax, (-0.2, 1.48), (-2.2, 0.2), on == "reward", rad=0.2)
    box(ax, 0.6, -1.15, 4.6, 1.3,
        ["human preference /", "reward model  r(y)"], on == "reward")
    arr(ax, (-0.85, -0.5), (0.55, -0.5), on == "reward")
    tag(ax, 2.9, 0.45, "reward = no scoreboard, use preference", on == "reward")

    # 4) 업데이트 = PPO 또는 DPO
    box(ax, -3.3, -3.5, 2.9, 1.3, ["PPO", "(with RM)"], on == "update", fs=13.5)
    box(ax, 0.4, -3.5, 2.9, 1.3, ["DPO", "(direct loss)"], on == "update", fs=13.5)
    arr(ax, (2.9, -1.18), (2.4, -2.2), on == "update", rad=0.15)
    arr(ax, (2.4, -1.18), (-1.4, -2.2), on == "update", rad=-0.1)
    # 정책(policy = LM)으로 되돌아가는 업데이트 루프
    arr(ax, (-0.4, -2.2), (-0.7, 1.45), on == "update", rad=-0.12)
    tag(ax, -5.5, -2.95, "update the policy LM", on == "update")

    ax.text(-7.7, 4.3, title, fontsize=21, color=PRIMARY, fontweight="bold",
            ha="left", va="top", zorder=5)
    ax.set_xlim(-8.1, 7.5)
    ax.set_ylim(-4.05, 4.55)
    f.savefig(OUT / f"{state_id}.webp", format="webp", facecolor=CANVAS, dpi=100)
    plt.close(f)
    print("saved", state_id + ".webp")


if __name__ == "__main__":
    render("state", "1. state = context", "state")
    render("action", "2. action = next token", "action")
    render("reward", "3. reward = human preference", "reward")
    render("update", "4. update: PPO or DPO", "update")
