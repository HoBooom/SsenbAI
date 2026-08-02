#!/usr/bin/env python3
"""Browser QA for chapter-15 v3.1 visuals (requires Playwright Chromium)."""

from __future__ import annotations

import asyncio
import json
import re
import sys
from pathlib import Path

from playwright.async_api import async_playwright


ROOT = Path(__file__).resolve().parent.parent
INDEX = json.loads((ROOT / "index.json").read_text(encoding="utf-8"))
MANIFEST = json.loads((ROOT / "src/v3_manifest.json").read_text(encoding="utf-8"))
WIDTHS = (360, 396, 840)
ALLOWED_TECH = re.compile(
    r"(?:shap[.]Explainer|PDP|ALE|SHAP|ICE|TPR|FPR|TP|TN|FP|FN|AUC|ROC|DP|NumPy|sklearn|"
    r"Adult|WDBC|CC|BY|logit|bin|fixture|notebook|phi|f[0-9]+|x[0-9]+|px|"
    r"Wilson|sigma|radius|perimeter|corr|sd|pp)",
    re.I,
)


async def main() -> None:
    assets: dict[str, dict] = {}
    natural_english: set[str] = set()
    page_errors: list[str] = []
    label_errors: list[list] = []
    horizontal_overflow: list[list] = []
    page_overflow: list[list] = []
    accessibility_errors: list[list] = []
    clipping_errors: list[list] = []
    current = [""]
    async with async_playwright() as playwright:
        browser = await playwright.chromium.launch(headless=True)
        page = await browser.new_page()
        page.on("pageerror", lambda exc: page_errors.append(f"{current[0]}: {exc}"))
        for item in INDEX["items"]:
            viz_id = item["id"]
            current[0] = viz_id
            row = {"max_body": 0, "min_text": 999.0,
                   "states": len(MANIFEST[viz_id]["states"])}
            for width in WIDTHS:
                await page.set_viewport_size({"width": width, "height": 1200})
                await page.goto((ROOT / item["asset"]).as_uri())
                await page.wait_for_selector(".steps button")
                buttons = page.locator(".steps button")
                labels = [
                    (await buttons.nth(index).inner_text()).strip()
                    for index in range(await buttons.count())
                ]
                expected = [state["ko"] for state in MANIFEST[viz_id]["states"]]
                if labels != expected:
                    label_errors.append([viz_id, width, labels, expected])
                for state_index in range(await buttons.count()):
                    await buttons.nth(state_index).click()
                    metrics = await page.evaluate(
                        """() => {
                          const stage = document.querySelector('.stage');
                          const svg = stage && stage.querySelector('svg');
                          const heights = Array.from(document.querySelectorAll('svg text'))
                            .map((element) => element.getBoundingClientRect())
                            .filter((rect) => rect.width > 0 && rect.height > 0)
                            .map((rect) => rect.height);
                          return {
                            height: Math.ceil(document.body.getBoundingClientRect().height),
                            minText: heights.length ? Math.min(...heights) : 999,
                            stageOverflowPx: !stage || !svg && !stage.querySelector('table')
                              ? 9999 : Math.max(0, stage.scrollWidth - stage.clientWidth),
                            pageOverflowPx: Math.max(0,
                              document.documentElement.scrollWidth -
                              document.documentElement.clientWidth),
                            pageContained: document.documentElement.scrollWidth <= innerWidth + 1,
                          };
                        }"""
                    )
                    row["max_body"] = max(row["max_body"], metrics["height"])
                    row["min_text"] = min(row["min_text"], metrics["minText"])
                    if metrics["stageOverflowPx"] > 1:
                        horizontal_overflow.append([
                            viz_id, width, state_index,
                            metrics["stageOverflowPx"],
                        ])
                    if not metrics["pageContained"]:
                        page_overflow.append([viz_id, width, state_index])
                    accessibility = await page.evaluate(
                        """(index) => {
                          const button = document.querySelectorAll('.steps button')[index];
                          const target = document.querySelector('.stage svg') ||
                            document.querySelector('.stage');
                          const id = button && button.getAttribute('aria-describedby');
                          const description = id && document.getElementById(id);
                          return {
                            linked: Boolean(id && description && target &&
                              target.getAttribute('aria-describedby') === id),
                            named: Boolean(target && target.getAttribute('aria-label') &&
                              target.getAttribute('aria-label').includes(button.textContent.trim())),
                            structured: Boolean(description &&
                              description.textContent.includes('원인:') &&
                              description.textContent.includes('화면 변화:') &&
                              description.textContent.includes('판단:')),
                            text: description ? description.textContent.trim() : '',
                          };
                        }""",
                        state_index,
                    )
                    if not all(accessibility[key] for key in ("linked", "named", "structured")):
                        accessibility_errors.append([viz_id, width, state_index, accessibility])
                    visible_text = await page.evaluate(
                        """() => {
                          const lines = [], walker = document.createTreeWalker(
                            document.body, NodeFilter.SHOW_TEXT);
                          let node;
                          while ((node = walker.nextNode())) {
                            const parent = node.parentElement;
                            if (!parent || parent.closest('script,style,noscript,template')) continue;
                            const style = getComputedStyle(parent);
                            if (style.display === 'none' || style.visibility === 'hidden' ||
                                parent.getClientRects().length === 0) continue;
                            const text = node.nodeValue.trim();
                            if (text) lines.push(text);
                          }
                          return lines.join('\\n');
                        }"""
                    )
                    for line in visible_text.splitlines():
                        line = " ".join(line.split())
                        if re.search(r"[A-Za-z]{2,}", ALLOWED_TECH.sub("", line)):
                            natural_english.add(line)
            assets[viz_id] = row
            declared = item["sandbox"]["max_height_px"]
            if row["max_body"] > declared:
                clipping_errors.append([viz_id, row["max_body"], declared])
        await browser.close()
    report = {
        "assets": assets,
        "min_text_global": min(row["min_text"] for row in assets.values()),
        "natural_english": sorted(natural_english),
        "label_errors": label_errors,
        "horizontal_overflow": horizontal_overflow,
        "page_overflow": page_overflow,
        "pageerrors": page_errors,
        "accessibility_errors": accessibility_errors,
        "clipping_errors": clipping_errors,
    }
    print(json.dumps(report, ensure_ascii=False, indent=2))
    if any((natural_english, label_errors, horizontal_overflow, page_overflow,
            page_errors, accessibility_errors, clipping_errors)):
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())
