#!/usr/bin/env python3
"""network-as-functions — "신경망의 부품 = 함수 상자" 4상태 프레임 (content-schema §6.1).

본문 3.1 "층을 잇고, 활성화로 거른다" 난점: "신경망 내부가 함수"라는 문장이 글로만 존재.
레퍼런스("함수 상자로 그린 신경망" 계열)를 우리 디자인 스펙(vizstyle 팔레트·각진 형태·
프레임 내 한글 금지·화이트 캔버스)으로 옮김. 공통 문법: 입력 박스(ORANGE_FILL) →
w 라벨 간선 → 함수 박스(PRIMARY_FILL, 내부 INK 곡선 아이콘) → 출력(패널).

상태(4, 공통 캔버스 — 고정 xlim/ylim):
  function-box : x1,x2 → [f] → y. 부품 하나 = 함수라는 뼈대(패널 없음, 중앙 배치).
  linear       : 아이콘=대각 직선. 패널 = 실측 산점도(seed 0, y=0.8x+0.3+잡음)와
                 np.polyfit 직선(실제 최소제곱).
  sigmoid      : 아이콘=S곡선. 패널 = V자 2클래스 데이터(seed 2) + 단일 sigmoid 뉴런
                 (로지스틱 회귀를 GD로 실제 학습)의 결정 경계 — 수학적으로 **직선**
                 (확률 음영 그라데이션 + p=0.5 직선). 곡선 경계로 그리면 거짓.
  network      : input(2) → hidden ReLU×3 → output sigmoid. 패널 = 손으로 정한 고정
                 가중치 MLP를 grid에서 numpy로 실제 평가한 조각별 직선(V자) 결정 영역.
                 은닉 가중치 W=[[1,0],[-1,0],[0,1]], b=[0,0,1.5], v=[-4,-4,4], c=-5.6
                 → z = 4*x2 - 4*|x1| + 0.4, 경계 x2 = |x1| - 0.1 (데이터 생성 규칙과 동일).
수치 정직성: 산점도·직선·경계·음영 전부 실제 계산(고정 시드). 프레임 안 한글 없음.
렌더: matplotlib(vizstyle). 실행(레포 루트에서):
  tools/viz/.venv/bin/python _workspace/content/math/functions-and-differentiation/visualizations/src/network-as-functions.py
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]  # SsenbAI/
sys.path.insert(0, str(ROOT / "tools" / "viz"))

import matplotlib

matplotlib.use("Agg")
import numpy as np
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.patches import Rectangle

from vizstyle import (CANVAS, FAINT, INK, MUTED, ORANGE, ORANGE_FILL, PRIMARY,
                      PRIMARY_FILL, fig, save)

OUT = Path(__file__).resolve().parent.parent / "frames" / "network-as-functions"
OUT.mkdir(parents=True, exist_ok=True)

XLIM = (-0.6, 13.2)
YLIM = (-0.9, 6.5)
CMAP = LinearSegmentedColormap.from_list("ob", [ORANGE_FILL, "#ffffff", PRIMARY_FILL])

# ---------- 실측 데이터 ----------
# linear 상태: 회귀 데이터(seed 0) + 실제 최소제곱 직선
rng0 = np.random.default_rng(0)
REG_X = rng0.uniform(-1.0, 1.0, 26)
REG_Y = 0.8 * REG_X + 0.3 + rng0.normal(0.0, 0.16, 26)
REG_W, REG_B = np.polyfit(REG_X, REG_Y, 1)          # 실제 fit

# sigmoid/network 상태: V자 2클래스 데이터(seed 2) — 규칙 x2 > |x1| - 0.1
rng2 = np.random.default_rng(2)
_pts = rng2.uniform(-1.0, 1.0, (90, 2))
_margin = np.abs(_pts[:, 1] - (np.abs(_pts[:, 0]) - 0.1)) > 0.15
CLS_X = _pts[_margin][:44]
CLS_T = (CLS_X[:, 1] > np.abs(CLS_X[:, 0]) - 0.1).astype(float)  # 1 = 위(PRIMARY)


def sigmoid(z):
    return 1.0 / (1.0 + np.exp(-z))


# 단일 sigmoid 뉴런(로지스틱 회귀) — GD로 실제 학습(결정론)
w_lr = np.zeros(2)
b_lr = 0.0
for _ in range(400):
    p = sigmoid(CLS_X @ w_lr + b_lr)
    g = p - CLS_T
    w_lr -= 0.8 * (CLS_X.T @ g) / len(CLS_T)
    b_lr -= 0.8 * g.mean()

# 고정 가중치 소형 MLP (경계 x2 = |x1| - 0.1)
W_H = np.array([[1.0, 0.0], [-1.0, 0.0], [0.0, 1.0]])
B_H = np.array([0.0, 0.0, 1.5])
V_O = np.array([-4.0, -4.0, 4.0])
C_O = -5.6


def mlp_p(pts):
    h = np.maximum(0.0, pts @ W_H.T + B_H)
    return sigmoid(h @ V_O + C_O)


assert mlp_p(np.array([[0.0, 0.5]]))[0] > 0.5       # V 위쪽 = class 1
assert mlp_p(np.array([[1.0, -0.5]]))[0] < 0.5      # V 아래쪽 = class 0
assert mlp_p(np.array([[-1.0, -0.5]]))[0] < 0.5


# ---------- 그리기 요소 ----------
def arrow(ax, x0, y0, x1, y1, color=INK, lw=2.4):
    ax.annotate("", xy=(x1, y1), xytext=(x0, y0),
                arrowprops=dict(arrowstyle="-|>", color=color, lw=lw,
                                mutation_scale=20), zorder=4)


def input_box(ax, x, yc, label, s=1.1):
    ax.add_patch(Rectangle((x, yc - s / 2), s, s, facecolor=ORANGE_FILL,
                           edgecolor=INK, linewidth=2.4, zorder=2,
                           joinstyle="miter"))
    ax.text(x + s / 2, yc, label, ha="center", va="center", fontsize=19,
            color=INK, fontweight="bold", zorder=3)


def func_box(ax, cx, cy, icon, name=None, w=2.1, h=2.1, icon_lw=3.2):
    """함수 박스(PRIMARY) + 내부 INK 곡선 아이콘. icon: 'generic'|'linear'|'sigmoid'|'relu'."""
    ax.add_patch(Rectangle((cx - w / 2, cy - h / 2), w, h, facecolor=PRIMARY_FILL,
                           edgecolor=PRIMARY, linewidth=3.0, zorder=2,
                           joinstyle="miter"))
    t = np.linspace(-1.0, 1.0, 120)
    sx, sy = w * 0.30, h * 0.28
    if icon == "generic":
        yy = 0.75 * np.sin(2.4 * t) + 0.18 * t
        ax.plot(cx + sx * t, cy + sy * yy, color=INK, lw=icon_lw, zorder=3)
    elif icon == "linear":
        ax.plot([cx - sx, cx + sx], [cy - sy, cy + sy], color=INK, lw=icon_lw,
                zorder=3)
    elif icon == "sigmoid":
        ax.plot(cx + sx * t, cy + sy * np.tanh(2.6 * t) * 1.05, color=INK,
                lw=icon_lw, zorder=3)
    elif icon == "relu":
        ax.plot([cx - sx, cx, cx + sx], [cy - sy * 0.8, cy - sy * 0.8, cy + sy],
                color=INK, lw=icon_lw, zorder=3, solid_joinstyle="miter")
    if name:
        ax.text(cx, cy - h / 2 - 0.38, name, ha="center", fontsize=15,
                color=MUTED)


# ---------- 출력 패널 ----------
PANEL = (8.1, 0.9, 4.3, 4.3)          # x0, y0, w, h
DX = (-1.12, 1.12)                    # 패널이 담는 데이터 범위(분류)


def panel_frame(ax, xlab, ylab):
    x0, y0, w, h = PANEL
    ax.add_patch(Rectangle((x0, y0), w, h, facecolor="none", edgecolor=INK,
                           linewidth=2.4, zorder=5, joinstyle="miter"))
    ax.text(x0 + w / 2, y0 - 0.42, xlab, ha="center", fontsize=15, color=MUTED)
    ax.text(x0 - 0.38, y0 + h - 0.35, ylab, ha="center", va="center",
            fontsize=15, color=MUTED)


def to_panel(u, v, ur, vr):
    x0, y0, w, h = PANEL
    pu = x0 + (np.asarray(u) - ur[0]) / (ur[1] - ur[0]) * w
    pv = y0 + (np.asarray(v) - vr[0]) / (vr[1] - vr[0]) * h
    return pu, pv


def class_panel(ax, prob_fn, shade=True):
    """2클래스 산점도 + 확률 음영 + p=0.5 경계(실제 계산)."""
    x0, y0, w, h = PANEL
    n = 260
    gx = np.linspace(DX[0], DX[1], n)
    GX, GY = np.meshgrid(gx, gx)
    P = prob_fn(np.column_stack([GX.ravel(), GY.ravel()])).reshape(n, n)
    if shade:
        ax.imshow(P, extent=(x0, x0 + w, y0, y0 + h), origin="lower",
                  cmap=CMAP, vmin=0.0, vmax=1.0, alpha=0.85, zorder=1,
                  interpolation="bilinear")
    UU, VV = to_panel(GX, GY, DX, DX)
    ax.contour(UU, VV, P, levels=[0.5], colors=[INK], linewidths=2.8, zorder=3)
    pu, pv = to_panel(CLS_X[:, 0], CLS_X[:, 1], DX, DX)
    hi = CLS_T > 0.5
    ax.scatter(pu[hi], pv[hi], s=42, color=PRIMARY, edgecolor="#ffffff",
               linewidth=0.8, zorder=4)
    ax.scatter(pu[~hi], pv[~hi], s=42, color=ORANGE, edgecolor="#ffffff",
               linewidth=0.8, zorder=4)
    panel_frame(ax, r"$x_1$", r"$x_2$")


def bias_note(ax):
    ax.text((XLIM[0] + XLIM[1]) / 2, YLIM[0] + 0.25, "bias terms not shown",
            ha="center", fontsize=12, color=MUTED)


def formula(ax, txt):
    ax.text(XLIM[0] + 0.4, YLIM[1] - 0.45, txt, fontsize=18, color=MUTED)


def new_fig():
    f, ax = fig()
    ax.set_xlim(*XLIM)
    ax.set_ylim(*YLIM)
    return f, ax


# ---------- 상태 1: 부품 = 함수 상자 (패널 없음 — 중앙 배치) ----------
def render_function_box():
    f, ax = new_fig()
    formula(ax, r"$y = f(x_1,\ x_2)$")
    cx, cy = 6.4, 3.0
    input_box(ax, 2.6, cy + 0.95, r"$x_1$")
    input_box(ax, 2.6, cy - 0.95, r"$x_2$")
    func_box(ax, cx, cy, "generic", name=None)
    ax.text(cx + 0.72, cy + 0.72, r"$f$", ha="center", va="center", fontsize=20,
            color=PRIMARY, fontweight="bold", zorder=3)
    arrow(ax, 3.7, cy + 0.95, cx - 1.2, cy + 0.42)
    arrow(ax, 3.7, cy - 0.95, cx - 1.2, cy - 0.42)
    ax.text(4.55, cy + 1.12, r"$w_1$", fontsize=15, color=MUTED)
    ax.text(4.55, cy - 1.42, r"$w_2$", fontsize=15, color=MUTED)
    arrow(ax, cx + 1.05, cy, 9.5, cy, color=PRIMARY, lw=2.8)
    ax.text(10.0, cy, r"$y$", ha="center", va="center", fontsize=26, color=INK,
            fontweight="bold")
    save(f, str(OUT / "function-box.webp"))


# ---------- 상태 2: linear ----------
def render_linear():
    f, ax = new_fig()
    formula(ax, r"$y = w_1x_1 + w_2x_2 + b$")
    cx, cy = 4.5, 3.0
    input_box(ax, 0.6, cy + 0.95, r"$x_1$")
    input_box(ax, 0.6, cy - 0.95, r"$x_2$")
    func_box(ax, cx, cy, "linear", name="linear")
    arrow(ax, 1.7, cy + 0.95, cx - 1.2, cy + 0.42)
    arrow(ax, 1.7, cy - 0.95, cx - 1.2, cy - 0.42)
    ax.text(2.55, cy + 1.12, r"$w_1$", fontsize=15, color=MUTED)
    ax.text(2.55, cy - 1.42, r"$w_2$", fontsize=15, color=MUTED)
    arrow(ax, cx + 1.05, cy, PANEL[0] - 0.15, cy, color=PRIMARY, lw=2.8)

    # 패널: 실측 산점도 + polyfit 직선 (1입력 단면 x -> y)
    xr, yr = (-1.15, 1.15), (-1.05, 1.45)
    pu, pv = to_panel(REG_X, REG_Y, xr, yr)
    ax.scatter(pu, pv, s=34, color=INK, zorder=4)
    lx = np.array([-1.05, 1.05])
    lu, lv = to_panel(lx, REG_W * lx + REG_B, xr, yr)
    ax.plot(lu, lv, color=PRIMARY, lw=3.4, zorder=3)
    panel_frame(ax, r"$x$", r"$y$")
    bias_note(ax)
    save(f, str(OUT / "linear.webp"))


# ---------- 상태 3: sigmoid (단일 뉴런 — 경계는 직선) ----------
def render_sigmoid():
    f, ax = new_fig()
    formula(ax, r"$p = \sigma(w_1x_1 + w_2x_2 + b)$")
    cx, cy = 4.5, 3.0
    input_box(ax, 0.6, cy + 0.95, r"$x_1$")
    input_box(ax, 0.6, cy - 0.95, r"$x_2$")
    func_box(ax, cx, cy, "sigmoid", name="sigmoid")
    arrow(ax, 1.7, cy + 0.95, cx - 1.2, cy + 0.42)
    arrow(ax, 1.7, cy - 0.95, cx - 1.2, cy - 0.42)
    ax.text(2.55, cy + 1.12, r"$w_1$", fontsize=15, color=MUTED)
    ax.text(2.55, cy - 1.42, r"$w_2$", fontsize=15, color=MUTED)
    arrow(ax, cx + 1.05, cy, PANEL[0] - 0.15, cy, color=PRIMARY, lw=2.8)

    class_panel(ax, lambda pts: sigmoid(pts @ w_lr + b_lr))
    bias_note(ax)
    save(f, str(OUT / "sigmoid.webp"))


# ---------- 상태 4: 층으로 쌓으면 — 신경망 ----------
def render_network():
    f, ax = new_fig()
    formula(ax, r"$p = \sigma(\,v \cdot \mathrm{ReLU}(Wx + b)\,)$")
    in_x, hid_cx, out_cx = 0.4, 3.3, 6.3
    ys_in = [3.95, 2.05]
    ys_hid = [4.6, 3.0, 1.4]
    input_box(ax, in_x, ys_in[0], r"$x_1$", s=1.0)
    input_box(ax, in_x, ys_in[1], r"$x_2$", s=1.0)
    for yh in ys_hid:
        func_box(ax, hid_cx, yh, "relu", w=1.35, h=1.35, icon_lw=2.8)
    ax.text(hid_cx, ys_hid[-1] - 1.05, "ReLU", ha="center", fontsize=14,
            color=MUTED)
    func_box(ax, out_cx, 3.0, "sigmoid", name="sigmoid", w=1.55, h=1.55,
             icon_lw=2.8)
    # 간선: input -> hidden (2x3), hidden -> output (3x1)
    for yi in ys_in:
        for yh in ys_hid:
            ax.plot([in_x + 1.0 + 0.08, hid_cx - 0.675 - 0.08], [yi, yh],
                    color=MUTED, lw=1.5, zorder=1)
    for yh in ys_hid:
        ax.plot([hid_cx + 0.675 + 0.08, out_cx - 0.775 - 0.08], [yh, 3.0],
                color=MUTED, lw=1.5, zorder=1)
    arrow(ax, out_cx + 0.8, 3.0, PANEL[0] - 0.15, 3.0, color=PRIMARY, lw=2.8)
    # 레이어 라벨
    ax.text(in_x + 0.5, 5.55, "input", ha="center", fontsize=14, color=MUTED)
    ax.text(hid_cx, 5.55, "hidden", ha="center", fontsize=14, color=MUTED)
    ax.text(out_cx, 5.55, "output", ha="center", fontsize=14, color=MUTED)

    class_panel(ax, mlp_p)
    bias_note(ax)
    save(f, str(OUT / "network.webp"))


if __name__ == "__main__":
    render_function_box()
    render_linear()
    render_sigmoid()
    render_network()
