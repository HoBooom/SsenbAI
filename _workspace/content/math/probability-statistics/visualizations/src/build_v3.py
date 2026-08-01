#!/usr/bin/env python3
"""Build the 13 exposed probability/statistics v3 assets."""
from pathlib import Path
import json,sys,math,re
import numpy as np
ROOT=Path(__file__).resolve().parents[6]; sys.path.insert(0,str(ROOT/'tools/viz'))
from mplsvg import P,L,write2d_mpl
BASE=Path(__file__).resolve().parent.parent

LABELS={
'pmf-pdf-states':[('dice-pmf','주사위 PMF'),('bernoulli-pmf','베르누이 PMF'),('normal-pdf','정규분포 PDF')],
'mean-spread-overlay-states':[('narrow','좁은 퍼짐 σ=0.7'),('wide','넓은 퍼짐 σ=2.1')],
'variance-squared-deviations':[('squared','제곱 편차')],
'mle-map-peak-states':[('likelihood','Likelihood'),('posterior','Posterior')],
'log-likelihood-transform-states':[('product','확률 곱 → 0'),('log','로그 → 합'),('loss','음수 → 손실')],
'sampling-convergence-states':[('n10','표본 10개'),('n100','표본 100개'),('n1000','표본 1000개')],
'temperature-topk-topp-states':[('t05','T=0.5 낮음'),('t10','T=1.0 기본'),('t20','T=2.0 높음'),('cut','top-k / top-p')],
'softmax-steps-states':[('logit','logit 점수'),('exp','지수 변환'),('prob','합으로 나누기')],
'cross-entropy-training-states':[('before','학습 전'),('after','학습 후'),('curve','손실 곡선')]}

def axes(ax,xlim=(-4,4),ylim=(0,1)):
 ax.set_xlim(*xlim);ax.set_ylim(*ylim);ax.grid(color=P.HAIRLINE,linewidth=.8)
 for s in ax.spines.values():s.set_color(P.FAINT)
 ax.tick_params(colors=P.MUTED,labelsize=7)

def softmax(z,t=1):
 q=np.exp((np.array(z)-max(z))/t);return q/q.sum()

def draw_for(viz):
 def draw(ax,state):
  if viz=='pmf-pdf-states':
   if state=='dice-pmf':
    axes(ax,(.3,6.7),(0,.8));ax.bar(range(1,7),[1/6]*6,color=P.PRIMARY);ax.annotate('높이 = P(X=3) = 0.167',xy=(3,1/6),xytext=(3,.42),ha='center',color=P.ACCENT,weight='bold',arrowprops=dict(arrowstyle='->',color=P.ACCENT))
   elif state=='bernoulli-pmf': axes(ax,(-.5,1.5),(0,.8));ax.bar([0,1],[.7,.3],color=P.PRIMARY);ax.set_xticks([0,1])
   else:
    x=np.linspace(-4,4,300);y=np.exp(-x*x/2)/np.sqrt(2*np.pi);axes(ax,(-4,4),(0,.45));ax.plot(x,y,color=P.INK,lw=2);m=(x>=-1)&(x<=1);ax.fill_between(x[m],0,y[m],color=P.PRIMARY);ax.text(0,.12,'구간 넓이 = 0.683',ha='center',color=P.ACCENT,weight='bold');ax.text(-3.8,.41,'경고: 한 점의 높이는 확률이 아닙니다',color=P.MUTED,fontsize=8,va='top')
  elif viz=='mean-spread-overlay-states':
   x=np.linspace(-6,6,400);axes(ax,(-6,6),(0,.62));
   for sd,c in [(.7,P.PRIMARY),(2.1,P.FAINT)]:ax.plot(x,np.exp(-x*x/(2*sd*sd))/(sd*np.sqrt(2*np.pi)),color=c,lw=3 if (state=='narrow')==(sd==.7) else 1.5)
   ax.axvline(0,color=P.INK,ls='--');sd=.7 if state=='narrow' else 2.1;ax.annotate('',xy=(sd,.08),xytext=(-sd,.08),arrowprops=dict(arrowstyle='<->',color=P.ACCENT,lw=2));ax.text(0,.1,f'±1σ · variance={sd*sd:.2f}',ha='center',color=P.ACCENT,weight='bold')
  elif viz=='variance-squared-deviations':
   axes(ax,(-4,4),(-1,12));d=np.array([-3,-1,1,3]);ax.bar(d,d*d,color=[P.ORANGE,P.ORANGE,P.PRIMARY,P.PRIMARY],width=.65);ax.axhline(10,color=P.HAIRLINE);ax.scatter(d,[10]*4,color=[P.ORANGE,P.ORANGE,P.PRIMARY,P.PRIMARY],zorder=4);ax.axvline(0,color=P.INK,ls='--');
   for x,val in zip(d,[2,4,6,8]): ax.annotate(f'{val} ({x:+d})',xy=(0,10),xytext=(x,10),ha='center',va='bottom',fontsize=8,arrowprops=dict(arrowstyle='->',color=P.ORANGE if x<0 else P.PRIMARY))
   ax.text(0,11.2,'데이터 [2, 4, 6, 8] · 평균 μ=5',ha='center',color=P.INK,weight='bold');ax.set_xticks(d,[str(x) for x in d]);ax.set_xlabel(L('편차 X−μ','deviation'));ax.text(0,7.6,'제곱 편차 [9, 1, 1, 9] → variance = 5',ha='center',color=P.ACCENT,weight='bold')
  elif viz=='mle-map-peak-states':
   t=np.linspace(.01,.99,300);like=t**7*(1-t)**3;post=like*t*(1-t);axes(ax,(0,1),(0,1.1));y=like/like.max() if state=='likelihood' else post/post.max();
   if state=='posterior': ax.plot(t,like/like.max(),color=P.FAINT,lw=2,ls='--',label='원래 likelihood · MLE 0.700')
   ax.plot(t,y,color=P.PRIMARY,lw=3,label='posterior' if state=='posterior' else 'likelihood');v=.7 if state=='likelihood' else 2/3;ax.axvline(v,color=P.ACCENT,ls='--');ax.text(v,.86,f'{"MLE" if state=="likelihood" else "MAP"} = {v:.3f}',color=P.ACCENT,ha='center',weight='bold');ax.legend(frameon=False,fontsize=8)
  elif viz=='log-likelihood-transform-states':
   if state in ('product','log'):
    n=np.arange(1,101);axes(ax,(0,100),(-11,1));y=.9**n if state=='product' else n*np.log(.9);ax.plot(n,y,color=P.PRIMARY,lw=3);ax.text(98,y[-1],f'{y[-1]:.6f}' if state=='product' else f'{y[-1]:.1f}',ha='right',color=P.ACCENT,weight='bold')
   else:
    t=np.linspace(.05,.95,250);ll=7*np.log(t)+3*np.log(1-t);axes(ax,(0,1),(-22,22));ax.plot(t,ll,color=P.PRIMARY);ax.plot(t,-ll,color=P.ORANGE);ax.axvline(.7,color=P.ACCENT,ls='--')
  elif viz=='sampling-convergence-states':
   n={'n10':10,'n100':100,'n1000':1000}[state];rng=np.random.default_rng(7);x=rng.normal(size=1000)[:n];axes(ax,(-4,4),(0,.55));ax.hist(x,bins=18,density=True,color=P.PRIMARY,alpha=.65);g=np.linspace(-4,4,250);ax.plot(g,np.exp(-g*g/2)/np.sqrt(2*np.pi),color=P.INK,lw=2);ax.text(.97,.92,f'n={n} · mean={x.mean():.3f}',transform=ax.transAxes,ha='right',color=P.ACCENT,weight='bold')
  elif viz=='temperature-topk-topp-states':
   z=[3,2.4,2,1.2,.8,.4,.1,-.3];p=softmax(z,{'t05':.5,'t10':1,'t20':2,'cut':1}[state]);axes(ax,(-.7,7.7),(0,.75));cols=[P.PRIMARY]*8
   if state=='cut': cols=[P.PRIMARY]*3+[P.ORANGE]*2+[P.FAINT]*3
   ax.bar(range(8),p,color=cols)
   if state=='cut': ax.axvline(2.5,color=P.INK,ls='--',label='top-k=3 경계');ax.axvline(4.5,color=P.PRIMARY,ls='--',label='top-p=0.9 경계 · 5개 · 누적 0.930');ax.legend(frameon=False,fontsize=8)
   ax.text(.97,.92,('top-k 3개 vs top-p 5개' if state=='cut' else f'max={p.max():.3f}'),transform=ax.transAxes,ha='right',color=P.ACCENT,weight='bold')
  elif viz=='softmax-steps-states':
   z=np.array([4.5,1.5,1.0]);vals=z if state=='logit' else (np.exp(z) if state=='exp' else softmax(z));axes(ax,(-.6,2.6),(0,max(vals)*1.2));ax.bar(range(3),vals,color=P.PRIMARY);ax.set_xticks(range(3),['cat','dog','bird']);ax.text(.97,.92,('sum = 7.0' if state=='logit' else ('sum = 97.22' if state=='exp' else 'sum = 1.000')),transform=ax.transAxes,ha='right',color=P.ACCENT,weight='bold')
  else:
   if state=='curve':
    p=np.linspace(.02,.99,250);axes(ax,(0,1),(0,4));ax.plot(p,-np.log(p),color=P.PRIMARY,lw=3);a=(.4,-math.log(.4));b=(.92,-math.log(.92));ax.scatter([a[0],b[0]],[a[1],b[1]],color=P.ACCENT);ax.annotate('정답 확률 0.40 → 0.92\n손실 0.916 → 0.083',xy=b,xytext=a,color=P.ACCENT,weight='bold',arrowprops=dict(arrowstyle='->',color=P.ACCENT))
   else:
    vals=[.4,.35,.25] if state=='before' else [.92,.05,.03];axes(ax,(-.6,2.6),(0,1));ax.bar(range(3),vals,color=P.PRIMARY);ax.set_xticks(range(3),['cat','dog','bird']);ax.text(.97,.92,f'loss = {-math.log(vals[0]):.3f}',transform=ax.transAxes,ha='right',color=P.ACCENT,weight='bold')
 return draw

def mathspec(viz):
 specs={
  'pmf-pdf-states':({'sides':6},{'id':'dice','shown_as':'P(X=3)=0.167','js':'VIZMATH.inv(sides)','ref':'1/sides','value':1/6,'tol':1e-9,'in_asset':True}),
  'mean-spread-overlay-states':({'narrow':.7,'wide':2.1},{'id':'wide_var','shown_as':'variance=4.41','js':'VIZMATH.square(wide)','ref':'wide**2','value':4.41,'tol':1e-9,'in_asset':True}),
  'variance-squared-deviations':({'d':[-3,-1,1,3]},{'id':'variance','shown_as':'variance = 5','js':'VIZMATH.meanSquares(d)','ref':'sum(x*x for x in d)/len(d)','value':5,'tol':1e-9,'in_asset':True}),
  'mle-map-peak-states':({'heads':7,'tails':3,'alpha':2,'beta':2},{'id':'mle','shown_as':'MLE = 0.700','js':'VIZMATH.mle(heads,tails)','ref':'heads/(heads+tails)','value':.7,'tol':1e-9,'in_asset':True}),
  'log-likelihood-transform-states':({'p':.9,'n':100},{'id':'product','shown_as':'0.000027','js':'VIZMATH.pow(p,n)','ref':'p**n','value':.9**100,'tol':1e-9,'in_asset':True}),
  'sampling-convergence-states':({'mean10':-.202,'mean100':-.173,'mean1000':-.072},{'id':'mean1000','shown_as':'mean=-0.072','js':'VIZMATH.id(mean1000)','ref':'mean1000','value':-.072,'tol':0,'in_asset':True}),
  'temperature-topk-topp-states':({'logits':[3,2.4,2,1.2,.8,.4,.1,-.3]},{'id':'top_t1','shown_as':'max=0.424','js':'VIZMATH.maxSoftmax(logits,1)','ref':'exp(logits[0])/sum(exp(x) for x in logits)','value':.4239132716,'tol':1e-9,'in_asset':True}),
  'softmax-steps-states':({'z':[4.5,1.5,1]},{'id':'sum_exp','shown_as':'sum = 97.22','js':'VIZMATH.sumExp(z)','ref':'sum(exp(x) for x in z)','value':97.2171021993,'tol':1e-9,'in_asset':True}),
  'cross-entropy-training-states':({'before':.4,'after':.92},{'id':'before_loss','shown_as':'loss = 0.916','js':'VIZMATH.neglog(before)','ref':'-log(before)','value':-math.log(.4),'tol':1e-6,'in_asset':True})}
 fixture,claim=specs[viz]
 js="""var VIZMATH=(function(){function id(x){return x}function inv(x){return 1/x}function square(x){return x*x}function meanSquares(a){return a.reduce(function(s,x){return s+x*x},0)/a.length}function mle(h,t){return h/(h+t)}function pow(p,n){return Math.pow(p,n)}function maxSoftmax(a,t){var e=a.map(function(x){return Math.exp(x/t)}),s=e.reduce(function(x,y){return x+y},0);return Math.max.apply(null,e)/s}function sumExp(a){return a.reduce(function(s,x){return s+Math.exp(x)},0)}function neglog(x){return-Math.log(x)}return{id:id,inv:inv,square:square,meanSquares:meanSquares,mle:mle,pow:pow,maxSoftmax:maxSoftmax,sumExp:sumExp,neglog:neglog}})();"""
 return {'kind':'numeric','fixture':fixture,'claims':[claim]},js

def build_c(viz):
 m,j=mathspec(viz);states=[(sid,lab,lab,draw_for(viz)) for sid,lab in LABELS[viz]]
 write2d_mpl(str(BASE/(viz+'.html')),title=viz,purpose='고정 fixture의 상태별 확률 판단',kicker='PROBABILITY · STATISTICS',h1='같은 수치를 상태별로 비교합니다',states=states,math=m,math_js=j,seed='fixed',w=7,h=4)
 path=BASE/(viz+'.html');doc=path.read_text(encoding='utf-8');boxes=[tuple(map(float,x)) for x in re.findall(r'viewBox="([\d.\-]+) ([\d.\-]+) ([\d.]+) ([\d.]+)"',doc)]
 if boxes:
  x0=min(x for x,y,w,h in boxes);y0=min(y for x,y,w,h in boxes);x1=max(x+w for x,y,w,h in boxes);y1=max(y+h for x,y,w,h in boxes);common=f'{x0:g} {y0:g} {x1-x0:g} {y1-y0:g}';doc=re.sub(r'viewBox="[\d.\-]+ [\d.\-]+ [\d.]+ [\d.]+"',f'viewBox="{common}"',doc);path.write_text(doc,encoding='utf-8')

def a_html(viz,states,body):
 buttons=''.join(f'<button data-s="{s}" aria-pressed="{str(i==0).lower()}">{l}</button>' for i,(s,l) in enumerate(states))
 frames=''.join(f'<section data-s="{s}" class="frame {"on" if i==0 else ""}">{body(s)}</section>' for i,(s,l) in enumerate(states))
 math_a={'random-variable-mapping-states':{'kind':'numeric','fixture':{'faces':6},'claims':[{'id':'faces','shown_as':'1~6','js':'VIZMATH.id(faces)','ref':'faces','value':6,'tol':0,'in_asset':True}]},'bayes-natural-frequency-states':{'kind':'numeric','fixture':{'spam_free':300,'normal_free':60},'claims':[{'id':'posterior','shown_as':'0.833','js':'VIZMATH.ratio(spam_free,normal_free)','ref':'spam_free/(spam_free+normal_free)','value':5/6,'tol':1e-9,'in_asset':True}]},'bayes-four-boxes':{'kind':'numeric','fixture':{'prior':.4,'likelihood':.75,'evidence':.36},'claims':[{'id':'posterior','shown_as':'0.833','js':'VIZMATH.bayes(prior,likelihood,evidence)','ref':'prior*likelihood/evidence','value':5/6,'tol':1e-9,'in_asset':True}]},'ai-probability-pipeline':{'kind':'diagram','fixture':{},'claims':[]}}
 mj=json.dumps(math_a[viz],ensure_ascii=False)
 return f'''<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{viz}</title><style>:root{{--viz-ink:#37352f;--viz-muted:#787774;--viz-hairline:#e9e9e7;--viz-paper:#fff;--viz-cream:#f7f6f3;--viz-primary:#2a6fdb;--viz-primary-soft:#e3ecfb;--viz-orange:#e07b16;--viz-accent:#eb5757;--viz-font:Inter,Pretendard,sans-serif}}*{{box-sizing:border-box}}body{{margin:0;padding:14px;color:var(--viz-ink);font-family:var(--viz-font)}}h1{{font-size:18px}}button{{padding:7px;border:1px solid var(--viz-ink);background:var(--viz-paper);margin:3px}}button[aria-pressed=true]{{background:var(--viz-ink);color:var(--viz-paper)}}.stage{{padding:18px;border:1px solid var(--viz-hairline);background:var(--viz-cream);min-height:280px}}.frame{{display:none}}.frame.on{{display:grid;gap:12px}}.row{{display:flex;gap:10px;align-items:center;justify-content:center;flex-wrap:wrap}}.box{{padding:14px;border:2px solid var(--viz-primary);background:var(--viz-paper);font-weight:800;text-align:center;min-width:110px}}.arrow{{color:var(--viz-orange);font-size:24px}}.big{{font-size:26px;color:var(--viz-accent)}}</style></head><body><h1>확률 판단의 기준을 단계별로 확인합니다</h1><div role="group">{buttons}</div><div class="stage">{frames}</div><script type="application/json" id="viz-math">{mj}</script><script id="viz-math-js">var VIZMATH={{id:function(x){{return x}},ratio:function(a,b){{return a/(a+b)}},bayes:function(p,l,e){{return p*l/e}}}};if(typeof module!=="undefined")module.exports=VIZMATH;</script><script>var b=document.querySelectorAll('button'),f=document.querySelectorAll('.frame');b.forEach(x=>x.onclick=()=>{{b.forEach(y=>y.setAttribute('aria-pressed',y===x));f.forEach(y=>y.classList.toggle('on',y.dataset.s===x.dataset.s))}})</script></body></html>'''

def build_a(viz):
 if viz=='random-variable-mapping-states':
  st=[('dice','주사위 → 1~6'),('coin','동전 → 1/0'),('label','라벨 → 인덱스')]; data={'dice':'⚀ ⚁ ⚂ ⚃ ⚄ ⚅ <span class="arrow">→ X →</span> 1 2 3 4 5 6','coin':'H / T <span class="arrow">→ X →</span> 1 / 0','label':'cat / dog / bird <span class="arrow">→ X →</span> 0 / 1 / 2'}
  body=lambda s:f'<div class="box big">{data[s]}</div><p>왼쪽의 모든 가능한 현실 결과가 화살표를 지나 오른쪽 숫자 하나에 대응합니다. 확률변수 X는 이 대응 함수입니다.</p>'
 elif viz=='bayes-natural-frequency-states':
  st=[('prior','prior (사전)'),('evidence','evidence (증거)'),('posterior','posterior (사후)')]
  def body(s):
   if s=='prior': return '<div class="row"><div class="box" style="width:36%;height:190px;background:var(--viz-primary-soft)">스팸 400</div><div class="box" style="width:54%;height:190px">정상 600</div></div><p>전체 1000통이 분모입니다. P(스팸)=400/1000=0.40</p>'
   if s=='evidence': return '<div class="row"><div class="box" style="width:36%"><b>무료 포함 300</b><hr><span style="opacity:.35">무료 없음 100</span></div><div class="box" style="width:54%"><b>무료 포함 60</b><hr><span style="opacity:.35">무료 없음 540</span></div></div><p>evidence가 없는 640통은 흐려지고, 무료 포함 360통만 새 분모로 남습니다.</p>'
   return '<div class="row" style="display:flex;flex-wrap:nowrap;gap:0;width:100%"><div class="box" style="flex:0 0 83.333333%;min-width:0;padding:8px 2px;background:var(--viz-primary-soft)">스팸 300<br><b class="big">83%</b></div><div class="box" style="flex:0 0 16.666667%;min-width:0;padding:8px 2px">정상 60<br><b>17%</b></div></div><p>P(스팸|무료)=300/360=0.833으로 재정규화합니다.</p>'
 elif viz=='bayes-four-boxes':
  st=[('boxes','네 항의 역할')];body=lambda s:'<div class="row"><div class="box">prior<br>P(스팸)=0.40</div><div class="box">likelihood<br>P(무료|스팸)=0.75</div><div class="box">evidence<br>P(무료)=0.36</div><div class="box">posterior<br>P(스팸|무료)=0.833</div></div><p class="big">0.75 × 0.40 ÷ 0.36 = 0.833</p><p>evidence는 무료가 든 360통을 새 기준 집합으로 만드는 재정규화 값입니다.</p>'
 else:
  st=[('pipeline','파이프라인')];body=lambda s:'<div class="row"><div class="box">input x</div><div class="arrow">→</div><div class="box">logits</div><div class="arrow">→</div><div class="box">softmax P(y|x)</div></div><div class="row"><div class="box">training: CE</div><div class="box">generation: sampling</div><div class="box">inspection: entropy + calibration</div></div><p>범주형 확률 모델의 대표 경로이며 모든 AI의 필수 순서는 아닙니다.</p>'
 (BASE/(viz+'.html')).write_text(a_html(viz,st,body),encoding='utf-8')

def build(viz):
 if viz in LABELS:build_c(viz)
 else:build_a(viz)

if __name__=='__main__':
 for v in list(LABELS)+['random-variable-mapping-states','bayes-natural-frequency-states','bayes-four-boxes','ai-probability-pipeline']:build(v)
