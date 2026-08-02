#!/usr/bin/env python3
"""Browser QA for all chapter-11 v3.1 visualization states and iframe widths."""

from __future__ import annotations

import asyncio
import json
import re
from pathlib import Path

from playwright.async_api import async_playwright


ROOT = Path(__file__).resolve().parent.parent
INDEX = json.loads((ROOT / "index.json").read_text(encoding="utf-8"))
# These are iframe content widths, not device viewport presets. 228px is the
# narrowest width observed in the two-column lesson shell; 396/510px cover the
# intermediate column widths where flex/grid minimums commonly leak.
WIDTHS = (228, 240, 255, 260, 396, 510, 840)
ALLOWED_TECH = re.compile(
    r"(?<![A-Za-z])(?:(?:[A-Za-z][A-Za-z0-9_]*[.:/@][A-Za-z0-9_.:@/-]+)|"
    r"(?:[A-Za-z][A-Za-z0-9_]*_[A-Za-z0-9_]+)|"
    r"XGBoost|LightGBM|CatBoost|GBDT|GOSS|UCI|Iranian|Churn|AI|API|AUC|"
    r"CSV|CTR|FPR|FN|FP|TPR|TN|TP|HTML|IO|JSON|LL|LR|MSE|NA|NaN|PSI|"
    r"RMSE|ROC|RR|SHA|SQL|UBJ|URL|app|approval|artifact|accuracy|age|batch|best|bin|"
    r"bundle|calibrator|calibration|canary|cat_features|category|champion|"
    r"boosting|budget|checksum|cohort|complains|compute|contract|data|deploy|drift|eta|eval|exact|"
    r"feature|fixture|F\d+|f\d+|framework|gain|gamma|gradient|hist|"
    r"hessian|histogram|horizon|isotonic|label|lambda|latency|level-wise|leaf-wise|leaf|logit|loss|missing|"
    r"manifest|min_child_weight|min_data(?:_in_leaf)?|min_delta|model|"
    r"monitoring|month|objective|ordered|overfit|Pareto|patience|precision|"
    r"prefix|prob|promote|proxy|recall|realtime|report|residual|risk|"
    r"rollback|round|schema|seed|serving|shadow|sigmoid|slice|snapshot|"
    r"split|stale|Status|support|tariff_plan|test|threshold|train|tree|"
    r"underfit|validation|validator|version|vocab|xgb|payg|root|int|grad|rec|val|vip|obs|cal|"
    r"GEAR|SWITCH|LOCK|FAIL|DRIFT|BAGGING|PR-AUC|LLL|LLR|RRL|RRR|RL|tr[0-9]+|ID|"
    r"Fm|hm|GL|HL|GR|HR|"
    r"(?:bytes?|cols?|days?|ms|rows?|seconds?|trees?)|"
    r"(?:[fghprvxy][0-9]*))(?![A-Za-z])",
    re.I,
)


async def main() -> None:
    assets: dict[str, dict] = {}
    natural_english: set[str] = set()
    page_errors: list[str] = []
    pressed_errors: list[list] = []
    overflow_errors: list[list] = []
    mobile_layout_errors: list[list] = []
    receipt_errors: list[list] = []
    numeric_evidence_errors: list[list] = []
    missing_direction_errors: list[list] = []
    page_overflow: list[list] = []
    accessibility_errors: list[list] = []
    clipping_errors: list[list] = []
    width_stats = {
        width: {
            "renders": 0,
            "max_stage_overflow": 0,
            "max_stage_overflow_y": 0,
            "max_document_overflow": 0,
            "max_document_overflow_y": 0,
            "max_body": 0,
            "min_svg_text": 999.0,
            "min_core_text": 999.0,
        }
        for width in WIDTHS
    }
    current = [""]
    async with async_playwright() as playwright:
        browser = await playwright.chromium.launch(headless=True)
        page = await browser.new_page()
        page.on("pageerror", lambda exc: page_errors.append(f"{current[0]}: {exc}"))
        for item in INDEX["items"]:
            viz_id = item["id"]
            current[0] = viz_id
            row = {"max_body": 0, "min_text": 999.0, "states": 0}
            for width in WIDTHS:
                await page.set_viewport_size({"width": width, "height": 1200})
                await page.goto((ROOT / item["asset"]).as_uri())
                await page.wait_for_selector(".steps button")
                buttons = page.locator(".steps button")
                count = await buttons.count()
                row["states"] = count
                for state_index in range(count):
                    await buttons.nth(state_index).click()
                    result = await page.evaluate(
                        r"""(index) => {
                          const buttons = [...document.querySelectorAll('.steps button')];
                          const stage = document.querySelector('.stage');
                          const frame = document.querySelector('.frame.on');
                          const svg = frame && frame.querySelector('svg');
                          const button = buttons[index];
                          const id = button && button.getAttribute('aria-describedby');
                          const description = id && document.getElementById(id);
                          const mobile = description && description.querySelector('.mobile-flow');
                          const heights = [...document.querySelectorAll('.frame.on svg text')]
                            .map(element => element.getBoundingClientRect())
                            .filter(rect => rect.width > 0 && rect.height > 0)
                            .map(rect => rect.height);
                          const visible = [...document.body.querySelectorAll('*')]
                            .filter(element => element.getClientRects().length > 0 &&
                              !element.closest('svg,math'));
                          const offenderX = visible
                            .map(element => ({
                              tag: element.tagName.toLowerCase(),
                              cls: element.className && typeof element.className === 'string'
                                ? element.className : '',
                              overflow: Math.ceil(element.scrollWidth - element.clientWidth),
                            }))
                            .filter(item => item.overflow > 1)
                            .sort((a, b) => b.overflow - a.overflow)[0] || null;
                          const offenderY = visible
                            .map(element => ({
                              tag: element.tagName.toLowerCase(),
                              cls: element.className && typeof element.className === 'string'
                                ? element.className : '',
                              overflow: Math.ceil(element.scrollHeight - element.clientHeight),
                            }))
                            .filter(item => item.overflow > 1)
                            .sort((a, b) => b.overflow - a.overflow)[0] || null;
                          const coreSelector = innerWidth <= 510
                            ? '.mobile-state,.mobile-key,.mobile-step p,.mobile-receipt h2,' +
                              '.receipt-label,.receipt-expression,.receipt-row strong,.receipt-formula,' +
                              '.receipt-weights,.mobile-evidence-board h3,.evidence-row-key,.evidence-item'
                            : '.desktop-story';
                          const coreSizes = [...description.querySelectorAll(coreSelector)]
                            .filter(element => element.getClientRects().length > 0)
                            .map(element => parseFloat(getComputedStyle(element).fontSize));
                          const sourceNumberTokens = value =>
                            (value.match(/[+−-]?\d+(?:\.\d+)?(?:%|ms|k)?/g) || []);
                          const canonicalNumber = token => {
                            const match = token.match(/^([+−-]?)(\d+(?:\.\d+)?)(%|ms|k)?$/);
                            if (!match) return token;
                            const sign = match[1] === '+' ? '+' :
                              (match[1] === '−' || match[1] === '-' ? '−' : '');
                            const value = Number(match[2]);
                            return `${sign}${Number.isFinite(value) ? String(value) : match[2]}${match[3] || ''}`;
                          };
                          const sourceGroupText = group => {
                            const node = group.querySelector('text');
                            if (!node) return '';
                            const spans = [...node.querySelectorAll('tspan')];
                            if (!spans.length) return node.textContent.replace(/\s+/g, ' ').trim();
                            return spans
                              .map((span, index) => ({
                                index,
                                x: parseFloat(span.getAttribute('x') || '0'),
                                text: span.textContent,
                              }))
                              .sort((a, b) => a.x - b.x || a.index - b.index)
                              .map(item => item.text).join('').replace(/,\s*/g, ', ').trim();
                          };
                          const title = document.querySelector('h1').textContent.trim();
                          const sourceCriticalItems = [...frame.querySelectorAll('g[id]')]
                            .filter(group => /-text_\d+$/.test(group.id) &&
                              !group.closest('[id*="-xtick_"],[id*="-ytick_"]'))
                            .map(group => ({
                              text: sourceGroupText(group),
                              markup: group.outerHTML,
                            }))
                            .filter(item => item.text && item.text !== title &&
                              !item.text.startsWith('상태를 바꾸며') &&
                              sourceNumberTokens(item.text).length &&
                              (/\d+\.\d{2,}/.test(item.text) ||
                               /gain|이득|MSE|Σ|G|H|support|지지도|recall|FPR|PSI|accuracy|정확도|latency|지연|prob|확률|CTR|best|최고|stop|정지|stale|loss|손실|score|점수|round|단계|bin|leaf|tree|행|n=/i.test(item.text) ||
                               /var\(--viz-(?:accent|primary|orange)\)/.test(item.markup)));
                          const sourceCritical = sourceCriticalItems
                            .flatMap(item => sourceNumberTokens(item.text).map(canonicalNumber));
                          const evidenceText = mobile
                            ? (mobile.querySelector('.mobile-evidence-board')?.innerText || '') : '';
                          const evidenceItemTexts = mobile
                            ? [...mobile.querySelectorAll('.mobile-evidence-board .evidence-item')]
                                .map(item => item.textContent.replace(/\s+/g, ' ').trim())
                            : [];
                          const evidenceTokens = evidenceItemTexts
                            .flatMap(item => sourceNumberTokens(item).map(canonicalNumber));
                          return {
                            height: Math.ceil(document.body.getBoundingClientRect().height),
                            minSvgText: heights.length ? Math.min(...heights) : 999,
                            minCoreText: coreSizes.length ? Math.min(...coreSizes) : 0,
                            stageOverflow: Math.ceil(stage.scrollWidth - stage.clientWidth),
                            stageOverflowY: Math.ceil(stage.scrollHeight - stage.clientHeight),
                            documentOverflow: Math.ceil(
                              document.documentElement.scrollWidth - innerWidth),
                            documentOverflowY: Math.max(0, Math.ceil(
                              document.documentElement.scrollHeight - innerHeight)),
                            offenderX,
                            offenderY,
                            stageVisible: stage.getClientRects().length > 0,
                            mobileVisible: Boolean(mobile && mobile.getClientRects().length > 0),
                            mobileSteps: mobile ? mobile.querySelectorAll('.mobile-step').length : 0,
                            receiptText: mobile ? (mobile.querySelector('.mobile-receipt')?.innerText || '') : '',
                            evidenceText,
                            sourceCriticalTexts: sourceCriticalItems.map(item => item.text),
                            evidenceItemTexts,
                            sourceCriticalTokens: [...new Set(sourceCritical)],
                            evidenceTokens: [...new Set(evidenceTokens)],
                            pageContained: document.documentElement.scrollWidth <= innerWidth + 1,
                            pressed: buttons.map(value => value.getAttribute('aria-pressed')),
                            linked: Boolean(id && description && svg &&
                              svg.getAttribute('aria-describedby') === id),
                            named: Boolean(svg && svg.getAttribute('aria-label')),
                            structured: Boolean(description &&
                              description.textContent.includes('원인:') &&
                              description.textContent.includes('화면:') &&
                              description.textContent.includes('판단:')),
                          };
                        }""",
                        state_index,
                    )
                    row["max_body"] = max(row["max_body"], result["height"])
                    row["min_text"] = min(row["min_text"], result["minCoreText"])
                    stats = width_stats[width]
                    stats["renders"] += 1
                    stats["max_stage_overflow"] = max(
                        stats["max_stage_overflow"], result["stageOverflow"])
                    stats["max_stage_overflow_y"] = max(
                        stats["max_stage_overflow_y"], result["stageOverflowY"])
                    stats["max_document_overflow"] = max(
                        stats["max_document_overflow"], result["documentOverflow"])
                    stats["max_document_overflow_y"] = max(
                        stats["max_document_overflow_y"], result["documentOverflowY"])
                    stats["max_body"] = max(stats["max_body"], result["height"])
                    stats["min_svg_text"] = min(stats["min_svg_text"], result["minSvgText"])
                    stats["min_core_text"] = min(stats["min_core_text"], result["minCoreText"])
                    expected_pressed = ["true" if i == state_index else "false" for i in range(count)]
                    if result["pressed"] != expected_pressed:
                        pressed_errors.append([viz_id, width, state_index, result["pressed"]])
                    if (result["stageOverflow"] > 1 or result["stageOverflowY"] > 1 or
                            result["documentOverflow"] > 1 or result["documentOverflowY"] > 1 or
                            result["offenderX"] is not None or result["offenderY"] is not None):
                        overflow_errors.append([
                            viz_id, width, state_index,
                            [result["stageOverflow"], result["stageOverflowY"]],
                            [result["documentOverflow"], result["documentOverflowY"]],
                            result["offenderX"], result["offenderY"],
                        ])
                    narrow = width <= 510
                    if (result["minCoreText"] < 12 or result["mobileSteps"] != 3 or
                            result["stageVisible"] == narrow or result["mobileVisible"] != narrow):
                        mobile_layout_errors.append([viz_id, width, state_index, result])
                    if narrow and viz_id == "ml-09-02-gh-receipt":
                        state_id = await buttons.nth(state_index).get_attribute("data-s")
                        required = {
                            "left": ["36 ÷ 6", "+6.0000"],
                            "right": ["36 ÷ 6", "+6.0000", "4 ÷ 5", "+0.8000"],
                            "parent": ["36 ÷ 6", "+6.0000", "4 ÷ 5", "+0.8000", "16 ÷ 9", "−1.7778", "5.0222"],
                            "final": ["36 ÷ 6", "+6.0000", "4 ÷ 5", "+0.8000", "16 ÷ 9", "−1.7778", "5.0222", "2.5111", "2.0111"],
                        }[state_id]
                        if any(value not in result["receiptText"] for value in required):
                            receipt_errors.append([viz_id, width, state_id, required, result["receiptText"]])
                    if narrow and viz_id != "ml-09-02-gh-receipt":
                        missing_tokens = [
                            value for value in result["sourceCriticalTokens"]
                            if value not in result["evidenceTokens"]
                        ]
                        if missing_tokens:
                            numeric_evidence_errors.append([
                                viz_id, width, state_index, missing_tokens,
                                result["sourceCriticalTokens"], result["evidenceTokens"],
                            ])
                    if narrow and viz_id == "ml-09-02-missing-direction":
                        state_id = await buttons.nth(state_index).get_attribute("data-s")
                        required = {
                            "missing-left": [
                                "관측-왼쪽 (3) · ΣG=−6, ΣH=4",
                                "관측-오른쪽 (3) · ΣG=3, ΣH=4",
                                "결측(missing) (2) · ΣG=−4, ΣH=2",
                                "ΣG=−10, ΣH=6", "ΣG=3, ΣH=4",
                                "이득(gain) = 5.8156", "이득(gain) = 1.4442",
                            ],
                            "missing-right": [
                                "관측-왼쪽 (3) · ΣG=−6, ΣH=4",
                                "관측-오른쪽 (3) · ΣG=3, ΣH=4",
                                "결측(missing) (2) · ΣG=−4, ΣH=2",
                                "ΣG=−6, ΣH=4", "ΣG=−1, ΣH=6",
                                "이득(gain) = 5.8156", "이득(gain) = 1.4442",
                            ],
                        }[state_id]
                        if any(value not in result["evidenceText"] for value in required):
                            missing_direction_errors.append([
                                viz_id, width, state_id, required, result["evidenceText"],
                            ])
                    if not result["pageContained"]:
                        page_overflow.append([viz_id, width, state_index])
                    if not all(result[key] for key in ("linked", "named", "structured")):
                        accessibility_errors.append([viz_id, width, state_index, result])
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
            row["declared_max_height"] = declared
            row["height_headroom"] = declared - row["max_body"]
            if row["max_body"] > declared:
                clipping_errors.append([viz_id, row["max_body"], declared])
        await browser.close()
    print(json.dumps({
        "assets": assets,
        "widths": width_stats,
        "render_count": sum(row["states"] for row in assets.values()) * len(WIDTHS),
        "min_core_text_global": min(row["min_text"] for row in assets.values()),
        "natural_english": sorted(natural_english),
        "pressed_errors": pressed_errors,
        "overflow_errors": overflow_errors,
        "mobile_layout_errors": mobile_layout_errors,
        "receipt_errors": receipt_errors,
        "numeric_evidence_errors": numeric_evidence_errors,
        "missing_direction_errors": missing_direction_errors,
        "page_overflow": page_overflow,
        "pageerrors": page_errors,
        "accessibility_errors": accessibility_errors,
        "clipping_errors": clipping_errors,
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    asyncio.run(main())
