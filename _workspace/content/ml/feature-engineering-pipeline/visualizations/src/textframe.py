#!/usr/bin/env python3
"""textframe — 고정폭 텍스트 프레임 공용 헬퍼 (programming-data-track §6).

터미널·로그·traceback·diff처럼 "읽는 순서"가 학습 포인트인 소재를 vizstyle 팔레트로
그리기 위한 최소 헬퍼. 실제 셸 캡처를 쓰지 않고 matplotlib로 렌더한다.

규칙(math-track §4.2 상속):
- 자산 텍스트는 한국어 기본(tools/viz/DESIGN.md §3-1) — 영어 원문은 호출부에서
  L(ko, en)의 두 번째 인자로 보존한다. 각진 형태 · 고대비 · 고정 캔버스 1280x720.
- 팔레트는 tools/viz/DESIGN.md 상수를 그대로 쓴다.
"""
from pathlib import Path

import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

# tools/viz/DESIGN.md 팔레트
CANVAS = "#ffffff"
INK = "#37352f"
PRIMARY = "#2a6fdb"
PRIMARY_FILL = "#e3ecfb"
ORANGE = "#e07b16"
ORANGE_FILL = "#f8e8d4"
MUTED = "#787774"
FAINT = "#D3D1CB"

sys.path.insert(0, str(Path(__file__).resolve().parents[6] / "tools" / "viz"))
from fonts import korean_font_family, use_korean_font  # noqa: E402

use_korean_font()
_KO = korean_font_family()
# 한글 글리프 폴백 — ASCII 코드 리터럴은 그대로 고정폭, 한글만 _KO로 떨어진다.
MONO = ["DejaVu Sans Mono", _KO]
SANS = [_KO, "DejaVu Sans"]

plt.rcParams["axes.unicode_minus"] = False

# 고정 캔버스 1280x720 (다중 상태 프레임 크기 고정 — bbox_inches 사용 안 함)
W, H = 12.8, 7.2
DPI = 100


def canvas():
    """xlim 0..100, ylim 0..100 좌표계의 빈 프레임."""
    fig, ax = plt.subplots(figsize=(W, H), dpi=DPI)
    fig.patch.set_facecolor(CANVAS)
    ax.set_facecolor(CANVAS)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis("off")
    fig.subplots_adjust(left=0, right=1, bottom=0, top=1)
    return fig, ax


def title(ax, text, y=92.0, x=50.0, size=19, color=INK):
    ax.text(x, y, text, ha="center", va="center", fontsize=size, color=color,
            fontfamily=SANS, fontweight="bold", zorder=5)


def band(ax, x0, y, w, h, face, edge, lw=2.4):
    """텍스트 줄 뒤에 깔리는 각진 강조 띠."""
    ax.add_patch(Rectangle((x0, y), w, h, facecolor=face, edgecolor=edge,
                           linewidth=lw, zorder=1, joinstyle="miter"))


def lines(ax, rows, x=7.0, y_top=80.0, dy=6.0, size=14.5):
    """고정폭 텍스트 줄 목록을 위에서 아래로 그린다.

    rows: [(text, color, weight)] — weight는 "bold" | "normal".
    반환: 줄 인덱스 → y 좌표 리스트(강조 띠 좌표 계산용).
    """
    ys = []
    for i, (text, color, weight) in enumerate(rows):
        y = y_top - i * dy
        ys.append(y)
        ax.text(x, y, text, ha="left", va="center", fontsize=size, color=color,
                fontfamily=MONO, fontweight=weight, zorder=3)
    return ys


def note(ax, x, y, text, color=INK, size=15, ha="left", weight="bold"):
    ax.text(x, y, text, ha=ha, va="center", fontsize=size, color=color,
            fontfamily=SANS, fontweight=weight, zorder=5)


def save(fig, out_dir: Path, state: str):
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / f"{state}.webp"
    fig.savefig(path, format="webp", facecolor=CANVAS, dpi=DPI)
    plt.close(fig)
    print("saved", path.name)
