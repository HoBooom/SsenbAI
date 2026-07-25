# notes — ml/anomaly-detection (14장 이상탐지와 희귀 사건)

상태: `in_review` (발행 전 사람 검수 필수). 자료 정본: `chapters/14_이상탐지와_희귀_사건/`.

## 데이터 카드

- **AI4I 2020 Predictive Maintenance** — UCI. 10,000행, 6개 모델 입력 특징, `machine failure`
  + 5개 failure mode(TWF·HDF·PWF·OSF·RNF) target. **합성 데이터**(실제 산업 패턴을 반영하도록
  생성한 것으로, 실제 설비 측정 이력이 아님).
- 라이선스: **CC BY 4.0**. DOI: `10.24432/C5HS5C`.
- 사용 원칙(자료·concept 준수): 합성 규칙이 feature에 직접 반영되어 실제 공장보다 탐지가 쉬울 수
  있으므로 성능 수치를 실제 설비 성능 근거로 쓰지 않는다. `machine failure`·failure mode target은
  비지도 fit·feature selection·threshold에 넣지 않고, 잠긴 회고 window에서만 열어 precision@k·
  recall·lead time 평가에 쓴다(누수 방지).

## 시각자료 렌더 대장 (설계안 31 ↔ 렌더 31, frames 75장, 전량 1280×720)

렌더 스크립트: `visualizations/src/render_all.py` (단일 파일, 실행 시 `index.json` 자동 생성).
공용 헬퍼: `visualizations/src/_common.py`. 프레임 내 텍스트는 영문·mathtext만(한글 없음).
재현: `tools/viz/.venv/bin/python render_all.py` (py3.13/numpy2.5.1/sklearn1.9.0).

| 절(bound_section) | 설계안 | viz id | states |
|---|---|---|---|
| defining-anomalies | V1 정의 사슬 | defining-anomalies-v1 | high-load, low-load |
| | V2 세 anomaly 타임라인 | defining-anomalies-v2 | point, contextual, collective |
| | V3 원시→episode | defining-anomalies-v3 | cooldown2, cooldown4 |
| | V4 AI4I provenance | defining-anomalies-v4 | torque, tool_wear, machine_failure |
| | V5 학습창 오염 | defining-anomalies-v5 | window-clean, window-overlap-incident |
| isolation-forest | V1 무작위 cut 고립 | isolation-forest-v1 | outlier, inlier |
| | V2 tree path ledger | isolation-forest-v2 | probe-center, probe-edge, probe-outlier |
| | V3 raw→decision 변환 | isolation-forest-v3 | row-normal, row-outlier |
| | V4 rank 안정성·비용 | isolation-forest-v4 | stability, cost |
| | V5 잡음 차원 희석 | isolation-forest-v5 | noise0, noise10, noise100 |
| lof-ocsvm-density | V1 지역 밀도 outlier | lof-ocsvm-density-v1 | probe-local-outlier, probe-far-normal |
| | V2 k neighborhood | lof-ocsvm-density-v2 | k3, k10, k30 |
| | V3 LOF 두 모드 API | lof-ocsvm-density-v3 | outlier-mode, novelty-mode |
| | V4 RBF gamma·nu | lof-ocsvm-density-v4 | gamma-low, gamma-mid, gamma-high |
| | V5 scaling 전후 거리 | lof-ocsvm-density-v5 | raw, scaled |
| contamination-alert-threshold | V1 offset vs 운영 threshold | contamination-alert-threshold-v1 | strict, loose |
| | V2 contamination 꼬리 | contamination-alert-threshold-v2 | pct1, pct5, pct10 |
| | V3 방향 뒤집기 오류 | contamination-alert-threshold-v3 | lower-anomalous, higher-anomalous |
| | V4 threshold vs top-k drift | contamination-alert-threshold-v4 | baseline, shifted |
| | V5 비용 frontier | contamination-alert-threshold-v5 | cost-low, cost-high |
| evaluation-scarce-labels | V1 label 출처 합류 | evaluation-scarce-labels-v1 | maintenance, operator, downstream |
| | V2 top-k queue | evaluation-scarce-labels-v2 | k5, k10, k20 |
| | V3 queue+random audit | evaluation-scarce-labels-v3 | queue-only, queue-plus-audit |
| | V4 과거 fit·미래 평가 | evaluation-scarce-labels-v4 | month1, month2, month3 |
| | V5 같은 precision 다른 표본 | evaluation-scarce-labels-v5 | n4, n400, n400-clustered |
| sensor-anomaly-ops-review | V1 raw hit→episode ticket | sensor-anomaly-ops-review-v1 | cooldown-short, cooldown-long |
| | V2 schema gate | sensor-anomaly-ops-review-v2 | valid, unit-error, timestamp-reversal, missing-sensor |
| | V3 detector×policy matrix | sensor-anomaly-ops-review-v3 | hold-detector, hold-policy |
| | V4 reviewer evidence panel | sensor-anomaly-ops-review-v4 | episode-A, episode-B |
| | V5 alert–label 계보 | sensor-anomaly-ops-review-v5 | mature, pending |
| | V6 조기·지연 monitor | sensor-anomaly-ops-review-v6 | recent, mature |

- Part A(14.1~14.3, 15 viz)는 실 sklearn(IsolationForest·LOF·OCSVM, `random_state` 고정)으로
  path length·score_samples/offset_/decision_function·RBF contour를 계산해 렌더.
- Part B contamination-v1은 실 IsolationForest offset_(−0.591)을 사용. 그 밖 정책·비용·회고
  fixture는 결정론 하드코딩(자료의 "회고 실습용/고정 replay ledger" framing에 부합).

## 자료 대비 보정

- 없음(설계안 31 전량 렌더, 절·Flow·실습·viz 수 자료와 일치). concept·notebook·lesson·markdown 미수정.
- index.json은 render_all.py가 생성한 31 items(전량 frames). 모든 state frame 실재·1280×720.

## 판단 지점 (사람 검수 인계)

- `sensor-anomaly-ops-review-v3`(alert count 8/14/9/15)·`-v4`(feature deviation bar·service age)의
  수치는 정책 변경(+6)·detector 변경(+1)의 교육 포인트를 위해 고른 **내부 정합 illustrative 값**이며
  sklearn run 산출이 아니다(자료의 replay ledger framing과 일치). 실제 수치 결속이 필요하면 검수 시 지정.
- AI4I는 전 절에서 **합성 데이터**로 표기. 실제 공장 승인에는 현장 shadow·canary·사람 검토 증거를 요구
  하는 서술을 유지. anomaly score를 fault 확률/판정으로 표기하지 않음(정본 규칙 준수).

## 2026-07-24 · v2 표준 개선 라운드

14장 개선본 차분을 이식하고 시각자료를 DESIGN v2로 재렌더했습니다. 14.3(lof-ocsvm-density) 상단에 '주경로와 심화' 콜아웃을 넣고 OCSVM 두 소제목을 '(심화)'로 표기했으며, 14.6(sensor-anomaly-ops-review) flow 끝(한 줄 정리 앞)에 결제 도메인 코드 실습(IsolationForest 이상 점수 → alert budget top-k 조사 큐, precision@20 0.75·recall 1.00)을 code 블록(sklearn, static_output은 자료 출력 그대로)으로 이식했습니다. frames 31종 75장은 src의 구팔레트 hex를 v2 Paper&Ink 팔레트로 치환한 뒤 클라우드 matplotlib로 전량 재렌더했고(영문 전용·1280×720·결정론 유지), index.json은 렌더 스크립트가 재생성했습니다. 프론트 동기화 (concept/notebook/lesson/notes/index/assets.ts/frames)까지 반영, content_version 2.
