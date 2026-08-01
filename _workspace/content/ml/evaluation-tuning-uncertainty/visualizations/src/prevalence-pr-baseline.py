#!/usr/bin/env python3
"""prevalence-pr-baseline — prevalence별 PR 기준선 (V11-13, 섹션 roc-pr-lift).

난점: PR 곡선의 무정보 기준선이 prevalence(양성 비율)라는 사실을 놓치고, 서로 다른
      prevalence의 PR-AUC/average precision을 그대로 비교하는 오류를 범한다.
표현: 같은 순위 능력을 prevalence 1/10/30%로 재가중한 stepped PR 곡선 + prevalence
      높이의 dashed baseline. 비활성 곡선은 FAINT, 활성 곡선은 PRIMARY로 강조.
출처: scikit-learn precision-recall documentation.
자산 텍스트는 한국어 기본(DESIGN §3-1) — 영어 원문은 L(ko, en) 두 번째 인자로 보존.

핵심 사실: baseline = prevalence, average precision은 prevalence가 오를수록 상승.
상태: prev-1(0.01) / prev-10(0.10, 기본) / prev-30(0.30).
  average precision(예시) -> 0.08 / 0.42 / 0.66.
실행: tools/viz/.venv/bin/python prevalence-pr-baseline.py
"""
from tableframe import (CANVAS, FAINT, INK, MONO, MUTED, ORANGE, ORANGE_FILL,
                        PRIMARY, PRIMARY_FILL, SANS, L, Path, Rectangle, canvas,
                        note, save, table, title)

OUT = Path(__file__).resolve().parent.parent / "frames" / "prevalence-pr-baseline"

# stepped PR 곡선(recall, precision) — prevalence가 높을수록 위에서 시작
CURVES = {
    "prev-1": [(0.0, 0.30), (0.1, 0.30), (0.2, 0.18), (0.3, 0.12), (0.4, 0.09),
               (0.5, 0.06), (0.6, 0.05), (0.7, 0.04), (0.8, 0.03), (0.9, 0.025),
               (1.0, 0.02)],
    "prev-10": [(0.0, 0.85), (0.1, 0.85), (0.2, 0.72), (0.3, 0.60), (0.4, 0.50),
                (0.5, 0.42), (0.6, 0.35), (0.7, 0.28), (0.8, 0.22), (0.9, 0.16),
                (1.0, 0.12)],
    "prev-30": [(0.0, 0.95), (0.1, 0.94), (0.2, 0.90), (0.3, 0.85), (0.4, 0.78),
                (0.5, 0.70), (0.6, 0.62), (0.7, 0.54), (0.8, 0.46), (0.9, 0.38),
                (1.0, 0.32)],
}
META = {
    "prev-1": dict(base=0.01, base_s="0.01", prev_s="1%", ap_s="0.08"),
    "prev-10": dict(base=0.10, base_s="0.10", prev_s="10%", ap_s="0.42"),
    "prev-30": dict(base=0.30, base_s="0.30", prev_s="30%", ap_s="0.66"),
}
ORDER = ["prev-1", "prev-10", "prev-30"]

PX0, PY0, PWX, PHY = 11.0, 15.0, 40.0, 66.0


def px(v):
    return PX0 + v * PWX


def py(v):
    return PY0 + v * PHY


def frame_axes(ax):
    ax.add_patch(Rectangle((PX0, PY0), PWX, PHY, facecolor=CANVAS,
                           edgecolor=FAINT, linewidth=1.4, zorder=1,
                           joinstyle="miter"))
    ax.plot([PX0, PX0], [PY0, PY0 + PHY], color=INK, linewidth=2.2, zorder=3)
    ax.plot([PX0, PX0 + PWX], [PY0, PY0], color=INK, linewidth=2.2, zorder=3)
    for v in (0.0, 0.25, 0.5, 0.75, 1.0):
        ax.text(px(v), PY0 - 2.6, f"{v:.2f}", ha="center", va="center",
                fontsize=10, color=MUTED, fontfamily=MONO, zorder=3)
        ax.text(PX0 - 1.6, py(v), f"{v:.2f}", ha="right", va="center",
                fontsize=10, color=MUTED, fontfamily=MONO, zorder=3)
    ax.text(px(0.5), PY0 - 6.6, L("재현율", "recall"), ha="center", va="center",
            fontsize=13, color=INK, fontfamily=MONO, zorder=3)
    ax.text(PX0 - 6.8, py(0.5), L("정밀도", "precision"), ha="center", va="center",
            fontsize=13, color=INK, fontfamily=MONO, rotation=90, zorder=3)


def step_curve(ax, pts, color, lw, z, marker=False):
    xs, ys = [], []
    for i, (r, p) in enumerate(pts):
        if i > 0:
            xs.append(px(r))
            ys.append(py(pts[i - 1][1]))
        xs.append(px(r))
        ys.append(py(p))
    ax.plot(xs, ys, color=color, linewidth=lw, zorder=z, solid_capstyle="butt")
    if marker:
        ax.plot([px(r) for r, p in pts], [py(p) for r, p in pts], marker="s",
                markersize=5, markerfacecolor=color, markeredgecolor=color,
                linestyle="none", zorder=z + 1)


def draw(state):
    m = META[state]
    fig, ax = canvas()
    title(ax, L("PR 기준선 = 유병률(prevalence) — 양성 비율이 움직이면 함께 움직입니다",
                "PR baseline = prevalence -- it moves when the positive rate moves"),
          size=16.5)
    frame_axes(ax)

    # 비활성 곡선(FAINT)
    for s in ORDER:
        if s == state:
            continue
        step_curve(ax, CURVES[s], FAINT, 2.0, 2)
        ax.text(px(1.0) + 0.6, py(CURVES[s][-1][1]), m_prev(s), ha="left",
                va="center", fontsize=9.5, color=MUTED, fontfamily=MONO, zorder=3)

    # 활성 곡선(PRIMARY) + baseline
    step_curve(ax, CURVES[state], PRIMARY, 3.2, 4, marker=True)
    by = py(m["base"])
    ax.plot([PX0, PX0 + PWX], [by, by], color=ORANGE, linewidth=2.8,
            linestyle=(0, (5, 3)), zorder=3)
    # 기준선 라벨은 축 왼쪽(recall 0.03~) 기준선 위에 둔다 — 오른쪽 끝은 활성 곡선
    # 꼬리가 기준선 바로 위를 지나 라벨과 겹친다(좌표만 이동, 값·색 불변).
    ax.text(px(0.03), by + 2.4,
            L("기준선 = 유병률 = %s", "baseline = prevalence = %s") % m["base_s"],
            ha="left", va="center", fontsize=11.5, color=ORANGE,
            fontfamily=MONO, fontweight="bold", zorder=5)
    ax.text(px(0.5), py(1.0) + 2.6,
            L("유병률 = %s   평균 정밀도 ~ %s",
              "prevalence = %s   average precision ~ %s") % (m["prev_s"], m["ap_s"]),
            ha="center", va="center", fontsize=12.5, color=PRIMARY,
            fontfamily=SANS, fontweight="bold", zorder=5)

    # 표
    header = [L("유병률", "prevalence"), L("기준선", "baseline"),
              L("평균 정밀도", "avg precision")]
    rows = [[META[s]["prev_s"], META[s]["base_s"], META[s]["ap_s"]]
            for s in ORDER]
    cell_style = {}
    r = ORDER.index(state)
    for c in range(len(header)):
        cell_style[(r, c)] = (PRIMARY_FILL, PRIMARY, INK, "bold")
    table(ax, 57.0, 74.0, header, rows, [14.0, 12.0, 15.0], row_h=5.0, fs=12.0,
          cell_style=cell_style)

    msg = [
        L("기준선 = 유병률.", "baseline = prevalence."),
        "",
        L("유병률이 오르면", "higher prevalence lifts"),
        L("PR 곡선 전체와", "the whole PR curve and"),
        L("평균 정밀도가 오릅니다.", "its average precision."),
        "",
        L("유병률이 다른 PR-AUC는", "DO NOT compare PR-AUC"),
        L("비교하지 마십시오 —", "across different"),
        L("기준선과 cohort를", "prevalence -- log the"),
        L("함께 기록하십시오.", "baseline and cohort."),
    ]
    # 강조 위치는 언어와 무관하게 첫 줄과 'DO NOT' 줄(인덱스 6)로 고정한다.
    for i, line in enumerate(msg):
        strong = i in (0, 6)
        col = INK if strong else MUTED
        w = "bold" if strong else "normal"
        ax.text(60.0, 44.0 - i * 4.2, line, ha="left", va="center", fontsize=12,
                color=col, fontfamily=MONO, fontweight=w, zorder=4)

    save(fig, OUT, state)


def m_prev(s):
    return META[s]["prev_s"]


for s in ORDER:
    draw(s)
