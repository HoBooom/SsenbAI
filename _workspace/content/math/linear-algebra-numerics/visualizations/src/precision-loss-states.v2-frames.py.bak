import sys; sys.path.insert(0,"."); from vizstyle import *
import numpy as np, os
def out(vid,st): d=f"OUT/{vid}"; os.makedirs(d,exist_ok=True); return f"{d}/{st}.webp"

# ===== §1 matmul-structure-frames : one-cell / one-row / full =====
A=np.array([[1,2],[3,4]]); B=np.array([[5,6],[7,8]]); C=A@B; S=1.0
def mgrid(ax,x0,y0,M,name,rows_hi=None,cols_hi=None,fill=None,cur=None):
    for r in range(2):
        for c in range(2):
            x=x0+c*S; y=y0+(1-r)*S; face="#fff";edge=INK;tc=INK;lw=2.4;val=M[r][c]
            if rows_hi is not None and r in rows_hi: face=PRIMARY_FILL;edge=PRIMARY;lw=2.8
            if cols_hi is not None and c in cols_hi: face=ORANGE_FILL;edge=ORANGE;lw=2.8
            if name=="C":
                if (fill and (r,c) in fill) or cur==(r,c): face=PRIMARY_FILL;edge=PRIMARY;tc=PRIMARY;lw=2.8
                else: val=""
            sq(ax,x,y,val,S,face,edge,tc,lw)
    ax.text(x0+S,y0+2*S+0.28,name,ha="center",fontsize=19,color=MUTED,fontweight="bold")
def matmul(state):
    f,ax=fig(12.8,6.2); ax.set_xlim(0,11.4); ax.set_ylim(-1.5,3.1)
    if state=="one-cell":
        rows_hi={0}; cols_hi={0}; fill=set(); cur=(0,0)
        eq=f"C[1,1] = 1x5 + 2x7 = {C[0][0]}"
    elif state=="one-row":
        rows_hi={0}; cols_hi=None; fill={(0,0),(0,1)}; cur=None
        eq="one row of A  x  all of B  ->  one row of C"
    else:
        rows_hi=None; cols_hi=None; fill={(0,0),(0,1),(1,0),(1,1)}; cur=None
        eq="every cell = one row . one column"
    mgrid(ax,0.4,0.4,A,"A",rows_hi=rows_hi)
    ax.text(2.75,1.4,"x",ha="center",fontsize=28,color=INK,fontweight="bold")
    mgrid(ax,3.3,0.4,B,"B",cols_hi=cols_hi)
    ax.text(5.65,1.4,"=",ha="center",fontsize=28,color=INK,fontweight="bold")
    mgrid(ax,6.2,0.4,C,"C",fill=fill,cur=cur)
    ax.text(5.7,-1.0,eq,ha="center",fontsize=22,color=PRIMARY,fontweight="bold")
    save(f,out("matmul-structure-frames",state))
for s in ["one-cell","one-row","full"]: matmul(s)

# ===== §1 transpose (신규) =====
def transpose():
    f,ax=fig(11,5.6); ax.set_xlim(0.1,8.8); ax.set_ylim(-0.7,3.9); S=0.95  # A~A.T 전체 중심(4.45) 대칭
    M=np.array([[1,2,3],[4,5,6]]); MT=M.T
    for r in range(2):
        for c in range(3):
            sq(ax,0.6+c*S,2.0-r*S,M[r][c],S,PRIMARY_FILL if r==0 else "#fff",PRIMARY if r==0 else INK,PRIMARY if r==0 else INK,2.4,fs=18)
    ax.text(0.6+1.5*S,3.05,"A  (2, 3)",ha="center",fontsize=15,color=MUTED,fontweight="bold")
    ax.annotate("",xy=(5.6,1.5),xytext=(4.6,1.5),arrowprops=dict(arrowstyle="-|>",color=INK,lw=2.6))
    ax.text(5.1,1.85,"T",ha="center",fontsize=18,color=INK,fontweight="bold")
    for r in range(3):
        for c in range(2):
            sq(ax,6.4+c*S,2.45-r*S,MT[r][c],S,PRIMARY_FILL if c==0 else "#fff",PRIMARY if c==0 else INK,PRIMARY if c==0 else INK,2.4,fs=18)
    ax.text(6.4+1.0*S,3.5,"A.T  (3, 2)",ha="center",fontsize=15,color=MUTED,fontweight="bold")
    ax.text(4.45,-0.35,"transpose: rows <-> columns  (blue row becomes blue column)",ha="center",fontsize=13,color=MUTED)
    save(f,out("transpose-flip","flip"))
transpose()

# ===== §3 broadcast-stamp-states : vector / stamp / result =====
M=np.array([[10,20,30],[40,50,60],[70,80,90],[15,25,35]]); v=np.array([1,2,3]); R=M+v
def bgrid(ax,x0,y0,A,face=None,edge=INK,tc=INK):
    for r in range(A.shape[0]):
        for c in range(3): sq(ax,x0+c*S,y0+(A.shape[0]-1-r)*S,A[r][c],S,face or "#fff",edge,tc,2.4,fs=17)
def broadcast(state):
    f,ax=fig(13,7); ax.set_xlim(-0.15,12.85); ax.set_ylim(-0.8,5.4)  # 콘텐츠(M~result, 중심 6.35) 대칭
    bgrid(ax,0.4,0.5,M); ax.text(0.4+1.5*S,0.5+4*S+0.28,"M (4,3)",ha="center",fontsize=15,color=MUTED,fontweight="bold")
    ax.text(3.9,2.4,"+",ha="center",fontsize=28,color=INK,fontweight="bold")
    for c in range(3): sq(ax,4.5+c*S,2.0,v[c],S,ORANGE_FILL,ORANGE,ORANGE,2.8,fs=17)
    ax.text(4.5+1.5*S,2.0+S+0.28,"v (3,)",ha="center",fontsize=15,color=ORANGE,fontweight="bold")
    if state in ("stamp","result"):
        for r in range(4):
            ax.annotate("",xy=(8.2,0.5+(3-r)*S+0.5),xytext=(4.5+1.5*S,2.0),
                arrowprops=dict(arrowstyle="-|>",color=ORANGE,lw=2.2,alpha=0.7,connectionstyle="arc3,rad=-0.16"))
    ax.text(8.75,2.4,"=",ha="center",fontsize=28,color=INK,fontweight="bold")
    if state=="result": bgrid(ax,9.3,0.5,R,PRIMARY_FILL,PRIMARY,PRIMARY)
    else:
        for r in range(4):
            for c in range(3): sq(ax,9.3+c*S,0.5+(3-r)*S,"",S,"#fff",FAINT,INK,1.6)
    ax.text(9.3+1.5*S,0.5+4*S+0.28,"M + v (4,3)",ha="center",fontsize=15,color=PRIMARY,fontweight="bold")
    save(f,out("broadcast-stamp-states",state))
for s in ["vector","stamp","result"]: broadcast(s)

# ===== §4 precision-loss-states : dense-small / sparse-large =====
def precision(state):
    f,ax=fig(12,5.4); ax.set_aspect("auto"); ax.set_xlim(0.3,10.1); ax.set_ylim(0,5)  # 콘텐츠(중심 5.2) 대칭
    if state=="dense-small":
        a,b="1.0000001","0.0000001"; res="1.0000002"; note="similar size  ->  small value survives"
        col=PRIMARY
    else:
        a,b="100000000.0","0.0000001"; res="100000000.0"; note="tiny value next to a huge one  ->  lost to rounding"
        col=ORANGE
    ax.add_patch(Rectangle((0.8,2.6),4.0,1.2,fc="#fff",ec=INK,lw=2.4))
    ax.text(2.8,3.2,a,ha="center",fontsize=22,color=INK,fontweight="bold")
    ax.text(5.4,3.2,"+",ha="center",fontsize=26,color=INK,fontweight="bold")
    ax.add_patch(Rectangle((6.0,2.6),3.6,1.2,fc=(ORANGE_FILL if state=="sparse-large" else PRIMARY_FILL),
        ec=(ORANGE if state=="sparse-large" else PRIMARY),lw=2.4))
    ax.text(7.8,3.2,b,ha="center",fontsize=22,color=col,fontweight="bold")
    ax.annotate("",xy=(5.2,1.7),xytext=(5.2,2.4),arrowprops=dict(arrowstyle="-|>",color=INK,lw=2.4))
    ax.add_patch(Rectangle((3.0,0.3),4.4,1.2,fc="#fff",ec=INK,lw=2.6))
    ax.text(5.2,0.9,"= "+res,ha="center",fontsize=22,color=INK,fontweight="bold")
    ax.text(6,4.4,note,ha="center",fontsize=15,color=col,fontweight="bold")
    save(f,out("precision-loss-states",state))
for s in ["dense-small","sparse-large"]: precision(s)
