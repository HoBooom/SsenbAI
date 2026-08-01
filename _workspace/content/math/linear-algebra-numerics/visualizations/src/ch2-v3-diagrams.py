"""Chapter 2 route-A diagrams: deterministic, self-contained HTML/SVG.

Legacy frame renderers stay beside this file as ``*.v2-frames.py.bak``.
"""
from __future__ import annotations

import html
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TARGET = sys.argv[1] if len(sys.argv) > 1 else None

TOKENS = """:root{--viz-ink:#37352f;--viz-muted:#787774;--viz-hairline:#E9E9E7;--viz-faint:#D3D1CB;--viz-paper:#ffffff;--viz-cream:#F7F6F3;--viz-primary:#2a6fdb;--viz-primary-deep:#1c4fa0;--viz-primary-soft:#e3ecfb;--viz-orange:#e07b16;--viz-orange-soft:#f8e8d4;--viz-accent:#EB5757;--viz-accent-soft:#fbe3e3;--viz-teal:#2a9d8f;--viz-font:Inter,Pretendard,system-ui,sans-serif}"""
CSS = """*{box-sizing:border-box}body{margin:0;padding:18px;background:var(--viz-paper);color:var(--viz-ink);font-family:var(--viz-font)}h1{font-size:21px;margin:0 0 12px}.steps{display:flex;gap:7px;flex-wrap:wrap;margin:0 0 12px}.steps button{border:1px solid var(--viz-faint);border-radius:3px;background:var(--viz-paper);color:var(--viz-ink);padding:8px 11px;font-weight:750}.steps button[aria-pressed=true]{border-color:var(--viz-primary);background:var(--viz-primary-soft);color:var(--viz-primary-deep)}.stage{border:1px solid var(--viz-hairline);border-radius:4px;background:var(--viz-cream);padding:8px}.frame{display:none}.frame.on{display:block}svg{width:100%;height:auto;display:block}.frame[data-s^="precision-"] svg{max-width:420px;margin:0 auto}text{font-family:var(--viz-font);fill:var(--viz-ink)}.muted{fill:var(--viz-muted)}.primary{fill:var(--viz-primary);stroke:var(--viz-primary)}.orange{fill:var(--viz-orange);stroke:var(--viz-orange)}.accent{fill:var(--viz-accent);stroke:var(--viz-accent)}.ink{stroke:var(--viz-ink)}.grid{fill:var(--viz-paper);stroke:var(--viz-faint);stroke-width:1.5}.soft{fill:var(--viz-primary-soft);stroke:var(--viz-primary);stroke-width:2}.orange-soft{fill:var(--viz-orange-soft);stroke:var(--viz-orange);stroke-width:2}.arrow{fill:none;stroke:var(--viz-ink);stroke-width:2.5;marker-end:url(#arrow)}.note{font-size:15px;line-height:1.55;color:var(--viz-muted);margin:10px 2px 0}@media(max-width:420px){body{padding:9px}h1{font-size:18px}.steps button{font-size:14px;padding:7px 9px}.note{font-size:14px;line-height:1.5}}"""


def write(name, title, states, math, math_js="", note="", viewbox="0 0 760 420"):
    if TARGET and name != TARGET:
        return
    buttons = "" if len(states) == 1 else '<div class="steps" role="group" aria-label="그림 상태">' + "".join(
        f'<button type="button" data-s="{sid}" aria-pressed="{"true" if i == 0 else "false"}" data-en="{html.escape(en)}">{html.escape(label)}</button>'
        for i, (sid, label, en, _, _) in enumerate(states)) + "</div>"
    frames = "".join(
        f'<div class="frame{" on" if i == 0 else ""}" data-s="{sid}"><svg viewBox="{viewbox}" role="img" aria-label="{html.escape(aria)}">{svg}</svg></div>'
        for i, (sid, _, _, aria, svg) in enumerate(states))
    script = "" if len(states) == 1 else """<script>(function(){var bs=document.querySelectorAll('.steps button'),fs=document.querySelectorAll('.frame');bs.forEach(function(b){b.onclick=function(){bs.forEach(function(x){x.setAttribute('aria-pressed',x===b?'true':'false')});fs.forEach(function(f){f.classList.toggle('on',f.dataset.s===b.dataset.s)})}})})();</script>"""
    pure = f'<script id="viz-math-js">{math_js}\nif(typeof module!=="undefined")module.exports=VIZMATH;</script>' if math_js else ""
    doc = f'''<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{html.escape(title)}</title><!-- Purpose: chapter 2 concept comparison | Data: embedded fixture | Seed: n/a --><style>{TOKENS}{CSS}</style></head><body><h1>{html.escape(title)}</h1>{buttons}<div class="stage">{frames}</div><p class="note">{note}</p><script type="application/json" id="viz-math">{json.dumps(math, ensure_ascii=False)}</script>{pure}{script}</body></html>'''
    (ROOT / f"{name}.html").write_text(doc, encoding="utf-8")


def grid(x, y, vals, hi=None, ghost=False):
    out = []
    for r, row in enumerate(vals):
        for c, val in enumerate(row):
            cls = "soft" if hi and (r, c) in hi else "grid"
            dash = ' stroke-dasharray="6 5" opacity=".62"' if ghost else ""
            out.append(f'<rect x="{x+c*58}" y="{y+r*50}" width="52" height="44" rx="2" class="{cls}"{dash}/><text x="{x+c*58+26}" y="{y+r*50+28}" text-anchor="middle" font-size="16">{val}</text>')
    return "".join(out)


A = [[1, 2], [3, 4]]; B = [[5, 6], [7, 8]]; C = [[19, 22], [43, 50]]
base = '<defs><marker id="arrow" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0 0L8 4L0 8Z" fill="var(--viz-ink)"/></marker></defs>'


def mm_grid(x, y, vals, hi=(), revealed=(), result=False):
    """Compact matrix grid for the row×column crossing layout."""
    out = []
    for r, row in enumerate(vals):
        for c, val in enumerate(row):
            xx, yy = x + c * 56, y + r * 48
            if (r, c) in hi:
                fill = "var(--viz-orange-soft)" if result else "var(--viz-primary-soft)"
                stroke = "var(--viz-orange)" if result else "var(--viz-primary)"
                sw = 2.4
            else:
                fill, stroke, sw = "var(--viz-paper)", "var(--viz-faint)", 1.4
            shown = val if not result or (r, c) in revealed else "?"
            out.append(
                f'<rect x="{xx}" y="{yy}" width="50" height="42" rx="2" '
                f'fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'
                f'<text x="{xx+25}" y="{yy+28}" text-anchor="middle" '
                f'font-size="21" font-weight="750">{shown}</text>'
            )
    return "".join(out)


mm_states = []
for sid, lab, en, filled, text in [
    ("one-cell", "칸 하나", "One cell", {(0, 0)}, "1×5 + 2×7 = 19"),
    ("one-row", "행 하나", "One row", {(0, 0), (0, 1)}, "1행 × 두 열 → (19, 22)"),
    ("full", "전체", "Full matrix", {(0, 0), (0, 1), (1, 0), (1, 1)}, "두 행 × 두 열 → C 완성")]:
    a_hi = {(0, 0), (0, 1)} if sid != "full" else {(0, 0), (0, 1), (1, 0), (1, 1)}
    b_hi = {(0, 0), (1, 0)} if sid == "one-cell" else {(0, 0), (1, 0), (0, 1), (1, 1)}
    bands = (
        '<rect x="72" y="170" width="394" height="42" fill="var(--viz-primary-soft)" opacity=".38"/>'
        '<rect x="330" y="47" width="50" height="261" fill="var(--viz-orange-soft)" opacity=".50"/>'
    )
    if sid != "one-cell":
        bands += '<rect x="386" y="47" width="50" height="261" fill="var(--viz-orange-soft)" opacity=".32"/>'
    if sid == "full":
        bands += '<rect x="72" y="218" width="394" height="42" fill="var(--viz-primary-soft)" opacity=".28"/>'
    svg = (
        base
        + bands
        + '<text x="126" y="154" text-anchor="middle" font-size="19" font-weight="850">A</text>'
        + '<text x="384" y="30" text-anchor="middle" font-size="19" font-weight="850">B</text>'
        + '<text x="486" y="208" text-anchor="middle" font-size="19" font-weight="850">C</text>'
        + mm_grid(72, 170, A, a_hi)
        + mm_grid(330, 47, B, b_hi)
        + mm_grid(330, 170, C, filled, result=True)
        + '<text x="48" y="198" text-anchor="middle" class="primary" font-size="16" font-weight="850">행</text>'
        + '<text x="355" y="329" text-anchor="middle" class="orange" font-size="16" font-weight="850">열</text>'
        + '<path d="M182 191H318" stroke="var(--viz-primary)" stroke-width="3" marker-end="url(#arrow)"/>'
        + '<path d="M355 145V160" stroke="var(--viz-orange)" stroke-width="3" marker-end="url(#arrow)"/>'
        + f'<text x="280" y="350" text-anchor="middle" font-size="21" font-weight="850">{text}</text>'
        + '<text x="280" y="382" text-anchor="middle" class="muted" font-size="16">'
          '가로 행 띠와 세로 열 띠가 C의 결과 칸에서 만납니다.</text>'
    )
    mm_states.append((sid, lab, en, text, svg))
write("matmul-structure-frames", "행렬곱: 행 × 열로 결과 칸 채우기", mm_states,
      {"kind":"numeric","fixture":{"A":A,"B":B},"claims":[{"id":"c00","shown_as":"C 첫 칸","js":"VIZMATH.mm(A,B)[0][0]","ref":"Matrix(A).multiply(Matrix(B))[0,0]","value":19,"in_asset":"19"},{"id":"c11","shown_as":"C 마지막 칸","js":"VIZMATH.mm(A,B)[1][1]","ref":"Matrix(A).multiply(Matrix(B))[1,1]","value":50,"in_asset":"50"}]},
      "var VIZMATH=(function(){function mm(a,b){return a.map(function(r){return b[0].map(function(_,j){return r.reduce(function(s,v,k){return s+v*b[k][j]},0)})})}return{mm:mm}})();",
      "각 결과 칸은 다른 결과 칸과 값을 주고받지 않고, 자기 행과 열만 읽어 계산합니다.",
      viewbox="0 0 560 400")

AT = [[1,4],[2,5],[3,6]]
transpose_svg = base + '<text x="120" y="48" font-size="18" font-weight="800">A: 2×3</text><text x="545" y="48" font-size="18" font-weight="800">Aᵀ: 3×2</text>' + grid(80, 90, [[1,2,3],[4,5,6]], {(0,0),(0,1),(0,2)}) + '<path class="arrow" d="M320 150C390 65 430 65 500 150"/><text x="390" y="105" text-anchor="middle" class="muted" font-size="15">행 ↔ 열</text>' + grid(515, 70, AT, {(0,0),(1,0),(2,0)}) + '<text x="380" y="330" text-anchor="middle" font-size="19" font-weight="800">파란 1행 (1,2,3)이 파란 1열 (1,2,3)로 이동합니다.</text>'
write("transpose-flip", "전치: 행과 열의 역할을 맞바꾸기", [("flip","전치","Transpose","2×3 행렬의 첫 행이 3×2 전치행렬의 첫 열이 됩니다.",transpose_svg)],
      {"kind":"numeric","fixture":{"A":[[1,2,3],[4,5,6]]},"claims":[{"id":"shape_rows","shown_as":"전치 행 수","js":"VIZMATH.tr(A).length","ref":"len(Matrix(A).T.tolist())","value":3,"in_asset":"3×2"}]},
      "var VIZMATH=(function(){function tr(a){return a[0].map(function(_,j){return a.map(function(r){return r[j]})})}return{tr:tr}})();",
      "전치는 단순한 shape 수리가 아니라 축의 의미를 바꾸는 연산입니다. 샘플 축과 특성 축이 무엇인지 확인한 뒤 사용합니다.")

# True 3D rank geometry lives in a dedicated Plotly generator. Keeping the
# call here preserves the aggregate generator as the single regeneration entry.
if not TARGET or TARGET == "rank-collapse-states":
    subprocess.run([sys.executable, str(Path(__file__).with_name("rank-collapse-states.py"))], check=True)

X=[[1,2,3],[4,5,6]]; V=[10,20,30]; R=[[11,22,33],[14,25,36]]
b_states=[]
for sid,lab,en,aria in [("vector","벡터","Vector","행렬 X와 벡터 v가 나란히 있음"),("stamp","가상 확장","Virtual expansion","벡터가 각 행 자리로 가상 확장됨"),("result","결과","Result","X 더하기 v 결과가 완성됨")]:
    if sid == "vector":
        scene = (
            '<text x="125" y="58" text-anchor="middle" font-size="19" font-weight="850">X: (2,3)</text>'
            + grid(40,85,X,None)
            + '<text x="430" y="58" text-anchor="middle" font-size="19" font-weight="850">v: (3,)</text>'
            + grid(342,110,[V],None)
            + '<text x="280" y="275" text-anchor="middle" font-size="21" font-weight="850">'
              '끝 축: 3 ↔ 3</text>'
            + '<text x="280" y="308" text-anchor="middle" class="muted" font-size="16">'
              '먼저 오른쪽 끝 축이 같은지만 확인합니다.</text>'
        )
    elif sid == "stamp":
        scene = (
            '<text x="122" y="55" text-anchor="middle" font-size="19" font-weight="850">X: (2,3)</text>'
            + grid(35,90,X,None)
            + '<text x="430" y="38" text-anchor="middle" font-size="18" font-weight="850">v: (3,)</text>'
            + grid(342,55,[V],None)
            + '<path d="M430 103V132" class="arrow"/>'
            + grid(342,145,[V],None)
            + grid(342,195,[V],None,True)
            + '<text x="430" y="275" text-anchor="middle" font-size="18" font-weight="850">'
              '같은 v를 두 행에서 읽기</text>'
            + '<text x="280" y="330" text-anchor="middle" class="muted" font-size="16">'
              '점선 행은 실제 복사가 아닌 가상 확장 자리입니다.</text>'
        )
    else:
        cells = []
        for r, row in enumerate(X):
            for c, val in enumerate(row):
                xx, yy = 38 + c*168, 92 + r*92
                cells.append(
                    f'<rect x="{xx}" y="{yy}" width="148" height="72" rx="3" '
                    'fill="var(--viz-primary-soft)" stroke="var(--viz-primary)" stroke-width="2"/>'
                    f'<text x="{xx+74}" y="{yy+29}" text-anchor="middle" font-size="17">'
                    f'{val} + {V[c]}</text>'
                    f'<text x="{xx+74}" y="{yy+57}" text-anchor="middle" font-size="23" '
                    f'font-weight="850">= {R[r][c]}</text>'
                )
        scene = (
            '<text x="280" y="45" text-anchor="middle" font-size="20" font-weight="850">'
              '각 열에서 같은 v 성분을 두 행에 더하기</text>'
            + "".join(cells)
            + '<text x="280" y="317" text-anchor="middle" class="muted" font-size="16">'
              'v=(10,20,30)은 결과에서도 열별 덧셈의 원인으로 남습니다.</text>'
        )
    svg=base+scene
    b_states.append((sid,lab,en,aria,svg))
write("broadcast-stamp-states","broadcasting: (2,3) + (3,) → (2,3)",b_states,
      {"kind":"numeric","fixture":{"X":X,"v":V},"claims":[{"id":"r00","shown_as":"결과 첫 칸","js":"VIZMATH.add(X,v)[0][0]","ref":"X[0][0]+v[0]","value":11,"in_asset":"11"},{"id":"r12","shown_as":"결과 마지막 칸","js":"VIZMATH.add(X,v)[1][2]","ref":"X[1][2]+v[2]","value":36,"in_asset":"36"}]},
      "var VIZMATH=(function(){function add(x,v){return x.map(function(r){return r.map(function(n,j){return n+v[j]})})}return{add:add}})();",
      "끝 축 3이 맞으므로 v를 두 행에서 반복해 읽습니다. 점선 행은 실제 메모리 복사가 아니라 가상 확장 자리입니다.",
      viewbox="0 0 560 360")

p_states=[]

compare_scene = (
    base
    + '<rect x="5" y="6" width="171" height="356" rx="3" fill="var(--viz-paper)" '
      'stroke="var(--viz-primary)" stroke-width="2"/>'
    + '<rect x="184" y="6" width="171" height="356" rx="3" fill="var(--viz-paper)" '
      'stroke="var(--viz-accent)" stroke-width="2"/>'
    + '<text x="90" y="29" text-anchor="middle" class="primary" font-size="14" font-weight="850">작은 입력</text>'
    + '<text x="269" y="29" text-anchor="middle" class="accent" font-size="14" font-weight="850">큰 입력</text>'
    + '<text x="90" y="57" text-anchor="middle" font-size="21" font-weight="900">3 + 1 → 4</text>'
    + '<text x="269" y="57" text-anchor="middle" font-size="18" font-weight="900">10¹⁶ + 1 → 10¹⁶</text>'
    + '<text x="90" y="82" text-anchor="middle" class="muted" font-size="12">입력</text>'
    + '<text x="269" y="82" text-anchor="middle" class="muted" font-size="12">입력</text>'
    + '<rect x="27" y="90" width="126" height="39" rx="3" fill="var(--viz-primary-soft)" '
      'stroke="var(--viz-primary)" stroke-width="1.5"/>'
    + '<rect x="206" y="90" width="126" height="39" rx="3" fill="var(--viz-primary-soft)" '
      'stroke="var(--viz-primary)" stroke-width="1.5"/>'
    + '<text x="90" y="116" text-anchor="middle" font-size="19" font-weight="850">3</text>'
    + '<text x="269" y="116" text-anchor="middle" font-size="19" font-weight="850">10¹⁶</text>'
    + '<path d="M90 132V160" class="arrow"/>'
    + '<path d="M269 132V160" class="arrow"/>'
    + '<text x="108" y="151" class="orange" font-size="15" font-weight="850">+1</text>'
    + '<text x="287" y="151" class="orange" font-size="15" font-weight="850">+1</text>'
    + '<text x="90" y="178" text-anchor="middle" class="muted" font-size="12">정확한 결과 후보</text>'
    + '<text x="269" y="178" text-anchor="middle" class="muted" font-size="12">정확한 결과 후보</text>'
    + '<rect x="27" y="186" width="126" height="43" rx="3" fill="var(--viz-orange-soft)" '
      'stroke="var(--viz-orange)" stroke-width="1.5"/>'
    + '<rect x="206" y="186" width="126" height="43" rx="3" fill="var(--viz-orange-soft)" '
      'stroke="var(--viz-orange)" stroke-width="1.5"/>'
    + '<text x="90" y="214" text-anchor="middle" font-size="19" font-weight="850">4</text>'
    + '<text x="269" y="214" text-anchor="middle" font-size="17" font-weight="850">10¹⁶+1</text>'
    + '<path d="M90 232V261" class="arrow"/>'
    + '<path d="M269 232V261" class="arrow"/>'
    + '<text x="108" y="251" class="muted" font-size="11">float64 저장</text>'
    + '<text x="287" y="251" class="muted" font-size="11">float64 저장</text>'
    + '<rect x="22" y="269" width="136" height="63" rx="3" fill="var(--viz-primary-soft)" '
      'stroke="var(--viz-primary)" stroke-width="2.5"/>'
    + '<rect x="201" y="269" width="136" height="63" rx="3" fill="var(--viz-accent-soft)" '
      'stroke="var(--viz-accent)" stroke-width="2.5"/>'
    + '<text x="90" y="291" text-anchor="middle" class="muted" font-size="11">저장 결과</text>'
    + '<text x="269" y="291" text-anchor="middle" class="muted" font-size="11">저장 결과</text>'
    + '<text x="90" y="319" text-anchor="middle" font-size="22" font-weight="900">4</text>'
    + '<text x="269" y="319" text-anchor="middle" class="accent" font-size="20" font-weight="900">10¹⁶</text>'
    + '<text x="90" y="352" text-anchor="middle" class="primary" font-size="14" font-weight="850">변화가 보입니다</text>'
    + '<text x="269" y="352" text-anchor="middle" class="accent" font-size="14" font-weight="850">변화가 없습니다</text>'
)
p_states.append((
    "precision-compare", "결과 비교", "Compare results",
    "왼쪽은 3에 1을 더해 float64 저장 결과가 4로 바뀌고, 오른쪽은 10의 16제곱에 1을 더해도 저장 결과가 10의 16제곱으로 유지됩니다.",
    compare_scene,
))

why_scene = (
    base
    + '<rect x="5" y="6" width="121" height="356" rx="3" fill="var(--viz-paper)" '
      'stroke="var(--viz-primary)" stroke-width="2"/>'
    + '<rect x="134" y="6" width="221" height="356" rx="3" fill="var(--viz-paper)" '
      'stroke="var(--viz-accent)" stroke-width="2"/>'
    + '<text x="65" y="32" text-anchor="middle" class="primary" font-size="17" font-weight="900">3 + 1</text>'
    + '<text x="244" y="32" text-anchor="middle" class="accent" font-size="17" font-weight="900">10¹⁶ + 1</text>'
    + '<text x="65" y="66" text-anchor="middle" class="muted" font-size="11">정확한 후보</text>'
    + '<rect x="18" y="75" width="94" height="47" rx="3" fill="var(--viz-orange-soft)" '
      'stroke="var(--viz-orange)" stroke-width="1.5"/>'
    + '<text x="65" y="106" text-anchor="middle" font-size="21" font-weight="900">4</text>'
    + '<path d="M65 126V153" class="arrow"/>'
    + '<text x="65" y="171" text-anchor="middle" class="muted" font-size="10">정확히 표현 가능</text>'
    + '<rect x="18" y="178" width="94" height="64" rx="3" fill="var(--viz-primary-soft)" '
      'stroke="var(--viz-primary)" stroke-width="2.5"/>'
    + '<text x="65" y="198" text-anchor="middle" class="muted" font-size="10">저장 결과</text>'
    + '<text x="65" y="229" text-anchor="middle" font-size="24" font-weight="900">4</text>'
    + '<text x="65" y="276" text-anchor="middle" class="primary" font-size="13" font-weight="850">그대로 저장</text>'
    + '<text x="244" y="62" text-anchor="middle" class="muted" font-size="11">정확한 후보 10¹⁶+1</text>'
    + '<path d="M153 143H337" stroke="var(--viz-ink)" stroke-width="2"/>'
    + '<path d="M161 132V155M244 132V155M329 132V155" stroke="var(--viz-ink)" stroke-width="2"/>'
    + '<circle cx="161" cy="143" r="7" class="primary"/>'
    + '<circle cx="244" cy="143" r="7" class="orange"/>'
    + '<circle cx="329" cy="143" r="7" fill="var(--viz-paper)" stroke="var(--viz-ink)" stroke-width="2"/>'
    + '<path d="M244 126Q205 82 166 126" fill="none" stroke="var(--viz-accent)" '
      'stroke-width="2.5" stroke-dasharray="5 4" marker-end="url(#arrow)"/>'
    + '<text x="161" y="177" text-anchor="middle" font-size="13" font-weight="850">10¹⁶</text>'
    + '<text x="244" y="177" text-anchor="middle" class="orange" font-size="12" font-weight="850">+1 후보</text>'
    + '<text x="329" y="177" text-anchor="middle" font-size="13" font-weight="850">10¹⁶+2</text>'
    + '<text x="161" y="201" text-anchor="middle" class="primary" font-size="11" font-weight="850">LSB 0</text>'
    + '<text x="329" y="201" text-anchor="middle" class="muted" font-size="11">LSB 1</text>'
    + '<text x="244" y="228" text-anchor="middle" class="muted" font-size="11">정확한 후보는 두 저장 눈금의 중간</text>'
    + '<rect x="153" y="243" width="183" height="67" rx="3" fill="var(--viz-accent-soft)" '
      'stroke="var(--viz-accent)" stroke-width="2.5"/>'
    + '<text x="244" y="265" text-anchor="middle" class="muted" font-size="10">float64 저장 결과</text>'
    + '<text x="244" y="293" text-anchor="middle" class="accent" font-size="20" font-weight="900">10¹⁶</text>'
    + '<text x="244" y="333" text-anchor="middle" class="muted" font-size="11">간격(ULP)=2 · 동률이면 가수 LSB 0 쪽</text>'
    + '<text x="244" y="351" text-anchor="middle" class="muted" font-size="10">십진수 끝자리의 짝홀을 보는 규칙이 아닙니다.</text>'
)
p_states.append((
    "precision-why", "저장 이유", "Why storage differs",
    "왼쪽의 정확한 후보 4는 float64로 그대로 저장되고, 오른쪽의 정확한 후보 10의 16제곱 더하기 1은 간격 2인 두 저장 눈금의 중간에서 가수 마지막 비트가 0인 10의 16제곱으로 저장됩니다.",
    why_scene,
))

write("precision-loss-states","같은 +1, 다른 float64 저장 결과",p_states,
      {"kind":"numeric","fixture":{"small":3,"large":10000000000000000},"claims":[{"id":"small_sum","shown_as":"3+1","js":"VIZMATH.add(small,1)","ref":"Integer(small)+1","value":4,"in_asset":"3 + 1 → 4"},{"id":"large_lost","shown_as":"1e16+1 동일성","js":"VIZMATH.add(large,1)===large?1:0","ref":"1","value":1,"in_asset":False},{"id":"ulp","shown_as":"1e16 부근 간격","js":"VIZMATH.nextGap(large)","ref":"float(np.spacing(large))","value":2,"in_asset":"간격(ULP)=2"}]},
      "var VIZMATH=(function(){function add(a,b){return a+b}function nextGap(x){var b=new ArrayBuffer(8),v=new DataView(b);v.setFloat64(0,x,false);var hi=v.getUint32(0,false),lo=v.getUint32(4,false);if(lo===4294967295){hi+=1;lo=0}else{lo+=1}v.setUint32(0,hi,false);v.setUint32(4,lo,false);return v.getFloat64(0,false)-x}return{add:add,nextGap:nextGap}})();",
      "두 패널은 같은 +1을 비교합니다. 정확한 결과 후보와 실제 float64 저장 결과를 위에서 아래로 구분해 읽습니다.",
      viewbox="0 0 360 370")

def pixel_portrait(done):
    out = []
    # A tiny public-domain Mona Lisa mnemonic: hair, face and shoulders.
    colors = {}
    for r in range(10):
        for c in range(10):
            if 1 <= r <= 7 and 2 <= c <= 7:
                colors[(r,c)] = "var(--viz-orange-soft)"
            if (r <= 6 and c in (1,2,7,8)) or (r in (0,1) and 3 <= c <= 6):
                colors[(r,c)] = "var(--viz-ink)"
            if r >= 7 and 1 <= c <= 8:
                colors[(r,c)] = "var(--viz-primary)"
    for i, ((r,c), color) in enumerate(sorted(colors.items())):
        fill = color if i < done else "var(--viz-paper)"
        out.append(
            f'<rect x="{180+c*20}" y="{82+r*20}" width="18" height="18" rx="1" '
            f'fill="{fill}" stroke="var(--viz-faint)" stroke-width="1"/>'
        )
    return "".join(out)


def nozzles(count):
    return "".join(
        f'<path d="M{72+i*(416/max(1,count-1)):.1f} 42l-7 18h14z" '
        'fill="var(--viz-orange)" stroke="var(--viz-ink)" stroke-width="1"/>'
        for i in range(count)
    )


cpu_svg=(base+'<text x="280" y="24" text-anchor="middle" font-size="18" font-weight="850">같은 한 차례 · 같은 픽셀 그림</text>'
         +nozzles(4)+pixel_portrait(12)
         +'<text x="280" y="311" text-anchor="middle" font-size="17" font-weight="850">소수 총구가 좁은 폭을 진행</text>'
         +'<text x="280" y="339" text-anchor="middle" class="muted" font-size="14">CPU도 멀티코어·SIMD로 여러 픽셀을 함께 처리합니다.</text>')
gpu_svg=(base+'<text x="280" y="24" text-anchor="middle" font-size="18" font-weight="850">같은 한 차례 · 같은 픽셀 그림</text>'
         +nozzles(18)+pixel_portrait(58)
         +'<text x="280" y="311" text-anchor="middle" font-size="17" font-weight="850">많은 총구가 타일을 넓게 나눠 진행</text>'
         +'<text x="280" y="339" text-anchor="middle" class="muted" font-size="14">GPU도 타일 안 곱셈·합산과 여러 차례의 진행이 필요합니다.</text>')
write("cpu-vs-gpu-painting","CPU와 GPU: 같은 그림을 칠하는 병렬 폭의 차이",[("cpu","CPU 실행","CPU execution","같은 시간 조각에서 CPU의 좁은 병렬 폭으로 픽셀 그림 일부를 칠함",cpu_svg),("gpu","GPU 실행","GPU execution","같은 시간 조각에서 GPU의 넓은 병렬 폭으로 같은 픽셀 그림을 더 많이 칠함",gpu_svg)],{"kind":"diagram","fixture":{},"claims":[]},note="두 화면은 같은 시간 조각·같은 픽셀 그림을 비교하는 개념 모형이며 실제 성능비가 아닙니다. CPU도 병렬이고, GPU도 여러 차례·reduction·메모리 비용이 있어 항상 빠르지는 않습니다.",viewbox="0 0 560 360")

print("wrote route-A chapter 2 visualizations")
