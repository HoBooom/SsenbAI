#!/usr/bin/env python3
"""Round-1 v3.1 HTML visualizations for advanced-linalg-dimreduction.

Visible legacy fixtures and state ids are preserved. Numeric plots use
matplotlib -> tokenised SVG (route C); matrices and flows use direct HTML/SVG
(route A). Run this file to rebuild all 13 visible assets deterministically.
"""
from __future__ import annotations

import html
import json
import math
import re
import sys
from pathlib import Path

import numpy as np
from matplotlib.patches import Rectangle

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[5]
OUT = HERE.parent
sys.path.insert(0, str(ROOT / "tools" / "viz"))

import mplsvg  # noqa: E402
from mplsvg import L, P, write2d_mpl  # noqa: E402
from svgkit import _CSS, _tokens_root  # noqa: E402


def fixed_render(draw, state, *, w=7.2, h=3.7, label="", uid="s"):
    """Keep route-C states on one canvas instead of tight-cropping each state."""
    w = min(w, 5.8)
    fig, ax = mplsvg.figure(w, h)
    fig.subplots_adjust(left=.17, right=.97, bottom=.18, top=.94)
    draw(ax, state)
    import io
    buf = io.StringIO()
    fig.savefig(buf, format="svg", transparent=True, metadata={"Date": None})
    mplsvg.plt.close(fig)
    svg = mplsvg._clean(buf.getvalue(), uid)
    if label:
        svg = svg.replace("<svg ", f'<svg role="img" aria-label="{html.escape(label)}" ', 1)
    # Matplotlib emits spaces at the end of multiline path commands.  Keep the
    # generated artifact diff-clean without changing any SVG geometry.
    return "\n".join(line.rstrip() for line in svg.splitlines())


mplsvg.render = fixed_render

_write2d_mpl = write2d_mpl
def write2d_mpl(path, **kwargs):
    """Chapter-local mobile legibility layer for route-C SVG output."""
    result = _write2d_mpl(path, **kwargs)
    p = Path(path)
    doc = p.read_text()
    responsive = """.stage svg{max-width:580px;margin-left:auto;margin-right:auto}@media(max-width:480px){body{padding:10px}.stage{padding:4px}svg text{font-size:14px!important}.steps button{font-size:12px;padding:7px 9px}}"""
    doc = doc.replace('<html lang="en">', '<html lang="ko">', 1)
    doc = doc.replace('aria-label="figure state"', 'aria-label="그림 상태 선택"')
    p.write_text(doc.replace("</style>", responsive + "</style>", 1))
    return result


MATH_JS = """var VIZMATH=(function(){
function val(x){return x}
function rot(x,y,d){var t=d*Math.PI/180;return [x*Math.cos(t)+y*Math.sin(t),-x*Math.sin(t)+y*Math.cos(t)]}
function evr(a,b){return a/(a+b)}
function store(m,n,k){return k*(m+n)+k}
function cosine(a,b){var d=0,aa=0,bb=0;for(var i=0;i<a.length;i++){d+=a[i]*b[i];aa+=a[i]*a[i];bb+=b[i]*b[i]}return d/Math.sqrt(aa*bb)}
return{val:val,rot:rot,evr:evr,store:store,cosine:cosine};})();"""


def numeric(fixture, claims):
    return {"kind": "numeric", "fixture": fixture, "claims": claims}


def claim(cid, shown, js, ref, value, shown_text=False, tol=1e-8):
    return {"id": cid, "shown_as": shown, "js": js, "ref": ref,
            "value": value, "tol": tol, "in_asset": shown_text}


def axes(ax, xlabel="x", ylabel="y", equal=True):
    ax.grid(True, color=P.HAIRLINE, linewidth=.8)
    ax.axhline(0, color=P.FAINT, linewidth=1.2)
    ax.axvline(0, color=P.FAINT, linewidth=1.2)
    ax.tick_params(colors=P.MUTED, labelsize=12)
    ax.set_xlabel(xlabel, color=P.MUTED, fontsize=12)
    ax.set_ylabel(ylabel, color=P.MUTED, fontsize=12)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color(P.FAINT)
    if equal:
        ax.set_aspect("equal", adjustable="box")


def arrow(ax, start, end, color=P.PRIMARY, label=None, offset=(0, 0), style="-|>"):
    ax.annotate("", xy=end, xytext=start,
                arrowprops=dict(arrowstyle=style, color=color, lw=2.5))
    if label:
        ax.text(end[0] + offset[0], end[1] + offset[1], label,
                color=color, fontweight="bold", fontsize=12)


def build_basis_change():
    v = np.array([3., 1.]); theta = np.deg2rad(30)
    R = np.array([[np.cos(theta), -np.sin(theta)],
                  [np.sin(theta), np.cos(theta)]])
    coords = np.linalg.solve(R, v)
    def draw(ax, state):
        B = np.eye(2) if state == "standard" else R
        for k in range(-5, 6):
            t = np.array([-6., 6.])
            for a, b in ((k*B[:,0], B[:,1]), (k*B[:,1], B[:,0])):
                q = a[:,None] + b[:,None]*t
                ax.plot(q[0], q[1], color=P.HAIRLINE, lw=.7)
        arrow(ax, (0,0), v, P.PRIMARY, "v=(3,1)", (.12,.1))
        arrow(ax, (0,0), B[:,0], P.INK, "e₁" if state=="standard" else "b₁", (.1,-.18))
        arrow(ax, (0,0), B[:,1], P.INK, "e₂" if state=="standard" else "b₂", (-.3,.1))
        c = v if state=="standard" else coords
        ax.text(-1.25,2.2,f"좌표 = ({c[0]:.2f}, {c[1]:.2f})",color=P.ACCENT,fontweight="bold")
        ax.set(xlim=(-1.5,4.4), ylim=(-2.5,2.7)); axes(ax, L("평면 x","plane x"), L("평면 y","plane y"))
    mathd=numeric({"x":3,"y":1,"deg":30},[
        claim("rot-x","30도 기저 첫 좌표","VIZMATH.rot(x,y,deg)[0]","x*cos(pi*deg/180)+y*sin(pi*deg/180)",float(coords[0]),False),
        claim("rot-y","30도 기저 둘째 좌표","VIZMATH.rot(x,y,deg)[1]","-x*sin(pi*deg/180)+y*cos(pi*deg/180)",float(coords[1]),False)])
    write2d_mpl(str(OUT/"basis-change-states.html"),title="같은 벡터, 두 기저",purpose="직교 기저 변경에서 대상과 좌표를 분리",h1="화살표는 그대로이고 좌표만 달라집니다",
      states=[("standard",L("표준 기저","Standard basis"),"표준 기저에서 v의 좌표",draw),
              ("rotated",L("30° 회전 기저","Rotated basis"),"30도 회전 기저에서 같은 v의 좌표",draw)],
      note="직교 기저를 바꾸는 수동적 좌표 변환이므로 대상 벡터와 유클리드 거리는 그대로입니다.",
      math=mathd,math_js=MATH_JS,seed="n/a",w=7.2,h=3.7)


def build_basis_path():
    th=np.deg2rad(30); b1=np.array([np.cos(th),np.sin(th)]); b2=np.array([-np.sin(th),np.cos(th)])
    v=np.array([3.,1.]); c=np.linalg.solve(np.column_stack([b1,b2]),v); p=c[0]*b1
    def draw(ax,state):
        arrow(ax,(0,0),v,P.INK,"v=(3,1)",(.1,-.25))
        arrow(ax,(0,0),p,P.PRIMARY,"+3.098 b₁",(-1.0,.2))
        arrow(ax,p,v,P.ORANGE,"−0.634 b₂",(.1,.25))
        ax.plot([-1,4],[0,0],color=P.HAIRLINE);ax.plot([0,0],[-1,2.5],color=P.HAIRLINE)
        ax.set(xlim=(-1,4.2),ylim=(-1,2.6));axes(ax,L("표준 x","standard x"),L("표준 y","standard y"))
    mathd=numeric({"x":3,"y":1,"deg":30},[
      claim("c1","b1 좌표","VIZMATH.rot(x,y,deg)[0]","x*cos(pi*deg/180)+y*sin(pi*deg/180)",float(c[0]),False),
      claim("c2","b2 좌표","VIZMATH.rot(x,y,deg)[1]","-x*sin(pi*deg/180)+y*cos(pi*deg/180)",float(c[1]),False)])
    write2d_mpl(str(OUT/"basis-coordinates-path.html"),title="음수 기저 좌표의 경로",purpose="음수 성분을 반대 방향 이동으로 읽기",h1="두 기저 방향을 더하면 같은 v에 도착합니다",
      states=[("path",L("좌표 경로","Coordinate path"),"b1과 b2 방향 두 다리로 v에 도착",draw)],
      note="−0.634는 오류가 아니라 b₂의 반대 방향으로 0.634만큼 이동하라는 뜻입니다.",
      math=mathd,math_js=MATH_JS,w=7.0,h=3.6)


A_EIG=np.array([[2.,1.],[1.,2.]])
def build_eigen_direction():
    general=[np.array([1.6,.4]),np.array([.4,1.6]),np.array([-1.4,.6])]
    eig=[np.array([1.,1.]),np.array([1.,-1.])]
    def draw(ax,state):
        vecs=general if state=="general" else eig
        for i,v in enumerate(vecs):
            av=A_EIG@v
            arrow(ax,(0,0),v,P.MUTED,style="-|>")
            arrow(ax,(0,0),av,P.PRIMARY,label="Av" if i==0 else None,offset=(.1,.1))
            if state=="eigenvector":
                t=np.linspace(-4,4,2); d=v/np.linalg.norm(v);ax.plot(t*d[0],t*d[1],color=P.FAINT,lw=1.2)
        ax.set(xlim=(-3.4,5.1),ylim=(-3.4,5.1));axes(ax,L("성분 1","component 1"),L("성분 2","component 2"))
    mathd=numeric({"A":[[2,1],[1,2]],"l1":3,"l2":1},[
      claim("lambda1","[1,1] 배율","VIZMATH.val(l1)","Integer(3)",3,False),
      claim("lambda2","[1,-1] 배율","VIZMATH.val(l2)","Integer(1)",1,False)])
    write2d_mpl(str(OUT/"eigenvector-direction-states.html"),title="일반 벡터와 고유직선",purpose="방향 화살표가 아니라 같은 직선 보존으로 정의 교정",h1="고유벡터는 변환 뒤에도 같은 직선 위에 남습니다",
      states=[("general",L("일반 벡터","General vectors"),"일반 벡터가 다른 직선으로 꺾임",draw),
              ("eigenvector",L("고유벡터","Eigenvectors"),"두 고유벡터가 같은 직선 위에 남음",draw)],
      note="λ가 음수여도 같은 직선 위 반대쪽으로 뒤집힐 뿐이므로 고유벡터 정의를 만족합니다.",
      math=mathd,math_js=MATH_JS,w=7.0,h=3.8)


def build_eigen_scale():
    def draw(ax,state):
        for origin,v,lam,name in [((-3,0),np.array([1.,1.])/np.sqrt(2),3,"[1,1]"),
                                  ((1.5,0),np.array([1.,-1.])/np.sqrt(2),1,"[1,-1]")]:
            o=np.array(origin);arrow(ax,o,o+v,P.MUTED,"v",(.05,.1));arrow(ax,o,o+lam*v,P.PRIMARY,"Av",(.08,.12))
            t=np.linspace(-1,4,2);q=o[:,None]+v[:,None]*t;ax.plot(q[0],q[1],color=P.FAINT)
            ax.text(o[0],-2.0,f"{name} 직선 — λ={lam}",ha="center",color=P.INK,fontweight="bold")
        ax.set(xlim=(-5,4.5),ylim=(-2.5,3.6));axes(ax,L("성분 1","component 1"),L("성분 2","component 2"))
    mathd=numeric({"l1":3,"l2":1},[claim("l1","첫 배율","VIZMATH.val(l1)","Integer(3)",3,False),claim("l2","둘째 배율","VIZMATH.val(l2)","Integer(1)",1,False)])
    write2d_mpl(str(OUT/"eigen-scale-arrows.html"),title="고유직선별 배율",purpose="하나의 행렬에 방향별 고유값이 붙음을 비교",h1="같은 행렬도 고유직선마다 배율이 다릅니다",
      states=[("scales",L("방향별 배율","Scale by direction"),"두 고유직선의 λ=3과 λ=1 비교",draw)],
      note="고유값은 행렬 전체의 한 숫자가 아니라 각 고유직선에 붙은 부호 있는 배율입니다.",math=mathd,math_js=MATH_JS,w=7.2,h=3.6)


def build_singular_ranking():
    vals=[9.5,6.1,2.9,1.4,.8,.4]
    def draw(ax,state):
        colors=[P.PRIMARY if i<2 else P.HAIRLINE for i in range(6)]
        ax.bar(range(1,7),vals,color=colors,edgecolor=[P.PRIMARY if i<2 else P.MUTED for i in range(6)],width=.7)
        ax.axvline(2.5,color=P.ACCENT,lw=2,ls="--")
        ax.text(2.35,9.0,"k=2",ha="right",color=P.ACCENT,fontweight="bold")
        for i,v in enumerate(vals,1):ax.text(i,v+.25,f"{v:g}",ha="center",color=P.INK,fontsize=12)
        ax.set(xlim=(.35,6.65),ylim=(0,10.5),xticks=range(1,7),xlabel=L("특이값 순서 i","singular-value index"),ylabel=L("σᵢ 크기","magnitude"))
        axes(ax,equal=False)
    mathd=numeric({"values":vals,"k":2},[claim("first","첫 특이값","VIZMATH.val(values[0])","values[0]",9.5,"9.5"),claim("kept","남긴 개수","VIZMATH.val(k)","Integer(k)",2,"k=2")])
    write2d_mpl(str(OUT/"singular-value-ranking.html"),title="특이값 내림차순",purpose="상위 k 선택을 복원오차와 검증 판단으로 연결",h1="앞의 k개는 복원오차를 작게 만드는 순서입니다",
      states=[("ranking",L("특이값 순위표","Singular-value ranking"),"내림차순 특이값과 k=2 경계",draw)],
      note="막대가 작다는 사실만으로 과제 신호가 불필요하다고 단정하지 않습니다.",math=mathd,math_js=MATH_JS,w=7.0,h=3.5)


def pca_fixture():
    rng=np.random.default_rng(1);n=180;mean=np.array([4.,3.]);u1=np.array([1.,.8]);u1/=np.linalg.norm(u1);u2=np.array([-u1[1],u1[0]])
    X=mean+rng.normal(0,2.2,n)[:,None]*u1+rng.normal(0,.55,n)[:,None]*u2
    Xc=X-X.mean(0);w,V=np.linalg.eigh(np.cov(Xc,rowvar=False));o=np.argsort(w)[::-1];w=w[o];V=V[:,o]
    if V[0,0]<0:V[:,0]*=-1
    return X,X.mean(0),w,V


def build_pca_axes():
    X,mean,w,V=pca_fixture();pc1=V[:,0];coord=(X-mean)@pc1;proj=mean+np.outer(coord,pc1);evr=float(w[0]/w.sum())
    # State 1 is a route-A geometric projection diagram: a genuine isometric
    # coordinate frame, depth grid, z=0 plane, 3D points and vertical projection
    # segments. It is not a hand-drawn numerical plot.
    def iso(x,y,z):
      return 380+55*x-55*y,285-24*x-24*y-58*z
    parts=['<defs><marker id="pca-arr" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0 0 L8 4 L0 8 z" fill="var(--viz-ink)"/></marker></defs>']
    plane=[iso(-3,-3,0),iso(3,-3,0),iso(3,3,0),iso(-3,3,0)]
    parts.append('<polygon points="'+' '.join(f"{x:.1f},{y:.1f}" for x,y in plane)+'" fill="var(--viz-primary-soft)" fill-opacity=".72" stroke="var(--viz-primary)" stroke-width="2"/>')
    for t in range(-3,4):
      a,b=iso(t,-3,0),iso(t,3,0);parts.append(f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}" stroke="var(--viz-hairline)" stroke-width="1.4"/>')
      a,b=iso(-3,t,0),iso(3,t,0);parts.append(f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}" stroke="var(--viz-hairline)" stroke-width="1.4"/>')
    origin=iso(0,0,0)
    for end,label in [(iso(3.5,0,0),"x"),(iso(0,3.5,0),"y"),(iso(0,0,3.5),"z")]:
      parts.append(f'<line x1="{origin[0]:.1f}" y1="{origin[1]:.1f}" x2="{end[0]:.1f}" y2="{end[1]:.1f}" stroke="var(--viz-ink)" stroke-width="3" marker-end="url(#pca-arr)"/>')
      parts.append(svg_text(end[0],end[1]-8,label,cls="bold"))
    points=[(-2,-1,1.8),(-1,1,-1.2),(1,-2,2.1),(2,1,.9),(1.6,2.2,-1.5),(0,0,2.2),(0,0,-2.2)]
    for i,(x,y,z) in enumerate(points):
      p=iso(x,y,z);q=iso(x,y,0)
      parts.append(f'<line x1="{p[0]:.1f}" y1="{p[1]:.1f}" x2="{q[0]:.1f}" y2="{q[1]:.1f}" stroke="var(--viz-orange)" stroke-width="2.4" stroke-dasharray="6 4"/>')
      parts.append(f'<circle cx="{p[0]:.1f}" cy="{p[1]:.1f}" r="8" fill="var(--viz-primary)" stroke="var(--viz-primary-deep)" stroke-width="2"/>')
      parts.append(f'<circle cx="{q[0]:.1f}" cy="{q[1]:.1f}" r="6" fill="var(--viz-paper)" stroke="var(--viz-accent)" stroke-width="3"/>')
    parts.append(svg_text(380,35,"3D 점 → z=0 투영면",en="3D points to z equals zero plane",cls="bold"))
    parts.append(svg_text(380,385,"같은 (x,y), 다른 z 두 점이 투영면에서 겹칩니다",en="same x y different z overlap",cls="accent"))
    scene='<svg class="diagram" viewBox="0 0 760 410" role="img" aria-label="x y z 좌표축과 깊이 격자, z=0 투영면, 3D 점에서 투영점으로 내린 수직선">'+''.join(parts)+'</svg>'
    def draw_projected(ax,state):
      ax.scatter(X[:,0],X[:,1],s=22,color=P.MUTED,alpha=.35)
      ax.plot(proj[:,0],proj[:,1],color=P.PRIMARY,lw=2.2)
      for a,b in zip(X[::6],proj[::6]):
        ax.plot([a[0],b[0]],[a[1],b[1]],color=P.ORANGE,lw=1)
      ax.scatter(proj[:,0],proj[:,1],s=19,color=P.PRIMARY,alpha=.75)
      ax.text(-2.8,8.7,f"EVR={evr*100:.1f}% = 분산 몫, 거리 보존율 아님",
              color=P.ACCENT,fontsize=12,fontweight="bold")
      ax.set(xlim=(-3.3,11.2),ylim=(-3,9.5));axes(ax,L("특성 1","feature 1"),L("특성 2","feature 2"))
    projected=fixed_render(draw_projected,"projected",w=5.8,h=3.9,
      label="원래 2D 점과 PC1 투영점, 버려지는 직교 성분",uid="projected")
    mathd=numeric({"l1":float(w[0]),"l2":float(w[1])},[claim("evr","PC1 설명 분산","VIZMATH.evr(l1,l2)","l1/(l1+l2)",evr,False)])
    css=_tokens_root()+_CSS+"""
.frame{display:none}.frame.on{display:block}.stage{padding:6px}
.diagram text{font-family:var(--viz-font);font-size:18px;fill:var(--viz-ink)}
.diagram .bold{font-weight:800}.diagram .accent{fill:var(--viz-accent);font-weight:800}
.frame[data-s="projected"] svg{max-width:580px;margin-left:auto;margin-right:auto}
@media(max-width:480px){body{padding:10px}.stage{padding:3px}.diagram text{font-size:22px}.frame[data-s="projected"] svg text{font-size:14px!important}.steps button{font-size:12px;padding:7px 9px}}
"""
    math_json=json.dumps(mathd,ensure_ascii=False)
    doc='<!doctype html><html lang="ko"><head><meta charset="utf-8"/><meta name="viewport" content="width=device-width,initial-scale=1"/><title>PCA 축과 투영 손실</title><style>'+css+'</style></head><body>'
    doc+='<p class="kicker">고급 선형대수</p><h1>투영면 밖 성분은 실제로 사라집니다</h1>'
    doc+='<div class="steps" role="group" aria-label="그림 상태 선택"><button type="button" data-s="axes" data-en="Axes and 3D view" aria-pressed="true">주성분 축과 3D 관점</button><button type="button" data-s="projected" data-en="Projection and distance change" aria-pressed="false">PC1 투영과 거리 변화</button></div>'
    doc+='<div class="stage"><div class="frame on" data-s="axes">'+scene+'</div><div class="frame" data-s="projected">'+projected+'</div></div>'
    doc+=f'<p class="note">3D 상태에서는 같은 (x,y)의 두 점이 z=0 평면에서 겹칩니다. 2D fixture의 EVR은 {evr*100:.1f}%이며 정보·레이블·거리 보존율로 읽지 않습니다.</p>'
    doc+='<script type="application/json" id="viz-math">'+math_json+'</script><script id="viz-math-js">'+MATH_JS+'if(typeof module!=="undefined")module.exports=VIZMATH;</script>'
    doc+='<script>(function(){var b=document.querySelectorAll(".steps button"),f=document.querySelectorAll(".frame");b.forEach(function(x){x.onclick=function(){b.forEach(function(y){y.setAttribute("aria-pressed",y===x?"true":"false")});f.forEach(function(y){y.classList.toggle("on",y.dataset.s===x.dataset.s)})}})})();</script></body></html>\n'
    (OUT/"pca-principal-axes-states.html").write_text(doc)


def low_rank_fixture():
    n=36;x=np.linspace(-3,3,n);X,Y=np.meshgrid(x,x)
    A=2*np.exp(-((X+1.1)**2+(Y+1.1)**2)/1.6)+1.4*np.exp(-((X-1.3)**2+(Y-1.)**2)/.5)+.35*(X+3)/6+.6*np.exp(-((X-1.4)**2+(Y+1.6)**2)/.35)
    A+=.045*np.random.default_rng(0).standard_normal((n,n));return A


def build_low_rank_recon():
    A=low_rank_fixture();U,S,Vt=np.linalg.svd(A,full_matrices=False);lo,hi=float(A.min()),float(A.max())
    mats={"original":A,"rank-1":U[:,:1]@np.diag(S[:1])@Vt[:1],"rank-3":U[:,:3]@np.diag(S[:3])@Vt[:3]}
    errs={k:float(np.linalg.norm(A-v)/np.linalg.norm(A)) for k,v in mats.items() if k!="original"}
    def draw(ax,state):
        # `imshow` embeds a tiny PNG in the SVG.  Enlarging that raster made
        # the full-rank state look like a broken thumbnail.  Contour polygons
        # keep the exact same 36x36 fixture and colour range, but remain crisp
        # at every lesson-pane width.
        M=mats[state]
        levels=np.linspace(lo,hi,6)
        ax.contourf(np.arange(36),np.arange(36),M,levels=levels,
                    colors=[P.PAPER,P.CREAM,P.PRIMARY_SOFT,P.PRIMARY,P.PRIMARY_DEEP],
                    antialiased=True)
        ax.contour(np.arange(36),np.arange(36),M,levels=levels[1:-1],
                   colors=P.FAINT,linewidths=.65)
        for t in (5.5,11.5,17.5,23.5,29.5):
            ax.axvline(t,color=P.HAIRLINE,lw=.55)
            ax.axhline(t,color=P.HAIRLINE,lw=.55)
        ax.set(xlim=(-.5,35.5),ylim=(35.5,-.5))
        ax.set_aspect("equal",adjustable="box")
        ax.set_xticks([0,11,23,35],labels=["1","12","24","36"])
        ax.set_yticks([0,11,23,35],labels=["1","12","24","36"])
        ax.tick_params(colors=P.MUTED,labelsize=12,length=0,pad=4)
        badge={"original":"36×36 원본 행렬 · full rank",
               "rank-1":"상위 특이값 1개 · rank 1",
               "rank-3":"상위 특이값 3개 · rank 3"}[state]
        ax.text(.03,.96,badge,transform=ax.transAxes,ha="left",va="top",
                color=P.INK,fontsize=13,fontweight="bold",
                bbox=dict(boxstyle="square,pad=.32",facecolor=P.PAPER,
                          edgecolor=P.FAINT,linewidth=1))
        ax.text(.5,1.025,"낮은 값  ←  같은 색 범위  →  높은 값",
                transform=ax.transAxes,ha="center",va="bottom",
                color=P.MUTED,fontsize=12,fontweight="bold")
        if state=="original":label="1,296개 · 모든 행렬값"
        elif state=="rank-1":label=f"73개 · 상대 오차 {errs[state]*100:.0f}%"
        else:label=f"219개 · 상대 오차 {errs[state]*100:.0f}%"
        ax.text(.5,-.09,label,transform=ax.transAxes,ha="center",va="top",
                color=P.ACCENT,fontsize=13,fontweight="bold")
        for s in ax.spines.values():s.set_color(P.FAINT)
    mathd=numeric({"m":36,"n":36,"k1":1,"k3":3,"e1":errs["rank-1"],"e3":errs["rank-3"]},[
      claim("s1","rank-1 저장량","VIZMATH.store(m,n,k1)","k1*(m+n)+k1",73,"73개"),
      claim("s3","rank-3 저장량","VIZMATH.store(m,n,k3)","k3*(m+n)+k3",219,"219개"),
      claim("e1","rank-1 상대오차","VIZMATH.val(e1)","e1",errs["rank-1"],False),
      claim("e3","rank-3 상대오차","VIZMATH.val(e3)","e3",errs["rank-3"],False)])
    out=OUT/"low-rank-reconstruction-states.html"
    write2d_mpl(str(out),title="저랭크 복원",purpose="동일 색척도에서 k별 오차와 정확 저장량 비교",h1="k를 늘리면 오차와 저장량이 함께 바뀝니다",
      states=[("original",L("원본 (전체 rank)","Original"),"36x36 원본 행렬",draw),
              ("rank-1",L("rank-1 근사","Rank-1 approximation"),"rank-1 복원 오차 37퍼센트 저장 73개",draw),
              ("rank-3",L("rank-3 근사","Rank-3 approximation"),"rank-3 복원 오차 6퍼센트 저장 219개",draw)],
      note="세 상태는 같은 값 범위와 색척도를 씁니다. 저장량은 Σ의 k개까지 포함한 k(m+n)+k입니다.",
      math=mathd,math_js=MATH_JS,seed="default_rng(0)",w=4.4,h=4.0)
    inject_low_rank_recon_mobile(out)


def svg_text(x,y,text,*,en="",cls="",anchor="middle"):
    return f'<text x="{x}" y="{y}" text-anchor="{anchor}" class="{cls}" data-en="{html.escape(en)}">{html.escape(text)}</text>'


def box(x,y,w,h,label,sub="",*,accent=False,en="",sub_en=""):
    col="var(--viz-primary)" if accent else "var(--viz-ink)"
    fill="var(--viz-primary-soft)" if accent else "var(--viz-paper)"
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="3" fill="{fill}" stroke="{col}" stroke-width="2"/>'
            +svg_text(x+w/2,y+h*.44,label,en=en,cls="bold")
            +(svg_text(x+w/2,y+h*.72,sub,en=sub_en,cls="small muted") if sub else ""))


def direct(viz_id,title,purpose,h1,states,note,mathd):
    css=_tokens_root()+_CSS+"""
.frame{display:none}.frame.on{display:block}.stage{padding:8px}.bold{font-weight:800;fill:var(--viz-ink)}
.small{font-size:12px}.muted{fill:var(--viz-muted)}svg text{font-family:var(--viz-font);font-size:15px;fill:var(--viz-ink)}
.primary{fill:var(--viz-primary);font-weight:800}.accent{fill:var(--viz-accent);font-weight:800}
@media(max-width:480px){
 body{padding:10px}.stage{padding:4px}
 svg text{font-size:22px}.small{font-size:18px}
 .steps button{font-size:12px;padding:7px 9px}
}
"""
    btns=""
    if len(states)>1:
        btns='<div class="steps" role="group" aria-label="figure state">'+''.join(
          f'<button type="button" data-s="{sid}" data-en="{html.escape(en)}" aria-pressed="{"true" if i==0 else "false"}">{html.escape(lab)}</button>'
          for i,(sid,lab,en,_aria,_svg) in enumerate(states))+'</div>'
    frames=''.join(f'<div class="frame{" on" if i==0 else ""}" data-s="{sid}"><svg viewBox="0 0 760 410" role="img" aria-label="{html.escape(aria)}">{svg}</svg></div>'
                   for i,(sid,_lab,_en,aria,svg) in enumerate(states))
    script="""<script>(function(){var b=document.querySelectorAll('.steps button'),f=document.querySelectorAll('.frame');b.forEach(function(x){x.onclick=function(){b.forEach(function(y){y.setAttribute('aria-pressed',y===x?'true':'false')});f.forEach(function(y){y.classList.toggle('on',y.dataset.s===x.dataset.s)})}})})();</script>""" if len(states)>1 else ""
    doc=f"""<!doctype html><html lang="ko"><head><meta charset="utf-8"/><meta name="viewport" content="width=device-width,initial-scale=1"/><title>{html.escape(title)}</title>
<!-- Purpose: {purpose} | Data: embedded deterministic fixture | Seed: n/a --><style>{css}</style></head><body>
<p class="kicker">고급 선형대수</p><h1>{html.escape(h1)}</h1>{btns}<div class="stage">{frames}</div><p class="note">{note}</p>
<script type="application/json" id="viz-math">{json.dumps(mathd,ensure_ascii=False)}</script><script id="viz-math-js">{MATH_JS}
if(typeof module!=="undefined")module.exports=VIZMATH;</script>{script}</body></html>\n"""
    (OUT/f"{viz_id}.html").write_text(doc)


def inject_low_rank_recon_mobile(path):
    """Add state-specific, non-scaled mobile metrics below the heatmap."""
    doc=path.read_text()
    panels={
      "original":'''<div class="recon-mobile-readout" data-en="Original matrix metrics">
<div class="recon-formula"><math aria-label="원본 행렬 A"><mi>A</mi><mo>∈</mo><msup><mi>R</mi><mrow><mn>36</mn><mo>×</mo><mn>36</mn></mrow></msup></math><span>공통 색척도</span></div>
<div class="recon-metrics"><div><small>저장량</small><strong>1,296개</strong></div><div><small>기준</small><strong>전체 rank</strong></div></div></div>''',
      "rank-1":'''<div class="recon-mobile-readout" data-en="Rank one reconstruction metrics">
<div class="recon-formula"><math aria-label="랭크 1 근사"><msub><mi>A</mi><mn>1</mn></msub><mo>=</mo><msub><mi>U</mi><mn>1</mn></msub><msub><mi>Σ</mi><mn>1</mn></msub><msubsup><mi>V</mi><mn>1</mn><mi>T</mi></msubsup></math><span>공통 색척도</span></div>
<div class="recon-metrics"><div><small>상대 오차</small><strong>37%</strong></div><div><small>저장량</small><strong>73개</strong></div></div></div>''',
      "rank-3":'''<div class="recon-mobile-readout" data-en="Rank three reconstruction metrics">
<div class="recon-formula"><math aria-label="랭크 3 근사"><msub><mi>A</mi><mn>3</mn></msub><mo>=</mo><msub><mi>U</mi><mn>3</mn></msub><msub><mi>Σ</mi><mn>3</mn></msub><msubsup><mi>V</mi><mn>3</mn><mi>T</mi></msubsup></math><span>공통 색척도</span></div>
<div class="recon-metrics"><div><small>상대 오차</small><strong>6%</strong></div><div><small>저장량</small><strong>219개</strong></div></div></div>''',
    }
    for sid,panel in panels.items():
      pat=rf'(<div class="frame(?: on)?" data-s="{re.escape(sid)}"><svg.*?</svg>)(</div>)'
      doc,count=re.subn(pat,lambda m:m.group(1)+panel+m.group(2),doc,count=1,flags=re.S)
      assert count==1,f"mobile readout injection failed: {sid}"
    css='''
.recon-mobile-readout{display:none}
@media(max-width:480px){
  .recon-mobile-readout{display:grid;gap:8px;margin-top:7px}
  .recon-formula{display:flex;align-items:center;justify-content:space-between;gap:8px;border:1px solid var(--viz-faint);background:var(--viz-cream);padding:8px;border-radius:3px;font-size:17px;font-weight:800}
  .recon-formula span{color:var(--viz-muted);font-size:11px;white-space:nowrap}
  .recon-metrics{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:7px}
  .recon-metrics>div{display:grid;gap:2px;border:2px solid var(--viz-primary);background:var(--viz-primary-soft);padding:8px;border-radius:3px;text-align:center}
  .recon-metrics small{color:var(--viz-muted);font-size:11px;font-weight:700}.recon-metrics strong{color:var(--viz-primary);font-size:18px;font-variant-numeric:tabular-nums}
}
'''
    doc=doc.replace('</style>',css+'</style>',1)
    path.write_text(doc)


def inject_low_rank_storage_mobile(path):
    """Replace the scaled horizontal board with readable stacked cards on phones."""
    doc=path.read_text()
    panel='''<div class="storage-mobile" role="img" aria-label="m과 n은 1000이고 k는 50일 때 원본 백만 개와 저랭크 100050개를 비교">
<div class="storage-fixture"><span data-en="matrix dimensions">m = n = 1000</span><span data-en="chosen rank">k = 50</span></div>
<div class="storage-card original-card"><div class="shape original-shape" aria-hidden="true"></div><div><small data-en="original matrix">원본 행렬</small><math aria-label="원본 행렬 A"><mi>A</mi><mo>∈</mo><msup><mi>R</mi><mrow><mn>1000</mn><mo>×</mo><mn>1000</mn></mrow></msup></math><strong>1,000,000개</strong></div></div>
<div class="storage-arrow" aria-hidden="true">↓</div><div class="storage-label" data-en="store three thin factors">얇은 인자 세 개를 저장</div>
<div class="factor-list">
  <div class="storage-card"><div class="shape tall-shape" aria-hidden="true"></div><div><math aria-label="U k"><msub><mi>U</mi><mi>k</mi></msub></math><small>1000 × 50</small><strong>50,000개</strong></div></div>
  <div class="storage-card"><div class="shape sigma-shape" aria-hidden="true"></div><div><math aria-label="Sigma k"><msub><mi>Σ</mi><mi>k</mi></msub></math><small data-en="diagonal entries">대각 50개</small><strong>50개</strong></div></div>
  <div class="storage-card"><div class="shape wide-shape" aria-hidden="true"></div><div><math aria-label="V k transpose"><msubsup><mi>V</mi><mi>k</mi><mi>T</mi></msubsup></math><small>50 × 1000</small><strong>50,000개</strong></div></div>
</div>
<div class="storage-sum"><small>50,000 + 50 + 50,000</small><strong>= 100,050개</strong></div>
<div class="storage-formula"><span data-en="exact formula">정확식</span><math aria-label="정확 저장량 k 곱하기 m 더하기 n 더하기 k"><mi>k</mi><mo>(</mo><mi>m</mi><mo>+</mo><mi>n</mi><mo>)</mo><mo>+</mo><mi>k</mi></math></div>
</div>'''
    needle='</svg></div></div><p class="note">'
    assert needle in doc,"storage mobile insertion anchor lost"
    doc=doc.replace(needle,'</svg>'+panel+'</div></div><p class="note">',1)
    css='''
.storage-mobile{display:none}
@media(max-width:480px){
  .stage>.frame>svg{display:none}.storage-mobile{display:grid;gap:8px}
  .storage-fixture{display:flex;justify-content:space-between;gap:8px;border:1px solid var(--viz-faint);background:var(--viz-cream);padding:8px;border-radius:3px;font-size:13px;font-weight:800;font-variant-numeric:tabular-nums}
  .storage-card{display:grid;grid-template-columns:82px minmax(0,1fr);gap:12px;align-items:center;border:1px solid var(--viz-faint);background:var(--viz-paper);padding:9px;border-radius:3px}
  .storage-card>div:last-child{display:grid;gap:2px;min-width:0}.storage-card math{font-size:18px;font-weight:800}.storage-card small{color:var(--viz-muted);font-size:12px}.storage-card strong{color:var(--viz-primary);font-size:18px;font-variant-numeric:tabular-nums}
  .original-card{border:2px solid var(--viz-ink)}.original-card strong{color:var(--viz-ink)}
  .shape{justify-self:center;border:2px solid var(--viz-primary);background:var(--viz-primary-soft);border-radius:3px}.original-shape{width:64px;height:64px;border-color:var(--viz-ink);background:var(--viz-paper)}.tall-shape{width:20px;height:64px}.sigma-shape{width:42px;height:42px}.wide-shape{width:64px;height:20px}
  .storage-arrow{text-align:center;color:var(--viz-primary);font-size:20px;font-weight:900;line-height:1}.storage-label{text-align:center;color:var(--viz-muted);font-size:12px;font-weight:800}
  .factor-list{display:grid;gap:7px}.storage-sum{display:grid;gap:2px;border:2px solid var(--viz-accent);background:var(--viz-accent-soft);padding:9px;border-radius:3px;text-align:center;font-variant-numeric:tabular-nums}.storage-sum small{color:var(--viz-muted);font-size:12px}.storage-sum strong{color:var(--viz-accent);font-size:20px}
  .storage-formula{display:flex;justify-content:center;gap:10px;align-items:center;border:1px solid var(--viz-faint);padding:8px;border-radius:3px;font-size:17px;font-weight:800}.storage-formula span{color:var(--viz-muted);font-size:12px}
}
'''
    doc=doc.replace('</style>',css+'</style>',1)
    path.write_text(doc)


def grid_svg(values,x,y,cell,rows,cols,highlight=None):
    out=[]
    for i in range(rows):
      for j in range(cols):
        on=highlight and highlight(i,j)
        fill="var(--viz-primary-soft)" if on else "var(--viz-paper)"
        stroke="var(--viz-primary)" if on else "var(--viz-faint)"
        out.append(f'<rect x="{x+j*cell}" y="{y+i*cell}" width="{cell}" height="{cell}" rx="2" fill="{fill}" stroke="{stroke}" stroke-width="2"/>')
        out.append(svg_text(x+(j+.5)*cell,y+(i+.62)*cell,str(values[i][j]),cls="bold" if on else ""))
    return "".join(out)


def build_svd_shape():
    # Preserve the legacy 2x2 fixture exactly and append a zero output row so
    # the same singular values can demonstrate a real R2 -> R3 reduced SVD.
    A=np.array([[2.,1.],[0.,1.2],[0.,0.]])
    U,s,Vt=np.linalg.svd(A,full_matrices=False)
    labels=[("after-vt","입력 축 정렬 — V^T","Input alignment"),
            ("after-sigma","방향별 전달 — Σ","Scale and shape"),
            ("after-u","출력 축 배치 — U","Output placement")]
    svgs=[]
    for idx,(sid,lab,en) in enumerate(labels):
      rows=[
        ("x ∈ ℝ²  (2×1)","input x in R2"),
        ("Vᵀ (2×2)","Vt 2x2"),
        ("z = Vᵀx ∈ ℝ²","z equals Vt x in R2"),
      ]
      if idx>=1:
        rows += [
          (f"Σᵣ (2×2)  diag({s[0]:.2f}, {s[1]:.2f})","reduced Sigma 2x2"),
          ("w = Σᵣz ∈ ℝ²","w equals Sigma z in R2"),
        ]
      if idx>=2:
        rows += [
          ("Uᵣ (3×2), 열 직교","reduced U 3x2 with orthonormal columns"),
          ("Ax = Uᵣw ∈ ℝ³","Ax equals U reduced w in R3"),
        ]
      n=len(rows); h=38; gap=(390-n*h)/(n+1); y=gap
      parts=['<defs><marker id="down" markerWidth="8" markerHeight="8" refX="4" refY="7" orient="auto"><path d="M0 0 L8 0 L4 8 z" fill="var(--viz-primary)"/></marker></defs>']
      for j,(txt,en_txt) in enumerate(rows):
        parts.append(box(95,y,570,h,txt,accent=j in (1,3,5),en=en_txt))
        if j<n-1:
          parts.append(f'<path d="M380 {y+h+2} V{y+h+gap-2}" stroke="var(--viz-primary)" stroke-width="3" marker-end="url(#down)"/>')
        y+=h+gap
      svgs.append((sid,lab,en,f"{lab}: R2 입력과 R3 출력 shape",''.join(parts)))
    mathd=numeric({"A":A.tolist(),"s1":float(s[0]),"s2":float(s[1]),"m":3,"n":2},[
      claim("s1","fixture 첫 특이값","VIZMATH.val(s1)","s1",float(s[0]),False),
      claim("s2","fixture 둘째 특이값","VIZMATH.val(s2)","s2",float(s[1]),False),
      claim("rows","출력 차원","VIZMATH.val(m)","Integer(m)",3,"3×2")])
    direct("svd-rotate-stretch-rotate-states","SVD 입력·출력 공간",purpose="회전 단정을 직교변환과 직사각 shape로 교정",
      h1="SVD는 서로 다른 입력·출력 공간을 잇습니다",states=svgs,
      note="reduced 표기만 사용합니다: (3×2)=(3×2)(2×2)(2×2). 각 상태는 앞 결과에 다음 factor를 누적해 곱합니다.",mathd=mathd)


def build_cov_grid():
    X=np.array([[2.,1.5],[3.,2.],[4.,4.],[5.,4.5],[6.,6.5],[7.,7.]])
    C=np.cov(X-X.mean(0),rowvar=False);lam=np.linalg.eigh(C)[0][::-1]
    def draw(ax,state):
      ax.set_xlim(0,7.2);ax.set_ylim(0,10.3);ax.axis("off")
      ax.text(1.55,9.7,"공분산 C",ha="center",fontsize=14,fontweight="bold",color=P.INK)
      for i in range(2):
        for j in range(2):
          x=.45+j*1.15;y=7.9-i*1.15
          on=i==j
          ax.add_patch(Rectangle((x,y),1.05,1.05,
            facecolor=P.PRIMARY_SOFT if on else P.ORANGE_SOFT,
            edgecolor=P.PRIMARY if on else P.ORANGE,linewidth=2))
          ax.text(x+.525,y+.62,f"{C[i,j]:.2f}",ha="center",va="center",
                  fontsize=13,fontweight="bold",color=P.INK)
      ax.annotate("",xy=(3.65,7.45),xytext=(2.95,7.45),
                  arrowprops=dict(arrowstyle="-|>",color=P.PRIMARY,lw=2.5))
      bars=ax.bar([4.65,6.05],lam,width=.82,color=[P.PRIMARY,P.ORANGE],
                  edgecolor=[P.PRIMARY_DEEP,P.ORANGE],linewidth=1.5)
      ax.axhline(0,xmin=.52,xmax=.98,color=P.FAINT,lw=1.2)
      ax.text(5.35,9.7,"주성분 방향의 분산",ha="center",fontsize=14,fontweight="bold",color=P.INK)
      for i,(bar,v) in enumerate(zip(bars,lam),1):
        ax.text(bar.get_x()+bar.get_width()/2,max(v+.22,.34),f"λ{i}={v:.3f}",
                ha="center",fontsize=13,fontweight="bold",
                color=P.PRIMARY if i==1 else P.ORANGE)
    mathd=numeric({"c00":float(C[0,0]),"c01":float(C[0,1]),"c11":float(C[1,1]),"l1":float(lam[0]),"l2":float(lam[1])},[
      claim("l1","PC1 분산","VIZMATH.val(l1)","l1",float(lam[0]),False),claim("l2","PC2 분산","VIZMATH.val(l2)","l2",float(lam[1]),False),
      claim("evr","PC1 EVR","VIZMATH.evr(l1,l2)","l1/(l1+l2)",float(lam[0]/lam.sum()),False)])
    write2d_mpl(str(OUT/"pca-covariance-eigen.html"),title="공분산에서 주성분 분산으로",
      purpose="공분산 숫자 격자와 고유값 막대 높이 연결",h1="고유값은 주성분 방향의 분산입니다",
      states=[("grid",L("공분산 → 고유값","Covariance to eigenvalues"),"공분산 격자와 같은 선형 눈금의 두 고유값 막대",draw)],
      note="두 막대는 같은 선형 눈금을 씁니다. λ₂는 거의 보이지 않지만 숫자 라벨로 정확한 값을 함께 읽습니다.",
      math=mathd,math_js=MATH_JS,w=5.8,h=4.0)


def build_storage():
    parts=[svg_text(380,45,"m = n = 1000 · k = 50",en="m equals n equals 1000; k equals 50",cls="bold"),
           box(35,95,220,220,"원본 A","1000×1000 = 1,000,000",en="original A",sub_en="one million"),
           svg_text(300,210,"≈",cls="bold"),
           box(340,95,48,220,"Uₖ","50,000",accent=True,en="Uk",sub_en="50000"),
           box(420,95,90,48,"Σₖ","50",accent=True,en="Sigmak",sub_en="50"),
           box(545,95,170,48,"Vₖᵀ","50,000",accent=True,en="Vkt",sub_en="50000"),
           svg_text(527,355,"50,000 + 50 + 50,000 = 100,050",en="total 100050",cls="accent")]
    mathd=numeric({"m":1000,"n":1000,"k":50},[
      claim("original","원본 저장량","m*n","m*n",1000000,"1,000,000"),
      claim("u","U_k 저장량","m*k","m*k",50000,"50,000"),
      claim("sigma","Sigma_k 저장량","k","k",50,"50개"),
      claim("v","V_k^T 저장량","k*n","k*n",50000,"50,000"),
      claim("total","정확 저장량","VIZMATH.store(m,n,k)","k*(m+n)+k",100050,"100,050")])
    out=OUT/"low-rank-storage-blocks.html"
    direct("low-rank-storage-blocks","저랭크 정확 저장량","Sigma 대각 k개를 포함한 비용 구조","세 조각의 숫자를 모두 더해야 합니다",
      [("blocks","정확한 저장량","Exact storage","원본 백만 개와 저랭크 100050개 비교",''.join(parts))],
      "정확식은 <math><mi>k</mi><mo>(</mo><mi>m</mi><mo>+</mo><mi>n</mi><mo>)</mo><mo>+</mo><mi>k</mi></math>입니다. <math><mi>k</mi><mo>(</mo><mi>m</mi><mo>+</mo><mi>n</mi><mo>)</mo></math>은 큰 규모에서만 쓰는 근사 스케일입니다.",mathd)
    inject_low_rank_storage_mobile(out)


def build_chapter_map():
    names=[("기저","좌표 기준"),("고유벡터","같은 직선"),("SVD","두 공간 연결"),("PCA","분산 축 투영"),("저랭크","상위 k 근사")]
    parts=[];ys=[30,98,166,234,302]
    for i,((a,b),y) in enumerate(zip(names,ys)):
      parts.append(box(35,y,230,50,a,b,accent=i in (2,3,4),en=["basis","eigenvector","SVD","PCA","low-rank"][i]))
      if i<4:parts.append(f'<path d="M150 {y+52} V{ys[i+1]-4}" stroke="var(--viz-ink)" stroke-width="2"/>')
    apps=[("그래프 분할","고유벡터",92),("추천 잠재요인","SVD",184),("LoRA 업데이트","저랭크",276)]
    for a,b,y in apps:parts.append(box(475,y,240,58,a,b,accent=True,en=a))
    for y1,y2 in [(123,121),(191,213),(327,305)]:parts.append(f'<path d="M270 {y1} C350 {y1},390 {y2},470 {y2}" fill="none" stroke="var(--viz-primary)" stroke-width="2.5"/>')
    mathd=numeric({"tools":5,"apps":3},[claim("tools","수학 도구 수","VIZMATH.val(tools)","Integer(tools)",5,False),claim("apps","응용 수","VIZMATH.val(apps)","Integer(apps)",3,False)])
    direct("chapter-flow-map","7장 구조도","다섯 도구와 세 응용의 의존 관계","다섯 도구가 세 AI 응용으로 이어집니다",
      [("map","장 구조도","Chapter map","기저에서 저랭크까지와 세 응용 연결",''.join(parts))],
      "화살표는 교육 흐름과 직접 재사용 관계를 나타내며 수학적 선후가 하나뿐이라는 뜻은 아닙니다.",mathd)


R=np.array([[5.,5.,1.,1.],[4.,5.,2.,1.],[1.,1.,5.,4.]])
def build_recsys():
    U,S,Vt=np.linalg.svd(R,full_matrices=False);Pmat=U[:,:2]*S[:2];Q=Vt[:2];Rhat=Pmat@Q
    ratings=grid_svg([[f"{x:.0f}" for x in row] for row in R],230,95,72,3,4,lambda i,j:i==0 and j==2)
    ratings+=svg_text(374,75,"관측 평점 행렬 R",en="observed ratings R",cls="bold")
    ratings+=svg_text(374,340,"u1–C = 1은 이미 입력에서 본 관측값",en="u1-C is already observed",cls="accent")
    factors=grid_svg([[f"{x:.2f}" for x in row] for row in Pmat],30,105,62,3,2,lambda i,j:i==0)
    factors+=svg_text(92,85,"P (3×2)",en="P 3x2",cls="bold")+svg_text(185,210,"×",cls="bold")
    factors+=grid_svg([[f"{x:.2f}" for x in row] for row in Q],220,135,62,2,4,lambda i,j:j==2)
    factors+=svg_text(344,115,"Qᵀ (2×4)",en="Qt 2x4",cls="bold")+svg_text(495,210,"≈",cls="bold")
    factors+=box(535,145,180,100,"u1–C 재구성 1.18","관측 1점의 rank-2 복원",accent=True,en="u1-C reconstruction 1.18",sub_en="rank-2 reconstruction")
    factors+=svg_text(380,350,"미관측 예측 성능은 holdout 칸으로 따로 검증",en="validate on held-out entries",cls="accent")
    states=[("ratings","관측 평점 행렬 R","Observed ratings","관측 u1-C=1이 강조된 평점 행렬",ratings),
            ("factors","관측값의 rank-2 재구성","Rank-2 reconstruction","P와 Q의 곱으로 관측 u1-C를 1.18로 재구성",factors)]
    mathd=numeric({"score":float(Rhat[0,2]),"observed":float(R[0,2])},[
      claim("score","u1-C rank-2 재구성","VIZMATH.val(score)","score",float(Rhat[0,2]),False),
      claim("observed","u1-C 관측값","VIZMATH.val(observed)","observed",1,"관측 1점")])
    direct("recsys-latent-factors-states","추천 잠재요인","관측 재구성과 미관측 예측을 분리","1.18은 추천 예측이 아니라 관측값 재구성입니다",states,
      "추천 일반화는 학습에서 가린 칸의 RMSE·Recall@K·NDCG 같은 지표로 검증합니다.",mathd)


def build_spectral():
    edges_a=[(0,1),(0,2),(0,3),(1,2),(1,3),(2,3)];edges_b=[(4,5),(4,6),(4,7),(5,6),(5,7),(6,7)];W=np.zeros((8,8))
    for i,j in edges_a+edges_b+[(3,4)]:W[i,j]=W[j,i]=1
    Lm=np.diag(W.sum(1))-W;fv=np.linalg.eigh(Lm)[1][:,1]
    if fv[0]>0:fv=-fv
    pos=[(120,205),(200,120),(200,290),(285,205),(475,205),(560,120),(560,290),(640,205)]
    parts=[]
    for i,j in edges_a+edges_b+[(3,4)]:
      dash=' stroke-dasharray="6 4"' if (i,j)==(3,4) else ""
      parts.append(f'<line x1="{pos[i][0]}" y1="{pos[i][1]}" x2="{pos[j][0]}" y2="{pos[j][1]}" stroke="var(--viz-faint)" stroke-width="2"{dash}/>')
    for i,(x,y) in enumerate(pos):
      col="var(--viz-primary)" if fv[i]<0 else "var(--viz-orange)"
      fill="var(--viz-primary-soft)" if fv[i]<0 else "var(--viz-orange-soft)"
      parts.append(f'<rect x="{x-23}" y="{y-23}" width="46" height="46" rx="3" fill="{fill}" stroke="{col}" stroke-width="2.5"/>')
      parts.append(svg_text(x,y+5,str(i+1),cls="bold"));parts.append(svg_text(x,y+45,f"{fv[i]:+.2f}",cls="primary" if fv[i]<0 else "bold"))
    parts.append(svg_text(380,55,"Fiedler vector의 부호가 두 커뮤니티를 가릅니다",en="Fiedler signs split communities",cls="bold"))
    parts.append(svg_text(380,375,"전체 부호를 뒤집어도 같은 분할입니다",en="global sign flip gives same split",cls="accent"))
    mathd=numeric({"f":[float(x) for x in fv]},[
      claim("left","왼쪽 대표 성분","VIZMATH.val(f[0])","f[0]",float(fv[0]),False),
      claim("right","오른쪽 대표 성분","VIZMATH.val(f[7])","f[7]",float(fv[7]),False)])
    direct("spectral-fiedler-graph","Fiedler vector 그래프 좌표","그래프 흐름과 부호 임의성 동시 노출","노드별 새 좌표의 부호로 연결 덩어리를 읽습니다",
      [("split","그래프 분할","Graph split","8개 노드 Fiedler 성분과 두 커뮤니티",''.join(parts))],
      "고유벡터 전체에 −1을 곱해도 분할은 같습니다. 부호의 절대 의미가 아니라 같은 쪽인지가 중요합니다.",mathd)


BUILDERS={
 "basis-change-states":build_basis_change,"basis-coordinates-path":build_basis_path,
 "eigenvector-direction-states":build_eigen_direction,"eigen-scale-arrows":build_eigen_scale,
 "svd-rotate-stretch-rotate-states":build_svd_shape,"singular-value-ranking":build_singular_ranking,
 "pca-principal-axes-states":build_pca_axes,"pca-covariance-eigen":build_cov_grid,
 "low-rank-reconstruction-states":build_low_rank_recon,"low-rank-storage-blocks":build_storage,
 "chapter-flow-map":build_chapter_map,"recsys-latent-factors-states":build_recsys,
 "spectral-fiedler-graph":build_spectral,
}

if __name__=="__main__":
    ids=sys.argv[1:] or list(BUILDERS)+["basis-span-dimension-states","svd-factor-matrix-board","lora-update-factor-blocks"]
    followup_ids={"basis-span-dimension-states","svd-rotate-stretch-rotate-states",
                  "svd-factor-matrix-board","pca-principal-axes-states",
                  "recsys-latent-factors-states","lora-update-factor-blocks"}
    followup=None
    for viz_id in ids:
      if viz_id in followup_ids:
        if followup is None:
          import importlib.util
          spec=importlib.util.spec_from_file_location("chapter7_followup",HERE/"followup-code-viz.py")
          followup=importlib.util.module_from_spec(spec);spec.loader.exec_module(followup)
        followup.BUILDERS[viz_id]()
      else:
        BUILDERS[viz_id]()
