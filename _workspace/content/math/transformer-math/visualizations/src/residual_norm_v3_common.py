#!/usr/bin/env python3
"""DESIGN v3.1 Route A generators for section 8.4 residual/LN diagrams."""

from __future__ import annotations

import html
import json
from pathlib import Path


OUT = Path(__file__).resolve().parent.parent

CSS = """:root{--viz-ink:#37352f;--viz-ink-70:rgba(55,53,47,.7);--viz-muted:#787774;--viz-hairline:#E9E9E7;--viz-faint:#D3D1CB;--viz-paper:#fff;--viz-cream:#F7F6F3;--viz-accent:#EB5757;--viz-accent-soft:rgba(235,87,87,.12);--viz-primary:#2a6fdb;--viz-primary-deep:#1c4fa0;--viz-primary-soft:#e3ecfb;--viz-orange:#e07b16;--viz-orange-soft:#f8e8d4;--viz-magenta:#c2408e;--viz-teal:#2a9d8f;--viz-yellow:#f2b705;--viz-purple:#7a4fd0;--viz-green:#1f9d76;--viz-font:'Inter','Pretendard',-apple-system,system-ui,sans-serif;--viz-radius-btn:3px;--viz-radius-panel:4px}*{box-sizing:border-box}body{margin:0;background:var(--viz-paper);color:var(--viz-ink);font-family:var(--viz-font);padding:14px 14px 18px;-webkit-font-smoothing:antialiased}.kicker{font-size:11px;font-weight:800;letter-spacing:.08em;color:var(--viz-accent);margin:0 0 4px}h1{font-size:17px;font-weight:900;margin:0 0 10px;line-height:1.25}.steps{display:flex;gap:8px;margin:0 0 10px;flex-wrap:wrap}.steps button{font:inherit;font-size:12.5px;font-weight:700;padding:7px 13px;cursor:pointer;background:var(--viz-paper);color:var(--viz-ink);border:1px solid var(--viz-ink);border-radius:var(--viz-radius-btn)}.steps button[aria-pressed=true]{background:var(--viz-ink);color:var(--viz-paper)}.stage{border:1px solid var(--viz-hairline);border-radius:var(--viz-radius-panel);padding:8px;background:var(--viz-cream);overflow:hidden}.state{display:none;width:100%;height:auto}.state.on{display:block}.note{margin:10px 1px 0;font-size:12.5px;line-height:1.55;color:var(--viz-ink-70)}.box{fill:var(--viz-paper);stroke:var(--viz-ink);stroke-width:2}.soft{fill:var(--viz-primary-soft);stroke:var(--viz-primary);stroke-width:2}.orange{fill:var(--viz-orange-soft);stroke:var(--viz-orange);stroke-width:2}.muted{fill:var(--viz-cream);stroke:var(--viz-muted);stroke-width:1.5}.masked{fill:var(--viz-faint);stroke:var(--viz-paper);stroke-width:2}.label{fill:var(--viz-ink);font:800 15px var(--viz-font)}.small{fill:var(--viz-muted);font:650 12px var(--viz-font)}.num{fill:var(--viz-ink);font:800 14px var(--viz-font);font-variant-numeric:tabular-nums}.primary{fill:var(--viz-primary-deep)}.accent{fill:var(--viz-accent)}.orange-text{fill:var(--viz-orange)}.arrow{fill:none;stroke:var(--viz-primary);stroke-width:3;marker-end:url(#arrow)}.arrow-ink{fill:none;stroke:var(--viz-ink);stroke-width:2.5;marker-end:url(#arrow-ink)}.arrow-back{fill:none;stroke:var(--viz-orange);stroke-width:3;marker-end:url(#arrow-orange)}.faint-line{fill:none;stroke:var(--viz-faint);stroke-width:2}.dash{stroke-dasharray:7 5}@media(max-width:560px){body{padding:10px}h1{font-size:16px}.steps button{font-size:11px;padding:6px 8px}.note{font-size:11.5px}}"""

SWITCH = """(function(){var bs=[].slice.call(document.querySelectorAll('[data-target]')),ss=[].slice.call(document.querySelectorAll('.state'));bs.forEach(function(b){b.onclick=function(){var id=b.dataset.target;bs.forEach(function(x){x.setAttribute('aria-pressed',String(x===b));});ss.forEach(function(s){var on=s.dataset.state===id;s.classList.toggle('on',on);s.setAttribute('aria-hidden',String(!on));});};});})();"""


def esc(x: object) -> str:
    return html.escape(str(x))


def defs() -> str:
    return """<defs><marker id="arrow" markerWidth="9" markerHeight="9" refX="8" refY="4.5" orient="auto"><path d="M0,0 L9,4.5 L0,9 z" fill="var(--viz-primary)"/></marker><marker id="arrow-ink" markerWidth="9" markerHeight="9" refX="8" refY="4.5" orient="auto"><path d="M0,0 L9,4.5 L0,9 z" fill="var(--viz-ink)"/></marker><marker id="arrow-orange" markerWidth="9" markerHeight="9" refX="8" refY="4.5" orient="auto"><path d="M0,0 L9,4.5 L0,9 z" fill="var(--viz-orange)"/></marker></defs>"""


def page(asset_id: str, title: str, states: list[tuple[str, str, str]], note: str,
         spec: dict, math_js: str) -> None:
    buttons = "".join(
        f'<button type="button" data-target="{sid}" aria-controls="state-{sid}" aria-pressed="{"true" if i == 0 else "false"}">{esc(label)}</button>'
        for i, (sid, label, _svg) in enumerate(states)
    )
    svgs = "".join(
        svg.replace('class="state', f'id="state-{sid}" class="state').replace(
            f'data-state="{sid}"', f'data-state="{sid}" aria-hidden="{"false" if i == 0 else "true"}"')
        for i, (sid, _label, svg) in enumerate(states)
    )
    doc = (
        '<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
        f'<title>{esc(title)}</title><style>{CSS}</style></head><body><p class="kicker">수학 for 인공지능 · 8.4</p>'
        f'<h1>{esc(title)}</h1><div class="steps" role="group" aria-label="시각자료 상태 선택">{buttons}</div>'
        f'<div class="stage">{svgs}</div><p class="note">{note}</p><script>{SWITCH}</script>'
        f'<script type="application/json" id="viz-math">{json.dumps(spec, ensure_ascii=False, separators=(",", ":"))}</script>'
        f'<script id="viz-math-js">{math_js}</script></body></html>'
    )
    (OUT / f"{asset_id}.html").write_text(doc, encoding="utf-8")


def residual_states() -> list[tuple[str, str, str]]:
    common = defs()
    plain = f'''<svg class="state on" data-state="plain" viewBox="0 0 920 430" role="img" aria-label="residual 없이 입력이 sublayer 경로만 통과하는 구조">{common}
<text x="28" y="35" class="label">residual 없음 — sublayer 경로 하나</text><rect x="70" y="155" width="150" height="68" class="box"/><text x="145" y="195" class="num" text-anchor="middle" data-en="input x">x = [2, 1]</text><path d="M220 189 L330 189" class="arrow-ink"/><rect x="340" y="145" width="220" height="88" class="muted"/><text x="450" y="181" class="label" text-anchor="middle" data-en="sublayer">Sublayer F</text><text x="450" y="207" class="small" text-anchor="middle">attention 또는 FFN</text><path d="M560 189 L670 189" class="arrow-ink"/><rect x="680" y="155" width="170" height="68" class="orange"/><text x="765" y="195" class="num" text-anchor="middle" data-en="output F of x">F(x) = [0.3, −0.2]</text><text x="460" y="312" class="small" text-anchor="middle">입력 x가 출력으로 바로 이어지는 경로가 없습니다</text><text x="460" y="345" class="num" text-anchor="middle">y = F(x)</text></svg>'''
    skip = f'''<svg class="state" data-state="skip" viewBox="0 0 920 430" role="img" aria-label="입력이 sublayer와 skip path로 나뉘어 더하기에서 만나는 residual 구조">{common}
<text x="28" y="35" class="label">순전파 skip — x와 F(x)를 더합니다</text><rect x="55" y="205" width="150" height="68" class="box"/><text x="130" y="245" class="num" text-anchor="middle">x = [2, 1]</text><path d="M205 239 L310 239" class="arrow-ink"/><rect x="320" y="195" width="190" height="88" class="muted"/><text x="415" y="232" class="label" text-anchor="middle">Sublayer F</text><text x="415" y="258" class="small" text-anchor="middle">[0.3, −0.2]</text><path d="M510 239 L625 239" class="arrow-ink"/><path d="M130 205 L130 102 L645 102 L645 197" class="arrow"/><text x="390" y="85" class="label primary" text-anchor="middle" data-en="skip path carries x directly">skip path — x를 직접 전달</text><circle cx="645" cy="239" r="33" class="soft"/><text x="645" y="248" class="label primary" text-anchor="middle">+</text><path d="M678 239 L744 239" class="arrow"/><rect x="752" y="205" width="150" height="68" class="soft"/><text x="827" y="245" class="num primary" text-anchor="middle">y = [2.3, 0.8]</text><text x="460" y="350" class="num" text-anchor="middle">y = x + F(x)</text></svg>'''
    grad = f'''<svg class="state" data-state="gradient" viewBox="0 0 920 430" role="img" aria-label="gradient가 identity 직접항과 sublayer 미분 경로로 나뉘는 residual 역전파">{common}
<text x="28" y="35" class="label">역전파 gradient — I 직접항이 추가됩니다</text><rect x="55" y="205" width="120" height="68" class="box"/><text x="115" y="246" class="num" text-anchor="middle">x</text><rect x="325" y="195" width="190" height="88" class="muted"/><text x="420" y="242" class="label" text-anchor="middle">Sublayer F</text><circle cx="650" cy="239" r="33" class="muted"/><text x="650" y="248" class="label" text-anchor="middle">+</text><rect x="770" y="205" width="110" height="68" class="box"/><text x="825" y="246" class="num" text-anchor="middle">y</text><path d="M175 239 L325 239 M515 239 L617 239 M683 239 L770 239" class="faint-line"/><path d="M115 205 L115 102 L650 102 L650 206" class="faint-line"/><path d="M810 188 L810 82 L115 82 L115 190" class="arrow-back"/><text x="465" y="67" class="label orange-text" text-anchor="middle" data-en="identity direct term">I 직접항 — sublayer 미분을 거치지 않음</text><path d="M640 300 L515 300" class="arrow-back dash"/><path d="M325 300 L175 300" class="arrow-back dash"/><text x="420" y="329" class="small" text-anchor="middle">∂F/∂x 경로는 작아지거나 커질 수 있음</text><text x="460" y="385" class="num" text-anchor="middle">∂y/∂x = I + ∂F/∂x</text></svg>'''
    return [("plain", "① residual 없음", plain), ("skip", "② 순전파 skip", skip), ("gradient", "③ 역전파 gradient", grad)]


def ln_tiles(values: list[str], y: int, cls: str = "soft") -> str:
    xs = [250, 410, 570]
    return "".join(
        f'<rect x="{x}" y="{y}" width="130" height="78" class="{cls}"/><text x="{x+65}" y="{y+47}" class="num" text-anchor="middle">{v}</text>'
        for x, v in zip(xs, values)
    )


def ln_states() -> list[tuple[str, str, str]]:
    common = defs()
    raw = f'''<svg class="state on" data-state="raw" viewBox="0 0 920 430" role="img" aria-label="한 토큰 벡터 x의 feature 값 2, 4, 6과 평균 4">{common}<text x="28" y="35" class="label">한 토큰 x의 feature 세 개</text><text x="95" y="192" class="label primary" data-en="one token">token 1개</text>{ln_tiles(["2", "4", "6"],135)}<text x="460" y="268" class="num" text-anchor="middle">μ = (2 + 4 + 6) / 3 = 4</text><text x="460" y="318" class="small" text-anchor="middle">batch 평균도, sequence 평균도 아닙니다</text><text x="460" y="350" class="label" text-anchor="middle">feature 축 d=3 안에서 계산</text></svg>'''
    centered = f'''<svg class="state" data-state="centered" viewBox="0 0 920 430" role="img" aria-label="각 feature에서 평균 4를 빼 중심화한 값 마이너스 2, 0, 2">{common}<text x="28" y="35" class="label">각 feature에서 평균 μ=4를 뺍니다</text><text x="95" y="192" class="label primary">x − μ</text>{ln_tiles(["−2", "0", "2"],135)}<text x="460" y="268" class="num" text-anchor="middle">[2, 4, 6] − 4 = [−2, 0, 2]</text><text x="460" y="318" class="small" text-anchor="middle">새 평균은 0, feature 사이의 간격은 유지</text><text x="460" y="350" class="label" text-anchor="middle">중심화(center)</text></svg>'''
    normalized = f'''<svg class="state" data-state="normalized" viewBox="0 0 920 430" role="img" aria-label="중심화 값들을 표준편차 1.633으로 나눈 정규화 값 마이너스 1.225, 0, 1.225">{common}<text x="28" y="35" class="label">표준편차 √(8/3) ≈ 1.633으로 나눕니다</text><text x="76" y="192" class="label primary">(x−μ)/σ</text>{ln_tiles(["−1.225", "0", "1.225"],135)}<text x="460" y="268" class="num" text-anchor="middle">평균 0 · 분산 1</text><text x="460" y="318" class="small" text-anchor="middle">이후 feature별 학습값 γ와 β를 적용</text><text x="460" y="350" class="label" text-anchor="middle">LN(x) = γ · normalized + β</text></svg>'''
    return [("raw", "① 원래 벡터", raw), ("centered", "② 평균 빼기", centered), ("normalized", "③ 표준편차로 나누기", normalized)]


def generate(asset_id: str) -> None:
    if asset_id == "residual-path-states":
        spec = {"kind": "numeric", "fixture": {"x": [2, 1], "fx": [0.3, -0.2]}, "claims": [
            {"id": "residual-output", "shown_as": "y equals x plus F of x", "js": "VIZMATH.add(x,fx)", "ref": "[x[i]+fx[i] for i in range(len(x))]", "tol": 1e-9, "in_asset": "[2.3, 0.8]"},
            {"id": "identity-direct-term", "shown_as": "the derivative of the explicit x addend is one", "js": "VIZMATH.directTerm()", "ref": "1", "value": 1, "tol": 1e-9, "in_asset": "I 직접항"}
        ]}
        js = "var VIZMATH=(function(){function add(a,b){return a.map(function(v,i){return v+b[i];});}function directTerm(){return 1;}return{add:add,directTerm:directTerm};})();"
        page(asset_id, "residual — 정보와 gradient의 직접 경로", residual_states(), "직접항은 우회로를 더하지만 전체 gradient를 항상 1로 만들거나 소실·폭발을 완전히 막는다는 보장은 아닙니다.", spec, js)
    elif asset_id == "layer-norm-steps-states":
        ref_norm = "[(v-sum(x)/len(x))/sqrt(sum((z-sum(x)/len(x))**2 for z in x)/len(x)) for v in x]"
        spec = {"kind": "numeric", "fixture": {"x": [2, 4, 6]}, "claims": [
            {"id": "feature-mean", "shown_as": "mean across one token's three features", "js": "VIZMATH.mean(x)", "ref": "sum(x)/len(x)", "value": 4, "tol": 1e-9, "in_asset": "μ = (2 + 4 + 6) / 3 = 4"},
            {"id": "feature-variance", "shown_as": "population variance across features", "js": "VIZMATH.variance(x)", "ref": "sum((v-sum(x)/len(x))**2 for v in x)/len(x)", "value": 8/3, "tol": 1e-9, "in_asset": "8/3"},
            {"id": "normalized-features", "shown_as": "centered features divided by population standard deviation", "js": "VIZMATH.normalize(x)", "ref": ref_norm, "tol": 1e-9, "in_asset": False}
        ]}
        js = "var VIZMATH=(function(){function mean(a){return a.reduce(function(s,v){return s+v;},0)/a.length;}function variance(a){var m=mean(a);return a.reduce(function(s,v){return s+(v-m)*(v-m);},0)/a.length;}function normalize(a){var m=mean(a),sd=Math.sqrt(variance(a));return a.map(function(v){return(v-m)/sd;});}return{mean:mean,variance:variance,normalize:normalize};})();"
        page(asset_id, "layer norm 3단계 — 한 토큰의 feature 안에서", ln_states(), "여기서는 손계산을 위해 ε=0으로 두었습니다. 실제 식은 작은 양수 ε을 넣고, 정규화 뒤에 학습 가능한 γ와 β를 feature별로 적용합니다.", spec, js)
    else:
        raise ValueError(asset_id)
