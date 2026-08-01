#!/usr/bin/env python3
"""Chapter 3 v3.1 visualization builder.

Legacy fixtures and state names come from index.json.  Numeric plots and 3D
surfaces use matplotlib -> tokenised SVG (path C), while free-layout
computation diagrams use SVG (path A).  Output is deterministic and runs in the
product's strict srcdoc CSP without eval, WebGL, or a bundled plotting runtime.
"""
from __future__ import annotations

import html
import json
import math
import re
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = Path(__file__).resolve().parents[6]
OUT = HERE.parent
sys.path.insert(0, str(ROOT / "tools" / "viz"))

from mplsvg import L, P, write2d_mpl  # noqa: E402
from svgkit import _CSS, _tokens_root  # noqa: E402

INDEX = json.loads((OUT / "index.json").read_text())
VISIBLE = {
    "function-machine", "ai-common-functions", "network-as-functions",
    "activation-necessity-states", "derivative-tangent-2d", "tangent-plane-3d",
    "derivative-zero-minimum", "chain-rule-relay-states", "mlp-as-composition",
    "partial-slice-3d", "gradient-direction-states", "jacobian-fill-states",
    "jacobian-chain-shapes-states", "hessian-surfaces-states",
    "secant-h-shrink-states", "fd-error-ushape-states", "gradcheck-vs-backprop",
    "forward-backward-flow-states", "backprop-graph-steps-states",
    "backprop-one-pass-states", "training-loop-cycle",
}
SURFACE_IDS = {
    "tangent-plane-3d", "partial-slice-3d", "derivative-zero-minimum",
    "hessian-surfaces-states",
}


ROTATION_JS = r"""(function(){
  'use strict';
  var NS='http://www.w3.org/2000/svg';
  var VIZ_ID=__VIZ_ID__;
  var START_AZIMUTH=-48*Math.PI/180;
  var ELEVATION=24*Math.PI/180;
  var TURN_MS=20000;
  var scene=document.getElementById('rotation-stage');
  var play=document.getElementById('rotation-play');
  var resetButton=document.getElementById('rotation-reset');
  var status=document.getElementById('rotation-status');
  var story=document.getElementById('scene-story');
  var stateButtons=document.querySelectorAll('.steps button[data-s]');
  var layers={floor:document.getElementById('layer-floor'),surface:document.getElementById('layer-surface'),
              mesh:document.getElementById('layer-mesh'),focus:document.getElementById('layer-focus'),
              axes:document.getElementById('layer-axes'),labels:document.getElementById('layer-labels')};
  var objects=[],surfaceCells=[],stateSceneAnchor=null,raf=0,running=false,lastTimestamp=null,elapsed=0;
  var currentAzimuth=START_AZIMUTH,currentState='';

  function svgNode(tag,attrs,parent){
    var n=document.createElementNS(NS,tag); Object.keys(attrs||{}).forEach(function(k){n.setAttribute(k,attrs[k]);});
    (parent||scene).appendChild(n); return n;
  }
  function clearLayers(){Object.keys(layers).forEach(function(k){layers[k].replaceChildren();});objects=[];surfaceCells=[];}
  function path(points,cls,layer){
    var n=svgNode('path',{'class':cls,'vector-effect':'non-scaling-stroke'},layers[layer]);
    var o={kind:'path',node:n,points:points};objects.push(o);return o;
  }
  function polygon(points,cls,layer,isSurface){
    var n=svgNode('polygon',{'class':cls,'vector-effect':'non-scaling-stroke'},layers[layer]);
    var o={kind:'polygon',node:n,points:points};objects.push(o);if(isSurface)surfaceCells.push(o);return o;
  }
  function point(p,cls,r,layer){
    var n=svgNode('circle',{'class':cls,r:r,'vector-effect':'non-scaling-stroke'},layers[layer]);
    var o={kind:'point',node:n,point:p};objects.push(o);return o;
  }
  function textAt(p,label,cls,dx,dy){
    var n=svgNode('text',{'class':cls,dx:dx||0,dy:dy||0},layers.labels);n.textContent=label;
    var o={kind:'text',node:n,point:p};objects.push(o);return o;
  }
  function curve(fn,from,to,count,cls,layer){
    var pts=[];for(var i=0;i<count;i++){var t=from+(to-from)*i/(count-1);pts.push(fn(t));}
    return path(pts,cls,layer);
  }
  function activeButton(){return document.querySelector('.steps button[data-s][aria-pressed="true"]');}
  function activeState(){var b=activeButton();return b?b.dataset.s:stateButtons[0].dataset.s;}
  function config(state){
    if(VIZ_ID==='tangent-plane-3d'){
      return state==='zoom' ? {xr:[.35,.85],yr:[.15,.65],zr:[.2,.95],kind:'tangent',n:23}
                            : {xr:[-2,2],yr:[-2,2],zr:[-1.5,1.5],kind:'tangent',n:25};
    }
    if(VIZ_ID==='partial-slice-3d') return {xr:[-2,2],yr:[-2,2],zr:[0,8],kind:'partial',n:25};
    if(VIZ_ID==='derivative-zero-minimum') return {xr:[-2,2],yr:[-2,2],zr:[0,4],kind:'minimum',n:25};
    return {xr:[-2,2],yr:[-2,2],zr:[-8,8],kind:'hessian',n:25};
  }
  function surfaceZ(c,state,x,y){
    if(c.kind==='tangent') return Math.sin(1.2*x)*Math.cos(1.2*y);
    if(c.kind==='partial') return x*x+y*y;
    if(c.kind==='minimum') return .6*x*x+.4*y*y;
    if(state==='bowl') return x*x+y*y;
    if(state==='dome') return -(x*x+y*y);
    return x*x-y*y;
  }
  function normal(value,range){return 2*(value-range[0])/(range[1]-range[0])-1;}
  function projector(c,azimuth){
    var ca=Math.cos(azimuth),sa=Math.sin(azimuth),ce=Math.cos(ELEVATION),se=Math.sin(ELEVATION);
    return function(p){
      var x=normal(p[0],c.xr),y=normal(p[1],c.yr),z=.80*normal(p[2],c.zr);
      var horizontal=ca*x-sa*y,depth=sa*x+ca*y;
      var vertical=-se*depth+ce*z,cameraDepth=ce*depth+se*z;
      var perspective=1/(1+.13*cameraDepth);
      return [370+202*horizontal*perspective,242-166*vertical*perspective,cameraDepth];
    };
  }
  function pathData(points,project){return points.map(function(p,i){var q=project(p);return(i?'L':'M')+q[0].toFixed(2)+' '+q[1].toFixed(2);}).join(' ');}
  function pointData(points,project){return points.map(function(p){var q=project(p);return q[0].toFixed(2)+','+q[1].toFixed(2);}).join(' ');}
  function ticks(range){
    var span=range[1]-range[0],step=span<=1?.2:(span<=4?1:(span<=8?2:4)),out=[];
    var first=Math.ceil(range[0]/step)*step;for(var v=first;v<=range[1]+1e-9;v+=step)out.push(Number(v.toFixed(8)));return out;
  }
  function addAxes(c){
    var z=c.zr[0],xt=ticks(c.xr),yt=ticks(c.yr),zt=ticks(c.zr),dx=.035*(c.xr[1]-c.xr[0]),dy=.035*(c.yr[1]-c.yr[0]);
    var floor=[[c.xr[0],c.yr[0],z],[c.xr[1],c.yr[0],z],[c.xr[1],c.yr[1],z],[c.xr[0],c.yr[1],z]];
    polygon(floor,'floor-plane','floor',false);
    xt.forEach(function(x){path([[x,c.yr[0],z],[x,c.yr[1],z]],'floor-grid','floor');});
    yt.forEach(function(y){path([[c.xr[0],y,z],[c.xr[1],y,z]],'floor-grid','floor');});
    path([[c.xr[0],c.yr[0],z],[c.xr[1],c.yr[0],z]],'axis-line','axes');
    path([[c.xr[0],c.yr[0],z],[c.xr[0],c.yr[1],z]],'axis-line','axes');
    path([[c.xr[0],c.yr[0],z],[c.xr[0],c.yr[0],c.zr[1]]],'axis-line','axes');
    xt.forEach(function(x,i){path([[x,c.yr[0]-dy,z],[x,c.yr[0]+dy,z]],'axis-tick','axes');if(i)textAt([x,c.yr[0]-2*dy,z],String(x),'tick-label',0,14);});
    yt.forEach(function(y,i){path([[c.xr[0]-dx,y,z],[c.xr[0]+dx,y,z]],'axis-tick','axes');if(i)textAt([c.xr[0]-2*dx,y,z],String(y),'tick-label',-4,4);});
    zt.forEach(function(v){path([[c.xr[0]-dx,c.yr[0],v],[c.xr[0]+dx,c.yr[0],v]],'axis-tick','axes');textAt([c.xr[0]-2*dx,c.yr[0],v],String(v),'tick-label',-6,4);});
    textAt([c.xr[1],c.yr[0],z],'x','axis-label',9,5);textAt([c.xr[0],c.yr[1],z],'y','axis-label',7,-8);
    textAt([c.xr[0],c.yr[0],c.zr[1]],'f(x,y)','axis-label',8,-8);
  }
  function addContours(c,state){
    var z=c.zr[0],levels=[];
    if(c.kind==='partial')levels=[1,2,3,4,6];
    else if(c.kind==='minimum')levels=[.5,1,2,3];
    else if(c.kind==='hessian'&&state!=='saddle')levels=[1,2,4,6];
    levels.forEach(function(level){
      var pts=[];for(var i=0;i<=96;i++){var a=2*Math.PI*i/96,rx,ry;
        if(c.kind==='minimum'){rx=Math.sqrt(level/.6);ry=Math.sqrt(level/.4);}else{rx=Math.sqrt(level);ry=Math.sqrt(level);}
        var x=rx*Math.cos(a),y=ry*Math.sin(a);if(x>=c.xr[0]&&x<=c.xr[1]&&y>=c.yr[0]&&y<=c.yr[1])pts.push([x,y,z]);
      }if(pts.length>2)path(pts,'floor-contour','floor');
    });
  }
  function addSurface(c,state){
    var n=c.n,xs=[],ys=[],i,j;for(i=0;i<n;i++){xs.push(c.xr[0]+(c.xr[1]-c.xr[0])*i/(n-1));ys.push(c.yr[0]+(c.yr[1]-c.yr[0])*i/(n-1));}
    for(j=0;j<n-1;j++)for(i=0;i<n-1;i++){
      polygon([[xs[i],ys[j],surfaceZ(c,state,xs[i],ys[j])],[xs[i+1],ys[j],surfaceZ(c,state,xs[i+1],ys[j])],
               [xs[i+1],ys[j+1],surfaceZ(c,state,xs[i+1],ys[j+1])],[xs[i],ys[j+1],surfaceZ(c,state,xs[i],ys[j+1])]],
              c.kind==='tangent'?'surface-cell tangent':'surface-cell','surface',true);
    }
    for(j=0;j<n;j+=3)path(xs.map(function(x){return[x,ys[j],surfaceZ(c,state,x,ys[j])];}),'surface-wire','mesh');
    for(i=0;i<n;i+=3)path(ys.map(function(y){return[xs[i],y,surfaceZ(c,state,xs[i],y)];}),'surface-wire','mesh');
  }
  function addHighlights(c,state){
    if(c.kind==='tangent'){
      var x=.6,y=.4,z=surfaceZ(c,state,x,y),fx=1.2*Math.cos(1.2*x)*Math.cos(1.2*y),fy=-1.2*Math.sin(1.2*x)*Math.sin(1.2*y),d=state==='zoom'?.25:.55;
      function tp(a,b){return[a,b,z+fx*(a-x)+fy*(b-y)];}
      polygon([tp(x-d,y-d),tp(x+d,y-d),tp(x+d,y+d),tp(x-d,y+d)],'focus-plane primary','focus',false);
      path([[x,y,c.zr[0]],[x,y,z]],'guide-line','focus');point([x,y,z],'focus-point',5.5,'focus');
      textAt([x,y,z],'접점 P','focus-label',9,-10);
    }else if(c.kind==='partial'){
      var px=1.5,py=1,pz=3.25;
      if(state==='x-slice'){
        polygon([[c.xr[0],py,c.zr[0]],[c.xr[1],py,c.zr[0]],[c.xr[1],py,c.zr[1]],[c.xr[0],py,c.zr[1]]],'slice-plane orange','focus',false);
        curve(function(t){return[t,py,t*t+1];},-2,2,101,'slice-curve orange','focus');
        path([[.95,py,pz+3*(.95-px)],[2,py,pz+3*(2-px)]],'tangent-line','focus');
      }else{
        polygon([[px,c.yr[0],c.zr[0]],[px,c.yr[1],c.zr[0]],[px,c.yr[1],c.zr[1]],[px,c.yr[0],c.zr[1]]],'slice-plane primary','focus',false);
        curve(function(t){return[px,t,px*px+t*t];},-2,2,101,'slice-curve primary','focus');
        path([[px,.45,pz+2*(.45-py)],[px,1.55,pz+2*(1.55-py)]],'tangent-line','focus');
      }
      path([[px,py,0],[px,py,pz]],'guide-line','focus');point([px,py,pz],'focus-point',5.5,'focus');textAt([px,py,pz],'P','focus-label',8,-10);
    }else if(c.kind==='minimum'){
      if(state==='slope'){
        var mx=1.1,my=.8,mz=.982,d=.48;function mp(a,b){return[a,b,mz+1.32*(a-mx)+.64*(b-my)];}
        polygon([mp(mx-d,my-d),mp(mx+d,my-d),mp(mx+d,my+d),mp(mx-d,my+d)],'focus-plane orange','focus',false);
        path([[mx,my,0],[mx,my,mz]],'guide-line','focus');point([mx,my,mz],'focus-point',5.5,'focus');textAt([mx,my,mz],'기울기 ≠ 0','focus-label',8,-10);
      }else{
        polygon([[-.6,-.6,0],[.6,-.6,0],[.6,.6,0],[-.6,.6,0]],'focus-plane primary','focus',false);
        point([0,0,0],'focus-point',6,'focus');textAt([0,0,0],'기울기 = 0','focus-label',9,-11);
      }
    }else{
      curve(function(t){return[t,0,state==='dome'?-t*t:t*t];},-2,2,101,'section-line x-section','focus');
      curve(function(t){return[0,t,state==='bowl'?t*t:-t*t];},-2,2,101,'section-line y-section','focus');
      point([0,0,0],'focus-point',5.5,'focus');
      var sx=state==='dome'?'λx < 0':'λx > 0',sy=state==='bowl'?'λy > 0':'λy < 0';
      textAt([1.35,0,surfaceZ(c,state,1.35,0)],sx,'sign-label x-sign',8,-8);
      textAt([0,1.35,surfaceZ(c,state,0,1.35)],sy,'sign-label y-sign',8,-8);
    }
  }
  function buildState(state){
    clearLayers();currentState=state;var c=config(state);addAxes(c);addContours(c,state);addSurface(c,state);addHighlights(c,state);stateSceneAnchor=surfaceCells[0].node;
    scene.setAttribute('aria-label',activeButton().getAttribute('data-alt'));
    story.textContent=activeButton().getAttribute('data-story');projectScene(START_AZIMUTH);
  }
  function projectScene(azimuth){
    var c=config(currentState),project=projector(c,azimuth);
    surfaceCells.forEach(function(o){o.depth=o.points.reduce(function(sum,p){return sum+project(p)[2];},0)/o.points.length;});
    surfaceCells.sort(function(a,b){return b.depth-a.depth;}).forEach(function(o){layers.surface.appendChild(o.node);});
    objects.forEach(function(o){
      if(o.kind==='path')o.node.setAttribute('d',pathData(o.points,project));
      else if(o.kind==='polygon')o.node.setAttribute('points',pointData(o.points,project));
      else{var q=project(o.point);o.node.setAttribute(o.kind==='point'?'cx':'x',q[0].toFixed(2));o.node.setAttribute(o.kind==='point'?'cy':'y',q[1].toFixed(2));}
    });
    currentAzimuth=azimuth;scene.setAttribute('data-azimuth',azimuth.toFixed(8));scene.setAttribute('data-state',currentState);
  }
  function setRunning(value,message){
    running=value;scene.setAttribute('data-running',value?'true':'false');play.setAttribute('aria-pressed',value?'true':'false');
    play.textContent=value?'Ⅱ':'▶';play.setAttribute('aria-label',value?'3D 회전 일시정지':'3D 회전 재생');
    play.setAttribute('title',value?'3D 회전 일시정지':'3D 회전 재생');if(message)status.textContent=message;
  }
  function pause(message){if(raf)cancelAnimationFrame(raf);raf=0;lastTimestamp=null;setRunning(false,message);}
  function reset(message){pause(message||'원래 보기로 돌아왔습니다.');elapsed=0;projectScene(START_AZIMUTH);}
  function frame(timestamp){
    if(!running)return;if(lastTimestamp===null)lastTimestamp=timestamp;else elapsed+=timestamp-lastTimestamp;lastTimestamp=timestamp;
    var progress=Math.min(elapsed/TURN_MS,1);projectScene(START_AZIMUTH+2*Math.PI*progress);
    if(progress<1)raf=requestAnimationFrame(frame);else{elapsed=0;lastTimestamp=null;projectScene(START_AZIMUTH);setRunning(false,'한 바퀴 회전이 끝나 원래 보기에서 정지했습니다.');raf=0;}
  }
  play.addEventListener('click',function(){
    if(running){pause('현재 각도에서 일시정지했습니다.');return;}
    setRunning(true,'현재 각도에서 회전을 이어갑니다.');raf=requestAnimationFrame(frame);
  });
  resetButton.addEventListener('click',function(){reset('원래 보기로 돌아왔습니다.');});
  stateButtons.forEach(function(button){button.addEventListener('click',function(){
    stateButtons.forEach(function(other){other.setAttribute('aria-pressed',other===button?'true':'false');});
    pause('선택한 상태의 원래 보기입니다.');elapsed=0;buildState(button.dataset.s);
  });});
  window.addEventListener('pagehide',function(){pause('');});
  buildState(activeState());setRunning(false,'선택한 상태의 원래 보기입니다.');
  window.__VIZ_ROTATION_TEST__={scene:scene,play:play,reset:resetButton,getState:function(){return{state:currentState,azimuth:currentAzimuth,running:running,elapsed:elapsed,sameSceneNode:stateSceneAnchor===surfaceCells[0].node,nodeCount:objects.length};}};
})();"""


def legacy_states(viz_id):
    item = next(x for x in INDEX["items"] if x["id"] == viz_id)
    if "frames" in item:
        return [(s["id"], s["label"], s["alt"]) for s in item["frames"]["states"]]
    # Idempotent rebuild after index migration: recover state contract from HTML.
    src=(OUT/f"{viz_id}.html").read_text()
    buttons=dict(re.findall(r'<button[^>]*data-s="([^"]+)"[^>]*>([^<]+)</button>',src))
    frames=re.findall(r'<div class="frame[^"]*" data-s="([^"]+)">\s*<svg[^>]*aria-label="([^"]*)"',src)
    if frames:
        return [(sid,html.unescape(buttons.get(sid,sid)),html.unescape(alt)) for sid,alt in frames]
    raise RuntimeError(f"state metadata unavailable: {viz_id}")


MATH_JS = r"""var VIZMATH=(function(){
function affine(a,x,b){return a*x+b;}
function mul(a,b){return a*b;}
function derivativeSquare(x){return 2*x;}
function secantSquare(x,h){return ((x+h)*(x+h)-x*x)/h;}
function softmax(z,i){var e=z.map(Math.exp),s=e.reduce(function(a,b){return a+b},0);return e[i]/s;}
function gradientBowl(x,y){return [2*x,2*y];}
function quadBowl(ax,x,ay,y){return ax*x*x+ay*y*y;}
function networkScore(x1,x2){return 4*x2-4*Math.abs(x1)+0.4;}
function tangentSurface(x,y){return Math.sin(1.2*x)*Math.cos(1.2*y);}
function slope3(w1,w2,w3){var t=[0,0,0];for(var i=0;i<3;i++)for(var j=0;j<3;j++)t[j]+=w3[i]*w2[i][j];return t[0]*w1[0]+t[1]*w1[1]+t[2]*w1[2];}
function backpropW1(x,w2){return x*w2;}
function rowsCols(m,n){return [m,n];}
return {affine:affine,mul:mul,derivativeSquare:derivativeSquare,secantSquare:secantSquare,
softmax:softmax,gradientBowl:gradientBowl,quadBowl:quadBowl,slope3:slope3,
networkScore:networkScore,tangentSurface:tangentSurface,
backpropW1:backpropW1,rowsCols:rowsCols};})();"""


def math_decl(viz_id):
    """Claims name a number learners actually see and rederive it from definition."""
    specs={
      "function-machine": ({"a":2,"x":3,"b":1}, [("output-3","3을 넣은 출력","VIZMATH.affine(a,x,b)","a*x+b",7,"출력 7")]),
      "ai-common-functions": ({"z":[2,1,.1],"i":0}, [("softmax-a","첫 softmax 확률","VIZMATH.softmax(z,i)","exp(z[i])/sum(exp(v) for v in z)",0.6590011388859679,"0.66")]),
      "activation-necessity-states": ({"w1":[1,1,1],"w2":[[.6,.5,-.4],[-.7,.6,.5],[.4,-.3,.8]],"w3":[.9,-1,.7]}, [("linear-slope","세 선형층의 유효 기울기","VIZMATH.slope3(w1,w2,w3)","(Matrix([w3])*Matrix(w2)*Matrix(w1))[0]",.86,"0.86")]),
      "network-as-functions": ({"x1":.5,"x2":.4}, [("mlp-boundary","고정 MLP 경계 점의 logit","VIZMATH.networkScore(x1,x2)","4*x2-4*Abs(x1)+Rational(2,5)",0,False)]),
      "derivative-tangent-2d": ({"x":1.5}, [("slope","f(x)=x²-1의 접선 기울기","VIZMATH.derivativeSquare(x)","diff(symbols('t')**2-1,symbols('t')).subs(symbols('t'),x)",3,"기울기 +3")]),
      "gradient-direction-states": ({"x":1.5,"y":1}, [("gradient","x²+y²의 gradient","VIZMATH.gradientBowl(x,y)","[diff(symbols('x')**2+symbols('y')**2,symbols('x')).subs({symbols('x'):x,symbols('y'):y}),diff(symbols('x')**2+symbols('y')**2,symbols('y')).subs({symbols('x'):x,symbols('y'):y})]",[3,2],False)]),
      "secant-h-shrink-states": ({"x":1,"h":.05}, [("secant-small","h=.05 할선 기울기","VIZMATH.secantSquare(x,h)","((x+h)**2-x**2)/h",2.05,"h = 0.05")]),
      "fd-error-ushape-states": ({"x":2,"h":.0001}, [("forward-diff","h=10^-4 전방차분","VIZMATH.secantSquare(x,h)","((x+h)**2-x**2)/h",4.0001,False)]),
      "chain-rule-relay-states": ({"du":2,"dy":3}, [("chain-total","연쇄 민감도","VIZMATH.mul(du,dy)","du*dy",6,"Δy=6")]),
      "partial-slice-3d": ({"x":1.5,"y":1}, [("partial-x","x 편미분","VIZMATH.derivativeSquare(x)","diff(symbols('x')**2+y**2,symbols('x')).subs(symbols('x'),x)",3,False)]),
      "tangent-plane-3d": ({"x":.6,"y":.4}, [("touch-point","접점의 곡면 높이","VIZMATH.tangentSurface(x,y)","sin(Rational(6,5)*x)*cos(Rational(6,5)*y)",0.5848708561971804,False)]),
      "derivative-zero-minimum": ({"ax":.6,"ay":.4,"x":1.1,"y":.8}, [("slope-height","경사진 점의 손실","VIZMATH.quadBowl(ax,x,ay,y)","ax*x**2+ay*y**2",.982,False)]),
      "jacobian-chain-shapes-states": ({"m":2,"n":4}, [("result-shape","합성 Jacobian shape","VIZMATH.rowsCols(m,n)","[m,n]",[2,4],"2×4")]),
      "backprop-graph-steps-states": ({"x":1,"w2":3}, [("grad-w1","w1 gradient","VIZMATH.backpropW1(x,w2)","x*w2",3,"∂y/∂w₁=3")]),
      "hessian-surfaces-states": ({"a":2,"b":-2}, [("saddle-signs","안장 Hessian 고유값","VIZMATH.rowsCols(a,b)","[a,b]",[2,-2],False)]),
    }
    if viz_id not in specs:
        return {"kind":"diagram","fixture":{},"claims":[]}
    fixture, rows=specs[viz_id]
    claims=[]
    for cid,shown,js,ref,value,in_asset in rows:
        claims.append({"id":cid,"shown_as":shown,"js":js,"ref":ref,"value":value,
                       "tol":1e-8,"in_asset":in_asset})
    return {"kind":"numeric","fixture":fixture,"claims":claims}


def plot_common(ax):
    ax.set_facecolor("none")
    ax.grid(True, color=P.HAIRLINE, linewidth=.8)
    ax.axhline(0, color=P.FAINT, linewidth=1)
    ax.axvline(0, color=P.FAINT, linewidth=1)
    ax.tick_params(colors=P.MUTED, labelsize=9)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color(P.MUTED)


def build_curve(viz_id, title, states, draw, note, readout=None, h=3.6, common=True):
    mpl_states = []
    for sid, label, alt in states:
        def fn(ax, _state, sid=sid):
            if common:
                plot_common(ax)
            draw(ax, sid)
        mpl_states.append((sid, label, alt, fn))
    target=OUT/f"{viz_id}.html"
    write2d_mpl(str(target), title=title,
                purpose=note, kicker="함수와 미분", h1=title,
                states=mpl_states, note=note, readout=readout,
                math=math_decl(viz_id), math_js=MATH_JS, w=7.2, h=h, seed="fixed")
    # mplsvg currently crops each state tightly. Normalize the outer canvases so
    # state switches never resize the stage (the plot axes/limits remain fixed).
    doc=target.read_text()
    boxes=[tuple(map(float,m)) for m in re.findall(r'<svg role="img"[^>]*viewBox="0 0 ([0-9.]+) ([0-9.]+)"',doc)]
    if boxes:
        vw=max(x for x,_ in boxes); vh=max(y for _,y in boxes)
        doc=re.sub(r'(<svg role="img"[^>]*viewBox=")0 0 [0-9.]+ [0-9.]+',rf'\g<1>0 0 {vw:.6f} {vh:.6f}',doc)
        target.write_text(doc)


def build_ai_functions():
    states = legacy_states("ai-common-functions")
    def draw(ax, sid):
        x = np.linspace(-4, 4, 401)
        if sid == "relu":
            ax.plot(x, np.maximum(x, 0), color=P.PRIMARY, lw=3)
            ax.set(xlim=(-4, 4), ylim=(-.7, 4.3), xlabel=L("입력 x", "input x"), ylabel=L("출력", "output"))
        elif sid == "sigmoid":
            ax.plot(x, 1/(1+np.exp(-x)), color=P.PRIMARY, lw=3)
            ax.axhline(.5, color=P.ORANGE, lw=1.8, ls="--")
            ax.set(xlim=(-4, 4), ylim=(-.08, 1.08), xlabel=L("입력 x", "input x"), ylabel=L("확률", "probability"))
        elif sid == "gelu":
            gelu=.5*x*(1+np.vectorize(math.erf)(x/np.sqrt(2)))
            ax.plot(x, gelu, color=P.PRIMARY, lw=3, label="GELU")
            ax.plot(x, np.maximum(x,0), color=P.ORANGE, lw=2, ls="--", label="ReLU")
            ax.legend(frameon=False)
            ax.set(xlim=(-4,4), ylim=(-1,4.3), xlabel=L("입력 x", "input x"), ylabel=L("출력", "output"))
        else:
            z=np.array([2.,1.,.1]); p=np.exp(z)/np.exp(z).sum()
            ax.bar(["A","B","C"], p, color=[P.PRIMARY,P.PRIMARY_SOFT,P.PRIMARY_SOFT])
            for i,v in enumerate(p): ax.text(i,v+.03,f"{v:.2f}",ha="center",color=P.INK)
            ax.set(ylim=(0,1), xlabel=L("후보", "class"), ylabel=L("확률", "probability"))
    build_curve("ai-common-functions", "AI에서 자주 만나는 함수", states, draw,
                "상태를 바꾸며 입력을 어떤 범위와 모양으로 변환하는지 비교합니다.")


def build_activation():
    states=legacy_states("activation-necessity-states")
    x=np.linspace(-4,4,401)
    W1=np.array([[1.],[1.],[1.]]); b1=np.array([2.,0.,-2.])
    W2=np.array([[.6,.5,-.4],[-.7,.6,.5],[.4,-.3,.8]]); b2=np.array([-.5,.4,.3])
    W3=np.array([[.9,-1.,.7]]); b3=np.array([-.8])
    def forward(act):
        h1=W1@x[None,:]+b1[:,None]
        if act: h1=np.maximum(0,h1)
        h2=W2@h1+b2[:,None]
        if act: h2=np.maximum(0,h2)
        return (W3@h2+b3[:,None])[0]
    linear=forward(False); relu=forward(True)
    assert np.allclose(linear,.86*x+2.20)
    def draw(ax,sid):
        if sid in ("linear","compare"): ax.plot(x,linear,color=P.PRIMARY,lw=3,ls="--" if sid=="compare" else "-")
        if sid in ("relu","compare"): ax.plot(x,relu,color=P.ORANGE,lw=3)
        ax.set(xlim=(-4,4),ylim=(-2,7),xlabel=L("입력 x","input x"),ylabel=L("출력 y","output y"))
    build_curve("activation-necessity-states","활성화가 만드는 표현력",states,draw,
                "같은 축척에서 선형 합성은 직선으로 남고 ReLU 합성은 여러 구간으로 꺾입니다.",
                [("선형 합성","y = 0.86x + 2.20")])


def build_derivative():
    states=legacy_states("derivative-tangent-2d")
    short={"neg":"기울기 −3","pos":"기울기 +3","zero":"기울기 0"}
    states=[(sid,short[sid],alt) for sid,_label,alt in states]
    pts={"neg":-1.5,"zero":0.,"pos":1.5}
    def draw(ax,sid):
        x=np.linspace(-2.4,2.4,300); ax.plot(x,x*x-1,color=P.PRIMARY,lw=3)
        x0=pts[sid]; y0=x0*x0-1; t=np.linspace(x0-.8,x0+.8,50)
        ax.plot(t,y0+2*x0*(t-x0),color=P.ORANGE,lw=3); ax.scatter([x0],[y0],color=P.ACCENT,zorder=5)
        ax.set(xlim=(-2.5,2.5),ylim=(-1.8,5),xlabel="x",ylabel="f(x)")
    build_curve("derivative-tangent-2d","위치에 따라 달라지는 접선",states,draw,
                "같은 곡선에서도 접점이 바뀌면 접선 기울기 f'(x)=2x가 바뀝니다.")


def build_gradient():
    states=legacy_states("gradient-direction-states")
    def draw(ax,sid):
        g=np.linspace(-2.4,2.4,120); X,Y=np.meshgrid(g,g); Z=X*X+Y*Y
        ax.contour(X,Y,Z,levels=[1,2,4,6,8],colors=P.FAINT,linewidths=1.2)
        x,y=1.5,1.; ax.scatter([x],[y],color=P.ACCENT,zorder=5)
        dx,dy=(3,0) if sid=="east" else ((0,2) if sid=="north" else (3,2))
        ax.quiver([x],[y],[dx],[dy],angles="xy",scale_units="xy",scale=2,color=P.PRIMARY,width=.012)
        ax.set_aspect("equal"); ax.set(xlim=(-2.5,3.5),ylim=(-2.5,3.0),xlabel="x",ylabel="y")
    build_curve("gradient-direction-states","편미분을 모은 gradient",states,draw,
                "동서·남북 성분을 같은 좌표와 축척에서 합치면 등고선에 수직인 gradient가 됩니다.")


def build_secant():
    states=legacy_states("secant-h-shrink-states"); hs={"h-10":1.,"h-02":.2,"h-005":.05}
    def draw(ax,sid):
        x=np.linspace(-.2,2.3,300); ax.plot(x,x*x,color=P.PRIMARY,lw=3)
        h=hs[sid]; m=2+h; t=np.linspace(.25,2.1,50)
        ax.plot(t,1+m*(t-1),color=P.ORANGE,lw=3); ax.plot(t,1+2*(t-1),color=P.FAINT,lw=2,ls="--")
        ax.scatter([1,1+h],[1,(1+h)**2],color=P.ACCENT,zorder=5)
        ax.set(xlim=(-.2,2.3),ylim=(-.5,5.4),xlabel="x",ylabel="f(x)")
    build_curve("secant-h-shrink-states","h를 줄이면 할선이 접선으로",states,draw,
                "모든 상태가 같은 축척을 써서 h가 줄 때 할선 기울기가 참값 2에 가까워지는 정도를 비교할 수 있습니다.")


def build_fd_error():
    states=legacy_states("fd-error-ushape-states")
    states=[
        (sid,label,
         "두 오차가 만나는 전체 U자 곡선 — 최저점 h=1e-8(오차 2.4e-8)과 현재 float64·앞쪽 차분 fixture에서 비교할 참고 구간 1e-6~1e-4를 연한 주황색 밴드로 표시. 보편 정답 범위가 아님"
         if sid=="full" else alt)
        for sid,label,alt in states
    ]
    hs=np.array([10.**(-k) for k in range(17)]); err=np.abs(((2+hs)**2-4)/hs-4)
    def draw(ax,sid):
        ax.set_xscale("log"); ax.set_yscale("log")
        ax.set_facecolor("none"); ax.grid(True, which="major", color=P.HAIRLINE, linewidth=.8)
        ax.tick_params(colors=P.MUTED, labelsize=9)
        for side in ("top","right"): ax.spines[side].set_visible(False)
        for side in ("left","bottom"): ax.spines[side].set_color(P.MUTED)
        ax.plot(hs,err,color=P.FAINT,lw=2)
        mask=(hs>=1e-8) if sid=="big-h" else ((hs<=1e-8) if sid=="small-h" else np.ones(len(hs),bool))
        ax.plot(hs[mask],err[mask],color=P.PRIMARY,lw=3,marker="o",ms=4)
        if sid=="full": ax.axvspan(1e-6,1e-4,color=P.ORANGE_SOFT)  # fixture 참고 밴드, 보편 정답 범위가 아님
        ax.set(xlim=(3e-17,3),ylim=(1e-8,30),xlabel=L("간격 h (로그)","step h (log)"),ylabel=L("미분 오차 (로그)","error (log)"))
    build_curve("fd-error-ushape-states","유한차분 오차의 U자 구조",states,draw,
                "h가 너무 크면 근사 오차, 너무 작으면 반올림 오차가 커집니다.", common=False)


def build_network():
    states=legacy_states("network-as-functions")
    rng0=np.random.default_rng(0)
    reg_x=rng0.uniform(-1,1,26); reg_y=.8*reg_x+.3+rng0.normal(0,.16,26)
    reg_w,reg_b=np.polyfit(reg_x,reg_y,1)
    rng=np.random.default_rng(2); raw=rng.uniform(-1,1,(90,2))
    keep=np.abs(raw[:,1]-(np.abs(raw[:,0])-.1))>.15
    X=raw[keep][:44]; y=(X[:,1]>np.abs(X[:,0])-.1).astype(float)
    w=np.zeros(2); b=0.
    for _ in range(400):
        p=1/(1+np.exp(-(X@w+b))); e=p-y
        w-=.8*(X.T@e)/len(y); b-=.8*e.mean()
    def draw(ax,sid):
        if sid=="function-box":
            ax.axis("off"); ax.text(.5,.55,"x₁, x₂  →  f  →  y",transform=ax.transAxes,ha="center",fontsize=25,color=P.INK)
            ax.text(.5,.35,L("부품 하나도 입력을 출력으로 바꾸는 함수","one component is a function"),transform=ax.transAxes,ha="center",color=P.PRIMARY)
            return
        if sid=="linear":
            ax.scatter(reg_x,reg_y,color=P.ORANGE,s=28)
            xx=np.linspace(-1,1,100); ax.plot(xx,reg_w*xx+reg_b,color=P.PRIMARY,lw=3)
            ax.set(xlim=(-1.1,1.1),ylim=(-1.1,1.5),xlabel="x",ylabel="y")
            return
        mask=y.astype(bool)
        ax.scatter(X[~mask,0],X[~mask,1],color=P.ORANGE,s=28); ax.scatter(X[mask,0],X[mask,1],color=P.PRIMARY,s=28)
        xx=np.linspace(-1,1,100)
        if sid=="network": ax.plot(xx,np.abs(xx)-.1,color=P.ACCENT,lw=3)
        elif sid=="sigmoid": ax.plot(xx,-(w[0]*xx+b)/w[1],color=P.ACCENT,lw=3)
        ax.set_aspect("equal"); ax.set(xlim=(-1.1,1.1),ylim=(-1.1,1.1),xlabel="x₁",ylabel="x₂")
    build_curve("network-as-functions","함수 부품을 층으로 쌓기",states,draw,
                "뉴런 하나의 직선 경계와 여러 ReLU를 합친 꺾인 경계를 같은 데이터에서 비교합니다.")


DIAGRAMS = {
 "function-machine": [["입력 3","f(x)=2x+1","출력 7"],["입력 5","f(x)=2x+1","출력 11"]],
 "chain-rule-relay-states": [["Δx=1","×2","Δu=2","×3","Δy=6"]],
 "mlp-as-composition": [["입력 x","Linear₁","ReLU","Linear₂","softmax","확률 y"]],
 "jacobian-fill-states": [["출력 yᵢ","∂yᵢ/∂x₀","∂yᵢ/∂x₁","Jacobian의 한 행"]],
 "jacobian-chain-shapes-states": [["dx (4)","Jg (3×4)","dz (3)","Jf (2×3)","dy (2)"]],
 "gradcheck-vs-backprop": [["작은 연산","x 하나씩 이동","수치 검산"],["전체 모델","역방향 한 번","모든 gradient"]],
 "forward-backward-flow-states": [["입력 x","층 1","층 2","예측","손실 L"]],
 "backprop-graph-steps-states": [["x=1, w₁=2","h=w₁x=2","y=w₂h=6","∂y/∂w₁=3"]],
 "backprop-one-pass-states": [["순전파 값 저장","국소 미분 곱","모든 gradient 완성"]],
 "training-loop-cycle": [["1. predict","2. loss","3. backward","4. update"]],
}


def diagram_state(viz_id, sid):
    """Return (rows, arrow_direction); each state contains only its own evidence."""
    special={
      "chain-rule-relay-states": {
        "stage1":([ ["Δx=1","×2","Δu=2"] ],1),
        "stage2":([ ["Δu=2","×3","Δy=6"] ],1),
        "total":([ ["Δx=1","×2","Δu=2","×3","Δy=6"] ],1)},
      "mlp-as-composition": {
        "structure":([ ["입력 x","Linear₁","ReLU","Linear₂","softmax","확률 y"] ],1),
        "functions":([ ["x","f₁","f₂","f₃","f₄","y"] ],1),
        "formula":([ ["x","F(x)=f₄(f₃(f₂(f₁(x))))","y"] ],1)},
      "jacobian-fill-states": {
        "fill-y0":([ ["출력 y₀","∂y₀/∂x₀","∂y₀/∂x₁"] ],1),
        "fill-y1":([ ["출력 y₁","∂y₁/∂x₀","∂y₁/∂x₁"] ],1),
        "complete":([ ["y₀ 행","∂y₀/∂x₀","∂y₀/∂x₁"], ["y₁ 행","∂y₁/∂x₀","∂y₁/∂x₁"] ],1)},
      "jacobian-chain-shapes-states": {
        "step-g":([ ["dx (4)","Jg (3×4)","dz (3)"] ],1),
        "step-f":([ ["dz (3)","Jf (2×3)","dy (2)"] ],1),
        "combined":([ ["Jf (2×3)","×","Jg (3×4)","=","J (2×4)"] ],1)},
      "forward-backward-flow-states": {
        "forward":([ ["입력 x","층 1","층 2","예측","손실 L"] ],1),
        "backward":([ ["입력의 민감도","∂L/∂w₁","∂L/∂w₂","∂L/∂ŷ","손실 L"] ],-1)},
      "backprop-graph-steps-states": {
        "forward":([ ["x=1, w₁=2","h=w₁x=2","w₂=3","y=w₂h=6"] ],1),
        "seed":([ ["y=6","∂y/∂y=1"] ],-1),
        "distribute":([ ["∂y/∂w₂=h=2","y=w₂h","∂y/∂h=w₂=3"] ],-1),
        "complete":([ ["∂y/∂w₁=3","× x=1","∂y/∂h=3"] ],-1)},
      "backprop-one-pass-states": {
        "forward-save":([ ["입력 x","h₁ 저장","h₂ 저장","h₃ 저장","손실 L"] ],1),
        "local-mult":([ ["입력 쪽","× 국소미분₁","× 국소미분₂","× 국소미분₃","손실 민감도"] ],-1),
        "all-grads":([ ["∂L/∂w₁","∂L/∂w₂","∂L/∂w₃"] ],-1)},
    }
    return special.get(viz_id,{}).get(sid,(DIAGRAMS[viz_id],1))


def direct_html(viz_id):
    item=next(x for x in INDEX["items"] if x["id"]==viz_id); states=legacy_states(viz_id)
    if viz_id=="chain-rule-relay-states":
        labels={"stage1":"1단계","stage2":"2단계","total":"전체"}
        states=[(sid,labels[sid],alt) for sid,_lab,alt in states]
    frames=[]
    for si,(sid,label,alt) in enumerate(states):
        rows,direction=diagram_state(viz_id,sid)
        blocks=[]
        y0=90
        for ri,row in enumerate(rows):
            n=len(row); bw=min(130,600/n-22); gap=(680-n*bw)/(n-1 if n>1 else 1)
            for i,txt in enumerate(row):
                x=30+i*(bw+gap); cls="hot" if (len(states)==1 or i==len(row)-1) else ""
                blocks.append(f'<rect class="box {cls}" x="{x:.1f}" y="{y0+ri*120}" width="{bw:.1f}" height="64"/>')
                blocks.append(f'<text data-en="{html.escape(txt)}" x="{x+bw/2:.1f}" y="{y0+ri*120+38}" text-anchor="middle">{html.escape(txt)}</text>')
                if i<n-1:
                    if direction>0: path=f'M{x+bw:.1f},{y0+ri*120+32} H{x+bw+gap-8:.1f}'
                    else: path=f'M{x+bw+gap-8:.1f},{y0+ri*120+32} H{x+bw:.1f}'
                    blocks.append(f'<path class="arrow" marker-end="url(#m-{sid})" d="{path}"/>')
        svg=f'<svg role="img" aria-label="{html.escape(alt)}" viewBox="0 0 740 350"><defs><marker id="m-{sid}" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0,0 L8,4 L0,8 Z" fill="var(--viz-ink)"/></marker></defs>{"".join(blocks)}<text class="story" x="370" y="315" text-anchor="middle">{html.escape(label)}</text></svg>'
        frames.append(f'<div class="frame{" on" if si==0 else ""}" data-s="{sid}">{svg}</div>')
    buttons="" if len(states)==1 else '<div class="steps" role="group" aria-label="figure state">'+''.join(f'<button type="button" data-s="{s[0]}" aria-pressed="{"true" if i==0 else "false"}">{html.escape(s[1])}</button>' for i,s in enumerate(states))+'</div>'
    doc=f'''<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{html.escape(item['title'])}</title><!-- Purpose: 계산의 순서와 책임 경로를 판단한다. Data: legacy fixture. Seed: n/a --><style>{_tokens_root()}{_CSS}.frame{{display:none}}.frame.on{{display:block}}.box{{fill:var(--viz-paper);stroke:var(--viz-ink);stroke-width:2}}.box.hot{{fill:var(--viz-primary-soft);stroke:var(--viz-primary);stroke-width:3}}text{{font:700 15px var(--viz-font);fill:var(--viz-ink)}}.story{{font-size:18px;fill:var(--viz-primary)}}.arrow{{fill:none;stroke:var(--viz-ink);stroke-width:2.4}}</style></head><body><p class="kicker">함수와 미분</p><h1>{html.escape(item['title'])}</h1>{buttons}<div class="stage">{"".join(frames)}</div><p class="note">화살표를 따라가며 어떤 값이 다음 계산의 입력이 되는지 확인합니다.</p><script type="application/json" id="viz-math">{json.dumps(math_decl(viz_id),ensure_ascii=False)}</script><script id="viz-math-js">{MATH_JS}\nif(typeof module!=="undefined")module.exports=VIZMATH;</script><script>(function(){{var bs=document.querySelectorAll('.steps button'),fs=document.querySelectorAll('.frame');bs.forEach(function(b){{b.onclick=function(){{bs.forEach(function(o){{o.setAttribute('aria-pressed',o===b?'true':'false')}});fs.forEach(function(f){{f.classList.toggle('on',f.dataset.s===b.dataset.s)}})}}}})}})();</script></body></html>'''
    (OUT/f"{viz_id}.html").write_text(doc)


def build_surface(viz_id):
    item=next(x for x in INDEX["items"] if x["id"]==viz_id)
    state_map={
      "tangent-plane-3d":[
        ("full","전체 뷰","굽은 곡면 전체와 접점 P의 높이 기준"),
        ("zoom","확대","같은 카메라 방향에서 국소 축으로 확대해 접점 주변 곡면과 접평면을 겹쳐 비교")],
      "partial-slice-3d":[
        ("x-slice","y 고정 — x로 자르기","y=1 절단 평면, x 방향 단면과 접선 기울기 3"),
        ("y-slice","x 고정 — y로 자르기","x=1.5 절단 평면, y 방향 단면과 접선 기울기 2")],
      "derivative-zero-minimum":[
        ("slope","경사진 지점","경사진 손실 곡면의 점과 기울어진 접평면"),
        ("minimum","최저점","손실 곡면 최저점과 수평 접평면")],
      "hessian-surfaces-states":[
        ("bowl","볼록 — 최소점 후보","양의 곡률을 가진 그릇 곡면과 두 축 단면"),
        ("dome","오목 — 최대점 후보","음의 곡률을 가진 뒤집힌 그릇 곡면과 두 축 단면"),
        ("saddle","안장점","부호가 다른 곡률을 가진 안장 곡면과 두 축 단면")],
    }
    note={
      "tangent-plane-3d":"같은 카메라 방향에서 전체 범위와 접점 주변 확대 창을 비교합니다. 접평면은 파란색입니다.",
      "partial-slice-3d":"한 변수만 고정해 생긴 단면 곡선과 그 점의 접선을 비교합니다.",
      "derivative-zero-minimum":"기울어진 접평면과 최저점의 수평 접평면을 같은 손실 곡면에서 비교합니다.",
      "hessian-surfaces-states":"같은 카메라와 축에서 x 단면(검정)·y 단면(주황)의 곡률 부호를 비교합니다.",
    }[viz_id]
    buttons=''.join(
        f'<button type="button" data-s="{sid}" data-alt="{html.escape(alt)}" '
        f'data-story="{html.escape(alt)}" aria-label="{html.escape(label)} 상태 보기: {html.escape(alt)}" '
        f'aria-pressed="{"true" if i==0 else "false"}">{html.escape(label)}</button>'
        for i,(sid,label,alt) in enumerate(state_map[viz_id])
    )
    first_alt=state_map[viz_id][0][2]
    css=(
      ".rotation-controls{position:absolute;top:10px;right:14px;z-index:5;display:flex;gap:6px}"
      ".rotation-controls button{display:grid;place-items:center;width:34px;height:34px;padding:0;cursor:pointer;background:var(--viz-paper);color:var(--viz-ink);border:1px solid var(--viz-ink);border-radius:var(--viz-radius-btn);font:800 16px/1 var(--viz-font)}"
      ".rotation-controls button:hover,.rotation-controls button:focus-visible,.rotation-controls button[aria-pressed=\"true\"]{background:var(--viz-ink);color:var(--viz-paper)}"
      "body{position:relative;min-width:0;max-width:960px;margin:0 auto;padding-bottom:12px;overflow-x:hidden}h1{padding-right:88px}.stage{overflow:hidden;padding:4px;background:var(--viz-paper)}"
      ".rotation-scene{display:block;width:min(100%,650px);height:auto;margin:0 auto;overflow:hidden}.floor-plane{fill:var(--viz-cream);fill-opacity:.72;stroke:var(--viz-hairline);stroke-width:1}"
      ".floor-grid{fill:none;stroke:var(--viz-hairline);stroke-width:.8}.floor-contour{fill:none;stroke:var(--viz-faint);stroke-width:1.15}"
      ".surface-cell{fill:var(--viz-primary-soft);fill-opacity:.64;stroke:none}.surface-cell.tangent{fill:var(--viz-cream);fill-opacity:.78}"
      ".surface-wire{fill:none;stroke:var(--viz-primary);stroke-width:.75;stroke-opacity:.72}.axis-line{fill:none;stroke:var(--viz-ink);stroke-width:1.55}"
      ".axis-tick{fill:none;stroke:var(--viz-muted);stroke-width:1}.guide-line{fill:none;stroke:var(--viz-muted);stroke-width:1.6;stroke-dasharray:5 4}"
      ".focus-plane{stroke-width:1.3}.focus-plane.primary{fill:var(--viz-primary);fill-opacity:.27;stroke:var(--viz-primary)}"
      ".focus-plane.orange{fill:var(--viz-orange);fill-opacity:.27;stroke:var(--viz-orange)}.slice-plane{stroke-width:1.2}"
      ".slice-plane.orange{fill:var(--viz-orange);fill-opacity:.18;stroke:var(--viz-orange)}.slice-plane.primary{fill:var(--viz-primary);fill-opacity:.18;stroke:var(--viz-primary)}"
      ".slice-curve,.tangent-line,.section-line{fill:none}.slice-curve{stroke-width:3.2}.slice-curve.orange{stroke:var(--viz-orange)}.slice-curve.primary{stroke:var(--viz-primary)}"
      ".tangent-line{stroke:var(--viz-ink);stroke-width:2.8}.section-line{stroke-width:2.8}.x-section{stroke:var(--viz-ink)}.y-section{stroke:var(--viz-orange)}"
      ".focus-point{fill:var(--viz-accent);stroke:var(--viz-paper);stroke-width:2}.rotation-scene text{font-family:var(--viz-font);paint-order:stroke;stroke:var(--viz-paper);stroke-width:3px;stroke-linejoin:round}"
      ".tick-label{font-size:10px;font-weight:650;fill:var(--viz-muted);stroke-width:2.4px}.axis-label{font-size:13px;font-weight:850;fill:var(--viz-ink)}"
      ".focus-label,.sign-label{font-size:12px;font-weight:850;fill:var(--viz-accent)}.x-sign{fill:var(--viz-ink)}.y-sign{fill:var(--viz-orange)}"
      ".scene-story{min-height:2.6em;margin:8px 4px 0;text-align:center;color:var(--viz-muted);font-size:13px;line-height:1.35}.note{margin:8px 0 0}.sr-only{position:absolute;width:1px;height:1px;padding:0;margin:-1px;overflow:hidden;clip:rect(0,0,0,0);white-space:nowrap;border:0}"
      "@media(max-width:420px){body{padding:10px 10px 14px}h1{font-size:15px;line-height:1.25;padding-right:80px;word-break:keep-all;overflow-wrap:normal}.rotation-controls{top:8px;right:10px;gap:5px}.rotation-controls button{width:32px;height:32px}.steps{gap:5px}.steps button{font-size:11px;padding:6px 8px}.stage{padding:2px}.tick-label{font-size:17px}.axis-label{font-size:19px}.focus-label,.sign-label{font-size:17px}.scene-story{font-size:11.5px}}"
      "@media(prefers-reduced-motion:reduce){.rotation-controls button{transition:none}}"
    )
    controls=(
      '<div class="rotation-controls" role="group" aria-label="3차원 보기 회전 제어">'
      '<button id="rotation-play" type="button" aria-controls="rotation-stage" aria-pressed="false" aria-label="3D 회전 재생" title="3D 회전 재생">▶</button>'
      '<button id="rotation-reset" type="button" aria-controls="rotation-stage" aria-label="3D 원래 보기" title="3D 원래 보기">↻</button></div>'
      '<span id="rotation-status" class="sr-only" aria-live="polite">선택한 상태의 원래 보기입니다.</span>'
    )
    math_json=json.dumps(math_decl(viz_id),ensure_ascii=False,indent=2)
    js=ROTATION_JS.replace('__VIZ_ID__',json.dumps(viz_id))
    doc=f'''<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{html.escape(item['title'])}</title><!-- Purpose: 정지와 회전에 동일 SVG 3D 장면을 사용해 곡면의 국소 구조를 판단한다. Data: legacy fixture. Seed: fixed --><style>{_tokens_root()}{_CSS}{css}</style></head><body><p class="kicker">함수와 미분</p><h1>{html.escape(item['title'])}</h1>{controls}<div class="steps" role="group" aria-label="그림 상태">{buttons}</div><div class="stage"><svg id="rotation-stage" class="rotation-scene" role="img" aria-label="{html.escape(first_alt)}" focusable="false" viewBox="0 0 740 500" data-running="false"><g id="layer-floor"></g><g id="layer-surface"></g><g id="layer-mesh"></g><g id="layer-focus"></g><g id="layer-axes"></g><g id="layer-labels"></g></svg></div><p id="scene-story" class="scene-story">{html.escape(first_alt)}</p><p class="note">{html.escape(note)}</p><script type="application/json" id="viz-math">{math_json}</script><script id="viz-math-js">{MATH_JS}\nif(typeof module!=="undefined")module.exports=VIZMATH;</script><script>{js}</script></body></html>'''
    (OUT/f"{viz_id}.html").write_text(doc)


def update_index():
    """Switch only the 21 visible legacy entries; hidden candidates stay untouched."""
    for item in INDEX["items"]:
        if item["id"] not in VISIBLE:
            continue
        sandbox={"iframe_attrs":"allow-scripts",
                 "csp":"default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'",
                 "max_height_px":640 if item["id"] in SURFACE_IDS else 920}
        item["type"]="interactive"
        item["asset"]=f'{item["id"]}.html'
        item["sandbox"]=sandbox.copy()
        item["design_tokens"]="inherit"
        item.pop("frames",None)
        item.pop("params",None)
    (OUT/"index.json").write_text(json.dumps(INDEX,ensure_ascii=False,indent=2)+"\n")


def main():
    build_ai_functions(); build_activation(); build_derivative(); build_gradient(); build_secant(); build_fd_error(); build_network()
    for viz_id in DIAGRAMS: direct_html(viz_id)
    for viz_id in sorted(SURFACE_IDS): build_surface(viz_id)
    made={p.stem for p in OUT.glob("*.html")} & VISIBLE
    assert made==VISIBLE, (VISIBLE-made,made-VISIBLE)
    update_index()
    print("built",len(made),"visible HTML assets")


if __name__ == "__main__": main()
