#!/usr/bin/env python3
"""VIZ 5 — gmm-vs-hdbscan-schema (12.4 GMM predict_proba vs HDBSCAN strength).

난점: 두 방법이 같은 단어 'probability'를 쓰지만 표본공간·의미가 다르다는 점.
     GMM predict_proba = 모든 컴포넌트에 대한 사후분포 벡터(합=1),
     HDBSCAN = 배정 라벨(>=0 or -1) + 해당 군집 소속 강도(strength) 스칼라(noise=0).
표현: 좌/우 스키마 카드 2장 + 상태별 구체 예시 행 + ASCII JSON. 다이어그램(canvas+table/box).
출처: https://scikit-learn.org/stable/modules/generated/sklearn.cluster.HDBSCAN.html
"""
import sys
from pathlib import Path

sys.path.insert(0, "/Users/hobongs/Desktop/SsenbAI/_workspace/content/ml/clustering/visualizations/src")
import clusterviz as cv

OUT = Path("/Users/hobongs/Desktop/SsenbAI/_workspace/content/ml/clustering/visualizations/frames/gmm-vs-hdbscan-schema")

# 상태별 구체 예시
EX = {
    "clustered": {"gmm": ["0.82", "0.18"], "label": "0", "strength": "0.90"},
    "boundary":  {"gmm": ["0.55", "0.45"], "label": "1", "strength": "0.33"},
    "noise":     {"gmm": ["0.51", "0.49"], "label": "-1", "strength": "0.00"},
}


def render(state):
    ex = EX[state]
    fig, ax = cv.canvas()
    cv.title(ax, "GMM predict_proba  vs  HDBSCAN label+strength")

    # 상태 배지
    cv.box(ax, 40.5, 84.0, 19, 5.6, f"state: {state.upper()}", face=cv.CANVAS,
           edge=cv.INK, fs=13)

    # ---- 좌 카드: GMM ----
    cv.box(ax, 6, 40, 41, 40, face=cv.CANVAS, edge=cv.PRIMARY, lw=2.8)
    cv.note(ax, 26.5, 75.5, "GMM  predict_proba", cv.PRIMARY, 15, ha="center")
    cv.note(ax, 26.5, 70.5, "posterior over ALL components", cv.MUTED, 11.5, ha="center")
    cv.table(ax, 14.5, 64.0, ["p0", "p1"], [ex["gmm"]], col_w=[12, 12], row_h=6.0, fs=14,
             cell_style={(0, 0): (cv.PRIMARY_FILL, cv.PRIMARY, cv.INK, "bold"),
                         (0, 1): (cv.PRIMARY_FILL, cv.PRIMARY, cv.INK, "bold")})
    total = float(ex["gmm"][0]) + float(ex["gmm"][1])
    cv.note(ax, 26.5, 47.5, r"$\sum p_i = %.2f$" % total, cv.INK, 14, ha="center")
    cv.note(ax, 26.5, 43.0, "row vector, sums to 1", cv.MUTED, 11.5, ha="center")

    # ---- 우 카드: HDBSCAN ----
    cv.box(ax, 53, 40, 41, 40, face=cv.CANVAS, edge=cv.ORANGE, lw=2.8)
    cv.note(ax, 73.5, 75.5, "HDBSCAN", cv.ORANGE, 15, ha="center")
    cv.note(ax, 73.5, 70.5, "label (>=0 or -1) + strength", cv.MUTED, 11.5, ha="center")
    is_noise = state == "noise"
    lab_style = (cv.ORANGE_FILL, cv.ORANGE, cv.INK, "bold")
    str_style = (cv.ORANGE_FILL, cv.ORANGE, cv.INK, "bold")
    cv.table(ax, 60.0, 64.0, ["label", "strength"], [[ex["label"], ex["strength"]]],
             col_w=[13, 15], row_h=6.0, fs=14,
             cell_style={(0, 0): lab_style, (0, 1): str_style})
    if is_noise:
        cv.note(ax, 73.5, 47.5, "label = -1  ->  noise", cv.ORANGE, 13, ha="center")
        cv.note(ax, 73.5, 43.0, "strength = 0 (no posterior)", cv.MUTED, 11.5, ha="center")
    else:
        cv.note(ax, 73.5, 47.5, "strength = membership to", cv.INK, 12.5, ha="center")
        cv.note(ax, 73.5, 43.0, "the assigned cluster", cv.MUTED, 11.5, ha="center")

    # 중앙 대비 표시
    cv.note(ax, 50, 60.0, "vs", cv.MUTED, 15, ha="center")

    # ---- ASCII JSON 예시 ----
    strength_cmp = ' (noise -> strength=0)' if is_noise else ''
    json_rows = [
        ("example row (ASCII JSON):", cv.INK, "bold"),
        ('{', cv.INK, "normal"),
        (f'  "gmm_predict_proba": [{ex["gmm"][0]}, {ex["gmm"][1]}],', cv.PRIMARY, "bold"),
        (f'  "hdbscan": {{"label": {ex["label"]}, "strength": {ex["strength"]}}}{strength_cmp}',
         cv.ORANGE, "bold"),
        ('}', cv.INK, "normal"),
    ]
    cv.textlines(ax, json_rows, x=8.0, y_top=33.0, dy=5.2, size=12.5)

    if is_noise:
        cv.note(ax, 8.0, 6.0,
                "no component posterior vector for noise; strength=0", cv.INK, 12, ha="left")
    else:
        cv.note(ax, 8.0, 6.0,
                "same word 'probability', different sample space + meaning",
                cv.MUTED, 12, ha="left")
    cv.save(fig, OUT, state)


if __name__ == "__main__":
    render("clustered")
    render("boundary")
    render("noise")
