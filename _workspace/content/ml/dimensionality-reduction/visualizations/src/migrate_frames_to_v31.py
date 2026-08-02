#!/usr/bin/env python3
"""Package 30 Korean-rerendered frame sets in self-contained DESIGN v3.1 HTML.

The v2 fixture values, state IDs, and order remain the provenance baseline, while
the current 73 WebP frames are deterministic Korean rerenders produced by the
``render_all*.py`` sources. Each HTML embeds the current frame bytes and records
their hashes so every state can be audited after migration.
"""
from __future__ import annotations

import base64
import hashlib
import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
INDEX = ROOT / "index.json"
REFINE = ROOT.parents[3] / "refine" / "ml-dimensionality-reduction" / "sections"

# At the app's narrowest 257 px iframe width, the stacked three-step UMAP
# contract needs 564 px. Keep measured safety headroom without inflating the
# other 29 assets, whose natural heights stay at or below 400 px.
MAX_HEIGHT_BY_ID = {"umap-neighborhoods-v1": 620}

LABELS = {
    "pca-axis-v1": ["주성분 1개", "주성분 2개"],
    "pca-axis-v2": ["0도", "30도", "주성분 각도"],
    "pca-axis-v3": ["원 단위", "표준 점수"],
    "pca-axis-v4": ["양의 축(+v)", "음의 축(-v)"],
    "pca-axis-v5": ["모두 통과", "열 순서 실패", "성분 hash 실패"],
    "explained-variance-reconstruction-v1": ["성분 5개", "성분 10개", "성분 20개", "성분 40개"],
    "explained-variance-reconstruction-v2": ["점 A", "점 B", "점 C"],
    "explained-variance-reconstruction-v3": ["성분 5개", "성분 20개", "성분 40개"],
    "explained-variance-reconstruction-v4": ["복원 MSE 강조", "지연 강조"],
    "explained-variance-reconstruction-v5": ["변화 없음", "0.05 이동"],
    "tsne-neighbor-map-v1": ["가까운 이웃", "먼 이웃"],
    "tsne-neighbor-map-v2": ["이웃 규모 10", "이웃 규모 30"],
    "tsne-neighbor-map-v3": ["초깃값 1", "초깃값 2", "초깃값 3"],
    "tsne-neighbor-map-v4": ["높은 overlap", "거짓 이웃"],
    "tsne-neighbor-map-v5": ["기준 설정", "perplexity 변경", "seed 변경"],
    "umap-neighborhoods-v1": ["모사 범위", "전체 계약"],
    "umap-neighborhoods-v2": ["조밀한 지역", "성긴 지역"],
    "umap-neighborhoods-v3": ["이웃 2개", "이웃 3개", "이웃 4개"],
    "umap-neighborhoods-v4": ["직선 거리", "방향 거리"],
    "umap-neighborhoods-v5": ["신뢰도 강조", "겹침 강조"],
    "visual-cluster-traps-v1": ["분리 0", "분리 5"],
    "visual-cluster-traps-v2": ["실루엣", "신뢰도", "이웃 겹침"],
    "visual-cluster-traps-v3": ["초깃값 1", "초깃값 2"],
    "visual-cluster-traps-v4": ["8×8 개수", "정답 label", "최근접 표본", "데이터 출처"],
    "visual-cluster-traps-v5": ["증거 묶음", "선택 배치", "사람 승인"],
    "embedding-projection-search-v1": ["아티팩트 v1", "아티팩트 v2"],
    "embedding-projection-search-v2": ["PCA 10차원", "PCA 30차원"],
    "embedding-projection-search-v3": ["PCA 10차원", "PCA 30차원"],
    "embedding-projection-search-v4": ["접근 허용", "접근 거부"],
    "embedding-projection-search-v5": ["shadow 검증", "원자 전환"],
}

# Every state exposes one decisive, independently recomputable quantity.  The
# numerator/denominator names intentionally describe the original frozen
# fixture rather than carrying an unexplained precomputed answer.
EVIDENCE = {
    "pca-axis-v1": ("kept_axes", "input_axes", [1, 2], [64, 64],
                    ["검증값 · 보존 축 1/64", "검증값 · 보존 축 2/64"]),
    "pca-axis-v2": ("projection_ss", "sample_count", [70.2976350738, 81.5372737075, 82.6292039491], [24, 24, 24],
                    ["검증값 · 투영 분산 2.929", "검증값 · 투영 분산 3.397", "검증값 · 최대 투영 분산 3.443"]),
    "pca-axis-v3": ("feature0_range", "feature1_range", [1200, 2.60700214], [13, 2.74064064],
                    ["검증값 · 두 특성 범위비 92.308", "검증값 · 두 특성 범위비 0.951"]),
    "pca-axis-v4": ("signed_dot", "axis_norm", [1.03, -1.03], [0.970824391947, 0.970824391947],
                    ["검증값 · 좌표 +1.061", "검증값 · 좌표 -1.061"]),
    "pca-axis-v5": ("passed_checks", "all_checks", [4, 3, 3], [4, 4, 4],
                    ["검증값 · 계약 통과 4/4", "검증값 · 계약 통과 3/4", "검증값 · 계약 통과 3/4"]),
    "explained-variance-reconstruction-v1": ("cumulative_variance", "whole_variance", [.545, .738, .8943, .988], [1, 1, 1, 1],
                    ["검증값 · 누적 분산 0.545", "검증값 · 누적 분산 0.738", "검증값 · 누적 분산 0.894", "검증값 · 누적 분산 0.988"]),
    "explained-variance-reconstruction-v2": ("residual_length", "unit_length", [1.81652168645, 2.48644457791, .766546385417], [1, 1, 1],
                    ["검증값 · 잔차 길이 1.817", "검증값 · 잔차 길이 2.486", "검증값 · 잔차 길이 0.767"]),
    "explained-variance-reconstruction-v3": ("retained_components", "input_axes", [5, 20, 40], [64, 64, 64],
                    ["검증값 · 성분 5/64", "검증값 · 성분 20/64", "검증값 · 성분 40/64"]),
    "explained-variance-reconstruction-v4": ("change_numerator", "change_baseline", [.00775 - .0009, 7.0], [.00775, 3.6],
                    ["검증값 · k=20→40 MSE 감소율 0.884", "검증값 · k=20→40 지연 배수 1.944"]),
    "explained-variance-reconstruction-v5": ("current_mse", "baseline_mse", [.00550, .00616], [.00550, .00550],
                    ["검증값 · 평균 MSE 비율 1.000", "검증값 · 평균 MSE 비율 1.120"]),
    "tsne-neighbor-map-v1": ("selected_weight", "all_weights", [.55989837, .01822429], [.9547845249, .9547845249],
                    ["검증값 · 가까운 이웃 확률 0.586", "검증값 · 먼 이웃 확률 0.019"]),
    "tsne-neighbor-map-v2": ("within_class_distance_sum", "sample_count", [21.861352422, 60.16274944], [36, 36],
                    ["검증값 · 평균 군집 내 거리 0.607", "검증값 · 평균 군집 내 거리 1.671"]),
    "tsne-neighbor-map-v3": ("rotation_degrees", "full_turn", [0, 120, 240], [360, 360, 360],
                    ["검증값 · 회전 0/360", "검증값 · 회전 120/360", "검증값 · 회전 240/360"]),
    "tsne-neighbor-map-v4": ("common_neighbor_ids", "neighbor_k", [4, 3], [5, 5],
                    ["검증값 · 원공간 이웃 겹침 4/5", "검증값 · 원공간 이웃 겹침 3/5"]),
    "tsne-neighbor-map-v5": ("changed_fields", "tracked_fields", [0, 1, 1], [7, 7, 7],
                    ["검증값 · 변경 설정 0/7", "검증값 · 변경 설정 1/7", "검증값 · 변경 설정 1/7"]),
    "umap-neighborhoods-v1": ("contract_stages_shown", "total_contract_stages", [1, 3], [3, 3],
                    ["검증값 · 실습 실행 범위 1/3", "검증값 · 공식 계약 표시 3/3 · 실행은 1/3"]),
    "umap-neighborhoods-v2": ("nearest_neighbor_radius", "unit_length", [.4472135955, 1.6278820596], [1, 1],
                    ["검증값 · 최근접 반경 0.447", "검증값 · 최근접 반경 1.628"]),
    "umap-neighborhoods-v3": ("reach_radius", "unit_length", [1, 2, 3], [1, 1, 1],
                    ["검증값 · 도달 반경 1.000", "검증값 · 도달 반경 2.000", "검증값 · 도달 반경 3.000"]),
    "umap-neighborhoods-v4": ("nearest_candidate_number", "one_candidate", [1, 3], [1, 1],
                    ["검증값 · 최근접 후보 1번(A)", "검증값 · 최근접 후보 3번(C)"]),
    "umap-neighborhoods-v5": ("best_metric_value", "whole_score", [.965, .83], [1, 1],
                    ["검증값 · 최고 trust 0.965", "검증값 · 최고 overlap 0.830"]),
    "visual-cluster-traps-v1": ("centroid_gap", "unit_length", [.1131845136, 4.8868154864], [1, 1],
                    ["검증값 · label 중심 간격 0.113", "검증값 · label 중심 간격 4.887"]),
    "visual-cluster-traps-v2": ("selected_metrics", "metric_cards", [1, 1, 1], [3, 3, 3],
                    ["검증값 · 선택 지표 1/3", "검증값 · 선택 지표 1/3", "검증값 · 선택 지표 1/3"]),
    "visual-cluster-traps-v3": ("trust_points", "score_points", [995, 994], [1000, 1000],
                    ["검증값 · trust 0.995 · overlap 0.925", "검증값 · trust 0.994 · overlap 0.925"]),
    "visual-cluster-traps-v4": ("active_step", "investigation_steps", [1, 2, 3, 4], [4, 4, 4, 4],
                    ["검증값 · 조사 단계 1/4", "검증값 · 조사 단계 2/4", "검증값 · 조사 단계 3/4", "검증값 · 조사 단계 4/4"]),
    "visual-cluster-traps-v5": ("highlighted_entries", "bundle_entries", [9, 1, 1], [9, 9, 9],
                    ["검증값 · 보존 항목 9/9", "검증값 · 선택 강조 1/9", "검증값 · 승인 강조 1/9"]),
    "embedding-projection-search-v1": ("matched_versions", "path_nodes", [12, 12], [12, 12],
                    ["검증값 · query·corpus 버전 일치 12/12", "검증값 · query·corpus 버전 일치 12/12"]),
    "embedding-projection-search-v2": ("position_matches", "top_k", [3, 5], [5, 5],
                    ["검증값 · 같은 순위 이웃 3/5", "검증값 · 같은 순위 이웃 5/5"]),
    "embedding-projection-search-v3": ("relevant_hits", "evaluation_cases", [86, 97], [100, 100],
                    ["검증값 · recall@5 0.860", "검증값 · recall@5 0.970"]),
    "embedding-projection-search-v4": ("access_grants", "access_requests", [1, 0], [1, 1],
                    ["검증값 · 원본 표시 허용 1/1", "검증값 · 원본 표시 허용 0/1"]),
    "embedding-projection-search-v5": ("active_bundle_version", "version_unit", [1, 2], [1, 1],
                    ["검증값 · 활성 bundle v1", "검증값 · 활성 bundle v2"]),
}

ALT_OVERRIDES = {
    "pca-axis-v4": [
        "loading +v에서 좌표는 +1.061이며 복원점은 같습니다",
        "loading -v에서 좌표는 -1.061로 뒤집히지만 복원점은 같습니다",
    ],
    "umap-neighborhoods-v1": [
        "현재 실습이 실행하는 kNN·감소 가중치 1단계만 활성화하고, fuzzy graph와 저차원 최적화는 미실행으로 잠급니다",
        "공식 UMAP의 3단계 계약을 모두 펼치되, fuzzy graph와 저차원 최적화는 이 환경에서 미실행이라고 표시합니다",
    ],
}

MATH_JS = """
const VIZMATH={
ratio:(numerator,denominator)=>numerator/denominator,
dot:(left,right)=>left.reduce((sum,value,index)=>sum+value*right[index],0),
norm:values=>Math.sqrt(values.reduce((sum,value)=>sum+value*value,0)),
euclidean:(left,right)=>Math.sqrt(left.reduce((sum,value,index)=>sum+(value-right[index])**2,0)),
cosineDistance:(left,right)=>1-VIZMATH.dot(left,right)/(VIZMATH.norm(left)*VIZMATH.norm(right)),
nearestCandidate:(query,candidates,metric)=>{
const distance=metric==='euclidean'?VIZMATH.euclidean:VIZMATH.cosineDistance;
return candidates.map(candidate=>distance(query,candidate)).reduce((best,value,index,all)=>value<all[best]?index:best,0)+1;
},
activeBundleVersion:(queryRoute,corpusRoute,bundles)=>{
if(queryRoute!==corpusRoute||!bundles[queryRoute])return -1;
const bundle=bundles[queryRoute];
return bundle.encoder===bundle.pca&&bundle.pca===bundle.index?bundle.index:-1;
}
};
"""


def math_declaration(item_id: str, states: list[dict]) -> dict:
    if item_id == "umap-neighborhoods-v4":
        facts = EVIDENCE[item_id][4]
        fixture = {
            "legacy_type": "frames",
            "state_order": [state["id"] for state in states],
            "frame_sha256": [state["sha256"] for state in states],
            "query_vector": [2.0, 0.0],
            "candidate_vectors": [[2.2, 0.3], [0.6, 0.6], [4.0, 0.1]],
            "metrics": ["euclidean", "cosine"],
        }
        refs = [
            "int(np.argmin([np.linalg.norm(np.array(candidate) - np.array(query_vector)) for candidate in candidate_vectors])) + 1",
            "int(np.argmin([1 - np.dot(np.array(candidate), np.array(query_vector)) / (np.linalg.norm(np.array(candidate)) * np.linalg.norm(np.array(query_vector))) for candidate in candidate_vectors])) + 1",
        ]
        expected = [1, 3]
        claims = []
        for i, (state, fact) in enumerate(zip(states, facts)):
            state["fact"] = fact
            claims.append({
                "id": f'{state["id"]}-verified',
                "js": f"VIZMATH.nearestCandidate(query_vector,candidate_vectors,metrics[{i}])",
                "ref": refs[i],
                "value": expected[i],
                "tol": 1e-9,
                "in_asset": fact,
            })
        return {"kind": "numeric", "fixture": fixture, "claims": claims}

    if item_id == "embedding-projection-search-v5":
        facts = EVIDENCE[item_id][4]
        fixture = {
            "legacy_type": "frames",
            "state_order": [state["id"] for state in states],
            "frame_sha256": [state["sha256"] for state in states],
            "query_routes": ["OLD", "NEW"],
            "corpus_routes": ["OLD", "NEW"],
            "bundles": {
                "OLD": {"encoder": 1, "pca": 1, "index": 1},
                "NEW": {"encoder": 2, "pca": 2, "index": 2},
            },
        }
        claims = []
        for i, (state, fact, expected) in enumerate(zip(states, facts, [1, 2])):
            state["fact"] = fact
            route = f"query_routes[{i}]"
            corpus = f"corpus_routes[{i}]"
            bundle = f"bundles[{route}]"
            claims.append({
                "id": f'{state["id"]}-verified',
                "js": f"VIZMATH.activeBundleVersion({route},{corpus},bundles)",
                "ref": f'int({bundle}["index"]) if {route} == {corpus} and {bundle}["encoder"] == {bundle}["pca"] and {bundle}["pca"] == {bundle}["index"] else -1',
                "value": expected,
                "tol": 1e-9,
                "in_asset": fact,
            })
        return {"kind": "numeric", "fixture": fixture, "claims": claims}

    if item_id == "pca-axis-v4":
        facts = EVIDENCE[item_id][4]
        fixture = {
            "legacy_type": "frames",
            "state_order": [state["id"] for state in states],
            "frame_sha256": [state["sha256"] for state in states],
            "data_vector": [1.7, -0.6],
            "signed_axes": [[0.8, 0.55], [-0.8, -0.55]],
        }
        claims = []
        for i, (state, fact) in enumerate(zip(states, facts)):
            state["fact"] = fact
            claims.append({
                "id": f'{state["id"]}-verified',
                "js": f"VIZMATH.dot(data_vector,signed_axes[{i}])/VIZMATH.norm(signed_axes[{i}])",
                "ref": f"float(np.dot(np.array(data_vector), np.array(signed_axes[{i}]))) / float(np.linalg.norm(np.array(signed_axes[{i}])))",
                "tol": 1e-9,
                "in_asset": fact,
            })
        return {"kind": "numeric", "fixture": fixture, "claims": claims}

    numerator_key, denominator_key, numerators, denominators, facts = EVIDENCE[item_id]
    assert len(states) == len(numerators) == len(denominators) == len(facts), item_id
    fixture = {
        "legacy_type": "frames",
        "state_order": [state["id"] for state in states],
        "frame_sha256": [state["sha256"] for state in states],
        numerator_key: numerators,
        denominator_key: denominators,
    }
    claims = []
    for i, (state, fact) in enumerate(zip(states, facts)):
        state["fact"] = fact
        claims.append({
            "id": f'{state["id"]}-verified',
            "js": f"VIZMATH.ratio({numerator_key}[{i}],{denominator_key}[{i}])",
            "ref": f"float({numerator_key}[{i}]) / float({denominator_key}[{i}])",
            "tol": 1e-9,
            "in_asset": fact,
        })
    return {"kind": "numeric", "fixture": fixture, "claims": claims}

CSS = """
:root{--viz-ink:#37352f;--viz-ink-70:rgba(55,53,47,.70);--viz-muted:#787774;
--viz-hairline:#e9e9e7;--viz-paper:#ffffff;--viz-cream:#f7f6f3;
--viz-accent:#eb5757;--viz-accent-soft:rgba(235,87,87,.12);
--viz-primary:#2a6fdb;--viz-primary-soft:#e3ecfb;--viz-orange:#e07b16;
--viz-font:'Inter','Pretendard',-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif}
*{box-sizing:border-box}body{margin:0;padding:14px;background:var(--viz-paper);color:var(--viz-ink);
font-family:var(--viz-font);-webkit-font-smoothing:antialiased}.kicker{margin:0 0 3px;color:var(--viz-accent);
font-size:10px;font-weight:800;letter-spacing:.13em}.title{margin:0 0 10px;font-size:18px;line-height:1.25}
.tabs{display:flex;gap:7px;flex-wrap:wrap;margin-bottom:9px}.tabs button{border:1px solid var(--viz-ink);
border-radius:3px;background:var(--viz-paper);color:var(--viz-ink);font:inherit;font-size:12px;font-weight:750;
padding:6px 10px;cursor:pointer}.tabs button[aria-pressed="true"]{background:var(--viz-ink);color:var(--viz-paper)}
.stage{position:relative;border:1px solid var(--viz-hairline);border-radius:4px;background:var(--viz-cream);overflow:hidden;
display:grid;width:100%;max-width:586.667px;margin-inline:auto;min-width:0}.stage img{display:block;
grid-area:1/1;width:100%;height:auto;aspect-ratio:16/9;object-fit:contain}
.ko-title{position:absolute;left:0;right:0;top:0;min-height:42px;background:var(--viz-paper);border-bottom:1px solid var(--viz-hairline);
display:flex;align-items:center;justify-content:center;padding:7px 12px;text-align:center;font-size:14px;font-weight:850}
.mathfact{position:absolute;left:0;right:0;bottom:0;min-height:54px;background:var(--viz-paper);border-top:1px solid var(--viz-hairline);
display:flex;align-items:center;justify-content:center;padding:8px 12px;text-align:center;font-size:13px;font-weight:850;color:var(--viz-primary)}
.contract{display:none;grid-area:1/1;place-self:center;width:min(94%,850px);padding:58px 22px 66px}.stage.contract-mode img{display:none}.stage.contract-mode .contract{display:grid;
grid-template-columns:repeat(3,1fr);gap:28px;align-items:stretch}.contract-card{position:relative;min-height:126px;border:2px dashed var(--viz-hairline);
border-radius:4px;background:var(--viz-paper);display:flex;flex-direction:column;gap:8px;align-items:center;justify-content:center;padding:12px;text-align:center}
.contract-card:not(:last-child)::after{content:'→';position:absolute;right:-24px;top:44px;color:var(--viz-muted);font-size:20px}.contract-card strong{font-size:14px}
.contract-card span{font-size:11px;color:var(--viz-muted)}.contract-card.executed{border-style:solid;border-color:var(--viz-primary);background:var(--viz-primary-soft)}
.contract-card.executed strong,.contract-card.executed span{color:var(--viz-primary)}.contract-card.official{border-style:solid;border-color:var(--viz-orange)}
.contract-card.official strong{color:var(--viz-orange)}
.readout{display:grid;grid-template-columns:110px 1fr;gap:8px;margin-top:9px}.key,.story{border:1px solid var(--viz-hairline);
border-radius:4px;padding:9px 11px}.key{background:var(--viz-primary-soft);color:var(--viz-primary);font-size:12px;font-weight:850;
font-variant-numeric:tabular-nums}.story{font-size:13px;line-height:1.5;color:var(--viz-ink-70)}
.audit{margin:7px 1px 0;color:var(--viz-muted);font-size:10px;font-variant-numeric:tabular-nums}
@media(max-width:480px){body{padding:10px}.readout{grid-template-columns:1fr}.title{font-size:16px}
.stage.contract-mode .contract{grid-template-columns:1fr;gap:5px;padding:48px 12px 58px}.contract-card{min-height:54px}.contract-card:not(:last-child)::after{display:none}}
"""


def build_html(item: dict, states: list[dict]) -> str:
    fixture = math_declaration(item["id"], states)
    payload = json.dumps(states, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    contract = ""
    if item["id"] == "umap-neighborhoods-v1":
        contract = '''<div class="contract" id="contract" aria-label="UMAP 실행 범위와 공식 계약">
<div class="contract-card" data-stage="0"><strong>1. kNN·감소 가중치</strong><span></span></div>
<div class="contract-card" data-stage="1"><strong>2. fuzzy graph</strong><span></span></div>
<div class="contract-card" data-stage="2"><strong>3. 저차원 최적화</strong><span></span></div></div>'''
    return f'''<!-- Purpose: preserve v2 fixture values and state order while rerendering visible plot text and controls in Korean DESIGN v3.1. Deterministic; no external resources. -->
<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(item["title"])}</title><style>{CSS}</style></head><body>
<p class="kicker">차원축소 · 상태 비교</p><h1 class="title">{html.escape(item["title"])}</h1>
<div class="tabs" id="tabs" role="group" aria-label="비교할 상태"></div>
<section class="stage" id="stage"><img id="frame" alt="">{contract}<div class="ko-title">{html.escape(item["title"])}</div><div class="mathfact" id="mathfact"></div></section>
<section class="readout" aria-live="polite"><div class="key" id="state"></div><div class="story" id="story"></div></section>
<p class="audit" id="audit"></p>
<script type="application/json" id="states">{payload}</script>
<script type="application/json" id="viz-math">{json.dumps(fixture, ensure_ascii=False, separators=(",", ":"))}</script>
<script id="viz-math-js">{MATH_JS}</script>
<script>(function(){{
const states=JSON.parse(document.getElementById('states').textContent);const tabs=document.getElementById('tabs');
states.forEach((s,i)=>{{const b=document.createElement('button');b.textContent=s.label_ko;b.dataset.en=s.label_en;
b.setAttribute('aria-pressed',i===0?'true':'false');b.onclick=()=>render(i);tabs.appendChild(b);}});
function render(i){{const s=states[i];tabs.querySelectorAll('button').forEach((b,j)=>b.setAttribute('aria-pressed',j===i?'true':'false'));
const img=document.getElementById('frame');img.src=s.src;img.alt=s.alt;document.getElementById('state').textContent=s.label_ko;
document.getElementById('mathfact').textContent=s.fact;const stage=document.getElementById('stage');
if(s.contract_scope){{stage.classList.add('contract-mode');document.querySelectorAll('.contract-card').forEach((card,j)=>{{
card.className='contract-card';const note=card.querySelector('span');if(j===0){{card.classList.add('executed');note.textContent='이 실습에서 실행';}}
else if(s.contract_scope===3){{card.classList.add('official');note.textContent='공식 계약 · 이 환경 미실행';}}
else{{note.textContent='이 실습에서 미실행';}}}});}}else{{stage.classList.remove('contract-mode');}}
document.getElementById('story').textContent=s.alt;document.getElementById('audit').textContent='고정 fixture · 상태 '+(i+1)+'/'+states.length+' · '+s.sha256.slice(0,12);}}
render(0);}})();</script></body></html>'''


doc = json.loads(INDEX.read_text(encoding="utf-8"))
manifest_path = ROOT / "legacy_frames_manifest.v2.json"
if all(item.get("type") == "interactive" for item in doc["items"]) and manifest_path.exists():
    legacy = json.loads(manifest_path.read_text(encoding="utf-8"))
else:
    legacy = {"schema_version": doc["schema_version"], "items": doc["items"]}
new_items = []
commentary: dict[str, dict[str, list[dict]]] = {}

assert len(legacy["items"]) == 30
for item in legacy["items"]:
    assert item["type"] == "frames"
    old_states = item["frames"]["states"]
    labels = LABELS[item["id"]]
    assert len(old_states) == len(labels), item["id"]
    states = []
    overrides = ALT_OVERRIDES.get(item["id"])
    for state_index, (old, label_ko) in enumerate(zip(old_states, labels)):
        frame = ROOT / old["frame"]
        raw = frame.read_bytes()
        state = {
            "id": old["id"], "label_ko": label_ko, "label_en": old["label"],
            "alt": overrides[state_index] if overrides else old["alt"],
            "sha256": hashlib.sha256(raw).hexdigest(),
            "src": "data:image/webp;base64," + base64.b64encode(raw).decode("ascii"),
        }
        if item["id"] == "umap-neighborhoods-v1":
            state["contract_scope"] = [1, 3][state_index]
        states.append(state)
    (ROOT / f'{item["id"]}.html').write_text(build_html(item, states), encoding="utf-8")
    commentary.setdefault(item["bound_section"], {})[item["id"]] = states
    new_items.append({
        "id": item["id"], "title": item["title"], "type": "interactive",
        "bound_section": item["bound_section"], "asset": f'{item["id"]}.html',
        "sandbox": {"iframe_attrs": "allow-scripts",
                    "csp": "default-src 'none'; img-src data:; script-src 'unsafe-inline'; style-src 'unsafe-inline'",
                    "max_height_px": MAX_HEIGHT_BY_ID.get(item["id"], 540)},
        "design_tokens": "inherit",
    })

manifest_path.write_text(
    json.dumps(legacy, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
doc["items"] = new_items
INDEX.write_text(json.dumps(doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

# Multi-state commentary: intro plus one paragraph per visible Korean state label.
def as_sentence(value: str) -> str:
    value = value.strip()
    if value.endswith(("다.", "니다.", "임.", "함.", ".", "!", "?")):
        return value
    if value.endswith(("다", "니다", "임", "함")):
        return value + "."
    return value + "입니다."


for section_file in sorted(REFINE.glob("[0-9][0-9]-*.json")):
    if "baseline" in section_file.stem:
        continue
    section = json.loads(section_file.read_text(encoding="utf-8"))
    for block in section["body"]["flow"]:
        if block.get("type") != "visual":
            continue
        states = commentary[section["id"]][block["viz"]]
        paragraphs = ["상태 버튼으로 고정값과 변화를 비교합니다."]
        for state in states:
            detail = f'**[{state["label_ko"]}]** {as_sentence(state["alt"])}'
            if block["viz"] == "pca-axis-v4":
                detail += f' {as_sentence(state["fact"])}'
            paragraphs.append(detail)
        block["body_md"] = "\n\n".join(paragraphs)
    section_file.write_text(json.dumps(section, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

print(f"migrated {len(new_items)} assets / {sum(len(v) for sec in commentary.values() for v in sec.values())} states")
