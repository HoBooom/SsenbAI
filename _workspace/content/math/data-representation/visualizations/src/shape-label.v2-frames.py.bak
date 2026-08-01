import sys; sys.path.insert(0,"."); from vizstyle import *
import numpy as np, os
from matplotlib.patches import Ellipse, Circle
rng=np.random.default_rng(3)
def out(vid,st): d=f"OUT/{vid}"; os.makedirs(d,exist_ok=True); return f"{d}/{st}.webp"

# ---------- §1 sets-and-data : whole / split / filter ----------
pts=rng.uniform(0.08,0.92,size=(70,2))
def sets(state):
    f,ax=fig(11,7); ax.set_xlim(0,1.15); ax.set_ylim(-0.05,1.12)
    ax.add_patch(Ellipse((0.5,0.52),1.02,0.98,fill=False,ec=INK,lw=2.6))
    ax.text(0.5,1.06,"D",ha="center",fontsize=26,color=INK,fontweight="bold")
    for i,(x,y) in enumerate(pts):
        if state=="whole":
            ax.add_patch(Circle((x,y),0.017,fc=INK,ec="none"))
        elif state=="split":
            tr = i<55
            ax.add_patch(Circle((x,y),0.018,fc=(PRIMARY if tr else "#fff"),
                ec=PRIMARY if tr else INK,lw=1.6))
        else: # filter: 오른쪽 위 조건
            sel = x>0.5 and y>0.55
            ax.add_patch(Circle((x,y),0.018,fc=(PRIMARY if sel else "#fff"),
                ec=(PRIMARY if sel else FAINT),lw=1.6))
    save(f,out("sets-and-data",state))
for s in ["whole","split","filter"]: sets(s)

# ---------- §2 tensor-dimension-ladder (사다리) ----------
def ladder():
    f,ax=fig(14,4.6); ax.set_aspect("auto"); ax.set_xlim(0.05,13.25); ax.set_ylim(-0.5,4.8)  # 사다리 전체 중심 대칭
    S=0.72; M=[[85,92,78],[90,88,95],[70,75,80],[60,100,85]]
    def block(x0,y0,vals,hi=False,ghost=False):
        vals=vals if isinstance(vals[0],list) else [vals]
        for r,row in enumerate(vals):
            for c,v in enumerate(row):
                h=hi and r==0
                if ghost: ax.add_patch(Rectangle((x0+c*S,y0-r*S),S,S,fc="#fff",ec=FAINT,lw=1.3,zorder=1))
                else: sq(ax,x0+c*S,y0-r*S,v,S,PRIMARY_FILL if h else "#fff",PRIMARY if h else INK,PRIMARY if h else INK,2.2,fs=15)
    block(0.4,2.4,[[85]]); ax.text(0.4+S/2,1.5,"scalar",ha="center",fontsize=14,color=INK,fontweight="bold"); ax.text(0.4+S/2,1.05,"()",ha="center",fontsize=12,color=MUTED)
    block(2.2,2.4,[85,92,78]); ax.text(2.2+1.5*S,1.5,"vector",ha="center",fontsize=14,color=INK,fontweight="bold"); ax.text(2.2+1.5*S,1.05,"(3,)",ha="center",fontsize=12,color=MUTED)
    block(5.6,3.5,M,hi=True); ax.text(5.6+1.5*S,-0.05,"matrix",ha="center",fontsize=14,color=INK,fontweight="bold"); ax.text(5.6+1.5*S,-0.5,"(4, 3)",ha="center",fontsize=12,color=MUTED)
    tx,ty=10.2,3.5
    for r in range(4):
        for c in range(3): ax.add_patch(Rectangle((tx+0.55+c*S,ty+0.4-r*S),S,S,fc="#fff",ec=FAINT,lw=1.3,zorder=1))
    block(tx,ty,M); ax.text(tx+1.5*S,-0.05,"tensor",ha="center",fontsize=14,color=INK,fontweight="bold"); ax.text(tx+1.5*S,-0.5,"(2, 4, 3)",ha="center",fontsize=12,color=MUTED)
    for x in [1.75,4.6,9.2]:
        ax.annotate("",xy=(x+0.4,2.1),xytext=(x,2.1),arrowprops=dict(arrowstyle="-|>",color=INK,lw=2.4))
        ax.text(x+0.2,2.45,"+1 axis",ha="center",fontsize=11,color=MUTED,fontweight="bold")
    save(f,out("tensor-dimension-ladder","ladder"))
ladder()

# ---------- §2 tensor-block (#23) ----------
def tblock():
    f,ax=fig(10,7.6); ax.set_xlim(0,10); ax.set_ylim(0,8.4)
    M=[[85,92,78],[90,88,95],[70,75,80],[60,100,85]]; S=1.0; x0,y0=2.7,1.2; dx,dy=0.95,0.62
    for r in range(4):
        for c in range(3): ax.add_patch(Rectangle((x0+dx+c*S,y0+dy+(3-r)*S),S,S,fc="#fff",ec=FAINT,lw=1.4,zorder=1))
    for (cx,cy) in [(x0,y0+4*S),(x0+3*S,y0+4*S),(x0,y0),(x0+3*S,y0)]:
        ax.plot([cx,cx+dx],[cy,cy+dy],color=INK,lw=2.2,zorder=1)
    for r in range(4):
        for c in range(3):
            h=(r==0); sq(ax,x0+c*S,y0+(3-r)*S,M[r][c],S,PRIMARY_FILL if h else "#fff",PRIMARY if h else INK,PRIMARY if h else INK,2.8 if h else 2.4,fs=18)
    ax.annotate("",xy=(x0-0.5,y0-0.05),xytext=(x0-0.5,y0+4*S+0.05),arrowprops=dict(arrowstyle="-|>",color=INK,lw=2.4))
    ax.text(x0-0.7,y0+2*S,"axis 1 (4)",ha="right",va="center",fontsize=13,color=MUTED,fontweight="bold",rotation=90)
    ax.annotate("",xy=(x0+3*S+0.05,y0+4*S+0.4),xytext=(x0-0.05,y0+4*S+0.4),arrowprops=dict(arrowstyle="-|>",color=INK,lw=2.4))
    ax.text(x0+1.5*S,y0+4*S+0.62,"axis 2 (3)",ha="center",fontsize=13,color=MUTED,fontweight="bold")
    ax.annotate("",xy=(x0+dx,y0+dy),xytext=(x0-0.05,y0-0.05),arrowprops=dict(arrowstyle="-|>",color=INK,lw=2.4))
    ax.text(x0+dx*0.5-0.25,y0+dy*0.5-0.32,"axis 0 (2)",ha="right",va="top",fontsize=12,color=MUTED,fontweight="bold")
    ax.text(5,8.1,"shape = (2, 4, 3)   ndim = 3",ha="center",fontsize=19,color=INK,fontweight="bold")
    save(f,out("tensor-block","block"))
tblock()

# ---------- §3 shape-label ----------
def shapelabel():
    f,ax=fig(10,7); ax.set_xlim(1.75,6.45); ax.set_ylim(0,7.5); S=1.0; x0,y0=3.0,1.2  # 콘텐츠(4rows~3cols) 대칭 중앙
    for r in range(4):
        for c in range(3): sq(ax,x0+c*S,y0+(3-r)*S,None,S,"#fff",INK,INK,2.4)
    ax.annotate("",xy=(x0-0.45,y0-0.02),xytext=(x0-0.45,y0+4*S+0.02),arrowprops=dict(arrowstyle="<->",color=PRIMARY,lw=3))
    ax.text(x0-0.65,y0+2*S,"4 rows",ha="right",va="center",fontsize=16,color=PRIMARY,fontweight="bold",rotation=90)
    ax.annotate("",xy=(x0+3*S+0.02,y0+4*S+0.4),xytext=(x0-0.02,y0+4*S+0.4),arrowprops=dict(arrowstyle="<->",color=ORANGE,lw=3))
    ax.text(x0+1.5*S,y0+4*S+0.62,"3 cols",ha="center",fontsize=16,color=ORANGE,fontweight="bold")
    ax.text(4.5,7.0,"shape = (4, 3)",ha="center",fontsize=24,color=INK,fontweight="bold")
    ax.text(4.5,0.5,"shape = size label per axis",ha="center",fontsize=14,color=MUTED)
    save(f,out("shape-label","label"))
shapelabel()

# ---------- §3 reshape-preserves-count : grid2d / flat / grid3d ----------
def reshape(state):
    f,ax=fig(12,5); ax.set_aspect("auto"); ax.set_xlim(0,13); ax.set_ylim(-1,4.5); S=0.9
    vals=list(range(12))
    if state=="grid2d": rows,cols,x0=2,6,1.2
    elif state=="flat": rows,cols,x0=1,12,0.6
    else: rows,cols,x0=3,4,3.4
    y0=0.6+ (4-rows)*S/2 if rows<4 else 0.6
    for i,v in enumerate(vals):
        r=i//cols; c=i%cols
        sq(ax,x0+c*S,y0+(rows-1-r)*S,v,S,PRIMARY_FILL,PRIMARY,PRIMARY,2.2,fs=15)
    shp={"grid2d":"(2, 6)","flat":"(12,)","grid3d":"(3, 4)"}[state]
    ax.text(6.5,4.1,f"shape = {shp}     total = 12",ha="center",fontsize=19,color=INK,fontweight="bold")
    ax.text(6.5,-0.7,"reshape: same 12 numbers, different shape",ha="center",fontsize=13,color=MUTED)
    save(f,out("reshape-preserves-count",state))
for s in ["grid2d","flat","grid3d"]: reshape(s)
