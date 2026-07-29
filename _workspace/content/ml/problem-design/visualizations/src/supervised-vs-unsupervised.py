#!/usr/bin/env python3
"""supervised-vs-unsupervised — 정답이 있으면 지도, 없으면 비지도 (경로 C, 2 states).

v3.1 이관(2026-07-28) + 검수 1R·2R 반영.
산점도이므로 visualization-standard §2의 **경로 C**(matplotlib → mplsvg).

학습 포인트: 완전히 같은 14개 점이라도 각 점에 정답 라벨이 함께 주어지면 지도학습이고,
라벨이 없으면 비지도학습이 된다. 그리고 **두 방법은 서로 다른 것을 최적화한다** —
경계는 '주어진 정답'을 지키려 하고, 군집은 '점 사이의 거리'만 본다. 그래서 같은 점 하나가
두 상태에서 서로 다른 쪽에 놓인다.

── 2R 변경: 데이터 한 점 이동 ─────────────────────────────────────────────────
1R 이관본(v2 좌표 그대로)에서는 비지도 상태의 두 묶음이 지도 상태의 두 클래스를 오차 없이
재현했다. 화면이 "라벨을 떼도 알고리즘이 정답을 되찾아 준다"를 보여 주는 셈이라, 뒤 장이
되돌려야 할 오개념을 이 그림이 먼저 심었다. 그래서 클래스 B의 한 점 `(6.0, 6.0)`을
`(4.3, 4.9)`로 옮겼다(나머지 13점은 v2 좌표 그대로).

── 3R 변경: 경계 규칙 교체 (검수 [치명] 반영) ─────────────────────────────────
2R은 경계를 **두 클래스 평균의 수직이등분선**으로 그렸다. 그 규칙은 조악해서 옮긴 점 하나를
틀렸고, 본문 해설이 그 오차를 "직선 하나로는 이 점을 맞힐 수 없습니다 / 모델은 대체로만
맞힙니다"라고 설명했다. **이 진술은 거짓이다** — 이 14점은 완전히 선형 분리 가능하다
(클래스 A의 최대 x = 3.8 < 클래스 B의 최소 x = 4.3이므로 `x = 4.05` 수직선 하나로도 전부
맞는다). 틀린 것은 데이터의 성질이 아니라 저작자가 고른 경계 규칙이었다.

그래서 경계를 **두 클래스 볼록껍질 사이 최단 선분의 수직이등분선**(= 하드마진 최대여백
분리선)으로 바꿨다. 결과적으로 14점을 **전부** 올바르게 가른다. 이렇게 하면:
  · 거짓 진술이 사라지고,
  · 옮긴 점이 "두 방법 모두에서 말썽 부리는 이상치"가 아니라 **"정답을 본 경계는 B로 보내고,
    정답을 못 본 군집은 A 무리에 넣는 점"**이 되어, 이 그림이 심으려던 대비가 정확히 선다.

묶음은 손으로 그린 것이 아니라 **실제 KMeans(k=2, 초기 중심 = 가장 먼 두 점, 무작위성 0)**
결과의 볼록껍질이다. k=2는 사람이 정해 준 값임을 화면에 명시한다.

── 3R 변경: 클래스 색 ─────────────────────────────────────────────────────────
같은 절의 `program-rules-vs-learned-rules`가 범례에서 **primary(파랑) = 사람이 쓴 판단 기준**
이라고 명시적으로 가르친다. 그 직후 이 그림이 같은 파랑을 '클래스 A'(사람의 판단과 무관한
데이터 범주)로 쓰면 색 단서가 신뢰를 잃는다. 그래서 클래스 색을 **teal / purple**로 바꿨다.
두 자산에서 accent(붉은색)만이 공통 의미('학습이 만들어 낸 것')를 갖는다.

표현(1R 확정, 유지): 축 1~9 × 2~8, 눈금 숫자 없음(교육용 임의 단위), 우측 설명 패널 없음.

실행: tools/viz/.venv/bin/python src/supervised-vs-unsupervised.py
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "..", "..", "..", "..", "..", "tools", "viz"))

import matplotlib.patheffects as pe  # noqa: E402
from matplotlib.patches import Polygon  # noqa: E402

from mplsvg import P, L, write2d_mpl  # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..",
                   "supervised-vs-unsupervised.html")

# ── 고정 fixture (13점은 v2 좌표 그대로, ★ 하나만 이동) ────────────────────
CLASS0 = [(2.6, 3.6), (3.0, 4.6), (3.6, 3.9), (2.9, 4.9),
          (3.8, 4.7), (2.4, 4.3), (3.4, 3.2)]
CLASS1 = [(6.2, 5.4), (6.9, 6.4), (7.3, 5.7), (6.4, 6.6),
          (7.1, 6.9), (4.3, 4.9), (7.5, 6.2)]          # ★ (6.0,6.0) → (4.3,4.9)
POINTS = CLASS0 + CLASS1

XLIM = (1.0, 9.0)
YLIM = (2.0, 8.0)
PAD = 0.42                                              # 볼록껍질 바깥 여유


# ── 결정론 계산 (외부 의존 없음 — 같은 입력이면 언제나 같은 그림) ──────────
def mean(pts):
    return (sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts))


def d2(a, b):
    return (a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2


def hull(pts):
    """단조 체인 볼록껍질 — scipy 없이 결정론적으로."""
    pts = sorted(set(pts))
    if len(pts) <= 2:
        return list(pts)

    def half(seq):
        out = []
        for p in seq:
            while len(out) >= 2:
                (x1, y1), (x2, y2) = out[-2], out[-1]
                if (x2 - x1) * (p[1] - y1) - (y2 - y1) * (p[0] - x1) > 0:
                    break
                out.pop()
            out.append(p)
        return out

    return half(pts)[:-1] + half(list(reversed(pts)))[:-1]


def closest_on_segment(p, a, b):
    vx, vy = b[0] - a[0], b[1] - a[1]
    L2 = vx * vx + vy * vy
    if L2 == 0:
        return a
    t = ((p[0] - a[0]) * vx + (p[1] - a[1]) * vy) / L2
    t = max(0.0, min(1.0, t))
    return (a[0] + t * vx, a[1] + t * vy)


def max_margin_boundary(a_pts, b_pts, ylim):
    """두 볼록껍질 사이 최단 선분의 수직이등분선 = 하드마진 최대여백 분리선.

    선형 분리가 가능하면 이 선은 두 클래스를 **전부** 올바르게 가른다.
    """
    ha, hb = hull(a_pts), hull(b_pts)

    def edges(h):
        return [(h[i], h[(i + 1) % len(h)]) for i in range(len(h))]

    best = None
    for p in ha:                                        # A의 꼭짓점 → B의 변
        for a, b in edges(hb):
            q = closest_on_segment(p, a, b)
            cand = (d2(p, q), p, q)
            if best is None or cand[0] < best[0]:
                best = cand
    for q in hb:                                        # B의 꼭짓점 → A의 변
        for a, b in edges(ha):
            p = closest_on_segment(q, a, b)
            cand = (d2(p, q), p, q)
            if best is None or cand[0] < best[0]:
                best = cand
    _, p, q = best
    mx, my = (p[0] + q[0]) / 2, (p[1] + q[1]) / 2
    dx, dy = q[0] - p[0], q[1] - p[1]                   # 경계의 법선
    # dx*(x-mx) + dy*(y-my) = 0  →  x = mx - dy*(y-my)/dx
    line = [(mx - dy * (y - my) / dx, y) for y in ylim]
    return line, (mx, my), (dx, dy), (p, q)


def side(pt, m, n):
    return n[0] * (pt[0] - m[0]) + n[1] * (pt[1] - m[1])


def kmeans2(pts, k=2, iters=60):
    """Lloyd 알고리즘. 초기 중심 = 가장 멀리 떨어진 두 점(무작위 초기화 없음)."""
    far = max(((d2(a, b), i, j) for i, a in enumerate(pts)
               for j, b in enumerate(pts) if i < j))
    cents = [pts[far[1]], pts[far[2]]]
    labels = [-1] * len(pts)
    for _ in range(iters):
        new = [min(range(k), key=lambda c: d2(p, cents[c])) for p in pts]
        if new == labels:
            break
        labels = new
        cents = [mean([p for p, l in zip(pts, labels) if l == c]) for c in range(k)]
    return labels, cents


def inflate(poly, center, pad=PAD):
    out = []
    for x, y in poly:
        dx, dy = x - center[0], y - center[1]
        n = (dx * dx + dy * dy) ** 0.5 or 1.0
        out.append((x + dx / n * pad, y + dy / n * pad))
    return out


BOUNDARY, BMID, BNORM, SUPPORT = max_margin_boundary(CLASS0, CLASS1, YLIM)
# 하드 단언 — 경계가 14점을 전부 맞히지 못하면 본문 해설이 거짓이 된다(3R [치명]).
assert all(side(p, BMID, BNORM) < 0 for p in CLASS0), "클래스 A 오분류"
assert all(side(p, BMID, BNORM) > 0 for p in CLASS1), "클래스 B 오분류"

LABELS, CENTS = kmeans2(POINTS)
GROUPS = [[p for p, l in zip(POINTS, LABELS) if l == c] for c in (0, 1)]
if CENTS[0][0] > CENTS[1][0]:                           # 좌하단 묶음을 항상 '묶음 1'로
    GROUPS.reverse()
    CENTS.reverse()
HULLS = [inflate(hull(g), mean(g)) for g in GROUPS]


# ── 그리기 ──────────────────────────────────────────────────────────────────
def _stage(ax):
    """두 상태가 공유하는 무대 — 축·여백이 같아야 viewBox가 흔들리지 않는다."""
    ax.set_xlim(*XLIM)
    ax.set_ylim(*YLIM)
    ax.set_aspect("equal")
    ax.set_xticks([])
    ax.set_yticks([])
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(P.FAINT)
        ax.spines[s].set_linewidth(1.2)
    ax.set_xlabel(L("특징 1", "feature 1"), fontsize=10.5, color=P.MUTED)
    ax.set_ylabel(L("특징 2", "feature 2"), fontsize=10.5, color=P.MUTED)


def draw_supervised(ax, state):
    _stage(ax)
    ax.plot([BOUNDARY[0][0], BOUNDARY[1][0]], [BOUNDARY[0][1], BOUNDARY[1][1]],
            color=P.ACCENT, linewidth=2.4, linestyle=(0, (6, 3)), zorder=2)
    ax.text(6.4, 2.55, L("결정 경계", "decision boundary"), ha="center", va="center",
            fontsize=10.5, color=P.ACCENT, fontweight="bold", zorder=4)
    ax.scatter([p[0] for p in CLASS0], [p[1] for p in CLASS0], s=95, marker="o",
               facecolor=P.TEAL, edgecolor=P.INK, linewidth=0.9, zorder=3)
    ax.scatter([p[0] for p in CLASS1], [p[1] for p in CLASS1], s=115, marker="^",
               facecolor=P.PURPLE, edgecolor=P.INK, linewidth=0.9, zorder=3)
    ax.text(3.1, 2.55, L("클래스 A", "class A"), ha="center", va="center",
            fontsize=10.5, color=P.TEAL, fontweight="bold", zorder=4)
    ax.text(6.8, 7.55, L("클래스 B", "class B"), ha="center", va="center",
            fontsize=10.5, color=P.PURPLE, fontweight="bold", zorder=4)
    ax.text(1.35, 7.55, L("정답 라벨 있음", "labels given"), ha="left", va="center",
            fontsize=10, color=P.MUTED, zorder=4)


def draw_unsupervised(ax, state):
    _stage(ax)
    for poly in HULLS:
        ax.add_patch(Polygon(poly, closed=True, facecolor=P.ACCENT_SOFT,
                             edgecolor=P.ACCENT, linewidth=2.2,
                             linestyle=(0, (5, 3)), joinstyle="miter", zorder=1))
    ax.scatter([p[0] for p in POINTS], [p[1] for p in POINTS], s=95, marker="o",
               facecolor=P.FAINT, edgecolor=P.MUTED, linewidth=1.0, zorder=3)
    # 중심은 계산된 평균이지 데이터 점이 아니다 — 흰 테두리로 점과 분리해 보이게 한다.
    for cx, cy in CENTS:
        ax.plot([cx], [cy], marker="x", markersize=11, markeredgewidth=2.6,
                color=P.ACCENT, zorder=5,
                path_effects=[pe.withStroke(linewidth=5.5, foreground=P.PAPER)])
    ax.text(3.1, 2.55, L("묶음 1", "group 1"), ha="center", va="center",
            fontsize=10.5, color=P.ACCENT, fontweight="bold", zorder=4)
    ax.text(6.8, 7.55, L("묶음 2", "group 2"), ha="center", va="center",
            fontsize=10.5, color=P.ACCENT, fontweight="bold", zorder=4)
    ax.text(1.35, 7.55, L("정답 라벨 없음 · k = 2는 사람이 정함",
                          "no labels · k = 2 chosen by a person"),
            ha="left", va="center", fontsize=10, color=P.MUTED, zorder=4)


NOTE = ("두 상태의 점 14개는 좌표까지 완전히 같습니다 &#8212; 달라진 것은 "
        "&#8216;각 점에 정답이 함께 주어졌는가&#8217; 하나뿐입니다. "
        "경계는 두 무리 사이 빈틈의 한가운데를 지나는 선이고, 묶음은 "
        "<b>KMeans(k = 2) 실행 결과</b>의 볼록껍질입니다. &#215; 는 각 묶음의 "
        "<b>평균 위치</b>이며 실제 데이터 점이 아닙니다. 좌표는 교육용 고정값입니다.")

if __name__ == "__main__":
    n_mixed = sum(1 for p in CLASS1 if p in GROUPS[0])
    print("cluster sizes:", [len(g) for g in GROUPS],
          "| 묶음1 안의 클래스 B 점:", n_mixed,
          "| centroids:", [(round(c[0], 3), round(c[1], 3)) for c in CENTS])
    print("support pair:", SUPPORT,
          "| boundary:", [(round(x, 3), round(y, 3)) for x, y in BOUNDARY],
          "| 오분류: 0/14 (단언 통과)")
    write2d_mpl(
        OUT,
        title="Supervised vs unsupervised: same points, labels or not",
        purpose="같은 점이라도 정답 라벨의 유무가 갈래를 가르고, 경계와 군집이 서로 다른 것을 최적화함을 보인다",
        kicker=L("1장 · 기계학습이란 무엇인가", "ch.1 · what is machine learning"),
        h1=L("같은 점, 정답이 있을 때와 없을 때", "Same points, with and without labels"),
        states=[
            ("supervised", L("지도학습", "supervised"),
             "두 특징 축의 산점도에서 점들이 클래스 A 청록 원과 클래스 B 보라 삼각형으로 "
             "구분되고, 두 무리 사이 빈틈의 한가운데를 지나는 결정 경계 파선이 14점을 모두 "
             "올바르게 가르는 상태. 왼쪽 아래 무리 가까이 있는 삼각형도 경계의 오른쪽에 있다.",
             draw_supervised),
            ("unsupervised", L("비지도학습", "unsupervised"),
             "같은 점들이 모두 회색으로 바뀌어 라벨이 사라지고, KMeans가 k=2로 찾은 두 묶음이 "
             "파선 다각형으로 감싸진 상태. 지도 상태에서 클래스 B였던 그 삼각형이 여기서는 "
             "왼쪽 아래 묶음 안에 들어가 있다.",
             draw_unsupervised),
        ],
        note=NOTE,
        math={"kind": "diagram", "fixture": {}, "claims": []},
        w=6.4, h=4.8, seed="n/a")
