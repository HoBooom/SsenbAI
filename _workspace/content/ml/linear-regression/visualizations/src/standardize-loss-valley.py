"""4.3 V4 standardize-loss-valley. Left = raw units (long narrow valley, zig-zag path);
right = standardized (round valley, direct path). Same learning rate on both. Two states
highlight the emphasised panel. Schematic: same prediction problem, different coordinates."""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from _lrviz import save1280, out_dir_for, L, CANVAS, INK, PRIMARY, ORANGE, MUTED, FAINT, GREEN

OUT = out_dir_for("standardize-loss-valley")

# raw (ill-conditioned) elliptical contours: wide in w1, narrow in w2
def ell_levels(ax, sx, sy, cx, cy, col):
    t = np.linspace(0, 2 * np.pi, 200)
    for rad in (0.3, 0.6, 0.9, 1.2):
        ax.plot(cx + sx * rad * np.cos(t), cy + sy * rad * np.sin(t),
                color=col, linewidth=1.5, zorder=1)

# deterministic zig-zag path (raw) and smooth path (standardized)
raw_path = [(-2.6, 1.15), (1.7, 0.55), (-0.9, 0.28), (0.7, 0.13),
            (-0.25, 0.06), (0.12, 0.02), (0.0, 0.0)]
std_path = [(-1.15, 1.05), (-0.6, 0.55), (-0.3, 0.28), (-0.15, 0.14),
            (-0.06, 0.06), (-0.02, 0.02), (0.0, 0.0)]


def panel(ax, kind, hot):
    if kind == "raw":
        ell_levels(ax, 3.0, 0.5, 0, 0, FAINT)
        pts = raw_path
        sub = L("원단위 :  종횡비 ~ 6 : 1  (지그재그)", "raw units :  aspect ~ 6 : 1  (zig-zag)")
    else:
        ell_levels(ax, 1.3, 1.3, 0, 0, FAINT)
        pts = std_path
        sub = L("표준화 :  종횡비 ~ 1 : 1  (곧장)", "standardized :  aspect ~ 1 : 1  (direct)")
    col = PRIMARY if kind == "standardized" else ORANGE
    px = [p[0] for p in pts]; py = [p[1] for p in pts]
    ax.plot(px, py, color=col, linewidth=2.6, marker="o", markersize=6, zorder=4)
    ax.scatter([0], [0], marker="*", s=420, color=GREEN, edgecolor=INK, linewidth=1.1, zorder=6)
    ax.set_xlim(-4, 4); ax.set_ylim(-1.9, 1.9)
    ax.set_aspect("auto")
    ax.set_title(sub, fontsize=16, color=INK, fontweight="bold", pad=8)
    ax.set_xlabel(L("계수 축 1", "coefficient axis 1"), fontsize=13, color=INK)
    ax.set_ylabel(L("계수 축 2", "coefficient axis 2"), fontsize=13, color=INK)
    ax.tick_params(labelsize=11, colors=INK)
    for sp in ax.spines.values():
        sp.set_color(INK if hot else FAINT); sp.set_linewidth(3.0 if hot else 1.4)
    if hot:
        ax.set_facecolor("#fbfdff")


def render(sid):
    fig, axes = plt.subplots(1, 2, figsize=(12.8, 7.2), dpi=100)
    fig.patch.set_facecolor(CANVAS)
    panel(axes[0], "raw", sid == "raw")
    panel(axes[1], "standardized", sid == "standardized")
    fig.suptitle(L("표준화는 예측이 아니라 최적화 골짜기의 모양을 바꿉니다",
                   "standardizing reshapes the optimization valley, not the prediction"),
                 fontsize=20, color=INK, fontweight="bold", y=0.98)
    fig.text(0.5, 0.02, L("데이터도 학습률도 같습니다 ; 입력 좌표만 달라집니다",
                          "same data and same learning rate ; only the input coordinates change"),
             ha="center", fontsize=13, color=MUTED)
    fig.tight_layout(rect=[0, 0.04, 1, 0.93])
    save1280(fig, OUT, sid)


for sid in ("raw", "standardized"):
    render(sid)
