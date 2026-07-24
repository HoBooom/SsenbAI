#!/usr/bin/env python3
"""rule-vs-model-policy-change — 정책이 바뀔 때 규칙 vs 예측 모델 (frames, 3 states).

학습 포인트: 정책을 규칙(RULE)으로 코딩하면 정책이 바뀌는 순간 즉시 갱신되지만,
v1 정책을 모방 학습한 모델(MODEL)은 재라벨/재학습 전까지 경계 근처 주문을 틀린다.

레이아웃: 12개 합성 주문(KRW)을 표로 나열. 두 판정 열 "Rule"·"Model (trained on v1)".
각 주문마다 판정이 현재 정책 기준으로 맞으면 파란 체크(선분 2개), 틀리면 주황 X(선분 2개)를
직접 그린다(유니코드 사용 안 함). 오른쪽에 금액 축과 수평 임곗값 마커.
프레임 안 한글 없음 — 영문/숫자만. 3상태 모두 정확히 1280x720.

상태:
  policy-v1: threshold 50,000 — Rule 12건 정답, Model(v1) 12건 정답(일치).
  policy-v2: threshold 30,000 — Rule 즉시 정답, Model(v1) [30k,50k) = 31000,42000,49000 3건 오답.
  policy-v3: threshold 70,000 — Rule 즉시 정답, Model(v1) [50k,70k) = 50000,55000,62000,68000 4건 오답.

실행: .venv/bin/python src/rule-vs-model-policy-change.py
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from matplotlib.lines import Line2D

plt.rcParams["font.family"] = "DejaVu Sans"
plt.rcParams["axes.unicode_minus"] = False

CANVAS = "#ffffff"
INK = "#1a1a1a"
PRIMARY = "#0066cc"; PRIMARY_FILL = "#dbe9fb"
ORANGE = "#e8730c"; ORANGE_FILL = "#fce4cf"
MUTED = "#6b7280"; FAINT = "#d3d8e0"

OUT = Path(__file__).resolve().parent.parent / "frames" / "rule-vs-model-policy-change"

ORDERS = [12000, 28000, 31000, 42000, 49000, 50000, 55000, 62000, 68000, 71000, 88000, 120000]
MODEL_THRESHOLD = 50000  # 모델은 v1 정책(5만)을 학습해 고정

STATES = {
    "policy-v1": 50000,
    "policy-v2": 30000,
    "policy-v3": 70000,
}


def draw_check(ax, cx, cy, color=PRIMARY):
    """파란 체크마크 — 선분 2개."""
    ax.add_line(Line2D([cx - 0.13, cx - 0.03], [cy - 0.02, cy - 0.13],
                       color=color, lw=3.4, solid_capstyle="round", zorder=4))
    ax.add_line(Line2D([cx - 0.03, cx + 0.17], [cy - 0.13, cy + 0.15],
                       color=color, lw=3.4, solid_capstyle="round", zorder=4))


def draw_cross(ax, cx, cy, color=ORANGE):
    """주황 X — 선분 2개."""
    ax.add_line(Line2D([cx - 0.13, cx + 0.13], [cy - 0.13, cy + 0.13],
                       color=color, lw=3.4, solid_capstyle="round", zorder=4))
    ax.add_line(Line2D([cx - 0.13, cx + 0.13], [cy + 0.13, cy - 0.13],
                       color=color, lw=3.4, solid_capstyle="round", zorder=4))


def render(state):
    threshold = STATES[state]

    fig, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    fig.patch.set_facecolor(CANVAS)
    ax.set_facecolor(CANVAS)
    ax.set_position([0, 0, 1, 1])
    ax.set_xlim(0, 12.8)
    ax.set_ylim(0, 7.2)
    ax.set_aspect("equal")
    ax.axis("off")

    # ---- Title ----
    ax.text(0.5, 6.82, state.replace("policy-v", "Policy v"),
            ha="left", va="center", fontsize=25, color=INK, fontweight="bold")
    ax.text(2.55, 6.85, f"free-shipping threshold = KRW {threshold:,}",
            ha="left", va="center", fontsize=17, color=PRIMARY, fontweight="bold")
    ax.text(0.5, 6.42, "Rule = current policy   |   Model = trained on v1 (KRW 50,000)",
            ha="left", va="center", fontsize=12.5, color=MUTED)

    # ---- Table geometry ----
    x_idx, x_amt, x_rule, x_model = 0.95, 2.55, 4.55, 6.35
    col_edges = [0.45, 1.45, 3.65, 5.45, 7.25]  # separators
    header_y = 5.98
    row_h = 0.415
    top = header_y - 0.52
    n = len(ORDERS)

    # header labels
    ax.text(x_idx, header_y, "Order", ha="center", va="center", fontsize=13,
            color=INK, fontweight="bold")
    ax.text(x_amt, header_y, "Amount (KRW)", ha="center", va="center", fontsize=13,
            color=INK, fontweight="bold")
    ax.text(x_rule, header_y, "Rule", ha="center", va="center", fontsize=13,
            color=PRIMARY, fontweight="bold")
    ax.text(x_model, header_y, "Model (v1)", ha="center", va="center", fontsize=13,
            color=INK, fontweight="bold")

    # header underline
    ax.add_line(Line2D([0.45, 7.25], [header_y - 0.26, header_y - 0.26],
                       color=INK, lw=2.2, zorder=3))

    n_rule_wrong = 0
    n_model_wrong = 0
    for k, amt in enumerate(ORDERS):
        cy = top - k * row_h
        # correct free-shipping decision under CURRENT policy
        correct = amt >= threshold
        rule_decision = amt >= threshold           # rule always uses current policy
        model_decision = amt >= MODEL_THRESHOLD    # model frozen at v1

        # zebra
        if k % 2 == 1:
            ax.add_patch(Rectangle((0.45, cy - row_h / 2), 6.8, row_h,
                                   facecolor="#f6f7f9", edgecolor="none", zorder=0))

        ax.text(x_idx, cy, f"P{k + 1}", ha="center", va="center", fontsize=12,
                color=MUTED, fontweight="bold")
        # amount, mark free shipping (>= current threshold) with 'free' tag
        amt_col = PRIMARY if correct else INK
        ax.text(x_amt, cy, f"{amt:,}", ha="center", va="center", fontsize=13,
                color=amt_col, fontweight="bold")

        # Rule mark
        if rule_decision == correct:
            draw_check(ax, x_rule, cy)
        else:
            draw_cross(ax, x_rule, cy); n_rule_wrong += 1
        # Model mark
        if model_decision == correct:
            draw_check(ax, x_model, cy)
        else:
            draw_cross(ax, x_model, cy); n_model_wrong += 1

    # table outer border + column separators
    bot = top - (n - 1) * row_h - row_h / 2
    for xe in col_edges:
        ax.add_line(Line2D([xe, xe], [header_y + 0.28, bot], color=FAINT, lw=1.1, zorder=1))
    ax.add_patch(Rectangle((0.45, bot), 6.8, (header_y + 0.28) - bot,
                           facecolor="none", edgecolor=INK, lw=2.2, zorder=2,
                           joinstyle="miter"))

    # ---- Amount axis (right) with threshold marker ----
    ax_x = 8.75
    ax_top, ax_bot = 5.55, 0.9
    vmax = 130000.0
    ax.add_line(Line2D([ax_x, ax_x], [ax_bot, ax_top], color=INK, lw=2.2, zorder=2))
    ax.annotate("", xy=(ax_x, ax_top + 0.28), xytext=(ax_x, ax_top),
                arrowprops=dict(arrowstyle="-|>", color=INK, lw=2.2))
    ax.text(ax_x, ax_top + 0.5, "KRW", ha="center", va="center", fontsize=12,
            color=MUTED, fontweight="bold")

    def y_of(v):
        return ax_bot + (v / vmax) * (ax_top - ax_bot)

    # gridline ticks
    for tv in [0, 30000, 50000, 70000, 100000, 130000]:
        ty = y_of(tv)
        ax.add_line(Line2D([ax_x - 0.08, ax_x], [ty, ty], color=INK, lw=1.6, zorder=2))
        ax.text(ax_x - 0.18, ty, f"{tv // 1000}k", ha="right", va="center",
                fontsize=10.5, color=MUTED)

    # order dots
    for amt in ORDERS:
        ty = y_of(amt)
        above = amt >= threshold
        col = PRIMARY if above else MUTED
        ax.add_patch(plt.Circle((ax_x + 0.35, ty), 0.06, facecolor=col,
                                edgecolor="none", zorder=3))

    # threshold marker (horizontal, primary dashed)
    thy = y_of(threshold)
    ax.add_line(Line2D([ax_x - 0.35, ax_x + 2.55], [thy, thy], color=PRIMARY,
                       lw=2.6, linestyle=(0, (5, 3)), zorder=3))
    ax.text(ax_x + 2.62, thy, f"policy\n{threshold // 1000}k", ha="left", va="center",
            fontsize=12.5, color=PRIMARY, fontweight="bold")
    # model boundary marker (orange, only when different from threshold)
    if MODEL_THRESHOLD != threshold:
        my = y_of(MODEL_THRESHOLD)
        ax.add_line(Line2D([ax_x - 0.35, ax_x + 1.35], [my, my], color=ORANGE,
                           lw=2.2, linestyle=(0, (2, 2)), zorder=3))
        ax.text(ax_x + 1.42, my, "model\n50k", ha="left", va="center",
                fontsize=11.5, color=ORANGE, fontweight="bold")

    ax.text(ax_x + 1.3, 6.05, "Free above line", ha="center", va="center",
            fontsize=12.5, color=INK, fontweight="bold")

    # ---- Bottom caption ----
    if n_model_wrong == 0:
        cap = "Rule and Model agree: both correct on all 12 orders."
    else:
        cap = (f"Rule tracks the new policy instantly (all correct).  "
               f"Model still uses v1 -> {n_model_wrong} wrong until relabel + retrain.")
    ax.add_patch(Rectangle((0.45, 0.18), 11.9, 0.42, facecolor=CANVAS,
                           edgecolor=FAINT, lw=1.4, zorder=1, joinstyle="miter"))
    ax.text(0.62, 0.39, cap, ha="left", va="center", fontsize=13.5,
            color=(PRIMARY if n_model_wrong == 0 else INK), fontweight="bold")

    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / f"{state}.webp", format="webp", facecolor=CANVAS, dpi=100)
    plt.close(fig)
    print(f"rendered {state}.webp")


if __name__ == "__main__":
    for s in ["policy-v1", "policy-v2", "policy-v3"]:
        render(s)
