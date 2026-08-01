import sys; from pathlib import Path
sys.path.insert(0,"/Users/hobongs/Desktop/SsenbAI/tools/viz")
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from vizstyle import CANVAS, INK, PRIMARY, MUTED, FAINT, ORANGE, PRIMARY_FILL, ORANGE_FILL, L
OUT = Path("/Users/hobongs/Desktop/SsenbAI/_workspace/content/ml/logistic-regression/visualizations")
from PIL import Image
from matplotlib.patches import FancyArrowPatch, Rectangle

VID = "calibration-data-boundary"

# node boxes in axis-fraction coords: (cx, cy, w, h)
LX, RX = 0.20, 0.66
BW, BH = 0.24, 0.115
YS = [0.78, 0.575, 0.37, 0.165]

# left = data partitions, right = roles/artifacts
DATA = [
    ("train",       L("모델 fit용 분할", "model-fitting split")),
    ("calibration", L("scaling을 위해 떼어 둔 몫", "held-out for scaling")),
    ("validation",  L("정책 조정용", "for policy tuning")),
    ("test",        L("잠금 / 손대지 않음", "locked / untouched")),
]
ROLE = [
    (L("기본 모델", "base model"),          L("원 점수를 학습", "learns raw scores")),
    (L("calibrator", "calibrator"),         L("점수 → 확률", "score -> probability")),
    (L("정책 / threshold", "policy / threshold"), L("운영 지점", "operating point")),
    (L("잠긴 감사", "locked audit"),        L("최종 보고 전용", "final report only")),
]

def box(ax, cx, cy, w, h, title, sub, face, edge, tcol=INK):
    ax.add_patch(Rectangle((cx - w/2, cy - h/2), w, h, facecolor=face,
                 edgecolor=edge, linewidth=2.2, joinstyle="miter", zorder=3))
    ax.text(cx, cy + 0.018, title, ha="center", va="center",
            fontsize=18, color=tcol, fontweight="bold", zorder=4)
    ax.text(cx, cy - 0.028, sub, ha="center", va="center",
            fontsize=12.5, color=MUTED, zorder=4)

def arrow(ax, x0, y0, x1, y1, color, lw=2.4, ls="-"):
    ax.add_patch(FancyArrowPatch((x0, y0), (x1, y1), arrowstyle="-|>",
                 mutation_scale=22, color=color, lw=lw, linestyle=ls,
                 shrinkA=2, shrinkB=2, zorder=2))

def render():
    state = "dag"
    fig, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    fig.patch.set_facecolor(CANVAS); ax.set_facecolor(CANVAS)
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")

    ax.text(0.5, 0.955, L("보정(calibration)은 별도의 fit입니다 — test를 소모해선 안 됩니다",
                          "Calibration is a separate fit -- and must not consume test"),
            ha="center", va="center", fontsize=22, color=INK, fontweight="bold")
    ax.text(0.5, 0.905, L("각 데이터 분할은 정확히 하나의 역할에만 쓰입니다",
                          "each data partition feeds exactly one role"),
            ha="center", va="center", fontsize=15, color=MUTED)

    ax.text(LX, 0.86, L("데이터 분할", "DATA PARTITION"), ha="center", va="center",
            fontsize=14, color=MUTED, fontweight="bold")
    ax.text(RX, 0.86, L("역할", "ROLE"), ha="center", va="center",
            fontsize=14, color=MUTED, fontweight="bold")

    # draw allowed edges first (behind boxes)
    for i in range(4):
        arrow(ax, LX + BW/2, YS[i], RX - BW/2, YS[i], PRIMARY)

    # blocked reuse edge: fitting the calibrator on TRAIN (train -> calibrator)
    bx0, by0 = LX + BW/2, YS[0] - BH/2 + 0.01
    bx1, by1 = RX - BW/2, YS[1] + BH/2 - 0.01
    arrow(ax, bx0, by0, bx1, by1, ORANGE, lw=2.4, ls=(0, (5, 3)))
    mx, my = (bx0 + bx1) / 2, (by0 + by1) / 2
    d = 0.02
    ax.plot([mx - d, mx + d], [my - d*1.4, my + d*1.4], color=ORANGE, lw=3.2, zorder=6)
    ax.plot([mx - d, mx + d], [my + d*1.4, my - d*1.4], color=ORANGE, lw=3.2, zorder=6)
    # 두 열 사이 통로는 폭 0.17·높이 0.06뿐이라 두 줄이 들어가지 않습니다(영문 원본도 상자를
    # 덮고 있었습니다). 짧은 딱지만 X 옆에 흰 배경으로 남기고, 설명 문장은 아래 여백으로
    # 내립니다 — 강조 지점(X)과 그림 내용·수치는 그대로입니다.
    ax.text(mx, my - 0.055, L("X  재사용 금지", "X  no reuse"),
            ha="center", va="center", fontsize=13.5, color=ORANGE, fontweight="bold",
            zorder=7, bbox=dict(boxstyle="square,pad=0.2", facecolor=CANVAS,
                                edgecolor="none"))
    ax.text(0.5, 0.005, L("calibrator를 train에 fit하지 마십시오",
                          "do not fit calibrator on train"),
            ha="center", va="center", fontsize=13, color=ORANGE)

    # boxes
    for i, (t, s) in enumerate(DATA):
        edge = ORANGE if t == "test" else INK
        box(ax, LX, YS[i], BW, BH, t, s, CANVAS, edge)
    for i, (t, s) in enumerate(ROLE):
        box(ax, RX, YS[i], BW, BH, t, s, PRIMARY_FILL, PRIMARY, tcol=INK)

    # legend
    ax.plot([0.30, 0.36], [0.055, 0.055], color=PRIMARY, lw=2.6)
    ax.text(0.37, 0.055, L("허용된 fit", "allowed fit"), ha="left", va="center",
            fontsize=13, color=INK)
    ax.plot([0.55, 0.61], [0.055, 0.055], color=ORANGE, lw=2.6, ls=(0, (5, 3)))
    ax.text(0.62, 0.055, L("차단된 재사용 (test는 잠긴 채로)",
                           "blocked reuse (test stays locked)"),
            ha="left", va="center", fontsize=13, color=INK)

    p_out = OUT / "frames" / VID / f"{state}.webp"
    p_out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(p_out, format="webp", facecolor=CANVAS, dpi=100); plt.close(fig)
    assert Image.open(p_out).size == (1280, 720)
    print(str(p_out), Image.open(p_out).size)

render()
