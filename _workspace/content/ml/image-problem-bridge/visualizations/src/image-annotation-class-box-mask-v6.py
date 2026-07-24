"""V6 · 표기됨·미확인·가려짐. 상태: verified·unverified·occluded.
데이터: 동일 후보 세 개(A,B,C) 고정. 실행: python image-annotation-class-box-mask-v6.py"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from _viz_common import *

VIZ = "image-annotation-class-box-mask-v6"
CANDS = [("A", 2.6, 3.4), ("B", 5.6, 4.0), ("C", 8.2, 3.0)]
CFG = {
    "verified":   ("-", PRIMARY, "check (solid)", "counted in eval"),
    "unverified": ((0, (2, 2)), ORANGE, "? dashed", "excluded from eval"),
    "occluded":   ("hatch", MUTED, "occluded (diag)", "special attribute"),
}


def draw(ax, state):
    title(ax, "labeled / unverified / occluded", "invisible box is not model error")
    box(ax, 1.6, 1.5, 9.4, 5.6, edge=FAINT, face="#fbfcfe", lw=1.6)
    style, col, name, evl = CFG[state]
    for lab, x, y in CANDS:
        if state == "occluded":
            box(ax, x, y, 2.0, 1.6, edge=col, face="none", lw=2.6, ls="-")
            ax.add_patch(Rectangle((x, y), 2.0, 1.6, facecolor="none", edgecolor=col,
                         hatch="///", lw=0.0, zorder=2))
        else:
            box(ax, x, y, 2.0, 1.6, edge=col, face="none", lw=2.8, ls=style)
        mk = {"verified": "check", "unverified": "?", "occluded": "occl"}[state]
        text(ax, x + 1.0, y + 0.8, mk, fs=15, col=col, ha="center", bold=True)
        text(ax, x + 1.0, y - 0.25, lab, fs=13, col=INK, ha="center")
    # eval-inclusion panel
    text(ax, 11.6, 6.2, "status", fs=18, col=INK, bold=True)
    text(ax, 11.6, 5.4, name, fs=16, col=col, bold=True)
    text(ax, 11.6, 4.6, "evaluation:", fs=14, col=MUTED)
    text(ax, 11.6, 4.1, evl, fs=15, col=col, bold=True)


for s in ["verified", "unverified", "occluded"]:
    f, ax = newfig(); draw(ax, s); save(f, VIZ, s)
