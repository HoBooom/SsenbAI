#!/usr/bin/env python3
"""Follow-up visuals for chapter 7 code ↔ geometry alignment.

This source owns only the six assets listed in BUILDERS.  It imports the
chapter's v3.1 helpers without rebuilding any unrelated asset.
"""
from __future__ import annotations

import html
import importlib.util
import json
import math
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
OUT = HERE.parent
spec = importlib.util.spec_from_file_location("chapter7_base", HERE / "build-round1.py")
base = importlib.util.module_from_spec(spec)
assert spec.loader
spec.loader.exec_module(base)


def num(fixture, claims):
    return {"kind": "numeric", "fixture": fixture, "claims": claims}


def claim(cid, shown, js, ref, value, text=False, tol=1e-8):
    return {"id": cid, "shown_as": shown, "js": js, "ref": ref,
            "value": value, "tol": tol, "in_asset": text}


MATH_JS = """var VIZMATH=(function(){function val(x){return x}function ratio(a,b){return a/b}function dot(a,b){return a.reduce(function(s,v,i){return s+v*b[i]},0)}return{val:val,ratio:ratio,dot:dot};})();"""


def svg_text(x, y, text, cls="", anchor="middle", en=""):
    return (f'<text x="{x}" y="{y}" text-anchor="{anchor}" class="{cls}" '
            f'data-en="{html.escape(en)}">{html.escape(str(text))}</text>')


def grid(values, x, y, cell_w, cell_h, accent=False):
    out = []
    for i, row in enumerate(values):
        for j, value in enumerate(row):
            fill = "var(--viz-primary-soft)" if accent else "var(--viz-paper)"
            stroke = "var(--viz-primary)" if accent else "var(--viz-faint)"
            out.append(f'<rect x="{x+j*cell_w}" y="{y+i*cell_h}" width="{cell_w}" height="{cell_h}" rx="2" fill="{fill}" stroke="{stroke}" stroke-width="1.6"/>')
            out.append(svg_text(x+(j+.5)*cell_w, y+(i+.62)*cell_h, value, "matrix-value"))
    return "".join(out)


def write_3d(viz_id, title, h1, purpose, states, note, mathd):
    """Write one SVG scene that is reprojected in place during playback."""
    css = base._tokens_root() + base._CSS + """
.viz-head{display:flex;align-items:center;justify-content:space-between;gap:8px}
.steps{margin:4px 0}.rotation-controls{display:flex;gap:6px;flex:0 0 auto}
.rotation-controls button{width:38px;height:34px;border:1px solid var(--viz-hairline);border-radius:3px;background:var(--viz-paper);color:var(--viz-ink);font-weight:800;font-size:17px;cursor:pointer}
.stage{padding:2px}.scene{display:block;width:100%;max-width:760px;height:auto;margin:auto}
.grid-line{stroke:var(--viz-hairline);stroke-width:1.1;fill:none}.axis{stroke:var(--viz-ink);stroke-width:2.3;fill:none}.basis{stroke:var(--viz-primary);stroke-width:3.2;fill:none}.basis.alt{stroke:var(--viz-orange)}.basis.third{stroke:var(--viz-accent)}
.plane{fill:var(--viz-primary-soft);fill-opacity:.48;stroke:var(--viz-primary);stroke-width:1.7}.curve{stroke:var(--viz-primary);stroke-width:2.7;fill:none}.curve.alt{stroke:var(--viz-orange)}
.guide{stroke:var(--viz-orange);stroke-width:1.7;stroke-dasharray:6 4;fill:none}.point{fill:var(--viz-primary);stroke:var(--viz-primary-deep);stroke-width:1.5}
.scene text{font-family:var(--viz-font);font-size:18px;fill:var(--viz-ink);font-weight:800;paint-order:stroke;stroke:var(--viz-paper);stroke-width:3px;stroke-linejoin:round}.scene .axis-label{font-size:17px}.scene .vector-label{font-size:19px}.story{margin:2px 0 0;text-align:center;color:var(--viz-ink);font-size:13px;min-height:20px}.sr{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0)}
@media(max-width:480px){body{padding:8px}.steps button{font-size:11px;padding:6px 7px}.scene text{font-size:25px}.scene .axis-label{font-size:25px}.scene .vector-label{font-size:26px}.rotation-controls button{width:34px;height:31px}.note,.story{font-size:12px}}
"""
    state_buttons = "".join(
        f'<button type="button" data-s="{s[0]}" data-story="{html.escape(s[3])}" data-alt="{html.escape(s[4])}" aria-pressed="{"true" if i == 0 else "false"}">{html.escape(s[1])}</button>'
        for i, s in enumerate(states)
    )
    state_data = {s[0]: s[5] for s in states}
    js = r"""(function(){
'use strict';var DATA=__DATA__,START=-48*Math.PI/180,ELEV=24*Math.PI/180,TURN=20000;
var NS='http://www.w3.org/2000/svg',scene=document.getElementById('rotation-stage'),layers=document.getElementById('scene-layers'),play=document.getElementById('rotation-play'),reset=document.getElementById('rotation-reset'),story=document.getElementById('scene-story'),buttons=document.querySelectorAll('.steps button[data-s]');
var objects=[],state='',az=START,running=false,elapsed=0,last=null,raf=0;
function node(tag,attrs){var n=document.createElementNS(NS,tag);Object.keys(attrs).forEach(function(k){n.setAttribute(k,attrs[k]);});layers.appendChild(n);return n;}
function project(p,a){var ca=Math.cos(a),sa=Math.sin(a),ce=Math.cos(ELEV),se=Math.sin(ELEV),x=p[0]/3.4,y=p[1]/3.4,z=p[2]/3.4,h=ca*x-sa*y,d=sa*x+ca*y,v=-se*d+ce*z,depth=ce*d+se*z,q=1/(1+.12*depth);return[380+215*h*q,210-165*v*q,depth];}
function pathData(points){return points.map(function(p,i){var q=project(p,az);return(i?'L':'M')+q[0].toFixed(2)+' '+q[1].toFixed(2);}).join(' ');}
function polyData(points){return points.map(function(p){var q=project(p,az);return q[0].toFixed(2)+','+q[1].toFixed(2);}).join(' ');}
function add(o){var n;if(o.kind==='path'||o.kind==='vector'){n=node('path',{'class':o.cls||'curve','vector-effect':'non-scaling-stroke'});if(o.kind==='vector')n.setAttribute('marker-end','url(#arrow)');objects.push({kind:'path',node:n,points:o.points});}
else if(o.kind==='polygon'){n=node('polygon',{'class':o.cls||'plane','vector-effect':'non-scaling-stroke'});objects.push({kind:'polygon',node:n,points:o.points});}
else if(o.kind==='point'){n=node('circle',{'class':o.cls||'point',r:o.r||5,'vector-effect':'non-scaling-stroke'});objects.push({kind:'point',node:n,point:o.point});}
else if(o.kind==='label'){n=node('text',{'class':o.cls||'vector-label','text-anchor':'middle',dx:o.dx||0,dy:o.dy||0});n.textContent=o.text;objects.push({kind:'text',node:n,point:o.point});}}
function render(){objects.forEach(function(o){if(o.kind==='path')o.node.setAttribute('d',pathData(o.points));else if(o.kind==='polygon')o.node.setAttribute('points',polyData(o.points));else{var q=project(o.point,az);o.node.setAttribute(o.kind==='point'?'cx':'x',q[0].toFixed(2));o.node.setAttribute(o.kind==='point'?'cy':'y',q[1].toFixed(2));}});scene.setAttribute('data-azimuth',az.toFixed(8));scene.setAttribute('data-running',running?'true':'false');}
function stop(msg){if(raf)cancelAnimationFrame(raf);raf=0;last=null;running=false;play.textContent='▶';play.setAttribute('aria-label','3D 회전 재생');if(msg)document.getElementById('rotation-status').textContent=msg;render();}
function original(msg){stop(msg||'원래 보기');elapsed=0;az=START;render();}
function build(id){state=id;objects=[];layers.replaceChildren();DATA[id].forEach(add);var b=[].find.call(buttons,function(x){return x.dataset.s===id});scene.setAttribute('aria-label',b.dataset.alt);story.textContent=b.dataset.story;original('선택한 상태의 원래 보기입니다.');}
function frame(t){if(!running)return;if(last===null)last=t;else elapsed+=t-last;last=t;var p=Math.min(elapsed/TURN,1);az=START+2*Math.PI*p;render();if(p<1)raf=requestAnimationFrame(frame);else original('한 바퀴가 끝나 원래 보기에서 정지했습니다.');}
play.onclick=function(){if(running){stop('현재 각도에서 일시정지했습니다.');return;}running=true;play.textContent='Ⅱ';play.setAttribute('aria-label','3D 회전 일시정지');document.getElementById('rotation-status').textContent='현재 각도에서 회전을 이어갑니다.';raf=requestAnimationFrame(frame);};
reset.onclick=function(){original('원래 보기로 돌아왔습니다.');};buttons.forEach(function(b){b.onclick=function(){buttons.forEach(function(x){x.setAttribute('aria-pressed',x===b?'true':'false');});build(b.dataset.s);};});
build(buttons[0].dataset.s);window.__VIZ_ROTATION_TEST__={scene:scene,getState:function(){return{state:state,azimuth:az,running:running,nodeCount:objects.length};}};
})();""".replace("__DATA__", json.dumps(state_data, ensure_ascii=False, separators=(",", ":")))
    doc = f'''<!doctype html><html lang="ko"><head><meta charset="utf-8"/><meta name="viewport" content="width=device-width,initial-scale=1"/><title>{html.escape(title)}</title>
<!-- Purpose: {html.escape(purpose)} | Data: embedded deterministic fixture | Seed: n/a --><style>{css}</style></head><body>
<p class="kicker">고급 선형대수</p><h1>{html.escape(h1)}</h1><div class="viz-head"><div class="steps" role="group" aria-label="figure state">{state_buttons}</div><div class="rotation-controls"><button id="rotation-play" type="button" aria-label="3D 회전 재생">▶</button><button id="rotation-reset" type="button" aria-label="원래 보기">↻</button></div></div>
<div class="stage"><svg id="rotation-stage" class="scene" viewBox="0 0 760 420" role="img"><defs><marker id="arrow" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0 0 L8 4 L0 8 z" fill="var(--viz-ink)"/></marker></defs><g id="scene-layers"></g></svg></div>
<p id="scene-story" class="story"></p><p class="note">{note}</p><p id="rotation-status" class="sr" aria-live="polite"></p>
<script type="application/json" id="viz-math">{json.dumps(mathd, ensure_ascii=False)}</script><script id="viz-math-js">{MATH_JS}if(typeof module!=="undefined")module.exports=VIZMATH;</script><script>{js}</script></body></html>\n'''
    (OUT / f"{viz_id}.html").write_text(doc)


def base_axes():
    out = []
    for t in range(-3, 4):
        out += [
            {"kind": "path", "cls": "grid-line", "points": [[t, -3, 0], [t, 3, 0]]},
            {"kind": "path", "cls": "grid-line", "points": [[-3, t, 0], [3, t, 0]]},
        ]
    out += [
        {"kind": "vector", "cls": "axis", "points": [[0, 0, 0], [3.25, 0, 0]]},
        {"kind": "vector", "cls": "axis", "points": [[0, 0, 0], [0, 3.25, 0]]},
        {"kind": "vector", "cls": "axis", "points": [[0, 0, 0], [0, 0, 3.25]]},
        {"kind": "label", "cls": "axis-label", "point": [3.25, 0, 0], "text": "x", "dx": 18, "dy": 10},
        {"kind": "label", "cls": "axis-label", "point": [0, 3.25, 0], "text": "y", "dx": 16, "dy": -10},
        {"kind": "label", "cls": "axis-label", "point": [0, 0, 3.25], "text": "z", "dx": 18, "dy": -12},
    ]
    return out


def build_basis_span():
    axes = base_axes()
    b1, b2, b3 = [2.3, .4, .1], [-.5, 2.1, .2], [.2, -.3, 2.4]
    line = axes + [{"kind": "path", "cls": "guide", "points": [[-3*b1[0]/2.3, -3*b1[1]/2.3, -3*b1[2]/2.3], [3*b1[0]/2.3, 3*b1[1]/2.3, 3*b1[2]/2.3]]}, {"kind": "vector", "cls": "basis", "points": [[0,0,0], b1]}, {"kind":"label","cls":"vector-label","point":b1,"text":"b₁","dx":16,"dy":-12}]
    plane_poly = [[s1*b1[i]+s2*b2[i] for i in range(3)] for s1,s2 in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    plane = axes + [{"kind":"polygon","cls":"plane","points":plane_poly},{"kind":"vector","cls":"basis","points":[[0,0,0],b1]},{"kind":"vector","cls":"basis alt","points":[[0,0,0],b2]},{"kind":"label","cls":"vector-label","point":b1,"text":"b₁","dx":16,"dy":-12},{"kind":"label","cls":"vector-label","point":b2,"text":"b₂","dx":-18,"dy":-14}]
    space = plane + [{"kind":"vector","cls":"basis third","points":[[0,0,0],b3]},{"kind":"label","cls":"vector-label","point":b3,"text":"b₃","dx":-28,"dy":22},{"kind":"point","point":[1.6,1.4,1.8],"r":6},{"kind":"path","cls":"guide","points":[[1.6,1.4,0],[1.6,1.4,1.8]]}]
    states=[("line","한 방향 — 직선","", "b₁의 배수는 한 직선만 채웁니다.", "한 독립 방향이 만드는 직선", line),
            ("plane","두 방향 — 평면","", "b₁과 b₂의 조합은 한 평면을 채웁니다.", "두 독립 방향이 만드는 평면", plane),
            ("space","세 방향 — 공간","", "평면 밖 b₃까지 더해야 R3 전체를 표현합니다.", "세 독립 방향이 만드는 3차원 공간", space)]
    normal=[-.13,-.51,5.03]
    write_3d("basis-span-dimension-states","독립 방향과 차원","독립인 방향 수가 공간의 차원을 만듭니다","line plane space span comparison",states,"같은 직선 위 벡터를 여러 개 세어도 차원은 늘지 않습니다. 독립인 방향의 수를 셉니다.",num({"dimensions":[1,2,3],"b1":b1,"b2":b2,"normal":normal},[claim("d3","세 독립 방향의 차원","VIZMATH.val(dimensions[2])","Integer(dimensions[2])",3,False),claim("b1_plane","b1과 평면 법선의 내적","VIZMATH.dot(b1,normal)","Matrix(b1).dot(Matrix(normal))",0,False),claim("b2_plane","b2와 평면 법선의 내적","VIZMATH.dot(b2,normal)","Matrix(b2).dot(Matrix(normal))",0,False)]))


def ellipse_points(a, b, u, v, n=81):
    return [[a*math.cos(t)*u[i]+b*math.sin(t)*v[i] for i in range(3)] for t in np.linspace(0,2*math.pi,n)]


def build_svd_space():
    axes=base_axes(); v1=[1,0,0];v2=[0,1,0];u1=np.array([.78,.18,.60]);u1=u1/np.linalg.norm(u1);u2=np.array([-.34,.93,.16]);u2=u2-u1*np.dot(u1,u2);u2=u2/np.linalg.norm(u2)
    circle=ellipse_points(1.0,1.0,v1,v2);scaled=ellipse_points(2.32,1.04,v1,v2);output=ellipse_points(2.32,1.04,u1,u2)
    inp=axes+[{"kind":"path","cls":"curve","points":circle},{"kind":"vector","cls":"basis","points":[[0,0,0],[1,0,0]]},{"kind":"vector","cls":"basis alt","points":[[0,0,0],[0,1,0]]},{"kind":"label","cls":"vector-label","point":[1,0,0],"text":"v₁","dx":18,"dy":18},{"kind":"label","cls":"vector-label","point":[0,1,0],"text":"v₂","dx":-18,"dy":-18}]
    sig=axes+[{"kind":"path","cls":"curve alt","points":scaled},{"kind":"vector","cls":"basis","points":[[0,0,0],[2.32,0,0]]},{"kind":"vector","cls":"basis alt","points":[[0,0,0],[0,1.04,0]]},{"kind":"label","cls":"vector-label","point":[2.32,0,0],"text":"σ₁=2.32","dx":35,"dy":-30},{"kind":"label","cls":"vector-label","point":[0,1.04,0],"text":"σ₂=1.04","dx":-55,"dy":35}]
    p=[(-2.7*u1-2.0*u2).tolist(),(2.7*u1-2.0*u2).tolist(),(2.7*u1+2.0*u2).tolist(),(-2.7*u1+2.0*u2).tolist()]
    out=axes+[{"kind":"polygon","cls":"plane","points":p},{"kind":"path","cls":"curve","points":output},{"kind":"vector","cls":"basis","points":[[0,0,0],(2.32*u1).tolist()]},{"kind":"vector","cls":"basis alt","points":[[0,0,0],(1.04*u2).tolist()]},{"kind":"label","cls":"vector-label","point":(2.32*u1).tolist(),"text":"σ₁u₁","dx":28,"dy":-16},{"kind":"label","cls":"vector-label","point":(1.04*u2).tolist(),"text":"σ₂u₂","dx":-34,"dy":-18}]
    states=[("vt","입력 방향 — V^T","","V^T가 R2 단위원을 특이방향 좌표로 읽습니다.","R2 입력 단위원과 V 특이방향",inp),("sigma","비음수 전달 — Σ","","반지름 1인 두 방향을 Σ가 2.32배와 1.04배 해 타원으로 만듭니다.","Sigma가 단위원을 바꾼 타원",sig),("u","출력 평면 — U","","U가 같은 타원을 R3의 기울어진 열공간 평면에 놓습니다.","R3 출력 평면과 두 U 방향",out)]
    write_3d("svd-rotate-stretch-rotate-states","SVD의 R2에서 R3 작용","입력 단위원이 3차원 출력 평면의 타원이 됩니다","actual R2 to R3 singular directions",states,"입력 반지름이 1이므로 출력 타원의 반축 2.32와 1.04를 특이값으로 직접 읽습니다. 아래 코드 fixture의 9.5255, 0.5143과 역할을 섞지 않습니다.",num({"s1":2.32,"s2":1.04,"input_radius":1.0,"input_dim":2,"output_dim":3},[claim("s1","첫 특이값","VIZMATH.ratio(s1,input_radius)","s1/input_radius",2.32,"2.32"),claim("s2","둘째 특이값","VIZMATH.ratio(s2,input_radius)","s2/input_radius",1.04,"1.04")]))


def build_svd_board():
    A=np.array([[1.,2.],[3.,4.],[5.,6.]]);U,s,Vt=np.linalg.svd(A,full_matrices=False);Sigma=np.diag(s)
    board_style="""<style>
.matrix-value{font-size:19px;font-weight:800}
.matrix-note{font-size:17px;font-weight:800}
@media(max-width:480px){.matrix-value{font-size:26px!important}.matrix-note{font-size:23px!important}}
</style>"""
    parts=[
        board_style,
        svg_text(125,35,"Uᵣ (3×2)","bold"),
        grid([[f"{v:.4f}" for v in r] for r in U],15,55,110,50,True),
        svg_text(255,135,"×","bold"),
        svg_text(385,35,"Σᵣ (2×2)","bold"),
        grid([[f"{v:.4f}" for v in r] for r in Sigma],275,80,110,55,False),
        svg_text(515,135,"×","bold"),
        svg_text(640,35,"Vᵣᵀ (2×2)","bold"),
        grid([[f"{v:.4f}" for v in r] for r in Vt],535,80,105,55,False),
        svg_text(125,245,"A (3×2)","bold"),
        grid([[f"{v:.0f}" for v in r] for r in A],25,260,100,38,True),
        svg_text(255,325,"← 복원","accent"),
        svg_text(470,285,"shape","bold"),
        svg_text(470,325,"(3×2)(2×2)(2×2)=(3×2)","matrix-note"),
        svg_text(655,275,"diag(Σᵣ)","bold"),
        svg_text(655,315,"9.5255","matrix-note"),
        svg_text(655,350,"0.5143","matrix-note"),
        svg_text(470,380,"Σ의 대각만 s에 저장합니다","matrix-note"),
    ]
    base.direct("svd-factor-matrix-board","SVD 숫자 행렬판","same fixture factor shapes and values","코드의 세 factor가 원래 A를 복원합니다",[("board","숫자 행렬판","Matrix board","U Sigma Vt factors and reconstructed A","".join(parts))],"위 코드와 같은 계산을 시각화한 보조 자료입니다. 실제 노트북 출력 UI를 흉내 낸 것이 아닙니다.",num({"s1":float(s[0]),"s2":float(s[1]),"rows":3,"cols":2},[claim("s1","첫 특이값","VIZMATH.val(s1)","s1",float(s[0]),"9.5255",1e-4),claim("s2","둘째 특이값","VIZMATH.val(s2)","s2",float(s[1]),"0.5143",1e-4)]))


def build_pca_code_fixture():
    X=np.array([[2.,1.5],[3.,2.],[4.,4.],[5.,4.5],[6.,6.5],[7.,7.]])
    mean=X.mean(0);Xc=X-mean;w,V=np.linalg.eigh(np.cov(Xc,rowvar=False));o=np.argsort(w)[::-1];w=w[o];V=V[:,o];pc1=V[:,0]
    if pc1[0]<0:pc1=-pc1
    pc2=np.array([-pc1[1],pc1[0]]);coord=Xc@pc1;proj=np.outer(coord,pc1);evr=w[0]/w.sum()
    def draw(ax,state):
        base.axes(ax,base.L("중심화 특성 1","centered feature 1"),base.L("중심화 특성 2","centered feature 2"))
        ax.scatter(Xc[:,0],Xc[:,1],s=50,color=base.P.PRIMARY,edgecolor=base.P.PRIMARY_DEEP,zorder=3)
        t=np.array([-5.,5.]);ax.plot(t*pc1[0],t*pc1[1],color=base.P.PRIMARY,lw=2.5);ax.plot(t*pc2[0],t*pc2[1],color=base.P.ORANGE,lw=1.7,ls="--")
        if state=="projected":
            for a,b in zip(Xc,proj):ax.plot([a[0],b[0]],[a[1],b[1]],color=base.P.ORANGE,lw=1.4)
            ax.scatter(proj[:,0],proj[:,1],s=45,color=base.P.ACCENT,zorder=4)
            for i,(b,c) in enumerate(zip(proj,coord)):ax.text(b[0],b[1]-.32,f"{c:.3f}",ha="center",fontsize=10,color=base.P.ACCENT)
        else:
            ax.text(1.2,2.55,"PC1  λ₁=8.512",color=base.P.PRIMARY,fontweight="bold");ax.text(-2.9,2.15,"PC2  λ₂=0.063",color=base.P.ORANGE,fontweight="bold")
        ax.set(xlim=(-3.6,3.6),ylim=(-3.4,3.4))
    base.write2d_mpl(str(OUT/"pca-principal-axes-states.html"),title="PCA 코드 fixture 투영",purpose="six-point fixture PCA axis and projections",h1="데이터가 고른 PC1 위로 여섯 점을 투영합니다",states=[("axes",base.L("6점과 주성분 축","Six points and PCs"),"중심화된 같은 여섯 점과 PC1·PC2 주성분 축",draw),("projected",base.L("PC1 위 투영","Projection onto PC1"),"여섯 점에서 PC1 위 투영점으로 내린 선과 1차원 좌표",draw)],note=f"같은 6점 코드 fixture입니다. PC1 EVR={evr*100:.1f}%는 분산의 몫이며 거리·레이블 보존율이 아닙니다.",math=num({"l1":float(w[0]),"l2":float(w[1]),"evr":float(evr),"proj":[float(x) for x in coord]},[claim("evr","PC1 EVR","VIZMATH.ratio(l1,l1+l2)","l1/(l1+l2)",float(evr),False)]),math_js=MATH_JS,w=5.8,h=4.0)


def build_recsys_extended():
    R=base.R;U,S,Vt=np.linalg.svd(R,full_matrices=False);Pmat=U[:,:2]*S[:2];Q=Vt[:2];Rhat=Pmat@Q
    ratings=base.grid_svg([[f"{x:.0f}" for x in row] for row in R],230,95,72,3,4,lambda i,j:i==0 and j==2)+svg_text(374,75,"관측 평점 행렬 R","bold")+svg_text(374,340,"u1–C = 1은 이미 입력에서 본 관측값","accent")
    factors=base.grid_svg([[f"{x:.2f}" for x in row] for row in Pmat],30,105,62,3,2,lambda i,j:i==0)+svg_text(92,85,"P (3×2)","bold")+svg_text(185,210,"×","bold")+base.grid_svg([[f"{x:.2f}" for x in row] for row in Q],220,135,62,2,4,lambda i,j:j==2)+svg_text(344,115,"Qᵀ (2×4)","bold")+svg_text(495,210,"≈","bold")+base.box(535,145,180,100,"u1–C 재구성 1.18","관측 1점의 rank-2 복원",accent=True)+svg_text(380,350,"미관측 예측 성능은 holdout 칸으로 따로 검증","accent")
    # One uniform scale keeps the raw taste-vector lengths comparable while
    # leaving the negative second coordinate of u3 inside the 410-high stage.
    scale=28;origin=(360,205);vectors=[]
    for i,p in enumerate(Pmat):
        x,y=origin[0]+scale*p[0],origin[1]-scale*p[1];col="var(--viz-primary)" if i<2 else "var(--viz-orange)";vectors.append(f'<line x1="{origin[0]}" y1="{origin[1]}" x2="{x:.1f}" y2="{y:.1f}" stroke="{col}" stroke-width="4" marker-end="url(#arr-r)"/>');vectors.append(svg_text(x,y-8,f"u{i+1}","bold"))
    vectors=['<defs><marker id="arr-r" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0 0 L8 4 L0 8 z" fill="var(--viz-ink)"/></marker></defs>',f'<line x1="80" y1="{origin[1]}" x2="690" y2="{origin[1]}" stroke="var(--viz-hairline)"/><line x1="{origin[0]}" y1="60" x2="{origin[0]}" y2="365" stroke="var(--viz-hairline)"/>']+vectors+[svg_text(380,55,"u1·u2: cosine 0.991  |  u1·u3: cosine 0.402","accent"),svg_text(380,385,"작은 각도 → 큰 cosine, 큰 각도 → 작은 cosine","small")]
    states=[("ratings","관측 평점 행렬 R","Observed ratings","관측 u1-C=1이 강조된 평점 행렬",ratings),("factors","관측값의 rank-2 재구성","Rank-2 reconstruction","P와 Q의 곱으로 관측 u1-C를 1.18로 재구성",factors),("vectors","사용자 잠재벡터와 각도","Latent vectors and angles","u1 u2 u3 잠재벡터 방향과 cosine 비교","".join(vectors))]
    def cos(a,b):return float(a@b/(np.linalg.norm(a)*np.linalg.norm(b)))
    base.direct("recsys-latent-factors-states","추천 잠재요인","ratings factors and latent-vector angles","관측 재구성과 잠재 취향 각도를 구별합니다",states,"추천 일반화는 학습에서 가린 칸의 RMSE·Recall@K·NDCG로 별도 검증합니다.",num({"c12":cos(Pmat[0],Pmat[1]),"c13":cos(Pmat[0],Pmat[2]),"score":float(Rhat[0,2])},[claim("c12","u1 u2 cosine","VIZMATH.val(c12)","c12",cos(Pmat[0],Pmat[1]),"0.991",1e-3),claim("c13","u1 u3 cosine","VIZMATH.val(c13)","c13",cos(Pmat[0],Pmat[2]),"0.402",1e-3)]))


def build_lora():
    full=4096*4096;low=4096*8+8*4096;ratio=low/full
    full_svg=base.box(185,55,390,285,"ΔW (4096×4096)","학습값 16,777,216개",accent=True)+svg_text(380,380,"전체 변화량을 모두 학습","accent")
    thin=base.box(85,65,75,265,"B","4096×8",accent=True)+svg_text(200,200,"×","bold")+base.box(245,115,300,70,"A","8×4096",accent=True)+svg_text(585,200,"=","bold")+base.box(625,95,90,210,"ΔW","4096×4096",accent=False)+svg_text(380,370,"학습값 65,536개 = 전체의 0.39%","accent")
    states=[("full","전체 업데이트","Full update","4096x4096 전체 업데이트 파라미터",full_svg),("lora","LoRA 두 조각","Two LoRA factors","4096x8 B와 8x4096 A의 곱",thin)]
    base.direct("lora-update-factor-blocks","LoRA 업데이트 구조","full update versus learned low-rank factors","큰 ΔW 대신 얇은 B와 A만 학습합니다",states,"SVD는 이미 있는 행렬을 근사하고, LoRA는 업데이트가 처음부터 낮은 rank가 되도록 학습합니다.",num({"d":4096,"k":4096,"r":8,"full":full,"low":low,"ratio":ratio},[claim("full","전체 업데이트 값 수","VIZMATH.val(full)","d*k",full,"16,777,216"),claim("low","LoRA 값 수","VIZMATH.val(low)","d*r+r*k",low,"65,536")]))


BUILDERS={"basis-span-dimension-states":build_basis_span,"svd-rotate-stretch-rotate-states":build_svd_space,"svd-factor-matrix-board":build_svd_board,"pca-principal-axes-states":build_pca_code_fixture,"recsys-latent-factors-states":build_recsys_extended,"lora-update-factor-blocks":build_lora}

if __name__ == "__main__":
    import sys
    for viz_id in (sys.argv[1:] or list(BUILDERS)):
        BUILDERS[viz_id]()
