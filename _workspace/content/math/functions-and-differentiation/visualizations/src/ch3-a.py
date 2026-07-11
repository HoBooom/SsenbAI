import sys; sys.path.insert(0,"."); from vizstyle import *
import numpy as np, os
def out(vid,st): d=f"OUT/{vid}"; os.makedirs(d,exist_ok=True); return f"{d}/{st}.webp"
def base(ax,xr,yr):
    for g in range(xr[0],xr[1]+1): ax.axvline(g,color=FAINT,lw=1.0,zorder=0)
    for g in range(yr[0],yr[1]+1): ax.axhline(g,color=FAINT,lw=1.0,zorder=0)
    ax.axhline(0,color=MUTED,lw=1.8,zorder=1); ax.axvline(0,color=MUTED,lw=1.8,zorder=1)

# ===== §1 activation-necessity-states : linear / relu / compare =====
def act(state):
    f,ax=fig(9.5,7); ax.set_xlim(-3.2,3.2); ax.set_ylim(-1.2,3.4); base(ax,(-3,3),(-1,3))
    x=np.linspace(-3,3,200)
    if state=="linear":
        ax.plot(x,0.6*x+0.4,color=PRIMARY,lw=4); ax.text(0,3.1,"stack linear layers  ->  still ONE straight line",ha="center",fontsize=13.5,color=PRIMARY,fontweight="bold")
    elif state=="relu":
        ax.plot(x,np.maximum(0,0.6*x+0.4),color=ORANGE,lw=4); ax.text(0,3.1,"add ReLU  ->  the line can BEND",ha="center",fontsize=13.5,color=ORANGE,fontweight="bold")
    else:
        ax.plot(x,0.6*x+0.4,color=PRIMARY,lw=3.5,alpha=0.9)
        ax.plot(x,np.maximum(0,x+0.5)-np.maximum(0,x-0.5)*1.6+0.3,color=ORANGE,lw=4)
        ax.text(0,3.1,"nonlinearity lets a network bend to fit real data",ha="center",fontsize=13.5,color=INK,fontweight="bold")
    save(f,out("activation-necessity-states",state))
for s in ["linear","relu","compare"]: act(s)

# ===== §2 chain-rule-relay-states : stage1 / stage2 / total =====
def chain(state):
    f,ax=fig(12.5,5); ax.set_aspect("auto"); ax.set_xlim(0,13); ax.set_ylim(0,5.5)
    # x --f--> y --g--> z ,  f'=2, g'(y)=3  => dz/dx=6
    for cx,lab in [(2,"x"),(6.5,"y"),(11,"z")]:
        ax.add_patch(Rectangle((cx-0.55,2.3),1.1,1.1,fc="#fff",ec=INK,lw=2.6)); ax.text(cx,2.85,lab,ha="center",va="center",fontsize=24,color=INK,fontweight="bold")
    ax.annotate("",xy=(5.9,2.85),xytext=(2.6,2.85),arrowprops=dict(arrowstyle="-|>",color=INK,lw=2.6))
    ax.annotate("",xy=(10.4,2.85),xytext=(7.1,2.85),arrowprops=dict(arrowstyle="-|>",color=INK,lw=2.6))
    ax.text(4.25,3.25,"f",ha="center",fontsize=18,color=MUTED,fontweight="bold")
    ax.text(8.75,3.25,"g",ha="center",fontsize=18,color=MUTED,fontweight="bold")
    if state in ("stage1","total"):
        ax.text(4.25,1.9,"dy/dx = 2",ha="center",fontsize=18,color=PRIMARY,fontweight="bold")
    if state in ("stage2","total"):
        ax.text(8.75,1.9,"dz/dy = 3",ha="center",fontsize=18,color=ORANGE,fontweight="bold")
    if state=="total":
        ax.text(6.5,0.7,"dz/dx = (dz/dy) x (dy/dx) = 3 x 2 = 6",ha="center",fontsize=20,color=INK,fontweight="bold")
    save(f,out("chain-rule-relay-states",state))
for s in ["stage1","stage2","total"]: chain(s)

# ===== §3 gradient-direction-states : east / north / gradient =====
def grad(state):
    f,ax=fig(8.6,7.6); ax.set_xlim(-3.2,3.2); ax.set_ylim(-3.2,3.2)
    xs=np.linspace(-3,3,120); X,Y=np.meshgrid(xs,xs); Z=X**2+Y**2
    ax.contour(X,Y,Z,levels=[0.5,1.5,3,5,7],colors=FAINT,linewidths=1.5)
    p=np.array([1.4,1.0])
    ax.scatter([p[0]],[p[1]],s=90,color=INK,zorder=5)
    if state in ("east","gradient"):
        ax.annotate("",xy=(p[0]+1.1,p[1]),xytext=tuple(p),arrowprops=dict(arrowstyle="-|>",color=PRIMARY,lw=3.5))
        ax.text(p[0]+1.2,p[1]-0.05,"df/dx",color=PRIMARY,fontsize=15,fontweight="bold",va="center")
    if state in ("north","gradient"):
        ax.annotate("",xy=(p[0],p[1]+1.1),xytext=tuple(p),arrowprops=dict(arrowstyle="-|>",color=ORANGE,lw=3.5))
        ax.text(p[0]+0.1,p[1]+1.2,"df/dy",color=ORANGE,fontsize=15,fontweight="bold")
    if state=="gradient":
        g=np.array([2*p[0],2*p[1]]); g=g/np.linalg.norm(g)*1.55
        ax.annotate("",xy=(p[0]+g[0],p[1]+g[1]),xytext=tuple(p),arrowprops=dict(arrowstyle="-|>",color=INK,lw=4.5))
        ax.text(p[0]+g[0]+0.1,p[1]+g[1]+0.1,"gradient\n(steepest)",color=INK,fontsize=14,fontweight="bold")
    ttl={"east":"partial df/dx: move only along x","north":"partial df/dy: move only along y","gradient":"gradient = combine both -> steepest uphill"}[state]
    ax.set_title(ttl,fontsize=14,color=INK,fontweight="bold",pad=8); ax.axis("off")
    save(f,out("gradient-direction-states",state))
for s in ["east","north","gradient"]: grad(s)
