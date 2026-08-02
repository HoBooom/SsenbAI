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
svg{display:block;width:100%;height:auto}.mobile-viz,.tablet-viz{display:none}.state{display:none}.state.on{display:block}
.note{margin:8px 1px 0;color:var(--viz-ink-70);font-size:12px;line-height:1.45}
math{font-size:1em}@media(max-width:1080px){svg.desktop-viz{display:none}svg.mobile-viz{display:block;max-width:520px;margin-inline:auto}}
@media(max-width:420px){body{padding:9px}h1{font-size:15px}
.steps button{font-size:11px;padding:5px 7px}.stage{padding:4px}.note{font-size:11.5px}}
@media(prefers-reduced-motion:reduce){*{transition:none!important}}
"""

EN = {
    "data-manifold-states": ["random pixel combinations", "real-data band", "draw a new sample"],
    "latent-to-data-mapping-states": ["latent space — simple cloud", "data space — crescent"],
    "vae-pipeline-states": ["1. encoding", "2. sampling", "3. decoding", "4. training feedback"],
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
    "diffusion-denoiser-train-sample": ["training structure", "sampling structure"],
    "generative-common-map": ["training structure", "generation structure"],
    "next-token-temperature-states": ["T = 1.0 base", "T = 0.5 sharp", "T = 2.0 soft"],
    "modality-shapes": ["four data shapes"],
}


def _postprocess(path: Path, english: list[str]) -> None:
    text = path.read_text()
    text = text.replace('<html lang="en">', '<html lang="ko">')
    text = text.replace('aria-label="figure state"', 'aria-label="시각자료 상태"')
    text = text.replace("<style>", "<style>html,body{overflow:hidden}")
    # The forward/reverse point clouds need a square data coordinate system,
    # but that square must not expand to the entire tablet/desktop pane.  Keep
    # the native mobile width, then cap only the larger layouts so axis labels
    # stay at their authored size while the whole state remains in one view.
    if path.stem in {
        "diffusion-forward-noising-states",
        "diffusion-reverse-denoise-states",
    }:
        text = text.replace(
            "</style>",
            "@media(min-width:560px){.stage{max-width:548px;margin-inline:auto}"
            ".stage .frame svg{max-width:520px;margin-inline:auto}}"
            "</style>",
            1,
        )
    if path.stem == "noise-schedule-curves-states":
        # The wide, shallow plot is already compact at tablet width.  On a
        # phone its native 8 px labels shrink with the 494-unit viewBox, so
        # raise only the embedded SVG labels there; at desktop width, cap the
        # stage before it grows into unnecessary vertical whitespace.
        text = text.replace(
            "</style>",
            "@media(max-width:420px){.stage svg text{font-size:14px!important}}"
            "@media(min-width:1000px){.stage{max-width:946px;margin-inline:auto}"
            ".stage .frame svg{max-width:920px;margin-inline:auto}}"
            "</style>",
            1,
        )
    for en in english:
        text = text.replace('aria-pressed="true">', f'aria-pressed="true" data-en="{html.escape(en)}">', 1)
        if 'aria-pressed="true" data-en=' not in text:
            break
    # Add data-en to the remaining state buttons by state order.
    buttons = list(re.finditer(r'<button type="button" data-s="([^"]+)" aria-pressed="(true|false)"(?! data-en)', text))
    for m, en in reversed(list(zip(buttons, english[len(english)-len(buttons):]))):
        old = m.group(0)
        text = text[:m.start()] + old + f' data-en="{html.escape(en)}"' + text[m.end():]
    # Matplotlib emits trailing spaces throughout multiline SVG path data.
    # They carry no geometry and make generated artifacts fail diff hygiene.
    # Strip line endings consistently so every target remains deterministic.
    had_final_newline = text.endswith("\n")
    text = "\n".join(line.rstrip() for line in text.splitlines())
    if had_final_newline:
        text += "\n"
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
        for k,a in [(2,.09),(1,.16)]: ax.add_patch(Ellipse(mu,2*k*sig[0],2*k*sig[1],facecolor=P.ORANGE,
            edgecolor=P.ORANGE,alpha=a,linewidth=1.2))
        ax.scatter(*mu,s=42,color=P.ORANGE,zorder=4); ax.text(mu[0]-.3,mu[1]-.35,"μ",color=P.INK)
        if state=="reparam-samples":
            ax.scatter(*eps.T,s=8,color=P.MUTED,alpha=.35); ax.scatter(*z.T,s=9,color=P.ORANGE,alpha=.55)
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
        ax.scatter(*pts.T,s=8,color=P.INK if t==0 else P.ORANGE,alpha=.48)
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
    return states,math,JS,8.0,3.15,L("노이즈 스케줄 비교","Noise schedules")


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
        ax.scatter(*pts.T,s=8,color=P.ACCENT if t==0 else P.ORANGE,alpha=.48)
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


def _direct_defs():
    return '''<defs>
<marker id="af" markerWidth="8" markerHeight="8" refX="7" refY="3" orient="auto"><path d="M0,0 L0,6 L8,3 z" fill="var(--viz-primary)"/></marker>
<marker id="ai" markerWidth="8" markerHeight="8" refX="7" refY="3" orient="auto"><path d="M0,0 L0,6 L8,3 z" fill="var(--viz-ink)"/></marker>
<marker id="ag" markerWidth="8" markerHeight="8" refX="7" refY="3" orient="auto"><path d="M0,0 L0,6 L8,3 z" fill="var(--viz-accent)"/></marker>
</defs>'''


def _direct_svg(viz_id, state):
    dims={"vae-pipeline-states":"1040 420","gan-two-player-states":"1040 420",
          "diffusion-denoiser-train-sample":"1040 420","generative-common-map":"1040 535"}
    common='role="img" aria-label="{}" viewBox="0 0 {}"'.format(
        html.escape(state),dims.get(viz_id,"720 300"))
    legend='''<g font-size="12"><line x1="704" y1="25" x2="750" y2="25" stroke="var(--viz-primary)" stroke-width="3"/><text x="758" y="29" data-en="forward computation">순전파 계산</text><line x1="864" y1="25" x2="910" y2="25" stroke="var(--viz-accent)" stroke-width="3" stroke-dasharray="7 5"/><text x="918" y="29" data-en="gradient feedback">기울기 피드백</text></g>'''
    if viz_id=="vae-pipeline-states":
        if state=="encode":
            body='''<text x="30" y="34" font-weight="800" data-en="encoder outputs two parameter tensors">인코더는 점 하나가 아니라 두 파라미터 텐서를 냅니다</text>
<g><rect x="35" y="150" width="135" height="86" rx="3" fill="var(--viz-cream)" stroke="var(--viz-ink)"/><text x="102" y="183" text-anchor="middle" font-weight="800" data-en="input image x">입력 이미지 x</text><rect x="49" y="198" width="107" height="23" rx="3" fill="var(--viz-paper)" stroke="var(--viz-ink)"/><text x="102" y="214" text-anchor="middle" font-size="12">[B,1,28,28]</text></g>
<line x1="174" y1="193" x2="255" y2="193" stroke="var(--viz-primary)" stroke-width="4" marker-end="url(#af)"/>
<rect x="260" y="128" width="195" height="130" rx="3" fill="var(--viz-primary-soft)" stroke="var(--viz-primary)" stroke-width="3"/><text x="357" y="178" text-anchor="middle" font-weight="800" data-en="encoder">인코더(Encoder)</text><text x="357" y="205" text-anchor="middle" data-en="trainable">학습됨 · trainable</text><text x="357" y="231" text-anchor="middle" font-size="12" data-en="convolution or MLP">합성곱층 또는 MLP</text>
<path d="M458 176 C520 176 525 129 578 129" fill="none" stroke="var(--viz-primary)" stroke-width="4" marker-end="url(#af)"/><path d="M458 210 C520 210 525 262 578 262" fill="none" stroke="var(--viz-primary)" stroke-width="4" marker-end="url(#af)"/>
<rect x="584" y="84" width="185" height="90" rx="3" fill="var(--viz-orange-soft)" stroke="var(--viz-orange)" stroke-width="2"/><text x="676" y="118" text-anchor="middle" font-weight="800" data-en="mean mu">평균 μ</text><rect x="620" y="134" width="113" height="23" rx="3" fill="var(--viz-paper)" stroke="var(--viz-orange)"/><text x="676" y="150" text-anchor="middle" font-size="12">[B,d_z]</text>
<rect x="584" y="217" width="185" height="90" rx="3" fill="var(--viz-orange-soft)" stroke="var(--viz-orange)" stroke-width="2"/><text x="676" y="251" text-anchor="middle" font-weight="800" data-en="log variance">로그분산 log σ²</text><rect x="620" y="267" width="113" height="23" rx="3" fill="var(--viz-paper)" stroke="var(--viz-orange)"/><text x="676" y="283" text-anchor="middle" font-size="12">[B,d_z]</text>
<rect x="820" y="132" width="180" height="122" rx="3" fill="var(--viz-cream)" stroke="var(--viz-hairline)"/><text x="910" y="170" text-anchor="middle" font-weight="800" data-en="distribution parameters">분포의 위치와 폭</text><text x="910" y="199" text-anchor="middle" data-en="not one latent point">잠재점 하나가 아닙니다</text><text x="910" y="228" text-anchor="middle" fill="var(--viz-muted)" data-en="two outputs have same shape">두 출력 shape은 같습니다</text>'''
        elif state=="sample":
            body='''<text x="30" y="34" font-weight="800" data-en="move randomness into epsilon">무작위성은 ε에 두고, μ와 σ에는 미분 가능한 길을 엽니다</text>
<rect x="35" y="93" width="160" height="78" rx="3" fill="var(--viz-orange-soft)" stroke="var(--viz-orange)"/><text x="115" y="124" text-anchor="middle" font-weight="800">μ</text><text x="115" y="151" text-anchor="middle" font-size="12">[B,d_z]</text>
<rect x="35" y="221" width="160" height="78" rx="3" fill="var(--viz-orange-soft)" stroke="var(--viz-orange)"/><text x="115" y="252" text-anchor="middle" font-weight="800">log σ² → σ</text><text x="115" y="279" text-anchor="middle" font-size="12">[B,d_z]</text>
<rect x="270" y="157" width="160" height="78" rx="3" fill="var(--viz-cream)" stroke="var(--viz-ink)"/><text x="350" y="188" text-anchor="middle" font-weight="800" data-en="standard noise epsilon">표준 노이즈 ε</text><text x="350" y="215" text-anchor="middle" font-size="12">[B,d_z]</text>
<path d="M198 132 C310 132 405 140 485 178" fill="none" stroke="var(--viz-primary)" stroke-width="4" marker-end="url(#af)"/><path d="M198 260 C315 260 407 244 485 211" fill="none" stroke="var(--viz-primary)" stroke-width="4" marker-end="url(#af)"/><line x1="433" y1="196" x2="485" y2="196" stroke="var(--viz-primary)" stroke-width="4" marker-end="url(#af)"/>
<rect x="492" y="126" width="230" height="140" rx="3" fill="var(--viz-primary-soft)" stroke="var(--viz-primary)" stroke-width="3"/><text x="607" y="174" text-anchor="middle" font-weight="800" data-en="reparameterization">재매개변수화</text><text x="607" y="204" text-anchor="middle" data-en="scale and shift">ε를 σ로 늘리고 μ만큼 이동</text><text x="607" y="235" text-anchor="middle" font-size="12" data-en="differentiable path">곱셈·덧셈 경로는 미분 가능</text>
<line x1="726" y1="196" x2="808" y2="196" stroke="var(--viz-primary)" stroke-width="4" marker-end="url(#af)"/><rect x="814" y="145" width="186" height="102" rx="3" fill="var(--viz-orange-soft)" stroke="var(--viz-orange)" stroke-width="3"/><text x="907" y="181" text-anchor="middle" font-weight="800" data-en="latent sample z">잠재 표본 z</text><rect x="850" y="201" width="114" height="24" rx="3" fill="var(--viz-paper)" stroke="var(--viz-orange)"/><text x="907" y="218" text-anchor="middle" font-size="12">[B,d_z]</text>'''
        elif state=="decode":
            body='''<text x="30" y="34" font-weight="800" data-en="decoder expands latent vector to data shape">디코더가 작은 잠재벡터를 다시 데이터 shape으로 펼칩니다</text>
<rect x="52" y="144" width="180" height="104" rx="3" fill="var(--viz-orange-soft)" stroke="var(--viz-orange)" stroke-width="3"/><text x="142" y="181" text-anchor="middle" font-weight="800" data-en="latent sample z">잠재 표본 z</text><rect x="85" y="201" width="114" height="24" rx="3" fill="var(--viz-paper)" stroke="var(--viz-orange)"/><text x="142" y="218" text-anchor="middle" font-size="12">[B,d_z]</text>
<line x1="236" y1="196" x2="353" y2="196" stroke="var(--viz-primary)" stroke-width="4" marker-end="url(#af)"/>
<rect x="360" y="115" width="260" height="162" rx="3" fill="var(--viz-primary-soft)" stroke="var(--viz-primary)" stroke-width="3"/><text x="490" y="174" text-anchor="middle" font-weight="800" data-en="decoder">디코더(Decoder)</text><text x="490" y="205" text-anchor="middle" data-en="trainable">학습됨 · trainable</text><text x="490" y="235" text-anchor="middle" font-size="12" data-en="transpose convolution or MLP">전치합성곱층 또는 MLP</text>
<line x1="624" y1="196" x2="741" y2="196" stroke="var(--viz-primary)" stroke-width="4" marker-end="url(#af)"/>
<rect x="748" y="144" width="240" height="104" rx="3" fill="var(--viz-accent-soft)" stroke="var(--viz-accent)" stroke-width="3"/><text x="868" y="181" text-anchor="middle" font-weight="800" data-en="reconstruction x hat">복원 x̂</text><rect x="810" y="201" width="116" height="24" rx="3" fill="var(--viz-paper)" stroke="var(--viz-accent)"/><text x="868" y="218" text-anchor="middle" font-size="12">[B,1,28,28]</text>'''
        else:
            body='''<text x="30" y="34" font-weight="800" data-en="two losses update different modules">두 손실은 도착하는 모듈이 다릅니다</text>
<rect x="18" y="104" width="94" height="78" rx="3" fill="var(--viz-cream)" stroke="var(--viz-ink)"/><text x="65" y="136" text-anchor="middle" font-weight="800">x</text><text x="65" y="161" text-anchor="middle" font-size="11">[B,1,28,28]</text><line x1="115" y1="143" x2="151" y2="143" stroke="var(--viz-primary)" stroke-width="3" marker-end="url(#af)"/>
<rect x="156" y="86" width="126" height="114" rx="3" fill="var(--viz-primary-soft)" stroke="var(--viz-primary)" stroke-width="3"/><text x="219" y="130" text-anchor="middle" font-weight="800">Encoder</text><text x="219" y="158" text-anchor="middle" font-size="12">trainable</text><line x1="285" y1="143" x2="318" y2="143" stroke="var(--viz-primary)" stroke-width="3" marker-end="url(#af)"/>
<rect x="323" y="96" width="138" height="94" rx="3" fill="var(--viz-orange-soft)" stroke="var(--viz-orange)"/><text x="392" y="129" text-anchor="middle" font-weight="800">μ · log σ²</text><text x="392" y="158" text-anchor="middle" font-size="11">각 [B,d_z]</text><line x1="464" y1="143" x2="499" y2="143" stroke="var(--viz-primary)" stroke-width="3" marker-end="url(#af)"/>
<rect x="504" y="96" width="118" height="94" rx="3" fill="var(--viz-primary-soft)" stroke="var(--viz-primary)"/><text x="563" y="130" text-anchor="middle" font-weight="800" data-en="sample">샘플링</text><text x="563" y="158" text-anchor="middle">+ ε</text><line x1="625" y1="143" x2="660" y2="143" stroke="var(--viz-primary)" stroke-width="3" marker-end="url(#af)"/>
<rect x="665" y="104" width="76" height="78" rx="3" fill="var(--viz-orange-soft)" stroke="var(--viz-orange)"/><text x="703" y="136" text-anchor="middle" font-weight="800">z</text><text x="703" y="161" text-anchor="middle" font-size="11">[B,d_z]</text><line x1="744" y1="143" x2="779" y2="143" stroke="var(--viz-primary)" stroke-width="3" marker-end="url(#af)"/>
<rect x="784" y="86" width="126" height="114" rx="3" fill="var(--viz-primary-soft)" stroke="var(--viz-primary)" stroke-width="3"/><text x="847" y="130" text-anchor="middle" font-weight="800">Decoder</text><text x="847" y="158" text-anchor="middle" font-size="12">trainable</text><line x1="913" y1="143" x2="946" y2="143" stroke="var(--viz-primary)" stroke-width="3" marker-end="url(#af)"/>
<rect x="950" y="104" width="74" height="78" rx="3" fill="var(--viz-accent-soft)" stroke="var(--viz-accent)"/><text x="987" y="136" text-anchor="middle" font-weight="800">x̂</text><text x="987" y="161" text-anchor="middle" font-size="10">[B,1,28,28]</text>
<rect x="720" y="270" width="212" height="74" rx="3" fill="var(--viz-accent-soft)" stroke="var(--viz-accent)"/><text x="826" y="298" text-anchor="middle" font-weight="800" data-en="reconstruction loss">재구성 손실(x, x̂)</text><text x="826" y="325" text-anchor="middle" font-size="12" data-en="updates encoder and decoder">Encoder + Decoder 갱신</text>
<rect x="329" y="270" width="192" height="74" rx="3" fill="var(--viz-accent-soft)" stroke="var(--viz-accent)"/><text x="425" y="298" text-anchor="middle" font-weight="800" data-en="KL loss">KL 손실(μ, log σ²)</text><text x="425" y="325" text-anchor="middle" font-size="12" data-en="updates encoder only">Encoder만 갱신</text>
<path d="M930 307 C990 285 1004 230 987 188" fill="none" stroke="var(--viz-ink)" stroke-width="2" marker-end="url(#ai)"/><path d="M720 306 C650 306 530 238 847 207" fill="none" stroke="var(--viz-accent)" stroke-width="3" stroke-dasharray="8 6" marker-end="url(#ag)"/><path d="M720 327 C580 385 270 385 219 207" fill="none" stroke="var(--viz-accent)" stroke-width="3" stroke-dasharray="8 6" marker-end="url(#ag)"/><path d="M425 267 C382 238 299 231 219 207" fill="none" stroke="var(--viz-accent)" stroke-width="3" stroke-dasharray="8 6" marker-end="url(#ag)"/>'''
        return f'<svg {common}>{_direct_defs()}{legend}{body}</svg>'
    if viz_id=="gan-two-player-states":
        if state=="generator":
            body='''<text x="30" y="34" font-weight="800" data-en="G step generator trainable discriminator frozen">G-step · 생성자는 학습하고 판별자는 계산만 합니다</text>
<rect x="25" y="145" width="135" height="92" rx="3" fill="var(--viz-orange-soft)" stroke="var(--viz-orange)"/><text x="92" y="177" text-anchor="middle" font-weight="800" data-en="noise z">노이즈 z</text><text x="92" y="204" text-anchor="middle" font-size="12">[B,d_z]</text><line x1="163" y1="191" x2="223" y2="191" stroke="var(--viz-primary)" stroke-width="4" marker-end="url(#af)"/>
<rect x="230" y="122" width="180" height="138" rx="3" fill="var(--viz-primary-soft)" stroke="var(--viz-primary)" stroke-width="4"/><text x="320" y="170" text-anchor="middle" font-weight="800" data-en="generator G">생성자 G</text><text x="320" y="201" text-anchor="middle" data-en="trainable solid border">학습됨 · 실선 테두리</text><line x1="413" y1="191" x2="474" y2="191" stroke="var(--viz-primary)" stroke-width="4" marker-end="url(#af)"/>
<rect x="481" y="145" width="155" height="92" rx="3" fill="var(--viz-cream)" stroke="var(--viz-ink)"/><text x="558" y="177" text-anchor="middle" font-weight="800" data-en="fake image">가짜 fake</text><text x="558" y="204" text-anchor="middle" font-size="12">[B,C,H,W]</text><line x1="639" y1="191" x2="700" y2="191" stroke="var(--viz-primary)" stroke-width="4" marker-end="url(#af)"/>
<rect x="707" y="122" width="180" height="138" rx="3" fill="var(--viz-cream)" stroke="var(--viz-faint)" stroke-width="3" stroke-dasharray="8 6"/><text x="797" y="170" text-anchor="middle" font-weight="800" fill="var(--viz-muted)" data-en="discriminator D">판별자 D</text><text x="797" y="201" text-anchor="middle" fill="var(--viz-muted)" data-en="frozen dashed border">고정됨 · 옅은 점선</text><line x1="890" y1="191" x2="936" y2="191" stroke="var(--viz-primary)" stroke-width="4" marker-end="url(#af)"/>
<rect x="942" y="151" width="82" height="80" rx="3" fill="var(--viz-accent-soft)" stroke="var(--viz-accent)"/><text x="983" y="181" text-anchor="middle" font-weight="800">D(fake)</text><text x="983" y="207" text-anchor="middle" font-size="12">[B,1]</text><path d="M982 235 C950 330 625 342 323 268" fill="none" stroke="var(--viz-accent)" stroke-width="3" stroke-dasharray="8 6" marker-end="url(#ag)"/><text x="660" y="353" text-anchor="middle" fill="var(--viz-accent)" data-en="gradient crosses frozen D and updates G">기울기는 고정 D를 통과해 G만 갱신</text>'''
        elif state=="discriminator":
            body='''<text x="30" y="34" font-weight="800" data-en="D step discriminator trainable generator frozen">D-step · 생성자는 고정하고 판별자만 학습합니다</text>
<rect x="25" y="84" width="130" height="74" rx="3" fill="var(--viz-cream)" stroke="var(--viz-ink)"/><text x="90" y="113" text-anchor="middle" font-weight="800" data-en="real image">진짜 real</text><text x="90" y="139" text-anchor="middle" font-size="12">[B,C,H,W]</text>
<rect x="25" y="248" width="130" height="74" rx="3" fill="var(--viz-orange-soft)" stroke="var(--viz-orange)"/><text x="90" y="277" text-anchor="middle" font-weight="800">z</text><text x="90" y="303" text-anchor="middle" font-size="12">[B,d_z]</text><line x1="158" y1="285" x2="211" y2="285" stroke="var(--viz-primary)" stroke-width="3" marker-end="url(#af)"/>
<rect x="218" y="230" width="150" height="110" rx="3" fill="var(--viz-cream)" stroke="var(--viz-faint)" stroke-width="3" stroke-dasharray="8 6"/><text x="293" y="268" text-anchor="middle" font-weight="800" fill="var(--viz-muted)">G</text><text x="293" y="295" text-anchor="middle" fill="var(--viz-muted)" data-en="frozen">고정됨</text><line x1="371" y1="285" x2="424" y2="285" stroke="var(--viz-primary)" stroke-width="3" marker-end="url(#af)"/>
<rect x="431" y="248" width="150" height="74" rx="3" fill="var(--viz-cream)" stroke="var(--viz-ink)"/><text x="506" y="277" text-anchor="middle" font-weight="800" data-en="fake image">가짜 fake</text><text x="506" y="303" text-anchor="middle" font-size="12">[B,C,H,W]</text>
<path d="M158 121 C320 121 510 153 639 183" fill="none" stroke="var(--viz-primary)" stroke-width="4" marker-end="url(#af)"/><path d="M584 285 C615 285 620 239 639 218" fill="none" stroke="var(--viz-primary)" stroke-width="4" marker-end="url(#af)"/>
<rect x="646" y="139" width="180" height="128" rx="3" fill="var(--viz-primary-soft)" stroke="var(--viz-primary)" stroke-width="4"/><text x="736" y="183" text-anchor="middle" font-weight="800">판별자 D</text><text x="736" y="213" text-anchor="middle" data-en="trainable">학습됨</text><text x="736" y="241" text-anchor="middle" font-size="12">real/fake 두 경로 공유</text><line x1="829" y1="185" x2="886" y2="145" stroke="var(--viz-primary)" stroke-width="3" marker-end="url(#af)"/><line x1="829" y1="220" x2="886" y2="263" stroke="var(--viz-primary)" stroke-width="3" marker-end="url(#af)"/>
<rect x="893" y="75" width="130" height="68" rx="3" fill="var(--viz-accent-soft)" stroke="var(--viz-accent)"/><text x="958" y="102" text-anchor="middle">D(real)</text><text x="958" y="126" text-anchor="middle" font-size="12">[B,1] → 1</text><rect x="893" y="205" width="130" height="68" rx="3" fill="var(--viz-accent-soft)" stroke="var(--viz-accent)"/><text x="958" y="232" text-anchor="middle">D(fake)</text><text x="958" y="256" text-anchor="middle" font-size="12">[B,1] → 0</text>
<path d="M958 146 C958 278 906 292 878 310" fill="none" stroke="var(--viz-ink)" stroke-width="2" marker-end="url(#ai)"/><path d="M958 276 C944 296 922 303 902 312" fill="none" stroke="var(--viz-ink)" stroke-width="2" marker-end="url(#ai)"/>
<rect x="755" y="314" width="250" height="62" rx="3" fill="var(--viz-accent-soft)" stroke="var(--viz-accent)"/><text x="880" y="339" text-anchor="middle" font-weight="800" data-en="combined D loss">D 손실 = real 항 + fake 항</text><text x="880" y="361" text-anchor="middle" font-size="12">두 항이 함께 D를 학습</text><path d="M752 345 C707 345 690 306 718 273" fill="none" stroke="var(--viz-accent)" stroke-width="3" stroke-dasharray="8 6" marker-end="url(#ag)"/>'''
        else:
            body='''<text x="30" y="34" font-weight="800" data-en="alternate D step and G step">D-step과 G-step을 번갈아 반복합니다</text>
<rect x="25" y="70" width="990" height="132" rx="3" fill="var(--viz-cream)" stroke="var(--viz-hairline)"/><text x="48" y="101" font-weight="800" data-en="D step">1 · D-step</text><text x="48" y="128" font-size="12" data-en="G frozen D trainable">G 고정(점선) · D 학습(실선)</text><rect x="270" y="93" width="135" height="78" rx="3" fill="var(--viz-cream)" stroke="var(--viz-faint)" stroke-width="3" stroke-dasharray="8 6"/><text x="337" y="126" text-anchor="middle">G · frozen</text><text x="337" y="151" text-anchor="middle" font-size="11">fake [B,C,H,W]</text><line x1="408" y1="132" x2="521" y2="132" stroke="var(--viz-primary)" stroke-width="3" marker-end="url(#af)"/><rect x="528" y="83" width="160" height="98" rx="3" fill="var(--viz-primary-soft)" stroke="var(--viz-primary)" stroke-width="4"/><text x="608" y="123" text-anchor="middle">D · trainable</text><text x="608" y="151" text-anchor="middle" font-size="11">출력 [B,1]</text><path d="M850 151 C805 182 744 180 691 158" fill="none" stroke="var(--viz-accent)" stroke-width="3" stroke-dasharray="8 6" marker-end="url(#ag)"/><text x="855" y="130" data-en="D loss gradient">D 손실 기울기</text>
<rect x="25" y="226" width="990" height="132" rx="3" fill="var(--viz-cream)" stroke="var(--viz-hairline)"/><text x="48" y="257" font-weight="800" data-en="G step">2 · G-step</text><text x="48" y="284" font-size="12" data-en="G trainable D frozen">G 학습(실선) · D 고정(점선)</text><rect x="270" y="249" width="135" height="78" rx="3" fill="var(--viz-primary-soft)" stroke="var(--viz-primary)" stroke-width="4"/><text x="337" y="282" text-anchor="middle">G · trainable</text><text x="337" y="307" text-anchor="middle" font-size="11">fake [B,C,H,W]</text><line x1="408" y1="288" x2="521" y2="288" stroke="var(--viz-primary)" stroke-width="3" marker-end="url(#af)"/><rect x="528" y="239" width="160" height="98" rx="3" fill="var(--viz-cream)" stroke="var(--viz-faint)" stroke-width="3" stroke-dasharray="8 6"/><text x="608" y="279" text-anchor="middle" fill="var(--viz-muted)">D · frozen</text><text x="608" y="307" text-anchor="middle" font-size="11">출력 [B,1]</text><path d="M850 307 C760 377 509 374 340 334" fill="none" stroke="var(--viz-accent)" stroke-width="3" stroke-dasharray="8 6" marker-end="url(#ag)"/><text x="855" y="286" data-en="G loss gradient through D">D를 통과한 G 손실 기울기</text>'''
        return f'<svg {common}>{_direct_defs()}{legend}{body}</svg>'
    if viz_id=="diffusion-denoiser-train-sample":
        if state=="train":
            body='''<text x="30" y="34" font-weight="800" data-en="training predicts the added noise">학습 · 모델이 정답 노이즈 ε를 맞힙니다</text>
<rect x="20" y="76" width="135" height="76" rx="3" fill="var(--viz-cream)" stroke="var(--viz-ink)"/><text x="87" y="105" text-anchor="middle" font-weight="800" data-en="clean data x0">원본 x₀</text><text x="87" y="132" text-anchor="middle" font-size="11">[B,C,H,W]</text><rect x="20" y="177" width="135" height="76" rx="3" fill="var(--viz-orange-soft)" stroke="var(--viz-orange)"/><text x="87" y="206" text-anchor="middle" font-weight="800" data-en="noise epsilon">노이즈 ε</text><text x="87" y="233" text-anchor="middle" font-size="11">[B,C,H,W]</text><rect x="20" y="278" width="135" height="62" rx="3" fill="var(--viz-cream)" stroke="var(--viz-ink)"/><text x="87" y="305" text-anchor="middle" font-weight="800">시간 t</text><text x="87" y="329" text-anchor="middle" font-size="11">[B]</text>
<path d="M158 114 C190 114 206 159 229 176" fill="none" stroke="var(--viz-primary)" stroke-width="3" marker-end="url(#af)"/><line x1="158" y1="215" x2="225" y2="202" stroke="var(--viz-primary)" stroke-width="3" marker-end="url(#af)"/><path d="M158 309 C199 309 206 235 229 220" fill="none" stroke="var(--viz-primary)" stroke-width="3" marker-end="url(#af)"/>
<rect x="234" y="143" width="165" height="105" rx="3" fill="var(--viz-primary-soft)" stroke="var(--viz-primary)"/><text x="316" y="181" text-anchor="middle" font-weight="800" data-en="forward noising">forward 혼합</text><text x="316" y="209" text-anchor="middle" font-size="12" data-en="make x t">xₜ 만들기</text><line x1="402" y1="195" x2="457" y2="195" stroke="var(--viz-primary)" stroke-width="4" marker-end="url(#af)"/>
<rect x="464" y="151" width="135" height="88" rx="3" fill="var(--viz-orange-soft)" stroke="var(--viz-orange)"/><text x="531" y="183" text-anchor="middle" font-weight="800">xₜ</text><text x="531" y="212" text-anchor="middle" font-size="11">[B,C,H,W]</text><rect x="464" y="278" width="135" height="62" rx="3" fill="var(--viz-cream)" stroke="var(--viz-ink)"/><text x="531" y="305" text-anchor="middle" font-weight="800" data-en="text condition optional">텍스트 조건(선택)</text><text x="531" y="329" text-anchor="middle" font-size="11">[B,T,d]</text>
<line x1="602" y1="195" x2="651" y2="195" stroke="var(--viz-primary)" stroke-width="4" marker-end="url(#af)"/><path d="M602 309 C632 309 631 252 651 233" fill="none" stroke="var(--viz-primary)" stroke-width="3" marker-end="url(#af)"/><path d="M158 324 C332 385 565 382 680 269" fill="none" stroke="var(--viz-primary)" stroke-width="3" marker-end="url(#af)"/><text x="390" y="378" text-anchor="middle" font-size="12" data-en="time condition also enters U Net">시간 t도 U-Net 조건으로 입력</text>
<rect x="658" y="126" width="185" height="138" rx="3" fill="var(--viz-primary-soft)" stroke="var(--viz-primary)" stroke-width="4"/><text x="750" y="169" text-anchor="middle" font-weight="800" data-en="denoiser U Net">노이즈 제거기 U-Net</text><text x="750" y="199" text-anchor="middle">εθ(xₜ,t,조건)</text><text x="750" y="228" text-anchor="middle" font-size="12" data-en="trainable">학습됨 · trainable</text><line x1="846" y1="195" x2="886" y2="195" stroke="var(--viz-primary)" stroke-width="4" marker-end="url(#af)"/>
<rect x="893" y="151" width="130" height="88" rx="3" fill="var(--viz-accent-soft)" stroke="var(--viz-accent)"/><text x="958" y="183" text-anchor="middle" font-weight="800" data-en="predicted noise">예측 ε̂</text><text x="958" y="212" text-anchor="middle" font-size="11">[B,C,H,W]</text><rect x="865" y="302" width="158" height="66" rx="3" fill="var(--viz-accent-soft)" stroke="var(--viz-accent)"/><text x="944" y="329" text-anchor="middle" font-weight="800">MSE(ε, ε̂)</text><text x="944" y="353" text-anchor="middle" font-size="11">평균제곱오차</text><path d="M958 242 L958 295" fill="none" stroke="var(--viz-ink)" stroke-width="2" marker-end="url(#ai)"/><path d="M864 337 C810 392 722 368 744 271" fill="none" stroke="var(--viz-accent)" stroke-width="3" stroke-dasharray="8 6" marker-end="url(#ag)"/><text x="713" y="392" text-anchor="middle" fill="var(--viz-accent)" data-en="backward updates denoiser">backward가 U-Net을 갱신</text>'''
        else:
            body='''<text x="30" y="34" font-weight="800" data-en="sampling repeatedly predicts and removes noise">샘플링 · 예측과 sampler 갱신을 여러 번 반복합니다</text>
<rect x="25" y="145" width="150" height="92" rx="3" fill="var(--viz-orange-soft)" stroke="var(--viz-orange)"/><text x="100" y="178" text-anchor="middle" font-weight="800">xₜ</text><text x="100" y="207" text-anchor="middle" font-size="11">[B,C,H,W]</text><rect x="25" y="273" width="150" height="62" rx="3" fill="var(--viz-cream)" stroke="var(--viz-ink)"/><text x="100" y="300" text-anchor="middle" font-weight="800" data-en="time and text condition">t + 텍스트 조건</text><text x="100" y="324" text-anchor="middle" font-size="11">[B] + [B,T,d]</text><line x1="178" y1="191" x2="262" y2="191" stroke="var(--viz-primary)" stroke-width="4" marker-end="url(#af)"/><path d="M178 304 C225 304 230 237 262 220" fill="none" stroke="var(--viz-primary)" stroke-width="3" marker-end="url(#af)"/>
<rect x="269" y="124" width="220" height="134" rx="3" fill="var(--viz-cream)" stroke="var(--viz-faint)" stroke-width="3" stroke-dasharray="8 6"/><text x="379" y="166" text-anchor="middle" font-weight="800" data-en="trained denoiser U Net">학습된 U-Net</text><text x="379" y="196" text-anchor="middle">εθ(xₜ,t,조건)</text><text x="379" y="226" text-anchor="middle" font-size="12" data-en="weights frozen at inference">추론 중 가중치 고정</text><line x1="492" y1="191" x2="552" y2="191" stroke="var(--viz-primary)" stroke-width="4" marker-end="url(#af)"/>
<rect x="559" y="145" width="150" height="92" rx="3" fill="var(--viz-accent-soft)" stroke="var(--viz-accent)"/><text x="634" y="178" text-anchor="middle" font-weight="800" data-en="predicted noise">예측 ε̂</text><text x="634" y="207" text-anchor="middle" font-size="11">[B,C,H,W]</text><line x1="712" y1="191" x2="772" y2="191" stroke="var(--viz-primary)" stroke-width="4" marker-end="url(#af)"/>
<rect x="779" y="124" width="170" height="134" rx="3" fill="var(--viz-primary-soft)" stroke="var(--viz-primary)" stroke-width="3"/><text x="864" y="166" text-anchor="middle" font-weight="800" data-en="sampler">sampler</text><text x="864" y="196" text-anchor="middle" data-en="compute one cleaner state">한 단계 갱신</text><text x="864" y="226" text-anchor="middle" font-size="12">DDPM · DDIM 등</text><line x1="952" y1="191" x2="982" y2="191" stroke="var(--viz-primary)" stroke-width="4" marker-end="url(#af)"/>
<rect x="958" y="273" width="66" height="76" rx="3" fill="var(--viz-accent-soft)" stroke="var(--viz-accent)"/><text x="991" y="302" text-anchor="middle" font-weight="800">xₜ₋₁</text><text x="991" y="329" text-anchor="middle" font-size="9">[B,C,H,W]</text><path d="M990 270 C1015 80 143 69 100 137" fill="none" stroke="var(--viz-ink)" stroke-width="2" stroke-dasharray="7 5" marker-end="url(#ai)"/><text x="515" y="72" text-anchor="middle" data-en="repeat until t equals zero">t=0이 될 때까지 반복 · x_T noise → x₀ sample</text>'''
        return f'<svg {common}>{_direct_defs()}{legend}{body}</svg>'
    if viz_id=="generative-common-map":
        headers_train=[("출발 입력","starting input"),("핵심 모듈","core module"),("중간표현·출력","intermediate or output"),("학습 신호","training signal")]
        headers_gen=[("출발 입력","starting input"),("핵심 모듈","core module"),("생성 출력","generated output"),("생성 진행","generation process")]
        rows_train=[("VAE","data","x [B,C,H,W]","Encoder → μ/logσ² → z → Decoder","x̂ [B,C,H,W]","재구성 + KL"),("GAN","mixed","real x + latent z","Generator + Discriminator","D(real), D(fake) [B,1]","적대적 손실"),("Diffusion","mixed","x₀ + noise ε + t","Denoiser U-Net","ε̂ [B,C,H,W]","MSE(ε, ε̂)"),("Autoregressive","data","tokens x&lt;t [B,T]","Transformer","p(next token) [B,V]","next-token CE")]
        rows_gen=[("VAE","latent","z ~ N(0,I) [B,d_z]","Decoder","x̂ [B,C,H,W]","1회 forward"),("GAN","latent","z ~ p(z) [B,d_z]","Generator","fake [B,C,H,W]","1회 forward"),("Diffusion","latent","x_T noise [B,C,H,W]","U-Net + sampler","x₀ [B,C,H,W]","반복: T → 0"),("Autoregressive","data","prompt tokens [B,T]","Transformer + sampler","token sequence","토큰 1개씩 반복")]
        headers=headers_train if state=="train-map" else headers_gen
        rows=rows_train if state=="train-map" else rows_gen
        parts=[f'<svg {common}>{_direct_defs()}','<text x="24" y="30" font-weight="800" data-en="compare four generative architectures">네 생성 구조를 같은 질문으로 비교합니다</text>']
        xs=[145,350,610,850]; widths=[190,235,215,170]
        parts.append('<rect x="18" y="48" width="1004" height="54" rx="3" fill="var(--viz-ink)"/>')
        parts.append('<text x="73" y="80" text-anchor="middle" fill="var(--viz-paper)" font-weight="800" data-en="model">모델</text>')
        for x,(ko,en) in zip(xs,headers): parts.append(f'<text x="{x+widths[headers.index((ko,en))]/2:.0f}" y="80" text-anchor="middle" fill="var(--viz-paper)" font-weight="800" data-en="{en}">{ko}</text>')
        ys=[112,214,316,418]
        for i,(name,input_kind,a,b,c,d) in enumerate(rows):
            y=ys[i]; bg='var(--viz-cream)' if i%2==0 else 'var(--viz-paper)'
            parts.append(f'<rect x="18" y="{y}" width="1004" height="90" rx="3" fill="{bg}" stroke="var(--viz-hairline)"/>')
            parts.append(f'<rect x="31" y="{y+16}" width="88" height="58" rx="3" fill="var(--viz-primary-soft)" stroke="var(--viz-primary)"/><text x="75" y="{y+51}" text-anchor="middle" font-weight="800">{name}</text>')
            vals=[a,b,c,d]
            for j,(x,w,val) in enumerate(zip(xs,widths,vals)):
                if j==0:
                    fill='var(--viz-orange-soft)' if input_kind=="latent" else 'var(--viz-paper)'
                    stroke='var(--viz-orange)' if input_kind in ("latent","mixed") else 'var(--viz-ink)'
                elif j==1: fill,stroke='var(--viz-primary-soft)','var(--viz-primary)'
                elif j==2: fill,stroke='var(--viz-accent-soft)','var(--viz-accent)'
                else: fill,stroke='var(--viz-paper)','var(--viz-accent)'
                parts.append(f'<rect x="{x}" y="{y+14}" width="{w}" height="62" rx="3" fill="{fill}" stroke="{stroke}"/><text x="{x+w/2:.0f}" y="{y+42}" text-anchor="middle" font-size="12">{val}</text>')
                if j==0 and input_kind=="mixed": parts.append(f'<rect x="{x}" y="{y+14}" width="8" height="62" fill="var(--viz-orange)" data-en="orange stripe means latent or noise input"/>')
                if j<3: parts.append(f'<line x1="{x+w+3}" y1="{y+45}" x2="{xs[j+1]-7}" y2="{y+45}" stroke="var(--viz-primary)" stroke-width="2" marker-end="url(#af)"/>')
        parts.append('</svg>')
        return ''.join(parts)
    # modality-shapes
    return f'''<svg {common}><g font-size="14"><rect x="18" y="28" width="315" height="100" rx="3" fill="var(--viz-cream)" stroke="var(--viz-hairline)"/><text x="38" y="55" data-en="TEXT token sequence">TEXT · 토큰열 (L,)</text><text x="50" y="92">[오늘][날씨][가]</text>
<rect x="387" y="28" width="315" height="100" rx="3" fill="var(--viz-cream)" stroke="var(--viz-hairline)"/><text x="407" y="55" data-en="IMAGE pixel grid">IMAGE · 픽셀 격자 (H,W)</text><g fill="var(--viz-primary-soft)" stroke="var(--viz-primary)"><rect x="470" y="72" width="24" height="24"/><rect x="494" y="72" width="24" height="24"/><rect x="518" y="72" width="24" height="24"/><rect x="542" y="72" width="24" height="24"/></g>
<rect x="18" y="166" width="315" height="100" rx="3" fill="var(--viz-cream)" stroke="var(--viz-hairline)"/><text x="38" y="193" data-en="AUDIO waveform">AUDIO · 파형 (T,)</text><polyline points="45,230 80,205 115,245 150,210 185,238 220,215 285,230" fill="none" stroke="var(--viz-primary)" stroke-width="3"/>
<rect x="387" y="166" width="315" height="100" rx="3" fill="var(--viz-cream)" stroke="var(--viz-hairline)"/><text x="407" y="193" data-en="VIDEO frame stack">VIDEO · 프레임 스택 (T,H,W)</text><rect x="490" y="215" width="90" height="38" fill="var(--viz-primary-soft)" stroke="var(--viz-primary)"/><rect x="505" y="205" width="90" height="38" fill="var(--viz-paper)" stroke="var(--viz-primary)"/><rect x="520" y="195" width="90" height="38" fill="var(--viz-primary-soft)" stroke="var(--viz-primary)"/></g></svg>'''


def _mobile_box(x,y,w,h,title,sub,kind="data",dash=False):
    colors={"data":("var(--viz-paper)","var(--viz-ink)"),"latent":("var(--viz-orange-soft)","var(--viz-orange)"),
            "module":("var(--viz-primary-soft)","var(--viz-primary)"),"output":("var(--viz-accent-soft)","var(--viz-accent)"),
            "frozen":("var(--viz-cream)","var(--viz-faint)"),"loss":("var(--viz-accent-soft)","var(--viz-accent)")}
    fill,stroke=colors[kind]; dashed=' stroke-dasharray="7 5"' if dash else ""
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="3" fill="{fill}" stroke="{stroke}" stroke-width="2"{dashed}/>'
            f'<text x="{x+w/2}" y="{y+26}" text-anchor="middle" font-weight="800">{title}</text>'
            f'<text x="{x+w/2}" y="{y+49}" text-anchor="middle" font-size="11">{sub}</text>')


def _mobile_arrow(x1,y1,x2,y2,gradient=False):
    color="var(--viz-accent)" if gradient else "var(--viz-primary)"
    dash=' stroke-dasharray="7 5"' if gradient else ""
    marker="ag" if gradient else "af"
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="3"{dash} marker-end="url(#{marker})"/>'


def _direct_mobile_svg(viz_id,state):
    dims={"vae-pipeline-states":"360 650","gan-two-player-states":"360 650",
          "diffusion-denoiser-train-sample":"360 760","generative-common-map":"360 880"}
    common=f'class="mobile-viz" role="img" aria-label="{html.escape(state)} 모바일 세로 구조" viewBox="0 0 {dims[viz_id]}"'
    if viz_id=="vae-pipeline-states":
        p=[f'<svg {common}>{_direct_defs()}<g font-size="13">']
        if state=="encode":
            p+=['<text x="18" y="28" font-weight="800" data-en="encoding">1 · 인코딩</text>',
                _mobile_box(70,55,220,72,"입력 x","[B,1,28,28]","data"),_mobile_arrow(180,130,180,165),
                _mobile_box(70,170,220,82,"Encoder","trainable · 실선","module"),
                '<path d="M180 255 L180 285 M180 285 L90 315 M180 285 L270 315" fill="none" stroke="var(--viz-primary)" stroke-width="3"/>',
                _mobile_box(18,320,150,76,"평균 μ","[B,d_z]","latent"),_mobile_box(192,320,150,76,"log σ²","[B,d_z]","latent"),
                '<rect x="30" y="450" width="300" height="82" rx="3" fill="var(--viz-cream)" stroke="var(--viz-hairline)"/><text x="180" y="481" text-anchor="middle" font-weight="800" data-en="two parameter tensors">두 파라미터 텐서</text><text x="180" y="507" text-anchor="middle">점이 아니라 분포의 위치·폭</text>']
        elif state=="sample":
            p+=['<text x="18" y="28" font-weight="800" data-en="sampling">2 · 샘플링</text>',
                _mobile_box(18,55,150,70,"μ","[B,d_z]","latent"),_mobile_box(192,55,150,70,"log σ²","[B,d_z]","latent"),
                _mobile_box(70,165,220,70,"표준 노이즈 ε","[B,d_z]","data"),
                '<path d="M93 128 C93 260 134 265 150 285 M267 128 C267 260 226 265 210 285" fill="none" stroke="var(--viz-primary)" stroke-width="3" marker-end="url(#af)"/>',
                _mobile_arrow(180,238,180,282),_mobile_box(45,290,270,90,"재매개변수화","ε를 σ로 늘리고 μ만큼 이동","module"),
                _mobile_arrow(180,383,180,422),_mobile_box(70,430,220,72,"잠재 표본 z","[B,d_z]","latent"),
                '<text x="180" y="550" text-anchor="middle" data-en="differentiable multiply and add path">곱셈·덧셈 경로는 미분 가능합니다</text>']
        elif state=="decode":
            p+=['<text x="18" y="28" font-weight="800" data-en="decoding">3 · 디코딩</text>',
                _mobile_box(70,70,220,75,"잠재 표본 z","[B,d_z]","latent"),_mobile_arrow(180,148,180,202),
                _mobile_box(45,210,270,100,"Decoder","trainable · 잠재→데이터 shape","module"),_mobile_arrow(180,313,180,367),
                _mobile_box(55,375,250,82,"복원 x̂","[B,1,28,28]","output"),
                '<rect x="35" y="510" width="290" height="76" rx="3" fill="var(--viz-cream)" stroke="var(--viz-hairline)"/><text x="180" y="540" text-anchor="middle" font-weight="800" data-en="expand latent to image">작은 z를 이미지 shape으로 펼침</text><text x="180" y="565" text-anchor="middle">출력은 원본과 같은 축을 가집니다</text>']
        else:
            p+=['<text x="18" y="28" font-weight="800" data-en="training feedback">4 · 학습 피드백</text>',
                _mobile_box(18,52,90,66,"x","[B,1,28,28]","data"),_mobile_box(135,52,90,66,"Encoder","trainable","module"),_mobile_box(252,52,90,66,"μ/logσ²","[B,d_z]","latent"),
                _mobile_arrow(110,85,132,85),_mobile_arrow(228,85,249,85),
                _mobile_box(18,158,90,66,"z","[B,d_z]","latent"),_mobile_box(135,158,90,66,"Decoder","trainable","module"),_mobile_box(252,158,90,66,"x̂","[B,1,28,28]","output"),
                _mobile_arrow(110,191,132,191),_mobile_arrow(228,191,249,191),
                _mobile_box(30,300,300,82,"재구성 손실(x,x̂)","Encoder + Decoder 갱신","loss"),
                '<path d="M180 297 C180 260 180 245 180 228 M70 297 C35 255 70 150 175 122" fill="none" stroke="var(--viz-accent)" stroke-width="3" stroke-dasharray="7 5" marker-end="url(#ag)"/>',
                _mobile_box(30,435,300,82,"KL 손실(μ,logσ²)","Encoder만 갱신","loss"),
                '<path d="M180 432 C180 365 292 290 292 122 M170 432 C110 355 105 210 170 122" fill="none" stroke="var(--viz-accent)" stroke-width="3" stroke-dasharray="7 5" marker-end="url(#ag)"/>',
                '<text x="180" y="565" text-anchor="middle" fill="var(--viz-accent)" data-en="dashed arrows show gradient destinations">점선의 도착점이 실제 갱신 모듈입니다</text>']
        return ''.join(p)+'</g></svg>'
    if viz_id=="gan-two-player-states":
        p=[f'<svg {common}>{_direct_defs()}<g font-size="13">']
        if state=="generator":
            p+=['<text x="18" y="28" font-weight="800">G-step · G만 학습</text>',_mobile_box(70,52,220,68,"노이즈 z","[B,d_z]","latent"),_mobile_arrow(180,123,180,155),
                _mobile_box(60,162,240,78,"Generator G","trainable · 실선","module"),_mobile_arrow(180,243,180,275),
                _mobile_box(70,282,220,68,"fake","[B,C,H,W]","data"),_mobile_arrow(180,353,180,385),
                _mobile_box(60,392,240,78,"Discriminator D","frozen · 옅은 점선","frozen",True),_mobile_arrow(180,473,180,505),
                _mobile_box(85,512,190,66,"D(fake)","[B,1]","output"),
                '<path d="M80 545 C18 545 18 205 55 205" fill="none" stroke="var(--viz-accent)" stroke-width="3" stroke-dasharray="7 5" marker-end="url(#ag)"/><text x="180" y="620" text-anchor="middle" fill="var(--viz-accent)">D를 통과한 기울기가 G를 갱신</text>']
        elif state=="discriminator":
            p+=['<text x="18" y="28" font-weight="800">D-step · D만 학습</text>',_mobile_box(18,55,150,68,"real","[B,C,H,W]","data"),_mobile_box(192,55,150,68,"fake","[B,C,H,W]","data"),
                '<path d="M93 126 C93 190 145 195 160 215 M267 126 C267 190 215 195 200 215" fill="none" stroke="var(--viz-primary)" stroke-width="3" marker-end="url(#af)"/>',
                _mobile_box(60,222,240,82,"Discriminator D","trainable · 두 경로 공유","module"),
                '<path d="M180 307 L180 330 M180 330 L93 350 M180 330 L267 350" fill="none" stroke="var(--viz-primary)" stroke-width="3"/>',
                _mobile_box(18,355,150,68,"D(real) → 1","[B,1]","output"),_mobile_box(192,355,150,68,"D(fake) → 0","[B,1]","output"),
                '<path d="M93 426 C93 460 130 470 155 485 M267 426 C267 460 230 470 205 485" fill="none" stroke="var(--viz-ink)" stroke-width="2" marker-end="url(#ai)"/>',
                _mobile_box(35,492,290,78,"D 손실 = real 항 + fake 항","두 항이 함께 D를 학습","loss"),
                '<path d="M180 489 C180 455 180 365 180 310" fill="none" stroke="var(--viz-accent)" stroke-width="3" stroke-dasharray="7 5" marker-end="url(#ag)"/>']
        else:
            p+=['<text x="18" y="28" font-weight="800">D-step ↔ G-step 반복</text>',
                '<rect x="20" y="60" width="320" height="220" rx="3" fill="var(--viz-cream)" stroke="var(--viz-hairline)"/><text x="38" y="91" font-weight="800">1 · D-step</text>',
                _mobile_box(38,112,125,68,"G","frozen · 점선","frozen",True),_mobile_box(197,112,125,68,"D","trainable · 실선","module"),_mobile_arrow(166,146,194,146),
                '<text x="180" y="220" text-anchor="middle">real/fake 두 항 → D 손실</text><text x="180" y="248" text-anchor="middle" fill="var(--viz-accent)">gradient는 D에서 끝남</text>',
                '<rect x="20" y="310" width="320" height="220" rx="3" fill="var(--viz-cream)" stroke="var(--viz-hairline)"/><text x="38" y="341" font-weight="800">2 · G-step</text>',
                _mobile_box(38,362,125,68,"G","trainable · 실선","module"),_mobile_box(197,362,125,68,"D","frozen · 점선","frozen",True),_mobile_arrow(166,396,194,396),
                '<text x="180" y="470" text-anchor="middle">G 손실은 고정 D를 통과</text><text x="180" y="498" text-anchor="middle" fill="var(--viz-accent)">gradient는 G에서 끝남</text>',
                '<path d="M318 550 C318 610 42 610 42 535" fill="none" stroke="var(--viz-ink)" stroke-width="2" stroke-dasharray="7 5" marker-end="url(#ai)"/><text x="180" y="625" text-anchor="middle">두 step을 번갈아 반복</text>']
        return ''.join(p)+'</g></svg>'
    if viz_id=="diffusion-denoiser-train-sample":
        p=[f'<svg {common}>{_direct_defs()}<g font-size="13">']
        if state=="train":
            p+=['<text x="18" y="28" font-weight="800">학습 · 정답 노이즈 맞히기</text>',
                _mobile_box(12,55,104,68,"원본 x₀","[B,C,H,W]","data"),_mobile_box(128,55,104,68,"노이즈 ε","[B,C,H,W]","latent"),_mobile_box(244,55,104,68,"시간 t","[B]","data"),
                '<path d="M64 126 C64 160 130 166 155 180 M180 126 L180 176 M296 126 C296 160 230 166 205 180" fill="none" stroke="var(--viz-primary)" stroke-width="3" marker-end="url(#af)"/>',
                _mobile_box(55,185,250,78,"forward 혼합","xₜ 만들기","module"),_mobile_arrow(180,266,180,300),
                _mobile_box(70,307,220,68,"xₜ","[B,C,H,W]","latent"),
                _mobile_box(18,405,150,68,"시간 t","[B]","data"),_mobile_box(192,405,150,68,"텍스트 조건(선택)","[B,T,d]","data"),
                '<path d="M180 378 L180 524" fill="none" stroke="var(--viz-primary)" stroke-width="3" marker-end="url(#af)"/><path d="M93 476 C93 502 130 512 145 524 M267 476 C267 502 230 512 215 524" fill="none" stroke="var(--viz-primary)" stroke-width="3" marker-end="url(#af)"/>',
                _mobile_box(45,527,270,82,"노이즈 제거기 U-Net","xₜ + t + 조건 · trainable","module"),
                _mobile_box(18,647,150,68,"예측 ε̂","[B,C,H,W]","output"),_mobile_box(192,647,150,68,"MSE(ε,ε̂)","backward → U-Net","loss"),
                '<path d="M180 612 C180 630 125 635 93 644" fill="none" stroke="var(--viz-primary)" stroke-width="3" marker-end="url(#af)"/><path d="M180 126 C350 135 350 620 267 644" fill="none" stroke="var(--viz-ink)" stroke-width="2" marker-end="url(#ai)"/><path d="M171 681 L189 681" fill="none" stroke="var(--viz-ink)" stroke-width="2" marker-end="url(#ai)"/><path d="M342 681 C354 681 354 568 318 568" fill="none" stroke="var(--viz-accent)" stroke-width="3" stroke-dasharray="7 5" marker-end="url(#ag)"/>']
        else:
            p+=['<text x="18" y="28" font-weight="800">샘플링 · t=0까지 반복</text>',
                _mobile_box(70,60,220,70,"현재 xₜ","[B,C,H,W]","latent"),_mobile_box(45,160,270,70,"t + 텍스트 조건","[B] + [B,T,d]","data"),
                _mobile_arrow(180,133,180,155),_mobile_arrow(180,233,180,270),
                _mobile_box(45,278,270,82,"학습된 U-Net","가중치 고정 · ε̂ 예측","frozen",True),_mobile_arrow(180,363,180,395),
                _mobile_box(70,402,220,70,"예측 ε̂","[B,C,H,W]","output"),_mobile_arrow(180,475,180,507),
                _mobile_box(55,514,250,82,"sampler","xₜ와 ε̂로 한 단계 갱신","module"),_mobile_arrow(180,599,180,631),
                _mobile_box(70,638,220,70,"다음 xₜ₋₁","[B,C,H,W]","output"),
                '<path d="M65 674 C10 650 10 95 65 95" fill="none" stroke="var(--viz-ink)" stroke-width="2" stroke-dasharray="7 5" marker-end="url(#ai)"/><text x="180" y="742" text-anchor="middle">x_T noise → … → x₀ sample</text>']
        return ''.join(p)+'</g></svg>'
    # Common map: mobile uses four vertical cards so every label remains readable.
    headers=("학습 신호" if state=="train-map" else "생성 진행")
    rows=([("VAE","x [B,C,H,W]","Encoder → μ/logσ² → z → Decoder","x̂ [B,C,H,W]","재구성 + KL","data"),
           ("GAN","real x + latent z","Generator + Discriminator","D(real), D(fake) [B,1]","적대적 손실","mixed"),
           ("Diffusion","x₀ + noise ε + t","Denoiser U-Net","ε̂ [B,C,H,W]","MSE(ε,ε̂)","mixed"),
           ("Autoregressive","tokens x&lt;t [B,T]","Transformer","p(next token) [B,V]","next-token CE","data")]
          if state=="train-map" else
          [("VAE","z ~ N(0,I) [B,d_z]","Decoder","x̂ [B,C,H,W]","1회 forward","latent"),
           ("GAN","z ~ p(z) [B,d_z]","Generator","fake [B,C,H,W]","1회 forward","latent"),
           ("Diffusion","x_T noise [B,C,H,W]","U-Net + sampler","x₀ [B,C,H,W]","반복: T → 0","latent"),
           ("Autoregressive","prompt tokens [B,T]","Transformer + sampler","token sequence","토큰 1개씩 반복","data")])
    p=[f'<svg {common}>{_direct_defs()}<g font-size="12"><text x="18" y="28" font-weight="800">네 모델을 같은 네 칸으로 읽습니다</text>']
    for i,(name,a,b,c,d,kind) in enumerate(rows):
        y=48+i*204; p.append(f'<rect x="14" y="{y}" width="332" height="186" rx="3" fill="var(--viz-cream)" stroke="var(--viz-hairline)"/><text x="30" y="{y+27}" font-size="14" font-weight="800">{name}</text>')
        input_color="var(--viz-orange)" if kind in ("latent","mixed") else "var(--viz-ink)"
        p.extend([f'<rect x="28" y="{y+43}" width="6" height="24" fill="{input_color}"/><text x="44" y="{y+60}">입력 · {a}</text>',
                  f'<rect x="28" y="{y+76}" width="6" height="24" fill="var(--viz-primary)"/><text x="44" y="{y+93}">모듈 · {b}</text>',
                  f'<rect x="28" y="{y+109}" width="6" height="24" fill="var(--viz-accent)"/><text x="44" y="{y+126}">출력 · {c}</text>',
                  f'<rect x="28" y="{y+142}" width="6" height="24" fill="var(--viz-accent)"/><text x="44" y="{y+159}">{headers} · {d}</text>'])
        if kind=="mixed": p.append(f'<text x="320" y="{y+60}" text-anchor="end" font-size="10" fill="var(--viz-orange)">주황=latent/noise 포함</text>')
    return ''.join(p)+'</g></svg>'


def _tablet_box(x, y, w, h, title, sub, kind="data"):
    colors = {
        "data": ("var(--viz-paper)", "var(--viz-ink)"),
        "latent": ("var(--viz-orange-soft)", "var(--viz-orange)"),
        "module": ("var(--viz-primary-soft)", "var(--viz-primary)"),
        "output": ("var(--viz-accent-soft)", "var(--viz-accent)"),
        "loss": ("var(--viz-accent-soft)", "var(--viz-accent)"),
        "frozen": ("var(--viz-cream)", "var(--viz-faint)"),
    }
    fill, stroke = colors[kind]
    dash = ' stroke-dasharray="7 5"' if kind == "frozen" else ""
    return (
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="3" fill="{fill}" '
        f'stroke="{stroke}" stroke-width="2"{dash}/>'
        f'<text x="{x+w/2}" y="{y+25}" text-anchor="middle" font-weight="800">{title}</text>'
        f'<text x="{x+w/2}" y="{y+47}" text-anchor="middle" font-size="13">{sub}</text>'
    )


def _tablet_arrow(x1, y1, x2, y2, *, gradient=False):
    color = "var(--viz-accent)" if gradient else "var(--viz-primary)"
    dash = ' stroke-dasharray="7 5"' if gradient else ""
    marker = "ag" if gradient else "af"
    return (
        f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" '
        f'stroke-width="3"{dash} marker-end="url(#{marker})"/>'
    )


def _direct_tablet_svg(viz_id, state):
    """647px 안팎의 레슨 본문 폭에서 쓰는 가로형 압축 구조도."""
    tablet_ids = {
        "vae-pipeline-states",
        "gan-two-player-states",
        "diffusion-denoiser-train-sample",
    }
    if viz_id not in tablet_ids:
        return ""
    height = 360 if viz_id in {"vae-pipeline-states", "gan-two-player-states"} else 430
    common = (
        f'class="tablet-viz" role="img" aria-label="{html.escape(state)} 중간 폭 압축 구조" '
        f'viewBox="0 0 720 {height}"'
    )
    p = [f'<svg {common}>{_direct_defs()}<g font-size="14">']
    if viz_id == "vae-pipeline-states":
        if state == "encode":
            p += [
                '<text x="18" y="27" font-weight="800">인코더는 μ와 log σ², 두 파라미터 텐서를 냅니다</text>',
                _tablet_box(18, 128, 110, 68, "입력 x", "[B,1,28,28]"),
                _tablet_box(166, 108, 160, 108, "Encoder", "trainable", "module"),
                _tablet_box(374, 66, 148, 68, "평균 μ", "[B,d_z]", "latent"),
                _tablet_box(374, 190, 148, 68, "log σ²", "[B,d_z]", "latent"),
                _tablet_box(560, 111, 142, 102, "잠재분포", "위치 μ · 폭 σ"),
                _tablet_arrow(131, 162, 163, 162),
                '<path d="M329 148 C345 133 354 105 371 99 M329 176 C345 193 354 218 371 224" fill="none" stroke="var(--viz-primary)" stroke-width="3" marker-end="url(#af)"/>',
                '<path d="M525 99 C541 99 545 131 557 143 M525 224 C541 224 545 193 557 181" fill="none" stroke="var(--viz-primary)" stroke-width="3" marker-end="url(#af)"/>',
                '<text x="360" y="326" text-anchor="middle" fill="var(--viz-muted)">두 출력은 shape이 같고, 함께 잠재분포를 정합니다</text>',
            ]
        elif state == "sample":
            p += [
                '<text x="18" y="27" font-weight="800">무작위성은 ε에 두고 μ·σ로 미분 경로를 만듭니다</text>',
                _tablet_box(18, 70, 138, 66, "평균 μ", "[B,d_z]", "latent"),
                _tablet_box(18, 188, 138, 66, "log σ² → σ", "[B,d_z]", "latent"),
                _tablet_box(198, 129, 132, 66, "표준 노이즈 ε", "[B,d_z]"),
                _tablet_box(372, 103, 206, 118, "재매개변수화", "σ로 확대 · μ로 이동", "module"),
                _tablet_box(618, 129, 84, 66, "표본 z", "[B,d_z]", "latent"),
                '<path d="M159 103 C245 103 302 118 369 146 M159 221 C245 221 302 207 369 178 M333 162 L369 162" fill="none" stroke="var(--viz-primary)" stroke-width="3" marker-end="url(#af)"/>',
                _tablet_arrow(581, 162, 615, 162),
                '<text x="475" y="254" text-anchor="middle">μ와 σ까지 gradient가 흐릅니다</text>',
                '<text x="360" y="326" text-anchor="middle" fill="var(--viz-muted)">σ=퍼짐 · μ=위치 · ε=무작위성</text>',
            ]
        elif state == "decode":
            p += [
                '<text x="18" y="27" font-weight="800">디코더가 작은 잠재벡터를 데이터 shape으로 펼칩니다</text>',
                _tablet_box(36, 126, 144, 74, "잠재 표본 z", "[B,d_z]", "latent"),
                _tablet_box(250, 98, 220, 130, "Decoder", "trainable · shape 확장", "module"),
                _tablet_box(540, 126, 144, 74, "복원 x̂", "[B,1,28,28]", "output"),
                _tablet_arrow(183, 163, 247, 163),
                _tablet_arrow(473, 163, 537, 163),
                '<text x="360" y="281" text-anchor="middle">z의 특징을 픽셀 축으로 확장합니다</text>',
                '<text x="360" y="326" text-anchor="middle" fill="var(--viz-muted)">x와 x̂의 차이 → 재구성 손실</text>',
            ]
        else:
            p += [
                '<text x="18" y="27" font-weight="800">같은 forward 뒤 두 손실이 서로 다른 모듈을 갱신합니다</text>',
                '<text x="360" y="58" text-anchor="middle">shape · x,x̂ [B,1,28,28] · μ,log σ²,z [B,d_z]</text>',
                _tablet_box(18, 86, 72, 68, "x", "입력"),
                _tablet_box(110, 78, 104, 84, "Encoder", "trainable", "module"),
                _tablet_box(234, 78, 118, 84, "μ · log σ²", "parameters", "latent"),
                _tablet_box(372, 78, 102, 84, "sample → z", "latent", "module"),
                _tablet_box(494, 78, 104, 84, "Decoder", "trainable", "module"),
                _tablet_box(618, 86, 84, 68, "x̂", "복원", "output"),
                _tablet_arrow(93, 120, 107, 120),
                _tablet_arrow(217, 120, 231, 120),
                _tablet_arrow(355, 120, 369, 120),
                _tablet_arrow(477, 120, 491, 120),
                _tablet_arrow(601, 120, 615, 120),
                _tablet_box(92, 238, 224, 72, "KL loss", "Encoder만 갱신", "loss"),
                _tablet_box(390, 238, 268, 72, "재구성 loss", "Encoder + Decoder 갱신", "loss"),
                '<path d="M293 165 C293 191 204 205 204 235 M660 157 C660 193 558 203 552 235" fill="none" stroke="var(--viz-ink)" stroke-width="2" marker-end="url(#ai)"/>',
                '<path d="M204 235 C204 205 180 190 164 165 M552 235 C552 205 548 186 548 165 M390 274 C342 340 164 340 164 165" fill="none" stroke="var(--viz-accent)" stroke-width="3" stroke-dasharray="7 5" marker-end="url(#ag)"/>',
                '<text x="360" y="343" text-anchor="middle" fill="var(--viz-accent)">점선 = loss가 가중치를 갱신</text>',
            ]
        return "".join(p) + "</g></svg>"
    if viz_id == "gan-two-player-states":
        if state == "generator":
            p += [
                '<text x="18" y="27" font-weight="800">G-step · 고정 D를 통과한 gradient가 G만 갱신</text>',
                _tablet_box(18, 126, 92, 70, "노이즈 z", "[B,d_z]", "latent"),
                _tablet_box(146, 103, 142, 116, "G · trainable", "fake 생성", "module"),
                _tablet_box(324, 126, 110, 70, "fake", "[B,C,H,W]"),
                _tablet_box(470, 103, 134, 116, "D · frozen", "계산만", "frozen"),
                _tablet_box(640, 126, 62, 70, "D(fake)", "[B,1]", "output"),
                _tablet_arrow(113, 161, 143, 161),
                _tablet_arrow(291, 161, 321, 161),
                _tablet_arrow(437, 161, 467, 161),
                _tablet_arrow(607, 161, 637, 161),
                '<path d="M671 199 C671 294 427 314 219 222" fill="none" stroke="var(--viz-accent)" stroke-width="3" stroke-dasharray="7 5" marker-end="url(#ag)"/>',
                '<text x="445" y="319" text-anchor="middle" fill="var(--viz-accent)">fixed D를 지나 G만 갱신</text>',
            ]
        elif state == "discriminator":
            p += [
                '<text x="18" y="27" font-weight="800">D-step · real과 fake 두 항을 합쳐 D만 갱신</text>',
                _tablet_box(18, 66, 150, 70, "real", "[B,C,H,W]"),
                _tablet_box(18, 188, 150, 70, "fake · G 고정", "[B,C,H,W]"),
                _tablet_box(236, 108, 180, 108, "D · trainable", "real/fake 공유", "module"),
                _tablet_box(484, 66, 154, 70, "D(real) → 1", "[B,1]", "output"),
                _tablet_box(484, 188, 154, 70, "D(fake) → 0", "[B,1]", "output"),
                _tablet_box(412, 282, 278, 64, "D loss", "real 항 + fake 항 · D 갱신", "loss"),
                '<path d="M171 101 C198 101 204 133 233 150 M171 223 C198 223 204 191 233 174" fill="none" stroke="var(--viz-primary)" stroke-width="3" marker-end="url(#af)"/>',
                '<path d="M419 146 C447 132 458 106 481 101 M419 178 C447 190 458 217 481 223" fill="none" stroke="var(--viz-primary)" stroke-width="3" marker-end="url(#af)"/>',
                '<path d="M561 139 C561 243 521 255 503 279 M561 261 C561 270 573 274 590 279" fill="none" stroke="var(--viz-ink)" stroke-width="2" marker-end="url(#ai)"/>',
                '<path d="M409 314 C365 314 350 259 340 220" fill="none" stroke="var(--viz-accent)" stroke-width="3" stroke-dasharray="7 5" marker-end="url(#ag)"/>',
            ]
        else:
            p += [
                '<text x="18" y="27" font-weight="800">D-step과 G-step을 번갈아 반복합니다</text>',
                '<rect x="12" y="48" width="696" height="126" rx="3" fill="var(--viz-cream)" stroke="var(--viz-hairline)"/><text x="28" y="77" font-weight="800">1 · D-step</text>',
                _tablet_box(92, 91, 132, 62, "real + fake", "fake는 G 고정"),
                _tablet_box(292, 84, 154, 76, "D · trainable", "두 경로 공유", "module"),
                _tablet_box(524, 91, 154, 62, "D loss", "real + fake 항", "loss"),
                _tablet_arrow(227, 122, 289, 122),
                _tablet_arrow(449, 122, 521, 122),
                '<path d="M521 146 C489 169 445 168 414 163" fill="none" stroke="var(--viz-accent)" stroke-width="3" stroke-dasharray="7 5" marker-end="url(#ag)"/>',
                '<rect x="12" y="190" width="696" height="126" rx="3" fill="var(--viz-cream)" stroke="var(--viz-hairline)"/><text x="28" y="219" font-weight="800">2 · G-step</text>',
                _tablet_box(92, 233, 92, 62, "z", "[B,d_z]", "latent"),
                _tablet_box(232, 226, 144, 76, "G · trainable", "fake 생성", "module"),
                _tablet_box(424, 226, 144, 76, "D · frozen", "계산만", "frozen"),
                _tablet_box(616, 233, 76, 62, "G loss", "D(fake)", "loss"),
                _tablet_arrow(187, 264, 229, 264),
                _tablet_arrow(379, 264, 421, 264),
                _tablet_arrow(571, 264, 613, 264),
                '<path d="M613 294 C555 345 363 344 306 305" fill="none" stroke="var(--viz-accent)" stroke-width="3" stroke-dasharray="7 5" marker-end="url(#ag)"/>',
                '<text x="360" y="348" text-anchor="middle">1 ↔ 2를 반복 · 한 step에서 한 네트워크만 갱신</text>',
            ]
        return "".join(p) + "</g></svg>"
    if state == "train":
        p += [
            '<text x="18" y="27" font-weight="800">학습 · ε 정답을 맞혀 U-Net을 갱신</text>',
            _tablet_box(18, 48, 112, 62, "원본 x₀", "[B,C,H,W]"),
            _tablet_box(148, 48, 112, 62, "정답 ε", "[B,C,H,W]", "latent"),
            _tablet_box(278, 48, 88, 62, "시간 t", "[B]"),
            _tablet_box(514, 48, 180, 62, "텍스트 조건", "선택 · [B,T,d]"),
            _tablet_box(56, 152, 182, 70, "forward 혼합", "xₜ 만들기", "module"),
            _tablet_box(276, 157, 104, 62, "xₜ", "[B,C,H,W]", "latent"),
            _tablet_box(430, 142, 244, 88, "노이즈 제거기 U-Net", "xₜ + t + 조건 · trainable", "module"),
            _tablet_box(326, 294, 154, 68, "예측 ε̂", "[B,C,H,W]", "output"),
            _tablet_box(526, 287, 168, 82, "MSE(ε, ε̂)", "backward → U-Net", "loss"),
            '<path d="M74 113 C74 132 116 137 134 149 M204 113 C204 132 176 137 160 149 M322 113 C322 132 233 137 193 149" fill="none" stroke="var(--viz-primary)" stroke-width="3" marker-end="url(#af)"/>',
            _tablet_arrow(241, 187, 273, 187),
            _tablet_arrow(383, 187, 427, 187),
            '<path d="M322 113 C364 119 429 124 481 148 M604 113 C604 126 588 132 573 142" fill="none" stroke="var(--viz-primary)" stroke-width="3" marker-end="url(#af)"/>',
            '<path d="M550 233 C535 268 461 278 422 291" fill="none" stroke="var(--viz-primary)" stroke-width="3" marker-end="url(#af)"/>',
            _tablet_arrow(483, 328, 523, 328),
            '<path d="M204 113 C204 122 10 116 10 140 L10 390 L520 390 C565 390 565 382 565 372" fill="none" stroke="var(--viz-ink)" stroke-width="2" marker-end="url(#ai)"/>',
            '<path d="M650 372 C650 408 705 408 705 258 C705 236 686 213 677 205" fill="none" stroke="var(--viz-accent)" stroke-width="3" stroke-dasharray="7 5" marker-end="url(#ag)"/>',
            '<text x="520" y="405" text-anchor="middle" fill="var(--viz-accent)">loss의 기울기는 U-Net으로</text>',
        ]
    else:
        p += [
            '<text x="18" y="27" font-weight="800">샘플링 · 같은 U-Net 출력을 sampler가 다음 상태로 바꿈</text>',
            _tablet_box(24, 118, 148, 68, "현재 xₜ", "[B,C,H,W]", "latent"),
            _tablet_box(24, 244, 148, 68, "t + 텍스트 조건", "[B] + [B,T,d]"),
            _tablet_box(230, 145, 208, 92, "학습된 U-Net", "가중치 고정 · ε̂ 예측", "frozen"),
            _tablet_box(492, 72, 154, 68, "예측 ε̂", "[B,C,H,W]", "output"),
            _tablet_box(480, 190, 178, 82, "sampler", "xₜ와 ε̂로 한 단계", "module"),
            _tablet_box(492, 324, 154, 68, "다음 xₜ₋₁", "[B,C,H,W]", "output"),
            _tablet_arrow(175, 152, 227, 176),
            _tablet_arrow(175, 278, 227, 215),
            '<path d="M441 181 C462 157 489 139 511 133" fill="none" stroke="var(--viz-primary)" stroke-width="3" marker-end="url(#af)"/>',
            '<path d="M98 115 L98 58 L466 58 L466 217 C466 224 471 229 477 231" fill="none" stroke="var(--viz-primary)" stroke-width="3" marker-end="url(#af)"/>',
            _tablet_arrow(569, 143, 569, 187),
            _tablet_arrow(569, 275, 569, 321),
            '<path d="M650 359 L692 359 L692 42 L10 42 L10 152 L21 152" fill="none" stroke="var(--viz-ink)" stroke-width="2" stroke-dasharray="7 5" marker-end="url(#ai)"/>',
            '<text x="360" y="413" text-anchor="middle">x_T noise → 반복 → x₀ sample</text>',
        ]
    return "".join(p) + "</g></svg>"


DIRECT={
 "vae-pipeline-states":("VAE 실행 그래프",[("encode","1. 인코딩"),("sample","2. 샘플링"),("decode","3. 디코딩"),("feedback","4. 학습 피드백")]),
 "gan-two-player-states":("GAN 두 신경망의 학습 그래프",[("generator","생성자 경로"),("discriminator","판별자 채점"),("loop","번갈아 학습 루프")]),
 "diffusion-denoiser-train-sample":("Diffusion 노이즈 제거기의 학습과 샘플링",[("train","학습 구조"),("sample","샘플링 구조")]),
 "generative-common-map":("생성 모델 구조 비교판",[("train-map","학습 구조"),("generate-map","생성 구조")]),
 "modality-shapes":("텍스트·이미지·음성·영상의 데이터 모양",[("shapes","네 가지 데이터 모양")]),
}


def write_direct(viz_id):
    title,states=DIRECT[viz_id]; path=OUT/f"{viz_id}.html"
    buttons=""
    if len(states)>1:
        buttons='<div class="steps" role="group" aria-label="시각자료 상태">'+"".join(
          f'<button type="button" data-s="{sid}" aria-pressed="{"true" if i==0 else "false"}" data-en="{html.escape(EN[viz_id][i])}">{lab}</button>'
          for i,(sid,lab) in enumerate(states))+"</div>"
    mobile_ids={"vae-pipeline-states","gan-two-player-states","diffusion-denoiser-train-sample","generative-common-map"}
    frames=[]
    for i,(sid,_) in enumerate(states):
        direct_svg=_direct_svg(viz_id,sid)
        desktop=direct_svg.replace("<svg ","<svg class=\"desktop-viz\" ",1) if viz_id in mobile_ids else direct_svg
        tablet=_direct_tablet_svg(viz_id,sid)
        mobile=_direct_mobile_svg(viz_id,sid) if viz_id in mobile_ids else ""
        frames.append(f'<div class="state{" on" if i==0 else ""}" data-s="{sid}">{desktop}{tablet}{mobile}</div>')
    frames="".join(frames)
    count=len(states)
    math_data={"kind":"numeric","fixture":{"state_count":count},"claims":[{"id":"state-count","shown_as":"state count",
      "js":"VIZMATH.count(state_count)","ref":"state_count","value":count,"tol":0,"in_asset":False}]}
    js="var VIZMATH=(function(){function count(x){return x;}return {count:count};})();\nif(typeof module!==\"undefined\")module.exports=VIZMATH;"
    notes={
      "vae-pipeline-states":'<math display="inline"><mrow><mi>z</mi><mo>=</mo><mi>μ</mi><mo>+</mo><mi>σ</mi><mo>⊙</mo><mi>ε</mi></mrow></math> — 실선은 순전파, 붉은 점선은 손실에서 모듈로 돌아가는 기울기입니다.',
      "gan-two-player-states":'<math display="inline"><mrow><mi>z</mi><mo>→</mo><mi>G</mi><mo>(</mo><mi>z</mi><mo>)</mo><mo>→</mo><mi>D</mi><mo>(</mo><mi>G</mi><mo>(</mo><mi>z</mi><mo>)</mo><mo>)</mo></mrow></math> — 실선 테두리는 학습 중인 모듈, 옅은 점선은 고정된 모듈입니다.',
      "diffusion-denoiser-train-sample":'<math display="inline"><mrow><msub><mi>L</mi><mi>simple</mi></msub><mo>=</mo><msup><mrow><mo>‖</mo><mi>ε</mi><mo>−</mo><msub><mi>ε</mi><mi>θ</mi></msub><mo>(</mo><msub><mi>x</mi><mi>t</mi></msub><mo>,</mo><mi>t</mi><mo>)</mo><mo>‖</mo></mrow><mn>2</mn></msup></mrow></math> — 학습은 노이즈 정답을 맞히고, 샘플링은 예측값으로 다음 상태를 계산합니다.',
      "generative-common-map":'<math display="inline"><mrow><mi>x</mi><mo>∼</mo><msub><mi>p</mi><mi>data</mi></msub><mo>→</mo><mtext>learn</mtext><mo>→</mo><msub><mi>p</mi><mi>θ</mi></msub><mo>→</mo><mtext>sample</mtext></mrow></math> — 네 행에서 입력·모듈·출력·학습 신호 또는 생성 반복 방식을 가로로 읽으세요.',
    }
    note=notes.get(viz_id,'<math display="inline"><mrow><mi>x</mi><mo>∼</mo><mi>p</mi><mo>(</mo><mi>x</mi><mo>)</mo></mrow></math> — 화면의 요소와 화살표를 순서대로 읽어 보세요.')
    asset_css = ""
    if viz_id in {
        "vae-pipeline-states",
        "gan-two-player-states",
    }:
        # The lesson's 772px browser viewport leaves about 647px inside the
        # iframe.  That is too narrow for the 1040-unit desktop graph but wide
        # enough for a dedicated 720-unit compact graph. Phones retain the
        # sequential mobile graph and wide panes retain the desktop graph.
        asset_css = (
            "@media(min-width:560px) and (max-width:1080px){"
            "svg.desktop-viz,svg.mobile-viz{display:none}"
            "svg.tablet-viz{display:block;max-width:520px;margin-inline:auto}"
            "svg.tablet-viz text{font-size:22px}}"
            "@media(min-width:1081px){"
            "svg.desktop-viz{display:block;max-width:940px;margin-inline:auto;font-size:17px}"
            "svg.mobile-viz,svg.tablet-viz{display:none}"
            "svg.desktop-viz [font-size=\"9\"],"
            "svg.desktop-viz [font-size=\"10\"],"
            "svg.desktop-viz [font-size=\"11\"],"
            "svg.desktop-viz [font-size=\"12\"]{font-size:17px}}"
            "@media(min-width:1000px){.stage{max-width:966px;margin-inline:auto}}"
        )
    elif viz_id == "diffusion-denoiser-train-sample":
        # Keep the accepted 9.4 diffusion asset on its existing responsive
        # contract.  The wider tablet interval above is specific to the VAE
        # and GAN relationship diagrams revised in this round.
        asset_css = (
            "@media(min-width:560px) and (max-width:720px){"
            "svg.desktop-viz,svg.mobile-viz{display:none}"
            "svg.tablet-viz{display:block;max-width:720px;margin-inline:auto}}"
            "@media(min-width:721px){"
            "svg.desktop-viz{display:block;max-width:940px;margin-inline:auto;font-size:15px}"
            "svg.mobile-viz,svg.tablet-viz{display:none}"
            "svg.desktop-viz [font-size=\"9\"],"
            "svg.desktop-viz [font-size=\"10\"],"
            "svg.desktop-viz [font-size=\"11\"],"
            "svg.desktop-viz [font-size=\"12\"]{font-size:15px}}"
            "@media(min-width:1000px){.stage{max-width:966px;margin-inline:auto}}"
        )
    script="" if len(states)==1 else """<script>(function(){var b=document.querySelectorAll('.steps button'),f=document.querySelectorAll('.state');b.forEach(function(x){x.onclick=function(){b.forEach(function(y){y.setAttribute('aria-pressed',y===x?'true':'false')});f.forEach(function(y){y.classList.toggle('on',y.dataset.s===x.dataset.s)})}})})();</script>"""
    doc=f'''<!doctype html><html lang="ko"><head><meta charset="utf-8"/><meta name="viewport" content="width=device-width,initial-scale=1"/><title>{title}</title>
<!-- Purpose: {title}의 고정 상태 비교. Data: embedded fixture. Seed: n/a. --><style>{TOKENS}{CSS}{asset_css}</style></head><body>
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
    if viz_id=="diffusion-forward-noising-states":
        note='<math display="inline"><mrow><msqrt><mover><mi>α</mi><mo>¯</mo></mover></msqrt><mo>:</mo><mn>1.000</mn><mo>→</mo><mn>0.810</mn><mo>→</mo><mn>0.160</mn><mo>→</mo><mn>0.006</mn></mrow></math> — 같은 linear schedule에서 원본 비중이 줄어드는 네 시점입니다.'
    elif viz_id=="noise-schedule-curves-states":
        note='<math display="inline"><mrow><mi>t</mi><mo>=</mo><mn>200</mn><mo>/</mo><mn>600</mn></mrow></math> — linear <strong>0.66 / 0.03</strong>, cosine <strong>0.90 / 0.34</strong>로 원본 정보 소실 속도를 비교하세요.'
    elif viz_id=="diffusion-reverse-denoise-states":
        note='<math display="inline"><mrow><msub><mi>x</mi><mi>t</mi></msub><mo>→</mo><msub><mi>x</mi><mi>s</mi></msub></mrow></math> — 주황 화살표는 DDIM이 다음 표시 시점으로 만든 순이동이며, 숨은 정답 fixture는 이상적 예측 검증에만 쓰입니다.'
    if viz_id=="sde-ode-paths-states":
        note='<math display="inline"><mrow><mi>f</mi><mo>−</mo><msup><mi>g</mi><mn>2</mn></msup><msub><mi>s</mi><mi>t</mi></msub></mrow></math> (SDE drift) / <math display="inline"><mrow><mi>f</mi><mo>−</mo><mfrac><mn>1</mn><mn>2</mn></mfrac><msup><mi>g</mi><mn>2</mn></msup><msub><mi>s</mi><mi>t</mi></msub></mrow></math> (probability-flow ODE drift)'
    write2d_mpl(str(path),title=title,purpose=f"{viz_id}의 기존 fixture와 상태 비교를 HTML로 이관",
      kicker=L("생성 AI 수학","GENERATIVE AI MATH"),h1=title,states=states,
      note=note,
      math=math,math_js=math_js,seed="legacy fixture preserved",w=w,h=h)
    _postprocess(path,EN[viz_id])


if __name__=="__main__":
    for key in [*PLOTTERS,*DIRECT]: generate(key)
