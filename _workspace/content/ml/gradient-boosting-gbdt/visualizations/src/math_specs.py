"""Independent numeric contracts for the chapter-11 visual assets.

Each numeric claim recomputes a learner-visible judgment from the author fixture.
The sealed ``value`` is deliberately separate so fixture tampering cannot bless a
matching wrong screen value.  Process/schema illustrations remain diagrams.
"""
from __future__ import annotations


VIZMATH_JS = r"""var VIZMATH=(function(){
function mean(xs){return xs.reduce(function(a,b){return a+b;},0)/xs.length;}
function mse(a,b){return mean(a.map(function(x,i){var d=x-b[i];return d*d;}));}
function sigmoid(z){return 1/(1+Math.exp(-z));}
function firstRound(eta,target,maxRound){for(var n=1;n<=maxRound;n++){if(1-Math.pow(1-eta,n)>=target)return n;}return null;}
function gain(gl,hl,gr,hr,lam,gamma){var s=function(g,h){return g*g/(h+lam);};return .5*(s(gl,hl)+s(gr,hr)-s(gl+gr,hl+hr))-gamma;}
function bestHistGain(gs,hs,lam){var best=-Infinity;for(var k=0;k<gs.length-1;k++){var gl=gs.slice(0,k+1).reduce(function(a,b){return a+b;},0),hl=hs.slice(0,k+1).reduce(function(a,b){return a+b;},0),gr=gs.slice(k+1).reduce(function(a,b){return a+b;},0),hr=hs.slice(k+1).reduce(function(a,b){return a+b;},0);best=Math.max(best,gain(gl,hl,gr,hr,lam,0));}return best;}
function binCount(xs,lo,hi){return xs.filter(function(x){return x>=lo&&x<hi;}).length;}
function smoothedRate(pos,total,prior){return (pos+prior)/(total+2*prior);}
function argmin1(xs){var k=0;for(var i=1;i<xs.length;i++)if(xs[i]<xs[k])k=i;return k+1;}
function stopRound(losses,patience,minDelta){var best=Infinity,stale=0;for(var i=0;i<losses.length;i++){if(losses[i]<best-minDelta){best=losses[i];stale=0;}else{stale++;if(stale>=patience)return i+1;}}return losses.length;}
function bestFeasibleTrees(rows,cap,floor){var ok=rows.filter(function(r){return r[0]<=cap&&r[1]>=floor;});ok.sort(function(a,b){return b[1]-a[1];});return ok[0][2];}
function psi(ref,live){var sr=ref.reduce(function(a,b){return a+b;},0),sl=live.reduce(function(a,b){return a+b;},0),z=0;for(var i=0;i<ref.length;i++){var p=ref[i]/sr,q=live[i]/sl;z+=(q-p)*Math.log(q/p);}return z;}
return {mean:mean,mse:mse,sigmoid:sigmoid,firstRound:firstRound,gain:gain,bestHistGain:bestHistGain,binCount:binCount,smoothedRate:smoothedRate,argmin1:argmin1,stopRound:stopRound,bestFeasibleTrees:bestFeasibleTrees,psi:psi};
})();
if(typeof module!=="undefined")module.exports=VIZMATH;"""


def _diagram() -> dict:
    return {"kind": "diagram", "fixture": {}, "claims": []}


def _numeric(fixture: dict, claim_id: str, shown_as: str, js: str, ref: str,
             value: float, in_asset: str, tol: float = 1e-9) -> dict:
    return {
        "kind": "numeric",
        "fixture": fixture,
        "claims": [{
            "id": claim_id,
            "shown_as": shown_as,
            "js": js,
            "ref": ref,
            "value": value,
            "tol": tol,
            "in_asset": in_asset,
        }],
    }


def build_math_specs() -> dict[str, dict]:
    d = {viz_id: _diagram() for viz_id in (
        "ml-09-01-bagging-vs-boosting",
        "ml-09-02-row-lineage",
        "ml-09-03-growth-schedules",
        "ml-09-03-order-vs-set",
        "ml-09-04-category-schema-line",
        "ml-09-05-partition-keys",
        "ml-09-05-tuning-ladder",
        "ml-09-06-common-review-grid",
        "ml-09-06-version-chain",
        "ml-09-07-canary-rollback",
        "ml-09-07-evidence-chain",
        "ml-09-07-manifest-checksum",
    )}
    d.update({
        "ml-09-01-function-space-step": _numeric(
            {"start_x": 30, "target_x": 64, "landing_x": 43.6}, "step-fraction",
            "eta=0.4인 첫 이동 비율", "(landing_x-start_x)/(target_x-start_x)",
            "(landing_x-start_x)/(target_x-start_x)",
            0.4, "eta 0.4"),
        "ml-09-01-residual-bars": _numeric(
            {"target": [3, 5, 8, 10], "updated": [5.5, 5.5, 7.5, 7.5]},
            "updated-mse", "갱신 뒤 MSE", "VIZMATH.mse(target,updated)",
            "sum((a-b)**2 for a,b in zip(target,updated))/len(target)", 3.25, "3.25"),
        "ml-09-01-logit-to-prob": _numeric(
            {"z": 0.15}, "positive-logit-probability", "z=0.15의 sigmoid 확률",
            "VIZMATH.sigmoid(z)", "1/(1+exp(-z))", 0.5374, "0.5374", 5e-5),
        "ml-09-01-lr-tree-contract": _numeric(
            {"eta": 0.1, "target": 0.9, "max_round": 24}, "target-round",
            "eta=0.1이 목표에 처음 도달하는 트리 수",
            "VIZMATH.firstRound(eta,target,max_round)",
            "min([n for n in range(1,max_round+1) if 1-(1-eta)**n >= target])",
            22, "22"),
        "ml-09-02-gain-complexity-scale": _numeric(
            {"gl": -6, "hl": 4, "gr": 2, "hr": 3, "lam": 2, "gamma": 0.5},
            "regularized-gain", "정규화한 분할 이득",
            "VIZMATH.gain(gl,hl,gr,hr,lam,gamma)",
            "Rational(1,2)*(gl**2/(hl+lam)+gr**2/(hr+lam)-(gl+gr)**2/(hl+hr+lam))-gamma",
            2.0111, "2.0111", 5e-5),
        "ml-09-02-gh-receipt": _numeric(
            {"gl": -6, "hl": 4, "gr": 2, "hr": 3, "lam": 2, "gamma": 0.5},
            "receipt-gain", "영수증의 최종 GAIN", "VIZMATH.gain(gl,hl,gr,hr,lam,gamma)",
            "Rational(1,2)*(gl**2/(hl+lam)+gr**2/(hr+lam)-(gl+gr)**2/(hl+hr+lam))-gamma",
            2.0111, "2.0111", 5e-5),
        "ml-09-02-missing-direction": _numeric(
            {"gl": -10, "hl": 6, "gr": 3, "hr": 4, "lam": 1, "gamma": 0},
            "missing-left-gain", "결측을 왼쪽으로 보낼 때의 이득",
            "VIZMATH.gain(gl,hl,gr,hr,lam,gamma)",
            "Rational(1,2)*(gl**2/(hl+lam)+gr**2/(hr+lam)-(gl+gr)**2/(hl+hr+lam))-gamma",
            5.8156, "5.8156", 5e-5),
        "ml-09-02-hist-bins": _numeric(
            {"gs": [-8, -3, 4, 7], "hs": [4, 4, 4, 4], "lam": 1},
            "best-boundary-gain", "가장 큰 histogram 분할 이득",
            "VIZMATH.bestHistGain(gs,hs,lam)",
            "max([Rational(1,2)*((sum(gs[:k]))**2/(sum(hs[:k])+lam)+(sum(gs[k:]))**2/(sum(hs[k:])+lam)-sum(gs)**2/(sum(hs)+lam)) for k in range(1,len(gs))])",
            13.4444, "13.4444", 5e-5),
        "ml-09-03-leaf-priority-queue": _numeric(
            {"gains": [0.18, 0.61]}, "round-one-max-gain", "1단계에서 선택할 최대 leaf gain",
            "Math.max.apply(null,gains)", "max(gains)", 0.61, "0.61"),
        "ml-09-03-small-leaf-warning": _numeric(
            {"supports": [42, 30, 24, 17, 4, 3]}, "smallest-leaf-support",
            "가장 작은 leaf의 훈련 표본 수", "Math.min.apply(null,supports)",
            "min(supports)", 3, "tr3"),
        "ml-09-03-raw-to-bin": _numeric(
            {"xs": [4370, 960, 2955, 15850, 3833, 700, 1553, 1933, 9318, 1243, 15445, 4695, 875, 1215, 0, 2268, 1183, 0, 535, 1892, 1733, 1613, 1602, 1792], "lo": 1000, "hi": 3000},
            "second-bin-support", "[1000,3000) bin 지지도",
            "VIZMATH.binCount(xs,lo,hi)", "sum(1 for x in xs if lo <= x < hi)", 12, "12"),
        "ml-09-04-full-vs-prefix-mean": _numeric(
            {"labels": [1, 0, 1]}, "payg-full-mean", "전체 payg 라벨 평균",
            "VIZMATH.mean(labels)", "sum(labels)/len(labels)", 0.6666666666666666, "0.667", 5e-4),
        "ml-09-04-prefix-counter-receipt": _numeric(
            {"positive_before": 1, "total_before": 1, "prior": 0.5},
            "row-two-prefix-rate", "두 번째 payg 행의 prefix CTR",
            "VIZMATH.smoothedRate(positive_before,total_before,prior)",
            "(positive_before+prior)/(total_before+2*prior)", 0.75, "0.750"),
        "ml-09-04-two-rails": _numeric(
            {"positive_before": 1, "total_before": 2, "prior": 0.5},
            "current-prefix-rate", "현재 payg 행의 prefix CTR",
            "VIZMATH.smoothedRate(positive_before,total_before,prior)",
            "(positive_before+prior)/(total_before+2*prior)", 0.5, "CTR = 0.500"),
        "ml-09-04-combination-grid": _numeric(
            {"positive": 12, "support": 40}, "payg-app-rate", "payg×app 조합 비율",
            "positive/support", "Rational(positive,support)", 0.3, "0.30"),
        "ml-09-05-train-val-divergence": _numeric(
            {"validation": [0.681, 0.642, 0.615, 0.604, 0.603, 0.605, 0.607]},
            "best-round", "validation 손실이 최소인 단계", "VIZMATH.argmin1(validation)",
            "validation.index(min(validation))+1", 5, "최고 r=5"),
        "ml-09-05-patience-state-machine": _numeric(
            {"losses": [0.681, 0.642, 0.615, 0.604, 0.603, 0.605, 0.607], "patience": 2, "min_delta": 0.0005},
            "stop-round", "patience가 소진되는 정지 단계",
            "VIZMATH.stopRound(losses,patience,min_delta)",
            "min([i+1 for i in range(patience,len(losses)) if all(losses[j] >= min(losses[:j])-min_delta for j in range(i-patience+1,i+1))])",
            7, True),
        "ml-09-05-pareto-latency": _numeric(
            {"rows": [[180, 0.860, 1900], [90, 0.845, 800], [40, 0.828, 300]], "cap": 110, "floor": 0.820},
            "realtime-best-model-size", "실시간 제약에서 점수가 가장 높은 후보의 트리 수",
            "VIZMATH.bestFeasibleTrees(rows,cap,floor)",
            "max([row for row in rows if row[0] <= cap and row[1] >= floor], key=lambda row: row[1])[2]",
            800, "800 trees"),
        "ml-09-06-accuracy-illusion": _numeric(
            {"correct": 2655, "total": 3150}, "all-negative-accuracy",
            "모두 음성으로 예측한 정확도", "correct/total", "Rational(correct,total)",
            0.843, "0.843", 5e-4),
        "ml-09-06-reliability-curve": _numeric(
            {"observed": 1.0, "predicted": 0.833}, "high-bin-gap",
            "high bin의 관측-예측 격차", "observed-predicted", "observed-predicted",
            0.167, "+0.167", 5e-4),
        "ml-09-06-error-slice-heatmap": _numeric(
            {"tp": 1, "fn": 1}, "age-over-35-recall", "age>=35 슬라이스 재현율",
            "tp/(tp+fn)", "Rational(tp,tp+fn)", 0.5, "0.500"),
        "ml-09-07-observation-gap": _numeric(
            {"observation_end": 9, "label_month": 12}, "planning-gap-months",
            "관측 종료부터 라벨까지의 계획 간격", "label_month-observation_end",
            "label_month-observation_end", 3, "계획 간격 10-12"),
        "ml-09-07-delayed-label-dashboard": _numeric(
            {"reference": [40, 30, 20, 10], "live": [25, 25, 25, 25]},
            "score-drift-psi", "점수 구간 분포의 PSI", "VIZMATH.psi(reference,live)",
            "sum((Rational(l,sum(live))-Rational(r,sum(reference)))*log(Rational(l,sum(live))/Rational(r,sum(reference))) for r,l in zip(reference,live))",
            0.2282, "0.2282", 5e-5),
    })
    return d
