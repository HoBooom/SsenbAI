#!/usr/bin/env python3
"""Build the 14 exposed chapter-10 visualizations as self-contained HTML.

The legacy frame renderers and WebP files remain untouched. Numeric plots use
mplsvg (path C); flow, role, and mapping diagrams use direct responsive HTML
(path A). State ids, order, labels, and numeric fixtures match the legacy index.
"""
from __future__ import annotations

import html
import json
import math
import re
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve()
ROOT = HERE.parents[6]
sys.path.insert(0, str(ROOT / "tools" / "viz"))
from mplsvg import L, P, write2d_mpl  # noqa: E402

BASE = HERE.parent.parent
INDEX = BASE / "index.json"

TOKENS = """
:root{--viz-ink:#37352f;--viz-ink-70:rgba(55,53,47,.7);--viz-muted:#787774;
--viz-hairline:#E9E9E7;--viz-faint:#D3D1CB;--viz-paper:#ffffff;--viz-cream:#F7F6F3;
--viz-accent:#EB5757;--viz-accent-soft:rgba(235,87,87,.12);--viz-primary:#2a6fdb;
--viz-primary-deep:#1c4fa0;--viz-primary-soft:#e3ecfb;--viz-orange:#e07b16;
--viz-orange-soft:#f8e8d4;--viz-magenta:#c2408e;--viz-teal:#2a9d8f;
--viz-yellow:#f2b705;--viz-purple:#7a4fd0;--viz-green:#1f9d76;
--viz-font:'Inter','Pretendard',-apple-system,system-ui,sans-serif;
--viz-radius-btn:3px;--viz-radius-panel:4px}
"""

DIRECT_CSS = """
*{box-sizing:border-box}html,body{margin:0;max-width:100%;overflow:hidden}
body{padding:12px 12px 14px;background:var(--viz-paper);color:var(--viz-ink);
font-family:var(--viz-font);-webkit-font-smoothing:antialiased}
.kicker{margin:0 0 3px;color:var(--viz-accent);font-size:10px;font-weight:850;letter-spacing:.08em}
h1{margin:0 0 9px;font-size:17px;line-height:1.25;font-weight:900}
.steps{display:flex;flex-wrap:wrap;gap:6px;margin-bottom:9px}
.steps button{min-height:34px;padding:6px 9px;border:1px solid var(--viz-ink);border-radius:3px;
background:var(--viz-paper);color:var(--viz-ink);font:700 12px/1.2 var(--viz-font);cursor:pointer}
.steps button[aria-pressed=true]{background:var(--viz-ink);color:var(--viz-paper)}
.stage{border:1px solid var(--viz-hairline);border-radius:4px;padding:10px;background:var(--viz-cream)}
.panel{display:none}.panel.on{display:block}.panel[role=img]{outline:0}
.flow{display:flex;align-items:stretch;justify-content:center;gap:7px;flex-wrap:wrap}
.card{flex:1 1 104px;min-width:0;padding:9px 8px;border:1px solid var(--viz-faint);
border-radius:3px;background:var(--viz-paper);text-align:center;font-size:12px;line-height:1.35}
.card strong{display:block;margin-bottom:3px;color:var(--viz-primary);font-size:13px}
.card.active{border:2px solid var(--viz-primary);padding:8px 7px;background:var(--viz-primary-soft)}
.card.accent{border:2px solid var(--viz-accent);padding:8px 7px;background:var(--viz-accent-soft)}
.arrow{align-self:center;color:var(--viz-muted);font-weight:900;font-size:17px}
.split{display:grid;grid-template-columns:1fr 1fr;gap:8px}.branch{border-left:3px solid var(--viz-primary)}
.branch.alt{border-left-color:var(--viz-purple)}.tag{display:inline-block;margin-top:5px;padding:3px 5px;
border:1px solid var(--viz-faint);border-radius:3px;font-size:10.5px;color:var(--viz-muted)}
.bars{display:grid;gap:5px;margin-top:6px}.barrow{display:grid;grid-template-columns:48px 1fr 38px;
align-items:center;gap:5px;font-size:11px}.bar{height:10px;background:var(--viz-primary);border-radius:2px}
.board{display:grid;grid-template-columns:repeat(5,1fr);gap:2px;max-width:160px;margin:0 auto 6px}
.stone{aspect-ratio:1;border:1px solid var(--viz-faint);background:var(--viz-paper)}
.stone.b{background:var(--viz-ink)}.stone.w{background:var(--viz-paper);border:2px solid var(--viz-ink)}
.note{margin:9px 1px 0;color:var(--viz-ink-70);font-size:11.5px;line-height:1.45}
svg.connector{display:block;width:100%;height:14px;margin:2px 0;overflow:visible}
math{font-family:serif;font-size:1.03em}
@media(max-width:420px){body{padding:10px}.stage{padding:8px}.card{font-size:11.5px;
flex-basis:92px}.card strong{font-size:12px}.arrow{font-size:14px}.split{gap:6px}
h1{font-size:15px}.steps button{font-size:11.5px;flex:1 1 calc(50% - 6px)}}
@media(prefers-reduced-motion:reduce){*{transition:none!important}}
"""

MATH_JS = """var VIZMATH=(function(){
function id(x){return x} function add(a,b){return a+b} function sub(a,b){return a-b}
function sum(a){return a.reduce(function(s,x){return s+x},0)}
function sigmoid(x){return 1/(1+Math.exp(-x))}
function vi(P,R,gamma,k){var v=R.map(function(){return 0});
 for(var t=0;t<k;t++){var old=v.slice();v=R.map(function(r,i){
 return r+gamma*P[i].reduce(function(s,p,j){return s+p*old[j]},0)})}return v}
function bellman(gamma,k){var a=0,g=0;for(var t=0;t<k;t++){var oldg=g;a=gamma*oldg;g=1+gamma*oldg}return [a,g]}
function softmax2(theta){var m=Math.max(theta[0],theta[1]),a=Math.exp(theta[0]-m),b=Math.exp(theta[1]-m);return[a/(a+b),b/(a+b)]}
function policy(reward,lr,k){var th=[0,0],p;for(var t=0;t<k;t++){p=softmax2(th);
 var g=2*p[0]*p[1];th[0]+=lr*g;th[1]-=lr*g}return softmax2(th)}
function ppo(r,a,eps){return Math.min(r*a,Math.max(1-eps,Math.min(r,1+eps))*a)}
return{id:id,add:add,sub:sub,sum:sum,sigmoid:sigmoid,vi:vi,bellman:bellman,policy:policy,ppo:ppo}})();
if(typeof module!=="undefined")module.exports=VIZMATH;"""

PLOT_EN = {
    "value-iteration-convergence-states": (
        "Transition probabilities propagate value toward earlier states",
        {"iter0": "iteration 0", "iter-mid": "iteration 8",
         "iter-converged": "iteration 80"}),
    "bellman-backup-states": (
        "Goal value reaches state A one update later",
        {f"update{k}": f"update {k}" for k in range(1, 5)}),
    "action-prob-shift-states": (
        "Probability mass moves toward rewarded action A",
        {"step0": "step 0", "step5": "step 5", "step20": "step 20"}),
    "advantage-baseline-states": (
        "The critic baseline changes the meaning of score 8",
        {"return-only": "score only", "low-v": "expected 5, got 8",
         "high-v": "expected 9, got 8"}),
    "ppo-clipping-states": (
        "Clipping removes extra objective gain beyond ratio 1.2",
        {"no-clip": "without clipping", "clip": "with clipping"}),
    "sigmoid-preference-states": (
        "A larger reward gap raises preference probability",
        {"gap0": "gap 0", "gap1": "gap 1", "gap3": "gap 3"}),
}


def _normalize_plot(path: Path) -> None:
    doc = path.read_text(encoding="utf-8")
    boxes = [tuple(map(float, x)) for x in re.findall(
        r'viewBox="([\d.\-]+) ([\d.\-]+) ([\d.]+) ([\d.]+)"', doc)]
    if boxes:
        x0 = min(x for x, y, w, h in boxes)
        y0 = min(y for x, y, w, h in boxes)
        x1 = max(x + w for x, y, w, h in boxes)
        y1 = max(y + h for x, y, w, h in boxes)
        common = f"{x0:g} {y0:g} {x1-x0:g} {y1-y0:g}"
        doc = re.sub(r'viewBox="[\d.\-]+ [\d.\-]+ [\d.]+ [\d.]+"',
                     f'viewBox="{common}"', doc)
    doc = doc.replace('<html lang="en">', '<html lang="ko">', 1)
    h1_en, state_en = PLOT_EN[path.stem]
    doc = doc.replace("<h1>", f'<h1 data-en="{html.escape(h1_en)}">', 1)
    for sid, label_en in state_en.items():
        doc = doc.replace(
            f'<button type="button" data-s="{sid}"',
            f'<button type="button" data-s="{sid}" data-en="{html.escape(label_en)}"',
            1,
        )
    mobile = """
html,body{max-width:100%;overflow:hidden}.stage svg{max-height:350px;margin-inline:auto}
@media(max-width:420px){body{padding:10px}.stage{padding:7px}.stage svg text{font-size:14px!important}
.steps button{flex:1 1 calc(50% - 6px);font-size:11.5px;padding:6px 7px}}
"""
    doc = doc.replace("</style>", mobile + "</style>", 1)
    path.write_text(doc, encoding="utf-8")


def write_plot(viz_id, *, h1, states, math_spec, note, legend=None, w=6.4, h=3.2):
    out = BASE / f"{viz_id}.html"
    write2d_mpl(
        str(out), title=viz_id, purpose=h1, kicker=L("강화학습 · 선호 최적화", "RL · PREFERENCE"),
        h1=h1, states=states, legend=legend, note=note, math=math_spec,
        math_js=MATH_JS, seed="fixture", w=w, h=h,
    )
    _normalize_plot(out)


def axes(ax, xlim, ylim, xlabel="", ylabel=""):
    ax.set_xlim(*xlim); ax.set_ylim(*ylim)
    ax.grid(axis="y", color=P.HAIRLINE, linewidth=.9, zorder=0)
    for side in ("top", "right"): ax.spines[side].set_visible(False)
    for side in ("left", "bottom"): ax.spines[side].set_color(P.FAINT)
    ax.tick_params(colors=P.MUTED, labelsize=8)
    if xlabel: ax.set_xlabel(xlabel, color=P.MUTED, fontsize=9)
    if ylabel: ax.set_ylabel(ylabel, color=P.MUTED, fontsize=9)


def build_value_iteration():
    gamma = .9
    R = np.array([0., 0., 0., 0., 1.])
    Pm = np.array([[.2,.8,0,0,0],[0,.2,.8,0,0],[0,0,.2,.8,0],
                   [0,0,0,.2,.8],[0,0,0,0,1.]])
    hist=[np.zeros(5)]; v=np.zeros(5)
    for _ in range(80): v=R+gamma*(Pm@v); hist.append(v.copy())
    ks={"iter0":0,"iter-mid":8,"iter-converged":80}
    labels=["s0","s1","s2","s3",L("s4(목표)","s4(goal)")]
    def draw(ax,state):
        k=ks[state]; vals=hist[k]; x=np.arange(5)
        axes(ax,(-.65,4.65),(0,11.25),ylabel="V(s)")
        ax.bar(x,hist[80],width=.62,color=P.FAINT,alpha=.45,zorder=1)
        ax.bar(x,vals,width=.62,color=P.PRIMARY,zorder=3)
        ax.set_xticks(x,labels)
        for i,n in enumerate(vals): ax.text(i,n+.22,f"{n:.2f}",ha="center",fontsize=9,color=P.INK,fontweight="bold")
        ax.text(.02,.96,L("전진 0.8 · 정지 0.2 · γ=0.9","forward .8 · stay .2 · γ=.9"),
                transform=ax.transAxes,va="top",color=P.ACCENT,fontsize=9.5,fontweight="bold")
    fixture={"P":Pm.tolist(),"R":R.tolist(),"gamma":gamma}
    claims=[
      {"id":"row-sum","shown_as":"전진 0.8 + 정지 0.2 = 1","js":"VIZMATH.add(P[0][0],P[0][1])",
       "ref":"Rational(1,5)+Rational(4,5)","value":1,"tol":1e-9,"in_asset":"전진 0.8 · 정지 0.2"},
      {"id":"s3-iter2","shown_as":"두 번째 갱신 s3=0.72","js":"VIZMATH.vi(P,R,gamma,2)[3]",
       "ref":"Rational(9,10)*Rational(4,5)","value":.72,"tol":1e-9,"in_asset":False},
      {"id":"s0-iter8","shown_as":"iteration 8 s0=1.65","js":"VIZMATH.vi(P,R,gamma,8)[0]",
       "ref":"sum([Rational(9,10)**i*(Matrix(P)**i*Matrix(R))[0] for i in range(8)])",
       "value":1.65,"tol":.005,"in_asset":"1.65"},
      {"id":"goal-iter80","shown_as":"iteration 80 goal≈10","js":"VIZMATH.vi(P,R,gamma,80)[4]",
       "ref":"sum([Rational(9,10)**i for i in range(80)])","value":10.0,"tol":.005,"in_asset":"10.00"}]
    write_plot("value-iteration-convergence-states",h1=L("0.8/0.2 전이가 목표 가치를 왼쪽으로 전달합니다","Transition probabilities propagate value"),
      states=[("iter0","iteration 0","모든 가치가 0인 시작 상태",draw),
              ("iter-mid","iteration 8","전진 0.8과 정지 0.2로 여덟 번 갱신",draw),
              ("iter-converged","iteration 80","80번 갱신해 수렴한 상태",draw)],
      math_spec={"kind":"numeric","fixture":fixture,"claims":claims},
      note='<math><mrow><mi>V</mi><mo>←</mo><mi>R</mi><mo>+</mo><mi>γ</mi><mi>P</mi><mi>V</mi></mrow></math> — 화면의 전진 0.8·정지 0.2가 수렴값을 가르는 fixture입니다.')


def build_bellman():
    gamma=.9
    hist=[np.array([0.,0.])]; v=np.array([0.,0.])
    for _ in range(4): v=np.array([gamma*v[1],1+gamma*v[1]]);hist.append(v.copy())
    def draw(ax,state):
        k=int(state[-1]); cur=hist[k]; prev=hist[k-1]; x=np.arange(2)
        axes(ax,(-.6,1.6),(0,4.15),ylabel="V")
        ax.bar(x,cur,width=.55,color=P.PRIMARY,zorder=3);ax.set_xticks(x,["A","G"])
        for i,n in enumerate(cur): ax.text(i,n+.1,f"{n:.3f}".rstrip("0").rstrip("."),ha="center",fontsize=10,color=P.INK,fontweight="bold")
        if k>1:
            ax.hlines(prev,x-.3,x+.3,color=P.ORANGE,linestyle="--",linewidth=1.5)
        ax.annotate("×0.9",xy=(0,cur[0]),xytext=(1,prev[1]),color=P.ACCENT,
                    arrowprops=dict(arrowstyle="->",color=P.ACCENT,lw=1.6),ha="center",fontsize=9)
    claims=[
      {"id":"g4","shown_as":"G update4=3.439","js":"VIZMATH.bellman(gamma,4)[1]",
       "ref":"sum([Rational(9,10)**i for i in range(4)])","value":3.439,"tol":1e-9,"in_asset":"3.439"},
      {"id":"a4","shown_as":"A update4=2.439","js":"VIZMATH.bellman(gamma,4)[0]",
       "ref":"Rational(9,10)*sum([Rational(9,10)**i for i in range(3)])","value":2.439,"tol":1e-9,"in_asset":"2.439"}]
    write_plot("bellman-backup-states",h1=L("목표 G의 옛 가치가 A로 한 박자 늦게 전파됩니다","Goal value reaches A one update later"),
      states=[(f"update{k}",f"갱신 {k}회",f"Bellman 갱신 {k}회 뒤 A와 G의 가치",draw) for k in range(1,5)],
      math_spec={"kind":"numeric","fixture":{"gamma":gamma},"claims":claims},
      note='<math><mrow><mi>V</mi><mo>(</mo><mi>A</mi><mo>)</mo><mo>←</mo><mn>0.9</mn><mi>V</mi><mo>(</mo><mi>G</mi><mo>)</mo></mrow></math> — 주황 점선은 직전 값입니다.')


def build_action_prob():
    reward=np.array([1.,-1.]);lr=.2;theta=np.array([0.,0.]);hist=[]
    for _ in range(21):
        e=np.exp(theta-theta.max());p=e/e.sum();hist.append(p.copy())
        grad=np.array([2*p[0]*p[1],-2*p[0]*p[1]]);theta+=lr*grad
    steps={"step0":0,"step5":5,"step20":20}
    def draw(ax,state):
        p=hist[steps[state]];x=np.arange(2)
        axes(ax,(-.6,1.6),(0,1.05),ylabel=L("행동 확률","action probability"))
        ax.bar(x,p,width=.55,color=[P.PRIMARY,P.ORANGE],zorder=3);ax.set_xticks(x,["A · +1","B · -1"])
        for i,n in enumerate(p):ax.text(i,n+.035,f"{n:.2f}",ha="center",fontsize=10,color=P.INK,fontweight="bold")
        ax.axhline(.5,color=P.FAINT,linestyle="--",linewidth=1)
    claims=[
      {"id":"p20-sum","shown_as":"step20 확률합 1","js":"VIZMATH.sum(VIZMATH.policy(reward,lr,20))",
       "ref":"Integer(1)","value":1,"tol":1e-9,"in_asset":False},
      {"id":"p20-a","shown_as":"step20 A=0.92","js":"VIZMATH.policy(reward,lr,20)[0]",
       "ref":"Float('0.92083654')","value":.92,"tol":.005,"in_asset":"0.92"}]
    write_plot("action-prob-shift-states",h1=L("보상이 큰 행동 A 쪽으로 확률 질량이 이동합니다","Probability mass moves toward rewarded action A"),
      states=[("step0","step 0","A와 B가 0.50으로 같은 시작 분포",draw),
              ("step5","step 5","다섯 번 갱신 뒤 A 0.72와 B 0.28",draw),
              ("step20","step 20","스무 번 갱신 뒤 A 0.92와 B 0.08",draw)],
      math_spec={"kind":"numeric","fixture":{"reward":[1,-1],"lr":lr},"claims":claims},
      note='<math><mrow><mi>π</mi><mo>(</mo><mi>A</mi><mo>)</mo><mo>+</mo><mi>π</mi><mo>(</mo><mi>B</mi><mo>)</mo><mo>=</mo><mn>1</mn></mrow></math> — policy gradient는 값이 아니라 분포를 움직입니다.')


def build_advantage():
    cfg={"return-only":None,"low-v":5.,"high-v":9.}
    def draw(ax,state):
        base=cfg[state];axes(ax,(-.7,.7),(0,10.2),ylabel=L("점수","score"))
        ax.bar([0],[8],width=.55,color=P.PRIMARY,zorder=3);ax.set_xticks([0],[L("한 에피소드","one episode")])
        ax.text(0,8.2,"return = 8",ha="center",fontsize=10,color=P.INK,fontweight="bold")
        if base is None: ax.text(0,4,L("좋은가, 나쁜가?","good or bad?"),ha="center",color=P.MUTED,fontsize=10)
        else:
            adv=8-base;ax.axhline(base,color=P.ORANGE,linestyle="--",linewidth=2)
            ax.text(.64,base+.15,f"V(s)={base:.0f}",ha="right",color=P.ORANGE,fontsize=9)
            ax.text(0,(8+base)/2,f"Â = {adv:+.0f}",ha="center",color=P.ACCENT,fontweight="bold",fontsize=11)
    claims=[
      {"id":"adv-low","shown_as":"8-5=+3","js":"VIZMATH.sub(ret,low)","ref":"ret-low","value":3,"tol":1e-9,"in_asset":"+3"},
      {"id":"adv-high","shown_as":"8-9=-1","js":"VIZMATH.sub(ret,high)","ref":"ret-high","value":-1,"tol":1e-9,"in_asset":"-1"}]
    write_plot("advantage-baseline-states",h1=L("같은 8점도 critic 기준선에 따라 신호가 뒤집힙니다","The critic baseline changes the meaning of score 8"),
      states=[("return-only","점수만 보기","총보상 8만 보여 판단 기준이 없는 상태",draw),
              ("low-v","기대 5, 결과 8","기대 5보다 3 높은 결과",draw),
              ("high-v","기대 9, 결과 8","기대 9보다 1 낮은 결과",draw)],
      math_spec={"kind":"numeric","fixture":{"ret":8,"low":5,"high":9},"claims":claims},
      note='<math><mrow><mover><mi>A</mi><mo>^</mo></mover><mo>=</mo><mi>Q</mi><mo>−</mo><mi>V</mi></mrow></math> — advantage는 절대 점수가 아니라 예상 대비 차이입니다.')


def build_ppo():
    eps=.2;xs=np.linspace(.5,2,240)
    def draw(ax,state):
        unclipped=xs
        ys=unclipped if state=="no-clip" else np.minimum(unclipped,np.clip(xs,.8,1.2))
        axes(ax,(.5,2),(0.35,2.05),xlabel=L("확률비 rₜ","probability ratio rₜ"),ylabel="L(rₜ)")
        ax.plot(xs,unclipped,color=P.FAINT,linestyle="--",linewidth=1.7)
        ax.plot(xs,ys,color=P.PRIMARY,linewidth=3)
        ax.axvline(.8,color=P.ORANGE,linestyle=":",linewidth=1.3);ax.axvline(1.2,color=P.ORANGE,linestyle=":",linewidth=1.3)
        if state=="clip":ax.text(1.55,1.25,L("추가 이득 0","no extra gain"),ha="center",color=P.ACCENT,fontweight="bold",fontsize=9)
    claims=[
      {"id":"clip-15","shown_as":"r=1.5에서 1.2","js":"VIZMATH.ppo(r,a,eps)",
       "ref":"min(r*a,max(1-eps,min(r,1+eps))*a)","value":1.2,"tol":1e-9,"in_asset":"1.2"}]
    write_plot("ppo-clipping-states",h1=L("1.2를 넘는 확률 증가는 목적함수 이득을 더 주지 않습니다","Clipping removes extra gain beyond 1.2"),
      states=[("no-clip","클리핑 없음","확률비와 함께 목적값이 계속 증가하는 상태",draw),
              ("clip","클리핑 있음","확률비 1.2 뒤 목적값이 평평한 상태",draw)],
      math_spec={"kind":"numeric","fixture":{"r":1.5,"a":1,"eps":eps},"claims":claims},
      note='<math><mrow><mi>min</mi><mo>(</mo><msub><mi>r</mi><mi>t</mi></msub><mover><mi>A</mi><mo>^</mo></mover><mo>,</mo><mi>clip</mi><mo>(</mo><msub><mi>r</mi><mi>t</mi></msub><mo>,</mo><mn>0.8</mn><mo>,</mo><mn>1.2</mn><mo>)</mo><mover><mi>A</mi><mo>^</mo></mover><mo>)</mo></mrow></math>')


def build_sigmoid():
    gaps={"gap0":0.,"gap1":1.,"gap3":3.};xs=np.linspace(-4,4,300)
    def sig(x):return 1/(1+np.exp(-x))
    def draw(ax,state):
        g=gaps[state];p=float(sig(g));axes(ax,(-4,4),(0,1.05),xlabel=L("보상 차이 r(A)-r(B)","reward gap"),ylabel=L("선호 확률","preference probability"))
        ax.plot(xs,sig(xs),color=P.PRIMARY,linewidth=3);ax.scatter([g],[p],s=65,color=P.ACCENT,zorder=4)
        ax.axvline(g,color=P.FAINT,linestyle="--");ax.text(g,p+.07,f"gap {g:.0f} → {p:.3f}",ha="center",color=P.ACCENT,fontweight="bold",fontsize=9)
    claims=[]
    for gid,g in gaps.items():
        p=1/(1+math.exp(-g))
        key={"gap0":"g0","gap1":"g1","gap3":"g3"}[gid]
        claims.append({"id":gid,"shown_as":f"gap {g:g} probability",
          "js":f"VIZMATH.sigmoid({key})","ref":f"1/(1+exp(-{key}))",
          "value":round(p,3),"tol":.0005,"in_asset":f"{p:.3f}"})
    write_plot("sigmoid-preference-states",h1=L("점수 차이가 커질수록 A 선호 확률이 1에 가까워집니다","A larger reward gap raises preference probability"),
      states=[("gap0","차이 0","점수 차이 0에서 선호 확률 0.500",draw),
              ("gap1","차이 1","점수 차이 1에서 선호 확률 0.731",draw),
              ("gap3","차이 3","점수 차이 3에서 선호 확률 0.953",draw)],
      math_spec={"kind":"numeric","fixture":{"g0":0,"g1":1,"g3":3},"claims":claims},
      note='<math><mrow><mi>P</mi><mo>(</mo><mi>A</mi><mo>≻</mo><mi>B</mi><mo>)</mo><mo>=</mo><mi>σ</mi><mo>(</mo><mi>r</mi><mo>(</mo><mi>A</mi><mo>)</mo><mo>−</mo><mi>r</mi><mo>(</mo><mi>B</mi><mo>)</mo><mo>)</mo></mrow></math>')


def card(title, en, body, cls=""):
    return f'<div class="card {cls}" data-en="{html.escape(en)}"><strong>{title}</strong>{body}</div>'


def direct(viz_id, title, purpose, states, note, math_spec, panel_min_height=None):
    buttons=""
    if len(states)>1:
        buttons='<div class="steps" role="group" aria-label="그림 상태 선택">'+"".join(
          f'<button type="button" data-s="{sid}" aria-pressed="{"true" if i==0 else "false"}" data-en="{html.escape(en)}">{label}</button>'
          for i,(sid,label,en,_,_) in enumerate(states))+'</div>'
    panels="".join(
      f'<section class="panel {"on" if i==0 else ""}" data-s="{sid}" role="img" tabindex="0" aria-label="{html.escape(aria)}">{body}</section>'
      for i,(sid,_,_,aria,body) in enumerate(states))
    decl=json.dumps(math_spec,ensure_ascii=False,separators=(",",":"))
    script="""
<script>(function(){var bs=[].slice.call(document.querySelectorAll('button[data-s]'));
function show(id){bs.forEach(function(b){b.setAttribute('aria-pressed',String(b.dataset.s===id))});
document.querySelectorAll('.panel').forEach(function(p){p.classList.toggle('on',p.dataset.s===id)})}
bs.forEach(function(b){b.addEventListener('click',function(){show(b.dataset.s)})})})();</script>"""
    stable_panel_css = (
      f".panel.on{{min-height:{panel_min_height}px}}" if panel_min_height is not None else ""
    )
    doc=f"""<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title><!-- Purpose: {purpose} | Data: embedded fixture | Seed: fixture -->
<style>{TOKENS}{DIRECT_CSS}{stable_panel_css}</style></head><body><p class="kicker">강화학습 · 선호 최적화</p><h1>{title}</h1>{buttons}
<main class="stage">{panels}<svg class="connector" role="img" aria-label="도식의 연결 방향" viewBox="0 0 100 10"><path d="M2 5H96" stroke="var(--viz-faint)" stroke-width="1.5"/><path d="M92 2L98 5L92 8" fill="none" stroke="var(--viz-faint)" stroke-width="1.5"/></svg></main>
<p class="note">{note}</p><script type="application/json" id="viz-math">{decl}</script><script id="viz-math-js">{MATH_JS}</script>{script}</body></html>"""
    (BASE/f"{viz_id}.html").write_text(doc,encoding="utf-8")


def build_direct():
    direct("mdp-step-cycle-states","MDP 한 스텝 — 관측에서 다음 상태까지","상태·행동·보상·다음 상태의 4상태 순환",
      [("observe","1. 상태 관측","1. observe","현재 상태 s를 관측한 장면",card("상태 s","state s","현재 위치와 관측", "active")),
       ("act","2. 행동 선택","2. choose action","오른쪽 행동 a를 고른 장면",'<div class="flow">'+card("상태 s","state s","현재 위치")+ '<span class="arrow">→</span>'+card("행동 a","action a","오른쪽 이동","active")+'</div>'),
       ("reward","3. 이동과 보상","3. move and reward","한 칸 이동하고 보상 0을 받은 장면",'<div class="flow">'+card("행동 a","action a","오른쪽 이동")+'<span class="arrow">→</span>'+card("보상 r=0","reward r=0","목표 전 칸","active")+'</div>'),
       ("repeat","4. 반복","4. repeat","다음 상태가 새 현재 상태가 되는 장면",'<div class="flow">'+card("다음 상태 s′","next state","새 위치","active")+'<span class="arrow">↺</span>'+card("새 상태 s","new state","다음 스텝 시작")+'</div>')],
      '<math><mrow><mi>s</mi><mo>→</mo><mi>a</mi><mo>→</mo><mi>r</mi><mo>→</mo><msup><mi>s</mi><mo>′</mo></msup></mrow></math> — 목표 전 칸의 보상은 0, 다음 목표 도착 보상은 +1입니다.',
      {"kind":"numeric","fixture":{"r":0,"goal":1},"claims":[{"id":"step-reward","shown_as":"r=0","js":"VIZMATH.id(r)","ref":"Integer(0)","value":0,"tol":1e-9,"in_asset":"r=0"}]})

    direct("mdp-five-pieces","MDP 다섯 조각 — 같은 틀, 다른 문제","S·A·P·R·γ의 역할 대응",
      [("main","다섯 조각 구조도","five-piece map","MDP 다섯 조각 구조도",
        '<div class="flow">'+card("S · 상태","S · state","미로 칸 · 바둑판 · 문맥")+card("A · 행동","A · action","이동 · 다음 수 · 토큰")+card("P · 전이","P · transition","행동 뒤 변화")+card("R · 보상","R · reward","도착 · 승패 · 선호")+card("γ · 할인","γ · discount","미래의 무게")+'</div>')],
      '<math><mrow><mi>𝓜</mi><mo>=</mo><mo>(</mo><mi>S</mi><mo>,</mo><mi>A</mi><mo>,</mo><mi>P</mi><mo>,</mo><mi>R</mi><mo>,</mo><mi>γ</mi><mo>)</mo></mrow></math> — 문제마다 다섯 칸의 내용만 바뀝니다.',
      {"kind":"diagram","fixture":{},"claims":[]})

    direct("pg-formula-code-map","Policy gradient — 수식과 코드 1:1 대응","기대값·보상·log-확률 기울기의 코드 대응",
      [("main","수식-코드 대응표","formula-code map","policy gradient 수식과 코드 대응표",
        '<div class="flow">'+card("기대값 E","expectation","for a + p[a]")+card("보상 R(a)","reward R(a)","reward[a]")+card("log-확률 기울기","log-prob gradient","onehot - p")+'</div>')],
      '<math><mrow><mi>∇</mi><mi>J</mi><mo>=</mo><mi>E</mi><mo>[</mo><mi>R</mi><mi>∇</mi><mi>log</mi><mi>π</mi><mo>]</mo></mrow></math> — 세 조각을 곱해 grad에 더합니다.',
      {"kind":"diagram","fixture":{},"claims":[]})

    direct("pairwise-preference-flow","선호 데이터 — 점수 대신 쌍 비교","prompt·chosen·rejected 데이터 단위",
      [("main","쌍 비교 흐름도","pairwise flow","하나의 프롬프트에서 chosen과 rejected가 만들어지는 흐름",
        '<div class="flow">'+card("프롬프트 x","prompt x","같은 질문")+'<span class="arrow">→</span>'+card("답변 A / B","answers A / B","두 후보")+'<span class="arrow">→</span>'+card("사람 비교","human judge","A ≻ B","active")+'<span class="arrow">→</span>'+card("chosen / rejected","chosen / rejected","학습 쌍")+'</div>')],
      '<math><mrow><mo>(</mo><mi>x</mi><mo>,</mo><msub><mi>y</mi><mi>w</mi></msub><mo>,</mo><msub><mi>y</mi><mi>l</mi></msub><mo>)</mo></mrow></math> — 절대 점수 없이 승자와 패자만 남습니다.',
      {"kind":"diagram","fixture":{},"claims":[]})

    rlhf_states=[]
    pieces=[("generate","1. 생성","1. generate","정책 모델이 답변을 생성하는 단계","프롬프트 x","정책 LM","답변 y"),
            ("score","2. 채점","2. score","보상 모델이 답변을 채점하는 단계","답변 y","reward model","점수 r(y)"),
            ("update","3. PPO 업데이트","3. PPO update","점수로 정책을 업데이트하는 단계","점수 r(y)","PPO","정책 LM"),
            ("kl","4. KL 비교","4. KL check","기준 모델과 정책을 비교하는 단계","정책 LM","KL penalty","기준 LM")]
    for sid,lab,en,aria,a,b,c in pieces:
        rlhf_states.append((sid,lab,en,aria,'<div class="flow">'+card(a,a,"입력")+'<span class="arrow">→</span>'+card(b,b,"현재 단계","active")+'<span class="arrow">→</span>'+card(c,c,"출력")+'</div>'))
    direct("rlhf-pipeline-states","RLHF — 채점 모델과 PPO가 연결된 파이프라인","생성·채점·업데이트·KL의 4상태",
      rlhf_states,'<math><mrow><mi>max</mi><mi>E</mi><mo>[</mo><mi>r</mi><mo>(</mo><mi>y</mi><mo>)</mo><mo>]</mo><mo>−</mo><mi>β</mi><mi>KL</mi></mrow></math> — reward model은 파이프라인의 채점 부품입니다.',
      {"kind":"diagram","fixture":{},"claims":[]})

    direct("rl-concept-map","10장 개념 지도 — 공통 질문 뒤에서 경로가 갈라집니다","단일 사슬 오해를 막는 분기 지도",
      [("main","10장 개념 지도","chapter map","MDP 공통 질문에서 환경 강화학습과 LLM 선호 최적화가 갈라지는 지도",
        '<div class="flow">'+card("공통 질문","shared questions","상태 · 행동 · 결과 신호","active")+'</div><div class="split"><div class="card branch"><strong>게임·로봇</strong>환경 경험 → value/critic → policy gradient · PPO</div><div class="card branch alt"><strong>LLM 정렬</strong>RLHF: reward model → PPO<br>DPO: 선호 쌍 → 직접 손실</div></div>')],
      '<math><mrow><mi>목표</mi><mo>:</mo><mi>더</mi><mi>나은</mi><mi>정책</mi></mrow></math> — 목표는 공유하지만 학습 경로는 같지 않습니다.',
      {"kind":"diagram","fixture":{},"claims":[]})

    board='<div class="board">'+''.join(f'<span class="stone {c}"></span>' for c in ["","b","","","","w","","b","","","","","w","","","","b","","","","","","w","",""])+'</div>'
    game_states=[
      ("policy","1. 정책망","1. policy network","정책망이 후보 수 확률을 내는 장면",'<div class="split">'+card("바둑판 상태 s","board state",board)+card("정책망 π","policy network",'<div class="bars"><div class="barrow"><span>d5</span><i class="bar" style="width:52%"></i><b>0.52</b></div><div class="barrow"><span>c3</span><i class="bar" style="width:31%"></i><b>0.31</b></div><div class="barrow"><span>g7</span><i class="bar" style="width:17%"></i><b>0.17</b></div></div>',"active")+'</div>'),
      ("value","2. 가치망","2. value network","가치망이 승리 확률 0.72를 내는 장면",'<div class="split">'+card("바둑판 상태 s","board state",board)+card("가치망 V","value network","승리 가능성 <strong>0.72</strong>","active")+'</div>'),
      ("learn","3. 학습","3. learning","승패 보상이 두 망의 학습 목표에 반영되는 장면",'<div class="flow">'+card("대국 결과","game result","승리 r=+1","accent")+'<span class="arrow">→</span>'+card("정책망 목표","policy target","더 좋은 후보 수")+'<span class="arrow">+</span>'+card("가치망 목표","value target","승패 예측")+'</div><span class="tag">역할은 actor/critic과 닮지만 MCTS가 결합된 별도 시스템</span>')]
    direct("game-ai-policy-value-states","게임 AI — 정책망·가치망·탐색의 역할","actor-critic과의 역할 유사성 및 알고리즘 경계",
      game_states,'<math><mrow><mi>π</mi><mo>(</mo><mi>a</mi><mo>|</mo><mi>s</mi><mo>)</mo><mo>+</mo><mi>V</mi><mo>(</mo><mi>s</mi><mo>)</mo><mo>+</mo><mi>MCTS</mi></mrow></math> — 역할 대응은 같음이 아니라 유사성입니다.',
      {"kind":"numeric","fixture":{"moves":[.52,.31,.17],"value":.72},"claims":[
       {"id":"move-sum","shown_as":"후보 수 확률합 1","js":"VIZMATH.sum(moves)","ref":"sum(moves)","value":1,"tol":1e-9,"in_asset":False},
       {"id":"board-value","shown_as":"가치망 0.72","js":"VIZMATH.id(value)","ref":"Rational(72,100)","value":.72,"tol":1e-9,"in_asset":"0.72"}]},
      panel_min_height=200)

    llm_states=[
      ("state","1. 상태","1. state","프롬프트와 생성 문맥이 상태인 장면",card("상태 s","state s","프롬프트 + 지금까지의 토큰","active")),
      ("action","2. 행동","2. action","언어모델이 다음 토큰 확률을 내는 장면",card("정책 LM","policy LM",'<div class="bars"><div class="barrow"><span>helpful</span><i class="bar" style="width:46%"></i><b>0.46</b></div><div class="barrow"><span>safe</span><i class="bar" style="width:33%"></i><b>0.33</b></div><div class="barrow"><span>pizza</span><i class="bar" style="width:2%"></i><b>0.02</b></div></div>',"active")),
      ("reward","3. 보상","3. reward","RLHF에만 명시적 보상 모델 점수가 있는 장면",'<div class="split">'+card("RLHF 경로","RLHF path","답변 y → reward model → r(y)","active")+card("DPO 경로","DPO path","명시적 r(y) 없음","")+'</div>'),
      ("update","4. 업데이트","4. update","RLHF와 DPO 업데이트 경로가 갈라지는 장면",'<div class="split">'+card("RLHF","RLHF","reward model 점수 → PPO","active")+card("DPO","DPO","chosen/rejected → 직접 정책 손실","")+'</div>')]
    direct("llm-alignment-loop-states","LLM 정렬 — RLHF와 DPO는 업데이트 경로가 다릅니다","MDP 네 자리 안에서 RLHF와 DPO 경계를 구분",
      llm_states,'<math><mrow><mi>RLHF</mi><mo>:</mo><mi>r</mi><mo>(</mo><mi>y</mi><mo>)</mo><mo>→</mo><mi>PPO</mi><mspace width="1em"/><mi>DPO</mi><mo>:</mo><msub><mi>y</mi><mi>w</mi></msub><mo>≻</mo><msub><mi>y</mi><mi>l</mi></msub><mo>→</mo><mi>loss</mi></mrow></math>',
      {"kind":"numeric","fixture":{"tokens":[.46,.33,.02]},"claims":[
       {"id":"shown-token-mass","shown_as":"보이는 세 토큰 확률합 0.81","js":"VIZMATH.sum(tokens)","ref":"sum(tokens)","value":.81,"tol":1e-9,"in_asset":False}]},
      panel_min_height=112)


EXPOSED = {
 "mdp-step-cycle-states","mdp-five-pieces","value-iteration-convergence-states",
 "bellman-backup-states","action-prob-shift-states","pg-formula-code-map",
 "advantage-baseline-states","ppo-clipping-states","pairwise-preference-flow",
 "sigmoid-preference-states","rlhf-pipeline-states","rl-concept-map",
 "game-ai-policy-value-states","llm-alignment-loop-states"}


def update_index():
    data=json.loads(INDEX.read_text(encoding="utf-8"))
    for i,item in enumerate(data["items"]):
        if item["id"] not in EXPOSED: continue
        data["items"][i]={"id":item["id"],"title":item["title"],"type":"interactive",
          "bound_section":item["bound_section"],"asset":f'{item["id"]}.html',
          "sandbox":{"iframe_attrs":"allow-scripts",
            "csp":"default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'",
            "max_height_px":600}}
    INDEX.write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")


if __name__=="__main__":
    build_value_iteration();build_bellman();build_action_prob();build_advantage();build_ppo();build_sigmoid()
    build_direct();update_index()
    print("built 14/14 chapter-10 HTML assets and updated index references")
