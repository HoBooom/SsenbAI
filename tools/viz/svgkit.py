"""SsenbAI 2D 자체완결 HTML 생성 헬퍼 — DESIGN.md v3 §4.5 '생성 경로'.

좌표를 수치 계산으로 얻어야 하는 자료(회귀선·분포·PCA 축·등고선·손계산 단계)를
numpy/sympy 로 계산한 뒤 **SVG 를 구워 자체완결 HTML 한 장**으로 내보낸다.
webp 는 만들지 않는다(v3에서 matplotlib 경로 폐지).

    import sys; sys.path.insert(0, "tools/viz")
    from svgkit import SVG, Scale, T, write2d

    sx = Scale((0, 10), (60, 660)); sy = Scale((0, 5), (300, 30))
    s = SVG(700, 340)
    s.axes(sx, sy, xlabel="x", ylabel="y")
    s.poly([(sx(x), sy(m*x+b)) for x in (0, 10)], stroke=T.accent, w=3)
    write2d("out.html", title="Least squares line",
            purpose="show that the fitted line minimises squared vertical gaps",
            svg=s, math={"kind": "numeric", "fixture": {...}, "claims": [...]},
            math_js=JS_SRC)

규율(자동 반영): viewBox·role/aria-label·토큰만 사용·영문 라벨·외부 요청 0.
저작 뒤 반드시 `python3 tools/viz/mathcheck.py <out.html>` 로 검증한다.
"""
from __future__ import annotations

import html as _html
import json
import os

TOKENS_CSS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tokens.css")


class T:
    """토큰 참조 — inline hex 금지(DESIGN v3 §2)."""
    ink = "var(--viz-ink)"
    muted = "var(--viz-muted)"
    hairline = "var(--viz-hairline)"
    faint = "var(--viz-faint)"
    paper = "var(--viz-paper)"
    cream = "var(--viz-cream)"
    accent = "var(--viz-accent)"
    primary = "var(--viz-primary)"
    primary_deep = "var(--viz-primary-deep)"
    primary_soft = "var(--viz-primary-soft)"
    orange = "var(--viz-orange)"
    orange_soft = "var(--viz-orange-soft)"
    magenta = "var(--viz-magenta)"
    teal = "var(--viz-teal)"
    yellow = "var(--viz-yellow)"
    purple = "var(--viz-purple)"
    green = "var(--viz-green)"


class Scale:
    """선형 스케일 — 데이터 좌표를 SVG px 로. y 는 rng 를 뒤집어 주면 위가 큰 값이 된다."""

    def __init__(self, dom, rng):
        (self.d0, self.d1), (self.r0, self.r1) = dom, rng

    def __call__(self, v: float) -> float:
        if self.d1 == self.d0:
            return self.r0
        return self.r0 + (v - self.d0) * (self.r1 - self.r0) / (self.d1 - self.d0)


def _n(v: float) -> str:
    """px 좌표 문자열 — 소수 2자리로 잘라 diff 안정성 확보."""
    s = f"{float(v):.2f}".rstrip("0").rstrip(".")
    return s if s not in ("", "-0") else "0"


def _attrs(d: dict) -> str:
    return "".join(f' {k.replace("_", "-")}="{v}"' for k, v in d.items() if v is not None)


class SVG:
    def __init__(self, w: int, h: int, label: str = ""):
        self.w, self.h, self.label, self.parts = w, h, label, []

    # ── 기본 도형 ────────────────────────────────────────────────────────────
    def line(self, x1, y1, x2, y2, stroke=T.ink, w=2, dash=None, **kw):
        self.parts.append(
            f'<line x1="{_n(x1)}" y1="{_n(y1)}" x2="{_n(x2)}" y2="{_n(y2)}" '
            f'stroke="{stroke}" stroke-width="{w}"'
            + (f' stroke-dasharray="{dash}"' if dash else "") + _attrs(kw) + "/>")
        return self

    def rect(self, x, y, w, h, fill=T.paper, stroke=T.ink, sw=2.4, rx=3, **kw):
        self.parts.append(
            f'<rect x="{_n(x)}" y="{_n(y)}" width="{_n(w)}" height="{_n(h)}" rx="{rx}" '
            f'fill="{fill}" stroke="{stroke}" stroke-width="{sw}"' + _attrs(kw) + "/>")
        return self

    def circle(self, cx, cy, r, fill=T.primary, stroke="var(--viz-paper)", sw=2, **kw):
        self.parts.append(
            f'<circle cx="{_n(cx)}" cy="{_n(cy)}" r="{_n(r)}" fill="{fill}" '
            f'stroke="{stroke}" stroke-width="{sw}"' + _attrs(kw) + "/>")
        return self

    def poly(self, pts, stroke=T.primary, w=2.4, fill="none", dash=None, **kw):
        d = " ".join(f"{_n(x)},{_n(y)}" for x, y in pts)
        self.parts.append(
            f'<polyline points="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{w}"'
            + (f' stroke-dasharray="{dash}"' if dash else "")
            + ' stroke-linejoin="miter"' + _attrs(kw) + "/>")
        return self

    def path(self, d, stroke=T.ink, w=2, fill="none", **kw):
        self.parts.append(
            f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{w}"'
            + _attrs(kw) + "/>")
        return self

    def text(self, x, y, s, size=12.5, fill=T.ink, anchor="middle", weight=700, italic=False, **kw):
        self.parts.append(
            f'<text x="{_n(x)}" y="{_n(y)}" text-anchor="{anchor}" font-size="{size}" '
            f'font-weight="{weight}" fill="{fill}"'
            + (' font-style="italic"' if italic else "") + _attrs(kw) + ">"
            + _html.escape(str(s)) + "</text>")
        return self

    def arrow(self, x1, y1, x2, y2, stroke=T.accent, w=2.6, head=7):
        """직선 + 삼각 화살촉(주석이 범례보다 먼저 — DESIGN v3 §3-5)."""
        import math
        a = math.atan2(y2 - y1, x2 - x1)
        bx, by = x2 - head * math.cos(a), y2 - head * math.sin(a)
        self.line(x1, y1, bx, by, stroke=stroke, w=w)
        p = [(x2, y2),
             (x2 - head * math.cos(a - 0.42), y2 - head * math.sin(a - 0.42)),
             (x2 - head * math.cos(a + 0.42), y2 - head * math.sin(a + 0.42))]
        self.parts.append('<polygon points="' + " ".join(f"{_n(x)},{_n(y)}" for x, y in p)
                          + f'" fill="{stroke}"/>')
        return self

    # ── 축 ──────────────────────────────────────────────────────────────────
    def axes(self, sx: Scale, sy: Scale, xticks=None, yticks=None,
             xlabel=None, ylabel=None, grid=True, fmt="{:g}"):
        x0, x1 = sx(sx.d0), sx(sx.d1)
        y0, y1 = sy(sy.d0), sy(sy.d1)
        if grid:
            for t in (yticks or []):
                self.line(x0, sy(t), x1, sy(t), stroke=T.hairline, w=1)
        self.line(x0, y0, x1, y0, stroke=T.ink, w=2)
        self.line(x0, y0, x0, y1, stroke=T.ink, w=2)
        for t in (xticks or []):
            self.line(sx(t), y0, sx(t), y0 + 5, stroke=T.ink, w=1.4)
            self.text(sx(t), y0 + 18, fmt.format(t), size=11.5, fill=T.muted, weight=600)
        for t in (yticks or []):
            self.line(x0 - 5, sy(t), x0, sy(t), stroke=T.ink, w=1.4)
            self.text(x0 - 9, sy(t) + 4, fmt.format(t), size=11.5, fill=T.muted,
                      weight=600, anchor="end")
        if xlabel:
            self.text((x0 + x1) / 2, y0 + 36, xlabel, size=12, fill=T.muted, italic=True)
        if ylabel:
            self.text(x0 - 34, (y0 + y1) / 2, ylabel, size=12, fill=T.muted, italic=True,
                      transform=f"rotate(-90 {_n(x0 - 34)} {_n((y0 + y1) / 2)})")
        return self

    def render(self) -> str:
        lab = _html.escape(self.label or "figure")
        return (f'<svg viewBox="0 0 {self.w} {self.h}" role="img" aria-label="{lab}">\n  '
                + "\n  ".join(self.parts) + "\n</svg>")


# ── 문서 조립 ────────────────────────────────────────────────────────────────
def _tokens_root() -> str:
    with open(TOKENS_CSS, encoding="utf-8") as fh:
        css = fh.read()
    start = css.index(":root")
    return css[start:]


_CSS = """
*{box-sizing:border-box}
body{margin:0;background:var(--viz-paper);color:var(--viz-ink);font-family:var(--viz-font);
padding:14px 14px 18px;-webkit-font-smoothing:antialiased}
.kicker{font-size:11px;font-weight:800;letter-spacing:.08em;text-transform:uppercase;
color:var(--viz-accent);margin:0 0 4px}
h1{font-size:17px;font-weight:900;margin:0 0 10px;line-height:1.25}
.steps{display:flex;gap:8px;margin:0 0 10px;flex-wrap:wrap}
.steps button{font:inherit;font-size:12.5px;font-weight:700;padding:7px 13px;cursor:pointer;
background:var(--viz-paper);color:var(--viz-ink);border:1px solid var(--viz-ink);
border-radius:var(--viz-radius-btn);transition:background .18s,color .18s}
.steps button:hover,.steps button[aria-pressed="true"]{background:var(--viz-ink);color:var(--viz-paper)}
.legend{display:flex;gap:12px;font-size:12px;font-weight:600;margin:0 0 8px;flex-wrap:wrap;
color:var(--viz-ink-70)}
.legend .sq{width:9px;height:9px;display:inline-block;margin-right:4px}
.legend .sw{width:9px;height:9px;border-radius:50%;display:inline-block;margin-right:4px}
.stage{border:1px solid var(--viz-hairline);border-radius:var(--viz-radius-panel);padding:12px;
background:var(--viz-paper)}
svg{width:100%;height:auto;display:block;overflow:visible}
.readout{display:grid;grid-template-columns:repeat(auto-fit,minmax(120px,1fr));gap:8px;margin-top:10px}
.cell{background:var(--viz-cream);border:1px solid var(--viz-hairline);
border-radius:var(--viz-radius-panel);padding:9px 11px}
.cell .k{font-size:11.5px;font-weight:700;color:var(--viz-ink-70);margin-bottom:3px}
.cell .v{font-size:19px;font-weight:900;font-variant-numeric:tabular-nums;line-height:1.1}
.note{margin-top:10px;font-size:12.5px;line-height:1.55;color:var(--viz-ink-70)}
@media (prefers-reduced-motion:reduce){.steps button{transition:none}}
""".strip()


def write2d(path: str, *, title: str, purpose: str, svg: SVG,
            kicker: str | None = None, h1: str | None = None,
            legend: list[tuple[str, str]] | None = None,
            readout: list[tuple[str, str]] | None = None,
            note: str | None = None,
            math: dict | None = None, math_js: str | None = None,
            extra_js: str | None = None, seed: str = "n/a") -> str:
    """계산이 끝난 SVG 를 DESIGN v3 §4.1 골격의 자체완결 HTML 로 저장한다."""
    math = math or {"kind": "diagram", "fixture": {}, "claims": []}
    head = [
        '<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"/>',
        '<meta name="viewport" content="width=device-width,initial-scale=1"/>',
        f"<title>{_html.escape(title)}</title>",
        f"<!-- Purpose: {purpose} | Data: embedded fixture (deterministic) | Seed: {seed} -->",
        "<!-- generated by tools/viz/svgkit.py (DESIGN.md v3 §4.5) - edit the .py source, not this file -->",
        "<style>", _tokens_root(), _CSS, "</style></head><body>",
    ]
    body = []
    if kicker:
        body.append(f'<p class="kicker">{_html.escape(kicker)}</p>')
    if h1:
        body.append(f"<h1>{_html.escape(h1)}</h1>")
    if legend:
        items = "".join(
            f'<span><span class="sq" style="background:{c}"></span>{_html.escape(l)}</span>'
            for l, c in legend)
        body.append(f'<div class="legend">{items}</div>')
    body.append(f'<div class="stage">{svg.render()}</div>')
    if readout:
        cells = "".join(
            f'<div class="cell"><div class="k">{_html.escape(k)}</div>'
            f'<div class="v">{_html.escape(v)}</div></div>' for k, v in readout)
        body.append(f'<div class="readout">{cells}</div>')
    if note:
        body.append(f'<p class="note">{_html.escape(note)}</p>')

    tail = ['<script type="application/json" id="viz-math">'
            + json.dumps(math, ensure_ascii=False, indent=2) + "</script>"]
    if math_js:
        tail.append('<script id="viz-math-js">' + math_js.strip()
                    + '\nif(typeof module!=="undefined")module.exports=VIZMATH;</script>')
    if extra_js:
        tail.append("<script>" + extra_js.strip() + "</script>")
    tail.append("</body></html>")

    out = "\n".join(head + body + tail) + "\n"
    os.makedirs(os.path.dirname(os.path.abspath(path)) or ".", exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(out)
    print("wrote", path, f"({len(out) / 1024:.1f} KB)")
    return out
