import sys; sys.path.insert(0,"."); from vizstyle import *
from matplotlib.patches import Circle
import numpy as np, os
def out(vid,st): d=f"OUT/{vid}"; os.makedirs(d,exist_ok=True); return f"{d}/{st}.webp"

# ---------- §1 data-as-sets : 원 안 잘림 없이 + 점을 원 안에 생성 ----------
rng=np.random.default_rng(3)
# 원 안에 점 생성(폴라, 반지름 0.43 이내)
N=64; ang=rng.uniform(0,2*np.pi,N); rad=0.43*np.sqrt(rng.uniform(0,1,N))
P=np.stack([0.5+rad*np.cos(ang), 0.5+rad*np.sin(ang)],axis=1)
def sets(state):
    f,ax=fig(9,8); ax.set_xlim(-0.08,1.08); ax.set_ylim(-0.08,1.16); ax.set_aspect("equal")
    ax.add_patch(Circle((0.5,0.5),0.48,fill=False,ec=INK,lw=2.8))   # 완전한 원(경계 여유)
    ax.text(0.5,1.05,"D",ha="center",fontsize=28,color=INK,fontweight="bold")
    for i,(x,y) in enumerate(P):
        if state=="whole":
            ax.add_patch(Circle((x,y),0.016,fc=INK,ec="none"))
        elif state=="split":
            tr=i<50
            ax.add_patch(Circle((x,y),0.018,fc=(PRIMARY if tr else "#fff"),ec=PRIMARY if tr else INK,lw=1.6))
        else:
            sel=(x-0.5)>0.05 and (y-0.5)>0.08
            ax.add_patch(Circle((x,y),0.018,fc=(PRIMARY if sel else "#fff"),ec=(PRIMARY if sel else FAINT),lw=1.6))
    save(f,out("data-as-sets",state))
for s in ["whole","split","filter"]: sets(s)

# ---------- §6 embedding-analogy : 3상태 버튼(words/gender/analogy) 새 디자인 ----------
VEC={"king":(0.99,0.02),"man":(0.02,0.03),"woman":(0.01,0.98),"queen":(0.97,0.95)}
def Q(n): x,y=(VEC[n] if isinstance(n,str) else n); return np.array([(x-0.5)*4.6,(y-0.5)*4.6])
def emb(state):
    f,ax=fig(9.8,7.8); ax.set_xlim(-3,3.2); ax.set_ylim(-3,3.4)
    for g in range(-3,4): ax.axvline(g,color=FAINT,lw=1.0); ax.axhline(g,color=FAINT,lw=1.0)
    ax.axhline(0,color=MUTED,lw=1.6); ax.axvline(0,color=MUTED,lw=1.6)
    for n in ("king","man","woman","queen"):
        p=Q(n); ax.add_patch(Circle(p,0.12,fc=INK,ec="none",zorder=5))
        ax.text(p[0],p[1]+(0.42 if VEC[n][1]<0.5 else -0.47),n,ha="center",fontsize=20,color=INK,
                fontweight="bold",va="bottom" if VEC[n][1]<0.5 else "top")
    if state in ("gender","analogy"):
        ax.annotate("",xy=Q("woman"),xytext=Q("man"),arrowprops=dict(arrowstyle="-|>",color=ORANGE,lw=4))
        mid=(Q("man")+Q("woman"))/2; ax.text(mid[0]-0.15,mid[1],"+gender",color=ORANGE,fontsize=17,fontweight="bold",ha="right",va="center")
        if state=="gender":
            ax.annotate("",xy=Q("queen"),xytext=Q("king"),arrowprops=dict(arrowstyle="-|>",color=PRIMARY,lw=3,linestyle=(0,(5,3))))
    if state=="analogy":
        r=Q((0.98,0.97))
        ax.annotate("",xy=r,xytext=Q("king"),arrowprops=dict(arrowstyle="-|>",color=PRIMARY,lw=4))
        ax.add_patch(Circle(r,0.32,fill=False,ec=PRIMARY,lw=3,zorder=6))
        ax.text(2.9,3.1,"king - man + woman  ~  queen",ha="right",fontsize=15,color=PRIMARY,fontweight="bold")
    save(f,out("embedding-analogy",state))
for s in ["words","gender","analogy"]: emb(s)
