"""matplotlib → 토큰화 SVG → v3 자체완결 HTML 브리지 — DESIGN.md v3 §4.5 '생성 경로'.

**왜 필요한가.** 손좌표 SVG(`svgkit`)는 도식·영수증·박스&화살표에는 충분하지만
막대·축·눈금·곡선·등고선·산점 같은 *수치 플롯*에서는 matplotlib의 레이아웃 품질을 따라가지
못한다(눈금 간격·축 여백·클리핑·겹침 회피를 전부 손으로 재발명해야 한다).

그렇다고 webp로 굽는 v2로 돌아가면 v3가 얻은 다섯 가지(토큰 반응·벡터·텍스트 접근성·
diff 가능·재렌더 불요)를 통째로 잃는다. 이 모듈은 **그릴 때만 matplotlib을 쓰고, 내보낼 때는
SVG로 뽑아 팔레트를 토큰으로 치환**해 v3 자산 규격을 그대로 만족시킨다.

    rcParams["svg.fonttype"]="none"  → 글자가 path가 아니라 진짜 <text> 로 남는다
    savefig(format="svg")            → 벡터 + 10KB 안팎
    hex → var(--viz-*)               → 프론트가 iframe에 주입하는 테마에 반응한다

사용:
    import sys; sys.path.insert(0, "tools/viz")
    from mplsvg import figure, render, write2d_mpl, P

    def draw(ax, state):
        ax.bar(range(5), res, color=[P.PRIMARY if r >= 0 else P.ORANGE for r in res])
        if state == "mean": ax.axhline(mse, color=P.ACCENT)

    write2d_mpl("out.html", title="...", purpose="...",
                states=[("residual", "residual bars", "alt text", draw), ...],
                math={...}, math_js=JS)

산출물은 `.html` 하나다. webp는 만들지 않는다. 저작 뒤 `mathcheck.py`로 검증한다.
"""
from __future__ import annotations

import html as _html
import io
import json
import os
import re

import matplotlib
matplotlib.use("Agg")
matplotlib.rcParams["svg.fonttype"] = "none"      # 글자를 path로 굽지 않는다(§3-6 접근성)
matplotlib.rcParams["svg.hashsalt"] = "ssenbai"   # id 생성을 결정론으로 고정(§3-4)
matplotlib.rcParams["axes.unicode_minus"] = False
import matplotlib.pyplot as plt                    # noqa: E402

from fonts import L, use_korean_font               # noqa: E402,F401  자산 소스가 L을 그대로 쓴다
from svgkit import _CSS, _tokens_root              # noqa: E402  골격 재사용

# 한글 글리프 폰트 등록(2026-07-28). 최종 렌더는 브라우저가 `--viz-font`로 하지만,
# matplotlib이 **글자 폭을 재서 배치를 정하므로** 여기서도 같은 글리프가 있어야
# 라벨이 겹치거나 잘리지 않는다.
use_korean_font()


class P:
    """matplotlib에 넘길 hex — 내보낼 때 TOKEN_MAP이 토큰으로 바꾼다(자산에는 hex가 남지 않음)."""
    INK = "#37352f"; MUTED = "#787774"; HAIRLINE = "#E9E9E7"; FAINT = "#D3D1CB"
    PAPER = "#ffffff"; CREAM = "#F7F6F3"
    PRIMARY = "#2a6fdb"; PRIMARY_DEEP = "#1c4fa0"; PRIMARY_SOFT = "#e3ecfb"
    ORANGE = "#e07b16"; ORANGE_SOFT = "#f8e8d4"
    ACCENT = "#EB5757"; ACCENT_SOFT = "#fbe3e3"
    MAGENTA = "#c2408e"; TEAL = "#2a9d8f"; YELLOW = "#f2b705"
    PURPLE = "#7a4fd0"; GREEN = "#1f9d76"


TOKEN_MAP = {
    P.INK: "var(--viz-ink)", P.MUTED: "var(--viz-muted)",
    P.HAIRLINE: "var(--viz-hairline)", P.FAINT: "var(--viz-faint)",
    P.PAPER: "var(--viz-paper)", P.CREAM: "var(--viz-cream)",
    P.PRIMARY: "var(--viz-primary)", P.PRIMARY_DEEP: "var(--viz-primary-deep)",
    P.PRIMARY_SOFT: "var(--viz-primary-soft)", P.ORANGE: "var(--viz-orange)",
    P.ORANGE_SOFT: "var(--viz-orange-soft)", P.ACCENT: "var(--viz-accent)",
    P.ACCENT_SOFT: "var(--viz-accent-soft)", P.MAGENTA: "var(--viz-magenta)",
    P.TEAL: "var(--viz-teal)", P.YELLOW: "var(--viz-yellow)",
    P.PURPLE: "var(--viz-purple)", P.GREEN: "var(--viz-green)",
    "#000000": "var(--viz-ink)", "#000": "var(--viz-ink)",
}

RE_FONT = re.compile(r"font-family:\s*[^;\"]+", re.I)
RE_SIZE = re.compile(r'(<svg[^>]*?)\s(?:width|height)="[^"]*"', re.I)
RE_META = re.compile(r"<metadata>.*?</metadata>", re.S | re.I)
RE_DECL = re.compile(r"<\?xml.*?\?>|<!DOCTYPE[^>]*>", re.S | re.I)
RE_HEXANY = re.compile(r"#[0-9a-fA-F]{6}\b")


def figure(w: float = 7.0, h: float = 3.4, dpi: int = 100):
    """축 없는 캔버스 기본값 — 플롯형은 ax.axis("on")으로 되살린다."""
    fig, ax = plt.subplots(figsize=(w, h), dpi=dpi)
    fig.patch.set_alpha(0)          # 배경은 페이지(--viz-paper)에 맡긴다
    ax.set_facecolor("none")
    return fig, ax


def _clean(svg: str, uid: str) -> str:
    """matplotlib SVG → v3 자산 규격(토큰 색·viewBox·결정론·id 충돌 없음)."""
    svg = RE_DECL.sub("", svg)
    svg = RE_META.sub("", svg)                       # <dc:date> 제거 = diff 안정
    svg = RE_SIZE.sub(r"\1", svg)
    svg = RE_SIZE.sub(r"\1", svg)                    # width·height 두 번
    svg = RE_FONT.sub("font-family:var(--viz-font)", svg)
    for hexv, tok in TOKEN_MAP.items():
        svg = re.sub(re.escape(hexv), tok, svg, flags=re.I)
    # 여러 상태 SVG를 한 문서에 넣으므로 내부 id를 상태별로 네임스페이스한다
    for aid in sorted(set(re.findall(r'id="([^"]+)"', svg)), key=len, reverse=True):
        svg = svg.replace(f'id="{aid}"', f'id="{uid}-{aid}"')
        svg = svg.replace(f'xlink:href="#{aid}"', f'xlink:href="#{uid}-{aid}"')
        svg = svg.replace(f'href="#{aid}"', f'href="#{uid}-{aid}"')
        svg = svg.replace(f'url(#{aid})', f'url(#{uid}-{aid})')
    stray = sorted(set(RE_HEXANY.findall(svg)))
    if stray:
        raise SystemExit(
            f"[mplsvg] 토큰에 없는 색이 남았습니다: {stray}\n"
            f"  → P.* 상수만 쓰거나 TOKEN_MAP에 등록하세요(DESIGN v3 §2 inline hex 금지).")
    return svg.strip()


def render(draw, state: str, *, w: float = 7.0, h: float = 3.4,
           label: str = "", uid: str = "s") -> str:
    """draw(ax, state)를 실행해 토큰화된 SVG 문자열 하나를 얻는다."""
    fig, ax = figure(w, h)
    draw(ax, state)
    buf = io.StringIO()
    fig.savefig(buf, format="svg", bbox_inches="tight", transparent=True,
                metadata={"Date": None})            # 날짜 제거 = 결정론
    plt.close(fig)
    svg = _clean(buf.getvalue(), uid)
    if label:
        svg = svg.replace("<svg ", f'<svg role="img" aria-label="{_html.escape(label)}" ', 1)
    return svg


def write2d_mpl(path: str, *, title: str, purpose: str, states: list,
                kicker: str | None = None, h1: str | None = None,
                legend: list | None = None, readout: list | None = None,
                note: str | None = None, math: dict | None = None,
                math_js: str | None = None, seed: str = "n/a",
                w: float = 7.0, h: float = 3.4) -> str:
    """states = [(state_id, button_label, aria_label, draw_fn), ...] — 1개면 정적 자산."""
    math = math or {"kind": "diagram", "fixture": {}, "claims": []}
    svgs = [(sid, lab, render(fn, sid, w=w, h=h, label=aria, uid=sid))
            for sid, lab, aria, fn in states]

    out = ['<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"/>',
           '<meta name="viewport" content="width=device-width,initial-scale=1"/>',
           f"<title>{_html.escape(title)}</title>",
           f"<!-- Purpose: {purpose} | Data: embedded fixture (deterministic) | Seed: {seed} -->",
           "<!-- generated by tools/viz/mplsvg.py (matplotlib -> tokenised SVG, DESIGN v3 §4.5)",
           "     edit the .py source, not this file. -->",
           "<style>", _tokens_root(), _CSS,
           ".frame{display:none}.frame.on{display:block}",
           "</style></head><body>"]
    if kicker:
        out.append(f'<p class="kicker">{_html.escape(kicker)}</p>')
    if h1:
        out.append(f"<h1>{_html.escape(h1)}</h1>")
    if len(svgs) > 1:
        btns = "".join(
            f'<button type="button" data-s="{sid}" aria-pressed="{"true" if i == 0 else "false"}">'
            f"{_html.escape(lab)}</button>" for i, (sid, lab, _) in enumerate(svgs))
        out.append(f'<div class="steps" role="group" aria-label="figure state">{btns}</div>')
    if legend:
        out.append('<div class="legend">' + "".join(
            f'<span><span class="sq" style="background:{c}"></span>{_html.escape(l)}</span>'
            for l, c in legend) + "</div>")
    frames = "".join(f'<div class="frame{" on" if i == 0 else ""}" data-s="{sid}">{svg}</div>'
                     for i, (sid, _, svg) in enumerate(svgs))
    out.append(f'<div class="stage">{frames}</div>')
    if readout:
        out.append('<div class="readout">' + "".join(
            f'<div class="cell"><div class="k">{_html.escape(k)}</div>'
            f'<div class="v">{_html.escape(v)}</div></div>' for k, v in readout) + "</div>")
    if note:
        out.append(f'<p class="note">{note}</p>')

    out.append('<script type="application/json" id="viz-math">'
               + json.dumps(math, ensure_ascii=False, indent=2) + "</script>")
    if math_js:
        out.append('<script id="viz-math-js">' + math_js.strip()
                   + '\nif(typeof module!=="undefined")module.exports=VIZMATH;</script>')
    if len(svgs) > 1:
        out.append("""<script>(function(){
  var bs=document.querySelectorAll('.steps button'),fs=document.querySelectorAll('.frame');
  bs.forEach(function(b){b.onclick=function(){
    bs.forEach(function(o){o.setAttribute('aria-pressed',o===b?'true':'false');});
    fs.forEach(function(f){f.classList.toggle('on',f.dataset.s===b.dataset.s);});};});
})();</script>""")
    out.append("</body></html>")

    doc = "\n".join(out) + "\n"
    os.makedirs(os.path.dirname(os.path.abspath(path)) or ".", exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(doc)
    print("wrote", path, f"({len(doc) / 1024:.1f} KB, {len(svgs)} state)")
    return doc
