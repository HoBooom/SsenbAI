#!/usr/bin/env python3
"""lift-gain-precision-anatomy — lift·gain·precision 분모 해부도 (V11-15, roc-pr-lift).

난점: top-k precision, gain, lift가 같은 count에서 계산되지만 분모가 서로 달라 값이
      다르다는 사실을 구분하지 못한다.
표현: 고정 cohort(100건·양성 20건) 10x10 격자에 top-k 선택 박스를 겹쳐 포착 TP를 표시하고,
      precision=TP/k, gain=TP/P, lift=rate/baseline 세 산식을 분자·분모·값 표로 연결.
출처: 일반적인 cumulative gains·lift 정의와 precision 정의.
자산 텍스트는 한국어 기본(DESIGN §3-1) — 영어 원문은 L(ko, en) 두 번째 인자로 보존.

고정: total=100, positives=20, baseline=0.20. (실습 ml-11-03-lift와 동일 계열)
상태: top-2(captured 1, rate 0.500, lift 2.50) / top-5(captured 2, rate 0.400,
      lift 2.00, 기본) / top-10(captured 3, rate 0.300, lift 1.50).
실행: tools/viz/.venv/bin/python lift-gain-precision-anatomy.py
"""
from tableframe import (CANVAS, FAINT, INK, MONO, MUTED, ORANGE, ORANGE_FILL,
                        PRIMARY, PRIMARY_FILL, SANS, L, Path, Rectangle, canvas,
                        note, save, table, title)

OUT = Path(__file__).resolve().parent.parent / "frames" / "lift-gain-precision-anatomy"


# 상위 10칸(row 0) 중 양성 위치: col 0,3,7 -> 누적 포착 1(top2)/2(top5)/3(top10)
TOP_POS = {0, 3, 7}
# 나머지 17개 양성(row 1..9)
REST_POS = {(1, 2), (1, 6), (2, 0), (2, 4), (2, 8), (3, 3), (3, 7), (4, 1),
            (4, 5), (5, 2), (5, 9), (6, 4), (6, 8), (7, 1), (7, 6), (8, 3),
            (9, 7)}

STATES = {
    "top-2": dict(k=2, cap=1, rate="0.500", prec="0.500", gain="0.050",
                  lift="2.50"),
    "top-5": dict(k=5, cap=2, rate="0.400", prec="0.400", gain="0.100",
                  lift="2.00"),
    "top-10": dict(k=10, cap=3, rate="0.300", prec="0.300", gain="0.150",
                   lift="1.50"),
}
ORDER = ["top-2", "top-5", "top-10"]

GX0, GY0, CW, CH = 7.0, 70.0, 2.6, 4.15   # 좌상단, 셀 크기


def is_pos(r, c):
    if r == 0:
        return c in TOP_POS
    return (r, c) in REST_POS


def grid(ax, k):
    for r in range(10):
        for c in range(10):
            x = GX0 + c * CW
            y = GY0 - r * CH
            pos = is_pos(r, c)
            captured = pos and r == 0 and c < k
            if captured:
                face, edge, lw = ORANGE, ORANGE, 2.0
            elif pos:
                face, edge, lw = PRIMARY_FILL, PRIMARY, 1.6
            else:
                face, edge, lw = CANVAS, FAINT, 1.0
            ax.add_patch(Rectangle((x, y), CW * 0.86, CH * 0.86, facecolor=face,
                                   edgecolor=edge, linewidth=lw, zorder=3,
                                   joinstyle="miter"))
    # top-k 선택 박스(상위 row 0의 첫 k칸)
    ax.add_patch(Rectangle((GX0 - 0.7, GY0 - 0.7), k * CW + 0.4, CH * 0.86 + 1.4,
                           facecolor="none", edgecolor=ORANGE, linewidth=3.0,
                           zorder=5, joinstyle="miter"))
    ax.text(GX0 + k * CW / 2, GY0 + 6.8, L("top-%d 선택", "top-%d selected") % k,
            ha="center",
            va="center", fontsize=12, color=ORANGE, fontfamily=SANS,
            fontweight="bold", zorder=6)
    # 범례
    ly = GY0 - 10 * CH - 2.0
    ax.add_patch(Rectangle((GX0, ly), CW * 0.86, CH * 0.86, facecolor=ORANGE,
                           edgecolor=ORANGE, linewidth=1.6, zorder=3))
    ax.text(GX0 + CW + 0.5, ly + CH * 0.4,
            L("포착한 양성 (top-k 안의 TP)", "captured positive (TP in top-k)"),
            ha="left", va="center", fontsize=11, color=INK, fontfamily=MONO,
            zorder=4)
    ax.add_patch(Rectangle((GX0, ly - 5.0), CW * 0.86, CH * 0.86,
                           facecolor=PRIMARY_FILL, edgecolor=PRIMARY,
                           linewidth=1.6, zorder=3))
    ax.text(GX0 + CW + 0.5, ly - 5.0 + CH * 0.4,
            L("top-k 밖의 양성  (전체 양성 = 20)",
              "positive outside top-k  (total positives = 20)"), ha="left",
            va="center", fontsize=11, color=INK, fontfamily=MONO, zorder=4)
    ax.text(GX0, ly - 11.0, L("cohort = 100   양성 = 20   기준선 = 0.20",
                              "cohort = 100   positives = 20   baseline = 0.20"),
            ha="left", va="center", fontsize=12, color=MUTED, fontfamily=MONO,
            fontweight="bold", zorder=4)


def formula_card(ax, x, y, w, name, expr, val, color):
    ax.add_patch(Rectangle((x, y), w, 9.5, facecolor=CANVAS, edgecolor=color,
                           linewidth=2.4, zorder=2, joinstyle="miter"))
    ax.text(x + 2.0, y + 6.6, name, ha="left", va="center", fontsize=12.5,
            color=color, fontfamily=SANS, fontweight="bold", zorder=3)
    ax.text(x + 2.0, y + 2.6, expr, ha="left", va="center", fontsize=13,
            color=INK, fontfamily=MONO, fontweight="bold", zorder=3)
    ax.text(x + w - 2.0, y + 4.7, f"= {val}", ha="right", va="center",
            fontsize=15, color=color, fontfamily=MONO, fontweight="bold",
            zorder=3)


def draw(state):
    st = STATES[state]
    fig, ax = canvas()
    title(ax, L("같은 건수, 세 개의 분모 -- 세 개의 다른 값",
                "same counts, three denominators -- three different values"))

    grid(ax, st["k"])

    cap, k = st["cap"], st["k"]
    xC, wC = 52.0, 44.0
    formula_card(ax, xC, 70.0, wC, L("top-k 정밀도 = TP / k", "top-k precision = TP / k"),
                 f"{cap} / {k}", st["prec"], PRIMARY)
    formula_card(ax, xC, 57.5, wC, L("gain = TP / 전체 양성", "gain = TP / total positives"),
                 f"{cap} / 20", st["gain"], ORANGE)
    formula_card(ax, xC, 45.0, wC, L("lift = 비율 / 기준선", "lift = rate / baseline"),
                 f"{st['rate']} / 0.20", st["lift"], INK)

    header = [L("지표", "metric"), L("분자", "numerator"), L("분모", "denominator"),
              L("값", "value")]
    rows = [
        [L("정밀도", "precision"), str(cap), str(k), st["prec"]],
        ["gain", str(cap), "20", st["gain"]],
        ["lift", st["rate"], "0.20", st["lift"]],
    ]
    cell_style = {
        (0, 3): (PRIMARY_FILL, PRIMARY, INK, "bold"),
        (1, 3): (ORANGE_FILL, ORANGE, INK, "bold"),
        (2, 3): ("#eef0f3", INK, INK, "bold"),
    }
    table(ax, 52.0, 34.0, header, rows, [12.0, 11.0, 13.0, 10.0], row_h=5.0,
          fs=12, cell_style=cell_style)

    note(ax, 52.0, 9.0,
         L("TP와 k는 같지만 /k, /20, /기준선이 서로 다른 값을 만듭니다",
           "same TP and k -- but /k, /20, /baseline give different values"),
         INK, 12.5)

    save(fig, OUT, state)


for s in ORDER:
    draw(s)
