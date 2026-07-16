import sys; sys.path.insert(0,"."); from vizstyle import *
import numpy as np, os
def out(vid,st): d=f"OUT/{vid}"; os.makedirs(d,exist_ok=True); return f"{d}/{st}.webp"
def base(ax,xr,yr):
    for g in range(xr[0],xr[1]+1): ax.axvline(g,color=FAINT,lw=1.0,zorder=0)
    for g in range(yr[0],yr[1]+1): ax.axhline(g,color=FAINT,lw=1.0,zorder=0)
    ax.axhline(0,color=MUTED,lw=1.8,zorder=1); ax.axvline(0,color=MUTED,lw=1.8,zorder=1)

# ===== §1 activation-necessity-states =====
# 2026-07-16 전용 스크립트로 이관 — src/activation-necessity-states.py 가 유일 렌더러(수식 in-frame·진짜 3층).

# ===== §2 chain-rule-relay-states =====
# 2026-07-16 전용 스크립트로 이관 — src/chain-rule-relay-states.py 가 유일 렌더러(x→g→u→f→y, 본문 표기 정합).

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
