"""ML 13장 시각자료 공통 헬퍼 — Paper & Ink 팔레트 · 1280×720 고정 프레임 · 한국어 가시 문구.
content-schema §6.1 frames. 결정론(하드코딩 데이터). 상태 간 크기 고정을 위해 bbox_inches 미사용.
"""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import Rectangle, FancyArrowPatch, FancyBboxPatch, Circle
import numpy as np

# 저장소가 실행되는 macOS에서는 한글 glyph를 포함한 시스템 글꼴을 명시해
# CI와 로컬에서 같은 제목·축·범례가 사각형으로 깨지지 않게 합니다.
_FONT_CANDIDATES = [
    Path("/System/Library/Fonts/AppleSDGothicNeo.ttc"),
    Path("/System/Library/Fonts/Supplemental/AppleGothic.ttf"),
]
_FONT_PATH = next((path for path in _FONT_CANDIDATES if path.exists()), None)
if _FONT_PATH:
    font_manager.fontManager.addfont(_FONT_PATH)
    plt.rcParams["font.family"] = font_manager.FontProperties(fname=_FONT_PATH).get_name()
else:
    plt.rcParams["font.family"] = ["Noto Sans CJK KR", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

CANVAS = "#ffffff"; INK = "#37352f"
PRIMARY = "#2a6fdb"; PRIMARY_FILL = "#e3ecfb"
ORANGE = "#e07b16"; ORANGE_FILL = "#f8e8d4"
GREEN = "#128a3a"; GREEN_FILL = "#d6f0de"
RED = "#c0392b"; RED_FILL = "#f7dedb"
MUTED = "#787774"; FAINT = "#D3D1CB"

W, H = 12.8, 7.2  # 1280×720 @ dpi=100


def blank_ax(title=None):
    fig = plt.figure(figsize=(W, H), dpi=100)
    fig.patch.set_facecolor(CANVAS)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_facecolor(CANVAS)
    ax.axis("off")
    ax.set_xlim(0, 12.8); ax.set_ylim(0, 7.2)
    if title:
        ax.text(6.4, 6.85, title, ha="center", va="center", fontsize=20,
                color=INK, fontweight="bold")
    return fig, ax


def chart_fig():
    fig = plt.figure(figsize=(W, H), dpi=100)
    fig.patch.set_facecolor(CANVAS)
    return fig


def save(fig, viz_id, state_id):
    out = Path(__file__).resolve().parent.parent / "frames" / viz_id
    out.mkdir(parents=True, exist_ok=True)
    fig.savefig(out / f"{state_id}.webp", format="webp", dpi=100,
                facecolor=CANVAS)
    plt.close(fig)


def box(ax, x, y, w, h, text, face=CANVAS, edge=INK, tcol=INK, lw=2.4, fs=15, bold=True):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.08",
                                facecolor=face, edgecolor=edge, linewidth=lw, zorder=2))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs,
            color=tcol, fontweight="bold" if bold else "normal", zorder=3)


def arrow(ax, x0, y0, x1, y1, color=MUTED, lw=2.4, style="-|>", ls="-"):
    ax.add_patch(FancyArrowPatch((x0, y0), (x1, y1), arrowstyle=style,
                                 mutation_scale=18, color=color, linewidth=lw,
                                 linestyle=ls, zorder=1))
