"""여러 단어를 한눈에 비교하는 교육용 3차원 query-key 의미 공간."""

from pathlib import Path


OUT = Path(__file__).resolve().parent.parent / "vector-similarity-3d-states.html"

HTML = r'''<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"/>
<meta name="viewport" content="width=device-width,initial-scale=1"/>
<title>여러 단어를 비교하는 3차원 query-key 의미 공간</title>
<!-- Purpose: one query compares five learned key directions and selects the largest dot product.
     Data: fixed normalized 3D teaching fixture; production Q/K are learned high-dimensional contextual vectors. Seed: n/a. Route A. -->
<style>
:root{--viz-ink:#37352f;--viz-ink-70:rgba(55,53,47,.7);--viz-muted:#787774;--viz-hairline:#E9E9E7;--viz-faint:#D3D1CB;--viz-paper:#fff;--viz-cream:#F7F6F3;--viz-accent:#EB5757;--viz-accent-soft:rgba(235,87,87,.12);--viz-primary:#2a6fdb;--viz-primary-deep:#1c4fa0;--viz-primary-soft:#e3ecfb;--viz-orange:#e07b16;--viz-orange-soft:#f8e8d4;--viz-teal:#2a9d8f;--viz-font:'Inter','Pretendard',-apple-system,system-ui,sans-serif}
*{box-sizing:border-box}body{margin:0;padding:14px;background:var(--viz-paper);color:var(--viz-ink);font-family:var(--viz-font);-webkit-font-smoothing:antialiased}h1{font-size:18px;margin:0 0 5px}.lead{margin:0 0 10px;color:var(--viz-ink-70);font-size:12.5px;line-height:1.5}code{font:750 .95em ui-monospace,SFMono-Regular,Menlo,monospace;background:var(--viz-cream);border:1px solid var(--viz-hairline);border-radius:3px;padding:1px 3px}.steps{display:flex;gap:7px;flex-wrap:wrap;margin-bottom:8px}.steps button{font:inherit;font-size:12px;font-weight:750;padding:7px 11px;border:1px solid var(--viz-ink);border-radius:3px;background:var(--viz-paper);color:var(--viz-ink);cursor:pointer}.steps button[aria-pressed="true"]{background:var(--viz-ink);color:var(--viz-paper)}.stage{border:1px solid var(--viz-hairline);border-radius:4px;background:var(--viz-cream);padding:10px}.scene-grid{display:grid;grid-template-columns:minmax(0,640px) minmax(190px,1fr);gap:10px;max-width:900px;margin:0 auto}.plot{position:relative;min-width:0;background:var(--viz-paper);border:1px solid var(--viz-hairline);border-radius:3px;overflow:hidden}.plot-label{position:absolute;left:9px;top:8px;z-index:2;padding:5px 7px;border:1px solid var(--viz-hairline);border-radius:3px;background:var(--viz-paper);font-size:11px;font-weight:800;color:var(--viz-primary-deep)}svg{display:block;width:100%;height:auto}.grid{stroke:var(--viz-hairline);stroke-width:1}.axis{stroke:var(--viz-muted);stroke-width:1.5}.key-ray{stroke:var(--viz-orange);stroke-width:2;stroke-dasharray:5 5;opacity:.28}.key-ray.compare{stroke-width:3;opacity:.65}.key-ray.winner{stroke:var(--viz-accent);stroke-width:5;stroke-dasharray:none;opacity:1}.query-ray{stroke:var(--viz-primary);stroke-width:6}.query-point{fill:var(--viz-primary);stroke:var(--viz-paper);stroke-width:2}.key-point{fill:var(--viz-orange);stroke:var(--viz-paper);stroke-width:2}.key-point.winner{fill:var(--viz-accent);stroke-width:3}.winner-halo{fill:var(--viz-accent-soft);stroke:var(--viz-accent);stroke-width:1.5}.word-label{fill:var(--viz-ink);font:800 15px var(--viz-font);paint-order:stroke;stroke:var(--viz-paper);stroke-width:4px;stroke-linejoin:round}.query-label{fill:var(--viz-primary-deep)}.winner-label{fill:var(--viz-accent)}.relation{fill:none;stroke:var(--viz-accent);stroke-width:2.5;stroke-dasharray:4 4}.relation-label{fill:var(--viz-accent);font:850 13px var(--viz-font);paint-order:stroke;stroke:var(--viz-paper);stroke-width:4px}.score-panel{align-self:start;background:var(--viz-paper);border:1px solid var(--viz-hairline);border-radius:3px;padding:10px;min-width:0}.score-head{display:flex;align-items:flex-start;justify-content:space-between;gap:8px;margin-bottom:7px}.score-title{font-size:12px;font-weight:850}.score-query{font-size:11px;color:var(--viz-primary-deep);font-weight:800;background:var(--viz-primary-soft);border-radius:3px;padding:3px 5px;white-space:nowrap}.score-row{display:grid;grid-template-columns:32px minmax(44px,1fr) 76px;align-items:center;gap:4px;min-height:32px;border-top:1px solid var(--viz-hairline);font-size:12px;font-variant-numeric:tabular-nums}.rank{color:var(--viz-muted);font-weight:800}.candidate{font-weight:800}.dot{justify-self:end;color:var(--viz-muted);font-weight:750;white-space:nowrap}.score-row.winner{margin:0 -5px;padding:0 5px;background:var(--viz-accent-soft);border-color:var(--viz-accent)}.score-row.winner .rank,.score-row.winner .candidate,.score-row.winner .dot{color:var(--viz-accent);font-weight:900}.decision{min-height:52px;margin-top:8px;padding:7px 8px;border-left:3px solid var(--viz-accent);background:var(--viz-accent-soft);font-size:11.5px;line-height:1.45;font-weight:750}.note{font-size:12.5px;line-height:1.55;color:var(--viz-ink-70);margin:9px 1px 0}.note strong{color:var(--viz-ink)}
@media(max-width:650px){body{padding:10px}h1{font-size:16px}.lead{font-size:11.5px}.steps button{font-size:11px;padding:6px 8px}.stage{padding:7px}.scene-grid{grid-template-columns:1fr;gap:7px}.plot-label{font-size:10px}.score-panel{padding:8px}.score-row{min-height:29px}.note{font-size:11.5px}}
</style></head><body>
<h1 data-en="Attention searches a 3D semantic space">어텐션은 의미 공간에서 가까운 관계를 찾습니다</h1>
<p class="lead" data-en="The query for 'it' compares its dot product with every key candidate."><code>it</code>의 query가 다섯 단어의 key와 각각 내적합니다. 방향이 가까운 key일수록 <strong>q·k 점수</strong>가 커집니다.</p>
<div class="steps" role="group" aria-label="query-key 비교 과정">
 <button type="button" data-s="space" data-en="1 Semantic space" aria-pressed="true">① 의미 공간</button>
 <button type="button" data-s="compare" data-en="2 Dot every key" aria-pressed="false">② 모든 key와 내적</button>
 <button type="button" data-s="select" data-en="3 Select nearest relation" aria-pressed="false">③ 가까운 관계 선택</button>
</div>
<div class="stage"><div class="scene-grid">
 <div class="plot"><div class="plot-label" data-en="3D teaching projection">교육용 3차원 투영</div>
  <svg id="scene" viewBox="0 0 520 360" role="img" aria-label="it query와 cat, ate, fish, then, slept key가 놓인 3차원 의미 공간">
   <defs><marker id="arrow-q" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path fill="var(--viz-primary)" d="M0,0 L10,5 L0,10 z"/></marker></defs>
   <g id="grid"></g><g id="axes"></g><g id="rays"></g><g id="relation-layer"></g><g id="points"></g><g id="labels"></g>
  </svg>
 </div>
 <div class="score-panel" aria-live="polite">
  <div class="score-head"><span class="score-title" data-en="Compare every candidate">후보별 내적 비교</span><span class="score-query">query = it</span></div>
  <div id="score-list"></div>
  <div class="decision" id="decision">단어가 놓인 방향을 먼저 살펴보세요.</div>
 </div>
</div></div>
<p class="note"><strong>교육용 축소</strong> — 화면은 방향 비교를 보기 위해 Q/K를 3차원 단위 벡터로 줄였습니다. 실제 모델의 Q/K는 <strong>문맥에 맞게 학습된 고차원 표현</strong>이며, attention은 같은 내적 계산을 모든 key에 적용합니다.</p>
<script type="application/json" id="viz-math">{"kind":"numeric","fixture":{"q":[4,3,2],"cat":[5,3,2],"ate":[-1,4,3],"fish":[1,5,2],"then":[-4,3,1],"slept":[3,3,4]},"claims":[{"id":"dot-cat","shown_as":"q(it) dot k(cat)","js":"VIZMATH.unitDot(q,cat)","ref":"sum([q[i]*cat[i] for i in range(3)])/sqrt(sum([v*v for v in q])*sum([v*v for v in cat]))","tol":1e-9,"in_asset":false},{"id":"dot-ate","shown_as":"q(it) dot k(ate)","js":"VIZMATH.unitDot(q,ate)","ref":"sum([q[i]*ate[i] for i in range(3)])/sqrt(sum([v*v for v in q])*sum([v*v for v in ate]))","tol":1e-9,"in_asset":false},{"id":"dot-fish","shown_as":"q(it) dot k(fish)","js":"VIZMATH.unitDot(q,fish)","ref":"sum([q[i]*fish[i] for i in range(3)])/sqrt(sum([v*v for v in q])*sum([v*v for v in fish]))","tol":1e-9,"in_asset":false},{"id":"dot-then","shown_as":"q(it) dot k(then)","js":"VIZMATH.unitDot(q,then)","ref":"sum([q[i]*then[i] for i in range(3)])/sqrt(sum([v*v for v in q])*sum([v*v for v in then]))","tol":1e-9,"in_asset":false},{"id":"dot-slept","shown_as":"q(it) dot k(slept)","js":"VIZMATH.unitDot(q,slept)","ref":"sum([q[i]*slept[i] for i in range(3)])/sqrt(sum([v*v for v in q])*sum([v*v for v in slept]))","tol":1e-9,"in_asset":false}]}</script>
<script id="viz-math-js">var VIZMATH=(function(){function dot(a,b){var s=0;for(var i=0;i<a.length;i++)s+=a[i]*b[i];return s;}function norm(a){return Math.sqrt(dot(a,a));}function unit(a){var n=norm(a);return a.map(function(v){return v/n;});}return{dot:dot,norm:norm,unit:unit,unitDot:function(a,b){return dot(a,b)/(norm(a)*norm(b));}};})();if(typeof module!=="undefined")module.exports=VIZMATH;</script>
<script>(function(){
var NS='http://www.w3.org/2000/svg',ORIGIN={x:260,y:265},SCALE=115;
var rawQ=[4,3,2],rawKeys={cat:[5,3,2],ate:[-1,4,3],fish:[1,5,2],then:[-4,3,1],slept:[3,3,4]};
var keys=['cat','ate','fish','then','slept'],q=VIZMATH.unit(rawQ),offsets={cat:[14,-7],ate:[-32,19],fish:[9,-15],then:[-14,20],slept:[-6,-17]};
var scores={};keys.forEach(function(k){scores[k]=VIZMATH.unitDot(rawQ,rawKeys[k]);});
var ranked=keys.slice().sort(function(a,b){return scores[b]-scores[a];});
function project(v){var u=(v[0]-v[1])*.866,up=v[2]+(v[0]+v[1])*.5;return{x:ORIGIN.x+SCALE*u,y:ORIGIN.y-SCALE*up};}
function svgEl(tag,attrs,text,en){var e=document.createElementNS(NS,tag);Object.keys(attrs||{}).forEach(function(k){e.setAttribute(k,attrs[k]);});if(text!==undefined)e.textContent=text;if(en)e.setAttribute('data-en',en);return e;}
function line(parent,a,b,cls){parent.appendChild(svgEl('line',{x1:a.x,y1:a.y,x2:b.x,y2:b.y,'class':cls}));}
var grid=document.getElementById('grid');for(var n=-1;n<=1;n+=.5){line(grid,project([-1.25,n,-.34]),project([1.25,n,-.34]),'grid');line(grid,project([n,-1.25,-.34]),project([n,1.25,-.34]),'grid');}
var axes=document.getElementById('axes'),axisData=[[[-1.35,0,0],[1.35,0,0]],[[0,-1.35,0],[0,1.35,0]],[[0,0,-.45],[0,0,1.35]]];
axisData.forEach(function(a){line(axes,project(a[0]),project(a[1]),'axis');});
var rays=document.getElementById('rays'),points=document.getElementById('points'),labels=document.getElementById('labels');
var qp=project(q),qLine=svgEl('line',{id:'query-ray',x1:ORIGIN.x,y1:ORIGIN.y,x2:qp.x,y2:qp.y,'class':'query-ray','marker-end':'url(#arrow-q)'});rays.appendChild(qLine);
points.appendChild(svgEl('rect',{x:qp.x-5,y:qp.y-5,width:10,height:10,transform:'rotate(45 '+qp.x+' '+qp.y+')','class':'query-point'}));
labels.appendChild(svgEl('text',{x:qp.x-47,y:qp.y-12,'class':'word-label query-label'},'q(it)','query it'));
var keyEls={};keys.forEach(function(k){var ku=VIZMATH.unit(rawKeys[k]),p=project(ku),ray=svgEl('line',{x1:ORIGIN.x,y1:ORIGIN.y,x2:p.x,y2:p.y,'class':'key-ray'}),point=svgEl('circle',{cx:p.x,cy:p.y,r:6,'class':'key-point'}),label=svgEl('text',{x:p.x+offsets[k][0],y:p.y+offsets[k][1],'class':'word-label'},k,k);rays.appendChild(ray);points.appendChild(point);labels.appendChild(label);keyEls[k]={p:p,ray:ray,point:point,label:label};});
var relationLayer=document.getElementById('relation-layer'),relation=svgEl('path',{'class':'relation',visibility:'hidden'}),relationLabel=svgEl('text',{'class':'relation-label',visibility:'hidden'},'가장 큰 q·k','largest q dot k');relationLayer.appendChild(relation);relationLayer.appendChild(relationLabel);
var list=document.getElementById('score-list');keys.forEach(function(k){var row=document.createElement('div');row.className='score-row';row.dataset.k=k;row.innerHTML='<span class="rank">—</span><span class="candidate">'+k+'</span><span class="dot">q·k = —</span>';list.appendChild(row);});
function render(id){
 var showScores=id!=='space',showWinner=id==='select';
 keys.forEach(function(k){var e=keyEls[k];e.ray.setAttribute('class','key-ray'+(showScores?' compare':'')+(showWinner&&k==='cat'?' winner':''));e.point.setAttribute('class','key-point'+(showWinner&&k==='cat'?' winner':''));e.label.setAttribute('class','word-label'+(showWinner&&k==='cat'?' winner-label':''));});
 document.querySelectorAll('.score-row').forEach(function(row){var k=row.dataset.k,rank=ranked.indexOf(k)+1;row.className='score-row'+(showWinner&&k==='cat'?' winner':'');row.querySelector('.rank').textContent=showWinner?rank+'위':'—';row.querySelector('.dot').textContent=showScores?'q·k = '+scores[k].toFixed(3):'q·k = —';});
 if(showWinner){var cp=keyEls.cat.p,mx=(qp.x+cp.x)/2,my=(qp.y+cp.y)/2;relation.setAttribute('d','M '+qp.x+' '+qp.y+' Q '+(mx+3)+' '+(my-28)+' '+cp.x+' '+cp.y);relation.setAttribute('visibility','visible');relationLabel.setAttribute('x',mx+14);relationLabel.setAttribute('y',my-32);relationLabel.setAttribute('visibility','visible');document.getElementById('decision').textContent='1위 cat: it이 가리킬 후보 가운데 방향이 가장 가깝습니다.';}else{relation.setAttribute('visibility','hidden');relationLabel.setAttribute('visibility','hidden');document.getElementById('decision').textContent=showScores?'모든 후보를 같은 규칙으로 비교했습니다. 이제 큰 점수부터 순위를 읽습니다.':'단어가 놓인 방향을 먼저 살펴보세요.';}
 document.querySelectorAll('.steps button').forEach(function(b){b.setAttribute('aria-pressed',b.dataset.s===id?'true':'false');});
 document.getElementById('scene').setAttribute('aria-label',id==='space'?'it query와 다섯 key 단어가 놓인 교육용 3차원 의미 공간':id==='compare'?'it query가 cat, ate, fish, then, slept key와 각각 내적하는 장면':'내적 점수 1위 cat 관계가 강조된 3차원 의미 공간');
}
document.querySelectorAll('.steps button').forEach(function(b){b.onclick=function(){render(b.dataset.s);};});render('space');
})();</script></body></html>'''

OUT.write_text(HTML, encoding="utf-8")
print("wrote", OUT, f"({OUT.stat().st_size / 1024:.1f} KB)")
