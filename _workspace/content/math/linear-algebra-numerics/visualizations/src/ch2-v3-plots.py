"""Chapter 2 route-C plots (matplotlib -> tokenised SVG HTML)."""
from __future__ import annotations

import html
import io
import os
import re
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[5] / "tools" / "viz"))
import mplsvg  # noqa: E402

P = mplsvg.P
write2d_mpl = mplsvg.write2d_mpl


def fixed_render(draw, state, *, w=7.0, h=3.4, label="", uid="s"):
    """Keep every state on one fixed canvas; tight bbox causes state-height jumps."""
    fig, ax = mplsvg.figure(w, h)
    fig.subplots_adjust(left=.16, right=.97, bottom=.18, top=.96)
    draw(ax, state)
    buf = io.StringIO()
    fig.savefig(buf, format="svg", transparent=True, metadata={"Date": None})
    mplsvg.plt.close(fig)
    svg = mplsvg._clean(buf.getvalue(), uid)
    if label:
        svg = svg.replace("<svg ", f'<svg role="img" aria-label="{html.escape(label)}" ', 1)
    return svg


mplsvg.render = fixed_render


def frame(ax):
    ax.spines[["top", "right"]].set_visible(False)
    ax.spines[["left", "bottom"]].set_color(P.FAINT)
    ax.tick_params(colors=P.MUTED, labelsize=9)
    ax.grid(True, color=P.HAIRLINE, linewidth=1)
    ax.set_axisbelow(True)


def sparse_ticks(ax, xs, ys, *, size=10):
    """Use only decision-relevant ticks; dense defaults collapse in the lesson's 228px iframe."""
    ax.set_xticks(xs)
    ax.set_yticks(ys)
    ax.tick_params(labelsize=size, pad=3)


def write_responsive_plot(path, *, title, purpose, h1, states, mobile_draw,
                          note, math, math_js, w=5.0, h=4.4):
    """Embed a second, information-equivalent plot for narrow iframes.

    Both variants use the same canvas and therefore the same viewBox. The narrow
    plot changes only label density, type size, and stroke weight; fixtures,
    states, axes ranges, and mathematical paths remain identical.
    """
    path = str(path)
    doc = write2d_mpl(
        path,
        title=title,
        purpose=purpose,
        h1=h1,
        states=states,
        note=note,
        math=math,
        math_js=math_js,
        w=w,
        h=h,
    )
    for sid, _, aria, _ in states:
        narrow_svg = fixed_render(
            mobile_draw,
            sid,
            w=w,
            h=h,
            label=f"{aria} — 좁은 화면용",
            uid=f"{sid}-narrow",
        )
        pattern = re.compile(
            rf'(<div class="frame(?: on)?" data-s="{re.escape(sid)}">)'
            r'(<svg\b.*?</svg>)(</div>)',
            re.S,
        )

        def replace(match):
            return (
                match.group(1)
                + '<div class="viz-wide">'
                + match.group(2)
                + '</div><div class="viz-narrow">'
                + narrow_svg
                + "</div>"
                + match.group(3)
            )

        doc, count = pattern.subn(replace, doc, count=1)
        if count != 1:
            raise RuntimeError(f"responsive frame injection failed: {sid}")

    responsive_css = """
.viz-narrow{display:none}
.stage svg{max-width:480px;margin-inline:auto}
@media(max-width:420px){
  body{padding:8px 8px 12px}
  h1{font-size:15px;line-height:1.3;margin-bottom:8px}
  .steps{gap:5px;margin-bottom:8px}
  .steps button{font-size:11.5px;padding:6px 8px}
  .stage{padding:4px}
  .viz-wide{display:none}
  .viz-narrow{display:block}
  .note{font-size:12px;line-height:1.45;margin-top:8px}
}
"""
    doc = doc.replace("</style></head>", responsive_css + "</style></head>", 1)
    Path(path).write_text(doc, encoding="utf-8")
    print("added responsive narrow plots", path)
    return doc


A = np.array([[1.0, 1.0], [1.0, 1.0001]])
b1 = np.array([2.0, 2.0001]); b2 = np.array([2.0, 2.0002])
x1 = np.linalg.solve(A, b1); x2 = np.linalg.solve(A, b2)
kappa = np.linalg.cond(A)
rel_b = np.linalg.norm(b2-b1) / np.linalg.norm(b1)
rel_x = np.linalg.norm(x2-x1) / np.linalg.norm(x1)
amp = rel_x / rel_b


def relative_error_rows(ax, *, compact):
    """Keep category and value in fixed columns while the bar keeps the shared log scale."""
    ax.figure.subplots_adjust(left=.12, right=.97, bottom=.18, top=.95)
    rows = [
        ("입력", rel_b, P.PRIMARY, f"{rel_b:.2e}"),
        ("해", rel_x, P.ORANGE, "1.00"),
        ("κ 상한", kappa*rel_b, P.ACCENT, f"{kappa*rel_b:.2f}"),
    ]
    ys = [2, 1, 0]
    line_width = 10 if compact else 7
    marker_size = 85 if compact else 55
    label_size = 17 if compact else 11
    value_size = 16 if compact else 11
    tick_size = 14 if compact else 9
    summary_size = 15 if compact else 10
    for y, (label, value, color, shown) in zip(ys, rows):
        ax.plot([1e-5, value], [y, y], color=color, linewidth=line_width,
                solid_capstyle="butt")
        ax.scatter([value], [y], s=marker_size, color=color, zorder=4)
        ax.text(
            .015, y, label, transform=ax.get_yaxis_transform(), va="center", ha="left",
            fontsize=label_size, color=P.INK, fontweight="bold",
            bbox=dict(facecolor=P.CREAM, edgecolor="none", pad=1.5), zorder=5,
        )
        ax.text(
            .985, y, shown, transform=ax.get_yaxis_transform(), va="center", ha="right",
            fontsize=value_size, color=P.INK, fontweight="bold",
            bbox=dict(facecolor=P.CREAM, edgecolor="none", pad=1.5), zorder=5,
        )
    ax.set_xscale("log")
    ax.set_xlim(1e-5, 2.5)
    ax.set_ylim(-.55, 2.75)
    ax.set_xticks([1e-5, 1e-3, 1e-1, 1])
    ax.set_yticks([])
    ax.tick_params(axis="x", labelsize=tick_size)
    ax.set_xlabel("상대오차 · 로그 눈금", fontsize=label_size)
    ax.text(
        .5, .98, f"실제 증폭 {amp:,.0f}×  <  κ {kappa:,.0f}×",
        transform=ax.transAxes, fontsize=summary_size, color=P.INK,
        fontweight="bold", va="top", ha="center",
        bbox=dict(facecolor=P.CREAM, edgecolor="none", pad=1.5), zorder=6,
    )


def sensitivity(ax, state):
    if state == "solution-jump":
        xs = np.linspace(-.3, 2.3, 300)
        ax.plot(xs, 2-xs, color=P.INK, linewidth=2.2, label="첫 번째 식")
        ax.plot(xs, (2.0001-xs)/1.0001, color=P.PRIMARY, linewidth=2.4,
                linestyle=(0, (6, 4)), label="원래 두 번째 식")
        ax.plot(xs, (2.0002-xs)/1.0001, color=P.ORANGE, linewidth=2.4,
                linestyle=(0, (2, 3)), label="변경한 두 번째 식")
        ax.scatter(*x1, s=70, color=P.PRIMARY, edgecolor=P.PAPER, linewidth=1.5, zorder=5)
        ax.scatter(*x2, s=70, color=P.ORANGE, edgecolor=P.PAPER, linewidth=1.5, zorder=5)
        ax.annotate("원래 해 (1,1)", x1, xytext=(18,-25), textcoords="offset points",
                    color=P.PRIMARY, fontweight="bold", arrowprops=dict(arrowstyle="-", color=P.PRIMARY))
        ax.annotate("변경 후 해 (0,2)", x2, xytext=(22,9), textcoords="offset points",
                    color=P.ORANGE, fontweight="bold", arrowprops=dict(arrowstyle="-", color=P.ORANGE))
        ax.annotate("해의 이동", x2, xytext=x1, textcoords="data",
                    arrowprops=dict(arrowstyle="->", color=P.ACCENT, lw=2.3), color=P.ACCENT)
        ax.set(xlim=(-.3,2.3), ylim=(-.3,2.3), xlabel="x", ylabel="y")
        ax.set_aspect("equal", adjustable="box")
        ax.legend(loc="lower left", fontsize=8, frameon=False)
    else:
        relative_error_rows(ax, compact=False)
    frame(ax)


def sensitivity_narrow(ax, state):
    """Same sensitivity fixture, with sparse labels sized for a 228px iframe."""
    ax.figure.subplots_adjust(left=.19, right=.96, bottom=.17, top=.95)
    if state == "solution-jump":
        xs = np.linspace(-.3, 2.3, 300)
        ax.plot(xs, 2-xs, color=P.INK, linewidth=3.2)
        ax.plot(
            xs,
            (2.0001-xs)/1.0001,
            color=P.PRIMARY,
            linewidth=3.6,
            linestyle=(0, (6, 4)),
        )
        ax.plot(
            xs,
            (2.0002-xs)/1.0001,
            color=P.ORANGE,
            linewidth=3.6,
            linestyle=(0, (2, 3)),
        )
        ax.scatter(*x1, s=125, color=P.PRIMARY, edgecolor=P.PAPER, linewidth=2, zorder=5)
        ax.scatter(*x2, s=125, color=P.ORANGE, edgecolor=P.PAPER, linewidth=2, zorder=5)
        ax.annotate(
            "기존 (1,1)",
            x1,
            xytext=(16, -31),
            textcoords="offset points",
            fontsize=18,
            color=P.PRIMARY,
            fontweight="bold",
            arrowprops=dict(arrowstyle="-", color=P.PRIMARY, lw=2),
        )
        ax.annotate(
            "변경 (0,2)",
            x2,
            xytext=(18, 12),
            textcoords="offset points",
            fontsize=18,
            color=P.ORANGE,
            fontweight="bold",
            arrowprops=dict(arrowstyle="-", color=P.ORANGE, lw=2),
        )
        ax.annotate(
            "",
            x2,
            xytext=x1,
            textcoords="data",
            arrowprops=dict(arrowstyle="->", color=P.ACCENT, lw=4),
        )
        ax.text(
            .13,
            .10,
            "세 직선은 거의 겹침",
            transform=ax.transAxes,
            fontsize=17,
            color=P.INK,
            fontweight="bold",
        )
        ax.set(xlim=(-.3, 2.3), ylim=(-.3, 2.3), xlabel="x", ylabel="y")
        ax.xaxis.label.set_size(18)
        ax.yaxis.label.set_size(18)
        ax.set_aspect("equal", adjustable="box")
        sparse_ticks(ax, [0, 1, 2], [0, 1, 2], size=17)
    else:
        relative_error_rows(ax, compact=True)
    frame(ax)


MATH_JS = """var VIZMATH=(function(){function n(v){return Math.hypot.apply(null,v)}function rb(b1,b2){return n(b2.map(function(v,i){return v-b1[i]}))/n(b1)}function rx(x1,x2){return n(x2.map(function(v,i){return v-x1[i]}))/n(x1)}return{rb:rb,rx:rx,amp:function(b1,b2,x1,x2){return rx(x1,x2)/rb(b1,b2)}}})();"""
MATH = {"kind":"numeric","fixture":{"b1":b1.tolist(),"b2":b2.tolist(),"x1":x1.tolist(),"x2":x2.tolist()},"claims":[
    {"id":"rel_b","shown_as":"상대 입력 오차","js":"VIZMATH.rb(b1,b2)","ref":"float(np.linalg.norm(np.array(b2)-np.array(b1))/np.linalg.norm(np.array(b1)))","value":float(rel_b),"tol":1e-9,"in_asset":False},
    {"id":"rel_x","shown_as":"상대 해 오차","js":"VIZMATH.rx(x1,x2)","ref":"float(np.linalg.norm(np.array(x2)-np.array(x1))/np.linalg.norm(np.array(x1)))","value":float(rel_x),"tol":1e-9,"in_asset":False},
    {"id":"amp","shown_as":"실제 상대오차 증폭","js":"VIZMATH.amp(b1,b2,x1,x2)","ref":"float((np.linalg.norm(np.array(x2)-np.array(x1))/np.linalg.norm(np.array(x1)))/(np.linalg.norm(np.array(b2)-np.array(b1))/np.linalg.norm(np.array(b1))))","value":float(amp),"tol":1e-7,"in_asset":False}]}
write_responsive_plot(
    HERE.parent/"condition-number-sensitivity.html",
    title="condition number: 상대오차 증폭과 상한",
    purpose="거의 평행한 두 직선의 교점 이동을 상대오차 척도로 검산",
    h1="직선은 거의 그대로인데 해는 크게 움직입니다",
    states=[
        ("solution-jump", "직선과 해의 이동", "거의 겹친 직선과 해의 이동", sensitivity),
        ("relative-errors", "상대오차 비교", "상대 입력 오차, 상대 해 오차, condition number 상한 비교", sensitivity),
    ],
    mobile_draw=sensitivity_narrow,
    note=f"같은 상대오차 척도에서 실제 증폭은 약 {amp:,.0f}배이고 κ(A)≈{kappa:,.0f}배 상한 안에 있습니다.",
    math=MATH,
    math_js=MATH_JS,
)


def ellipse(ax, state):
    t=np.linspace(0,2*np.pi,361)
    ax.plot(np.cos(t),np.sin(t),color=P.MUTED,linestyle=(0,(4,3)),linewidth=1.8,label="단위 원")
    if state=="balanced": sx,sy=1.4,1.0
    else: sx,sy=2.5,.1
    ax.fill(sx*np.cos(t),sy*np.sin(t),color=P.PRIMARY_SOFT,alpha=.8)
    ax.plot(sx*np.cos(t),sy*np.sin(t),color=P.PRIMARY,linewidth=2.5,label="변환 결과")
    ax.annotate(f"σmax={sx:g}",(sx,0),xytext=(0,18),textcoords="offset points",ha="center",color=P.ORANGE,fontweight="bold",arrowprops=dict(arrowstyle="->",color=P.ORANGE))
    ax.annotate(f"σmin={sy:g}",(0,sy),xytext=(25,0),textcoords="offset points",va="center",color=P.INK,fontweight="bold",arrowprops=dict(arrowstyle="->",color=P.INK))
    ax.text(-2.8,-2.55,f"κ = σmax / σmin = {sx/sy:g}",fontweight="bold",color=P.ACCENT)
    ax.set(xlim=(-3,3),ylim=(-2.8,2.8),xlabel="입력 방향 1",ylabel="입력 방향 2")
    ax.set_aspect("equal",adjustable="box"); ax.legend(loc="upper right",frameon=False)
    frame(ax)


def ellipse_narrow(ax, state):
    t = np.linspace(0, 2*np.pi, 361)
    ax.figure.subplots_adjust(left=.16, right=.96, bottom=.17, top=.95)
    ax.plot(
        np.cos(t),
        np.sin(t),
        color=P.MUTED,
        linestyle=(0, (4, 3)),
        linewidth=3,
    )
    if state == "balanced":
        sx, sy = 1.4, 1.0
    else:
        sx, sy = 2.5, .1
    ax.fill(sx*np.cos(t), sy*np.sin(t), color=P.PRIMARY_SOFT, alpha=.8)
    ax.plot(sx*np.cos(t), sy*np.sin(t), color=P.PRIMARY, linewidth=4)
    max_label_xy = (1.25, .72) if state == "squashed" else (.75, -.82)
    min_label_xy = (-1.35, -.72) if state == "squashed" else (-1.35, 1.48)
    ax.annotate(
        f"σmax={sx:g}",
        (sx, 0),
        xytext=max_label_xy,
        textcoords="data",
        ha="center",
        fontsize=17,
        color=P.ORANGE,
        fontweight="bold",
        arrowprops=dict(arrowstyle="->", color=P.ORANGE, lw=2.5),
    )
    ax.annotate(
        f"σmin={sy:g}",
        (0, sy),
        xytext=min_label_xy,
        textcoords="data",
        va="center",
        fontsize=17,
        color=P.INK,
        fontweight="bold",
        arrowprops=dict(arrowstyle="->", color=P.INK, lw=2.5),
    )
    ax.text(
        .03,
        .04,
        f"κ = {sx/sy:g}",
        transform=ax.transAxes,
        fontsize=20,
        fontweight="bold",
        color=P.ACCENT,
    )
    ax.set(xlim=(-3, 3), ylim=(-2.8, 2.8), xlabel="방향 1", ylabel="방향 2")
    ax.xaxis.label.set_size(17)
    ax.yaxis.label.set_size(17)
    ax.set_aspect("equal", adjustable="box")
    sparse_ticks(ax, [-2, 0, 2], [-2, 0, 2], size=16)
    frame(ax)


ELL_JS="""var VIZMATH=(function(){return{k:function(a,b){return Math.max(a,b)/Math.min(a,b)}}})();"""
ELL_MATH={"kind":"numeric","fixture":{"balanced":[1.4,1.0],"squashed":[2.5,.1]},"claims":[{"id":"kb","shown_as":"균형 변환 κ","js":"VIZMATH.k(balanced[0],balanced[1])","ref":"Rational(14,10)/1","value":1.4,"in_asset":"κ = σmax / σmin = 1.4"},{"id":"ks","shown_as":"찌그러진 변환 κ","js":"VIZMATH.k(squashed[0],squashed[1])","ref":"Rational(25,10)/Rational(1,10)","value":25,"in_asset":"κ = σmax / σmin = 25"}]}
write_responsive_plot(
    HERE.parent/"condition-number-ellipsoid.html",
    title="condition number의 정의: 단위 원에서 타원으로",
    purpose="같은 좌표축에서 최대·최소 늘림 비율을 비교",
    h1="뭉개진 방향이 작을수록 되돌릴 때 오차가 커집니다",
    states=[
        ("balanced", "균형 잡힌 변환 — κ ≈ 1", "단위 원이 거의 둥근 타원으로 변환", ellipse),
        ("squashed", "찌그러뜨리는 변환 — κ = 25", "단위 원이 납작한 타원으로 변환", ellipse),
    ],
    mobile_draw=ellipse_narrow,
    note="2D 단면만으로도 σmax/σmin의 비율을 정확히 읽을 수 있습니다. σmin이 0에 가까워지면 rank 붕괴에 가까워집니다.",
    math=ELL_MATH,
    math_js=ELL_JS,
)


def gd_path(h1,h2,eta,steps=12):
    p=np.array([2.4,2.0]); out=[p.copy()]
    for _ in range(steps):
        p=p-eta*np.array([h1*p[0],h2*p[1]]); out.append(p.copy())
    return np.array(out)


def landscape(ax,state):
    if state=="round-bowl": h1,h2,eta=1.,1.,.35
    else: h1,h2,eta=.08,2.,.95
    xx=np.linspace(-3,3,180); yy=np.linspace(-2.5,2.5,160); X,Y=np.meshgrid(xx,yy); Z=.5*(h1*X*X+h2*Y*Y)
    levels=np.array([.1,.25,.5,1,2,4,7])
    ax.contour(X,Y,Z,levels=levels,colors=[P.PRIMARY],linewidths=1.25)
    path=gd_path(h1,h2,eta)
    ax.plot(path[:,0],path[:,1],color=P.ORANGE,marker="o",markersize=4,linewidth=2.2)
    ax.scatter([0],[0],s=65,color=P.ACCENT,zorder=5)
    ax.set(xlim=(-3,3),ylim=(-2.5,2.5),xlabel="완만한 방향 w₁",ylabel="가파른 방향 w₂")
    ax.set_aspect("equal",adjustable="box")
    ax.text(-2.75,2.15,f"κ = {max(h1,h2)/min(h1,h2):g}",fontweight="bold",color=P.ACCENT)
    frame(ax)


def landscape_narrow(ax, state):
    if state == "round-bowl":
        h1, h2, eta = 1., 1., .35
    else:
        h1, h2, eta = .08, 2., .95
    ax.figure.subplots_adjust(left=.16, right=.96, bottom=.17, top=.95)
    xx = np.linspace(-3, 3, 180)
    yy = np.linspace(-2.5, 2.5, 160)
    X, Y = np.meshgrid(xx, yy)
    Z = .5*(h1*X*X+h2*Y*Y)
    levels = np.array([.1, .25, .5, 1, 2, 4, 7])
    ax.contour(X, Y, Z, levels=levels, colors=[P.PRIMARY], linewidths=2)
    path = gd_path(h1, h2, eta)
    ax.plot(
        path[:, 0],
        path[:, 1],
        color=P.ORANGE,
        marker="o",
        markersize=6.5,
        linewidth=3.5,
    )
    ax.scatter([0], [0], s=125, color=P.ACCENT, zorder=5)
    ax.annotate(
        "출발",
        path[0],
        xytext=(-38, 8),
        textcoords="offset points",
        fontsize=17,
        color=P.ORANGE,
        fontweight="bold",
    )
    ax.text(
        .04,
        .91,
        f"κ = {max(h1,h2)/min(h1,h2):g}",
        transform=ax.transAxes,
        fontsize=20,
        fontweight="bold",
        color=P.ACCENT,
    )
    ax.set(xlim=(-3, 3), ylim=(-2.5, 2.5), xlabel="완만한 w₁", ylabel="가파른 w₂")
    ax.xaxis.label.set_size(17)
    ax.yaxis.label.set_size(17)
    ax.set_aspect("equal", adjustable="box")
    sparse_ticks(ax, [-2, 0, 2], [-2, 0, 2], size=16)
    frame(ax)


GD_JS="""var VIZMATH=(function(){function k(a,b){return Math.max(a,b)/Math.min(a,b)}return{k:k}})();"""
GD_MATH={"kind":"numeric","fixture":{"round_h":[1,1],"narrow_h":[.08,2]},"claims":[{"id":"kr","shown_as":"둥근 지형 κ","js":"VIZMATH.k(round_h[0],round_h[1])","ref":"max(round_h)/min(round_h)","value":1,"in_asset":"κ = 1"},{"id":"kn","shown_as":"길쭉한 지형 κ","js":"VIZMATH.k(narrow_h[0],narrow_h[1])","ref":"max(narrow_h)/min(narrow_h)","value":25,"in_asset":"κ = 25"}]}
write_responsive_plot(
    HERE.parent/"loss-landscape-conditioning.html",
    title="손실 등고선과 condition number",
    purpose="같은 축에서 둥근 지형과 길쭉한 지형의 경사하강 경로 비교",
    h1="같은 출발점도 길쭉한 골짜기에서는 지그재그로 움직입니다",
    states=[
        ("round-bowl", "둥근 골짜기 — 곧장 하강", "κ=1 등고선과 곧은 경사하강 경로", landscape),
        ("narrow-valley", "길쭉한 골짜기 — 지그재그", "κ=25 등고선과 지그재그 경사하강 경로", landscape),
    ],
    mobile_draw=landscape_narrow,
    note="두 상태는 같은 좌표 범위와 같은 출발점을 씁니다. 등고선의 찌그러짐과 경로의 지그재그를 직접 비교하세요.",
    math=GD_MATH,
    math_js=GD_JS,
)

print("wrote route-C chapter 2 visualizations")
