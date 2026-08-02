#!/usr/bin/env python3
"""Rebuild ML chapter 11 staging sections and notebook prose.

Code cells are treated as immutable payloads. The script only reorders them among
new markdown guidance cells and writes section drafts under the refinement workspace.
"""
from __future__ import annotations

import copy
import hashlib
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
LESSON = ROOT / "_workspace/content/ml/gradient-boosting-gbdt"
REFINE = ROOT / "_workspace/refine/ml-gradient-boosting-gbdt"


def load(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def dump(path: Path, value) -> None:
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def t(body_md: str) -> dict:
    return {"type": "text", "body_md": body_md}


def c(title: str, *blocks: dict) -> dict:
    return {"type": "collapse", "title": title, "blocks": list(blocks)}


concept = load(LESSON / "concept.json")
baseline = {section["id"]: section for section in concept["sections"]}


def visual(section_id: str, viz_id: str) -> dict:
    for block in baseline[section_id]["body"]["flow"]:
        if block.get("type") == "visual" and block.get("viz") == viz_id:
            return copy.deepcopy(block)
    raise KeyError(viz_id)


def formula(section_id: str, needle: str) -> dict:
    for block in baseline[section_id]["body"]["flow"]:
        if block.get("type") == "formula" and needle in block.get("katex", ""):
            return copy.deepcopy(block)
    raise KeyError(needle)


hooks = {
    "residual-boosting": "> <span data-color=\"emphasis\">**어디에 쓰이나요?**</span> — 고객 이탈·수요처럼 표 데이터의 남은 오차를 작은 트리로 순서대로 고칠 때 씁니다.\n>\n> <span data-color=\"emphasis\">**TL;DR**</span> — boosting은 앞 모델의 실수를 다음 트리의 학습 신호로 바꾸고, 학습률만큼 작게 더합니다.",
    "xgboost-regularization-splits": "> <span data-color=\"emphasis\">**어디에 쓰이나요?**</span> — 정형 데이터에서 분할 이득·복잡도·결측 경로를 함께 통제하는 강한 기준선이 필요할 때 씁니다.\n>\n> <span data-color=\"emphasis\">**TL;DR**</span> — XGBoost는 손실 감소가 복잡도 비용을 넘는 분할만 남기고, 결측 행의 방향도 분할마다 학습합니다.",
    "lightgbm-leaf-wise": "> <span data-color=\"emphasis\">**어디에 쓰이나요?**</span> — 행과 특징이 많은 표 데이터를 histogram으로 줄이고, 이득이 큰 leaf부터 빠르게 확장할 때 씁니다.\n>\n> <span data-color=\"emphasis\">**TL;DR**</span> — leaf-wise 성장은 같은 leaf 수로 훈련 손실을 빨리 줄일 수 있지만 작은 표본의 가지를 깊게 파는 위험이 있습니다.",
    "catboost-categorical": "> <span data-color=\"emphasis\">**어디에 쓰이나요?**</span> — 요금제·지역처럼 범주형 특징이 많고 target encoding 누수를 줄여야 할 때 씁니다.\n>\n> <span data-color=\"emphasis\">**TL;DR**</span> — CatBoost의 ordered 통계는 현재 행의 정답을 보지 않고 앞선 행의 정보만 사용해 범주 신호를 만듭니다.",
    "learning-rate-early-stopping": "> <span data-color=\"emphasis\">**어디에 쓰이나요?**</span> — validation이 더 좋아지지 않는 시점에서 학습을 멈추고 성능과 서빙 비용을 함께 맞출 때 씁니다.\n>\n> <span data-color=\"emphasis\">**TL;DR**</span> — learning rate와 tree 수는 한 쌍이며, best round는 validation으로 고르고 test는 마지막까지 봉인합니다.",
    "gbdt-comparison-calibration": "> <span data-color=\"emphasis\">**어디에 쓰이나요?**</span> — GBDT 후보를 같은 조건에서 비교하고, 불균형·확률 신뢰도·집단별 오류를 따로 심의할 때 씁니다.\n>\n> <span data-color=\"emphasis\">**TL;DR**</span> — 높은 accuracy 하나로 승인하지 않고 순위, threshold, calibration, support가 있는 slice를 함께 봅니다.",
    "churn-e2e-review": "> <span data-color=\"emphasis\">**어디에 쓰이나요?**</span> — 이탈 모델을 노트북 밖으로 옮기며 데이터 시점부터 롤백까지 하나의 승인 계약으로 묶을 때 씁니다.\n>\n> <span data-color=\"emphasis\">**TL;DR**</span> — 배포 단위는 모델 파일 하나가 아니라 feature·calibrator·threshold·schema·monitoring을 포함한 bundle입니다.",
}


flows = {
    "residual-boosting": [
        t(hooks["residual-boosting"]),
        t("### 앞 모델의 실수를 다음 트리가 이어받습니다"),
        t("배깅은 서로 독립적으로 학습한 트리를 평균하지만, boosting은 직전 예측이 남긴 오차를 다음 트리에 넘깁니다. 각 트리는 완성된 답이 아니라 **현재 예측을 어느 방향으로 얼마나 바꿀지 제안하는 수정량**입니다. GBDT 계열은 표 형태의 분류·회귀·랭킹에서 비선형 경계와 특징 상호작용을 학습하는 트리 앙상블 선택지입니다. 다만 순차 학습 비용과 많은 트리의 서빙 지연은 별도로 심의해야 합니다."),
        visual("residual-boosting", "ml-09-01-bagging-vs-boosting"),
        t("### 함수에 트리를 작게 더합니다"),
        t("현재 예측을 $F_{m-1}(x)$, 새 트리를 $h_m(x)$, 학습률을 $\\eta$라고 두면 다음 round는 아래 덧셈입니다. $\\eta$가 작을수록 한 번의 과한 수정을 줄이는 대신 더 많은 트리가 필요합니다."),
        formula("residual-boosting", "F_m"),
        visual("residual-boosting", "ml-09-01-function-space-step"),
        t("### 회귀에서는 잔차가 바로 수정 신호입니다"),
        t("제곱오차에서 음의 gradient는 $r_i=y_i-F_{m-1}(x_i)$입니다. 타깃 `[3,5,8,10]`, 기준 예측 `6.5`, 약한 트리 출력 `[-2.5,-2.5,2.5,2.5]`, $\\eta=0.4$라면 새 예측은 `[5.5,5.5,7.5,7.5]`가 되고 MSE는 `7.25→3.25`로 줄어듭니다. 오차가 0이 되지 않아도 손실이 줄어드는 방향이면 다음 round로 이어갈 수 있습니다."),
        visual("residual-boosting", "ml-09-01-residual-bars"),
        t("### 분류에서는 확률이 아니라 logit을 고칩니다"),
        t("이진 logistic loss의 음의 gradient는 $y_i-p_i$이고 $p_i=\\sigma(F(x_i))$입니다. 초기 logit 0에서 $\\eta=0.3$으로 한 번 수정하면 확률은 `0.4626` 또는 `0.5374`가 됩니다. 트리는 확률을 직접 더하지 않고 logit을 움직이며, sigmoid가 이를 0과 1 사이로 변환합니다."),
        visual("residual-boosting", "ml-09-01-logit-to-prob"),
        t("### 학습률과 트리 수를 한 계약으로 봅니다"),
        t("작은 학습률은 보수적이지만 tree 수·모델 크기·추론 시간이 늘 수 있습니다. 검증 곡선과 서빙 budget 안에서 둘을 함께 선택해야 하며, 훈련 손실 하락만으로 일반화를 주장하지 않습니다."),
        visual("residual-boosting", "ml-09-01-lr-tree-contract"),
        c("현재 위치·이탈 데이터 시점·평가 증거", t("단일 트리의 큰 분산을 배깅이 평균으로 줄였다면 gradient boosting은 임의의 미분 가능한 손실의 음의 gradient를 순차 수정으로 일반화했습니다. UCI Iranian Churn의 특징은 처음 9개월 집계, 다음 3개월은 planning gap, 라벨은 12개월 말입니다. 익명 ID와 시점 정의가 불명확한 `Status`는 제외합니다. 이 장의 작은 fixture 결과는 코드 계약 확인용이며 원본 3,150행의 산업 성능을 대표하지 않습니다.")),
        t("### 코드로 확인하기"),
        t("오른쪽 실습에서 회귀 잔차 한 단계와 logistic 음의 gradient 한 단계를 같은 순서로 확인합니다.\n\n> **한 줄 정리** — boosting은 음의 gradient를 근사한 약한 트리를 현재 함수에 작게 더하고, 그 효과를 validation과 서빙 제약 안에서 판단합니다."),
    ],
    "xgboost-regularization-splits": [
        t(hooks["xgboost-regularization-splits"]),
        t("### 손실 감소와 복잡도를 같은 저울에 올립니다"),
        t("특정 소수 행만 떼어 훈련 손실을 조금 줄이는 분할은 새 데이터에서 반복되지 않을 수 있습니다. XGBoost는 자식 leaf 점수에서 부모 점수와 새 분할 비용 $\\gamma$를 빼서, **순이득이 양수인 분할**만 유지합니다."),
        visual("xgboost-regularization-splits", "ml-09-02-gain-complexity-scale"),
        t("### gradient와 hessian으로 gain을 계산합니다"),
        t("leaf의 gradient 합을 $G$, hessian 합을 $H$라 하면 L2 규제가 있는 최적 leaf weight는 $w^*=-G/(H+\\lambda)$입니다. $\\lambda$가 커지면 수정량의 절댓값이 줄어듭니다. 아래 fixture에서는 왼쪽 weight `1.0000`, 오른쪽 `-0.4000`, 최종 gain `2.0111`이므로 분할을 유지합니다."),
        formula("xgboost-regularization-splits", "Gain"),
        visual("xgboost-regularization-splits", "ml-09-02-gh-receipt"),
        t("### 결측은 0이 아니라 학습할 상태입니다"),
        t("XGBoost는 각 split에서 결측 행을 왼쪽과 오른쪽 중 어느 쪽으로 보낼지 비교합니다. 실제 0이 호출 0회라는 의미라면 0을 결측으로 바꾸면 안 됩니다. UCI 원본에는 결측이 없고, 실습의 `NaN` 하나는 missing route를 확인하기 위한 저자 내구성 fixture입니다."),
        visual("xgboost-regularization-splits", "ml-09-02-missing-direction"),
        t("### hist는 분할 후보를 bin 경계로 줄입니다"),
        t("연속값 사이의 모든 경계를 훑는 대신 값을 bin별 gradient·hessian 합으로 요약합니다. 후보 수와 메모리를 줄이는 설계이지, exact와 항상 같은 트리나 무조건 빠른 학습을 보장하는 이름이 아닙니다. 이 장은 재현을 위해 CPU `tree_method=\"hist\"`, seed와 thread를 고정합니다."),
        visual("xgboost-regularization-splits", "ml-09-02-hist-bins"),
        t("### 실제 행과 통제 변형의 lineage를 남깁니다"),
        t("24행은 UCI 실제 값에서 0·1을 12행씩 고른 교육 fixture입니다. 원본 양성률을 대표하지 않습니다. 원본 행 2297의 `Seconds of Use=9318`을 test 복사본에서만 `NaN`으로 바꿨다는 사실까지 기록해야 결과를 데이터 정제와 혼동하지 않습니다."),
        visual("xgboost-regularization-splits", "ml-09-02-row-lineage"),
        c("정규화 노브와 artifact 보존", t("`reg_lambda`는 L2 leaf penalty, `reg_alpha`는 L1, `gamma`는 최소 분할 이득, `min_child_weight`는 자식의 hessian support, `max_depth`는 구조 상한입니다. 한꺼번에 바꾸지 않고 실패 가설별로 조정합니다. 모델은 JSON·UBJSON으로 보존하되 feature 생성, threshold, calibrator, 환경 lock은 별도 manifest에 함께 남깁니다.")),
        t("### 코드로 확인하기"),
        t("오른쪽에서 같은 gain 숫자를 손으로 검산한 뒤 UCI 실제 행과 통제 `NaN`으로 XGBoost missing route를 실행합니다.\n\n> **한 줄 정리** — XGBoost는 손실 감소가 정규화 비용을 넘는 분할과 결측 방향을 학습하고, 그 데이터·환경 계약을 서빙까지 보존합니다."),
    ],
    "lightgbm-leaf-wise": [
        t(hooks["lightgbm-leaf-wise"]),
        t("### 모든 leaf를 다시 비교해 하나를 나눕니다"),
        t("level-wise는 같은 깊이의 노드를 고르게 확장하는 경향이 있지만 leaf-wise는 현재 모든 leaf의 gain을 비교해 가장 큰 하나를 먼저 나눕니다. 최근에 생긴 자식만 계속 고르는 것이 아니라 전역 우선순위 큐처럼 매 round 후보를 다시 정렬합니다."),
        visual("lightgbm-leaf-wise", "ml-09-03-growth-schedules"),
        visual("lightgbm-leaf-wise", "ml-09-03-leaf-priority-queue"),
        t("### 빠른 손실 감소에는 작은 leaf 위험이 따라옵니다"),
        t("같은 leaf 수에서 특정 가지가 더 깊어질 수 있으므로 `num_leaves`만 키우면 작은 표본의 우연한 규칙에 맞출 수 있습니다. `min_data_in_leaf`로 최소 support를 지키고 `max_depth`·`min_gain_to_split`을 보조 제약으로 사용합니다. train에서 완벽한 3행 leaf가 validation에서 비어 있다면 승인 근거가 아닙니다."),
        visual("lightgbm-leaf-wise", "ml-09-03-small-leaf-warning"),
        t("### histogram은 값을 bin 통계로 압축합니다"),
        t("`Seconds of Use` 24개를 `[0,1000,3000,6000,10000,20000]` 경계로 나누면 support는 `6/12/3/1/2`가 됩니다. 이 숫자는 층화 fixture의 계산 구조이며 원본 이탈률이나 LightGBM 성능을 뜻하지 않습니다. 0은 실제 사용량 0으로 유지합니다."),
        visual("lightgbm-leaf-wise", "ml-09-03-raw-to-bin"),
        t("### 정수 category에 가짜 거리를 만들지 않습니다"),
        t("category code는 저장 표현일 뿐 업무상 크기나 거리가 아닙니다. vocabulary·unknown·dtype·feature 순서를 manifest에 남기고, 연속값으로 넘길지 categorical로 지정할지는 validation에서 비교합니다."),
        visual("lightgbm-leaf-wise", "ml-09-03-order-vs-set"),
        c("실행 경계와 공정한 속도 비교", t("이 학습 환경에는 LightGBM이 없어 패키지를 import·fit하지 않습니다. 고정 gain 표와 histogram 집계로 원리만 관찰하고 출력에 `library_executed False`를 남깁니다. 실제 비교는 같은 split·feature·metric·early stopping·thread·memory budget에서 학습 시간과 best iteration, 모델 크기, 추론 지연, calibration, slice 오류를 함께 측정해야 합니다.")),
        t("### 코드로 확인하기"),
        t("오른쪽에서 gain 우선 선택 순서와 UCI 값의 bin 요약을 실행하며 라이브러리 미실행 경계를 함께 확인합니다.\n\n> **한 줄 정리** — leaf-wise와 histogram은 효율적인 탐색 방식이지만 leaf support·category·missing 계약을 함께 지켜야 일반화 가능한 후보가 됩니다."),
    ],
    "catboost-categorical": [
        t(hooks["catboost-categorical"]),
        t("### 전체 target 평균은 자기 정답을 볼 수 있습니다"),
        t("train 전체에서 category별 target 평균을 만든 뒤 같은 행에 붙이면 한 번만 등장한 category는 자신의 label을 그대로 특징으로 받습니다. CatBoost의 ordered statistic은 순열에서 현재 행보다 앞에 나온 같은 category만 집계해 이 자기 참조를 줄입니다."),
        visual("catboost-categorical", "ml-09-04-full-vs-prefix-mean"),
        t("### 현재 label은 통계를 계산한 뒤에만 반영합니다"),
        t("앞서 본 같은 category의 양성 수를 $P_{i,c}$, 행 수를 $N_{i,c}$, prior를 $a$라고 두면 간단한 접두사 통계는 아래와 같습니다. `payg` 라벨 순서가 `1,0,1`이고 prior가 `0.5`이면 값은 `0.500, 0.750, 0.500`입니다. 현재 $y_i$는 계산 뒤 카운터에 들어갑니다."),
        formula("catboost-categorical", "CTR"),
        visual("catboost-categorical", "ml-09-04-prefix-counter-receipt"),
        t("### ordered boosting은 gradient 쪽 자기 참조도 줄입니다"),
        t("ordered statistics가 범주 변환을 다룬다면 ordered boosting은 같은 행을 학습한 모델 예측으로 그 행의 gradient를 만드는 prediction shift를 줄이려는 설계입니다. 두 장치 모두 현재 행의 label을 현재 행의 신호에 바로 넣지 않는다는 동기를 공유하지만 역할은 다릅니다."),
        visual("catboost-categorical", "ml-09-04-two-rails"),
        t("### 범주 조합은 표현력과 희소성을 함께 키웁니다"),
        t("`tariff×channel` 조합은 단일 특징에서 보이지 않던 상호작용을 드러낼 수 있지만 support 1~2인 칸도 만듭니다. 작은 칸의 높은 이탈률을 업무 규칙으로 승격하지 않고 validation 개선, model size, unknown rate를 함께 봅니다."),
        visual("catboost-categorical", "ml-09-04-combination-grid"),
        t("### category schema도 bundle의 일부입니다"),
        t("`1=payg`, `2=contract` mapping, 문자열 정규화, missing token, unknown 정책, `cat_features` 목록을 학습과 서빙에서 똑같이 재현해야 합니다. 이 장은 `Status`와 중복 파생인 `Age Group` 동시 투입을 보류합니다."),
        visual("catboost-categorical", "ml-09-04-category-schema-line"),
        c("시간 순서·재현성·실행 경계", t("ordered 학습 순열은 실제 시간 순서와 같은 뜻이 아닙니다. 시간 문제가 있으면 train·validation 경계를 먼저 시간으로 고정합니다. GPU 학습은 합산 순서 차이로 바이트 결정론이 보장되지 않을 수 있어 seed뿐 아니라 device·version·thread·data order를 기록합니다. 현재 런타임에는 CatBoost가 없어 접두사 계산과 API 계약만 실행하며 `library_executed False`를 명시합니다.")),
        t("### 코드로 확인하기"),
        t("오른쪽에서 prefix-only 통계의 업데이트 순서를 계산하고, CatBoost 실행 전 category mapping과 `cat_features` 계약을 검사합니다.\n\n> **한 줄 정리** — ordered 통계와 boosting은 자기 label이 현재 행의 특징·gradient에 스며드는 경로를 줄이며, category schema를 모델과 함께 배포해야 합니다."),
    ],
    "learning-rate-early-stopping": [
        t(hooks["learning-rate-early-stopping"]),
        t("### 작은 학습률은 더 많은 round를 요구합니다"),
        t("`learning_rate=0.05`는 새 트리 수정량의 5%만 반영한다는 뜻입니다. 한 단계는 보수적이지만 필요한 tree 수가 늘어납니다. 반대로 큰 학습률은 빠르지만 좋은 구간을 지나칠 수 있으므로 둘을 따로 최적화하지 않습니다."),
        t("### train과 validation의 증거를 분리합니다"),
        t("train loss가 계속 줄어도 validation loss는 평탄해지거나 다시 오를 수 있습니다. 고정 trace `0.681, 0.642, 0.615, 0.604, 0.603, 0.605, 0.607`에서는 5번째가 best이고 개선 없는 두 round 뒤 7번째에 멈춥니다."),
        visual("learning-rate-early-stopping", "ml-09-05-train-val-divergence"),
        t("### patience는 상태 기계입니다"),
        t("`min_delta=0.0005`보다 충분히 좋아질 때만 best와 stale을 갱신하고, `stale=patience`에서 정지합니다. **복원할 모델은 stop round 7이 아니라 best round 5**입니다. 일시적 소음과 불필요한 추가 tree 사이의 대가를 데이터와 metric 변동성에 맞춰 정합니다."),
        visual("learning-rate-early-stopping", "ml-09-05-patience-state-machine"),
        t("### test는 마지막까지 봉인합니다"),
        t("test를 `eval_set`에 넣으면 tree 수가 test label에 반응하므로 더 이상 최종 평가가 아닙니다. train은 gradient, validation은 정지 스위치, test는 feature·setting·threshold·calibration이 잠긴 뒤 한 번 여는 금고로 역할을 나눕니다."),
        visual("learning-rate-early-stopping", "ml-09-05-partition-keys"),
        t("### 튜닝은 실패 가설과 증거를 연결합니다"),
        t("먼저 split·metric·baseline·thread를 고정하고, tree 복잡도와 support, sampling·regularization, learning rate·round 순으로 한 가설씩 바꿉니다. 최고 점수만 남기지 않고 best round, 변동성, model size, latency, slice, calibration을 함께 기록합니다."),
        visual("learning-rate-early-stopping", "ml-09-05-tuning-ladder"),
        t("### 제품 budget 밖의 최고 점수는 반려합니다"),
        t("batch와 realtime은 지연 기준이 다릅니다. 후보가 validation에서 조금 좋아도 tree 수·model bytes·p95 latency가 배포 한도를 넘으면 선택할 수 없습니다. 특정 하드웨어 수치를 일반화하지 않고 실제 배포 타겟에서 같은 조건으로 측정합니다."),
        visual("learning-rate-early-stopping", "ml-09-05-pareto-latency"),
        c("CV·재학습·UCI 시점 계약", t("fold별 best round가 다르면 중앙값과 분포를 보고 최종 train+validation 재학습 방식을 미리 정합니다. UCI Iranian Churn에는 고객별 달력 timestamp가 없어 이 fixture의 랜덤 split으로 시간 일반화를 주장하지 않습니다. 운영에서는 복수 기준일 backtest와 planning gap을 유지합니다.")),
        t("### 코드로 확인하기"),
        t("오른쪽에서 patience 상태를 실행하고, AI가 만든 튜닝 설정이 validation-only·seed·thread 계약을 지키는지 하네스로 검사합니다.\n\n> **한 줄 정리** — best round는 validation 상태 규칙으로 선택하고, test와 서빙 budget은 독립 승인 게이트로 남깁니다."),
    ],
    "gbdt-comparison-calibration": [
        t(hooks["gbdt-comparison-calibration"]),
        t("### 이름이 아니라 공통 심의 표로 비교합니다"),
        t("XGBoost·LightGBM·CatBoost의 설계 장점은 동일한 train·validation·test, feature, metric, early stopping, thread, tuning budget 안에서 실측해야 비교 증거가 됩니다. 점수가 비슷하면 더 작은 모델과 단순한 rollback 경로를 선택할 수 있습니다."),
        visual("gbdt-comparison-calibration", "ml-09-06-common-review-grid"),
        t("### 15.7% 양성에서 accuracy는 착시를 만듭니다"),
        t("UCI 원본 3,150행 중 이탈은 495행입니다. 모두 음성으로 예측해도 accuracy는 약 84.3%지만 recall은 0입니다. PR-AUC, 업무 용량의 precision·recall, 상위 budget의 capture와 lift를 분리해 봅니다."),
        visual("gbdt-comparison-calibration", "ml-09-06-accuracy-illusion"),
        t("### threshold와 calibration은 별도 정책입니다"),
        t("같은 순위라도 threshold가 바뀌면 연락 고객 수와 오류 비용이 바뀝니다. 확률 0.8인 고객 100명 중 실제 약 80명이 이탈하는지 보는 calibration은 순위와 다른 축입니다. 12개 fixture의 reliability bin은 `(0.188,0.250)`, `(0.516,0.600)`, `(0.833,1.000)`이며 마지막 bin은 support가 작아 모집단 결론으로 확대하지 않습니다."),
        visual("gbdt-comparison-calibration", "ml-09-06-reliability-curve"),
        t("### 평균 뒤의 오류 slice를 찾습니다"),
        t("slice마다 support, 양성 수, TP·FP·FN·TN, recall, FPR을 함께 봅니다. `complains=1`은 fixture에서 recall `1.000`이지만 FPR도 `1.000`이고 support는 8입니다. 이는 원인이나 우수성의 증명이 아니라 추가 조사 신호입니다."),
        visual("gbdt-comparison-calibration", "ml-09-06-error-slice-heatmap"),
        t("### 모델부터 slice까지 하나의 버전 사슬로 묶습니다"),
        t("base model이 같아도 calibrator·threshold·slice 정의가 달라지면 다른 고객 행동을 만듭니다. partition hash, score version, calibration fit partition, threshold·budget, slice 정의와 승인자를 함께 보존합니다."),
        visual("gbdt-comparison-calibration", "ml-09-06-version-chain"),
        c("가중치·calibrator·민감 속성 심의", t("class weight는 학습 objective의 양성 기여를 바꾸지만 threshold와 calibration을 자동으로 해결하지 않습니다. calibrator는 base model을 학습하지 않은 점수에서 fit합니다. 연령 slice 차이는 차별의 자동 증거가 아니며 support, 라벨 품질, 상품·캠페인 노출, proxy를 추가 조사해야 합니다.")),
        t("### 코드로 확인하기"),
        t("오른쪽에서 reliability·Brier를 분리해 계산한 뒤, UCI 실제 slice 열과 저자 fixture score로 오류 집계 계약을 확인합니다.\n\n> **한 줄 정리** — GBDT 후보는 같은 실험 조건에서 비교하고 순위·업무 threshold·calibration·support가 있는 slice를 모두 통과해야 합니다."),
    ],
    "churn-e2e-review": [
        t(hooks["churn-e2e-review"]),
        t("### 재현 가능한 서비스는 증거 사슬입니다"),
        t("원천 snapshot, 관측·라벨 창, 제외 열, feature 순서와 dtype, 모델, calibrator, threshold, 응답 schema, 환경 버전, 승인 증거가 함께 있어야 같은 서비스를 재현할 수 있습니다. 모델 bytes만 같다는 사실은 충분하지 않습니다."),
        visual("churn-e2e-review", "ml-09-07-evidence-chain"),
        t("### 점수화 시점에 알 수 있는 값만 허용합니다"),
        t("Iranian Churn 특징은 처음 9개월 집계, 다음 3개월은 planning gap, 라벨은 12개월 말입니다. 점수화 순간에는 `Churn`과 미래 결과를 입력할 수 없습니다. 익명 ID, 정의가 불명확한 `Status`, `Age`와 중복되는 `Age Group` 동시 투입도 보류합니다."),
        visual("churn-e2e-review", "ml-09-07-observation-gap"),
        t("### manifest와 checksum을 함께 검증합니다"),
        t("XGBoost 장기 model IO는 JSON·UBJ를 사용하고 framework version, objective, feature order, best iteration, calibrator·threshold version, checksum을 manifest에 남깁니다. manifest와 model checksum이 다르면 canary 출력 비교 전에 배포를 거부합니다."),
        visual("churn-e2e-review", "ml-09-07-manifest-checksum"),
        t("### 라벨 전과 라벨 후 모니터링을 나눕니다"),
        t("라벨이 오기 전에는 schema 오류, 결측·unknown, feature·score 분포, latency, action rate를 볼 수 있습니다. PSI 변화는 조사 신호이지 recall 하락의 증거가 아닙니다. 12개월 말 라벨이 성숙한 뒤 같은 cohort의 PR-AUC·Brier·calibration·slice 오류를 계산합니다."),
        visual("churn-e2e-review", "ml-09-07-delayed-label-dashboard"),
        t("### 승격과 롤백은 같은 bundle 단위입니다"),
        t("새 bundle은 shadow·제한 canary에서 schema·latency·score·정책 action을 확인합니다. 라벨이 아직 없다면 운영 안정성만 판단할 수 있습니다. 반려 시 이전 model뿐 아니라 호환되는 transformer·calibrator·threshold·schema·policy 전체로 돌아갑니다."),
        visual("churn-e2e-review", "ml-09-07-canary-rollback"),
        c("서빙 실패·경보·사람 심의", t("계약 밖 추가 열이나 결측을 조용히 0으로 채우지 않고 명시적으로 거부합니다. timeout에 임의 확률 0을 반환하지 않습니다. 경보는 upstream schema, 계절성, 정책, 버전 혼합, 로깅을 조사한 뒤 재학습 판단으로 이어집니다. 연령·요금제 slice와 고객 조치의 피해 가능성은 데이터·모델·서비스 owner가 함께 검토하며, 확률을 고객 의도에 대한 인과 사실로 표현하지 않습니다.")),
        t("### 코드로 확인하기"),
        t("오른쪽에서 UCI 실제 행으로 artifact 왕복과 확률 일치를 확인한 뒤, 잘못된 feature 요청 거부와 지연 라벨 monitoring 계약을 검사합니다.\n\n> **한 줄 정리** — 이탈 서비스는 시점·feature·artifact·정책·monitoring·rollback이 서로 맞는 bundle로만 승인합니다."),
    ],
}


groups = [
    {
        "section": "residual-boosting", "num": "11.1", "intro": "nb-residual-boosting-intro",
        "codes": ["ml-09-01-residual-step", "ml-09-01-logistic-gradient"],
        "title": "잔차와 logistic gradient를 한 단계씩 수정하기",
        "data": "저자 4행 fixture", "shape": "4행 × 1신호", "boundary": "GBDT 전체 재구현 없음",
        "request": "잔차와 logit 수정이 손실을 줄이는 방향인지 같은 출력에서 검산합니다.",
        "approach": "`sklearn` 모델을 바로 fit하는 방법은 내부 수정 신호가 보이지 않습니다. NumPy로 한 round만 계산하면 잔차·logit·학습률의 역할을 직접 읽을 수 있어 이를 선택합니다.",
        "structure": "`target → base/logit → negative gradient → weak update → loss 비교`의 두 경로를 같은 순서로 둡니다.",
        "prompt": "회귀 잔차랑 이진분류의 y-p가 실제로 예측을 어느 방향으로 움직이는지 4개 값으로 보여줘. 학습률 적용 전후 손실도 같이 찍어줘.",
        "task": "boosting-one-step", "contract": "고정 4행과 학습률을 사용하고 두 손실의 전후 값을 출력합니다.",
        "requirements": "회귀에서는 MSE, 분류에서는 logloss를 계산합니다.", "forbid": "트리 학습기 전체를 NumPy로 재구현하지 않습니다.",
        "bridge": "회귀에서 `y-pred`가 예측값을 고쳤다면, 다음 셀에서는 같은 방향 신호가 확률이 아니라 logit을 먼저 고치는지 확인합니다.",
        "code_lines": ["residual = y - pred0", "updated_logits = logits + eta * negative_gradient"],
        "outputs": ["mse 7.25 -> 3.25", "logloss 0.6931 -> 0.6210"],
        "judgment": "두 손실 모두 줄었으므로 방향은 맞지만, 한 round의 fixture가 일반화를 증명하지는 않습니다.",
        "pitfalls": [("타깃을 직접 더함", "pred1 = pred0 + eta * y", "잔차가 아닌 원값을 수정량으로 사용합니다."), ("확률에 직접 더함", "p1 = p0 + eta * (y - p0)", "logit 공간의 덧셈 계약을 잃습니다.")],
    },
    {
        "section": "xgboost-regularization-splits", "num": "11.2", "intro": "nb-xgboost-regularization-splits-intro",
        "codes": ["ml-09-02-regularized-gain", "ml-09-02-xgb-missing"],
        "title": "정규화 gain과 결측 route를 분리해 검증하기", "data": "gain fixture + UCI 실제 24행", "shape": "수식 1건 + 24행 × 4특징", "boundary": "NaN 1개만 저자 변형",
        "request": "정규화된 분할 이득이 양수인지 검산하고, 실제 행 한 값의 NaN이 XGBoost에서 유한 확률로 처리되는지 확인합니다.",
        "approach": "gain 계산만 보면 실제 missing API 계약을 놓치고, 모델 실행만 보면 왜 분할이 남는지 읽기 어렵습니다. 손계산 영수증과 실제 XGBoost 실행을 순서대로 둡니다.",
        "structure": "`G/H 합 → leaf weight·gain → UCI train/test 경계 → NaN 주입 → predict_proba`로 이어집니다.",
        "prompt": "XGBoost 분할 gain을 G,H 숫자로 먼저 검산해줘. 그다음 UCI 실제 24행 중 테스트 한 값만 NaN으로 바꿔서 확률이 정상적으로 나오는지도 보여줘.",
        "task": "xgb-split-missing", "contract": "gain fixture와 UCI 실제 행을 섞지 않고 NaN 변형 위치를 출력합니다.",
        "requirements": "CPU hist, seed 7, thread 1로 고정하고 8개 확률과 feature 수를 출력합니다.", "forbid": "교육 fixture의 점수를 원본 데이터 성능으로 해석하지 않습니다.",
        "bridge": "수식에서 정규화가 분할을 남기는지 확인했습니다. 다음 셀에서는 같은 모델 계열의 결측 방향이 실제 API에서도 입력 열 수를 유지하는지 봅니다.",
        "code_lines": ["gain = 0.5 * (", "X_test[0, 3] = np.nan  # UCI row 2297의 원본 9318을 missing route 테스트로만 변형합니다."],
        "outputs": ["regularized_gain 2.0111", "feature_count 4"],
        "judgment": "gain은 양수이고 결측이 있어도 8개 확률은 유한합니다. 이는 API 계약 확인이지 원본 성능 비교가 아닙니다.",
        "pitfalls": [("부모 점수 누락", "gain = 0.5 * (score_left + score_right) - gamma", "분할 전 기준을 빼지 않아 이득을 과대평가합니다."), ("실제 0을 결측 처리", "X[X == 0] = np.nan", "행동 0회의 의미가 사라집니다.")],
    },
    {
        "section": "lightgbm-leaf-wise", "num": "11.3", "intro": "nb-lightgbm-leaf-wise-intro",
        "codes": ["ml-09-03-leaf-schedule", "ml-09-03-hist-contract"],
        "title": "leaf 우선순위와 histogram 계약 관찰하기", "data": "고정 gain 표 + UCI 사용량 24개", "shape": "3 round + 5 bins", "boundary": "LightGBM 미실행",
        "request": "매 round 현재 leaf 전체에서 최대 gain을 고르고, 실제 사용량 값을 고정 bin으로 요약합니다.",
        "approach": "패키지 없는 환경에서 가상 성능을 만들지 않습니다. 공식 선택 규칙의 우선순위와 histogram 표현만 표준 Python·NumPy로 관찰합니다.",
        "structure": "`gain 사전 → 전역 max 선택 → 경로 출력` 뒤에 `실제 값 → bin id → support·이탈률`을 둡니다.",
        "prompt": "LightGBM을 설치한 척하지 말고 leaf-wise가 매번 어떤 leaf를 고르는지만 고정 gain 표로 보여줘. 그다음 24개 사용량을 5개 bin으로 묶어 support랑 이탈률도 찍어줘.",
        "task": "lightgbm-mechanism-observation", "contract": "LightGBM을 import하지 않고 모든 출력에 미실행 경계를 남깁니다.",
        "requirements": "동률 규칙과 bin 경계를 고정하고 0을 실제 값으로 유지합니다.", "forbid": "출력을 LightGBM 성능이나 최적 split으로 부르지 않습니다.",
        "bridge": "gain 우선 스케줄을 확인했습니다. 다음 셀에서는 같은 효율 설계의 다른 축인 histogram이 실제 값을 어떤 support로 압축하는지 봅니다.",
        "code_lines": ["leaf = max(gains, key=lambda name: (gains[name], name))", "bin_id = np.clip(np.searchsorted(edges, seconds, side=\"right\") - 1, 0, len(edges) - 2)"],
        "outputs": ["growth_path root/R -> root/R/R -> root/L", "[1000,3000) n=12 churn=0.667"],
        "judgment": "세 번째 선택은 새 leaf가 아니라 root/L로 돌아갑니다. bin 통계는 fixture 구조만 보여 주며 라이브러리 성능은 말하지 않습니다.",
        "pitfalls": [("최근 leaf만 선택", "leaf = newest_leaf", "전역 최대 gain 재정렬 규칙을 놓칩니다."), ("0을 missing으로 이동", "seconds[seconds == 0] = np.nan", "실제 사용량 0의 의미가 사라집니다.")],
    },
    {
        "section": "catboost-categorical", "num": "11.4", "intro": "nb-catboost-categorical-intro",
        "codes": ["ml-09-04-ordered-statistic", "ml-09-04-category-contract"],
        "title": "ordered 통계와 category schema 검사하기", "data": "범주 6행 + schema 3행", "shape": "6행 접두사 + 2개 범주 열", "boundary": "CatBoost 미실행",
        "request": "현재 label을 보기 전의 category 통계를 계산하고, 실행 전 mapping과 cat_features 타입을 검사합니다.",
        "approach": "전체 평균은 자기 label을 포함합니다. prefix counter로 순서를 드러낸 뒤 estimator 학습 대신 category API 계약만 검사합니다.",
        "structure": "`prefix 조회 → CTR 기록 → label 반영` 뒤에 `code mapping → 문자열 category → cat_features assert`를 둡니다.",
        "prompt": "category 평균이 자기 label을 보는 문제를 6행으로 보여줘. 현재 행을 계산한 다음에만 카운터를 갱신하고, CatBoost에 넘길 문자열 mapping이랑 cat_features 계약도 검사해줘.",
        "task": "catboost-ordered-schema", "contract": "현재 label은 현재 CTR 계산 뒤에만 누적합니다.",
        "requirements": "mapping·문자 dtype·seed·thread 계약과 라이브러리 미실행을 출력합니다.", "forbid": "접두사 계산을 CatBoost 전체 CTR·ordered boosting 구현으로 표현하지 않습니다.",
        "bridge": "prefix-only 계산에서 자기 label 사용 시점을 잠갔습니다. 다음 셀에서는 같은 범주 값이 학습과 서빙에서 동일한 문자열 schema로 전달되는지 확인합니다.",
        "code_lines": ["ordered.append((positive_so_far[category] + prior) / (count_so_far[category] + 1.0))", "assert all(isinstance(row[name], str) for name in config[\"cat_features\"])"],
        "outputs": ["first_payg_uses_own_target False", "execution_mode contract_only"],
        "judgment": "첫 payg는 prior 0.5만 받고 category는 문자열로 고정됩니다. 두 출력 모두 CatBoost 학습 성공을 뜻하지 않습니다.",
        "pitfalls": [("전체 평균을 train 행에 부착", "encoded = full_mean[category]", "현재 행의 label이 특징에 들어갑니다."), ("정수 code를 연속값으로 해석", "tariff_plan = 2.0", "범주에 가짜 거리와 순서를 만듭니다.")],
    },
    {
        "section": "learning-rate-early-stopping", "num": "11.5", "intro": "nb-learning-rate-early-stopping-intro",
        "codes": ["ml-09-05-early-stop-state", "ml-09-05-tuning-contract"],
        "title": "best round와 튜닝 요청 계약 분리하기", "data": "고정 validation loss trace", "shape": "8 rounds + 설정 9필드", "boundary": "test 봉인·모델 미학습",
        "request": "patience로 best와 stop round를 나누고 AI가 만든 설정에 validation-only 계약이 있는지 검사합니다.",
        "approach": "곡선을 눈으로만 고르면 규칙을 재현할 수 없습니다. 상태 기계를 먼저 실행하고, 다음 셀에서 실험 요청 자체를 코드 게이트로 승인합니다.",
        "structure": "`loss trace → best/stale → stop` 뒤에 `request schema → partition·seed·thread → approval_gate`를 둡니다.",
        "prompt": "validation loss 8개로 patience 2 상태를 돌려서 best round랑 stop round를 따로 보여줘. 그리고 튜닝 설정에 test가 없고 seed, thread, 필수 필드가 다 있는지도 검사해줘.",
        "task": "early-stop-request-gate", "contract": "best 상태와 stop 시점을 구분하고 eval partition은 validation만 허용합니다.",
        "requirements": "min_delta·patience·seed·thread·단일 설정 여부를 출력합니다.", "forbid": "test를 early stopping이나 설정 선택에 사용하지 않습니다.",
        "bridge": "상태 기계에서 5번째 best를 복원해야 함을 확인했습니다. 다음 셀에서는 이런 규칙이 실제 튜닝 요청에서 빠지지 않았는지 승인 게이트로 바꿉니다.",
        "code_lines": ["if loss < best - min_delta:", "\"validation_only\": request[\"eval_partition\"] == \"validation\","],
        "outputs": ["best_round 5 best_loss 0.603", "approval_gate True"],
        "judgment": "7번째에 멈추지만 복원할 상태는 5번째입니다. 승인 True는 설정 구조가 안전하다는 뜻이지 모델 성능이 좋다는 뜻은 아닙니다.",
        "pitfalls": [("stop round 모델 사용", "model = checkpoints[stop_round]", "최고 validation 상태가 아닌 뒤 round를 배포합니다."), ("test를 eval_set에 사용", "eval_partition = \"test\"", "최종 평가가 모델 선택에 오염됩니다.")],
    },
    {
        "section": "gbdt-comparison-calibration", "num": "11.6", "intro": "nb-gbdt-comparison-calibration-intro",
        "codes": ["ml-09-06-calibration", "ml-09-06-error-slices"],
        "title": "확률 신뢰도와 오류 slice를 따로 읽기", "data": "확률 12개 + UCI slice 24행", "shape": "3 bins + 4 slices", "boundary": "확률은 저자 fixture",
        "request": "reliability와 Brier를 계산하고 support가 있는 slice별 recall·FPR을 비교합니다.",
        "approach": "평균 지표 하나는 확률 신뢰도와 집단별 실패를 숨깁니다. calibration 축과 slice confusion 축을 서로 다른 셀에서 계산합니다.",
        "structure": "`label·score → reliability bins·Brier` 뒤에 `실제 slice 열 + fixture score → confusion counts → recall·FPR`을 둡니다.",
        "prompt": "12개 확률을 3개 reliability bin으로 묶고 Brier도 같이 보여줘. 이어서 UCI의 age랑 complains slice별 support, recall, FPR을 계산하되 확률은 저자 fixture라고 꼭 표시해줘.",
        "task": "calibration-slice-review", "contract": "UCI 실제 열과 저자 확률을 분리하고 작은 support를 결론으로 확대하지 않습니다.",
        "requirements": "bin 평균·관측률·Brier·양성률과 slice support·recall·FPR을 출력합니다.", "forbid": "Brier 하나를 calibration의 단독 증거나 slice 차이를 원인으로 표현하지 않습니다.",
        "bridge": "첫 셀은 확률 구간의 평균과 관측률 차이를 확인합니다. 다음 셀에서는 같은 전체 평균이 어느 집단의 누락·오탐을 숨기는지 support와 함께 봅니다.",
        "code_lines": ["observed, mean_predicted = calibration_curve(y, probability, n_bins=3, strategy=\"uniform\")", "prediction = (probability >= 0.5).astype(int)"],
        "outputs": ["brier 0.1414", "complains=1  n= 8 recall=1.000 fpr=1.000"],
        "judgment": "높은 확률 bin과 complains slice 모두 support가 작거나 FPR이 높습니다. 추가 조사 신호이지 모집단 성능·원인 증명이 아닙니다.",
        "pitfalls": [("accuracy만 승인", "metric = accuracy_score(y, pred)", "양성 15.7%의 누락을 숨길 수 있습니다."), ("slice support 생략", "print(recall)", "몇 행에서 나온 차이인지 판단할 수 없습니다.")],
    },
    {
        "section": "churn-e2e-review", "num": "11.7", "intro": "nb-churn-e2e-review-intro",
        "codes": ["ml-09-07-artifact-roundtrip", "ml-09-07-serving-monitor"],
        "title": "artifact 왕복과 serving monitor 계약 닫기", "data": "UCI 실제 24행 + 분포 fixture", "shape": "8개 serving 행 + 4 score bins", "boundary": "교육용 pickle 왕복·라벨 지연",
        "request": "model bundle 왕복 확률과 입력 schema 거부, 라벨 전 분포 감시를 한 흐름에서 확인합니다.",
        "approach": "모델 파일만 저장하면 feature·threshold·시점 계약을 잃습니다. manifest와 예측 왕복을 먼저 확인하고, 다음 셀에서 서빙 요청과 지연 라벨 monitor를 검사합니다.",
        "structure": "`train fixture → bundle·manifest → roundtrip probability` 뒤에 `feature validator → score bins·PSI → label_ready`를 둡니다.",
        "prompt": "UCI 실제 행으로 모델 bundle을 저장했다 다시 읽었을 때 확률이 같은지 보여줘. 그리고 status 같은 추가 열은 거부하고, 라벨 오기 전에는 score 분포랑 PSI만 보도록 monitor 계약도 검사해줘.",
        "task": "churn-bundle-serving", "contract": "관측 1~9개월·planning gap·제외 열·feature 순서와 bundle 버전을 manifest에 남깁니다.",
        "requirements": "왕복 동등성, 8개 확률, 잘못된 요청 오류, 분포 bin, PSI, label_ready 시점을 출력합니다.", "forbid": "교육용 pickle을 장기 생산 형식으로 권고하거나 PSI를 recall 하락으로 단정하지 않습니다.",
        "bridge": "artifact 왕복에서 같은 입력이 같은 확률을 내는지 확인했습니다. 다음 셀에서는 잘못된 입력을 거부하고 아직 라벨이 없는 동안 무엇만 감시할지 닫습니다.",
        "code_lines": ["print(\"roundtrip_equal\", bool(np.allclose(probability, restored_probability)))", "print(\"label_ready\", \"after month 12\")"],
        "outputs": ["roundtrip_equal True", "psi_fixture 0.2282"],
        "judgment": "왕복 확률은 같고 추가 열 요청은 거부됩니다. PSI 0.2282는 분포 변화 fixture이며 성능 저하를 직접 증명하지 않습니다.",
        "pitfalls": [("추가 열 조용히 무시", "features = request[:4]", "upstream schema 오류가 숨습니다."), ("라벨 전 recall 계산", "recall = recall_score(unmatured_labels, pred)", "미성숙 cohort를 음성으로 오인합니다.")],
    },
]


original_nb = load(LESSON / "notebook.json")
original_codes = [cell for cell in original_nb["cells"] if cell["type"] == "code"]
before_hash = hashlib.sha256(json.dumps(original_codes, sort_keys=True, ensure_ascii=False).encode()).hexdigest()
by_id = {cell["id"]: cell for cell in original_nb["cells"]}


def md(cell_id: str, source: str) -> dict:
    return {"id": cell_id, "type": "markdown", "source": source}


new_cells = []
binds = {}
for g in groups:
    prefix = g["section"]
    intro = copy.deepcopy(by_id[g["intro"]])
    intro["source"] = f"# {g['num']} 코드로 이해하기 — {g['title']}\n\n왼쪽 개념의 판단을 두 코드 셀로 검산합니다. 코드 payload와 측정 출력은 기존 승인본을 그대로 사용합니다."
    situation = md(f"{prefix}-situation", f"## {g['num']} 실습 — {g['title']}\n\n### 상황 — 어떤 증거가 필요한가요?\n\n**데이터 상황**\n\n| 항목 | 값 |\n|---|---|\n| 데이터 | {g['data']} |\n| 크기 | {g['shape']} |\n| 실행 경계 | {g['boundary']} |\n\n**요청** — {g['request']}")
    approach = md(f"{prefix}-approach", f"### 후보와 판단\n\n- **후보 A — API 한 번 실행**: 빠르지만 내부 판단과 데이터 경계가 숨습니다.\n- **후보 B — 원리 검산 뒤 계약 실행**: 출력이 길어지지만 무엇이 맞았는지 분리할 수 있습니다.\n\n{g['approach']}\n\n> **선택** — 후보 B로 진행합니다.")
    structure = md(f"{prefix}-structure", f"### 구조 — 결과가 만들어지는 경로\n\n```text\n{g['structure']}\n```\n\n각 화살표는 다음 셀에서 직접 확인할 상태 또는 출력입니다.")
    prompt = md(f"{prefix}-prompt", f"### 프롬프트\n\n<span data-color=\"primary\">**prompt &gt;**</span> {g['prompt']}\n\n### 하네스 — {g['task']}\n\n```markdown\n# {g['task']}.md\n## 상황\n{g['request']}\n## 계약\n{g['contract']}\n## 요구\n{g['requirements']}\n## 금지\n{g['forbid']}\n```\n\n**아래 셀** — {by_id[g['codes'][0]]['learning_objective']}.")
    bridge = md(f"{prefix}-bridge", f"### 두 번째 확인으로 이어가기\n\n{g['bridge']}\n\n**아래 셀** — {by_id[g['codes'][1]]['learning_objective']}.")
    reading = md(f"{prefix}-reading", f"### 읽는 법 — 두 출력이 증명하는 범위\n\n**코드에서 먼저 볼 곳**\n\n```python\n{g['code_lines'][0]}\n{g['code_lines'][1]}\n```\n\n- **위험** — 입력 경계나 업데이트 순서가 바뀌면 숫자는 그럴듯해도 다른 실험이 됩니다.\n\n**출력에서 확인할 값**\n\n```text\n{g['outputs'][0]}\n{g['outputs'][1]}\n```\n\n- **판정** — {g['judgment']}")
    rows = "\n".join(f"| {name} | `{code}` | {symptom} |" for name, code, symptom in g["pitfalls"])
    pitfalls = md(f"{prefix}-pitfalls", f"### 흔한 실수\n\n| 실수 | 코드에서의 모습 | 증상 |\n|---|---|---|\n{rows}\n\n> **한 줄 정리** — 출력값과 함께 데이터 출처·실행 경계·선택하지 않은 증거까지 읽어야 합니다.")
    ordered = [intro, situation, approach, structure, prompt, copy.deepcopy(by_id[g["codes"][0]]), bridge,
               copy.deepcopy(by_id[g["codes"][1]]), reading, pitfalls]
    new_cells.extend(ordered)
    binds[g["section"]] = [cell["id"] for cell in ordered]

new_nb = {"schema_version": original_nb["schema_version"], "cells": new_cells}
after_codes = [cell for cell in new_nb["cells"] if cell["type"] == "code"]
after_hash = hashlib.sha256(json.dumps(after_codes, sort_keys=True, ensure_ascii=False).encode()).hexdigest()
assert before_hash == after_hash, (before_hash, after_hash)
assert {cell["id"] for cell in original_codes} == {cell["id"] for cell in after_codes}
dump(LESSON / "notebook.json", new_nb)

for index, section in enumerate(concept["sections"], start=1):
    draft = copy.deepcopy(section)
    draft["body"] = {"katex": True, "flow": flows[section["id"]]}
    draft["binds_cells"] = binds[section["id"]]
    dump(REFINE / "sections" / f"{index:02d}-{section['id']}.json", draft)

print("code_payload_sha256", before_hash)
for section_id, flow in flows.items():
    main = sum(len(block.get("body_md", "")) + len(block.get("explanation_md", ""))
               for block in flow if block["type"] != "collapse")
    collapsed = sum(sum(len(child.get("body_md", "")) + len(child.get("explanation_md", ""))
                        for child in block["blocks"])
                    for block in flow if block["type"] == "collapse")
    visuals = sum(block["type"] == "visual" for block in flow)
    print(section_id, "main", main, "collapse", collapsed, "visuals", visuals,
          "minutes", round(main / 600 + visuals + 5, 2))
