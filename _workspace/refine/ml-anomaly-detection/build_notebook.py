#!/usr/bin/env python3
"""14장 코드 셀을 그대로 두고 표준 '코드로 이해하기' markdown 그룹을 조립합니다."""
from __future__ import annotations

import json
from pathlib import Path
from textwrap import dedent

ROOT = Path(__file__).resolve().parents[3]
NOTEBOOK = ROOT / "_workspace/content/ml/anomaly-detection/notebook.json"


def clean(text: str) -> str:
    return dedent(text).strip() + "\n"


def md(cell_id: str, source: str) -> dict:
    return {"id": cell_id, "type": "markdown", "source": clean(source)}


GROUPS = [
    {
        "section": "defining-anomalies",
        "prefix": "nb-defining-anomalies",
        "code1": "ml-14-01-context-rule",
        "code2": "ml-14-01-context-zscore",
        "situation": """
        ## 14.1 실습 — 같은 torque가 설비에 따라 다른 사건입니다

        ### 상황 — 전역 임계선 하나가 정상 B를 계속 깨웁니다

        야간 관제팀이 설비 A·B의 torque 경보를 하루 안에 정리해 달라고 요청했습니다. A는 저부하, B는 고부하라 정상 상한이 다릅니다. 현재 규칙은 전역 임계선 하나뿐이라 B의 정상 운전값까지 조사 큐로 보냅니다.

        **데이터 상황**

        | 항목 | 값 |
        |---|---|
        | 행 | 센서 사건 6건 — A 3건·B 3건 |
        | 입력 | `machine` · `torque` · `speed` |
        | 맥락 상한 | A 55 · B 90 — 교육용 정책 fixture |
        | 정답 라벨 | 없습니다. alert는 조사 후보일 뿐입니다 |
        | 처리 용량 | 먼저 후보 수를 확인한 뒤 운영팀이 승인합니다 |

        **요청** — "같은 값이라도 설비 mode에 맞게 판단하고, 전역 기준과 얼마나 다른지 보여 주세요."
        """,
        "approach": """
        ### 후보와 판단 — 전역 숫자보다 맥락 계약을 먼저 고릅니다

        | 후보 | 이 상황에서 치르는 값 |
        |---|---|
        | 전역 threshold 하나 | 구현은 가장 짧지만 서로 다른 운전 mode를 같은 분포로 취급합니다 |
        | 설비별 상한 rule | 운영팀이 설명·검토하기 쉽지만 상한의 소유자와 버전을 관리해야 합니다 |
        | mode별 z-score | 단위가 다른 mode를 비교할 수 있지만 표본이 작으면 평균·표준편차가 흔들립니다 |

        **설비별 rule을 먼저 고르고 mode별 z-score로 교차 확인합니다.** 첫 셀은 정책 계약이 실제 alert 두 건을 만드는지 확인하고, 둘째 셀은 전역 분포에 섞이면 숨는 맥락 이상을 드러냅니다. 어느 출력도 fault 확률은 아닙니다.
        """,
        "structure": """
        ### 이 코드가 파이프라인 어디에 놓이는가

        ```text
        sensor/events.parquet
         └─ contracts/mode_limits.yaml       A=55 · B=90 · owner · version
             └─ score/context_rule.py        ← 실습 1
                 └─ diagnostics/context_z.py ← 실습 2
                     └─ review/alert_queue.parquet
        ```

        detector보다 먼저 `machine`·단위·event time을 검사합니다. rule과 z-score는 서로 대체하는 정답이 아니라 맥락 계약이 무너졌는지 확인하는 두 관찰입니다.
        """,
        "prompt": """
        ### 프롬프트

        <span data-color="primary">**prompt &gt;**</span> 설비 A랑 B torque 경보 코드 만들어 줘. A 상한은 55, B는 90으로 따로 보고, 같은 데이터를 전역 z-score랑 mode별 z-score로도 비교해서 왜 판정이 달라지는지 보여 줘. 이건 고장 확률이라고 쓰면 안 됨.

        ### 하네스 — 맥락 이상 규칙

        ```markdown
        # contextual-anomaly.md
        ## 상황
        - 센서 사건 6건이며 한 행은 한 설비의 한 시점입니다.
        - 설비 A·B의 정상 torque 상한이 다릅니다.

        ## 계약
        - A 상한 55, B 상한 90과 정책 버전을 보존합니다.
        - alert는 조사 후보이며 fault label이나 확률이 아닙니다.

        ## 요구
        - mode별 상한 열과 alert 열을 함께 출력합니다.
        - 전역 z-score와 mode 내부 z-score를 같은 행에서 비교합니다.

        ## 금지
        - 전체 평균 하나를 정상 기준으로 고정하지 않습니다.
        - 결과 target이나 미래 정비 정보를 입력으로 쓰지 않습니다.
        ```

        **아래 셀** — 설비별 상한을 각 행에 매핑하고 torque와 비교해 조사 후보 수를 셉니다.
        """,
        "bridge": """
        ### 전환 — 규칙이 맞아도 분포 변화는 따로 봐야 합니다

        첫 셀에서 A의 65와 B의 95만 alert가 되어 workload는 2건입니다. 하지만 상한 rule은 운영팀이 이미 아는 위험 구간만 찾습니다. mode 내부에서 평소보다 얼마나 벗어났는지는 말하지 않습니다.

        둘째 셀은 **다른 fixture**를 씁니다. low·high mode 각각 5개 값이며, 50과 140을 전역 기준과 mode 내부 기준으로 동시에 재어 봅니다.

        **아래 셀** — 전역 z-score와 mode별 z-score를 계산해 전역 혼합이 숨긴 두 끝행을 찾습니다.
        """,
        "reading": """
        ### 읽는 법 — alert 두 건과 맥락 z-score 1.998을 함께 봅니다

        **코드에서 먼저 볼 곳**

        ```python
        frame["alert"] = frame["torque"] > frame["context_limit"]
        context_z[mask] = (values[mask] - values[mask].mean()) / values[mask].std(ddof=0)
        ```

        - **위험** — `machine.map(limits)`가 결측이면 비교 결과가 조용히 False가 될 수 있으므로 unknown mode를 먼저 차단해야 합니다.
        - **위험** — 작은 그룹의 z-score는 안정적인 고장 임계값이 아니라 분포 차이를 보여 주는 교육용 진단입니다.

        **출력에서 확인할 값**

        ```text
        alerts: 2
        row=4 value=50 global_z=-0.272 context_z=1.998
        row=9 value=140 global_z=1.612 context_z=1.998
        context alerts: [4, 9]
        ```

        - **판정** — 50은 전체에서는 평범해 보이지만 low mode 안에서는 가장 멉니다. 맥락을 계약에 넣어야 같은 숫자의 의미가 보존됩니다.
        - **한계** — alert와 z-score 모두 fault를 확정하지 않습니다. episode·정비 이력·사람 검토가 뒤에 필요합니다.
        """,
        "pitfalls": """
        ### 자주 하는 실수 — 코드에서는 이렇게 보입니다

        | 실수 | 코드에서의 모습 | 증상 |
        |---|---|---|
        | mode를 버림 | `frame["torque"] > 70` | B 정상값이 반복 alert가 되고 A의 위험값은 늦게 잡힙니다 |
        | 미등록 mode를 정상 처리 | `map(limits)` 뒤 결측 검사가 없음 | 새 설비가 조용히 조사 큐에서 사라집니다 |
        | 결과 target 누수 | `X`에 `machine_failure` 포함 | 회고 성능은 높지만 서빙 시점에 만들 수 없는 특징입니다 |
        | 점수를 확률로 표시 | UI에 `fault 90%` | 검토 우선순위를 고장 확률로 오해해 자동 정지를 유발할 수 있습니다 |
        """,
    },
    {
        "section": "isolation-forest",
        "prefix": "nb-isolation-forest",
        "code1": "ml-14-02-isolation-score",
        "code2": "ml-14-02-path-length",
        "situation": """
        ## 14.2 실습 — 라벨 없이 외곽 행부터 조사합니다

        ### 상황 — 정상 cluster 일곱 점과 멀리 떨어진 한 점이 있습니다

        센서 한 특징의 기준 표본 8행에서 정답 라벨 없이 조사 순서를 정해야 합니다. 일곱 값은 -0.2~0.2에 모여 있고 한 값만 3.0입니다. 목표는 고장을 선언하는 것이 아니라 고정 seed에서 **왜 3.0이 먼저 조사되는지** 재현하는 것입니다.

        **데이터 상황**

        | 항목 | 값 |
        |---|---|
        | 학습 행 | 8 — 중심 7점·외곽 1점 |
        | 모델 | IsolationForest, tree 8개, `max_samples=8` |
        | 판정 가정 | `contamination=0.125` — fault rate가 아닙니다 |
        | 검산 probe | 중심 0.0 · 경계 0.18 · 외곽 3.0 |

        **요청** — "외곽 행의 score와 tree별 path를 같이 보여 주세요."
        """,
        "approach": """
        ### 후보와 판단 — 거리 임계값이 아니라 무작위 고립을 검산합니다

        | 후보 | 이 상황에서 치르는 값 |
        |---|---|
        | 고정 거리 rule | 가장 설명하기 쉽지만 여러 특징·mode로 늘면 경계를 수작업 관리해야 합니다 |
        | IsolationForest score만 출력 | 빠르지만 왜 외곽점이 먼저인지 검산 근거가 없습니다 |
        | score와 tree path를 함께 출력 | 구현 내부를 한 번 더 읽어야 하지만 방향·seed·판정 경계를 확인할 수 있습니다 |

        **세 번째를 고릅니다.** 첫 셀은 라이브러리의 decision과 -1/1 계약을, 둘째 셀은 같은 원리를 다섯 tree의 방문 깊이로 확인합니다.
        """,
        "structure": """
        ### 이 코드가 파이프라인 어디에 놓이는가

        ```text
        reference/normal_window.npy
         └─ train/isolation_forest.py       model + feature order + seed
             ├─ score/raw.parquet          decision score, direction
             └─ diagnostics/path_probe.py  ← 실습 2, 릴리스 전 검산
                 └─ policy/review_queue.py
        ```

        모델 artifact와 alert policy를 분리합니다. `predict=-1`은 sklearn offset 아래라는 뜻이지 현장 고장 확정이 아닙니다.
        """,
        "prompt": """
        ### 프롬프트

        <span data-color="primary">**prompt &gt;**</span> 0 근처에 몰린 값 7개랑 3.0 하나로 IsolationForest 예제 만들어 줘. seed랑 tree 수 고정하고 decision score, -1 위치, probe별 tree path 깊이까지 찍어 줘. -1을 고장이라고 설명하지는 마.

        ### 하네스 — IsolationForest score 검산

        ```markdown
        # isolation-score-audit.md
        ## 상황
        - 라벨 없는 1차원 fixture 8행과 probe 3개를 사용합니다.
        - 외곽 행을 조사 큐에서 먼저 보낼 근거가 필요합니다.

        ## 계약
        - seed, n_jobs, max_samples, contamination을 고정합니다.
        - score 방향과 -1/1 의미를 출력에 명시합니다.

        ## 요구
        - 모든 행의 decision score와 label을 출력합니다.
        - 다섯 tree의 probe별 edge 수와 평균을 출력합니다.

        ## 금지
        - raw path 평균을 sklearn 공식 score와 동일시하지 않습니다.
        - contamination을 실제 고장률로 해석하지 않습니다.
        ```

        **아래 셀** — 중심 cluster와 외곽점에 decision score와 -1/1 판정을 붙입니다.
        """,
        "bridge": """
        ### 전환 — -0.205라는 결과만으로는 이유가 보이지 않습니다

        첫 셀은 3.0만 decision score -0.205, label -1이라고 알려 줍니다. 이 숫자는 조사 순서를 만들 수 있지만 무작위 분할 직관을 검산하기에는 부족합니다.

        둘째 셀은 같은 8행을 다시 fit하되 tree 수와 seed가 다른 **path 검산용 모델**을 씁니다. 배포 모델을 바꾸는 것이 아니라 원리를 확인하는 별도 진단입니다.

        **아래 셀** — 중심·경계·외곽 probe가 tree마다 방문한 edge 수를 세고 평균을 비교합니다.
        """,
        "reading": """
        ### 읽는 법 — decision 음수와 평균 path 1.0을 연결합니다

        **코드에서 먼저 볼 곳**

        ```python
        scores = model.decision_function(X)
        np.asarray(path.sum(axis=1)).ravel().astype(int) - 1
        ```

        - **위험** — 방문 node 수에서 root 하나를 빼야 edge 수가 됩니다. 이 보정을 빼면 모든 깊이가 1씩 커집니다.
        - **위험** — 서로 다른 라이브러리의 score 방향을 섞으면 가장 정상적인 행을 먼저 조사할 수 있습니다.

        **출력에서 확인할 값**

        ```text
        x=3.00 score=-0.205 label=-1
        mean depths: [3.0, 3.0, 1.0]
        forest labels: [1, 1, -1]
        ```

        - **판정** — 외곽 probe는 모든 tree에서 깊이 1로 빨리 고립되어 조사 후보가 됩니다.
        - **한계** — 공식 IsolationForest score에는 leaf 보정과 tree 평균이 더 들어갑니다. 이 셀은 메커니즘 검산이지 sklearn 재구현이 아닙니다.
        """,
        "pitfalls": """
        ### 자주 하는 실수 — 코드에서는 이렇게 보입니다

        | 실수 | 코드에서의 모습 | 증상 |
        |---|---|---|
        | score 방향 반전 | `np.argsort(scores)[::-1]` | 정상 행부터 조사 큐에 들어갑니다 |
        | seed를 기록하지 않음 | `random_state=None` | top-k 목록이 실행마다 흔들립니다 |
        | contamination을 고장률로 사용 | `fault_rate = contamination` | 정책 가정이 사실처럼 보고됩니다 |
        | -1을 자동 정지로 연결 | `if pred == -1: stop_machine()` | 검토 신호가 안전 제어 명령으로 승격됩니다 |
        """,
    },
    {
        "section": "lof-ocsvm-density",
        "prefix": "nb-lof-ocsvm-density",
        "code1": "ml-14-03-lof-outlier",
        "code2": "ml-14-03-novelty-boundary",
        "situation": """
        ## 14.3 실습 — train 내부 탐색과 신규 요청 판정을 분리합니다

        ### 상황 — 어제 표에서 이상점을 찾은 코드를 오늘 요청에 그대로 쓰려 합니다

        분석팀은 작은 정상 cluster와 외곽점이 든 train 표에서 LOF를 실행했습니다. 운영팀은 같은 객체로 신규 센서 요청을 `predict`하려 하지만 기본 `novelty=False`에는 그 serving 계약이 없습니다.

        **데이터 상황**

        | 항목 | train 탐색 | 신규 scoring |
        |---|---|---|
        | 입력 | 2차원 5행 | 정상 reference 100행 + probe 3행 |
        | 후보 | LOF 기본 모드 | LOF novelty · scaled OCSVM |
        | 출력 | train 내부 -1/1·negative factor | 신규 probe의 decision·-1/1 |
        | 금지 | 새 데이터 `predict` | 서로 다른 모델 score의 직접 평균 |

        **요청** — "탐색용 LOF와 서빙용 detector 코드를 헷갈리지 않게 나눠 주세요."
        """,
        "approach": """
        ### 후보와 판단 — 데이터 역할에 따라 detector를 나눕니다

        | 후보 | 이 상황에서 치르는 값 |
        |---|---|
        | LOF 기본 모드 | train 내부 후보를 잘 찾지만 신규 요청 경로가 없습니다 |
        | LOF `novelty=True` | 정상 reference 뒤 신규 요청을 score할 수 있지만 train 행에 같은 API를 재사용하면 해석이 달라집니다 |
        | StandardScaler + OCSVM | 비선형 정상 경계를 만들지만 scaling·gamma·표본 수 비용에 민감합니다 |

        하나를 만능으로 고르지 않습니다. 첫 셀은 **탐색**, 둘째 셀은 **신규 scoring 비교**로 역할을 분리합니다. 실제 선택은 시간 holdout·alert budget·latency로 결정합니다.
        """,
        "structure": """
        ### 이 코드가 파이프라인 어디에 놓이는가

        ```text
        offline/train_snapshot.npy
         ├─ explore/lof_outlier.py           ← 실습 1, train 전용
         └─ reference/approved_normal.npy
             ├─ serve/lof_novelty.joblib
             └─ serve/scaler_ocsvm.joblib    ← 실습 2
                 └─ policy/rank_adapter.yaml score name·direction·offset
        ```

        artifact에는 scaler와 score 방향을 함께 저장합니다. 두 detector의 숫자 크기는 공통 확률 단위가 아닙니다.
        """,
        "prompt": """
        ### 프롬프트

        <span data-color="primary">**prompt &gt;**</span> train 안에서 튀는 점 찾는 LOF 예제랑, 정상 train으로 새 요청 점수 내는 예제를 따로 만들어 줘. 두 번째는 novelty LOF랑 StandardScaler+OCSVM을 비교하고, score 숫자는 서로 평균하지 말아 줘.

        ### 하네스 — LOF 모드·신규 scoring

        ```markdown
        # lof-novelty-contract.md
        ## 상황
        - offline train 탐색과 online 신규 요청 판정을 분리합니다.
        - 정상 reference와 신규 probe의 데이터 역할이 다릅니다.

        ## 계약
        - 기본 LOF는 `fit_predict(X_train)`만 사용합니다.
        - 신규 scoring은 `novelty=True` 또는 scaler가 포함된 OCSVM artifact를 사용합니다.

        ## 요구
        - 모드별 허용 API와 score 방향을 출력합니다.
        - 같은 신규 probe에 두 모델의 label과 decision을 나란히 출력합니다.

        ## 금지
        - 기본 LOF로 신규 데이터를 predict하지 않습니다.
        - LOF와 OCSVM score를 같은 확률 단위로 합치지 않습니다.
        ```

        **아래 셀** — 기본 LOF로 train 내부 외곽점과 negative factor를 확인합니다.
        """,
        "bridge": """
        ### 전환 — 탐색 객체를 버리고 정상 reference로 다시 시작합니다

        첫 셀의 `[3, 3]`은 factor -23.574와 -1을 받았지만 `has predict: False`입니다. 이 객체를 서빙에 억지로 연결하지 않습니다.

        둘째 셀은 **데이터와 detector를 모두 바꿉니다.** 정상 reference 100행을 새로 만들고, 신규 probe 세 개만 novelty LOF와 scaler+OCSVM에 넣습니다.

        **아래 셀** — 두 serving 후보가 같은 probe를 어떻게 판정하고 서로 다른 score 범위를 내는지 비교합니다.
        """,
        "reading": """
        ### 읽는 법 — 같은 -1과 다른 score 범위를 구분합니다

        **코드에서 먼저 볼 곳**

        ```python
        labels = lof.fit_predict(X)
        OneClassSVM(kernel="rbf", gamma=0.1, nu=0.05)
        ```

        - **위험** — `novelty=False`와 `True`는 단순 옵션 차이가 아니라 train과 신규 데이터의 역할 계약이 다릅니다.
        - **위험** — OCSVM 앞의 `StandardScaler()`를 빼면 단위가 큰 특징이 RBF 거리를 지배합니다.

        **출력에서 확인할 값**

        ```text
        has predict: False
        LOF scores: [0.504, 0.16, -2.739]
        OCSVM scores: [0.448, 0.002, -1.506]
        ```

        - **판정** — 두 모델 모두 `[4, 4]`만 -1이지만 숫자 범위는 다릅니다. 일치한 label만으로 detector가 동일하다고 말할 수 없습니다.
        - **한계** — 작은 합성 fixture의 일치이며, 실제 detector 선택 증거는 시간 holdout과 운영 비용입니다.
        """,
        "pitfalls": """
        ### 자주 하는 실수 — 코드에서는 이렇게 보입니다

        | 실수 | 코드에서의 모습 | 증상 |
        |---|---|---|
        | LOF 모드 혼용 | 기본 객체에 `predict(X_new)` | API 오류 또는 train 해석과 다른 결과가 납니다 |
        | scaling 누락 | `OneClassSVM(...).fit(X_train)` | 큰 단위 특징이 경계를 지배합니다 |
        | score 직접 평균 | `(lof_score + svm_score) / 2` | 서로 다른 방향·범위가 의미 없는 숫자로 합쳐집니다 |
        | `nu`를 prevalence로 보고 | `expected_fault_rate = nu` | 경계 제약을 실제 고장률로 오해합니다 |
        """,
    },
    {
        "section": "contamination-alert-threshold",
        "prefix": "nb-contamination-alert-threshold",
        "code1": "ml-14-04-score-offset",
        "code2": "ml-14-04-alert-budget",
        "situation": """
        ## 14.4 실습 — 모델 판정과 하루 조사 용량을 분리합니다

        ### 상황 — `predict=-1`을 전부 ticket로 만들자 큐가 흔들립니다

        detector는 같은 행에 raw score와 decision을 내지만, 현장팀은 하루 처리 가능한 ticket 수가 정해져 있습니다. score 분포가 이동하면 고정 threshold는 workload를 바꾸고, contamination은 실제 고장률을 알려 주지 않습니다.

        **데이터 상황**

        | 항목 | 값 |
        |---|---|
        | detector 검산 | 정상 20행 + 외곽 2행, IsolationForest |
        | 잠긴 회고 fixture | 사건 12건·known fault 3건 |
        | 비교 budget | 2 · 4 · 6건 |
        | score 방향 | 회고 fixture는 클수록 우선, sklearn raw는 낮을수록 비정상 |

        **요청** — "score 방향과 offset을 검산하고, 조사 용량별 cutoff·포착 수를 보여 주세요."
        """,
        "approach": """
        ### 후보와 판단 — detector artifact와 policy artifact를 따로 둡니다

        | 후보 | 이 상황에서 치르는 값 |
        |---|---|
        | sklearn -1을 모두 alert | 구현은 짧지만 contamination 변경이 workload 변경이 됩니다 |
        | 고정 score threshold | 절대 위험 수준을 추적하지만 분포 drift 때 ticket 수가 흔들립니다 |
        | 설비·일별 top-k | workload는 고정되지만 cutoff가 내려가면 낮은 위험도 강제로 채울 수 있습니다 |

        먼저 `decision = raw - offset`을 계약 테스트로 고정하고, 운영은 top-k와 최소 score gate를 별도 정책으로 심의합니다. 둘째 셀은 top-k 절충만 보여 주며 자동 선택하지 않습니다.
        """,
        "structure": """
        ### 이 코드가 파이프라인 어디에 놓이는가

        ```text
        model/isolation_forest.joblib
         └─ contracts/score_direction_test.py ← 실습 1
             └─ score/replay.parquet
                 └─ policy/alert_budget.yaml  ← 실습 2
                     └─ review/daily_queue.parquet
        ```

        prediction log에는 `raw_score`·`offset`·`decision`·model version·policy version을 함께 남깁니다.
        """,
        "prompt": """
        ### 프롬프트

        <span data-color="primary">**prompt &gt;**</span> IsolationForest raw score랑 offset 관계 검산하는 코드 만들어 줘. 그다음 고장 라벨은 잠긴 회고 데이터에서만 열고 budget 2, 4, 6일 때 cutoff랑 precision이 어떻게 바뀌는지 보여 줘. contamination을 고장률이라고 쓰면 안 됨.

        ### 하네스 — score와 alert budget 분리

        ```markdown
        # anomaly-alert-policy.md
        ## 상황
        - detector score와 현장 review capacity를 서로 다른 artifact로 관리합니다.
        - 회고 label은 detector와 정책을 잠근 뒤에만 엽니다.

        ## 계약
        - sklearn raw는 낮을수록 비정상이며 `decision = raw - offset`입니다.
        - 회고 queue score는 클수록 먼저 조사하도록 명시합니다.

        ## 요구
        - 관계 오차·음수 decision 수·최저 raw 행을 출력합니다.
        - budget별 cutoff·포착 수·precision을 출력합니다.

        ## 금지
        - contamination과 실제 fault prevalence를 동일시하지 않습니다.
        - label을 threshold 선택 전에 열지 않습니다.
        ```

        **아래 셀** — sklearn score_samples·offset·decision_function의 관계와 방향을 검증합니다.
        """,
        "bridge": """
        ### 전환 — 모델의 -1 개수는 현장 용량이 아닙니다

        첫 셀은 관계 오차 0과 음수 decision 3개를 확인합니다. 이것은 model offset 계약이 맞다는 증거이지 하루 세 건을 조사해야 한다는 결론은 아닙니다.

        둘째 셀은 **잠긴 회고 정책 fixture**로 바뀝니다. score 방향도 클수록 우선으로 명시되어 있으므로 sklearn raw와 섞지 않습니다.

        **아래 셀** — budget을 2·4·6으로 바꾸며 cutoff·포착 수·precision의 교환을 읽습니다.
        """,
        "reading": """
        ### 읽는 법 — 관계 오차 0과 budget 4의 대가를 봅니다

        **코드에서 먼저 볼 곳**

        ```python
        np.max(np.abs(decision - (raw - model.offset_)))
        selected = order[:budget]
        ```

        - **위험** — 앞 셀 raw는 낮을수록 비정상, 뒤 셀 `anomaly_score`는 클수록 우선입니다. 이름과 방향 metadata를 함께 저장해야 합니다.
        - **위험** — top-k는 workload를 고정할 뿐 절대 위험 수준을 보장하지 않습니다.

        **출력에서 확인할 값**

        ```text
        relation max error: 0.000000
        negative decisions: 3
        budget=4 threshold=0.65 captured=3 precision=0.750
        ```

        - **판정** — budget 4는 known fault 세 건을 모두 담고 한 건의 false alert를 받아들입니다.
        - **한계** — 이 수치는 illustrative 회고 fixture이며 실제 현장 비용·고장률을 뜻하지 않습니다.
        """,
        "pitfalls": """
        ### 자주 하는 실수 — 코드에서는 이렇게 보입니다

        | 실수 | 코드에서의 모습 | 증상 |
        |---|---|---|
        | 방향 metadata 누락 | `sort_values("score", ascending=False)` | sklearn raw에서 정상 행이 선두가 됩니다 |
        | -1을 모두 ticket로 전환 | `queue = rows[pred == -1]` | contamination 변경만으로 workload가 급증합니다 |
        | top-k만 사용 | `order[:20]` 뒤 최소 score gate가 없음 | 조용한 날에도 낮은 위험 20건을 강제로 채웁니다 |
        | 회고 label 선공개 | label을 보고 budget 선택 | 같은 기간의 precision이 독립 평가가 아닙니다 |
        """,
    },
    {
        "section": "evaluation-scarce-labels",
        "prefix": "nb-evaluation-scarce-labels",
        "code1": "ml-14-05-precision-at-k",
        "code2": "ml-14-05-temporal-evaluation",
        "situation": """
        ## 14.5 실습 — 정답이 늦게 오는 조사 큐를 평가합니다

        ### 상황 — top score만 검토했더니 recall을 계산할 근거가 없습니다

        운영팀은 하루 다섯 건만 검토하며 fault 라벨은 정비가 끝난 뒤 늦게 성숙합니다. alert된 행만 보면 낮은 score 영역의 놓침을 관찰할 수 없고, 같은 기간을 보고 detector를 다시 고르면 회고 성능이 부풀어 오릅니다.

        **데이터 상황**

        | 항목 | 값 |
        |---|---|
        | queue fixture | 사건 20건·known fault 4건 |
        | budget 후보 | k=3 · 5 · 8 |
        | 시간 평가 | 과거 정상 200행 fit · 미래 100행 score |
        | 미래 label | 마지막 10행 — detector·threshold를 잠근 뒤에만 엽니다 |

        **요청** — "처리 용량별 precision·recall과 과거 fit→미래 평가 분리를 같이 보여 주세요."
        """,
        "approach": """
        ### 후보와 판단 — top-k와 시간 잠금을 함께 둡니다

        | 후보 | 이 상황에서 치르는 값 |
        |---|---|
        | alert 검토 결과만 집계 | 당장 쉽지만 낮은 score의 false negative를 보지 못합니다 |
        | random audit만 사용 | 전체 편향은 줄지만 높은 위험 사건의 운영 효율이 떨어집니다 |
        | top-k queue + random audit + 잠긴 시간 holdout | 검토 용량을 더 쓰지만 포착 효율과 놓침 추정을 분리할 수 있습니다 |

        실습은 세 번째 정책의 핵심 두 계산을 확인합니다. 첫 셀은 k별 포착 밀도, 둘째 셀은 라벨 잠금 순서를 검산합니다. random audit는 운영 계약에 남기되 이 작은 코드 fixture에서 임의 결과를 만들지 않습니다.
        """,
        "structure": """
        ### 이 코드가 파이프라인 어디에 놓이는가

        ```text
        score/daily_events.parquet
         ├─ review/topk_queue.py             ← 실습 1
         └─ review/random_audit.py
             └─ labels/evidence_ledger.parquet
                 └─ evaluation/time_lock.py  ← 실습 2
                     └─ reports/counts_intervals.json
        ```

        `pending`은 0이 아닙니다. label source·reviewer·maturity time·episode ID를 보존한 행만 평가에 사용합니다.
        """,
        "prompt": """
        ### 프롬프트

        <span data-color="primary">**prompt &gt;**</span> 라벨이 늦게 오는 이상탐지 평가 예제 만들어 줘. top-k 3, 5, 8에서 precision이랑 recall을 같이 찍고, 과거 정상으로만 fit한 뒤 미래 점수를 낸 다음 잠긴 라벨을 여는 순서를 코드로 보여 줘. pending은 정상 0으로 넣지 마.

        ### 하네스 — 희소 라벨 회고 평가

        ```markdown
        # sparse-label-evaluation.md
        ## 상황
        - review capacity가 작고 fault label은 지연·누락될 수 있습니다.
        - alert queue와 random audit의 표본 역할이 다릅니다.

        ## 계약
        - detector·threshold·k를 잠근 뒤 미래 label을 엽니다.
        - pending·proxy·confirmed label을 구분합니다.

        ## 요구
        - k별 TP count·precision·recall을 함께 출력합니다.
        - 과거 정상 fit과 미래 score·label 평가를 분리합니다.

        ## 금지
        - alert만 검토한 표본으로 전체 recall을 단정하지 않습니다.
        - 같은 holdout을 보고 detector를 반복 수정하지 않습니다.
        ```

        **아래 셀** — 잠긴 20건에서 k별 조사 ID·fault 수·precision·recall을 계산합니다.
        """,
        "bridge": """
        ### 전환 — k=5의 1.0 recall도 시간 누수를 막아 주지는 않습니다

        첫 셀에서 k=5는 fault 네 건을 모두 잡고 precision 0.8입니다. 그러나 detector와 k를 같은 label 표에서 골랐다면 이 숫자는 독립 성능이 아닙니다.

        둘째 셀은 **시간이 분리된 다른 fixture**를 씁니다. 과거 정상 200행으로 fit하고 미래 100행에 점수를 낸 뒤, 마지막에만 미래 label을 평가합니다.

        **아래 셀** — 과거와 미래를 섞지 않고 top-10 포착 수와 선택 ID를 확인합니다.
        """,
        "reading": """
        ### 읽는 법 — k 증가의 한계 이득과 라벨 잠금을 봅니다

        **코드에서 먼저 볼 곳**

        ```python
        selected = order[:k]
        ).fit(X_past_normal)
        ```

        - **위험** — k=8은 recall이 그대로 1.0인데 precision만 0.5로 떨어집니다. 더 많이 보는 것이 항상 더 좋은 정책은 아닙니다.
        - **위험** — `y_future`가 model fit이나 threshold 선택 앞에 나타나면 시간 holdout 계약이 깨집니다.

        **출력에서 확인할 값**

        ```text
        k=5 alerts=[1, 4, 7, 12, 2] faults=4 precision=0.800 recall=1.000
        k=8 alerts=[1, 4, 7, 12, 2, 8, 9, 5] faults=4 precision=0.500 recall=1.000
        top10 faults: 10
        ```

        - **판정** — 이 fixture에서는 k=5 뒤 추가 세 건의 한계 포착이 0입니다. 시간 분리 셀도 순서가 지켜졌음을 확인합니다.
        - **한계** — 미래 fault 10건이 잘 분리되도록 만든 합성 fixture라 실제 성능 근거가 아닙니다.
        """,
        "pitfalls": """
        ### 자주 하는 실수 — 코드에서는 이렇게 보입니다

        | 실수 | 코드에서의 모습 | 증상 |
        |---|---|---|
        | pending을 0으로 채움 | `fault.fillna(0)` | 미확정 사건이 정상으로 들어가 precision이 왜곡됩니다 |
        | alert 표본만 평가 | `reviewed = df[df.alert]` | 낮은 score의 놓침이 영원히 보이지 않습니다 |
        | 시간 역전 | 미래 label을 보고 parameter 선택 | 회고 성능이 재현되지 않습니다 |
        | 행 단위만 집계 | 연속 window를 각각 TP로 계산 | 한 fault가 여러 번 세어져 증거가 과장됩니다 |
        """,
    },
    {
        "section": "sensor-anomaly-ops-review",
        "prefix": "nb-sensor-anomaly-ops-review",
        "code1": "ml-14-06-alert-cooldown",
        "code2": "ml-14-06-monitor-feedback",
        "situation": """
        ## 14.6 실습 — 점수 다섯 개를 세 개의 조사 사건으로 묶습니다

        ### 상황 — 한 번의 이상 구간이 ticket 다섯 장으로 쪼개졌습니다

        센서가 임계선을 연속으로 넘을 때마다 ticket를 만들자 같은 현장 사건이 여러 번 호출됩니다. 동시에 최근 alert rate는 올랐지만 라벨이 성숙한 검토는 세 건뿐이라 detector drift와 실제 fault 증가를 구분할 수 없습니다.

        **데이터 상황**

        | 항목 | 값 |
        |---|---|
        | 시계열 | 0~13분의 센서 score 7행 |
        | 정책 | threshold 0.90 · cooldown 4분 — illustrative |
        | 모니터 | baseline·current score 각 8건 |
        | review | alert 5건 중 성숙 3건·pending 2건 |

        **요청** — "연속 hit를 episode로 묶고, 즉시 alert drift와 성숙 label 성능을 분리해 주세요."
        """,
        "approach": """
        ### 후보와 판단 — point alert보다 episode와 maturity를 고릅니다

        | 후보 | 이 상황에서 치르는 값 |
        |---|---|
        | hit마다 ticket | 구현은 쉽지만 alarm flood와 중복 비용이 큽니다 |
        | cooldown episode | workload를 줄이지만 너무 길면 서로 다른 fault를 합칠 수 있습니다 |
        | 자동 retraining | 빠르게 반응하지만 sensor 오류나 실제 fault regime를 정상으로 흡수할 수 있습니다 |

        **cooldown episode + 사람 검토를 고릅니다.** label 전에는 schema·score·alert rate를, 성숙 뒤에는 episode precision·recall을 봅니다. retraining은 shadow·canary·rollback 증거 뒤의 별도 심의입니다.
        """,
        "structure": """
        ### 이 코드가 파이프라인 어디에 놓이는가

        ```text
        ingest/schema_gate.py
         └─ detector/model_v*.joblib
             └─ policy/threshold_cooldown.yaml ← 실습 1
                 └─ review/evidence_queue
                     └─ labels/maturity_ledger ← 실습 2
                         └─ release/shadow_canary_rollback
        ```

        detector·policy·schema 버전을 prediction log에 같이 남깁니다. score drift가 보이면 재학습보다 단위·누락·중복·mode mix를 먼저 조사합니다.
        """,
        "prompt": """
        ### 프롬프트

        <span data-color="primary">**prompt &gt;**</span> 센서 score가 연속으로 threshold 넘을 때 cooldown으로 episode ticket 묶는 코드 만들어 줘. 그리고 최근 alert rate랑 성숙한 review precision을 따로 보여 줘. pending은 정상으로 세지 말고, 이 score를 고장 확률이나 자동 정지 명령으로 쓰지 마.

        ### 하네스 — 센서 이상 운영 심의

        ```markdown
        # sensor-anomaly-ops.md
        ## 상황
        - 연속 threshold hit가 중복 ticket를 만들고 있습니다.
        - label은 review·정비 이후 지연되어 성숙합니다.

        ## 계약
        - schema, detector, policy, episode, review evidence 버전을 함께 기록합니다.
        - pending feedback은 음성 label이 아닙니다.

        ## 요구
        - raw hit·emitted episode·suppressed 수를 출력합니다.
        - label 전 alert rate와 성숙 label precision을 분리합니다.

        ## 금지
        - score를 fault probability로 표시하지 않습니다.
        - alert flood만 보고 자동 재학습·설비 정지를 실행하지 않습니다.
        ```

        **아래 셀** — threshold hit를 4분 cooldown으로 묶어 발송 시점과 억제 수를 계산합니다.
        """,
        "bridge": """
        ### 전환 — ticket 수가 줄어도 detector가 좋아졌다는 뜻은 아닙니다

        첫 셀은 raw hit 다섯 개를 0·5·13분의 세 episode로 묶고 두 개를 억제합니다. 이것은 workload 정책의 효과이며 model 성능 개선이 아닙니다.

        둘째 셀은 **모니터링 snapshot과 feedback ledger로 데이터가 바뀝니다.** baseline·current score 분포와 성숙 여부가 있는 alert 다섯 건을 분리해 봅니다.

        **아래 셀** — 즉시 계산 가능한 alert rate와 label 성숙 뒤에만 계산 가능한 precision을 나눠 출력합니다.
        """,
        "reading": """
        ### 읽는 법 — suppressed 2와 pending 2를 서로 다른 상태로 봅니다

        **코드에서 먼저 볼 곳**

        ```python
        if row.score >= threshold and row.minute - last >= cooldown:
        mature = alerts[alerts["mature"]]
        ```

        - **위험** — cooldown은 중복 ticket를 억제하지만 score를 삭제하지 않습니다. 원시 log를 보존해야 정책을 replay할 수 있습니다.
        - **위험** — pending 두 건을 0으로 넣으면 성숙 precision 0.667의 분모와 의미가 바뀝니다.

        **출력에서 확인할 값**

        ```text
        emitted alerts: [0, 5, 13]
        suppressed: 2
        current alert rate: 0.375
        mature precision: 0.667
        pending labels: 2
        ```

        - **판정** — alert rate 상승은 즉시 관찰되지만 최근 성능은 pending이 성숙할 때까지 확정할 수 없습니다.
        - **한계** — 0.375와 0.667은 교육용 replay fixture입니다. 실제 release에는 현장 shadow·canary·사람 검토가 필요합니다.
        """,
        "pitfalls": """
        ### 자주 하는 실수 — 코드에서는 이렇게 보입니다

        | 실수 | 코드에서의 모습 | 증상 |
        |---|---|---|
        | hit마다 ticket | `for hit in hits: send(hit)` | 한 사건이 여러 호출로 쪼개져 alarm flood가 납니다 |
        | 잘못된 입력을 0으로 채움 | `sensor.fillna(0)` | data incident가 정상값 또는 모델 이상으로 위장합니다 |
        | pending을 정상 처리 | `fault=-1`을 0으로 치환 | 최근 precision이 거짓으로 안정됩니다 |
        | drift 즉시 재학습 | `if alert_rate_up: fit(current)` | 실제 fault regime를 정상으로 흡수할 수 있습니다 |
        | score로 자동 정지 | `if score > t: stop()` | 조사 우선순위가 고위험 제어 명령으로 승격됩니다 |
        """,
    },
]


doc = json.loads(NOTEBOOK.read_text(encoding="utf-8"))
code = {cell["id"]: cell for cell in doc["cells"] if cell["type"] == "code"}
new_cells = []
for group in GROUPS:
    prefix = group["prefix"]
    new_cells.extend([
        md(f"{prefix}-situation", group["situation"]),
        md(f"{prefix}-approach", group["approach"]),
        md(f"{prefix}-structure", group["structure"]),
        md(f"{prefix}-prompt", group["prompt"]),
        code[group["code1"]],
        md(f"{prefix}-bridge", group["bridge"]),
        code[group["code2"]],
        md(f"{prefix}-reading", group["reading"]),
        md(f"{prefix}-pitfalls", group["pitfalls"]),
    ])

assert len(code) == 12 and len(new_cells) == 54
doc["cells"] = new_cells
NOTEBOOK.write_text(json.dumps(doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("wrote", NOTEBOOK, "cells", len(new_cells))
