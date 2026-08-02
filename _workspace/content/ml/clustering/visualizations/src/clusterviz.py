#!/usr/bin/env python3
"""clusterviz — 12장 군집 시각자료 공용 헬퍼 (ml-track §6 / tools/viz/DESIGN.md).

frames 규격: 한국어 기본(`VIZ_LANG=en`이면 보존된 영문) · 각진 형태 · 고대비 ·
다중 상태 고정 캔버스 1280x720(bbox_inches 미사용). 팔레트는 DESIGN.md 상수를 그대로 쓴다.

두 좌표계를 제공한다:
- canvas(): xlim/ylim 0..100 다이어그램·표·schema 카드용(tableframe 계열).
- scatter_fig(): 실제 데이터 좌표 산점도용 axes(등거리 원/타원/경계 등).
모든 상태 프레임은 save(fig, out_dir, state)로 저장 → 정확히 1280x720 webp.
"""
import os
import re
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.text import Text
from matplotlib.patches import Circle, FancyArrowPatch, Rectangle, Polygon, Ellipse

TOOLS_VIZ = Path(__file__).resolve().parents[6] / "tools" / "viz"
if str(TOOLS_VIZ) not in sys.path:
    sys.path.insert(0, str(TOOLS_VIZ))
from fonts import lang, use_korean_font  # noqa: E402

# tools/viz/DESIGN.md 팔레트
CANVAS = "#ffffff"
INK = "#37352f"
PRIMARY = "#2a6fdb"
PRIMARY_FILL = "#e3ecfb"
ORANGE = "#e07b16"
ORANGE_FILL = "#f8e8d4"
MUTED = "#787774"
FAINT = "#D3D1CB"

MONO = "DejaVu Sans Mono"
SANS = use_korean_font() if lang() != "en" else "DejaVu Sans"

plt.rcParams["axes.unicode_minus"] = False
plt.rcParams["font.family"] = SANS

W, H = 12.8, 7.2
DPI = 100


# English originals remain the keys so `VIZ_LANG=en` can regenerate them.
# Korean values are the learner-facing labels baked into the default frames.
KOREAN_TEXT = {
    # 12.1 — 계약·스케일·성공 기준·번호 불변·행동 근거
    "Clustering is a choice, not an automatic discovery": "군집화는 자동 발견이 아니라 선택입니다",
    "purpose fixes the allowed features, distance, success criteria": "목적이 허용 특성·거리·성공 기준을 정합니다",
    "PURPOSE": "목적",
    "purpose": "목적",
    "unit": "분석 단위",
    "features": "특성",
    "metric/\nmodel": "거리/\n모델",
    "partition": "분할",
    "validation": "검증",
    "action": "행동",
    "campaign": "캠페인",
    "inventory": "재고",
    "customer": "고객",
    "sku": "상품(SKU)",
    "recency,freq": "최근성·빈도",
    "sku,return,ch": "상품·반품·채널",
    "RFM dist": "RFM 거리",
    "mixed dist": "혼합 거리",
    "k groups": "k개 군집",
    "target offer": "제안 대상",
    "restock rule": "재입고 규칙",
    "downstream contract for purpose = campaign": "목적=캠페인의 하류 계약",
    "downstream contract for purpose = inventory": "목적=재고의 하류 계약",
    "allow: recency/frequency/monetary features": "허용: 최근성·빈도·구매액 특성",
    "allow: sku / return-rate / channel features": "허용: 상품·반품률·채널 특성",
    "forbid: reading a group as an inventory SKU rule": "금지: 군집을 재고 상품 규칙으로 해석",
    "forbid: reading a group as a marketing RFM segment": "금지: 군집을 마케팅 RFM 세그먼트로 해석",
    "Scaling decides which points are 'nearest'": "스케일이 가장 가까운 점을 바꿉니다",
    "raw units: body mass (g) range ~1950 dwarfs bill length (mm) range ~11": "원 단위: 몸무게 범위 약 1950이 부리 길이 범위 약 11을 압도합니다",
    "z-score both features: axes comparable, nearest pair can flip": "두 특성을 z점수화하면 축이 비교 가능해지고 최근접 쌍이 바뀔 수 있습니다",
    "bill length (mm)": "부리 길이(mm)",
    "body mass (g)": "몸무게(g)",
    "bill length (z)": "부리 길이(z점수)",
    "body mass (z)": "몸무게(z점수)",
    "pairwise euclidean distance:": "점 쌍 유클리드 거리:",
    "Success criteria are layered gates": "성공 기준은 겹겹의 게이트입니다",
    "pass inner -> outer; any layer can REJECT": "안쪽부터 통과하며 어느 층에서든 거부될 수 있습니다",
    "intrinsic geometry": "내재 구조",
    "resampling stability": "재표집 안정성",
    "holdout behavior": "홀드아웃 행동",
    "action outcome": "행동 결과",
    "input: scaled features (no identity claim)": "입력: 스케일된 특성(정체성 주장 없음)",
    "input : min pairwise ARI (seeds); subsample ARI": "입력: seed 최소 쌍별 ARI·부분표본 ARI",
    "input : ARI of partition across time windows": "입력: 시간 구간별 분할 ARI",
    "input : human review sign-off; testable hypothesis": "입력: 사람 검토 승인·검증 가능한 가설",
    "evidence: silhouette / compactness": "근거: 실루엣·응집도",
    "evidence: seed & subsample ARI": "근거: seed·부분표본 ARI",
    "evidence: profile persists over time": "근거: 시간이 지나도 프로필 유지",
    "evidence: randomized experiment": "근거: 무작위 실험",
    "fails on: non-convex shapes, noise": "실패 징후: 비볼록 모양·노이즈",
    "fails on: labels shift across runs": "실패 징후: 실행마다 라벨 이동",
    "fails on: drift, one-off artifact": "실패 징후: drift·일회성 인공물",
    "fails on: no lift, guardrail breach": "실패 징후: 개선 없음·가드레일 위반",
    "Label integers are arbitrary; the partition is what counts": "라벨 정수는 임의이며 중요한 것은 분할입니다",
    "raw labels: run A": "원 라벨: 실행 A",
    "raw labels: run B": "원 라벨: 실행 B",
    "raw_labels_equal = False\npartition ARI = 1.0": "원 라벨 동일 = 거짓\n분할 ARI = 1.0",
    "(arbitrary int)": "(임의 정수)",
    "From profile to action: evidence, not assumption": "프로필에서 행동까지: 가정이 아니라 근거입니다",
    "creating a profile does NOT grant contact rights or effect evidence": "프로필 생성만으로 연락 권한이나 효과 근거가 생기지 않습니다",
    "neutral\nprofile": "중립\n프로필",
    "policy\neligibility": "정책\n자격 확인",
    "randomized\nholdout": "무작위\n홀드아웃",
    "outcome /\nguardrail": "결과 /\n가드레일",
    "input : schema + block valid; hash/transform/metric fixed": "입력: 스키마·블록 유효, 해시·변환·거리 고정",
    "input: written policy / consent rules": "입력: 문서화된 정책·동의 규칙",
    "input: randomized treat/control assignment": "입력: 무작위 처치/대조군 배정",
    "input: guardrail + primary metrics": "입력: 가드레일·핵심 지표",
    "owner: data + human analyst names the group": "담당: 데이터·사람 분석가가 군집을 해석",
    "owner: product + legal grant contact rights": "담당: 제품·법무가 연락 권한 승인",
    "owner: experiment team runs the test": "담당: 실험 팀이 검증 실행",
    "owner: business reads effect, not the profile": "담당: 비즈니스가 프로필이 아닌 효과를 판독",
    "evidence: centroid + hash registered": "근거: 중심·해시 등록",
    "evidence: eligibility check + randomized holdout arm": "근거: 자격 확인·무작위 홀드아웃 군",
    "evidence: human approval on education fixture": "근거: 교육용 fixture에 대한 사람 승인",
    "evidence: guardrail metrics, continue / stop rule": "근거: 가드레일 지표·계속/중단 규칙",
    "forbid: do NOT read clusters as truth yet": "금지: 군집을 아직 사실로 단정",
    "forbid: do NOT ship customer action without the experiment": "금지: 실험 없이 고객 행동 배포",
    "forbid: temporal stability != causal effect": "금지: 시간 안정성을 인과 효과로 해석",
    "cannot go to real customer action": "실제 고객 행동으로 바로 갈 수 없습니다",

    # 12.2 — K-means 메커니즘과 스케일
    "K-means: assign then update, one cycle": "K-means: 할당 후 중심 갱신 한 사이클",
    "iter0: assign points to nearest center  C=(0,0),(8,8)": "반복 0: 점을 가장 가까운 중심 C=(0,0),(8,8)에 할당",
    "iter1: centers -> (0.667,0.667),(8.667,8.667)  (group means)": "반복 1: 중심 → (0.667,0.667),(8.667,8.667) (군집 평균)",
    "iter2: same assignment held -> stable; inertia = 10.667": "반복 2: 같은 할당 유지 → 안정, 관성 = 10.667",
    "Voronoi boundary: nearest center wins": "보로노이 경계: 가장 가까운 중심이 선택됩니다",
    "region A": "영역 A",
    "region B": "영역 B",
    "Random init: seeds can land in one blob": "무작위 초기화: seed가 한 덩어리에 몰릴 수 있습니다",
    "k-means++ init: distance^2 weighted spread": "k-means++ 초기화: 거리 제곱 가중으로 퍼뜨립니다",
    "seeds crowded -> wasted space / bad local min risk": "seed 밀집 → 공간 낭비·나쁜 국소 최소 위험",
    "k-means++ is still stochastic; still needs n_init + stability": "k-means++도 확률적이므로 n_init·안정성 검사가 필요합니다",
    "distance^2 weighted -> spread seeds": "거리 제곱 가중 → seed 분산",
    "Raw features: body mass dominates the distance": "원 특성: 몸무게가 거리를 지배합니다",
    "Standardized: balanced partition": "표준화: 균형 잡힌 분할",
    "raw KMeans(k=3): support [2,2,8]  (high-mass rows split into tiny clusters 0 and 1)": "원 단위 KMeans(k=3): 지지도 [2,2,8] (몸무게 큰 행이 작은 군집 0·1로 분리)",
    "z-scored KMeans(k=3): support [4,4,4]  ARI vs raw = 0.3678": "z점수 KMeans(k=3): 지지도 [4,4,4], 원 단위 대비 ARI = 0.3678",
    "Center path: full mean vs mini-batch update": "중심 경로: 전체 평균과 미니배치 갱신",
    "mini-batch approximates the same objective; path differs, need not equal full mean": "미니배치는 같은 목표를 근사하지만 경로가 달라 전체 평균과 같을 필요는 없습니다",
    "FULL": "전체",
    "MB": "미니배치",

    # 12.3 — GMM 책임도·공분산·복잡도
    "hard boundary vs soft responsibility band   (x = 1)": "단단한 경계와 부드러운 책임도 띠 (x = 1)",
    "hard boundary vs soft responsibility band   (x = 2)": "단단한 경계와 부드러운 책임도 띠 (x = 2)",
    "hard boundary vs soft responsibility band   (x = 3)": "단단한 경계와 부드러운 책임도 띠 (x = 3)",
    "hard boundary\nx = 2": "단단한 경계\nx = 2",
    "max\nresp.": "최대\n책임도",
    "max responsibility": "최대 책임도",
    "high responsibility": "높은 책임도",
    "ambiguous: neither component is certain": "모호함: 어느 성분도 확실하지 않습니다",
    "typical point: high resp": "전형적 점: 높은 책임도",
    "the boundary is one line, but responsibility is a smooth band": "경계는 한 선이지만 책임도는 부드러운 띠입니다",
    "blue = component0\norange = component1": "파랑 = 성분 0\n주황 = 성분 1",
    "from density to responsibility   (x = 1)": "밀도에서 책임도로 (x = 1)",
    "from density to responsibility   (x = 2)": "밀도에서 책임도로 (x = 2)",
    "from density to responsibility   (x = 3)": "밀도에서 책임도로 (x = 3)",
    "density": "밀도",
    "x weight(0.5)": "× 가중치(0.5)",
    "weighted": "가중값",
    "/ row_sum": "/ 행 합계",
    "responsibility": "책임도",
    "component0": "성분 0",
    "component1": "성분 1",
    "1,2  mult": "1,2  곱하기",
    "3  sum": "3  더하기",
    "4  divide": "4  나누기",
    "given": "주어진 값",
    "x=2: the two weighted values are equal  ->  responsibility 0.500 / 0.500": "x=2: 두 가중값이 같음 → 책임도 0.500 / 0.500",
    "distance is not the whole story:": "거리만으로 결정되지 않습니다:",
    "variance and mixture weight also shift membership": "분산과 혼합 가중치도 소속도를 바꿉니다",
    "2-sigma iso-density ellipse": "2σ 등밀도 타원",
    "covariance_type = full": "공분산 유형 = full",
    "covariance_type = tied": "공분산 유형 = tied",
    "covariance_type = diag": "공분산 유형 = diag",
    "covariance_type = spherical": "공분산 유형 = spherical",
    "per-component full matrix": "성분별 전체 행렬",
    "all components share one Sigma": "모든 성분이 공분산 Σ 하나를 공유",
    "off-diagonal = 0": "비대각 원소 = 0",
    "single variance per component": "성분마다 분산 하나",
    "more flexible shape =>": "더 유연한 모양 →",
    "more parameters + more data needed": "더 많은 모수·데이터 필요",
    "free params: 3 per component": "자유 모수: 성분당 3개",
    "free params: 3 shared by all": "자유 모수: 전체 공유 3개",
    "free params: 2 per component": "자유 모수: 성분당 2개",
    "free params: 1 per component": "자유 모수: 성분당 1개",
    "this Sigma:": "이 공분산 Σ:",
    "matrix structure": "행렬 구조",
    "choosing K: likelihood vs complexity   (K = 2)": "K 선택: 가능도와 복잡도 (K = 2)",
    "choosing K: likelihood vs complexity   (K = 3)": "K 선택: 가능도와 복잡도 (K = 3)",
    "choosing K: likelihood vs complexity   (K = 4)": "K 선택: 가능도와 복잡도 (K = 4)",
    "K  (number of components)": "K (성분 수)",
    "qualitative only  ( no benchmark numbers )": "정성 비교만 표시하며 벤치마크 수치는 아닙니다",
    "curves (direction)": "곡선의 방향",
    "log-likelihood : higher better": "로그 가능도: 높을수록 좋음",
    "AIC : lower better": "AIC: 낮을수록 좋음",
    "BIC : lower better": "BIC: 낮을수록 좋음",
    "min support : watch small": "최소 지지도: 작은 군집 주의",
    "K=2 : simplest split": "K=2: 가장 단순한 분할",
    "K=3 : AIC minimum here": "K=3: 여기서 AIC 최소",
    "K=4 : richer fit": "K=4: 더 복잡한 적합",
    "high support, may underfit structure": "지지도는 높지만 구조를 과소적합할 수 있음",
    "balanced fit vs complexity": "적합과 복잡도의 균형",
    "support shrinks, overfit risk rises": "지지도가 줄고 과적합 위험이 커짐",
    "caution": "주의",
    "BIC min alone does NOT": "BIC 최소만으로는",
    "auto-create an": "자동으로 만들 수 없습니다",
    "action-ready profile": "행동 가능한 프로필",
    "responsibility vs density   (in-range)": "책임도와 밀도 (범위 안)",
    "responsibility vs density   (boundary)": "책임도와 밀도 (경계)",
    "responsibility vs density   (far-out)": "책임도와 밀도 (멀리 벗어남)",
    "total\ndensity": "전체\n밀도",
    "total density": "전체 밀도",
    "at this x": "이 x에서",
    "and solid density agree": "책임도와 충분한 밀도가 함께 맞습니다",
    "boundary point: resp ~0.5,": "경계점: 책임도 약 0.5,",
    "density still solid": "밀도는 여전히 충분합니다",
    "!= in-distribution": "≠ 분포 안",
    "no component posterior vector for noise; strength=0": "노이즈에는 성분 사후확률 벡터가 없으며 strength=0입니다",

    # 12.4 — 밀도 기반 군집
    "DBSCAN: core / border / noise    eps=0.25  min_samples=3": "DBSCAN: 핵심·경계·노이즈  eps=0.25  min_samples=3",
    "state: CORE": "상태: 핵심",
    "state: BORDER": "상태: 경계",
    "state: NOISE": "상태: 노이즈",
    "CORE": "핵심",
    "BORDER": "경계",
    "NOISE": "노이즈",
    "eps circle = neighborhood radius around each core point": "eps 원 = 각 핵심점의 이웃 반경",
    "min_samples=3 met -> core": "min_samples=3 충족 → 핵심점",
    "within eps of a core": "핵심점의 eps 안",
    "border = non-core point": "경계점 = 핵심점은 아닌 점",
    "-1: not in any": "-1: 어느 군집에도 속하지 않음",
    "NOT an error /": "오류가 아니며 /",
    "bad customer": "나쁜 고객이라는 뜻이 아닙니다",
    "neighbors = 3": "이웃 수 = 3",
    "neighbors = 6": "이웃 수 = 6",
    "DBSCAN eps sensitivity: fragment vs merge": "DBSCAN eps 민감도: 조각남과 합쳐짐",
    "state: SMALL": "상태: 작음",
    "state: REVIEW": "상태: 검토",
    "state: LARGE": "상태: 큼",
    "small eps ->": "작은 eps →",
    "mid eps ->": "중간 eps →",
    "large eps ->": "큰 eps →",
    "clusters fragmented,": "군집이 조각나고,",
    "most points noise": "대부분 점이 노이즈가 됩니다",
    "two clusters form,": "군집 두 개가 생기지만,",
    "bridge ambiguous": "다리 구간이 모호합니다",
    "bridge merges blobs": "다리가 두 덩어리를 합칩니다",
    "into ONE cluster": "하나의 군집으로",
    "optimizing cluster-count alone can mistake over-merging for a good result": "군집 수만 최적화하면 과도한 병합을 좋은 결과로 오해할 수 있습니다",
    "Same eps=1.0, neighborhood by metric: EUCLIDEAN": "같은 eps=1.0, 거리별 이웃: 유클리드",
    "Same eps=1.0, neighborhood by metric: MANHATTAN": "같은 eps=1.0, 거리별 이웃: 맨해튼",
    "state: EUCLIDEAN": "상태: 유클리드",
    "state: MANHATTAN": "상태: 맨해튼",
    "boundary: x^2 + y^2 <= 1": "경계: x² + y² ≤ 1",
    "boundary: |x| + |y| <= 1": "경계: |x| + |y| ≤ 1",
    "inside ids:": "경계 안 ID:",
    "same eps number, different neighborhood by metric": "같은 eps라도 거리에 따라 이웃이 달라집니다",
    "HDBSCAN: clusters that persist across density heights": "HDBSCAN: 여러 밀도 높이에서 지속되는 군집",
    "HDBSCAN picks sets that persist across density heights, not one fixed eps": "HDBSCAN은 고정 eps 하나가 아니라 밀도 높이에서 지속되는 집합을 고릅니다",
    "63 points": "점 63개",
    "dense": "조밀",
    "sparse": "성김",
    "noise": "노이즈",
    "dense set": "조밀한 집합",
    "fine sub-clusters": "세부 하위 군집",
    "persistent clusters (30/30)": "지속 군집 (30/30)",
    "cut high -> splits into": "높게 자름 → 다음으로 분리",
    "cut mid -> selects the two": "중간에서 자름 → 두 군집 선택",
    "cut low -> branches merge,": "낮게 자름 → 가지가 합쳐지고,",
    "3 outliers left as noise": "이상점 3개는 노이즈로 남음",
    "GMM predict_proba  vs  HDBSCAN label+strength": "GMM predict_proba와 HDBSCAN label+strength",
    "posterior over ALL components": "모든 성분에 대한 사후확률",
    "label (>=0 or -1) + strength": "label(0 이상 또는 -1) + strength",
    "row vector, sums to 1": "행 벡터이며 합은 1",
    "label = -1  ->  noise": "label = -1 → 노이즈",
    "strength = 0 (no posterior)": "strength = 0 (사후확률 아님)",
    "strength = membership to": "strength = 배정된 군집에 대한",
    "the assigned cluster": "소속 강도",
    "example row (ASCII JSON):": "예시 행(ASCII JSON):",
    "same word 'probability', different sample space + meaning": "같은 ‘확률’이라는 말도 표본공간과 의미가 다릅니다",

    # 12.5 — 후보 비교와 안정성 게이트
    "One knob at a time: parameter -> partition map": "한 번에 한 조절값: 매개변수 → 분할 지도",
    "knob: k\n(n clusters)\n-> P(k)": "조절: k\n(군집 수)\n→ P(k)",
    "knob: eps\n(DBSCAN radius)\n-> P(eps)": "조절: eps\n(DBSCAN 반경)\n→ P(eps)",
    "knob: seed\n(init / random_state)\n-> P(seed)": "조절: seed\n(초기화/random_state)\n→ P(seed)",
    "knob: window\n(sample window)\n-> P(window)": "조절: window\n(표본 구간)\n→ P(window)",
    "change 1: k     hold: eps, seed, window, data": "변경 1개: k   고정: eps·seed·window·data",
    "change 1: eps     hold: k, seed, window, data": "변경 1개: eps   고정: k·seed·window·data",
    "change 1: seed     hold: k, eps, window, data": "변경 1개: seed   고정: k·eps·window·data",
    "change 1: window     hold: k, eps, seed, data": "변경 1개: window   고정: k·eps·seed·data",
    "changing multiple knobs at once => cannot isolate the cause": "여러 조절값을 함께 바꾸면 원인을 분리할 수 없습니다",
    "k-candidate evidence board: no single metric approves k": "k 후보 근거판: 지표 하나로 k를 승인할 수 없습니다",
    "decision": "판정",
    "support": "지지도",
    "stable": "안정",
    "unstable": "불안정",
    "      stable  ->  PASS (evidence agrees)": "      안정 → 통과(근거 일치)",
    "      support ok, stable  ->  REVIEW (keep as baseline)": "      지지도 충분·안정 → 검토(기준선 유지)",
    "      ->  REJECT (one good metric is not enough)": "      → 거부(좋은 지표 하나로 부족)",
    "one good metric with low support/stability cannot be approved": "지지도·안정성이 낮으면 좋은 지표 하나만으로 승인할 수 없습니다",
    "k-distance knee and the eps plateau (min_samples=5)": "k-거리 무릎점과 eps 평탄대 (min_samples=5)",
    "points sorted by 5th-NN distance": "5번째 최근접 이웃 거리순 점",
    "5th-NN dist": "5번째 이웃 거리",
    "knee\n(outliers)": "무릎점\n(이상점)",
    "0.25 & 0.45 = same partition (plateau): local stability, NOT a recommended value": "0.25와 0.45는 같은 분할(평탄대): 국소 안정성일 뿐 권장값은 아닙니다",
    "Seed pairwise ARI matrix (different inits, same data)": "seed 쌍별 ARI 행렬(초기화만 다르고 데이터는 같음)",
    "seed sensitivity is ONE axis; low cells are the same-data reruns": "seed 민감도는 한 축이며 낮은 셀도 같은 데이터 재실행입니다",
    "Subsample stability: drop rows, partition holds (ARI=1.0)": "부분표본 안정성: 행을 빼도 분할 유지(ARI=1.0)",
    "sample sensitivity = a DIFFERENT axis from seed sensitivity": "표본 민감도는 seed 민감도와 다른 축입니다",
    "mask: idx % 5 != 0": "마스크: idx % 5 != 0",
    "predict(full ref)": "예측(전체 기준)",
    "ARI = 1.000 vs base": "기준 대비 ARI = 1.000",
    "Stability gates -> action: passing gates is not approval": "안정성 게이트 → 행동: 통과가 곧 승인은 아닙니다",
    "schema/\ndata": "스키마/\n데이터",
    "seed": "seed",
    "sample": "표본",
    "time-\nholdout": "시간\n홀드아웃",
    "human\ninterpretation": "사람\n해석",
    "action\nexp": "행동\n실험",
    "input : schema + block valid; hash/transform/metric fixed": "입력: 스키마·블록 유효, 해시·변환·거리 고정",
    "pass  : all inputs frozen before any clustering": "통과: 군집화 전에 모든 입력 고정",
    "pass  : ARI >= threshold on both axes": "통과: 두 축 모두 ARI가 임곗값 이상",
    "pass  : partition holds on a later, unseen window": "통과: 보지 않은 이후 구간에서도 분할 유지",
    "pass  : interpretable AND a controlled experiment is run": "통과: 해석 가능하고 통제 실험을 실행함",
    "gate: schema / data": "게이트: 스키마·데이터",
    "gate: seed + sample": "게이트: seed·표본",
    "gate: time-holdout": "게이트: 시간 홀드아웃",
    "gate: human interp + action exp": "게이트: 사람 해석·행동 실험",
    "gate flags": "게이트 플래그",
    "passing all stability gates still does NOT approve customer action before the experiment": "안정성 게이트를 모두 통과해도 실험 전 고객 행동은 승인되지 않습니다",

    # 12.6 — Online Retail 계보·RFM·중립 프로필
    "Transaction rows to customer RFM: lineage and exclusions": "거래 행에서 고객 RFM까지: 계보와 제외",
    "sheet 2009-2010": "시트 2009-2010",
    "sheet 2010-2011": "시트 2010-2011",
    "schema\ncheck": "스키마\n검사",
    "valid rows\n805,549": "유효 행\n805,549",
    "invoices\n36,969": "송장\n36,969",
    "customers\nRFM\n5,878": "고객\nRFM\n5,878",
    "raw 1,067,371 rows": "원본 1,067,371행",
    "positive, identified": "양수·고객 식별됨",
    "invoice prefix = C": "송장 접두사 = C",
    "Quantity <= 0": "수량 ≤ 0",
    "Price <= 0": "단가 ≤ 0",
    "Customer ID missing": "고객 ID 결측",
    "excluded: 19,494": "제외: 19,494",
    "excluded: 22,950": "제외: 22,950",
    "excluded: 6,207": "제외: 6,207",
    "excluded: 243,007": "제외: 243,007",
    "adding the four exclusion counts double-counts overlapping rows -> not the true removed count": "네 제외 건수 합은 겹친 행을 중복 계산하므로 실제 제거 행 수가 아닙니다",
    "source: UCI Online Retail II (dataset 502)": "출처: UCI Online Retail II(데이터셋 502)",
    "Cancel / return / missing: decision tree, keep audit branches": "취소·반품·결측: 감사 분기를 보존하는 결정 트리",
    "invoice prefix = C ?": "송장 접두사 = C?",
    "Quantity > 0 ?": "수량 > 0?",
    "Price > 0 ?": "단가 > 0?",
    "Customer ID present ?": "고객 ID 존재?",
    "Yes": "예",
    "No": "아니요",
    "reason: CANCEL_PREFIX_C": "사유: CANCEL_PREFIX_C",
    "reason: NONPOSITIVE_QTY_OR_PRICE": "사유: NONPOSITIVE_QTY_OR_PRICE",
    "reason: MISSING_CUSTOMER_ID": "사유: MISSING_CUSTOMER_ID",
    "reason: PASS_ALL": "사유: PASS_ALL",
    "-> return-audit": "→ 반품 감사",
    "-> invalid-price": "→ 무효 단가",
    "-> unidentified": "→ 고객 미식별",
    "-> purchase": "→ 구매",
    "example: invoice C489449": "예시: 송장 C489449",
    "example: invoice 489464 (Qty=-96, Price=0.00, ID missing)": "예시: 송장 489464(수량=-96, 단가=0.00, ID 결측)",
    "example: invoice 489525": "예시: 송장 489525",
    "example: invoice 529924": "예시: 송장 529924",
    "one drop would hide different quality states; keep audit branches": "한 번에 삭제하면 품질 상태 차이가 숨으므로 감사 분기를 보존합니다",
    "RFM receipt for one customer: compute, do not rank": "고객 한 명의 RFM 계산서: 계산하되 순위를 매기지 않습니다",
    "customer_id = 12347": "고객 ID = 12347",
    "reference_date = 2011-12-10": "기준일 = 2011-12-10",
    "recency": "최근성(recency)",
    "frequency": "빈도(frequency)",
    "monetary_gbp": "구매액(GBP)",
    "recency = 2011-12-10 - 2011-12-07 = 3 days": "최근성 = 2011-12-10 - 2011-12-07 = 3일",
    "frequency = unique invoices { 529924, 581180 } = 2": "빈도 = 고유 송장 {529924, 581180} = 2",
    "monetary = 6*2.95 + 12*1.45 = 17.70 + 17.40 = 35.10 GBP": "구매액 = 6×2.95 + 12×1.45 = 17.70 + 17.40 = 35.10 GBP",
    "same-invoice lines are counted once": "같은 송장의 행은 한 번만 셉니다",
    "focus: R = 3": "초점: R = 3",
    "focus: F = 2": "초점: F = 2",
    "focus: M = 35.10 GBP": "초점: M = 35.10 GBP",
    "result:": "결과:",
    "R, F, M  =  3,  2,  35.10 GBP": "R, F, M = 3, 2, 35.10 GBP",
    "Raw label to neutral profile registry: hash is not a rank": "원 라벨에서 중립 프로필 등록부로: 해시는 순위가 아닙니다",
    "raw label": "원 라벨",
    "centroid signature": "중심 서명",
    "SHA-256 prefix": "SHA-256 접두사",
    "human-description": "사람 설명",
    "profile id (8 hex)": "프로필 ID(16진수 8자리)",
    "cluster registry (order is not priority)": "군집 등록부(순서는 우선순위가 아님)",
    "pending review": "검토 대기",
    "[ empty ]": "[ 비어 있음 ]",
    "these are not a cluster name or a value rank": "군집 이름이나 가치 순위가 아닙니다",
    "hash order and raw label are NOT customer value / priority;": "해시 순서와 원 라벨은 고객 가치·우선순위가 아닙니다",
    "centroid change => new profile version   |   source: scikit-learn KMeans": "중심 변경 → 새 프로필 버전   |   출처: scikit-learn KMeans",
    "Profile -> review -> holdout -> monitoring: gated state machine": "프로필 → 검토 → 홀드아웃 → 모니터링: 게이트 상태 머신",
    "profile\n(fixture / prod)": "프로필\n(fixture/운영)",
    "human\ninterp": "사람\n해석",
    "holdout\nexp": "홀드아웃\n실험",
    "outcome /\nguardrail": "결과 /\n가드레일",
    "active state: profile": "현재 상태: 프로필",
    "active state: review": "현재 상태: 검토",
    "active state: holdout": "현재 상태: 홀드아웃",
    "active state: monitoring": "현재 상태: 모니터링",
    "owner: content-author": "담당: 콘텐츠 저자",
    "owner: reviewer": "담당: 검토자",
    "owner: experiment": "담당: 실험 팀",
    "owner: monitoring": "담당: 모니터링 팀",
    "runnable (fixture) / blocked (production)": "실행 가능(fixture) / 차단(운영)",
    "block_reason: awaiting human approval on review fixture": "차단 사유: 검토 fixture의 사람 승인 대기",
    "block_reason: holdout required and production_approval = False": "차단 사유: 홀드아웃 필요, production_approval=False",
    "block_reason: no production run authorized": "차단 사유: 운영 실행 미승인",
    "block_reason: production_approval = False": "차단 사유: production_approval=False",
    "education fixture complete, but production_approval = False =>": "교육용 fixture 완료, 하지만 production_approval=False →",
    "- auto_value_name = forbidden": "- 자동 가치 이름 = 금지",
    "- holdout_required = True": "- 홀드아웃 필요 = 참",
    "- human_approval = required": "- 사람 승인 = 필요",
    "- production = False": "- 운영 = 거짓",

    # 짧은 노드·계산·판정 라벨
    "     dense set": "     조밀한 집합",
    "    bad customer": "    나쁜 고객이 아님",
    " from the count)": " (빈도 계산에서 제외)",
    "(center c excluded": "(중심 c는 제외",
    "(self included in count)": "(자기 자신을 이웃 수에 포함)",
    "ARI vs next": "다음 구간 대비 ARI",
    "P=(1,1)  d2(A)=0.222  d2(B)=117.566  ->  region A": "P=(1,1)  d²(A)=0.222  d²(B)=117.566  → 영역 A",
    "P=(5,4)  d2(A)=29.884  d2(B)=35.228  ->  region A": "P=(5,4)  d²(A)=29.884  d²(B)=35.228  → 영역 A",
    "P=(8,9)  d2(A)=123.212  d2(B)=0.556  ->  region B": "P=(8,9)  d²(A)=123.212  d²(B)=0.556  → 영역 B",
    "PASS": "통과",
    "REVIEW": "검토",
    "REJECT": "거부",
    "REJECT gate": "거부 게이트",
    "active layer": "현재 층",
    "amount(GBP)": "금액(GBP)",
    "base fit": "기준 적합",
    "blocked": "차단",
    "cluster 0 = PRIMARY (5 pts)": "군집 0 = 파랑 (점 5개)",
    "cluster 1 = ORANGE  (5 pts)": "군집 1 = 주황 (점 5개)",
    "clusters": "군집 수",
    "clusters = 0": "군집 수 = 0",
    "clusters = 1": "군집 수 = 1",
    "clusters = 2": "군집 수 = 2",
    "continue / stop": "계속 / 중단",
    "core circles shown faint; no point sits on a cluster edge": "핵심점 원은 옅게 표시하며 군집 경계 위 점은 없습니다",
    "core indices: 0..9": "핵심점 인덱스: 0..9",
    "counts [29,28,33]": "개수 [29,28,33]",
    "cut: high-cut": "절단: 높음",
    "cut: mid-cut": "절단: 중간",
    "cut: low-cut": "절단: 낮음",
    "data snapshot\n(hash, transform,\nmetric fixed)": "데이터 스냅샷\n(해시·변환·\n거리 고정)",
    "date": "날짜",
    "detail": "상세",
    "down": "하강",
    "evidence": "근거",
    "forbid: stable != correct (a rerun-match is not meaning)": "금지: 안정적 ≠ 올바름(재실행 일치가 의미를 보장하지 않음)",
    "here: every dense pt": "여기서는 모든 조밀점이",
    "high": "높음",
    "inertia": "관성",
    "invoice": "송장",
    "is already core": "이미 핵심점입니다",
    "memo: k=2 -> inertia high but simple; silhouette ok,": "메모: k=2 → 관성은 높지만 단순, 실루엣 양호",
    "memo: k=3 -> inertia down, silhouette ok, min-support ok,": "메모: k=3 → 관성 감소, 실루엣·최소 지지도 양호",
    "memo: k=4 -> silhouette ok BUT min-support low + unstable": "메모: k=4 → 실루엣은 양호하지만 최소 지지도가 낮고 불안정",
    "min pairwise ARI = 0.869": "최소 쌍별 ARI = 0.869",
    "min-support": "최소 지지도",
    "no border points in": "경계점 없음:",
    "noise    = 0": "노이즈 수 = 0",
    "noise    = 2": "노이즈 수 = 2",
    "noise    = 12": "노이즈 수 = 12",
    "noise idx 10 = (1.0,1.0)": "노이즈 idx 10 = (1.0,1.0)",
    "noise idx 11 = (4.0,0.0)": "노이즈 idx 11 = (4.0,0.0)",
    "not evidence": "근거 아님",
    "ok": "통과",
    "price": "단가",
    "qty": "수량",
    "profile_9cf78ad3:  centroid [recency, frequency, monetary_gbp] = [564.40, 2.00, 2263.25]": "profile_9cf78ad3: 중심 [최근성, 빈도, 구매액] = [564.40, 2.00, 2263.25]",
    "profile_f037864d:  centroid [recency, frequency, monetary_gbp] = [21.75, 18.75, 6926.92]": "profile_f037864d: 중심 [최근성, 빈도, 구매액] = [21.75, 18.75, 6926.92]",
    "profile_fb6189f8:  centroid [recency, frequency, monetary_gbp] = [155.33, 2.33, 402.54]": "profile_fb6189f8: 중심 [최근성, 빈도, 구매액] = [155.33, 2.33, 402.54]",
    "profile_id": "프로필 ID",
    "raw units R/F/M": "원 단위 R/F/M",
    "raw_label": "원 라벨",
    "reason_code = CANCEL_PREFIX_C": "사유 코드 = CANCEL_PREFIX_C",
    "reason_code = NONPOSITIVE_QTY_OR_PRICE": "사유 코드 = NONPOSITIVE_QTY_OR_PRICE",
    "reason_code = MISSING_CUSTOMER_ID": "사유 코드 = MISSING_CUSTOMER_ID",
    "reason_code = PASS_ALL": "사유 코드 = PASS_ALL",
    "review\n(fixture / prod)": "검토\n(fixture/운영)",
    "rows": "행 수",
    "schema only - no numeric scores": "스키마만 표시·수치 점수 없음",
    "schema only - no uplift numbers": "스키마만 표시·uplift 수치 없음",
    "seed sensitivity (0.869) and sample sensitivity (1.0) are different axes": "seed 민감도(0.869)와 표본 민감도(1.0)는 다른 축입니다",
    "silhouette": "실루엣",
    "spread pending": "분산 검토 대기",
    "stability": "안정성",
    "state: BOUNDARY": "상태: 경계",
    "state: CLUSTERED": "상태: 군집 소속",
    "step": "단계",
    "strength": "소속 강도(strength)",
    "subsample": "부분표본",
    "tag: blocked": "태그: 차단",
    "tag: runnable": "태그: 실행 가능",
    "this fixture": "이 fixture에서는",
}


def L(text):
    """Return the Korean rendering of a source label, preserving English in source."""
    if lang() == "en" or not text:
        return text
    return KOREAN_TEXT.get(text, text)


def localize_figure(fig):
    """Localize every visible matplotlib text artist immediately before rasterization."""
    for artist in fig.findobj(match=Text):
        before = artist.get_text()
        after = L(before)
        if after != before:
            artist.set_text(after)
            artist.set_fontfamily(SANS)
    if os.environ.get("VIZ_DUMP_TEXT") == "1":
        for value in sorted({artist.get_text() for artist in fig.findobj(match=Text) if artist.get_text()}):
            print("TEXT", repr(value))


def assert_text_inside_canvas(fig):
    """Fail generation when Korean glyph metrics push visible text off the canvas."""
    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    canvas = fig.bbox
    outside = []
    for artist in fig.findobj(match=Text):
        if not artist.get_visible() or not artist.get_text().strip():
            continue
        # Matplotlib may keep locator-generated numeric ticks just outside the
        # active axes range. They are clipped by the axes and are not artwork.
        if re.fullmatch(r"[-+−]?\d+(?:\.\d+)?", artist.get_text().strip()):
            continue
        box = artist.get_window_extent(renderer=renderer)
        if box.x0 < canvas.x0 - 2 or box.y0 < canvas.y0 - 2 or box.x1 > canvas.x1 + 2 or box.y1 > canvas.y1 + 2:
            outside.append((artist.get_text(), tuple(round(value, 1) for value in box.bounds)))
    assert not outside, f"text outside 1280x720 canvas: {outside}"


# ---------------------------------------------------------------- 다이어그램 좌표계
def canvas():
    """xlim 0..100, ylim 0..100 좌표계의 빈 프레임(고정 캔버스 1280x720)."""
    fig, ax = plt.subplots(figsize=(W, H), dpi=DPI)
    fig.patch.set_facecolor(CANVAS)
    ax.set_facecolor(CANVAS)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis("off")
    fig.subplots_adjust(left=0, right=1, bottom=0, top=1)
    return fig, ax


def title(ax, text, y=93.0, x=50.0, size=19, color=INK):
    ax.text(x, y, text, ha="center", va="center", fontsize=size, color=color,
            fontfamily=SANS, fontweight="bold", zorder=8)


def note(ax, x, y, text, color=INK, size=14, ha="left", weight="bold", family=SANS):
    ax.text(x, y, text, ha=ha, va="center", fontsize=size, color=color,
            fontfamily=family, fontweight=weight, zorder=8)


def box(ax, x, y, w, h, text="", face=CANVAS, edge=INK, tcol=INK, fs=14, lw=2.4,
        family=SANS, weight="bold"):
    ax.add_patch(Rectangle((x, y), w, h, facecolor=face, edgecolor=edge,
                           linewidth=lw, zorder=2, joinstyle="miter"))
    if text:
        ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs,
                color=tcol, fontfamily=family, fontweight=weight, zorder=3)


def arrow(ax, p0, p1, color=INK, lw=2.6, style="-|>", ms=16):
    ax.add_patch(FancyArrowPatch(p0, p1, arrowstyle=style, mutation_scale=ms,
                                 linewidth=lw, color=color, zorder=5,
                                 shrinkA=0, shrinkB=0))


def table(ax, x, y_top, header, rows, col_w, row_h=5.4, fs=12.5,
          cell_style=None, header_fill="#f2f4f7", label=None, label_color=INK,
          dim=False):
    """표 하나. cell_style={(r,c):(face,edge,text_color,weight)}. 반환 bbox."""
    cell_style = cell_style or {}
    total_w = sum(col_w)
    base_edge = FAINT if dim else INK
    base_text = MUTED if dim else INK
    lw = 1.6 if dim else 2.2
    if label is not None:
        ax.text(x, y_top + 4.0, label, ha="left", va="center", fontsize=14,
                color=MUTED if dim else label_color, fontfamily=SANS,
                fontweight="bold", zorder=6)
    cx = x
    for j, name in enumerate(header):
        ax.add_patch(Rectangle((cx, y_top - row_h), col_w[j], row_h,
                               facecolor=CANVAS if dim else header_fill,
                               edgecolor=base_edge, linewidth=lw, zorder=2,
                               joinstyle="miter"))
        ax.text(cx + col_w[j] / 2, y_top - row_h / 2, name, ha="center", va="center",
                fontsize=fs, color=base_text, fontfamily=MONO, fontweight="bold",
                zorder=3)
        cx += col_w[j]
    for i, row in enumerate(rows):
        cy = y_top - row_h * (i + 2)
        cx = x
        for j, val in enumerate(row):
            face, edge, tcol, weight = CANVAS, base_edge, base_text, "normal"
            if (i, j) in cell_style:
                face, edge, tcol, weight = cell_style[(i, j)]
            ax.add_patch(Rectangle((cx, cy), col_w[j], row_h, facecolor=face,
                                   edgecolor=edge,
                                   linewidth=lw + (0.6 if (i, j) in cell_style else 0),
                                   zorder=2, joinstyle="miter"))
            ax.text(cx + col_w[j] / 2, cy + row_h / 2, val, ha="center", va="center",
                    fontsize=fs, color=tcol, fontfamily=MONO, fontweight=weight,
                    zorder=3)
            cx += col_w[j]
    y_bottom = y_top - row_h * (len(rows) + 1)
    return (x, y_bottom, x + total_w, y_top)


def textlines(ax, rows, x=7.0, y_top=80.0, dy=6.0, size=14.0):
    """고정폭 텍스트 줄 목록. rows=[(text,color,weight)]. 반환 y 좌표 리스트."""
    ys = []
    for i, (text, color, weight) in enumerate(rows):
        y = y_top - i * dy
        ys.append(y)
        ax.text(x, y, text, ha="left", va="center", fontsize=size, color=color,
                fontfamily=MONO, fontweight=weight, zorder=3)
    return ys


# ---------------------------------------------------------------- 산점도 좌표계
def scatter_fig(rect=(0.10, 0.09, 0.84, 0.74), equal=True):
    """실제 데이터 좌표 산점도용 fig+ax(1280x720). rect=(l,b,w,h) figure fraction.

    상단 여백(0.74 top ≈ y>0.83)에 title()을 figure 좌표로 얹는다.
    """
    fig = plt.figure(figsize=(W, H), dpi=DPI)
    fig.patch.set_facecolor(CANVAS)
    ax = fig.add_axes(rect)
    ax.set_facecolor(CANVAS)
    for s in ax.spines.values():
        s.set_edgecolor(INK)
        s.set_linewidth(2.0)
    ax.tick_params(colors=INK, labelsize=12, width=1.6)
    if equal:
        ax.set_aspect("equal", adjustable="box")
    return fig, ax


def fig_title(fig, text, y=0.945, x=0.5, size=19, color=INK):
    fig.text(x, y, text, ha="center", va="center", fontsize=size, color=color,
             fontfamily=SANS, fontweight="bold")


def fig_note(fig, x, y, text, color=INK, size=13, ha="left", weight="bold", family=SANS):
    fig.text(x, y, text, ha=ha, va="center", fontsize=size, color=color,
             fontfamily=family, fontweight=weight)


# ---------------------------------------------------------------- 저장
def save(fig, out_dir: Path, state: str):
    localize_figure(fig)
    assert_text_inside_canvas(fig)
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / f"{state}.webp"
    fig.savefig(path, format="webp", facecolor=CANVAS, dpi=DPI)  # bbox_inches 미사용 → 1280x720 고정
    plt.close(fig)
    print("saved", out_dir.name + "/" + path.name)
    return path
