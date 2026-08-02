#!/usr/bin/env python3
"""Generate DESIGN v3.1 HTML assets for the chapter 8.1 attention calculation flow."""

from __future__ import annotations

import html
import json
import math
from pathlib import Path


OUT = Path(__file__).resolve().parent.parent

TOKENS = """:root{--viz-ink:#37352f;--viz-ink-70:rgba(55,53,47,.7);--viz-muted:#787774;--viz-hairline:#E9E9E7;--viz-faint:#D3D1CB;--viz-paper:#fff;--viz-cream:#F7F6F3;--viz-accent:#EB5757;--viz-accent-soft:rgba(235,87,87,.12);--viz-primary:#2a6fdb;--viz-primary-deep:#1c4fa0;--viz-primary-soft:#e3ecfb;--viz-orange:#e07b16;--viz-orange-soft:#f8e8d4;--viz-magenta:#c2408e;--viz-teal:#2a9d8f;--viz-yellow:#f2b705;--viz-purple:#7a4fd0;--viz-green:#1f9d76;--viz-font:'Inter','Pretendard',-apple-system,system-ui,sans-serif;--viz-radius-btn:3px;--viz-radius-panel:4px}"""

CSS = TOKENS + """
*{box-sizing:border-box}body{margin:0;background:var(--viz-paper);color:var(--viz-ink);font-family:var(--viz-font);padding:14px 14px 18px;-webkit-font-smoothing:antialiased}.kicker{font-size:11px;font-weight:800;letter-spacing:.08em;color:var(--viz-accent);margin:0 0 4px}h1{font-size:17px;font-weight:900;margin:0 0 10px;line-height:1.25}.steps{display:flex;gap:8px;margin:0 0 10px;flex-wrap:wrap}.steps button{font:inherit;font-size:12.5px;font-weight:700;padding:7px 13px;cursor:pointer;background:var(--viz-paper);color:var(--viz-ink);border:1px solid var(--viz-ink);border-radius:var(--viz-radius-btn)}.steps button:hover,.steps button[aria-pressed=true]{background:var(--viz-ink);color:var(--viz-paper)}.stage{border:1px solid var(--viz-hairline);border-radius:var(--viz-radius-panel);padding:12px;background:var(--viz-paper)}svg{width:100%;height:auto;display:block}.state[hidden]{display:none}.note{margin:10px 0 0;font-size:12.5px;line-height:1.55;color:var(--viz-ink-70)}.ink{fill:var(--viz-ink)}.muted{fill:var(--viz-muted)}.primary{fill:var(--viz-primary)}.orange{fill:var(--viz-orange)}.accent{fill:var(--viz-accent)}.label{font-size:14px;font-weight:800}.small{font-size:11.5px}.num{font-size:12px;font-weight:700;font-variant-numeric:tabular-nums}.box{fill:var(--viz-paper);stroke:var(--viz-ink);stroke-width:1.5}.box-primary{fill:var(--viz-primary-soft);stroke:var(--viz-primary);stroke-width:2}.box-orange{fill:var(--viz-orange-soft);stroke:var(--viz-orange);stroke-width:2}.hair{stroke:var(--viz-hairline);stroke-width:1}.arrow{stroke:var(--viz-primary);stroke-width:2.5;fill:none;marker-end:url(#arrow)}@media(prefers-reduced-motion:reduce){*{transition:none!important}}"""


def svg_defs() -> str:
    return '<defs><marker id="arrow" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0,0 L8,4 L0,8 Z" fill="var(--viz-primary)"/></marker></defs>'


def document(*, title: str, purpose: str, kicker: str, states: list[tuple[str, str, str]],
             math_spec: dict, math_js: str, note: str) -> str:
    groups = []
    labels = []
    for i, (ko, en, body) in enumerate(states):
        labels.append({"ko": ko, "en": en})
        groups.append(f'<g class="state" data-state="{i}"' + ('' if i == 0 else ' hidden') + f'>{body}</g>')
    return f'''<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"/><meta name="viewport" content="width=device-width,initial-scale=1"/><title>{html.escape(title)}</title>
<!-- Purpose: {html.escape(purpose)} Data: fixed fixture. Seed: n/a. DESIGN v3.1. -->
<style>{CSS}</style></head><body><p class="kicker">{html.escape(kicker)}</p><h1>{html.escape(title)}</h1>
<div class="steps" id="tabs" role="group" aria-label="시각자료 상태 선택"></div><div class="stage"><svg viewBox="0 0 760 410" role="img" aria-label="{html.escape(purpose)}">{svg_defs()}{''.join(groups)}</svg></div>
<p class="note">{note}</p><script type="application/json" id="viz-math">{json.dumps(math_spec, ensure_ascii=False, separators=(',', ':'))}</script>
<script id="viz-math-js">{math_js}\nif(typeof module!=="undefined")module.exports=VIZMATH;</script>
<script>(function(){{var S={json.dumps(labels, ensure_ascii=False)};var tabs=document.getElementById('tabs');function show(i){{document.querySelectorAll('.state').forEach(function(g,j){{if(j===i){{g.removeAttribute('hidden');}}else{{g.setAttribute('hidden','');}}}});tabs.querySelectorAll('button').forEach(function(b,j){{b.setAttribute('aria-pressed',j===i?'true':'false');}});}}S.forEach(function(s,i){{var b=document.createElement('button');b.textContent=s.ko;b.dataset.en=s.en;b.setAttribute('aria-pressed',i===0?'true':'false');b.onclick=function(){{show(i);}};tabs.appendChild(b);}});show(0);}})();</script></body></html>'''


def matrix(values: list[list[float]], x: float, y: float, label: str, *, active: bool = False,
           cell: float = 40) -> str:
    rows, cols = len(values), len(values[0])
    cls = "box-primary" if active else "box"
    out = [f'<text x="{x + cols * cell / 2}" y="{y - 13}" text-anchor="middle" class="label {"primary" if active else "ink"}" data-en="{html.escape(label)}">{html.escape(label)}</text>']
    for r, row in enumerate(values):
        for c, value in enumerate(row):
            xx, yy = x + c * cell, y + r * cell
            shown = f"{value:.2f}".rstrip("0").rstrip(".")
            out.append(f'<rect x="{xx}" y="{yy}" width="{cell}" height="{cell}" rx="2" class="{cls}"/><text x="{xx + cell/2}" y="{yy + cell/2 + 4}" text-anchor="middle" class="num ink">{shown}</text>')
    return "".join(out)


def matmul(a: list[list[float]], b: list[list[float]]) -> list[list[float]]:
    return [[sum(a[i][k] * b[k][j] for k in range(len(b))) for j in range(len(b[0]))] for i in range(len(a))]


def qkv_asset() -> None:
    x = [[1, 0, 1], [0, 1, 1], [1, 1, 0], [1, 0, 0]]
    weights = {
        "Q": [[1, 0], [0, 1], [.5, .5]],
        "K": [[.5, .5], [1, 0], [0, 1]],
        "V": [[1, -.5], [.5, 1], [1, .5]],
    }
    states = []
    ko = {"Q": "질문 Q", "K": "열쇠 K", "V": "내용 V"}
    for name in ("Q", "K", "V"):
        result = matmul(x, weights[name])
        body = matrix(x, 50, 105, "X") + '<text x="230" y="196" class="label ink">×</text>' + matrix(weights[name], 265, 125, f"W{name}", active=True) + '<text x="395" y="196" class="label ink">=</text>' + matrix(result, 435, 105, name, active=True)
        body += f'<rect x="610" y="135" width="120" height="116" rx="3" class="box-orange"/><text x="670" y="170" text-anchor="middle" class="small muted">같은 X</text><text x="670" y="201" text-anchor="middle" class="label primary">다른 W</text><text x="670" y="233" text-anchor="middle" class="label orange" data-en="role {name}">{ko[name]}</text>'
        states.append((ko[name], f"role {name}", body))
    fixture = {"X": x, "WQ": weights["Q"], "WK": weights["K"], "WV": weights["V"]}
    spec = {"kind": "numeric", "fixture": fixture, "claims": [
        {"id": "q00", "shown_as": "Q 첫 값", "js": "VIZMATH.mm(X,WQ)[0][0]", "ref": "(Matrix(X)*Matrix(WQ))[0,0]", "value": 1.5, "tol": 1e-9, "in_asset": "1.5"},
        {"id": "k10", "shown_as": "K 두 번째 행 첫 값", "js": "VIZMATH.mm(X,WK)[1][0]", "ref": "(Matrix(X)*Matrix(WK))[1,0]", "value": 1.0, "tol": 1e-9, "in_asset": "1"},
        {"id": "v01", "shown_as": "V 첫 행 두 번째 값", "js": "VIZMATH.mm(X,WV)[0][1]", "ref": "(Matrix(X)*Matrix(WV))[0,1]", "value": 0.0, "tol": 1e-9, "in_asset": "0"},
    ]}
    math_js = 'var VIZMATH=(function(){function mm(a,b){return a.map(function(r){return b[0].map(function(_,j){return r.reduce(function(s,v,k){return s+v*b[k][j];},0);});});}return{mm:mm};})();'
    text = document(title="같은 입력에서 Q·K·V 만들기", purpose="같은 토큰 행렬 X가 서로 다른 가중치 행렬과 곱해져 Q, K, V가 되는 숫자 격자", kicker="Q · K · V", states=states, math_spec=spec, math_js=math_js, note="같은 입력 X라도 곱하는 가중치가 달라지면 질문·비교 표지·전달 내용이라는 서로 다른 역할의 벡터가 됩니다.")
    (OUT / "qkv-matrix-pipeline-states.html").write_text(text, encoding="utf-8")


def token_asset() -> None:
    tokens = ["The", "cat", "slept", "because", "it", "was", "tired"]
    sets = [("it에 집중", "target it", [0.03, .62, .07, .05, .12, .04, .07], 4), ("tired에 집중", "target tired", [.02, .08, .17, .06, .18, .20, .29], 6)]
    states = []
    for ko, en, weights, target in sets:
        body = []
        qx = 65 + target * 98 + 40
        body.append(f'<rect x="{qx-55}" y="35" width="110" height="38" rx="3" class="box-primary"/><text x="{qx}" y="59" text-anchor="middle" class="label primary" data-en="query {tokens[target]}">질문: {tokens[target]}</text>')
        for i, (token, w) in enumerate(zip(tokens, weights)):
            x0 = 35 + i * 100
            h = 160 * w
            body.append(f'<path d="M {qx} 76 L {x0+38} {275-h}" stroke="var(--viz-primary)" stroke-width="{1+6*w:.2f}" opacity="{.25+.7*w:.2f}" fill="none"/>')
            cls = "box-primary" if i == target else "box"
            body.append(f'<rect x="{x0}" y="290" width="76" height="38" rx="3" class="{cls}"/><text x="{x0+38}" y="314" text-anchor="middle" class="label ink">{token}</text><rect x="{x0+12}" y="{275-h}" width="52" height="{max(5,h):.2f}" rx="2" fill="var(--viz-orange)"/><text x="{x0+38}" y="{265-h}" text-anchor="middle" class="num ink">{w:.2f}</text>')
        body.append('<text x="380" y="370" text-anchor="middle" class="label ink">가중치 합 = 1.00</text>')
        states.append((ko, en, "".join(body)))
    spec = {"kind": "numeric", "fixture": {"w_it": sets[0][2], "w_tired": sets[1][2]}, "claims": [
        {"id": "sum-it", "shown_as": "it 가중치 합", "js": "VIZMATH.sum(w_it)", "ref": "sum(w_it)", "value": 1.0, "tol": 1e-9, "in_asset": "1.00"},
        {"id": "sum-tired", "shown_as": "tired 가중치 합", "js": "VIZMATH.sum(w_tired)", "ref": "sum(w_tired)", "value": 1.0, "tol": 1e-9, "in_asset": "1.00"},
    ]}
    math_js = 'var VIZMATH=(function(){function sum(a){return a.reduce(function(s,v){return s+v;},0);}return{sum:sum};})();'
    text = document(title="질문 토큰이 바뀌면 집중 위치도 바뀝니다", purpose="문장의 한 query 토큰에서 다른 토큰으로 향하는 선 굵기와 막대 높이가 attention weight를 나타내는 그림", kicker="토큰 가중치", states=states, math_spec=spec, math_js=math_js, note="선이 굵고 막대가 높을수록 그 토큰의 V가 출력 문맥 벡터에 더 많이 섞입니다. query가 달라지면 같은 문장에서도 분포가 달라집니다.")
    (OUT / "token-attention-weight-states.html").write_text(text, encoding="utf-8")


def softmax(row: list[float]) -> list[float]:
    m = max(row)
    values = [math.exp(v - m) for v in row]
    total = sum(values)
    return [v / total for v in values]


def attention_asset() -> None:
    q = [[1, 0], [0, 1], [1, 1]]
    k = [[1, 0], [1, 1], [0, 1]]
    v = [[1, 0], [0, 2], [1, 1]]
    scores = matmul(q, [list(col) for col in zip(*k)])
    scaled = [[x / math.sqrt(2) for x in row] for row in scores]
    weights = [softmax(row) for row in scaled]
    output = matmul(weights, v)
    configs = [
        ("쌍별 점수", "pair scores", scores, "QKᵀ", "누가 누구와 관련 있는가", 2),
        ("크기 안정화", "scaled scores", scaled, "÷ √dₖ", "softmax 포화를 줄이는 크기", 2),
        ("집중 비율", "row weights", weights, "행별 softmax", "각 행의 합은 1", 2),
        ("문맥 벡터", "context vectors", output, "× V", "가중치로 실제 내용을 섞음", 2),
    ]
    states = []
    for ko, en, data, op, desc, digits in configs:
        rounded = [[round(x, digits) for x in row] for row in data]
        body = matrix(rounded, 175, 105, ko, active=True, cell=55)
        body += f'<text x="485" y="176" text-anchor="middle" class="label orange">{op}</text><rect x="410" y="210" width="150" height="68" rx="3" class="box-orange"/><text x="485" y="238" text-anchor="middle" class="small muted">왜 필요한가?</text><text x="485" y="261" text-anchor="middle" class="small ink">{desc}</text>'
        states.append((ko, en, body))
    first_weight = weights[0][0]
    first_output = output[0][0]
    spec = {"kind": "numeric", "fixture": {"Q": q, "K": k, "V": v}, "claims": [
        {"id": "score00", "shown_as": "첫 쌍 점수", "js": "VIZMATH.scores(Q,K)[0][0]", "ref": "Matrix(Q[0]).dot(Matrix(K[0]))", "value": 1.0, "tol": 1e-9, "in_asset": "1"},
        {"id": "scaled00", "shown_as": "첫 scaled 점수", "js": "VIZMATH.scaled(Q,K)[0][0]", "ref": "Matrix(Q[0]).dot(Matrix(K[0]))/sqrt(len(Q[0]))", "value": 1/math.sqrt(2), "tol": 1e-9, "in_asset": False},
        {"id": "weight00", "shown_as": "첫 attention weight", "js": "VIZMATH.weights(Q,K)[0][0]", "ref": "exp(1/sqrt(2))/(2*exp(1/sqrt(2))+1)", "value": first_weight, "tol": 1e-9, "in_asset": False},
        {"id": "output00", "shown_as": "첫 문맥 벡터 첫 값", "js": "VIZMATH.output(Q,K,V)[0][0]", "ref": "(exp(1/sqrt(2))+1)/(2*exp(1/sqrt(2))+1)", "value": first_output, "tol": 1e-9, "in_asset": False},
    ]}
    math_js = 'var VIZMATH=(function(){function mm(a,b){return a.map(function(r){return b[0].map(function(_,j){return r.reduce(function(s,x,k){return s+x*b[k][j];},0);});});}function tr(a){return a[0].map(function(_,j){return a.map(function(r){return r[j];});});}function scores(q,k){return mm(q,tr(k));}function scaled(q,k){var d=Math.sqrt(q[0].length);return scores(q,k).map(function(r){return r.map(function(x){return x/d;});});}function sm(r){var m=Math.max.apply(null,r),e=r.map(function(x){return Math.exp(x-m);}),s=e.reduce(function(a,b){return a+b;},0);return e.map(function(x){return x/s;});}function weights(q,k){return scaled(q,k).map(sm);}function output(q,k,v){return mm(weights(q,k),v);}return{scores:scores,scaled:scaled,weights:weights,output:output};})();'
    text = document(title="어텐션 공식의 네 조각", purpose="QK 전치 점수에서 스케일링, 행별 softmax, V 가중합까지 같은 숫자가 변하는 네 상태", kicker="SCALED DOT-PRODUCT", states=states, math_spec=spec, math_js=math_js, note="각 단계는 장식이 아닙니다. 점수는 관련도를 만들고, 스케일링은 크기를 안정화하며, softmax는 비율을 만들고, 마지막 V 곱이 실제 내용을 담은 출력으로 바꿉니다.")
    (OUT / "attention-matrix-steps.html").write_text(text, encoding="utf-8")


if __name__ == "__main__":
    qkv_asset()
    token_asset()
    attention_asset()
