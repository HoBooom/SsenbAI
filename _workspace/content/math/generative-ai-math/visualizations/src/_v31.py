#!/usr/bin/env python3
"""Chapter 9 visualization v3.1 generators.

The legacy frame renderers are preserved as *.v2-frames.py.bak.  Every public
source entry point calls generate(viz_id), so rerunning it deterministically
recreates the registered self-contained HTML asset.
"""
from __future__ import annotations

import html
import json
import re
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[5]
sys.path.insert(0, str(ROOT / "tools" / "viz"))

from mplsvg import L, P, write2d_mpl  # noqa: E402

OUT = HERE.parent

TOKENS = """:root{--viz-ink:#37352f;--viz-ink-70:rgba(55,53,47,.7);--viz-muted:#787774;
--viz-hairline:#E9E9E7;--viz-faint:#D3D1CB;--viz-paper:#fff;--viz-cream:#F7F6F3;
--viz-accent:#EB5757;--viz-accent-soft:rgba(235,87,87,.12);--viz-primary:#2a6fdb;
--viz-primary-deep:#1c4fa0;--viz-primary-soft:#e3ecfb;--viz-orange:#e07b16;
--viz-orange-soft:#f8e8d4;--viz-magenta:#c2408e;--viz-teal:#2a9d8f;
--viz-yellow:#f2b705;--viz-purple:#7a4fd0;--viz-green:#1f9d76;
--viz-font:'Inter','Pretendard',-apple-system,system-ui,sans-serif;--viz-radius-btn:3px;
--viz-radius-panel:4px}"""

CSS = """
*{box-sizing:border-box}html,body{margin:0;overflow:hidden;background:var(--viz-paper)}
body{color:var(--viz-ink);font-family:var(--viz-font);padding:12px 12px 14px}
.kicker{font-size:11px;font-weight:800;letter-spacing:.08em;color:var(--viz-accent);margin:0 0 3px}
h1{font-size:17px;font-weight:900;line-height:1.25;margin:0 0 9px}
.steps{display:flex;gap:6px;flex-wrap:wrap;margin:0 0 9px}.steps button{font:inherit;font-size:12px;
font-weight:750;padding:6px 9px;border:1px solid var(--viz-ink);border-radius:3px;
color:var(--viz-ink);background:var(--viz-paper);cursor:pointer}
.steps button[aria-pressed=true]{color:var(--viz-paper);background:var(--viz-ink)}
.stage{border:1px solid var(--viz-hairline);border-radius:4px;padding:8px;background:var(--viz-paper)}
svg{display:block;width:100%;height:auto}.state{display:none}.state.on{display:block}
.note{margin:8px 1px 0;color:var(--viz-ink-70);font-size:12px;line-height:1.45}
math{font-size:1em}@media(max-width:420px){body{padding:9px}h1{font-size:15px}
.steps button{font-size:11px;padding:5px 7px}.stage{padding:5px}.note{font-size:11.5px}}
@media(prefers-reduced-motion:reduce){*{transition:none!important}}
"""

EN = {
    "data-manifold-states": ["random pixel combinations", "real-data band", "draw a new sample"],
    "latent-to-data-mapping-states": ["latent space — simple cloud", "data space — crescent"],
    "vae-pipeline-states": ["1. encode — distribution", "2. sample — draw z", "3. decode — reconstruct"],
    "vae-reparam-states": ["distribution only", "shifted noise samples"],
    "gan-two-player-states": ["generator path", "discriminator scores", "alternating loop"],
    "gan-convergence-states": ["early training", "middle training", "late training"],
    "gan-mode-collapse-states": ["healthy training", "mode collapse"],
    "diffusion-forward-noising-states": ["t = 0 (original)", "t = 200", "t = 600", "t = 999 (noise)"],
    "noise-schedule-curves-states": ["linear schedule", "cosine schedule"],
    "diffusion-reverse-denoise-states": ["t = 999", "t = 600", "t = 200", "t = 0"],
    "score-field-states": ["one Gaussian — toward center", "two Gaussians — split peaks"],
    "score-noise-levels-states": ["low noise", "medium noise", "high noise"],
    "sde-ode-paths-states": ["SDE — stochastic paths", "ODE — deterministic path"],
    "generative-common-map": ["common backbone map"],
    "next-token-temperature-states": ["T = 1.0 base", "T = 0.5 sharp", "T = 2.0 soft"],
    "modality-shapes": ["four data shapes"],
}


def _postprocess(path: Path, english: list[str]) -> None:
    text = path.read_text()
    text = text.replace('<html lang="en">', '<html lang="ko">')
    text = text.replace('aria-label="figure state"', 'aria-label="시각자료 상태"')
    text = text.replace("<style>", "<style>html,body{overflow:hidden}")
    for en in english:
        text = text.replace('aria-pressed="true">', f'aria-pressed="true" data-en="{html.escape(en)}">', 1)
        if 'aria-pressed="true" data-en=' not in text:
            break
    # Add data-en to the remaining state buttons by state order.
    buttons = list(re.finditer(r'<button type="button" data-s="([^"]+)" aria-pressed="(true|false)"(?! data-en)', text))
    for m, en in reversed(list(zip(buttons, english[len(english)-len(buttons):]))):
        old = m.group(0)
        text = text[:m.start()] + old + f' data-en="{html.escape(en)}"' + text[m.end():]
    path.write_text(text)


def _axes(ax, xlim, ylim, xlabel, ylabel, equal=False):
    ax.set_xlim(*xlim); ax.set_ylim(*ylim)
    if equal: ax.set_aspect("equal", adjustable="box")
    ax.set_xlabel(xlabel, color=P.MUTED, fontsize=9)
    ax.set_ylabel(ylabel, color=P.MUTED, fontsize=9)
    ax.tick_params(colors=P.MUTED, labelsize=8)
    ax.grid(True, color=P.HAIRLINE, linewidth=.7, zorder=0)
    ax.spines["top"].set_visible(False); ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color(P.FAINT); ax.spines["bottom"].set_color(P.FAINT)


def _math(fixture, claims):
    return {"kind": "numeric", "fixture": fixture, "claims": claims}


JS = """var VIZMATH=(function(){
function add(a,b){return a+b;} function mul(a,b){return a*b;}
function pick(a,i){return a[i];}
function temp(p,T){var q=p.map(function(v){return Math.pow(v,1/T)}),s=q.reduce(add,0);
return q.map(function(v){return v/s});}
function linab(t,b0,b1,n){var v=1;for(var i=0;i<=t;i++)v*=1-(b0+(b1-b0)*i/(n-1));return v;}
function gaussScore(x,mu,s2){return -(x-mu)/s2;}
return {add:add,mul:mul,pick:pick,temp:temp,linab:linab,gaussScore:gaussScore};
})();"""


def plot_data_manifold(path):
    rng=np.random.default_rng(1); n=380
    random=rng.uniform(-3,3,(n,2)); t=rng.uniform(-2.5,2.5,n)
    band=np.c_[t+rng.normal(0,.05,n), .42*t*t-1.7+rng.normal(0,.11,n)]
    new=np.array([.9,.42*.9**2-1.7])
    def draw(ax,state):
        _axes(ax,(-3.4,3.4),(-3.4,3.4),L("특징 1","feature 1"),L("특징 2","feature 2"),True)
        if state=="random": ax.scatter(*random.T,s=8,color=P.MUTED,alpha=.55)
        elif state=="manifold":
            ax.scatter(*random.T,s=5,color=P.FAINT,alpha=.35)
            ax.scatter(*band.T,s=9,color=P.PRIMARY,alpha=.72)
        else:
            ax.scatter(*band.T,s=8,color=P.PRIMARY,alpha=.35)
            ax.scatter(*new,s=130,marker="*",color=P.ACCENT,edgecolor=P.INK,linewidth=.7)
            ax.annotate(L("새 표본","new sample"),new,new+(.5,1),color=P.INK,fontsize=9,
                        arrowprops={"arrowstyle":"->","color":P.INK})
    states=[("random",L("무작위 픽셀 조합","random pixel combinations"),"공간 전체에 흩어진 무작위 점",draw),
            ("manifold",L("실제 데이터의 띠","real-data band"),"얇은 띠에 모인 실제 데이터",draw),
            ("sample",L("새 점 뽑기","draw a new sample"),"띠 위에서 뽑은 새 표본",draw)]
    math=_math({"t":.9},[{"id":"new-y","shown_as":"new sample y","js":"0.42*t*t-1.7",
        "ref":"Rational(42,100)*Rational(9,10)**2-Rational(17,10)","value":float(new[1]),"tol":1e-12,"in_asset":False}])
    return states,math,JS,5.0,4.0,L("데이터가 나올 법한 자리","Where data can occur")


def plot_latent(path):
    rng=np.random.default_rng(0); z=rng.normal(size=(400,2)); x=np.c_[1.5*z[:,0],.6*z[:,1]+.8*(z[:,0]**2-1)]
    # 밝기는 표본의 z1 순서로 고정합니다. 같은 표본은 두 상태에서 같은
    # 밝기 bin을 유지하므로 색 하나만으로도 이동을 추적할 수 있습니다.
    rank=np.argsort(np.argsort(z[:,0])); bins=np.minimum(rank*6//len(z),5)
    alphas=(.22,.34,.46,.58,.72,.90)
    def draw(ax,state):
        pts=z if state=="latent" else x
        # 두 상태의 축과 viewBox를 고정해 버튼 전환 때 높이가 뛰지 않게 합니다.
        _axes(ax,(-6.3,6.3),(-4,9),L("가로 좌표","horizontal coordinate"),L("세로 좌표","vertical coordinate"),True)
        for b,a in enumerate(alphas):
            keep=bins==b
            ax.scatter(*pts[keep].T,s=11,color=P.PRIMARY,alpha=a,
                       edgecolor=P.PAPER,linewidth=.2)
    states=[("latent",L("latent space — 단순한 구름","latent space — simple cloud"),"표준정규 잠재점 400개",draw),
            ("data",L("data space — 초승달 모양","data space — crescent"),"같은 점을 비선형 변환한 데이터 공간",draw)]
    math=_math({"count":400},[{"id":"count","shown_as":"latent sample count","js":"count","ref":"400",
        "value":400,"tol":0,"in_asset":False}])
    return states,math,JS,5.0,4.0,L("잠재공간에서 데이터공간으로","Latent-to-data mapping")


def plot_reparam(path):
    mu=np.array([2.4,1.0]); sig=np.array([1.2,.6]); eps=np.random.default_rng(0).standard_normal((160,2)); z=mu+sig*eps
    def draw(ax,state):
        from matplotlib.patches import Ellipse
        _axes(ax,(-3.6,5.6),(-2.9,3.3),L("잠재축 1","latent axis 1"),L("잠재축 2","latent axis 2"),True)
        for k,a in [(2,.09),(1,.16)]: ax.add_patch(Ellipse(mu,2*k*sig[0],2*k*sig[1],facecolor=P.PRIMARY,
            edgecolor=P.PRIMARY,alpha=a,linewidth=1.2))
        ax.scatter(*mu,s=42,color=P.ACCENT,zorder=4); ax.text(mu[0]-.3,mu[1]-.35,"μ",color=P.INK)
        if state=="reparam-samples":
            ax.scatter(*eps.T,s=8,color=P.MUTED,alpha=.35); ax.scatter(*z.T,s=9,color=P.PRIMARY,alpha=.55)
            for i in [12,69,109]: ax.annotate("",z[i],eps[i],arrowprops={"arrowstyle":"->","color":P.INK,"lw":.8})
        else:
            ax.annotate("σ₁",mu+(sig[0],0),mu,arrowprops={"arrowstyle":"->","color":P.INK},color=P.INK)
            ax.annotate("σ₂",mu+(0,sig[1]),mu,arrowprops={"arrowstyle":"->","color":P.INK},color=P.INK)
    states=[("dist-only",L("분포만","distribution only"),"평균과 표준편차로 표시한 잠재분포",draw),
            ("reparam-samples",L("노이즈를 옮긴 샘플","shifted noise samples"),"표준 노이즈를 늘리고 옮긴 표본",draw)]
    math=_math({"mu":2.4,"sigma":1.2,"eps":float(eps[0,0])},[{"id":"first-z","shown_as":"first transformed z1",
      "js":"mu+sigma*eps","ref":"mu+sigma*eps","value":float(z[0,0]),"tol":1e-12,"in_asset":False}])
    return states,math,JS,6.0,4.0,L("재매개변수화(reparameterization)","Reparameterization")


def plot_gan_convergence(path):
    x=np.linspace(-6,10,1200); mur=4.; sigr=1.
    cfg={"early":(0.,1.8),"mid":(2.5,1.3),"late":(3.95,1.02)}
    pdf=lambda xx,m,s:np.exp(-.5*((xx-m)/s)**2)/(s*np.sqrt(2*np.pi))
    def draw(ax,state):
        mug,sigg=cfg[state]; pr=pdf(x,mur,sigr); pg=pdf(x,mug,sigg); ds=pr/(pr+pg)
        _axes(ax,(-6,10),(0,.48),L("데이터 값 x","data value x"),L("밀도","density"))
        real_line,=ax.plot(x,pr,color=P.MUTED,lw=2,label=L("실제 분포","real distribution"))
        gen_line,=ax.plot(x,pg,color=P.PRIMARY,lw=2.4,label=L("생성 분포","generator distribution"))
        # 평균 사이에서 두 밀도가 가장 가까운 점을 판별 경계로 표시합니다.
        between=(x>=min(mug,mur))&(x<=max(mug,mur))
        candidates=np.flatnonzero(between)
        boundary=x[candidates[np.argmin(np.abs(pr[candidates]-pg[candidates]))]]
        ax.axvline(boundary,color=P.INK,lw=1.2,ls="--")
        ax.text(boundary+.12,.445,L("판별 경계","decision boundary"),color=P.INK,fontsize=8,
                rotation=90,va="top")

        # D*(x)는 밀도가 아니라 확률이므로 독립된 0~1 오른쪽 축에 그립니다.
        ax2=ax.twinx(); ax2.set_ylim(0,1); ax2.set_ylabel("D*(x)  (0~1)",color=P.ORANGE,fontsize=9)
        ax2.tick_params(colors=P.ORANGE,labelsize=8); ax2.spines["top"].set_visible(False)
        ax2.spines["left"].set_visible(False); ax2.spines["right"].set_color(P.ORANGE)
        disc_line,=ax2.plot(x,ds,color=P.ORANGE,lw=1.8,ls="--",label="D*(x)")
        ax2.axhline(.5,color=P.ORANGE,lw=1,ls=":")
        ax2.text(-5.7,.53,"D = 0.5",color=P.ORANGE,fontsize=8)
        ax.legend([real_line,gen_line,disc_line],[real_line.get_label(),gen_line.get_label(),disc_line.get_label()],
                  frameon=False,fontsize=8,loc="upper right")
    labels=[("early",L("학습 초반","early training")),("mid",L("학습 중반","middle training")),("late",L("학습 후반","late training"))]
    states=[(i,l,f"{l}의 실제·생성 분포와 최적 판별자",draw) for i,l in labels]
    math=_math({"pr":1,"pg":1},[{"id":"equal-density-D","shown_as":"D when densities match","js":"pr/(pr+pg)",
      "ref":"pr/(pr+pg)","value":.5,"tol":1e-12,"in_asset":True}])
    return states,math,JS,8.0,3.7,L("GAN 분포가 겹치는 과정","GAN convergence")


def plot_mode_collapse(path):
    modes=[-3.,0.,3.]; sig=.6; x=np.linspace(-5.5,5.5,1100); rng=np.random.default_rng(9)
    healthy=np.concatenate([rng.normal(m,sig,120) for m in modes]); collapse=rng.normal(0,.45,360)
    pdf=sum(np.exp(-.5*((x-m)/sig)**2)/(sig*np.sqrt(2*np.pi)) for m in modes)/3
    def draw(ax,state):
        _axes(ax,(-5.5,5.5),(0,.95),L("데이터 값 x","data value x"),L("밀도","density"))
        ax.plot(x,pdf,color=P.MUTED,lw=2.2,label=L("실제 분포","real distribution"))
        ax.hist(healthy if state=="healthy" else collapse,bins=np.linspace(-5.5,5.5,56),density=True,
                color=P.PRIMARY,alpha=.45,edgecolor=P.PRIMARY,lw=.4,label=L("생성 표본","generated samples"))
        ax.legend(frameon=False,fontsize=8,loc="upper right")
    states=[("healthy",L("정상 학습","healthy training"),"세 모드를 모두 덮은 생성 표본",draw),
            ("collapse",L("mode collapse","mode collapse"),"가운데 모드에만 몰린 생성 표본",draw)]
    math=_math({"modes":[-3,0,3]},[{"id":"mode-count","shown_as":"number of modes","js":"modes.length","ref":"len(modes)",
      "value":3,"tol":0,"in_asset":False}])
    return states,math,JS,8.0,3.7,L("다양성이 무너지는 모드 붕괴","Mode collapse")


def _diffusion_data(seed):
    betas=np.linspace(1e-4,.02,1000); ab=np.cumprod(1-betas); rng=np.random.default_rng(seed); n=500
    if seed==0:
        theta=np.linspace(0,2*np.pi,n,endpoint=False); radius=2.3+rng.normal(0,.05,n)
        x0=np.c_[radius*np.cos(theta),radius*np.sin(theta)]; eps=rng.standard_normal((n,2))
    else:
        eps=rng.standard_normal((n,2)); norm=np.maximum(np.linalg.norm(eps,axis=1,keepdims=True),1e-8)
        x0=(2.3+.12*rng.standard_normal((n,1)))*eps/norm
    return ab,x0,eps


def plot_forward(path):
    ab,x0,eps=_diffusion_data(0); ts={"t0":0,"t200":200,"t600":600,"t999":999}
    def draw(ax,state):
        t=ts[state]; a=ab[t]; pts=x0 if t==0 else np.sqrt(a)*x0+np.sqrt(1-a)*eps
        _axes(ax,(-3.8,3.8),(-3.8,3.8),L("특징 1","feature 1"),L("특징 2","feature 2"),True)
        ax.scatter(*pts.T,s=8,color=P.PRIMARY,alpha=.48)
        ax.text(-3.45,3.25,f"√ᾱₜ = {np.sqrt(a):.3f}",color=P.INK,fontsize=9)
    labels=[("t0",L("t = 0 (원본)","t = 0 (original)")),("t200","t = 200"),("t600","t = 600"),
            ("t999",L("t = 999 (순수 잡음)","t = 999 (noise)"))]
    states=[(i,l,f"{l}의 forward 확산 점 구름",draw) for i,l in labels]
    value=float(np.sqrt(ab[200]))
    math=_math({"t":200,"b0":.0001,"b1":.02,"n":1000},[{"id":"sqrt-ab-200","shown_as":"sqrt alpha bar at t=200",
      "js":"Math.sqrt(VIZMATH.linab(t,b0,b1,n))","ref":"np.sqrt(np.prod([1-(b0+(b1-b0)*i/(n-1)) for i in range(t+1)]))",
      "value":value,"tol":1e-10,"in_asset":False}])
    return states,math,JS,5.0,4.0,L("순방향 확산(forward diffusion)","Forward diffusion")


def plot_schedule(path):
    t=np.arange(1000); betas=np.linspace(1e-4,.02,1000); linear=np.cumprod(1-betas); s=.008
    f=np.cos((t/1000+s)/(1+s)*np.pi/2)**2; cosine=f/f[0]
    def draw(ax,state):
        _axes(ax,(0,999),(0,1.05),L("확산 단계 t","diffusion step t"),L("남은 원본 비율 ᾱₜ","signal retained"))
        active,other=(linear,cosine) if state=="linear" else (cosine,linear)
        ax.plot(t,other,color=P.FAINT,lw=2); ax.plot(t,active,color=P.PRIMARY,lw=2.8)
        for tm in (200,600):
            ax.scatter(tm,active[tm],s=38,color=P.ACCENT,zorder=4)
            ax.annotate(f"t={tm}: {active[tm]:.2f}",(tm,active[tm]),(tm+45,min(.98,active[tm]+.16)),
                        fontsize=8,color=P.INK,arrowprops={"arrowstyle":"->","color":P.INK})
    states=[("linear",L("linear schedule","linear schedule"),"선형 스케줄의 원본 보존 곡선",draw),
            ("cosine",L("cosine schedule","cosine schedule"),"코사인 스케줄의 원본 보존 곡선",draw)]
    value=float(linear[200])
    math=_math({"t":200,"b0":.0001,"b1":.02,"n":1000},[{"id":"linear-ab-200","shown_as":"linear alpha bar at t=200",
      "js":"VIZMATH.linab(t,b0,b1,n)","ref":"np.prod([1-(b0+(b1-b0)*i/(n-1)) for i in range(t+1)])",
      "value":value,"tol":1e-10,"in_asset":False}])
    return states,math,JS,8.0,3.7,L("노이즈 스케줄 비교","Noise schedules")


def plot_reverse(path):
    ab,x0_fixture,eps=_diffusion_data(11); ts={"t999":999,"t600":600,"t200":200,"t0":0}; nxt={999:600,600:200,200:0}
    # 교육용 이상적 noise predictor를 둔 결정론적 DDIM coarse sampler입니다.
    # 숨은 x0 fixture는 '학습을 마친 완벽한 모델'의 예측을 합성할 때만 쓰며,
    # 실제 생성 모델은 x0를 입력으로 받지 않습니다.
    samples={999:np.sqrt(ab[999])*x0_fixture+np.sqrt(1-ab[999])*eps}
    eps_hats={}; x0_hats={}
    for t,s in ((999,600),(600,200),(200,0)):
        xt=samples[t]
        eps_hat=(xt-np.sqrt(ab[t])*x0_fixture)/np.sqrt(1-ab[t])
        x0_hat=(xt-np.sqrt(1-ab[t])*eps_hat)/np.sqrt(ab[t])
        xs=x0_hat if s==0 else np.sqrt(ab[s])*x0_hat+np.sqrt(1-ab[s])*eps_hat
        eps_hats[t]=eps_hat; x0_hats[t]=x0_hat; samples[s]=xs
    def draw(ax,state):
        t=ts[state]; pts=samples[t]
        _axes(ax,(-3.8,3.8),(-3.8,3.8),L("특징 1","feature 1"),L("특징 2","feature 2"),True)
        ax.scatter(*pts.T,s=8,color=P.PRIMARY,alpha=.48)
        if t in nxt:
            q=samples[nxt[t]]; idx=np.arange(0,500,42)
            d=q[idx]-pts[idx]
            ax.quiver(pts[idx,0],pts[idx,1],d[:,0],d[:,1],angles="xy",scale_units="xy",scale=1,
                      color=P.ORANGE,width=.006)
            ax.text(-3.45,3.25,L(f"다음 상태 t={nxt[t]}로 가는 변위","displacement to next state"),
                    fontsize=8,color=P.ORANGE)
    states=[("t999","t = 999","순수 잡음에서 다음 상태로 가는 변위",draw),("t600","t = 600","구조가 드러나는 상태",draw),
            ("t200","t = 200","원형 분포가 거의 잡힌 상태",draw),("t0","t = 0","분포 위의 새 표본",draw)]
    t=999; s=600; i=0
    math=_math({"sqrt_ab_s":float(np.sqrt(ab[s])),"sqrt_one_minus_ab_s":float(np.sqrt(1-ab[s])),
      "x0hat":float(x0_hats[t][i,0]),"epshat":float(eps_hats[t][i,0])},
      [{"id":"ddim-first-x","shown_as":"first sampled x-coordinate at t=600",
        "js":"sqrt_ab_s*x0hat+sqrt_one_minus_ab_s*epshat",
        "ref":"sqrt_ab_s*x0hat+sqrt_one_minus_ab_s*epshat",
        "value":float(samples[s][i,0]),"tol":1e-12,"in_asset":False}])
    return states,math,JS,5.0,4.0,L("역방향 확산(reverse diffusion)","Reverse diffusion")


def _mix_score(x,y,mus,s2):
    dens=[.5*np.exp(-((x-m[0])**2+(y-m[1])**2)/(2*s2))/(2*np.pi*s2) for m in mus]
    total=dens[0]+dens[1]+1e-300; ux=0*x; uy=0*y
    for m,d in zip(mus,dens):
        r=d/total; ux+=r*-(x-m[0])/s2; uy+=r*-(y-m[1])/s2
    return ux,uy,total


def plot_score_field(path):
    lim=4.; g=np.linspace(-3.5,3.5,15); X,Y=np.meshgrid(g,g); c=np.linspace(-4,4,180); CX,CY=np.meshgrid(c,c)
    def draw(ax,state):
        mus=[(0.,0.)] if state=="single" else [(-1.8,0.),(1.8,0.)]
        _axes(ax,(-4,4),(-4,4),"x₁","x₂",True)
        if len(mus)==1:
            U,V=-(X-mus[0][0]),-(Y-mus[0][1]); dens=np.exp(-((CX)**2+CY**2)/2)/(2*np.pi)
        else: U,V,_=_mix_score(X,Y,mus,1.); _,_,dens=_mix_score(CX,CY,mus,1.)
        mag=np.sqrt(U*U+V*V)+1e-9; ax.contour(CX,CY,dens,levels=6,colors=P.FAINT,linewidths=.8)
        ax.quiver(X,Y,U/mag,V/mag,color=P.PRIMARY,scale=24,width=.005)
        for m in mus: ax.scatter(*m,s=42,color=P.ACCENT,zorder=5)
    states=[("single",L("가우시안 1개 — 중심으로 수렴","one Gaussian — center"),"정규화된 방향 화살표가 중심을 향함",draw),
            ("mixture",L("가우시안 2개 — 봉우리로 갈라짐","two Gaussians — split peaks"),"정규화된 화살표가 두 봉우리로 갈라짐",draw)]
    math=_math({"x":2,"mu":0,"s2":1},[{"id":"score-x","shown_as":"Gaussian score at x=2","js":"VIZMATH.gaussScore(x,mu,s2)",
      "ref":"-(x-mu)/s2","value":-2,"tol":0,"in_asset":False}])
    return states,math,JS,5.0,4.0,L("정규화한 score 방향장","Normalized score directions")


def plot_score_noise(path):
    mus=[(-1.8,0.),(1.8,0.)]; g=np.linspace(-3.75,3.75,15); X,Y=np.meshgrid(g,g); c=np.linspace(-4,4,180); CX,CY=np.meshgrid(c,c)
    sigs={"low":.2,"mid":1.0,"high":2.2}
    def draw(ax,state):
        st=sigs[state]; s2=.7**2+st**2; U,V,_=_mix_score(X,Y,mus,s2); _,_,D=_mix_score(CX,CY,mus,s2)
        _axes(ax,(-4,4),(-4,4),"x₁","x₂",True); ax.contour(CX,CY,D,levels=6,colors=P.FAINT,linewidths=.8)
        mag=np.sqrt(U*U+V*V)+1e-9; ax.quiver(X,Y,U/mag,V/mag,color=P.PRIMARY,scale=24,width=.005)
        for m in mus: ax.scatter(*m,s=38,color=P.ACCENT)
        ax.text(-3.6,3.4,f"σₜ = {st}",color=P.INK,fontsize=9)
    states=[("low",L("낮은 노이즈","low noise"),"두 봉우리가 또렷한 방향장",draw),
            ("mid",L("중간 노이즈","medium noise"),"봉우리가 부드럽게 이어진 방향장",draw),
            ("high",L("높은 노이즈","high noise"),"넓은 한 중심을 향하는 방향장",draw)]
    math=_math({"sigma0":.7,"sigmat":.2},[{"id":"low-variance","shown_as":"variance after low noise",
      "js":"sigma0*sigma0+sigmat*sigmat","ref":"sigma0**2+sigmat**2","value":.53,"tol":1e-12,"in_asset":False}])
    return states,math,JS,5.0,4.0,L("노이즈 수준마다 달라지는 score","Score by noise level")


def plot_sde_ode(path):
    mu=np.array([1.2,-.3]); sig=np.array([1.15,.62]); start=np.array([-2.6,2.2])
    score=lambda x:-(x-mu)/sig**2
    def ode():
        x=start.copy(); p=[x.copy()]
        # f=0, g=1인 토이 probability-flow ODE: score 계수는 1/2입니다.
        for _ in range(260): x=x+.5*.02*score(x);p.append(x.copy())
        return np.array(p)
    def sde(seed):
        rng=np.random.default_rng(seed);x=start.copy();p=[x.copy()]
        # 같은 토이의 역시간 SDE: score 계수 1과 무작위 증가량을 함께 씁니다.
        for _ in range(260): x=x+.02*score(x)+np.sqrt(.02)*rng.standard_normal(2);p.append(x.copy())
        return np.array(p)
    cx,cy=np.meshgrid(np.linspace(-3.6,4.2,220),np.linspace(-2.4,3,180))
    den=np.exp(-.5*(((cx-mu[0])/sig[0])**2+((cy-mu[1])/sig[1])**2))
    def draw(ax,state):
        _axes(ax,(-3.6,4.2),(-2.4,3),L("상태 1","state 1"),L("상태 2","state 2"))
        ax.contour(cx,cy,den,levels=6,colors=P.FAINT,linewidths=.8)
        ax.scatter(*start,s=45,marker="s",color=P.INK);ax.scatter(*mu,s=40,color=P.ACCENT)
        if state=="sde":
            for seed,a in [(21,.9),(22,.65),(23,.45)]:
                p=sde(seed);ax.plot(*p.T,color=P.PRIMARY,lw=1.3,alpha=a)
        else:
            p=ode();ax.plot(*p.T,color=P.PRIMARY,lw=2.7)
    states=[("sde",L("SDE — 확률적 경로","SDE — stochastic paths"),"같은 시작에서 갈라지는 확률적 경로",draw),
            ("ode",L("ODE — 결정론적 경로","ODE — deterministic path"),"같은 시작에서 하나로 정해진 경로",draw)]
    value=float(score(start)[0])
    math=_math({"x":-2.6,"mu":1.2,"s2":1.15**2},[{"id":"start-score-x","shown_as":"score x-component at start",
      "js":"VIZMATH.gaussScore(x,mu,s2)","ref":"-(x-mu)/s2","value":value,"tol":1e-12,"in_asset":False}])
    return states,math,JS,8.0,3.7,L("역시간 SDE와 probability-flow ODE","Reverse-time SDE and probability-flow ODE")


def plot_temperature(path):
    p=np.array([.6,.3,.1]); cfg={"base":1.,"sharp":.5,"soft":2.}
    labels=[L("좋습니다","nice"),L("흐립니다","cloudy"),L("춥습니다","cold")]
    def draw(ax,state):
        T=cfg[state]; q=p**(1/T);q=q/q.sum(); xs=np.arange(3)
        _axes(ax,(-.6,2.6),(0,1),L("다음 토큰 후보","next-token candidate"),L("확률","probability"))
        ax.bar(xs,q,width=.55,color=P.PRIMARY_SOFT,edgecolor=P.PRIMARY,lw=1.5)
        ax.set_xticks(xs,labels)
        for x,v in zip(xs,q): ax.text(x,v+.035,f"{v:.2f}",ha="center",color=P.INK,fontsize=9)
    states=[("base","T = 1.0 기본","기본 다음 토큰 확률",draw),("sharp","T = 0.5 날카롭게","낮은 온도로 뾰족한 분포",draw),
            ("soft","T = 2.0 부드럽게","높은 온도로 평평한 분포",draw)]
    val=float((p**2/(p**2).sum())[0])
    math=_math({"p":[.6,.3,.1],"T":.5},[{"id":"sharp-first","shown_as":"top-token probability at T=.5",
      "js":"VIZMATH.temp(p,T)[0]","ref":"(Rational(6,10)**2)/(Rational(6,10)**2+Rational(3,10)**2+Rational(1,10)**2)",
      "value":val,"tol":1e-12,"in_asset":False}])
    return states,math,JS,8.0,3.7,L("temperature가 바꾸는 다음 토큰 분포","Next-token temperature")


PLOTTERS={
 "data-manifold-states":plot_data_manifold,"latent-to-data-mapping-states":plot_latent,
 "vae-reparam-states":plot_reparam,"gan-convergence-states":plot_gan_convergence,
 "gan-mode-collapse-states":plot_mode_collapse,"diffusion-forward-noising-states":plot_forward,
 "noise-schedule-curves-states":plot_schedule,"diffusion-reverse-denoise-states":plot_reverse,
 "score-field-states":plot_score_field,"score-noise-levels-states":plot_score_noise,
 "sde-ode-paths-states":plot_sde_ode,"next-token-temperature-states":plot_temperature,
}


def _direct_svg(viz_id, state):
    common='role="img" aria-label="{}" viewBox="0 0 720 300"'.format(html.escape(state))
    if viz_id=="vae-pipeline-states":
        active={"encode":1,"sample":2,"decode":3}[state]
        parts=[f'<svg {common}>', '<defs><marker id="a" markerWidth="8" markerHeight="8" refX="7" refY="3" orient="auto"><path d="M0,0 L0,6 L8,3 z" fill="var(--viz-primary)"/></marker></defs>',
          '<rect x="25" y="65" width="165" height="165" rx="3" fill="var(--viz-cream)" stroke="var(--viz-ink)"/>',
          '<text x="108" y="250" text-anchor="middle" data-en="data space">데이터 공간</text><rect x="82" y="130" width="34" height="34" fill="var(--viz-ink)"/><text x="100" y="120" data-en="input x">입력 x</text>',
          '<rect x="530" y="65" width="165" height="165" rx="3" fill="var(--viz-cream)" stroke="var(--viz-ink)"/><text x="612" y="250" text-anchor="middle" data-en="latent space">잠재 공간</text>',
          '<ellipse cx="612" cy="145" rx="62" ry="38" fill="var(--viz-primary-soft)" stroke="var(--viz-primary)" stroke-width="3"/><text x="612" y="98" text-anchor="middle" data-en="distribution q(z|x)">분포 q(z|x)</text>',
          '<line x1="200" y1="115" x2="515" y2="115" stroke="var(--viz-primary)" stroke-width="4" marker-end="url(#a)"/><text x="357" y="100" text-anchor="middle" data-en="encoder">인코더</text>']
        if active>=2: parts+=['<circle cx="640" cy="135" r="9" fill="var(--viz-accent)"/><text x="655" y="132" data-en="sample z">표본 z</text>']
        if active>=3: parts+=['<line x1="520" y1="205" x2="202" y2="205" stroke="var(--viz-primary)" stroke-width="4" marker-end="url(#a)"/><text x="360" y="193" text-anchor="middle" data-en="decoder">디코더</text><rect x="133" y="170" width="34" height="34" fill="var(--viz-paper)" stroke="var(--viz-primary)" stroke-width="3"/><text x="150" y="220" text-anchor="middle" data-en="reconstruction x hat">복원 x̂</text>']
        return "".join(parts)+"</svg>"
    if viz_id=="gan-two-player-states":
        defs='''<defs><marker id="ap" markerWidth="8" markerHeight="8" refX="7" refY="3" orient="auto"><path d="M0,0 L0,6 L8,3 z" fill="var(--viz-primary)"/></marker><marker id="ao" markerWidth="8" markerHeight="8" refX="7" refY="3" orient="auto"><path d="M0,0 L0,6 L8,3 z" fill="var(--viz-orange)"/></marker></defs>'''
        if state=="generator":
            body='''<text x="360" y="36" text-anchor="middle" font-weight="800" data-en="generator path only">생성자 경로만 활성</text>
<rect x="38" y="115" width="105" height="62" rx="3" fill="var(--viz-cream)" stroke="var(--viz-ink)"/><text x="90" y="151" text-anchor="middle">노이즈 z</text>
<rect x="218" y="96" width="150" height="100" rx="3" fill="var(--viz-primary-soft)" stroke="var(--viz-primary)" stroke-width="4"/><text x="293" y="139" text-anchor="middle" font-weight="800">생성자 G</text><text x="293" y="166" text-anchor="middle">가짜 표본 G(z)</text>
<rect x="494" y="106" width="150" height="80" rx="3" fill="var(--viz-cream)" stroke="var(--viz-faint)" stroke-width="2"/><text x="569" y="151" text-anchor="middle" fill="var(--viz-muted)">판별자 D</text>
<line x1="145" y1="146" x2="212" y2="146" stroke="var(--viz-primary)" stroke-width="5" marker-end="url(#ap)"/><line x1="372" y1="146" x2="488" y2="146" stroke="var(--viz-primary)" stroke-width="5" marker-end="url(#ap)"/>
<text x="360" y="253" text-anchor="middle" data-en="z to G z">z → G(z): 가짜 표본을 만드는 흐름</text>'''
        elif state=="discriminator":
            body='''<text x="360" y="34" text-anchor="middle" font-weight="800" data-en="discriminator scoring path">판별자 채점 경로</text>
<rect x="38" y="75" width="140" height="58" rx="3" fill="var(--viz-primary-soft)" stroke="var(--viz-primary)"/><text x="108" y="110" text-anchor="middle">가짜 G(z)</text>
<rect x="38" y="174" width="140" height="58" rx="3" fill="var(--viz-cream)" stroke="var(--viz-ink)"/><text x="108" y="209" text-anchor="middle">진짜 x</text>
<rect x="278" y="103" width="155" height="100" rx="3" fill="var(--viz-orange-soft)" stroke="var(--viz-orange)" stroke-width="4"/><text x="355" y="145" text-anchor="middle" font-weight="800">판별자 D</text><text x="355" y="173" text-anchor="middle">0 ≤ 점수 ≤ 1</text>
<rect x="520" y="75" width="158" height="58" rx="3" fill="var(--viz-primary-soft)" stroke="var(--viz-primary)"/><text x="599" y="110" text-anchor="middle">D(G(z)) → 0</text>
<rect x="520" y="174" width="158" height="58" rx="3" fill="var(--viz-orange-soft)" stroke="var(--viz-orange)"/><text x="599" y="209" text-anchor="middle">D(x) → 1</text>
<line x1="182" y1="104" x2="272" y2="135" stroke="var(--viz-primary)" stroke-width="4" marker-end="url(#ap)"/><line x1="182" y1="203" x2="272" y2="171" stroke="var(--viz-orange)" stroke-width="4" marker-end="url(#ao)"/><line x1="438" y1="135" x2="514" y2="104" stroke="var(--viz-primary)" stroke-width="4" marker-end="url(#ap)"/><line x1="438" y1="171" x2="514" y2="203" stroke="var(--viz-orange)" stroke-width="4" marker-end="url(#ao)"/>'''
        else:
            body='''<text x="360" y="34" text-anchor="middle" font-weight="800" data-en="alternating update loop">번갈아 학습하는 두 단계</text>
<rect x="46" y="75" width="270" height="72" rx="3" fill="var(--viz-orange-soft)" stroke="var(--viz-orange)" stroke-width="3"/><text x="181" y="105" text-anchor="middle" font-weight="800">1 · D 업데이트</text><text x="181" y="130" text-anchor="middle">G 고정 · 진짜/가짜 채점 개선</text>
<rect x="404" y="165" width="270" height="72" rx="3" fill="var(--viz-primary-soft)" stroke="var(--viz-primary)" stroke-width="3"/><text x="539" y="195" text-anchor="middle" font-weight="800">2 · G 업데이트</text><text x="539" y="220" text-anchor="middle">D 고정 · D를 속이도록 개선</text>
<path d="M318 111 C430 78 560 91 560 157" fill="none" stroke="var(--viz-orange)" stroke-width="4" marker-end="url(#ao)"/><path d="M402 207 C290 242 160 226 160 154" fill="none" stroke="var(--viz-primary)" stroke-width="4" marker-end="url(#ap)"/>
<text x="360" y="275" text-anchor="middle" data-en="repeat D then G">D → G 순서로 반복</text>'''
        return f'<svg {common}>{defs}{body}</svg>'
    if viz_id=="generative-common-map":
        return f'''<svg {common}><defs><marker id="a" markerWidth="8" markerHeight="8" refX="7" refY="3" orient="auto"><path d="M0,0 L0,6 L8,3 z" fill="var(--viz-primary)"/></marker></defs>
<rect x="40" y="120" width="150" height="58" rx="3" fill="var(--viz-cream)" stroke="var(--viz-ink)"/><text x="115" y="154" text-anchor="middle" data-en="real distribution">실제 분포</text>
<line x1="192" y1="149" x2="280" y2="149" stroke="var(--viz-primary)" stroke-width="4" marker-end="url(#a)"/><text x="235" y="132" text-anchor="middle" data-en="learn">학습</text>
<rect x="285" y="108" width="150" height="82" rx="3" fill="var(--viz-primary-soft)" stroke="var(--viz-primary)" stroke-width="3"/><text x="360" y="142" text-anchor="middle" data-en="model distribution">모델 분포</text><text x="360" y="168" text-anchor="middle">pθ(x)</text>
<line x1="437" y1="149" x2="525" y2="149" stroke="var(--viz-primary)" stroke-width="4" marker-end="url(#a)"/><text x="480" y="132" text-anchor="middle" data-en="sample">표본 추출</text>
<rect x="530" y="120" width="150" height="58" rx="3" fill="var(--viz-accent-soft)" stroke="var(--viz-accent)"/><text x="605" y="154" text-anchor="middle" data-en="new sample">새 표본</text>
<text x="360" y="47" text-anchor="middle" data-en="VAE GAN DIFFUSION">VAE · GAN · DIFFUSION</text><line x1="360" y1="57" x2="360" y2="103" stroke="var(--viz-faint)" stroke-width="2"/>
<text x="360" y="255" text-anchor="middle" data-en="TEXT AUDIO VIDEO">TEXT · AUDIO · VIDEO</text><line x1="360" y1="195" x2="360" y2="242" stroke="var(--viz-faint)" stroke-width="2"/></svg>'''
    # modality-shapes
    return f'''<svg {common}><g font-size="14"><rect x="18" y="28" width="315" height="100" rx="3" fill="var(--viz-cream)" stroke="var(--viz-hairline)"/><text x="38" y="55" data-en="TEXT token sequence">TEXT · 토큰열 (L,)</text><text x="50" y="92">[오늘][날씨][가]</text>
<rect x="387" y="28" width="315" height="100" rx="3" fill="var(--viz-cream)" stroke="var(--viz-hairline)"/><text x="407" y="55" data-en="IMAGE pixel grid">IMAGE · 픽셀 격자 (H,W)</text><g fill="var(--viz-primary-soft)" stroke="var(--viz-primary)"><rect x="470" y="72" width="24" height="24"/><rect x="494" y="72" width="24" height="24"/><rect x="518" y="72" width="24" height="24"/><rect x="542" y="72" width="24" height="24"/></g>
<rect x="18" y="166" width="315" height="100" rx="3" fill="var(--viz-cream)" stroke="var(--viz-hairline)"/><text x="38" y="193" data-en="AUDIO waveform">AUDIO · 파형 (T,)</text><polyline points="45,230 80,205 115,245 150,210 185,238 220,215 285,230" fill="none" stroke="var(--viz-primary)" stroke-width="3"/>
<rect x="387" y="166" width="315" height="100" rx="3" fill="var(--viz-cream)" stroke="var(--viz-hairline)"/><text x="407" y="193" data-en="VIDEO frame stack">VIDEO · 프레임 스택 (T,H,W)</text><rect x="490" y="215" width="90" height="38" fill="var(--viz-primary-soft)" stroke="var(--viz-primary)"/><rect x="505" y="205" width="90" height="38" fill="var(--viz-paper)" stroke="var(--viz-primary)"/><rect x="520" y="195" width="90" height="38" fill="var(--viz-primary-soft)" stroke="var(--viz-primary)"/></g></svg>'''


DIRECT={
 "vae-pipeline-states":("VAE 파이프라인",[("encode","1. 인코딩 — 분포로 압축"),("sample","2. 샘플링 — z 뽑기"),("decode","3. 디코딩 — 복원")]),
 "gan-two-player-states":("GAN 두 신경망",[("generator","생성자 경로"),("discriminator","판별자 채점"),("loop","번갈아 학습 루프")]),
 "generative-common-map":("생성 AI 공통 뼈대 지도",[("map","공통 뼈대 지도")]),
 "modality-shapes":("텍스트·이미지·음성·영상의 데이터 모양",[("shapes","네 가지 데이터 모양")]),
}


def write_direct(viz_id):
    title,states=DIRECT[viz_id]; path=OUT/f"{viz_id}.html"
    buttons=""
    if len(states)>1:
        buttons='<div class="steps" role="group" aria-label="시각자료 상태">'+"".join(
          f'<button type="button" data-s="{sid}" aria-pressed="{"true" if i==0 else "false"}" data-en="{html.escape(EN[viz_id][i])}">{lab}</button>'
          for i,(sid,lab) in enumerate(states))+"</div>"
    frames="".join(f'<div class="state{" on" if i==0 else ""}" data-s="{sid}">{_direct_svg(viz_id,sid)}</div>' for i,(sid,_) in enumerate(states))
    count=len(states)
    math_data={"kind":"numeric","fixture":{"state_count":count},"claims":[{"id":"state-count","shown_as":"state count",
      "js":"VIZMATH.count(state_count)","ref":"state_count","value":count,"tol":0,"in_asset":False}]}
    js="var VIZMATH=(function(){function count(x){return x;}return {count:count};})();\nif(typeof module!==\"undefined\")module.exports=VIZMATH;"
    note='<math display="inline"><mrow><mi>x</mi><mo>∼</mo><mi>p</mi><mo>(</mo><mi>x</mi><mo>)</mo></mrow></math> — 화면의 요소와 화살표를 순서대로 읽어 보세요.'
    script="" if len(states)==1 else """<script>(function(){var b=document.querySelectorAll('.steps button'),f=document.querySelectorAll('.state');b.forEach(function(x){x.onclick=function(){b.forEach(function(y){y.setAttribute('aria-pressed',y===x?'true':'false')});f.forEach(function(y){y.classList.toggle('on',y.dataset.s===x.dataset.s)})}})})();</script>"""
    doc=f'''<!doctype html><html lang="ko"><head><meta charset="utf-8"/><meta name="viewport" content="width=device-width,initial-scale=1"/><title>{title}</title>
<!-- Purpose: {title}의 고정 상태 비교. Data: embedded fixture. Seed: n/a. --><style>{TOKENS}{CSS}</style></head><body>
<p class="kicker">생성 AI 수학</p><h1>{title}</h1>{buttons}<div class="stage">{frames}</div><p class="note">{note}</p>
<script type="application/json" id="viz-math">{json.dumps(math_data,ensure_ascii=False)}</script><script id="viz-math-js">{js}</script>{script}</body></html>'''
    path.write_text(doc+"\n")
    print("wrote",path)


def generate(viz_id):
    if viz_id in DIRECT:
        write_direct(viz_id); return
    states,math,math_js,w,h,title=PLOTTERS[viz_id](OUT/f"{viz_id}.html")
    path=OUT/f"{viz_id}.html"
    note='<math display="inline"><mrow><mi>x</mi><mo>∼</mo><mi>p</mi><mo>(</mo><mi>x</mi><mo>)</mo></mrow></math> — 상태 버튼을 눌러 같은 축에서 변화를 비교하세요.'
    if viz_id=="sde-ode-paths-states":
        note='<math display="inline"><mrow><mi>f</mi><mo>−</mo><msup><mi>g</mi><mn>2</mn></msup><msub><mi>s</mi><mi>t</mi></msub></mrow></math> (SDE drift) / <math display="inline"><mrow><mi>f</mi><mo>−</mo><mfrac><mn>1</mn><mn>2</mn></mfrac><msup><mi>g</mi><mn>2</mn></msup><msub><mi>s</mi><mi>t</mi></msub></mrow></math> (probability-flow ODE drift)'
    write2d_mpl(str(path),title=title,purpose=f"{viz_id}의 기존 fixture와 상태 비교를 HTML로 이관",
      kicker=L("생성 AI 수학","GENERATIVE AI MATH"),h1=title,states=states,
      note=note,
      math=math,math_js=math_js,seed="legacy fixture preserved",w=w,h=h)
    _postprocess(path,EN[viz_id])


if __name__=="__main__":
    for key in [*PLOTTERS,*DIRECT]: generate(key)
