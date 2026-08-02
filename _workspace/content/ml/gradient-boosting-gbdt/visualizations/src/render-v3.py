#!/usr/bin/env python3
"""Migrate chapter 11 legacy matplotlib frames to DESIGN v3.1 HTML.

The 35 legacy source files and raster frames remain untouched. This adapter executes
their deterministic fixtures, intercepts each state before raster export, translates
visible labels to Korean, and writes tokenized inline SVG states into one HTML asset.
"""
from __future__ import annotations

import copy
import html
import io
import json
import os
import re
import runpy
import sys
import xml.etree.ElementTree as ET
from pathlib import Path


# One legacy source iterates over a set while drawing tree nodes. Fix the hash seed
# before Python starts so equivalent geometry is emitted in a stable SVG order.
if os.environ.get("PYTHONHASHSEED") != "0":
    env = dict(os.environ)
    env["PYTHONHASHSEED"] = "0"
    os.execvpe(sys.executable, [sys.executable, *sys.argv], env)


SRC = Path(__file__).resolve().parent
VIZ_DIR = SRC.parent
ROOT = VIZ_DIR.parents[4]
TOOLS = ROOT / "tools/viz"
INDEX = VIZ_DIR / "index.json"
LEGACY = SRC / "index.v2-frames.json.bak"

sys.path.insert(0, str(SRC))
sys.path.insert(0, str(TOOLS))

import ch9common as legacy  # noqa: E402
from fonts import korean_font_family, use_korean_font  # noqa: E402
from mplsvg import _clean  # noqa: E402
from svgkit import _CSS, _tokens_root  # noqa: E402
from math_specs import VIZMATH_JS, build_math_specs  # noqa: E402
from state_stories import STATE_STORIES  # noqa: E402


FONT = use_korean_font()
legacy.plt.rcParams["font.family"] = FONT
MATH_SPECS = build_math_specs()

# Existing index caps are preserved. After removing the 760px frame minimum,
# Chromium rechecked every state at 228, 240, 255, 260, 396, 510 and 840px.
# The dense error-slice board uses its measured 904px maximum plus 32px; the
# staged G/H receipt remains inside its existing 900px cap with 5px headroom.
SAFE_MAX_HEIGHT_PX = {
    "ml-09-01-bagging-vs-boosting": 810,
    "ml-09-01-function-space-step": 940,
    "ml-09-01-residual-bars": 840,
    "ml-09-01-logit-to-prob": 960,
    "ml-09-01-lr-tree-contract": 940,
    "ml-09-02-gain-complexity-scale": 860,
    "ml-09-02-gh-receipt": 900,
    "ml-09-02-missing-direction": 880,
    "ml-09-02-hist-bins": 920,
    "ml-09-02-row-lineage": 770,
    "ml-09-03-growth-schedules": 790,
    "ml-09-03-leaf-priority-queue": 860,
    "ml-09-03-small-leaf-warning": 900,
    "ml-09-03-raw-to-bin": 840,
    "ml-09-03-order-vs-set": 790,
    "ml-09-04-full-vs-prefix-mean": 880,
    "ml-09-04-prefix-counter-receipt": 880,
    "ml-09-04-two-rails": 860,
    "ml-09-04-combination-grid": 860,
    "ml-09-04-category-schema-line": 790,
    "ml-09-05-train-val-divergence": 900,
    "ml-09-05-patience-state-machine": 880,
    "ml-09-05-partition-keys": 810,
    "ml-09-05-tuning-ladder": 790,
    "ml-09-05-pareto-latency": 860,
    "ml-09-06-common-review-grid": 770,
    "ml-09-06-accuracy-illusion": 860,
    "ml-09-06-reliability-curve": 880,
    "ml-09-06-error-slice-heatmap": 936,
    "ml-09-06-version-chain": 830,
    "ml-09-07-evidence-chain": 830,
    "ml-09-07-observation-gap": 860,
    "ml-09-07-manifest-checksum": 850,
    "ml-09-07-delayed-label-dashboard": 880,
    "ml-09-07-canary-rollback": 790,
}


PHRASES = {
    "data": "데이터(data)", "rows": "행", "row": "행", "tree": "트리(tree)",
    "average": "평균", "independent": "독립", "target": "목표", "targets": "목표",
    "prediction": "예측", "predictions": "예측", "residual": "잔차(residual)",
    "updated": "갱신", "base": "기준", "weak": "약한", "loss": "손실(loss)",
    "gain": "이득(gain)", "support": "지지도(support)", "count": "개수",
    "round": "단계(round)", "step": "단계", "selected": "선택", "choose": "선택",
    "left": "왼쪽", "right": "오른쪽", "parent": "부모", "child": "자식",
    "feature": "특징(feature)", "missing": "결측(missing)", "known": "관측",
    "original": "원본", "fixture": "저자 fixture", "actual": "실제", "value": "값",
    "continuous": "연속값", "points": "점", "bins": "bin", "boundary": "경계",
    "library": "라이브러리", "priority": "우선순위", "queue": "큐(queue)",
    "selection": "선택", "order": "순서", "level-wise": "level-wise 성장",
    "leaf-wise": "leaf-wise 성장", "small": "작은", "category": "범주(category)",
    "categories": "범주(category)", "numeric": "수치형", "set": "집합",
    "mean": "평균", "prefix": "접두사(prefix)", "current": "현재", "label": "라벨",
    "before": "이전", "after": "이후", "statistics": "통계", "boosting": "부스팅(boosting)",
    "combination": "조합", "combinations": "조합", "interaction": "상호작용",
    "sparse": "희소", "valid": "정상", "unknown": "미등록", "schema": "스키마(schema)",
    "train": "훈련(train)", "training": "훈련", "validation": "검증(validation)",
    "test": "테스트(test)", "best": "최고", "stop": "정지", "improved": "개선",
    "not improved": "미개선", "patience": "인내 횟수(patience)", "sealed": "봉인",
    "overfit": "과적합", "underfit": "과소적합", "latency": "지연(latency)",
    "batch": "배치(batch)", "realtime": "실시간", "budget": "한도(budget)",
    "accuracy": "정확도(accuracy)", "recall": "재현율(recall)", "precision": "정밀도(precision)",
    "observed": "관측 비율", "fraction": "비율", "predicted": "예측", "probability": "확률",
    "slice": "슬라이스(slice)", "complaint": "문의", "age": "연령", "model": "모델",
    "calibrator": "보정기(calibrator)", "threshold": "임곗값(threshold)", "version": "버전",
    "evidence": "증거", "chain": "사슬", "full bundle": "전체 bundle", "model file": "모델 파일",
    "observation": "관측", "planning gap": "계획 간격", "manifest": "manifest",
    "checksum": "checksum", "match": "일치", "mismatch": "불일치", "pre-label": "라벨 전",
    "label-ready": "라벨 준비", "promote": "승격", "rollback": "롤백(rollback)",
    "traffic": "트래픽", "gates": "게이트", "allowed": "허용", "forbidden": "금지",
    "input": "입력", "output": "출력", "result": "결과", "cost": "비용",
    "compute": "연산", "risk": "위험", "axis": "축", "rate": "비율",
    "churn": "이탈", "score": "점수", "scores": "점수", "field": "필드",
    "fields": "필드", "owner": "소유자", "source": "출처", "reason": "이유",
    "same": "같은", "each": "각", "learns": "학습", "where": "위치", "go": "이동",
    "chosen": "선택된", "route": "경로", "higher": "더 높은", "first": "첫 번째",
    "second": "두 번째", "third": "세 번째", "only": "만", "all": "모든",
    "allows": "허용", "blocked": "차단", "pending": "대기", "ready": "준비",
}


VISIBLE_OVERRIDES = {
    "same 4-row data, 3 trees": "같은 4행 데이터, 트리 3개",
    r"$\lambda=1$;  each split learns where NaN rows go":
        r"$\lambda=1$; 각 분할은 NaN 행의 이동 방향을 학습합니다",
}


SECTION_LABELS = {
    "residual-boosting": "잔차 부스팅",
    "xgboost-regularization-splits": "XGBoost 정규화와 분할",
    "lightgbm-leaf-wise": "LightGBM leaf-wise 성장",
    "catboost-categorical": "CatBoost 범주형 처리",
    "learning-rate-early-stopping": "학습률과 조기 종료",
    "gbdt-comparison-calibration": "GBDT 비교와 확률 보정",
    "churn-e2e-review": "이탈 예측 E2E 심의",
}


TITLE_OVERRIDES = {
    "UCI code → 문자 category → cat_features → validator":
        "UCI 코드 → 문자 범주 → cat_features → 검증기",
    "base model → calibrator → threshold → slice → approval":
        "기준 모델 → 보정기 → 임곗값 → 슬라이스 → 승인",
    "champion → shadow → canary → promote, 그리고 rollback":
        "champion → shadow → canary → 승격, 그리고 롤백",
    "data → complexity → sampling → rate → serving 사다리":
        "데이터 → 복잡도 → 표본 추출 → 비율 → 서빙 사다리",
    "improved → stale+1 → stop 상태 기계": "개선 → 미개선+1 → 정지 상태 기계",
    "left · right · parent · 비용 영수증": "왼쪽 · 오른쪽 · 부모 · 비용 영수증",
    "mean predicted 대 observed fraction": "평균 예측확률 대 관측 양성 비율",
    "month 1-9 관측 · 10-12 gap · month 12 label":
        "1~9개월 관측 · 10~12개월 계획 간격 · 12개월 라벨",
    "ordered statistics 레일과 ordered boosting 레일":
        "순서 통계 레일과 순서 부스팅 레일",
    "positive_so_far · count_so_far · CTR 영수증":
        "positive_so_far · count_so_far · CTR 영수증",
    "pre-label 운영 패널 대 label-ready 평가 패널":
        "라벨 도착 전 운영 패널 대 라벨 준비 후 평가 패널",
    "slice별 support · recall · FPR heatmap":
        "슬라이스별 지지도 · 재현율 · FPR 히트맵",
    "source row → 원본 값 → 변형 값 → 변형 이유":
        "출처 행 → 원본 값 → 변형 값 → 변형 이유",
    "validation × latency Pareto 판": "검증 성능 × 지연시간 Pareto 판",
    "높은 accuracy, 0인 recall": "높은 정확도, 0인 재현율",
    "원시 값 → bin support → churn rate": "원시 값 → bin 지지도 → 이탈률",
}


# Natural-language glue is translated while model names, API identifiers,
# formulas and variables remain as technical literals.
PHRASES.update({
    "a single": "단일", "action": "조치", "active": "활성", "add": "추가",
    "after": "이후", "already": "이미", "and": "및", "any": "모든",
    "as": "로 처리", "author-injected": "저자 주입", "available": "사용 가능",
    "baseline": "기준선", "below": "미달", "block": "차단", "bottom": "아래",
    "bucket": "버킷", "but": "하지만", "cannot be isolated": "분리할 수 없음",
    "cap": "상한", "change": "변경", "changed": "변경된", "climb up": "위로 이동",
    "code": "코드", "compared": "비교함", "compare": "비교", "complexity": "복잡도",
    "correction": "보정량", "counted": "포함", "counter": "누적기",
    "cumulative": "누적", "cut": "경계", "deep": "깊은", "default": "기본",
    "delayed": "지연", "design": "설계", "different": "다른", "distance": "거리",
    "equal-width": "동일 너비", "equals": "일치함", "error": "오류",
    "evaluation": "평가", "every": "모든", "excluded": "제외", "expand": "확장",
    "false": "잘못된", "final": "최종", "first": "첫 번째", "fits": "적합",
    "floor": "하한", "fold": "폴드", "for": "용", "forward": "전진",
    "frozen": "동결됨", "full": "전체", "future": "미래", "gap": "격차",
    "gets": "받음", "half": "절반", "hatch": "빗금", "hatched": "빗금 표시",
    "high": "높음", "hides": "가림", "injected": "주입된", "initial": "초기값",
    "inside": "내부", "investigate": "조사", "is": "은", "join": "연결",
    "keep": "보존", "kept": "유지", "labels": "라벨", "ledger": "원장",
    "low": "낮음", "lost": "유실", "many": "많은", "map": "매핑",
    "mapping": "매핑", "margins": "주효과", "mature": "확정", "matured": "확정됨",
    "max": "최대", "metric": "지표", "mid": "중간", "mirror": "미러링",
    "months": "개월", "new product": "신규 상품", "no rule": "규칙 없음",
    "node": "노드", "nodes": "노드", "not": "아님", "now": "이제",
    "observed fraction": "관측 양성 비율", "of": "중", "official": "공식",
    "ok": "정상", "on": "에서", "once": "한 번", "open": "열기",
    "operational": "운영", "orderable": "순서화 가능", "outcome": "결과",
    "over": "초과", "overestimate": "과대평가", "pass": "통과", "past": "지난",
    "pick": "선택", "picks": "선택", "plan": "계획", "point": "점",
    "pool": "풀", "pooled": "전체", "positive": "양성", "possible": "가능한",
    "pred": "예측", "predicted": "예측", "previous": "이전", "prior": "사전값",
    "promoted": "승격됨", "raw": "원시", "ready": "준비", "real": "실제",
    "receipt": "영수증", "ref": "기준", "regularization": "정규화",
    "regresses": "회귀함", "retention offer": "유지 제안", "return": "돌아가기",
    "roll back": "되돌리기", "route": "경로", "routed": "라우팅됨",
    "sample": "표본", "sampling": "표본 추출", "second": "두 번째",
    "seconds": "초", "self": "자기", "serves": "서빙함", "seven": "일곱",
    "shorter": "더 짧은", "shows": "나타냄", "signal": "신호", "silent": "조용한",
    "single": "단일", "skip it": "건너뛰기", "slight": "약간", "small": "작은",
    "source": "출처", "split candidate": "분할 후보", "stable": "안정적",
    "state": "상태", "stay": "유지", "stays": "유지됨", "still": "아직",
    "stop": "정지", "store": "저장", "string": "문자열", "subtract": "빼기",
    "subset": "부분집합", "subsets": "부분집합", "sum": "합", "tariff": "요금제",
    "the": "해당", "time": "시간", "tiny": "매우 작은", "to": "으로",
    "top": "위", "transformed": "변형된", "tune": "조정", "unchanged": "변경 없음",
    "unseen": "미등록", "update": "갱신", "uses": "사용", "values": "값",
    "variance": "분산", "very": "매우", "violation": "위반", "vocabulary": "어휘",
    "weights": "가중치", "window": "구간", "with": "포함", "within": "이내",
    "yet": "아직", "your": "사용자",
})

PHRASES.update({
    "above it": "위의 행", "between": "사이", "can split": "분할 가능",
    "computed": "계산됨", "early stopping": "조기 종료", "enters": "들어감",
    "implies": "암시", "in": "내", "leaves": "leaf", "live": "실시간",
    "more": "더 많은", "no-regularization": "정규화 없음", "one": "하나의",
    "out": "출력", "sees": "사용", "steps": "보폭", "their": "해당",
    "versioned": "버전이 지정된",
})

PHRASES.update({
    "aggregates": "집계", "appear": "나타남", "approval": "승인",
    "approved": "승인된", "at": "시점", "budgets": "예산", "build": "생성",
    "cat": "범주", "cells": "셀", "channel": "채널", "depth": "깊이",
    "disagrees": "불일치", "do": "실행", "empty": "빈", "evaluate": "평가",
    "fails": "실패", "features": "특징", "forecast": "예측", "gate": "게이트",
    "generalize": "일반화", "group": "집단", "its": "해당", "path": "경로",
    "per": "당", "promotion": "승격", "rare": "희소", "rule": "규칙",
    "speed": "속도", "ranking": "순위",
})

PHRASES.update({
    "again": "다시", "fail": "실패", "fix": "수정", "if": "만약",
    "level": "수준", "no": "없음", "part": "부분",
    "possible splits": "가능한 분할", "pre-split": "분할 전",
    "prob shift": "확률 이동", "rail": "레일", "range": "범위",
    "reproducible": "재현 가능한", "seconds of use": "사용 시간",
    "serving": "서빙", "tariff plan": "요금제", "use": "사용",
    "violations": "위반",
})

PHRASES.update({
    "ch-only": "채널만", "leaf-wise": "리프 우선 성장",
    "level-wise": "수준별 성장", "prefix-trained": "접두사 학습",
    "serving request": "서빙 요청", "vs": "대비",
})

POST_OVERRIDES = {
    "24 원시 값 에서 a log 초 축": "초 단위 로그 축의 원시 값 24개",
    "2nd-순서": "두 번째 순서",
    "가능한 분할: ordered thresholds (2)": "가능한 분할: 순서 임곗값 2개",
    "[blue]기준 [orange]실시간": "[파랑]기준 [주황]실시간",
    "cat 매핑": "범주 매핑", "cat 지지도": "범주 지지도",
    "exact view: 모든 격차 사이 점 은 a 분할 후보":
        "정확 방식: 모든 점 사이가 분할 후보입니다",
    "incident: 이유 + 시간 + cohort + bundle": "장애: 이유 + 시간 + cohort + bundle",
    "manifest checksum disagrees 포함 해당 모델 checksum":
        "manifest checksum이 모델 checksum과 다릅니다",
    "manifest checksum 일치함 해당 모델 checksum":
        "manifest checksum이 모델 checksum과 같습니다",
    "own y 아님 내 모델": "자기 y는 모델에 포함되지 않음",
    "own y 차단": "자기 y 차단", "own y=1 내부 풀": "자기 y=1이 풀에 포함됨",
    "serving request": "서빙 요청", "retrigger:": "재실행 조건:",
    "서빙 request": "서빙 요청", "내  :": "입력:", "내 :": "입력:",
    "split / leak /": "분할 / 누수 /", "val curve": "검증 곡선",
    "점 size": "점 크기", "거리 암시 순서": "거리가 순서를 암시함",
    "공식 설계 contract, 아님 a speed ranking":
        "공식 설계 계약이며 속도 순위가 아닙니다",
    "관측 개월 1-9 | 계획 간격 10-12 | 이탈 at month 12":
        "1~9개월 관측 | 10~12개월 계획 간격 | 12개월 이탈",
    "기술 값 — BAGGING": "배깅", "기술 값 — [ GEAR ]": "[기어]",
    "기술 값 — [ LOCK ]": "[잠금]", "기술 값 — [SWITCH]": "[스위치]",
    "기술 값 — [locked]": "[잠김]", "기술 값 — act +": "실제 +",
    "기술 값 — act -": "실제 -", "기술 값 — agent": "에이전트",
    "기술 값 — approval": "승인",
    "기술 값 — approved 1-9 features": "승인된 1~9개월 특징",
    "기술 값 — calibration curve": "보정 곡선",
    "기술 값 — confusion (thr 0.5)": "혼동행렬(임곗값 0.5)",
    "기술 값 — encoding": "인코딩",
    "기술 값 — gradient updates": "gradient 갱신",
    "기술 값 — ordered boost": "순서 부스팅",
    "기술 값 — ordered stats": "순서 통계",
    "기술 값 — response v5": "응답 v5",
    "단일 모델 파일 은 만 하나의 노드 중 일곱":
        "단일 모델 파일은 일곱 구성 노드 중 하나일 뿐입니다",
    "단일 특징(feature): 요금제-만 및 channel-만 주효과, 모든 높음 지지도":
        "단일 특징: 요금제와 채널의 주효과는 모두 지지도가 높습니다",
    "더 짧은 보폭: 더 많은 rounds": "짧은 보폭: 더 많은 단계",
    "매우 작은 보폭: 많은 rounds": "매우 작은 보폭: 많은 단계",
    "모든 부분집합 분할 가능": "모든 부분집합을 분할할 수 있음",
    "상태: 결측(missing) 매핑 -- artifact 유실, 서빙함 a 다른 범주(category)":
        "상태: 결측 매핑 — artifact가 유실되어 다른 범주로 서빙함",
    "상태: 미등록 입력 -- 코드 아님 내 어휘, 라우팅됨 으로 기본":
        "상태: 미등록 입력 — 코드가 어휘에 없어 기본 경로로 라우팅됨",
    "상태: 접두사(prefix) 만 -- 각 행 사용 만 해당 행 위의 행":
        "상태: 접두사만 — 각 행은 자기보다 앞선 행만 사용함",
    "상태: 정상 입력 -- 코드 내 어휘, 라우팅됨 으로 해당 모델":
        "상태: 정상 입력 — 코드가 어휘에 있어 모델로 라우팅됨",
    "약간 초과-forecast 에서 해당 bin": "해당 bin에서 약간 과대예측",
    "유지됨 로 처리 strings": "문자열로 유지됨",
    "작은 n -> do 아님 generalize": "작은 n → 일반화 금지",
    "전진 promotion path; canary 라벨 아직 대기":
        "전진 승격 경로, canary 라벨은 아직 대기",
    "점수 gate fails -> 돌아가기 으로 해당 이전 bundle":
        "점수 게이트 실패 → 이전 bundle로 돌아가기",
    "조치: build 개월 1-9 aggregates": "조치: 1~9개월 집계 생성",
    "조치: 연결 라벨 at month 12 용 지연 eval":
        "조치: 12개월 라벨을 연결해 지연 평가",
    "조합: 요금제 x channel -- 상호작용 나타냄, 하지만 rare cells appear":
        "조합: 요금제 × 채널 — 상호작용이 나타나지만 희소 셀이 생깁니다",
    "지지도(support) < 5 = 빗금 표시, 아님 승격됨 으로 a rule":
        "지지도 < 5 = 빗금 표시, 규칙으로 승격하지 않음",
    "현재 라벨 들어감 해당 누적기 만 이후 its CTR 은 계산됨":
        "현재 라벨은 CTR 계산을 마친 뒤 누적기에 들어갑니다",
    "확장 depth level": "깊이 수준 확장",
    "훈련(train)=GEAR 검증(validation)=SWITCH 테스트(test)=LOCK | evaluate 테스트(test) 한 번":
        "훈련=기어, 검증=스위치, 테스트=잠금 | 테스트는 한 번만 평가",
    "비교 모든 현재 leaf, split 해당 최대-이득(gain) leaf":
        "모든 현재 leaf를 비교해 최대 gain leaf를 분할",
}


LABELS = {
    "round 1": "1단계", "round 2": "2단계", "round 3": "3단계",
    "parent": "부모", "left": "왼쪽", "right": "오른쪽", "gain": "이득",
    "bin support": "bin 지지도", "churn rate": "이탈률", "row 1": "1행",
    "row 2": "2행", "row 3": "3행", "ordered statistics": "순서 통계",
    "ordered boosting": "순서 부스팅", "valid": "정상", "unknown": "미등록",
    "missing": "결측", "best round": "최고 단계", "stop round": "정지 단계",
    "improved": "개선", "not improved": "미개선", "stop": "정지",
    "train": "훈련", "validation": "검증", "test": "테스트", "overfit": "과적합",
    "latency": "지연", "underfit": "과소적합", "batch": "배치", "realtime": "실시간",
    "data 축": "데이터 축", "compute 축": "연산 축", "risk 축": "위험 축",
    "bin low": "낮은 확률 bin", "bin mid": "중간 확률 bin", "bin high": "높은 확률 bin",
    "age slice": "연령 슬라이스", "complaint slice": "문의 슬라이스", "model": "모델",
    "calibrator": "보정기", "threshold": "임곗값", "slice": "슬라이스",
    "model file": "모델 파일", "full bundle": "전체 bundle", "threshold change": "임곗값 변경",
    "gap": "계획 간격", "label": "라벨", "match": "일치", "mismatch": "불일치",
    "pre-label": "라벨 전", "label-ready": "라벨 준비", "promote": "승격", "rollback": "롤백",
}


def ko_label(label: str) -> str:
    return LABELS.get(label, label.replace("round ", "단계 "))


def translate(value) -> str:
    s = str(value)
    if re.search(r"[A-Za-z]", s):
        source_strings_en.add(s)
    if s in TITLE_OVERRIDES:
        return TITLE_OVERRIDES[s]
    if s in VISIBLE_OVERRIDES:
        return VISIBLE_OVERRIDES[s]
    if not re.search(r"[A-Za-z]", s):
        return s
    if re.fullmatch(r"\$.*\$", s) or re.fullmatch(r"[-+]?\d+(?:\.\d+)?", s):
        return s
    math_parts: list[str] = []

    def protect_math(match: re.Match) -> str:
        math_parts.append(match.group(0))
        return f"__MATH_{len(math_parts) - 1}__"

    out = re.sub(r"\$[^$]+\$", protect_math, s)
    for en, ko in sorted(PHRASES.items(), key=lambda item: len(item[0]), reverse=True):
        out = re.sub(
            rf"(?<![A-Za-z0-9_]){re.escape(en)}(?![A-Za-z0-9_])",
            ko,
            out,
            flags=re.I,
        )
    for index, math_text in enumerate(math_parts):
        out = out.replace(f"__MATH_{index}__", math_text)
    for mixed, korean in sorted(POST_OVERRIDES.items(), key=lambda item: len(item[0]), reverse=True):
        out = out.replace(mixed, korean)
    if not re.search(r"[가-힣]", out) and re.search(r"[A-Za-z]{3,}", out):
        out = "기술 값 — " + out
    for mixed, korean in sorted(POST_OVERRIDES.items(), key=lambda item: len(item[0]), reverse=True):
        out = out.replace(mixed, korean)
    return out


current_item = None
captured: dict[str, str] = {}
source_strings_en: set[str] = set()


def patched_text(ax, x, y, s, size=20, color=legacy.INK, ha="center", va="center",
                 weight="bold", mono=False, italic=False, z=4):
    return ax.text(x, y, translate(s), ha=ha, va=va, fontsize=size, color=color,
                   fontweight=weight, zorder=z, family=FONT,
                   style="italic" if italic else "normal")


def patched_title(ax, _s, sub=None):
    ax.text(legacy.W / 2, legacy.H - 5.5, translate(current_item["title"]), ha="center", va="center",
            fontsize=25, color=legacy.INK, fontweight="bold", zorder=5, family=FONT)
    if sub:
        ax.text(legacy.W / 2, legacy.H - 11.5, translate(sub), ha="center", va="center",
                fontsize=15, color=legacy.MUTED, fontweight="normal", zorder=5, family=FONT)


def patched_caption(ax, _s, color=legacy.INK):
    caption_text = f"상태를 바꾸며 {translate(current_item['title'])}의 판단 차이를 확인합니다."
    if current_item["id"] == "ml-09-01-residual-bars" and "MSE" in _s:
        caption_text = "갱신 뒤 제곱오차가 줄어듭니다: MSE 7.25 → 3.25"
    ax.text(legacy.W / 2, 3.6, caption_text,
            ha="center", va="center", fontsize=14, color=color, fontweight="bold",
            zorder=5, family=FONT)


def patched_save(fig, viz_id, state):
    buf = io.StringIO()
    fig.savefig(buf, format="svg", transparent=True, metadata={"Date": None})
    legacy.plt.close(fig)
    raw = buf.getvalue()
    for old, new in {
        "#eef1f5": "#f7f6f3", "#1f77b4": "#2a6fdb", "#ff7f0e": "#e07b16",
        "#2ca02c": "#2a9d8f", "#d62728": "#eb5757", "#9467bd": "#7a4fd0",
        "#b23b3b": "#eb5757",
    }.items():
        raw = re.sub(re.escape(old), new, raw, flags=re.I)
    svg = _clean(raw, state).replace("rollback on regress", "회귀 시 롤백")
    description_id = f"{current_item['id']}-{state}-description"
    svg = svg.replace(
        "<svg ",
        f'<svg role="img" aria-label="{html.escape(translate(current_item["title"]))} — {html.escape(translate(ko_label(state)))}" '
        f'aria-describedby="{html.escape(description_id)}" focusable="false" ',
        1,
    )
    captured[state] = svg


legacy.text = patched_text
legacy.title = patched_title
legacy.caption = patched_caption
legacy.save = patched_save


def split_story(story: str) -> tuple[str, str, str]:
    """Return the three authored causal parts without rewriting learner prose."""
    match = re.fullmatch(
        r"원인: (.+?)입니다\. 화면: (.+?) 표시됩니다\. 판단: (.+?) 확인할 수 있습니다\.",
        story,
    )
    if not match:
        raise RuntimeError(f"state story does not match the authored 3-part contract: {story}")
    return match.groups()


def mobile_receipt(state: str) -> str:
    """Readable narrow-layout evidence for the staged G/H gain receipt."""
    rows = {
        "left": [
            ("왼쪽 L 점수", "36 ÷ 6", "+6.0000", False),
        ],
        "right": [
            ("왼쪽 L 점수", "36 ÷ 6", "+6.0000", False),
            ("오른쪽 R 점수", "4 ÷ 5", "+0.8000", False),
        ],
        "parent": [
            ("왼쪽 L 점수", "36 ÷ 6", "+6.0000", False),
            ("오른쪽 R 점수", "4 ÷ 5", "+0.8000", False),
            ("부모 P 점수 차감", "16 ÷ 9", "−1.7778", False),
            ("자식 합 − 부모", "6.0000 + 0.8000 − 1.7778", "5.0222", True),
        ],
        "final": [
            ("왼쪽 L 점수", "36 ÷ 6", "+6.0000", False),
            ("오른쪽 R 점수", "4 ÷ 5", "+0.8000", False),
            ("부모 P 점수 차감", "16 ÷ 9", "−1.7778", False),
            ("자식 합 − 부모", "6.0000 + 0.8000 − 1.7778", "5.0222", False),
            ("절반 반영", "5.0222 × 1/2", "2.5111", False),
            ("분할 비용 차감", "2.5111 − 0.5000", "2.0111", True),
        ],
    }[state]
    rendered_rows = "".join(
        '<div class="receipt-row{}"><span class="receipt-label">{}</span>'
        '<span class="receipt-expression">{}</span><strong>{}</strong></div>'.format(
            " receipt-total" if total else "",
            html.escape(label),
            html.escape(expression),
            html.escape(value),
        )
        for label, expression, value, total in rows
    )
    return (
        '<section class="mobile-receipt" aria-label="현재 상태의 분할 이득 계산 영수증">'
        '<h2>현재 상태의 계산 영수증</h2>'
        '<p class="receipt-formula"><math display="inline"><mi>s</mi><mo>(</mo><mi>G</mi><mo>,</mo>'
        '<mi>H</mi><mo>)</mo><mo>=</mo><mfrac><msup><mi>G</mi><mn>2</mn></msup>'
        '<mrow><mi>H</mi><mo>+</mo><mi>λ</mi></mrow></mfrac></math><span>λ = 2</span></p>'
        '<p class="receipt-weights"><span>leaf 가중치</span><strong>w_L = 1.0000</strong>'
        '<strong>w_R = −0.4000</strong></p>'
        f'<div class="receipt-rows">{rendered_rows}</div></section>'
    )


def _tag_name(element: ET.Element) -> str:
    return element.tag.rsplit("}", 1)[-1]


def _svg_text(element: ET.Element) -> str:
    text_nodes = [node for node in element.iter() if _tag_name(node) == "text"]
    if not text_nodes:
        return ""
    node = text_nodes[0]
    spans = [child for child in node.iter() if _tag_name(child) == "tspan"]
    if not spans:
        return " ".join("".join(node.itertext()).split())
    ordered = sorted(
        enumerate(spans),
        key=lambda pair: (float(pair[1].attrib.get("x", 0)), pair[0]),
    )
    value = "".join("".join(span.itertext()) for _, span in ordered)
    value = re.sub(r",\s*", ", ", value)
    return " ".join(value.split())


def _svg_position(element: ET.Element) -> tuple[float, float]:
    for node in element.iter():
        if _tag_name(node) == "text" and "x" in node.attrib and "y" in node.attrib:
            return float(node.attrib["x"]), float(node.attrib["y"])
    for node in element.iter():
        match = re.search(
            r"translate\(([-\d.]+)(?:[ ,]+)([-\d.]+)\)",
            node.attrib.get("transform", ""),
        )
        if match:
            return float(match.group(1)), float(match.group(2))
    return 0.0, 0.0


EVIDENCE_NUMBER = re.compile(r"(?<![A-Za-z])[+−-]?\d+(?:\.\d+)?(?:%|ms|k)?")
EVIDENCE_KEYWORD = re.compile(
    r"gain|이득|MSE|Σ|G|H|support|지지도|recall|FPR|PSI|accuracy|정확도|"
    r"latency|지연|prob|확률|CTR|best|최고|stop|정지|stale|loss|손실|"
    r"score|점수|round|단계|bin|leaf|tree|행|n=",
    re.I,
)


def mobile_evidence_board(svg: str, title: str, lead_items: tuple[str, ...] = ()) -> str:
    """Reflow meaningful SVG rows without flattening the screen into a text dump."""
    root = ET.fromstring(svg)
    parents = {child: parent for parent in root.iter() for child in parent}
    entries = []
    for group in root.iter():
        group_id = group.attrib.get("id", "")
        if not re.search(r"-text_\d+$", group_id):
            continue
        ancestor = group
        ancestor_ids = []
        while ancestor in parents:
            ancestor = parents[ancestor]
            ancestor_ids.append(ancestor.attrib.get("id", ""))
        if any("-xtick_" in value or "-ytick_" in value for value in ancestor_ids):
            continue
        text = _svg_text(group)
        if not text or text == title or text.startswith("상태를 바꾸며"):
            continue
        x, y = _svg_position(group)
        style = " ".join(
            " ".join(node.attrib.values()) for node in group.iter()
        )
        numeric = bool(EVIDENCE_NUMBER.search(text))
        critical = numeric and bool(
            re.search(r"\d+\.\d{2,}", text)
            or EVIDENCE_KEYWORD.search(text)
            or "var(--viz-accent)" in style
            or "var(--viz-primary)" in style
            or "var(--viz-orange)" in style
        )
        entries.append({
            "id": group_id,
            "text": text,
            "x": x,
            "y": y,
            "critical": critical,
        })
    critical = sorted((entry for entry in entries if entry["critical"]), key=lambda e: (e["y"], e["x"]))
    if not critical:
        return ""
    row_centers: list[list[float]] = []
    for entry in critical:
        if not row_centers or abs(entry["y"] - sum(row_centers[-1]) / len(row_centers[-1])) > 18:
            row_centers.append([entry["y"]])
        else:
            row_centers[-1].append(entry["y"])
    rows = []
    used = set()
    for center_values in row_centers:
        center = sum(center_values) / len(center_values)
        row_entries = [
            entry for entry in entries
            if entry["id"] not in used and abs(entry["y"] - center) <= 18
        ]
        for entry in row_entries:
            used.add(entry["id"])
        row_entries.sort(key=lambda entry: (entry["x"], entry["y"]))
        clusters = []
        for entry in row_entries:
            if not clusters or abs(entry["x"] - sum(value["x"] for value in clusters[-1]) / len(clusters[-1])) > 95:
                clusters.append([entry])
            else:
                clusters[-1].append(entry)
        items = []
        for cluster in clusters:
            ordered = sorted(cluster, key=lambda entry: (entry["y"], entry["x"]))
            texts = []
            for entry in ordered:
                if entry["text"] not in texts:
                    texts.append(entry["text"])
            combined = " · ".join(texts)
            combined = {
                "1 big 단계 lands 에서 F*": "큰 보폭 한 번으로 F*에 도달합니다",
            }.get(combined, combined)
            items.append(f'<span class="evidence-item">{html.escape(combined)}</span>')
        if items:
            rows.append("".join(items))
    lead = ""
    if lead_items:
        lead = (
            '<div class="evidence-row evidence-context"><span class="evidence-row-key">선택 근거</span>'
            '<div class="evidence-items">'
            + "".join(
                f'<span class="evidence-item">{html.escape(item)}</span>'
                for item in lead_items
            )
            + '</div></div>'
        )
    rendered = lead + "".join(
        f'<div class="evidence-row"><span class="evidence-row-key">화면 행 {index}</span>'
        f'<div class="evidence-items">{items}</div></div>'
        for index, items in enumerate(rows, 1)
    )
    return (
        '<section class="mobile-evidence-board" aria-label="현재 상태 SVG의 화면 근거판">'
        '<h3>현재 화면 근거판</h3>'
        '<p class="evidence-order">화면은 위에서 아래로, 같은 행은 왼쪽에서 오른쪽 순서로 읽습니다.</p>'
        f'{rendered}</section>'
    )


def mobile_flow(item: dict, state: dict, story: str, svg: str) -> str:
    cause, screen, judgment = split_story(story)
    extra = mobile_receipt(state["id"]) if item["id"] == "ml-09-02-gh-receipt" else ""
    lead_items: tuple[str, ...] = ()
    if item["id"] == "ml-09-01-bagging-vs-boosting":
        lead_items = (
            f'현재 {translate(ko_label(state["label"]))}',
            '부스팅 사슬 F0 → r1/+ηh1 → F1 → r2/+ηh2 → F2 → r3/+ηh3 → F3',
        )
    elif item["id"] == "ml-09-01-function-space-step":
        eta = state["id"].removeprefix("eta-")
        lead_items = (
            f'학습률 η = {eta}',
            '함수 경로 F0 → F1 → F2 → F3',
        )
    evidence = "" if extra else mobile_evidence_board(
        svg, translate(item["title"]), lead_items)
    label = translate(ko_label(state["label"]))
    flow_class = "mobile-flow has-evidence" if evidence else "mobile-flow"
    return (
        f'<div class="{flow_class}">'
        f'<p class="mobile-state">현재 상태 · <strong>{html.escape(label)}</strong></p>'
        '<div class="mobile-sequence" aria-label="조건에서 비교 판단까지의 읽기 순서">'
        f'<div class="mobile-step"><span class="mobile-key">1 · 조건</span><p>{html.escape(cause)}입니다.</p></div>'
        f'<div class="mobile-step"><span class="mobile-key">2 · 화면 근거</span><p>{html.escape(screen)} 표시됩니다.</p>{evidence}</div>'
        f'<div class="mobile-step mobile-decision"><span class="mobile-key">3 · 비교 판단</span><p>{html.escape(judgment)} 확인할 수 있습니다.</p></div>'
        f'</div>{extra}</div>'
    )


def emit(item: dict) -> None:
    states = item["frames"]["states"]
    default = item["frames"]["default_state"]
    missing = {state["id"] for state in states} - set(captured)
    if missing:
        raise RuntimeError(f"{item['id']}: missing states {sorted(missing)}")
    buttons = []
    frames = []
    stories = STATE_STORIES[item["id"]]
    display_title = translate(item["title"])
    expected_states = {state["id"] for state in states}
    if set(stories) != expected_states:
        raise RuntimeError(
            f"{item['id']}: story states differ: "
            f"missing={sorted(expected_states - set(stories))}, extra={sorted(set(stories) - expected_states)}"
        )
    en_state = []
    for state in states:
        sid = state["id"]
        label_en = state["label"]
        label = translate(ko_label(label_en))
        description_id = f"{item['id']}-{sid}-description"
        pressed = "true" if sid == default else "false"
        buttons.append(
            f'<button type="button" data-s="{html.escape(sid)}" data-en="{html.escape(label_en)}" '
            f'aria-pressed="{pressed}" aria-describedby="{html.escape(description_id)}">'
            f'{html.escape(label)}</button>'
        )
        frames.append(f'<div class="frame{" on" if sid == default else ""}" data-s="{html.escape(sid)}">{captured[sid]}</div>')
        en_state.append({"id": sid, "label_en": label_en, "alt_en": state["alt"]})
    math = copy.deepcopy(MATH_SPECS[item["id"]])
    descriptions = []
    for state in states:
        sid = state["id"]
        description_id = f"{item['id']}-{sid}-description"
        story = translate(stories[sid])
        descriptions.append(
            f'<div class="state-description{" on" if sid == default else ""}" '
            f'id="{html.escape(description_id)}" data-s="{html.escape(sid)}"'
            f'{"" if sid == default else " hidden"}>'
            f'<p class="desktop-story">{html.escape(story)}</p>'
            f'{mobile_flow(item, state, story, captured[sid])}</div>'
        )
    english = {
        "title_en": item["title"],
        "section_en": item["bound_section"],
        "states": en_state,
        "learner_strings_en": sorted(source_strings_en),
        "legacy_source": item["frames"]["source"],
    }
    math_equivalent = ""
    if math["kind"] == "numeric":
        claim = math["claims"][0]
        math_equivalent = (
            '<p class="math-equivalent" aria-label="수식과 수치의 텍스트 표현">'
            f'<strong>수치 확인</strong> — {html.escape(translate(claim["shown_as"]))}을 fixture에서 '
            f'다시 계산한 기준값은 {html.escape(str(claim["value"]))}입니다.</p>'
        )
    doc = [
        '<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"/>',
        '<meta name="viewport" content="width=device-width,initial-scale=1"/>',
        f'<title>{html.escape(display_title)}</title>',
        '<!-- DESIGN v3.1 migration: unchanged legacy fixture/state set; deterministic inline SVG. -->',
        '<style>', _tokens_root(), _CSS,
        '.stage{min-width:0;max-width:100%}',
        '.frame{display:none;min-width:0;width:100%;max-width:100%;box-sizing:border-box}.frame.on{display:block}',
        '.frame svg{width:100%;max-width:100%;height:auto}',
        'h1,.steps button,.state-description,.math-equivalent{overflow-wrap:anywhere;word-break:normal}',
        '.steps button{min-width:0;max-width:100%;white-space:normal;text-align:center}',
        '.state-description{display:none}.state-description.on{display:block}',
        '.desktop-story{margin:0}.mobile-flow{display:none}',
        '.mobile-state{margin:0 0 10px;font-size:14px;line-height:1.45;color:var(--viz-ink)}',
        '.mobile-sequence{display:grid;gap:9px;counter-reset:mobile-step}',
        '.mobile-step{position:relative;border:1px solid var(--viz-hairline);border-left:3px solid var(--viz-primary);border-radius:var(--viz-radius-panel);padding:9px 10px;background:var(--viz-paper)}',
        '.mobile-step+.mobile-step::before{content:"↓";position:absolute;top:-18px;left:11px;color:var(--viz-muted);font-size:13px;font-weight:900}',
        '.mobile-key{display:block;font-size:12px;line-height:1.35;font-weight:800;color:var(--viz-primary);margin-bottom:4px}',
        '.mobile-step p{margin:0;font-size:13px;line-height:1.55;color:var(--viz-ink)}',
        '.mobile-decision{border-left-color:var(--viz-accent);background:var(--viz-cream)}',
        '.mobile-decision .mobile-key{color:var(--viz-accent)}',
        '.mobile-receipt{margin-top:12px;border:1px solid var(--viz-ink);border-radius:var(--viz-radius-panel);padding:10px;background:var(--viz-paper)}',
        '.mobile-receipt h2{font-size:14px;line-height:1.4;margin:0 0 7px}',
        '.receipt-formula{display:flex;align-items:center;justify-content:space-between;gap:8px;flex-wrap:wrap;margin:0 0 8px;padding:7px 8px;background:var(--viz-cream);font-size:13px;line-height:1.45}',
        '.receipt-formula math{font-size:14px}.receipt-formula span{font-weight:800;font-variant-numeric:tabular-nums}',
        '.receipt-weights{display:flex;gap:6px 10px;flex-wrap:wrap;margin:0 0 7px;font-size:12px;line-height:1.4;font-variant-numeric:tabular-nums}.receipt-weights span{width:100%;font-weight:800;color:var(--viz-muted)}.receipt-weights strong{font-size:13px}',
        '.receipt-rows{display:grid}.receipt-row{display:grid;grid-template-columns:minmax(0,1fr) auto;grid-template-rows:auto auto;column-gap:8px;row-gap:1px;padding:5px 2px;border-top:1px solid var(--viz-hairline);font-size:13px;line-height:1.35;font-variant-numeric:tabular-nums}',
        '.receipt-row:first-child{border-top:0}.receipt-label{grid-column:1;grid-row:1;font-weight:800}.receipt-expression{grid-column:1;grid-row:2;color:var(--viz-muted);font-size:12px;overflow-wrap:anywhere}.receipt-row strong{grid-column:2;grid-row:1/3;align-self:center;font-size:14px;text-align:right}',
        '.receipt-total{border-top-color:var(--viz-ink);color:var(--viz-accent)}',
        '.mobile-evidence-board{margin-top:7px;border-top:1px solid var(--viz-hairline);padding-top:6px}',
        '.mobile-evidence-board h3{font-size:13px;line-height:1.4;margin:0 0 3px}',
        '.evidence-order{font-size:12px!important;line-height:1.35!important;color:var(--viz-muted)!important;margin:0 0 5px!important}',
        '.evidence-row{display:grid;grid-template-columns:54px minmax(0,1fr);gap:6px;border-top:1px solid var(--viz-hairline);padding:3px 0}.evidence-row:first-of-type{border-top:0}',
        '.evidence-row-key{display:block;font-size:12px;line-height:1.35;font-weight:800;color:var(--viz-muted)}',
        '.evidence-items{display:block;min-width:0;font-size:12px;line-height:1.4;overflow-wrap:anywhere;font-variant-numeric:tabular-nums}',
        '.evidence-item{display:inline;font-size:12px;line-height:1.4}.evidence-item+.evidence-item::before{content:" · ";color:var(--viz-muted)}',
        '.has-evidence .mobile-state{margin-bottom:5px;font-size:12px;line-height:1.35}',
        '.has-evidence .mobile-sequence{gap:4px}',
        '.has-evidence .mobile-step{padding:5px 7px}',
        '.has-evidence .mobile-step+.mobile-step::before{display:none}',
        '.has-evidence .mobile-step:not(:nth-child(2)){display:grid;grid-template-columns:70px minmax(0,1fr);gap:5px}',
        '.has-evidence .mobile-key{margin-bottom:2px}',
        '.has-evidence .mobile-step:not(:nth-child(2)) .mobile-key{margin:0}',
        '.has-evidence .mobile-step p{font-size:12px;line-height:1.4}',
        '.has-evidence .mobile-evidence-board{margin-top:4px;padding-top:4px}',
        '.has-evidence .mobile-evidence-board h3{margin-bottom:1px}',
        '.has-evidence .evidence-order{margin-bottom:3px!important}',
        '.math-equivalent{border-left:3px solid var(--viz-primary);padding:8px 10px;margin:10px 0;color:var(--viz-muted);font-size:13px;line-height:1.65}',
        '@media(max-width:510px){.stage{display:none}.desktop-story{display:none}.mobile-flow{display:block}.note{margin-top:0}.receipt-asset .math-equivalent{display:none}}',
        '@media(max-width:260px){body{padding-inline:10px}.steps{gap:6px}.steps button{padding:6px 9px}.has-evidence .evidence-row{display:block}.has-evidence .evidence-row-key{display:inline;margin-right:6px}.has-evidence .evidence-items{display:inline}}',
        f'</style></head><body{" class=\"receipt-asset\"" if item["id"] == "ml-09-02-gh-receipt" else ""}>',
        f'<p class="kicker">{html.escape(SECTION_LABELS[item["bound_section"]])}</p>',
        f'<h1>{html.escape(display_title)}</h1>',
        f'<div class="steps" role="group" aria-label="{html.escape(display_title)} 상태 선택">{"".join(buttons)}</div>',
        f'<div class="stage" role="region" aria-label="{html.escape(display_title)} 시각자료">{"".join(frames)}</div>',
        f'<div class="note" id="state-descriptions" aria-live="polite">{"".join(descriptions)}</div>',
        math_equivalent,
        '<script type="application/json" id="viz-language-en">' + json.dumps(english, ensure_ascii=False) + '</script>',
        '<script type="application/json" id="viz-math">' + json.dumps(math, ensure_ascii=False) + '</script>',
        *(('<script id="viz-math-js">' + VIZMATH_JS + '</script>',) if math["kind"] == "numeric" else ()),
        '<script>(function(){var bs=document.querySelectorAll(".steps button"),fs=document.querySelectorAll(".frame"),ds=document.querySelectorAll(".state-description");bs.forEach(function(b){b.onclick=function(){bs.forEach(function(o){o.setAttribute("aria-pressed",o===b?"true":"false");});fs.forEach(function(f){f.classList.toggle("on",f.dataset.s===b.dataset.s);});ds.forEach(function(d){var active=d.dataset.s===b.dataset.s;d.classList.toggle("on",active);d.hidden=!active;});};});})();</script>',
        '</body></html>',
    ]
    rendered = "\n".join(line.rstrip() for line in "\n".join(doc).splitlines()) + "\n"
    (VIZ_DIR / f"{item['id']}.html").write_text(rendered, encoding="utf-8")


if not LEGACY.exists():
    original = json.loads(INDEX.read_text(encoding="utf-8"))
    LEGACY.write_text(json.dumps(original, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
legacy_index = json.loads(LEGACY.read_text(encoding="utf-8"))
assert len(legacy_index["items"]) == 35
assert set(MATH_SPECS) == {item["id"] for item in legacy_index["items"]}

for current_item in legacy_index["items"]:
    captured = {}
    source_strings_en = set()
    source = SRC / Path(current_item["frames"]["source"]).name
    runpy.run_path(str(source), run_name="__main__")
    emit(current_item)
    print("wrote", current_item["id"], len(captured), "states")

new_index = copy.deepcopy(legacy_index)
for item in new_index["items"]:
    item.pop("frames")
    item["title"] = translate(item["title"])
    item.update({
        "asset": f"{item['id']}.html",
        "type": "interactive",
        "sandbox": {
            "iframe_attrs": "allow-scripts",
            "csp": "default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'",
            "max_height_px": SAFE_MAX_HEIGHT_PX[item["id"]],
        },
        "design_tokens": "inherit",
    })
INDEX.write_text(json.dumps(new_index, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("updated index", len(new_index["items"]), "interactive assets")
