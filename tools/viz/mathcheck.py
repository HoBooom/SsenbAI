#!/usr/bin/env python3
"""SsenbAI 학습 시각자료 수학 정확도 검증기 — DESIGN.md v3 §5 (2026-07-27).

2D/3D 자체완결 HTML 자산이 화면에 보여 주는 수치가 실제로 맞는지 검사한다.
핵심은 **두 독립 구현의 교차 검증**이다:
  · 자산 안의 순수 JS 함수(`<script id="viz-math-js">`)를 node로 단독 실행한 값
  · 같은 fixture로 정의에서 다시 세운 sympy 식(`claims[].ref`)의 값
둘이 허용오차 안에서 같아야 통과한다. 한쪽만 맞으면(=옮겨 적은 식이면) 같은 실수를
두 번 하게 되므로, `ref`는 JS 번역이 아니라 **정의로 되돌아간 식**이어야 한다(검수 항목).

사용:
    python3 tools/viz/mathcheck.py <파일|디렉토리> ...
    python3 tools/viz/mathcheck.py _workspace/content/ml          # 재귀
    python3 tools/viz/mathcheck.py --legacy-ok _workspace/content # frames 레거시 무시

종료코드 0=통과, 1=실패. 게이트(quality-gates 15-4)가 이 명령을 그대로 호출한다.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import tempfile

# ─── 자산에서 블록 뽑기 ────────────────────────────────────────────────────────
RE_MATH_JSON = re.compile(
    r'<script[^>]*type=["\']application/json["\'][^>]*id=["\']viz-math["\'][^>]*>(.*?)</script>',
    re.S | re.I)
RE_MATH_JSON_ALT = re.compile(
    r'<script[^>]*id=["\']viz-math["\'][^>]*type=["\']application/json["\'][^>]*>(.*?)</script>',
    re.S | re.I)
RE_MATH_JS = re.compile(
    r'<script[^>]*id=["\']viz-math-js["\'][^>]*>(.*?)</script>', re.S | re.I)


def extract(html: str):
    m = RE_MATH_JSON.search(html) or RE_MATH_JSON_ALT.search(html)
    decl = m.group(1).strip() if m else None
    m2 = RE_MATH_JS.search(html)
    return decl, (m2.group(1) if m2 else None)


# ─── sympy 쪽 독립 재계산 ──────────────────────────────────────────────────────
def sympy_env(fixture: dict) -> dict:
    import sympy as sp
    import numpy as np
    env = {
        "__builtins__": {
            "abs": abs, "min": min, "max": max, "sum": sum, "len": len,
            "range": range, "sorted": sorted, "float": float, "int": int,
            "round": round, "list": list, "enumerate": enumerate, "zip": zip,
            "map": map, "filter": filter, "pow": pow, "all": all, "any": any,
        },
        "sp": sp, "np": np,
    }
    # 자주 쓰는 sympy 심볼을 평평하게 노출
    for name in ("Rational", "sqrt", "log", "exp", "pi", "E", "Abs", "Sum",
                 "symbols", "simplify", "N", "Matrix", "eye", "zeros", "ones",
                 "diff", "integrate", "sin", "cos", "tan", "atan", "erf",
                 "factorial", "binomial", "Float", "Integer", "nsimplify"):
        env[name] = getattr(sp, name)
    env.update(fixture)
    return env


def eval_ref(expr: str, fixture: dict):
    import sympy as sp
    val = eval(expr, sympy_env(fixture))          # noqa: S307 — 저장소 내 신뢰 소스
    if isinstance(val, (list, tuple)):
        return [float(sp.N(v)) for v in val]
    return float(sp.N(val))


# ─── JS 쪽 값 (node 단독 실행) ─────────────────────────────────────────────────
NODE_TEMPLATE = """%(js)s
const __fx = %(fixture)s;
const __claims = %(claims)s;
const __names = Object.keys(__fx);
const __vals = __names.map(k => __fx[k]);
const __out = [];
for (const c of __claims) {
  let v = null, err = null;
  try {
    const f = Function(...__names, 'VIZMATH', 'return (' + c.js + ');');
    v = f(...__vals, typeof VIZMATH === 'undefined' ? undefined : VIZMATH);
  } catch (e) { err = String(e && e.message ? e.message : e); }
  __out.push({ id: c.id, v: v, err: err });
}
console.log(JSON.stringify(__out));
"""


def eval_js(js_src: str, fixture: dict, claims: list) -> dict:
    prog = NODE_TEMPLATE % {
        "js": js_src,
        "fixture": json.dumps(fixture),
        "claims": json.dumps([{"id": c["id"], "js": c["js"]} for c in claims]),
    }
    with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False) as fh:
        fh.write(prog)
        path = fh.name
    try:
        r = subprocess.run(["node", path], capture_output=True, text=True, timeout=30)
    finally:
        os.unlink(path)
    if r.returncode != 0:
        raise RuntimeError("node 실행 실패: " + (r.stderr.strip().splitlines() or ["?"])[-1])
    return {row["id"]: row for row in json.loads(r.stdout.strip().splitlines()[-1])}


# ─── 부수 규율 검사 (DESIGN v3 §3·§5.2-6) ──────────────────────────────────────
RE_EXT =re.compile(r'(?:src|href)\s*=\s*["\']https?://([^"\']+)', re.I)
RE_IMPORT = re.compile(r'@import\s+url\(\s*["\']?https?://', re.I)
ALLOW_HOST = ("www.w3.org",)


def strip_anchors(s: str) -> str:
    """url(#id)·href="#id"·&#215; 등 hex 색상이 아닌 '#' 용례를 지운 뒤 hex 를 찾는다."""
    s = re.sub(r'url\(\s*["\']?#[^)\'"]*["\']?\s*\)', "url()", s)
    s = re.sub(r'(?:xlink:)?href\s*=\s*["\']#[^"\']*["\']', 'href=""', s)
    s = re.sub(r"&#[xX]?[0-9a-fA-F]+;", " ", s)   # HTML 숫자 엔티티(&#215; 등)는 색상이 아니다
    return s


RE_HEX = re.compile(r"#(?:[0-9a-fA-F]{3,4}|[0-9a-fA-F]{6}|[0-9a-fA-F]{8})\b")


def strip_comments(s: str) -> str:
    """HTML·JS·CSS 주석 제거 — 주석의 한글 저작 메모는 규율 대상이 아니다(렌더되지 않음)."""
    s = re.sub(r"<!--.*?-->", "", s, flags=re.S)
    s = re.sub(r"/\*.*?\*/", "", s, flags=re.S)
    s = re.sub(r'(?<![:"\'])//[^\n]*', "", s)
    return s


def style_checks(html: str, decl: dict) -> list[str]:
    errs: list[str] = []
    body = strip_comments(html)

    for host in RE_EXT.findall(body):
        if not host.startswith(ALLOW_HOST):
            errs.append(f"외부 네트워크 참조: https://{host[:60]}")
    if RE_IMPORT.search(body):
        errs.append("외부 @import url()")

    hexes = sorted(set(RE_HEX.findall(strip_anchors(body))))
    if hexes:
        # :root 토큰 정의 블록은 예외(tokens.css 복사본)
        root = re.search(r":root\s*\{(.*?)\}", body, re.S)
        allowed = set(RE_HEX.findall(root.group(1))) if root else set()
        stray = [h for h in hexes if h not in allowed]
        if stray:
            errs.append("inline hex(토큰 밖): " + ", ".join(stray[:6]))

    # [2026-07-28] "자산 내 한글 금지" 검사 폐지 — 자산 텍스트는 **한국어가 기본**이다
    # (본문과 같은 언어로 읽히는 것이 학습에 유리하다는 사용자 결정). 전문 용어의 영문
    # 표기는 한국어 라벨과 병기하고, 글로벌 버전용 영어 원문은 소스의 `L(ko, en)`으로
    # 보존한다(DESIGN §3-1). 렌더된 자산에는 선택된 언어만 남는다.

    for bad in ("Math.random", "Date.now", "new Date("):
        if bad in body:
            errs.append(f"비결정론 호출: {bad}")

    if "<svg" in body and "viewBox" not in body:
        errs.append("svg viewBox 없음(반응형 규율 §4.4)")
    if "<button" in body and "aria-pressed" not in body:
        errs.append("상태 버튼에 aria-pressed 없음(§3-6)")
    if decl.get("kind") == "diagram" and decl.get("claims"):
        errs.append('kind="diagram" 인데 claims 가 비어있지 않음')
    return errs


def visible_text(html: str) -> str:
    """in_asset 검색 대상 — 선언 블록(viz-math)과 순수 함수 블록은 '화면에 보이는 것'이 아니다."""
    s = RE_MATH_JSON.sub("", html)
    s = RE_MATH_JSON_ALT.sub("", s)
    return RE_MATH_JS.sub("", s)


def in_asset_ok(html: str, claim: dict, ref: float) -> bool:
    html = visible_text(html)
    want = claim.get("in_asset")
    if isinstance(want, str):
        return want in html
    v = claim.get("value", ref)
    cands = {str(v), f"{v:g}"}
    for n in range(0, 7):
        cands.add(f"{v:.{n}f}")
    return any(c in html for c in cands)


# ─── 파일 1건 검사 ────────────────────────────────────────────────────────────
def check_file(path: str) -> list[str]:
    html = open(path, encoding="utf-8").read()
    decl_raw, js_src = extract(html)
    if decl_raw is None:
        return ['viz-math 선언 블록 없음 — DESIGN v3 §5.1 필수 '
                '(<script type="application/json" id="viz-math">)']
    try:
        decl = json.loads(decl_raw)
    except json.JSONDecodeError as e:
        return [f"viz-math JSON 파싱 실패: {e}"]

    errs = style_checks(html, decl)
    fixture = decl.get("fixture", {}) or {}
    claims = decl.get("claims", []) or []
    kind = decl.get("kind")
    if kind not in ("numeric", "diagram"):
        errs.append('kind 는 "numeric" 또는 "diagram" 이어야 함')
    if kind == "numeric" and not claims:
        errs.append('kind="numeric" 인데 claims 가 비어 있음')
    if not claims:
        return errs

    if js_src is None:
        errs.append('claims 가 있는데 <script id="viz-math-js"> 순수 함수 블록이 없음')
        return errs
    if "document." in js_src or "window." in js_src:
        errs.append("viz-math-js 가 DOM 을 참조함(순수 함수만 허용)")

    try:
        js_vals = eval_js(js_src, fixture, claims)
    except Exception as e:                                  # noqa: BLE001
        errs.append(f"JS 평가 실패: {e}")
        return errs

    for c in claims:
        cid = c.get("id", "?")
        tol = float(c.get("tol", 1e-9))
        row = js_vals.get(cid, {})
        if row.get("err"):
            errs.append(f"[{cid}] JS 예외: {row['err']}")
            continue
        jsv = row.get("v")
        try:
            ref = eval_ref(c["ref"], fixture)
        except Exception as e:                              # noqa: BLE001
            errs.append(f"[{cid}] sympy ref 평가 실패: {e}")
            continue

        pairs = zip(jsv, ref) if isinstance(ref, list) else [(jsv, ref)]
        for i, (a, b) in enumerate(pairs):
            if a is None:
                errs.append(f"[{cid}] JS 값이 유한한 수가 아님(Infinity/NaN/undefined) — "
                            f"sympy 기준값은 {b}")
                break
            if abs(float(a) - float(b)) > tol:
                where = f"[{i}]" if isinstance(ref, list) else ""
                errs.append(f"[{cid}]{where} JS {a} ≠ sympy {b} (tol {tol})")
        if "value" in c:
            v, b = c["value"], (ref[0] if isinstance(ref, list) else ref)
            if isinstance(v, (int, float)) and abs(float(v) - float(b)) > tol:
                errs.append(f"[{cid}] 선언 value {v} ≠ sympy {b} (tol {tol})")
        if c.get("in_asset") and not in_asset_ok(html, c, ref if not isinstance(ref, list) else ref[0]):
            errs.append(f"[{cid}] in_asset: 값이 자산 텍스트에 나타나지 않음")
    return errs


def gather(targets: list[str], legacy_ok: bool) -> list[str]:
    out: list[str] = []
    for t in targets:
        if os.path.isfile(t) and t.endswith(".html"):
            out.append(t)
        elif os.path.isdir(t):
            for root, _dirs, files in os.walk(t):
                if legacy_ok and os.sep + "frames" + os.sep in root + os.sep:
                    continue
                for f in files:
                    if f.endswith(".html"):
                        out.append(os.path.join(root, f))
    return sorted(set(out))


def main() -> int:
    ap = argparse.ArgumentParser(description="학습 시각자료 수학 정확도 검증 (DESIGN v3 §5)")
    ap.add_argument("targets", nargs="+")
    ap.add_argument("--legacy-ok", action="store_true", help="frames/ 하위는 건너뜀")
    ap.add_argument("-q", "--quiet", action="store_true", help="통과 파일은 출력 생략")
    a = ap.parse_args()

    files = gather(a.targets, a.legacy_ok)
    if not files:
        print("검사할 .html 자산이 없습니다.", file=sys.stderr)
        return 1

    bad = 0
    for f in files:
        errs = check_file(f)
        if errs:
            bad += 1
            print(f"✗ {f}")
            for e in errs:
                print(f"    - {e}")
        elif not a.quiet:
            print(f"✓ {f}")
    print(f"\n{len(files) - bad}/{len(files)} 통과" + (f" · {bad}건 실패" if bad else ""))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
