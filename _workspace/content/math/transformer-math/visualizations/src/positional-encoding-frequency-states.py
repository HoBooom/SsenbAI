#!/usr/bin/env python3
"""Path C: sinusoidal positional-encoding frequencies as tokenised SVG."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]
sys.path.insert(0, str(ROOT / "tools" / "viz"))
import numpy as np
from mplsvg import L, P, write2d_mpl
from frame_geometry import lock_frame_geometry

OUT = str(Path(__file__).resolve().parent.parent / "positional-encoding-frequency-states.html")
D_MODEL = 64
POS = np.linspace(0, 50, 500)

def pe(i):
    return np.sin(POS / (10000 ** (2 * i / D_MODEL)))

def base(ax):
    ax.set_xlim(0, 50); ax.set_ylim(-1.2, 1.2)
    ax.axhline(0, color=P.FAINT, linewidth=1)
    ax.set_xlabel(L("위치(position)", "position"), color=P.MUTED)
    ax.set_ylabel(L("PE 값", "PE value"), color=P.MUTED)
    ax.tick_params(colors=P.MUTED)
    ax.spines[["top", "right"]].set_visible(False)
    ax.spines[["left", "bottom"]].set_color(P.FAINT)

def draw_high(ax, _state):
    base(ax); ax.plot(POS, pe(0), color=P.PRIMARY, linewidth=2.4)

def draw_low(ax, _state):
    base(ax); ax.plot(POS, pe(12), color=P.ORANGE, linewidth=2.4)

def draw_combined(ax, _state):
    base(ax)
    ax.plot(POS, pe(0), color=P.PRIMARY, linewidth=2.0, label="i=0")
    ax.plot(POS, pe(4), color=P.TEAL, linewidth=2.0, label="i=4")
    ax.plot(POS, pe(12), color=P.ORANGE, linewidth=2.0, label="i=12")
    ax.axvline(12, color=P.INK, linewidth=1.4, linestyle="--")
    ax.legend(frameon=False, labelcolor=P.MUTED, loc="lower right")

MATH = {"kind":"numeric","fixture":{"d":64,"i0":0,"i12":12},"claims":[
    {"id":"wave0","js":"VIZMATH.wave(d,i0)","ref":"2*pi*10000**(Rational(2*i0,d))","value":6.283185307179586,"tol":1e-9,"in_asset":"6.3"},
    {"id":"wave12","js":"VIZMATH.wave(d,i12)","ref":"2*pi*10000**(Rational(2*i12,d))","value":198.691765315922,"tol":1e-9,"in_asset":"199"}]}
MATH_JS = "var VIZMATH={wave:function(d,i){return 2*Math.PI*Math.pow(10000,2*i/d)}};"

write2d_mpl(OUT, title="positional encoding 주파수", purpose="차원마다 위치 변화 속도가 다름",
    h1="차원마다 다른 속도의 위치 신호", states=[
      ("high-freq", L("낮은 차원 번호 — 빠른 변화","low dimension — high frequency"), "i=0 고주파 PE 곡선", draw_high),
      ("low-freq", L("높은 차원 번호 — 느린 변화","high dimension — low frequency"), "i=12 저주파 PE 곡선", draw_low),
      ("combined", L("여러 차원 겹침 — 위치 지문","combined dimensions — position fingerprint"), "세 주파수와 위치 12", draw_combined)],
    readout=[(L("i=0 파장","i=0 wavelength"),"약 6.3"),(L("i=12 파장","i=12 wavelength"),"약 199")],
    note="입력은 position과 차원 번호이고 출력은 PE row:(d_model,)입니다. 빠른·느린 파형의 값 묶음은 embedding row에 더해져 다음 X row로 전달됩니다.", math=MATH, math_js=MATH_JS, w=7.2, h=3.5, seed="n/a")
lock_frame_geometry(OUT, 7.2, 3.5)
