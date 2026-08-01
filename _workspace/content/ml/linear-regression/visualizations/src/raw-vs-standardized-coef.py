"""4.5 V3 raw-vs-standardized-coef. Two axes for cement/water/age: raw coefficients
(business units) and standardized coefficients (per-std-dev). States raw / standardized
emphasise each axis. raw [0.1178,-0.6456,0.2276]; std [12.3678,-12.5924,8.4675]."""
from _lrviz import new_fig, blank, save1280, out_dir_for, box, txt, title, L, \
    INK, PRIMARY, ORANGE, MUTED, FAINT

OUT = out_dir_for("raw-vs-standardized-coef")
FEATS = ["cement", "water", "age"]
RAW = [0.1178, -0.6456, 0.2276]
STD = [12.3678, -12.5924, 8.4675]


def axis_panel(ax, y0, vals, vmax, label, hot):
    # baseline zero at x=64, scale +-vmax over +-44 units
    cx = 64.0; span = 44.0
    ax.plot([cx, cx], [y0 - 9, y0 + 9], color=FAINT, linewidth=1.4, zorder=1)
    for i, (f, v) in enumerate(zip(FEATS, vals)):
        yy = y0 + 6 - i * 6
        col = PRIMARY if v >= 0 else ORANGE
        xend = cx + span * v / vmax
        a = 1.0 if hot else 0.4
        ax.plot([cx, xend], [yy, yy], color=col, linewidth=4.5 if hot else 2.5, alpha=a, zorder=3)
        ax.scatter([xend], [yy], s=110 if hot else 60, color=col, alpha=a, zorder=4)
        txt(ax, 6, yy, f, fs=13, color=INK, ha="left")
        txt(ax, xend, yy + 2.6, "%+.4f" % v, fs=12.5, color=col, ha="center", weight="bold")
    lw = 3.0 if hot else 1.4
    box(ax, 4, y0 - 11, 120, 22, face="#fbfdff" if hot else "#ffffff",
        edge=INK if hot else FAINT, lw=lw, radius=0.6, z=0)
    txt(ax, 64, y0 + 12.5, label, fs=15, color=INK, weight="bold")


def render(sid):
    fig, ax = new_fig(); blank(ax)
    title(ax, L("원단위 vs 표준화 : 서로 다른 두 질문",
                "raw units vs standardized : two different questions"))
    axis_panel(ax, 44, RAW, 0.66,
               L("원단위 계수 (업무 단위당 MPa)  —  단위가 서로 다릅니다",
                 "RAW coef (MPa per business unit)  -  units differ"),
               sid == "raw")
    axis_panel(ax, 16, STD, 13.0,
               L("표준화 계수 (표준편차 1당 MPa)  —  비교 가능합니다",
                 "STANDARDIZED coef (MPa per 1 std dev)  -  comparable"),
               sid == "standardized")
    txt(ax, 64, 2.5, L("원단위에서는 |water| 가 커 보입니다 ; 표준화 순위(water > cement > age)는 다른 질문에 답합니다",
                       "raw |water| looks large by unit ; standardized ranking (water > cement > age) answers a different question"),
        fs=12.5, color=MUTED)
    save1280(fig, OUT, sid)


for sid in ("raw", "standardized"):
    render(sid)
