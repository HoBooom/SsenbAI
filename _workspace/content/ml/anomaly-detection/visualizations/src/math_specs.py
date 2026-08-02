"""14장 숫자 시각자료의 독립 mathcheck 계약.

fixture는 렌더러와 같은 고정 데이터·seed를 재생하지만, 화면 계산은 순수 JS,
기준값은 claims[].ref의 정의식으로 각각 다시 계산합니다.
"""
from __future__ import annotations

import numpy as np
from sklearn.ensemble import IsolationForest
from sklearn.neighbors import LocalOutlierFactor
from sklearn.preprocessing import StandardScaler
from sklearn.svm import OneClassSVM


VIZMATH_JS = r"""var VIZMATH=(function(){
  function sum(xs){return xs.reduce(function(a,b){return a+b;},0);}
  function mean(xs){return sum(xs)/xs.length;}
  function countGe(xs,t){return xs.filter(function(x){return x>=t;}).length;}
  function countLe(xs,t){return xs.filter(function(x){return x<=t;}).length;}
  function countLt(xs,t){return xs.filter(function(x){return x<t;}).length;}
  function episodes(xs,t,c){var hs=[],last=-1e9; xs.forEach(function(x,i){
    if(x>=t && i-last>=c){hs.push(i);last=i;}}); return hs.length;}
  function colMean(a,j){return mean(a.map(function(r){return r[j];}));}
  function sqdist(a,b){return sum(a.map(function(x,i){var d=x-b[i];return d*d;}));}
  function standardized(rows){var d=rows[0].length, mu=[],sd=[];
    for(var j=0;j<d;j++){mu[j]=mean(rows.map(function(r){return r[j];}));
      sd[j]=Math.sqrt(mean(rows.map(function(r){var z=r[j]-mu[j];return z*z;})));}
    return rows.map(function(r){return r.map(function(x,j){return (x-mu[j])/sd[j];});});}
  function kthDistance(points,probe,k){var ds=points.map(function(p){return Math.sqrt(sqdist(p,probe));});
    ds.sort(function(a,b){return a-b;}); return ds[Math.min(k,ds.length-1)];}
  function topIndices(scores,k){return scores.map(function(x,i){return [x,i];})
    .sort(function(a,b){return b[0]-a[0];}).slice(0,k).map(function(x){return x[1];});}
  function caught(labels,scores,k){return sum(topIndices(scores,k).map(function(i){return labels[i];}));}
  function precision(labels,scores,k){return caught(labels,scores,k)/k;}
  function recall(labels,scores,k){return caught(labels,scores,k)/sum(labels);}
  function kthDesc(xs,k){var a=xs.slice().sort(function(a,b){return b-a;});return a[k-1];}
  function argmin(xs){var m=0;for(var i=1;i<xs.length;i++)if(xs[i]<xs[m])m=i;return m;}
  function argmax(xs){var m=0;for(var i=1;i<xs.length;i++)if(xs[i]>xs[m])m=i;return m;}
  function bestAlerts(alerts,tp,totalFaults,missCost,capacity){var bi=-1,bc=Infinity;
    alerts.forEach(function(a,i){if(a<=capacity){var c=a+(totalFaults-tp[i])*missCost;
      if(c<bc){bc=c;bi=i;}}});return alerts[bi];}
  function lof(lrd,neighbors,target){return mean(neighbors[target].map(function(i){return lrd[i];}))/lrd[target];}
  function wilsonWidth(p,n,z){var den=1+z*z/n;
    var half=z*Math.sqrt(p*(1-p)/n+z*z/(4*n*n))/den;return 2*half;}
  function uniqueCount(xs){return new Set(xs).size;}
  function minutes(a,b){return b-a;}
  function windowFault(windows,i){return windows[i].slice(2).reduce(function(a,b){return a+b;},0);}
  function ocsvmDecision(m){var q=m.probe.map(function(x,j){return (x-m.mean[j])/m.scale[j];});
    var s=m.intercept; for(var i=0;i<m.support.length;i++){
      s+=m.coef[i]*Math.exp(-m.gamma*sqdist(q,m.support[i]));} return s;}
  return {sum:sum,mean:mean,countGe:countGe,countLe:countLe,countLt:countLt,
    episodes:episodes,colMean:colMean,sqdist:sqdist,standardized:standardized,
    kthDistance:kthDistance,caught:caught,precision:precision,recall:recall,
    kthDesc:kthDesc,argmin:argmin,argmax:argmax,bestAlerts:bestAlerts,lof:lof,
    wilsonWidth:wilsonWidth,uniqueCount:uniqueCount,minutes:minutes,
    windowFault:windowFault,ocsvmDecision:ocsvmDecision};
})();
if(typeof module!=='undefined')module.exports=VIZMATH;"""


def _claim(cid, js, ref, value, *, in_asset=False, tol=1e-9, shown_as=""):
    out = {"id": cid, "shown_as": shown_as or cid, "js": js, "ref": ref,
           "value": float(value), "tol": tol}
    if in_asset:
        out["in_asset"] = in_asset
    return out


def _spec(fixture, claims):
    return {"kind": "numeric", "fixture": fixture, "claims": claims}


def _py(v):
    return np.asarray(v).tolist()


def build_math_specs():
    specs = {}

    # 14.1 — definition, timeline, episode, provenance, training-window contracts.
    fx = {"torque": 65, "limits": [80, 55]}
    specs["defining-anomalies-v1"] = _spec(fx, [
        _claim("context_alert_count", "limits.filter(x=>torque>x).length",
               "sum([int(torque > x) for x in limits])", 1,
               in_asset="상한 55")])

    t = np.arange(60)
    base = 50 + 4 * np.sin(t / 6.0)
    point = base.copy(); point[30] = 92
    fx = {"minutes": len(t), "point": _py(point), "threshold": 70}
    specs["defining-anomalies-v2"] = _spec(fx, [
        _claim("point_peak_excess", "Math.max(...point)-threshold",
               "max(point)-threshold", 22, in_asset="60분")])

    scores = [0.1, 0.2, 0.85, 0.9, 0.88, 0.3, 0.2, 0.1, 0.15, 0.92,
              0.95, 0.4, 0.2, 0.1, 0.12, 0.9, 0.93, 0.91, 0.2, 0.1]
    fx = {"scores": scores, "threshold": 0.8}
    specs["defining-anomalies-v3"] = _spec(fx, [
        _claim("raw_hits", "VIZMATH.countGe(scores,threshold)",
               "sum([int(x >= threshold) for x in scores])", 8, in_asset="원시 hits = 8"),
        _claim("episodes_c2", "VIZMATH.episodes(scores,threshold,2)",
               "(lambda hs: (lambda out: ([out.append(h) for h in hs if not out or h-out[-1] >= 2], len(out))[1])([]))([i for i,x in enumerate(scores) if x >= threshold])",
               5, in_asset="emitted episodes = 5"),
        _claim("episodes_c4", "VIZMATH.episodes(scores,threshold,4)",
               "(lambda hs: (lambda out: ([out.append(h) for h in hs if not out or h-out[-1] >= 4], len(out))[1])([]))([i for i,x in enumerate(scores) if x >= threshold])",
               3, in_asset="emitted episodes = 3")])

    fx = {"features": ["air", "process", "rpm", "torque", "tool_wear", "type"],
          "rows": 10000}
    specs["defining-anomalies-v4"] = _spec(fx, [
        _claim("model_feature_count", "features.length", "len(features)", 6,
               in_asset="모델 입력 특징:  6")])

    fx = {"windows": [[1, 6], [18, 26]], "incident_day": 21}
    specs["defining-anomalies-v5"] = _spec(fx, [
        _claim("incident_overlap_count",
               "windows.filter(w=>w[0]<=incident_day&&incident_day<=w[1]).length",
               "sum([int(w[0] <= incident_day <= w[1]) for w in windows])", 1)])

    # 14.2 — manual cuts, measured sklearn paths/scores, and illustrative arrays.
    fx = {"path_lengths": [1, 5]}
    specs["isolation-forest-v1"] = _spec(fx, [
        _claim("shortest_manual_path", "Math.min(...path_lengths)",
               "min(path_lengths)", 1, in_asset="절단 to isolate = 1")])

    X = np.array([[0.0], [0.1], [-0.1], [0.2], [-0.2], [0.05], [-0.05], [3.0]])
    probes = np.array([[0.0], [0.18], [3.0]])
    model = IsolationForest(n_estimators=5, max_samples=8, contamination=0.125,
                            random_state=2, n_jobs=1).fit(X)
    dm = np.vstack([np.asarray(tree.decision_path(probes).sum(axis=1)).ravel().astype(int) - 1
                    for tree in model.estimators_])
    fx = {"depths": _py(dm)}
    specs["isolation-forest-v2"] = _spec(fx, [
        _claim("center_mean_depth", "VIZMATH.colMean(depths,0)",
               "sum([r[0] for r in depths])/len(depths)", dm[:, 0].mean(), in_asset="[3.0, 3.0, 1.0]"),
        _claim("outlier_mean_depth", "VIZMATH.colMean(depths,2)",
               "sum([r[2] for r in depths])/len(depths)", dm[:, 2].mean(), in_asset="[3.0, 3.0, 1.0]")])

    model = IsolationForest(n_estimators=8, max_samples=8, contamination=0.125,
                            random_state=0, n_jobs=1).fit(X)
    raw = model.score_samples(X); off = float(model.offset_); dec = model.decision_function(X)
    fx = {"raw": _py(raw), "offset": off}
    specs["isolation-forest-v3"] = _spec(fx, [
        _claim("normal_decision", "raw[0]-offset", "raw[0]-offset", dec[0],
               in_asset=f"decision={dec[0]:.3f}", tol=1e-12),
        _claim("outlier_decision", "raw[7]-offset", "raw[7]-offset", dec[7],
               in_asset=f"decision={dec[7]:.3f}", tol=1e-12)])

    fx = {"trees": [10, 25, 50, 100, 200], "jaccard": [0.62, 0.78, 0.88, 0.93, 0.94],
          "latency": [1.0, 2.4, 4.7, 9.2, 18.1]}
    specs["isolation-forest-v4"] = _spec(fx, [
        _claim("late_jaccard_gain", "jaccard[4]-jaccard[3]",
               "jaccard[-1]-jaccard[-2]", 0.01, tol=1e-12),
        _claim("late_latency_gain", "latency[4]-latency[3]",
               "latency[-1]-latency[-2]", 8.9, tol=1e-12)])

    fx = {"noise": [0, 10, 100], "signal_ratio": [0.98, 0.61, 0.18],
          "precision": [0.90, 0.68, 0.34], "overlap": [0.94, 0.72, 0.41]}
    specs["isolation-forest-v5"] = _spec(fx, [
        _claim("signal_ratio_drop", "signal_ratio[0]-signal_ratio[2]",
               "signal_ratio[0]-signal_ratio[-1]", 0.80, in_asset="0.18", tol=1e-12)])

    # 14.3 — LOF definition, kth-neighbor radius, RBF sensitivity, scaling.
    rng = np.random.default_rng(4)
    dense = rng.normal(0, 0.35, size=(15, 2)) + np.array([3.0, 3.5])
    sparse = rng.normal(0, 1.1, size=(12, 2)) + np.array([8.5, 3.5])
    local_out = np.array([[4.4, 4.6]]); far_norm = np.array([[8.5, 3.5]])
    pts = np.vstack([dense, sparse, local_out])
    lof = LocalOutlierFactor(n_neighbors=5); lof.fit_predict(pts)
    _dist, neighbors = lof.kneighbors()
    local_i = int(np.argmin(np.linalg.norm(pts - local_out[0], axis=1)))
    far_i = int(np.argmin(np.linalg.norm(pts - far_norm[0], axis=1)))
    fx = {"lrd": _py(lof._lrd), "neighbors": _py(neighbors),
          "local_i": local_i, "far_i": far_i}
    specs["lof-ocsvm-density-v1"] = _spec(fx, [
        _claim("local_lof", "VIZMATH.lof(lrd,neighbors,local_i)",
               "sum([lrd[i] for i in neighbors[local_i]])/(len(neighbors[local_i])*lrd[local_i])",
               -lof.negative_outlier_factor_[local_i], in_asset="LOF = 3.08", tol=1e-12),
        _claim("far_lof", "VIZMATH.lof(lrd,neighbors,far_i)",
               "sum([lrd[i] for i in neighbors[far_i]])/(len(neighbors[far_i])*lrd[far_i])",
               -lof.negative_outlier_factor_[far_i], in_asset="LOF = 1.03", tol=1e-12)])

    rng = np.random.default_rng(6)
    pts = np.vstack([rng.normal(0, 0.5, (12, 2)) + [3, 3],
                     rng.normal(0, 0.5, (12, 2)) + [7, 4],
                     rng.normal(0, 0.5, (6, 2)) + [5, 1.5]])
    probe = np.array([3.2, 3.2]); ds = np.sort(np.linalg.norm(pts - probe, axis=1))
    fx = {"points": _py(pts), "probe": _py(probe)}
    specs["lof-ocsvm-density-v2"] = _spec(fx, [
        _claim(f"radius_k{k}", f"VIZMATH.kthDistance(points,probe,{k})",
               f"sorted([sp.sqrt(sum([(p[j]-probe[j])**2 for j in range(len(probe))])) for p in points])[{k}]",
               ds[k], in_asset=f"이웃 반경 = {ds[k]:.2f}", tol=1e-12) for k in (3, 10, 29)])

    rng = np.random.default_rng(0)
    Xtr = np.r_[rng.normal(0, 0.6, (40, 2)), rng.normal([2.5, 2.5], 0.5, (25, 2))]
    probe = np.array([4.0, 4.0]); models = {}; claims = []
    for key, gamma in (("g01", 0.1), ("g05", 0.5), ("g30", 3.0)):
        scaler = StandardScaler().fit(Xtr)
        oc = OneClassSVM(kernel="rbf", gamma=gamma, nu=0.1).fit(scaler.transform(Xtr))
        value = float(oc.decision_function(scaler.transform([probe]))[0])
        models[key] = {
            "probe": _py(probe), "mean": _py(scaler.mean_), "scale": _py(scaler.scale_),
            "support": _py(oc.support_vectors_), "coef": _py(oc.dual_coef_.ravel()),
            "intercept": float(oc.intercept_[0]), "gamma": gamma,
        }
        ref = (
            f"sum([models['{key}']['coef'][i]*exp(-models['{key}']['gamma']*"
            f"sum([((models['{key}']['probe'][j]-models['{key}']['mean'][j])/"
            f"models['{key}']['scale'][j]-models['{key}']['support'][i][j])**2 "
            f"for j in range(2)])) for i in range(len(models['{key}']['support']))])"
            f"+models['{key}']['intercept']"
        )
        claims.append(_claim(f"probe_decision_{key}", f"VIZMATH.ocsvmDecision(models.{key})",
                             ref, value, in_asset=f"decision={value:.3f}", tol=1e-10))
    specs["lof-ocsvm-density-v4"] = _spec({"models": models}, claims)

    P = np.array([[1000., 40.], [1200., 42.], [1050., 60.]])
    Q = (P - P.mean(0)) / P.std(0)
    fx = {"points": _py(P)}
    specs["lof-ocsvm-density-v5"] = _spec(fx, [
        _claim("raw_d01_sq", "VIZMATH.sqdist(points[0],points[1])",
               "sum([(points[0][j]-points[1][j])**2 for j in range(2)])", 40004,
               in_asset="40004.000"),
        _claim("raw_d02_sq", "VIZMATH.sqdist(points[0],points[2])",
               "sum([(points[0][j]-points[2][j])**2 for j in range(2)])", 2900,
               in_asset="2900.000"),
        _claim("scaled_d01_sq", "VIZMATH.sqdist(VIZMATH.standardized(points)[0],VIZMATH.standardized(points)[1])",
               "sum([((points[0][j]-sum([r[j] for r in points])/len(points))/(sum([(r[j]-sum([q[j] for q in points])/len(points))**2 for r in points])/len(points))**0.5 - (points[1][j]-sum([r[j] for r in points])/len(points))/(sum([(r[j]-sum([q[j] for q in points])/len(points))**2 for r in points])/len(points))**0.5)**2 for j in range(2)])",
               float(np.sum((Q[0]-Q[1])**2)), in_asset=f"{np.sum((Q[0]-Q[1])**2):.3f}", tol=1e-9)])

    # 14.4 — measured sklearn distributions and fixed policy/cost fixtures.
    rng = np.random.default_rng(3)
    Xc = np.r_[rng.normal(0, 1, size=(28, 2)), [[3.8, 3.6], [-3.6, 3.2]]]
    model = IsolationForest(n_estimators=60, max_samples=16, contamination=0.1,
                            random_state=0, n_jobs=1).fit(Xc)
    raw = model.score_samples(Xc); off = float(model.offset_)
    strict, loose = off - 0.06, off + 0.045
    fx = {"raw": _py(raw), "offset": off, "strict": strict, "loose": loose}
    specs["contamination-alert-threshold-v1"] = _spec(fx, [
        _claim("model_negative_count", "VIZMATH.countLt(raw,offset)",
               "sum([int(x < offset) for x in raw])", 3, in_asset="decision&lt;0) = 3"),
        _claim("strict_alert_count", "VIZMATH.countLt(raw,strict)",
               "sum([int(x < strict) for x in raw])", 2, in_asset="운영 알림 = 2"),
        _claim("loose_alert_count", "VIZMATH.countLt(raw,loose)",
               "sum([int(x < loose) for x in raw])", 5, in_asset="운영 알림 = 5")])

    rng = np.random.default_rng(5)
    Xc = np.r_[rng.normal(0, 1, size=(300, 2)), rng.normal(4, 0.6, size=(18, 2))]
    model = IsolationForest(n_estimators=100, max_samples=64, contamination=0.05,
                            random_state=0, n_jobs=1).fit(Xc)
    raw = model.score_samples(Xc); fx = {"raw": _py(raw)}; claims = []
    for pct in (1, 5, 10):
        cut = float(np.percentile(raw, pct)); cnt = int((raw <= cut).sum())
        claims.append(_claim(f"tail_count_{pct}", f"VIZMATH.countLe(raw,{cut!r})",
                             f"sum([int(x <= {cut!r}) for x in raw])", cnt,
                             in_asset=f"flagged -1 = {cnt} of 318"))
    specs["contamination-alert-threshold-v2"] = _spec(fx, claims)

    scores = [-0.62, -0.11, 0.05, -0.33, 0.14, -0.05]
    fx = {"scores": scores}
    specs["contamination-alert-threshold-v3"] = _spec(fx, [
        _claim("correct_head", "VIZMATH.argmin(scores)", "scores.index(min(scores))", 0,
               in_asset="r0  원시=-0.62"),
        _claim("reversed_head", "VIZMATH.argmax(scores)", "scores.index(max(scores))", 4,
               in_asset="r4  원시=+0.14")])

    rng = np.random.default_rng(11)
    baseline = np.clip(rng.normal(0.32, 0.12, 120), 0, 1); shifted = np.clip(baseline + 0.20, 0, 1)
    fx = {"baseline": _py(baseline), "shifted": _py(shifted), "threshold": 0.60, "k": 12}
    specs["contamination-alert-threshold-v4"] = _spec(fx, [
        _claim("baseline_threshold_count", "VIZMATH.countGe(baseline,threshold)",
               "sum([int(x >= threshold) for x in baseline])", int((baseline >= .6).sum()),
               in_asset="임계선(threshold) 알림 = 1"),
        _claim("shifted_threshold_count", "VIZMATH.countGe(shifted,threshold)",
               "sum([int(x >= threshold) for x in shifted])", int((shifted >= .6).sum()),
               in_asset="임계선(threshold) 알림 = 30")])

    alerts = [3, 5, 8, 12, 18, 25, 35, 50]; tp = [2, 3, 4, 5, 6, 6, 6, 6]
    fx = {"alerts": alerts, "tp": tp, "total_faults": 6, "capacity": 20}
    specs["contamination-alert-threshold-v5"] = _spec(fx, [
        _claim("best_low_miss_cost", "VIZMATH.bestAlerts(alerts,tp,total_faults,3,capacity)",
               "sorted([(alerts[i]+(total_faults-tp[i])*3,alerts[i]) for i in range(len(alerts)) if alerts[i] <= capacity])[0][1]",
               5, in_asset="알림 5건"),
        _claim("best_high_miss_cost", "VIZMATH.bestAlerts(alerts,tp,total_faults,30,capacity)",
               "sorted([(alerts[i]+(total_faults-tp[i])*30,alerts[i]) for i in range(len(alerts)) if alerts[i] <= capacity])[0][1]",
               18, in_asset="알림 18건")])

    # 14.5 — queue fixture, audit coverage, time lock, and Wilson uncertainty.
    labels = [0,1,0,0,1,0,0,1,0,0,0,0,1,0,0,0,0,0,0,0]
    scores = [0.30,0.98,0.72,0.20,0.91,0.50,0.42,0.82,0.61,0.55,
              0.48,0.39,0.76,0.28,0.25,0.18,0.15,0.12,0.08,0.05]
    fx = {"labels": labels, "scores": scores}; claims = []
    for k in (5, 10, 20):
        caught = sum(labels[i] for i in np.argsort(-np.array(scores))[:k])
        precision = caught / k; recall = caught / sum(labels)
        claims.extend([
            _claim(f"caught_k{k}", f"VIZMATH.caught(labels,scores,{k})",
                   f"sum([labels[i] for i in sorted(range(len(scores)), key=lambda i: -scores[i])[:{k}]])",
                   caught, in_asset=f"{caught} / 4"),
            _claim(f"precision_k{k}", f"VIZMATH.precision(labels,scores,{k})",
                   f"sum([labels[i] for i in sorted(range(len(scores)), key=lambda i: -scores[i])[:{k}]])/{k}",
                   precision, in_asset=f"{precision:.3f}"),
            _claim(f"recall_k{k}", f"VIZMATH.recall(labels,scores,{k})",
                   f"sum([labels[i] for i in sorted(range(len(scores)), key=lambda i: -scores[i])[:{k}]])/sum(labels)",
                   recall, in_asset=f"{recall:.3f}")])
    specs["evaluation-scarce-labels-v2"] = _spec(fx, claims)

    rng = np.random.default_rng(21); scores = np.clip(rng.beta(2, 5, 400), 0, 1)
    top_cut = float(np.sort(scores)[::-1][19])
    fx = {"scores": _py(scores), "top_cut": top_cut}
    specs["evaluation-scarce-labels-v3"] = _spec(fx, [
        _claim("top_queue_size", "VIZMATH.countGe(scores,top_cut)",
               "sum([int(x >= top_cut) for x in scores])", 20, in_asset="상위 20건 큐")])

    windows = [[12, 16, 2], [16, 20, 3], [20, 24, 5]]
    fx = {"windows": windows, "maturity_lag": 3}
    specs["evaluation-scarce-labels-v4"] = _spec(fx, [
        _claim("month3_mature_faults", "VIZMATH.windowFault(windows,2)",
               "sum(windows[2][2:])", 5, in_asset="고장 5건")])

    cases = {"n4": (3,4,1), "n400": (300,400,1), "n400c": (300,400,4)}
    fx = {"cases": cases, "z": 1.96}; claims = []
    for key, (tpv, n, deff) in cases.items():
        p = tpv/n; eff = n/deff
        den = 1 + 1.96**2/eff
        width = 2*1.96*np.sqrt(p*(1-p)/eff + 1.96**2/(4*eff**2))/den
        shown = {"n4":"0.65", "n400":"0.08", "n400c":"0.17"}[key]
        claims.append(_claim(f"wilson_width_{key}",
                             f"VIZMATH.wilsonWidth(cases.{key}[0]/cases.{key}[1],cases.{key}[1]/cases.{key}[2],z)",
                             f"2*z*sqrt((Rational({tpv},{n}))*(1-Rational({tpv},{n}))/Rational({n},{deff}) + z*z/(4*Rational({n},{deff})**2))/(1+z*z/Rational({n},{deff}))",
                             width, in_asset=shown, tol=1e-9))
    specs["evaluation-scarce-labels-v5"] = _spec(fx, claims)

    # 14.6 — episode policy, schema gate, version matrix, review lineage, delayed metrics.
    scores = [0.20,0.30,0.25,0.40,0.92,0.94,0.91,0.95,0.93,0.35,
              0.28,0.22,0.30,0.25,0.90,0.92,0.31,0.20,0.24,0.28]
    fx = {"scores": scores, "threshold": 0.90}
    specs["sensor-anomaly-ops-review-v1"] = _spec(fx, [
        _claim("raw_hits", "VIZMATH.countGe(scores,threshold)",
               "sum([int(x >= threshold) for x in scores])", 7, in_asset="hits = 7"),
        _claim("episodes_c2", "VIZMATH.episodes(scores,threshold,2)",
               "(lambda hs: (lambda out: ([out.append(h) for h in hs if not out or h-out[-1] >= 2], len(out))[1])([]))([i for i,x in enumerate(scores) if x >= threshold])", 4,
               in_asset="emitted episodes = 4"),
        _claim("episodes_c8", "VIZMATH.episodes(scores,threshold,8)",
               "(lambda hs: (lambda out: ([out.append(h) for h in hs if not out or h-out[-1] >= 8], len(out))[1])([]))([i for i,x in enumerate(scores) if x >= threshold])", 2,
               in_asset="emitted episodes = 2")])

    fx = {"payload_torque": 4500, "max_torque": 1000}
    specs["sensor-anomaly-ops-review-v2"] = _spec(fx, [
        _claim("unit_range_violation", "payload_torque>max_torque?1:0",
               "int(payload_torque > max_torque)", 1, in_asset="토크 = 4500")])

    fx = {"counts": [[8,14],[9,15]]}
    specs["sensor-anomaly-ops-review-v3"] = _spec(fx, [
        _claim("policy_delta", "counts[0][1]-counts[0][0]",
               "counts[0][1]-counts[0][0]", 6, in_asset="8 -&gt; 알림 14건"),
        _claim("detector_delta", "counts[1][0]-counts[0][0]",
               "counts[1][0]-counts[0][0]", 1, in_asset="8 -&gt; 알림 9건")])

    fx = {"episode_a": [12,18], "episode_b": [3,5]}
    specs["sensor-anomaly-ops-review-v4"] = _spec(fx, [
        _claim("episode_a_minutes", "VIZMATH.minutes(episode_a[0],episode_a[1])",
               "episode_a[1]-episode_a[0]", 6, in_asset="09:12-09:18"),
        _claim("episode_b_minutes", "VIZMATH.minutes(episode_b[0],episode_b[1])",
               "episode_b[1]-episode_b[0]", 2, in_asset="14:03-14:05")])

    fx = {"lineage_ids": [1042,88,51,19]}
    specs["sensor-anomaly-ops-review-v5"] = _spec(fx, [
        _claim("unique_lineage_ids", "VIZMATH.uniqueCount(lineage_ids)",
               "len({x for x in lineage_ids})", 4, in_asset="A-1042")])

    fx = {"alerts": 3, "events": 8, "tp": 2, "reviewed": 3,
          "caught": 4, "known_faults": 5, "lead_hours": 16, "lead_cases": 5}
    specs["sensor-anomaly-ops-review-v6"] = _spec(fx, [
        _claim("alert_rate", "alerts/events", "Rational(alerts,events)", 0.375,
               in_asset="0.375"),
        _claim("mature_precision", "tp/reviewed", "Rational(tp,reviewed)", 2/3,
               in_asset="0.667", tol=1e-12),
        _claim("mature_recall", "caught/known_faults", "Rational(caught,known_faults)", 0.8,
               in_asset="0.80", tol=1e-12),
        _claim("mean_lead_time", "lead_hours/lead_cases", "Rational(lead_hours,lead_cases)", 3.2,
               in_asset="3.2 h", tol=1e-12)])

    return specs
