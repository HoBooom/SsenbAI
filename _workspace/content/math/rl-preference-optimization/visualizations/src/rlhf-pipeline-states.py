#!/usr/bin/env python3
"""rlhf-pipeline-states — RLHF 파이프라인 4상태 프레임 렌더 (content-schema §6.1).

프롬프트 → 정책 모델 답변 생성 → reward model 채점 → PPO 업데이트 → 기준 모델과 KL 비교.
모든 부품을 항상 그려 두고, 상태마다 해당 단계만 블루 강조(나머지 FAINT):
상태: generate / score / update / kl.

다중 상태 → 고정 캔버스 1280x720, 모든 상태 동일 limits (conversion-spec §6.1).
렌더: tools/viz/.venv/bin/python rlhf-pipeline-states.py → ../frames/rlhf-pipeline-states/{state}.webp
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve()
ROOT = HERE.parents[6]
sys.path.insert(0, str(ROOT / "tools" / "viz"))
from vizstyle import *  # noqa: E402,F403

OUT = HERE.parent.parent / "frames" / "rlhf-pipeline-states"
OUT.mkdir(parents=True, exist_ok=True)

# 박스: id -> (x, y, w, h, lines)
H = 1.0
BOXES = {
    "prompt": (-7.6, 1.7, 2.6, H, ["prompt  x"]),
    "policy": (-4.2, 1.7, 3.4, H, ["policy LM", r"$\pi_\theta$  (training)"]),
    "answer": (0.0, 1.7, 2.7, H, ["answer  y"]),
    "rm":     (3.5, 1.7, 3.5, H, ["reward model", "score  r(y)"]),
    "ppo":    (-1.4, -0.75, 3.6, H, ["PPO update"]),
    "ref":    (-4.2, -2.9, 3.4, H, ["reference LM", r"$\pi_{ref}$  (frozen)"]),
}
ARROWS = [  # (from-box, to-box, group, rad)  가로 연결은 변 중앙 기준
    ("prompt", "policy", "generate", 0.0),
    ("policy", "answer", "generate", 0.0),
    ("answer", "rm", "score", 0.0),
]


def edge_mid(bid, side):
    x, y, w, h, _ = BOXES[bid]
    return {"l": (x, y + h / 2), "r": (x + w, y + h / 2),
            "t": (x + w / 2, y + h), "b": (x + w / 2, y)}[side]


def draw_box(ax, bid, active):
    x, y, w, h, lines = BOXES[bid]
    edge = PRIMARY if active else FAINT
    face = PRIMARY_FILL if active else "#ffffff"
    tcol = PRIMARY if active else MUTED
    ax.add_patch(Rectangle((x, y), w, h, facecolor=face, edgecolor=edge,
                           linewidth=2.8 if active else 1.6, zorder=2, joinstyle="miter"))
    n = len(lines)
    for i, t in enumerate(lines):
        yy = y + h * (n - i - 0.5) / n
        ax.text(x + w / 2, yy, t, ha="center", va="center", fontsize=14.5 if n > 1 else 16,
                color=tcol, fontweight="bold", zorder=3)


def arr(ax, p0, p1, active, rad=0.0, style="-|>"):
    ax.add_patch(FancyArrowPatch(p0, p1, arrowstyle=style, mutation_scale=22,
                                 color=PRIMARY if active else FAINT,
                                 linewidth=3.0 if active else 1.4,
                                 connectionstyle=f"arc3,rad={rad}", zorder=1))


def render(state_id, title, active_boxes, active_groups):
    f, ax = fig(12.8, 7.2)
    ax.set_aspect("auto")
    for bid in BOXES:
        draw_box(ax, bid, bid in active_boxes)
    for a, b, grp, rad in ARROWS:
        arr(ax, edge_mid(a, "r"), edge_mid(b, "l"), grp in active_groups, rad)
    # score -> PPO (아래로), PPO -> policy (왼쪽 위로): update 그룹
    arr(ax, edge_mid("rm", "b"), (2.2, -0.25), "update" in active_groups, rad=0.25)
    arr(ax, edge_mid("ppo", "l"), edge_mid("policy", "b"), "update" in active_groups, rad=0.25)
    ax.text(0.4, -1.35, r"maximize  $r(y)$", ha="center", va="center", fontsize=13,
            color=PRIMARY if "update" in active_groups else MUTED,
            fontweight="bold", zorder=4)
    # policy <-> ref KL 비교: kl 그룹
    arr(ax, edge_mid("ref", "t"), edge_mid("policy", "b"),
        "kl" in active_groups, rad=-0.35, style="<|-|>")
    ax.text(-5.65, -1.1, r"KL$(\pi \| \pi_{ref})$", ha="center", va="center",
            fontsize=14, color=PRIMARY if "kl" in active_groups else MUTED,
            fontweight="bold", zorder=4)
    ax.text(-5.65, -1.62, "don't drift too far", ha="center", va="center",
            fontsize=12, color=PRIMARY if "kl" in active_groups else FAINT, zorder=4)
    ax.text(-7.6, 3.85, title, fontsize=22, color=PRIMARY, fontweight="bold",
            ha="left", va="top", zorder=5)
    ax.set_xlim(-8.0, 7.4)
    ax.set_ylim(-3.5, 4.15)
    f.savefig(OUT / f"{state_id}.webp", format="webp", facecolor=CANVAS, dpi=100)
    plt.close(f)
    print("saved", state_id + ".webp")


if __name__ == "__main__":
    render("generate", "1. generate", {"prompt", "policy", "answer"}, {"generate"})
    render("score", "2. reward model scores", {"answer", "rm"}, {"score"})
    render("update", "3. PPO update", {"rm", "ppo", "policy"}, {"update"})
    render("kl", "4. KL penalty vs reference", {"policy", "ref"}, {"kl"})
