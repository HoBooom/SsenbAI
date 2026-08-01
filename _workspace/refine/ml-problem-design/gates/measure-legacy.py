# -*- coding: utf-8 -*-
"""자산 문서 높이 실측 — 폭 250~840px × 전 상태 (BRIEF §5-1)."""
import json, pathlib
from playwright.sync_api import sync_playwright

VIZ = pathlib.Path("/Users/hobongs/Desktop/SsenbAI/_workspace/content/ml/problem-design/visualizations")
ASSETS = ["program-rules-vs-learned-rules", "supervised-vs-unsupervised"]
WIDTHS = [250, 280, 295, 320, 360, 400, 440, 470, 520, 560, 600, 660, 700, 740, 772, 800, 840]

def doc_h(page):
    # body 는 margin:0 · padding 포함 → rect 높이가 곧 문서 높이.
    # 뷰포트를 낮게 두어 html 의 기본 100% 높이가 결과를 오염시키지 않게 한다.
    return page.evaluate("""() => document.body.getBoundingClientRect().height""")

with sync_playwright() as pw:
    br = pw.chromium.launch()
    rows = {}
    for aid in ASSETS:
        page = br.new_page(viewport={"width": 900, "height": 200})
        errs = []
        page.on("console", lambda m: errs.append((m.type, m.text)) if m.type in ("error", "warning") else None)
        page.on("pageerror", lambda e: errs.append(("pageerror", str(e))))
        page.goto((VIZ / f"{aid}.html").as_uri())
        page.wait_for_timeout(350)
        btns = page.query_selector_all("button[data-s]")
        states = [b.get_attribute("data-s") for b in btns] or [None]
        per = {}
        for w in WIDTHS:
            page.set_viewport_size({"width": w, "height": 200})
            hs = []
            for st in states:
                if st:
                    page.click(f'button[data-s="{st}"]')
                page.wait_for_timeout(120)
                hs.append(round(doc_h(page), 1))
            per[w] = hs
        rows[aid] = {"states": states, "per": per,
                     "max": max(max(v) for v in per.values()), "console": errs}
        page.close()
    br.close()

for aid, r in rows.items():
    print(f"\n### {aid}   states={r['states']}")
    print("| 폭 | " + " | ".join(str(s or "static") for s in r["states"]) + " | 행 최대 |")
    print("|---|" + "---|" * (len(r["states"]) + 1))
    for w, hs in r["per"].items():
        print(f"| {w} | " + " | ".join(f"{h:.1f}" for h in hs) + f" | **{max(hs):.1f}** |")
    print(f"MAX = {r['max']:.1f}   console(error/warning) = {len(r['console'])} {r['console'][:3]}")
