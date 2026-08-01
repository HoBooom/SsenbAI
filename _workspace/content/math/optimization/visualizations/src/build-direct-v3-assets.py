#!/usr/bin/env python3
"""Build path-A self-contained HTML diagrams for optimization chapter."""
from pathlib import Path
import html, json, math

OUT=Path(__file__).resolve().parent.parent
ROOT=""":root{--viz-paper:#fff;--viz-cream:#f7f6f3;--viz-ink:#37352f;--viz-muted:#787774;--viz-hairline:#e9e9e7;--viz-faint:#d3d1cb;--viz-primary:#2a6fdb;--viz-primary-soft:#e3ecfb;--viz-orange:#e07b16;--viz-orange-soft:#f8e8d4;--viz-accent:#eb5757;--viz-accent-soft:#fbe3e3;--viz-teal:#2a9d8f;--viz-font:Inter,Pretendard,sans-serif}*{box-sizing:border-box}body{margin:0;padding:20px;color:var(--viz-ink);background:var(--viz-paper);font-family:var(--viz-font)}.k{font-size:12px;color:var(--viz-primary);font-weight:800;letter-spacing:.08em;text-transform:uppercase}h1{font-size:22px;margin:5px 0 14px}.steps{display:flex;gap:7px;flex-wrap:wrap;margin-bottom:14px}.steps button{border:1px solid var(--viz-hairline);border-radius:3px;padding:7px 10px;background:var(--viz-paper);color:var(--viz-muted);font-weight:700}.steps button[aria-pressed=true]{border-color:var(--viz-primary);background:var(--viz-primary-soft);color:var(--viz-primary)}.frame{display:none;min-height:310px;max-width:100%}.frame.on{display:block}.panel{max-width:100%;border:1px solid var(--viz-hairline);border-radius:4px;background:var(--viz-cream);padding:16px}.row{display:flex;align-items:center;justify-content:center;gap:14px;flex-wrap:wrap}.box{min-width:125px;border:2px solid var(--viz-ink);background:var(--viz-paper);padding:14px;text-align:center;border-radius:3px;font-weight:750}.box.blue{border-color:var(--viz-primary);background:var(--viz-primary-soft);color:var(--viz-primary)}.box.orange{border-color:var(--viz-orange);background:var(--viz-orange-soft);color:var(--viz-orange)}.arrow{font-size:24px;color:var(--viz-muted)}.note{max-width:100%;margin-top:12px;padding:10px 12px;border-left:3px solid var(--viz-accent);background:var(--viz-accent-soft)}.grid{display:grid;grid-template-columns:repeat(10,13px);gap:3px}.cell{width:13px;height:13px;border:1px solid var(--viz-faint);background:var(--viz-paper)}.cell.on{background:var(--viz-primary)}.bars{display:grid;grid-template-columns:70px repeat(8,1fr) 120px;gap:5px;align-items:center;margin:12px 0}.bar{height:14px;background:var(--viz-primary)}.bar.neg{background:var(--viz-orange)}.meter{height:14px;background:var(--viz-primary);min-width:2px}.scope{border:2px dashed var(--viz-muted);padding:13px}.epoch{border:2px solid var(--viz-accent);padding:10px;background:var(--viz-accent-soft)}.tag{font-size:12px;border:1px solid var(--viz-primary);color:var(--viz-primary);padding:4px 6px;border-radius:3px}.pixel{display:grid;grid-template-columns:repeat(6,16px);gap:2px}.px{width:16px;height:16px;background:var(--viz-primary-soft);border:1px solid var(--viz-faint)}.px.dark{background:var(--viz-primary)}.cfg{display:grid;grid-template-columns:1fr 1fr;gap:7px}.cfg div{border:1px solid var(--viz-hairline);padding:8px;font-family:ui-monospace,monospace}.wide{grid-column:1/-1}.small{font-size:12px;color:var(--viz-muted)}math{font-family:serif}.step-line{display:grid;grid-template-columns:68px minmax(80px,1fr) 132px;gap:9px;align-items:center;margin:15px 0}.step-line>*{min-width:0}.step-value{font-size:12px;font-variant-numeric:tabular-nums;white-space:nowrap}.settings{display:inline-flex;max-width:100%;flex-wrap:wrap;gap:3px 8px;vertical-align:middle}.settings math{white-space:nowrap}@media(max-width:600px){body{padding:12px}.box{min-width:100px}.frame{min-height:380px}.step-line{grid-template-columns:60px minmax(70px,1fr)}.step-value{grid-column:2;white-space:normal;overflow-wrap:anywhere}}"""
JS="""const VIZMATH={ratio:(a,b)=>a/b,ema:(g,b)=>{let m=0;for(const x of g)m=b*m+(1-b)*x;return m;},rms:(g,b)=>{let v=0;for(const x of g)v=b*v+(1-b)*x*x;return Math.sqrt(v);},adamStep:(g,b1,b2,eta,eps)=>{let m=0,v=0;for(const x of g){m=b1*m+(1-b1)*x;v=b2*v+(1-b2)*x*x;}const t=g.length,mh=m/(1-b1**t),vh=v/(1-b2**t);return Math.abs(eta*mh/(Math.sqrt(vh)+eps));},noisy:(x,s)=>x+s,loss:(a,b)=>{let z=0;for(let i=0;i<a.length;i++)z+=(a[i]-b[i])**2;return z/a.length}};"""
EN={
 'minibatch-cost-states':{'full-batch':'full batch','mini-batch':'mini-batch','cost-compare':'cost comparison'},
 'adam-adaptive-step-states':{'grad-history':'1. gradient histories','noisy-shrink':'2. bias-corrected moments','stable-keep':'3. final coordinate steps'},
 'training-loop-anatomy-states':{'loop':'four-step loop','data':'+ mini-batch','clip':'+ gradient clipping','optim':'+ optimizer and scheduler'},
 'diffusion-training-flow-states':{'add-noise':'1. add noise','predict':'2. predict noise','update':'3. loss and update'},
 'config-to-loop-map':{'map':'config to loop'},
}

def build(asset,title,kicker,states,math,note=""):
    buttons=''.join(f'<button type="button" data-s="{sid}" data-en="{html.escape(EN[asset][sid])}" aria-pressed="{str(i==0).lower()}">{html.escape(label)}</button>' for i,(sid,label,_) in enumerate(states))
    frames=''.join(f'<section class="frame {"on" if i==0 else ""}" data-s="{sid}" role="img" aria-label="{html.escape(label)}">{body}</section>' for i,(sid,label,body) in enumerate(states))
    doc=f'''<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{html.escape(title)}</title><style>{ROOT}</style></head><body><div class="k">{html.escape(kicker)}</div><h1>{html.escape(title)}</h1><div class="steps" role="group" aria-label="그림 상태">{buttons}</div>{frames}{note}<script type="application/json" id="viz-math">{json.dumps(math,ensure_ascii=False)}</script><script id="viz-math-js">{JS}\nif(typeof module!=="undefined")module.exports=VIZMATH;</script><script>(function(){{var b=document.querySelectorAll('.steps button'),f=document.querySelectorAll('.frame');b.forEach(x=>x.onclick=function(){{b.forEach(y=>y.setAttribute('aria-pressed',y===x?'true':'false'));f.forEach(y=>y.classList.toggle('on',y.dataset.s===x.dataset.s))}})}})();</script></body></html>'''
    (OUT/f'{asset}.html').write_text(doc,encoding='utf-8')

def grid(n_on):
    return '<div class="grid">'+''.join(f'<span class="cell {"on" if i<n_on else ""}"></span>' for i in range(100))+'</div>'

build('minibatch-cost-states','한 걸음이 읽는 표본 수','MINI-BATCH',[
 ('full-batch','전체 배치',f'<div class="panel row">{grid(100)}<div class="box">전체 1,000,000개<br><span class="small">한 갱신의 정확한 평균</span></div></div>'),
 ('mini-batch','미니배치',f'<div class="panel row">{grid(6)}<div class="box blue">무작위 128개<br><span class="small">한 갱신의 추정 평균</span></div></div>'),
 ('cost-compare','비용 비교','<div class="panel"><div class="box">한 갱신: 1,000,000 표본</div><div style="height:10px"></div><div class="box blue" style="width:16%">한 갱신: 128 표본</div><p class="note">표본 수 비율은 7,812.5배입니다. 실제 갱신 빈도와 벽시계 시간은 GPU 병렬성·메모리 이동·오버헤드를 포함해 측정해야 합니다.</p></div>')],
 {'kind':'numeric','fixture':{'full':1000000,'mini':128},'claims':[{'id':'sample-ratio','js':'VIZMATH.ratio(full,mini)','ref':'Rational(full,mini)','value':7812.5,'in_asset':'7,812.5'}]})

G={'A':[1.6,-1.4,1.2,-1.7,1.5,-1.2,1.6,-1.5],'B':[.35,.30,.40,.32,.36,.30,.34,.38],'C':[.9,-.3,1.1,.2,-.5,1,.6,-.2]}
BETA1=.9; BETA2=.999; ETA=.001; EPS=1e-8

def adam_stats(vals):
    m=v=0.0
    for g in vals:
        m=BETA1*m+(1-BETA1)*g
        v=BETA2*v+(1-BETA2)*g*g
    t=len(vals)
    mhat=m/(1-BETA1**t)
    vhat=v/(1-BETA2**t)
    scale=math.sqrt(vhat)
    signed=-ETA*mhat/(scale+EPS)
    return mhat,scale,signed

STATS={k:adam_stats(vals) for k,vals in G.items()}

M_G_RANGE='<math aria-label="g 1부터 g 8"><msub><mi>g</mi><mn>1</mn></msub><mo>…</mo><msub><mi>g</mi><mn>8</mn></msub></math>'
M_MHAT8='<math aria-label="편향 보정한 m 8"><mover accent="true"><msub><mi>m</mi><mn>8</mn></msub><mo>^</mo></mover></math>'
M_SQRT_VHAT8='<math aria-label="편향 보정한 v 8의 제곱근"><msqrt><mover accent="true"><msub><mi>v</mi><mn>8</mn></msub><mo>^</mo></mover></msqrt></math>'
M_STEP8='<math aria-label="델타 w 8의 절댓값"><mo>|</mo><mi>Δ</mi><msub><mi>w</mi><mn>8</mn></msub><mo>|</mo></math>'

def grad_rows():
    out=''
    for k,vals in G.items():
        bars=''.join(f'<span class="bar {"neg" if v<0 else ""}" style="opacity:{.35+abs(v)/2};height:{7+abs(v)*9:.1f}px"></span>' for v in vals)
        out+=f'<div class="bars"><b data-en="parameter {k}">파라미터 {k}</b>{bars}<span class="small">{M_G_RANGE}</span></div>'
    return '<div class="panel">'+out+'<p class="small" data-en="blue = positive gradient · orange = negative gradient">파랑 = 양의 gradient · 주황 = 음의 gradient</p></div>'

def moment_cards():
    cards=''
    for k,(mhat,scale,_) in STATS.items():
        cards+=f'<div class="box"><b data-en="parameter {k}">파라미터 {k}</b><br><span class="small">{M_MHAT8}</span><br>{mhat:+.4f}<br><span class="small">{M_SQRT_VHAT8}</span><br>{scale:.4f}</div>'
    note=f'<p class="note" data-en="For A, directions cancel while the size scale stays large. For B, the bias-corrected direction and size scale are nearly equal.">A는 방향이 서로 상쇄되지만 크기 척도는 크게 남습니다. B는 {M_MHAT8}과 {M_SQRT_VHAT8}이 거의 같아 방향이 유지됩니다.</p>'
    return '<div class="panel row">'+cards+'</div>'+note

def step_rows():
    max_step=max(abs(s[2]) for s in STATS.values())
    rows=''
    for k,(_,_,signed) in STATS.items():
        width=100*abs(signed)/max_step
        rows+=f'<div class="step-line"><b data-en="parameter {k}">파라미터 {k}</b><span style="height:18px;background:var(--viz-primary-soft);border:1px solid var(--viz-hairline)"><span style="display:block;width:{width:.2f}%;height:100%;background:var(--viz-primary)"></span></span><span class="step-value">{M_STEP8} = {abs(signed):.7f}</span></div>'
    params='<span class="settings" role="math" aria-label="에타 0.001, 베타 1은 0.9, 베타 2는 0.999, 엡실론은 10의 마이너스 8승"><math><mi>η</mi><mo>=</mo><mn>0.001</mn></math><math><msub><mi>β</mi><mn>1</mn></msub><mo>=</mo><mn>0.9</mn></math><math><msub><mi>β</mi><mn>2</mn></msub><mo>=</mo><mn>0.999</mn></math><math><mi>ε</mi><mo>=</mo><msup><mn>10</mn><mrow><mo>−</mo><mn>8</mn></mrow></msup></math></span>'
    return '<div class="panel">'+rows+'</div><p class="note" data-en="All bars use the same scale. Adam settings are shown next.">모든 막대는 같은 눈금입니다. '+params+'</p>'

adam_ref=lambda key: f'Abs(eta*(sum([(1-beta1)*(beta1**(len(g{key})-1-i))*x for i,x in enumerate(g{key})])/(1-beta1**len(g{key})))/(sqrt(sum([(1-beta2)*(beta2**(len(g{key})-1-i))*x*x for i,x in enumerate(g{key})])/(1-beta2**len(g{key})))+eps))'
adam_claim=lambda key: {'id':f'adam-step-{key.lower()}','js':f'VIZMATH.adamStep(g{key},beta1,beta2,eta,eps)','ref':adam_ref(key),'value':abs(STATS[key][2]),'tol':1e-12,'in_asset':f'{abs(STATS[key][2]):.7f}'}
build('adam-adaptive-step-states','Adam의 좌표별 마지막 보폭','ADAM',[
 ('grad-history','1. gradient 기록',grad_rows()),
 ('noisy-shrink','2. 편향 보정한 두 기록',moment_cards()),
 ('stable-keep','3. 실제 마지막 보폭',step_rows())],
 {'kind':'numeric','fixture':{'gA':G['A'],'gB':G['B'],'gC':G['C'],'beta1':BETA1,'beta2':BETA2,'eta':ETA,'eps':EPS},'claims':[adam_claim('A'),adam_claim('B'),adam_claim('C')]})

loop='<div class="panel row"><div class="box">1. 예측</div><span class="arrow">→</span><div class="box">2. 손실/보상</div><span class="arrow">→</span><div class="box">3. 기울기</div><span class="arrow">→</span><div class="box">4. optimizer.step()</div></div>'
build('training-loop-anatomy-states','학습 루프와 상태 갱신 위치','TRAINING LOOP',[
 ('loop','네 박자 루프',loop),
 ('data','+ mini-batch',loop+'<div class="row"><span class="tag">batch_size → 데이터 묶음/손실 계산</span></div>'),
 ('clip','+ gradient clipping',loop+'<div class="row"><span class="tag">loss.backward()</span><span class="arrow">→</span><span class="tag">clip_grad_norm_</span><span class="arrow">→</span><span class="tag">optimizer.step()</span></div>'),
 ('optim','+ optimizer와 scheduler',loop+'<div class="row"><span class="tag">optimizer.step(): AdamW + decoupled decay</span><span class="arrow">→</span><span class="tag">scheduler.step(): 다음 학습률</span></div><p class="note">scheduler는 별도 상태와 호출을 갖습니다. 일반적인 루프에서 optimizer.step()이 schedule까지 대신 적용하지 않습니다.</p>')],
 {'kind':'diagram','fixture':{},'claims':[]})

pix=lambda dark:'<div class="pixel">'+''.join(f'<span class="px {"dark" if (i*7)%11<dark else ""}"></span>' for i in range(36))+'</div>'
tile=lambda label,en,dark,detail='':f'<div class="box"><b data-en="{en}">{label}</b><br>{pix(dark)}<span class="small">{detail}</span></div>'
build('diffusion-training-flow-states','Diffusion 학습의 세 단계','DIFFUSION',[
 ('add-noise','1. 노이즈 섞기',f'<div class="panel row">{tile("깨끗한 이미지 x₀","clean image x0",3,"fixture x₀=0.8")}<span class="arrow">+</span>{tile("정답 노이즈 ε","target noise epsilon",5,"fixture ε=-0.4")}<span class="arrow">→</span>{tile("노이즈 이미지 xₜ","noisy image xt",7,"αₜ=0.64 → 0.4")}</div><p class="note">학습 코드가 ε를 직접 뽑아 xₜ를 만들므로 정답 노이즈를 알고 있습니다. <math><msub><mi>x</mi><mi>t</mi></msub><mo>=</mo><msqrt><msub><mi>α</mi><mi>t</mi></msub></msqrt><msub><mi>x</mi><mn>0</mn></msub><mo>+</mo><msqrt><mrow><mn>1</mn><mo>−</mo><msub><mi>α</mi><mi>t</mi></msub></mrow></msqrt><mi>ε</mi></math></p>'),
 ('predict','2. 모델이 노이즈 예측',f'<div class="panel row">{tile("입력 xₜ","input xt",7)}<span class="arrow">→</span><div class="box blue" data-en="noise prediction model">노이즈 예측 모델<br>ε̂θ(xₜ,t)</div><span class="arrow">→</span>{tile("예측 노이즈 ε̂","predicted noise epsilon hat",5)}</div>'),
 ('update','3. 손실 → 갱신','<div class="panel row"><div class="box">||ε−ε̂||²</div><span class="arrow">→</span><div class="box">gradient</div><span class="arrow">→</span><div class="box blue">AdamW step</div></div>')],
 {'kind':'numeric','fixture':{'x':.8,'eps':-.4,'a':.64},'claims':[{'id':'noised-value','js':'Math.sqrt(a)*x+Math.sqrt(1-a)*eps','ref':'sqrt(a)*x+sqrt(1-a)*eps','value':.4,'in_asset':'0.4'}]})

build('config-to-loop-map','설정값은 연산 위치와 실행 범위가 다릅니다','CONFIG MAP',[
 ('map','설정표 → 루프','<div class="epoch"><b>epochs: 3 — 아래 전체 반복을 데이터셋 3바퀴 동안 감싸는 실행 범위</b><div class="panel row"><div class="box">데이터 묶음<br><span class="tag">batch_size</span></div><span class="arrow">→</span><div class="box">예측·손실</div><span class="arrow">→</span><div class="box">backward<br><span class="tag">grad_clip</span></div><span class="arrow">→</span><div class="box blue">optimizer.step<br><span class="tag">AdamW·lr·weight_decay</span></div><span class="arrow">→</span><div class="box blue">scheduler.step<br><span class="tag">warmup·cosine</span></div></div></div>')],
 {'kind':'diagram','fixture':{},'claims':[]})
