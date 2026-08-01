#!/usr/bin/env python3
"""DESIGN v3.1 Route A diagrams for section 8.5."""
from __future__ import annotations
import json
from pathlib import Path
from residual_norm_v3_common import CSS, SWITCH, defs, esc

OUT = Path(__file__).resolve().parent.parent

def page(asset_id, title, states, note, spec, math_js=""):
    buttons="".join(f'<button type="button" data-target="{sid}" aria-controls="state-{sid}" aria-pressed="{"true" if i==0 else "false"}">{esc(lab)}</button>' for i,(sid,lab,_) in enumerate(states))
    svgs="".join(svg.replace('class="state',f'id="state-{sid}" class="state').replace(f'data-state="{sid}"',f'data-state="{sid}" aria-hidden="{"false" if i==0 else "true"}"') for i,(sid,_,svg) in enumerate(states))
    doc=f'<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{esc(title)}</title><style>{CSS}</style></head><body><p class="kicker">수학 for 인공지능 · 8.5</p><h1>{esc(title)}</h1><div class="steps" role="group" aria-label="시각자료 상태 선택">{buttons}</div><div class="stage">{svgs}</div><p class="note">{note}</p><script>{SWITCH}</script><script type="application/json" id="viz-math">{json.dumps(spec,ensure_ascii=False,separators=(",",":"))}</script>'
    if math_js: doc+=f'<script id="viz-math-js">{math_js}</script>'
    doc+='</body></html>'
    (OUT/f'{asset_id}.html').write_text(doc,encoding='utf-8')

def box(x,y,w,h,label,cls="box",sub=""):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" class="{cls}"/><text x="{x+w/2}" y="{y+h/2-2}" class="label" text-anchor="middle">{esc(label)}</text>'+(f'<text x="{x+w/2}" y="{y+h/2+22}" class="small" text-anchor="middle">{esc(sub)}</text>' if sub else '')

def pipeline_states():
    D=defs(); base=[("x",70,"x","(B,S,D)"),("ln1",235,"LN(x)","(B,S,D)"),("mha",400,"causal MHA","token 혼합"),("add1",575,"+ x → r","(B,S,D)"),("ln2",70,"LN(r)","(B,S,D)"),("ffn",235,"FFN","D→d_ff→D"),("add2",410,"+ r → y","(B,S,D)"),("out",700,"output y","(B,S,D)")]
    states=[]
    specs=[("input","① 입력 x·첫 LN",{0,1},"입력과 첫 정규화"),("attn","② causal MHA·첫 residual",{2,3},"첫 residual 기준은 x"),("ffn","③ 둘째 LN·FFN",{4,5},"FFN 내부만 너비 확장"),("output","④ 둘째 residual·출력 y",{6},"둘째 residual 기준은 r")]
    for k,(sid,lab,on,head) in enumerate(specs):
        parts=[]
        for i,(_,x,label,sub) in enumerate(base[:4]): parts.append(box(x,115,135,82,label,"soft" if i in on else "muted",sub))
        for i,(_,x,label,sub) in enumerate(base[4:],start=4): parts.append(box(x,275,135,82,label,"soft" if i in on or (i==7 and 6 in on) else "muted",sub))
        for x1,x2,y in [(205,235,156),(370,400,156),(535,575,156),(205,235,316),(370,410,316),(545,700,316)]: parts.append(f'<path d="M{x1} {y} L{x2} {y}" class="arrow-ink"/>')
        parts.append('<path d="M710 156 L710 240 L70 240 L70 275" class="arrow-ink"/>')
        svg=f'<svg class="state{" on" if k==0 else ""}" data-state="{sid}" viewBox="0 0 920 430" role="img" aria-label="{esc(head)}">{D}<text x="28" y="36" class="label">{esc(head)}</text>'+''.join(parts)+'</svg>'
        states.append((sid,lab,svg))
    return states

def ffn_states():
    D=defs(); specs=[("input","① 토큰별 입력 (3,4)",4,"입력 D=4"),("wide","② 같은 MLP로 확장 (3,6)",6,"W₁: D→d_ff"),("output","③ 다시 투영 (3,4)",4,"W₂: d_ff→D")];out=[]
    for k,(sid,lab,n,head) in enumerate(specs):
        rows=[]
        for i in range(3):
            rows.append(f'<text x="105" y="{132+i*92}" class="label">token {i}</text>')
            for j in range(n): rows.append(f'<rect x="{205+j*80}" y="{95+i*92}" width="62" height="58" class="{"soft" if j%2==0 else "box"}"/><text x="{236+j*80}" y="{130+i*92}" class="num" text-anchor="middle">f{j}</text>')
        svg=f'<svg class="state{" on" if k==0 else ""}" data-state="{sid}" viewBox="0 0 920 430" role="img" aria-label="{esc(head)}">{D}<text x="28" y="36" class="label">{esc(head)}</text>'+''.join(rows)+f'<text x="460" y="397" class="small" text-anchor="middle">행 사이 화살표 없음 · 같은 파라미터를 각 token 행에 독립 적용</text></svg>'
        out.append((sid,lab,svg))
    return out

def family_states():
    D=defs();out=[]
    enc=f'<svg class="state on" data-state="encoder" viewBox="0 0 920 430" role="img" aria-label="encoder-only 양방향 self-attention과 표현 출력">{D}<text x="28" y="36" class="label">encoder-only — 양방향 self-attention</text>{box(80,145,180,90,"입력 tokens",sub="앞·뒤 문맥")}{box(370,145,210,90,"양방향 self-attn",cls="soft",sub="모든 위치 참고")}{box(690,145,160,90,"문맥 표현",sub="분류·검색") }<path d="M260 190 L370 190 M580 190 L690 190" class="arrow"/><text x="460" y="320" class="small" text-anchor="middle">대표 계열: 이해·표현 학습 · 특정 모델 하나로 고정되지 않음</text></svg>'
    dec=f'<svg class="state" data-state="decoder" viewBox="0 0 920 430" role="img" aria-label="decoder-only causal self-attention과 다음 토큰 출력">{D}<text x="28" y="36" class="label">decoder-only — causal self-attention</text>{box(80,145,180,90,"이전 tokens",sub="현재·과거")}{box(370,145,210,90,"causal self-attn",cls="orange",sub="미래 mask")}{box(690,145,160,90,"다음 token",sub="생성 분포") }<path d="M260 190 L370 190 M580 190 L690 190" class="arrow"/><text x="460" y="320" class="small" text-anchor="middle">대표 계열: 자기회귀 생성 · 출력 token을 다시 입력</text></svg>'
    ed=f'<svg class="state" data-state="encdec" viewBox="0 0 920 430" role="img" aria-label="encoder-decoder의 encoder self attention, decoder causal self attention, cross attention 연결">{D}<text x="28" y="36" class="label">encoder-decoder — source와 target을 연결</text>{box(55,105,180,78,"source encoder",sub="양방향 self")}{box(55,265,180,78,"target decoder",cls="orange",sub="causal self")}{box(360,185,200,86,"cross-attention",cls="soft",sub="Q=decoder · K,V=encoder")}{box(700,185,160,86,"target 출력",sub="번역·요약")}<path d="M235 144 L360 212 M235 304 L360 244 M560 228 L700 228" class="arrow"/><text x="460" y="385" class="small" text-anchor="middle">decoder query가 encoder의 source 표현을 key·value로 읽음</text></svg>'
    return [("encoder","① encoder-only",enc),("decoder","② decoder-only",dec),("encdec","③ encoder-decoder",ed)]

def generate(asset_id):
    if asset_id=="transformer-block-pipeline-states":
        spec={"kind":"numeric","fixture":{"B":1,"S":3,"D":4},"claims":[{"id":"block-elements","shown_as":"input and output preserve B times S times D elements","js":"VIZMATH.n(B,S,D)","ref":"B*S*D","value":12,"tol":1e-9,"in_asset":"(B,S,D)"}]};js="var VIZMATH=(function(){function n(a,b,c){return a*b*c;}return{n:n};})();"
        page(asset_id,"pre-LN decoder block — 두 residual 경로",pipeline_states(),"대표 decoder-only pre-LN 블록입니다. 원조 Transformer의 post-LN까지 모든 구조가 이 순서인 것은 아닙니다.",spec,js)
    elif asset_id=="ffn-tokenwise-states":
        spec={"kind":"numeric","fixture":{"S":3,"D":4,"DFF":6},"claims":[{"id":"hidden-elements","shown_as":"three token rows expand to six features each","js":"VIZMATH.mul(S,DFF)","ref":"S*DFF","value":18,"tol":1e-9,"in_asset":"(3,6)"},{"id":"output-elements","shown_as":"three token rows return to four features each","js":"VIZMATH.mul(S,D)","ref":"S*D","value":12,"tol":1e-9,"in_asset":"(3,4)"}]};js="var VIZMATH=(function(){function mul(a,b){return a*b;}return{mul:mul};})();"
        page(asset_id,"FFN — 같은 MLP를 각 token에 독립 적용",ffn_states(),"attention은 token 사이를 섞지만 FFN에는 행 사이 연결이 없습니다. 내부 너비만 D→d_ff→D로 바뀝니다.",spec,js)
    elif asset_id=="transformer-family-compare-states":
        page(asset_id,"Transformer 세 계열 — attention 연결 비교",family_states(),"BERT·GPT 등은 대표 예시이며 encoder·decoder라는 구조가 특정 모델 하나의 이름과 같다는 뜻은 아닙니다.",{"kind":"diagram","fixture":{},"claims":[]})
    else: raise ValueError(asset_id)
