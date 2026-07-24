#!/usr/bin/env python3
"""tableframe — DataFrame 격자 공용 헬퍼 (programming-data-track §6 "DataFrame·SQL 결과").

pandas 출력(표)을 vizstyle 팔레트의 숫자/문자 격자로 그리기 위한 최소 헬퍼.
textframe(고정폭 텍스트 프레임)과 팔레트·캔버스 규약을 공유한다.

규칙(math-track §4.2 상속):
- 프레임 안 한글 금지(ASCII만) · 각진 형태(joinstyle=miter) · 고대비 테두리.
- 다중 상태는 고정 캔버스 1280x720 (bbox_inches 사용 안 함).
"""
from pathlib import Path

from matplotlib.patches import FancyArrow, Rectangle

from textframe import (CANVAS, FAINT, INK, MONO, MUTED, ORANGE, ORANGE_FILL,
                       PRIMARY, PRIMARY_FILL, SANS, canvas, note, save, title)

__all__ = [
    "CANVAS", "FAINT", "INK", "MONO", "MUTED", "ORANGE", "ORANGE_FILL",
    "PRIMARY", "PRIMARY_FILL", "SANS", "canvas", "note", "save", "title",
    "table", "box", "arrow", "Path", "Rectangle",
]


def table(ax, headers, rows, *, x0, y_top, cw=11.0, ch=5.4, size=13.0,
          hi_cols=(), hi_rows=(), hi_color=PRIMARY, hi_fill=PRIMARY_FILL,
          faint_rows=(), index=None, header_fill="#f1f3f6"):
    """문자/숫자 격자를 그린다.

    headers: 열 이름 리스트 · rows: 행(리스트의 리스트)
    hi_cols/hi_rows: 강조할 열/행 인덱스 · faint_rows: 흐리게 처리할 행 인덱스
    index: 왼쪽에 붙일 인덱스 라벨 리스트(없으면 생략)
    반환: (x_left, x_right, y_bottom) — 주석 좌표 계산용
    """
    ncol = len(headers)
    xs = [x0 + i * cw for i in range(ncol)]

    # 인덱스 열
    if index is not None:
        for r, lab in enumerate(index):
            y = y_top - (r + 1) * ch
            ax.text(x0 - 2.2, y + ch / 2, str(lab), ha="right", va="center",
                    fontsize=size, color=MUTED, fontfamily=MONO, zorder=4)

    # 헤더
    for c, name in enumerate(headers):
        hi = c in hi_cols
        ax.add_patch(Rectangle((xs[c], y_top), cw, ch,
                               facecolor=hi_fill if hi else header_fill,
                               edgecolor=hi_color if hi else INK,
                               linewidth=2.6 if hi else 2.2,
                               zorder=2, joinstyle="miter"))
        ax.text(xs[c] + cw / 2, y_top + ch / 2, name, ha="center", va="center",
                fontsize=size, color=hi_color if hi else INK,
                fontfamily=MONO, fontweight="bold", zorder=4)

    # 본문
    for r, row in enumerate(rows):
        y = y_top - (r + 1) * ch
        dim = r in faint_rows
        for c, val in enumerate(row):
            hi = (c in hi_cols) or (r in hi_rows)
            edge = FAINT if dim else (hi_color if hi else INK)
            face = CANVAS if dim else (hi_fill if hi else CANVAS)
            ax.add_patch(Rectangle((xs[c], y), cw, ch, facecolor=face,
                                   edgecolor=edge, linewidth=2.4 if hi else 1.8,
                                   zorder=2, joinstyle="miter"))
            col = FAINT if dim else (hi_color if hi else INK)
            ax.text(xs[c] + cw / 2, y + ch / 2, str(val), ha="center", va="center",
                    fontsize=size, color=col, fontfamily=MONO,
                    fontweight="bold" if hi and not dim else "normal", zorder=4)

    return x0, x0 + ncol * cw, y_top - len(rows) * ch


def box(ax, x, y, w, h, label, *, sub=None, color=INK, fill=CANVAS, size=15):
    """각진 박스 + 가운데 라벨(파이프라인 다이어그램용)."""
    ax.add_patch(Rectangle((x, y), w, h, facecolor=fill, edgecolor=color,
                           linewidth=2.8, zorder=2, joinstyle="miter"))
    dy = 2.2 if sub else 0.0
    ax.text(x + w / 2, y + h / 2 + dy, label, ha="center", va="center",
            fontsize=size, color=color, fontfamily=MONO, fontweight="bold", zorder=4)
    if sub:
        ax.text(x + w / 2, y + h / 2 - 3.0, sub, ha="center", va="center",
                fontsize=size - 2, color=MUTED, fontfamily=MONO, zorder=4)


def arrow(ax, x, y, dx, color=INK, lw=2.6):
    ax.add_patch(FancyArrow(x, y, dx, 0, width=0.25, head_width=1.6,
                            head_length=1.8, length_includes_head=True,
                            facecolor=color, edgecolor=color, linewidth=lw, zorder=3))
