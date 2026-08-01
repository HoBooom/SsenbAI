#!/usr/bin/env python3
"""Path C: isolate a residual update without mixing in layer norm."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]
sys.path.insert(0, str(ROOT / "tools" / "viz"))
import numpy as np
from mplsvg import L, P, write2d_mpl
from frame_geometry import lock_frame_geometry

OUT=str(Path(__file__).resolve().parent.parent/"residual-stability-states.html")
D=16; N=40; PATHS=5; SEED=7; ALPHA=0.1

def run(residual):
    rng=np.random.default_rng(SEED); out=[]
    for _ in range(PATHS):
        h=rng.standard_normal(D); h=h/np.linalg.norm(h)*np.sqrt(D); row=[np.linalg.norm(h)]
        for _ in range(N):
            W=rng.standard_normal((D,D))*(1.06/np.sqrt(D))
            f=ALPHA*(W@h)
            h=h+f if residual else f
            row.append(np.linalg.norm(h))
        out.append(row)
    return np.array(out)

PLAIN=run(False); RESIDUAL=run(True)
def draw(ax,data):
    xs=np.arange(N+1); ax.axhline(np.sqrt(D),color=P.MUTED,linewidth=1,linestyle="--")
    for row in data: ax.plot(xs,row,color=P.PRIMARY,linewidth=1.8,alpha=.7)
    ax.set_yscale("log"); ax.set_ylim(1e-40,1e1); ax.set_xlim(0,N)
    ax.set_xlabel(L("층 번호","layer index"),color=P.MUTED); ax.set_ylabel(L("활성화 norm (log)","activation norm (log)"),color=P.MUTED)
    ax.tick_params(colors=P.MUTED); ax.grid(axis="y",which="both",color=P.HAIRLINE,linewidth=.7)
    ax.spines[["top","right"]].set_visible(False); ax.spines[["left","bottom"]].set_color(P.FAINT)
def draw_plain(ax,_state): draw(ax,PLAIN)
def draw_residual(ax,_state): draw(ax,RESIDUAL)

MATH={"kind":"numeric","fixture":{"d":16,"paths":5,"layers":40,"alpha":ALPHA},"claims":[
 {"id":"start_norm","js":"VIZMATH.start(d)","ref":"sqrt(d)","value":4,"in_asset":"4"},
 {"id":"path_count","js":"paths","ref":"paths","value":5,"in_asset":"5"}]}
MATH_JS="var VIZMATH={start:function(d){return Math.sqrt(d)}};"

doc=write2d_mpl(OUT,title="residual 경로 비교",purpose="같은 sublayer 함수에서 항등 경로의 유무만 비교",
 h1="같은 F(h)에서 +h 항만 바꿔 비교합니다",states=[
 ("without-residual",L("residual 없음","without residual"),"h 다음 값을 같은 F(h)만으로 갱신한 5경로",draw_plain),
 ("with-residual",L("residual만 추가","residual only"),"같은 F(h)에 항등 경로 h만 더한 5경로",draw_residual)],
 readout=[(L("고정 조건","fixed conditions"),"seed 7 · dim 16 · 40 layers"),(L("공통 하위층","shared sublayer"),"F(h) = 0.1 W h")],
 note="입력 h:(16,), 출력은 40층 뒤 h:(16,)이며 다음 LayerNorm으로 전달됩니다. 두 상태는 같은 초기값·가중치·F(h)=0.1Wh를 쓰고 residual 상태에서만 +h를 더합니다. 따라서 곡선 차이는 +h에만 귀속되지만, 이 비교만으로 gradient 안정성 전체를 결론낼 수는 없습니다.",math=MATH,math_js=MATH_JS,w=7.2,h=3.5,seed="7")

RESPONSIVE="""
.stage,.frame{min-width:0;max-width:100%;overflow:hidden}
.stage svg{min-width:0;max-width:100%;overflow:hidden}
@media(max-width:430px){
  body{padding-left:10px;padding-right:10px}
  .readout{grid-template-columns:1fr}
  .cell .v{font-size:16px}
  .note{overflow-wrap:anywhere}
}
"""
Path(OUT).write_text(doc.replace("</style>",RESPONSIVE+"</style>",1),encoding="utf-8")
lock_frame_geometry(OUT, 7.2, 3.5)
