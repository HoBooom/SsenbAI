#!/usr/bin/env python3
"""Path C: one fixed 120-point set across whole/split/filter states."""
from pathlib import Path
import os, sys
import numpy as np
from matplotlib.patches import Ellipse

ROOT = Path(__file__).resolve().parents[6]
sys.path.insert(0, str(ROOT / "tools" / "viz"))
from mplsvg import P, L, write2d_mpl  # noqa: E402

OUT = Path(__file__).resolve().parent.parent / "data-as-sets.html"
A, B, N = 3.2, 1.9, 120
rng = np.random.default_rng(7)
pts = []
while len(pts) < N:
    x, y = rng.uniform(-A, A), rng.uniform(-B, B)
    if (x / A) ** 2 + (y / B) ** 2 <= 0.92:
        pts.append((x, y))
PNT = np.array(pts)
order = rng.permutation(N)
train = np.zeros(N, dtype=bool); train[order[:96]] = True
selected = (PNT[:, 0] + 0.5 * PNT[:, 1]) > 1.1
assert train.sum() == 96 and selected.sum() == 34

def draw(ax, state):
    ax.set_xlim(-4.0, 4.0); ax.set_ylim(-2.7, 2.7); ax.set_aspect("equal")
    ax.set_xticks([-3, -2, -1, 0, 1, 2, 3]); ax.set_yticks([-2, -1, 0, 1, 2])
    ax.grid(color=P.HAIRLINE, linewidth=.8, zorder=0)
    for spine in ax.spines.values(): spine.set_color(P.FAINT)
    ax.tick_params(colors=P.MUTED, labelsize=8)
    ax.add_patch(Ellipse((0, 0), 7.1, 4.5, fill=False, edgecolor=P.INK, linewidth=2.2, zorder=1))
    if state == "whole":
        ax.scatter(PNT[:,0], PNT[:,1], s=23, color=P.PRIMARY, zorder=3)
        ax.text(-3.45, 2.25, L("전체 집합 D", "full set D"), color=P.INK, fontsize=12, weight="bold")
        ax.text(0, -2.35, L("전체 120개", "120 total"), color=P.ACCENT, fontsize=11, weight="bold", ha="center")
    elif state == "split":
        ax.scatter(PNT[train,0], PNT[train,1], s=23, color=P.PRIMARY, label=L("훈련 96", "train 96"), zorder=3)
        ax.scatter(PNT[~train,0], PNT[~train,1], s=27, facecolor=P.PAPER, edgecolor=P.ORANGE, linewidth=1.5, label=L("시험 24", "test 24"), zorder=4)
        ax.text(-3.45, 2.25, L("훈련·시험 분할", "train-test split"), color=P.INK, fontsize=12, weight="bold")
        ax.text(0, -2.35, L("96 + 24 = 120 · 겹침 0", "96 + 24 = 120 · overlap 0"), color=P.ACCENT, fontsize=11, weight="bold", ha="center")
        ax.legend(loc="upper right", frameon=False, fontsize=9)
    else:
        ax.scatter(PNT[~selected,0], PNT[~selected,1], s=18, color=P.FAINT, zorder=2)
        ax.scatter(PNT[selected,0], PNT[selected,1], s=30, color=P.PRIMARY, zorder=4)
        xs=np.linspace(-3.6,3.6,100); ax.plot(xs, 2*(1.1-xs), color=P.ORANGE, linewidth=2.0)
        ax.text(-3.45, 2.25, L("조건 부분집합 S", "conditional subset S"), color=P.INK, fontsize=12, weight="bold")
        ax.text(.55, 1.75, L("x + 0.5y > 1.1", "x + 0.5y > 1.1"), color=P.ORANGE, fontsize=10, weight="bold")
        ax.text(0, -2.35, L("선택 34개", "34 selected"), color=P.ACCENT, fontsize=11, weight="bold", ha="center")
    ax.set_xlabel(L("특징 x", "feature x"), color=P.MUTED, fontsize=9)
    ax.set_ylabel(L("특징 y", "feature y"), color=P.MUTED, fontsize=9)

points = [[round(float(x),5),round(float(y),5)] for x,y in PNT]
flags = [int(x) for x in train]
MATH={"kind":"numeric","fixture":{"points":points,"train_flags":flags,"threshold":1.1},"claims":[
 {"id":"total","shown_as":"전체 120개","js":"VIZMATH.total(points)","ref":"len(points)","value":120,"tol":0,"in_asset":"전체 120개"},
 {"id":"train","shown_as":"훈련 96","js":"VIZMATH.sum(train_flags)","ref":"sum(train_flags)","value":96,"tol":0,"in_asset":"훈련 96"},
 {"id":"test","shown_as":"시험 24","js":"VIZMATH.total(points)-VIZMATH.sum(train_flags)","ref":"len(points)-sum(train_flags)","value":24,"tol":0,"in_asset":"시험 24"},
 {"id":"selected","shown_as":"선택 34개","js":"VIZMATH.selected(points,threshold)","ref":"sum(1 for p in points if p[0]+Rational(1,2)*p[1]>threshold)","value":34,"tol":0,"in_asset":"선택 34개"}]}
JS="""var VIZMATH=(function(){function total(a){return a.length}function sum(a){return a.reduce(function(s,x){return s+x},0)}function selected(a,t){return a.filter(function(p){return p[0]+.5*p[1]>t}).length}return{total:total,sum:sum,selected:selected}})();"""
write2d_mpl(str(OUT), title="집합과 데이터", purpose="같은 120개에서 전체·분할·조건 선택의 판단 변수를 검산", kicker=L("집합과 데이터","SETS AND DATA"), h1=L("같은 전체 집합에서 무엇을 바꿔 볼까요?","What changes within one fixed set?"), states=[("whole",L("전체 데이터셋 D","Full dataset D"),L("전체 집합 D의 점 120개","120 points in full set D"),draw),("split",L("훈련·시험 분할","Train-test split"),L("훈련 96개와 시험 24개의 겹치지 않는 분할","Disjoint split of 96 train and 24 test points"),draw),("filter",L("조건 부분집합 S","Conditional subset S"),L("조건을 만족하는 34개 부분집합","34-point conditional subset"),draw)], math=MATH, math_js=JS, seed="7", w=7.2, h=4.3)
OUT.write_text(OUT.read_text(encoding="utf-8").replace('<html lang="en">','<html lang="ko">',1),encoding="utf-8")
