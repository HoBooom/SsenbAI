#!/usr/bin/env python3
"""DESIGN v3.1 Route A domain comparison visuals for section 8.6."""
from __future__ import annotations
import json
from pathlib import Path
from residual_norm_v3_common import CSS, SWITCH, defs, esc
OUT=Path(__file__).resolve().parent.parent

def page(a,title,states,note,spec,js=""):
    bs="".join(f'<button type="button" data-target="{s}" aria-controls="state-{s}" aria-pressed="{"true" if i==0 else "false"}">{esc(l)}</button>' for i,(s,l,_) in enumerate(states)); sv="".join(v.replace('class="state',f'id="state-{s}" class="state').replace(f'data-state="{s}"',f'data-state="{s}" aria-hidden="{"false" if i==0 else "true"}"') for i,(s,_,v) in enumerate(states))
    d=f'<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{esc(title)}</title><style>{CSS}</style></head><body><p class="kicker">수학 for 인공지능 · 8.6</p><h1>{esc(title)}</h1><div class="steps">{bs}</div><div class="stage">{sv}</div><p class="note">{note}</p><script>{SWITCH}</script><script type="application/json" id="viz-math">{json.dumps(spec,ensure_ascii=False,separators=(",",":"))}</script>'
    if js:d+=f'<script id="viz-math-js">{js}</script>'
    (OUT/f'{a}.html').write_text(d+'</body></html>',encoding='utf-8')
def bx(x,y,w,h,t,cls="box",sub=""):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" class="{cls}"/><text x="{x+w/2}" y="{y+h/2-2}" class="label" text-anchor="middle">{esc(t)}</text>'+(f'<text x="{x+w/2}" y="{y+h/2+21}" class="small" text-anchor="middle">{esc(sub)}</text>' if sub else '')
def seq_boxes(labels,y=150): return ''.join(bx(45+i*140,y,115,70,t,"soft" if i%2==0 else "box",f"pos {i}") for i,t in enumerate(labels))

def llm():
    D=defs(); toks=["cat","ate","fish","then","it","slept"]
    a=f'<svg class="state on" data-state="tokens" viewBox="0 0 920 430" role="img" aria-label="여섯 text token과 위치">{D}<text x="28" y="36" class="label">text token + position</text>{seq_boxes(toks)}<text x="460" y="300" class="small" text-anchor="middle">입력 단위 = token · 대표 출력 = next-token</text></svg>'
    cells=[]
    for i in range(6):
      for j in range(6): cells.append(f'<rect x="{250+j*58}" y="{58+i*48}" width="58" height="48" class="{"muted" if j>i else "soft"}"/><text x="{279+j*58}" y="{87+i*48}" class="small" text-anchor="middle">{"×" if j>i else "가능"}</text>')
    b=f'<svg class="state" data-state="causal" viewBox="0 0 920 430" role="img" aria-label="현재와 과거만 허용하는 causal history">{D}<text x="28" y="36" class="label">causal history — 미래 key 제외</text>{"".join(cells)}<text x="460" y="380" class="small" text-anchor="middle">행=query · 열=key · 현재와 과거 j≤i</text></svg>'
    weights=[("cat",.55),("ate",.10),("fish",.08),("then",.12),("it",.15)]
    bars=''.join(f'<text x="135" y="{105+i*55}" class="label">{t}</text><rect x="240" y="{80+i*55}" width="{w*700}" height="34" class="soft"/><text x="{255+w*700}" y="{104+i*55}" class="num">{w:.2f}</text>' for i,(t,w) in enumerate(weights))
    c=f'<svg class="state" data-state="fixture" viewBox="0 0 920 430" role="img" aria-label="it query의 설명용 과거 token 가중치">{D}<text x="28" y="36" class="label">설명용 fixture — query=it</text>{bars}<text x="460" y="385" class="small" text-anchor="middle">한 query 행의 예시이며 LLM 문맥 처리 전체의 증거가 아님</text></svg>'
    return [("tokens","① token 시퀀스",a),("causal","② causal history",b),("fixture","③ 설명용 query weight",c)]
def vit():
    D=defs(); grid=''.join(f'<rect x="{250+(i%4)*90}" y="{55+(i//4)*72}" width="90" height="72" class="{"soft" if i in(0,1,4,5,15) else "box"}"/><text x="{295+(i%4)*90}" y="{97+(i//4)*72}" class="num" text-anchor="middle">p{i}</text>' for i in range(16))
    s1=f'<svg class="state on" data-state="grid" viewBox="0 0 920 430" role="img" aria-label="이미지를 4 곱하기 4 patch grid로 나눈 예시">{D}<text x="28" y="36" class="label">설명용 4×4 patch grid</text>{grid}</svg>'
    toks=''.join(bx(45+(i%8)*105,90+(i//8)*120,85,66,f"p{i}","soft" if i%3==0 else "box","vector") for i in range(16))
    s2=f'<svg class="state" data-state="tokens" viewBox="0 0 920 430" role="img" aria-label="16 patch를 vector token으로 투영">{D}<text x="28" y="36" class="label">patch → vector token 16개</text>{toks}</svg>'
    s3=f'<svg class="state" data-state="position" viewBox="0 0 920 430" role="img" aria-label="patch token에 row와 column의 2D 위치를 더함">{D}<text x="28" y="36" class="label">2D 위치 정보</text>{bx(100,135,210,95,"patch vector",sub="내용")}{bx(355,135,210,95,"row·column",cls="orange",sub="2D position")}{bx(610,135,210,95,"입력 token",cls="soft",sub="내용 + 위치")}<path d="M310 182 L355 182 M565 182 L610 182" class="arrow"/></svg>'
    s4=f'<svg class="state" data-state="attention" viewBox="0 0 920 430" role="img" aria-label="기본 ViT 예시에서 한 patch가 전체 patch를 후보로 attention">{D}<text x="28" y="36" class="label">기본형: 전체 patch가 후보</text>{grid}<circle cx="565" cy="307" r="30" fill="var(--viz-orange-soft)" stroke="var(--viz-orange)" stroke-width="4"/><text x="460" y="390" class="small" text-anchor="middle">window·local 변형에서는 후보 범위가 달라질 수 있음</text></svg>'
    return [("grid","① patch grid",s1),("tokens","② patch token",s2),("position","③ 2D 위치",s3),("attention","④ patch attention",s4)]
def recsys():
    D=defs(); labs=["drama","sf-1","comedy","sf-2","sf-3"]
    a=f'<svg class="state on" data-state="history" viewBox="0 0 920 430" role="img" aria-label="다섯 item action의 시간 순서 history">{D}<text x="28" y="36" class="label">item/action history → next-item</text>{seq_boxes(labs)}<text x="460" y="310" class="small" text-anchor="middle">시간은 왼쪽에서 오른쪽 · 마지막에 next-item 예측</text></svg>'
    combined=''.join(bx(45+i*140,150,115,70,labs[i],"soft" if i%2==0 else "box",f"emb + time {i}") for i in range(5))
    b=f'<svg class="state" data-state="tokens" viewBox="0 0 920 430" role="img" aria-label="각 item embedding에 해당 위치의 순서와 시간 정보를 더함">{D}<text x="28" y="36" class="label">각 item = embedding + time/order</text>{combined}<text x="460" y="310" class="small" text-anchor="middle">time/order는 별도 token이 아니라 각 item 표현에 더하는 정보</text><text x="460" y="342" class="small" text-anchor="middle">짧은 history를 batch로 묶을 때 padding mask도 사용 가능</text></svg>'
    ws=[.05,.12,.08,.30,.45]; bars=''.join(f'<text x="120" y="{90+i*55}" class="label">{labs[i]}</text><rect x="240" y="{67+i*55}" width="{ws[i]*800}" height="34" class="soft"/><text x="{250+ws[i]*800}" y="{91+i*55}" class="num">{ws[i]:.2f}</text>' for i in range(5))
    c=f'<svg class="state" data-state="weights" viewBox="0 0 920 430" role="img" aria-label="설명용 next-item attention weight가 최근 SF item에 크게 표시">{D}<text x="28" y="36" class="label">설명용 next-item weight</text>{bars}<text x="460" y="385" class="small" text-anchor="middle">최근 SF 선호는 이 fixture의 관찰이며 일반 규칙이 아님</text></svg>'
    return [("history","① item history",a),("tokens","② item token·시간",b),("weights","③ 설명용 next-item weight",c)]
def graph():
    D=defs(); nodes=lambda clsD="box",clsE="box": bx(390,160,120,76,"A query",cls="orange",sub="self-loop 선택")+bx(140,80,110,70,"B",cls="soft",sub="이웃")+bx(140,270,110,70,"C",cls="soft",sub="이웃")+bx(690,80,110,70,"D",cls=clsD,sub="비연결")+bx(690,270,110,70,"E",cls=clsE,sub="비연결")+'<path d="M250 115 L390 180 M250 305 L390 215" class="arrow"/>'
    a=f'<svg class="state on" data-state="graph" viewBox="0 0 920 430" role="img" aria-label="query node A와 연결된 B C, 연결되지 않은 D E">{D}<text x="28" y="36" class="label">graph와 query node</text>{nodes()}</svg>'
    b=f'<svg class="state" data-state="mask" viewBox="0 0 920 430" role="img" aria-label="A의 adjacency 이웃 B C와 선택적 self-loop만 후보">{D}<text x="28" y="36" class="label">neighborhood mask</text>{nodes("muted","muted")}<text x="460" y="390" class="small" text-anchor="middle">허용 후보 N(A)={"{"}B,C{"}"} + 선택적 self-loop A · D,E 제외</text></svg>'
    c=f'<svg class="state" data-state="aggregate" viewBox="0 0 920 430" role="img" aria-label="허용된 이웃 B C와 self A의 value를 가중합">{D}<text x="28" y="36" class="label">허용 이웃의 value 가중합</text>{bx(100,135,150,80,"B value",cls="soft",sub="0.50")}{bx(285,135,150,80,"C value",cls="soft",sub="0.30")}{bx(470,135,150,80,"A self",cls="orange",sub="0.20")}{bx(700,135,150,80,"A 새 표현",cls="soft",sub="weighted sum")}<path d="M250 175 L700 175 M435 175 L700 175 M620 175 L700 175" class="arrow"/><text x="460" y="310" class="small" text-anchor="middle">score 함수는 dot-product·additive·edge-aware 등 달라질 수 있음</text></svg>'
    return [("graph","① graph와 query",a),("mask","② neighborhood mask",b),("aggregate","③ 이웃 가중합",c)]
def generate(a):
    js="var VIZMATH=(function(){function sum(x){return x.reduce(function(a,b){return a+b;},0);}return{sum:sum};})();"
    if a=="llm-causal-attention-states": page(a,"LLM — token·causal history·next-token",llm(),"query weight 한 행은 설명 fixture이며 LLM의 문맥 처리 전체를 단일 head로 환원하지 않습니다.",{"kind":"numeric","fixture":{"w":[.55,.10,.08,.12,.15]},"claims":[{"id":"weight-sum","shown_as":"fixture query weights sum to one","js":"VIZMATH.sum(w)","ref":"sum(w)","value":1,"tol":1e-9,"in_asset":False}]},js)
    elif a=="vit-patch-states": page(a,"ViT — patch·2D 위치·patch attention",vit(),"4×4=16 patch는 설명 예시입니다. pixel patch 크기와 attention 후보 범위는 모델마다 다를 수 있습니다.",{"kind":"numeric","fixture":{"rows":4,"cols":4},"claims":[{"id":"patch-count","shown_as":"four by four grid makes sixteen patches","js":"VIZMATH.mul(rows,cols)","ref":"rows*cols","value":16,"tol":1e-9,"in_asset":"16개"}]},"var VIZMATH=(function(){function mul(a,b){return a*b;}return{mul:mul};})();")
    elif a=="recsys-sequence-states": page(a,"순차 추천 — item history에서 next-item으로",recsys(),"최근 SF weight는 고정 fixture이며 실제 사용자의 일반 패턴으로 단정하지 않습니다.",{"kind":"numeric","fixture":{"w":[.05,.12,.08,.30,.45]},"claims":[{"id":"weight-sum","shown_as":"next-item fixture weights sum to one","js":"VIZMATH.sum(w)","ref":"sum(w)","value":1,"tol":1e-9,"in_asset":False}]},js)
    elif a=="graph-neighbor-attention-states": page(a,"그래프 — 연결된 이웃만 attention 후보",graph(),"그래프 attention은 보통 adjacency 이웃과 선택적 self-loop로 후보를 제한하며 score 함수는 달라질 수 있습니다.",{"kind":"numeric","fixture":{"w":[.5,.3,.2]},"claims":[{"id":"neighbor-weight-sum","shown_as":"allowed neighbor weights sum to one","js":"VIZMATH.sum(w)","ref":"sum(w)","value":1,"tol":1e-9,"in_asset":False}]},js)
    else: raise ValueError(a)
