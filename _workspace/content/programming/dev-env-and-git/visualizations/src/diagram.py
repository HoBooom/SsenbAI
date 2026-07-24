#!/usr/bin/env python3
"""diagram — 박스-화살표 공용 헬퍼 (programming-data-track §6).

가상환경·경로·git 스냅샷·비밀값 흐름처럼 "구조와 흐름"이 학습 포인트인 소재를
vizstyle 팔레트로 그리기 위한 최소 헬퍼. textframe(고정폭 텍스트 프레임)과 짝을 이룬다.

규칙(math-track §4.2 상속):
- 프레임 안 한글 금지(ASCII만) · 각진 사각형 · 고대비 · 다중 상태 고정 캔버스 1280x720.
- 좌표계는 textframe.canvas()와 동일한 0..100 x 0..100.
"""
from matplotlib.patches import FancyArrow, Rectangle

from textframe import (CANVAS, FAINT, INK, MONO, MUTED, ORANGE, ORANGE_FILL,
                       PRIMARY, PRIMARY_FILL, SANS, canvas, note, save, title)


def box(ax, x, y, w, h, label="", sub=None, face=CANVAS, edge=INK, lw=2.4,
        text_color=INK, size=15, mono=False, zorder=2):
    """각진 상자 하나. label은 가운데, sub는 그 아래 작은 글씨."""
    ax.add_patch(Rectangle((x, y), w, h, facecolor=face, edgecolor=edge,
                           linewidth=lw, zorder=zorder, joinstyle="miter"))
    if label:
        ly = y + h / 2 + (2.0 if sub else 0.0)
        ax.text(x + w / 2, ly, label, ha="center", va="center", fontsize=size,
                color=text_color, zorder=zorder + 1,
                fontfamily=MONO if mono else SANS, fontweight="bold")
    if sub:
        ax.text(x + w / 2, y + h / 2 - 3.4, sub, ha="center", va="center",
                fontsize=size - 2, color=MUTED, zorder=zorder + 1,
                fontfamily=MONO if mono else SANS)


def panel(ax, x, y, w, h, header, texts, edge=INK, face=CANVAS,
          header_color=None, text_color=INK, size=13.5, dy=4.6):
    """제목 줄이 상자 위쪽에 붙고 그 아래 고정폭 목록이 쌓이는 패널."""
    box(ax, x, y, w, h)
    ax.patches[-1].set_edgecolor(edge)
    ax.patches[-1].set_facecolor(face)
    ax.text(x + w / 2, y + h - 4.2, header, ha="center", va="center", fontsize=15,
            color=header_color or edge, fontfamily=SANS, fontweight="bold", zorder=4)
    rows_in_box(ax, x + 3.5, y + h - 11.0, texts, color=text_color, size=size, dy=dy)


def rows_in_box(ax, x, y_top, texts, color=INK, size=13.5, dy=4.6, mono=True):
    """상자 안에 여러 줄을 왼쪽 정렬로 쌓는다."""
    for i, t in enumerate(texts):
        ax.text(x, y_top - i * dy, t, ha="left", va="center", fontsize=size,
                color=color, zorder=4, fontfamily=MONO if mono else SANS)


def arrow(ax, x0, y0, x1, y1, color=INK, lw=2.4, head=2.2, zorder=3):
    ax.add_patch(FancyArrow(x0, y0, x1 - x0, y1 - y0, width=0.001,
                            head_width=head, head_length=head * 1.1,
                            length_includes_head=True, color=color,
                            linewidth=lw, zorder=zorder))


def cross(ax, x, y, size=2.6, color=ORANGE, lw=3.0):
    ax.plot([x - size, x + size], [y - size, y + size], color=color, lw=lw, zorder=6)
    ax.plot([x - size, x + size], [y + size, y - size], color=color, lw=lw, zorder=6)


def frame_border(ax):
    ax.add_patch(Rectangle((3.0, 8.0), 94.0, 73.0, facecolor="none",
                           edgecolor=FAINT, linewidth=2.0, zorder=0))


__all__ = ["box", "panel", "rows_in_box", "arrow", "cross", "frame_border", "canvas",
           "note", "save", "title", "CANVAS", "FAINT", "INK", "MONO", "MUTED",
           "ORANGE", "ORANGE_FILL", "PRIMARY", "PRIMARY_FILL", "SANS"]
