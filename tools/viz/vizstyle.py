"""SsenbAI 2D 정적 시각자료 공용 스타일 — DESIGN.md v2 구현(팔레트 2026-07-24 Paper&Ink 통일).
팔레트·정사각 셀(sq)·저장(save) 헬퍼. 모든 matplotlib viz는 이 모듈을 import해 일관 렌더.
프레임 안 텍스트는 **한국어 기본**(2026-07-28 전환 — 영어 원문은 `L(ko, en)`으로 보존) ·
각진 형태 · 고대비 굵은 테두리. 수식은 mathtext `$...$`.
사용: sys.path에 tools/viz 추가 후 `from vizstyle import *`.
"""
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyArrowPatch
import numpy as np
from fonts import L, use_korean_font          # noqa: F401  (자산 소스가 L을 그대로 쓴다)
use_korean_font()                             # 한글 글리프 폰트 등록(없으면 경고 후 DejaVu)
plt.rcParams["axes.unicode_minus"]=False
# Paper & Ink 통일 팔레트 (DESIGN.md v2 §2 — 2026-07-24, HTML·plotly3d와 공용 계열)
CANVAS="#ffffff"; INK="#37352f"; PRIMARY="#2a6fdb"; PRIMARY_FILL="#e3ecfb"
ORANGE="#e07b16"; ORANGE_FILL="#f8e8d4"; MUTED="#787774"; FAINT="#D3D1CB"
ACCENT="#EB5757"; ACCENT_FILL="#fbe3e3"  # 결과·주목 1곳 전용(coral)
def fig(w=12.8,h=7.2):
    f,ax=plt.subplots(figsize=(w,h),dpi=100); f.patch.set_facecolor(CANVAS); ax.set_facecolor(CANVAS)
    ax.axis("off"); ax.set_aspect("equal"); return f,ax
def sq(ax,x,y,val,s=1.0,face="#fff",edge=INK,tcol=INK,lw=2.4,fs=26,bold=True):
    ax.add_patch(Rectangle((x,y),s,s,facecolor=face,edgecolor=edge,linewidth=lw,zorder=2,joinstyle="miter"))
    if val is not None and val!="":
        ax.text(x+s/2,y+s/2,str(val),ha="center",va="center",fontsize=fs,color=tcol,
                fontweight="bold" if bold else "normal",zorder=3)
def recenter(fig,ax,pad=0.35,box=None):
    """콘텐츠를 프레임 정가운데로 정렬 — xlim/ylim을 콘텐츠 bbox 중심 대칭으로 재설정.
    save()의 bbox_inches="tight"는 잉크가 아니라 축 배경 사각형(=xlim×ylim 전체)까지 크롭에
    포함한다. 따라서 xlim/ylim이 콘텐츠보다 넓거나 비대칭이면 그만큼 한쪽 여백이 커져 한쪽으로
    치우쳐 보인다. 이 함수로 limit를 콘텐츠 중심 대칭으로 맞추면 크롭이 곧 중앙 정렬이 된다.
      · 단일 상태 viz: 그리기 끝난 뒤 recenter(f,ax) 한 줄(box 자동 계산).
      · 다중 상태 viz: 상태마다 콘텐츠 폭이 다르면 크기가 흔들리므로, 모든 상태에 동일한
        box=(x0,y0,x1,y1)(주 그래픽 기준 고정 박스)를 넘겨 크기를 고정한다.
      · pad: 콘텐츠 반폭·반높이 대비 여백 비율(기본 0.35 → 약 4% 균등 여백)."""
    if box is None:
        fig.canvas.draw(); r=fig.canvas.get_renderer(); inv=ax.transData.inverted()
        xs0=xs1=ys0=ys1=None
        for a in list(ax.patches)+list(ax.texts)+list(ax.lines)+list(ax.collections):
            try: bb=a.get_window_extent(r)
            except Exception: continue
            if bb.width<=0 or bb.height<=0: continue
            (ax0,ay0)=inv.transform((bb.x0,bb.y0)); (ax1,ay1)=inv.transform((bb.x1,bb.y1))
            lx,hx=min(ax0,ax1),max(ax0,ax1); ly,hy=min(ay0,ay1),max(ay0,ay1)
            xs0=lx if xs0 is None else min(xs0,lx); xs1=hx if xs1 is None else max(xs1,hx)
            ys0=ly if ys0 is None else min(ys0,ly); ys1=hy if ys1 is None else max(ys1,hy)
        if xs0 is None: return
    else:
        xs0,ys0,xs1,ys1=box
    cx=(xs0+xs1)/2; cy=(ys0+ys1)/2; hw=(xs1-xs0)/2; hh=(ys1-ys0)/2
    ax.set_xlim(cx-hw-max(hw*pad,0.2), cx+hw+max(hw*pad,0.2))
    ax.set_ylim(cy-hh-max(hh*pad,0.2), cy+hh+max(hh*pad,0.2))

def save(f,path):
    f.savefig(path,format="webp",bbox_inches="tight",facecolor=CANVAS,dpi=110); plt.close(f)
    print("saved",path.split("/")[-1])
