"""Deterministic SVG 3D rank projection with finite camera controls.

The build emits one self-contained SVG scene. At runtime requestAnimationFrame
only reprojects the same SVG nodes; no raster frame or external renderer is
swapped in when motion starts.
"""
from __future__ import annotations

import json
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "rank-collapse-states.html"

INK = "#37352f"
MUTED = "#787774"
HAIRLINE = "#E9E9E7"
FAINT = "#D3D1CB"
PAPER = "#ffffff"
CREAM = "#F7F6F3"
PRIMARY = "#2a6fdb"
PRIMARY_DEEP = "#1c4fa0"
PRIMARY_SOFT = "#e3ecfb"
ORANGE = "#e07b16"
ORANGE_SOFT = "#f8e8d4"
ACCENT = "#EB5757"

A = (1.0, 1.0, 3.0)
B = (1.0, 1.0, 1.5)
START_AZIMUTH = -0.8552113334772214  # -49 degrees, deterministic still view.
ROTATION_MS = 20_000

math_decl = {
    "kind": "numeric",
    "fixture": {"A": list(A), "B": list(B)},
    "claims": [
        {
            "id": "same_xy", "shown_as": "A와 B의 공통 x,y",
            "js": "VIZMATH.sameXY(A,B)", "ref": "int(A[0]==B[0] and A[1]==B[1])",
            "value": 1, "in_asset": "x=1, y=1",
        },
        {
            "id": "depth_gap", "shown_as": "서로 다른 깊이",
            "js": "VIZMATH.depthGap(A,B)", "ref": "sqrt((A[2]-B[2])**2)",
            "value": 1.5, "in_asset": "Δz=1.5",
        },
        {
            "id": "projected_gap", "shown_as": "두 그림자 사이 거리",
            "js": "VIZMATH.projectedGap(A,B)",
            "ref": "sqrt((A[0]-B[0])**2+(A[1]-B[1])**2)",
            "value": 0, "in_asset": "투영 거리=0",
        },
    ],
}
math_js = """var VIZMATH=(function(){
function sameXY(a,b){return (a[0]===b[0]&&a[1]===b[1])?1:0}
function depthGap(a,b){return Math.abs(a[2]-b[2])}
function projectedGap(a,b){return Math.hypot(a[0]-b[0],a[1]-b[1])}
return{sameXY:sameXY,depthGap:depthGap,projectedGap:projectedGap}
})();if(typeof module!=="undefined")module.exports=VIZMATH;"""

alts = {
    "object": "3D 좌표축에서 같은 x,y와 다른 z를 가진 A와 B",
    "shadow": "A와 B에서 xy 평면의 같은 격자점으로 내려가는 투영선",
    "collapse": "A와 B가 같은 출력 S로 겹친 3D 투영 결과",
}

doc = f"""<!doctype html>
<html lang="ko"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>rank: 방향 하나가 사라질 때 생기는 일</title>
<!-- Purpose: same xy / different z points collapse under xy projection | Seed: n/a -->
<style>
:root{{--viz-ink:{INK};--viz-muted:{MUTED};--viz-hairline:{HAIRLINE};--viz-faint:{FAINT};
--viz-paper:{PAPER};--viz-cream:{CREAM};--viz-primary:{PRIMARY};--viz-primary-deep:{PRIMARY_DEEP};
--viz-primary-soft:{PRIMARY_SOFT};--viz-orange:{ORANGE};--viz-orange-soft:{ORANGE_SOFT};
--viz-accent:{ACCENT};--viz-font:Inter,Pretendard,system-ui,sans-serif}}
*{{box-sizing:border-box}}body{{margin:0;padding:14px;background:var(--viz-paper);color:var(--viz-ink);
font-family:var(--viz-font);overflow-x:hidden}}.topbar{{position:relative;padding-right:88px;min-height:42px}}
h1{{font-size:20px;line-height:1.3;margin:0 0 9px;min-width:0;overflow-wrap:anywhere}}
.motion-controls{{display:flex;gap:5px;position:absolute;top:0;right:0}}.motion-controls button{{width:38px;
height:34px;padding:0;font-size:17px;line-height:1}}.steps{{display:flex;gap:6px;
flex-wrap:wrap;margin-bottom:8px}}button{{border:1px solid var(--viz-faint);border-radius:3px;
background:var(--viz-paper);color:var(--viz-ink);padding:7px 10px;font-weight:750;
font-family:var(--viz-font);cursor:pointer;white-space:nowrap}}
button[aria-pressed=true]{{border-color:var(--viz-primary);background:var(--viz-primary-soft);
color:var(--viz-primary-deep)}}.stage{{border:1px solid var(--viz-hairline);border-radius:4px;
background:var(--viz-paper);overflow:hidden}}svg{{display:block;width:100%;height:auto}}
.floor{{fill:var(--viz-cream);fill-opacity:.72;stroke:var(--viz-faint);stroke-width:1}}
.grid{{fill:none;stroke:var(--viz-faint);stroke-width:1}}.axis{{stroke:var(--viz-ink);stroke-width:1.8}}
.relation{{stroke:var(--viz-muted);stroke-width:2.2;stroke-dasharray:6 5}}
.projection-a{{stroke:var(--viz-primary);stroke-width:3;stroke-dasharray:7 5}}
.projection-b{{stroke:var(--viz-ink);stroke-width:3;stroke-dasharray:3 5}}
.point-a{{fill:var(--viz-primary);stroke:var(--viz-paper);stroke-width:2}}
.point-b{{fill:var(--viz-ink);stroke:var(--viz-paper);stroke-width:2}}
.shadow-a{{fill:var(--viz-paper);fill-opacity:.15;stroke:var(--viz-primary);stroke-width:3}}
.shadow-b{{fill:var(--viz-paper);fill-opacity:.15;stroke:var(--viz-ink);stroke-width:3}}
.output{{fill:var(--viz-orange);stroke:var(--viz-paper);stroke-width:2}}
.label{{font-size:18px;font-weight:800;paint-order:stroke;stroke:var(--viz-paper);stroke-width:3px;
stroke-linejoin:round}}.axis-label{{font-size:16px;fill:var(--viz-muted);font-weight:700;
paint-order:stroke;stroke:var(--viz-paper);stroke-width:3px}}.hidden{{visibility:hidden}}
.readout{{display:grid;
grid-template-columns:repeat(3,minmax(0,1fr));gap:5px;margin:7px 0}}.readout span{{border:1px solid
var(--viz-hairline);background:var(--viz-cream);padding:6px;text-align:center;font-size:15px;
font-variant-numeric:tabular-nums}}.story{{margin:7px 1px 0;color:var(--viz-muted);
font-size:15px;line-height:1.45;min-height:41px}}.sr-only{{position:absolute;width:1px;height:1px;
padding:0;margin:-1px;overflow:hidden;clip:rect(0,0,0,0);white-space:nowrap;border:0}}
@media(max-width:420px){{body{{padding:9px}}h1{{font-size:18px}}button{{padding:6px 8px}}
.readout{{grid-template-columns:1fr}}
.readout span{{font-size:14px;padding:4px}}.story{{font-size:14px}}}}
@media(prefers-reduced-motion:reduce){{*{{scroll-behavior:auto!important;transition:none!important}}}}
</style></head>
<body><div class="topbar"><h1>rank: 같은 (x,y), 다른 z가 한 그림자로 겹치기</h1>
<div class="motion-controls" role="group" aria-label="3D 회전 제어">
<button type="button" id="play-toggle" aria-pressed="false" aria-label="3D 회전 재생" title="3D 회전 재생">▶</button>
<button type="button" id="reset-view" aria-pressed="false" aria-label="원래 보기로 돌아가기" title="원래 보기로 돌아가기">↻</button>
</div></div>
<div class="steps" role="group" aria-label="투영 단계">
<button type="button" data-s="object" aria-pressed="true" data-en="3D object">3D 물체</button>
<button type="button" data-s="shadow" aria-pressed="false" data-en="Shadow">그림자</button>
<button type="button" data-s="collapse" aria-pressed="false" data-en="Collapse">겹침</button></div>
<div class="stage"><svg id="scene" viewBox="0 0 560 340" role="img" aria-label="{alts['object']}">
<polygon id="floor" class="floor" points=""></polygon>
<g id="grid"></g>
<g id="axes">
<line id="axis-x" class="axis"></line><line id="axis-y" class="axis"></line><line id="axis-z" class="axis"></line>
<text id="label-origin" class="axis-label" data-en="origin">원점 O</text>
<text id="label-x" class="axis-label">x</text><text id="label-y" class="axis-label">y</text>
<text id="label-z" class="axis-label" data-en="depth z">깊이 z</text></g>
<line id="relation" class="relation"></line>
<line id="projection-a" class="projection-a hidden"></line>
<line id="projection-b" class="projection-b hidden"></line>
<path id="shadow-a" class="shadow-a hidden"></path><path id="shadow-b" class="shadow-b hidden"></path>
<circle id="point-a" class="point-a" r="9"></circle><circle id="point-b" class="point-b" r="9"></circle>
<text id="label-a" class="label" fill="var(--viz-primary)" data-en="A">A</text>
<text id="label-b" class="label" fill="var(--viz-ink)" data-en="B">B</text>
<circle id="output" class="output hidden" r="11"></circle>
<text id="label-output" class="label hidden" fill="var(--viz-orange)" data-en="S=(1,1)">S=(1,1)</text>
</svg></div>
<div class="readout"><span>x=1, y=1 같음</span><span>Δz=1.5 다름</span>
<span>xy 투영 거리=0</span></div>
<p class="story" id="story"></p>
<p class="sr-only" id="motion-status" role="status" aria-live="polite"></p>
<script>
var STORIES={{
 object:"A=(1,1,3)와 B=(1,1,1.5)는 x,y가 같고 깊이 z만 다릅니다.",
 shadow:"점선을 따라 z를 버리면 두 테두리의 중심이 바닥의 같은 격자점에 놓입니다.",
 collapse:"하나의 출력 S=(1,1)만으로는 원래 입력이 A인지 B인지 구별할 수 없습니다."
}};
var ALTS={json.dumps(alts, ensure_ascii=False, separators=(',', ':'))};
var TAU=Math.PI*2, START_AZIMUTH={START_AZIMUTH}, ROTATION_MS={ROTATION_MS};
var A=[1,1,3], B=[1,1,1.5], P=[1,1,0.03], ORIGIN=[0,0,0];
var currentState="object", currentAngle=START_AZIMUTH, elapsedRotation=0;
var animationId=null, previousTimestamp=null;
var scene=document.getElementById("scene"), playToggle=document.getElementById("play-toggle");
var resetView=document.getElementById("reset-view"), motionStatus=document.getElementById("motion-status");
var floor=document.getElementById("floor"), grid=document.getElementById("grid");
var ns="http://www.w3.org/2000/svg", gridLines=[];
for(var gi=0;gi<=4;gi++){{
 var t=gi/2, gx=document.createElementNS(ns,"line"), gy=document.createElementNS(ns,"line");
 gx.setAttribute("class","grid");gy.setAttribute("class","grid");grid.appendChild(gx);grid.appendChild(gy);
 gridLines.push({{el:gx,a:[0,t,0.02],b:[2,t,0.02]}},{{el:gy,a:[t,0,0.02],b:[t,2,0.02]}});
}}
function el(id){{return document.getElementById(id)}}
function setLine(node,a,b){{node.setAttribute("x1",a[0]);node.setAttribute("y1",a[1]);node.setAttribute("x2",b[0]);node.setAttribute("y2",b[1])}}
function setPoint(node,p){{node.setAttribute("cx",p[0]);node.setAttribute("cy",p[1])}}
function setText(node,p,dx,dy){{node.setAttribute("x",p[0]+dx);node.setAttribute("y",p[1]+dy)}}
function setVisible(node,visible){{node.classList.toggle("hidden",!visible)}}
function cross(a,b){{return[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]]}}
function dot(a,b){{return a[0]*b[0]+a[1]*b[1]+a[2]*b[2]}}
function unit(v){{var n=Math.hypot(v[0],v[1],v[2]);return[v[0]/n,v[1]/n,v[2]/n]}}
function sub(a,b){{return[a[0]-b[0],a[1]-b[1],a[2]-b[2]]}}
function projector(angle){{
 var target=[1,1,1.35], eye=[1+5.2*Math.cos(angle),1+5.2*Math.sin(angle),3.65];
 var forward=unit(sub(target,eye)), right=unit(cross(forward,[0,0,1])), up=cross(right,forward);
 return function(p){{var v=sub(p,eye),depth=dot(v,forward),scale=420/depth;
   return[280+dot(v,right)*scale,174-dot(v,up)*scale];}};
}}
function ringPath(project,radius){{var d="";for(var i=0;i<=24;i++){{var q=TAU*i/24;
 var p=project([P[0]+radius*Math.cos(q),P[1]+radius*Math.sin(q),P[2]]);
 d+=(i?"L":"M")+p[0].toFixed(2)+","+p[1].toFixed(2);}}return d+"Z"}}
function renderScene(){{
 var project=projector(currentAngle), o=project(ORIGIN), x=project([2,0,0]), y=project([0,2,0]), z=project([0,0,3.3]);
 var a=project(A), b=project(B), p=project(P);
 floor.setAttribute("points",[[0,0,0],[2,0,0],[2,2,0],[0,2,0]].map(function(v){{return project(v).join(",")}}).join(" "));
 gridLines.forEach(function(g){{setLine(g.el,project(g.a),project(g.b))}});
 setLine(el("axis-x"),o,x);setLine(el("axis-y"),o,y);setLine(el("axis-z"),o,z);
 setText(el("label-origin"),o,-31,18);setText(el("label-x"),x,8,5);setText(el("label-y"),y,8,5);setText(el("label-z"),z,8,-5);
 setLine(el("relation"),a,b);setLine(el("projection-a"),a,p);setLine(el("projection-b"),b,p);
 setPoint(el("point-a"),a);setPoint(el("point-b"),b);setText(el("label-a"),a,-18,-10);setText(el("label-b"),b,11,5);
 el("shadow-a").setAttribute("d",ringPath(project,.17));el("shadow-b").setAttribute("d",ringPath(project,.10));
 setPoint(el("output"),p);setText(el("label-output"),p,12,21);
 var projected=currentState!=="object", collapsed=currentState==="collapse";
 setVisible(el("projection-a"),projected);setVisible(el("projection-b"),projected);
 setVisible(el("shadow-a"),currentState==="shadow");setVisible(el("shadow-b"),currentState==="shadow");
 setVisible(el("output"),collapsed);setVisible(el("label-output"),collapsed);
 var faded=collapsed?"0.42":"1";el("point-a").style.opacity=faded;el("point-b").style.opacity=faded;
 el("label-a").style.opacity=faded;el("label-b").style.opacity=faded;el("relation").style.opacity=collapsed?"0.35":"1";
}}
function setRunning(running){{
 playToggle.setAttribute("aria-pressed",running?"true":"false");playToggle.textContent=running?"Ⅱ":"▶";
 playToggle.setAttribute("aria-label",running?"3D 회전 일시정지":"3D 회전 재생");
 playToggle.setAttribute("title",running?"3D 회전 일시정지":"3D 회전 재생");
}}
function pauseRotation(announce){{
 if(animationId!==null)cancelAnimationFrame(animationId);animationId=null;previousTimestamp=null;setRunning(false);
 if(announce)motionStatus.textContent="현재 각도에서 3D 회전을 일시정지했습니다.";
}}
function resetRotation(announce){{
 pauseRotation(false);elapsedRotation=0;currentAngle=START_AZIMUTH;renderScene();
 if(announce)motionStatus.textContent="원래 보기로 돌아가 정지했습니다.";
}}
function rotationStep(timestamp){{
 if(previousTimestamp===null)previousTimestamp=timestamp;
 else elapsedRotation+=timestamp-previousTimestamp;
 previousTimestamp=timestamp;
 var progress=Math.min(elapsedRotation/ROTATION_MS,1);currentAngle=START_AZIMUTH+TAU*progress;renderScene();
 if(progress>=1){{animationId=null;previousTimestamp=null;elapsedRotation=0;currentAngle=START_AZIMUTH;
   renderScene();setRunning(false);motionStatus.textContent="360도 회전이 끝나 원래 보기에서 정지했습니다.";return;}}
 animationId=requestAnimationFrame(rotationStep);
}}
function playRotation(){{
 if(animationId!==null){{pauseRotation(true);return;}}
 setRunning(true);motionStatus.textContent=elapsedRotation>0?"일시정지한 각도에서 3D 회전을 이어갑니다.":"현재 상태를 20초 동안 360도 회전합니다.";
 animationId=requestAnimationFrame(rotationStep);
}}
function showState(id){{
 currentState=id;scene.setAttribute("aria-label",ALTS[id]);resetRotation(false);
 document.getElementById("story").textContent=STORIES[id];
 document.querySelectorAll(".steps button").forEach(function(b){{
   b.setAttribute("aria-pressed",b.dataset.s===id?"true":"false");
 }});
}}
document.querySelectorAll(".steps button").forEach(function(b){{b.onclick=function(){{showState(b.dataset.s)}}}});
playToggle.onclick=playRotation;resetView.onclick=function(){{resetRotation(true)}};
showState("object");
</script>
<script type="application/json" id="viz-math">{json.dumps(math_decl, ensure_ascii=False, separators=(",", ":"))}</script>
<script id="viz-math-js">{math_js}</script>
</body></html>"""

OUT.write_text(doc, encoding="utf-8")
print(f"wrote {OUT}")
