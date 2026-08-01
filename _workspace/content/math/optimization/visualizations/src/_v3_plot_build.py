#!/usr/bin/env python3
"""Optimization chapter v3.1 plot assets (matplotlib -> mplsvg)."""
from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[6]
sys.path.insert(0, str(ROOT / "tools" / "viz"))
from mplsvg import L, P, write2d_mpl  # noqa: E402

VIZ = Path(__file__).resolve().parent.parent
EN={
 'gd-parabola-position-states':{'w5':'start — w = 5.0','w2':'after move — w = 2.0','w0':'minimum — w = 0.0'},
 'gd-lr-compare-states':{'small':'small step — lr = 0.1','good':'suitable step — lr = 0.3','diverge':'too large — lr = 1.1'},
 'sgd-noise-tradeoff-states':{'full-batch':'full batch — exact and costly','mini-batch':'mini-batch — noisy and cheap','compare':'overlay comparison'},
 'momentum-smoothing-states':{'plain-gd':'plain gradient descent — zigzag','momentum':'with momentum — smoother'},
 'lr-schedule-shape-states':{'constant':'constant step','warmup-cosine':'warmup + cosine decay'},
 'grad-clip-vector-states':{'calm':'ordinary gradient','cliff':'exploding gradient','clipped':'after clipping'},
 'overfit-vs-trend-states':{'memorize':'pass every point — memorize','trend':'smooth trend — learn rule'},
 'regularization-smoothness-states':{'no-penalty':'without L2 penalty','l2-penalty':'with L2 penalty'},
}

def emit(path, **kwargs):
    write2d_mpl(path, **kwargs)
    p=Path(path); doc=p.read_text()
    for sid,en in EN[p.stem].items():
        old=f'<button type="button" data-s="{sid}"'
        new=f'<button type="button" data-s="{sid}" data-en="{en}"'
        doc=doc.replace(old,new)
    p.write_text(doc)


def axes(ax, xlabel="w (파라미터)", ylabel="L(w) (손실)"):
    ax.axis("on")
    ax.spines[["top", "right"]].set_visible(False)
    ax.spines[["left", "bottom"]].set_color(P.MUTED)
    ax.tick_params(colors=P.MUTED, labelsize=8)
    ax.set_xlabel(xlabel, color=P.MUTED, fontsize=9)
    ax.set_ylabel(ylabel, color=P.MUTED, fontsize=9)


def math_decl(fixture, claims):
    return {"kind": "numeric", "fixture": fixture, "claims": claims}


JS = """const VIZMATH={square:x=>x*x,ratio:(a,b)=>a/b,norm:(x,y)=>Math.sqrt(x*x+y*y),gd:(w,lr,n)=>{for(let i=0;i<n;i++)w-=lr*2*w;return w;},scheduleEnd:(w,peak,warmup,total)=>{for(let t=0;t<total;t++){const lr=t<warmup?peak*(t+1)/warmup:.5*peak*(1+Math.cos(Math.PI*(t-warmup)/(total-warmup)));w-=lr*2*w;}return w;},momLoss:(x,y,lr,beta,n)=>{let vx=0,vy=0;for(let i=0;i<n;i++){vx=beta*vx+2*x;vy=beta*vy+50*y;x-=lr*vx;y-=lr*vy;}return x*x+25*y*y;},ridgeMax:(a,b)=>b};"""


def build_gd_position():
    def draw(ax, state):
        w = {"w5": 5.0, "w2": 2.0, "w0": 0.0}[state]
        xs=np.linspace(-5.6,5.6,300); ax.plot(xs,xs**2,color=P.INK,lw=2)
        ax.scatter([w],[w*w],s=85,color=P.ACCENT,zorder=4)
        ax.plot([w,w],[0,w*w],ls="--",color=P.MUTED,lw=1.2)
        ax.plot([0,w],[w*w,w*w],ls="--",color=P.MUTED,lw=1.2)
        ax.annotate(f"w={w:.1f}, L={w*w:.1f}",(w,w*w),xytext=(-58,12),textcoords="offset points",color=P.ACCENT,fontsize=9)
        ax.set_xlim(-6,6); ax.set_ylim(-1,30); axes(ax)
    states=[("w5","시작 — w = 5.0","w=5, 손실 25인 시작점",draw),("w2","이동 후 — w = 2.0","w=2, 손실 4인 이동점",draw),("w0","최저점 — w = 0.0","w=0, 손실 0인 최저점",draw)]
    math=math_decl({"w":5},[{"id":"loss-at-five","js":"VIZMATH.square(w)","ref":"w**2","value":25,"in_asset":"25.0"}])
    emit(str(VIZ/'gd-parabola-position-states.html'),title="손실 곡선 위 파라미터 위치",purpose="파라미터 위치와 손실 높이를 구분",kicker="경사하강",h1="가로 위치 w가 바뀌면 손실 높이 L(w)가 바뀝니다",states=states,note="<math><mrow><mi>L</mi><mo>(</mo><mi>w</mi><mo>)</mo><mo>=</mo><msup><mi>w</mi><mn>2</mn></msup></mrow></math> — 점선은 위치와 높이를 따로 읽게 합니다.",math=math,math_js=JS,w=7,h=3.8)


def build_gd_lr():
    def draw(ax,state):
        lr={"small":.1,"good":.3,"diverge":1.1}[state]; n={"small":10,"good":6,"diverge":3}[state]
        ws=[5.0]
        for _ in range(n): ws.append(ws[-1]-lr*2*ws[-1])
        xs=np.linspace(-10,10,400); ax.plot(xs,xs**2,color=P.FAINT,lw=1.5)
        ax.plot(ws,np.square(ws),'-o',color=P.PRIMARY,lw=2,ms=4)
        for i,w in enumerate(ws[:4]): ax.annotate(f"{w:.2g}",(w,w*w),xytext=(3,5),textcoords="offset points",fontsize=7,color=P.MUTED)
        ax.set_xlim(-10,10); ax.set_ylim(-3,95); axes(ax)
    states=[("small","작은 보폭 — lr = 0.1","학습률 0.1의 느린 수렴",draw),("good","적당한 보폭 — lr = 0.3","학습률 0.3의 빠른 수렴",draw),("diverge","너무 큰 보폭 — lr = 1.1","5,-6,7.2,-8.64로 발산",draw)]
    math=math_decl({"w":5,"lr":1.1,"n":3},[{"id":"diverge-third","js":"VIZMATH.gd(w,lr,n)","ref":"w*(1-2*lr)**n","value":-8.64,"in_asset":"-8.6"}])
    emit(str(VIZ/'gd-lr-compare-states.html'),title="학습률별 경사하강 경로",purpose="같은 시작점에서 학습률만 바꾼 경로 비교",kicker="학습률",h1="방향이 맞아도 보폭이 크면 발산합니다",states=states,math=math,math_js=JS,w=7,h=3.8)


def paths():
    w=4.5; fp=[w]
    for _ in range(6): w-=.3*2*w; fp.append(w)
    rng=np.random.default_rng(42); w=4.5; sp=[w]
    for _ in range(40): w-=.1*(2*w+rng.normal(0,2.6)); sp.append(w)
    return np.array(fp),np.array(sp)


def build_sgd():
    fp,sp=paths()
    def draw(ax,state):
        xs=np.linspace(-5.2,5.2,300); ax.plot(xs,xs**2,color=P.FAINT,lw=1.5)
        if state in ("full-batch","compare"): ax.plot(fp,fp**2,'-o',color=P.MUTED,lw=1.6,ms=4,label="전체 배치")
        if state in ("mini-batch","compare"): ax.plot(sp,sp**2,'-o',color=P.PRIMARY,lw=1.2,ms=2.5,label="미니배치")
        ax.legend(frameon=False,fontsize=8); ax.set_xlim(-5.2,5.2); ax.set_ylim(-1,28); axes(ax)
        ax.text(.02,.95,{"full-batch":"6회 × 1,000,000 = 6,000,000 표본","mini-batch":"40회 × 128 = 5,120 표본","compare":"표본 처리량 1,171.875배 차이 ≠ 벽시계 속도"}[state],transform=ax.transAxes,va="top",color=P.ACCENT,fontsize=9)
    states=[("full-batch","전체 배치 — 정확·비쌈","정확한 gradient 6걸음",draw),("mini-batch","미니배치 — 비틀·쌈","고정 시드 미니배치 40걸음",draw),("compare","겹쳐 비교","두 경로와 표본 처리량 비교",draw)]
    math=math_decl({"full":6000000,"mini":5120},[{"id":"sample-ratio","js":"VIZMATH.ratio(full,mini)","ref":"Rational(full,mini)","value":1171.875,"in_asset":"1,171.875"}])
    emit(str(VIZ/'sgd-noise-tradeoff-states.html'),title="전체 배치와 미니배치 SGD",purpose="계산량과 gradient 노이즈를 비교하되 속도로 오환산하지 않음",kicker="미니배치",h1="적게 읽는 한 걸음은 싸지만 실제 속도는 실측해야 합니다",states=states,note="표본 처리량 비율은 연산량 비교입니다. GPU 병렬성·메모리 이동·고정 오버헤드가 있어 갱신 빈도나 벽시계 시간과 같지 않습니다.",math=math,math_js=JS,seed="default_rng(42)",w=7,h=3.8)


def build_momentum():
    start=np.array([4.5,1.0])
    def gd():
        p=start.copy(); out=[p.copy()]
        for _ in range(26): p=p-.038*np.array([2*p[0],50*p[1]]); out.append(p.copy())
        return np.array(out)
    def mom():
        p=start.copy(); v=np.zeros(2); out=[p.copy()]
        for _ in range(15): v=.9*v+np.array([2*p[0],50*p[1]]); p=p-.009*v; out.append(p.copy())
        return np.array(out)
    def draw(ax,state):
        xx=np.linspace(-1.3,5,180); yy=np.linspace(-1.45,1.45,150); X,Y=np.meshgrid(xx,yy); Z=X**2+25*Y**2
        ax.contour(X,Y,Z,levels=[1,4,10,20,35,55,80],colors=P.FAINT,linewidths=.9)
        q=gd() if state=="plain-gd" else mom(); ax.plot(q[:,0],q[:,1],'-o',color=P.PRIMARY,lw=1.8,ms=3)
        ax.scatter([0],[0],marker='*',s=150,color=P.INK,zorder=5)
        ax.annotate("최저점 minimum",(0,0),xytext=(7,7),textcoords="offset points",color=P.INK,fontsize=8)
        if state=="momentum":
            loss=q[-1,0]**2+25*q[-1,1]**2
            ax.text(.98,.94,f"끝점 ({q[-1,0]:.3f}, {q[-1,1]:.3f}) · 손실 {loss:.3f}",transform=ax.transAxes,ha='right',va='top',color=P.ACCENT,fontsize=9)
        ax.set_aspect('equal',adjustable='box'); ax.set_xlim(-1.3,5); ax.set_ylim(-1.45,1.45); axes(ax,"x","y")
    states=[("plain-gd","그냥 경사하강 — 지그재그","좁은 계곡의 경사하강 경로",draw),("momentum","Momentum 적용 — 매끄럽게 가속","같은 계곡의 Momentum 경로",draw)]
    ref="(lambda A,s: (A**steps*s)[0]**2 + 25*(A**steps*s)[1]**2)(Matrix([[1-2*lr,0,-lr*beta,0],[0,1-50*lr,0,-lr*beta],[2,0,beta,0],[0,50,0,beta]]),Matrix([x,y,0,0]))"
    math=math_decl({"x":4.5,"y":1,"lr":.009,"beta":.9,"steps":15},[{"id":"momentum-end-loss","js":"VIZMATH.momLoss(x,y,lr,beta,steps)","ref":ref,"value":0.22575334427169444,"tol":1e-9,"in_asset":"0.226"}])
    emit(str(VIZ/'momentum-smoothing-states.html'),title="경사하강과 Momentum 경로",purpose="같은 등고선에서 지그재그 상쇄 비교",kicker="Momentum",h1="일관된 방향은 누적하고 좌우 흔들림은 상쇄합니다",states=states,math=math,math_js=JS,w=7,h=3.5)


def schedule(state):
    if state=='constant': return np.full(30,.98)
    out=[]
    for t in range(30):
        out.append(.48*(t+1)/5 if t<5 else .48*.5*(1+math.cos(math.pi*(t-5)/(30-5))))
    return np.array(out)


def build_schedule():
    def draw(ax,state):
        lrs=schedule(state); w=4.5; ws=[w]
        for lr in lrs: w-=lr*2*w; ws.append(w)
        ax.set_axis_off()
        lr_ax=ax.inset_axes([.08,.17,.38,.72])
        path_ax=ax.inset_axes([.58,.17,.38,.72])

        lr_ax.plot(range(30),lrs,color=P.PRIMARY,lw=2.2)
        lr_ax.scatter([0,4,29],lrs[[0,4,29]],s=20,color=P.ACCENT,zorder=4)
        lr_ax.set_xlim(0,29); lr_ax.set_ylim(0,1.05); axes(lr_ax,"step t","learning rate ηt")
        lr_ax.set_title("1. 보폭 시간표",fontsize=9,color=P.INK,pad=5)

        xs=np.linspace(-5,5,240)
        path_ax.plot(xs,xs**2,color=P.FAINT,lw=1.5)
        path_ax.plot(ws,np.square(ws),'-o',color=P.PRIMARY,lw=1.7,ms=2.8)
        path_ax.scatter([0],[0],marker='*',s=90,color=P.INK,zorder=5)
        path_ax.set_xlim(-5,5); path_ax.set_ylim(-1,26); axes(path_ax,"w","L(w)=w²")
        path_ax.set_title("2. 같은 보폭으로 이동한 경로",fontsize=9,color=P.INK,pad=5)
        path_ax.text(.98,.92,f"끝점 w={ws[-1]:.3f}",transform=path_ax.transAxes,ha="right",color=P.ACCENT,fontsize=8)
    states=[("constant","일정한 보폭","학습률 0.98 고정",draw),("warmup-cosine","warmup + cosine decay","5스텝 warmup 뒤 cosine 감소",draw)]
    schedule_ref="start*np.prod([1-2*(peak*(t+1)/warmup if t<warmup else peak*(1+cos(pi*(t-warmup)/(total-warmup)))/2) for t in range(total)])"
    math=math_decl({"peak":.48,"warmup":5,"total":30,"start":4.5},[
        {"id":"warmup-step-zero","js":"peak*(0+1)/warmup","ref":"peak/warmup","value":.096,"tol":1e-12},
        {"id":"warmup-step-four","js":"peak*(4+1)/warmup","ref":"peak","value":.48,"in_asset":"0.48"},
        {"id":"scheduled-end","js":"VIZMATH.scheduleEnd(start,peak,warmup,total)","ref":schedule_ref,"tol":1e-12},
    ])
    emit(str(VIZ/'lr-schedule-shape-states.html'),title="학습률 스케줄과 실제 최적화 경로",purpose="같은 축에서 보폭 시간표와 L(w)=w² 이동 경로 비교",kicker="Schedule",h1="보폭 시간표가 최저점에 도착하는 움직임을 바꿉니다",states=states,note="step 0은 0.096, step 4는 최고 학습률 0.48입니다. 오른쪽은 바로 그 보폭으로 같은 L(w)=w²를 이동한 경로입니다.",math=math,math_js=JS,w=8,h=4)


def build_clip():
    def draw(ax,state):
        ax.axhline(0,color=P.FAINT,lw=1); ax.axvline(0,color=P.FAINT,lw=1)
        circle=__import__('matplotlib').patches.Circle((0,0),1,fill=False,ls='--',edgecolor=P.MUTED); ax.add_patch(circle)
        if state=='calm': vec=(.6,-.8); ax.quiver(0,0,*vec,angles='xy',scale_units='xy',scale=1,color=P.PRIMARY)
        elif state=='cliff': vec=(6,-8); ax.quiver(0,0,*vec,angles='xy',scale_units='xy',scale=1,color=P.ACCENT)
        else:
            ax.quiver(0,0,6,-8,angles='xy',scale_units='xy',scale=1,color=P.FAINT)
            ax.quiver(0,0,.6,-.8,angles='xy',scale_units='xy',scale=1,color=P.PRIMARY)
        ax.set_aspect('equal'); ax.set_xlim(-2,7); ax.set_ylim(-9,2); axes(ax,"g₁","g₂")
    states=[("calm","평상시 기울기","길이 1의 벡터",draw),("cliff","절벽 — 폭발한 기울기","길이 10의 벡터",draw),("clipped","clipping 뒤","같은 방향, 길이 1",draw)]
    math=math_decl({"x":6,"y":-8},[{"id":"large-norm","js":"VIZMATH.norm(x,y)","ref":"sqrt(x**2+y**2)","value":10,"in_asset":""}]); math['claims'][0].pop('in_asset')
    emit(str(VIZ/'grad-clip-vector-states.html'),title="Gradient norm clipping",purpose="방향을 유지하고 길이만 제한",kicker="Clipping",h1="큰 벡터를 같은 방향의 길이 1 벡터로 줄입니다",states=states,math=math,math_js=JS,w=6,h=4)


def poly_data():
    x=np.linspace(-1,1,10); noise=np.array([.14,-.18,.12,-.16,.17,-.13,.15,-.17,.12,-.10]); return x,.5*x+noise


def build_overfit():
    x,y=poly_data(); coef=np.polyfit(x,y,9); line=np.polyfit(x,y,1); xs=np.linspace(-1.05,1.05,400)
    def draw(ax,state):
        ax.scatter(x,y,s=38,facecolor=P.PAPER,edgecolor=P.INK,zorder=3)
        ax.plot(xs,np.polyval(coef if state=='memorize' else line,xs),color=P.PRIMARY,lw=2)
        ax.set_xlim(-1.1,1.1); ax.set_ylim(-1.5,1.5); axes(ax,"x","y")
    states=[("memorize","모든 점 통과 — 외우기","9차 보간 곡선",draw),("trend","완만한 추세 — 규칙 배우기","같은 점의 선형 추세",draw)]
    math=math_decl({"n":10},[{"id":"points","js":"n","ref":"Integer(n)","value":10,"in_asset":"10"}])
    emit(str(VIZ/'overfit-vs-trend-states.html'),title="외우는 곡선과 추세",purpose="같은 관측점에서 복잡도에 따른 일반화 직관",kicker="Regularization",h1="훈련점을 모두 통과해도 새 입력에 강한 것은 아닙니다",states=states,math=math,math_js=JS,w=7,h=3.5)


def build_regularization():
    rng=np.random.default_rng(0); x=np.linspace(-1,1,10); y=.5*x+rng.normal(0,.22,10); X=np.vander(x,10,increasing=True)
    w0=np.linalg.solve(X.T@X,X.T@y); w1=np.linalg.solve(X.T@X+np.eye(10),X.T@y); xs=np.linspace(-1.05,1.05,500)
    def draw(ax,state):
        w=w0 if state=='no-penalty' else w1; ax.scatter(x,y,s=38,facecolor=P.PAPER,edgecolor=P.INK)
        ax.plot(xs,np.vander(xs,10,increasing=True)@w,color=P.PRIMARY,lw=2)
        ax.text(.03,.93,f"max |coef| = {np.abs(w).max():.1f}",transform=ax.transAxes,color=P.ACCENT,fontsize=9)
        ax.set_xlim(-1.1,1.1); ax.set_ylim(-1.4,1.4); axes(ax,"x","y")
    states=[("no-penalty","L2 penalty 없음","벌점 없는 9차 최소제곱",draw),("l2-penalty","L2 penalty 있음","손실에 λ||w||²를 더한 ridge",draw)]
    math=math_decl({"plain":float(np.abs(w0).max()),"ridge":float(np.abs(w1).max())},[{"id":"ridge-coef","js":"VIZMATH.ridgeMax(plain,ridge)","ref":"ridge","value":float(np.abs(w1).max()),"tol":1e-9,"in_asset":f"{np.abs(w1).max():.1f}"}])
    emit(str(VIZ/'regularization-smoothness-states.html'),title="L2 penalty와 곡선 부드러움",purpose="ridge 예시를 AdamW weight decay와 구분",kicker="L2 penalty",h1="이 그림은 손실에 L2 벌점을 더한 ridge 계산입니다",states=states,note="AdamW의 decoupled weight decay와 같은 계산이라고 읽지 않습니다.",math=math,math_js=JS,seed="default_rng(0)",w=7,h=3.5)


BUILDERS={
 'gd-parabola-position-states':build_gd_position,'gd-lr-compare-states':build_gd_lr,
 'sgd-noise-tradeoff-states':build_sgd,'momentum-smoothing-states':build_momentum,
 'lr-schedule-shape-states':build_schedule,'grad-clip-vector-states':build_clip,
 'overfit-vs-trend-states':build_overfit,'regularization-smoothness-states':build_regularization,
}

if __name__ == '__main__':
    BUILDERS[sys.argv[1]]()
