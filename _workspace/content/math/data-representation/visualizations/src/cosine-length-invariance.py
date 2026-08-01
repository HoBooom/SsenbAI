#!/usr/bin/env python3
"""Path C: one static view showing raw and normalized vectors."""
from pathlib import Path
import sys
import numpy as np

ROOT=Path(__file__).resolve().parents[6]
sys.path.insert(0,str(ROOT/"tools"/"viz"))
from mplsvg import P,L,write2d_mpl  # noqa: E402
OUT=Path(__file__).resolve().parent.parent/"cosine-length-invariance.html"
A=np.array([8.0,2.0]); B=np.array([80.0,20.0])

def vec(ax,v,color,label,lw=2.8):
    ax.annotate("",xy=v,xytext=(0,0),arrowprops=dict(arrowstyle="-|>",color=color,lw=lw,mutation_scale=18),zorder=4)
    ax.text(v[0],v[1],label,color=color,fontsize=10,weight="bold",ha="left",va="bottom")
def draw(ax,state):
    ax.set_xlim(-5,88); ax.set_ylim(-3,27); ax.set_aspect("equal")
    ax.set_xticks([0,20,40,60,80]); ax.set_yticks([0,5,10,15,20,25]); ax.grid(color=P.HAIRLINE,linewidth=.8)
    ax.axhline(0,color=P.FAINT); ax.axvline(0,color=P.FAINT)
    for s in ax.spines.values(): s.set_color(P.FAINT)
    ax.tick_params(colors=P.MUTED,labelsize=7)
    vec(ax,A,P.INK,"A=(8,2)"); vec(ax,B,P.PRIMARY,"B=(80,20)")
    ax.text(.02,.96,L("원래 길이: B = 10A","Raw lengths: B = 10A"),transform=ax.transAxes,color=P.INK,fontsize=11,weight="bold",va="top")
    ins=ax.inset_axes([.56,.12,.39,.57]); ins.set_xlim(-.08,1.1); ins.set_ylim(-.08,.42); ins.set_aspect("equal")
    ins.set_xticks([0,.5,1]); ins.set_yticks([0,.25]); ins.grid(color=P.HAIRLINE,linewidth=.7)
    for s in ins.spines.values(): s.set_color(P.FAINT)
    ins.tick_params(colors=P.MUTED,labelsize=6)
    ua=A/np.linalg.norm(A); ub=B/np.linalg.norm(B)
    vec(ins,ua,P.INK,"Â",2.6); vec(ins,ub,P.PRIMARY,"B̂",1.4)
    ins.set_title(L("정규화하면 두 화살표가 겹침","After normalization, arrows overlap"),color=P.INK,fontsize=8,pad=4)
    ax.text(.97,.92,"cos(A, B) = 1.00",transform=ax.transAxes,color=P.ACCENT,fontsize=12,weight="bold",ha="right")
    ax.set_xlabel(L("가로 성분","horizontal component"),color=P.MUTED,fontsize=9)
    ax.set_ylabel(L("세로 성분","vertical component"),color=P.MUTED,fontsize=9)

MATH={"kind":"numeric","fixture":{"a":[8,2],"b":[80,20]},"claims":[
 {"id":"scale","shown_as":"B = 10A","js":"VIZMATH.scale(a,b)","ref":"b[0]/a[0]","value":10,"tol":1e-9,"in_asset":"B = 10A"},
 {"id":"cos","shown_as":"cos(A, B) = 1.00","js":"VIZMATH.cos(a,b)","ref":"(a[0]*b[0]+a[1]*b[1])/(sqrt(a[0]**2+a[1]**2)*sqrt(b[0]**2+b[1]**2))","value":1,"tol":1e-9,"in_asset":"cos(A, B) = 1.00"}]}
JS="""var VIZMATH=(function(){function scale(a,b){return b[0]/a[0]}function cos(a,b){return(a[0]*b[0]+a[1]*b[1])/(Math.hypot(a[0],a[1])*Math.hypot(b[0],b[1]))}return{scale:scale,cos:cos}})();"""
write2d_mpl(str(OUT),title="코사인과 길이",purpose="10배 길어진 같은 방향 벡터가 정규화 뒤 겹침을 확인",kicker=L("길이 무관","LENGTH INVARIANT"),h1=L("크기가 아니라 방향을 비교합니다","Compare direction, not magnitude"),states=[("length",L("길이 무관","Length invariant"),L("A와 10배 긴 B가 정규화 뒤 겹치며 코사인 1","A and ten-times longer B overlap after normalization, cosine 1"),draw)],math=MATH,math_js=JS,w=8.0,h=3.7)
OUT.write_text(OUT.read_text(encoding="utf-8").replace('<html lang="en">','<html lang="ko">',1),encoding="utf-8")
