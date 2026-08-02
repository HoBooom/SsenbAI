#!/usr/bin/env python3
"""14장 이상탐지 — 전체 31개 DESIGN v3.1 HTML 렌더 + index 생성.

v2 frames 원본은 ``render_all.v2-frames.py.bak``과 기존 ``frames/``에 보존합니다.
fixture·seed·상태 수·상태 순서는 동결하고, SVG와 한국어 UI로만 이관합니다.
실행: tools/viz/.venv/bin/python render_all.py
"""
import json
from pathlib import Path
import numpy as np
from sklearn.ensemble import IsolationForest
from sklearn.neighbors import LocalOutlierFactor, NearestNeighbors
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import OneClassSVM
from _common import (blank_ax, chart_fig, save, box, arrow, write_interactive, tr, CANVAS, INK, PRIMARY,
                     PRIMARY_FILL, ORANGE, ORANGE_FILL, GREEN, GREEN_FILL, RED,
                     RED_FILL, MUTED, FAINT)
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, FancyArrowPatch

ITEMS = []
def reg(viz_id, title, section, states):
    title = tr(title)
    write_interactive(viz_id, title, section, states)
    ITEMS.append({
        "id": viz_id,
        "title": title,
        "type": "interactive",
        "bound_section": section,
        "asset": f"{viz_id}.html",
        "sandbox": {
            "iframe_attrs": "allow-scripts",
            "csp": "default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'",
            "max_height_px": 820,
        },
        "design_tokens": "inherit",
    })

def savechart(fig, vid, state):
    save(fig, vid, state)

# ==================================================== 14.1 defining-anomalies
def da_v1():
    vid = "defining-anomalies-v1"
    nodes = ["sensor\nevent", "context\n(mode)", "anomaly\nscore", "rule", "human\nreview", "fault\nlabel"]
    for state, (mode, limit, alert) in [("high-load", ("high-load", 80, False)), ("low-load", ("low-load", 55, False))]:
        # same torque=65, score fixed; low-load -> alert, high-load -> normal
        alert = 65 > limit
        fig, ax = blank_ax("Definition chain: same score, context decides the alert")
        x = 0.4
        for i, n in enumerate(nodes):
            if i == 1:
                txt = f"context\n{mode}"; face = ORANGE_FILL; edge = ORANGE; tcol = ORANGE
            elif i == 3:
                txt = "rule\nALERT" if alert else "rule\nno alert"
                face = RED_FILL if alert else GREEN_FILL; edge = RED if alert else GREEN; tcol = RED if alert else GREEN
            elif i == 5:
                txt = "fault\nunconfirmed"; face = CANVAS; edge = FAINT; tcol = MUTED
            else:
                txt = n; face = PRIMARY_FILL; edge = PRIMARY; tcol = PRIMARY
            box(ax, x, 3.6, 1.75, 1.3, txt, face=face, edge=edge, tcol=tcol, fs=12)
            if i < len(nodes) - 1:
                arrow(ax, x + 1.75, 4.25, x + 2.0, 4.25, color=MUTED, lw=2.2)
            x += 2.0
        ax.text(6.4, 2.4, f"machine A  |  torque = 65  |  score = 0.71  |  {mode} limit = {limit}",
                ha="center", fontsize=15, color=INK, fontweight="bold")
        ax.text(6.4, 1.5, ("ALERT: torque 65 > limit " + str(limit)) if alert else ("no alert: torque 65 <= limit " + str(limit)),
                ha="center", fontsize=16, color=(RED if alert else GREEN), fontweight="bold")
        ax.text(6.4, 0.7, "same score is or is not an investigation target depending on context and policy",
                ha="center", fontsize=13, color=MUTED, fontweight="bold")
        save(fig, vid, state)
    reg(vid, "rare에서 action까지의 정의 사슬", "defining-anomalies", [
        ("high-load", "high-load mode", "고부하 모드에서는 같은 torque 65가 정상 상한 아래라 alert가 아닌 상태"),
        ("low-load", "low-load mode", "저부하 모드에서는 같은 torque 65가 상한을 넘어 alert가 되는 상태")])

def da_v2():
    vid = "defining-anomalies-v2"
    t = np.arange(60)
    base = 50 + 4 * np.sin(t / 6.0)
    point = base.copy(); point[30] = 92
    mode = base.copy(); night = (t >= 35) & (t < 50); mode[night] = 30 + 2 * np.sin(t[night])
    mode_pt = mode.copy(); mode_pt[42] = 46  # normal-looking value but abnormal in night mode
    coll = base.copy(); coll[38:52] += np.linspace(0, 16, 14)
    panels = [("point anomaly", point, [30]), ("contextual anomaly", mode_pt, [42]), ("collective anomaly", coll, list(range(38, 52)))]
    for state, active in [("point", 0), ("contextual", 1), ("collective", 2)]:
        fig = chart_fig()
        for i, (ttl, series, hi) in enumerate(panels):
            ax = fig.add_axes([0.06 + i * 0.315, 0.14, 0.27, 0.66])
            on = (i == active)
            ax.plot(t, series, color=(PRIMARY if on else FAINT), lw=2.2 if on else 1.4)
            if i == 1:
                ax.axvspan(35, 50, color=ORANGE_FILL, alpha=0.5 if on else 0.2)
            ax.scatter(hi, series[hi], color=(RED if on else MUTED), s=28 if on else 12, zorder=5)
            ax.axhline(70, color=MUTED, ls="--", lw=1.0)
            ax.set_title(ttl, fontsize=13, color=(INK if on else MUTED), fontweight="bold")
            ax.set_xticks([]); ax.set_yticks([]); ax.set_ylim(20, 100)
        fig.text(0.5, 0.9, "Three anomaly types on a 60-min sensor axis (dashed = point threshold 70)",
                 ha="center", fontsize=16, color=INK, fontweight="bold")
        savechart(fig, vid, state)
    reg(vid, "세 종류 anomaly의 센서 타임라인", "defining-anomalies", [
        ("point", "point", "한 시점 값이 크게 튀는 point anomaly를 강조한 상태"),
        ("contextual", "contextual", "야간 mode에서는 보통값도 이상인 contextual anomaly를 강조한 상태"),
        ("collective", "collective", "개별 점 threshold를 넘지 않는 완만한 연속 상승(collective)을 강조한 상태")])

def da_v3():
    vid = "defining-anomalies-v3"
    rng = np.random.default_rng(1)
    t = np.arange(20)
    score = np.array([0.1, 0.2, 0.85, 0.9, 0.88, 0.3, 0.2, 0.1, 0.15, 0.92,
                      0.95, 0.4, 0.2, 0.1, 0.12, 0.9, 0.93, 0.91, 0.2, 0.1])
    thr = 0.8
    for state, cooldown in [("cooldown2", 2), ("cooldown4", 4)]:
        hits = [i for i in range(20) if score[i] >= thr]
        episodes = []; last = -99
        for h in hits:
            if h - last >= cooldown:
                episodes.append(h); last = h
        fig = chart_fig(); ax = fig.add_axes([0.08, 0.14, 0.88, 0.7])
        ax.bar(t, score, color=[RED if s >= thr else PRIMARY_FILL for s in score], edgecolor=PRIMARY, linewidth=0.6)
        ax.axhline(thr, color=INK, ls="--", lw=1.8)
        ax.text(0.2, thr + 0.02, f"threshold = {thr}", fontsize=12, color=INK, fontweight="bold")
        for e in episodes:
            ax.annotate("episode", (e, score[e]), textcoords="offset points", xytext=(0, 12),
                        ha="center", fontsize=11, color=GREEN, fontweight="bold")
            ax.scatter([e], [score[e]], marker="v", color=GREEN, s=80, zorder=6)
        ax.set_xlabel("minute", fontsize=13); ax.set_ylabel("anomaly score", fontsize=13); ax.set_ylim(0, 1.05)
        ax.set_title(f"Raw hits -> episode aggregation (cooldown = {cooldown} min)", fontsize=16, color=INK, fontweight="bold")
        ax.spines[["top", "right"]].set_visible(False)
        fig.text(0.5, 0.92, f"raw hits = {len(hits)}   emitted episodes = {len(episodes)}",
                 ha="center", fontsize=14, color=MUTED, fontweight="bold")
        savechart(fig, vid, state)
    reg(vid, "원시 센서에서 alert episode까지", "defining-anomalies", [
        ("cooldown2", "cooldown 2min", "짧은 cooldown에서 연속 hit가 더 많은 episode로 나뉜 상태"),
        ("cooldown4", "cooldown 4min", "긴 cooldown에서 연속 hit가 더 적은 episode로 묶인 상태")])

def da_v4():
    vid = "defining-anomalies-v4"
    feats = {"torque": ("Nm", "at event time", "OK to use"),
             "tool_wear": ("min", "cumulative to event", "OK to use"),
             "machine_failure": ("0/1", "AFTER outcome", "LEAK - exclude")}
    for state, key in [("torque", "torque"), ("tool_wear", "tool_wear"), ("machine_failure", "machine_failure")]:
        unit, avail, note = feats[key]
        fig, ax = blank_ax("AI4I 2020 provenance card (synthetic)")
        # fixed metadata block
        for i, (k, v) in enumerate([("rows", "10,000"), ("model features", "6"), ("DOI", "10.24432/C5HS5C"),
                                    ("license", "CC BY 4.0"), ("origin", "SYNTHETIC (not real assets)")]):
            box(ax, 0.8, 5.2 - i * 0.72, 5.2, 0.6, f"{k}:  {v}", face=CANVAS, edge=FAINT, tcol=INK, fs=13, bold=False)
        # selected feature detail
        leak = note.startswith("LEAK")
        box(ax, 6.6, 5.2, 4.6, 0.7, f"feature: {key}", face=PRIMARY_FILL, edge=PRIMARY, tcol=PRIMARY, fs=15)
        for i, (k, v) in enumerate([("unit", unit), ("availability", avail), ("serving use", note)]):
            col = RED if (k == "serving use" and leak) else INK
            box(ax, 6.6, 4.3 - i * 0.85, 4.6, 0.7, f"{k}: {v}",
                face=(RED_FILL if (k == 'serving use' and leak) else CANVAS),
                edge=(RED if (k == 'serving use' and leak) else FAINT), tcol=col, fs=13, bold=(k == "serving use"))
        ax.text(6.4, 0.7, "public license does not equal fitness for real asset decisions",
                ha="center", fontsize=13, color=MUTED, fontweight="bold")
        save(fig, vid, state)
    reg(vid, "AI4I 합성 생성 맥락 카드", "defining-anomalies", [
        ("torque", "torque", "이벤트 시점에 쓸 수 있는 torque 특징의 단위·가용성을 편 상태"),
        ("tool_wear", "tool_wear", "누적 tool_wear 특징의 가용 시점을 편 상태"),
        ("machine_failure", "machine_failure", "결과 이후에만 생기는 target을 누수로 표시해 제외하는 상태")])

def da_v5():
    vid = "defining-anomalies-v5"
    events = [(7, "maintenance", ORANGE), (14, "sensor swap", PRIMARY), (21, "incident", RED)]
    for state, (tstart, tend) in [("window-clean", (1, 6)), ("window-overlap-incident", (18, 26))]:
        fig = chart_fig(); ax = fig.add_axes([0.06, 0.2, 0.9, 0.62])
        ax.plot([0, 30], [1, 1], color=FAINT, lw=2)
        for d, name, col in events:
            ax.axvline(d, color=col, lw=2.4, ymin=0.35, ymax=0.65)
            ax.text(d, 1.28, name, ha="center", fontsize=12, color=col, fontweight="bold")
        overlap = tstart <= 21 <= tend
        ax.add_patch(Rectangle((tstart, 0.7), tend - tstart, 0.6, facecolor=(RED_FILL if overlap else GREEN_FILL),
                     edgecolor=(RED if overlap else GREEN), lw=2.2))
        ax.text((tstart + tend) / 2, 0.55, "train window", ha="center", fontsize=13,
                color=(RED if overlap else GREEN), fontweight="bold")
        ax.set_xlim(0, 30); ax.set_ylim(0.3, 1.5); ax.set_yticks([]); ax.set_xlabel("day", fontsize=13)
        ax.spines[["top", "right", "left"]].set_visible(False)
        ax.set_title("Normal-training-window contamination map (30-day timeline)", fontsize=16, color=INK, fontweight="bold")
        fig.text(0.5, 0.9, ("incident inside train window -> boundary may absorb it as normal" if overlap
                            else "train window avoids known incident"),
                 ha="center", fontsize=14, color=(RED if overlap else GREEN), fontweight="bold")
        savechart(fig, vid, state)
    reg(vid, "정상 학습창 오염 지도", "defining-anomalies", [
        ("window-clean", "clean window", "train window가 known incident을 피한 상태"),
        ("window-overlap-incident", "incident overlap", "train window가 incident 구간과 겹쳐 이상을 정상으로 흡수할 위험 상태")])

# ==================================================== 14.2 isolation-forest
def if_v1():
    vid = "isolation-forest-v1"
    rng = np.random.default_rng(7)
    cluster = rng.normal(5, 0.7, size=(18, 2)) + np.array([3.5, 3.0])
    outlier = np.array([[10.5, 6.2]])
    pts = np.vstack([cluster, outlier])
    cuts_out = [("v", 9.3), ("h", 5.6)]  # 2 cuts isolate the outlier region -> but outlier isolated at 1
    cuts_in = [("v", 8.2), ("h", 6.4), ("v", 8.9), ("h", 7.1), ("v", 8.6)]
    for state, (target, cuts, path) in [("outlier", (outlier[0], [("v", 9.6)], 1)),
                                        ("inlier", (cluster[0], cuts_in, 5))]:
        fig = chart_fig(); ax = fig.add_axes([0.08, 0.12, 0.6, 0.76])
        ax.scatter(pts[:-1, 0], pts[:-1, 1], s=55, facecolor=PRIMARY_FILL, edgecolor=PRIMARY)
        ax.scatter([outlier[0, 0]], [outlier[0, 1]], s=90, marker="D", facecolor=ORANGE_FILL, edgecolor=ORANGE)
        for kind, v in cuts:
            if kind == "v":
                ax.axvline(v, color=MUTED, lw=1.4, ls="--")
            else:
                ax.axhline(v, color=MUTED, lw=1.4, ls="--")
        ax.scatter([target[0]], [target[1]], s=180, facecolor="none", edgecolor=RED, lw=2.6, zorder=6)
        ax.set_xlim(2, 12); ax.set_ylim(1, 9); ax.set_xticks([]); ax.set_yticks([])
        ax.set_title("Random cuts isolate a point", fontsize=16, color=INK, fontweight="bold")
        ax2 = fig.add_axes([0.72, 0.12, 0.25, 0.76]); ax2.axis("off")
        ax2.text(0, 0.9, "isolation path", fontsize=15, color=INK, fontweight="bold", transform=ax2.transAxes)
        ax2.text(0, 0.75, f"target: {'outlier' if path == 1 else 'inlier'}", fontsize=13,
                 color=(ORANGE if path == 1 else PRIMARY), fontweight="bold", transform=ax2.transAxes)
        ax2.text(0, 0.6, f"cuts to isolate = {path}", fontsize=14, color=RED, fontweight="bold", transform=ax2.transAxes)
        ax2.text(0, 0.42, "outlier: few cuts\ninlier: many cuts", fontsize=12, color=MUTED, transform=ax2.transAxes)
        savechart(fig, vid, state)
    reg(vid, "2D 점을 고립시키는 무작위 cut", "isolation-forest", [
        ("outlier", "outlier (short path)", "외곽 점이 한 번의 cut으로 고립되는 짧은 path 상태"),
        ("inlier", "inlier (long path)", "밀집 점이 여러 cut 뒤에야 고립되는 긴 path 상태")])

def if_v2():
    vid = "isolation-forest-v2"
    X = np.array([[0.0], [0.1], [-0.1], [0.2], [-0.2], [0.05], [-0.05], [3.0]])
    probes = np.array([[0.0], [0.18], [3.0]])
    model = IsolationForest(n_estimators=5, max_samples=8, contamination=0.125, random_state=2, n_jobs=1).fit(X)
    depths = []
    for tree in model.estimators_:
        p = tree.decision_path(probes)
        depths.append(np.asarray(p.sum(axis=1)).ravel().astype(int) - 1)
    dm = np.vstack(depths)  # 5x3
    names = ["center 0.0", "edge 0.18", "outlier 3.0"]
    for state, col in [("probe-center", 0), ("probe-edge", 1), ("probe-outlier", 2)]:
        fig, ax = blank_ax("Path ledger: 3 probes x 5 trees, then mean")
        for r in range(5):
            for c in range(3):
                hot = c == col
                box(ax, 3.2 + c * 2.0, 5.0 - r * 0.62, 1.8, 0.5, str(int(dm[r, c])),
                    face=(PRIMARY_FILL if hot else CANVAS), edge=(PRIMARY if hot else FAINT),
                    tcol=(PRIMARY if hot else MUTED), fs=13)
        for c in range(3):
            ax.text(3.2 + c * 2.0 + 0.9, 5.75, names[c], ha="center", fontsize=11,
                    color=(PRIMARY if c == col else MUTED), fontweight="bold")
        for r in range(5):
            ax.text(3.0, 5.0 - r * 0.62 + 0.25, f"tree{r+1}", ha="right", va="center", fontsize=10, color=MUTED)
        means = dm.mean(0)
        ax.text(6.4, 1.35, f"mean path lengths = [{means[0]:.1f}, {means[1]:.1f}, {means[2]:.1f}]",
                ha="center", fontsize=15, color=INK, fontweight="bold")
        ax.text(6.4, 0.7, "outlier probe 3.0 has the shortest path in every tree",
                ha="center", fontsize=13, color=ORANGE, fontweight="bold")
        save(fig, vid, state)
    reg(vid, "tree 다섯 개의 path ledger", "isolation-forest", [
        ("probe-center", "center probe", "중심 probe 0.0의 tree별 긴 path를 강조한 상태"),
        ("probe-edge", "edge probe", "경계 probe 0.18의 tree별 path를 강조한 상태"),
        ("probe-outlier", "outlier probe", "외곽 probe 3.0이 모든 tree에서 짧은 path를 갖는 상태")])

def if_v3():
    vid = "isolation-forest-v3"
    X = np.array([[0.0], [0.1], [-0.1], [0.2], [-0.2], [0.05], [-0.05], [3.0]])
    model = IsolationForest(n_estimators=8, max_samples=8, contamination=0.125, random_state=0, n_jobs=1).fit(X)
    raw = model.score_samples(X); dec = model.decision_function(X); off = model.offset_
    for state, idx in [("row-normal", 0), ("row-outlier", 7)]:
        fig, ax = blank_ax("score_samples -> (minus offset) -> decision_function")
        # two vertical axes
        ax.plot([3.5, 3.5], [1.2, 5.6], color=INK, lw=2); ax.text(3.5, 5.9, "raw score_samples", ha="center", fontsize=13, color=INK, fontweight="bold")
        ax.plot([8.8, 8.8], [1.2, 5.6], color=INK, lw=2); ax.text(8.8, 5.9, "decision_function", ha="center", fontsize=13, color=INK, fontweight="bold")
        rmin, rmax = raw.min(), raw.max()
        def yraw(v): return 1.4 + (v - rmin) / (rmax - rmin) * 4.0
        dmin, dmax = dec.min(), dec.max()
        def ydec(v): return 1.4 + (v - dmin) / (dmax - dmin) * 4.0
        for i in range(len(X)):
            hot = i == idx
            ax.scatter([3.5], [yraw(raw[i])], color=(RED if hot else FAINT), s=70 if hot else 30, zorder=5)
            ax.scatter([8.8], [ydec(dec[i])], color=(RED if hot else FAINT), s=70 if hot else 30, zorder=5)
        ax.axhline(ydec(0), xmin=0.62, xmax=0.74, color=GREEN, lw=2)
        ax.text(9.1, ydec(0), "decision = 0", fontsize=11, color=GREEN, fontweight="bold", va="center")
        arrow(ax, 4.2, yraw(raw[idx]), 8.1, ydec(dec[idx]), color=RED, lw=2.2)
        lab = model.predict(X.reshape(-1, 1))[idx]
        ax.text(6.4, 0.7, f"x={X[idx,0]:.2f}  raw={raw[idx]:.3f}  offset={off:.3f}  decision={dec[idx]:.3f}  label={lab}",
                ha="center", fontsize=14, color=INK, fontweight="bold")
        save(fig, vid, state)
    reg(vid, "raw score에서 alert까지의 축 변환", "isolation-forest", [
        ("row-normal", "normal row", "정상 행의 높은 raw score가 decision 0 위에 놓인 상태"),
        ("row-outlier", "outlier row", "외곽 행의 낮은 raw score가 decision 0 아래(-1)로 내려간 상태")])

def if_v4():
    vid = "isolation-forest-v4"
    trees = np.array([10, 25, 50, 100, 200])
    jaccard = np.array([0.62, 0.78, 0.88, 0.93, 0.94])
    latency = np.array([1.0, 2.4, 4.7, 9.2, 18.1])
    for state, focus in [("stability", "top-20 Jaccard"), ("cost", "latency")]:
        fig = chart_fig(); ax = fig.add_axes([0.1, 0.14, 0.8, 0.72])
        on_j = focus.startswith("top")
        ax.plot(trees, jaccard, color=(PRIMARY if on_j else FAINT), marker="o", lw=2.8 if on_j else 1.6, ms=8, label="top-20 Jaccard")
        ax.set_ylabel("top-20 Jaccard", color=PRIMARY, fontsize=13); ax.set_ylim(0.5, 1.0)
        ax2 = ax.twinx()
        ax2.plot(trees, latency, color=(ORANGE if not on_j else FAINT), marker="s", ls="--", lw=2.8 if not on_j else 1.6, ms=8, label="latency")
        ax2.set_ylabel("latency (frozen units)", color=ORANGE, fontsize=13)
        ax.set_xlabel("n_estimators", fontsize=13)
        ax.axvline(100, color=INK, ls=":", lw=1.6); ax.text(102, 0.55, "plateau", fontsize=11, color=INK, fontweight="bold")
        ax.set_title(f"Rank stability plateaus, cost keeps rising (focus: {focus})", fontsize=15, color=INK, fontweight="bold")
        ax.spines[["top"]].set_visible(False); ax2.spines[["top"]].set_visible(False)
        savechart(fig, vid, state)
    reg(vid, "max_samples·tree 수와 rank 안정성", "isolation-forest", [
        ("stability", "focus stability", "tree 수에 따른 top-20 Jaccard 안정성이 plateau에 도달하는 상태"),
        ("cost", "focus cost", "같은 축에서 latency 비용이 계속 증가하는 상태")])

def if_v5():
    vid = "isolation-forest-v5"
    noise = [0, 10, 100]
    signal_ratio = {0: 0.98, 10: 0.61, 100: 0.18}
    prec = {0: 0.90, 10: 0.68, 100: 0.34}
    overlap = {0: 0.94, 10: 0.72, 100: 0.41}
    for state, n in [("noise0", 0), ("noise10", 10), ("noise100", 100)]:
        fig = chart_fig(); ax = fig.add_axes([0.1, 0.16, 0.8, 0.68])
        labels = ["signal-feature\nselection ratio", "precision@k", "top-k overlap"]
        vals = [signal_ratio[n], prec[n], overlap[n]]
        cols = [PRIMARY, GREEN, ORANGE]
        ax.bar(labels, vals, color=[PRIMARY_FILL, GREEN_FILL, ORANGE_FILL], edgecolor=cols, linewidth=1.6)
        for i, v in enumerate(vals):
            ax.text(i, v + 0.02, f"{v:.2f}", ha="center", fontsize=14, color=cols[i], fontweight="bold")
        ax.set_ylim(0, 1.05); ax.set_ylabel("value", fontsize=13)
        ax.set_title(f"Noise features dilute useful cuts  (noise dims = {n})", fontsize=16, color=INK, fontweight="bold")
        ax.spines[["top", "right"]].set_visible(False)
        savechart(fig, vid, state)
    reg(vid, "무관 특징이 path를 소비하는 과정", "isolation-forest", [
        ("noise0", "0 noise dims", "잡음 차원이 없을 때 신호 선택률·precision·overlap이 높은 상태"),
        ("noise10", "10 noise dims", "잡음 10차원에서 세 지표가 함께 떨어진 상태"),
        ("noise100", "100 noise dims", "잡음 100차원에서 무작위 split이 신호를 자주 놓치는 상태")])

# ==================================================== 14.3 lof-ocsvm-density
def lof_v1():
    vid = "lof-ocsvm-density-v1"
    rng = np.random.default_rng(4)
    dense = rng.normal(0, 0.35, size=(15, 2)) + np.array([3.0, 3.5])
    sparse = rng.normal(0, 1.1, size=(12, 2)) + np.array([8.5, 3.5])
    local_out = np.array([[4.4, 4.6]])   # near dense but isolated
    far_norm = np.array([[8.5, 3.5]])    # center of sparse cluster
    pts = np.vstack([dense, sparse, local_out])
    lof = LocalOutlierFactor(n_neighbors=5)
    lof.fit_predict(pts)
    nof = -lof.negative_outlier_factor_
    for state, (target, name) in [("probe-local-outlier", (local_out[0], "local outlier")),
                                  ("probe-far-normal", (far_norm[0], "far normal"))]:
        fig = chart_fig(); ax = fig.add_axes([0.08, 0.12, 0.62, 0.76])
        ax.scatter(dense[:, 0], dense[:, 1], s=45, facecolor=PRIMARY_FILL, edgecolor=PRIMARY, label="dense")
        ax.scatter(sparse[:, 0], sparse[:, 1], s=45, facecolor=ORANGE_FILL, edgecolor=ORANGE, label="sparse")
        ax.scatter([local_out[0, 0]], [local_out[0, 1]], s=80, marker="D", facecolor=RED_FILL, edgecolor=RED)
        ax.scatter([target[0]], [target[1]], s=200, facecolor="none", edgecolor=RED, lw=2.6, zorder=6)
        ax.set_xlim(1, 12); ax.set_ylim(0.5, 6.5); ax.set_xticks([]); ax.set_yticks([]); ax.legend(fontsize=11, loc="upper left")
        ax.set_title("Local density vs global distance", fontsize=16, color=INK, fontweight="bold")
        # LOF value of target
        di = np.argmin(np.linalg.norm(pts - target, axis=1))
        ax2 = fig.add_axes([0.73, 0.12, 0.24, 0.76]); ax2.axis("off")
        ax2.text(0, 0.9, "probe", fontsize=15, color=INK, fontweight="bold", transform=ax2.transAxes)
        ax2.text(0, 0.74, name, fontsize=13, color=(RED if name == "local outlier" else ORANGE), fontweight="bold", transform=ax2.transAxes)
        ax2.text(0, 0.56, f"LOF = {nof[di]:.2f}", fontsize=16, color=RED, fontweight="bold", transform=ax2.transAxes)
        ax2.text(0, 0.36, "LOF ~ 1: like\nneighbors\nLOF >> 1: sparser\nthan neighbors", fontsize=11, color=MUTED, transform=ax2.transAxes)
        savechart(fig, vid, state)
    reg(vid, "두 밀도 cluster와 local outlier", "lof-ocsvm-density", [
        ("probe-local-outlier", "local outlier", "조밀한 무리 옆에서 이웃 대비 성긴 점의 LOF가 큰 상태"),
        ("probe-far-normal", "far normal", "멀리 있어도 자기 무리 밀도가 높아 LOF가 1에 가까운 상태")])

def lof_v2():
    vid = "lof-ocsvm-density-v2"
    rng = np.random.default_rng(6)
    pts = np.vstack([rng.normal(0, 0.5, (12, 2)) + [3, 3],
                     rng.normal(0, 0.5, (12, 2)) + [7, 4],
                     rng.normal(0, 0.5, (6, 2)) + [5, 1.5]])
    probe = np.array([3.2, 3.2])
    d = np.sort(np.linalg.norm(pts - probe, axis=1))
    for state, k in [("k3", 3), ("k10", 10), ("k30", 30)]:
        fig = chart_fig(); ax = fig.add_axes([0.08, 0.1, 0.84, 0.8])
        ax.scatter(pts[:, 0], pts[:, 1], s=40, facecolor=PRIMARY_FILL, edgecolor=PRIMARY)
        ax.scatter([probe[0]], [probe[1]], s=120, marker="*", facecolor=RED, edgecolor=INK, zorder=6)
        r = d[min(k, len(d) - 1)]
        ax.add_patch(Circle(probe, r, fill=False, edgecolor=ORANGE, lw=2.4, ls="--"))
        ax.set_xlim(1, 9); ax.set_ylim(0, 6); ax.set_xticks([]); ax.set_yticks([]); ax.set_aspect("equal")
        ax.set_title(f"n_neighbors = {k}: neighborhood radius = {r:.2f}", fontsize=16, color=INK, fontweight="bold")
        savechart(fig, vid, state)
    reg(vid, "k에 따른 neighborhood 팽창", "lof-ocsvm-density", [
        ("k3", "k=3", "작은 k에서 좁은 이웃만 기준이 되는 상태"),
        ("k10", "k=10", "중간 k에서 이웃 반경이 넓어진 상태"),
        ("k30", "k=30", "큰 k에서 다른 cluster까지 이웃에 들어와 local 비교가 달라진 상태")])

def lof_v3():
    vid = "lof-ocsvm-density-v3"
    for state, mode in [("outlier-mode", "novelty=False"), ("novelty-mode", "novelty=True")]:
        fig, ax = blank_ax("LOF two modes: allowed vs forbidden calls")
        out = mode == "novelty=False"
        box(ax, 0.8, 5.4, 4.8, 0.7, "novelty=False  (train exploration)",
            face=(PRIMARY_FILL if out else CANVAS), edge=(PRIMARY if out else FAINT), tcol=(PRIMARY if out else MUTED), fs=13)
        for i, (m, ok) in enumerate([("fit_predict(X_train)", True), ("negative_outlier_factor_", True), ("predict(X_new)", False)]):
            good = ok
            box(ax, 0.8, 4.5 - i * 0.85, 4.8, 0.65, m + ("  OK" if good else "  NONE"),
                face=(GREEN_FILL if good else RED_FILL) if out else CANVAS,
                edge=(GREEN if good else RED) if out else FAINT,
                tcol=((GREEN if good else RED) if out else MUTED), fs=12)
        box(ax, 6.4, 5.4, 4.8, 0.7, "novelty=True  (new-request scoring)",
            face=(PRIMARY_FILL if not out else CANVAS), edge=(PRIMARY if not out else FAINT), tcol=(PRIMARY if not out else MUTED), fs=13)
        for i, (m, ok) in enumerate([("fit(X_train_normal)", True), ("predict(X_new)", True), ("fit_predict on train", False)]):
            good = ok
            box(ax, 6.4, 4.5 - i * 0.85, 4.8, 0.65, m + ("  OK" if good else "  MIX"),
                face=(GREEN_FILL if good else RED_FILL) if not out else CANVAS,
                edge=(GREEN if good else RED) if not out else FAINT,
                tcol=((GREEN if good else RED) if not out else MUTED), fs=12)
        ax.text(6.4, 0.7, "default mode has no new-data predict path; do not mix the two modes",
                ha="center", fontsize=13, color=MUTED, fontweight="bold")
        save(fig, vid, state)
    reg(vid, "LOF 두 모드의 API 상태도", "lof-ocsvm-density", [
        ("outlier-mode", "novelty=False", "train 탐색 모드의 허용·금지 호출을 강조한 상태"),
        ("novelty-mode", "novelty=True", "신규 요청 scoring 모드의 허용·금지 호출을 강조한 상태")])

def lof_v4():
    vid = "lof-ocsvm-density-v4"
    rng = np.random.default_rng(0)
    Xtr = np.r_[rng.normal(0, 0.6, (40, 2)), rng.normal([2.5, 2.5], 0.5, (25, 2))]
    xx, yy = np.meshgrid(np.linspace(-3, 5, 120), np.linspace(-3, 5, 120))
    grid = np.c_[xx.ravel(), yy.ravel()]
    for state, gamma in [("gamma-low", 0.1), ("gamma-mid", 0.5), ("gamma-high", 3.0)]:
        oc = make_pipeline(StandardScaler(), OneClassSVM(kernel="rbf", gamma=gamma, nu=0.1)).fit(Xtr)
        Z = oc.decision_function(grid).reshape(xx.shape)
        probe = np.array([[4.0, 4.0]])
        probe_decision = float(oc.decision_function(probe)[0])
        fig = chart_fig(); ax = fig.add_axes([0.08, 0.1, 0.84, 0.78])
        ax.contourf(xx, yy, Z, levels=[Z.min(), 0, Z.max()], colors=[RED_FILL, PRIMARY_FILL], alpha=0.7)
        ax.contour(xx, yy, Z, levels=[0], colors=[INK], linewidths=2)
        ax.scatter(Xtr[:, 0], Xtr[:, 1], s=22, facecolor=INK, edgecolor="none")
        ax.scatter(probe[:, 0], probe[:, 1], s=90, marker="x", color=RED, linewidths=2.4, zorder=6)
        ax.text(3.9, 4.55, f"probe [4, 4]\ndecision={probe_decision:.3f}", ha="right",
                fontsize=11, color=RED, fontweight="bold")
        ax.set_xticks([]); ax.set_yticks([]); ax.set_xlim(-3, 5); ax.set_ylim(-3, 5)
        ax.set_title(f"OCSVM RBF normal boundary  (gamma = {gamma}, nu = 0.1)", fontsize=16, color=INK, fontweight="bold")
        savechart(fig, vid, state)
    reg(vid, "RBF 정상 경계의 gamma·nu 변화", "lof-ocsvm-density", [
        ("gamma-low", "gamma=0.1", "작은 gamma에서 정상 경계가 매끄럽게 뭉뚱그려진 상태"),
        ("gamma-mid", "gamma=0.5", "중간 gamma에서 경계가 두 무리를 따라가는 상태"),
        ("gamma-high", "gamma=3.0", "큰 gamma에서 경계가 잘게 휘어 작은 섬과 구멍이 생긴 상태")])

def lof_v5():
    vid = "lof-ocsvm-density-v5"
    P = np.array([[1000., 40.], [1200., 42.], [1050., 60.]])  # rpm, torque
    names = ["p0", "p1", "p2"]
    for state in ["raw", "scaled"]:
        if state == "raw":
            Q = P.copy(); u1, u2 = "rpm", "torque"
        else:
            Q = (P - P.mean(0)) / P.std(0); u1, u2 = "z(rpm)", "z(torque)"
        d01 = np.linalg.norm(Q[0] - Q[1]); d02 = np.linalg.norm(Q[0] - Q[2])
        fig, ax = blank_ax(f"OCSVM distance {'before' if state == 'raw' else 'after'} scaling")
        for i, (k, v) in enumerate([("feature", f"{u1} , {u2}"),
                                    ("p0-p1 sq dist", f"{d01**2:.3f}"),
                                    ("p0-p2 sq dist", f"{d02**2:.3f}"),
                                    ("RBF sim p0-p1", f"{np.exp(-0.5*d01**2):.3f}"),
                                    ("RBF sim p0-p2", f"{np.exp(-0.5*d02**2):.3f}")]):
            box(ax, 3.2, 5.1 - i * 0.8, 3.0, 0.6, k, face=CANVAS, edge=FAINT, tcol=MUTED, fs=13, bold=False)
            box(ax, 6.3, 5.1 - i * 0.8, 3.0, 0.6, v, face=PRIMARY_FILL, edge=PRIMARY, tcol=PRIMARY, fs=13)
        near = "p1" if d01 < d02 else "p2"
        ax.text(6.4, 0.7, ("raw: large rpm unit dominates the distance" if state == "raw"
                           else "scaled: both features contribute comparably")
                + f"  |  nearest to p0 = {near}",
                ha="center", fontsize=14, color=INK, fontweight="bold")
        save(fig, vid, state)
    reg(vid, "scaling 전후 OCSVM 거리", "lof-ocsvm-density", [
        ("raw", "raw units", "원 단위에서 큰 rpm 단위가 거리 대부분을 차지하는 상태"),
        ("scaled", "z-score", "표준화 뒤 두 특징이 거리에 고르게 기여하는 상태")])

# ==================================================== 14.4 contamination-alert-threshold
def _wilson(p, n, z=1.96):
    if n == 0:
        return 0.0, 1.0
    denom = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / denom
    half = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / denom
    return centre - half, centre + half

def cat_v1():
    vid = "contamination-alert-threshold-v1"
    rng = np.random.default_rng(3)
    X = np.r_[rng.normal(0, 1, size=(28, 2)), [[3.8, 3.6], [-3.6, 3.2]]]
    model = IsolationForest(n_estimators=60, max_samples=16, contamination=0.1,
                            random_state=0, n_jobs=1).fit(X)
    raw = model.score_samples(X)  # lower = more anomalous
    off = model.offset_
    lo, hi = raw.min() - 0.03, raw.max() + 0.03
    def xmap(v): return 1.0 + (v - lo) / (hi - lo) * 10.8
    ths = {"strict": off - 0.06, "loose": off + 0.045}
    for state in ["strict", "loose"]:
        opth = ths[state]
        fig, ax = blank_ax("Raw score axis: model offset vs operational alert threshold")
        ax.plot([1.0, 11.8], [3.7, 3.7], color=FAINT, lw=2)
        ax.text(6.4, 3.15, "raw score_samples  (lower = more anomalous)", ha="center",
                fontsize=13, color=MUTED, fontweight="bold")
        for v in raw:
            below = v < off
            alert = v < opth
            col = RED if alert else (ORANGE if below else PRIMARY)
            ax.scatter([xmap(v)], [3.7], s=72, facecolor=col, edgecolor=INK, linewidth=0.5, zorder=5)
        ax.plot([xmap(off), xmap(off)], [2.6, 5.0], color=INK, ls="--", lw=2)
        ax.text(xmap(off), 5.35, f"model offset (decision=0)\n{off:.3f}", ha="center",
                fontsize=12, color=INK, fontweight="bold")
        ax.plot([xmap(opth), xmap(opth)], [2.4, 4.9], color=RED, ls="-", lw=2.6)
        ax.text(xmap(opth), 1.95, f"operational threshold\n{opth:.3f}", ha="center",
                fontsize=12, color=RED, fontweight="bold")
        n_below = int((raw < off).sum()); n_alert = int((raw < opth).sum())
        note = ("stricter than offset: some -1 rows suppressed (orange)" if state == "strict"
                else "looser than offset: some decision>=0 rows alerted (blue -> red)")
        ax.text(6.4, 0.95, f"sklearn -1 (decision<0) = {n_below}    operational alerts = {n_alert}",
                ha="center", fontsize=15, color=INK, fontweight="bold")
        ax.text(6.4, 0.45, note, ha="center", fontsize=12, color=MUTED, fontweight="bold")
        save(fig, vid, state)
    reg(vid, "raw score에서 alert 정책까지", "contamination-alert-threshold", [
        ("strict", "strict threshold", "운영 threshold가 offset보다 엄격해 일부 -1 행을 alert에서 제외한 상태"),
        ("loose", "loose threshold", "운영 threshold가 offset보다 느슨해 decision>=0 정상 행까지 alert한 상태")])

def cat_v2():
    vid = "contamination-alert-threshold-v2"
    rng = np.random.default_rng(5)
    X = np.r_[rng.normal(0, 1, size=(300, 2)), rng.normal(4, 0.6, size=(18, 2))]
    model = IsolationForest(n_estimators=100, max_samples=64, contamination=0.05,
                            random_state=0, n_jobs=1).fit(X)
    raw = model.score_samples(X)
    for state, pct in [("pct1", 1), ("pct5", 5), ("pct10", 10)]:
        cut = np.percentile(raw, pct)
        nbelow = int((raw <= cut).sum())
        fig = chart_fig(); ax = fig.add_axes([0.09, 0.16, 0.86, 0.64])
        ax.hist(raw, bins=42, color=PRIMARY_FILL, edgecolor=PRIMARY, linewidth=0.5)
        ax.axvspan(raw.min() - 0.02, cut, color=RED_FILL, alpha=0.55)
        ax.axvline(cut, color=RED, lw=2.6)
        ax.text(cut, ax.get_ylim()[1] * 0.9, f" cutoff {cut:.3f}", color=RED, fontsize=13,
                fontweight="bold", va="top")
        ax.set_xlabel("raw score_samples (lower = more anomalous)", fontsize=13)
        ax.set_ylabel("count", fontsize=13)
        ax.set_title(f"contamination = {pct}%  ->  offset {cut:.3f},  flagged -1 = {nbelow} of {len(raw)}",
                     fontsize=16, color=INK, fontweight="bold")
        ax.spines[["top", "right"]].set_visible(False)
        fig.text(0.5, 0.9, "same score ranking; only the tail cut moves -> -1 count and offset change",
                 ha="center", fontsize=14, color=MUTED, fontweight="bold")
        savechart(fig, vid, state)
    reg(vid, "contamination별 잘리는 score 꼬리", "contamination-alert-threshold", [
        ("pct1", "contamination 1%", "1% cutoff에서 가장 극단적인 꼬리만 -1로 잘린 상태"),
        ("pct5", "contamination 5%", "5% cutoff에서 더 넓은 꼬리가 -1로 잘린 상태"),
        ("pct10", "contamination 10%", "10% cutoff에서 -1 개수와 offset이 더 커진 상태")])

def cat_v3():
    vid = "contamination-alert-threshold-v3"
    rows = [("r0", -0.62), ("r1", -0.11), ("r2", 0.05), ("r3", -0.33), ("r4", 0.14), ("r5", -0.05)]
    ids = [r[0] for r in rows]; sc = np.array([r[1] for r in rows])
    correct = list(np.argsort(sc))          # lower first (correct)
    wrong = list(np.argsort(-sc))            # higher first (wrong)
    for state in ["lower-anomalous", "higher-anomalous"]:
        active_correct = state == "lower-anomalous"
        fig, ax = blank_ax("Score direction metadata flips the review queue")
        cols = [(3.3, correct, "lower is anomalous (correct)", GREEN),
                (8.3, wrong, "higher is anomalous (wrong)", RED)]
        for cx, order, cap, ccol in cols:
            active = (cap.startswith("lower") and active_correct) or (cap.startswith("higher") and not active_correct)
            ax.text(cx + 0.9, 6.05, cap, ha="center", fontsize=13,
                    color=(ccol if active else MUTED), fontweight="bold")
            for rank, idx in enumerate(order):
                head = rank == 0
                face = (RED_FILL if (not cap.startswith("lower") and head) else
                        (GREEN_FILL if (cap.startswith("lower") and head) else CANVAS))
                edge = ccol if (active and head) else FAINT
                tcol = INK if active else MUTED
                box(ax, cx, 5.2 - rank * 0.72, 1.8, 0.6,
                    f"{ids[idx]}  raw={sc[idx]:+.2f}", face=face, edge=edge, tcol=tcol, fs=12,
                    bold=head)
                if head:
                    ax.annotate("head", (cx, 5.5), xytext=(cx - 0.75, 5.5), va="center",
                                ha="right", fontsize=10, color=MUTED, fontweight="bold",
                                arrowprops=dict(arrowstyle="->", color=MUTED, lw=1.4))
        ax.text(6.4, 0.7, ("correct: most anomalous r0 (lowest raw) leads the queue"
                           if active_correct else
                           "wrong: most normal r4 (highest raw) leads -> real anomaly buried"),
                ha="center", fontsize=14, color=(GREEN if active_correct else RED), fontweight="bold")
        save(fig, vid, state)
    reg(vid, "score 방향 뒤집기 오류", "contamination-alert-threshold", [
        ("lower-anomalous", "lower is anomalous", "올바른 방향에서 가장 낮은 raw score 행이 queue 선두가 된 상태"),
        ("higher-anomalous", "higher is anomalous", "방향을 뒤집어 가장 정상적인 행이 queue 선두가 된 실패 상태")])

def cat_v4():
    vid = "contamination-alert-threshold-v4"
    rng = np.random.default_rng(11)
    baseline = np.clip(rng.normal(0.32, 0.12, 120), 0, 1)
    shifted = np.clip(baseline + 0.20, 0, 1)
    thr = 0.60; k = 12
    snaps = {"baseline": baseline, "shifted": shifted}
    for state in ["baseline", "shifted"]:
        s = snaps[state]
        n_thr = int((s >= thr).sum())
        cutoff = np.sort(s)[::-1][k - 1]
        fig = chart_fig(); ax = fig.add_axes([0.09, 0.16, 0.86, 0.64])
        ax.hist(s, bins=30, range=(0, 1), color=PRIMARY_FILL, edgecolor=PRIMARY, linewidth=0.5)
        ax.axvline(thr, color=INK, ls="--", lw=2.4)
        ax.text(thr, ax.get_ylim()[1] * 0.92, f" fixed threshold {thr}", color=INK, fontsize=12,
                fontweight="bold", va="top")
        ax.axvline(cutoff, color=ORANGE, lw=2.6)
        ax.text(cutoff, ax.get_ylim()[1] * 0.72, f" top-{k} cutoff {cutoff:.2f}", color=ORANGE,
                fontsize=12, fontweight="bold", va="top")
        ax.set_xlabel("anomaly score (higher = more anomalous)", fontsize=13)
        ax.set_ylabel("count", fontsize=13); ax.set_xlim(0, 1)
        ax.set_title(f"{state} snapshot:  threshold alerts = {n_thr}    top-{k} cutoff = {cutoff:.2f}",
                     fontsize=16, color=INK, fontweight="bold")
        ax.spines[["top", "right"]].set_visible(False)
        fig.text(0.5, 0.9, "fixed threshold -> alert COUNT drifts;  fixed top-k -> CUTOFF score drifts",
                 ha="center", fontsize=14, color=MUTED, fontweight="bold")
        savechart(fig, vid, state)
    reg(vid, "threshold 정책과 top-k budget 비교", "contamination-alert-threshold", [
        ("baseline", "baseline snapshot", "기준 분포에서 고정 threshold의 alert 수와 top-k cutoff를 표시한 상태"),
        ("shifted", "shifted snapshot", "분포가 이동해 같은 threshold의 alert 수는 늘고 top-k는 cutoff score가 오른 상태")])

def cat_v5():
    vid = "contamination-alert-threshold-v5"
    # retrospective grid: looser threshold -> more alerts, fewer missed faults
    alerts = np.array([3, 5, 8, 12, 18, 25, 35, 50])
    tp = np.array([2, 3, 4, 5, 6, 6, 6, 6])           # total faults = 6
    fn = 6 - tp
    fp = alerts - tp
    c_review = 1.0
    capacity = 20
    ms = {"cost-low": 3.0, "cost-high": 30.0}
    for state in ["cost-low", "cost-high"]:
        M = ms[state]
        review_cost = alerts * c_review
        missed_cost = fn * M
        total = review_cost + missed_cost
        feasible = alerts <= capacity
        best = np.where(feasible)[0][np.argmin(total[feasible])]
        fig = chart_fig(); ax = fig.add_axes([0.1, 0.16, 0.85, 0.66])
        x = np.arange(len(alerts))
        ax.plot(x, review_cost, color=PRIMARY, marker="o", lw=2.4, label="review cost")
        ax.plot(x, missed_cost, color=RED, marker="s", lw=2.4, label="missed-fault cost")
        ax.plot(x, total, color=INK, marker="D", lw=3.0, label="total cost")
        over = np.where(~feasible)[0]
        if len(over):
            ax.axvspan(over[0] - 0.5, len(alerts) - 0.5, color=RED_FILL, alpha=0.4)
            ax.text((over[0] + len(alerts) - 1) / 2, total.max() * 0.95, "over capacity",
                    ha="center", fontsize=12, color=RED, fontweight="bold")
        ax.scatter([best], [total[best]], s=220, facecolor="none", edgecolor=GREEN, lw=3, zorder=6)
        ax.text(best, total[best] - total.max() * 0.09, f"chosen\n{alerts[best]} alerts", ha="center",
                fontsize=12, color=GREEN, fontweight="bold")
        ax.set_xticks(x); ax.set_xticklabels([str(a) for a in alerts])
        ax.set_xlabel("alerts emitted (looser threshold ->)", fontsize=13)
        ax.set_ylabel("cost (frozen units)", fontsize=13)
        ax.set_title(f"Total cost frontier  (missed-fault cost = {M:.0f}/fault, capacity = {capacity})",
                     fontsize=15, color=INK, fontweight="bold")
        ax.legend(fontsize=11, loc="upper center"); ax.spines[["top", "right"]].set_visible(False)
        savechart(fig, vid, state)
    reg(vid, "alert 비용과 capacity frontier", "contamination-alert-threshold", [
        ("cost-low", "low missed cost", "놓침 비용이 낮아 적은 alert 수에서 총비용이 최소가 되는 상태"),
        ("cost-high", "high missed cost", "놓침 비용이 높아 capacity 한계 안에서 더 많은 alert가 선택되는 상태")])

# ==================================================== 14.5 evaluation-scarce-labels
def esl_v1():
    vid = "evaluation-scarce-labels-v1"
    sources = {
        "maintenance": ("maintenance log", "delay: hours-days", "coverage: severe only", "bias: misses minor events"),
        "operator": ("operator review", "delay: per shift", "coverage: alerted only", "bias: selection on alerts"),
        "downstream": ("downstream failure", "delay: days-weeks", "coverage: confirmed faults", "bias: prevented faults look FP"),
    }
    order = ["maintenance", "operator", "downstream"]
    for state in order:
        fig, ax = blank_ax("Fault label = merge of delayed, biased evidence sources")
        box(ax, 0.6, 5.4, 2.9, 0.9, "sensor\nanomaly score", face=PRIMARY_FILL, edge=PRIMARY, tcol=PRIMARY, fs=13)
        ax.text(2.05, 5.05, "(ranking, not a label)", ha="center", fontsize=10, color=MUTED)
        ys = [4.0, 2.7, 1.4]
        for i, key in enumerate(order):
            name = sources[key][0]
            active = key == state
            box(ax, 0.6, ys[i], 2.9, 0.85, name,
                face=(ORANGE_FILL if active else CANVAS), edge=(ORANGE if active else FAINT),
                tcol=(ORANGE if active else MUTED), fs=13)
            arrow(ax, 3.5, ys[i] + 0.42, 6.1, 3.6, color=(ORANGE if active else FAINT),
                  lw=2.4 if active else 1.2)
        arrow(ax, 3.5, 5.85, 6.1, 3.9, color=MUTED, lw=1.6)
        box(ax, 6.1, 3.1, 2.6, 1.2, "evidence\nledger", face=PRIMARY_FILL, edge=PRIMARY, tcol=PRIMARY, fs=15)
        # selected source detail card
        d = sources[state]
        box(ax, 9.1, 5.0, 3.3, 0.8, d[0], face=ORANGE_FILL, edge=ORANGE, tcol=ORANGE, fs=13)
        for i, line in enumerate(d[1:]):
            box(ax, 9.1, 4.05 - i * 0.85, 3.3, 0.68, line, face=CANVAS, edge=FAINT, tcol=INK, fs=12, bold=False)
        ax.text(6.4, 0.55, "each source observes different events with a different bias; none is complete truth",
                ha="center", fontsize=13, color=MUTED, fontweight="bold")
        save(fig, vid, state)
    reg(vid, "score와 세 label 출처의 합류", "evaluation-scarce-labels", [
        ("maintenance", "maintenance log", "정비 log 출처의 지연·coverage·bias를 강조한 상태"),
        ("operator", "operator review", "운영자 검토 출처의 selection bias를 강조한 상태"),
        ("downstream", "downstream failure", "후속 고장 출처의 긴 지연과 예방 성공 편향을 강조한 상태")])

def esl_v2():
    vid = "evaluation-scarce-labels-v2"
    y = np.array([0, 1, 0, 0, 1, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0])
    sc = np.array([0.30, 0.98, 0.72, 0.20, 0.91, 0.50, 0.42, 0.82, 0.61, 0.55,
                   0.48, 0.39, 0.76, 0.28, 0.25, 0.18, 0.15, 0.12, 0.08, 0.05])
    order = np.argsort(-sc)
    total_faults = int(y.sum())
    for state, k in [("k5", 5), ("k10", 10), ("k20", 20)]:
        sel = order[:k]
        prec = y[sel].mean(); rec = y[sel].sum() / total_faults
        fig = chart_fig(); ax = fig.add_axes([0.04, 0.12, 0.7, 0.74]); ax.axis("off")
        ax.set_xlim(0, 10); ax.set_ylim(0, 20.5)
        for rank, idx in enumerate(order):
            yy = 19.4 - rank * 0.95
            inq = rank < k
            fault = y[idx] == 1
            face = RED_FILL if fault else (PRIMARY_FILL if inq else CANVAS)
            edge = RED if fault else (PRIMARY if inq else FAINT)
            ax.add_patch(Rectangle((1.2, yy - 0.36), 5.4, 0.72, facecolor=face, edgecolor=edge, lw=1.6))
            ax.text(1.5, yy, f"e{idx:02d}", va="center", fontsize=10, color=INK, fontweight="bold")
            ax.text(3.9, yy, f"score {sc[idx]:.2f}", va="center", fontsize=10, color=MUTED)
            if fault:
                ax.text(6.0, yy, "FAULT", va="center", fontsize=9, color=RED, fontweight="bold")
        ax.plot([0.9, 6.9], [19.4 - (k - 0.5) * 0.95, 19.4 - (k - 0.5) * 0.95], color=INK, lw=2)
        ax.text(0.75, 19.4 - (k / 2) * 0.95, f"top-{k}", rotation=90, va="center", ha="center",
                fontsize=13, color=INK, fontweight="bold")
        fig.text(0.5, 0.93, "Score-ordered review queue (top = most anomalous)", ha="center",
                 fontsize=16, color=INK, fontweight="bold")
        ax2 = fig.add_axes([0.76, 0.12, 0.22, 0.74]); ax2.axis("off")
        ax2.text(0, 0.92, f"k = {k}", fontsize=18, color=INK, fontweight="bold", transform=ax2.transAxes)
        ax2.text(0, 0.74, f"faults caught\n{int(y[sel].sum())} / {total_faults}", fontsize=14,
                 color=RED, fontweight="bold", transform=ax2.transAxes)
        ax2.text(0, 0.52, f"precision@{k}\n{prec:.3f}", fontsize=15, color=PRIMARY, fontweight="bold",
                 transform=ax2.transAxes)
        ax2.text(0, 0.30, f"recall@{k}\n{rec:.3f}", fontsize=15, color=GREEN, fontweight="bold",
                 transform=ax2.transAxes)
        ax2.text(0, 0.10, "larger k:\nrecall holds,\nprecision falls", fontsize=11, color=MUTED,
                 transform=ax2.transAxes)
        savechart(fig, vid, state)
    reg(vid, "top-k queue와 포착 밀도", "evaluation-scarce-labels", [
        ("k5", "k=5", "작은 k에서 precision이 높고 이미 recall 1.0에 도달한 상태"),
        ("k10", "k=10", "k를 키워도 recall은 유지되고 precision만 떨어진 상태"),
        ("k20", "k=20", "전체를 검토해 recall은 그대로이고 precision이 가장 낮은 상태")])

def esl_v3():
    vid = "evaluation-scarce-labels-v3"
    rng = np.random.default_rng(21)
    scores = np.clip(rng.beta(2, 5, 400), 0, 1)
    faults_low = np.array([0.12, 0.22, 0.31])  # hidden low-score faults
    bins = np.linspace(0, 1, 26)
    top_cut = np.sort(scores)[::-1][19]  # top-20 queue
    audit_rng = np.random.default_rng(7)
    audit_idx = audit_rng.choice(np.where(scores < top_cut)[0], size=12, replace=False)
    for state in ["queue-only", "queue-plus-audit"]:
        fig = chart_fig(); ax = fig.add_axes([0.09, 0.16, 0.86, 0.64])
        ax.hist(scores, bins=bins, color=FAINT, edgecolor="white", linewidth=0.4)
        ax.axvspan(top_cut, 1.0, color=PRIMARY_FILL, alpha=0.6)
        ax.text(top_cut + 0.01, ax.get_ylim()[1] * 0.9, "top-20 queue", color=PRIMARY, fontsize=12,
                fontweight="bold")
        if state == "queue-plus-audit":
            ax.scatter(scores[audit_idx], np.full(len(audit_idx), 2), marker="^", s=60,
                       color=GREEN, edgecolor=INK, linewidth=0.4, zorder=5, label="random audit")
            for f in faults_low:
                ax.scatter([f], [4], marker="*", s=200, color=RED, edgecolor=INK, zorder=6)
            ax.text(0.25, 8, "audit finds low-score\nmissed faults", color=RED, fontsize=12,
                    fontweight="bold")
            ax.legend(fontsize=11, loc="upper right")
        ax.set_xlabel("anomaly score", fontsize=13); ax.set_ylabel("count", fontsize=13)
        ax.set_xlim(0, 1)
        ttl = "Queue only: low-score region never reviewed" if state == "queue-only" \
            else "Queue + stratified random audit: missed faults become observable"
        ax.set_title(ttl, fontsize=15, color=INK, fontweight="bold")
        ax.spines[["top", "right"]].set_visible(False)
        savechart(fig, vid, state)
    reg(vid, "top-k review와 random audit 이중 표본", "evaluation-scarce-labels", [
        ("queue-only", "queue only", "상위 queue만 검토해 낮은 score의 놓친 fault를 관측할 수 없는 상태"),
        ("queue-plus-audit", "queue + audit", "전 구간 random audit를 더해 낮은 score fault를 드러낸 상태")])

def esl_v4():
    vid = "evaluation-scarce-labels-v4"
    # timeline months; eval window slides; label maturity lag fixed
    windows = {"month1": (12, 16, 2), "month2": (16, 20, 3), "month3": (20, 24, 5)}
    for state in ["month1", "month2", "month3"]:
        est, een, faults = windows[state]
        fig = chart_fig(); ax = fig.add_axes([0.05, 0.2, 0.9, 0.6])
        ax.set_xlim(0, 30); ax.set_ylim(0, 3); ax.axis("off")
        ax.plot([0, 30], [1.5, 1.5], color=FAINT, lw=2)
        # train (past normal) fixed
        ax.add_patch(Rectangle((1, 1.15), 9, 0.7, facecolor=PRIMARY_FILL, edgecolor=PRIMARY, lw=2))
        ax.text(5.5, 1.5, "past normal\ntrain (fit)", ha="center", va="center", fontsize=12,
                color=PRIMARY, fontweight="bold")
        ax.add_patch(Rectangle((10, 1.15), 1.5, 0.7, facecolor=CANVAS, edgecolor=FAINT, lw=1.5))
        ax.text(10.75, 1.5, "gap", ha="center", va="center", fontsize=10, color=MUTED)
        # scoring window (varies)
        ax.add_patch(Rectangle((est, 1.15), een - est, 0.7, facecolor=ORANGE_FILL, edgecolor=ORANGE, lw=2.2))
        ax.text((est + een) / 2, 1.5, "future\nscoring", ha="center", va="center", fontsize=11,
                color=ORANGE, fontweight="bold")
        # label maturity opens later
        mat = een + 3
        arrow(ax, (est + een) / 2, 1.1, mat, 0.75, color=GREEN, lw=2)
        ax.add_patch(Rectangle((mat, 0.35), 3.5, 0.7, facecolor=GREEN_FILL, edgecolor=GREEN, lw=2.2))
        ax.text(mat + 1.75, 0.7, f"labels mature\n{faults} faults", ha="center", va="center",
                fontsize=11, color=GREEN, fontweight="bold")
        for d, lab in [(0, "month 0"), (10, "cutoff"), (30, "now")]:
            ax.text(d, 2.15, lab, ha="center", fontsize=10, color=MUTED)
            ax.plot([d, d], [1.4, 1.6], color=MUTED, lw=1)
        ax.set_title("Past fit -> future scoring -> labels mature -> retrospective metric",
                     fontsize=16, color=INK, fontweight="bold")
        fig.text(0.5, 0.1, "future labels open only AFTER detector and threshold are locked",
                 ha="center", fontsize=14, color=MUTED, fontweight="bold")
        savechart(fig, vid, state)
    reg(vid, "과거 fit과 미래 회고 평가", "evaluation-scarce-labels", [
        ("month1", "eval month 1", "첫 평가 window의 scoring 구간과 성숙 label을 표시한 상태"),
        ("month2", "eval month 2", "평가 window가 뒤로 이동한 상태"),
        ("month3", "eval month 3", "더 뒤 window에서 성숙 label 수가 달라진 상태")])

def esl_v5():
    vid = "evaluation-scarce-labels-v5"
    cases = {
        "n4": (3, 4, 1, "3 / 4 reviewed"),
        "n400": (300, 400, 1, "300 / 400 reviewed"),
        "n400-clustered": (300, 400, 4, "300 / 400 (episode-clustered)"),
    }
    for state in ["n4", "n400", "n400-clustered"]:
        tp, n, deff, cap = cases[state]
        p = tp / n
        eff_n = n / deff
        lo, hi = _wilson(p, eff_n)
        fig = chart_fig(); ax = fig.add_axes([0.08, 0.14, 0.86, 0.68])
        ax.set_xlim(0, 1); ax.set_ylim(0, 3);
        ax.errorbar([p], [1.6], xerr=[[p - lo], [hi - p]], fmt="o", color=PRIMARY, ecolor=RED,
                    elinewidth=3, capsize=10, markersize=14)
        ax.axvline(0.75, color=INK, ls="--", lw=1.6)
        ax.text(0.75, 2.5, "point estimate = 0.75 (fixed)", ha="center", fontsize=13, color=INK,
                fontweight="bold")
        ax.text(lo, 1.15, f"{lo:.2f}", ha="center", fontsize=12, color=RED, fontweight="bold")
        ax.text(hi, 1.15, f"{hi:.2f}", ha="center", fontsize=12, color=RED, fontweight="bold")
        ax.text(0.5, 0.55, f"{cap}   95% Wilson interval width = {hi - lo:.2f}   effective n = {eff_n:.0f}",
                ha="center", fontsize=14, color=MUTED, fontweight="bold")
        ax.set_yticks([]); ax.set_xlabel("precision", fontsize=13)
        ax.spines[["top", "right", "left"]].set_visible(False)
        ax.set_title("Same 0.75 precision, very different evidence strength", fontsize=16,
                     color=INK, fontweight="bold")
        savechart(fig, vid, state)
    reg(vid, "같은 precision, 다른 검토 표본", "evaluation-scarce-labels", [
        ("n4", "3 / 4", "표본이 4건뿐이라 같은 0.75라도 interval이 매우 넓은 상태"),
        ("n400", "300 / 400", "표본이 400건이라 interval이 좁아진 상태"),
        ("n400-clustered", "episode-clustered", "episode 군집 때문에 유효 표본이 줄어 interval이 다시 넓어진 상태")])

# ==================================================== 14.6 sensor-anomaly-ops-review
def sor_v1():
    vid = "sensor-anomaly-ops-review-v1"
    t = np.arange(20)
    score = np.array([0.20, 0.30, 0.25, 0.40, 0.92, 0.94, 0.91, 0.95, 0.93, 0.35,
                      0.28, 0.22, 0.30, 0.25, 0.90, 0.92, 0.31, 0.20, 0.24, 0.28])
    thr = 0.90
    hits = [i for i in t if score[i] >= thr]
    for state, cooldown in [("cooldown-short", 2), ("cooldown-long", 8)]:
        episodes = []; last = -10 ** 9
        for h in hits:
            if h - last >= cooldown:
                episodes.append(h); last = h
        fig = chart_fig()
        ax = fig.add_axes([0.08, 0.5, 0.88, 0.36])
        ax.bar(t, score, color=[RED if s >= thr else PRIMARY_FILL for s in score],
               edgecolor=PRIMARY, linewidth=0.5)
        ax.axhline(thr, color=INK, ls="--", lw=1.8)
        ax.text(0.1, thr + 0.02, f"threshold {thr}", fontsize=11, color=INK, fontweight="bold")
        ax.set_ylabel("score", fontsize=12); ax.set_ylim(0, 1.05); ax.set_xticks([])
        ax.spines[["top", "right"]].set_visible(False)
        ax.set_title(f"Raw hits -> cooldown merge -> episode tickets (cooldown = {cooldown} min)",
                     fontsize=16, color=INK, fontweight="bold")
        ax2 = fig.add_axes([0.08, 0.12, 0.88, 0.3]); ax2.set_xlim(-0.5, 19.5); ax2.set_ylim(0, 3)
        ax2.axis("off")
        for h in hits:
            ax2.scatter([h], [2.2], marker="v", color=RED, s=70, zorder=5)
        ax2.text(-0.3, 2.2, "raw hits", ha="right", va="center", fontsize=11, color=RED, fontweight="bold")
        for j, e in enumerate(episodes):
            ax2.add_patch(Rectangle((e - 0.4, 0.5), 0.8, 0.8, facecolor=GREEN_FILL, edgecolor=GREEN, lw=2))
            ax2.text(e, 0.9, f"E{j+1}", ha="center", va="center", fontsize=11, color=GREEN, fontweight="bold")
        ax2.text(-0.3, 0.9, "episodes", ha="right", va="center", fontsize=11, color=GREEN, fontweight="bold")
        fig.text(0.5, 0.02, f"raw threshold hits = {len(hits)}    emitted episodes = {len(episodes)}"
                 f"    suppressed = {len(hits) - len(episodes)}",
                 ha="center", fontsize=14, color=MUTED, fontweight="bold")
        savechart(fig, vid, state)
    reg(vid, "raw hit에서 episode ticket까지", "sensor-anomaly-ops-review", [
        ("cooldown-short", "cooldown 2min", "짧은 cooldown에서 연속 hit가 여러 episode ticket으로 나뉜 상태"),
        ("cooldown-long", "cooldown 8min", "긴 cooldown에서 연속 hit 다섯 개가 하나의 episode로 묶인 상태")])

def sor_v2():
    vid = "sensor-anomaly-ops-review-v2"
    fixtures = {
        "valid": ("normal request", None, "pass -> detector", GREEN),
        "unit-error": ("torque = 4500 (rad/s?)", "E_UNIT: outside 0..1000 Nm contract", "quarantine", RED),
        "timestamp-reversal": ("ts < previous ts", "E_TSORDER: reversed", "quarantine", RED),
        "missing-sensor": ("torque = null", "E_MISSING: null field", "quarantine", RED),
    }
    for state in ["valid", "unit-error", "timestamp-reversal", "missing-sensor"]:
        payload, code, dest, col = fixtures[state]
        fig, ax = blank_ax("Sensor ingestion schema gate before scoring")
        box(ax, 0.7, 3.3, 2.8, 1.1, f"request\n{payload}", face=PRIMARY_FILL, edge=PRIMARY, tcol=PRIMARY, fs=12)
        arrow(ax, 3.5, 3.85, 4.4, 3.85, color=MUTED, lw=2.2)
        box(ax, 4.4, 3.15, 2.4, 1.4, "schema\nvalidator\n(unit / range /\norder / null)",
            face=CANVAS, edge=INK, tcol=INK, fs=11)
        ok = state == "valid"
        # pass branch
        arrow(ax, 6.8, 4.3, 8.3, 5.2, color=(GREEN if ok else FAINT), lw=2.4 if ok else 1.2)
        box(ax, 8.3, 4.8, 3.4, 0.9, "detector.score()", face=(GREEN_FILL if ok else CANVAS),
            edge=(GREEN if ok else FAINT), tcol=(GREEN if ok else MUTED), fs=13)
        # fail branch
        arrow(ax, 6.8, 3.4, 8.3, 2.4, color=(RED if not ok else FAINT), lw=2.4 if not ok else 1.2)
        box(ax, 8.3, 2.0, 3.4, 0.9, "quarantine +\ndata-quality alert", face=(RED_FILL if not ok else CANVAS),
            edge=(RED if not ok else FAINT), tcol=(RED if not ok else MUTED), fs=12)
        if code:
            box(ax, 4.5, 1.2, 4.0, 0.7, code, face=RED_FILL, edge=RED, tcol=RED, fs=13)
        ax.text(6.4, 0.55, "invalid sensor payload is quarantined, never silently filled with 0",
                ha="center", fontsize=13, color=MUTED, fontweight="bold")
        save(fig, vid, state)
    reg(vid, "sensor ingestion schema gate", "sensor-anomaly-ops-review", [
        ("valid", "valid request", "정상 요청이 validator를 통과해 detector로 가는 상태"),
        ("unit-error", "unit error", "단위 오류가 range 검사에서 quarantine되는 상태"),
        ("timestamp-reversal", "timestamp reversal", "timestamp 역전이 order 검사에서 quarantine되는 상태"),
        ("missing-sensor", "missing sensor", "누락 센서 값이 null 검사에서 quarantine되는 상태")])

def sor_v3():
    vid = "sensor-anomaly-ops-review-v3"
    counts = {("v1", "p1"): 8, ("v1", "p2"): 14, ("v2", "p1"): 9, ("v2", "p2"): 15}
    dets = ["v1", "v2"]; pols = ["p1", "p2"]
    for state in ["hold-detector", "hold-policy"]:
        fig, ax = blank_ax("detector x policy: same score ledger, independent versions")
        # column headers
        for c, p in enumerate(pols):
            ax.text(5.0 + c * 3.0, 5.55, f"policy {p}", ha="center", fontsize=14,
                    color=PRIMARY, fontweight="bold")
        for r, d in enumerate(dets):
            ax.text(2.4, 4.4 - r * 1.7, f"detector {d}", ha="right", va="center", fontsize=14,
                    color=ORANGE, fontweight="bold")
            for c, p in enumerate(pols):
                if state == "hold-detector":
                    hot = d == "v1"
                else:
                    hot = p == "p1"
                cnt = counts[(d, p)]
                box(ax, 3.6 + c * 3.0, 3.9 - r * 1.7, 2.6, 1.2, f"{cnt}\nalerts",
                    face=(PRIMARY_FILL if hot else CANVAS), edge=(PRIMARY if hot else FAINT),
                    tcol=(INK if hot else MUTED), fs=16)
        if state == "hold-detector":
            msg = "hold detector v1, change policy p1->p2:  8 -> 14 alerts (policy alone)"
        else:
            msg = "hold policy p1, change detector v1->v2:  8 -> 9 alerts (model change)"
        ax.text(6.4, 1.3, msg, ha="center", fontsize=14, color=INK, fontweight="bold")
        ax.text(6.4, 0.7, "same replayed score ledger; alert count depends on the policy version too",
                ha="center", fontsize=12, color=MUTED, fontweight="bold")
        save(fig, vid, state)
    reg(vid, "detector x policy 조합 matrix", "sensor-anomaly-ops-review", [
        ("hold-detector", "hold detector", "detector를 고정하고 policy만 바꿔 alert 수가 달라지는 행을 강조한 상태"),
        ("hold-policy", "hold policy", "policy를 고정하고 detector만 바꾼 열을 강조한 상태")])

def sor_v4():
    vid = "sensor-anomaly-ops-review-v4"
    eps = {
        "episode-A": ("EP-A 09:12-09:18", [("torque", 0.9), ("rpm", 0.4), ("vibration", 0.7)],
                      "last service: 12d ago", "similar normal: 3 windows"),
        "episode-B": ("EP-B 14:03-14:05", [("torque", 0.3), ("rpm", 0.85), ("tool_wear", 0.6)],
                      "last service: 2d ago", "similar normal: 1 window"),
    }
    for state in ["episode-A", "episode-B"]:
        head, devs, svc, sim = eps[state]
        fig, ax = blank_ax("Reviewer evidence panel (same time window across all panels)")
        # panel 1 episode timeline
        box(ax, 0.5, 4.2, 5.6, 1.7, "", face=CANVAS, edge=FAINT, tcol=INK)
        ax.text(0.8, 5.6, "episode timeline  " + head, fontsize=12, color=INK, fontweight="bold")
        tt = np.linspace(0, 5.2, 60)
        yy = 4.7 + 0.35 * np.sin(tt * 3) + (0.4 if state == "episode-A" else 0.2) * (tt > 2.6)
        ax.add_patch(Rectangle((0.8 + 2.6, 4.3), 1.0, 1.15, facecolor=RED_FILL, alpha=0.5,
                     edgecolor="none", zorder=1))
        ax.plot(0.8 + tt, yy, color=PRIMARY, lw=1.8, zorder=2)
        # panel 2 feature deviation
        box(ax, 6.4, 4.2, 5.9, 1.7, "", face=CANVAS, edge=FAINT, tcol=INK)
        ax.text(6.7, 5.6, "key feature deviation (vs normal ref)", fontsize=12, color=INK, fontweight="bold")
        for i, (fn, dv) in enumerate(devs):
            ax.add_patch(Rectangle((8.6, 5.15 - i * 0.4), dv * 3.2, 0.28,
                         facecolor=ORANGE_FILL, edgecolor=ORANGE, lw=1.4))
            ax.text(8.5, 5.29 - i * 0.4, fn, ha="right", va="center", fontsize=11, color=INK)
        # panel 3 similar normal
        box(ax, 0.5, 2.3, 3.7, 1.6, "", face=CANVAS, edge=FAINT, tcol=INK)
        ax.text(0.8, 3.6, "similar normal", fontsize=12, color=INK, fontweight="bold")
        ax.text(0.8, 2.9, sim, fontsize=12, color=MUTED)
        # panel 4 maintenance log
        box(ax, 4.5, 2.3, 3.7, 1.6, "", face=CANVAS, edge=FAINT, tcol=INK)
        ax.text(4.8, 3.6, "maintenance log", fontsize=12, color=INK, fontweight="bold")
        ax.text(4.8, 2.9, svc, fontsize=12, color=MUTED)
        # panel 5 feedback form
        box(ax, 8.5, 2.3, 3.8, 1.6, "", face=CANVAS, edge=FAINT, tcol=INK)
        ax.text(8.8, 3.6, "feedback (required)", fontsize=12, color=INK, fontweight="bold")
        for i, opt in enumerate(["( ) fault", "( ) normal variation", "( ) sensor error", "( ) insufficient"]):
            ax.text(8.8, 3.2 - i * 0.32, opt, fontsize=11, color=MUTED)
        ax.text(6.4, 1.1, "reviewer sees context and sensor quality, not just the raw score",
                ha="center", fontsize=13, color=MUTED, fontweight="bold")
        save(fig, vid, state)
    reg(vid, "reviewer evidence panel", "sensor-anomaly-ops-review", [
        ("episode-A", "episode A", "EP-A를 선택해 모든 패널이 같은 시간창으로 갱신된 상태"),
        ("episode-B", "episode B", "EP-B를 선택해 다른 feature deviation과 정비 이력이 표시된 상태")])

def sor_v5():
    vid = "sensor-anomaly-ops-review-v5"
    for state in ["mature", "pending"]:
        mature = state == "mature"
        fig, ax = blank_ax("Alert -> review -> work order -> failure -> adjudication lineage")
        box(ax, 4.9, 5.0, 3.0, 1.0, "alert A-1042", face=PRIMARY_FILL, edge=PRIMARY, tcol=PRIMARY, fs=14)
        nodes = [(1.0, 3.2, "review\nR-88", True),
                 (4.9, 3.2, "work order\nWO-51", True),
                 (8.8, 3.2, "failure event\nF-19", mature),
                 (4.9, 1.2, "adjudication\n(label state)", mature)]
        for x, y, label, present in nodes:
            box(ax, x, y, 3.0, 1.0, label,
                face=(GREEN_FILL if present else CANVAS), edge=(GREEN if present else FAINT),
                tcol=(GREEN if present else MUTED), fs=12)
        arrow(ax, 5.4, 5.0, 2.5, 4.2, color=MUTED, lw=2)
        arrow(ax, 6.4, 5.0, 6.4, 4.2, color=MUTED, lw=2)
        arrow(ax, 7.4, 5.0, 9.8, 4.2, color=(MUTED if mature else FAINT), lw=2 if mature else 1.2)
        arrow(ax, 6.4, 3.2, 6.4, 2.2, color=(MUTED if mature else FAINT), lw=2 if mature else 1.2)
        if mature:
            box(ax, 9.4, 1.2, 2.9, 1.0, "label:\nCONFIRMED FAULT", face=GREEN_FILL, edge=GREEN,
                tcol=GREEN, fs=12)
            ax.text(6.4, 0.5, "all evidence in -> mature label enters retraining set",
                    ha="center", fontsize=13, color=GREEN, fontweight="bold")
        else:
            box(ax, 9.4, 1.2, 2.9, 1.0, "label:\nPENDING", face=CANVAS, edge=MUTED, tcol=MUTED, fs=12)
            ax.text(6.4, 0.5, "pending is NOT a negative label -> excluded from retraining",
                    ha="center", fontsize=13, color=RED, fontweight="bold")
        save(fig, vid, state)
    reg(vid, "alert-review-maintenance-label 계보", "sensor-anomaly-ops-review", [
        ("mature", "mature label", "모든 evidence가 연결돼 성숙 label로 확정된 상태"),
        ("pending", "pending label", "adjudication이 아직 없어 label이 pending이고 재학습에서 제외된 상태")])

def sor_v6():
    vid = "sensor-anomaly-ops-review-v6"
    for state in ["recent", "mature"]:
        recent = state == "recent"
        fig, ax = blank_ax("Immediate signals vs label-delayed performance")
        ax.plot([0.6, 12.2], [4.6, 4.6], color=FAINT, lw=2)
        ax.plot([0.6, 12.2], [2.3, 2.3], color=FAINT, lw=2)
        ax.text(0.6, 5.2, "immediate (label-free)", fontsize=13, color=PRIMARY, fontweight="bold")
        ax.text(0.6, 2.85, "label-delayed (30-day horizon)", fontsize=13, color=GREEN, fontweight="bold")
        # immediate metrics always available
        for i, (lab, val) in enumerate([("alert rate", "0.375"), ("queue age", "6 min"), ("latency", "120 ms")]):
            box(ax, 1.2 + i * 3.3, 4.05, 2.9, 0.9, f"{lab}\n{val}", face=PRIMARY_FILL, edge=PRIMARY,
                tcol=PRIMARY, fs=12)
        # maturity horizon marker
        hx = 6.4
        ax.plot([hx, hx], [1.4, 3.0], color=INK, ls="--", lw=1.8)
        ax.text(hx, 3.15, "maturity horizon", ha="center", fontsize=11, color=INK, fontweight="bold")
        # delayed metrics
        vals = [("precision@k", "0.667"), ("recall", "0.80"), ("lead time", "3.2 h")] if not recent \
            else [("precision@k", "pending"), ("recall", "pending"), ("lead time", "pending")]
        for i, (lab, val) in enumerate(vals):
            filled = not recent
            box(ax, 1.2 + i * 3.3, 1.75, 2.9, 0.9, f"{lab}\n{val}",
                face=(GREEN_FILL if filled else CANVAS), edge=(GREEN if filled else FAINT),
                tcol=(GREEN if filled else MUTED), fs=12)
        ax.text(6.4, 0.7, ("recent window: labels immature -> alert performance not yet confirmable"
                           if recent else
                           "older window: labels matured -> performance metrics finalized"),
                ha="center", fontsize=14, color=(RED if recent else GREEN), fontweight="bold")
        save(fig, vid, state)
    reg(vid, "조기 신호와 지연 성능 monitor", "sensor-anomaly-ops-review", [
        ("recent", "recent window", "최근 window라 즉시 지표만 보이고 성능 지표는 pending인 상태"),
        ("mature", "matured window", "label이 성숙한 과거 window라 성능 지표가 확정된 상태")])

for f in [da_v1, da_v2, da_v3, da_v4, da_v5,
          if_v1, if_v2, if_v3, if_v4, if_v5,
          lof_v1, lof_v2, lof_v3, lof_v4, lof_v5,
          cat_v1, cat_v2, cat_v3, cat_v4, cat_v5,
          esl_v1, esl_v2, esl_v3, esl_v4, esl_v5,
          sor_v1, sor_v2, sor_v3, sor_v4, sor_v5, sor_v6]:
    f(); print("rendered", f.__name__)

idx_path = Path(__file__).resolve().parent.parent / "index.json"
doc = {"schema_version": "viz.v1", "items": ITEMS}
idx_path.write_text(json.dumps(doc, ensure_ascii=False, indent=2), encoding="utf-8")
print("wrote index items:", len(ITEMS))
