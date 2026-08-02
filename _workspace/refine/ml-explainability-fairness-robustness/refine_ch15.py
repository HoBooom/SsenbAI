#!/usr/bin/env python3
"""Build the chapter-15 refinement staging files and notebook narrative.

The canonical concept.json is intentionally never written. Existing code-cell objects
are deep-copied byte-for-structure; this script authors only markdown companions and
the six section binds that point to them.
"""
from __future__ import annotations

import copy
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
REFINE = ROOT / "_workspace/refine/ml-explainability-fairness-robustness"
CONTENT = ROOT / "_workspace/content/ml/explainability-fairness-robustness"
SECTIONS = REFINE / "sections"
NOTEBOOK = CONTENT / "notebook.json"
VIZ_MANIFEST = CONTENT / "visualizations/src/v3_manifest.json"


SECTION_FILES = {
    "global-local-explanations": "01-global-local-explanations.json",
    "permutation-pdp-ale": "02-permutation-pdp-ale.json",
    "shap-correlated-features": "03-shap-correlated-features.json",
    "sensitive-attributes-slice": "04-sensitive-attributes-slice.json",
    "fairness-metrics-tradeoff": "05-fairness-metrics-tradeoff.json",
    "robustness-model-card": "06-robustness-model-card.json",
}


SECTION_TEXT = {
    "global-local-explanations": {
        "hook": "모델 전체 의존과 한 사례의 점수 기여를 구분해 검토할 때 씁니다. 설명은 모델이 무엇을 계산했는지 보여 주지만, 원인·정당성·안전 승인을 대신하지 않습니다.",
        "heads": [
            ("### 누구의 어떤 결정을 돕는 설명인지 먼저 정합니다", "개발자·검토자·운영자는 필요한 근거가 다릅니다. 전역 설명은 전체 의존을 요약하고, 국소 설명은 한 입력을 기준점과 비교한 기여를 보여 줍니다."),
            ("### 국소 기여는 기준점에 조건부인 산술입니다", "선형 모델에서는 표준화 값과 계수의 곱을 절편에 더해 로짓을 복원합니다. 같은 계수라도 사례 값과 baseline이 달라지면 기여의 크기·방향이 달라집니다."),
            ("### 설명과 사용 승인은 분리합니다", "Adult는 1994년 미국 인구조사(Census) 추출물의 역사적 레이블을 담습니다. 개인의 능력·가치나 인과를 설명하거나 권리 결정에 사용하지 않습니다. WDBC는 1993년 교육용 의료 데이터이며 **비진단(non-diagnostic)**입니다."),
        ],
        "collapse": ("심화 — 설명 안정성과 누수 진단", "seed·fold·background·상관 특징 처리에 따라 설명 순위와 부호가 바뀔 수 있습니다. 반복 run의 top-k overlap·부호 반전·범위를 보고하고, ID·미래 timestamp·사후 flag가 중요하면 누수와 lineage를 조사합니다. 설명은 release의 진단 근거이지 자동 승인 근거가 아닙니다."),
        "summary": "전역 설명은 모델 전체 의존을, 국소 설명은 특정 입력의 baseline 대비 점수 기여를 보여 주며 둘 다 인과·정당성·안전성 증명이 아닙니다.",
    },
    "permutation-pdp-ale": {
        "hook": "중요도 막대와 반응 곡선이 비슷해 보여도 도구가 데이터에 가하는 조작은 다릅니다. held-out 의존·강제 grid 평균·관측 구간 효과를 같은 말로 섞지 않을 때 씁니다.",
        "heads": [
            ("### 세 도구의 조작과 측정량부터 분리합니다", "Permutation은 열을 섞은 뒤 held-out metric 감소를 반복 측정합니다. 한 번의 음수는 해로운 특징의 증거가 아니므로 평균·표준편차와 기준 성능을 함께 남깁니다."),
            ("### 상관과 support가 해석 범위를 정합니다", "상관 특징은 서로를 대신해 단독 중요도를 작게 만들 수 있습니다. PDP는 한 특징을 모든 행에 강제하므로 support 밖 조합을 만들고, ICE 평균은 반대 방향의 부분집단을 숨길 수 있습니다."),
            ("### ALE도 조건부 도구이며 인과 효과가 아닙니다", "ALE는 관측 bin의 행만 두 경계로 바꾸어 지역 차이를 누적·중심화합니다. 이 장의 코드는 교육용 결정론적 시뮬레이션이며 WDBC의 상관 특징 결과도 비진단 교육 범위를 넘지 않습니다."),
        ],
        "collapse": ("심화 — 안정성 보고 항목", "Permutation 반복 분포, fold·seed별 순위, PDP bootstrap band, ALE bin support를 함께 기록합니다. 상관 cluster에는 묶음 permutation과 feature 제거 재학습을 보조로 쓰되, 어떤 조작도 실제 개입 효과로 부르지 않습니다."),
        "summary": "Permutation은 held-out metric 의존, PDP는 강제 grid 평균 반응, ALE는 관측 bin 지역 효과 누적이며 상관·support·반복 불확실성이 해석 경계를 정합니다.",
    },
    "shap-correlated-features": {
        "hook": "가법적 기여의 합과 baseline 직관을 배우되, background·masker·상관 구조가 기여 배분을 바꾼다는 조건 아래 SHAP 결과를 검토할 때 씁니다.",
        "heads": [
            ("### 합은 맞아도 척도와 masker를 먼저 확인합니다", "가법 설명은 baseline과 특징 기여의 합으로 출력을 복원합니다. 확률·로짓을 섞지 않고, 빠진 특징을 어떤 background로 채웠는지 기록합니다."),
            ("### background와 상관 특징이 이야기의 기준을 바꿉니다", "같은 예측도 전체·동료집단 background에 따라 gap과 몫이 달라집니다. 상관 특징 A·B의 합은 비슷해도 각 몫은 masking 가정에 따라 달라져 원인 비율로 읽을 수 없습니다."),
            ("### 실행한 도구와 설명한 원리를 구분합니다", "현재 환경에는 **SHAP이 설치되어 있지 않습니다.** 아래 실습은 NumPy·sklearn으로 만든 **명시적 결정론적 시뮬레이션**이며 SHAP 실행 결과가 아닙니다. Adult 권리 결정과 WDBC 진단·치료에 이 설명을 사용하지 않습니다."),
        ],
        "collapse": ("심화 — 실제 SHAP 도입 시 남길 계약", "package version, explainer, output scale, masker, background row ID·hash, approximation, seed, runtime을 기록합니다. local sum·표본별 global rank·상관 cluster 안정성을 검증하고, 민감 속성 기여가 작다는 이유로 공정성을 승인하지 않습니다."),
        "summary": "SHAP의 가법 합은 baseline·masker·특징 의존에 조건부이며, 상관 특징의 credit과 global 순위는 유일한 원인 설명이 아닙니다.",
    },
    "sensitive-attributes-slice": {
        "hook": "전체 평균이 숨기는 집단별 TP·FP·FN·TN과 support를 찾아 데이터·모델·정책 위험을 검토할 때 씁니다. 집단 차이를 사람의 가치나 원인으로 해석하지 않습니다.",
        "heads": [
            ("### 직접 열 제거와 감사 가능성은 별도 결정입니다", "Adult의 성별·인종·연령을 입력에서 빼도 직업·교육·지역이 proxy가 될 수 있습니다. 감사용 민감 정보는 접근·목적·보존을 통제해 별도로 유지합니다."),
            ("### 비율에는 분모·구간·privacy가 붙습니다", "TPR은 실제 양성, FPR은 실제 음성이 분모입니다. 분모가 0이면 측정 불가로 두고, 작은 교차집단은 구간·minimum support·공개 위험을 먼저 봅니다."),
            ("### 레이블과 임곗값도 감사 대상입니다", "Adult의 소득 레이블은 1994년 사회·측정 과정을 반영하며 자격의 진실이 아닙니다. WDBC에는 임상 집단 metadata가 부족하고 **비진단**이므로 feature slice를 환자 안전 근거로 부르지 않습니다. Fairlearn은 설치되어 있지 않습니다."),
        ],
        "collapse": ("심화 — gap에서 사례 검토로 내려가기", "대표 FP·FN의 데이터 품질, 결측, margin, 레이블 provenance를 검토합니다. 사후 발견한 slice는 새 holdout에서 재검증하고, 작은 집단을 공개해 개인을 식별하거나 stereotype을 만들지 않습니다."),
        "summary": "Slice 감사는 집단별 오류 count·rate·support·interval을 함께 보고하며 민감 속성·proxy·역사적 레이블·privacy 한계를 숨기지 않습니다.",
    },
    "fairness-metrics-tradeoff": {
        "hook": "선택률·TPR·FPR·calibration 중 무엇을 맞출지는 피해와 행동에 따라 달라집니다. 지표 선택을 기술 기본값이 아니라 사람 심의가 필요한 가치 판단으로 다룰 때 씁니다.",
        "heads": [
            ("### 한 지표의 parity가 다른 오류를 지우지 않습니다", "Demographic parity는 선택률, equal opportunity는 실제 양성의 포착률을 봅니다. 선택률 gap 0도 TPR·FPR 차이를 숨길 수 있으며 레이블 타당성을 보장하지 않습니다."),
            ("### 동시에 만족하기 어려운 요구를 공개합니다", "Equalized odds는 TPR·FPR을 함께 보고 calibration은 같은 score의 결과 빈도를 묻습니다. base rate가 다르면 여러 요구와 효용을 완벽히 맞추기 어려워 어떤 피해를 우선할지 결정해야 합니다."),
            ("### 임곗값 변경도 새 정책입니다", "집단별 임곗값은 한 gap을 줄이면서 선택률·다른 오류·운영 복잡성을 바꿉니다. 이 장은 **Fairlearn 미설치** 환경의 명시적 결정론적 시뮬레이션만 실행합니다. Adult 권리 결정과 WDBC 임상 사용을 정당화하지 않습니다."),
        ],
        "collapse": ("심화 — 심의와 검증 절차", "공통·대안 정책을 같은 validation 예측에서 count·support·비용과 함께 비교하고 test 전에 결정합니다. 법률·윤리·privacy·영향받는 사람의 appeal·remedy 검토가 calculator보다 앞서며, 지표 하나를 법적 증명으로 부르지 않습니다."),
        "summary": "Fairness 지표는 서로 다른 피해·분모·가정을 수치화하며 충돌할 수 있으므로 support·레이블 타당성·효용·사람 심의와 함께 선택합니다.",
    },
    "robustness-model-card": {
        "hook": "잡음·결측·단위·집단·시간 이동에서 성능을 stress test하고, 알려진 한계·금지 용도·모니터·롤백을 근거와 연결할 때 씁니다.",
        "heads": [
            ("### 현실 변화와 guardrail 시험을 구분합니다", "평균 0 잡음, 방향성 shift, 행 정렬 손상은 다른 실패입니다. feasible stress와 support 밖 stress를 tag로 나누고 같은 행의 전후 metric·slice·불확실성을 비교합니다."),
            ("### 평균보다 최악 slice와 증거 공백을 봅니다", "전체 하락이 작아도 작은 집단은 크게 악화할 수 있습니다. 측정하지 않은 단위·시간 변화는 안전하다고 채우지 않고 unknown으로 남깁니다."),
            ("### Model card는 위험 계약이자 release gate입니다", "Adult는 권리 결정에 사용하지 않고 WDBC는 **비진단** 교육용입니다. CC BY 4.0 라이선스가 고위험 사용 승인을 뜻하지 않습니다. 카드의 use boundary·stress·공정성·monitor·owner는 보고서 hash와 사람 서명에 연결합니다."),
        ],
        "collapse": ("심화 — 전체 AI 시스템 stress", "prompt, provider model, tool schema, retrieval corpus·embedding·index, routing policy 변경도 고정 eval로 stress test합니다. 금지 행동·fallback·비용·latency·집단 오류가 악화되면 자동 재학습이나 생성 도구가 release를 대신하지 못하며, exception에는 owner·expiry가 필요합니다."),
        "summary": "Robustness는 versioned stress의 전체·slice 성능을 측정하는 일이며 model card는 결과·unknown·금지 용도·monitor·rollback을 evidence와 연결합니다.",
    },
}


VIZ_GROUPS = {
    sid: [f"{sid}-v{i}" for i in range(1, 7)] for sid in SECTION_FILES
}


FORMULAS = {
    "global-local-explanations": {
        "type": "formula",
        "katex": "z = b + \\sum_j w_j \\tilde{x}_j",
        "note": "절편에 표준화 입력과 계수의 곱을 더해 로짓을 복원",
        "plain": "각 특징의 밀고 당긴 값을 모두 더하면 이 모델의 로짓이 됩니다",
        "vars": [
            {"sym": "b", "meaning": "절편(intercept)"},
            {"sym": "w_j", "meaning": "특징 j의 계수"},
            {"sym": "\\tilde{x}_j", "meaning": "표준화한 특징 값"},
        ],
    },
    "shap-correlated-features": {
        "type": "formula",
        "katex": "f(x)=E[f(X)]+\\sum_j \\phi_j",
        "note": "baseline과 국소 기여의 합이 같은 출력 척도의 예측을 복원",
        "plain": "기여 합은 맞아도 각 몫은 background와 masking 가정에 조건부입니다",
        "vars": [
            {"sym": "E[f(X)]", "meaning": "background의 기대 출력"},
            {"sym": "\\phi_j", "meaning": "특징 j에 배분된 국소 기여"},
        ],
    },
    "fairness-metrics-tradeoff": {
        "type": "formula",
        "katex": "P(\\hat{Y}=1 \\mid A=a)",
        "note": "집단 a에서 양성 행동을 받은 비율",
        "plain": "선택률이 같아도 실제 양성·음성에서의 오류율은 다를 수 있습니다",
        "vars": [
            {"sym": "\\hat{Y}", "meaning": "모델·정책이 만든 행동"},
            {"sym": "A", "meaning": "감사 대상 집단 속성"},
        ],
    },
}


NOTEBOOK_GROUPS = {
    "global-local-explanations": {
        "number": "15.1", "title": "전역 계수와 국소 기여를 분리합니다",
        "data": "첫 셀은 seed 3의 240행·4특징 합성 분류, 둘째 셀은 계수 3개·사례 2개인 명시적 선형 fixture입니다.",
        "request": "한 모델의 전역 계수와 사례별 기여를 같은 로짓 공간에서 검산하고, 인과 설명으로 넘어가지 않는 출력이 필요합니다.",
        "approach": "계수만 나열하면 사례별 방향을 놓치고, 사례 기여만 보면 모델 전체 의존을 놓칩니다. fitted pipeline의 로짓 복원과 별도 baseline fixture를 차례로 확인합니다.",
        "structure": "`synthetic rows → fitted scaler·logistic → coefficient×scaled row → logit`과 `fixed coefficient·background → case deltas`를 분리합니다.",
        "prompt": "전역 계수랑 한 사례의 local contribution을 같은 출력에서 보여줘. 합이 모델 logit과 맞는지 확인하고, 두 번째 예시에서는 같은 계수가 사례마다 반대 방향 기여를 만드는 것도 찍어줘. 인과 효과라고 쓰지는 말아줘.",
        "task": "global-local-audit",
        "contract": "고정 seed·pipeline·background를 사용하고 로짓 척도에서 합을 검산합니다.",
        "requirements": "전역 절댓값 계수, 국소 기여, 절편, 합 로짓, 사례별 total을 출력합니다.",
        "forbid": "기여를 원인·개인 가치·권리 결정의 정당화로 부르지 않습니다.",
        "code_ids": ["ml-15-01-global-local-linear", "ml-15-01-local-cases"],
        "lead1": "fitted scaler와 logistic에서 한 행의 국소 기여를 복원합니다.",
        "bridge": "같은 모델 API에서 벗어나 계수·background·사례를 완전히 고정한 두 행 fixture로 바꿉니다. 계수는 그대로 두고 사례 값만 바뀔 때 방향이 뒤집히는지 확인합니다.",
        "lead2": "같은 전역 계수가 두 사례에서 다른 국소 기여를 만드는지 확인합니다.",
        "reading_code": "contribution = scaled_row * model.coef_[0]\nlogit = model.intercept_[0] + contribution.sum()",
        "reading_output": "sum logit: 1.852\nmodel logit: 1.852\ncase=0 ... total=1.60\ncase=1 ... total=-1.80",
        "judgment": "로짓 합은 정확히 일치하고 같은 계수의 사례별 total은 반대입니다. 이는 모델 산술의 일관성을 증명할 뿐 인과나 결정 정당성을 증명하지 않습니다.",
        "pitfalls": [("척도 혼합", "pipeline.predict_proba(...)와 logit 기여를 바로 더함", "합이 맞지 않는데도 설명처럼 보입니다"), ("baseline 누락", "cases * coefficient", "무엇과 비교한 기여인지 사라집니다")],
    },
    "permutation-pdp-ale": {
        "number": "15.2", "title": "Permutation·PDP·ALE 조작을 구분합니다",
        "data": "첫 셀은 360행·5특징 분류 held-out, 둘째 셀은 상관된 300행·2특징 회귀 fixture입니다.",
        "request": "반복 permutation의 평균·변동과, 강제 grid PDP·bin-local ALE의 차이를 같은 절에서 검산합니다.",
        "approach": "한 번의 shuffle과 한 곡선만 보면 변동·support를 숨깁니다. held-out 반복 분포를 먼저 고정하고 상관 회귀 fixture로 조작 방식을 비교합니다.",
        "structure": "`held-out split → repeated permutation → mean/std` 뒤 `correlated rows → PDP grid → ALE quantile bins → centering`으로 이어집니다.",
        "prompt": "held-out permutation importance를 반복해서 평균이랑 표준편차까지 보여줘. 이어서 상관된 두 특징에서 PDP는 모든 행을 grid로 바꾸고 ALE는 bin 행만 경계로 바꾸는 차이가 코드에 드러나게 해줘. 둘 다 인과 효과라고 말하지 마.",
        "task": "inspection-operators",
        "contract": "분류와 회귀 fixture의 seed·split·thread·grid·bin edge를 고정합니다.",
        "requirements": "기준 점수, importance mean/std, PDP 값, ALE edge·effect·centered 값을 출력합니다.",
        "forbid": "작은 음수를 해로운 특징으로 단정하거나 PDP·ALE를 같은 estimand로 부르지 않습니다.",
        "code_ids": ["ml-15-02-permutation", "ml-15-02-pdp-ale"],
        "lead1": "held-out 열을 8회 섞어 성능 감소의 평균과 변동을 계산합니다.",
        "bridge": "분류 held-out에서 상관된 회귀 fixture로 데이터를 바꿉니다. 이제 중요도 순위가 아니라 PDP의 강제 조합과 ALE의 관측 구간 조작을 비교합니다.",
        "lead2": "같은 상관 fixture에서 PDP와 교육용 ALE를 계산합니다.",
        "reading_code": "changed[:, 0] = grid_value\neffects.append((model.predict(high) - model.predict(low)).mean())",
        "reading_output": "baseline: 0.770\nimportance mean: [0.086, 0.136, 0.168, -0.004, 0.002]\npdp: [-0.878, 0.23, 2.909]\nale centered: [-2.444, -0.616, 3.06]",
        "judgment": "Permutation은 held-out 의존과 반복 변동을, PDP·ALE는 서로 다른 데이터 조작의 반응을 보여 줍니다. 값의 단위가 같아도 같은 질문의 답은 아닙니다.",
        "pitfalls": [("한 번만 섞기", "n_repeats=1", "우연한 순위와 음수를 확정합니다"), ("PDP를 관측 변화로 오해", "changed[:, 0] = grid_value", "support 밖 합성 행을 실제 사례처럼 읽습니다")],
    },
    "shap-correlated-features": {
        "number": "15.3", "title": "SHAP 원리와 미설치 경계를 분리합니다",
        "data": "첫 셀은 계수 3개·background 2개인 NumPy fixture, 둘째 셀은 상관된 500행·3특징 분류 fixture입니다.",
        "request": "SHAP 패키지 실행이 아니라 baseline·상관 masking 원리를 명시적으로 시뮬레이션합니다.",
        "approach": "SHAP이 없는 환경에서 결과를 가장하지 않습니다. 선형 기여 합과 단독·묶음 permutation을 각각 계산해 background와 상관 대체를 관찰합니다.",
        "structure": "`coefficient·x·backgrounds → additive deltas`와 `correlated pair → logistic → individual/joint permutation`을 분리합니다.",
        "prompt": "지금 환경에 SHAP이 없으니까 실행한 척하지 말아줘. 대신 background 두 개에서 선형 기여가 어떻게 바뀌는지 계산하고, 상관된 A·B는 따로 섞을 때랑 같이 섞을 때 성능 감소가 어떻게 다른지도 보여줘.",
        "task": "attribution-boundary",
        "contract": "SHAP 미설치와 explicit simulation을 출력 해석에 명시하고 seed·background를 고정합니다.",
        "requirements": "background별 기여·delta, prediction, 단독 importance, 묶음 drop을 출력합니다.",
        "forbid": "시뮬레이션을 SHAP value·인과 원인·공정성 승인으로 부르지 않습니다.",
        "code_ids": ["ml-15-03-background-contribution", "ml-15-03-correlated-masking"],
        "lead1": "두 background에서 선형 기여와 합을 계산합니다.",
        "bridge": "계수 3개 산술 fixture에서 상관된 500행 분류 fixture로 바꿉니다. 이제 background가 아니라 단독 masking이 상관 대체를 얼마나 숨기는지 확인합니다.",
        "lead2": "상관 특징을 단독·묶음으로 섞어 성능 감소를 비교합니다.",
        "reading_code": "contribution = coefficient * (x - background)\nchanged[:, [0, 1]] = changed[permutation][:, [0, 1]]",
        "reading_output": "background=0 ... delta=2.90\nbackground=1 ... delta=2.00\nindividual: [0.136, 0.14, -0.008]\njoint correlated drop: 0.348",
        "judgment": "예측이 같아도 background delta는 달라지고, 상관 pair의 묶음 감소는 단독 감소보다 큽니다. 모두 원리 시뮬레이션이며 SHAP 실행 증거가 아닙니다.",
        "pitfalls": [("실행 가장", "shap.Explainer(...)  # 미설치인데 결과라고 기록", "재현할 package·object가 없습니다"), ("상관 열 단독 해석", "permutation_importance(...)", "대체 신호 때문에 각 중요도를 과소평가합니다")],
    },
    "sensitive-attributes-slice": {
        "number": "15.4", "title": "집단 오류와 support를 함께 봅니다",
        "data": "첫 셀은 A 8행·B 6행의 명시적 label/prediction, 둘째 셀은 8/10·800/1000 성공 count입니다.",
        "request": "집단별 confusion count·TPR·FPR과 같은 80%의 Wilson interval 폭을 계산합니다.",
        "approach": "비율만 비교하면 작은 분모를 숨깁니다. count를 먼저 고정하고 같은 point rate에서 support가 구간 폭을 어떻게 바꾸는지 확인합니다.",
        "structure": "`group mask → confusion count → TPR/FPR` 뒤 `success/total → Wilson center·half → interval width`로 이어집니다.",
        "prompt": "A·B 집단별 TP, FP, FN, TN이랑 TPR·FPR을 count부터 보여줘. 이어서 8/10과 800/1000이 둘 다 80%여도 Wilson 구간 폭이 얼마나 다른지 계산해줘. 작은 표본 gap을 확정 결론처럼 쓰지는 마.",
        "task": "slice-support-audit",
        "contract": "집단 배열·label order·Wilson z를 고정하고 count와 rate를 함께 출력합니다.",
        "requirements": "집단별 n·네 count·TPR·FPR과 두 interval·width를 출력합니다.",
        "forbid": "분모 0을 0으로 채우거나 작은 집단 차이를 고정 특성으로 일반화하지 않습니다.",
        "code_ids": ["ml-15-04-group-errors", "ml-15-04-support-interval"],
        "lead1": "집단별 confusion count와 TPR·FPR을 계산합니다.",
        "bridge": "집단 예측 14행에서 성공 count 두 쌍으로 데이터를 바꿉니다. 같은 비율이라도 support에 따라 근거 정밀도가 달라지는지 확인합니다.",
        "lead2": "같은 80%의 Wilson interval을 support별로 비교합니다.",
        "reading_code": "mask = sensitive_group == group\nproportion = success / total",
        "reading_output": "group=A n=8 ... tpr=0.667 fpr=0.200\ngroup=B n=6 ... tpr=0.500 fpr=0.250\nsmall ... width=0.453\nlarge ... width=0.050",
        "judgment": "A·B rate 차이는 보이지만 실제 양성 support가 3·2로 작습니다. 같은 0.8도 n=10과 1000의 구간 폭이 크게 달라 point estimate만으로 결론낼 수 없습니다.",
        "pitfalls": [("분모 누락", "print(tpr)", "작은 집단의 한 건 차이를 숨깁니다"), ("측정 불가를 0으로 대체", "tpr = 0 if positives == 0 else ...", "데이터 부재를 성능 0으로 바꿉니다")],
    },
    "fairness-metrics-tradeoff": {
        "number": "15.5", "title": "공정성 지표와 임곗값 상충을 계산합니다",
        "data": "첫 셀은 A·B 각 8행, 둘째 셀은 A·B 각 6행의 명시적 score·label fixture입니다.",
        "request": "DP·TPR·FPR gap과 공통·집단별 임곗값의 여러 지표 변화를 계산합니다.",
        "approach": "한 metric gap만 최소화하면 다른 오류를 숨깁니다. 같은 fixture에서 선택률·TPR·FPR을 나란히 계산하고 정책 두 개를 비교합니다.",
        "structure": "`group confusion → three rates → A-B gaps` 뒤 `fixed probabilities → common/group thresholds → policy rows`로 이어집니다.",
        "prompt": "선택률이 같은데 TPR·FPR은 다른 반례를 count로 보여줘. 이어서 공통 threshold랑 A·B별 threshold를 적용했을 때 선택률, TPR, FPR이 같이 어떻게 움직이는지도 찍어줘. Fairlearn 결과인 척하거나 한 정책을 자동 승인하지 마.",
        "task": "fairness-policy-review",
        "contract": "Fairlearn 미설치와 explicit simulation을 명시하고 label order·tie rule·score를 고정합니다.",
        "requirements": "집단별 세 rate, A-B gap, 정책별 임곗값과 세 rate를 출력합니다.",
        "forbid": "DP gap 0을 공정성 증명으로 쓰거나 집단별 임곗값을 사람 심의 없이 승인하지 않습니다.",
        "code_ids": ["ml-15-05-fairness-gaps", "ml-15-05-threshold-tradeoff"],
        "lead1": "선택률·TPR·FPR과 집단 간 차이를 계산합니다.",
        "bridge": "binary prediction 16행에서 연속 확률 12행으로 데이터를 바꿉니다. 공통·집단별 임곗값이 여러 metric을 동시에 움직이는지 확인합니다.",
        "lead2": "두 임곗값 정책의 선택률·TPR·FPR을 비교합니다.",
        "reading_code": "\"selection\": y_pred[mask].mean(),\nprobability >= threshold_a,",
        "reading_output": "dp difference: 0.000\ntpr difference: 0.250\nfpr difference: -0.250\ntA=0.6 tB=0.4 A:sel=0.50,tpr=0.67,fpr=0.33 B:sel=0.67,tpr=1.00,fpr=0.33",
        "judgment": "선택률 parity는 다른 오류 parity를 보장하지 않습니다. 집단별 정책은 B TPR을 올리면서 A TPR과 선택률 방향을 바꾸므로 무료 개선이 아닙니다.",
        "pitfalls": [("한 지표만 승인", "if abs(dp_gap) < 0.01: release = True", "TPR·FPR과 label 피해를 숨깁니다"), ("정책을 모델 성능으로 포장", "np.where(group == \"A\", ...)", "집단별 행동 규칙의 법적·운영 책임을 지웁니다")],
    },
    "robustness-model-card": {
        "number": "15.6", "title": "Stress 결과를 model card gate로 연결합니다",
        "data": "첫 셀은 500행·8특징 합성 분류 held-out, 둘째 셀은 risk literal과 네 독립 gate입니다.",
        "request": "잡음·열 정렬 손상의 AUC 하락을 재현하고 support·use boundary·review gate와 hash로 묶습니다.",
        "approach": "평균 AUC 하나나 model card 문장만으로 release하지 않습니다. paired stress를 측정하고 독립 gate 중 하나라도 실패하면 차단합니다.",
        "structure": "`fixed pipeline → baseline/noise/corruption AUC → worst drop` 뒤 `risk literal → checks → canonical JSON → release/hash`로 이어집니다.",
        "prompt": "같은 held-out에서 baseline, Gaussian noise, feature row-roll AUC를 비교하고 worst drop을 찍어줘. 이어서 stress, 작은 slice support, 금지 용도, fairness review를 독립 gate로 묶어서 하나라도 실패하면 release false가 되게 하고 evidence hash도 남겨줘.",
        "task": "robustness-release-gate",
        "contract": "seed·split·thread·stress transform·risk literal·canonical JSON 직렬화를 고정합니다.",
        "requirements": "세 AUC·worst drop, gate별 결과·failed 목록·release·SHA-256을 출력합니다.",
        "forbid": "support 실패를 평균 성능으로 상쇄하거나 Adult 권리 결정·WDBC 임상 사용을 허용하지 않습니다.",
        "code_ids": ["ml-15-06-robustness-stress", "ml-15-06-model-card-gate"],
        "lead1": "동일 held-out에 두 stress를 적용해 AUC와 최악 하락을 계산합니다.",
        "bridge": "500행 예측 fixture에서 측정값을 요약한 risk literal로 바꿉니다. 이제 숫자를 model card의 독립 gate와 변경 감지 hash로 묶습니다.",
        "lead2": "근거 packet의 독립 gate와 release 결정을 계산합니다.",
        "reading_code": "X_noise = X_test + rng.normal(0, 2.0, size=X_test.shape)\nprint(\"release:\", all(checks.values()))",
        "reading_output": "baseline auc: 0.783\nnoise auc: 0.724\ncorrupted auc: 0.648\nrelease: False\nfailed: ['slice_support']",
        "judgment": "열 정렬 손상이 가장 큰 0.135 하락을 만들고, 별도 카드에서는 작은 slice n=18이 gate를 실패시킵니다. 생성 도구나 평균 성능은 이 실패를 상쇄하지 못합니다.",
        "pitfalls": [("비현실 stress를 발생 빈도로 해석", "np.roll(X_corrupted[:, 6], 17)", "guardrail 시험을 운영 예측으로 오해합니다"), ("독립 gate 상쇄", "release = mean(checks.values()) > 0.75", "치명적 실패 하나를 다른 PASS가 지웁니다")],
    },
}


PROTECTED_MAIN = {
    "global-local-explanations": ["Adult는 1994년", "권리 결정에 사용하지 않습니다", "비진단(non-diagnostic)"],
    "shap-correlated-features": ["SHAP이 설치되어 있지 않습니다", "명시적 결정론적 시뮬레이션", "SHAP 실행 결과가 아닙니다"],
    "sensitive-attributes-slice": ["Fairlearn은 설치되어 있지 않습니다", "비진단"],
    "fairness-metrics-tradeoff": ["Fairlearn 미설치", "명시적 결정론적 시뮬레이션"],
    "robustness-model-card": ["CC BY 4.0", "사람 서명"],
}


def text(body_md: str) -> dict:
    return {"type": "text", "body_md": body_md}


def collapsed(title: str, body_md: str) -> dict:
    return {
        "type": "collapse", "title": title, "default_open": False,
        "blocks": [text(body_md)],
    }


def build_visual(old: dict, meta: dict) -> dict:
    old_parts = old["body_md"].split("\n\n")
    intro = old_parts[0].split(".")[0].strip() + "."
    decision = old_parts[-1].split(".")[0].strip() + "."
    state_paragraphs = [
        f"**[{state['ko']}]** {state['focus']}." for state in meta["states"]
    ]
    body_md = "\n\n".join([intro, *state_paragraphs, f"**판단** — {decision}"])
    return {**old, "body_md": body_md}


def build_section(section: dict, manifest: dict) -> dict:
    sid = section["id"]
    cfg = SECTION_TEXT[sid]
    old_visuals = {b["viz"]: b for b in section["body"]["flow"] if b["type"] == "visual"}
    viz = [build_visual(old_visuals[vid], manifest[vid]) for vid in VIZ_GROUPS[sid]]
    flow = [
        text(f'<span data-color="primary">**어디에 쓰이나요?**</span> — {cfg["hook"]}'),
        text(f"{cfg['heads'][0][0]}\n\n{cfg['heads'][0][1]}"), viz[0], viz[1],
        text(f"{cfg['heads'][1][0]}\n\n{cfg['heads'][1][1]}"),
    ]
    if sid in FORMULAS:
        flow.append(FORMULAS[sid])
    flow.extend([
        viz[2], viz[3],
        text(f"{cfg['heads'][2][0]}\n\n{cfg['heads'][2][1]}"), viz[4], viz[5],
        collapsed(*cfg["collapse"]),
        text(f'<span data-color="primary">**한 줄 정리**</span> — {cfg["summary"]}'),
    ])
    main = "\n".join(
        b.get("body_md", "") + b.get("note", "") + b.get("plain", "")
        for b in flow if b["type"] != "collapse"
    )
    for anchor in PROTECTED_MAIN.get(sid, []):
        assert anchor in main, f"{sid}: protected main-path anchor lost: {anchor}"
    out = copy.deepcopy(section)
    body_metadata = {key: copy.deepcopy(value) for key, value in section["body"].items()
                     if key != "flow"}
    out["body"] = {**body_metadata, "flow": flow}
    return out


def md_cell(cid: str, source: str) -> dict:
    return {"id": cid, "type": "markdown", "source": source}


def notebook_markdown(sid: str, cfg: dict) -> tuple[list[dict], list[str]]:
    ids = {
        "intro": f"nb-{sid}-intro", "situation": f"{sid}-situation",
        "approach": f"{sid}-approach", "structure": f"{sid}-structure",
        "prompt": f"{sid}-prompt", "bridge": f"{sid}-bridge",
        "reading": f"{sid}-reading", "pitfalls": f"{sid}-pitfalls",
    }
    intro = md_cell(ids["intro"], f"## 코드로 확인할 판단\n\n{cfg['request']}")
    situation = md_cell(ids["situation"],
        f"## {cfg['number']} 실습 — {cfg['title']}\n\n### 상황 — 감사 근거를 같은 fixture에서 복구합니다\n\n"
        f"| 항목 | 내용 |\n|---|---|\n| **데이터 상황** | {cfg['data']} |\n| **실행 경계** | 외부 다운로드 없이 고정 seed·STATIC 출력만 사용합니다. |\n\n"
        f"**요청** — {cfg['request']}")
    approach = md_cell(ids["approach"], f"### 후보와 판단\n\n{cfg['approach']}")
    structure = md_cell(ids["structure"], f"### 구조\n\n{cfg['structure']}")
    prompt = md_cell(ids["prompt"],
        f"### 프롬프트\n\n<span data-color=\"primary\">**prompt &gt;**</span> {cfg['prompt']}\n\n"
        f"### 하네스 — {cfg['task']}\n\n```markdown\n# {cfg['task']}.md\n## 상황\n{cfg['data']}\n"
        f"## 계약\n{cfg['contract']}\n## 요구\n{cfg['requirements']}\n## 금지\n{cfg['forbid']}\n```\n\n"
        f"**아래 셀** — {cfg['lead1']}")
    bridge = md_cell(ids["bridge"],
        f"### 두 번째 확인으로 이어가기\n\n{cfg['bridge']}\n\n**아래 셀** — {cfg['lead2']}")
    reading = md_cell(ids["reading"],
        f"### 읽는 법 — 숫자의 범위와 금지 해석을 함께 봅니다\n\n**코드에서 먼저 볼 곳**\n\n"
        f"```python\n{cfg['reading_code']}\n```\n\n- **위험** — fixture·척도·분모·출처 경계를 잃으면 숫자는 맞아도 다른 주장이 됩니다.\n\n"
        f"**출력에서 확인할 값**\n\n```text\n{cfg['reading_output']}\n```\n\n- **판정** — {cfg['judgment']}")
    rows = "\n".join(f"| {a} | `{b}` | {c} |" for a, b, c in cfg["pitfalls"])
    pitfalls = md_cell(ids["pitfalls"],
        "### 자주 생기는 실수\n\n| 실수 | 코드에서의 모습 | 증상 |\n|---|---|---|\n" + rows)
    cells = [intro, situation, approach, structure, prompt, bridge, reading, pitfalls]
    binds = [ids["intro"], ids["situation"], ids["approach"], ids["structure"], ids["prompt"],
             cfg["code_ids"][0], ids["bridge"], cfg["code_ids"][1], ids["reading"], ids["pitfalls"]]
    return cells, binds


def main() -> None:
    manifest = json.loads(VIZ_MANIFEST.read_text(encoding="utf-8"))
    notebook = json.loads(NOTEBOOK.read_text(encoding="utf-8"))
    original_code = [copy.deepcopy(c) for c in notebook["cells"] if c["type"] == "code"]
    code_by_id = {c["id"]: c for c in original_code}
    assert len(original_code) == 12

    all_cells: list[dict] = []
    all_binds: list[str] = []
    for sid, filename in SECTION_FILES.items():
        path = SECTIONS / filename
        section = json.loads(path.read_text(encoding="utf-8"))
        baseline_path = path.with_name(path.stem + ".baseline.json")
        baseline = json.loads(baseline_path.read_text(encoding="utf-8"))
        for key in ("katex", "citations"):
            section["body"][key] = copy.deepcopy(baseline["body"][key])
        refined = build_section(section, manifest)
        md_cells, binds = notebook_markdown(sid, NOTEBOOK_GROUPS[sid])
        md_by_id = {c["id"]: c for c in md_cells}
        for cid in binds:
            all_cells.append(code_by_id[cid] if cid in code_by_id else md_by_id[cid])
        refined["binds_cells"] = binds
        path.write_text(json.dumps(refined, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        all_binds.extend(binds)

    assert len(all_cells) == 60 and len({c["id"] for c in all_cells}) == 60
    assert all_binds == [c["id"] for c in all_cells]
    assert [c for c in all_cells if c["type"] == "code"] == original_code
    NOTEBOOK.write_text(
        json.dumps({"schema_version": notebook["schema_version"], "cells": all_cells},
                   ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print("wrote 6 staging sections and", len(all_cells), "notebook cells")


if __name__ == "__main__":
    main()
