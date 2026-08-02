"""Independent numeric contracts for the chapter-15 visual assets."""
from __future__ import annotations


VIZMATH_JS = r"""var VIZMATH=(function(){
function sum(xs){return xs.reduce(function(a,b){return a+b;},0);}
function mean(xs){return sum(xs)/xs.length;}
function countInBin(xs,lo,hi){return xs.filter(function(x){return x>=lo&&x<hi;}).length;}
function worstBandGap(ys,x,slope,intercept,band){var center=intercept+slope*x;return Math.max.apply(null,ys.map(function(y){return Math.max(0,Math.abs(y-center)-band);}));}
function roundedShiftMargin(points,shift){function f(x,y){return y-(387-(414/540)*(x-210));}var margins=[];points.forEach(function(p){if(f(p[0],p[1])<0)margins.push(-f(p[0]+shift,p[1]));});return Math.round(mean(margins));}
return {sum:sum,mean:mean,countInBin:countInBin,worstBandGap:worstBandGap,roundedShiftMargin:roundedShiftMargin};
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
        "global-local-explanations-v1",
        "global-local-explanations-v2",
        "global-local-explanations-v5",
        "global-local-explanations-v6",
        "shap-correlated-features-v6",
        "sensitive-attributes-slice-v2",
        "sensitive-attributes-slice-v6",
        "fairness-metrics-tradeoff-v1",
        "robustness-model-card-v3",
        "robustness-model-card-v5",
        "robustness-model-card-v6",
    )}
    d.update({
        "global-local-explanations-v3": _numeric(
            {"parts": [-0.04, -0.27, 0.16, -0.04, 2.04]}, "row-a-logit",
            "사례 A의 지역 기여 합", "VIZMATH.sum(parts)", "sum(parts)",
            1.85, "1.85"),
        "global-local-explanations-v4": _numeric(
            {"baseline": 0.30, "parts": [1.20, 0.25, 0.15]}, "population-prediction",
            "전체 집단 기준의 예측 합", "baseline+VIZMATH.sum(parts)",
            "baseline+sum(parts)", 1.90, "1.90"),
        "permutation-pdp-ale-v1": _numeric(
            {"observed": [0.2, 0.5, 0.9, 1.4, 1.8, 2.3], "lo": 0.5, "hi": 1.0},
            "ale-bin-support", "ALE 구간 안의 행 수",
            "VIZMATH.countInBin(observed,lo,hi)",
            "sum(1 for x in observed if lo <= x < hi)", 2, "6개 중 2개"),
        "permutation-pdp-ale-v2": _numeric(
            {"means": [0.086, 0.136, 0.168, -0.004, 0.002]}, "largest-mean-drop",
            "8회 순열에서 가장 큰 평균 정확도 감소", "Math.max.apply(null,means)",
            "max(means)", 0.168, "0.168"),
        "permutation-pdp-ale-v3": _numeric(
            {"solo_drops": [0.136, 0.140]}, "solo-drop-sum",
            "상관 특징 두 개의 개별 감소량 합", "VIZMATH.sum(solo_drops)",
            "sum(solo_drops)", 0.276, "0.276"),
        "permutation-pdp-ale-v4": _numeric(
            {"pdp_left": 0.05, "pdp_right": 0.05, "x_left": -2, "x_right": 2},
            "pdp-slope", "상반된 ICE가 상쇄된 PDP 기울기",
            "(pdp_right-pdp_left)/(x_right-x_left)",
            "(pdp_right-pdp_left)/(x_right-x_left)", 0.0, "0.00"),
        "permutation-pdp-ale-v5": _numeric(
            {"synthetic_y": [0.55, 1.1, 1.45, 2.05, 2.55, 3.0, 3.5], "grid_x": 1.5,
             "slope": 0.9, "intercept": 2.0, "band": 0.8},
            "worst-support-gap", "x1=1.5에서 관측 띠 밖 최대 거리",
            "VIZMATH.worstBandGap(synthetic_y,grid_x,slope,intercept,band)",
            "max([max(0,Abs(y-(intercept+slope*grid_x))-band) for y in synthetic_y])",
            2.0, "2.00"),
        "permutation-pdp-ale-v6": _numeric(
            {"start": -2.66, "effects": [0.22, 1.83, 3.67]}, "ale-final-value",
            "지역 효과를 누적한 마지막 ALE", "start+VIZMATH.sum(effects)",
            "start+sum(effects)", 3.06, "3.06"),
        "shap-correlated-features-v1": _numeric(
            {"baseline": -0.30, "phi": [0.80, -0.60, 1.10]}, "shap-additivity",
            "logit 척도의 SHAP 가산 합", "baseline+VIZMATH.sum(phi)",
            "baseline+sum(phi)", 1.0, "1.00"),
        "shap-correlated-features-v2": _numeric(
            {"baseline": 0.30, "coalition_gains": [0.22, 0.09, 0.13]},
            "full-coalition-prediction", "빈 연합에서 전체 연합까지의 예측 합",
            "baseline+VIZMATH.sum(coalition_gains)",
            "baseline+sum(coalition_gains)", 0.74, "0.74"),
        "shap-correlated-features-v3": _numeric(
            {"baseline": 0.90, "phi": [1.20, 0.00, 0.80]}, "population-background-sum",
            "전체 집단 배경에서 같은 예측으로 가는 SHAP 합",
            "baseline+VIZMATH.sum(phi)", "baseline+sum(phi)", 2.90, "2.90"),
        "shap-correlated-features-v4": _numeric(
            {"feature_a": 1.40, "feature_b": 0.10}, "correlated-pair-sum",
            "상관 특징 A와 B의 안정적인 기여 합", "feature_a+feature_b",
            "feature_a+feature_b", 1.50, "1.50"),
        "shap-correlated-features-v5": _numeric(
            {"slice_x_abs_phi": [0.20, 0.55, 0.10]}, "slice-x-top-mean-abs-phi",
            "slice X에서 가장 큰 평균 절대 SHAP", "Math.max.apply(null,slice_x_abs_phi)",
            "max(slice_x_abs_phi)", 0.55, "0.55"),
        "sensitive-attributes-slice-v1": _numeric(
            {"tp": 3, "tn": 7, "total": 14}, "overall-accuracy",
            "전체 혼동행렬의 정확도", "(tp+tn)/total", "Rational(tp+tn,total)",
            0.71, "0.71", 0.005),
        "sensitive-attributes-slice-v3": _numeric(
            {"wilson_lo": 0.490, "wilson_hi": 0.943}, "wilson-width-n10",
            "n=10 슬라이스 Wilson 구간 폭", "wilson_hi-wilson_lo",
            "wilson_hi-wilson_lo", 0.453, "0.453"),
        "sensitive-attributes-slice-v4": _numeric(
            {"supports": [14000, 4600, 540, 12]}, "deepest-slice-support",
            "가장 깊은 교차 슬라이스의 지지도", "Math.min.apply(null,supports)",
            "min(supports)", 12, True),
        "sensitive-attributes-slice-v5": _numeric(
            {"tpr_a": 0.85, "tpr_b": 0.60}, "threshold-040-tpr-gap",
            "공통 임곗값 0.40의 TPR 격차", "tpr_a-tpr_b",
            "tpr_a-tpr_b", 0.25, "0.25"),
        "fairness-metrics-tradeoff-v2": _numeric(
            {"tp": 3, "fp": 1, "fn": 1, "tn": 3}, "group-a-selection-rate",
            "집단 A의 선택률", "(tp+fp)/(tp+fp+fn+tn)",
            "Rational(tp+fp,tp+fp+fn+tn)", 0.50, "0.50"),
        "fairness-metrics-tradeoff-v3": _numeric(
            {"caught": 6, "actual_positives": 8}, "low-threshold-a-tpr",
            "낮은 임곗값에서 집단 A의 TPR", "caught/actual_positives",
            "Rational(caught,actual_positives)", 0.75, "0.75"),
        "fairness-metrics-tradeoff-v4": _numeric(
            {"fprs": [0, 0.05, 0.12, 0.22, 0.35, 0.5, 0.7, 1],
             "group_a_tpr": [0, 0.35, 0.55, 0.70, 0.82, 0.90, 0.96, 1],
             "target_fpr": 0.35},
            "group-a-tpr-at-aggressive-target", "FPR 0.35에서 집단 A 곡선의 TPR",
            "group_a_tpr[fprs.indexOf(target_fpr)]",
            "group_a_tpr[fprs.index(target_fpr)]", 0.82, "0.82"),
        "fairness-metrics-tradeoff-v5": _numeric(
            {"utilities": [0.88, 0.83, 0.91]}, "maximum-utility",
            "세 우선순위 중 최대 효용", "Math.max.apply(null,utilities)",
            "max(utilities)", 0.91, "0.91"),
        "fairness-metrics-tradeoff-v6": _numeric(
            {"tpr_a": 1.00, "tpr_b": 0.67}, "common-threshold-tpr-gap",
            "공통 임곗값 정책의 TPR 격차", "tpr_a-tpr_b",
            "tpr_a-tpr_b", 0.33, "0.33"),
        "robustness-model-card-v1": _numeric(
            {"measured_auc_drops": [0.059, 0.135]}, "largest-measured-auc-drop",
            "측정된 스트레스 중 최대 AUC 감소", "Math.max.apply(null,measured_auc_drops)",
            "max(measured_auc_drops)", 0.135, "0.135"),
        "robustness-model-card-v2": _numeric(
            {"points": [[300, 272], [390, 306.5], [345, 157], [525, 249], [600, 134], [660, 65], [435, 99.5], [570, 318], [690, 157], [270, 122.5], [495, 53.5], [615, 214.5]], "shift": 105},
            "systematic-shift-margin", "체계적 이동 뒤 class A 평균 여유(반올림)",
            "VIZMATH.roundedShiftMargin(points,shift)",
            "round(sum([-(p[1]-(387-Rational(414,540)*((p[0]+shift)-210))) for p in points if p[1]-(387-Rational(414,540)*(p[0]-210)) < 0])/sum(1 for p in points if p[1]-(387-Rational(414,540)*(p[0]-210)) < 0))",
            44, "44 px"),
        "robustness-model-card-v4": _numeric(
            {"baseline": 0.84, "drop": -0.20}, "small-slice-after-stress",
            "작은 슬라이스의 스트레스 이후 지표", "baseline+drop",
            "baseline+drop", 0.64, "0.64"),
    })
    return d
