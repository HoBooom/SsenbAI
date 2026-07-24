#!/usr/bin/env python3
"""action-prob-shift-states — policy gradient의 행동 확률 이동 3상태 프레임 렌더 (content-schema §6.1).

본문 코드(10.3 손 예시)와 동일한 기대 그래디언트 갱신을 실제로 반복해 그린다(가짜 데이터 아님):
  softmax 정책, R(A)=+1, R(B)=-1, lr=0.2,
  grad = sum_a p[a] * reward[a] * (onehot - p)
상태: step0(0.50/0.50) / step5(0.720/0.280) / step20(0.921/0.079).
policy gradient가 값을 예측하는 것이 아니라 행동 확률 분포를 이동시킨다는 것을 보여 준다.

다중 상태 → 고정 캔버스 1280x720, 모든 상태 동일 limits (conversion-spec §6.1).
렌더: tools/viz/.venv/bin/python action-prob-shift-states.py → ../frames/action-prob-shift-states/{state}.webp
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve()
ROOT = HERE.parents[6]
sys.path.insert(0, str(ROOT / "tools" / "viz"))
from vizstyle import *  # noqa: E402,F403

OUT = HERE.parent.parent / "frames" / "action-prob-shift-states"
OUT.mkdir(parents=True, exist_ok=True)

REWARD = np.array([1.0, -1.0])
LR = 0.2


def softmax(z):
    e = np.exp(z - z.max())
    return e / e.sum()


# 본문 코드와 동일한 갱신을 20스텝까지 반복해 저장
HIST = []
theta = np.array([0.0, 0.0])
for step in range(21):
    p = softmax(theta)
    HIST.append(p.copy())
    grad = np.zeros(2)
    for a in range(2):
        onehot = np.eye(2)[a]
        grad += p[a] * REWARD[a] * (onehot - p)
    theta += LR * grad

XS = [0.0, 2.0]
BAR_W = 1.1
Y_MAX = 1.26


def render(state_id, k):
    pk = HIST[k]
    f, ax = fig(12.8, 7.2)
    ax.set_aspect("auto")
    ax.plot([-1.0, 4.1], [0, 0], color=INK, linewidth=2.4, zorder=1)
    ax.plot([-1.0, 4.1], [0.5, 0.5], color=FAINT, linewidth=1.4, linestyle="--", zorder=1)
    ax.text(4.05, 0.515, "0.5", fontsize=12, color=MUTED, ha="right", va="bottom")
    specs = [("A", PRIMARY, INK, "R(A) = +1"), ("B", "#ffffff", FAINT, "R(B) = -1")]
    for i, (x, (name, face, edge, rlabel)) in enumerate(zip(XS, specs)):
        ax.add_patch(Rectangle((x, 0), BAR_W, pk[i], facecolor=face, edgecolor=edge if face != "#ffffff" else MUTED,
                               linewidth=2.4, zorder=2, joinstyle="miter"))
        ax.text(x + BAR_W / 2, pk[i] + 0.03, f"{pk[i]:.2f}", ha="center", va="bottom",
                fontsize=19, color=INK, fontweight="bold", zorder=4)
        ax.text(x + BAR_W / 2, -0.075, name, ha="center", va="center", fontsize=21,
                color=INK, fontweight="bold", zorder=4)
        ax.text(x + BAR_W / 2, -0.145, rlabel, ha="center", va="center", fontsize=13,
                color=MUTED, zorder=4)
    ax.text(-1.0, Y_MAX - 0.015, f"step {k}", fontsize=22, color=PRIMARY,
            fontweight="bold", ha="left", va="top", zorder=5)
    ax.text(-1.0, Y_MAX - 0.125, r"$\pi_\theta(a)$ — action probability",
            fontsize=14, color=MUTED, ha="left", va="top", zorder=5)
    ax.set_xlim(-1.2, 4.3)
    ax.set_ylim(-0.21, Y_MAX)
    f.savefig(OUT / f"{state_id}.webp", format="webp", facecolor=CANVAS, dpi=100)
    plt.close(f)
    print("saved", state_id + ".webp", np.round(pk, 3))


if __name__ == "__main__":
    render("step0", 0)
    render("step5", 5)
    render("step20", 20)
