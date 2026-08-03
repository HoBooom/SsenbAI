# -*- coding: utf-8 -*-
"""8장 배깅과 랜덤포레스트 시각자료 공용 렌더 헬퍼(커밋 소스).
자산 텍스트는 한국어(전문어 영문 병기) — tools/viz/DESIGN.md §3-1. VIZ_LANG=en 이면 영어 원문.
Paper & Ink 팔레트: white canvas / ink / single blue(+orange accent).
각 viz는 viz_<id>() 함수로 상태별 1280x720 webp 프레임을 생성한다.
사용: 각 src/<viz_id>.py 가 이 모듈을 import 후 해당 함수를 호출한다."""
import os, sys
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyArrowPatch, Circle

sys.path.insert(0, str(Path(__file__).resolve().parents[6] / "tools" / "viz"))
from fonts import L, use_korean_font  # noqa: E402

CANVAS="#ffffff"; INK="#37352f"; PRIMARY="#2a6fdb"; PRIMARY_FILL="#e3ecfb"
ORANGE="#e07b16"; ORANGE_FILL="#f8e8d4"; MUTED="#787774"; FAINT="#D3D1CB"
use_korean_font()                 # 한글 글리프 폰트 등록(미호출 시 두부 □ + 폭 계산 오류)
plt.rcParams["axes.unicode_minus"]=False

_BASE=os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
FRAMES=os.path.join(_BASE,"frames")

def newfig(title):
    f,ax=plt.subplots(figsize=(12.8,7.2),dpi=100)
    f.patch.set_facecolor(CANVAS); ax.set_facecolor(CANVAS)
    ax.set_xlim(0,16); ax.set_ylim(0,9); ax.axis("off")
    ax.text(8,8.55,title,ha="center",va="center",fontsize=21,fontweight="bold",color=INK)
    return f,ax

def sub(ax,txt,x=8,y=7.95,color=MUTED,fs=13):
    ax.text(x,y,txt,ha="center",va="center",fontsize=fs,color=color)

def save(f,viz_id,state):
    d=os.path.join(FRAMES,viz_id); os.makedirs(d,exist_ok=True)
    p=os.path.join(d,state+".webp")
    f.savefig(p,format="webp",facecolor=CANVAS,dpi=100)
    plt.close(f); print("saved",viz_id+"/"+state+".webp")

def cell(ax,x,y,w,h,text="",face="#ffffff",edge=INK,tcol=INK,fs=15,lw=2.0,bold=True,ha="center"):
    ax.add_patch(Rectangle((x,y),w,h,facecolor=face,edgecolor=edge,linewidth=lw,zorder=2))
    if text!="":
        ax.text(x+w/2,y+h/2,text,ha="center",va="center",fontsize=fs,color=tcol,
                fontweight="bold" if bold else "normal",zorder=3)

def arrow(ax,x1,y1,x2,y2,color=INK,lw=2.0):
    ax.add_patch(FancyArrowPatch((x1,y1),(x2,y2),arrowstyle="-|>",mutation_scale=16,
                 lw=lw,color=color,zorder=4))

def bars(ax,x0,y0,w,h,cats,vals,colors=None,vmax=None,fmt="{:.2f}",ylabel="",fs=13):
    n=len(vals); vmax=vmax or (max(vals) if max(vals)>0 else 1); bw=w/n*0.62; gap=w/n
    ax.plot([x0,x0],[y0,y0+h],color=INK,lw=1.6); ax.plot([x0,x0+w],[y0,y0],color=INK,lw=1.6)
    for i,(c,v) in enumerate(zip(cats,vals)):
        col=colors[i] if colors else PRIMARY
        bh=(v/vmax)*h if vmax else 0
        cx=x0+gap*i+gap*0.5
        ax.add_patch(Rectangle((cx-bw/2,y0),bw,bh,facecolor=col,edgecolor=INK,lw=1.4,zorder=2))
        ax.text(cx,y0+bh+0.18,fmt.format(v),ha="center",va="bottom",fontsize=fs-1,color=INK,fontweight="bold")
        ax.text(cx,y0-0.28,c,ha="center",va="top",fontsize=fs-1,color=INK)
    if ylabel: ax.text(x0-0.25,y0+h/2,ylabel,ha="right",va="center",fontsize=fs,color=MUTED,rotation=90)

def line(ax,x0,y0,w,h,xs,series,xlabel="",ylabel="",xmax=None,ymax=None,fs=13,marks=True):
    xmax=xmax or max(xs); ymax=ymax or max(max(s[1]) for s in series)
    ax.plot([x0,x0],[y0,y0+h],color=INK,lw=1.6); ax.plot([x0,x0+w],[y0,y0],color=INK,lw=1.6)
    def px(x): return x0+(x/xmax)*w
    def py(v): return y0+(v/ymax)*h
    for label,ys,color,lw in series:
        ax.plot([px(x) for x in xs],[py(v) for v in ys],color=color,lw=lw,zorder=3,
                marker="o" if marks else None,ms=4)
        ax.text(px(xs[-1])+0.12,py(ys[-1]),label,ha="left",va="center",fontsize=fs-1,color=color,fontweight="bold")
    if xlabel: ax.text(x0+w/2,y0-0.45,xlabel,ha="center",va="top",fontsize=fs,color=MUTED)
    if ylabel: ax.text(x0-0.3,y0+h/2,ylabel,ha="right",va="center",fontsize=fs,color=MUTED,rotation=90)

def heat(ax,x0,y0,w,h,M,rowlab=None,collab=None,accent=None,fs=12,title=None):
    M=np.array(M,dtype=float); nr,nc=M.shape; cw=w/nc; ch=h/nr
    mx=M.max() if M.max()>0 else 1
    accent=accent or set()
    for i in range(nr):
        for j in range(nc):
            t=M[i,j]/mx
            col=(1-0.75*t)  # blue scale
            face=(col,col*0.55+0.45,1.0) if (i,j) not in accent else ORANGE_FILL
            edge=ORANGE if (i,j) in accent else INK
            ax.add_patch(Rectangle((x0+j*cw,y0+(nr-1-i)*ch),cw,ch,facecolor=face,
                         edgecolor=edge,lw=1.4 if (i,j) not in accent else 2.4,zorder=2))
    if collab:
        for j,c in enumerate(collab): ax.text(x0+j*cw+cw/2,y0+h+0.2,c,ha="center",va="bottom",fontsize=fs,color=INK)
    if rowlab:
        for i,r in enumerate(rowlab): ax.text(x0-0.2,y0+(nr-1-i)*ch+ch/2,r,ha="right",va="center",fontsize=fs,color=INK)
    if title: ax.text(x0+w/2,y0+h+0.55,title,ha="center",va="bottom",fontsize=fs+1,color=INK,fontweight="bold")

def legendline(ax,x,y,items,fs=12):
    for i,(lab,col) in enumerate(items):
        ax.add_patch(Rectangle((x,y-i*0.5),0.35,0.28,facecolor=col,edgecolor=INK,lw=1.2))
        ax.text(x+0.5,y-i*0.5+0.14,lab,ha="left",va="center",fontsize=fs,color=INK)

# ============================================================= 8.1
def viz_ml_08_01_lottery_to_sample():
    data={"tree A (seed 7)":([5,3,4,5,3,4],[0,1,2]),
          "tree B (seed 3)":([4,0,1,1,1,4],[2,3,5])}
    for sid,(name,(samp,oob)) in zip(("s1","s2"),data.items()):
        f,ax=newfig(L("bootstrap: 복원 추출로 다시 뽑기", "Bootstrap: resample with replacement"))
        sub(ax,name)
        # original row cards
        ax.text(2.4,6.9,L("원본 행", "original rows"),ha="center",fontsize=13,color=MUTED)
        for k in range(6):
            face=ORANGE_FILL if k in oob else "#ffffff"
            cell(ax,0.6+k*0.95,6.0,0.85,0.75,str(k),face=face,edge=ORANGE if k in oob else INK)
        # arrow
        arrow(ax,3.2,5.7,3.2,4.8,color=PRIMARY,lw=2.4)
        ax.text(3.6,5.25,L("n=6 뽑기", "draw n=6"),ha="left",fontsize=12,color=PRIMARY)
        # sampled cells
        ax.text(2.4,4.55,L("bootstrap 표본", "bootstrap sample"),ha="center",fontsize=13,color=MUTED)
        for k,v in enumerate(samp):
            cell(ax,0.6+k*0.95,3.65,0.85,0.75,str(v),face=PRIMARY_FILL,edge=PRIMARY)
        # counts bar
        counts=[samp.count(k) for k in range(6)]
        bars(ax,9.4,3.7,5.6,3.0,[str(k) for k in range(6)],counts,
             colors=[ORANGE if c==0 else PRIMARY for c in counts],vmax=3,fmt="{:.0f}",ylabel=L("횟수", "count"))
        ax.text(12.2,7.05,L("각 행이 뽑힌 횟수", "times each row was drawn"),ha="center",fontsize=12,color=MUTED)
        # OOB
        ax.text(1.0,2.6,"OOB (count=0): "+", ".join(map(str,oob)),ha="left",fontsize=14,color=ORANGE,fontweight="bold")
        ax.text(1.0,2.05,L("남은 고유 행: 6개 중 %d개", "unique rows kept: %d of 6")%len(set(samp)),ha="left",fontsize=13,color=INK)
        save(f,"ml-08-01-lottery-to-sample",sid)

def viz_ml_08_01_three_bootstraps_trees():
    trees={"s1":("tree 1 (seed 1)",[2,3,4,5,0,0],[1],"x2 < t"),
           "s2":("tree 2 (seed 2)",[5,1,0,1,2,4],[3],"x0 < t"),
           "s3":("tree 3 (seed 3)",[4,0,1,1,1,4],[2,3,5],"x1 < t")}
    for sid,(name,samp,oob,split) in trees.items():
        f,ax=newfig(L("같은 출처, 다른 트리 구조", "Same origin, different tree structure"))
        sub(ax,name)
        counts=[samp.count(k) for k in range(6)]
        heat(ax,2.0,4.3,6.0,1.4,[counts],collab=[str(k) for k in range(6)],
             title=L("이 bootstrap에서의 행 빈도", "row frequency in this bootstrap"))
        ax.text(1.7,5.0,L("행", "rows"),ha="right",fontsize=12,color=INK)
        # first split box
        cell(ax,10.5,4.4,3.6,1.4,L("루트 분기:\n", "root split:\n")+split,face=PRIMARY_FILL,edge=PRIMARY,fs=15)
        ax.text(1.0,3.0,L("OOB 행: ", "OOB rows: ")+", ".join(map(str,oob)),ha="left",fontsize=14,color=ORANGE,fontweight="bold")
        ax.text(1.0,2.4,L("경계 근처 행이 중복되면 첫 분기가 옮겨갑니다", "repeated border rows shift the first split"),ha="left",fontsize=12,color=MUTED)
        save(f,"ml-08-01-three-bootstraps-trees",sid)

def viz_ml_08_01_row_tree_grid():
    # 6 rows x 5 trees in-bag(1)/OOB(0)
    G=[[1,0,1,0,1],
       [0,1,1,1,0],
       [1,1,0,1,1],
       [0,0,1,0,0],
       [1,0,1,1,1],
       [1,1,0,0,1]]
    sel={"s1":3,"s2":1,"s3":0}
    for sid,row in sel.items():
        f,ax=newfig(L("OOB는 그 행으로 학습하지 않은 트리만 씁니다", "OOB uses only trees that did not train the row"))
        sub(ax,L("선택한 행 r%d", "selected row r%d")%row)
        nr,nc=6,5; x0,y0,w,h=4.0,1.6,7.0,5.4; cw=w/nc; ch=h/nr
        for i in range(nr):
            for j in range(nc):
                inbag=G[i][j]
                face=FAINT if inbag else ORANGE_FILL
                lab="in" if inbag else "OOB"
                edge=INK
                lw=1.6
                if i==row:
                    edge=ORANGE if not inbag else PRIMARY; lw=2.6
                cell(ax,x0+j*cw,y0+(nr-1-i)*ch,cw*0.92,ch*0.9,lab,face=face,edge=edge,lw=lw,
                     fs=11,tcol=INK)
            ax.text(x0-0.2,y0+(nr-1-i)*ch+ch/2,"r%d"%i,ha="right",va="center",fontsize=12,color=INK)
        for j in range(nc): ax.text(x0+j*cw+cw*0.46,y0+h+0.2,"t%d"%j,ha="center",fontsize=12,color=INK)
        oobt=[j for j in range(nc) if G[row][j]==0]
        ax.text(8.0,1.0,L("행 r%d의 OOB 투표 트리: %s  (표 %d개)",
                          "row r%d OOB voters: trees %s  (votes=%d)")%(row,", ".join("t%d"%j for j in oobt),len(oobt)),
                ha="center",fontsize=13,color=ORANGE,fontweight="bold")
        save(f,"ml-08-01-row-tree-grid",sid)

def viz_ml_08_01_unique_oob_ratio():
    for sid,n in (("s1",10),("s2",100),("s3",1000)):
        rng=np.random.default_rng(0)
        oobr=[]
        for _ in range(400):
            s=rng.integers(0,n,size=n); oobr.append(1-len(np.unique(s))/n)
        oobr=np.array(oobr)
        f,ax=newfig(L("OOB 비율: 기댓값과 퍼짐", "OOB fraction: expectation vs spread"))
        sub(ax,L("n = %d   (bootstrap 400회 반복)", "n = %d   (400 repeated bootstraps)")%n)
        # histogram bins around 0.2..0.5
        bins=np.linspace(0.15,0.55,21); cnt,_=np.histogram(oobr,bins=bins)
        x0,y0,w,h=2.2,2.0,11.5,4.2; bw=w/len(cnt)
        mx=cnt.max()
        ax.plot([x0,x0+w],[y0,y0],color=INK,lw=1.6)
        for i,c in enumerate(cnt):
            ax.add_patch(Rectangle((x0+i*bw,y0),bw*0.94,(c/mx)*h,facecolor=PRIMARY_FILL,edgecolor=PRIMARY,lw=1.0))
        # expected line at 0.368
        ex=x0+((0.368-0.15)/0.4)*w
        ax.plot([ex,ex],[y0,y0+h+0.2],color=ORANGE,lw=2.4,ls="--")
        ax.text(ex,y0+h+0.35,r"$e^{-1}\approx0.368$",ha="center",fontsize=13,color=ORANGE,fontweight="bold")
        ax.text(x0,y0-0.35,"0.15",ha="center",fontsize=11,color=MUTED)
        ax.text(x0+w,y0-0.35,"0.55",ha="center",fontsize=11,color=MUTED)
        ax.text(8.0,1.15,L("평균=%.3f   범위=[%.3f, %.3f]", "mean=%.3f   range=[%.3f, %.3f]")%(oobr.mean(),oobr.min(),oobr.max()),
                ha="center",fontsize=13,color=INK,fontweight="bold")
        save(f,"ml-08-01-unique-oob-ratio",sid)

def viz_ml_08_01_group_boundary():
    # 4 patients (groups) each 2 rows
    groups=[("P0",[0,1]),("P1",[2,3]),("P2",[4,5]),("P3",[6,7])]
    def frame_wrong():
        f,ax=newfig(L("행 단위 bootstrap은 그룹을 분할 너머로 누수시킵니다", "Row bootstrap leaks a group across the split"))
        sub(ax,L("잘못: 같은 환자의 행이 train과 eval 양쪽에 들어갑니다",
                 "WRONG: same patient rows land in both train and eval"),color=ORANGE)
        assign={0:"tr",1:"ev",2:"tr",3:"tr",4:"ev",5:"tr",6:"tr",7:"ev"}
        for gi,(pn,rows) in enumerate(groups):
            ax.text(2.0,6.5-gi*1.3,pn,ha="right",fontsize=13,color=INK,fontweight="bold")
            for k,r in enumerate(rows):
                tag=assign[r]; face=PRIMARY_FILL if tag=="tr" else ORANGE_FILL
                edge=PRIMARY if tag=="tr" else ORANGE
                cell(ax,2.4+k*2.0,6.1-gi*1.3,1.7,0.85,"r%d:%s"%(r,tag),face=face,edge=edge,fs=12)
        ax.text(8.0,1.0,L("P0과 P2가 train과 eval 양쪽에 등장 -> 누수",
                          "P0 and P2 appear in BOTH train and eval -> leaked"),ha="center",fontsize=13,color=ORANGE,fontweight="bold")
        return f
    def frame_right():
        f,ax=newfig(L("먼저 group 분할, 그다음 train 안에서 bootstrap", "Group split first, then bootstrap inside train"))
        sub(ax,L("올바름: 환자 전체가 한쪽으로, bootstrap은 train 안에서만",
                 "RIGHT: whole patient goes to one side; bootstrap only in train"),color=PRIMARY)
        assign={"P0":"train","P1":"train","P2":"eval","P3":"eval"}
        for gi,(pn,rows) in enumerate(groups):
            side=assign[pn]; face=PRIMARY_FILL if side=="train" else FAINT
            edge=PRIMARY if side=="train" else MUTED
            ax.text(2.0,6.5-gi*1.3,pn,ha="right",fontsize=13,color=INK,fontweight="bold")
            for k,r in enumerate(rows):
                cell(ax,2.4+k*2.0,6.1-gi*1.3,1.7,0.85,"r%d:%s"%(r,side),face=face,edge=edge,fs=11)
        ax.text(8.0,1.0,L("eval 환자는 어떤 트리의 학습 집합에도 들어가지 않습니다",
                          "eval patients enter no tree's training set"),ha="center",fontsize=13,color=PRIMARY,fontweight="bold")
        return f
    save(frame_wrong(),"ml-08-01-group-boundary","s1")
    save(frame_right(),"ml-08-01-group-boundary","s2")

# ============================================================= 8.2
def viz_ml_08_02_wobbling_boundary():
    xs=np.linspace(1,15,200)
    rng=np.random.default_rng(1)
    base=4.5+1.4*np.sin(xs/2.2)
    curves=[base+rng.normal(0,0.6,size=xs.size).cumsum()*0.05 for _ in range(5)]
    def frame_single():
        f,ax=newfig(L("단일 트리: 분산이 큰 경계", "Single trees: high-variance boundaries"))
        sub(ax,L("bootstrap 트리 다섯 -> 서로 다른 경계 다섯", "five bootstrap trees -> five different boundaries"))
        for c in curves: ax.plot(xs,c,color=PRIMARY,lw=1.3,alpha=0.6)
        ax.text(8,1.2,L("트리마다 경계 근처에서 다르게 흔들립니다", "each tree wiggles differently near the border"),ha="center",fontsize=13,color=MUTED)
        return f
    def frame_avg():
        f,ax=newfig(L("평균: 매끄럽고 안정적인 경계", "Averaged: a smooth stable boundary"))
        sub(ax,L("다섯 경계의 평균", "mean of the five boundaries"))
        for c in curves: ax.plot(xs,c,color=FAINT,lw=1.0,alpha=0.7)
        ax.plot(xs,np.mean(curves,axis=0),color=ORANGE,lw=3.2)
        ax.text(8,1.2,L("평균은 어떤 단일 트리보다 매끄럽습니다", "the average is smoother than any single tree"),ha="center",fontsize=13,color=ORANGE,fontweight="bold")
        return f
    save(frame_single(),"ml-08-02-wobbling-boundary","s1")
    save(frame_avg(),"ml-08-02-wobbling-boundary","s2")

def viz_ml_08_02_variance_surface():
    T=list(range(1,26))
    def var(t,rho): return (1.0/t)*(1.0+(t-1)*rho)
    rhos=[("s1",0.0),("s2",0.25),("s3",0.75)]
    for sid,rho in rhos:
        f,ax=newfig(L(r"평균의 분산과 트리 수 $T$", r"Averaged variance vs number of trees $T$"))
        sub(ax,L(r"$\mathrm{Var}=\sigma^2\,[1+(T-1)\rho]/T$   ($\rho=%.2f$)",
                 r"$\mathrm{Var}=\sigma^2\,[1+(T-1)\rho]/T$   with  $\rho=%.2f$")%rho)
        series=[]
        for lab,r,col in ((r"$\rho=0$",0.0,FAINT),(r"$\rho=0.25$",0.25,FAINT),(r"$\rho=0.75$",0.75,FAINT)):
            series.append((lab,[var(t,r) for t in T],col,1.4))
        # highlight selected
        series.append((r"$\rho=%.2f$"%rho,[var(t,rho) for t in T],ORANGE,3.2))
        line(ax,2.2,1.8,10.5,5.0,T,series,xlabel=L(r"$T$ (트리 수)", r"$T$ (trees)"),ylabel=r"Var",xmax=25,ymax=1.05,marks=False)
        floor=rho
        if floor>0:
            ax.plot([2.2,12.7],[1.8+floor*5.0,1.8+floor*5.0],color=ORANGE,ls=":",lw=1.6)
            ax.text(3.0,1.8+floor*5.0-0.32,L("하한 $\\approx%.2f$", "floor $\\approx%.2f$")%floor,ha="left",va="top",fontsize=12,color=ORANGE,fontweight="bold")
        save(f,"ml-08-02-variance-surface",sid)

def viz_ml_08_02_voting_board():
    P=np.array([[0.1,0.7,0.8],[0.2,0.6,0.9],[0.3,0.8,0.7],[0.4,0.5,0.6]])
    mean=P.mean(axis=0)
    def board(ax):
        ax.text(3.0,6.9,L("트리별 확률 (클래스 1의 P)", "tree probabilities (P of class 1)"),ha="center",fontsize=13,color=MUTED)
        for t in range(4):
            ax.text(1.1,6.1-t*0.9,"t%d"%t,ha="right",fontsize=12,color=INK)
            for c in range(3):
                v=P[t,c]; face=PRIMARY_FILL if v>=0.5 else "#ffffff"
                cell(ax,1.4+c*1.5,5.75-t*0.9,1.35,0.72,"%.1f"%v,face=face,edge=INK,fs=13)
        for c in range(3): ax.text(1.4+c*1.5+0.67,6.6,L("사례 %d", "case %d")%c,ha="center",fontsize=12,color=INK)
    def frame_vote():
        f,ax=newfig(L("다수결은 클래스를 셉니다", "Majority vote counts classes"))
        sub(ax,L("P>=0.5이면 각 트리가 1에 투표", "each tree votes 1 if P>=0.5"))
        board(ax)
        votes=[int((P[:,c]>=0.5).sum()) for c in range(3)]
        for c in range(3):
            ax.text(9.4+c*1.9,6.0,L("사례 %d", "case %d")%c,ha="center",fontsize=12,color=INK)
            ax.text(9.4+c*1.9,5.4,L("1에 투표: %d/4", "votes 1: %d/4")%votes[c],ha="center",fontsize=13,color=PRIMARY,fontweight="bold")
            ax.text(9.4+c*1.9,4.9,L("-> 클래스 %d", "-> class %d")%(1 if votes[c]>=2 else 0),ha="center",fontsize=13,color=INK)
        ax.text(8,1.2,L("투표는 트리가 얼마나 확신했는지를 가립니다", "vote hides how confident the trees were"),ha="center",fontsize=13,color=MUTED)
        return f
    def frame_avg():
        f,ax=newfig(L("확률 평균은 확신을 보존합니다", "Probability average keeps confidence"))
        sub(ax,L("트리 확률의 평균", "mean of tree probabilities"))
        board(ax)
        bars(ax,9.6,2.4,5.2,3.6,[L("사례 %d", "case %d")%c for c in range(3)],list(mean),
             colors=[PRIMARY if m>=0.5 else MUTED for m in mean],vmax=1.0,fmt="{:.2f}",ylabel=L("평균 P", "mean P"))
        ax.text(12.2,6.2,L("평균 = [%.2f, %.2f, %.2f]", "mean = [%.2f, %.2f, %.2f]")%tuple(mean),ha="center",fontsize=12,color=INK)
        return f
    save(frame_vote(),"ml-08-02-voting-board","s1")
    save(frame_avg(),"ml-08-02-voting-board","s2")

def viz_ml_08_02_independent_common_error():
    trees=["t0","t1","t2","t3","t4"]
    def frame(sid,errs,title,note,col):
        f,ax=newfig(title); sub(ax,note,color=col)
        # +/- bars around zero
        y0=4.6; x0=2.0; gap=2.1
        ax.plot([x0-0.5,x0+gap*5],[y0,y0],color=INK,lw=1.4)
        for i,(t,e) in enumerate(zip(trees,errs)):
            cx=x0+gap*i+0.6
            ax.add_patch(Rectangle((cx-0.5,y0),1.0,e*2.2,facecolor=PRIMARY_FILL if e>0 else ORANGE_FILL,
                         edgecolor=PRIMARY if e>0 else ORANGE,lw=1.6))
            ax.text(cx,y0-0.35,t,ha="center",fontsize=12,color=INK)
        mean=np.mean(errs)
        ax.add_patch(Rectangle((13.0,y0),1.1,mean*2.2,facecolor=ORANGE,edgecolor=INK,lw=1.8))
        ax.text(13.55,y0-0.35,L("평균", "mean"),ha="center",fontsize=12,color=INK)
        ax.text(8,1.3,L("평균 오차 = %+.2f", "mean error = %+.2f")%mean,ha="center",fontsize=14,color=col,fontweight="bold")
        save(f,"ml-08-02-independent-common-error",sid)
    frame("s1",[0.6,-0.5,0.4,-0.6,0.5],
          L("독립 오류는 상쇄됩니다", "Independent errors cancel"),
          L("오류가 서로 다른 방향 -> 평균이 줄어듭니다", "errors point different ways -> average shrinks"),PRIMARY)
    frame("s2",[0.5,0.6,0.55,0.5,0.6],
          L("공통 오류는 평균에도 살아남습니다", "Common errors survive averaging"),
          L("모든 트리가 같은 방향으로 틀림 -> 평균이 그대로", "all trees err the same way -> average stays"),ORANGE)

def viz_ml_08_02_plateau_cost():
    T=[10,25,50,100,150,200,300,400]
    oob=[0.79,0.83,0.855,0.868,0.872,0.874,0.875,0.8755]
    nodes=[0.05,0.13,0.26,0.52,0.78,1.0,1.5,2.0]  # scaled proxy
    def frame(sid,budget,note):
        f,ax=newfig(L("트리를 늘리는 데는 값이 따릅니다", "More trees are not free"))
        sub(ax,note)
        line(ax,2.2,1.9,10.5,5.0,T,
             [("OOB",[ (o-0.78)/0.10 for o in oob],PRIMARY,3.0),
              (L("node/지연", "nodes/latency"),[n/2.0 for n in nodes],ORANGE,2.6)],
             xlabel=L("트리 수", "trees"),ylabel=L("스케일 값", "scaled"),xmax=400,ymax=1.05,marks=True)
        bx=2.2+(budget/400.0)*10.5
        ax.plot([bx,bx],[1.9,6.9],color=MUTED,ls="--",lw=2.0)
        ax.text(bx,7.0,L("예산", "budget"),ha="center",fontsize=12,color=MUTED)
        ax.text(8,0.72,L("OOB는 평평해지는데 비용은 계속 오릅니다", "OOB plateaus while cost keeps rising"),ha="center",fontsize=13,color=MUTED)
        save(f,"ml-08-02-plateau-cost",sid)
    frame("s1",150,L("예산선: 트리 150개", "budget line at 150 trees"))
    frame("s2",300,L("예산선: 트리 300개", "budget line at 300 trees"))

# ============================================================= 8.3
def viz_ml_08_03_double_lottery():
    def frame(sid,tree,node):
        f,ax=newfig(L("랜덤포레스트는 두 축을 흔듭니다: 행과 열", "Random Forest shakes two axes: rows and columns"))
        sub(ax,"tree %d, node %s"%(tree,node))
        # left: row lottery
        ax.text(3.2,6.9,L("행 bootstrap (트리당 한 번)", "row bootstrap (once per tree)"),ha="center",fontsize=13,color=PRIMARY)
        rng=np.random.default_rng(tree)
        samp=rng.integers(0,8,size=8)
        counts=[list(samp).count(k) for k in range(8)]
        heat(ax,1.2,4.4,4.6,1.2,[counts],collab=[str(k) for k in range(8)])
        # right: node feature candidates
        ax.text(11.5,6.9,L("특징 후보 (분기 노드마다)", "feature candidates (per split node)"),ha="center",fontsize=13,color=ORANGE)
        feats=["f0","f1","f2","f3","f4","f5"]
        rng2=np.random.default_rng(tree*10+ (0 if node=="root" else 1))
        cand=sorted(rng2.choice(6,size=3,replace=False))
        for k in range(6):
            face=ORANGE_FILL if k in cand else "#ffffff"
            cell(ax,8.4+k*1.05,4.5,0.95,0.9,feats[k],face=face,edge=ORANGE if k in cand else FAINT)
        ax.text(11.5,4.1,L("이 노드의 후보: ", "candidates at this node: ")+", ".join(feats[k] for k in cand),ha="center",fontsize=12,color=ORANGE)
        ax.text(8,1.3,L("bootstrap: 트리당 한 번   |   특징 추첨: 분기마다 반복",
                        "bootstrap: once per tree   |   feature draw: repeated at every split"),ha="center",fontsize=13,color=MUTED)
        save(f,"ml-08-03-double-lottery",sid)
    frame("s1",1,"root")
    frame("s2",2,"child")

def viz_ml_08_03_monopoly_vs_spread():
    feats=["f0","f1","f2","f3","f4","f5"]
    def frame(sid,vals,title,note,col):
        f,ax=newfig(title); sub(ax,note,color=col)
        bars(ax,2.4,2.2,11.2,4.4,feats,vals,colors=[col]*6,vmax=max(vals),fmt="{:.0f}",ylabel=L("이 특징을 루트로 쓴 트리 수", "trees rooting here"))
        save(f,"ml-08-03-monopoly-vs-spread",sid)
    frame("s1",[1,0,11,0,0,0],L("max_features = None (제한 없음)", "max_features = None (no limit)"),
          L("강한 특징 하나가 거의 모든 트리의 루트를 차지합니다", "one strong feature roots almost every tree"),ORANGE)
    frame("s2",[2,1,4,3,1,1],L("max_features = 1 (제한)", "max_features = 1 (limited)"),
          L("후보를 제한하면 루트가 흩어집니다", "limiting candidates spreads the roots"),PRIMARY)

def viz_ml_08_03_maxfeatures_acc_corr():
    k=[1,2,3,4,6,8]
    acc=[0.83,0.86,0.872,0.875,0.878,0.892]
    corr=[0.31,0.40,0.47,0.55,0.66,0.744]
    f,ax=newfig(L("후보 수: 정확도와 트리 상관", "Candidate count: accuracy vs tree correlation"))
    sub(ax,L("후보가 많을수록 -> 단일 트리는 강해지지만 상관도 높아집니다",
             "more candidates -> stronger single trees but higher correlation"))
    line(ax,2.2,1.9,10.6,5.0,k,
         [(L("held-out 정확도", "held-out acc"),[(a-0.80)/0.12 for a in acc],PRIMARY,3.0),
          (L("트리 상관", "tree corr"),corr,ORANGE,3.0)],
         xlabel=L("후보 특징 수", "candidate features"),ylabel=L("스케일 값", "scaled"),xmax=8,ymax=1.0)
    ax.text(8,0.72,L("최고 정확도와 최저 상관이 같은 지점일 필요는 없습니다",
                     "best accuracy and lowest correlation need not coincide"),ha="center",fontsize=13,color=MUTED)
    save(f,"ml-08-03-maxfeatures-acc-corr","s1")

def viz_ml_08_03_signal_miss_prob():
    from math import comb
    def missprob(total,signal,k):
        if k>total: return 0.0
        return comb(total-signal,k)/comb(total,k) if k<=total-signal else 0.0
    def frame(sid,signal,note):
        f,ax=newfig(L("추첨에서 신호 특징을 놓칠 확률", "Probability of missing a signal feature in the draw"))
        sub(ax,note)
        totals=[10,20,40,80]; ks=[1,2,4,8]
        M=[[missprob(t,signal,k) for k in ks] for t in totals]
        heat(ax,3.2,2.2,9.4,4.2,M,rowlab=["p=%d"%t for t in totals],
             collab=["k=%d"%k for k in ks],title=L("놓칠 확률 (진할수록 높음)", "miss prob (darker = higher)"))
        ax.text(8,1.15,L("신호가 희소할수록 -> 같은 k에서 놓칠 확률이 높습니다",
                         "sparser signal -> higher miss prob at the same k"),ha="center",fontsize=13,color=MUTED)
        save(f,"ml-08-03-signal-miss-prob",sid)
    frame("s1",2,L("신호 특징 = 2 (희소)", "signal features = 2 (sparse)"))
    frame("s2",6,L("신호 특징 = 6 (조밀)", "signal features = 6 (dense)"))

def viz_ml_08_03_correlated_substitute():
    def frame(sid,drop,title):
        f,ax=newfig(L("상관된 두 특징은 서로를 대신합니다", "Correlated pair substitutes for each other")); sub(ax,title)
        vals={"shuffle A":0.02,"shuffle B":0.03,"shuffle A+B":0.19}
        cats=list(vals.keys()); v=[vals[c] for c in cats]
        cols=[ORANGE if c==drop else FAINT for c in cats]
        disp=[L("A 섞기", "shuffle A"),L("B 섞기", "shuffle B"),L("A+B 섞기", "shuffle A+B")]
        bars(ax,3.0,2.2,10.0,4.2,disp,v,colors=cols,vmax=0.22,fmt="{:.2f}",ylabel=L("정확도 하락", "acc drop"))
        ax.text(8,1.15,L("하나씩 보면 하락이 작지만, 둘을 같이 섞으면 신호가 드러납니다",
                         "single drops look small; the paired drop reveals the signal"),ha="center",fontsize=13,color=MUTED)
        save(f,"ml-08-03-correlated-substitute",sid)
    frame("s1","shuffle A",L("A만", "A alone"))
    frame("s2","shuffle B",L("B만", "B alone"))
    frame("s3","shuffle A+B",L("A와 B 함께", "A and B together"))

# ============================================================= 8.4
def viz_ml_08_04_oob_vote_assembler():
    G=[[1,0,1,0,1,1,0,1,0,1,1,0],
       [0,1,1,1,0,0,1,0,1,1,0,1],
       [1,1,0,1,1,1,0,1,0,0,1,0],
       [0,0,1,0,0,1,1,0,1,1,0,1]]
    prob=[0.72,0.31,0.58,0.44]
    sel={"s1":0,"s2":1,"s3":3}
    for sid,row in sel.items():
        f,ax=newfig(L("OOB 예측 = 그 행의 OOB 트리들에 대한 평균", "OOB prediction = average over a row's own OOB trees"))
        sub(ax,L("선택한 행 r%d", "selected row r%d")%row)
        nr,nc=4,12; x0,y0,w,h=2.2,3.4,11.6,3.4; cw=w/nc; ch=h/nr
        for i in range(nr):
            for j in range(nc):
                inbag=G[i][j]; face=FAINT if inbag else ORANGE_FILL
                edge=INK; lw=1.2
                if i==row and not inbag: edge=ORANGE; lw=2.4
                cell(ax,x0+j*cw,y0+(nr-1-i)*ch,cw*0.9,ch*0.85,"",face=face,edge=edge,lw=lw)
            ax.text(x0-0.15,y0+(nr-1-i)*ch+ch/2,"r%d"%i,ha="right",va="center",fontsize=12,color=INK)
        for j in range(nc): ax.text(x0+j*cw+cw*0.45,y0+h+0.15,"%d"%j,ha="center",fontsize=9,color=MUTED)
        ax.text(x0+w/2,y0+h+0.5,L("트리 12개 (주황 = 그 행에 대해 OOB)", "12 trees (orange = OOB for that row)"),ha="center",fontsize=12,color=MUTED)
        oobt=[j for j in range(nc) if G[row][j]==0]
        ax.text(8,2.3,L("행 r%d: OOB 트리 %d개 -> 평균 확률 %.2f",
                        "row r%d: %d OOB trees -> mean prob %.2f")%(row,len(oobt),prob[row]),
                ha="center",fontsize=14,color=ORANGE,fontweight="bold")
        ax.text(8,1.6,L("OOB 트리가 적을수록 -> 그 행의 추정이 더 흔들립니다", "fewer OOB trees -> noisier row estimate"),ha="center",fontsize=12,color=MUTED)
        save(f,"ml-08-04-oob-vote-assembler",sid)

def viz_ml_08_04_accuracy_hidden_cost():
    # two confusion matrices, same accuracy 0.90, different FN/FP
    def frame(sid,cm,title,cost):
        f,ax=newfig(L("같은 정확도가 서로 다른 오류 비용을 가릴 수 있습니다", "Same accuracy can hide different error cost")); sub(ax,title)
        labels=[["TN","FP"],["FN","TP"]]
        x0,y0=3.2,2.6; cw,ch=2.4,1.6
        for i in range(2):
            for j in range(2):
                key=labels[i][j]; val=cm[key]
                face=ORANGE_FILL if key in ("FN","FP") else PRIMARY_FILL
                cell(ax,x0+j*cw,y0+(1-i)*ch,cw,ch,"%s\n%d"%(key,val),face=face,edge=INK,fs=15)
        ax.text(x0+cw,y0-0.4,L("예측 0        예측 1", "pred 0        pred 1"),ha="center",fontsize=12,color=MUTED)
        ax.text(x0-0.3,y0+ch,L("실제", "actual"),ha="right",va="center",fontsize=12,color=MUTED,rotation=90)
        acc=(cm["TP"]+cm["TN"])/100.0
        ax.text(11.5,5.4,L("정확도 = %.2f", "accuracy = %.2f")%acc,ha="center",fontsize=15,color=INK,fontweight="bold")
        ax.text(11.5,4.5,L("비용 = 10*FN + 1*FP", "cost = 10*FN + 1*FP"),ha="center",fontsize=12,color=MUTED)
        ax.text(11.5,3.8,"= 10*%d + 1*%d = %d"%(cm["FN"],cm["FP"],cost),ha="center",fontsize=14,color=ORANGE,fontweight="bold")
        save(f,"ml-08-04-accuracy-hidden-cost",sid)
    frame("s1",{"TN":85,"FP":5,"FN":5,"TP":5},L("모델 A: FN 5, FP 5", "model A: 5 FN, 5 FP"),10*5+5)
    frame("s2",{"TN":81,"FP":9,"FN":1,"TP":9},L("모델 B: FN 1, FP 9", "model B: 1 FN, 9 FP"),10*1+9)

def viz_ml_08_04_group_time_before_oob():
    def frame_wrong():
        f,ax=newfig(L("OOB는 group·time 누수를 고쳐 주지 않습니다", "OOB does not fix group or time leakage"))
        sub(ax,L("잘못: 무작위 행 bootstrap이 한 개체를 분할 너머로 섞습니다",
                 "WRONG: random row bootstrap mixes an entity across splits"),color=ORANGE)
        for gi,g in enumerate(["E0","E1","E2","E3"]):
            ax.text(1.8,6.4-gi*1.2,g,ha="right",fontsize=13,color=INK,fontweight="bold")
            tags=["train","OOB","eval"] if gi%2==0 else ["eval","train","train"]
            for k,t in enumerate(tags):
                face={"train":PRIMARY_FILL,"OOB":ORANGE_FILL,"eval":FAINT}[t]
                cell(ax,2.2+k*2.3,6.0-gi*1.2,2.05,0.8,t,face=face,edge=INK,fs=12)
        ax.text(8,1.0,L("같은 개체가 train과 eval에 등장 -> OOB가 낙관적이 됩니다",
                        "same entity appears in train and eval -> optimistic OOB"),ha="center",fontsize=13,color=ORANGE,fontweight="bold")
        return f
    def frame_right():
        f,ax=newfig(L("먼저 group·time 분할, OOB는 train 안에서만", "Group / time split first, OOB inside train only"))
        sub(ax,L("올바름: 개체 전체와 시점 기준이 쪽을 정합니다",
                 "RIGHT: whole entity + time cutoff decide the side"),color=PRIMARY)
        sides=["train","train","eval","future"]
        for gi,(g,s) in enumerate(zip(["E0","E1","E2","E3"],sides)):
            face={"train":PRIMARY_FILL,"eval":FAINT,"future":"#ffffff"}[s]
            edge={"train":PRIMARY,"eval":MUTED,"future":ORANGE}[s]
            ax.text(1.8,6.4-gi*1.2,g,ha="right",fontsize=13,color=INK,fontweight="bold")
            cell(ax,2.2,6.0-gi*1.2,4.4,0.8,s,face=face,edge=edge,fs=13)
        ax.text(8,1.0,L("eval 개체와 미래 행은 어떤 bootstrap에도 들어가지 않습니다",
                        "eval entities and future rows enter no bootstrap"),ha="center",fontsize=13,color=PRIMARY,fontweight="bold")
        return f
    save(frame_wrong(),"ml-08-04-group-time-before-oob","s1")
    save(frame_right(),"ml-08-04-group-time-before-oob","s2")

def viz_ml_08_04_oob_plateau_budget():
    T=[40,80,120,200,300,400]
    oob=[0.783,0.817,0.83,0.84,0.842,0.843]
    node=[548,1102,1650,2750,4100,5484]
    def frame(sid,budget,note):
        f,ax=newfig(L("트리 수는 최고점 하나가 아니라 안정성과 예산으로 고릅니다",
                      "Pick trees by stability and budget, not the single peak"))
        sub(ax,note)
        line(ax,2.2,1.9,10.6,5.0,T,
             [(L("OOB 평균", "OOB mean"),[(o-0.78)/0.07 for o in oob],PRIMARY,3.0),
              (L("전체 node 수", "total nodes"),[n/5484 for n in node],ORANGE,2.6)],
             xlabel=L("트리 수", "trees"),ylabel=L("스케일 값", "scaled"),xmax=400,ymax=1.05)
        bx=2.2+(budget/400.0)*10.6
        ax.plot([bx,bx],[1.9,6.9],color=MUTED,ls="--",lw=2.0)
        ax.text(bx,7.0,L("예산", "budget"),ha="center",fontsize=12,color=MUTED)
        save(f,"ml-08-04-oob-plateau-budget",sid)
    frame("s1",120,L("예산은 트리 120개까지 허용", "budget allows up to 120 trees"))
    frame("s2",300,L("예산은 트리 300개까지 허용", "budget allows up to 300 trees"))

def viz_ml_08_04_depth_leaf_nodes():
    # 실측값 — 10.4 셀과 같은 fixture(make_classification n=240·8열·random_state=9)에
    # RandomForestClassifier(n_estimators=80, random_state=2)를 깊이만 바꿔 학습한 결과다.
    # hist = 트리 0번의 잎별 표본 수(내림차순), nodes = 포레스트 80그루의 총 node 수.
    cfgs={"s1":("depth 2",[62,50,32,5],556),
          "s2":("depth 4",[40,28,19,18,18,9,6,4,2,2,2,1],1856),
          "s3":("depth 6",[32,19,15,12,9,9,8,7,4,4,3,3,3,3,3,2,2,2,2,2,1,1,1,1,1],3666)}
    for sid,(name,hist,nodes) in cfgs.items():
        f,ax=newfig(L("깊이는 정확도와 잎 안정성·비용을 맞바꿉니다", "Depth trades accuracy for leaf stability and cost"))
        sub(ax,name+L("  (트리 0번의 잎 표본 크기; 포레스트 80그루 전체 node = %d)",
                      "  (leaf sample sizes of tree 0; total nodes over 80 trees = %d)")%nodes)
        cats=["L%d"%i for i in range(len(hist))]
        bars(ax,2.4,2.4,9.2,4.0,cats,hist,colors=[PRIMARY if v>=6 else ORANGE for v in hist],
             vmax=max(hist),fmt="{:.0f}",ylabel=L("잎당 표본 수", "samples/leaf"),
             fs=13 if len(hist)<=12 else 9)
        ax.text(13.6,5.6,L("전체\nnode", "total\nnodes"),ha="center",fontsize=12,color=MUTED)
        ax.text(13.6,4.6,"%d"%nodes,ha="center",fontsize=20,color=ORANGE if nodes>2000 else INK,fontweight="bold")
        ax.text(8,1.2,L("깊을수록 -> 작은 잎(주황)이 늘고 node도 늘어납니다", "deeper -> more tiny leaves (orange) and more nodes"),ha="center",fontsize=12,color=MUTED)
        save(f,"ml-08-04-depth-leaf-nodes",sid)

# ============================================================= 8.5
def viz_ml_08_05_error_matrix_stripe():
    rng=np.random.default_rng(3)
    def frame(sid,common,title,note,col):
        M=(rng.random((10,8))<0.15).astype(int)
        if common:
            M[4,:]=1; M[7,:]=1  # vertical stripes = common failures on rows
        f,ax=newfig(title); sub(ax,note,color=col)
        heat(ax,3.0,2.0,9.6,4.6,M,rowlab=["r%d"%i for i in range(10)],
             collab=["t%d"%j for j in range(8)],title=L("오류 격자 (진한 칸 = 오답)", "error grid (dark = wrong)"))
        ax.text(8,1.1,L("세로 줄 = 그 행에서 모두 실패", "vertical stripe = shared failure on a row") if common
                else L("오류가 독립적으로 흩어짐", "errors scattered independently"),
                ha="center",fontsize=13,color=col)
        save(f,"ml-08-05-error-matrix-stripe",sid)
    frame("s1",False,L("다양한 오류 (bootstrap + 특징 추첨)", "Diverse errors (bootstrap + feature draw)"),
          L("트리마다 다른 행에서 틀립니다", "different trees err on different rows"),PRIMARY)
    frame("s2",True,L("공통 실패 줄 (누수 / drift)", "Common failure stripe (leakage / drift)"),
          L("모든 트리가 같은 행에서 실패합니다", "all trees fail the same rows"),ORANGE)

def viz_ml_08_05_mdi_accumulation():
    # small tree nodes: (feature, impurity_drop*samples)
    nodes=[("f0",0.42),("f1",0.10),("f0",0.06),("f2",0.05),("f1",0.03)]
    sel={"s1":"f0","s2":"f1","s3":"f2"}
    for sid,feat in sel.items():
        f,ax=newfig(L("MDI는 분기 노드의 불순도 감소를 합칩니다", "MDI sums impurity drops across split nodes"))
        sub(ax,L("강조 특징 ", "highlight feature ")+feat)
        # draw a small tree schematic (5 nodes)
        pos={0:(8,6.5),1:(5,5.0),2:(11,5.0),3:(3.5,3.5),4:(6.5,3.5)}
        edges=[(0,1),(0,2),(1,3),(1,4)]
        for a,b in edges: ax.plot([pos[a][0],pos[b][0]],[pos[a][1],pos[b][1]],color=FAINT,lw=2)
        for i,(feat_i,drop) in enumerate(nodes):
            x,y=pos[i]; hl=(feat_i==feat)
            cell(ax,x-0.9,y-0.45,1.8,0.9,"%s\n%.2f"%(feat_i,drop),
                 face=ORANGE_FILL if hl else PRIMARY_FILL,edge=ORANGE if hl else PRIMARY,fs=12)
        total=sum(d for fn,d in nodes if fn==feat)
        ax.text(13.4,4.5,"MDI(%s)"%feat,ha="center",fontsize=13,color=MUTED)
        ax.text(13.4,3.8,"= %.2f"%total,ha="center",fontsize=20,color=ORANGE,fontweight="bold")
        ax.text(8,1.4,L("표본이 많은 위쪽 노드가 합을 지배합니다", "top nodes with many samples dominate the sum"),ha="center",fontsize=13,color=MUTED)
        save(f,"ml-08-05-mdi-accumulation",sid)

def viz_ml_08_05_mdi_illusion():
    feats=["signal_1","signal_0","noise_1","noise_0","random_id"]
    mdi=[0.580,0.205,0.073,0.072,0.071]
    perm=[0.359,0.072,-0.001,-0.003,0.006]
    def frame(sid,which,title):
        f,ax=newfig(L("높은 MDI는 train에서만의 착시일 수 있습니다", "High MDI can be a train-only illusion")); sub(ax,title)
        if which=="mdi":
            bars(ax,2.6,2.4,11.0,4.0,feats,mdi,
                 colors=[ORANGE if fn=="random_id" else PRIMARY for fn in feats],
                 vmax=0.6,fmt="{:.3f}",ylabel="MDI (train)")
            ax.text(8,1.2,L("random_id는 실제 신호가 없는데도 MDI 0.071을 받습니다",
                            "random_id gets MDI 0.071 with no real signal"),ha="center",fontsize=13,color=ORANGE)
        else:
            vv=[max(v,0) for v in perm]
            bars(ax,2.6,2.4,11.0,4.0,feats,vv,
                 colors=[ORANGE if fn=="random_id" else PRIMARY for fn in feats],
                 vmax=0.4,fmt="{:.3f}",ylabel=L("permutation 하락 (held-out)", "perm drop (held-out)"))
            ax.text(8,1.2,L("held-out permutation에서 random_id는 ~0.006으로 주저앉습니다",
                            "held-out permutation for random_id collapses to ~0.006"),ha="center",fontsize=13,color=ORANGE)
        save(f,"ml-08-05-mdi-illusion",sid)
    frame("s1","mdi","train MDI (feature_importances_)")
    frame("s2","perm",L("held-out permutation 중요도", "held-out permutation importance"))

def viz_ml_08_05_permutation_lab():
    steps={"s1":("baseline",L("held-out을 그대로 채점", "score held-out as is"),"acc = 0.879"),
           "s2":(L("열 하나 섞기", "shuffle one column"),
                 L("열과 타깃의 연결을 끊음", "break the column-target link"),
                 L("열 값이 섞임", "column values permuted")),
           "s3":(L("다시 예측", "re-predict"),L("같은 모델, 섞인 입력", "same model, shuffled input"),
                 L("정확도 하락", "acc drops")),
           "s4":(L("차이", "delta"),L("중요도 = baseline - 섞은 뒤", "importance = baseline - shuffled"),
                 "drop = 0.359")}
    order=["s1","s2","s3","s4"]
    for si,sid in enumerate(order):
        name,desc,val=steps[sid]
        f,ax=newfig(L("permutation 중요도, 한 번에 한 열씩", "Permutation importance, one column at a time"))
        sub(ax,L("4단계 중 %d: %s", "step %d of 4: %s")%(si+1,name))
        for k,s in enumerate(order):
            active=(k<=si)
            face=PRIMARY_FILL if active else "#ffffff"
            edge=ORANGE if k==si else (PRIMARY if active else FAINT)
            cell(ax,1.4+k*3.6,4.6,3.1,1.4,steps[s][0],face=face,edge=edge,lw=2.6 if k==si else 1.8,fs=14)
            if k<3: arrow(ax,1.4+k*3.6+3.1,5.3,1.4+(k+1)*3.6,5.3,color=INK)
        ax.text(8,3.4,steps[sid][1],ha="center",fontsize=14,color=INK)
        ax.text(8,2.6,steps[sid][2],ha="center",fontsize=15,color=ORANGE,fontweight="bold")
        ax.text(8,1.4,L("행과 주변분포는 그대로. 이 열과 타깃의 연결만 끊습니다",
                        "rows and marginals unchanged; only this column-target link is cut"),ha="center",fontsize=12,color=MUTED)
        save(f,"ml-08-05-permutation-lab",sid)

def viz_ml_08_05_single_group_permutation():
    def frame(sid,which,title):
        f,ax=newfig(L("상관 특징의 단일 permutation과 그룹 permutation",
                      "Single vs grouped permutation of correlated features")); sub(ax,title)
        vals={"A only":0.03,"B only":0.02,"A+B group":0.21}
        cats=list(vals.keys()); v=[vals[c] for c in cats]
        cols=[ORANGE if c==which else FAINT for c in cats]
        disp=[L("A만", "A only"),L("B만", "B only"),L("A+B 묶음", "A+B group")]
        bars(ax,3.0,2.2,10.0,4.2,disp,v,colors=cols,vmax=0.24,fmt="{:.2f}",ylabel=L("정확도 하락", "acc drop"))
        # correlation network hint
        ax.text(8,1.15,L("corr(A,B)=0.95 -> 하나만 섞으면 다른 하나가 대신 메웁니다",
                         "corr(A,B)=0.95 -> each covers for the other when shuffled alone"),ha="center",fontsize=13,color=MUTED)
        save(f,"ml-08-05-single-group-permutation",sid)
    frame("s1","A only",L("A만 섞기", "shuffle A alone"))
    frame("s2","B only",L("B만 섞기", "shuffle B alone"))
    frame("s3","A+B group",L("A와 B를 함께 섞기", "shuffle A and B together"))

# ============================================================= 8.6
def viz_ml_08_06_artifact_lineage():
    stages=["source","validate","split","preprocess","forest","threshold","package","serving","monitor"]
    KO={"source":"원천","validate":"검증","split":"분할","preprocess":"전처리","forest":"forest",
        "threshold":"threshold","package":"패키징","serving":"서빙","monitor":"모니터링"}
    sel={"s1":2,"s2":4,"s3":7}
    for sid,idx in sel.items():
        f,ax=newfig(L("승인 대상은 객체 하나가 아니라 연결된 artifact 계약입니다",
                      "Review target: a linked artifact contract, not one object"))
        sub(ax,L("단계: ", "stage: ")+L(KO[stages[idx]], stages[idx]))
        # two rows of stage boxes
        for k,s in enumerate(stages):
            col=k%5; row=k//5
            x=1.0+col*3.0; y=5.6-row*2.4
            hl=(k==idx)
            cell(ax,x,y,2.6,1.1,L(KO[s], s),face=ORANGE_FILL if hl else PRIMARY_FILL,
                 edge=ORANGE if hl else PRIMARY,lw=2.6 if hl else 1.8,fs=12)
            if k<len(stages)-1 and (k+1)//5==row:
                arrow(ax,x+2.6,y+0.55,x+3.0,y+0.55,color=INK)
        # detail of selected stage
        detail={"split":L("입력: 행  출력: train/val/test  게이트: 개체 중복 = 0",
                          "in: rows  out: train/val/test  gate: entity overlap = 0"),
                "forest":L("입력: X_train  출력: 학습된 forest  게이트: seed + n_jobs 고정",
                           "in: X_train  out: fitted forest  gate: seed + n_jobs fixed"),
                "serving":L("입력: 요청  출력: 확률  게이트: schema + 버전 확인",
                            "in: request  out: probability  gate: schema + version check")}.get(stages[idx],"")
        ax.text(8,1.4,detail,ha="center",fontsize=13,color=INK)
        ax.text(8,0.8,L("한 단계만 바뀌어도 하류 버전이 올라가고 재검사가 필요합니다",
                        "changing any stage bumps downstream versions and re-checks"),ha="center",fontsize=12,color=MUTED)
        save(f,"ml-08-06-artifact-lineage",sid)

def viz_ml_08_06_dataset_cards():
    KEY={"year":"연도","target":"타깃","rows":"행","missing":"결측","allowed":"허용","forbidden":"금지"}
    cards={"s1":("WDBC (UCI, CC BY 4.0)",[
             ("year","1993"),("target",L("양성 / 악성", "benign / malignant")),
             ("rows",L("569행, 환자 유래 특징", "569, patient-derived features")),
             ("missing",L("없음", "none")),
             ("allowed",L("교육용 이진 분류", "educational binary classification")),
             ("forbidden",L("임상 진단 / 치료", "clinical diagnosis / treatment"))]),
           "s2":("Adult (UCI, CC BY 4.0)",[
             ("year",L("1994년 인구조사 추출", "1994 Census extract")),("target","income >50K"),
             ("rows",L("48842행, 특징 14개", "48842, 14 features")),
             ("missing",L("있음", "present")),
             ("allowed",L("교육용 분류", "educational classification")),
             ("forbidden",L("채용 / 대출 / 복지 결정", "hiring / lending / welfare decisions"))])}
    for sid,(title,rows) in cards.items():
        f,ax=newfig(L("라이선스와 사용 적합성은 다릅니다", "License is not the same as fitness for use"))
        sub(ax,title)
        x0,y0=2.2,1.7; w=11.6; rh=0.82
        for i,(k,v) in enumerate(rows):
            y=y0+(len(rows)-1-i)*rh
            key_forbidden=(k=="forbidden")
            cell(ax,x0,y,3.2,rh*0.9,L(KEY[k], k),face=FAINT,edge=INK,fs=12)
            cell(ax,x0+3.2,y,w-3.2,rh*0.9,v,face=ORANGE_FILL if key_forbidden else "#ffffff",
                 edge=ORANGE if key_forbidden else INK,fs=12,bold=key_forbidden)
        save(f,"ml-08-06-dataset-cards",sid)

def viz_ml_08_06_review_dashboard():
    def frame(sid,thr,cm,note):
        f,ax=newfig(L("평균 하나에서 threshold·calibration·slice로", "From one average to threshold, calibration, slice"))
        sub(ax,"threshold = %.2f"%thr+"   "+note)
        # confusion
        labels=[["TN","FP"],["FN","TP"]]
        x0,y0=1.4,3.6; cw,ch=1.7,1.2
        for i in range(2):
            for j in range(2):
                key=labels[i][j]
                cell(ax,x0+j*cw,y0+(1-i)*ch,cw,ch,"%s %d"%(key,cm[key]),
                     face=ORANGE_FILL if key in("FN","FP") else PRIMARY_FILL,edge=INK,fs=12)
        ax.text(x0+cw,y0+2*ch+0.2,L("confusion 행렬", "confusion"),ha="center",fontsize=12,color=MUTED)
        # reliability curve
        xs=np.linspace(0,1,11); rel=xs*0.9+0.05
        line(ax,6.4,3.6,3.0,2.4,list(xs*10),[("",list(rel),PRIMARY,2.4),
                                              (L("이상", "ideal"),list(xs),FAINT,1.6)],
             xmax=10,ymax=1.0,marks=False)
        ax.text(7.9,6.2,L("신뢰도(reliability)", "reliability"),ha="center",fontsize=12,color=MUTED)
        # slice bars
        bars(ax,11.2,3.6,3.6,2.4,["s0","s1","s2"],[0.90,0.86,0.74],colors=[PRIMARY,PRIMARY,ORANGE],vmax=1.0,fmt="{:.2f}",ylabel=L("정확도", "acc"))
        ax.text(13.0,6.62,L("slice별 오차", "slice error"),ha="center",fontsize=12,color=MUTED)
        ax.text(8,1.2,L("전체 향상이 더 나빠진 slice(s2)를 가릴 수 있습니다", "overall gains can hide a worse slice (s2)"),ha="center",fontsize=13,color=MUTED)
        save(f,"ml-08-06-review-dashboard",sid)
    frame("s1",0.50,{"TN":78,"FP":8,"FN":6,"TP":8},L("균형 잡힌 운영점", "balanced operating point"))
    frame("s2",0.70,{"TN":84,"FP":2,"FN":11,"TP":3},L("엄격하게 -> FP는 줄고 FN은 늡니다", "stricter -> fewer FP, more FN"))

def viz_ml_08_06_accuracy_latency_pareto():
    pts=[("A",12,0.844,30),("B",22,0.858,60),("C",40,0.862,100),("D",70,0.867,180)]
    def frame(sid,budget,note):
        f,ax=newfig(L("정확도와 실측 p95 지연 (Pareto 전선)", "Accuracy vs measured p95 latency (Pareto front)"))
        sub(ax,note)
        x0,y0,w,h=2.4,2.0,10.8,4.6
        ax.plot([x0,x0],[y0,y0+h],color=INK,lw=1.6); ax.plot([x0,x0+w],[y0,y0],color=INK,lw=1.6)
        for name,lat,acc,mb in pts:
            px=x0+(lat/80.0)*w; py=y0+((acc-0.83)/0.045)*h
            ok=lat<=budget
            ax.add_patch(Circle((px,py),0.12+mb/500.0,facecolor=PRIMARY_FILL if ok else ORANGE_FILL,
                         edgecolor=PRIMARY if ok else ORANGE,lw=2.0,zorder=3))
            ax.text(px,py+0.5,name,ha="center",fontsize=12,color=INK,fontweight="bold")
        bx=x0+(budget/80.0)*w
        ax.plot([bx,bx],[y0,y0+h],color=MUTED,ls="--",lw=2.0)
        ax.text(bx,y0+h+0.2,L("예산", "budget"),ha="center",fontsize=12,color=MUTED)
        ax.text(x0+w/2,y0-0.5,L("p95 지연(ms)", "p95 latency (ms)"),ha="center",fontsize=12,color=MUTED)
        ax.text(x0-0.3,y0+h/2,L("held-out 정확도", "held-out acc"),ha="right",va="center",fontsize=12,color=MUTED,rotation=90)
        ax.text(8,1.15,L("가장 크고 조금 나은 모델이 예산을 넘길 수 있습니다",
                         "the biggest, slightly-better model can miss the budget"),ha="center",fontsize=13,color=MUTED)
        save(f,"ml-08-06-accuracy-latency-pareto",sid)
    frame("s1",40,L("온라인 작업: 빡빡한 예산 40 ms", "online workload: tight budget 40 ms"))
    frame("s2",80,L("배치 작업: 예산 80 ms", "batch workload: budget 80 ms"))

def viz_ml_08_06_tree_memory_blocks():
    def frame(sid,trees,nodes,note):
        f,ax=newfig(L("전체 node 수는 메모리·artifact 크기의 대용값입니다", "Total node count is a memory / artifact proxy"))
        sub(ax,note)
        # one tree node array fields
        fields=["threshold",L("특징 idx", "feat idx"),"left","right",L("잎 값", "leaf val")]
        for k,fld in enumerate(fields):
            cell(ax,1.4+k*2.6,5.3,2.4,1.0,fld,face=PRIMARY_FILL,edge=PRIMARY,fs=12)
        ax.text(8,6.6,L("노드마다 5개 항목을 저장합니다", "per node stores 5 fields"),ha="center",fontsize=12,color=MUTED)
        ax.text(4.0,3.9,L("트리 = %d", "trees = %d")%trees,ha="center",fontsize=15,color=INK,fontweight="bold")
        ax.text(8.0,3.9,L("전체 node = %d", "total nodes = %d")%nodes,ha="center",fontsize=16,color=ORANGE,fontweight="bold")
        ax.text(12.2,3.9,L("파일+RSS: 실측", "file+RSS: measure"),ha="center",fontsize=13,color=MUTED)
        ax.text(8,1.4,L("대용값은 방향만 보여 줍니다. 실제 바이트는 dtype/직렬화기에 달렸습니다",
                        "proxy shows direction; real bytes depend on dtype/serializer"),ha="center",fontsize=12,color=MUTED)
        save(f,"ml-08-06-tree-memory-blocks",sid)
    frame("s1",30,660,L("작은 forest", "compact forest"))
    frame("s2",120,5838,L("큰 forest", "large forest"))

def viz_ml_08_06_request_schema_gate():
    reqs={"s1":(L("정상 요청", "valid request"),L("열이 모두 있고 dtype도 맞습니다", "all columns present, correct dtype"),
                "PASS -> forest","predict_proba"),
          "s2":(L("열 누락", "missing column"),L("f3 없음", "f3 absent"),"REJECT E101",L("검토 큐", "review queue")),
          "s3":(L("새 범주", "new category"),L("학습에 없던 범주 'zz'", "cat 'zz' unseen in training"),
                "REJECT E102",L("검토 큐", "review queue")),
          "s4":(L("단위 오류", "unit error"),L("키가 m이 아니라 cm", "height in cm not m"),
                "REJECT E103",L("검토 큐", "review queue"))}
    for sid in ["s1","s2","s3","s4"]:
        name,desc,verdict,route=reqs[sid]
        f,ax=newfig(L("서빙 schema gate가 잘못된 입력을 모델 앞에서 막습니다",
                      "Serving schema gate stops bad input before the model"))
        sub(ax,name)
        cell(ax,1.2,4.6,3.2,1.3,L("요청", "request"),face="#ffffff",edge=INK,fs=14)
        cell(ax,6.0,4.6,3.6,1.3,L("검증기", "validator"),face=PRIMARY_FILL,edge=PRIMARY,fs=14)
        ok=(sid=="s1")                     # 언어 비의존 — 상태 id 기준
        cell(ax,11.2,4.6,3.4,1.3,"forest" if ok else L("오류+큐", "error+queue"),
             face=PRIMARY_FILL if ok else ORANGE_FILL,edge=PRIMARY if ok else ORANGE,fs=13)
        arrow(ax,4.4,5.25,6.0,5.25,color=INK); arrow(ax,9.6,5.25,11.2,5.25,color=PRIMARY if ok else ORANGE)
        ax.text(8,3.4,desc,ha="center",fontsize=14,color=INK)
        ax.text(8,2.6,verdict,ha="center",fontsize=16,color=PRIMARY if ok else ORANGE,fontweight="bold")
        ax.text(8,1.7,L("경로: ", "route: ")+route,ha="center",fontsize=13,color=MUTED)
        save(f,"ml-08-06-request-schema-gate",sid)

ALL=[v for k,v in sorted(globals().items()) if k.startswith("viz_") and callable(v)]

def render_all():
    for fn in ALL: fn()
