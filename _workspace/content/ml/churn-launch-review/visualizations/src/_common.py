"""churn-launch-review (ch18) 공용 렌더 프리미티브 — 동결 합성 fixture 도식.

전 시각자료는 이 모듈의 프리미티브로 그린다. 각 {viz_id}.py는 데이터를 파일 안에
하드코딩하고 상태별 프레임을 렌더한다(결정론 — Math.random·시간 의존 없음).

캔버스 규격(공용 사양 §4): figsize=(12.8,7.2) dpi=100 → 1280x720 고정.
save()는 bbox_inches를 지정하지 않는다(tight 금지 — 다중 상태 크기 흔들림 방지).
프레임 안 한글 금지: ASCII·수식·영문 도메인어(schema, manifest, hash, cutoff...)만.

팔레트: vizstyle.py 정합. 좌표계 xlim 0..128 / ylim 0..72 (단위 ≈ 10px).
실행: tools/viz/.venv/bin/python <viz_id>.py  → frames/<viz_id>/<state>.webp 생성.
"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyArrowPatch, FancyBboxPatch

plt.rcParams["font.family"] = "DejaVu Sans"
plt.rcParams["axes.unicode_minus"] = False

CANVAS = "#ffffff"; INK = "#1a1a1a"
PRIMARY = "#0066cc"; PRIMARY_FILL = "#dbe9fb"
ORANGE = "#e8730c"; ORANGE_FILL = "#fce4cf"
MUTED = "#6b7280"; FAINT = "#d3d8e0"; FAINT_FILL = "#eef1f5"
GREEN = "#1a7f4b"; GREEN_FILL = "#d7efe0"

W, H = 128.0, 72.0


def new_canvas():
    f, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    f.patch.set_facecolor(CANVAS); ax.set_facecolor(CANVAS)
    ax.set_xlim(0, W); ax.set_ylim(0, H); ax.axis("off")
    f.subplots_adjust(left=0, right=1, bottom=0, top=1)
    return f, ax


def save(f, viz_id, state, base_dir):
    d = os.path.join(base_dir, "frames", viz_id)
    os.makedirs(d, exist_ok=True)
    p = os.path.join(d, state + ".webp")
    f.savefig(p, format="webp", dpi=100, facecolor=CANVAS)
    plt.close(f)
    print("saved", viz_id, state)


def box(ax, x, y, w, h, face=CANVAS, edge=INK, lw=2.4, r=0.0, z=2):
    if r > 0:
        p = FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0,rounding_size={r}",
                           facecolor=face, edgecolor=edge, linewidth=lw, zorder=z,
                           joinstyle="miter", mutation_aspect=1)
    else:
        p = Rectangle((x, y), w, h, facecolor=face, edgecolor=edge, linewidth=lw,
                      zorder=z, joinstyle="miter")
    ax.add_patch(p)


def text(ax, x, y, s, size=16, color=INK, weight="normal", ha="center", va="center", z=4, family=None):
    ax.text(x, y, s, fontsize=size, color=color, fontweight=weight, ha=ha, va=va, zorder=z,
            family=family)


def arrow(ax, x1, y1, x2, y2, color=INK, lw=2.4, style="-|>", ms=14, ls="-", z=3):
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle=style, mutation_scale=ms,
                                 color=color, linewidth=lw, linestyle=ls, zorder=z,
                                 shrinkA=0, shrinkB=0))


def title(ax, s, sub=None):
    text(ax, 4, 68, s, size=21, weight="bold", ha="left")
    if sub:
        text(ax, 4, 63.2, sub, size=13.5, color=MUTED, ha="left")
    ax.plot([4, 124], [61.2, 61.2], color=FAINT, lw=1.6, zorder=1)


def badge(ax, x, y, s, face=FAINT_FILL, edge=MUTED, tcol=MUTED, size=12.5):
    w = 2.05 * len(s) + 5
    box(ax, x, y, w, 4.6, face=face, edge=edge, lw=1.8, r=1.2)
    text(ax, x + w / 2, y + 2.3, s, size=size, color=tcol, weight="bold")
    return w


def frozen_tag(ax):
    """모든 프레임에 동결 합성 fixture 배지."""
    s = "FROZEN SYNTHETIC FIXTURE"
    w = 1.75 * len(s) + 4
    box(ax, W - w - 4, 2.4, w, 4.4, face="#fbf3e8", edge=ORANGE, lw=1.6, r=1.2)
    text(ax, W - w / 2 - 4, 4.6, s, size=11, color=ORANGE, weight="bold")


# 상태색 매핑 (판정 텍스트 공용)
STATUS = {
    "PASS": (GREEN, GREEN_FILL), "YES": (GREEN, GREEN_FILL), "OK": (GREEN, GREEN_FILL),
    "MATCH": (GREEN, GREEN_FILL), "APPROVE": (GREEN, GREEN_FILL), "TRUE": (GREEN, GREEN_FILL),
    "eligible": (GREEN, GREEN_FILL),
    "FAIL": (ORANGE, ORANGE_FILL), "HOLD": (ORANGE, ORANGE_FILL), "NO": (ORANGE, ORANGE_FILL),
    "BREACH": (ORANGE, ORANGE_FILL), "STOP": (ORANGE, ORANGE_FILL), "MISSING": (ORANGE, ORANGE_FILL),
    "MISMATCH": (ORANGE, ORANGE_FILL), "EXPIRED": (ORANGE, ORANGE_FILL), "FALSE": (ORANGE, ORANGE_FILL),
    "REJECT": (ORANGE, ORANGE_FILL), "PENDING": (MUTED, FAINT_FILL), "EMPTY": (MUTED, FAINT_FILL),
    "?": (MUTED, FAINT_FILL),
}


def status_colors(s):
    return STATUS.get(s, (MUTED, FAINT_FILL))


def grid_table(ax, x0, y0, col_w, row_h, headers, rows, hl_cells=None, hl_rows=None,
               header_face=PRIMARY_FILL, header_edge=PRIMARY, cell_size=14, header_size=14,
               align="center"):
    """표 그리기. rows[i][j] = 셀 텍스트. hl_cells = {(i,j):(edge,face)}; hl_rows={i:(edge,face)}.
    좌상단 (x0, y0_top) 기준으로 아래로 내려감. y0 = 헤더 상단 y."""
    hl_cells = hl_cells or {}; hl_rows = hl_rows or {}
    ncol = len(headers)
    xs = [x0 + sum(col_w[:j]) for j in range(ncol)]
    # header row
    yh = y0 - row_h
    for j in range(ncol):
        box(ax, xs[j], yh, col_w[j], row_h, face=header_face, edge=header_edge, lw=2.0)
        text(ax, xs[j] + col_w[j] / 2, yh + row_h / 2, headers[j], size=header_size,
             color=PRIMARY, weight="bold")
    # data rows
    for i, row in enumerate(rows):
        yr = y0 - row_h * (i + 2)
        for j in range(ncol):
            face, edge, lw = CANVAS, FAINT, 1.8
            if i in hl_rows:
                edge, face = hl_rows[i]; lw = 3.0
            if (i, j) in hl_cells:
                edge, face = hl_cells[(i, j)]; lw = 3.0
            box(ax, xs[j], yr, col_w[j], row_h, face=face, edge=edge, lw=lw)
            cell = row[j]
            tcol, tw = INK, "normal"
            if isinstance(cell, tuple):
                cell, tcol, tw = cell
            ha = "left" if (align == "left" and j == 0) else "center"
            tx = xs[j] + 1.6 if ha == "left" else xs[j] + col_w[j] / 2
            text(ax, tx, yr + row_h / 2, cell, size=cell_size, color=tcol, weight=tw, ha=ha)
    return xs, y0 - row_h * (len(rows) + 1)
