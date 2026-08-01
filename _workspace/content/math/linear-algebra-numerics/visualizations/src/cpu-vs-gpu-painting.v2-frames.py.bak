#!/usr/bin/env python3
"""cpu-vs-gpu-painting — CPU 한 칸/클릭 시퀀스 vs GPU 일괄 2프레임 (2.6 왜 GPU인가).

엔비디아의 유명한 물감총 시연(Mythbusters — 점 하나씩 쏘아 그리는 CPU vs
수천 개 총구가 한 번에 그림 전체를 쏘는 GPU)을 픽셀아트 격자로 재현.

구성(2026-07-16 4차 — 2줄 버튼: 위 = 각 상태의 step 버튼, 아래 = CPU/GPU):
  cpu : cpu-020/021/022 — 연속 3스텝(step 20 → 21 → 22). 한 스텝에 정확히
        **한 칸**만 늘어나는 것을 중간 진행 장면으로 보여준다.
  gpu : gpu-0(총구 정렬·빈 캔버스) → gpu-1(한 번에 전체 완성) 2스텝.

viz.v1 additive 확장: states[].steps([{id,label,frame,alt?}] — FrameViewer가
상태 버튼 위 줄에 step 버튼로 렌더). states[].frame = steps[0].frame(폴백).

그림 = 12×10 픽셀 스마일(각진 정사각 격자 — DESIGN.md). 전 프레임 공통 캔버스
(대칭 xlim = 가운데 정렬, bbox_inches 미사용 = 크기 고정 1056×792).
렌더: matplotlib + vizstyle. 프레임 안 한글 없음. 실행(레포 루트에서):
  tools/viz/.venv/bin/python _workspace/content/math/linear-algebra-numerics/visualizations/src/cpu-vs-gpu-painting.py
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]  # SsenbAI/
sys.path.insert(0, str(ROOT / "tools" / "viz"))

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Rectangle
from vizstyle import CANVAS, FAINT, INK, MUTED, ORANGE, ORANGE_FILL, PRIMARY, PRIMARY_FILL

OUT = Path(__file__).resolve().parent.parent / "frames" / "cpu-vs-gpu-painting"

# 12×10 픽셀 스마일 — '.'=배경(연블루) '#'=얼굴(연주황) 'o'=이목구비(잉크)
ART = [
    "............",
    "....####....",
    "..########..",
    ".##########.",
    ".##oo##oo##.",
    ".##########.",
    ".#o######o#.",
    "..#oooooo#..",
    "..########..",
    "....####....",
]
W, H = len(ART[0]), len(ART)
TOTAL = W * H
COLOR = {".": PRIMARY_FILL, "#": ORANGE_FILL, "o": INK}

# 공통 캔버스 — 좌우 대칭(격자 가운데 정렬)
PAD_X = 2.6
XLIM = (-PAD_X, W + PAD_X)
YLIM = (-0.7, H + 3.0)


def draw_grid(ax, painted_upto):
    n = 0
    for r in range(H):
        for c in range(W):
            y = H - 1 - r  # 화면 좌표(위가 r=0)
            done = n < painted_upto
            face = COLOR[ART[r][c]] if done else CANVAS
            edge = INK if done else FAINT
            ax.add_patch(Rectangle((c, y), 1, 1, facecolor=face, edgecolor=edge,
                                   linewidth=1.6 if done else 1.0,
                                   joinstyle="miter", zorder=2))
            n += 1


def nozzle(ax, cx, y, color, s=0.42):
    ax.add_patch(Polygon([(cx - s, y + s * 1.5), (cx + s, y + s * 1.5), (cx, y)],
                         closed=True, facecolor=color, edgecolor=INK,
                         linewidth=1.6, joinstyle="miter", zorder=4))


def new_fig():
    f = plt.figure(figsize=(9.6, 7.2), dpi=110)
    f.patch.set_facecolor(CANVAS)
    ax = f.add_axes([0.01, 0.01, 0.98, 0.98])  # 풀블리드 — 프레임 간 크기 고정
    ax.set_facecolor(CANVAS)
    ax.axis("off")
    ax.set_aspect("equal")
    ax.set_xlim(*XLIM)
    ax.set_ylim(*YLIM)
    return f, ax


def save(f, name):
    OUT.mkdir(parents=True, exist_ok=True)
    f.savefig(OUT / f"{name}.webp", format="webp", facecolor=CANVAS, dpi=110)
    plt.close(f)


def cpu_frame(painted):
    f, ax = new_fig()
    draw_grid(ax, painted)
    if painted < TOTAL:
        # 다음 칸 강조 + 그 위 노즐 1개
        r, c = divmod(painted, W)
        y = H - 1 - r
        ax.add_patch(Rectangle((c, y), 1, 1, facecolor="none", edgecolor=PRIMARY,
                               linewidth=3.0, joinstyle="miter", zorder=3))
        nozzle(ax, c + 0.5, H + 0.55, PRIMARY, s=0.5)
        ax.annotate("", xy=(c + 0.5, y + 1.08), xytext=(c + 0.5, H + 0.5),
                    arrowprops=dict(arrowstyle="-|>", color=PRIMARY, lw=2.6), zorder=3)
        ax.text(c + 1.1, H + 0.95, "1 core", fontsize=14, color=PRIMARY,
                fontweight="bold", va="center")
        note = "CPU: one pixel per step..."
    else:
        note = "CPU: finally done - 120 clicks later"
    ax.text(W / 2, H + 2.35, note, ha="center", fontsize=16.5, color=INK,
            fontweight="bold")
    ax.text(W / 2, -0.55, f"{painted} / {TOTAL} pixels", ha="center",
            fontsize=13, color=MUTED, fontweight="bold", va="top")
    save(f, f"cpu-{painted:03d}")


def gpu_frame(fired):
    f, ax = new_fig()
    draw_grid(ax, TOTAL if fired else 0)
    for c in range(W):
        nozzle(ax, c + 0.5, H + 0.55, ORANGE)
        ax.annotate("", xy=(c + 0.5, H + 0.08), xytext=(c + 0.5, H + 0.5),
                    arrowprops=dict(arrowstyle="-|>", color=ORANGE, lw=2.0), zorder=3)
    note = ("GPU: fired once - whole picture done" if fired
            else "GPU: one tiny core per pixel, ready to fire...")
    ax.text(W / 2, H + 2.35, note, ha="center", fontsize=16.5, color=INK,
            fontweight="bold")
    ax.text(W / 2, H + 1.62, "1000s of cores", ha="center", fontsize=13,
            color=ORANGE, fontweight="bold")
    ax.text(W / 2, -0.55, f"{TOTAL if fired else 0} / {TOTAL} pixels",
            ha="center", fontsize=13, color=MUTED, fontweight="bold", va="top")
    save(f, f"gpu-{int(fired)}")


CPU_STEPS = [20, 21, 22]  # 중간 진행 연속 스텝 — 한 스텝 = 정확히 한 칸

if __name__ == "__main__":
    for n in CPU_STEPS:
        cpu_frame(n)
    gpu_frame(False)
    gpu_frame(True)
    print(f"rendered cpu-{{{','.join(f'{n:03d}' for n in CPU_STEPS)}}} + gpu-0/gpu-1")
