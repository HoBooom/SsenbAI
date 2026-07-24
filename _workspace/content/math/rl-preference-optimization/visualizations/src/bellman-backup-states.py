#!/usr/bin/env python3
"""bellman-backup-states — Bellman 갱신의 역방향 전파 4상태 프레임 렌더 (content-schema §6.1).

본문 코드(10.2 손 예시)와 동일한 2상태 MDP를 실제로 반복 갱신해 그린다(가짜 데이터 아님):
  V(A) <- 0.9 * V(G),   V(G) <- 1 + 0.9 * V(G)   (gamma = 0.9)
상태: update1(V=[0,1]) / update2([0.9,1.9]) / update3([1.71,2.71]) / update4([2.439,3.439]).
회색 윤곽 막대 = 직전 갱신값 — G가 먼저 크고 A가 한 박자 늦게 따라 올라가는 것을 비교.

다중 상태 → 고정 캔버스 1280x720, 모든 상태 동일 limits (conversion-spec §6.1).
렌더: tools/viz/.venv/bin/python bellman-backup-states.py → ../frames/bellman-backup-states/{state}.webp
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve()
ROOT = HERE.parents[6]
sys.path.insert(0, str(ROOT / "tools" / "viz"))
from vizstyle import *  # noqa: E402,F403

OUT = HERE.parent.parent / "frames" / "bellman-backup-states"
OUT.mkdir(parents=True, exist_ok=True)

GAMMA = 0.9
HISTORY = [np.array([0.0, 0.0])]  # [V(A), V(G)]
V = np.array([0.0, 0.0])
for _ in range(4):
    V = np.array([GAMMA * V[1], 1 + GAMMA * V[1]])
    HISTORY.append(V.copy())

XS = [0.0, 2.0]        # A, G 막대 x 위치
BAR_W = 1.1
Y_MAX = 4.3


def bar(ax, x, h, face, edge, lw, z, label_val=None, tcol=INK):
    if h > 0:
        ax.add_patch(Rectangle((x, 0), BAR_W, h, facecolor=face, edgecolor=edge,
                               linewidth=lw, zorder=z, joinstyle="miter"))
    if label_val is not None:
        ax.text(x + BAR_W / 2, h + 0.14, str(round(label_val, 3)), ha="center",
                va="bottom", fontsize=18, color=tcol, fontweight="bold", zorder=4)


def render(k):
    cur, prev = HISTORY[k], HISTORY[k - 1]
    f, ax = fig(12.8, 7.2)
    ax.set_aspect("auto")
    # 바닥선
    ax.plot([-1.0, 4.1], [0, 0], color=INK, linewidth=2.4, zorder=1)
    for i, (x, name) in enumerate(zip(XS, ["A", "G"])):
        bar(ax, x, cur[i], PRIMARY, INK, 2.4, 3, label_val=cur[i], tcol=INK)
        if prev[i] > 0:  # 직전 갱신값: 흰 대시 마커(현재 막대 위에 겹쳐도 보이도록)
            ax.plot([x - 0.14, x + BAR_W + 0.14], [prev[i], prev[i]], color="#ffffff",
                    linewidth=2.6, linestyle=(0, (4, 3)), zorder=4)
            ax.plot([x - 0.14, x + BAR_W + 0.14], [prev[i], prev[i]], color=MUTED,
                    linewidth=1.4, linestyle=(0, (4, 3)), zorder=4)
            ax.text(x + BAR_W + 0.2, prev[i], "prev", ha="left", va="center",
                    fontsize=11.5, color=MUTED, fontweight="bold", zorder=4)
        ax.text(x + BAR_W / 2, -0.34, name, ha="center", va="center", fontsize=21,
                color=INK, fontweight="bold", zorder=4)
    # 역방향 전파 화살표: G의 직전 값 -> A의 새 값 (x 0.9)
    ax.add_patch(FancyArrowPatch((XS[1] + BAR_W / 2, prev[1] + 0.05),
                                 (XS[0] + BAR_W / 2, cur[0] + 0.05),
                                 arrowstyle="-|>", mutation_scale=22, color=PRIMARY,
                                 linewidth=2.6, connectionstyle="arc3,rad=0.35", zorder=4))
    ax.text((XS[0] + XS[1]) / 2 + BAR_W / 2, max(prev[1], cur[0]) + 0.62,
            r"$\times\ 0.9$", ha="center", fontsize=15, color=PRIMARY,
            fontweight="bold", zorder=4)
    ax.text(-1.0, Y_MAX - 0.12, f"update {k}", fontsize=22, color=PRIMARY,
            fontweight="bold", ha="left", va="top", zorder=5)
    ax.text(-1.0, Y_MAX - 0.55,
            r"$V(A) \leftarrow 0.9\,V(G)$      $V(G) \leftarrow 1 + 0.9\,V(G)$",
            fontsize=14, color=MUTED, ha="left", va="top", zorder=5)
    ax.set_xlim(-1.2, 4.3)
    ax.set_ylim(-0.65, Y_MAX)
    f.savefig(OUT / f"update{k}.webp", format="webp", facecolor=CANVAS, dpi=100)
    plt.close(f)
    print("saved", f"update{k}.webp", np.round(cur, 3))


if __name__ == "__main__":
    for k in (1, 2, 3, 4):
        render(k)
