#!/usr/bin/env python3
"""bayes-natural-frequency-states — Bayes 자연빈도 3상태 프레임 렌더 (content-schema §6.1).

자연빈도(natural frequency) 모자이크 사각형으로 조건부확률/Bayes를 넓이로 보여준다.
전체 1000통의 이메일을 실제 개수 기준으로 넓이 분할한다(가짜 데이터 아님):
  - SPAM 400 / HAM 600  (사전확률 P(spam)=0.40)
  - P(word|spam)=0.75 → spam·word 300, spam·no 100
  - P(word|ham) =0.10 → ham·word  60, ham·no 540
  - word 총합 = 360, P(spam|word)=300/360=0.8333...

상태: prior(사전 — 전체 중 스팸 비율) / evidence(증거 — 단어 포함 영역 강조)
      / posterior(사후 — 강조 영역 안에서 스팸 비율).

렌더 도구: matplotlib (기하 Scene이 아닌 사각형 넓이 다이어그램 — math-track.md §5 renderer 허용).
실행: python3 bayes-natural-frequency-states.py  → ../frames/bayes-natural-frequency-states/{state}.webp
한글 금지(렌더 이미지는 숫자·기호·영문 라벨만).
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

# SsenbAI math viz 팔레트 (design.md / apple-design-system 정합 — math-track.md §5)
CANVAS = "#ffffff"
INK = "#1d1d1f"
PRIMARY = "#0066cc"
MUTED = "#86868b"

OUT = Path(__file__).resolve().parent.parent / "frames" / "bayes-natural-frequency-states"

# 실제 개수 (넓이 = 개수)
N = 1000
SPAM, HAM = 400, 600            # 사전확률 P(spam)=0.40
SPAM_W, SPAM_N = 300, 100       # spam 중 word 포함/미포함 (0.75)
HAM_W, HAM_N = 60, 540          # ham  중 word 포함/미포함 (0.10)

# 모자이크 좌표: x=개수(0..1000), y=0..1 (열 안에서 word 밴드는 위쪽)
SPAM_X0, SPAM_X1 = 0, SPAM              # 0..400
HAM_X0, HAM_X1 = SPAM, N                # 400..1000
SPAM_WY0 = SPAM_N / SPAM                # spam word 밴드: y 0.25..1.0
HAM_WY0 = HAM_N / HAM                   # ham  word 밴드: y 0.90..1.0


def rect(ax, x0, x1, y0, y1, color, alpha, lw=1.4, edge=None):
    ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, facecolor=color,
                           edgecolor=edge or "#ffffff", linewidth=lw,
                           alpha=alpha, zorder=2))


def base_axes():
    fig, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    fig.patch.set_facecolor(CANVAS)
    ax.set_facecolor(CANVAS)
    ax.set_xlim(-40, N + 260)   # 오른쪽 여백에 사후 요약 배치
    ax.set_ylim(-0.14, 1.16)
    ax.axis("off")
    return fig, ax


def col_labels(ax, dim=1.0):
    ax.text(SPAM / 2, -0.06, "SPAM  (400)", ha="center", va="top",
            fontsize=15, color=INK, fontweight="bold", alpha=dim)
    ax.text((HAM_X0 + HAM_X1) / 2, -0.06, "HAM  (600)", ha="center", va="top",
            fontsize=15, color=INK, fontweight="bold", alpha=dim)


def header(ax, txt):
    ax.text(-40, 1.10, txt, ha="left", va="center", fontsize=22,
            color=PRIMARY, fontweight="bold")


def save(fig, state):
    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / f"{state}.webp", format="webp", bbox_inches="tight",
                facecolor=CANVAS, dpi=100)
    plt.close(fig)
    print(f"rendered {state}.webp")


def render_prior():
    fig, ax = base_axes()
    header(ax, "prior:  P(spam) = 400/1000 = 0.40")
    # 열 전체를 통짜로 (아직 단어 정보 없음)
    rect(ax, SPAM_X0, SPAM_X1, 0, 1, PRIMARY, 0.78)
    rect(ax, HAM_X0, HAM_X1, 0, 1, MUTED, 0.35)
    ax.text(SPAM / 2, 0.5, "400", ha="center", va="center",
            fontsize=26, color="#ffffff", fontweight="bold")
    ax.text((HAM_X0 + HAM_X1) / 2, 0.5, "600", ha="center", va="center",
            fontsize=26, color=INK, fontweight="bold")
    col_labels(ax)
    ax.text(N + 30, 0.5, "total\n1000", ha="left", va="center",
            fontsize=14, color=MUTED)
    save(fig, "prior")


def render_evidence():
    fig, ax = base_axes()
    header(ax, "evidence:  word is present")
    # no-word 영역 (흐리게)
    rect(ax, SPAM_X0, SPAM_X1, 0, SPAM_WY0, PRIMARY, 0.13)
    rect(ax, HAM_X0, HAM_X1, 0, HAM_WY0, MUTED, 0.10)
    # word 영역 (강조 — 위쪽 밴드)
    rect(ax, SPAM_X0, SPAM_X1, SPAM_WY0, 1, PRIMARY, 0.82, lw=2.2, edge=INK)
    rect(ax, HAM_X0, HAM_X1, HAM_WY0, 1, MUTED, 0.6, lw=2.2, edge=INK)
    # 라벨
    ax.text(SPAM / 2, (SPAM_WY0 + 1) / 2, "word: 300", ha="center", va="center",
            fontsize=17, color="#ffffff", fontweight="bold")
    ax.text(SPAM / 2, SPAM_WY0 / 2, "no word: 100", ha="center", va="center",
            fontsize=12, color=MUTED)
    ax.text((HAM_X0 + HAM_X1) / 2, (HAM_WY0 + 1) / 2 + 0.005, "word: 60",
            ha="center", va="center", fontsize=13, color=INK, fontweight="bold")
    ax.text((HAM_X0 + HAM_X1) / 2, HAM_WY0 / 2, "no word: 540", ha="center",
            va="center", fontsize=12, color=MUTED)
    col_labels(ax)
    ax.text(N + 30, 1.0, "word total", ha="left", va="center",
            fontsize=13, color=INK)
    ax.text(N + 30, 0.93, "= 300 + 60 = 360", ha="left", va="center",
            fontsize=13, color=INK, fontweight="bold")
    save(fig, "evidence")


def render_posterior():
    fig, ax = base_axes()
    header(ax, "posterior:  P(spam | word) = 300/360 = 0.83")
    # no-word 영역 (거의 지움 — 이제 관심 밖)
    rect(ax, SPAM_X0, SPAM_X1, 0, SPAM_WY0, PRIMARY, 0.06)
    rect(ax, HAM_X0, HAM_X1, 0, HAM_WY0, MUTED, 0.05)
    # word 영역만 살림
    rect(ax, SPAM_X0, SPAM_X1, SPAM_WY0, 1, PRIMARY, 0.85, lw=2.2, edge=INK)
    rect(ax, HAM_X0, HAM_X1, HAM_WY0, 1, MUTED, 0.55, lw=2.2, edge=INK)
    ax.text(SPAM / 2, (SPAM_WY0 + 1) / 2, "spam & word\n300", ha="center",
            va="center", fontsize=16, color="#ffffff", fontweight="bold")
    ax.text((HAM_X0 + HAM_X1) / 2, (HAM_WY0 + 1) / 2, "ham & word: 60",
            ha="center", va="center", fontsize=13, color=INK, fontweight="bold")
    col_labels(ax, dim=0.4)
    # 오른쪽 사후 요약 막대 (360을 100%로 재정규화)
    bx0, bw = N + 70, 130
    rect(ax, bx0, bx0 + bw, 0.0, 300 / 360, PRIMARY, 0.85, lw=1.4, edge="#ffffff")
    rect(ax, bx0, bx0 + bw, 300 / 360, 1.0, MUTED, 0.5, lw=1.4, edge="#ffffff")
    ax.text(bx0 + bw / 2, (300 / 360) / 2, "83%", ha="center", va="center",
            fontsize=15, color="#ffffff", fontweight="bold")
    ax.text(bx0 + bw / 2, (300 / 360 + 1.0) / 2, "17%", ha="center", va="center",
            fontsize=12, color=INK)
    ax.text(bx0 + bw / 2, -0.06, "within\nword=360", ha="center", va="top",
            fontsize=11, color=MUTED)
    save(fig, "posterior")


if __name__ == "__main__":
    render_prior()
    render_evidence()
    render_posterior()
