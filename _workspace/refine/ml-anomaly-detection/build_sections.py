#!/usr/bin/env python3
"""14장 staging 절을 개선본으로 재구성합니다. concept.json은 읽거나 쓰지 않습니다."""
from __future__ import annotations

import json
from pathlib import Path

BASE = Path(__file__).resolve().parent
SECTIONS = BASE / "sections"


def text(body: str) -> dict:
    return {"type": "text", "body_md": body}


def visual(viz: str, caption: str, body: str) -> dict:
    return {"type": "visual", "viz": viz, "caption": caption, "body_md": body}


def collapse(title: str, body: str) -> dict:
    return {"type": "collapse", "title": title, "default_open": False,
            "blocks": [{"type": "text", "body_md": body}]}


DATA = {
"01-defining-anomalies.json": {
  "id": "defining-anomalies", "title": "무엇을 이상으로 정의할 것인가", "citations": ["uci-ai4i-2020"],
  "flow": [
    text("> <span data-color=\"emphasis\">**어디에 쓰이나요?**</span> — 모델보다 먼저 정상 맥락·관찰 단위·조사 비용을 정할 때 씁니다.\n>\n> <span data-color=\"emphasis\">**TL;DR**</span> — 이상 점수는 정상 패턴에서 벗어난 정도이지 고장 확률이 아닙니다. 같은 값도 mode·시간창·조치 가능성에 따라 조사 대상이 달라집니다."),
    text("### 이상은 값이 아니라 조사 계약입니다\n\n높은 torque가 고부하에서는 정상이고 저부하에서는 위험할 수 있습니다. 먼저 한 행이 시점·window·episode 중 무엇인지, 어떤 mode와 비교하는지, 하루 몇 건을 검토할지를 적습니다. score는 후보를 정렬하고 사람 검토가 fault label을 만듭니다."),
    visual("defining-anomalies-v1", "rare에서 action까지의 정의 사슬", "고정된 torque 65와 score 0.71에서 mode만 바꿔 알림 결정을 비교합니다.\n\n**[고부하 모드]** — 상한 80 아래라 조사 큐에 넣지 않습니다.\n\n**[저부하 모드]** — 상한 55를 넘어 같은 사건이 조사 대상이 됩니다."),
    text("### 단일점·맥락·집단 이상을 구분합니다\n\n한 값 자체가 먼 **단일점 이상**, 조건 안에서만 어긋나는 **맥락 이상**, 개별 값은 평범하지만 순서가 깨지는 **집단 이상**은 서로 다른 관찰 단위를 요구합니다. 완만한 상승은 점 임계선보다 window slope나 episode 규칙으로 봅니다."),
    visual("defining-anomalies-v2", "세 종류 anomaly의 센서 타임라인", "60분 센서축과 임계선은 고정하고 강조할 이상 유형을 바꿉니다.\n\n**[단일점]** — 한 시점의 큰 spike가 보입니다.\n\n**[맥락]** — 야간 mode에서는 평범해 보이는 값이 기준을 벗어납니다.\n\n**[집단]** — 개별 점은 임계선을 넘지 않아도 연속 상승 전체가 이상입니다."),
    text("### 점을 episode로 묶고 label 시간을 잠급니다\n\n연속 hit를 모두 ticket로 만들면 alarm flood가 납니다. cooldown·회복 조건으로 episode를 만들고, feature cutoff 뒤 기록은 입력에서 제외합니다. fault label은 detector와 policy를 잠근 회고 window에서만 열며, 본 뒤 모델을 바꾸면 새 holdout이 필요합니다."),
    visual("defining-anomalies-v3", "원시 센서에서 alert episode까지", "같은 여덟 hit에 묶기 간격만 바꿔 ticket 수를 비교합니다.\n\n**[2분 묶기]** — 짧은 간격은 다섯 episode를 내보냅니다.\n\n**[4분 묶기]** — 긴 간격은 세 episode로 합쳐 workload를 줄입니다."),
    text("### AI4I는 끝까지 합성 데이터로 읽습니다\n\nAI4I 2020은 실제 산업 상황을 반영하도록 만든 **합성 데이터**입니다. UCI 기준 10,000행·6개 입력 특징·CC BY 4.0이며 실제 공장 측정 이력이 아닙니다. `machine_failure`와 failure-mode target은 fit·threshold에서 제외하고 잠긴 회고 평가에만 씁니다."),
    visual("defining-anomalies-v4", "AI4I 합성 생성 맥락 카드", "출처·행 수·라이선스는 고정하고 특징의 가용 시점을 바꿔 봅니다.\n\n**[torque]** — 사건 시점에 사용할 수 있는 센서 특징입니다.\n\n**[공구 마모]** — 누적 특징이라 계산 시점과 단위를 기록합니다.\n\n**[결과 target]** — 사건 뒤 생기는 정답이므로 detector 입력에서 제외합니다."),
    text("### label이 없다는 말은 정상이라는 뜻이 아닙니다\n\n정비 직전·센서 교체·startup이 정상 학습창에 섞이면 모델이 incident를 정상으로 흡수할 수 있습니다. 기간과 제외 사유를 owner가 승인하고 원본 score·model version·policy version을 남깁니다."),
    visual("defining-anomalies-v5", "정상 학습창 오염 지도", "30일 사건 log는 고정하고 학습창만 이동합니다.\n\n**[오염 없음]** — 알려진 incident를 피한 기간을 reference로 씁니다.\n\n**[incident 겹침]** — incident가 학습창에 들어가 경계가 위험 패턴을 정상으로 배울 수 있습니다."),
    collapse("더 살펴보기 — ID·결과 변수·가용 시점 점검", "UID·Product ID는 식별 shortcut이 될 수 있고 TWF·HDF·PWF·OSF·RNF는 결과 target입니다. 각 특징에 생성 시점·서빙 가용성·단위·owner를 적고, 정비 뒤에 생기는 값은 offline 성능이 높아도 입력에서 제외합니다."),
    text("### 코드로 확인하기\n\n오른쪽 실습은 설비별 상한 rule로 alert 두 건을 만든 뒤, 다른 fixture에서 전역 z-score와 mode별 z-score가 결론을 어떻게 바꾸는지 확인합니다."),
    text("### 마무리\n\n> **한 줄 정리** — 이상은 맥락·시간창·episode·조사 비용으로 정의한 후보이며, score와 fault verdict, 비지도 fit과 잠긴 label 평가는 분리합니다."),
  ]},
"02-isolation-forest.json": {
  "id": "isolation-forest", "title": "Isolation Forest와 isolation path", "citations": ["sklearn-isolation-forest"],
  "flow": [
    text("> <span data-color=\"emphasis\">**어디에 쓰이나요?**</span> — 라벨이 부족한 표 데이터에서 외곽 행을 빠르게 조사 순서로 세울 때 씁니다.\n>\n> <span data-color=\"emphasis\">**TL;DR**</span> — 무작위 cut에서 짧은 경로로 고립되는 행일수록 더 비정상적입니다. score·offset·alert policy·고장 확인은 서로 다른 단계입니다."),
    text("### 외곽점은 적은 cut으로 혼자 남습니다\n\n분류트리처럼 label을 맞추는 split을 찾지 않습니다. feature와 cut을 무작위로 골라 한 행만 남을 때까지 나누고 여러 tree의 path를 평균합니다. 한 tree의 우연을 forest가 줄입니다."),
    visual("isolation-forest-v1", "2D 점을 고립시키는 무작위 cut", "같은 점 구름에서 선택한 점만 바꿔 필요한 cut을 비교합니다.\n\n**[외곽점]** — 군집 밖 점은 한 번의 cut으로 고립됩니다.\n\n**[중심점]** — 밀집한 점은 여러 cut 뒤에야 혼자 남습니다."),
    text("### path length는 여러 tree에서 검산합니다\n\nroot 깊이를 0으로 두면 방문 node 수에서 1을 뺀 값이 edge 수입니다. 실제 sklearn score에는 작은 leaf 보정이 더 들어가므로 raw depth 평균을 공식 score로 부르지 않습니다."),
    visual("isolation-forest-v2", "tree 다섯 개의 path ledger", "train 8점·다섯 tree·seed를 고정하고 probe 열을 바꿉니다.\n\n**[중심 probe]** — 중심 0.0은 평균 path 3.0입니다.\n\n**[경계 probe]** — 0.18도 이 fixture에서는 평균 path 3.0입니다.\n\n**[외곽 probe]** — 3.0은 모든 tree에서 path 1로 가장 빨리 고립됩니다."),
    {"type": "formula", "katex": "s(x)=2^{-\\mathbb{E}[h(x)]/c(n)}", "note": "평균 path가 짧을수록 원 논문의 이상 점수는 1에 가까워집니다. sklearn API의 반환 방향은 별도 계약으로 확인합니다.", "vars": [{"sym": "h(x)", "meaning": "한 tree의 isolation path 길이"}, {"sym": "c(n)", "meaning": "subsample 크기 n의 정규화 상수"}]},
    text("### sklearn score 방향과 offset을 고정합니다\n\n`score_samples`는 낮을수록 더 비정상이고 `decision_function = score_samples - offset_`입니다. decision이 0 아래면 `predict=-1`입니다. 다른 도구의 방향이 다를 수 있으므로 score name·direction·offset을 artifact와 UI에 함께 기록합니다."),
    visual("isolation-forest-v3", "raw score에서 decision으로의 축 변환", "여덟 raw score와 offset은 고정하고 행만 바꿉니다.\n\n**[정상 행]** — raw에서 offset을 빼면 decision 0 위, label 1입니다.\n\n**[외곽 행]** — 더 낮은 raw는 decision 0 아래로 내려가 label -1입니다."),
    text("### 안정성 plateau와 비용을 함께 봅니다\n\n`max_samples`가 너무 작으면 정상 구조를 놓치고, tree 수가 많으면 top-k는 안정되지만 node·latency는 계속 늘어납니다. seed 반복의 rank overlap과 실제 latency가 멈춤점을 정합니다."),
    visual("isolation-forest-v4", "max_samples·tree 수와 rank 안정성", "같은 snapshot에서 무엇을 강조할지만 바꿉니다.\n\n**[순위 안정성]** — tree 수가 늘며 top-20 Jaccard가 plateau에 접근합니다.\n\n**[비용]** — 같은 구간에서도 latency는 계속 증가합니다."),
    text("### 무관 특징은 유효한 cut 기회를 희석합니다\n\nscale 자체보다 단위 오류·긴 tail·범주 인코딩·중복 특징을 먼저 봅니다. 고차원 잡음이 많으면 signal feature를 고를 확률이 낮아져 rank가 흔들릴 수 있습니다."),
    visual("isolation-forest-v5", "무관 특징이 path를 소비하는 과정", "signal 두 개와 anomaly 행은 고정하고 잡음 특징 수를 바꿉니다.\n\n**[잡음 없음]** — cut 대부분이 signal에 쓰입니다.\n\n**[잡음 10개]** — signal 선택 비율과 top-k overlap이 낮아집니다.\n\n**[잡음 100개]** — 같은 tree budget으로는 잡음이 cut 기회를 지배합니다."),
    collapse("더 살펴보기 — contamination과 설명의 한계", "contamination은 path 학습보다 offset을 정하는 판정 가정에 가깝고 실제 fault prevalence가 아닙니다. 짧은 path를 만든 feature를 보여도 인과 원인을 증명하지는 못하므로 센서 품질·mode·정비 log를 사람이 함께 봅니다."),
    text("### 코드로 확인하기\n\n오른쪽 실습은 3.0의 음수 decision과 -1 판정을 확인한 뒤, 같은 원리를 probe별 tree path로 검산합니다."),
    text("### 마무리\n\n> **한 줄 정리** — Isolation Forest는 짧은 평균 path로 조사 순서를 만들며, score 방향·seed·rank 안정성·alert policy가 결과의 일부입니다."),
  ]},
"03-lof-ocsvm-density.json": {
  "id": "lof-ocsvm-density", "title": "LOF·One-Class SVM — 지역 밀도와 경계", "citations": ["sklearn-lof", "sklearn-ocsvm"],
  "flow": [
    text("> <span data-color=\"emphasis\">**어디에 쓰이나요?**</span> — 여러 밀도 군집 안의 지역 이상에는 LOF를, 정상 reference로 신규 요청을 판정할 때는 novelty LOF나 OCSVM을 비교합니다.\n>\n> <span data-color=\"emphasis\">**TL;DR**</span> — LOF 모드는 데이터 역할 계약이고, OCSVM은 scaling된 RBF 경계입니다. 서로 다른 score를 같은 확률처럼 합치지 않습니다."),
    text("### LOF는 이웃보다 성긴 점을 찾습니다\n\n멀리 있는 작은 군집도 자체 밀도가 높으면 정상일 수 있습니다. LOF는 probe의 지역 밀도를 이웃 밀도와 비교하므로 거리 metric과 이웃 수가 의미 있는 데이터에서 씁니다."),
    visual("lof-ocsvm-density-v1", "두 밀도 cluster와 local outlier", "같은 점과 이웃 규칙에서 probe만 바꿉니다.\n\n**[지역 이상점]** — 가까운 이웃보다 성겨 LOF가 크게 나옵니다.\n\n**[먼 정상점]** — 전역으로 멀어도 자기 군집 밀도와 비슷해 LOF가 1에 가깝습니다."),
    text("### n_neighbors는 locality의 크기입니다\n\nk가 작으면 noise·duplicate에 민감하고, 크면 다른 cluster까지 이웃으로 섞입니다. 정상 mode의 최소 표본 수와 seed 반복 top-k overlap으로 후보를 비교합니다."),
    visual("lof-ocsvm-density-v2", "k에 따른 neighborhood 팽창", "점 위치와 거리 metric은 고정하고 이웃 수만 바꿉니다.\n\n**[이웃 3개]** — 매우 국소적인 반경을 봅니다.\n\n**[이웃 10개]** — 같은 mode의 넓은 구조를 포함합니다.\n\n**[이웃 30개]** — 다른 cluster까지 들어와 지역 비교가 전역화됩니다."),
    text("### train 탐색과 신규 scoring을 분리합니다\n\n기본 `novelty=False`는 train 내부에서 `fit_predict`와 `negative_outlier_factor_`를 쓰는 모드입니다. 신규 요청은 정상 train에 `novelty=True`로 fit한 객체에서만 `predict`·`decision_function`을 호출합니다."),
    visual("lof-ocsvm-density-v3", "LOF 두 모드의 API 상태도", "train과 new partition은 고정하고 허용 API lane을 바꿉니다.\n\n**[학습 내부 탐색]** — train의 후보를 찾지만 신규 요청 predict 경로는 없습니다.\n\n**[신규 요청]** — 정상 reference를 fit하고 새 행만 score합니다."),
    text("### OCSVM은 scaling된 정상 영역을 감쌉니다\n\nRBF One-Class SVM은 정상점 대부분을 포함하는 비선형 경계를 만듭니다. `nu`는 실제 고장률이 아니고, gamma가 너무 크면 train noise를 따라 작은 섬과 구멍을 만들 수 있습니다."),
    visual("lof-ocsvm-density-v4", "RBF 정상 경계의 gamma 변화", "정상 train·nu·grid는 고정하고 gamma만 바꿉니다.\n\n**[낮은 gamma]** — 경계가 넓고 매끄럽습니다.\n\n**[중간 gamma]** — 이 fixture의 정상 구조를 적당히 감쌉니다.\n\n**[높은 gamma]** — 경계가 잘게 휘어 noise에 민감해집니다."),
    text("### scaler는 모델 artifact의 일부입니다\n\nRBF 거리는 수치 단위에 민감합니다. rpm과 torque의 원 단위를 그대로 쓰면 큰 수치 축이 거리를 지배하므로 `StandardScaler`를 정상 train에 fit해 OCSVM과 함께 저장합니다."),
    visual("lof-ocsvm-density-v5", "scaling 전후 OCSVM 거리", "세 점·scaler 통계·gamma는 고정하고 좌표계만 바꿉니다.\n\n**[원 단위]** — 큰 rpm 차이가 거리 대부분을 차지합니다.\n\n**[표준화]** — 두 특징이 비교 가능한 크기로 기여합니다."),
    collapse("더 살펴보기 — OCSVM 비용과 score adapter", "kernel OCSVM은 표본 수가 커질수록 학습·메모리 비용이 빠르게 늘 수 있습니다. 모델별 score name·direction·offset·scaler를 adapter에 저장하고 공통 UI에서는 rank나 검증된 정책으로만 비교합니다. 원시 score 평균은 금지합니다."),
    text("### 코드로 확인하기\n\n오른쪽 실습은 기본 LOF의 train 전용 계약을 확인한 뒤, 별도 정상 reference에서 novelty LOF와 scaled OCSVM을 신규 probe에 적용합니다."),
    text("### 마무리\n\n> **한 줄 정리** — LOF는 지역 밀도와 모드 계약을, OCSVM은 scaling·gamma·nu·비용 계약을 요구하며 score는 확률이 아닙니다."),
  ]},
"04-contamination-alert-threshold.json": {
  "id": "contamination-alert-threshold", "title": "contamination·score·alert threshold", "citations": ["sklearn-isolation-forest", "sklearn-lof"],
  "flow": [
    text("> <span data-color=\"emphasis\">**어디에 쓰이나요?**</span> — detector가 만든 score를 현장 review capacity와 비용에 맞는 alert policy로 바꿀 때 씁니다.\n>\n> <span data-color=\"emphasis\">**TL;DR**</span> — contamination은 fault rate가 아니며, model offset과 운영 threshold·top-k는 별도 version으로 관리합니다."),
    text("### score와 verdict 사이에 정책이 있습니다\n\nscikit-learn의 `decision_function<0`은 model offset 아래라는 뜻입니다. 현장에서는 -1 전부를 ticket로 만들 수도, 더 엄격한 threshold로 일부만 보낼 수도 있습니다. raw·decision·model label·alert를 함께 저장합니다."),
    visual("contamination-alert-threshold-v1", "offset과 운영 threshold", "같은 sklearn score와 offset에서 운영 threshold만 바꿉니다.\n\n**[엄격한 정책]** — 일부 -1 행도 workload 때문에 보류합니다.\n\n**[느슨한 정책]** — decision 0 위의 행까지 조사 큐에 들어옵니다."),
    text("### contamination은 잘리는 꼬리 비율 가정입니다\n\n같은 train score에서도 contamination을 바꾸면 offset과 -1 개수가 달라집니다. score 순위가 좋아졌다는 뜻도, 실제 고장률을 알아냈다는 뜻도 아닙니다."),
    visual("contamination-alert-threshold-v2", "contamination별 score 꼬리", "score 318개와 순위는 고정하고 비율 가정만 바꿉니다.\n\n**[1% 가정]** — 가장 좁은 꼬리만 -1로 자릅니다.\n\n**[5% 가정]** — offset이 이동해 16개가 표시됩니다.\n\n**[10% 가정]** — 같은 순위에서 32개가 표시됩니다."),
    text("### score 방향은 fixture로 잠급니다\n\nAPI마다 높을수록 또는 낮을수록 이상일 수 있습니다. 최저·최고 행 ID와 queue 선두를 contract test로 남겨 chart·batch·serving의 정렬 방향을 맞춥니다."),
    visual("contamination-alert-threshold-v3", "score 방향 뒤집기 오류", "행 ID와 raw score는 고정하고 방향 metadata만 바꿉니다.\n\n**[낮을수록 이상]** — 최저 raw의 r0가 조사 큐 선두입니다.\n\n**[높을수록 이상]** — 반대로 정렬해 가장 정상적인 r4가 선두가 되는 오류를 보여 줍니다."),
    text("### 고정 threshold와 top-k는 다른 drift를 만듭니다\n\n고정 threshold는 절대 수준을 보존하지만 alert 수가 흔들립니다. top-k는 workload를 고정하지만 cutoff score가 움직입니다. 절대 위험 하한과 일일 검토 용량 상한을 모두 계약해야 한다면, threshold로 후보를 거른 뒤 최대 k건만 보내는 결합 정책을 설계할 수 있습니다."),
    visual("contamination-alert-threshold-v4", "threshold 정책과 top-k budget", "k와 threshold는 고정하고 score snapshot만 바꿉니다.\n\n**[기준 분포]** — threshold alert는 1건이고 top-12 cutoff는 0.48입니다.\n\n**[이동한 분포]** — threshold alert는 30건으로 늘고 top-12 cutoff는 0.68로 올라갑니다."),
    text("### 비용표는 숫자보다 소유자가 중요합니다\n\nthreshold별 TP·FP·FN과 review·정지·놓침 비용을 계산하되, 비용 단위와 capacity의 owner를 기록합니다. 작은 회고 label에서 나온 최적값은 release 후보일 뿐 자동 답이 아닙니다."),
    visual("contamination-alert-threshold-v5", "alert 비용과 capacity frontier", "score·label·capacity는 고정하고 놓침 비용 가정만 바꿉니다.\n\n**[놓침 비용 낮음]** — review 비용을 아끼는 높은 threshold가 유리합니다.\n\n**[놓침 비용 높음]** — 더 많은 false alert를 감수하고 threshold를 낮춥니다."),
    collapse("더 살펴보기 — flood·silence 진단 순서", "alert rate 급증은 실제 fault, sensor 오류, mode mix, schema 문제, policy 변경 중 무엇이든 될 수 있습니다. 급감도 detector 실패나 missing data일 수 있습니다. 재학습 전 input quality→version→process change→성숙 label 순서로 분해합니다."),
    text("### 코드로 확인하기\n\n오른쪽 실습은 sklearn raw·offset 관계를 오차 0으로 검산한 뒤, 방향이 명시된 별도 회고 fixture에서 budget 2·4·6의 포착과 precision을 비교합니다."),
    text("### 마무리\n\n> **한 줄 정리** — detector score와 alert policy를 분리하고 방향·offset·capacity·비용·label 잠금을 함께 versioning합니다."),
  ]},
"05-evaluation-scarce-labels.json": {
  "id": "evaluation-scarce-labels", "title": "라벨이 부족할 때의 평가", "citations": ["uci-ai4i-2020"],
  "flow": [
    text("> <span data-color=\"emphasis\">**어디에 쓰이나요?**</span> — fault label이 늦고 일부 사건만 검토될 때 detector와 조사 정책의 가치를 회고 평가할 때 씁니다.\n>\n> <span data-color=\"emphasis\">**TL;DR**</span> — top-k 효율, random audit, 잠긴 시간 holdout, count와 interval을 함께 봅니다. pending은 정상 label이 아닙니다."),
    text("### label은 여러 지연·편향 출처에서 만들어집니다\n\n정비 log·운영자 review·후속 고장은 서로 다른 사건을 관찰합니다. event ID·timestamp·source·confidence·maturity를 evidence ledger에 남기고 하나의 완전한 truth처럼 합치지 않습니다."),
    visual("evaluation-scarce-labels-v1", "score와 세 label 출처의 합류", "같은 alert에 연결할 evidence source만 바꿉니다.\n\n**[정비 기록]** — 수리 개입은 남지만 예방된 fault가 false alert처럼 보일 수 있습니다.\n\n**[운영자 검토]** — 빠르지만 alert된 사건에 선택 편향이 있습니다.\n\n**[후속 고장]** — 강한 근거지만 심각한 사건과 긴 지연에 치우칩니다."),
    text("### precision@k는 review budget의 직접 지표입니다\n\nscore 순으로 k건을 검토할 때 TP/k와 known fault 포착률을 함께 셉니다. precision만 높이려고 k를 줄이면 놓침이 늘고, recall만 높이려고 늘리면 queue가 감당하지 못합니다."),
    visual("evaluation-scarce-labels-v2", "top-k queue와 포착 밀도", "20개 event와 stable order는 고정하고 k만 바꿉니다.\n\n**[상위 5건]** — known fault 4건을 이미 모두 포착해 recall 1.0, precision 0.8입니다.\n\n**[상위 10건]** — 포착 fault는 4건으로 그대로이고 false alert만 5건 더 늘어 precision이 0.4로 떨어집니다.\n\n**[상위 20건]** — recall은 여전히 1.0이지만 전체를 검토하므로 precision은 0.2이고 우선순위 이득이 사라집니다."),
    text("### top score 밖도 무작위로 확인합니다\n\nalert만 검토하면 낮은 score의 false negative를 볼 수 없습니다. score 구간별 random audit와 blind review를 추가하고 reviewer·근거·합의 상태를 남깁니다."),
    visual("evaluation-scarce-labels-v3", "top-k review와 random audit", "daily budget은 고정하고 표본 배분만 바꿉니다.\n\n**[조사 큐만]** — 낮은 score 영역의 놓침은 관찰할 수 없습니다.\n\n**[조사 큐 + 무작위 감사]** — 전 구간 표본이 생겨 verification bias를 줄입니다."),
    text("### 과거 fit과 미래 label 공개 순서를 잠급니다\n\n과거 정상 reference로 fit하고 미래 기간을 score한 뒤 detector·threshold·k를 고정합니다. label delay가 지난 행만 열어 평가하며 인접 window가 양쪽에 겹치지 않게 gap을 둡니다."),
    visual("evaluation-scarce-labels-v4", "과거 fit과 미래 회고 평가", "cutoff·gap·maturity rule은 고정하고 평가 월을 바꿉니다.\n\n**[첫째 달]** — detector를 잠그고 미래 score를 저장합니다.\n\n**[둘째 달]** — 같은 계약으로 다음 snapshot을 평가합니다.\n\n**[셋째 달]** — label이 성숙한 행만 metric에 들어갑니다."),
    text("### 작은 n에서는 비율보다 count가 먼저입니다\n\n3/4와 300/400은 둘 다 0.75지만 증거 강도는 다릅니다. TP·FP·FN·reviewed n과 interval을 함께 쓰고, 연속 window는 machine·episode 단위로 묶어 resample합니다."),
    visual("evaluation-scarce-labels-v5", "같은 precision, 다른 검토 표본", "point estimate 0.75는 고정하고 표본·episode 구조만 바꿉니다.\n\n**[검토 4건]** — 한 건이 25%p라 interval이 매우 넓습니다.\n\n**[검토 400건]** — 독립 표본이면 interval이 좁아집니다.\n\n**[에피소드 묶음 400건]** — 행 수는 같아도 effective n이 작아 interval이 다시 넓어집니다."),
    collapse("더 살펴보기 — proxy label과 lead time", "정비 ticket·sensor limit·operator note는 proxy라는 이름과 한계를 유지합니다. fault 한 건 전의 alert 100개는 episode TP 하나일 수 있고, 첫 유효 alert에서 fault까지 lead time을 따로 계산합니다. 약한 label을 학습에 넣으면 semi-supervised version으로 분리합니다."),
    text("### AI4I 평가의 경계\n\nAI4I는 완전한 합성 target 덕분에 평가 코드를 검산하기 좋지만 실제 정비 log의 누락·지연·개입 효과를 재현하지 않습니다. DOI `10.24432/C5HS5C`·CC BY 4.0을 유지하고 실제 공장 성능 주장에 쓰지 않습니다."),
    text("### 코드로 확인하기\n\n오른쪽 실습은 k=3·5·8의 포착 밀도를 비교하고, 별도 시간 fixture에서 과거 정상 fit→미래 score→잠긴 label 평가 순서를 확인합니다."),
    text("### 마무리\n\n> **한 줄 정리** — 희소 label 평가는 top-k와 random audit, 시간 잠금, label provenance, count·interval·episode 단위를 함께 요구합니다."),
  ]},
"06-sensor-anomaly-ops-review.json": {
  "id": "sensor-anomaly-ops-review", "title": "센서 이상 운영 심의 — alert에서 feedback까지", "citations": ["uci-ai4i-2020"],
  "flow": [
    text("> <span data-color=\"emphasis\">**어디에 쓰이나요?**</span> — 센서 score를 episode·사람 검토·지연 label로 연결할 때 씁니다.\n>\n> <span data-color=\"emphasis\">**TL;DR**</span> — schema gate→episode→evidence→maturity 순서로 운영하며 score를 자동 fault verdict와 분리합니다."),
    text("### 운영 단위는 point가 아니라 episode입니다\n\n연속 hit를 매번 ticket로 만들지 않고 cooldown·최소 지속시간·회복 조건으로 묶습니다. 너무 짧으면 flood, 너무 길면 서로 다른 fault를 합치므로 raw score와 policy version을 남겨 replay합니다."),
    visual("sensor-anomaly-ops-review-v1", "raw hit에서 episode ticket까지", "20분 score와 threshold는 고정하고 cooldown만 바꿉니다.\n\n**[짧은 cooldown]** — 가까운 hit도 별도 episode가 되어 ticket가 많습니다.\n\n**[긴 cooldown]** — 연속 hit를 더 길게 묶어 workload를 줄입니다."),
    text("### detector 전에 schema gate가 섭니다\n\n센서 이름·단위·sampling rate·timezone·machine ID·valid range를 검사합니다. 단위 오류·시간 역전·누락은 0으로 채우지 않고 quarantine과 data-quality alert로 분리합니다."),
    visual("sensor-anomaly-ops-review-v2", "sensor ingestion schema gate", "schema version과 오류 code는 고정하고 요청 fixture만 바꿉니다.\n\n**[정상 입력]** — 검증을 통과해 detector로 갑니다.\n\n**[단위 오류]** — 범위를 벗어난 단위를 격리합니다.\n\n**[시간 역전]** — 이전 event time보다 빠른 요청을 차단합니다.\n\n**[센서 누락]** — 필수 필드가 없어 score를 만들지 않습니다."),
    text("### model과 policy를 독립 version으로 기록합니다\n\ndetector에는 scaler·feature order·score direction을, policy에는 threshold·top-k·cooldown·rollback을 둡니다. 설정 변경도 shadow replay를 거칩니다."),
    visual("sensor-anomaly-ops-review-v3", "detector×policy 조합 matrix", "같은 replay score에서 한 축만 바꿔 원인을 분리합니다.\n\n**[detector 고정]** — policy p1→p2만 바꿔 alert가 8→14건이 됩니다.\n\n**[정책 고정]** — detector v1→v2만 바꿔 alert가 8→9건이 됩니다."),
    text("### review queue에는 맥락과 불확실성을 줍니다\n\nreviewer는 score와 함께 전후 sensor·mode·정비 log·quality flag·version을 봅니다. 결과는 fault·정상 변동·sensor 오류·정보 부족으로 남깁니다."),
    visual("sensor-anomaly-ops-review-v4", "reviewer evidence panel", "필수 evidence field는 고정하고 episode를 바꿉니다.\n\n**[에피소드 A]** — A의 시간창·특징 편차·정비 이력이 같은 패널에 맞춰집니다.\n\n**[에피소드 B]** — B로 바꾸면 모든 패널이 새 시간창으로 함께 갱신됩니다."),
    text("### feedback은 성숙 규칙이 있는 사건 계보입니다\n\nreview·work order·후속 fault·adjudication을 별도 event로 저장합니다. pending을 보존하고 random audit·실제 fault log도 연결합니다."),
    visual("sensor-anomaly-ops-review-v5", "alert–review–maintenance–label 계보", "ID schema와 maturity rule은 고정하고 evidence 완성 상태를 바꿉니다.\n\n**[성숙 완료]** — 모든 근거가 연결되어 재학습 후보에 들어갑니다.\n\n**[미성숙]** — pending은 음성 label이 아니며 재학습에서 제외됩니다."),
    text("### label 전과 후의 monitor를 나눕니다\n\n즉시에는 schema error·score distribution·alert rate를, label 성숙 뒤에는 episode precision·recall·lead time을 봅니다."),
    visual("sensor-anomaly-ops-review-v6", "조기 신호와 지연 성능 monitor", "label horizon과 metric 정의는 고정하고 기간만 바꿉니다.\n\n**[최근 기간]** — 즉시 지표만 보이고 성능은 pending입니다.\n\n**[성숙 완료]** — 과거 label이 성숙해 성능 지표를 확정합니다."),
    collapse("더 살펴보기 — retraining·보안·고위험 action", "alert flood에 자동 재학습하면 실제 fault regime를 정상으로 흡수할 수 있습니다. data quality와 process change를 조사하고 새 reference를 승인한 뒤 shadow→time holdout→random audit→canary를 통과합니다. 설비 정지 같은 action에는 이중 확인·rate limit·manual override·immutable log·rollback이 필요합니다."),
    text("### AI4I와 release 경계\n\nAI4I는 10,000행 CC BY 4.0 **합성 데이터**이고 policy 수치는 illustrative입니다. 실제 승인은 현장 shadow·canary·사람 검토를 요구합니다."),
    text("### 코드로 확인하기\n\n오른쪽 실습은 다섯 threshold hit를 세 episode로 묶고, 별도 monitor fixture에서 즉시 alert rate와 성숙 feedback precision을 분리합니다."),
    text("### 마무리\n\n> **한 줄 정리** — 안전한 이상탐지 운영은 schema·episode·version·evidence·maturity·release gate를 연결하되 score와 자동 fault 판정을 분리합니다."),
  ]},
}


def binds(section_id: str) -> list[str]:
    prefix = f"nb-{section_id}"
    code_ids = {
        "defining-anomalies": ["ml-14-01-context-rule", "ml-14-01-context-zscore"],
        "isolation-forest": ["ml-14-02-isolation-score", "ml-14-02-path-length"],
        "lof-ocsvm-density": ["ml-14-03-lof-outlier", "ml-14-03-novelty-boundary"],
        "contamination-alert-threshold": ["ml-14-04-score-offset", "ml-14-04-alert-budget"],
        "evaluation-scarce-labels": ["ml-14-05-precision-at-k", "ml-14-05-temporal-evaluation"],
        "sensor-anomaly-ops-review": ["ml-14-06-alert-cooldown", "ml-14-06-monitor-feedback"],
    }[section_id]
    return [f"{prefix}-situation", f"{prefix}-approach", f"{prefix}-structure",
            f"{prefix}-prompt", code_ids[0], f"{prefix}-bridge", code_ids[1],
            f"{prefix}-reading", f"{prefix}-pitfalls"]


for filename, spec in DATA.items():
    doc = {"id": spec["id"], "title": spec["title"],
           "body": {"katex": True, "citations": spec["citations"], "flow": spec["flow"]},
           "binds_cells": binds(spec["id"])}
    path = SECTIONS / filename
    path.write_text(json.dumps(doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("wrote", path.name, "flow", len(spec["flow"]))
