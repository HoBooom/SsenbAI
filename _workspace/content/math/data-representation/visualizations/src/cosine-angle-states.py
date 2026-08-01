#!/usr/bin/env python3
"""Path C: fixed vector a and three discrete angle states."""
from pathlib import Path
import sys
import numpy as np
from matplotlib.patches import Arc

ROOT=Path(__file__).resolve().parents[6]
sys.path.insert(0,str(ROOT/"tools"/"viz"))
from mplsvg import P,L,write2d_mpl  # noqa: E402

OUT=Path(__file__).resolve().parent.parent/"cosine-angle-states.html"
A=np.array([3.0,1.0]); BS={"same":np.array([4.5,1.5]),"orthogonal":np.array([-1.5,4.5]),"opposite":np.array([-4.5,-1.5])}

def cosine(u,v): return float(u@v/(np.linalg.norm(u)*np.linalg.norm(v)))
def arrow(ax,v,color,label):
    ax.annotate("",xy=v,xytext=(0,0),arrowprops=dict(arrowstyle="-|>",color=color,lw=3,mutation_scale=20),zorder=4)
    ax.text(v[0]*1.08,v[1]*1.08,label,color=color,fontsize=12,weight="bold",ha="center")
def draw(ax,state):
    b=BS[state]; c=cosine(A,b); theta={"same":0,"orthogonal":90,"opposite":180}[state]
    ax.set_xlim(-5.6,5.6); ax.set_ylim(-3.0,5.5); ax.set_aspect("equal")
    ax.set_xticks(range(-5,6)); ax.set_yticks(range(-2,6)); ax.grid(color=P.HAIRLINE,linewidth=.8,zorder=0)
    ax.axhline(0,color=P.FAINT,linewidth=1.2); ax.axvline(0,color=P.FAINT,linewidth=1.2)
    for s in ax.spines.values(): s.set_color(P.FAINT)
    ax.tick_params(colors=P.MUTED,labelsize=7)
    arrow(ax,A,P.INK,"a"); arrow(ax,b,P.PRIMARY,"b")
    if theta:
        a0=np.degrees(np.arctan2(A[1],A[0])); b0=np.degrees(np.arctan2(b[1],b[0])); lo=min(a0,b0); hi=max(a0,b0)
        ax.add_patch(Arc((0,0),2.2,2.2,theta1=lo,theta2=hi,color=P.ORANGE,linewidth=2,zorder=3))
    ax.text(.97,.95,f"angle = {theta}°",transform=ax.transAxes,color=P.MUTED,fontsize=11,ha="right",va="top")
    ax.text(.97,.87,f"cos = {c:+.2f}",transform=ax.transAxes,color=P.PRIMARY,fontsize=14,weight="bold",ha="right",va="top")
    ax.set_xlabel(L("가로 성분","horizontal component"),color=P.MUTED,fontsize=9)
    ax.set_ylabel(L("세로 성분","vertical component"),color=P.MUTED,fontsize=9)

MATH={"kind":"numeric","fixture":{"a":[3,1],"vectors":{"same":[4.5,1.5],"orthogonal":[-1.5,4.5],"opposite":[-4.5,-1.5]}},"claims":[
 {"id":"same","shown_as":"cos = +1.00","js":"VIZMATH.cos(a,vectors.same)","ref":"(a[0]*vectors['same'][0]+a[1]*vectors['same'][1])/(sqrt(a[0]**2+a[1]**2)*sqrt(vectors['same'][0]**2+vectors['same'][1]**2))","value":1,"tol":1e-9,"in_asset":"cos = +1.00"},
 {"id":"orthogonal","shown_as":"cos = +0.00","js":"VIZMATH.cos(a,vectors.orthogonal)","ref":"(a[0]*vectors['orthogonal'][0]+a[1]*vectors['orthogonal'][1])/(sqrt(a[0]**2+a[1]**2)*sqrt(vectors['orthogonal'][0]**2+vectors['orthogonal'][1]**2))","value":0,"tol":1e-9,"in_asset":"cos = +0.00"},
 {"id":"opposite","shown_as":"cos = -1.00","js":"VIZMATH.cos(a,vectors.opposite)","ref":"(a[0]*vectors['opposite'][0]+a[1]*vectors['opposite'][1])/(sqrt(a[0]**2+a[1]**2)*sqrt(vectors['opposite'][0]**2+vectors['opposite'][1]**2))","value":-1,"tol":1e-9,"in_asset":"cos = -1.00"}]}
JS="""var VIZMATH=(function(){function cos(a,b){return(a[0]*b[0]+a[1]*b[1])/(Math.hypot(a[0],a[1])*Math.hypot(b[0],b[1]))}return{cos:cos}})();"""
write2d_mpl(str(OUT),title="코사인과 각도",purpose="벡터 길이는 유지한 채 방향을 바꾸며 코사인 유사도를 검산",kicker=L("방향으로 재는 닮음","SIMILARITY BY DIRECTION"),h1=L("두 화살표가 같은 쪽을 볼수록 닮았습니다","Vectors are more similar when they point alike"),states=[("same",L("같은 방향 (길이 다름)","Same direction (different length)"),L("a와 1.5배 긴 b가 같은 방향이어서 코사인 1","a and a 1.5-times longer b align, cosine 1"),draw),("orthogonal",L("직각","Right angle"),L("a와 b가 직각이어서 코사인 0","a and b are perpendicular, cosine 0"),draw),("opposite",L("반대 방향","Opposite direction"),L("a와 b가 반대 방향이어서 코사인 마이너스 1","a and b oppose, cosine minus 1"),draw)],math=MATH,math_js=JS,w=6.8,h=4.3)
OUT.write_text(OUT.read_text(encoding="utf-8").replace('<html lang="en">','<html lang="ko">',1),encoding="utf-8")
