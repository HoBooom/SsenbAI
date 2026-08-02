#!/usr/bin/env python3
"""챕터 11에 노출된 frames 16건을 자체완결 HTML로 이관한다.

원래 frames와 생성 소스는 건드리지 않는다. 이 파일은 보존된 v2 소스를 fixture
모듈로 읽고, 수치 플롯 12건은 mplsvg(경로 C), 자유 배치 도식 4건은 직접 HTML
(경로 A)로 생성한다. 상태 id·순서·fixture는 기존 index.json과 동일하다.
"""
from __future__ import annotations

import html
import importlib.util
import json
import os
import re
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[6]
VIZ = ROOT / "tools" / "viz"
HERE = Path(__file__).resolve().parent
OUT = HERE.parent
sys.path.insert(0, str(VIZ))

from fonts import L  # noqa: E402
from mplsvg import P, write2d_mpl  # noqa: E402
from svgkit import _CSS, _tokens_root  # noqa: E402


def old(name: str):
    path = HERE / f"{name}.py"
    spec = importlib.util.spec_from_file_location("legacy_" + name.replace("-", "_"), path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def axes(ax, xlim, ylim, xlabel="", ylabel="", *, xlog=False, ylog=False):
    if xlog:
        ax.set_xscale("log")
    if ylog:
        ax.set_yscale("log")
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color(P.FAINT)
    ax.tick_params(colors=P.MUTED, labelsize=11)
    ax.grid(axis="y", color=P.HAIRLINE, linewidth=1)
    ax.set_xlabel(xlabel, fontsize=12, color=P.MUTED)
    ax.set_ylabel(ylabel, fontsize=12, color=P.MUTED)


ARGMIN_JS = """
var VIZMATH=(function(){
 function argmin(a){var j=0;for(var i=1;i<a.length;i++){if(a[i]<a[j])j=i;}return j;}
 function diff(a,b){return a-b;}
 function ratio(a,b){return a/b;}
 function mean(a){return a.reduce(function(s,x){return s+x;},0)/a.length;}
 function std(a){var m=mean(a);return Math.sqrt(mean(a.map(function(x){return (x-m)*(x-m);})));}
 function mse(a,b){return mean(a.map(function(x,i){var e=x-b[i];return e*e;}));}
 function polyval(c,xs){return xs.map(function(x){return c.reduce(function(y,a){return y*x+a;},0);});}
 function slope(x,y){var xm=mean(x),ym=mean(y),num=0,den=0;for(var i=0;i<x.length;i++){num+=(x[i]-xm)*(y[i]-ym);den+=(x[i]-xm)*(x[i]-xm);}return num/den;}
 function logs(a){return a.map(function(x){return Math.log(x);});}
 function log10s(a){return a.map(function(x){return Math.log(x)/Math.LN10;});}
 function biasRadius(p){var xs=p.map(function(r){return r[0];}),ys=p.map(function(r){return r[1];});return Math.hypot(mean(xs),mean(ys));}
 function spread(p){var mx=mean(p.map(function(r){return r[0];})),my=mean(p.map(function(r){return r[1];}));return mean(p.map(function(r){return (r[0]-mx)*(r[0]-mx)+(r[1]-my)*(r[1]-my);}));}
 function occupied(p,d,b){var seen={};p.forEach(function(row){seen[row.slice(0,d).map(function(x){return Math.floor(x*b);}).join(',')]=true;});return Object.keys(seen).length;}
 function powerLoss(n,d,base,exp){return base+Math.pow(n,-exp)+Math.pow(d,-exp);}
 return {argmin:argmin,diff:diff,ratio:ratio,mean:mean,std:std,mse:mse,
  polyval:polyval,slope:slope,logs:logs,log10s:log10s,biasRadius:biasRadius,
  spread:spread,occupied:occupied,powerLoss:powerLoss};
})();
"""


def write_plot(name, *, title, purpose, states, note, math=None, readout=None,
               legend=None, w=6.4, h=3.45):
    path = OUT / f"{name}.html"
    write2d_mpl(
        str(path), title=title, purpose=purpose, kicker=L("11장 · 일반화", "chapter 11 · generalization"),
        h1=title, states=states, note=note, math=math or {"kind": "diagram", "fixture": {}, "claims": []},
        math_js=ARGMIN_JS if math and math.get("claims") else None,
        readout=readout, legend=legend, w=w, h=h, seed="legacy fixture preserved")
    text = path.read_text()
    text = text.replace('<html lang="en">', '<html lang="ko">')
    text = text.replace("</style></head>", "body{overflow:hidden}.stage{padding:8px}</style></head>")
    # mplsvg는 tight bbox를 쓰므로 상태별 주석 폭에 따라 viewBox가 달라질 수 있다.
    # 모든 상태의 잉크를 포함하는 합집합 viewBox로 통일해 버튼 전환 시 내부 점프를 없앤다.
    boxes = [tuple(map(float, x)) for x in re.findall(r'viewBox="([^ ]+) ([^ ]+) ([^ ]+) ([^"]+)"', text)]
    if boxes:
        x0 = min(x for x, _, _, _ in boxes); y0 = min(y for _, y, _, _ in boxes)
        x1 = max(x + w0 for x, _, w0, _ in boxes); y1 = max(y + h0 for _, y, _, h0 in boxes)
        common = f'viewBox="{x0:g} {y0:g} {x1-x0:g} {y1-y0:g}"'
        text = re.sub(r'viewBox="[^ ]+ [^ ]+ [^ ]+ [^"]+"', common, text)
    path.write_text(text)


def train_val():
    m = old("train-val-epoch-states")
    def base(ax):
        axes(ax, (0, 30), (0, 2.6), L("에폭(epoch)", "epoch"), L("손실(loss)", "loss"))
        ax.plot(m.E, m.TRAIN, color=P.PRIMARY, linewidth=2.8)
        ax.plot(m.E, m.VAL, color=P.ORANGE, linewidth=2.8)
    def early(ax, _):
        base(ax); ax.axvspan(0, 6, color=P.PRIMARY_SOFT); ax.text(3, 2.35, L("함께 하락", "both falling"), ha="center", fontsize=13, color=P.INK, fontweight="bold")
    def best(ax, _):
        base(ax); ax.axvline(m.EBEST, color=P.FAINT, linestyle="--"); ax.scatter([m.EBEST], [m.VBEST], s=100, color=P.ACCENT, zorder=5)
        ax.annotate(L("최저 검증 손실", "lowest validation loss"), (m.EBEST, m.VBEST), (16, 1.25), color=P.ACCENT, fontsize=12, arrowprops={"arrowstyle":"->","color":P.ACCENT})
    def overfit(ax, _):
        base(ax); ax.axvspan(m.EBEST, 30, color=P.ACCENT_SOFT); ax.text(22, 2.35, L("과적합 구간", "overfitting"), ha="center", fontsize=13, color=P.ACCENT, fontweight="bold")
    vals = [float(x) for x in m.VAL]
    math = {"kind":"numeric","fixture":{"epochs":[float(x) for x in m.E],"val":vals},"claims":[{"id":"best-index","js":"VIZMATH.argmin(val)","ref":"sorted(range(len(val)), key=lambda i: val[i])[0]","value":int(m.IBEST),"in_asset":False}]}
    write_plot("train-val-epoch-states", title=L("학습 곡선: 검증 손실의 최저점", "training curves: validation minimum"), purpose="train/validation divergence", states=[("early",L("학습 초반","early"),"초반 두 손실이 함께 하락",early),("best",L("최적 지점","best"),"검증 손실 최저점",best),("overfit",L("과적합 구간","overfit"),"최저점 뒤 검증 손실 반등",overfit)], note='<math display="inline"><msub><mi>L</mi><mi>val</mi></msub></math>이 가장 낮은 지점 뒤로 두 곡선이 갈라집니다.', math=math, legend=[(L("훈련","train"),"var(--viz-primary)"),(L("검증","validation"),"var(--viz-orange)")])


def true_trend():
    m = old("true-trend-vs-memorize")
    def draw(ax, _):
        axes(ax, (0,3), (-2.2,2.2), L("입력 x","input x"), L("출력 y","output y"))
        ax.scatter(m.X,m.Y,s=45,color=P.INK,zorder=4); ax.plot(m.XS,m.TRUE,color=P.MUTED,linewidth=2.5); ax.plot(m.XF,m.FIT,color=P.PRIMARY,linewidth=2.5)
    x=[float(v) for v in m.X]; y=[float(v) for v in m.Y]; coef=[float(v) for v in m.COEF]
    fit_rmse=float(np.sqrt(np.mean((np.polyval(m.COEF,m.X)-m.Y)**2)))
    math={"kind":"numeric","fixture":{"x":x,"y":y,"coef":coef},"claims":[
        {"id":"degree-nine-fit-rmse","js":"Math.sqrt(VIZMATH.mse(VIZMATH.polyval(coef,x),y))","ref":"np.sqrt(np.mean((np.polyval(coef,x)-np.array(y))**2))","value":fit_rmse,"in_asset":False}]}
    write_plot("true-trend-vs-memorize", title=L("참 추세와 잡음 암기", "true trend versus memorization"), purpose="smooth trend versus degree-nine interpolation", states=[("compare",L("추세 vs 암기","trend vs memorize"),"같은 점 위 참 추세와 9차 적합 비교",draw)], note="회색은 반복될 추세, 파랑은 12개 표본의 잡음까지 따라간 9차 적합입니다.", math=math, legend=[(L("참 추세","true trend"),"var(--viz-muted)"),(L("9차 적합","degree-9 fit"),"var(--viz-primary)")])


def dartboard():
    m=old("bias-variance-dartboard-states")
    def make(key):
        def draw(ax,_):
            ax.set_aspect("equal"); axes(ax,(-5,5),(-5,5)); ax.set_xticks([]); ax.set_yticks([])
            for r in [1,2,3,4]: ax.add_patch(__import__('matplotlib').patches.Circle((0,0),r,fill=False,color=P.FAINT,linewidth=1.3))
            cfg=m.STATES[key]; pts=m.BASE_PTS*cfg["scale"]+np.array(cfg["center"]); ax.scatter(pts[:,0],pts[:,1],s=48,color=P.PRIMARY); ax.scatter([pts[:,0].mean()],[pts[:,1].mean()],marker="x",s=130,color=P.ACCENT,linewidths=3); ax.scatter([0],[0],marker="+",s=160,color=P.INK,linewidths=2)
        return draw
    states=[]
    for sid,lab in [("low-low",L("둘 다 낮음","both low")),("high-bias",L("편향 큼","high bias")),("high-var",L("분산 큼","high variance"))]: states.append((sid,lab,f"과녁 상태 {lab}",make(sid)))
    clouds={}
    for sid,cfg in m.STATES.items():
        clouds[sid]=[[float(x),float(y)] for x,y in (m.BASE_PTS*cfg["scale"]+np.array(cfg["center"]))]
    claims=[]
    for sid in ("low-low","high-bias","high-var"):
        safe=sid.replace("-","_")
        claims.extend([
            {"id":sid+"-bias-radius","js":f"VIZMATH.biasRadius({safe})","ref":f"np.linalg.norm(np.mean(np.array({safe}),axis=0))","in_asset":False},
            {"id":sid+"-spread","js":f"VIZMATH.spread({safe})","ref":f"np.mean(np.sum((np.array({safe})-np.mean(np.array({safe}),axis=0))**2,axis=1))","in_asset":False}])
    math={"kind":"numeric","fixture":{k.replace("-","_"):v for k,v in clouds.items()},"claims":claims}
    write_plot("bias-variance-dartboard-states", title=L("과녁으로 구분하는 편향과 분산", "bias and variance on a target"), purpose="mean offset versus prediction spread", states=states, note="검은 +는 참값, 붉은 X는 평균 예측입니다. 평균의 위치가 편향, 점 구름의 폭이 분산입니다.", math=math, legend=[(L("예측","predictions"),"var(--viz-primary)"),(L("평균","mean"),"var(--viz-accent)")],w=5.2,h=3.8)


def ushape():
    m=old("bias-variance-ushape-states")
    def base(ax): axes(ax,(0,10),(0,3.2),L("모델 복잡도","model complexity"),L("오차","error")); ax.plot(m.C,m.BIAS2,color=P.PRIMARY,linewidth=2.7); ax.plot(m.C,m.VAR,color=P.ORANGE,linewidth=2.7); ax.axhline(m.NOISE,color=P.FAINT,linestyle="--")
    def two(ax,_): base(ax)
    def total(ax,_): base(ax); ax.plot(m.C,m.TOTAL,color=P.INK,linewidth=3); ax.scatter([m.C[m.IMIN]],[m.TOTAL[m.IMIN]],s=100,color=P.ACCENT,zorder=5)
    total_vals=[float(v) for v in m.TOTAL]
    math={"kind":"numeric","fixture":{"complexity":[float(v) for v in m.C],"total":total_vals},"claims":[
        {"id":"minimum-index","js":"VIZMATH.argmin(total)","ref":"sorted(range(len(total)),key=lambda i: total[i])[0]","value":int(m.IMIN),"in_asset":False},
        {"id":"minimum-error","js":"total[VIZMATH.argmin(total)]","ref":"min(total)","value":float(m.TMIN),"in_asset":False}]}
    write_plot("bias-variance-ushape-states", title=L("편향과 분산의 합은 U자", "bias plus variance makes a U"), purpose="opposing terms create minimum total error", states=[("two-curves",L("두 곡선","two curves"),"편향은 하락하고 분산은 상승",two),("u-shape",L("합의 U자","sum U-shape"),"총오차 U자 최저점",total)], note="복잡도를 키우면 편향은 줄고 분산은 늘어납니다. 둘과 잡음을 더한 총오차의 바닥이 균형점입니다.", math=math, legend=[(L("편향²","bias²"),"var(--viz-primary)"),(L("분산","variance"),"var(--viz-orange)"),(L("총오차","total"),"var(--viz-ink)")])


def weight_decay():
    m=old("weight-decay-fit-states")
    def make(key):
        def draw(ax,_):
            curve,tr,va,_,_=m.STATES[key]; axes(ax,(-1,1),(-1.85,1.85),L("입력 x","input x"),L("예측","prediction")); ax.scatter(m.XT,m.YT,s=35,color=P.INK,zorder=4); ax.plot(m.XS,np.sin(1.5*m.XS),color=P.MUTED,linestyle="--",linewidth=2); ax.plot(m.XS,np.clip(curve,-1.85,1.85),color=P.PRIMARY,linewidth=2.6); ax.text(-.92,1.55,f"train {tr:.3f} · val {va:.3f}",fontsize=12,color=P.INK,fontweight="bold")
        return draw
    def predictions(lam,x):
        xt=np.vander(m.XT,m.DEG+1,increasing=True)
        w=np.linalg.solve(xt.T@xt+lam*np.eye(m.DEG+1),xt.T@m.YT)
        return np.vander(x,m.DEG+1,increasing=True)@w
    fixture={"train_y":[float(v) for v in m.YT],"val_y":[float(v) for v in m.YV],
             "train_pred_0":[float(v) for v in predictions(0.0,m.XT)],"val_pred_0":[float(v) for v in predictions(0.0,m.XV)],
             "train_pred_1":[float(v) for v in predictions(1.0,m.XT)],"val_pred_1":[float(v) for v in predictions(1.0,m.XV)]}
    math={"kind":"numeric","fixture":fixture,"claims":[
        {"id":"train-mse-no-penalty","js":"VIZMATH.mse(train_pred_0,train_y)","ref":"np.mean((np.array(train_pred_0)-np.array(train_y))**2)","value":float(m.TR0),"in_asset":"0.013"},
        {"id":"val-mse-no-penalty","js":"VIZMATH.mse(val_pred_0,val_y)","ref":"np.mean((np.array(val_pred_0)-np.array(val_y))**2)","value":float(m.VA0),"in_asset":"0.101"},
        {"id":"train-mse-with-decay","js":"VIZMATH.mse(train_pred_1,train_y)","ref":"np.mean((np.array(train_pred_1)-np.array(train_y))**2)","value":float(m.TR1),"in_asset":"0.070"},
        {"id":"val-mse-with-decay","js":"VIZMATH.mse(val_pred_1,val_y)","ref":"np.mean((np.array(val_pred_1)-np.array(val_y))**2)","value":float(m.VA1),"in_asset":"0.078"}]}
    write_plot("weight-decay-fit-states", title=L("Weight decay가 검증 오차를 줄이는 장면", "weight decay and validation error"), purpose="same degree and data, penalty only changes", states=[("no-penalty",L("벌점 없음","no penalty"),"람다 0의 과적합 곡선",make("no-penalty")),("with-decay",L("weight decay 적용","with decay"),"람다 1의 완만한 곡선",make("with-decay"))], note='<math display="inline"><mrow><mi>L</mi><mo>+</mo><mi>λ</mi><mo>‖</mo><mi>w</mi><msup><mo>‖</mo><mn>2</mn></msup></mrow></math>에서 벌점만 바꾸어 검증 MSE가 0.101에서 0.078로 줄었습니다.', math=math)


def layer_norm():
    m=old("layer-norm-activation-states")
    def make(key):
        def draw(ax,_):
            vals,_,_=m.STATES[key]; axes(ax,(-.6,7.6),(-7,17),L("유닛","unit"),L("활성값","activation")); ax.axhline(0,color=P.FAINT); ax.bar(range(8),vals,color=P.PRIMARY,width=.7); ax.text(.0,15.2,f"mean {np.mean(vals):.2f} · std {np.std(vals):.2f}",fontsize=12,color=P.INK,fontweight="bold")
        return draw
    states=[("spread",L("넓게 퍼짐","spread"),"표준편차 4.83",make("spread")),("shifted",L("평균 이동","shifted"),"평균 10.0",make("shifted")),("normed",L("정규화 후","normalized"),"평균 0 표준편차 1",make("normed"))]
    fixture={k:[float(x) for x in v[0]] for k,v in m.STATES.items()}
    claims=[]
    shown={"spread":("1.74","4.83"),"shifted":("10.04","2.90"),"normed":("0.00","1.00")}
    for key in ("spread","shifted","normed"):
        claims.extend([
            {"id":key+"-mean","js":f"VIZMATH.mean({key})","ref":f"np.mean({key})","in_asset":shown[key][0]},
            {"id":key+"-std","js":f"VIZMATH.std({key})","ref":f"np.std({key})","in_asset":shown[key][1]}])
    math={"kind":"numeric","fixture":fixture,"claims":claims}
    write_plot("layer-norm-activation-states", title=L("층 정규화 전후의 활성값", "activations before and after layer norm"), purpose="mean and standard deviation normalization", states=states, note='<math display="inline"><mfrac><mrow><mi>x</mi><mo>−</mo><mi>μ</mi></mrow><mi>σ</mi></mfrac></math>를 적용하면 모양은 유지하면서 평균 0, 표준편차 1이 됩니다.', math=math)


def cosine_hist():
    m=old("cosine-histogram-dims-states")
    samples=[]
    for d in (3,50,1000): samples.append((d,m.cosine_samples(d)))
    def make(d,cos):
        def draw(ax,_):
            axes(ax,(-1,1),(0,700),L("코사인 유사도","cosine similarity"),L("쌍의 수","pairs")); ax.hist(cos,bins=m.BINS,color=P.PRIMARY,edgecolor=P.PAPER); ax.text(-.92,630,f"d={d} · std={np.std(cos):.3f}",fontsize=12,color=P.INK,fontweight="bold")
        return draw
    states=[(f"d-{d}",f"d = {d}",f"{d}차원 코사인 유사도 분포",make(d,c)) for d,c in samples]
    fixture={f"cos_{d}":[float(v) for v in c] for d,c in samples}
    claims=[]
    for d,shown in ((3,"0.573"),(50,"0.141"),(1000,"0.031")):
        claims.append({"id":f"std-d-{d}","js":f"VIZMATH.std(cos_{d})","ref":f"np.std(cos_{d})","in_asset":shown})
    math={"kind":"numeric","fixture":fixture,"claims":claims}
    write_plot("cosine-histogram-dims-states", title=L("차원이 커질수록 0에 모이는 유사도", "cosine similarities concentrate near zero"), purpose="same random experiment across dimensions", states=states, note="세 상태는 같은 시드와 2,000쌍을 사용합니다. 차원이 커질수록 분포 폭인 표준편차가 0.573 → 0.141 → 0.031로 줄어듭니다.", math=math)


def close_scores():
    m=old("close-scores-ranking")
    def draw(ax,_):
        labels=[x[0] for x in m.DOCS]; vals=[x[1] for x in m.DOCS]; ax.barh(labels[::-1],vals[::-1],color=[P.FAINT,P.ORANGE,P.PRIMARY]); ax.set_xlim(0,.5); ax.tick_params(labelsize=12,colors=P.MUTED); ax.set_xlabel(L("코사인 유사도","cosine similarity"),fontsize=12,color=P.MUTED); ax.spines[:].set_visible(False)
        for y,v in enumerate(vals[::-1]): ax.text(v+.008,y,f"{v:.2f}",va="center",fontsize=13,color=P.INK,fontweight="bold")
    scores=[float(x[1]) for x in m.DOCS]
    math={"kind":"numeric","fixture":{"scores":scores},"claims":[
        {"id":"top1-top3-gap","js":"Math.max.apply(null,scores)-Math.min.apply(null,scores)","ref":"max(scores)-min(scores)","value":0.04,"in_asset":"0.04"}]}
    write_plot("close-scores-ranking", title=L("촘촘하게 붙은 검색 점수", "crowded retrieval scores"), purpose="top one to top three differs by only 0.04", states=[("ranking",L("점수 랭킹","score ranking"),"문서 세 개 점수 0.43 0.41 0.39",draw)], note="1위 0.43과 3위 0.39의 차이는 0.04뿐입니다. 작은 전처리 변화가 순위를 바꿀 수 있어 재랭킹이 필요합니다.", math=math,w=6.0,h=2.9)


def scaling():
    m=old("scaling-law-loglog-states"); N,Ls,alpha,a=m.make_data()
    def linear(ax,_): axes(ax,(N.min(),N.max()),(Ls.min()*.8,Ls.max()*1.1),L("데이터 크기 N","data size N"),L("손실 L","loss L")); ax.plot(N,Ls,"o-",color=P.PRIMARY,linewidth=2)
    def loglog(ax,_): axes(ax,(N.min(),N.max()),(Ls.min()*.8,Ls.max()*1.1),L("데이터 크기 N (log)","data size N (log)"),L("손실 L (log)","loss L (log)"),xlog=True,ylog=True); ax.plot(N,Ls,"o-",color=P.PRIMARY,linewidth=2)
    fixture={"sizes":[float(v) for v in N],"losses":[float(v) for v in Ls]}
    math={"kind":"numeric","fixture":fixture,"claims":[
        {"id":"fitted-alpha","js":"-VIZMATH.slope(VIZMATH.logs(sizes),VIZMATH.logs(losses))","ref":"-np.polyfit(np.log(sizes),np.log(losses),1)[0]","value":float(alpha),"in_asset":False}]}
    write_plot("scaling-law-loglog-states", title=L("같은 데이터를 log-log 축에서 읽기", "the same data on log-log axes"), purpose="power law becomes a line without changing data", states=[("linear-axes",L("선형 축","linear axes"),"선형 축에서 왼쪽에 몰린 점",linear),("loglog-axes",L("log-log 축","log-log axes"),"로그 축에서 직선이 된 같은 점",loglog)], note='<math display="inline"><mrow><mi>L</mi><mo>≈</mo><mi>a</mi><msup><mi>N</mi><mrow><mo>−</mo><mi>α</mi></mrow></msup></mrow></math>의 같은 12개 점입니다. 축만 바뀌며 fixture는 바뀌지 않습니다.', math=math)


def slope_triangle():
    m=old("loglog-slope-triangle")
    def draw(ax,_):
        axes(ax,(2.8,6.2),(-.3,.3),L("log₁₀ N","log10 N"),L("log₁₀ L","log10 L")); ax.scatter(m.X,m.Y,s=55,color=P.PRIMARY,zorder=4); xx=np.array([2.8,6.2]); ax.plot(xx,m.slope*xx+m.intercept,color=P.PRIMARY,linewidth=2.5); ax.plot([4,5,5],[m.slope*4+m.intercept,m.slope*4+m.intercept,m.slope*5+m.intercept],color=P.ACCENT,linewidth=2.2); ax.text(4.5,.02,L("run = 1","run = 1"),fontsize=12,color=P.ACCENT); ax.text(5.05,-.07,f"rise = {m.slope:.3f}",fontsize=12,color=P.ACCENT)
    fixture={"sizes":[float(v) for v in m.N],"losses":[float(v) for v in m.L]}
    math={"kind":"numeric","fixture":fixture,"claims":[
        {"id":"loglog-slope","js":"VIZMATH.slope(VIZMATH.log10s(sizes),VIZMATH.log10s(losses))","ref":"np.polyfit(np.log10(sizes),np.log10(losses),1)[0]","value":float(m.slope),"in_asset":"-0.142"}]}
    write_plot("loglog-slope-triangle", title=L("직선 기울기가 지수 α", "the line slope is exponent alpha"), purpose="slope triangle translates fitted line to exponent", states=[("triangle",L("기울기 삼각형","slope triangle"),"log-log 직선의 run 1 rise -0.142",draw)], note='<math display="inline"><mrow><mtext>기울기</mtext><mo>=</mo><mfrac><mtext>rise</mtext><mtext>run</mtext></mfrac><mo>=</mo><mo>−</mo><mi>α</mi></mrow></math>이므로 이 그림에서는 α≈0.142입니다.', math=math)


def budget():
    m=old("compute-budget-balance-states"); ns=np.logspace(np.log10(.28),np.log10(30),120); ds=np.logspace(np.log10(.28),np.log10(60),120); NN,DD=np.meshgrid(ns,ds); Z=m.loss(NN,DD)
    def make(key):
        def draw(ax,_):
            axes(ax,(.28,30),(.28,60),L("모델 N (B)","model N (B)"),L("데이터 D (B)","data D (B)"),xlog=True,ylog=True); ax.contour(NN,DD,Z,levels=[1.88,1.95,2.12,2.4],colors=[P.ACCENT,P.ORANGE,P.PRIMARY,P.FAINT],linewidths=1.8); ax.plot(ns,m.BUDGET/ns,color=P.INK,linewidth=2); n,d=m.POINTS[key]; ax.scatter([n],[d],s=110,color=P.ACCENT,zorder=5); ax.text(n*1.15,d*1.12,f"L={m.loss(n,d):.2f}",fontsize=12,color=P.INK,fontweight="bold")
        return draw
    states=[("data-heavy",L("데이터 쏠림","data-heavy"),"모델 0.5B 데이터 24B",make("data-heavy")),("model-heavy",L("모델 쏠림","model-heavy"),"모델 10B 데이터 1.2B",make("model-heavy")),("balanced",L("균형","balanced"),"모델과 데이터 약 3.5B",make("balanced"))]
    fixture={"base":0.5,"exponent":0.3}
    claims=[]
    shown={"data-heavy":"2.12","model-heavy":"1.95","balanced":"1.88"}
    for key,(n,d) in m.POINTS.items():
        safe=key.replace("-","_"); fixture[safe+"_n"]=float(n); fixture[safe+"_d"]=float(d)
        claims.extend([
            {"id":key+"-budget","js":f"{safe}_n*{safe}_d","ref":f"{safe}_n*{safe}_d","value":12.0,"in_asset":"12"},
            {"id":key+"-loss","js":f"VIZMATH.powerLoss({safe}_n,{safe}_d,base,exponent)","ref":f"base+{safe}_n**(-exponent)+{safe}_d**(-exponent)","value":float(m.loss(n,d)),"in_asset":shown[key]}])
    math={"kind":"numeric","fixture":fixture,"claims":claims}
    write_plot("compute-budget-balance-states", title=L("고정 예산에서 모델과 데이터 배분", "model-data balance under fixed compute"), purpose="same budget line, lowest contour near balance", states=states, note='<math display="inline"><mrow><mi>N</mi><mo>×</mo><mi>D</mi><mo>=</mo><mn>12</mn></mrow></math> 예산선 위에서 등고선 값이 가장 낮은 균형점을 찾습니다.', math=math)


def loss_pattern():
    m=old("loss-pattern-diagnosis-states")
    def make(key):
        def draw(ax,_):
            c=m.CURVES[key]; axes(ax,(0,30),(0,1.7),L("에폭","epoch"),L("손실","loss")); ax.plot(m.E,c["train"],color=P.PRIMARY,linewidth=2.7); ax.plot(m.E,c["val"],color=P.ORANGE,linewidth=2.7); ax.text(15,1.52,L("편향 큼 → 용량·특징 점검","high bias → capacity/features") if key=="high-bias" else L("분산 큼 → 데이터·정칙화","high variance → data/regularization"),ha="center",fontsize=12,color=P.ACCENT,fontweight="bold")
        return draw
    fixture={}
    for key,c in m.CURVES.items():
        safe=key.replace("-","_"); fixture[safe+"_train"]=[float(v) for v in c["train"]]; fixture[safe+"_val"]=[float(v) for v in c["val"]]
    math={"kind":"numeric","fixture":fixture,"claims":[
        {"id":"high-bias-final-gap","js":"high_bias_val[high_bias_val.length-1]-high_bias_train[high_bias_train.length-1]","ref":"high_bias_val[-1]-high_bias_train[-1]","in_asset":False},
        {"id":"high-variance-val-minimum-index","js":"VIZMATH.argmin(high_variance_val)","ref":"sorted(range(len(high_variance_val)),key=lambda i: high_variance_val[i])[0]","in_asset":False},
        {"id":"high-variance-final-gap","js":"high_variance_val[high_variance_val.length-1]-high_variance_train[high_variance_train.length-1]","ref":"high_variance_val[-1]-high_variance_train[-1]","in_asset":False}]}
    write_plot("loss-pattern-diagnosis-states", title=L("학습 로그에서 원인과 처방 읽기", "diagnose from training curves"), purpose="two curve patterns imply different action", states=[("high-bias",L("패턴 1 — 둘 다 높음","pattern 1 — both high"),"훈련 검증 손실 모두 높음",make("high-bias")),("high-variance",L("패턴 2 — train만 낮음","pattern 2 — train only low"),"훈련만 낮고 검증은 반등",make("high-variance"))], note="두 곡선이 모두 높으면 표현력·특징을, 훈련만 낮고 격차가 크면 데이터·정칙화를 먼저 점검합니다.", math=math,legend=[(L("훈련","train"),"var(--viz-primary)"),(L("검증","validation"),"var(--viz-orange)")])


def direct_doc(name, title, states, note, math=None, *, title_en=None, note_en=None):
    """경로 A 문서. 신규 상태는 (id, ko, en, svg)로 영어 원문을 보존한다."""
    legacy=all(len(state)==3 for state in states) and title_en is None and note_en is None
    normalized=[]
    for state in states:
        if len(state)==3:
            sid,lab,svg=state; lab_en=lab
        else:
            sid,lab,lab_en,svg=state
        normalized.append((sid,lab,lab_en,svg))
    if legacy:
        buttons="" if len(normalized)==1 else '<div class="steps" role="group" aria-label="그림 상태">'+"".join(f'<button type="button" data-s="{sid}" aria-pressed="{"true" if i==0 else "false"}">{html.escape(lab)}</button>' for i,(sid,lab,_,_) in enumerate(normalized))+"</div>"
    else:
        buttons="" if len(normalized)==1 else '<div class="steps" role="group" aria-label="그림 상태" data-en="diagram state">'+"".join(f'<button type="button" data-s="{sid}" data-en="{html.escape(lab_en)}" aria-pressed="{"true" if i==0 else "false"}">{html.escape(lab)}</button>' for i,(sid,lab,lab_en,_) in enumerate(normalized))+"</div>"
    frames="".join(f'<div class="frame{" on" if i==0 else ""}" data-s="{sid}">{svg}</div>' for i,(sid,_,_,svg) in enumerate(normalized))
    js="" if len(states)==1 else """<script>(function(){var b=document.querySelectorAll('.steps button'),f=document.querySelectorAll('.frame');b.forEach(function(x){x.onclick=function(){b.forEach(function(y){y.setAttribute('aria-pressed',y===x?'true':'false')});f.forEach(function(y){y.classList.toggle('on',y.dataset.s===x.dataset.s)})}})})();</script>"""
    math_js=f'<script id="viz-math-js">{ARGMIN_JS}</script>' if math and math.get("claims") else ""
    if legacy:
        doc=f'''<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"/><meta name="viewport" content="width=device-width,initial-scale=1"/><title>{html.escape(title)}</title><style>{_tokens_root()}{_CSS}.frame{{display:none}}.frame.on{{display:block}}body{{overflow:hidden}}.stage{{padding:8px}}</style></head><body><p class="kicker">11장 · 일반화</p><h1>{html.escape(title)}</h1>{buttons}<div class="stage">{frames}</div><p class="note">{note}</p><script type="application/json" id="viz-math">{json.dumps(math or {"kind":"diagram","fixture":{},"claims":[]},ensure_ascii=False)}</script>{math_js}{js}</body></html>'''
    else:
        doc=f'''<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"/><meta name="viewport" content="width=device-width,initial-scale=1"/><title>{html.escape(title)}</title><style>{_tokens_root()}{_CSS}.frame{{display:none}}.frame.on{{display:block}}body{{overflow:hidden}}.stage{{padding:8px}}.viz-narrow{{display:none}}@media(max-width:480px){{.viz-wide{{display:none}}.viz-narrow{{display:block}}}}</style></head><body><p class="kicker" data-en="chapter 11 · generalization">11장 · 일반화</p><h1 data-en="{html.escape(title_en or title)}">{html.escape(title)}</h1>{buttons}<div class="stage">{frames}</div><p class="note" data-en="{html.escape(note_en or '')}">{note}</p><script type="application/json" id="viz-math">{json.dumps(math or {"kind":"diagram","fixture":{},"claims":[]},ensure_ascii=False)}</script>{math_js}{js}</body></html>'''
    (OUT/f"{name}.html").write_text(doc)


def svg_wrap(label, body, w=640, h=300, *, label_en=None):
    if label_en is None:
        return f'<svg viewBox="0 0 {w} {h}" role="img" aria-label="{html.escape(label)}">{body}</svg>'
    return f'<svg viewBox="0 0 {w} {h}" role="img" aria-label="{html.escape(label)}" data-en="{html.escape(label_en)}">{body}</svg>'
def responsive_wrap(label, label_en, wide_body, narrow_body, *, wide_h=420, narrow_h=700):
    wide=svg_wrap(label,wide_body,760,wide_h,label_en=label_en)
    narrow=svg_wrap(label+" 모바일",narrow_body,320,narrow_h,label_en=label_en+" mobile")
    return f'<div class="viz-wide">{wide}</div><div class="viz-narrow">{narrow}</div>'
def text(x,y,ko,en,size=16,weight=700,anchor="middle",fill="var(--viz-ink)"): return f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" font-weight="{weight}" fill="{fill}" data-en="{html.escape(en)}">{html.escape(ko)}</text>'
def rect(x,y,w,h,fill="var(--viz-paper)",stroke="var(--viz-ink)",dash=""): return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="3" fill="{fill}" stroke="{stroke}" stroke-width="2"{f" stroke-dasharray=\"{dash}\"" if dash else ""}/>'
def arrow(x1,y1,x2,y2,color="var(--viz-ink)",dash=""):
    d=f' stroke-dasharray="{dash}"' if dash else ""
    return f'<line x1="{x1}" y1="{y1}" x2="{x2-8}" y2="{y2}" stroke="{color}" stroke-width="2.5"{d}/><path d="M{x2-8} {y2-6} L{x2} {y2} L{x2-8} {y2+6} Z" fill="{color}"/>'
def down_arrow(x,y1,y2,color="var(--viz-ink)",dash=""):
    d=f' stroke-dasharray="{dash}"' if dash else ""
    return f'<line x1="{x}" y1="{y1}" x2="{x}" y2="{y2-8}" stroke="{color}" stroke-width="2.5"{d}/><path d="M{x-6} {y2-8} L{x} {y2} L{x+6} {y2-8} Z" fill="{color}"/>'
def up_arrow(x,y1,y2,color="var(--viz-ink)",dash=""):
    d=f' stroke-dasharray="{dash}"' if dash else ""
    return f'<line x1="{x}" y1="{y1}" x2="{x}" y2="{y2+8}" stroke="{color}" stroke-width="2.5"{d}/><path d="M{x-6} {y2+8} L{x} {y2} L{x+6} {y2+8} Z" fill="{color}"/>'
def badge(x,y,w,ko,en,fill="var(--viz-orange-soft)",stroke="var(--viz-orange)"):
    return rect(x,y,w,24,fill,stroke)+text(x+w/2,y+16,ko,en,12,700)
def legend(y=352):
    return (rect(18,y-15,18,14,"var(--viz-primary-soft)","var(--viz-primary)")+text(44,y-4,"학습 가능","trainable",11,600,"start")+
            rect(135,y-15,18,14,"var(--viz-paper)","var(--viz-muted)","5 4")+text(161,y-4,"배포 고정·저장소","frozen/store",11,600,"start")+
            f'<line x1="282" y1="{y-8}" x2="314" y2="{y-8}" stroke="var(--viz-ink)" stroke-width="2.5"/>'+text(322,y-4,"forward","forward",11,600,"start")+
            f'<line x1="410" y1="{y-8}" x2="442" y2="{y-8}" stroke="var(--viz-accent)" stroke-width="2.5" stroke-dasharray="6 5"/>'+text(450,y-4,"평가 신호","evaluation signal",11,600,"start"))
def mobile_legend(y):
    return (rect(10,y,18,14,"var(--viz-primary-soft)","var(--viz-primary)")+text(36,y+12,"학습 가능","trainable",12,600,"start")+
            rect(142,y,18,14,"var(--viz-paper)","var(--viz-muted)","5 4")+text(168,y+12,"고정·저장소","frozen/store",12,600,"start")+
            f'<line x1="10" y1="{y+34}" x2="42" y2="{y+34}" stroke="var(--viz-ink)" stroke-width="2.5"/>'+text(50,y+38,"forward","forward",12,600,"start")+
            f'<line x1="142" y1="{y+34}" x2="174" y2="{y+34}" stroke="var(--viz-accent)" stroke-width="2.5" stroke-dasharray="6 5"/>'+text(182,y+38,"평가·진단","evaluation",12,600,"start"))


def reg_norm_direct():
    # 위치가 아니라 목적을 분류 기준으로 삼는다. 정칙화 안에서도 W와 activation 두 경로가 있다.
    reg=text(18,25,"모델 forward","model forward",14,800,"start")+text(570,25,"같은 목적, 두 작용 위치","one purpose, two locations",14,800,"start")
    reg+=badge(18,58,78,"[B,L,d]","[B,L,d]")+arrow(96,70,120,70)+rect(120,46,118,52,"var(--viz-primary-soft)","var(--viz-primary)")+text(179,77,"Attention","attention",14,800)
    reg+=arrow(238,70,270,70)+rect(270,40,112,64,"var(--viz-primary-soft)","var(--viz-primary)")+text(326,65,"Dropout mask","dropout mask",13,800)+text(326,88,"h × m (학습 시)","h times mask",12,700)+arrow(382,70,414,70)+rect(414,46,112,52,"var(--viz-primary-soft)","var(--viz-primary)")+text(470,77,"Linear","linear",14,800)
    reg+=text(18,142,"weight decay의 loss / optimizer 경로","weight decay loss and optimizer path",14,800,"start")
    reg+=rect(18,162,104,48)+text(70,191,"데이터 손실","data loss",13,800)+rect(18,230,104,48,"var(--viz-paper)","var(--viz-primary)")+text(70,259,"λ·Ω(W)","lambda penalty",14,800)
    reg+=arrow(122,186,162,186)+arrow(122,254,162,254)+rect(162,190,100,54,"var(--viz-accent-soft)","var(--viz-accent)")+text(212,222,"전체 손실","total loss",13,800)+arrow(262,217,302,217)+rect(302,190,104,54,"var(--viz-primary-soft)","var(--viz-primary)")+text(354,222,"Optimizer","optimizer",13,800)+arrow(406,217,446,217)+rect(446,190,80,54,"var(--viz-primary-soft)","var(--viz-primary)")+text(486,222,"W 갱신","update W",12,800)
    reg+=rect(570,48,170,172,"var(--viz-paper)","var(--viz-faint)")+text(655,78,"정칙화의 분류 기준","regularization criterion",15,800)+text(590,108,"① W: weight decay","weights: weight decay",13,700,"start")+text(590,136,"② h: dropout mask","activation: dropout mask",13,700,"start")+text(590,171,"공통 목적","shared purpose",13,700,"start")+text(590,198,"과적합·gap 감소","reduce overfitting gap",14,800,"start",fill="var(--viz-primary-deep)")
    reg+=rect(570,242,170,68,"var(--viz-paper)","var(--viz-muted)","5 4")+text(655,268,"배포 추론","deployment inference",12,700)+text(655,292,"dropout OFF","dropout off",14,800)+legend(405)

    norm=text(18,25,"LayerNorm forward","layer norm forward",14,800,"start")+text(570,25,"표준화와 affine을 분리","separate standardize and affine",14,800,"start")
    norm+=badge(18,60,78,"x [B,L,d]","x [B,L,d]")+arrow(96,72,128,72)+rect(128,42,142,66,"var(--viz-paper)","var(--viz-muted)")+text(199,67,"표준화","standardize",14,800)+text(199,91,"(x−μ)/√(σ²+ε)","standardization",12,700)
    norm+=arrow(270,72,302,72)+rect(302,42,112,66,"var(--viz-orange-soft)","var(--viz-orange)")+text(358,67,"x̂ [B,L,d]","x-hat [B,L,d]",13,800)+text(358,91,"μ≈0 · σ≈1","mean zero std one",12,700)
    norm+=arrow(414,72,446,72)+rect(446,42,96,66,"var(--viz-primary-soft)","var(--viz-primary)")+text(494,67,"Affine","affine",14,800)+text(494,91,"γx̂ + β","gamma xhat plus beta",13,700)
    norm+=text(18,148,"다음 layer로 가는 실제 출력","actual output passed onward",14,800,"start")+rect(18,168,160,64,"var(--viz-orange-soft)","var(--viz-orange)")+text(98,193,"y [B,L,d]","y [B,L,d]",14,800)+text(98,216,"통계는 γ,β가 결정","statistics depend on gamma beta",12,700)+arrow(178,200,218,200)+rect(218,168,134,64,"var(--viz-primary-soft)","var(--viz-primary)")+text(285,205,"Linear","linear",14,800)
    norm+=rect(570,48,170,172,"var(--viz-paper)","var(--viz-faint)")+text(655,78,"정규화의 목적","normalization purpose",15,800)+text(590,110,"activation을 안정화","stabilize activations",13,700,"start")+text(590,140,"shape [B,L,d] 유지","preserve shape",13,700,"start")+text(590,172,"x̂만 0·1 통계","only xhat has zero-one stats",13,700,"start")+text(590,200,"y 통계는 고정 아님","y stats not fixed",13,800,"start",fill="var(--viz-orange)")
    norm+=rect(18,270,524,58,"var(--viz-accent-soft)","var(--viz-accent)")+text(280,295,"Dropout도 activation을 바꿉니다. 차이는 위치가 아니라 목적입니다.","dropout also changes activations; the distinction is purpose",13,800)+legend(405)
    note='<math display="inline"><mrow><msub><mi>L</mi><mi>total</mi></msub><mo>=</mo><msub><mi>L</mi><mi>data</mi></msub><mo>+</mo><mi>λ</mi><mi>Ω</mi><mo>(</mo><mi>W</mi><mo>)</mo></mrow></math>와 dropout은 서로 다른 값에 작용하지만 과적합 억제라는 목적을 공유합니다. LayerNorm은 <math display="inline"><mrow><mi>y</mi><mo>=</mo><mi>γ</mi><mfrac><mrow><mi>x</mi><mo>−</mo><mi>μ</mi></mrow><msqrt><mrow><msup><mi>σ</mi><mn>2</mn></msup><mo>+</mo><mi>ε</mi></mrow></msqrt></mfrac><mo>+</mo><mi>β</mi></mrow></math>이므로 0·1 통계는 affine 전 x̂에만 해당합니다.'

    reg_m=text(10,25,"정칙화: 목적=과적합 억제","regularization goal",15,800,"start")+rect(10,48,300,72,"var(--viz-primary-soft)","var(--viz-primary)")+text(160,75,"Attention → Dropout mask → Linear","attention dropout linear",14,800)+text(160,101,"activation h를 mask로 바꿈","dropout changes activation",13,700)+down_arrow(160,120,150)+rect(10,150,300,74,"var(--viz-paper)","var(--viz-primary)")+text(160,179,"weight decay: λ·Ω(W)","weight decay penalty",14,800)+text(160,204,"loss → optimizer → W 갱신","loss optimizer weight update",13,700)+down_arrow(160,224,254)+rect(10,254,300,96,"var(--viz-paper)","var(--viz-faint)")+text(24,280,"작용 위치는 둘","two action locations",14,800,"start")+text(24,306,"W에는 weight decay","weight decay on W",13,700,"start")+text(24,330,"h에는 dropout mask","dropout mask on h",13,700,"start")+rect(10,370,300,64,"var(--viz-accent-soft)","var(--viz-accent)")+text(160,397,"공통 목적: 일반화 gap 감소","shared goal: smaller gap",14,800)+text(160,420,"추론에서는 dropout OFF","dropout off in inference",12,700)+mobile_legend(600)
    norm_m=text(10,25,"정규화: 목적=신호 안정","normalization goal",15,800,"start")+rect(10,48,300,60,"var(--viz-orange-soft)","var(--viz-orange)")+text(160,75,"x [B,L,d]","x shape",14,800)+text(160,97,"Attention 출력 activation","attention activation",12,700)+down_arrow(160,108,138)+rect(10,138,300,78,"var(--viz-paper)","var(--viz-muted)")+text(160,166,"표준화 x̂","standardized xhat",14,800)+text(160,191,"μ≈0 · σ≈1 · shape 유지","mean zero std one",13,700)+down_arrow(160,216,246)+rect(10,246,300,78,"var(--viz-primary-soft)","var(--viz-primary)")+text(160,274,"affine: y = γx̂ + β","affine output",14,800)+text(160,299,"γ,β는 학습 가능","gamma beta trainable",13,700)+down_arrow(160,324,354)+rect(10,354,300,88,"var(--viz-orange-soft)","var(--viz-orange)")+text(160,382,"y [B,L,d] → Linear","y to linear",14,800)+text(160,407,"y의 평균·표준편차는 고정 아님","output stats not fixed",13,700)+rect(10,466,300,68,"var(--viz-accent-soft)","var(--viz-accent)")+text(160,493,"Dropout도 activation을 바꿉니다","dropout also changes activation",13,800)+text(160,518,"구분 기준은 위치가 아니라 목적","distinction is purpose",13,800)+mobile_legend(600)
    states=[("regularization","정칙화 경로","regularization path",responsive_wrap("정칙화가 weight와 activation에 각각 작용하는 구조","regularization acts on weights and activations",reg,reg_m,wide_h=430,narrow_h=660)),("normalization","정규화 경로","normalization path",responsive_wrap("LayerNorm의 표준화와 affine 출력을 구분한 구조","standardization and affine output in layer norm",norm,norm_m,wide_h=430,narrow_h=660))]
    direct_doc("reg-vs-norm-purpose","정칙화와 정규화는 위치가 아니라 목적이 다릅니다",states,note,title_en="regularization and normalization differ by purpose, not location",note_en="regularization can affect weights or activations; layer norm affine output does not have fixed zero-one statistics")


def embedding_retrieval_direct():
    index=text(18,25,"대표 배포 구성: shared encoder","example deployment: shared encoder",14,800,"start")
    index+=rect(18,54,112,62)+text(74,78,"원문 chunks","raw chunks",13,800)+badge(39,86,70,"[N,L]","[N,L]")+arrow(130,85,170,85)
    index+=rect(170,44,166,82,"var(--viz-paper)","var(--viz-muted)","5 4")+text(253,70,"Document encoder","document encoder",14,800)+text(253,94,"배포 snapshot 고정","frozen deployment snapshot",12,700)+text(253,114,"학습 단계는 아래 참고","training phase noted below",11,600)
    index+=arrow(336,85,376,85)+rect(376,54,126,62,"var(--viz-orange-soft)","var(--viz-orange)")+text(439,78,"문서 벡터","document vectors",13,800)+badge(404,86,70,"[N,d]","[N,d]")+arrow(502,85,542,85)
    index+=rect(542,44,190,82,"var(--viz-paper)","var(--viz-muted)","5 4")+text(637,72,"Vector index","vector index",14,800)+badge(602,88,70,"[N,d]","[N,d]")
    index+=down_arrow(74,116,186)+rect(18,186,224,70,"var(--viz-paper)","var(--viz-muted)","5 4")+text(130,212,"Raw chunk store","raw chunk store",14,800)+badge(95,222,70,"[N,L]","[N,L]")
    index+=rect(278,176,454,104,"var(--viz-accent-soft)","var(--viz-accent)")+text(298,204,"구조 변형도 정상입니다","valid architecture variants",14,800,"start")+text(298,232,"query/document encoder는 shared 또는 분리 가능","encoders may be shared or separate",13,700,"start")+text(298,258,"retriever 학습 중에는 encoder가 trainable일 수 있음","encoders may be trainable during retrieval training",13,700,"start")+legend(405)

    query=text(18,25,"질의 검색: 벡터 순위와 원문 회수","query retrieval: rank vectors then fetch text",14,800,"start")
    query+=rect(18,48,92,58)+text(64,71,"Query","query",13,800)+badge(29,78,70,"[B,L]","[B,L]")+arrow(110,77,142,77)
    query+=rect(142,40,128,74,"var(--viz-paper)","var(--viz-muted)","5 4")+text(206,66,"Query encoder","query encoder",13,800)+text(206,90,"shared/분리 가능","shared or separate",11,700)+arrow(270,77,302,77)
    query+=rect(302,48,100,58,"var(--viz-orange-soft)","var(--viz-orange)")+text(352,71,"Query vec","query vector",12,800)+badge(317,78,70,"[B,d]","[B,d]")+arrow(402,77,434,77)
    query+=rect(434,40,116,74,"var(--viz-paper)","var(--viz-muted)","5 4")+text(492,65,"ANN","ANN",14,800)+text(492,88,"유사도·top-k","similarity top-k",12,700)+arrow(550,77,582,77)
    query+=rect(582,40,150,74,"var(--viz-orange-soft)","var(--viz-orange)")+text(657,65,"top-k ids·scores","top-k ids and scores",12,800)+badge(622,82,70,"[B,k]","[B,k]")
    query+=rect(302,148,112,66,"var(--viz-paper)","var(--viz-muted)","5 4")+text(358,172,"Vector index","vector index",12,800)+badge(323,180,70,"[N,d]","[N,d]")+up_arrow(358,148,116)
    query+=rect(18,250,126,66,"var(--viz-paper)","var(--viz-muted)","5 4")+text(81,274,"Chunk store","chunk store",12,800)+badge(46,282,70,"[N,L]","[N,L]")+arrow(144,283,176,283)
    query+=rect(176,250,112,66,"var(--viz-paper)","var(--viz-muted)")+text(232,276,"ids로 fetch","fetch by ids",12,800)+arrow(288,283,320,283)
    query+=rect(320,250,126,66,"var(--viz-orange-soft)","var(--viz-orange)")+text(383,274,"후보 chunks","candidate chunks",12,800)+badge(348,282,70,"[B,k,L]","[B,k,L]")+arrow(446,283,478,283)
    query+=rect(478,242,112,82,"var(--viz-primary-soft)","var(--viz-primary)")+text(534,267,"Reranker","reranker",13,800)+badge(499,278,70,"score [B,k]","score [B,k]")+arrow(590,283,622,283)
    query+=rect(622,250,110,66,"var(--viz-orange-soft)","var(--viz-orange)")+text(677,274,"Context","context",13,800)+badge(642,282,70,"[B,k,L]","[B,k,L]")
    query+=f'<path d="M405 132 L548 132" stroke="var(--viz-accent)" stroke-width="2.5" stroke-dasharray="7 6"/>'+text(476,150,"유사도 밀집 경계","similarity crowding boundary",12,800,fill="var(--viz-accent)")+f'<path d="M657 114 L657 225 L232 225 L232 250" fill="none" stroke="var(--viz-ink)" stroke-width="2.3"/>'+legend(405)

    index_m=text(10,24,"대표 배포 구성 (변형 가능)","example deployment with variants",15,800,"start")+rect(10,46,300,64)+text(160,72,"원문 chunks [N,L]","raw chunks",14,800)+text(160,96,"두 저장 경로로 분기","split into two stores",12,700)+down_arrow(160,110,140)+rect(10,140,300,84,"var(--viz-primary-soft)","var(--viz-primary)")+text(160,168,"Document encoder","document encoder",14,800)+text(160,193,"학습 시 trainable · 배포 snapshot 고정","trainable then frozen snapshot",12,700)+down_arrow(160,224,254)+rect(10,254,300,72,"var(--viz-paper)","var(--viz-muted)","5 4")+text(160,280,"Vector index [N,d]","vector index",14,800)+text(160,304,"학습 모듈이 아닌 데이터 저장소","data store not trainable module",12,700)+rect(10,346,300,72,"var(--viz-paper)","var(--viz-muted)","5 4")+text(160,372,"Raw chunk store [N,L]","raw chunk store",14,800)+text(160,396,"ids로 원문을 다시 가져옵니다","fetch raw text by ids",12,700)+rect(10,438,300,92,"var(--viz-accent-soft)","var(--viz-accent)")+text(160,466,"shared는 대표 구성일 뿐","shared is only an example",13,800)+text(160,491,"query/document encoder 분리 가능","separate encoders are valid",13,700)+text(160,514,"retriever 학습 중 trainable 가능","trainable retrieval is valid",12,700)+mobile_legend(620)
    query_m=text(10,24,"질의 검색: 순위 뒤 원문 회수","rank then fetch raw chunks",15,800,"start")+rect(10,46,300,64,"var(--viz-paper)","var(--viz-muted)","5 4")+text(160,72,"Query [B,L] → encoder → [B,d]","query to embedding",14,800)+text(160,96,"shared/분리 encoder 모두 가능","shared or separate",12,700)+down_arrow(160,110,140)+rect(10,140,300,82,"var(--viz-paper)","var(--viz-muted)","5 4")+text(160,166,"Vector index [N,d] → ANN","vector index to ANN",14,800)+text(160,190,"top-k ids·scores [B,k]","top-k ids scores",13,700)+text(160,211,"유사도 밀집은 이 경계","crowding at this boundary",12,800,fill="var(--viz-accent)")+down_arrow(160,222,252)+rect(10,252,300,82,"var(--viz-paper)","var(--viz-muted)","5 4")+text(160,278,"Chunk store [N,L]","chunk store",14,800)+text(160,302,"ids로 후보 chunks [B,k,L] fetch","fetch candidate chunks",13,700)+down_arrow(160,334,364)+rect(10,364,300,82,"var(--viz-primary-soft)","var(--viz-primary)")+text(160,390,"Reranker → score [B,k]","reranker scores",14,800)+text(160,416,"score 순서로 chunks 재배열","reorder chunks by scores",12,700)+down_arrow(160,446,476)+rect(10,476,300,62,"var(--viz-orange-soft)","var(--viz-orange)")+text(160,503,"Context [B,k,L]","context",14,800)+text(160,525,"점수가 아니라 원문 token 묶음","raw tokens not score vector",12,700)+mobile_legend(620)
    note='<math display="inline"><mrow><mi>S</mi><mo>=</mo><msub><mi>Q</mi><mrow><mi>B</mi><mo>×</mo><mi>d</mi></mrow></msub><msup><msub><mi>D</mi><mrow><mi>N</mi><mo>×</mo><mi>d</mi></mrow></msub><mi>T</mi></msup></mrow></math>의 [B,N] 점수에서 top-k ids를 얻고, 그 ids로 [N,L] chunk store의 원문을 회수합니다. shared/frozen encoder는 대표 배포 구성이지 필수 조건이 아닙니다.'
    states=[("index","문서 인덱싱","document indexing",responsive_wrap("문서 벡터 index와 원문 chunk store를 함께 만드는 대표 인덱싱 구조","example indexing creates both vector index and raw chunk store",index,index_m,wide_h=430,narrow_h=680)),("query","질의 검색","query retrieval",responsive_wrap("query와 vector index 비교 뒤 ids로 원문 chunk를 회수하고 재랭킹하는 구조","retrieve ids then fetch and rerank raw chunks",query,query_m,wide_h=430,narrow_h=680))]
    direct_doc("embedding-retrieval-shape-flow","임베딩 검색은 벡터 순위 뒤 원문을 회수합니다",states,note,title_en="embedding retrieval ranks vectors then fetches raw chunks",note_en="shared frozen encoders are one deployment option; top-k ids fetch raw chunks before reranking")


def sparsity_direct():
    m=old("sparsity-1d-2d-3d-states")
    def grid_state(dim):
        occ=[m.CELL1,m.CELL2,m.CELL3][dim-1]; total=6**dim; b=text(320,28,f"{dim}차원 · 채운 칸 {len(occ)}/{total}",f"{dim}D occupied {len(occ)}/{total}",18,800)
        if dim==1:
            for i in range(6): b+=rect(80+i*80,100,70,70,"var(--viz-primary-soft)" if i in occ else "var(--viz-paper)","var(--viz-faint)")
        elif dim==2:
            for y in range(6):
                for x in range(6): b+=rect(170+x*50,45+y*38,46,34,"var(--viz-primary-soft)" if (x,y) in occ else "var(--viz-paper)","var(--viz-faint)")
        else:
            for z in range(6):
                ox=55+(z%3)*195; oy=45+(z//3)*120; b+=text(ox+72,oy+14,f"z={z}",f"z={z}",12,600)
                for y in range(6):
                    for x in range(6): b+=rect(ox+x*23,oy+20+y*14,21,12,"var(--viz-accent-soft)" if (x,y,z) in occ else "var(--viz-paper)","var(--viz-faint)")
        return svg_wrap(f"{dim}차원에서 {len(occ)}/{total}칸 점유",b)
    states=[("dim-1",L("1차원","1D"),grid_state(1)),("dim-2",L("2차원","2D"),grid_state(2)),("dim-3",L("3차원","3D"),grid_state(3))]
    fixture={"points":[[float(v) for v in row] for row in m.P],"bins":int(m.B)}
    claims=[]
    occupied={1:len(m.CELL1),2:len(m.CELL2),3:len(m.CELL3)}
    for dim in (1,2,3):
        shown=f"{occupied[dim]}/{m.B**dim}"
        claims.extend([
            {"id":f"occupied-{dim}d","js":f"VIZMATH.occupied(points,{dim},bins)","ref":f"len({{sum(int(row[j]*bins)*bins**j for j in range({dim})) for row in points}})","value":occupied[dim],"in_asset":shown},
            {"id":f"total-{dim}d","js":f"Math.pow(bins,{dim})","ref":f"bins**{dim}","value":m.B**dim,"in_asset":shown}])
    math={"kind":"numeric","fixture":fixture,"claims":claims}
    direct_doc("sparsity-1d-2d-3d-states",L("같은 12개 점, 늘어나는 칸 수","same 12 points, more cells"),states,'축마다 6칸이면 전체 칸 수는 <math display="inline"><msup><mn>6</mn><mi>d</mi></msup></math>입니다. 단위 정육면체의 부피가 아니라 필요한 칸 수가 늘어납니다.',math=math)


def deploy_direct():
    cards=[("검증 곡선","validation curve"),("편향·분산","bias or variance"),("장치 목적","reg / norm"),("과제별 품질","task-specific quality"),("규모·예산","scale & budget")]
    b=""
    pos=[(20,35),(220,35),(420,35),(120,135),(320,135)]
    for (ko,en),(x,y) in zip(cards,pos): b+=rect(x,y,180,64,"var(--viz-primary-soft)","var(--viz-primary)")+text(x+90,y+38,ko,en,15,800)
    b+=rect(230,235,180,48,"var(--viz-accent-soft)","var(--viz-accent)")+text(320,266,"배포 판단(deploy?)","deploy decision",17,800,fill="var(--viz-accent)")
    for x,y in [(110,99),(310,99),(510,99),(210,199),(410,199)]: b+=f'<path d="M{x} {y} L320 235" fill="none" stroke="var(--viz-faint)" stroke-width="2"/>'
    direct_doc("deploy-checklist-board",L("다섯 근거가 하나의 배포 판단으로","five evidence groups inform deployment"),[("board",L("점검 보드","check board"),svg_wrap("다섯 근거가 순차가 아니라 배포 판단으로 모이는 보드",b))],"검증 곡선은 다른 근거의 바탕이지만 나머지 카드 사이에는 고정 순서가 없습니다. 과제별 품질은 해당 서비스에만 적용합니다.")


def rag_direct():
    def pipeline(highlight):
        b=text(18,24,"벡터 검색","vector retrieval",14,800,"start")+rect(18,44,92,58)+text(64,68,"Query","query",13,800)+badge(29,76,70,"[B,L]","[B,L]")+arrow(110,73,142,73)
        b+=rect(142,36,112,74,"var(--viz-paper)","var(--viz-muted)","5 4")+text(198,62,"Embedding","embedding",13,800)+badge(163,76,70,"[B,d]","[B,d]")+arrow(254,73,286,73)
        b+=rect(286,36,100,74,"var(--viz-paper)","var(--viz-muted)")+text(336,62,"ANN","ANN",14,800)+text(336,87,"top-k","top-k",12,700)+arrow(386,73,418,73)
        b+=rect(418,36,142,74,"var(--viz-orange-soft)","var(--viz-orange)")+text(489,61,"ids · scores","ids and scores",13,800)+badge(454,76,70,"[B,k]","[B,k]")
        b+=rect(286,130,100,64,"var(--viz-paper)","var(--viz-muted)","5 4")+text(336,154,"Vector index","vector index",12,800)+badge(301,162,70,"[N,d]","[N,d]")+up_arrow(336,130,112)
        b+=text(18,222,"원문 회수 → 생성","fetch raw chunks then generate",14,800,"start")+rect(18,238,98,64,"var(--viz-paper)","var(--viz-muted)","5 4")+text(67,262,"Chunk store","chunk store",12,800)+badge(32,270,70,"[N,L]","[N,L]")+arrow(116,270,144,270)
        b+=rect(144,238,92,64,"var(--viz-paper)","var(--viz-muted)")+text(190,264,"ids로 fetch","fetch by ids",12,800)+arrow(236,270,264,270)
        b+=rect(264,238,104,64,"var(--viz-orange-soft)","var(--viz-orange)")+text(316,260,"후보 chunks","candidate chunks",11,800)+badge(281,270,70,"[B,k,L]","[B,k,L]")+arrow(368,270,396,270)
        b+=rect(396,230,94,80,"var(--viz-primary-soft)","var(--viz-primary)")+text(443,255,"Reranker","reranker",12,800)+badge(408,266,70,"[B,k]","[B,k]")+arrow(490,270,518,270)
        b+=rect(518,238,92,64,"var(--viz-orange-soft)","var(--viz-orange)")+text(564,260,"Context","context",12,800)+badge(529,270,70,"[B,k,L]","[B,k,L]")+arrow(610,270,638,270)
        b+=rect(638,230,52,80,"var(--viz-primary-soft)","var(--viz-primary)")+text(664,260,"LLM","generator",12,800)+arrow(690,270,712,270)+rect(712,238,40,64,"var(--viz-accent-soft)","var(--viz-accent)")+text(732,263,"답","answer",12,800)+text(732,286,"[B,T]","[B,T]",11,700)
        b+=f'<path d="M489 110 L489 210 L190 210 L190 238" fill="none" stroke="var(--viz-ink)" stroke-width="2.3"/>'
        if highlight=="retrieval":
            # One stepped boundary keeps ANN/ids/index and the lower candidate/reranker
            # stages together without accidentally enclosing Context or the generator.
            b+='<path d="M276 24 H570 V206 H500 V322 H254 V218 H276 Z" fill="none" stroke="var(--viz-accent)" stroke-width="2"/>'+text(423,19,"검색 경계","retrieval boundary",13,800,fill="var(--viz-accent)")
            b+=text(443,224,"순위 경계","ranking boundary",11,800,fill="var(--viz-accent)")
            b+=rect(18,330,220,66,"var(--viz-accent-soft)","var(--viz-accent)")+text(128,353,"recall@k = r / R","recall at k equals r over R",14,800)+text(128,378,"R=전체 관련 · r=검색된 관련","R all relevant r retrieved relevant",11,700)
            b+=rect(270,330,220,66,"var(--viz-accent-soft)","var(--viz-accent)")+text(380,353,"precision@k = r / k","precision at k equals r over k",14,800)+text(380,378,"k=후보 수","k candidates",11,700)
            b+=rect(522,330,220,66,"var(--viz-accent-soft)","var(--viz-accent)")+text(632,353,"hit@1 · MRR","hit at one and MRR",14,800)+text(632,378,"1위·순위 품질은 별도","rank quality separate",11,700)
            # Candidate metrics point to ANN/top-k output; rank metrics point to Reranker.
            b+='<path d="M128 330 V318 H300 V302" fill="none" stroke="var(--viz-accent)" stroke-width="2.2" stroke-dasharray="7 6"/>'
            b+='<path d="M380 330 V318 H332 V302" fill="none" stroke="var(--viz-accent)" stroke-width="2.2" stroke-dasharray="7 6"/>'
            b+='<path d="M632 330 V318 H443 V310" fill="none" stroke="var(--viz-accent)" stroke-width="2.2" stroke-dasharray="7 6"/>'
        else:
            b+=rect(508,218,244,104,"none","var(--viz-accent)")+text(630,213,"답변 경계","answer boundary",13,800,fill="var(--viz-accent)")
            b+=rect(270,338,220,58,"var(--viz-accent-soft)","var(--viz-accent)")+text(380,363,"문맥 충실성","context faithfulness",13,800)+text(380,383,"문맥을 근거로 답했는가","grounded in context",11,700)
            b+=rect(522,338,220,58,"var(--viz-accent-soft)","var(--viz-accent)")+text(632,363,"답변 정확성","answer correctness",13,800)+text(632,383,"질문의 정답을 맞혔는가","is the answer correct",11,700)
            for x in (380,632): b+=f'<line x1="{x}" y1="338" x2="{x}" y2="322" stroke="var(--viz-accent)" stroke-width="2.2" stroke-dasharray="7 6"/>'
        b+=legend(452)
        return b
    def pipeline_mobile(highlight):
        b=text(10,24,"RAG 전체 경로","full RAG path",15,800,"start")+rect(10,44,300,66,"var(--viz-paper)","var(--viz-muted)","5 4")+text(160,70,"Query [B,L] → Embedding [B,d]","query embedding",14,800)+text(160,94,"Vector index [N,d]와 ANN 비교","compare with vector index",12,700)+down_arrow(160,110,140)
        b+=rect(10,140,300,70,"var(--viz-orange-soft)","var(--viz-orange)")+text(160,166,"top-k ids · scores [B,k]","top-k ids and scores",14,800)+text(160,192,"벡터 순위 결과","vector ranking result",12,700)+down_arrow(160,210,240)
        b+=rect(10,240,300,76,"var(--viz-paper)","var(--viz-muted)","5 4")+text(160,266,"Chunk store [N,L]에서 ids로 fetch","fetch chunks by ids",14,800)+text(160,292,"후보 chunks [B,k,L]","candidate chunks",13,700)+down_arrow(160,316,346)
        b+=rect(10,346,300,72,"var(--viz-primary-soft)","var(--viz-primary)")+text(160,372,"Reranker score [B,k]","reranker scores",14,800)+text(160,397,"score 순서로 원문을 재배열","reorder raw chunks",12,700)+down_arrow(160,418,448)
        b+=rect(10,448,300,72,"var(--viz-orange-soft)","var(--viz-orange)")+text(160,474,"Context [B,k,L]","context",14,800)+text(160,499,"→ LLM → Answer [B,T]","LLM to answer",13,700)
        if highlight=="retrieval":
            b+=rect(10,548,300,142,"var(--viz-accent-soft)","var(--viz-accent)")+text(160,574,"검색 경계 지표","retrieval metrics",14,800)+text(24,601,"ANN 후보: recall@k = r/R","ANN candidate recall formula",13,800,"start")+text(24,624,"ANN 후보: precision@k = r/k","ANN candidate precision formula",13,800,"start")+text(24,647,"R=전체 관련 · r=검색된 관련 · k=후보","variable definitions",12,700,"start")+text(24,672,"Reranker 순위: hit@1 · MRR","reranker rank metrics",12,800,"start")
        else:
            b+=rect(10,548,300,120,"var(--viz-accent-soft)","var(--viz-accent)")+text(160,574,"답변 경계 지표","answer metrics",14,800)+text(24,604,"문맥 충실성: 문맥을 근거로 답했는가","context faithfulness",12,800,"start")+text(24,636,"답변 정확성: 질문의 정답을 맞혔는가","answer correctness",12,800,"start")
        b+=mobile_legend(730)
        return b
    note='검색 경계에서 <math display="inline"><mrow><mi>recall</mi><mo>@</mo><mi>k</mi><mo>=</mo><mi>r</mi><mo>/</mo><mi>R</mi></mrow></math>, <math display="inline"><mrow><mi>precision</mi><mo>@</mo><mi>k</mi><mo>=</mo><mi>r</mi><mo>/</mo><mi>k</mi></mrow></math>를 계산합니다. R은 전체 관련 문서 수, r은 top-k 안의 관련 문서 수, k는 후보 수이며 hit@1·MRR은 순위 품질을 따로 봅니다.'
    states=[("retrieval","검색 경계","retrieval boundary",responsive_wrap("RAG 전체 구조와 검색 경계의 recall precision hit one MRR 정의","full RAG pipeline with retrieval metric definitions",pipeline("retrieval"),pipeline_mobile("retrieval"),wide_h=480,narrow_h=790)),("answer","답변 경계","answer boundary",responsive_wrap("RAG 전체 구조와 답변 경계의 문맥 충실성 답변 정확성 평가","full RAG pipeline with faithfulness and correctness",pipeline("answer"),pipeline_mobile("answer"),wide_h=480,narrow_h=790))]
    direct_doc("rag-eval-pipeline","RAG는 검색과 답변 경계를 따로 평가합니다",states,note,title_en="evaluate RAG retrieval and answer boundaries separately",note_en="retrieval metrics keep r R k definitions; answer metrics diagnose faithfulness and correctness")


def main():
    train_val(); true_trend(); dartboard(); ushape(); reg_norm_direct(); weight_decay(); layer_norm(); sparsity_direct(); cosine_hist(); close_scores(); embedding_retrieval_direct(); scaling(); slope_triangle(); budget(); deploy_direct(); loss_pattern(); rag_direct()
    print("generated 17 HTML assets (16 visible + 1 proposed)")


if __name__ == "__main__":
    main()
