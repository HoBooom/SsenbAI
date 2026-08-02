#!/usr/bin/env python3
"""Build the exposed information-theory-loss v3.1 HTML assets.

Legacy frame renderers and WebP files stay in place.  Each legacy renderer also
has a sibling ``*.v2-frames.py.bak``.  Numeric plots use mplsvg (path C), while
the two calculation grids and the decision pipeline use direct HTML/SVG (path A).
All fixtures and state counts are inherited from the v2 assets.
"""
from __future__ import annotations

import json
import math
import os
import re
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[6]
sys.path.insert(0, str(ROOT / "tools" / "viz"))
from mplsvg import L, P, write2d_mpl  # noqa: E402

BASE = Path(__file__).resolve().parent.parent
SEED = 7


def _axes(ax, xlim, ylim, xlabel="", ylabel=""):
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    ax.grid(axis="y", color=P.HAIRLINE, linewidth=0.9, zorder=0)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color(P.FAINT)
    ax.tick_params(colors=P.MUTED, labelsize=8.5)
    if xlabel:
        ax.set_xlabel(xlabel, color=P.MUTED, fontsize=9.5)
    if ylabel:
        ax.set_ylabel(ylabel, color=P.MUTED, fontsize=9.5)


def _normalize_viewboxes(path: Path) -> None:
    """Keep state geometry fixed and make generated plots readable in Korean/mobile."""
    doc = path.read_text(encoding="utf-8")
    boxes = [tuple(map(float, x)) for x in re.findall(
        r'viewBox="([\d.\-]+) ([\d.\-]+) ([\d.]+) ([\d.]+)"', doc)]
    if boxes:
        x0 = min(x for x, y, w, h in boxes)
        y0 = min(y for x, y, w, h in boxes)
        x1 = max(x + w for x, y, w, h in boxes)
        y1 = max(y + h for x, y, w, h in boxes)
        common = f"{x0:g} {y0:g} {x1-x0:g} {y1-y0:g}"
        doc = re.sub(r'viewBox="[\d.\-]+ [\d.\-]+ [\d.]+ [\d.]+"',
                     f'viewBox="{common}"', doc)
    doc = doc.replace('<html lang="en">', '<html lang="ko">', 1)
    mobile_css = (
        "\n/* Round 3: retain the mobile legibility floor without crowding plot labels. */\n"
        ".stage svg{max-height:430px;margin-inline:auto}\n"
        "@media(max-width:420px){.stage svg text{font-size:16px!important}}\n"
    )
    if "Round 3: retain the mobile legibility floor" not in doc:
        doc = doc.replace("</style>", mobile_css + "</style>", 1)
    path.write_text(doc, encoding="utf-8")


def _write_c(viz_id, *, title, purpose, h1, states, math_spec, math_js,
             note, legend=None, readout=None, w=7.0, h=3.7, seed="fixture"):
    out = BASE / f"{viz_id}.html"
    write2d_mpl(
        str(out), title=title, purpose=purpose,
        kicker=L("정보이론 · 손실함수", "INFORMATION THEORY · LOSS"), h1=h1,
        states=states, legend=legend, readout=readout, note=note,
        math=math_spec, math_js=math_js, seed=seed, w=w, h=h,
    )
    _normalize_viewboxes(out)


COMMON_JS = """
var VIZMATH=(function(){
  function entropy(p){return -p.reduce(function(s,x){return x>0?s+x*Math.log(x):s},0)}
  function info(p){return -Math.log(p)}
  function ce(p,q){return -p.reduce(function(s,x,i){return s+x*Math.log(q[i])},0)}
  function kl(p,q){return p.reduce(function(s,x,i){return s+x*Math.log(x/q[i])},0)}
  function softmaxAt(z,i){var m=Math.max.apply(null,z),e=z.map(function(x){return Math.exp(x-m)}),s=e.reduce(function(a,b){return a+b},0);return e[i]/s}
  function weightedECE(conf,acc,count){var n=count.reduce(function(a,b){return a+b},0);return conf.reduce(function(s,c,i){return s+Math.abs(c-acc[i])*count[i]/n},0)}
  function sum(a){return a.reduce(function(x,y){return x+y},0)}
  function add(a,b){return a+b}
  function id(x){return x}
  return {entropy:entropy,info:info,ce:ce,kl:kl,softmaxAt:softmaxAt,weightedECE:weightedECE,sum:sum,add:add,id:id};
})();
if(typeof module!=="undefined") module.exports=VIZMATH;
"""


def build_information_surprise():
    fixtures = {"p-100": 1.0, "p-050": 0.5, "p-001": 0.01}

    def draw(ax, state):
        p = fixtures[state]
        info = -math.log(p)
        if abs(info) < 1e-12:
            info = 0.0
        # 두 서로 다른 단위를 한 축 높이로 속이지 않도록 각자의 기준으로 정규화합니다.
        vals = [p, info / 5.0]
        _axes(ax, (-0.65, 1.65), (0, 1.28))
        ax.bar([0, 1], vals, color=[P.PRIMARY, P.ORANGE], width=0.52, zorder=3)
        ax.set_xticks([0, 1], [L("확률 p(x)", "probability p(x)"),
                              L("정보량 I(x)", "information I(x)")])
        ax.set_yticks([])
        ax.text(0, vals[0] + 0.045, f"{p:.2f}", ha="center", color=P.PRIMARY,
                fontweight="bold", fontsize=11)
        ax.text(1, vals[1] + 0.045, f"{info:.2f} nat", ha="center", color=P.ORANGE,
                fontweight="bold", fontsize=11)
        ax.text(0.5, 1.22, L("각 막대는 자기 단위의 공통 상한으로 비교합니다",
                             "Each bar uses its own fixed unit scale"),
                ha="center", va="top", color=P.MUTED, fontsize=8.5)

    math_spec = {"kind": "numeric", "fixture": {"p": 0.01}, "claims": [
        {"id": "rare-information", "shown_as": "p=0.01일 때 4.61 nat",
         "js": "VIZMATH.info(p)", "ref": "-log(p)", "value": -math.log(0.01),
         "tol": 5e-3, "in_asset": False}]}
    _write_c("information-surprise-states", title="정보량 — 확률과 놀라움",
             purpose="확률이 작아질수록 -ln p가 커지는 방향을 같은 세 fixture로 비교",
             h1=L("드문 사건일수록 더 많은 정보를 줍니다",
                  "Rarer events carry more information"),
             states=[
                 ("p-100", L("확률 1.0 — 놀라움 0", "p 1.0 — surprise 0"),
                  L("확률 1이고 정보량 0인 확실한 사건", "Certain event"), draw),
                 ("p-050", L("확률 0.5 — 놀라움 0.69", "p 0.5 — surprise 0.69"),
                  L("확률 0.5이고 정보량 0.69인 동전 사건", "Coin-flip event"), draw),
                 ("p-001", L("확률 0.01 — 놀라움 4.61", "p 0.01 — surprise 4.61"),
                  L("확률 0.01이고 정보량 4.61인 희귀 사건", "Rare event"), draw),
             ], math_spec=math_spec, math_js=COMMON_JS,
             note='<math><mrow><mi>I</mi><mo>(</mo><mi>x</mi><mo>)</mo><mo>=</mo><mo>&#8722;</mo><mi>ln</mi><mo> </mo><mi>p</mi><mo>(</mo><mi>x</mi><mo>)</mo></mrow></math> &#8212; 왼쪽 확률이 작아질수록 오른쪽 정보량은 커집니다.')


def build_entropy_shape():
    peaked = [0.90, 0.04, 0.03, 0.02, 0.01]
    uniform = [0.20] * 5
    data = {"peaked": peaked, "uniform": uniform}

    def draw(ax, state):
        p = data[state]
        hval = -sum(x * math.log(x) for x in p if x > 0)
        _axes(ax, (-0.55, 4.55), (0, 1.03), ylabel=L("확률", "probability"))
        ax.bar(range(5), p, color=P.PRIMARY, width=0.62, zorder=3)
        ax.set_xticks(range(5), [f"class {x}" for x in "ABCDE"])
        for i, x in enumerate(p):
            ax.text(i, x + 0.025, f"{x:.2f}", ha="center", fontsize=8.5, color=P.INK)
        ax.text(4.42, 0.93, f"H(p) = {hval:.2f} nat", ha="right", color=P.ACCENT,
                fontsize=11, fontweight="bold")

    math_spec = {"kind": "numeric", "fixture": {"p": peaked}, "claims": [
        {"id": "peaked-entropy", "shown_as": "뾰족한 분포 H=0.45",
         "js": "VIZMATH.entropy(p)", "ref": "-sum(x*log(x) for x in p if x>0)",
         "value": -sum(x * math.log(x) for x in peaked), "tol": 5e-3,
         "in_asset": False}]}
    _write_c("entropy-shape-states", title="분포 모양과 엔트로피",
             purpose="같은 5-class에서 뾰족함과 균등함의 평균 놀라움을 비교",
             h1=L("확률이 퍼질수록 평균 놀라움이 커집니다",
                  "Entropy grows as probability spreads"),
             states=[
                 ("peaked", L("뾰족한 분포 — entropy 낮음", "Peaked — low entropy"),
                  L("한 클래스에 0.90이 몰린 분포", "One class holds 0.90"), draw),
                 ("uniform", L("균등한 분포 — entropy 높음", "Uniform — high entropy"),
                  L("다섯 클래스가 모두 0.20인 분포", "Five equal classes"), draw),
             ], math_spec=math_spec, math_js=COMMON_JS,
             note='<math><mrow><mi>H</mi><mo>(</mo><mi>p</mi><mo>)</mo><mo>=</mo><mo>&#8722;</mo><mo>&#8721;</mo><msub><mi>p</mi><mi>i</mi></msub><mi>ln</mi><msub><mi>p</mi><mi>i</mi></msub></mrow></math> &#8212; 낮은 entropy는 확신의 정도이지 정답 보증이 아닙니다.')


def build_cross_entropy():
    p = [0.0, 0.0, 1.0, 0.0]
    qs = {"good": [0.05, 0.10, 0.80, 0.05],
          "mixed": [0.20, 0.25, 0.40, 0.15],
          "bad": [0.35, 0.35, 0.10, 0.20]}

    def draw(ax, state):
        q = qs[state]
        ce = -math.log(q[2])
        x = np.arange(4)
        _axes(ax, (-0.65, 3.65), (0, 1.12), ylabel=L("확률", "probability"))
        ax.bar(x - 0.18, p, width=0.34, facecolor=P.PAPER, edgecolor=P.INK,
               linewidth=1.8, zorder=2)
        ax.bar(x + 0.18, q, width=0.34, color=P.PRIMARY, zorder=3)
        ax.set_xticks(x, [f"class {i}" + (L(" (정답)", " (correct)") if i == 2 else "")
                          for i in range(4)])
        ax.annotate(f"-ln {q[2]:.2f} = {ce:.4f}", xy=(2.18, q[2]),
                    xytext=(0.55, 0.92), color=P.ACCENT, fontweight="bold",
                    arrowprops=dict(arrowstyle="->", color=P.ACCENT, lw=1.6))

    math_spec = {"kind": "numeric", "fixture": {"p": p, "q": qs["good"]},
                 "claims": [{"id": "good-ce", "shown_as": "good CE 0.2231",
                             "js": "VIZMATH.ce(p,q)",
                             "ref": "-sum(x*log(y) for x,y in zip(p,q))",
                             "value": -math.log(0.8), "tol": 5e-5,
                             "in_asset": False}]}
    _write_c("cross-entropy-penalty-states", title="교차 엔트로피 벌점",
             purpose="정답 one-hot은 고정하고 정답 클래스 확률만 바뀔 때 벌점의 변화를 비교",
             h1=L("정답 클래스에 준 확률 하나가 벌점을 가릅니다",
                  "The correct-class probability controls the penalty"),
             states=[
                 ("good", L("좋은 예측(good) — 벌점 낮음", "Good — low penalty"),
                  L("정답 확률 0.80, CE 0.2231", "Correct probability 0.80"), draw),
                 ("mixed", L("애매한 예측(unsure) — 벌점 중간", "Unsure — medium penalty"),
                  L("정답 확률 0.40, CE 0.9163", "Correct probability 0.40"), draw),
                 ("bad", L("나쁜 예측(bad) — 벌점 높음", "Bad — high penalty"),
                  L("정답 확률 0.10, CE 2.3026", "Correct probability 0.10"), draw),
             ], math_spec=math_spec, math_js=COMMON_JS,
             legend=[(L("정답 p", "target p"), "var(--viz-ink)"),
                     (L("예측 q", "prediction q"), "var(--viz-primary)")],
             note='원-핫 정답에서는 <math><mrow><mi>H</mi><mo>(</mo><mi>p</mi><mo>,</mo><mi>q</mi><mo>)</mo><mo>=</mo><mo>&#8722;</mo><mi>ln</mi><mi>q</mi><mo>(</mo><mi>y</mi><mo>)</mo></mrow></math> 한 항만 남습니다.')


def _gaussian(x, mu, sigma):
    return np.exp(-0.5 * ((x - mu) / sigma) ** 2) / (sigma * np.sqrt(2 * np.pi))


def build_kl_divergence():
    cfg = {"similar": (0.5, 1.0, 0.125), "different": (2.5, 1.5, 1.5166666666666666)}
    xs = np.linspace(-6, 8, 500)

    def draw(ax, state):
        mu, sigma, klv = cfg[state]
        pp = _gaussian(xs, 0, 1)
        qq = _gaussian(xs, mu, sigma)
        _axes(ax, (-6, 8), (0, 0.47), xlabel="x", ylabel=L("밀도", "density"))
        ax.fill_between(xs, 0, np.minimum(pp, qq), color=P.PRIMARY_SOFT, zorder=1)
        ax.plot(xs, pp, color=P.INK, lw=2.5, zorder=3)
        ax.plot(xs, qq, color=P.PRIMARY, lw=2.5, zorder=3)
        ax.text(-0.8, 0.42, L("기준 p", "reference p"), color=P.INK, fontweight="bold")
        ax.text(mu + 0.25, float(qq.max()) + 0.025, L("비교 q", "comparison q"),
                color=P.PRIMARY, fontweight="bold")
        ax.text(7.6, 0.055, f"D_KL(p||q) = {klv:.2f} nat", ha="right", va="bottom",
                color=P.ACCENT, fontweight="bold")

    math_spec = {"kind": "numeric", "fixture": {"mu_p": 0, "s_p": 1,
                 "mu_q": 2.5, "s_q": 1.5}, "claims": [
        {"id": "gaussian-kl", "shown_as": "멀어진 상태 KL 1.52",
         "js": "0.5*((s_p*s_p+(mu_p-mu_q)*(mu_p-mu_q))/(s_q*s_q)-1+2*Math.log(s_q/s_p))",
         "ref": "((s_p**2+(mu_p-mu_q)**2)/(s_q**2)-1+2*log(s_q/s_p))/2",
         "value": 1.5166666666666666, "tol": 5e-3, "in_asset": False}]}
    _write_c("kl-divergence-states", title="두 분포의 KL 발산",
             purpose="같은 기준 p에서 q의 위치와 폭이 달라질 때 D_KL(p||q)를 비교",
             h1=L("KL은 겹침 넓이가 아니라 p가 보는 로그 비율입니다",
                  "KL is an expected log ratio, not overlap area"),
             states=[
                 ("similar", L("q가 p와 비슷 — 겹침 큼", "q close to p"),
                  L("p와 q가 가까워 KL 0.12", "Nearby distributions"), draw),
                 ("different", L("q가 p와 멀다 — 겹침 작음", "q far from p"),
                  L("q가 멀고 넓어져 KL 1.52", "Separated distributions"), draw),
             ], math_spec=math_spec, math_js=COMMON_JS,
             note='옅은 겹침은 모양을 비교하는 보조 표시입니다. 정의는 <math><mrow><msub><mi>D</mi><mi>KL</mi></msub><mo>(</mo><mi>p</mi><mo>&#8741;</mo><mi>q</mi><mo>)</mo><mo>=</mo><msub><mi>E</mi><mi>p</mi></msub><mo>[</mo><mi>ln</mi><mfrac><mi>p</mi><mi>q</mi></mfrac><mo>]</mo></mrow></math>입니다.')


def build_kl_family():
    xs = np.linspace(-4.5, 7.5, 500)
    pp = _gaussian(xs, 0, 1)
    qq = _gaussian(xs, 3, 1.3)
    configs = {
        "vae": (L("prior p(z)", "prior p(z)"), L("잠재 q(z|x)", "latent q(z|x)"),
                "D_KL(q||p)", "q"),
        "distillation": (L("teacher p", "teacher p"), L("student q", "student q"),
                         "D_KL(p||q)", "p"),
        "rlhf": (L("원본 정책 p", "reference policy p"), L("새 정책 q", "new policy q"),
                 "D_KL(q||p)", "q"),
    }

    def draw(ax, state):
        pl, ql, formula, first = configs[state]
        _axes(ax, (-4.5, 7.5), (0, 0.5), xlabel=L("결과 공간", "outcome space"))
        ax.plot(xs, pp, color=P.INK, lw=3.4 if first == "p" else 2.2, zorder=3)
        ax.plot(xs, qq, color=P.PRIMARY, lw=3.4 if first == "q" else 2.2, zorder=3)
        ax.fill_between(xs, 0, qq, color=P.PRIMARY_SOFT, zorder=1)
        ax.text(0, 0.43, pl + (L(" · 첫 인자", " · first") if first == "p" else ""),
                ha="center", color=P.INK, fontweight="bold")
        ax.text(3.1, 0.355, ql + (L(" · 첫 인자", " · first") if first == "q" else ""),
                ha="center", color=P.PRIMARY, fontweight="bold")
        ax.annotate(L("가깝게 유지", "keep close"), xy=(0.55, 0.23), xytext=(2.65, 0.23),
                    color=P.ACCENT, fontweight="bold", ha="center",
                    arrowprops=dict(arrowstyle="->", color=P.ACCENT, lw=2.0))
        ax.text(7.15, 0.035, formula, ha="right", va="bottom",
                color=P.ACCENT, fontweight="bold")

    math_spec = {"kind": "numeric", "fixture": {"p": [0.7, 0.2, 0.1],
                 "q": [0.5, 0.3, 0.2]}, "claims": [
        {"id": "direction-diff", "shown_as": "인자 방향에 따라 값이 달라짐",
         "js": "VIZMATH.kl(p,q)-VIZMATH.kl(q,p)",
         "ref": "sum(x*log(x/y) for x,y in zip(p,q))-sum(y*log(y/x) for x,y in zip(p,q))",
         "value": sum(x*math.log(x/y) for x,y in zip([.7,.2,.1],[.5,.3,.2]))
                  - sum(y*math.log(y/x) for x,y in zip([.7,.2,.1],[.5,.3,.2])),
         "tol": 1e-9, "in_asset": False}]}
    _write_c("kl-pull-family-states", title="AI 속 KL의 방향 계약",
             purpose="VAE·증류·RLHF에서 첫 인자와 둘째 인자의 역할을 상태별로 구분",
             h1=L("공통점은 가깝게 두기, 차이점은 첫 인자입니다",
                  "The shared goal is closeness; the first argument differs"),
             states=[
                 ("vae", L("VAE — 잠재분포를 prior로", "VAE — latent to prior"),
                  L("D_KL(q||p): 잠재 q가 첫 인자", "latent q is first"), draw),
                 ("distillation", L("지식 증류 — student를 teacher로", "Distillation"),
                  L("D_KL(p||q): teacher p가 첫 인자", "teacher p is first"), draw),
                 ("rlhf", L("RLHF — 새 정책을 원본 곁에", "RLHF"),
                  L("D_KL(q||p): 새 정책 q가 첫 인자", "new policy q is first"), draw),
             ], math_spec=math_spec, math_js=COMMON_JS,
             note='곡선의 거리감만 보지 말고 <math><mrow><msub><mi>D</mi><mi>KL</mi></msub><mo>(</mo><mtext>첫 인자</mtext><mo>&#8741;</mo><mtext>둘째 인자</mtext><mo>)</mo></mrow></math>의 역할을 먼저 읽으세요.')


def build_softmax_transform():
    z = [2.0, 1.0, 0.3, -1.0]
    ez = np.exp(np.array(z) - max(z)); prob = (ez / ez.sum()).tolist()
    data = {"raw-scores": z, "probabilities": prob}

    def draw(ax, state):
        vals = data[state]
        ylim = (-1.35, 2.65) if state == "raw-scores" else (0, 0.75)
        _axes(ax, (-0.6, 3.6), ylim,
              ylabel=L("점수", "score") if state == "raw-scores" else L("확률", "probability"))
        colors = [P.ACCENT if i == 0 else P.PRIMARY for i in range(4)]
        ax.bar(range(4), vals, color=colors, width=0.62, zorder=3)
        ax.axhline(0, color=P.FAINT, lw=1)
        ax.set_xticks(range(4), [f"class {x}" for x in "ABCD"])
        for i, v in enumerate(vals):
            ax.text(i, v + (0.055 if v >= 0 else -0.13), f"{v:.4f}" if state == "probabilities" else f"{v:.1f}",
                    ha="center", va="bottom" if v >= 0 else "top", fontsize=8.5)
        ax.text(3.45, ylim[1] * .88, (f"sum = {sum(vals):.1f}" if state == "raw-scores" else f"sum = {sum(vals):.4f}"),
                ha="right", color=P.ACCENT, fontweight="bold")

    math_spec = {"kind": "numeric", "fixture": {"z": z}, "claims": [
        {"id": "softmax-top", "shown_as": "class A probability 0.6249",
         "js": "VIZMATH.softmaxAt(z,0)",
         "ref": "exp(z[0]-max(z))/sum(exp(x-max(z)) for x in z)",
         "value": prob[0], "tol": 5e-5, "in_asset": False}]}
    _write_c("softmax-transform-states", title="softmax 변환",
             purpose="동일 logits가 양수·합 1의 확률로 바뀌되 순위는 유지됨을 비교",
             h1=L("점수의 순위는 유지되고 확률 조건이 생깁니다",
                  "Rank is preserved while probability constraints appear"),
             states=[
                 ("raw-scores", L("원시 점수(raw logits)", "Raw logits"),
                  L("음수와 합 2.3을 포함한 원시 점수", "Raw scores include negatives"), draw),
                 ("probabilities", L("softmax 확률(probabilities)", "Softmax probabilities"),
                  L("모두 양수이고 합이 1인 확률", "Positive probabilities summing to one"), draw),
             ], math_spec=math_spec, math_js=COMMON_JS,
             note='안정화한 <math><mrow><mi>softmax</mi><mo>(</mo><mi>z</mi><mo>&#8722;</mo><mi>max</mi><mo>(</mo><mi>z</mi><mo>)</mo><mo>)</mo></mrow></math>로도 같은 확률을 얻습니다.')


def _calibration_fixture(gap):
    rng = np.random.default_rng(SEED)
    conf = rng.uniform(0.5, 1.0, size=4000)
    correct = (rng.uniform(size=4000) < np.clip(conf - gap, 0, 1)).astype(float)
    edges = np.array([.5, .6, .7, .8, .9, 1.0])
    rows = []
    for i, (lo, hi) in enumerate(zip(edges[:-1], edges[1:])):
        mask = (conf >= lo) & ((conf < hi) if i < 4 else (conf <= hi))
        rows.append((float(conf[mask].mean()), float(correct[mask].mean()), int(mask.sum())))
    return rows


CAL_WELL = _calibration_fixture(0.0)
CAL_OVER = _calibration_fixture(0.18)


def build_calibration_reliability():
    data = {"well-calibrated": CAL_WELL, "overconfident": CAL_OVER}

    def draw(ax, state):
        rows = data[state]
        xs = [r[0] for r in rows]; ys = [r[1] for r in rows]; ns = [r[2] for r in rows]
        ece = sum(abs(x-y)*n/4000 for x,y,n in rows)
        _axes(ax, (0.48, 1.01), (0.30, 1.01),
              xlabel=L("평균 confidence", "mean confidence"), ylabel=L("구간 정답률", "bin accuracy"))
        ax.plot([.5, 1], [.5, 1], color=P.MUTED, ls="--", lw=1.5)
        for x, y in zip(xs, ys):
            ax.plot([x, x], [x, y], color=P.ORANGE, lw=1.2)
        ax.plot(xs, ys, color=P.PRIMARY, marker="o", markersize=6, lw=2.2)
        ax.text(.995, .36, f"weighted ECE = {ece:.3f}", ha="right", color=P.ACCENT,
                fontweight="bold")
        ax.text(.51, .98, L("seed 7 · N=4000 · 5 bins", "seed 7 · N=4000 · 5 bins"),
                va="top", color=P.MUTED, fontsize=8.5)

    conf = [r[0] for r in CAL_OVER]; acc = [r[1] for r in CAL_OVER]; count = [r[2] for r in CAL_OVER]
    ece = sum(abs(c-a)*n/4000 for c,a,n in CAL_OVER)
    math_spec = {"kind": "numeric", "fixture": {"conf": conf, "acc": acc, "count": count},
                 "claims": [{"id": "weighted-ece", "shown_as": "가중 ECE 0.174",
                             "js": "VIZMATH.weightedECE(conf,acc,count)",
                             "ref": "sum(n*abs(c-a) for c,a,n in zip(conf,acc,count))/sum(count)",
                             "value": ece, "tol": 5e-4, "in_asset": False}]}
    _write_c("calibration-reliability-states", title="Reliability diagram",
             purpose="같은 seed·표본·bin에서 평균 confidence와 정답률의 관계를 비교",
             h1=L("대각선과의 차이는 이 평가 모집단의 집계 신호입니다",
                  "Distance from the diagonal is an aggregate signal"),
             states=[
                 ("well-calibrated", L("잘 보정된 모델", "Well-calibrated model"),
                  L("가중 ECE 0.011, 대각선 가까운 점", "Weighted ECE 0.011"), draw),
                 ("overconfident", L("과신 모델", "Overconfident model"),
                  L("가중 ECE 0.174, 대각선 아래 점", "Weighted ECE 0.174"), draw),
             ], math_spec=math_spec, math_js=COMMON_JS, seed="numpy default_rng(7)",
             readout=[(L("평가 표본", "samples"), "4000"), (L("bin 수", "bins"), "5")],
             note='ECE가 작아도 개별 입력·하위집단·분포 이동의 확률을 보증하지 않습니다. 여기서는 두 상태 모두 <math><mfrac><mrow><mo>|</mo><msub><mi>B</mi><mi>m</mi></msub><mo>|</mo></mrow><mi>n</mi></mfrac></math> 가중치를 사용합니다.', w=6.6, h=4.0)


def build_ece_binning():
    rows = CAL_OVER
    conf = [r[0] for r in rows]; acc = [r[1] for r in rows]; count = [r[2] for r in rows]
    gap = [abs(c-a) for c,a in zip(conf,acc)]
    contrib = [g*n/4000 for g,n in zip(gap,count)]
    labels = ["0.5–0.6", "0.6–0.7", "0.7–0.8", "0.8–0.9", "0.9–1.0"]

    def draw(ax, state):
        x = np.arange(5)
        if state == "conf-vs-acc":
            _axes(ax, (-.65, 4.65), (0, 1.05), ylabel=L("값", "value"))
            ax.bar(x-.18, conf, .34, facecolor=P.PRIMARY_SOFT, edgecolor=P.PRIMARY, linewidth=1.7)
            ax.bar(x+.18, acc, .34, color=P.PRIMARY)
            for i,(c,a) in enumerate(zip(conf,acc)):
                ax.text(i-.18,c+.018,f"{c:.3f}",ha="center",fontsize=7.5)
                ax.text(i+.18,a+.018,f"{a:.3f}",ha="center",fontsize=7.5)
        elif state == "gaps":
            _axes(ax, (-.65, 4.65), (0, .24), ylabel=L("절댓값 gap", "absolute gap"))
            ax.bar(x, gap, .58, color=P.ORANGE)
            for i,g in enumerate(gap): ax.text(i,g+.008,f"{g:.3f}",ha="center",fontsize=8)
        else:
            _axes(ax, (-.65, 4.65), (0, .055), ylabel=L("ECE 기여분", "ECE contribution"))
            ax.bar(x, contrib, .58, color=P.PRIMARY)
            for i,(v,n) in enumerate(zip(contrib,count)):
                ax.text(i, v * .52, f"n={n}", ha="center", va="center",
                        rotation=90, color=P.PAPER, fontsize=7.2,
                        fontweight="bold")
                ax.text(i, v + .0015, f"{v:.4f}", ha="center", fontsize=7.2)
            ax.text(4.55,.051,f"sum = {sum(contrib):.3f}",ha="right",color=P.ACCENT,fontweight="bold")
        ax.set_xticks(x, labels)
        ax.text(.01,.97,L("seed 7 · N=4000", "seed 7 · N=4000"),transform=ax.transAxes,va="top",color=P.MUTED,fontsize=8)

    ece = sum(contrib)
    math_spec = {"kind": "numeric", "fixture": {"conf": conf, "acc": acc, "count": count},
                 "claims": [{"id": "ece-sum", "shown_as": "가중합 ECE 0.174",
                             "js": "VIZMATH.weightedECE(conf,acc,count)",
                             "ref": "sum(n*abs(c-a) for c,a,n in zip(conf,acc,count))/sum(count)",
                             "value": ece, "tol": 5e-4, "in_asset": False}]}
    _write_c("ece-binning-states", title="ECE의 bin별 가중합",
             purpose="동일 다섯 bin에서 confidence·정답률, gap, 표본 비중 기여분을 순서대로 관찰",
             h1=L("gap에 표본 비중을 곱해야 ECE가 됩니다",
                  "ECE weights each gap by its bin share"),
             states=[
                 ("conf-vs-acc", L("구간별 confidence vs 정답률", "Confidence vs accuracy"),
                  L("각 bin의 두 평균을 나란히 비교", "Compare the two bin averages"), draw),
                 ("gaps", L("구간별 gap", "Per-bin gap"),
                  L("각 bin의 절댓값 차이", "Absolute gap per bin"), draw),
                 ("weighted-sum", L("표본 비중으로 가중 → ECE 0.174", "Weighted sum → ECE 0.174"),
                  L("gap에 bin 표본 비중을 곱해 합산", "Weight gaps by sample share"), draw),
             ], math_spec=math_spec, math_js=COMMON_JS, seed="numpy default_rng(7)",
             legend=[(L("confidence", "confidence"), "var(--viz-primary-soft)"),
                     (L("정답률", "accuracy"), "var(--viz-primary)")],
             note='<math><mrow><mi>ECE</mi><mo>=</mo><mo>&#8721;</mo><mfrac><mrow><mo>|</mo><msub><mi>B</mi><mi>m</mi></msub><mo>|</mo></mrow><mi>n</mi></mfrac><mo>|</mo><mi>acc</mi><mo>&#8722;</mo><mi>conf</mi><mo>|</mo></mrow></math> &#8212; 단순 gap 평균이 아니라 표본 비중 가중합입니다.')


def build_ce_decomposition():
    p = [.7,.2,.1]; q=[.5,.3,.2]
    hp = -sum(x*math.log(x) for x in p)
    klv = sum(x*math.log(x/y) for x,y in zip(p,q))
    ce = -sum(x*math.log(y) for x,y in zip(p,q))

    def draw(ax,state):
        _axes(ax, (-.8,2.5),(0,1.02),ylabel="nat")
        ax.set_xticks([])
        ax.bar([0],[hp],.62,facecolor=P.PAPER,edgecolor=P.INK,linewidth=2)
        ax.text(0,hp/2,f"H(p) = {hp:.4f}",ha="center",va="center",fontweight="bold")
        if state in ("add-kl","equals-ce"):
            ax.bar([0],[klv],.62,bottom=[hp],color=P.PRIMARY)
            ax.text(0,hp+klv+.025,f"D_KL={klv:.4f}",ha="center",color=P.PRIMARY,fontweight="bold")
        if state=="equals-ce":
            ax.bar([1.5],[ce],.62,color=P.ACCENT)
            # Keep both white labels fully inside the narrow coral bar on mobile.
            # Separate lines preserve the term/value pairing without relying on
            # matplotlib's newline spacing, which mobile font overrides can crowd.
            ax.text(1.5, ce * .58, "H(p,q)", ha="center", va="center",
                    color=P.PAPER, fontweight="bold")
            ax.text(1.5, ce * .42, f"{ce:.4f}", ha="center", va="center",
                    color=P.PAPER, fontweight="bold")
            ax.plot([-.3,1.8],[ce,ce],color=P.MUTED,ls="--")

    math_spec={"kind":"numeric","fixture":{"p":p,"q":q},"claims":[
        {"id":"decomposition","shown_as":"H(p)+KL=H(p,q)",
         "js":"VIZMATH.entropy(p)+VIZMATH.kl(p,q)-VIZMATH.ce(p,q)",
         "ref":"(-sum(x*log(x) for x in p)+sum(x*log(x/y) for x,y in zip(p,q)))-(-sum(x*log(y) for x,y in zip(p,q)))",
         "value":0,"tol":1e-9,"in_asset":False}]}
    _write_c("ce-decomposition-states",title="교차 엔트로피의 두 조각",
             purpose="기존 p,q fixture에서 H(p), D_KL(p||q), H(p,q)의 높이 관계를 비교",
             h1=L("총 벌점은 원래 불확실성과 초과 벌점의 합입니다","Cross-entropy is entropy plus excess penalty"),
             states=[("entropy-only",L("H(p)만","H(p) only"),L("H(p)=0.8018만 표시","Only entropy"),draw),
                     ("add-kl",L("+ D_KL 쌓기","Add D_KL"),L("KL 0.0851을 위에 쌓음","Stack KL"),draw),
                     ("equals-ce",L("= H(p,q)","Equals H(p,q)"),L("합과 CE 높이 0.8869 일치","Equal total heights"),draw)],
             math_spec=math_spec,math_js=COMMON_JS,
             note='<math><mrow><mi>H</mi><mo>(</mo><mi>p</mi><mo>,</mo><mi>q</mi><mo>)</mo><mo>=</mo><mi>H</mi><mo>(</mo><mi>p</mi><mo>)</mo><mo>+</mo><msub><mi>D</mi><mi>KL</mi></msub><mo>(</mo><mi>p</mi><mo>&#8741;</mo><mi>q</mi><mo>)</mo></mrow></math> &#8212; 이 분해는 첫 인자가 p인 방향 계약입니다.')


def build_rlhf_anchor():
    xs=np.linspace(-4,8,500)
    configs={"original":None,"reward-only":(3.5,1.4,P.ORANGE),"with-kl":(1.0,1.1,P.PRIMARY)}
    def draw(ax,state):
        _axes(ax,(-4,8),(0,.52),xlabel=L("설명용 정책 좌표","illustrative policy coordinate"))
        pp=_gaussian(xs,0,1);ax.plot(xs,pp,color=P.INK,lw=2.8)
        ax.annotate(L("원본 정책 p","reference policy p"), xy=(0, .40), xytext=(-3.7, .47),
                    ha="left", va="top", color=P.INK, fontweight="bold",
                    arrowprops=dict(arrowstyle="->", color=P.INK, lw=1.4))
        cfg=configs[state]
        if cfg:
            mu,sig,color=cfg;qq=_gaussian(xs,mu,sig);ax.plot(xs,qq,color=color,lw=2.8)
            ax.fill_between(xs,0,qq,color=P.PRIMARY_SOFT,zorder=1)
            ax.annotate("",xy=(mu,.055),xytext=(0,.055),arrowprops=dict(arrowstyle="->",color=color,lw=2.4))
            ax.text(mu/2,.075,f"shift = {mu:.1f}",ha="center",color=color,fontweight="bold")
        ax.text(7.7,.47,L("fixture — reward/β 계산 결과 아님","fixture — not derived from reward/β"),
                ha="right",va="top",color=P.ACCENT,fontweight="bold",fontsize=8.5)
    math_spec={"kind":"numeric","fixture":{"reward_shift":3.5,"kl_shift":1.0},"claims":[
        {"id":"illustrative-gap","shown_as":"두 설명용 shift 차이 2.5","js":"reward_shift-kl_shift",
         "ref":"reward_shift-kl_shift","value":2.5,"tol":0,"in_asset":False}]}
    _write_c("rlhf-kl-anchor-states",title="RLHF의 KL 정박 효과",
             purpose="고정 설명용 shift로 KL 유무의 정성적 이동 차이를 비교하되 계산 결과로 오인하지 않게 표시",
             h1=L("KL은 이탈에 비용을 붙이지만 실제 이동량은 β와 reward가 정합니다","KL penalizes drift; reward and beta determine the amount"),
             states=[("original",L("원래 정책","Original policy"),L("기준 분포 p만 표시","Reference p only"),draw),
                     ("reward-only",L("보상만 — 멀리 이탈","Reward only — far drift"),L("설명용 shift 3.5","Illustrative shift 3.5"),draw),
                     ("with-kl",L("KL penalty — 곁에 정박","KL penalty — anchored"),L("설명용 shift 1.0","Illustrative shift 1.0"),draw)],
             math_spec=math_spec,math_js=COMMON_JS,
             note='shift 3.5와 1.0은 기존 학습 의도를 보존한 설명용 fixture입니다. 실제 이동량은 <math><mi>reward</mi><mo>&#8722;</mo><mi>&#946;</mi><msub><mi>D</mi><mi>KL</mi></msub></math> 최적화 결과로 따로 측정해야 합니다.')


TOKENS = """:root{--viz-ink:#37352f;--viz-muted:#787774;--viz-hairline:#e9e9e7;--viz-faint:#d3d1cb;--viz-paper:#ffffff;--viz-cream:#f7f6f3;--viz-primary:#2a6fdb;--viz-primary-deep:#1c4fa0;--viz-primary-soft:#e3ecfb;--viz-orange:#e07b16;--viz-orange-soft:#f8e8d4;--viz-accent:#eb5757;--viz-accent-soft:#fdeaea;--viz-font:Inter,Pretendard,-apple-system,BlinkMacSystemFont,sans-serif}"""


def _direct_html(viz_id, title, purpose, states, groups, math_spec, math_js, note, english=None):
    english = english or {}
    state_english = english.get("states", {})
    buttons = "" if len(states)==1 else '<div class="steps" role="group" aria-label="상태 선택">' + "".join(
        f'<button type="button" data-state="{sid}" data-en="{state_english.get(sid, {}).get("label", "")}" aria-pressed="{str(i==0).lower()}" aria-label="{aria}">{label}</button>'
        for i,(sid,label,aria) in enumerate(states)) + "</div>"
    body = "".join(f'<g class="frame{(" on" if i==0 else "")}" data-state="{sid}">{groups[sid]}</g>'
                   for i,(sid,_,_) in enumerate(states))
    doc=f'''<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{title}</title><style>{TOKENS}*{{box-sizing:border-box}}body{{margin:0;padding:14px;color:var(--viz-ink);font-family:var(--viz-font);background:var(--viz-paper)}}.kicker{{color:var(--viz-accent);font-size:11px;font-weight:800;letter-spacing:.08em}}h1{{font-size:clamp(18px,4vw,26px);line-height:1.2;margin:5px 0 10px}}.steps{{display:flex;gap:5px;flex-wrap:wrap;margin:0 0 9px}}button{{border:1px solid var(--viz-faint);border-radius:3px;background:var(--viz-paper);color:var(--viz-ink);padding:7px 9px;font-weight:700}}button[aria-pressed="true"]{{background:var(--viz-ink);color:var(--viz-paper);border-color:var(--viz-ink)}}.stage{{border:1px solid var(--viz-hairline);border-radius:4px;background:var(--viz-cream);padding:8px}}svg{{display:block;width:100%;height:auto;max-height:430px}}.frame{{display:none}}.frame.on{{display:block}}text{{font-family:var(--viz-font);fill:var(--viz-ink)}}.svg-math{{display:flex;align-items:center;justify-content:center;width:100%;height:100%;font:800 22px var(--viz-font);color:var(--viz-ink);text-align:center}}.svg-math.primary{{color:var(--viz-primary)}}.svg-math.accent{{color:var(--viz-accent)}}.muted{{fill:var(--viz-muted)}}.primary{{fill:var(--viz-primary)}}.accent{{fill:var(--viz-accent)}}.box{{fill:var(--viz-paper);stroke:var(--viz-ink);stroke-width:2}}.soft{{fill:var(--viz-primary-soft);stroke:var(--viz-primary);stroke-width:2}}.warn{{fill:var(--viz-orange-soft);stroke:var(--viz-orange);stroke-width:2}}.arrow{{stroke:var(--viz-primary);stroke-width:3;fill:none;marker-end:url(#arrow)}}.branch{{stroke:var(--viz-primary);stroke-width:3;fill:none}}.note{{font-size:13px;line-height:1.5;margin:10px 2px 0;color:var(--viz-muted)}}@media(max-width:420px){{body{{padding:8px}}button{{font-size:11px;padding:6px}}.stage{{padding:3px}}.stage svg text{{font-size:22px!important}}.pipeline text{{font-size:24px!important}}.svg-math{{font-size:21px}}}}</style></head><body><!-- purpose: {purpose}; source: fixed fixture; seed: n/a --><div class="kicker">정보이론 · 손실함수</div><h1 data-en="{english.get('title', '')}">{title}</h1>{buttons}<div class="stage"><svg viewBox="0 0 760 430" role="img" aria-label="{purpose}" data-en="{english.get('purpose', '')}"><defs><marker id="arrow" refX="9" refY="5" markerWidth="10" markerHeight="10" orient="auto-start-reverse"><path d="M 0 0 L 10 5 L 0 10 z" fill="var(--viz-primary)"/></marker></defs>{body}</svg></div><p class="note" data-en="{english.get('note', '')}">{note}</p><script type="application/json" id="viz-math">{json.dumps(math_spec,ensure_ascii=False,separators=(',',':'))}</script><script id="viz-math-js">{math_js}</script><script>(function(){{var bs=document.querySelectorAll('button[data-state]'),gs=document.querySelectorAll('.frame');bs.forEach(function(b){{b.addEventListener('click',function(){{bs.forEach(function(x){{x.setAttribute('aria-pressed',String(x===b))}});gs.forEach(function(g){{g.classList.toggle('on',g.getAttribute('data-state')===b.getAttribute('data-state'))}})}})}})}})();</script></body></html>'''
    if viz_id == "loss-family-pipeline":
        doc = doc.replace(".pipeline text{font-size:24px!important}",
                          ".pipeline-mobile{display:none}")
        mobile_pipeline = '''<div class="pipeline-mobile" role="img" aria-label="확률 분포를 비교하면 세 손실 계약으로 갈라지고, 아니면 정보이론 지도 밖이며, calibration은 분류 평가 계약에서 확인합니다">
<div class="mobile-question">식이 확률 분포를 비교하나요?</div>
<div class="mobile-split"><div class="mobile-out"><strong>아니오 → 지도 밖</strong><span>MSE · ranking · distance/margin</span></div><div class="mobile-in"><strong>예 → 아래 세 계약</strong><span>이름보다 계산식과 역할 확인</span></div></div>
<div class="mobile-contract"><strong>분류 · LLM · InfoNCE</strong><b>H(p,q)</b><span>정답 사건 p → softmax q</span></div>
<div class="mobile-contract"><strong>지식 증류</strong><b>D_KL(p||q)</b><span>teacher p → student q</span></div>
<div class="mobile-contract"><strong>VAE · RLHF</strong><b>D_KL(q||p)</b><span>움직이는 q → 기준 p</span></div>
<div class="mobile-cal"><strong>분류 confidence ↓</strong><span>정답 사건 + confidence + 평가 모집단이 있을 때 calibration을 확인합니다.</span></div>
</div>'''
        mobile_css = '''<style>
.pipeline-mobile{display:none}
@media(max-width:420px){
  .stage>svg{display:none}.pipeline-mobile{display:grid;gap:7px;font-size:13px;line-height:1.35}
  .pipeline-mobile *{min-width:0;overflow-wrap:anywhere}
  .mobile-question{border:2px solid var(--viz-ink);background:var(--viz-paper);padding:9px;text-align:center;font-size:15px;font-weight:900}
  .mobile-split{display:grid;grid-template-columns:1fr;gap:7px}
  .mobile-out,.mobile-in,.mobile-contract,.mobile-cal{border:2px solid var(--viz-primary);background:var(--viz-primary-soft);padding:8px;border-radius:3px;display:grid;gap:3px}
  .mobile-out{border-color:var(--viz-orange);background:var(--viz-orange-soft)}
  .mobile-out span,.mobile-in span,.mobile-contract span,.mobile-cal span{color:var(--viz-muted);font-size:12px}
  .mobile-contract b{color:var(--viz-primary);font-size:14px}
  .mobile-cal{border-color:var(--viz-ink);background:var(--viz-paper)}
}
</style>'''
        doc = doc.replace("</head>", mobile_css + "</head>", 1)
        doc = doc.replace("</svg></div><p class=\"note\">",
                          "</svg>" + mobile_pipeline + "</div><p class=\"note\">", 1)
    if viz_id == "softmax-stability-states":
        mobile_softmax = '''<div class="softmax-mobile" aria-label="softmax 안정화 모바일 계산판">
<div class="mobile-frame frame on" data-state="overflow">
  <div class="mobile-label" data-en="input logits">입력 logits</div>
  <div class="mobile-number-row"><b>1000</b><b>999</b><b>998</b></div>
  <div class="mobile-arrow" aria-hidden="true">↓</div><div class="mobile-op" data-en="apply exponential">exp(·) 적용</div>
  <div class="mobile-arrow" aria-hidden="true">↓</div><div class="mobile-number-row danger"><b>inf</b><b>inf</b><b>inf</b></div>
  <div class="mobile-result danger"><strong data-en="normalization fails">정규화 실패</strong><b>inf / inf → nan</b></div>
</div>
<div class="mobile-frame frame" data-state="shifted">
  <div class="mobile-label" data-en="subtract maximum 1000">최댓값 1000을 먼저 뺍니다</div>
  <div class="mobile-op"><span data-en="z minus max z">z − max(z)</span></div>
  <div class="mobile-arrow" aria-hidden="true">↓</div><div class="mobile-number-row safe"><b>0</b><b>−1</b><b>−2</b></div>
  <div class="mobile-arrow" aria-hidden="true">↓</div><div class="mobile-op safe" data-en="apply exponential">exp(·) 적용</div>
  <div class="mobile-arrow" aria-hidden="true">↓</div><div class="mobile-number-row safe"><b>1.000</b><b>0.368</b><b>0.135</b></div>
  <div class="mobile-result safe"><strong data-en="finite sum">합 1.503</strong><span data-en="all finite">모두 유한</span></div>
</div>
<div class="mobile-frame frame" data-state="same-result">
  <div class="mobile-label" data-en="finite exponential blocks">유한한 지수 블록</div>
  <div class="mobile-number-row safe"><b>1.000</b><b>0.368</b><b>0.135</b></div>
  <div class="mobile-arrow" aria-hidden="true">↓</div><div class="mobile-op" data-en="divide each by 1.503">각 값을 합 1.503으로 나누기</div>
  <div class="mobile-arrow" aria-hidden="true">↓</div><div class="mobile-number-row safe result"><b>0.665</b><b>0.245</b><b>0.090</b></div>
  <div class="mobile-equation"><math aria-label="두 softmax 식은 같다"><mfrac><msup><mi>e</mi><mi>z</mi></msup><mrow><mo>Σ</mo><msup><mi>e</mi><mi>z</mi></msup></mrow></mfrac><mo>=</mo><mfrac><msup><mi>e</mi><mrow><mi>z</mi><mo>−</mo><mi>m</mi></mrow></msup><mrow><mo>Σ</mo><msup><mi>e</mi><mrow><mi>z</mi><mo>−</mo><mi>m</mi></mrow></msup></mrow></mfrac></math></div>
  <div class="mobile-result safe"><strong data-en="mathematically identical">수학적으로 동일</strong><span data-en="computationally safe">계산은 안전</span></div>
</div></div>'''
        mobile_softmax_css = '''<style>
.softmax-mobile{display:none}
@media(max-width:420px){
  .stage>svg{display:none}.softmax-mobile{display:block}
  .softmax-mobile .mobile-frame.on{display:grid;gap:7px}.softmax-mobile .mobile-frame:not(.on){display:none}
  .mobile-label{text-align:center;color:var(--viz-muted);font-size:13px;font-weight:800}
  .mobile-number-row{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:7px}
  .mobile-number-row b{min-width:0;border:2px solid var(--viz-ink);background:var(--viz-paper);border-radius:3px;padding:10px 2px;text-align:center;font-size:19px;font-variant-numeric:tabular-nums}
  .mobile-number-row.safe b{border-color:var(--viz-primary);background:var(--viz-primary-soft);color:var(--viz-primary)}
  .mobile-number-row.danger b{border-color:var(--viz-orange);background:var(--viz-orange-soft);color:var(--viz-accent)}
  .mobile-number-row.result b{font-size:20px}
  .mobile-arrow{text-align:center;color:var(--viz-primary);font-size:20px;font-weight:900;line-height:1}
  .mobile-op,.mobile-result,.mobile-equation{border:1px solid var(--viz-faint);background:var(--viz-paper);border-radius:3px;padding:8px;text-align:center;font-size:14px;font-weight:800}
  .mobile-op.safe,.mobile-result.safe{border:2px solid var(--viz-primary);background:var(--viz-primary-soft);color:var(--viz-primary)}
  .mobile-result.danger{display:grid;gap:3px;border:2px solid var(--viz-orange);background:var(--viz-orange-soft);color:var(--viz-accent);font-size:16px}
  .mobile-result.safe{display:flex;justify-content:center;gap:8px;align-items:baseline;font-size:15px}
  .mobile-equation{font-size:17px;overflow:hidden}
}
</style>'''
        doc = doc.replace("</head>", mobile_softmax_css + "</head>", 1)
        doc,count = re.subn(r'</svg></div>(<p class="note")',
                            lambda m: "</svg>" + mobile_softmax + "</div>" + m.group(1),
                            doc,count=1)
        assert count == 1, "softmax mobile insertion anchor lost"
    (BASE/f"{viz_id}.html").write_text(doc,encoding="utf-8")


def build_one_hot_grid():
    q=[.05,.10,.80,.05];p=[0,0,1,0];neg=[-math.log(x) for x in q];prod=[x*y for x,y in zip(p,neg)]
    labels=["q(x)","−ln q(x)","p(x) one-hot","곱한 결과"]
    vals=[[f"{x:.2f}" for x in q],[f"{x:.2f}" for x in neg],[str(x) for x in p],["0","0","0.2231","0"]]
    parts=[]
    for r,(lab,row) in enumerate(zip(labels,vals)):
        y=52+r*82;parts.append(f'<text x="145" y="{y+29}" text-anchor="end" font-size="18" font-weight="800">{lab}</text>')
        for c,v in enumerate(row):
            x=165+c*102;cls="soft" if c==2 else "box";parts.append(f'<rect class="{cls}" x="{x}" y="{y}" width="86" height="54" rx="3"/><text x="{x+43}" y="{y+34}" text-anchor="middle" font-size="18" font-weight="800">{v}</text>')
    parts.append('<text x="369" y="397" text-anchor="middle" class="accent" font-size="19" font-weight="900">합 = H(p,q) = 0.2231</text>')
    groups={"grid":"".join(parts)}
    spec={"kind":"numeric","fixture":{"p":p,"q":q},"claims":[{"id":"one-hot-ce","shown_as":"H(p,q)=0.2231","js":"VIZMATH.ce(p,q)","ref":"-sum(x*log(y) for x,y in zip(p,q))","value":-math.log(.8),"tol":5e-5,"in_asset":"0.2231"}]}
    _direct_html("one-hot-mask-grid","one-hot이 한 항만 남기는 계산 격자","p의 0이 비정답 항을 지우고 class 2의 0.2231만 남김",[("grid","계산 격자","one-hot 계산 격자")],groups,spec,COMMON_JS,'원-핫의 0은 비정답 열을 없애고, 정답 class 2의 <math><mrow><mo>−</mo><mi>ln</mi><mn>0.80</mn><mo>=</mo><mn>0.2231</mn></mrow></math>만 남깁니다.')


def build_softmax_stability():
    card_x = (122, 310, 498)

    def cards(values, y, klass="box", number_class="", prefix=""):
        out = []
        for i, (x, value) in enumerate(zip(card_x, values)):
            out.append(
                f'<rect class="{klass}" x="{x}" y="{y}" width="140" height="62" rx="3"/>'
                f'<text x="{x + 70}" y="{y + 40}" text-anchor="middle" '
                f'class="{number_class}" font-size="24" font-weight="900" '
                f'data-en="{prefix}{value}">{value}</text>'
            )
        return "".join(out)

    overflow = ''.join([
        '<text x="380" y="31" text-anchor="middle" class="muted" font-size="15" '
        'font-weight="800" data-en="input logits">입력 logits</text>',
        cards(("1000", "999", "998"), 48, prefix="logit "),
        '<path class="arrow" d="M380 112 V143"/>',
        '<rect class="warn" x="310" y="145" width="140" height="42" rx="3"/>',
        '<text x="380" y="172" text-anchor="middle" font-size="19" font-weight="900" '
        'data-en="apply exponential">exp(·) 적용</text>',
        '<path class="arrow" d="M380 189 V220"/>',
        cards(("inf", "inf", "inf"), 222, "warn", "accent", "exp result "),
        '<rect class="warn" x="122" y="318" width="516" height="70" rx="3"/>',
        '<text x="380" y="347" text-anchor="middle" class="accent" font-size="20" '
        'font-weight="900" data-en="normalization fails">정규화 실패</text>',
        '<text x="380" y="374" text-anchor="middle" class="accent" font-size="22" '
        'font-weight="900" data-en="infinity divided by infinity becomes nan">inf / inf → nan</text>',
    ])
    shifted = ''.join([
        '<text x="380" y="28" text-anchor="middle" class="muted" font-size="15" '
        'font-weight="800" data-en="subtract the maximum 1000">최댓값 1000을 먼저 뺍니다</text>',
        '<rect class="box" x="154" y="42" width="452" height="46" rx="3"/>',
        '<text x="380" y="72" text-anchor="middle" font-size="19" font-weight="900" '
        'data-en="z minus max z">z − max(z)</text>',
        '<path class="arrow" d="M380 90 V112"/>',
        cards(("0", "−1", "−2"), 114, "soft", "primary", "shifted logit "),
        '<path class="arrow" d="M380 178 V207"/>',
        '<rect class="soft" x="310" y="209" width="140" height="40" rx="3"/>',
        '<text x="380" y="235" text-anchor="middle" class="primary" font-size="19" '
        'font-weight="900" data-en="apply exponential">exp(·) 적용</text>',
        '<path class="arrow" d="M380 251 V278"/>',
        cards(("1.000", "0.368", "0.135"), 280, "soft", "primary", "exp result "),
        '<rect class="box" x="218" y="367" width="324" height="44" rx="3"/>',
        '<text x="380" y="395" text-anchor="middle" class="primary" font-size="19" '
        'font-weight="900" data-en="finite sum 1.503">합 1.503 · 모두 유한</text>',
    ])
    same_result = ''.join([
        '<text x="380" y="29" text-anchor="middle" class="muted" font-size="15" '
        'font-weight="800" data-en="finite exponential blocks">유한한 지수 블록</text>',
        cards(("1.000", "0.368", "0.135"), 46, "soft", "primary", "exp result "),
        '<rect class="box" x="245" y="133" width="270" height="44" rx="3"/>',
        '<text x="380" y="161" text-anchor="middle" font-size="19" font-weight="900" '
        'data-en="divide each value by 1.503">각 값을 합 1.503으로 나누기</text>',
        '<path class="arrow" d="M380 179 V205"/>',
        cards(("0.665", "0.245", "0.090"), 207, "soft", "primary", "softmax "),
        '<foreignObject x="120" y="292" width="520" height="58"><div xmlns="http://www.w3.org/1999/xhtml" '
        'class="svg-math"><math aria-label="두 softmax 식은 같다"><mfrac><msup><mi>e</mi><mi>z</mi></msup>'
        '<mrow><mo>Σ</mo><msup><mi>e</mi><mi>z</mi></msup></mrow></mfrac><mo>=</mo>'
        '<mfrac><msup><mi>e</mi><mrow><mi>z</mi><mo>−</mo><mi>m</mi></mrow></msup>'
        '<mrow><mo>Σ</mo><msup><mi>e</mi><mrow><mi>z</mi><mo>−</mo><mi>m</mi></mrow></msup>'
        '</mrow></mfrac></math></div></foreignObject>',
        '<rect class="soft" x="218" y="362" width="324" height="48" rx="3"/>',
        '<text x="380" y="392" text-anchor="middle" class="primary" font-size="20" '
        'font-weight="900" data-en="mathematically identical, computationally safe">수학적으로 동일 · 계산은 안전</text>',
    ])
    groups={"overflow":overflow,"shifted":shifted,"same-result":same_result}
    z=[1000,999,998]
    spec={"kind":"numeric","fixture":{"z":z},"claims":[{"id":"stable-top","shown_as":"첫 확률 0.665","js":"VIZMATH.softmaxAt(z,0)","ref":"exp(z[0]-max(z))/sum(exp(x-max(z)) for x in z)","value":1/(1+math.exp(-1)+math.exp(-2)),"tol":5e-4,"in_asset":"0.665"}]}
    states=[("overflow","그대로 exp — overflow","큰 logits가 inf가 되는 상태"),("shifted","최댓값 빼기 — 안전","최댓값을 빼 유한하게 계산하는 상태"),("same-result","결과는 동일","안정화 전후 softmax가 같은 상태")]
    _direct_html("softmax-stability-states","softmax 안정화 — 같은 식, 안전한 순서","큰 logits에 exp를 직접 적용한 실패와 최댓값 빼기 경로를 비교",states,groups,spec,COMMON_JS,'최댓값 <math><mi>m</mi><mo>=</mo><mi>max</mi><mo>(</mo><mi>z</mi><mo>)</mo></math>을 빼면 수학적 결과와 순위는 유지되면서 overflow를 피합니다.', english={
        "title": "Softmax stabilization — same formula, safe order",
        "purpose": "Compare direct exponentiation failure with the maximum-shift path",
        "note": "Subtracting the maximum preserves the mathematical result and ranking while avoiding overflow.",
        "states": {
            "overflow": {"label": "Direct exp — overflow"},
            "shifted": {"label": "Subtract maximum — safe"},
            "same-result": {"label": "Same result"},
        },
    })


def build_mutual_information_grid():
    def cell(x, y, value, accent=False):
        klass = "soft" if accent else "box"
        return (f'<rect class="{klass}" x="{x}" y="{y}" width="118" height="62" rx="3"/>'
                f'<text x="{x + 59}" y="{y + 39}" text-anchor="middle" font-size="22" font-weight="900">{value}</text>')

    actual = [
        '<text x="380" y="42" text-anchor="middle" font-size="22" font-weight="900" data-en="Joint probability">실제 결합확률</text>',
        '<text x="216" y="92" text-anchor="middle" class="muted" font-size="17">Y = 0</text>',
        '<text x="348" y="92" text-anchor="middle" class="muted" font-size="17">Y = 1</text>',
        '<text x="505" y="92" text-anchor="middle" class="muted" font-size="17" data-en="row sum">행의 합</text>',
        '<text x="104" y="143" text-anchor="middle" class="muted" font-size="17">X = 0</text>',
        '<text x="104" y="219" text-anchor="middle" class="muted" font-size="17">X = 1</text>',
        cell(157, 108, "0.40", True), cell(289, 108, "0.10"),
        cell(157, 184, "0.10"), cell(289, 184, "0.40", True),
        '<text x="505" y="147" text-anchor="middle" class="primary" font-size="22" font-weight="900">0.50</text>',
        '<text x="505" y="223" text-anchor="middle" class="primary" font-size="22" font-weight="900">0.50</text>',
        '<text x="104" y="302" text-anchor="middle" class="muted" font-size="17" data-en="column sum">열의 합</text>',
        '<text x="216" y="302" text-anchor="middle" class="primary" font-size="22" font-weight="900">0.50</text>',
        '<text x="348" y="302" text-anchor="middle" class="primary" font-size="22" font-weight="900">0.50</text>',
        '<text x="380" y="374" text-anchor="middle" class="muted" font-size="18" data-en="Each row and column sums to 0.50">각 행과 열의 합은 모두 0.50</text>',
    ]
    independent = [
        '<text x="380" y="48" text-anchor="middle" font-size="22" font-weight="900" data-en="Independent product">주변확률의 독립 곱</text>',
        '<foreignObject x="185" y="60" width="390" height="48"><div xmlns="http://www.w3.org/1999/xhtml" class="svg-math"><math aria-label="0.50 곱하기 0.50은 0.25이며 모든 칸이 같습니다"><mn>0.50</mn><mo>×</mo><mn>0.50</mn><mo>=</mo><mn>0.25</mn><mtext>&#160;— 모든 칸</mtext></math></div></foreignObject>',
        cell(193, 118, "0.25"), cell(325, 118, "0.25"),
        cell(193, 194, "0.25"), cell(325, 194, "0.25"),
        '<foreignObject x="140" y="282" width="480" height="50"><div xmlns="http://www.w3.org/1999/xhtml" class="svg-math accent"><math aria-label="실제 결합표는 독립표와 다릅니다"><mtext>실제 결합표</mtext><mo>≠</mo><mtext>독립표</mtext></math></div></foreignObject>',
        '<text x="380" y="360" text-anchor="middle" class="muted" font-size="18" data-en="X and Y are not independent">X와 Y는 독립이 아님</text>',
    ]
    mi_sum = [
        '<text x="380" y="48" text-anchor="middle" font-size="22" font-weight="900" data-en="Cell contributions">네 칸의 기여량</text>',
        '<rect class="soft" x="92" y="91" width="576" height="66" rx="3"/>',
        '<foreignObject x="130" y="98" width="500" height="52"><div xmlns="http://www.w3.org/1999/xhtml" class="svg-math primary"><math aria-label="0.40인 두 칸은 각각 양의 0.1880만큼 기여합니다"><mtext>0.40인 두 칸:</mtext><mspace width="0.4em"/><mn>2</mn><mo>×</mo><mo>(</mo><mo>+</mo><mn>0.1880</mn><mo>)</mo></math></div></foreignObject>',
        '<rect class="warn" x="92" y="176" width="576" height="66" rx="3"/>',
        '<foreignObject x="130" y="183" width="500" height="52"><div xmlns="http://www.w3.org/1999/xhtml" class="svg-math"><math aria-label="0.10인 두 칸은 각각 음의 0.0916만큼 기여합니다"><mtext>0.10인 두 칸:</mtext><mspace width="0.4em"/><mn>2</mn><mo>×</mo><mo>(</mo><mo>−</mo><mn>0.0916</mn><mo>)</mo></math></div></foreignObject>',
        '<path class="arrow" d="M380 251 V297"/>',
        '<foreignObject x="180" y="306" width="400" height="58"><div xmlns="http://www.w3.org/1999/xhtml" class="svg-math accent" style="font-size:28px"><math aria-label="상호정보량은 0.1927 나트입니다"><mi>I</mi><mo>(</mo><mi>X</mi><mo>;</mo><mi>Y</mi><mo>)</mo><mo>=</mo><mn>0.1927</mn><mtext>&#160;nat</mtext></math></div></foreignObject>',
        '<text x="380" y="392" text-anchor="middle" class="muted" font-size="17" data-en="positive MI implies dependence">0보다 큼 → 함께 움직이는 정보가 있음</text>',
    ]
    groups = {"joint": "".join(actual), "independent": "".join(independent),
              "mi-sum": "".join(mi_sum)}
    spec = {"kind": "numeric", "fixture": {"p_hi": 0.4, "p_lo": 0.1, "p_ind": 0.25},
            "claims": [{"id": "mi-total", "shown_as": "MI = 0.1927 nat",
                        "js": "VIZMATH.mi2(p_hi,p_lo,p_ind)",
                        "ref": "2*(p_hi*log(p_hi/p_ind))+2*(p_lo*log(p_lo/p_ind))",
                        "value": 2 * 0.4 * math.log(0.4 / 0.25) + 2 * 0.1 * math.log(0.1 / 0.25),
                        "tol": 5e-5, "in_asset": "0.1927"}]}
    js = COMMON_JS + "\nVIZMATH.mi2=function(a,b,c){return 2*a*Math.log(a/c)+2*b*Math.log(b/c)};"
    states = [("joint", "1. 결합표", "행과 열의 합을 포함한 실제 2×2 결합분포"),
              ("independent", "2. 독립표", "두 주변분포를 곱해 만든 독립표"),
              ("mi-sum", "3. MI 합", "네 칸의 기여량을 더한 상호정보량")]
    _direct_html("mutual-information-joint-grid", "결합표에서 상호정보량까지",
                 "결합표에서 주변분포를 구하고 독립표와 비교해 네 칸의 상호정보량을 합하는 과정",
                 states, groups, spec, js,
                 '실제 결합표와 독립표의 차이를 네 칸에서 합하면 <math aria-label="I X 세미콜론 Y는 0.1927 나트"><mrow><mi>I</mi><mo>(</mo><mi>X</mi><mo>;</mo><mi>Y</mi><mo>)</mo><mo>=</mo><mn>0.1927</mn><mtext>&#160;nat</mtext></mrow></math>입니다. 0이 아니므로 두 변수가 공유하는 정보가 있습니다.',
                 {"title": "Mutual information from a joint table",
                  "purpose": "derive both marginals, build the independent product, and sum the four MI contributions",
                  "note": "I(X;Y)=0.1927 nat. The nonzero gap from the independent table is shared information.",
                  "states": {"joint": {"label": "Joint table"}, "independent": {"label": "Independent table"}, "mi-sum": {"label": "MI sum"}}})


def build_log_sum_exp_grid():
    original = ('<text x="380" y="50" text-anchor="middle" font-size="22" font-weight="900" data-en="Original form">원래 식</text>'
                '<foreignObject x="230" y="72" width="300" height="50"><div xmlns="http://www.w3.org/1999/xhtml" class="svg-math"><math aria-label="z는 2, 1, 0 벡터입니다"><mi>z</mi><mo>=</mo><mo>[</mo><mn>2</mn><mo>,</mo><mn>1</mn><mo>,</mo><mn>0</mn><mo>]</mo></math></div></foreignObject>'
                '<rect class="box" x="95" y="140" width="570" height="70" rx="3"/>'
                '<foreignObject x="105" y="149" width="550" height="52"><div xmlns="http://www.w3.org/1999/xhtml" class="svg-math"><math aria-label="7.38906 더하기 2.71828 더하기 1은 11.10734입니다"><mn>7.38906</mn><mo>+</mo><mn>2.71828</mn><mo>+</mo><mn>1</mn><mo>=</mo><mn>11.10734</mn></math></div></foreignObject>'
                '<path class="arrow" d="M380 220 V275"/>'
                '<foreignObject x="190" y="288" width="380" height="62"><div xmlns="http://www.w3.org/1999/xhtml" class="svg-math primary" style="font-size:27px"><math aria-label="11.1073의 로그는 2.4076입니다"><mi>log</mi><mo>(</mo><mn>11.1073</mn><mo>)</mo><mo>=</mo><mn>2.4076</mn></math></div></foreignObject>')
    shifted = ('<text x="380" y="50" text-anchor="middle" font-size="22" font-weight="900" data-en="Max-shift form">최댓값을 뺀 식</text>'
               '<foreignObject x="165" y="72" width="430" height="50"><div xmlns="http://www.w3.org/1999/xhtml" class="svg-math"><math aria-label="m은 2이고 이동한 z는 0, 음의 1, 음의 2입니다"><mi>m</mi><mo>=</mo><mn>2</mn><mspace width="0.7em"/><mi>z</mi><mo>−</mo><mi>m</mi><mo>=</mo><mo>[</mo><mn>0</mn><mo>,</mo><mo>−</mo><mn>1</mn><mo>,</mo><mo>−</mo><mn>2</mn><mo>]</mo></math></div></foreignObject>'
               '<rect class="soft" x="75" y="140" width="610" height="70" rx="3"/>'
               '<foreignObject x="105" y="149" width="550" height="52"><div xmlns="http://www.w3.org/1999/xhtml" class="svg-math primary"><math aria-label="2 더하기 1 더하기 0.3679 더하기 0.1353의 로그"><mn>2</mn><mo>+</mo><mi>log</mi><mo>(</mo><mn>1</mn><mo>+</mo><mn>0.3679</mn><mo>+</mo><mn>0.1353</mn><mo>)</mo></math></div></foreignObject>'
               '<path class="arrow" d="M380 220 V275"/>'
               '<foreignObject x="170" y="288" width="420" height="62"><div xmlns="http://www.w3.org/1999/xhtml" class="svg-math primary" style="font-size:27px"><math aria-label="2 더하기 1.5032의 로그는 2.4076입니다"><mn>2</mn><mo>+</mo><mi>log</mi><mo>(</mo><mn>1.5032</mn><mo>)</mo><mo>=</mo><mn>2.4076</mn></math></div></foreignObject>')
    groups = {"original": original, "shifted": shifted}
    value = math.log(math.exp(2) + math.exp(1) + 1)
    spec = {"kind": "numeric", "fixture": {"z0": 2, "z1": 1, "z2": 0},
            "claims": [{"id": "lse-equality", "shown_as": "두 경로 모두 2.4076",
                        "js": "VIZMATH.lse3(z0,z1,z2)",
                        "ref": "log(exp(z0)+exp(z1)+exp(z2))", "value": value,
                        "tol": 5e-5, "in_asset": "2.4076"}]}
    js = COMMON_JS + "\nVIZMATH.lse3=function(a,b,c){var m=Math.max(a,b,c);return m+Math.log(Math.exp(a-m)+Math.exp(b-m)+Math.exp(c-m))};"
    states = [("original", "1. 원래 식", "로짓 2, 1, 0의 지수를 직접 더하는 계산"),
              ("shifted", "2. 최댓값 빼기", "최댓값을 먼저 빼는 동치인 log-sum-exp 계산")]
    _direct_html("log-sum-exp-equality-grid", "두 계산 경로, 하나의 log-sum-exp 값",
                 "로짓 2, 1, 0에서 원래 식과 최댓값 빼기 식이 같은 결과를 내는지 비교",
                 states, groups, spec, js,
                 '두 경로 모두 <math aria-label="2.4076"><mn>2.4076</mn></math>을 만듭니다. 최댓값을 먼저 빼는 경로는 큰 로짓에서도 지수가 폭발하지 않습니다.',
                 {"title": "Two paths, one log-sum-exp value",
                  "purpose": "compare direct and maximum-shift calculations for logits two, one, zero",
                  "note": "Both paths return 2.4076. The max-shift path also stays finite for large logits.",
                  "states": {"original": {"label": "Original form"}, "shifted": {"label": "Max-shift form"}}})


def build_loss_pipeline():
    groups={"pipeline":'''<g class="pipeline"><text x="380" y="32" text-anchor="middle" class="muted" font-size="15">계산식 → 안/밖 → 역할 → 방향 → 평가 조건</text><rect class="box" x="255" y="55" width="250" height="52" rx="3"/><text x="380" y="87" text-anchor="middle" font-size="18" font-weight="900">식이 확률 분포를 비교하나요?</text><path class="arrow" d="M255 81 H240"/><rect class="warn" x="20" y="43" width="220" height="76" rx="3"/><text x="130" y="68" text-anchor="middle" font-size="15" font-weight="800">아니오 · 지도 밖</text><text x="130" y="91" text-anchor="middle" class="muted" font-size="12"><tspan x="130">MSE · ranking</tspan><tspan x="130" dy="18">distance / margin</tspan></text><path class="branch" d="M380 107 V145 M130 145 H630"/><path class="arrow" d="M130 145 V165"/><path class="arrow" d="M380 145 V165"/><path class="arrow" d="M630 145 V165"/><text x="395" y="134" class="primary" font-size="13" font-weight="800">예 · 세 계약</text><rect class="soft" x="25" y="165" width="210" height="100" rx="3"/><text x="130" y="185" text-anchor="middle" font-size="14" font-weight="900"><tspan x="130">분류 · LLM</tspan><tspan x="130" dy="18">InfoNCE contrastive</tspan></text><text x="130" y="229" text-anchor="middle" class="primary" font-size="17">H(p,q)</text><text x="130" y="251" text-anchor="middle" class="muted" font-size="12">정답 사건 p → softmax q</text><rect class="soft" x="275" y="165" width="210" height="100" rx="3"/><text x="380" y="190" text-anchor="middle" font-size="16" font-weight="900">지식 증류</text><text x="380" y="220" text-anchor="middle" class="primary" font-size="17">D_KL(p||q)</text><text x="380" y="243" text-anchor="middle" class="muted" font-size="12"><tspan x="380">teacher p</tspan><tspan x="380" dy="17">→ student q</tspan></text><rect class="soft" x="525" y="165" width="210" height="100" rx="3"/><text x="630" y="190" text-anchor="middle" font-size="16" font-weight="900">VAE · RLHF</text><text x="630" y="220" text-anchor="middle" class="primary" font-size="17">D_KL(q||p)</text><text x="630" y="243" text-anchor="middle" class="muted" font-size="12"><tspan x="630">움직이는 q</tspan><tspan x="630" dy="17">→ 기준 p</tspan></text><path class="arrow" d="M130 265 V315"/><rect class="box" x="55" y="320" width="650" height="88" rx="3"/><text x="380" y="343" text-anchor="middle" font-size="16" font-weight="900"><tspan x="380">Calibration은 정답 사건 + confidence +</tspan><tspan x="380" dy="21">평가 모집단이 정의될 때만</tspan></text><text x="380" y="391" text-anchor="middle" class="muted" font-size="13">분류만 적용 · 나머지는 평가 계약부터</text></g>'''}
    groups["pipeline"] = groups["pipeline"].replace(
        '<rect class="box" x="255" y="55" width="250" height="52" rx="3"/>',
        '<rect class="box" x="240" y="55" width="280" height="52" rx="3"/>'
    ).replace(
        '<path class="arrow" d="M255 81 H240"/><rect class="warn" x="20" y="43" width="220" height="76" rx="3"/>',
        '<path class="arrow" d="M240 81 H210"/><rect class="warn" x="20" y="43" width="190" height="76" rx="3"/>'
    ).replace('x="130" y="68"', 'x="115" y="68"').replace(
        'x="130" y="91"', 'x="115" y="91"', 1
    ).replace('<tspan x="130">MSE · ranking</tspan><tspan x="130" dy="18">distance / margin</tspan>',
              '<tspan x="115">MSE · ranking</tspan><tspan x="115" dy="18">distance / margin</tspan>')
    groups["pipeline"] = groups["pipeline"].replace(
        '<tspan x="380">Calibration은 정답 사건 + confidence +</tspan><tspan x="380" dy="21">평가 모집단이 정의될 때만</tspan>',
        '<tspan x="380">Calibration은 정답 사건 +</tspan><tspan x="380" dy="21">confidence + 평가 모집단이</tspan><tspan x="380" dy="21">정의될 때만</tspan>'
    ).replace('width="650" height="88"', 'width="650" height="100"').replace(
        'x="380" y="391"', 'x="380" y="410"')
    spec={"kind":"diagram","fixture":{},"claims":[]}
    _direct_html("loss-family-pipeline","정보이론 손실을 읽는 갈림길","계산식으로 지도 안과 밖을 가르고 CE와 두 KL 방향, calibration 성립 조건을 분리",[("pipeline","판단 지도","정보이론 손실의 적용 범위와 방향 지도")],groups,spec,"var VIZMATH={};if(typeof module!==\"undefined\")module.exports=VIZMATH;",'Contrastive는 하나의 수식 가족이 아닙니다. InfoNCE류는 softmax와 CE 갈래이고, distance/margin 방식은 지도 밖입니다. 이름보다 계산식과 <math><mrow><mi>p</mi><mo>&#8741;</mo><mi>q</mi></mrow></math> 순서를 읽으세요.')


def build_all():
    build_information_surprise(); build_entropy_shape(); build_cross_entropy()
    build_one_hot_grid(); build_kl_divergence(); build_kl_family()
    build_softmax_transform(); build_softmax_stability(); build_log_sum_exp_grid()
    build_calibration_reliability(); build_ece_binning()
    build_mutual_information_grid(); build_loss_pipeline(); build_ce_decomposition(); build_rlhf_anchor()


if __name__ == "__main__":
    builders = {
        "mutual-information-joint-grid": build_mutual_information_grid,
        "log-sum-exp-equality-grid": build_log_sum_exp_grid,
        "loss-family-pipeline": build_loss_pipeline,
        "softmax-stability-states": build_softmax_stability,
    }
    if len(sys.argv) == 1:
        build_all()
    else:
        for name in sys.argv[1:]:
            builders[name]()
