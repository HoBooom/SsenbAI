#!/usr/bin/env python3
"""Path C: softmax weight distribution before/after score scaling."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]
sys.path.insert(0, str(ROOT / "tools" / "viz"))
import numpy as np
from mplsvg import L, P, write2d_mpl
from frame_geometry import lock_frame_geometry

OUT = str(Path(__file__).resolve().parent.parent / "attention-scaling-states.html")
SCORES = np.array([5.533838666553389,-1.2861402182769233,8.711265492562916,-0.49895102528937985,2.237033577338473,5.99474572116217])
def softmax(x):
    e=np.exp(x-x.max()); return e/e.sum()

def draw(ax, scaled):
    weights=softmax(SCORES/8 if scaled else SCORES)
    xs=np.arange(6)
    ax.bar(xs,weights,color=P.PRIMARY,width=.62)
    for x,w in zip(xs,weights): ax.text(x,w+.025,f"{w*100:.1f}%",ha="center",color=P.INK,fontsize=10,fontweight="bold")
    ax.set_ylim(0,1.02); ax.set_xticks(xs,[f"tok{i}" for i in range(1,7)])
    ax.set_ylabel(L("attention weight","attention weight"),color=P.MUTED)
    ax.tick_params(colors=P.MUTED); ax.grid(axis="y",color=P.HAIRLINE,linewidth=.8)
    ax.spines[["top","right"]].set_visible(False); ax.spines[["left","bottom"]].set_color(P.FAINT)

def draw_unscaled(ax,_state): draw(ax,False)
def draw_scaled(ax,_state): draw(ax,True)

MATH={"kind":"numeric","fixture":{"scores":SCORES.tolist(),"d":64},"claims":[
 {"id":"unscaled_max","js":"VIZMATH.maxWeight(scores,1)","ref":"max([exp(v-max(scores))/sum([exp(u-max(scores)) for u in scores]) for v in scores])","value":0.9013187338221348,"tol":1e-9,"in_asset":"90.1%"},
 {"id":"scaled_max","js":"VIZMATH.maxWeight(scores,Math.sqrt(d))","ref":"max([exp(v/sqrt(d)-max(scores)/sqrt(d))/sum([exp(u/sqrt(d)-max(scores)/sqrt(d)) for u in scores]) for v in scores])","value":0.29134952948399634,"tol":1e-9,"in_asset":"29.1%"}]}
MATH_JS="var VIZMATH={maxWeight:function(a,s){var z=a.map(function(v){return v/s}),m=Math.max.apply(null,z),e=z.map(function(v){return Math.exp(v-m)}),d=e.reduce(function(x,y){return x+y},0);return Math.max.apply(null,e.map(function(v){return v/d}))}};"

doc=write2d_mpl(OUT,title="attention scaling",purpose="같은 logits에서 softmax 포화가 어떻게 달라지는지 비교",
 h1="스케일링은 포화를 완화하지만 균등 분포를 보장하지 않습니다",states=[
 ("unscaled",L("스케일링 전","no scaling"),"스케일링 전 최대 weight 90.1 퍼센트",draw_unscaled),
 ("scaled",L("1/√d로 스케일링","scaled by 1/sqrt(d)"),"스케일링 후 최대 weight 29.1 퍼센트",draw_scaled)],
 readout=[(L("고정 차원","fixed dimension"),"d_k = 64"),(L("판단","decision"),"포화 완화 ≠ 균등화")],
 note="입력은 score row:(6,), 출력은 scaled score의 row-softmax weight:(6,)이며 다음 weights·V로 전달됩니다. 이 예에서는 분포가 부드러워졌지만, 점수 차이가 크면 scaling 뒤에도 한 토큰에 집중할 수 있습니다.",math=MATH,math_js=MATH_JS,w=7.2,h=3.5,seed="88")
# v2 index의 default_state=scaled를 보존하면서 버튼 순서는 그대로 둡니다.
doc=doc.replace('data-s="unscaled" aria-pressed="true"','data-s="unscaled" aria-pressed="false"')
doc=doc.replace('data-s="scaled" aria-pressed="false"','data-s="scaled" aria-pressed="true"')
doc=doc.replace('class="frame on" data-s="unscaled"','class="frame" data-s="unscaled"')
doc=doc.replace('class="frame" data-s="scaled"','class="frame on" data-s="scaled"')
Path(OUT).write_text(doc,encoding="utf-8")
lock_frame_geometry(OUT, 7.2, 3.5)
