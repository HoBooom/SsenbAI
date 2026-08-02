#!/usr/bin/env python3
"""Migrate the 36 chapter-15 interactive HTML assets to Korean DESIGN v3.1.

Each original v2 HTML remains the executable fixture source in src/v2-html/. The
migration keeps its unique DOM, data arrays, geometry, comparisons, state count and
interaction code; it changes only learner-facing language, accessibility metadata,
responsive guards and verifiable migration metadata.
"""
from __future__ import annotations

import hashlib
import html
import json
import os
import re
import shutil
import sys
from pathlib import Path

from math_specs import VIZMATH_JS, build_math_specs


SRC = Path(__file__).resolve().parent
VIZ = SRC.parent
INDEX = VIZ / "index.json"
MANIFEST = SRC / "v3_manifest.json"
BACKUP = SRC / "v2-html"
MATH_SPECS = build_math_specs()

# Measured in the lesson renderer at 360px, 396px, 840px and 1200px viewport
# widths (228px–820px iframe content widths) across every interactive state.
# Each value is the maximum body height plus at least 32px, rounded up to 10px.
SAFE_MAX_HEIGHT_PX = {
    "global-local-explanations-v1": 540,
    "global-local-explanations-v2": 800,
    "global-local-explanations-v3": 530,
    "global-local-explanations-v4": 530,
    "global-local-explanations-v5": 530,
    "global-local-explanations-v6": 590,
    "permutation-pdp-ale-v1": 500,
    "permutation-pdp-ale-v2": 500,
    "permutation-pdp-ale-v3": 490,
    "permutation-pdp-ale-v4": 530,
    "permutation-pdp-ale-v5": 560,
    "permutation-pdp-ale-v6": 520,
    "shap-correlated-features-v1": 560,
    "shap-correlated-features-v2": 580,
    "shap-correlated-features-v3": 620,
    "shap-correlated-features-v4": 590,
    "shap-correlated-features-v5": 490,
    "shap-correlated-features-v6": 540,
    "sensitive-attributes-slice-v1": 530,
    "sensitive-attributes-slice-v2": 690,
    "sensitive-attributes-slice-v3": 550,
    "sensitive-attributes-slice-v4": 620,
    "sensitive-attributes-slice-v5": 810,
    "sensitive-attributes-slice-v6": 500,
    "fairness-metrics-tradeoff-v1": 460,
    "fairness-metrics-tradeoff-v2": 550,
    "fairness-metrics-tradeoff-v3": 540,
    "fairness-metrics-tradeoff-v4": 620,
    "fairness-metrics-tradeoff-v5": 520,
    "fairness-metrics-tradeoff-v6": 580,
    "robustness-model-card-v1": 540,
    "robustness-model-card-v2": 540,
    "robustness-model-card-v3": 530,
    "robustness-model-card-v4": 530,
    "robustness-model-card-v5": 520,
    "robustness-model-card-v6": 460,
}

# Exact learner-copy replacements applied after executable translation. They target
# SVG/HTML text fragments only; the original English corpus is injected later into
# hidden provenance metadata and remains untouched in the v2 backup files.
LIVE_TEXT_OVERRIDES = {
    "+1 case →": "+1건 →",
    "+1 case &#8594;": "+1건 →",
    "0.30 (base)": "0.30(기준)",
    "0.74 (pred)": "0.74(예측)",
    "4 of 7": "7개 중 4개",
    "A ≈ B (corr ≈ 1): the model can lean on either twin":
        "A ≈ B(상관 ≈ 1): 모델은 어느 쌍둥이 특징에도 의존할 수 있습니다",
    "A &asymp; B (corr &asymp; 1): the model can lean on either twin":
        "A ≈ B(상관 ≈ 1): 모델은 어느 쌍둥이 특징에도 의존할 수 있습니다",
    "DP 격차 A vs B": "DP 격차 A 대 B",
    "EXPIRED": "만료",
    "F × min. × age<25 × country=X": "F × 소수집단 × 연령<25 × 국가=X",
    "F × race=minority": "F × 인종=소수집단",
    "MEASURE": "측정",
    "NOT MEASURABLE — denominator = 0": "측정 불가 — 분모 = 0",
    "PICK": "선택",
    "STOP: 설명이 사용 승인은 아님": "중지: 설명이 사용 승인은 아닙니다",
    "after stress": "스트레스 이후",
    "bar = column 평균 of |φ| over sampled 행": "막대 = 표본 행의 열별 |φ| 평균",
    "bar = column 평균 of |&phi;| over sampled 행": "막대 = 표본 행의 열별 |φ| 평균",
    "class A": "A 클래스",
    "class B": "B 클래스",
    "feasible: correlation kept": "실현 가능: 상관 유지",
    "forced to v =": "v 값으로 강제 =",
    "gender=F": "성별=F",
    "income > $50K rule": "소득 > $50K 규칙",
    "income &gt; $50K rule": "소득 &gt; $50K 규칙",
    "masked ← background": "마스킹 ← 배경 값",
    "masked &larr; background": "마스킹 ← 배경 값",
    "masked &#8592; background": "마스킹 ← 배경 값",
    "min support 500 (log scale)": "최소 표본 수 500(로그 척도)",
    "not measured": "미측정",
    "observed support": "관측 범위",
    "operating point": "운영점",
    "out of support: radius alone changed": "관측 범위 밖: radius만 변경",
    "bg mean": "배경 평균",
    "pop. 평균": "전체 평균",
    "quantile bins → local Δ per bin → accumulate & center":
        "분위수 구간 → 구간별 지역 Δ → 누적·중심화",
    "quantile bins &rarr; local &Delta; per bin &rarr; accumulate &amp; center":
        "분위수 구간 → 구간별 지역 Δ → 누적·중심화",
    "rate = successes / denominator": "비율 = 성공 수 / 분모",
    "selected →": "선택됨 →",
    "selected &rarr;": "선택됨 →",
    "selected &#8594;": "선택됨 →",
    "gap '+(gap": "격차 '+(gap",
    "solo": "개별",
    "sum stays 1.50 under every assumption": "모든 가정에서 합은 1.50으로 유지됩니다",
    "threshold 0.40": "임곗값 0.40",
    "threshold 0.60": "임곗값 0.60",
    "x1 forced to": "x1 강제값",
    "공통 vs 집단별": "공통 대 집단별",
    "highlighted metrics match its dominant harm": "강조 지표가 주요 피해에 대응합니다",
    "섞기 per 특징": "특징별 섞기",
    "순위: f3 vs f2": "순위: f3 대 f2",
    "시뮬레이션 IN THIS 과정 · RUNS HERE": "이 과정에서 시뮬레이션 · 여기서 실행됨",
    "시뮬레이션 IN THIS 과정 &middot; RUNS HERE": "이 과정에서 시뮬레이션 · 여기서 실행됨",
    "실현 가능 vs 관측 범위 밖": "실현 가능 대 관측 범위 밖",
    "예측 그래프 vs 인과 그래프": "예측 그래프 대 인과 그래프",
    "작은 이동 안 the 관측 범위?": "관측 범위 안의 작은 이동입니까?",
    "지역 효과 Δ (this 구간)": "이 구간의 지역 효과 Δ",
    "지역 효과 &Delta; (this 구간)": "이 구간의 지역 효과 Δ",
    "actual positives:": "실제 양성:",
    "bar = mean accuracy drop over": "막대 = 평균 정확도 감소 · 반복",
    "accuracy drop · solo shuffles vs grouped shuffle": "정확도 감소 · 개별 섞기 대 묶음 섞기",
    "평균 |φ| vs 부호 포함 평균": "평균 |φ| 대 부호 포함 평균",
    "합 of φ": "φ의 합",
    "합 of &phi;": "φ의 합",
    " signed mean ": " 부호 포함 평균 ",
    " vs -": " 대 -",
    "gap +": "격차 +",
    "gap -": "격차 -",
    "gap 0": "격차 0",
    "(base)": "(기준)",
    "(pred)": "(예측)",
    "rank ": "순위 ",
    " vs ": " 대 ",
    "+' of '+": "+' / '+",
    "threshold '+": "임곗값 '+",
    "'+st.n+' shuffle'+(st.n>1?'s':'')": "'+st.n+'회 섞기'",
}


LIVE_TEXT_LABELS = {
    "baseline": "기준",
    "kept": "유지",
    "prediction": "예측",
    "score": "점수",
    "sum": "합",
}


# Stable serialization is enough here, but a fixed hash seed also protects any later
# fixture code that introduces set/dict traversal while assembling strings.
if os.environ.get("PYTHONHASHSEED") != "0":
    env = dict(os.environ)
    env["PYTHONHASHSEED"] = "0"
    os.execvpe(sys.executable, [sys.executable, *sys.argv], env)


PHRASES = {
    "Explainability": "설명 가능성",
    "fairness metrics": "공정성 지표",
    "is not enough": "만으로는 충분하지 않습니다",
    "under the hood": "계산 구조",
    "An impossibility, not a bug": "오류가 아니라 동시에 만족할 수 없는 조건",
    "Mitigation is a policy change": "완화는 새로운 정책 결정입니다",
    "explanation is not causation": "설명은 인과가 아닙니다",
    "Boundary of use": "사용 경계",
    "what each tool changes": "각 도구가 바꾸는 대상",
    "repeat the shuffle": "섞기를 반복해야 하는 이유",
    "grouped permutation": "묶음 순열 중요도",
    "the mean can lie": "평균이 이질성을 가릴 수 있습니다",
    "where PDP extrapolates": "PDP가 관측 범위를 벗어나는 곳",
    "local differences, accumulated": "지역 차이를 누적하는 과정",
    "stress testing": "스트레스 테스트",
    "Failure modes": "실패 형태",
    "Hidden failures": "평균이 숨기는 실패",
    "stress realism": "스트레스 현실성",
    "Data governance": "데이터 거버넌스",
    "slice metrics": "슬라이스 지표",
    "The baseline is a choice": "기준 선택이 설명을 바꿉니다",
    "What “missing” means": "‘빠짐’을 정의하는 방법",
    "What &ldquo;missing&rdquo; means": "‘빠짐’을 정의하는 방법",
    "Additivity": "가산성",
    "global summary": "전역 요약",
    "global explanations": "전역 설명",
    "selection gap": "선택률 격차",
    "selection rate": "선택률",
    "an arrow here means": "이 화살표의 의미",
    "answers “what if we change job?”": "‘직업을 바꾸면?’에 답합니까?",
    "confounder (hidden in the model)": "교란 변수(모델에는 숨겨짐)",
    "sum of solo drops": "개별 감소량의 합",
    "PDP (mean of all ICE)": "PDP(모든 ICE의 평균)",
    "PDP slope / unit x": "x 한 단위당 PDP 기울기",
    "highlighted ICE slope": "강조한 ICE 기울기",
    "fan spread at x = 2": "x=2에서 ICE 분산",
    "grid value for x1": "x1 격자 값",
    "worst gap beyond band": "관측 띠를 벗어난 최대 거리",
    "bin x-range": "구간 x 범위",
    "local effect Δ (this bin)": "이 구간의 지역 효과 Δ",
    "centered ALE at bin end": "구간 끝의 중심화 ALE",
    "mean margin, class A": "A 클래스 평균 여유",
    "baseline metric": "기준 지표",
    "after stress": "스트레스 이후",
    "slice size n": "슬라이스 크기 n",
    "evidence artifact": "근거 산출물",
    "TPR gap vs overall": "전체 대비 TPR 격차",
    "deepest slice shown": "표시한 가장 깊은 슬라이스",
    "support n": "표본 수 n",
    "min support rule": "최소 표본 수 규칙",
    "group A scores": "집단 A 점수",
    "group B scores": "집단 B 점수",
    "upstream of the model?": "모델 이전 단계입니까?",
    "model audit alone fixes it?": "모델 감사만으로 해결됩니까?",
    "sum of φ": "φ의 합",
    "kept (real value x)": "유지(실제 값 x)",
    "masked ← background": "마스킹 ← 배경 값",
    "f(S) of this coalition": "이 연합의 f(S)",
    "population background": "전체 집단 배경",
    "peer background": "동료 집단 배경",
    "population mean": "전체 평균",
    "peer mean": "동료 집단 평균",
    "A’s share of credit": "A의 기여 몫",
    "A&rsquo;s share of credit": "A의 기여 몫",
    "rank 1 in this sample": "이 표본에서 1위",
    "other features": "나머지 특징",
    "bar = column mean of |φ| over sampled rows": "막대 = 표본 행에서 열별 |φ| 평균",
    "bar = column average of |φ| over sampled rows": "막대 = 표본 행에서 열별 |φ| 평균",
    "mean |φ| vs signed mean": "평균 |φ|과 부호 포함 평균",
    "shuffle per feature": "특징별 섞기",
    "shuffle per 특징": "특징별 섞기",
    "rank: f3 vs f2": "순위: f3 vs f2",
    "f4 drop (mean ± sd)": "f4 감소(평균 ± 표준편차)",
    "f4 감소 (평균 ± sd)": "f4 감소(평균 ± 표준편차)",
    "grouped A+B drop": "A+B 묶음 감소",
    "drop (selected set)": "선택 집합의 감소량",
    "output": "결과",
    "outcome": "결과",
    "local effect Δ (this interval)": "이 구간의 지역 효과 Δ",
    "local effect Δ (this 구간)": "이 구간의 지역 효과 Δ",
    "evidence artifact": "근거 산출물",
    "sum of φ": "φ의 합",
    "masked ← background": "마스킹 ← 배경 값",
    "filled from background": "배경 값으로 채움",
    "bar = column 평균 of |φ| over sampled 행": "막대 = 표본 행에서 열별 |φ| 평균",
    "TPR equal": "TPR이 같음",
    "TPR + FPR equal": "TPR과 FPR이 같음",
    "Denied opportunity (loans, welfare)": "기회 박탈(대출·복지)",
    "Can ignore base-rate differences": "기저율 차이를 놓칠 수 있음",
    "Can ignore base-비율 차이": "기저율 차이를 놓칠 수 있음",
    "TPR parity": "TPR 동등성",
    "Puts no direct cap on FPR": "FPR을 직접 제한하지 않음",
    "false alarms, over-intervention": "오경보·과잉 개입",
    "Cannot all hold with different base rates": "기저율이 다르면 모두 동시에 만족할 수 없음",
    "score means the same for every group": "모든 집단에서 점수의 의미가 같음",
    "equal TPR / FPR": "TPR·FPR이 같음",
    "common threshold": "공통 임곗값",
    "group thresholds": "집단별 임곗값",
    "direction & size of learned weight (scale-conditional)": "학습 가중치의 방향·크기(척도에 따라 달라짐)",
    "trained parameters": "학습된 파라미터",
    "scaling & multicollinearity flip ranks": "스케일링·다중공선성이 순위를 바꿈",
    "Impurity importance": "불순도 중요도",
    "total split gain accumulated in training": "훈련 중 누적된 분할 이득",
    "fitted trees (train data)": "학습된 트리(훈련 데이터)",
    "biased to high-cardinality; train-only view": "고유값이 많은 특징에 편향되고 훈련 데이터만 봄",
    "Permutation importance": "순열 중요도",
    "held-out score drop when a feature is shuffled": "held-out 특징을 섞었을 때 점수 감소",
    "eval split + metric": "평가 분할과 지표",
    "correlated substitutes make it look small": "상관 특징이 대신해 중요도가 작아 보일 수 있음",
    "mean prediction response along one feature": "한 특징에 따른 평균 예측 반응",
    "grid forced onto all rows": "모든 행에 강제한 격자 값",
    "averages over unrealistic combinations": "비현실적 조합까지 평균냄",
    "Row A: strong case": "사례 A: 큰 기여",
    "Row B: near baseline": "사례 B: 기준 근처",
    "Population baseline": "전체 집단 기준",
    "Peer-group baseline": "동료 집단 기준",
    "job": "직업",
    "education": "교육 수준",
    "decrease after shuffle": "섞은 뒤 감소량",
    "6 of 6": "6개 중 6개",
    "what if this column carried no signal?": "이 열에 신호가 없다면?",
    "baseline metric − shuffled metric": "기준 지표 − 섞은 뒤 지표",
    "forced to v =": "강제한 값 v =",
    "over all 6 rows": "6개 행 전체",
    "what if every row had x1 = 1.5?": "모든 행의 x1이 1.5라면?",
    "mean f(x) at the grid value": "격자 값에서 평균 f(x)",
    "rows in bin → edges": "구간 행 → 양쪽 경계",
    "mean f(hi) − f(lo)": "평균 f(상한) − f(하한)",
    "2 of 6": "6개 중 2개",
    "small move inside the observed support?": "관측 범위 안의 작은 이동입니까?",
    "mean local Δ, accumulated + centered": "지역 Δ 평균을 누적하고 중심화",
    "1 shuffle": "1회 섞기",
    "10 shuffles": "10회 섞기",
    "30 shuffles": "30회 섞기",
    "bar = mean accuracy drop over": "막대 = 평균 정확도 감소",
    "Shuffle A only": "A만 섞기",
    "Shuffle B only": "B만 섞기",
    "Shuffle A + B": "A+B 함께 섞기",
    "A only": "A만",
    "B only": "B만",
    "A + B together": "A+B 함께",
    "all rows": "전체 행",
    "group A": "집단 A",
    "group B": "집단 B",
    "gaussian noise": "가우시안 잡음",
    "feature roll (f7)": "특징 밀기(f7)",
    "roll 1 column": "한 열을 한 칸 밀기",
    "f7 only": "f7만",
    "x10 on 1 column": "한 열에 ×10",
    "1 column": "한 열",
    "scale distortion": "척도 왜곡",
    "+1 quarter": "+1분기",
    "time order": "시간 순서",
    "random, mean ~ 0": "무작위, 평균 ≈ 0",
    "all +x": "모두 +x 방향",
    "support cloud": "관측 범위 구름",
    "feasible stress": "실현 가능한 스트레스",
    "out-of-support stress": "관측 범위 밖 스트레스",
    "overall": "전체",
    "small slice": "작은 슬라이스",
    "intended use": "의도한 용도",
    "fairness (expired)": "공정성(만료)",
    "valid": "유효",
    "expired": "만료",
    "conditional": "조건부",
    "education / research": "교육·연구",
    "state the non-commercial educational purpose": "비상업 교육 목적을 명시",
    "credit / employment decisions": "신용·고용 결정",
    "affects individual rights: different data + legal review required": "개인 권리에 영향: 별도 데이터와 법률 검토 필요",
    "must carry a visible non-diagnostic disclaimer": "눈에 띄는 비진단 고지가 필요",
    "external validation, clinicians and regulatory approval required": "외부 검증·임상의·규제 승인이 필요",
    "direct sensitive": "직접 민감 속성",
    "sensitive copy": "민감 속성 사본",
    "kept (locked)": "잠금 보존",
    "all": "전체",
    "+ gender": "+ 성별",
    "+ race": "+ 인종",
    "+ age & country": "+ 나이·국가",
    "threshold 0.40": "임곗값 0.40",
    "threshold 0.60": "임곗값 0.60",
    "world": "현실 세계",
    "measurement": "측정",
    "model & decision": "모델·결정",
    "1994 labor-market structure already sets who earns more": "1994년 노동시장 구조가 소득 격차를 이미 형성함",
    "survey and response bias distort what gets recorded": "설문·응답 편향이 기록을 왜곡함",
    "the model reproduces label patterns; a label is not a justification": "모델은 레이블 패턴을 재현할 뿐, 레이블이 정당화 근거는 아님",
    "logit scale": "로짓 척도",
    "probability scale": "확률 척도",
    "kept: real value x": "유지: 실제 값 x",
    "marginal masking": "주변부 마스킹",
    "conditional masking": "조건부 마스킹",
    "grouped A+B": "A+B 묶음",
    "linear simulation": "선형 시뮬레이션",
    "permutation masking": "순열 마스킹",
    "shap explainer": "SHAP 설명기",
    "NumPy arithmetic": "NumPy 산술",
    "explains baseline dependence": "기준 의존성을 설명",
    "sklearn permutation": "sklearn 순열 중요도",
    "explains correlated substitution": "상관 대체를 설명",
    "must not be claimed as run": "실행했다고 주장하면 안 됨",
    "linear attribution": "선형 기여 계산",
    "needs version + masker + bg": "버전·마스커·배경 데이터가 필요",
    "evidence boundary": "근거 경계",
    "what weight did the model learn?": "모델이 어떤 가중치를 학습했습니까?",
    "which splits did training use?": "훈련에서 어떤 분할을 사용했습니까?",
    "what does held-out performance depend on?": "held-out 성능이 무엇에 의존합니까?",
    "how does the average prediction move?": "평균 예측이 어떻게 움직입니까?",
    "detect leakage & instability": "누수와 불안정성 탐지",
    "global ranking + local counterexamples": "전역 순위와 국소 반례",
    "judge safety, fairness, ops risk": "안전·공정성·운영 위험 판단",
    "slice errors + stability report": "슬라이스 오류와 안정성 보고서",
    "sign-off from one chart": "차트 하나만으로 승인",
    "what to check or escalate": "확인하거나 에스컬레이션할 항목",
    "one prediction's evidence + uncertainty": "한 예측의 근거와 불확실성",
    "a definitive personal reason": "개인에 대한 확정적 이유",
    "this feature is the cause": "이 특징이 원인이다",
    "prediction graph": "예측 그래프",
    "causal hypothesis graph": "인과 가설 그래프",
    "computed from (association)": "계산 관계(연관)",
    "the model never saw an intervention": "모델은 개입 데이터를 본 적이 없음",
    "causes (a hypothesis to test)": "검증할 인과 가설",
    "only if this graph and its assumptions hold": "그래프와 가정이 성립할 때만 가능",
    "income prediction": "소득 예측",
    "actual income": "실제 소득",
    "confounder: region, period": "교란 변수: 지역·시기",
    "education demo: view feature contributions": "교육 시연: 특징 기여 확인",
    "study & discuss model behavior": "모델 행동을 학습하고 토론",
    "justify a patient's diagnosis or treatment": "환자의 진단·치료를 정당화",
    "non-diagnostic warning label on every view": "모든 화면에 비진단 경고 표시",
    "clinical decision support": "임상 의사결정 지원",
    "none, as-is": "현재 상태로는 없음",
    "using the education model in real care": "교육 모델을 실제 진료에 사용",
    "external validation (site, devices, population) + specialist & regulatory review": "기관·기기·집단 외부 검증과 전문의·규제 검토",
    "with a non-diagnostic warning label": "비진단 경고를 표시한 경우",
    "model behavior, for learning & discussion": "학습·토론을 위한 모델 행동",
    "a diagnosis or treatment justification": "진단·치료를 정당화하는 근거",
    "an explanation is not a clearance": "설명이 사용 승인은 아님",
    "nothing, until validated": "검증 전에는 없음",
    "that having an explanation makes it safe": "설명이 있으면 안전하다는 주장",
    "observed support": "관측 support",
    "feasible stress": "실현 가능한 stress",
    "out-of-support stress": "support 밖 stress",
    "reference": "기준",
    "valid test": "유효한 시험",
    "impossible combo": "불가능한 조합",
    "not measured": "미측정",
    "report hash": "보고서 해시",
    "data card": "데이터 카드",
    "monitor query": "모니터 쿼리",
    "runbook": "대응 절차서",
    "data team": "데이터팀",
    "security + legal": "보안·법무",
    "kept, access-controlled": "접근 통제 아래 보존",
    "group error metrics": "집단 오류 지표",
    "stays via proxies": "proxy를 통해 남음",
    "n/a (isolated)": "해당 없음(격리)",
    "must never read it as": "이렇게 해석하면 안 됩니다",
    "forbidden interpretation": "금지 해석",
    "needed explanation": "필요한 설명",
    "decision they make": "내리는 결정",
    "this audience needs": "이 사용자에게 필요한 근거",
    "what it measures": "측정 대상",
    "computed from": "계산 근거",
    "causal claim": "인과 주장",
    "answers the question": "답하는 질문",
    "known limitation": "알려진 한계",
    "recommended lens": "권장 관점",
    "primary harm": "주요 피해",
    "held-out baseline accuracy": "held-out 기준 정확도",
    "mean accuracy drop": "평균 정확도 감소",
    "number of shuffle repeats": "섞기 반복 횟수",
    "accuracy drop per feature": "특징별 정확도 감소",
    "which columns get shuffled": "섞는 열",
    "which rows to highlight": "강조할 행",
    "which quantile bin to inspect": "확인할 분위수 구간",
    "grid value forced onto x1": "x1에 강제한 grid 값",
    "output scale": "출력 척도",
    "masking assumption": "masking 가정",
    "row sample": "행 표본",
    "field selector": "필드 선택",
    "denominator selector": "분모 선택",
    "crossing depth selector": "교차 깊이 선택",
    "threshold selector": "임곗값 선택",
    "pipeline stage selector": "파이프라인 단계 선택",
    "stress scenario": "stress 시나리오",
    "perturbation type": "섭동 유형",
    "stress kind": "stress 종류",
    "card section": "카드 섹션",
    "use scenario": "사용 시나리오",
    "use case": "사용 사례",
    "model input": "모델 입력",
    "audit use": "감사 사용",
    "audit-only store": "감사 전용 저장소",
    "proxy leakage risk": "proxy 누수 위험",
    "support (denominator)": "support(분모)",
    "Wilson 95% CI": "Wilson 95% 구간",
    "CI width": "구간 폭",
    "selection rate": "선택률",
    "same selection rate": "같은 선택률",
    "actual positives": "실제 양성",
    "common target": "공통 목표",
    "target FPR": "목표 FPR",
    "target TPR": "목표 TPR",
    "calibration gap": "calibration gap",
    "utility": "효용",
    "threshold A / B": "A/B 임곗값",
    "baseline metric": "기준 metric",
    "after stress": "stress 이후",
    "slice size": "slice 크기",
    "evidence artifact": "근거 artifact",
    "evidence status": "근거 상태",
    "claim can publish": "주장 발행 가능",
    "gate decision": "gate 결정",
    "in current outputs?": "현재 출력에 있습니까?",
    "computed with": "계산 도구",
    "allowed claim": "허용 주장",
    "prediction (same!)": "예측(동일)",
    "sum of contributions": "기여 합",
    "largest contribution": "가장 큰 기여",
    "final logit": "최종 로짓",
    "pushes logit up": "로짓을 올림",
    "pushes logit down": "로짓을 내림",
    "prediction graph": "예측 그래프",
    "causal hypothesis graph": "인과 가설 그래프",
    "required evidence & reviewers": "필요 근거·검토자",
    "may show": "표시 허용",
    "must never claim": "금지 주장",
    "counterfactual asked": "묻는 반사실",
    "quantity measured": "측정량",
    "rows fed to model": "모델 입력 행",
    "column shuffled": "열을 섞음",
    "mean prediction": "평균 예측",
    "in-bin rows only": "구간 안 행만",
    "local effect": "지역 효과",
    "centered ALE": "중심화 ALE",
    "kept features": "유지 특징",
    "filled from background": "background로 채움",
    "model value": "모델 값",
    "gain vs previous": "직전 대비 이득",
    "missing feature": "빠진 특징",
    "baseline (background mean)": "baseline(background 평균)",
    "stable sum": "안정적인 합",
    "global ranking": "전역 순위",
    "top feature": "상위 특징",
    "concept demo": "개념 시연",
    "real execution": "실제 실행",
    "NOT installed": "미설치",
    "confusion matrix": "혼동행렬",
    "view selector": "보기 선택",
    "group A": "집단 A",
    "group B": "집단 B",
    "overall": "전체",
    "sensitive attribute": "민감 속성",
    "privacy flag": "privacy 경고",
    "review-only": "검토 전용",
    "DO NOT PUBLISH": "발행 금지",
    "PUBLISH": "발행",
    "REVIEW-ONLY": "검토 전용",
    "labor market 1994": "1994년 노동시장",
    "census survey": "인구조사 설문",
    "label rule": "레이블 규칙",
    "model & decision": "모델·결정",
    "Demographic parity": "인구통계 동등성(DP)",
    "Equal opportunity": "기회 균등(TPR)",
    "Equalized odds": "오차 균등(TPR·FPR)",
    "Calibration": "Calibration(보정)",
    "selection rate equal": "선택률이 같음",
    "score means what it says": "점수가 실제 빈도와 맞음",
    "Missed true positives": "실제 양성 놓침",
    "False alarms": "오경보",
    "error parity": "오차 균등",
    "predictive accuracy": "예측 정확도",
    "common threshold": "공통 임곗값",
    "group thresholds": "집단별 임곗값",
    "gaussian noise": "가우시안 잡음",
    "alignment broken": "행 정렬 손상",
    "unit change": "단위 변경",
    "time shift": "시간 이동",
    "all features": "모든 특징",
    "gradual decline": "점진적 하락",
    "distribution shift": "분포 이동",
    "decision boundary": "결정 경계",
    "move direction": "이동 방향",
    "points on wrong side": "경계를 넘은 점",
    "inside support?": "support 안입니까?",
    "correlation kept?": "상관을 유지합니까?",
    "stress verdict": "stress 판정",
    "intended use": "의도한 용도",
    "fairness (expired)": "공정성(만료)",
    "license": "라이선스",
    "allowed": "허용",
    "forbidden": "금지",
    "required evidence": "필요 근거",
    "the trap": "해석 함정",
    "sum of all bars": "모든 막대의 합",
    "baseline level": "기준 수준",
    "contribution up": "양의 기여",
    "contribution down": "음의 기여",
    "the average can lie": "평균이 이질성을 가릴 수 있습니다",
    "the baseline is a choice": "기준 선택이 설명을 바꿉니다",
    "model card": "모델 카드",
    "evidence linked model card": "근거로 연결된 모델 카드",
    "model audit alone fixes it?": "모델 감사만으로 해결됩니까?",
    "upstream of the model?": "모델 이전 단계입니까?",
    "bias entering here": "편향 유입 지점",
    "label lineage": "레이블 계보",
    "gate decision": "게이트 결정",
    "MODEL COMPUTATION GRAPH: feature to prediction": "모델 계산 그래프: 특징에서 예측으로",
    "CAUSAL HYPOTHESIS GRAPH: confounder acts on both sides": "인과 가설 그래프: 교란 변수가 양쪽에 작용",
    "STOP: explanation is not use approval": "중지: 설명이 사용 승인은 아닙니다",
    "mean prediction response along one feature": "한 특징에 따른 평균 예측 반응",
    "population mean": "전체 평균",
    "forced to v =": "v 값으로 강제 =",
    "model f(x)": "모델 f(x)",
    "observed x1": "관측된 x1",
    "rows in bin → edges": "구간 행 → 경계",
    "small move inside the observed support?": "관측 범위 안의 작은 이동입니까?",
    "f2 > f3 (flipped)": "f2 > f3(순위 역전)",
    "held-out baseline accuracy": "평가용 기준 정확도",
    "bar = mean accuracy drop over": "막대 = 섞기 반복의 평균 정확도 감소",
    "1 run": "1회 실행",
    "shuffle per feature": "특징별 섞기",
    "held-out accuracy drop · solo shuffles vs grouped shuffle": "평가용 정확도 감소 · 개별 섞기 대 묶음 섞기",
    "observed support": "관측 범위",
    "x1 forced to": "x1 강제값",
    "outside support": "관측 범위 밖",
    "synthetic rows outside support": "관측 범위 밖 합성 행",
    "synthetic rows inside support": "관측 범위 안 합성 행",
    "quantile bins → local Δ per bin → accumulate & center": "분위수 구간 → 구간별 지역 Δ → 누적·중심화",
    "local effect Δ (this bin)": "이 구간의 지역 효과 Δ",
    "sum of φ": "φ의 합",
    "MODEL VALUE f(S)": "모델 값 f(S)",
    "ROW FED TO THE MODEL": "모델에 입력한 행",
    "0.30 (base)": "0.30(기준)",
    "0.74 (pred)": "0.74(예측)",
    "A ≈ B (corr ≈ 1): the model can lean on either twin": "A ≈ B(상관 ≈ 1): 모델은 어느 쌍둥이 특징에도 의존할 수 있습니다",
    "sum stays 1.50 under every assumption": "모든 가정에서 합은 1.50으로 유지됩니다",
    "rank 1 in this sample": "이 표본에서 1위",
    "signed mean": "부호 포함 평균",
    "SIMULATED IN THIS COURSE · RUNS HERE": "이 과정에서 시뮬레이션 · 여기서 실행됨",
    "REAL shap · NOT INSTALLED": "실제 SHAP · 미설치",
    "teaching fixtures, deterministic, reproducible in the notebook": "교육용 fixture · 결정론적 · notebook에서 재현 가능",
    "no object = no run = no claim": "객체 없음 = 실행 없음 = 주장 금지",
    "shap.Explainer object": "shap.Explainer 객체",
    "evidence boundary": "근거 경계",
    "actual +": "실제 +",
    "actual −": "실제 −",
    "actual -": "실제 −",
    "pred +": "예측 +",
    "pred −": "예측 −",
    "pred -": "예측 −",
    "USED": "사용",
    "MONITORED": "감시",
    "EXCLUDED": "제외",
    "HIGH": "높음",
    "NOT MEASURABLE — denominator = 0": "측정 불가 — 분모 = 0",
    "rate = successes / denominator": "비율 = 성공 수 / 분모",
    "selected →": "선택됨 →",
    "income > $50K rule": "소득 > $50K 규칙",
    "the >$50K cutoff is a 1994 convention, not neutral truth": ">$50K 기준은 1994년의 관례이며 중립적 진실이 아닙니다",
    "use case:": "사용 사례:",
    "highlighted metrics match its dominant harm": "강조 지표가 주요 피해에 대응합니다",
    "PICK": "선택",
    "actual positives:": "실제 양성:",
    "curve here: TPR": "현재 곡선의 TPR",
    "one shared score cutoff cannot": "하나의 공통 점수 임곗값으로는",
    "put both groups on this point:": "두 집단을 이 점에 함께 놓을 수 없습니다:",
    "group-specific thresholds or": "집단별 임곗값 또는",
    "randomization is required.": "무작위화가 필요합니다.",
    "operating point": "운영점",
    "AUC drop vs baseline": "기준 대비 AUC 감소",
    "baseline drop": "기준 감소",
    "not measured": "미측정",
    "class A": "A 클래스",
    "class B": "B 클래스",
    "feature x1": "특징 x1",
    "feasible: correlation kept": "실현 가능: 상관 유지",
    "out of support: radius alone changed": "관측 범위 밖: radius만 변경",
    "after stress": "스트레스 이후",
    "card section": "카드 섹션",
    "evidence artifact": "근거 산출물",
    "UNKNOWN": "알 수 없음",
    "EXPIRED": "만료",
    "INTENDED-USE GATE": "의도한 용도 게이트",
    "required:": "필요:",
    "YES": "예",
    "NO": "아니요",
    "PARTLY": "일부",
}


WORDS = {
    "audience": "사용자", "developer": "개발자", "reviewer": "검토자",
    "operator": "운영자", "decision": "결정", "evidence": "근거",
    "explanation": "설명", "feature": "특징", "features": "특징",
    "prediction": "예측", "baseline": "기준", "intercept": "절편",
    "contribution": "기여", "contributions": "기여", "cause": "원인",
    "causal": "인과", "graph": "그래프", "education": "교육",
    "clinical": "임상", "medical": "의료", "diagnosis": "진단",
    "treatment": "치료", "allowed": "허용", "forbidden": "금지",
    "required": "필요", "tool": "도구", "model": "모델", "training": "훈련",
    "held-out": "평가용", "score": "점수", "drop": "감소", "mean": "평균",
    "spread": "변동", "repeat": "반복", "repeats": "반복", "shuffle": "섞기",
    "shuffles": "섞기", "distribution": "분포", "correlated": "상관",
    "group": "집단", "groups": "집단", "support": "관측 범위", "outside": "밖",
    "inside": "안", "rows": "행", "row": "행", "grid": "격자",
    "bin": "구간", "effect": "효과", "local": "국소", "global": "전역",
    "output": "출력", "scale": "척도", "background": "배경 데이터",
    "masking": "마스킹", "coalition": "연합", "sample": "표본",
    "field": "필드", "sensitive": "민감", "proxy": "대리 특징", "audit": "감사",
    "rate": "비율", "denominator": "분모", "interval": "구간",
    "threshold": "임곗값", "label": "레이블", "world": "현실 세계",
    "measurement": "측정", "fairness": "공정성", "harm": "피해",
    "allocation": "자원 배분", "screening": "선별", "risk": "위험",
    "common": "공통", "utility": "효용", "policy": "정책", "stress": "스트레스",
    "noise": "잡음", "shift": "이동", "original": "원본", "perturbed": "섭동 후",
    "overall": "전체", "slice": "슬라이스", "small": "작은", "claim": "주장",
    "artifact": "산출물", "status": "상태", "use": "사용", "dataset": "데이터셋",
    "metrics": "지표", "metric": "지표", "accuracy": "정확도", "caught": "잡은 수",
    "missed": "놓친 수", "gap": "격차", "curve": "곡선", "scores": "점수",
    "scorecard": "스코어카드", "effects": "효과", "strength": "강도",
    "affected": "영향받는", "expected": "예상", "behavior": "동작",
    "boundary": "경계", "crossed": "넘은", "margin": "여유",
    "owner": "담당", "sensitivity": "민감도", "privacy": "개인정보 보호",
    "deepest": "가장 깊은", "shown": "표시", "minimum": "최소",
    "rule": "규칙", "rank": "순위", "selected": "선택한", "set": "집합",
    "solo": "개별", "grouped": "묶음", "fan": "묶음", "highlighted": "강조한",
    "observed": "관측", "synthetic": "합성", "worst": "최대", "beyond": "초과",
    "range": "범위", "difference": "차이", "differences": "차이", "accumulated": "누적",
    "kind": "구분", "identity": "합 검산", "fixed": "고정", "credit": "기여 몫",
    "share": "몫", "summary": "요약", "signed": "부호 포함", "average": "평균",
    "selection": "선택률", "masked": "마스킹", "sum": "합", "versus": "대비",
    "after": "이후", "permutation": "순열", "calibration": "보정",
    "robustness": "강건성", "none": "없음",
    "response": "반응", "along": "따라", "one": "하나", "kept": "유지",
    "edges": "경계", "move": "이동", "solo": "개별", "sum": "합",
    "base": "기준", "pred": "예측", "rank": "순위", "run": "실행",
    "governance": "거버넌스", "denominator": "분모", "successes": "성공 수",
    "selected": "선택됨", "cutoff": "기준", "neutral": "중립적",
    "truth": "진실", "case": "사례", "cases": "사례", "curve": "곡선",
    "point": "점", "randomization": "무작위화", "measured": "측정",
    "class": "클래스", "required": "필요", "real": "실제",
    "installed": "설치됨", "simulated": "시뮬레이션", "course": "과정",
}

TRANSLATABLE_LITERALS = {key.lower() for key in PHRASES} | set(WORDS)
PHRASE_PATTERNS = [
    (
        re.compile(
            (rf"(?<![A-Za-z]){re.escape(en)}(?![A-Za-z])"
             if re.fullmatch(r"[A-Za-z]+", en) else re.escape(en)),
            re.I,
        ),
        ko,
    )
    for en, ko in sorted(PHRASES.items(), key=lambda kv: len(kv[0]), reverse=True)
]
WORD_PATTERNS = [
    (re.compile(rf"(?<![A-Za-z]){re.escape(en)}(?![A-Za-z])", re.I), ko)
    for en, ko in sorted(WORDS.items(), key=lambda kv: len(kv[0]), reverse=True)
]


TECH_ONLY = re.compile(
    r"^(?:A|B|f\d|x\d|TP|FP|FN|TN|TPR|FPR|PDP|ALE|SHAP|AUC|DP|CI|ROC|"
    r"NumPy|sklearn|Adult|WDBC|CC BY 4\.0|\{[^}]*\}|[-+0-9.,=/()&phi; ]+)$",
    re.I,
)


def translate_plain(value: str) -> str:
    out = value
    for pattern, ko in PHRASE_PATTERNS:
        out = pattern.sub(ko, out)
    for pattern, ko in WORD_PATTERNS:
        out = pattern.sub(ko, out)
    out = out.replace("격차을", "격차를").replace("지표을", "지표를")
    out = out.replace("효과을", "효과를").replace("특징을를", "특징을")
    return out


def translate_markup(value: str) -> str:
    if "<" not in value:
        return translate_plain(value)
    parts = re.split(r"(<[^>]+>)", value)
    return "".join(part if part.startswith("<") else translate_plain(part) for part in parts)


def is_code_literal(value: str) -> bool:
    if not re.search(r"[A-Za-z]", value):
        return True
    if value.lower() in TRANSLATABLE_LITERALS:
        return False
    # HTML fragments, CSS/DOM selectors and executable snippets are never learner
    # copy. Translating these broke attributes such as initial-scale and class="hi"
    # in the first migration draft.
    if any(token in value for token in ("<", ">", "var(--", "document.", "getElementById",
                                          "querySelector", "setAttribute", "innerHTML")):
        return True
    if value != value.strip() or "\n" in value or '="' in value or "='" in value:
        return True
    if any(token in value for token in ("'+", "+'", '"+', '+"', ";", "||", "&&")):
        return True
    if value.startswith("#") or value.startswith("."):
        return True
    if value in {"tabs", "button", "true", "false", "g", "story", "tb", "need", "forbid",
                 "aria-pressed", "svg", "path", "rect", "line", "text", "class", "id"}:
        return True
    if re.fullmatch(r"[a-z][a-z0-9_-]{0,20}", value) and " " not in value:
        return True
    return False


LITERAL = re.compile(r"(?P<q>[\"'])(?P<body>(?:\\.|(?!(?P=q)).)*)(?P=q)")


def translate_literals(source: str) -> str:
    def repl(match: re.Match) -> str:
        quote, value = match.group("q"), match.group("body")
        # JavaScript-built SVG/HTML keeps tags and attributes executable while its
        # text nodes remain learner copy. Translate only those text-node segments.
        is_markup_literal = bool(re.search(
            r"<(?:text|tspan|div|span|p|h[1-6]|th|td)\b", value, re.I
        ))
        if is_code_literal(value) and not is_markup_literal:
            return match.group(0)
        translated = translate_markup(value)
        translated = translated.replace("\\", "\\\\") if "\\" in translated else translated
        translated = translated.replace(quote, "\\" + quote)
        return quote + translated + quote
    return LITERAL.sub(repl, source)


def translate_static_text(source: str) -> str:
    """Translate visible HTML text nodes without touching style/script/attributes."""
    protected = re.split(r"(<(?:style|script)\b[\s\S]*?</(?:style|script)>)", source,
                         flags=re.I)
    for i in range(0, len(protected), 2):
        protected[i] = re.sub(
            r">([^<>]+)<",
            lambda m: ">" + translate_plain(m.group(1)) + "<",
            protected[i],
        )
    return "".join(protected)


def translate_scripts(source: str) -> str:
    """Translate only data/label literals inside executable scripts."""
    def repl(match: re.Match) -> str:
        return match.group(1) + translate_literals(match.group(2)) + match.group(3)
    return re.sub(r"(<script(?:\s[^>]*)?>)([\s\S]*?)(</script>)", repl, source, flags=re.I)


def learner_strings(source: str) -> list[str]:
    no_style = re.sub(r"<style[\s\S]*?</style>", "", source)
    static = [html.unescape(x.strip()) for x in re.findall(r">([^<>]+)<", no_style)
              if re.search(r"[A-Za-z]", x)]
    literals = []
    for match in LITERAL.finditer(source):
        value = match.group("body").strip()
        if not is_code_literal(value) and re.search(r"[A-Za-z]", value):
            literals.append(html.unescape(re.sub(r"<[^>]+>", " ", value)).strip())
    return sorted({x for x in static + literals if x})


def patch_state_stories(source: str, states: list[dict]) -> str:
    out = source
    for state in states:
        en, ko, focus = state["en"], state["ko"], state["focus"]
        # Preserve the original label in VIZ_EN_STATES and use the Korean label in the
        # live data object/array. Exact replacement avoids touching fixture numbers.
        out = out.replace(json.dumps(en, ensure_ascii=False), json.dumps(ko, ensure_ascii=False))
        out = out.replace("'" + en + "'", "'" + ko + "'")
    focuses = [state["focus"].rstrip(".") + "." for state in states]

    # Most assets keep the reading path in object `story`/`note` fields. Parse the
    # JavaScript expression boundary rather than using a quote regex because a few
    # notes concatenate live values such as PDP[0].toFixed(2).
    starts = list(re.finditer(r"\b(?:story|note):", out))
    if len(starts) == len(focuses):
        edits: list[tuple[int, int, str]] = []
        for match, focus in zip(starts, focuses):
            pos = match.end()
            quote = ""
            escaped = False
            depth = 0
            while pos < len(out):
                ch = out[pos]
                if quote:
                    if escaped:
                        escaped = False
                    elif ch == "\\":
                        escaped = True
                    elif ch == quote:
                        quote = ""
                elif ch in "\"'":
                    quote = ch
                elif ch in "([":
                    depth += 1
                elif ch in ")]":
                    depth = max(0, depth - 1)
                elif depth == 0 and ch == "}":
                    break
                elif depth == 0 and ch == "," and re.match(r"\s*[A-Za-z_$][\w$]*\s*:", out[pos + 1:]):
                    break
                pos += 1
            edits.append((match.end(), pos, json.dumps(focus, ensure_ascii=False)))
        for start, end, replacement in reversed(edits):
            out = out[:start] + replacement + out[end:]

    # Other assets use a NOTES array, sometimes concatenating numeric values into
    # the original English prose. The chart still carries those exact numbers; the
    # state-specific Korean focus becomes the concise reading sentence.
    notes_pattern = re.compile(r"var NOTES=\[[\s\S]*?\];")
    if notes_pattern.search(out):
        notes = ",\n ".join(json.dumps(focus, ensure_ascii=False) for focus in focuses)
        out = notes_pattern.sub("var NOTES=[\n " + notes + "];", out, count=1)
    return out


def migrate(item: dict, meta: dict) -> None:
    viz_id = item["id"]
    source_path = BACKUP / f"{viz_id}.v2-en.html.bak"
    original = source_path.read_text(encoding="utf-8")
    source_hash = hashlib.sha256(original.encode()).hexdigest()
    states = meta["states"]
    assert all(state["en"] in original for state in states), f"{viz_id}: state label missing"

    out = patch_state_stories(original, states)
    if viz_id == "permutation-pdp-ale-v2":
        # The canonical means/stds come from the frozen notebook's n_repeats=8
        # execution. The legacy screen called that row 30 repeats; correct only the
        # repetition contract while preserving the measured values.
        out = out.replace("{n:30,d:", "{n:8,d:", 1)
        assert "{n:30,d:" not in out
    out = out.replace('<html lang="en">', '<html lang="ko">')
    out = re.sub(r"<title>.*?</title>", f"<title>{html.escape(item['title'])}</title>", out, count=1)
    out = re.sub(r"<h1>.*?</h1>", f"<h1>{html.escape(item['title'])}</h1>", out, count=1)
    out = re.sub(r"aria-label=\"[^\"]*\"", f'aria-label="{html.escape(item["title"])} 인터랙티브 시각자료"', out)
    out = translate_static_text(out)
    # Learner labels such as "rate" and "gap" may also be DOM ids. Protect id
    # selectors before translating script literals, then restore the executable
    # contract verbatim. This keeps localized labels from breaking interactions.
    dom_ids: list[str] = []
    def mask_dom_id(match: re.Match) -> str:
        dom_ids.append(match.group(2))
        return f'document.getElementById("__VIZ_DOM_ID_{len(dom_ids) - 1}__")'
    out = re.sub(r"document\.getElementById\(([\"'])([^\"']+)\1\)", mask_dom_id, out)
    out = translate_scripts(out)
    for index, dom_id in enumerate(dom_ids):
        out = out.replace(f"__VIZ_DOM_ID_{index}__", dom_id)
    for source_text, korean_text in LIVE_TEXT_OVERRIDES.items():
        out = out.replace(source_text, korean_text)
    for source_text, korean_text in LIVE_TEXT_LABELS.items():
        out = out.replace(f">{source_text}<", f">{korean_text}<")

    # Retain every unique diagram and interaction, but make the stage itself fit the
    # iframe at narrow widths. SVGs keep their canonical viewBox and scale as one
    # unit; tables use a fixed layout so long labels wrap inside their columns rather
    # than turning the stage into a horizontal scroller.
    responsive = (
        "\n.stage{max-width:100%}"
        ".stage>svg{display:block;width:100%;max-width:100%;height:auto;min-width:0}"
        ".stage>table{width:100%;max-width:100%;table-layout:fixed}"
        ".stage th,.stage td{overflow-wrap:anywhere;word-break:keep-all}"
        "\n@media(max-width:560px){body{padding:10px}.stage{padding:6px}"
        ".stage>table{min-width:0!important;font-size:clamp(9px,2.65vw,11px)}"
        ".stage>table th,.stage>table td{padding:4px 3px;line-height:1.3}"
        ".readout{grid-template-columns:1fr!important}.steps{gap:6px}"
        ".steps button{padding:6px 9px;font-size:11.5px}}"
        "\n@media(prefers-reduced-motion:reduce){*,*::before,*::after{transition:none!important}}\n"
    )
    out = out.replace("</style>", responsive + "</style>", 1)

    state_en = [state["en"] for state in states]
    if viz_id == "permutation-pdp-ale-v2":
        state_en[-1] = "8 measured shuffles"
    out = out.replace("<script>(function(){", "<script>var VIZ_EN_STATES=" +
                      json.dumps(state_en, ensure_ascii=False) + ";(function(){", 1)
    out = re.sub(
        r"b\.textContent=([^;]+);",
        r'b.textContent=\1;b.setAttribute("data-en",VIZ_EN_STATES[i]||"");',
        out,
    )

    learner_source = learner_strings(original)
    provenance_note = None
    if viz_id == "permutation-pdp-ale-v2":
        learner_source = [
            value.replace("30 shuffles", "8 measured shuffles")
                 .replace("Thirty repeats", "Eight measured repeats")
            for value in learner_source
        ]
        provenance_note = (
            "The legacy n=30 English source is preserved only in the .v2-en.html.bak "
            "file; the live canonical row uses the frozen notebook n_repeats=8 values."
        )
    language = {
        "title_en": re.search(r"<h1>(.*?)</h1>", original).group(1),
        "states_en": state_en,
        "learner_strings_en": learner_source,
        "source_sha256": source_hash,
    }
    if provenance_note:
        language["provenance_note"] = provenance_note
    state_accessibility = []
    for state_index, state in enumerate(states):
        description_id = f"{viz_id}-state-{state_index + 1}-description"
        focus = state["focus"].rstrip(".")
        state_accessibility.append({
            "label": state["ko"],
            "description_id": description_id,
            "description": (
                f"원인: {state['ko']} 조건을 선택했습니다. "
                f"화면 변화: {focus}. "
                f"판단: 표시된 수치와 강조 요소를 다른 상태와 비교해 "
                f"{state['ko']} 조건의 영향을 확인할 수 있습니다."
            ),
        })
    descriptions = "".join(
        f'<p class="viz-sr-only" id="{entry["description_id"]}">'
        f'{html.escape(entry["description"])}</p>'
        for entry in state_accessibility
    )
    accessibility_script = """
<script>(function(){
var states=%s,buttons=document.querySelectorAll('.steps button'),stage=document.querySelector('.stage'),target=document.querySelector('.stage svg')||stage;
function applyState(index){
 var state=states[index];if(!state)return;
 buttons.forEach(function(button,buttonIndex){
  button.setAttribute('aria-describedby',states[buttonIndex].description_id);
 });
 if(target){
  target.setAttribute('role','img');
  target.setAttribute('aria-label',%s+' — '+state.label);
  target.setAttribute('aria-describedby',state.description_id);
 }
}
buttons.forEach(function(button,index){button.addEventListener('click',function(){applyState(index);});});
applyState(0);
})();</script>
""" % (json.dumps(state_accessibility, ensure_ascii=False),
       json.dumps(item["title"], ensure_ascii=False))
    out = out.replace(
        "</style>",
        ".viz-sr-only{position:absolute!important;width:1px!important;height:1px!important;"
        "padding:0!important;margin:-1px!important;overflow:hidden!important;clip:rect(0,0,0,0)!important;"
        "white-space:nowrap!important;border:0!important}</style>",
        1,
    )
    state_count = len(states)
    math = MATH_SPECS[viz_id]
    injected = (
        '<div id="viz-state-descriptions">' + descriptions + "</div>\n" +
        '<script type="application/json" id="viz-language-en">' +
        json.dumps(language, ensure_ascii=False).replace("</", "<\\/") + "</script>\n" +
        '<script type="application/json" id="viz-math">' +
        json.dumps(math, ensure_ascii=False) + "</script>\n" +
        (('<script id="viz-math-js">' + VIZMATH_JS + "</script>\n")
         if math["kind"] == "numeric" else "") +
        accessibility_script
    )
    out = out.replace("</body>", injected + "</body>", 1)
    original_comment = re.search(r"^<!--\s*([\s\S]*?)\s*-->", original)
    assert original_comment, f"{viz_id}: source purpose comment missing"
    design_comment = (
        f"<!-- DESIGN v3.1 · source-sha256={source_hash} · "
        f"Source note: {original_comment.group(1)} -->"
    )
    out = re.sub(r"^<!--[\s\S]*?-->", design_comment, out, count=1)
    (VIZ / item["asset"]).write_text(out, encoding="utf-8")
    print("wrote", viz_id, state_count, "states")


def main() -> None:
    index = json.loads(INDEX.read_text(encoding="utf-8"))
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    assert len(index["items"]) == 36 == len(manifest)
    assert set(MATH_SPECS) == {item["id"] for item in index["items"]}
    assert set(SAFE_MAX_HEIGHT_PX) == {item["id"] for item in index["items"]}
    BACKUP.mkdir(parents=True, exist_ok=True)
    for item in index["items"]:
        item["sandbox"]["max_height_px"] = SAFE_MAX_HEIGHT_PX[item["id"]]
        live = VIZ / item["asset"]
        backup = BACKUP / f"{item['id']}.v2-en.html.bak"
        if not backup.exists():
            shutil.copy2(live, backup)
        migrate(item, manifest[item["id"]])
    INDEX.write_text(json.dumps(index, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("migrated", len(index["items"]), "unique interactive assets")


if __name__ == "__main__":
    main()
