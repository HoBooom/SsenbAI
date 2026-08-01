#!/usr/bin/env python3
"""Path C: compare Euclidean and Manhattan distance on one fixed pair."""
from pathlib import Path
import sys
import numpy as np

ROOT = Path(__file__).resolve().parents[6]
sys.path.insert(0, str(ROOT / "tools" / "viz"))
from mplsvg import P, L, write2d_mpl  # noqa: E402

OUT = Path(__file__).resolve().parent.parent / "l1-l2-distance.html"
A = np.array([0.0, 0.0]); B = np.array([3.0, 4.0])

def draw(ax, state):
    ax.set_xlim(-.6, 4.2); ax.set_ylim(-.6, 5.2); ax.set_aspect("equal")
    ax.set_xticks(range(0, 5)); ax.set_yticks(range(0, 6))
    ax.grid(color=P.HAIRLINE, linewidth=.9, zorder=0)
    for spine in ax.spines.values(): spine.set_color(P.FAINT)
    ax.tick_params(colors=P.MUTED, labelsize=8)
    ax.scatter([0,3], [0,4], s=65, color=P.INK, zorder=5)
    ax.text(-.14,-.25,"A (0, 0)",color=P.INK,fontsize=9,ha="right")
    ax.text(3.12,4.12,"B (3, 4)",color=P.INK,fontsize=9,weight="bold")
    if state in ("l2", "overlap"):
        ax.plot([0,3],[0,4],color=P.PRIMARY,linewidth=3.2,zorder=3,
                label=L("L2 직선 = 5","L2 straight = 5"))
    if state in ("l1", "overlap"):
        ax.plot([0,3,3],[0,0,4],color=P.ORANGE,linewidth=3.2,zorder=4,
                label=L("L1 계단 = 7","L1 steps = 7"))
    title={"l2":L("곧장 가면 L2 = 5","Straight path: L2 = 5"),
           "l1":L("격자를 따르면 L1 = 7","Grid path: L1 = 7"),
           "overlap":L("같은 두 점, 다른 자","Same points, different rulers")}[state]
    ax.text(.03,.96,title,transform=ax.transAxes,color=P.INK,fontsize=12,weight="bold",va="top")
    ax.legend(loc="lower right",frameon=False,fontsize=9)
    ax.set_xlabel(L("x 변화량","change in x"),color=P.MUTED,fontsize=9)
    ax.set_ylabel(L("y 변화량","change in y"),color=P.MUTED,fontsize=9)

MATH={"kind":"numeric","fixture":{"a":[0,0],"b":[3,4]},"claims":[
 {"id":"l2","shown_as":"L2 직선 = 5","js":"VIZMATH.l2(a,b)","ref":"sqrt((b[0]-a[0])**2+(b[1]-a[1])**2)","value":5,"tol":1e-9,"in_asset":"L2 직선 = 5"},
 {"id":"l1","shown_as":"L1 계단 = 7","js":"VIZMATH.l1(a,b)","ref":"Abs(b[0]-a[0])+Abs(b[1]-a[1])","value":7,"tol":1e-9,"in_asset":"L1 계단 = 7"}]}
JS="""var VIZMATH=(function(){function l2(a,b){return Math.hypot(b[0]-a[0],b[1]-a[1])}function l1(a,b){return Math.abs(b[0]-a[0])+Math.abs(b[1]-a[1])}return{l2:l2,l1:l1}})();"""
write2d_mpl(str(OUT),title="L1과 L2 거리",purpose="같은 두 점을 다른 거리 규칙으로 잰 결과를 비교",kicker=L("거리의 두 가지 자","TWO DISTANCE RULERS"),h1=L("목적지까지 얼마나 멀까요?","How far is the destination?"),states=[("l2",L("L2 직선 경로","L2 straight path"),L("A에서 B까지 곧장 잇는 길이 5의 직선","Straight segment of length 5 from A to B"),draw),("l1",L("L1 계단 경로","L1 step path"),L("오른쪽 3칸과 위 4칸으로 이동하는 길이 7의 계단","Grid path of length 7: right 3 and up 4"),draw),("overlap",L("겹쳐보기","Overlay"),L("같은 두 점의 L2 직선과 L1 계단 경로 비교","L2 and L1 paths overlaid for the same points"),draw)],math=MATH,math_js=JS,w=6.2,h=4.4)
OUT.write_text(OUT.read_text(encoding="utf-8").replace('<html lang="en">','<html lang="ko">',1),encoding="utf-8")
