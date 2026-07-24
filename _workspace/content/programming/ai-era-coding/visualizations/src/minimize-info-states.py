#!/usr/bin/env python3
"""1.5 정보 최소화 단계 — 원본 로그 / 자리표시자 / 스키마와 합성 행.

md 메모(1.5): 왼쪽 원본 로그에서 API 키·이메일·전화번호·내부 호스트를 표시하고,
가운데에서 각 값을 자리표시자로 바꾸고, 오른쪽에서 실제 행 자체를 없애
`열 이름·타입·범위·결측률·합성 행`만 남긴다. 아래에는
`원본 공유 금지 → 최소화 → 합성 → 전송 전 재검사` 흐름을 둔다.
"""
from pathlib import Path

from textframe import (CANVAS, FAINT, INK, MONO, MUTED, ORANGE, ORANGE_FILL,
                       PRIMARY, PRIMARY_FILL, canvas, note, save, title)
from matplotlib.patches import FancyArrowPatch, Rectangle

OUT = Path(__file__).resolve().parent.parent / "frames" / "minimize-info-states"

STAGES = ["NO RAW SHARE", "MINIMIZE", "SYNTHESIZE", "RECHECK"]

# (텍스트, 위험 표시 여부)
PANELS = {
    "raw": [
        ("2026-07-20 10:15:02  service=billing-api", False),
        ("user=minji.kim@example.com", True),
        ("phone=010-1234-5678", True),
        ("host=billing-api.internal", True),
        ("path=/v1/refunds/O103", True),
        ("credential=<API_KEY>", True),
        ("error=timeout", False),
    ],
    "placeholder": [
        ("2026-07-20 10:15:02  service=billing-api", False),
        ("user=<EMAIL>", False),
        ("phone=<PHONE>", False),
        ("host=<INTERNAL_HOST>", False),
        ("path=/v1/refunds/<ORDER_ID>", False),
        ("credential=<API_KEY>", False),
        ("error=timeout", False),
    ],
    "schema": [
        ("order_id      : string, unique", False),
        ("ordered_at    : date, YYYY-MM-DD", False),
        ("amount        : nullable int, 0..5,000,000", False),
        ("status        : paid|refunded|cancelled", False),
        ("size          : about 48,000 rows x 6 cols", False),
        ("quality       : amount missing 3%, id dup 0", False),
        ("made-up row   : O001, 2026-06-01, 12000, paid", False),
    ],
}

HEADS = {
    "raw": ("RAW LOG", "every value is a real person or a real key"),
    "placeholder": ("PLACEHOLDERS", "shape kept, values gone"),
    "schema": ("SCHEMA + SYNTHETIC ROW", "no real row leaves your machine"),
}


def draw(state):
    fig, ax = canvas()

    titles = {
        "raw": "A log is data too -- it carries people and keys",
        "placeholder": "Masking keeps the structure, drops the values",
        "schema": "Better default:  describe the table, invent the rows",
    }
    title(ax, titles[state], y=94.0)

    head, sub = HEADS[state]
    head_color = ORANGE if state == "raw" else PRIMARY
    note(ax, 8.0, 84.0, head, color=head_color, size=14.0)
    note(ax, 92.0, 84.0, sub, color=MUTED, size=12.5, ha="right", weight="normal")

    # 본문 패널
    ax.add_patch(Rectangle((6.0, 32.0), 88.0, 46.0, facecolor=CANVAS,
                           edgecolor=FAINT, linewidth=2.0, zorder=1,
                           joinstyle="miter"))

    rows = PANELS[state]
    for i, (text, risky) in enumerate(rows):
        y = 72.5 - i * 6.0
        if risky:
            ax.add_patch(Rectangle((9.0, y - 2.5), 68.0, 5.0, facecolor=ORANGE_FILL,
                                   edgecolor=ORANGE, linewidth=2.0, zorder=2,
                                   joinstyle="miter"))
            ax.text(7.4, y, "!", ha="center", va="center", fontsize=14.0,
                    color=ORANGE, fontfamily="DejaVu Sans", fontweight="bold",
                    zorder=4)
        ax.text(10.5, y, text, ha="left", va="center", fontsize=12.5,
                color=ORANGE if risky else INK, fontfamily=MONO,
                fontweight="bold" if risky else "normal", zorder=3)

    # 아래 단계 흐름
    stage_on = {"raw": 0, "placeholder": 1, "schema": 2}[state]
    w, gap, h, y = 20.0, 4.0, 8.0, 14.0
    xs = [6.0 + i * (w + gap) for i in range(len(STAGES))]
    for i, (x, label) in enumerate(zip(xs, STAGES)):
        on = i <= stage_on
        edge = PRIMARY if on else FAINT
        face = PRIMARY_FILL if i == stage_on else CANVAS
        tcol = PRIMARY if on else FAINT
        ax.add_patch(Rectangle((x, y), w, h, facecolor=face, edgecolor=edge,
                               linewidth=2.6 if i == stage_on else 2.0, zorder=3,
                               joinstyle="miter"))
        ax.text(x + w / 2, y + h / 2, label, ha="center", va="center", fontsize=11.5,
                color=tcol, fontfamily="DejaVu Sans", fontweight="bold", zorder=4)
        if i < len(STAGES) - 1:
            ax.add_patch(FancyArrowPatch((x + w, y + h / 2), (x + w + gap, y + h / 2),
                                         arrowstyle="-|>", mutation_scale=13,
                                         linewidth=2.2,
                                         color=PRIMARY if i < stage_on else FAINT,
                                         zorder=3))

    note(ax, 50.0, 6.0, "sent once = treat it as leaked; rotate the key",
         color=MUTED, size=13.0, ha="center", weight="normal")

    save(fig, OUT, state)


for s in ("raw", "placeholder", "schema"):
    draw(s)
