"""SsenbAI 3D 시각자료 공용 헬퍼 — Plotly(WebGL) 표준 (DESIGN.md v2 §5).

matplotlib 3D의 '가림 vs 입체감' 딜레마(화가 알고리즘)를 대체한다:
  - 진짜 z-buffer → 반투명 곡면 뒤·앞 관계가 픽셀 단위로 정확
  - 결정론적 자동 360° 회전 → 조작 없이 모든 각도가 드러남
출력은 자체완결 HTML 1개(plotly.js 인라인). 자산 안 텍스트는 **한국어 기본**(2026-07-28 — 전문 용어 영문 병기,
영어 원문은 `fonts.L(ko, en)`으로 보존). 브라우저가 `--viz-font`로 그리므로 별도 폰트 설정은 불요.

사용:
    import sys; sys.path.append("tools/viz")
    from plotly3d import *
    fig = go.Figure(); fig.add_surface(..., **SURFACE)   # 팔레트·라이팅 프리셋
    fig.update_layout(**layout3d())
    write3d(fig, "out.html", R=2.6, ZC=1.0, base=-2.35)
"""
import plotly.graph_objects as go
import plotly.io as pio

# ── Paper & Ink 공용 팔레트 (vizstyle.py · tokens.css와 동일 계열) ──
INK="#37352f"; MUT="#787774"; FAINT="#E3E0D8"
PRI="#2a6fdb"; PRID="#1c4fa0"; ORG="#e07b16"; ACC="#EB5757"
BLUE_SCALE=[[0,'#eaf1fc'],[0.5,'#9dbef0'],[1,'#1c4fa0']]   # 곡면 음영(팔레트 내 단색조)
FONT="Inter, Pretendard, -apple-system, system-ui, sans-serif"

# 곡면 기본 프리셋: 좌상단 광원 + 은은한 확산(입체감), 불필요한 반짝임 금지
SURFACE=dict(colorscale=BLUE_SCALE, showscale=False, opacity=0.80,
    lighting=dict(ambient=0.62, diffuse=0.75, specular=0.12, roughness=0.9),
    lightposition=dict(x=-80, y=-60, z=140), hoverinfo="skip")

def axis3d(title, bg="#ffffff"):
    return dict(title=dict(text=title, font=dict(family=FONT, color=MUT, size=13)),
        backgroundcolor=bg, gridcolor=FAINT, zerolinecolor=INK, zerolinewidth=2,
        linecolor=INK, linewidth=2, color=MUT, showspikes=False,
        tickfont=dict(family=FONT, color=MUT, size=10))

def layout3d(xt="x", yt="y", zt="f", zbg="#faf9f6", eye=(1.9,-1.9,1.0)):
    """Paper & Ink 3D 레이아웃: 잉크 축·warm 그리드·바닥판만 크림·원근 카메라."""
    return dict(margin=dict(l=0,r=0,t=0,b=0), paper_bgcolor="#ffffff", showlegend=False,
        font=dict(family=FONT, color=INK, size=13),
        scene=dict(xaxis=axis3d(xt), yaxis=axis3d(yt), zaxis=axis3d(zt, zbg),
            aspectmode="cube",
            camera=dict(eye=dict(x=eye[0],y=eye[1],z=eye[2]),
                        projection=dict(type="perspective"))))

# 결정론적 자동 회전: 시간 기반 각도 누적(프레임레이트 무관 동일 속도),
# ⏸/▶ 버튼으로 사용자 제어(reduced-motion 게이트 금지 — 2026-07-24 결정),
# 드래그 시 일시정지 후 2초 뒤 재개.
_ROTATE = """
var gd=document.getElementById('{plot_id}');
var wrap=gd.parentElement; if(wrap){wrap.style.position='relative';}
var btn=document.createElement('button');
btn.textContent='\\u23F8'; btn.setAttribute('aria-label','pause auto-rotation');
btn.style.cssText='position:absolute;top:8px;right:8px;z-index:9;font:600 14px/1 Inter,system-ui,sans-serif;color:#37352f;background:#fff;border:1px solid #37352f;border-radius:3px;padding:5px 9px;cursor:pointer';
if(wrap){wrap.appendChild(btn);}
var R=%.3f, ZC=%.3f, ang=%.4f, speed=%.6f;
var last=null, running=true, dragPause=false, resumeAt=0;
btn.onclick=function(){running=!running; btn.textContent=running?'\\u23F8':'\\u25B6';};
gd.addEventListener('mousedown',function(){dragPause=true;});
window.addEventListener('mouseup',function(){resumeAt=performance.now()+2000;dragPause=false;});
function step(ts){
  if(last===null)last=ts;
  var dt=ts-last; last=ts;
  if(running && !dragPause && ts>resumeAt){
    ang+=dt*speed;
    Plotly.relayout(gd,{'scene.camera.eye':{x:R*Math.cos(ang),y:R*Math.sin(ang),z:ZC}});
  }
  requestAnimationFrame(step);
}
requestAnimationFrame(step);
"""

def write3d(fig, path, R=2.6, ZC=1.0, base=-2.35, speed=0.00016,
            height="560px", inline_js=True):
    """자체완결 HTML 저장 + 자동 회전 부착.
    R/ZC: 카메라 궤도 반지름/높이, base: 시작 각(rad), speed: rad/ms(기본 ~40s/바퀴).
    inline_js=False면 plotly.js를 CDN 대신 페이지 공유 로드로 두는 배포 최적화용
    (프론트가 plotly.js를 1회 로드하는 경우: include_plotlyjs=False)."""
    pio.write_html(fig, path, include_plotlyjs=(True if inline_js else False),
        full_html=True, div_id="viz", default_width="100%", default_height=height,
        config={"displayModeBar":False,"responsive":True,"scrollZoom":False},
        post_script=(_ROTATE % (R, ZC, base, speed)))
    return path
