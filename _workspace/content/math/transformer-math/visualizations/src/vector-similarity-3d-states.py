"""WebGL 없이 항상 보이는 3D 벡터 유사도 도식 — DESIGN v3.1 Route A.

Plotly/WebGL 캔버스가 학습 iframe에서 공백으로 남는 실제 회귀를 제거한다. 3차원 좌표를
결정론적 등각 투영으로 SVG에 사상하고, 세 관계를 유한 상태 버튼으로 전환한다.
"""
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "vector-similarity-3d-states.html"

HTML = r'''<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"/>
<meta name="viewport" content="width=device-width,initial-scale=1"/>
<title>3차원 벡터 공간에서 보는 query·key 유사도</title>
<!-- Purpose: WebGL 없이 실제 3D 좌표를 등각 투영해 query-key cosine 1/0/-1을 비교한다.
     Data: fixed q=[2,1,1], aligned=q, orthogonal=[-1,2,0], opposite=-q. Seed: n/a. Route A. -->
<style>
:root{--viz-ink:#37352f;--viz-ink-70:rgba(55,53,47,.7);--viz-muted:#787774;--viz-hairline:#E9E9E7;--viz-faint:#D3D1CB;--viz-paper:#fff;--viz-cream:#F7F6F3;--viz-accent:#EB5757;--viz-accent-soft:rgba(235,87,87,.12);--viz-primary:#2a6fdb;--viz-primary-deep:#1c4fa0;--viz-primary-soft:#e3ecfb;--viz-orange:#e07b16;--viz-orange-soft:#f8e8d4;--viz-teal:#2a9d8f;--viz-font:'Inter','Pretendard',-apple-system,system-ui,sans-serif}
*{box-sizing:border-box}body{margin:0;padding:14px;background:var(--viz-paper);color:var(--viz-ink);font-family:var(--viz-font);-webkit-font-smoothing:antialiased}h1{font-size:18px;margin:0 0 5px}.lead{margin:0 0 10px;color:var(--viz-ink-70);font-size:12.5px;line-height:1.45}.steps{display:flex;gap:7px;flex-wrap:wrap;margin-bottom:8px}.steps button{font:inherit;font-size:12px;font-weight:750;padding:7px 11px;border:1px solid var(--viz-ink);border-radius:3px;background:var(--viz-paper);color:var(--viz-ink);cursor:pointer}.steps button[aria-pressed="true"]{background:var(--viz-ink);color:var(--viz-paper)}.stage{border:1px solid var(--viz-hairline);border-radius:4px;background:var(--viz-cream);position:relative;overflow:hidden}.readout{position:absolute;left:10px;top:10px;z-index:3;background:var(--viz-paper);border:1px solid var(--viz-hairline);border-radius:3px;padding:8px 10px;font-weight:800;font-size:13px;font-variant-numeric:tabular-nums}.legend{position:absolute;right:12px;top:11px;z-index:3;display:flex;gap:12px;font-size:11px;font-weight:750;background:var(--viz-paper);border:1px solid var(--viz-hairline);padding:6px 8px;border-radius:3px}.sw{display:inline-block;width:15px;height:3px;vertical-align:middle;margin-right:4px}.sw.q{background:var(--viz-primary)}.sw.k{background:var(--viz-orange)}svg{display:block;width:100%;height:auto;min-height:390px}.grid{stroke:var(--viz-hairline);stroke-width:1}.axis{stroke:var(--viz-muted);stroke-width:2}.axis-label{fill:var(--viz-muted);font:700 12px var(--viz-font)}.vec-q{stroke:var(--viz-primary);stroke-width:9;stroke-linecap:square}.vec-k{stroke:var(--viz-orange);stroke-width:5;stroke-linecap:square;stroke-dasharray:9 5}.tip-q{fill:var(--viz-primary)}.tip-k{fill:var(--viz-orange)}.vlabel{font:800 13px var(--viz-font)}.qlabel{fill:var(--viz-primary-deep)}.klabel{fill:var(--viz-orange)}.arc{fill:none;stroke:var(--viz-accent);stroke-width:3}.arc-label{fill:var(--viz-accent);font:800 13px var(--viz-font)}.origin{fill:var(--viz-ink)}.story{fill:var(--viz-ink);font:800 14px var(--viz-font);text-anchor:middle}.substory{fill:var(--viz-muted);font:650 11.5px var(--viz-font);text-anchor:middle}.note{font-size:12.5px;line-height:1.55;color:var(--viz-ink-70);margin:9px 1px 0}@media(max-width:560px){body{padding:10px}h1{font-size:16px}.lead{font-size:11.5px}.legend{font-size:10px}.steps button{font-size:11px;padding:6px 8px}svg{min-height:330px}}
</style></head><body>
<h1 data-en="Vector similarity in a 3D space">3차원 벡터 공간에서 유사도를 눈으로 봅니다</h1>
<p class="lead" data-en="Attention compares the directions of a query and a key.">어텐션은 query와 key가 3차원에서 어느 방향을 가리키는지 비교합니다. 세 상태의 cosine은 차례로 1.00, 0.00, -1.00입니다.</p>
<div class="steps" role="group" aria-label="벡터 방향 비교 상태">
 <button type="button" data-s="aligned" data-en="Same direction: large positive" aria-pressed="true">같은 방향: 큰 양수</button>
 <button type="button" data-s="orthogonal" data-en="Right angle: near zero" aria-pressed="false">직각: 0에 가까움</button>
 <button type="button" data-s="opposite" data-en="Opposite direction: negative" aria-pressed="false">반대 방향: 음수</button>
</div>
<div class="stage"><div class="readout" id="readout">q̂·k̂ = 1.00</div><div class="legend"><span><i class="sw q"></i>query q</span><span><i class="sw k"></i>key k</span></div>
<svg id="scene" viewBox="0 0 760 430" role="img" aria-label="원점에서 뻗는 query와 key 두 화살표를 x, y, z축이 있는 3차원 격자에서 비교하는 도식">
 <defs><marker id="arrow-q" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path class="tip-q" d="M0,0 L10,5 L0,10 z"/></marker><marker id="arrow-k" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="8" markerHeight="8" orient="auto-start-reverse"><path class="tip-k" d="M0,0 L10,5 L0,10 z"/></marker></defs>
 <g id="grid"></g><g id="axes"></g>
 <path id="q-line" class="vec-q" marker-end="url(#arrow-q)"/><path id="k-line" class="vec-k" marker-end="url(#arrow-k)"/>
 <path id="angle" class="arc"/><text id="angle-label" class="arc-label"></text>
 <circle id="origin" class="origin" r="4"/><text id="q-label" class="vlabel qlabel">q</text><text id="k-label" class="vlabel klabel">k</text>
 <text id="story" class="story" x="380" y="380"></text><text id="substory" class="substory" x="380" y="403"></text>
</svg></div>
<p class="note"><math display="inline"><mrow><mi>cos</mi><mo>(</mo><mi>q</mi><mo>,</mo><mi>k</mi><mo>)</mo><mo>=</mo><mfrac><mrow><mi>q</mi><mo>·</mo><mi>k</mi></mrow><mrow><mo>∥</mo><mi>q</mi><mo>∥</mo><mo>∥</mo><mi>k</mi><mo>∥</mo></mrow></mfrac></mrow></math> — 실제 3차원 좌표를 고정된 원근으로 투영했으므로 WebGL이 꺼진 환경에서도 벡터와 각도가 항상 보입니다.</p>
<script type="application/json" id="viz-math">{"kind":"numeric","fixture":{"q":[2,1,1],"aligned":[2,1,1],"orthogonal":[-1,2,0],"opposite":[-2,-1,-1]},"claims":[{"id":"aligned-cos","shown_as":"same direction cosine","js":"VIZMATH.cosine(q,aligned)","ref":"sum([q[i]*aligned[i] for i in range(3)])/sqrt(sum([v*v for v in q])*sum([v*v for v in aligned]))","value":1,"tol":1e-9,"in_asset":"1.00"},{"id":"orthogonal-cos","shown_as":"right angle cosine","js":"VIZMATH.cosine(q,orthogonal)","ref":"sum([q[i]*orthogonal[i] for i in range(3)])/sqrt(sum([v*v for v in q])*sum([v*v for v in orthogonal]))","value":0,"tol":1e-9,"in_asset":"0.00"},{"id":"opposite-cos","shown_as":"opposite direction cosine","js":"VIZMATH.cosine(q,opposite)","ref":"sum([q[i]*opposite[i] for i in range(3)])/sqrt(sum([v*v for v in q])*sum([v*v for v in opposite]))","value":-1,"tol":1e-9,"in_asset":"-1.00"}]}</script>
<script id="viz-math-js">var VIZMATH=(function(){function dot(a,b){var s=0;for(var i=0;i<a.length;i++)s+=a[i]*b[i];return s;}function norm(a){return Math.sqrt(dot(a,a));}return{dot:dot,norm:norm,cosine:function(a,b){return dot(a,b)/(norm(a)*norm(b));}};})();if(typeof module!=="undefined")module.exports=VIZMATH;</script>
<script>(function(){
var NS='http://www.w3.org/2000/svg',ORIGIN={x:380,y:225},SCALE=68,q=[2,1,1];
var states={aligned:{k:[2,1,1],theta:0,story:'같은 방향 → 같은 특징을 강하게 가리킵니다',sub:'두 화살표가 겹치며 cosine이 1이 됩니다.'},orthogonal:{k:[-1,2,0],theta:90,story:'직각 → 서로 독립적인 특징을 가리킵니다',sub:'3차원 내적이 0이어서 관련도 점수가 중립입니다.'},opposite:{k:[-2,-1,-1],theta:180,story:'반대 방향 → 반대되는 특징을 가리킵니다',sub:'방향이 정반대라 cosine이 -1이 됩니다.'}};
function project(v){var u=(v[0]-v[1])*.866,up=v[2]+(v[0]+v[1])*.5;return{x:ORIGIN.x+SCALE*u,y:ORIGIN.y-SCALE*up};}
function unit(v){var n=VIZMATH.norm(v);return v.map(function(x){return x/n;});}function mix(a,b,t){return a.map(function(x,i){return x*Math.cos(t)+b[i]*Math.sin(t);});}
function line(parent,a,b,cls){var e=document.createElementNS(NS,'line');e.setAttribute('x1',a.x);e.setAttribute('y1',a.y);e.setAttribute('x2',b.x);e.setAttribute('y2',b.y);e.setAttribute('class',cls);parent.appendChild(e);}
var grid=document.getElementById('grid');for(var n=-2;n<=2;n++){line(grid,project([-2,n,0]),project([2,n,0]),'grid');line(grid,project([n,-2,0]),project([n,2,0]),'grid');}
var axes=document.getElementById('axes'),axisData=[[[0,0,0],[2.45,0,0],'x'],[[0,0,0],[0,2.45,0],'y'],[[0,0,0],[0,0,2.2],'z']];axisData.forEach(function(a){var p0=project(a[0]),p1=project(a[1]);line(axes,p0,p1,'axis');var t=document.createElementNS(NS,'text');t.setAttribute('x',p1.x+7);t.setAttribute('y',p1.y-5);t.setAttribute('class','axis-label');t.textContent=a[2];axes.appendChild(t);});var o=document.getElementById('origin');o.setAttribute('cx',ORIGIN.x);o.setAttribute('cy',ORIGIN.y);
function render(id){var st=states[id],qu=unit(q),arcBasis=unit([-1,2,0]),qp=project(q),kp=project(st.k),ql=document.getElementById('q-line'),kl=document.getElementById('k-line');ql.setAttribute('d','M '+ORIGIN.x+' '+ORIGIN.y+' L '+qp.x+' '+qp.y);kl.setAttribute('d','M '+ORIGIN.x+' '+ORIGIN.y+' L '+kp.x+' '+kp.y);var qtxt=document.getElementById('q-label'),ktxt=document.getElementById('k-label');qtxt.setAttribute('x',qp.x+10);qtxt.setAttribute('y',qp.y-8);ktxt.setAttribute('x',kp.x+10);ktxt.setAttribute('y',kp.y+18);var arc=document.getElementById('angle'),al=document.getElementById('angle-label');if(st.theta===0){arc.setAttribute('visibility','hidden');al.setAttribute('visibility','hidden');}else{var pts=[],steps=24,ang=st.theta*Math.PI/180;for(var i=0;i<=steps;i++){var v=mix(qu,arcBasis,ang*i/steps).map(function(x){return x*.62;});var p=project(v);pts.push((i?'L ':'M ')+p.x+' '+p.y);}arc.setAttribute('d',pts.join(' '));arc.setAttribute('visibility','visible');al.textContent='θ = '+st.theta+'°';al.setAttribute('x',ORIGIN.x+46);al.setAttribute('y',ORIGIN.y-46);al.setAttribute('visibility','visible');}var c=VIZMATH.cosine(q,st.k);document.getElementById('readout').textContent='q̂·k̂ = '+c.toFixed(2);document.getElementById('story').textContent=st.story;document.getElementById('substory').textContent=st.sub;document.querySelectorAll('.steps button').forEach(function(b){b.setAttribute('aria-pressed',b.dataset.s===id?'true':'false');});}
document.querySelectorAll('.steps button').forEach(function(b){b.onclick=function(){render(b.dataset.s);};});render('aligned');
})();</script></body></html>'''

OUT.write_text(HTML, encoding="utf-8")
print("wrote", OUT, f"({OUT.stat().st_size / 1024:.1f} KB)")
