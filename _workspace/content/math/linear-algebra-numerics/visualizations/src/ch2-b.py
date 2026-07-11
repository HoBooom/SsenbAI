import sys; sys.path.insert(0,"."); from vizstyle import *
from matplotlib.patches import Circle, FancyArrowPatch
import numpy as np, os
def out(vid,st): d=f"OUT/{vid}"; os.makedirs(d,exist_ok=True); return f"{d}/{st}.webp"
def axes(ax,xr,yr):
    for g in range(xr[0],xr[1]+1): ax.axvline(g,color=FAINT,lw=1.0,zorder=0)
    for g in range(yr[0],yr[1]+1): ax.axhline(g,color=FAINT,lw=1.0,zorder=0)
    ax.axhline(0,color=MUTED,lw=1.8,zorder=1); ax.axvline(0,color=MUTED,lw=1.8,zorder=1)

# ===== §2 rank-collapse-states : full-rank / rank-deficient =====
rng=np.random.default_rng(1)
grid_pts=np.array([[x,y] for x in np.linspace(-2,2,9) for y in np.linspace(-2,2,9)])
def rank(state):
    f,ax=fig(9.5,7.6); ax.set_xlim(-3.4,3.4); ax.set_ylim(-3.4,3.4); axes(ax,(-3,3),(-3,3))
    if state=="full-rank": Mm=np.array([[1.3,0.4],[0.3,1.1]]); note="full rank: plane -> plane (reversible)"
    else: Mm=np.array([[1.0,0.5],[2.0,1.0]]); note="rank-deficient: plane -> line (crushed, not reversible)"
    out_pts=grid_pts@Mm.T
    for p in out_pts:
        ax.add_patch(Circle(p,0.055,fc=PRIMARY if state=="full-rank" else ORANGE,ec="none",alpha=0.8))
    # 기저벡터
    i_hat=Mm@np.array([1,0]); j_hat=Mm@np.array([0,1])
    ax.annotate("",xy=i_hat,xytext=(0,0),arrowprops=dict(arrowstyle="-|>",color=INK,lw=3.5))
    ax.annotate("",xy=j_hat,xytext=(0,0),arrowprops=dict(arrowstyle="-|>",color=INK,lw=3.5))
    ax.text(0,3.05,note,ha="center",fontsize=14,color=(PRIMARY if state=="full-rank" else ORANGE),fontweight="bold")
    save(f,out("rank-collapse-states",state))
for s in ["full-rank","rank-deficient"]: rank(s)

# ===== §5 condition-number-sensitivity : original / perturbed / overlay =====
def cond(state):
    f,ax=fig(9.5,7.4); ax.set_xlim(-0.6,5.4); ax.set_ylim(-0.6,5.4); axes(ax,(0,5),(0,5))
    # 거의 평행한 두 직선(조건수 큼) — 교점이 입력 작은 변화에 크게 움직임
    def draw(b2,col,lab,ls="-"):
        xs=np.array([-0.5,5.5])
        ax.plot(xs, 1.0*xs+0.3, color=INK, lw=2.4, ls=ls, alpha=0.9)   # line1 고정
        ax.plot(xs, 1.12*xs+b2, color=col, lw=3, ls=ls)                 # line2 (기울기 살짝 다름)
        # 교점
        x=(b2-0.3)/(1.0-1.12); y=1.0*x+0.3
        ax.add_patch(Circle((x,y),0.13,fc=col,ec=INK,lw=1.5,zorder=6))
    if state in ("original","overlay"): draw(0.9,PRIMARY,"orig")
    if state in ("perturbed","overlay"): draw(1.02,ORANGE,"perturbed",ls=(0,(5,3)))
    note={"original":"two near-parallel lines -> one solution",
          "perturbed":"tiny change in a line...",
          "overlay":"...moves the solution a LOT  (ill-conditioned)"}[state]
    ax.text(2.4,5.05,note,ha="center",fontsize=13.5,color=INK,fontweight="bold")
    save(f,out("condition-number-sensitivity",state))
for s in ["original","perturbed","overlay"]: cond(s)

# ===== §6 ai-tensor-gpu (신규) : 딥러닝=행렬곱 엔진 / GPU 병렬 =====
def engine(state):
    f,ax=fig(12.5,6); ax.set_aspect("auto"); ax.set_xlim(0,13); ax.set_ylim(0,6.5)
    if state=="layer":
        # 한 층 = 행렬곱 y=Wx
        xs=[Circle((1.6,y),0.22,fc=INK) for y in (4.4,3.4,2.4)]
        ys=[Circle((5.2,y),0.22,fc=INK) for y in (4.9,3.9,2.9,1.9)]
        for xd in xs:
            for yd in ys: ax.plot([xd.center[0],yd.center[0]],[xd.center[1],yd.center[1]],color=FAINT,lw=1.6,zorder=1)
        for d in xs+ys: ax.add_patch(d)
        ax.text(1.6,1.5,"x",ha="center",fontsize=20,color=INK,fontweight="bold")
        ax.text(5.2,0.9,"y = W x",ha="center",fontsize=22,color=PRIMARY,fontweight="bold")
        ax.text(8.2,3.4,"one layer\n= one matmul",ha="left",va="center",fontsize=20,color=INK,fontweight="bold")
        note="a neural network layer is a matrix multiply"
    else:
        # GPU 병렬: 여러 곱셈이 동시에
        for i in range(4):
            for j in range(6):
                ax.add_patch(Rectangle((1.2+j*1.7,1.0+i*1.05),1.4,0.8,fc=PRIMARY_FILL,ec=PRIMARY,lw=2))
                ax.text(1.9+j*1.7,1.4+i*1.05,"x",ha="center",va="center",fontsize=15,color=PRIMARY,fontweight="bold")
        ax.text(6.5,5.6,"GPU: thousands of multiplies at the same time",ha="center",fontsize=17,color=INK,fontweight="bold")
        note="matmuls don't wait for each other -> massive parallelism"
    ax.text(6.5,0.25,note,ha="center",fontsize=13.5,color=MUTED)
    save(f,out("matmul-engine-states",state))
for s in ["layer","parallel"]: engine(s)
