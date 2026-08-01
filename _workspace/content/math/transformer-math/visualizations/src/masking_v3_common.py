#!/usr/bin/env python3
"""Generate the three DESIGN v3.1 self-contained visuals owned by section 8.3."""

from __future__ import annotations

import html
import json
from pathlib import Path


OUT = Path(__file__).resolve().parent.parent

TOKENS = """:root{--viz-paper:#fffdfa;--viz-cream:#f7f3eb;--viz-ink:#162033;--viz-ink-70:#4c566a;--viz-muted:#6d7688;--viz-hairline:#d8d2c8;--viz-primary:#2764d8;--viz-primary-deep:#17469e;--viz-primary-soft:#e8f0ff;--viz-orange:#c76b22;--viz-orange-soft:#fff0e3;--viz-accent:#c83f4d;--viz-accent-soft:#ffe9eb;--viz-green:#31836b;--viz-green-soft:#e6f4ef;--viz-mask:#e4e0d8;--viz-radius-panel:4px;--viz-radius-btn:3px;--viz-font:Inter,Pretendard,-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif}"""

CSS = TOKENS + """
*{box-sizing:border-box}body{margin:0;padding:14px 14px 18px;background:var(--viz-paper);color:var(--viz-ink);font-family:var(--viz-font);-webkit-font-smoothing:antialiased}.kicker{font-size:11px;font-weight:850;letter-spacing:.08em;color:var(--viz-accent);margin:0 0 4px}h1{font-size:18px;line-height:1.3;margin:0 0 5px}.lead{font-size:12.5px;line-height:1.5;color:var(--viz-ink-70);margin:0 0 9px}.steps{display:flex;gap:7px;flex-wrap:wrap;margin-bottom:9px}.steps button{font:inherit;font-size:12px;font-weight:780;padding:7px 11px;border:1px solid var(--viz-ink);border-radius:var(--viz-radius-btn);background:var(--viz-paper);color:var(--viz-ink);cursor:pointer}.steps button[aria-pressed=true]{background:var(--viz-ink);color:var(--viz-paper)}.stage{border:1px solid var(--viz-hairline);border-radius:var(--viz-radius-panel);background:var(--viz-cream);padding:7px;overflow:hidden}.state{display:none;width:100%;height:auto}.state.is-active{display:block}.note{font-size:12.5px;line-height:1.55;color:var(--viz-ink-70);margin:9px 1px 0}.box{fill:var(--viz-paper);stroke:var(--viz-ink);stroke-width:1.5}.pbox{fill:var(--viz-primary-soft);stroke:var(--viz-primary);stroke-width:2}.obox{fill:var(--viz-orange-soft);stroke:var(--viz-orange);stroke-width:2}.abox{fill:var(--viz-accent-soft);stroke:var(--viz-accent);stroke-width:2}.gbox{fill:var(--viz-green-soft);stroke:var(--viz-green);stroke-width:2}.cell{fill:var(--viz-paper);stroke:var(--viz-hairline);stroke-width:1}.masked{fill:var(--viz-mask);stroke:var(--viz-paper);stroke-width:2}.future{fill:var(--viz-mask);stroke:var(--viz-paper);stroke-width:2}.weight1{fill:var(--viz-primary-soft);stroke:var(--viz-paper);stroke-width:2}.weight2{fill:var(--viz-primary);fill-opacity:.35;stroke:var(--viz-paper);stroke-width:2}.weight3{fill:var(--viz-primary);fill-opacity:.62;stroke:var(--viz-paper);stroke-width:2}.weight4{fill:var(--viz-primary-deep);fill-opacity:.88;stroke:var(--viz-paper);stroke-width:2}.label{fill:var(--viz-ink);font:780 14px var(--viz-font)}.small{fill:var(--viz-muted);font:650 11.5px var(--viz-font)}.num{fill:var(--viz-ink);font:750 12.5px var(--viz-font);font-variant-numeric:tabular-nums}.white{fill:var(--viz-paper)}.accent{fill:var(--viz-accent)}.primary{fill:var(--viz-primary-deep)}.orange{fill:var(--viz-orange)}.green{fill:var(--viz-green)}.arrow{fill:none;stroke:var(--viz-primary);stroke-width:2.5;marker-end:url(#arrow)}.arrow-muted{fill:none;stroke:var(--viz-muted);stroke-width:2;marker-end:url(#arrow)}.dash{stroke-dasharray:7 5}.brace{fill:none;stroke:var(--viz-accent);stroke-width:2}.rule{stroke:var(--viz-hairline);stroke-width:1}.token{fill:var(--viz-paper);stroke:var(--viz-ink);stroke-width:1.5}.token-gold{fill:var(--viz-orange-soft);stroke:var(--viz-orange);stroke-width:2}.token-pred{fill:var(--viz-primary-soft);stroke:var(--viz-primary);stroke-width:2}@media(max-width:560px){body{padding:10px}h1{font-size:16px}.lead,.note{font-size:11.5px}.steps button{font-size:11px;padding:6px 8px}}
"""


def esc(value: object) -> str:
    return html.escape(str(value))


def defs() -> str:
    return '<defs><marker id="arrow" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0,0 L8,4 L0,8 z" fill="var(--viz-primary)"/></marker></defs>'


def matrix_group(values, x, y, *, labels, mode="plain", cell_w=88, cell_h=62) -> str:
    n = len(values)
    out = []
    for j, label in enumerate(labels):
        out.append(f'<text x="{x + j * cell_w + cell_w / 2}" y="{y - 18}" class="small" text-anchor="middle">key {j}\n{esc(label)}</text>')
    for i, label in enumerate(labels):
        out.append(f'<text x="{x - 15}" y="{y + i * cell_h + cell_h / 2 - 4}" class="small" text-anchor="end">query {i}</text>')
        out.append(f'<text x="{x - 15}" y="{y + i * cell_h + cell_h / 2 + 12}" class="small" text-anchor="end">{esc(label)}</text>')
        for j, value in enumerate(values[i]):
            if mode == "padding" and j >= 2:
                cls, text = "masked", "PAD ×"
            elif mode == "causal" and j > i:
                cls, text = "masked", "future ×"
            elif mode == "masked" and j > i:
                cls, text = "masked", "−∞"
            elif mode == "weights":
                if j > i:
                    cls, text = "future", "0.00"
                else:
                    number = float(value)
                    cls = "weight4" if number >= .6 else "weight3" if number >= .3 else "weight2" if number >= .12 else "weight1"
                    text = f"{number:.2f}"
            else:
                cls, text = "cell", esc(value)
            out.append(f'<rect x="{x + j * cell_w}" y="{y + i * cell_h}" width="{cell_w}" height="{cell_h}" class="{cls}"/>')
            txt_cls = "num white" if cls == "weight4" else "num"
            out.append(f'<text x="{x + j * cell_w + cell_w / 2}" y="{y + i * cell_h + cell_h / 2 + 5}" class="{txt_cls}" text-anchor="middle">{text}</text>')
    return "".join(out)


def compare_states():
    labels_pad = ["AI", "수학", "<PAD>", "<PAD>"]
    labels_causal = ["나는", "AI를", "배운다", "<EOS>"]
    zero = [[0] * 4 for _ in range(4)]
    s1 = f'''<svg class="state is-active" data-state="pad" viewBox="0 0 920 430" role="img" aria-labelledby="cmp-pad-title"><title id="cmp-pad-title">padding mask는 모든 query에서 PAD key 열을 가립니다</title>{defs()}
<text x="25" y="32" class="label">padding mask: 의미 없는 채움 key를 제외</text>
{matrix_group(zero, 170, 96, labels=labels_pad, mode="padding", cell_w=85, cell_h=65)}
<rect x="565" y="92" width="320" height="238" class="pbox"/><text x="590" y="126" class="label primary">목적</text><text x="590" y="153" class="small">문장 길이를 맞추며 넣은 &lt;PAD&gt;를</text><text x="590" y="173" class="small">attention의 정보 후보에서 빼기</text><text x="590" y="215" class="label primary">가리는 축</text><text x="590" y="242" class="small">PAD가 놓인 key 열 전체</text><text x="590" y="262" class="small">query 위치와 무관하게 같은 열을 가림</text><text x="590" y="306" class="num">masked cells = 4×2 = 8</text>
<text x="335" y="390" class="small" text-anchor="middle">행=query · 열=key · 회색 열은 attention 대상에서 제외</text></svg>'''
    s2 = f'''<svg class="state" data-state="causal" viewBox="0 0 920 430" role="img" aria-labelledby="cmp-causal-title"><title id="cmp-causal-title">causal mask는 query보다 뒤의 미래 key를 가립니다</title>{defs()}
<text x="25" y="32" class="label">causal mask: 아직 생성하지 않은 미래 key를 제외</text>
{matrix_group(zero, 170, 96, labels=labels_causal, mode="causal", cell_w=85, cell_h=65)}
<rect x="565" y="92" width="320" height="238" class="obox"/><text x="590" y="126" class="label orange">목적</text><text x="590" y="153" class="small">다음 토큰 정답이 입력의 미래 위치에서</text><text x="590" y="173" class="small">새어 들어오는 것을 막기</text><text x="590" y="215" class="label orange">가리는 축</text><text x="590" y="242" class="small">각 query i에서 j &gt; i인 key</text><text x="590" y="262" class="small">행이 내려갈수록 볼 수 있는 과거가 늘어남</text><text x="590" y="306" class="num">masked cells = 3+2+1 = 6</text>
<text x="335" y="390" class="small" text-anchor="middle">행=query · 열=key · 대각선 위쪽만 미래이므로 제외</text></svg>'''
    return [("pad", "① padding mask", s1), ("causal", "② causal mask", s2)]


def numeric_states():
    scores = [[2, 1, 0, -1], [1, 2, 1, 0], [0, 1, 2, 1], [-1, 0, 1, 2]]
    weights = [[1, 0, 0, 0], [.268941, .731059, 0, 0], [.090031, .244728, .665241, 0], [.032059, .087144, .236883, .643914]]
    labels = ["<BOS>", "나는", "AI를", "배운다"]
    state_data = [
        ("scores", "① 원점수", "원점수 S — 미래 칸에도 아직 유한한 값이 있습니다", matrix_group(scores, 210, 92, labels=labels, cell_w=98, cell_h=67), "미래 key를 그대로 두면 정답 정보가 attention에 섞일 수 있습니다."),
        ("masked", "② 미래에 −∞", "S+M — j>i인 대각선 위 칸에 −∞를 더합니다", matrix_group(scores, 210, 92, labels=labels, mode="masked", cell_w=98, cell_h=67), "현재와 과거 j≤i는 유지하고, 미래 j>i만 softmax 전에 제거합니다."),
        ("weights", "③ softmax 후 0", "softmax(S+M) — 미래 확률은 정확히 0입니다", matrix_group(weights, 210, 92, labels=labels, mode="weights", cell_w=98, cell_h=67), "각 query 행의 합은 1이고, 회색 미래 칸은 모두 0.00입니다."),
    ]
    out = []
    for idx, (sid, label, title, matrix, note) in enumerate(state_data):
        svg = f'''<svg class="state{' is-active' if idx == 0 else ''}" data-state="{sid}" viewBox="0 0 920 480" role="img" aria-labelledby="num-{sid}-title"><title id="num-{sid}-title">{esc(title)}</title>{defs()}
<text x="25" y="33" class="label">{esc(title)}</text><text x="25" y="58" class="small">행=query 위치 i · 열=key 위치 j</text>{matrix}
<rect x="635" y="118" width="250" height="178" class="{'abox' if sid == 'masked' else 'pbox'}"/><text x="660" y="153" class="label {'accent' if sid == 'masked' else 'primary'}">{esc(label)}</text><text x="660" y="187" class="small">{esc(note[:24])}</text><text x="660" y="208" class="small">{esc(note[24:48])}</text><text x="660" y="229" class="small">{esc(note[48:])}</text><text x="660" y="270" class="num">j &gt; i {'→ −∞' if sid == 'masked' else '→ 0.00' if sid == 'weights' else '아직 보임'}</text>
<text x="406" y="425" class="small" text-anchor="middle">{esc(note)}</text></svg>'''
        out.append((sid, label, svg))
    return out


def token_box(x, y, token, cls="token", width=125):
    return f'<rect x="{x}" y="{y}" width="{width}" height="48" class="{cls}"/><text x="{x + width/2}" y="{y + 30}" class="num" text-anchor="middle">{esc(token)}</text>'


def teacher_states():
    inputs = ["<BOS>", "나는", "AI를", "배운다"]
    targets = ["나는", "AI를", "배운다", "<EOS>"]
    boxes_in = "".join(token_box(190 + i * 150, 105, t, "token") for i, t in enumerate(inputs))
    boxes_tg = "".join(token_box(190 + i * 150, 235, t, "token-gold") for i, t in enumerate(targets))
    arrows = "".join(f'<path d="M{252+i*150},158 L{252+i*150},224" class="arrow"/>' for i in range(4))
    s1 = f'''<svg class="state is-active" data-state="shift" viewBox="0 0 920 450" role="img" aria-labelledby="tf-shift-title"><title id="tf-shift-title">teacher forcing 입력과 정답은 한 토큰씩 어긋납니다</title>{defs()}<text x="25" y="34" class="label">teacher forcing: 정답 문장을 한 칸 shift</text><text x="92" y="135" class="label primary">입력</text>{boxes_in}<text x="92" y="265" class="label orange">정답</text>{boxes_tg}{arrows}<text x="460" y="337" class="num" text-anchor="middle">입력 위치 i → 바로 다음 토큰 정답 i+1</text><text x="460" y="375" class="small" text-anchor="middle">학습 때는 이전 정답 토큰을 입력으로 주지만, 미래 attention은 causal mask로 계속 차단합니다.</text></svg>'''
    allowed = [[j <= i for j in range(4)] for i in range(4)]
    matrix = matrix_group([[0] * 4 for _ in range(4)], 170, 92, labels=inputs, mode="causal", cell_w=82, cell_h=58)
    s2 = f'''<svg class="state" data-state="parallel" viewBox="0 0 920 450" role="img" aria-labelledby="tf-parallel-title"><title id="tf-parallel-title">학습은 causal mask를 유지하며 네 위치를 한 번에 예측합니다</title>{defs()}<text x="25" y="34" class="label">학습: 네 위치의 다음 토큰을 한 번의 forward로 예측</text>{matrix}<rect x="545" y="98" width="330" height="220" class="gbox"/><text x="570" y="132" class="label green">한 번에 계산해도 미래는 보이지 않음</text><text x="570" y="168" class="small">query 0 → key 0만</text><text x="570" y="193" class="small">query 1 → key 0~1</text><text x="570" y="218" class="small">query 2 → key 0~2</text><text x="570" y="243" class="small">query 3 → key 0~3</text><text x="570" y="288" class="num">allowed cells = 1+2+3+4 = 10</text><text x="460" y="397" class="small" text-anchor="middle">병렬 계산은 네 query를 함께 처리한다는 뜻이지, query가 미래 key를 본다는 뜻이 아닙니다.</text></svg>'''
    prefixes = [
        ("1", "<BOS>", "나는"),
        ("2", "<BOS> 나는", "AI를"),
        ("3", "<BOS> 나는 AI를", "배운다"),
        ("4", "<BOS> 나는 AI를 배운다", "<EOS>"),
    ]
    rows = []
    for i, (step, prefix, nxt) in enumerate(prefixes):
        y = 88 + i * 76
        rows.append(f'<rect x="90" y="{y}" width="605" height="52" class="box"/><text x="115" y="{y+31}" class="num">step {step}</text><text x="195" y="{y+31}" class="small">{esc(prefix)}</text><path d="M705,{y+26} L755,{y+26}" class="arrow"/><rect x="770" y="{y+4}" width="110" height="44" class="token-pred"/><text x="825" y="{y+31}" class="num" text-anchor="middle">{esc(nxt)}</text>')
    s3 = f'''<svg class="state" data-state="infer" viewBox="0 0 920 450" role="img" aria-labelledby="tf-infer-title"><title id="tf-infer-title">추론은 방금 생성한 토큰을 입력 끝에 붙여 반복합니다</title>{defs()}<text x="25" y="34" class="label">추론: 정답 입력 없이 자기 출력을 다시 입력으로</text>{''.join(rows)}<text x="460" y="416" class="small" text-anchor="middle">이 예시는 네 새 토큰을 얻기 위해 model forward를 4회 반복합니다.</text></svg>'''
    return [("shift", "① 학습: 한 칸 shift", s1), ("parallel", "② 학습: 병렬 예측", s2), ("infer", "③ 추론: 한 토큰씩", s3)]


def math_payload(asset_id):
    if asset_id == "mask-purpose-compare-states":
        fixture = {"n": 4, "valid_len": 2}
        claims = [
            {"id": "padding-cell-count", "shown_as": "padding mask hides two key columns for four queries", "js": "VIZMATH.sum(VIZMATH.paddingMask(n,valid_len))", "ref": "n*(n-valid_len)", "value": 8, "tol": 1e-9, "in_asset": "masked cells = 4×2 = 8"},
            {"id": "causal-cell-count", "shown_as": "causal mask hides j greater than i", "js": "VIZMATH.sum(VIZMATH.causalMask(n))", "ref": "n*(n-1)/2", "value": 6, "tol": 1e-9, "in_asset": "masked cells = 3+2+1 = 6"},
            {"id": "causal-visible-per-query", "shown_as": "visible causal keys grow by one per query", "js": "VIZMATH.visiblePerRow(VIZMATH.causalMask(n))", "ref": "list(range(1,n+1))", "tol": 1e-9, "in_asset": False},
        ]
        js = "var VIZMATH=(function(){function paddingMask(n,v){return Array.from({length:n},function(){return Array.from({length:n},function(_,j){return j>=v?1:0;});});}function causalMask(n){return Array.from({length:n},function(_,i){return Array.from({length:n},function(_,j){return j>i?1:0;});});}function sum(a){return a.reduce(function(s,r){return s+r.reduce(function(x,y){return x+y;},0);},0);}function visiblePerRow(m){return m.map(function(r){return r.length-r.reduce(function(x,y){return x+y;},0);});}return{paddingMask:paddingMask,causalMask:causalMask,sum:sum,visiblePerRow:visiblePerRow};})();"
        return {"kind": "numeric", "fixture": fixture, "claims": claims}, js
    if asset_id == "causal-mask-numeric-states":
        fixture = {"scores": [[2, 1, 0, -1], [1, 2, 1, 0], [0, 1, 2, 1], [-1, 0, 1, 2]]}
        ref_weights = "(lambda A,M: (lambda Z: np.exp(Z-np.max(Z,axis=1,keepdims=True))/np.exp(Z-np.max(Z,axis=1,keepdims=True)).sum(axis=1,keepdims=True))(np.where(M,A,-np.inf)))(np.array(scores,dtype=float),np.tril(np.ones(np.array(scores).shape))>0)"
        claims = [
            {"id": "all-causal-weights", "shown_as": "all displayed causal softmax weights", "js": "VIZMATH.flat(VIZMATH.causalSoftmax(scores))", "ref": f"({ref_weights}).reshape(-1).tolist()", "tol": 1e-9, "in_asset": False},
            {"id": "future-zero", "shown_as": "every j greater than i has zero probability", "js": "VIZMATH.maxFuture(VIZMATH.causalSoftmax(scores))", "ref": f"float(np.max(np.where(np.triu(np.ones(np.array(scores).shape),1)>0,{ref_weights},0)))", "value": 0, "tol": 1e-12, "in_asset": "0.00"},
            {"id": "row-sums", "shown_as": "every query row sums to one", "js": "VIZMATH.maxRowError(VIZMATH.causalSoftmax(scores))", "ref": f"float(np.max(np.abs(({ref_weights}).sum(axis=1)-1)))", "value": 0, "tol": 1e-12, "in_asset": "합은 1"},
        ]
        js = "var VIZMATH=(function(){function causalSoftmax(a){return a.map(function(r,i){var visible=r.slice(0,i+1),mx=Math.max.apply(null,visible),e=visible.map(function(v){return Math.exp(v-mx);}),z=e.reduce(function(x,y){return x+y;},0);return r.map(function(_,j){return j<=i?e[j]/z:0;});});}function flat(a){return a.reduce(function(o,r){return o.concat(r);},[]);}function maxFuture(a){var m=0;a.forEach(function(r,i){r.forEach(function(v,j){if(j>i)m=Math.max(m,Math.abs(v));});});return m;}function maxRowError(a){return Math.max.apply(null,a.map(function(r){return Math.abs(r.reduce(function(x,y){return x+y;},0)-1);}));}return{causalSoftmax:causalSoftmax,flat:flat,maxFuture:maxFuture,maxRowError:maxRowError};})();"
        return {"kind": "numeric", "fixture": fixture, "claims": claims}, js
    fixture = {"token_count": 5}
    claims = [
        {"id": "shift-pairs", "shown_as": "teacher forcing produces one shifted pair per predicted token", "js": "VIZMATH.shiftPairs(token_count)", "ref": "token_count-1", "value": 4, "tol": 1e-9, "in_asset": "4회"},
        {"id": "parallel-visible-cells", "shown_as": "four causal training rows expose ten past-or-current cells", "js": "VIZMATH.visibleCells(token_count-1)", "ref": "(token_count-1)*token_count/2", "value": 10, "tol": 1e-9, "in_asset": "allowed cells = 1+2+3+4 = 10"},
        {"id": "autoregressive-calls", "shown_as": "four generated tokens require four sequential model calls", "js": "VIZMATH.inferenceCalls(token_count)", "ref": "token_count-1", "value": 4, "tol": 1e-9, "in_asset": "4회"},
    ]
    js = "var VIZMATH=(function(){function shiftPairs(n){return n-1;}function visibleCells(m){return m*(m+1)/2;}function inferenceCalls(n){return n-1;}return{shiftPairs:shiftPairs,visibleCells:visibleCells,inferenceCalls:inferenceCalls};})();"
    return {"kind": "numeric", "fixture": fixture, "claims": claims}, js


def page(asset_id, title, lead, states, note):
    spec, math_js = math_payload(asset_id)
    buttons = "".join(f'<button type="button" data-target="{sid}" aria-controls="state-{sid}" aria-pressed="{'true' if i == 0 else 'false'}">{esc(label)}</button>' for i, (sid, label, _svg) in enumerate(states))
    svgs = "".join(svg.replace(f'data-state="{sid}"', f'id="state-{sid}" data-state="{sid}" aria-hidden="{'false' if i == 0 else 'true'}"') for i, (sid, _label, svg) in enumerate(states))
    switch_js = """(function(){var buttons=[].slice.call(document.querySelectorAll('[data-target]'));var states=[].slice.call(document.querySelectorAll('.state'));buttons.forEach(function(button){button.addEventListener('click',function(){var id=button.getAttribute('data-target');buttons.forEach(function(b){b.setAttribute('aria-pressed',String(b===button));});states.forEach(function(s){var active=s.getAttribute('data-state')===id;s.classList.toggle('is-active',active);s.setAttribute('aria-hidden',String(!active));});});});})();"""
    doc = f'''<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{esc(title)}</title><style>{CSS}</style></head><body><p class="kicker">MATH FOR AI · 8.3</p><h1>{esc(title)}</h1><p class="lead">{esc(lead)}</p><div class="steps" role="group" aria-label="시각자료 상태 선택">{buttons}</div><div class="stage">{svgs}</div><p class="note">{note}</p><script>{switch_js}</script><script type="application/json" id="viz-math">{json.dumps(spec, ensure_ascii=False, separators=(',', ':'))}</script><script id="viz-math-js">{math_js}</script></body></html>'''
    (OUT / f"{asset_id}.html").write_text(doc, encoding="utf-8")


def generate(asset_id):
    if asset_id == "mask-purpose-compare-states":
        page(asset_id, "padding mask와 causal mask — 목적과 축 비교", "둘 다 칸을 가리지만, padding은 채움 key 열을, causal은 query보다 뒤의 미래 key를 가립니다.", compare_states(), "회색 칸은 attention 후보에서 제외됩니다. padding mask는 문장 길이 맞춤용이고 causal mask는 다음 토큰 예측의 인과 순서용이므로 서로 바꿔 쓸 수 없습니다.")
    elif asset_id == "causal-mask-numeric-states":
        page(asset_id, "causal mask 숫자 행렬 — −∞가 확률 0이 되는 과정", "행은 query 위치 i, 열은 key 위치 j입니다. 버튼을 눌러 원점수부터 확률까지 같은 칸을 따라가세요.", numeric_states(), '<math display="inline"><mrow><mi>A</mi><mo>=</mo><mi>softmax</mi><mo>(</mo><mi>S</mi><mo>+</mo><mi>M</mi><mo>)</mo></mrow></math>에서 <math display="inline"><mrow><msup><mi>e</mi><mrow><mo>−</mo><mi>∞</mi></mrow></msup><mo>=</mo><mn>0</mn></mrow></math>이므로 미래 weight는 정확히 0이 됩니다.')
    elif asset_id == "teacher-forcing-autoregressive-states":
        page(asset_id, "teacher forcing 학습과 자기회귀 추론", "학습은 정답 문장을 한 칸 옮겨 병렬 예측하고, 추론은 방금 생성한 토큰을 다시 입력해 한 칸씩 진행합니다.", teacher_states(), "teacher forcing은 이전 정답 토큰을 입력으로 주는 학습 방법입니다. 미래 토큰을 attention으로 보게 하는 방법이 아니며, 학습 때도 causal mask는 유지됩니다.")
    else:
        raise ValueError(f"unknown asset id: {asset_id}")
