"""rank-collapse-3d — 3차원 물체를 바닥에 비추면 2차원 그림자만 남고 깊이(z)가 사라진다.
서로 다른 깊이의 두 점 A·B가 같은 그림자 S로 겹쳐 → 출력만 보고 입력을 되돌릴 수 없음(rank 붕괴).
프레임 안 텍스트는 ASCII만. 3상태 정지 프레임(manim -s): object / shadow / collapse."""
from manim import *
import numpy as np

CANVAS="#ffffff"; INK="#1a1a1a"; PRIMARY="#0066cc"; ORANGE="#e8730c"
MUTED="#6b7280"; FAINT="#c3c9d2"; SHADOW="#3a3f47"

A=np.array([1.0,1.0,2.2]); B=np.array([1.0,1.0,0.7]); S=np.array([1.0,1.0,0.0])
BX=(0.2,1.8); BY=(0.2,1.8); BZ=(0.5,2.5)   # 3D 물체(상자) 범위

def box_edges(ax):
    (x0,x1),(y0,y1),(z0,z1)=BX,BY,BZ
    corners={(i,j,k):ax.c2p([x0,x1][i],[y0,y1][j],[z0,z1][k]) for i in(0,1) for j in(0,1) for k in(0,1)}
    edges=VGroup()
    for a in corners:
        for b in corners:
            if sum(1 for p,q in zip(a,b) if p!=q)==1 and a<b:
                edges.add(Line(corners[a],corners[b],stroke_color=FAINT,stroke_width=2))
    return edges

def floor(ax):
    return Polygon(ax.c2p(-1.2,-1.2,0),ax.c2p(3.0,-1.2,0),ax.c2p(3.0,3.0,0),ax.c2p(-1.2,3.0,0),
                   stroke_color=MUTED,stroke_width=1.5,fill_color=FAINT,fill_opacity=0.18)

def shadow_sq(ax):  # 상자의 바닥 그림자(footprint)
    (x0,x1),(y0,y1)=BX,BY
    return Polygon(ax.c2p(x0,y0,0),ax.c2p(x1,y0,0),ax.c2p(x1,y1,0),ax.c2p(x0,y1,0),
                   stroke_color=SHADOW,stroke_width=2,fill_color=SHADOW,fill_opacity=0.28)

def make(scene,state):
    scene.camera.background_color=CANVAS
    ax=ThreeDAxes(x_range=[-1.2,3,1],y_range=[-1.2,3,1],z_range=[0,3,1],
                  x_length=5.6,y_length=5.6,z_length=4.4,
                  axis_config={"stroke_color":MUTED,"stroke_width":2})
    scene.set_camera_orientation(phi=68*DEGREES,theta=-48*DEGREES,zoom=1.0)
    scene.add(floor(ax),ax)
    def lab(txt,pos,color,fs=26):
        t=Text(txt,font_size=fs,color=color,weight=BOLD); t.move_to(ax.c2p(*pos)); return t
    labs=[]
    # 축 라벨
    labs+=[lab("x",(3.05,-1.1,0),MUTED,22),lab("y",(-1.1,3.05,0),MUTED,22),lab("z (depth)",(0,-1.1,3.05),MUTED,22)]

    if state=="object":
        scene.add(box_edges(ax))
        dA=Dot3D(ax.c2p(*A),color=PRIMARY,radius=0.12); dB=Dot3D(ax.c2p(*B),color=ORANGE,radius=0.12)
        # 같은 (x,y), 다른 깊이임을 보이는 옅은 수직선
        scene.add(DashedLine(ax.c2p(1.0,1.0,0),ax.c2p(*A),stroke_color=FAINT,stroke_width=2,dash_length=0.08))
        scene.add(dA,dB)
        labs+=[lab("A",(1.0,1.0,2.55),PRIMARY),lab("B",(1.75,1.0,0.65),ORANGE)]
    elif state=="shadow":
        scene.add(box_edges(ax)); scene.add(shadow_sq(ax))
        dA=Dot3D(ax.c2p(*A),color=PRIMARY,radius=0.12); dB=Dot3D(ax.c2p(*B),color=ORANGE,radius=0.12)
        dS=Dot3D(ax.c2p(*S),color=SHADOW,radius=0.13)
        # 빛(투영 방향) — 위에서 내리쬐어 바닥에 그림자
        for dx in (-0.35,0.0,0.35):
            scene.add(Arrow3D(ax.c2p(1.0+dx,1.0,3.05),ax.c2p(1.0+dx,1.0,2.5),color="#f0a500",thickness=0.012,height=0.16,base_radius=0.05))
        scene.add(DashedLine(ax.c2p(*A),ax.c2p(*S),stroke_color=PRIMARY,stroke_width=3,dash_length=0.1))
        scene.add(DashedLine(ax.c2p(*B),ax.c2p(*S),stroke_color=ORANGE,stroke_width=3,dash_length=0.1))
        scene.add(dA,dB,dS)
        labs+=[lab("A",(1.0,1.0,2.55),PRIMARY),lab("B",(1.8,1.0,0.6),ORANGE),lab("shadow",(1.0,2.15,0),SHADOW,24)]
    else:  # collapse
        scene.add(shadow_sq(ax))
        gA=Dot3D(ax.c2p(*A),color=PRIMARY,radius=0.10).set_opacity(0.28)
        gB=Dot3D(ax.c2p(*B),color=ORANGE,radius=0.10).set_opacity(0.28)
        dS=Dot3D(ax.c2p(*S),color=SHADOW,radius=0.15)
        scene.add(DashedLine(ax.c2p(*S),ax.c2p(*A),stroke_color=PRIMARY,stroke_width=2.5,dash_length=0.12).set_opacity(0.5))
        scene.add(DashedLine(ax.c2p(*S),ax.c2p(*B),stroke_color=ORANGE,stroke_width=2.5,dash_length=0.12).set_opacity(0.5))
        scene.add(gA,gB,dS)
        labs+=[lab("A ?",(1.0,1.0,2.55),PRIMARY),lab("B ?",(1.85,1.0,0.6),ORANGE),
               lab("shadow",(1.0,2.15,0),SHADOW,24),lab("? cannot invert",(1.0,-0.9,1.2),INK,26)]
    for t in labs: scene.add_fixed_orientation_mobjects(t)
    scene.wait(0.05)

class Object(ThreeDScene):
    def construct(self): make(self,"object")
class Shadow(ThreeDScene):
    def construct(self): make(self,"shadow")
class Collapse(ThreeDScene):
    def construct(self): make(self,"collapse")
