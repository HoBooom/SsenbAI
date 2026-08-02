#!/usr/bin/env python3
"""raw-label-to-neutral-registry — 12.6 원시 라벨 -> 중립 프로필 레지스트리 변환.

난점: 학습자는 KMeans 정수 라벨(cluster 0/1/2)이나 해시 순서를 "고객 가치/우선순위"로
      읽는다. 실제로는 라벨은 임의 정수이고, 프로필 id 는 원시단위 centroid 서명 문자열의
      해시 접두일 뿐이다. centroid 가 바뀌면 새 프로필 버전이 되어야 한다.
표현: raw label -> raw-unit centroid 서명 문자열 -> SHA-256 접두(8 hex) ->
      support/spread 증거 -> human-description(빈칸, 검수 대기) 파이프라인 카드.
      하단 레지스트리 표에 3개 프로필을 나열하고 상태마다 한 프로필을 강조한다.
출처: https://scikit-learn.org/stable/modules/generated/sklearn.cluster.KMeans.html
"""
import sys
from pathlib import Path

SRC = "/Users/hobongs/Desktop/SsenbAI/_workspace/content/ml/clustering/visualizations/src"
if SRC not in sys.path:
    sys.path.insert(0, SRC)
import clusterviz as cv  # noqa: E402

OUT = Path(SRC).parent / "frames" / "raw-label-to-neutral-registry"

# 프로필: state -> (raw_label, hash8, support, centroid[recency,freq,monetary_gbp])
PROFILES = {
    "p-9cf78ad3": ("2", "9cf78ad3", 5, [564.4, 2.0, 2263.25]),
    "p-f037864d": ("0", "f037864d", 4, [21.75, 18.75, 6926.92]),
    "p-fb6189f8": ("1", "fb6189f8", 6, [155.33, 2.33, 402.54]),
}
ORDER = ["p-9cf78ad3", "p-f037864d", "p-fb6189f8"]


def sig(centroid):
    r, f, m = centroid
    return "R%.2f|F%.2f|M%.2f" % (r, f, m)


def render(state):
    raw_label, hash8, support, centroid = PROFILES[state]
    fig, ax = cv.canvas()
    cv.title(ax, "Raw label to neutral profile registry: hash is not a rank", y=94)

    # --- pipeline cards (top) ---
    cy = 62.0
    ch = 15.0
    cards = [
        ("raw label", "cluster_" + raw_label, "(arbitrary int)"),
        ("centroid signature", sig(centroid), "raw units R/F/M"),
        ("SHA-256 prefix", hash8, "profile id (8 hex)"),
        ("evidence", "support=" + str(support), "spread pending"),
        ("human-description", "[ empty ]", "pending review"),
    ]
    cw = 16.5
    gap = 2.6
    total = len(cards) * cw + (len(cards) - 1) * gap
    x0 = (100 - total) / 2
    for i, (head, val, sub) in enumerate(cards):
        x = x0 + i * (cw + gap)
        hl = (head in ("centroid signature", "SHA-256 prefix", "evidence"))
        face = cv.PRIMARY_FILL if hl else cv.CANVAS
        edge = cv.PRIMARY if hl else cv.INK
        cv.box(ax, x, cy, cw, ch, face=face, edge=edge, lw=2.6)
        cv.note(ax, x + cw / 2, cy + ch - 3.2, head, color=cv.MUTED, size=9.5,
                ha="center", family=cv.MONO)
        cv.note(ax, x + cw / 2, cy + ch / 2 - 0.5, val,
                color=(cv.PRIMARY if hl else cv.INK), size=10, ha="center",
                family=cv.MONO)
        cv.note(ax, x + cw / 2, cy + 2.6, sub, color=cv.MUTED, size=8.5,
                ha="center", family=cv.MONO)
        if i < len(cards) - 1:
            cv.arrow(ax, (x + cw, cy + ch / 2), (x + cw + gap, cy + ch / 2),
                     color=cv.INK, lw=2.2, ms=12)

    cv.note(ax, 50, 82,
            "profile_" + hash8 + ":  centroid [recency, frequency, monetary_gbp] = "
            + "[%.2f, %.2f, %.2f]" % (centroid[0], centroid[1], centroid[2]),
            color=cv.PRIMARY, size=12, ha="center", family=cv.MONO)

    # --- registry table (bottom) ---
    header = ["profile_id", "raw_label", "support", "recency", "frequency", "monetary_gbp"]
    rows = []
    active_idx = ORDER.index(state)
    for pid in ORDER:
        rl, h8, sup, c = PROFILES[pid]
        rows.append([h8, "cluster_" + rl, str(sup),
                     "%.2f" % c[0], "%.2f" % c[1], "%.2f" % c[2]])
    col_w = [16, 15, 12, 14, 14, 17]  # sum 88
    cell_style = {}
    for j in range(len(header)):
        cell_style[(active_idx, j)] = (cv.PRIMARY_FILL, cv.PRIMARY, cv.PRIMARY, "bold")
    cv.table(ax, 6, 38, header, rows, col_w, row_h=5.6, fs=11.5,
             cell_style=cell_style, label="cluster registry (order is not priority)")

    cv.note(ax, 50, 6.5,
            "hash order and raw label are NOT customer value / priority;",
            color=cv.ORANGE, size=11.5, ha="center", family=cv.MONO)
    cv.note(ax, 50, 3.3,
            "centroid change => new profile version   |   source: scikit-learn KMeans",
            color=cv.MUTED, size=10, ha="center", family=cv.MONO)

    cv.save(fig, OUT, state)


for st in ORDER:
    render(st)
