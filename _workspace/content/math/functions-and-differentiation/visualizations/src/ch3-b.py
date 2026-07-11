import sys; sys.path.insert(0,"."); from vizstyle import *
import numpy as np, os
def out(vid,st): d=f"OUT/{vid}"; os.makedirs(d,exist_ok=True); return f"{d}/{st}.webp"

# ===== §4 hessian-curvature-states : convex / saddle / concave =====
def hess(state):
    f,ax=fig(9,7.4); ax.set_aspect("auto"); ax.set_xlim(-3,3); ax.set_ylim(-3.2,3.2)
    x=np.linspace(-2.6,2.6,120)
    if state=="convex":
        ax.plot(x,0.5*x**2-2,color=PRIMARY,lw=4); ttl="convex (bowl): curves UP -> a minimum"
        col=PRIMARY
    elif state=="saddle":
        ax.plot(x,0.5*x**2-2,color=PRIMARY,lw=4,alpha=0.5)
        ax.plot(x,-0.5*x**2+2,color=ORANGE,lw=4,alpha=0.5)
        ttl="saddle: up one way, down the other"; col=INK
    else:
        ax.plot(x,-0.5*x**2+2,color=ORANGE,lw=4); ttl="concave (dome): curves DOWN -> a maximum"; col=ORANGE
    ax.axhline(0,color=FAINT,lw=1.2); ax.axvline(0,color=FAINT,lw=1.2)
    ax.set_title(ttl,fontsize=14,color=col,fontweight="bold",pad=8); ax.axis("off")
    save(f,out("hessian-curvature-states",state))
for s in ["convex","saddle","concave"]: hess(s)

# ===== §5 secant-to-tangent-states : large-h / medium-h / small-h =====
def sec(state):
    f,ax=fig(9,7.4); ax.set_xlim(-0.3,3); ax.set_ylim(-0.5,6); 
    for g in range(0,3): ax.axvline(g,color=FAINT,lw=1.0)
    for g in range(0,6): ax.axhline(g,color=FAINT,lw=1.0)
    ax.axhline(0,color=MUTED,lw=1.6); ax.axvline(0,color=MUTED,lw=1.6)
    x=np.linspace(-0.2,2.6,150); ax.plot(x,x**2,color=INK,lw=3.5,zorder=2)  # f=x^2
    x0=1.0; h={"large-h":1.2,"medium-h":0.6,"small-h":0.15}[state]
    p0=np.array([x0,x0**2]); p1=np.array([x0+h,(x0+h)**2])
    slope=((x0+h)**2-x0**2)/h
    xs=np.array([-0.2,2.6]); ax.plot(xs, x0**2+slope*(xs-x0), color=ORANGE, lw=3.5, zorder=3)
    for p in (p0,p1): ax.scatter([p[0]],[p[1]],s=80,color=ORANGE,ec=INK,lw=1.4,zorder=4)
    ax.text(1.5,5.5,f"h = {h}   ->   slope = {slope:.2f}",ha="center",fontsize=17,color=ORANGE,fontweight="bold")
    ax.text(1.5,-0.4,"as h -> 0, secant slope -> true tangent (2.00)",ha="center",fontsize=13,color=MUTED)
    save(f,out("secant-to-tangent-states",state))
for s in ["large-h","medium-h","small-h"]: sec(s)

# ===== §6 backprop-relay (신규) : forward / backward =====
def backprop(state):
    f,ax=fig(13,5); ax.set_aspect("auto"); ax.set_xlim(0,13.5); ax.set_ylim(0,5.5)
    nodes=[(1.5,"x"),(4.3,"W1 x"),(7.1,"relu"),(9.9,"W2 .."),(12.5,"loss")]
    for cx,lab in nodes:
        ax.add_patch(Rectangle((cx-0.75,2.2),1.5,1.2,fc="#fff",ec=INK,lw=2.6)); ax.text(cx,2.8,lab,ha="center",va="center",fontsize=15,color=INK,fontweight="bold")
    if state in ("forward","both"):
        for i in range(len(nodes)-1):
            ax.annotate("",xy=(nodes[i+1][0]-0.8,3.05),xytext=(nodes[i][0]+0.8,3.05),arrowprops=dict(arrowstyle="-|>",color=PRIMARY,lw=3))
        ax.text(7,4.4,"forward: data flows left -> right",ha="center",fontsize=16,color=PRIMARY,fontweight="bold")
    if state in ("backward","both"):
        for i in range(len(nodes)-1,0,-1):
            ax.annotate("",xy=(nodes[i-1][0]+0.8,2.55),xytext=(nodes[i][0]-0.8,2.55),arrowprops=dict(arrowstyle="-|>",color=ORANGE,lw=3))
        ax.text(7,1.2,"backward: gradient flows right -> left (chain rule relay)",ha="center",fontsize=16,color=ORANGE,fontweight="bold")
    save(f,out("backprop-relay-states",state))
for s in ["forward","backward","both"]: backprop(s)
