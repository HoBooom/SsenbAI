"""§6 embedding-analogy 재렌더 — 본문(body_md)과 정합.
본문 기술: apple(회색 점) 표시 / man→woman '파란' 화살표 / king→queen 평행 / king→result 유추.
축: royalty(가로)·gender(세로) ASCII 라벨. 프레임 내 한글 없음."""
import sys; sys.path.insert(0,"."); from vizstyle import *
from matplotlib.patches import Circle
import numpy as np, os
def out(vid,st): d=f"OUT/{vid}"; os.makedirs(d,exist_ok=True); return f"{d}/{st}.webp"
VEC={"king":(0.99,0.02),"man":(0.02,0.03),"woman":(0.01,0.98),"queen":(0.97,0.95),"apple":(0.10,0.55)}
def Q(n): x,y=(VEC[n] if isinstance(n,str) else n); return np.array([(x-0.5)*4.6,(y-0.5)*4.6])
def emb(state):
    f,ax=fig(9.8,7.8); ax.set_xlim(-3,3.2); ax.set_ylim(-3,3.2)
    for g in range(-3,4): ax.axvline(g,color=FAINT,lw=1.0); ax.axhline(g,color=FAINT,lw=1.0)
    ax.axhline(0,color=MUTED,lw=1.6); ax.axvline(0,color=MUTED,lw=1.6)
    # 축 라벨(ASCII) — 본문의 '왕족 정도(가로)'·'성별(세로)'과 정합
    ax.text(3.05,0.12,"royalty",ha="right",va="bottom",fontsize=13,color=MUTED,style="italic")
    ax.text(0.12,3.05,"gender",ha="left",va="top",fontsize=13,color=MUTED,style="italic")
    # 4개 단어 점(검정) + apple(회색) — 본문에 apple 언급되므로 항상 표시
    for n in ("king","man","woman","queen"):
        p=Q(n); ax.add_patch(Circle(p,0.12,fc=INK,ec="none",zorder=5))
        ax.text(p[0],p[1]+(0.42 if VEC[n][1]<0.5 else -0.47),n,ha="center",fontsize=19,color=INK,
                fontweight="bold",va="bottom" if VEC[n][1]<0.5 else "top")
    ap=Q("apple"); ax.add_patch(Circle(ap,0.11,fc=MUTED,ec="none",zorder=4))
    ax.text(ap[0]+0.22,ap[1]-0.3,"apple",ha="left",va="center",fontsize=15,color=MUTED,fontweight="bold")
    if state in ("gender","analogy"):
        # man->woman : 파란 화살표(+gender) — 본문 "파란 화살표"와 정합
        ax.annotate("",xy=Q("woman"),xytext=Q("man"),arrowprops=dict(arrowstyle="-|>",color=PRIMARY,lw=4))
        mid=(Q("man")+Q("woman"))/2; ax.text(mid[0]-0.15,mid[1],"+gender",color=PRIMARY,fontsize=16,fontweight="bold",ha="right",va="center")
        if state=="gender":
            # king->queen : 같은 방향 평행(파란 점선)
            ax.annotate("",xy=Q("queen"),xytext=Q("king"),arrowprops=dict(arrowstyle="-|>",color=PRIMARY,lw=3,linestyle=(0,(5,3))))
    if state=="analogy":
        r=Q((0.98,0.97))
        ax.annotate("",xy=r,xytext=Q("king"),arrowprops=dict(arrowstyle="-|>",color=PRIMARY,lw=4))
        ax.add_patch(Circle(r,0.32,fill=False,ec=PRIMARY,lw=3,zorder=6))
        ax.text(r[0]+0.15,r[1]+0.1,"result",ha="left",va="bottom",fontsize=15,color=PRIMARY,fontweight="bold")
        ax.text(2.9,-2.85,"king - man + woman  ~  queen",ha="right",fontsize=15,color=PRIMARY,fontweight="bold")
    save(f,out("embedding-analogy",state))
for s in ["words","gender","analogy"]: emb(s)
