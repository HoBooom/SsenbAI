# 저작 노트 — ml.production-ml (17장 Production ML과 2026 하네스)

- 트랙/레벨: ml / L5 · slug `production-ml` · status `in_review`
- 소스(읽기 전용): `ssenbai_학습자료/기계학습/chapters/17_Production_ML과_2026_하네스/` (README + 01~07)
- 산출: concept.json(7절) · notebook.json(14셀=7절×2) · visualizations(42 설계 전량 frames) · lesson.json · notes.md
- 단일 구성 `variants.easy` 만 저작(변형/distractor/assessment 없음, v2 정책).

## 데이터 카드

- 학습 데이터: **UCI Online Retail II** (https://archive.ics.uci.edu/dataset/502/online+retail+ii), DOI `10.24432/C5CG6D`, **CC BY 4.0**. 영국 기반 비점포 온라인 소매 거래 2009-12-01~2011-12-09 기록. 2026년 실제 고객·상품·운영 성능을 주장하지 않습니다.
- 운영 이벤트(latency·drift·incident·dashboard·canary 등): **명시적 합성 telemetry**. 원 데이터에는 실제 API latency·배포 장애·drift alert가 없으므로 실제 관측처럼 꾸미지 않고 합성으로 표시합니다. 코드 셀 주석에 `Deterministic synthetic telemetry; not an Online Retail II observation.`를 자료 문면 그대로 유지.
- **MLflow는 현재 환경에 미설치·미실행**입니다. tracking·packaging·registry version·aliases·tags·serving contract 개념을 설명하되 실행했다고 가장하지 않습니다. registry alias/tag 실습(ml-17-07-registry-alias)은 local dictionary로 논리만 모사합니다.
- 배포·클라우드·도커·MLflow 명령은 실행 실습으로 만들지 않았습니다(17장 특이사항). 코드 실습은 전부 stdlib/numpy/pandas 결정론 시뮬레이션(JSON/hash/schema/telemetry/rollout)입니다.
- MLflow의 **deprecated model stages**를 새 설계 정본으로 쓰지 않고 alias/version tag/환경 분리를 사용한다는 자료 문면을 그대로 유지(창작·최신화 없음). NIST AI RMF 등 현재성 표현도 자료 문면대로.

## static_output 실측 (하드)

- 실행기: `tools/viz/.venv/bin/python` (py3.13.3 / numpy2.5.1 / pandas3.0.3). 각 셀 `full_solution`을 독립 실행(절 단위 자기완결) → stdout 문자 단위 채택.
- **자료 대비 차이 없음**: 14셀 전부 자료 static_output과 일치. 특히 hash류 실측 결과가 자료 예시와 동일:
  - `ml-17-01-manifest-hash` : `manifest sha256: 30b96c3d1f87003bc309db1864e8df6ce7c2025a4fac7239a4769574dc056921` (canonical bytes 329)
  - `ml-17-03-request-idempotency` : `idempotency key: c821b412ab80f454`
  - `ml-17-07-registry-alias` : `registry sha256: 2247cbfd49854b668cd4ecef16c9ae6b1c581da6cea84261190c90874599d88d`
  - PSI 실측 `psi: 5.102`, KS 실측 `ks_distance: 0.333`, pandas `to_string` 표 출력 등 모두 실측 일치.
- 재현 커맨드(예): `tools/viz/.venv/bin/python -c "<해당 셀 full_solution>"`. 검증 스크립트 `F-verify.py … --run`이 14셀 전부 실행해 `fails=0` 확인.

## 블록 계약 보정 (내용 불변 · 경계만, 공용 사양 §5)

1. **전 셀 공통**: 자료의 `block_split.blocks`가 "설명 문구"로 주어져 있어 **slot answers(코드)로 교체**. blocks == slot answers(문서 등장 순서), 각 answer 앵커 유일(count==1), 문서 순서 정합을 검증 스크립트로 확인.
2. `ml-17-03-latency-budget` s2: 자료 slot `np.percentile(latency_ms, 95)`는 full_solution에 2회 등장(p95 출력 + budget 비교)해 앵커 유일 위반 → 경계를 `np.percentile(latency_ms, 95):.1f`로 확장(내용 불변, count==1).
3. `ml-17-04-psi-monitor` s3: 자료 단일행 표기를 full_solution의 실제 2행 표기(`(current_distribution - baseline_distribution)\n    * np.log(current_distribution / baseline_distribution)`)에 맞춰 정확 부분문자열로 채택.
4. `ml-17-04-service-prediction` s2/s3/s4: 자료 slot은 큰따옴표(`telemetry["status"] == "schema_error"` 등)이나 full_solution 문면은 작은따옴표 → full_solution에 맞춰 작은따옴표로 정정(앵커 일치).
5. `ml-17-07-registry-alias` s2: full_solution의 2행 표기(`request["human_approved"]\n    and request["all_checks_passed"]`)에 맞춰 부분문자열로 채택.
- full_solution 자체는 자료 그대로 유지, slot 경계(부분문자열)만 조정.

## stack enum 매핑

| cell | 자료 stack | enum |
|---|---|---|
| ml-17-01-manifest-hash | python3,stdlib | python |
| ml-17-01-schema-check | python3,pandas | pandas |
| ml-17-02-deployment-choice | python3,pandas | pandas |
| ml-17-02-batch-idempotency | python3,pandas | pandas |
| ml-17-03-request-idempotency | python3,stdlib | python |
| ml-17-03-latency-budget | python3,numpy | numpy |
| ml-17-04-psi-monitor | python3,numpy | numpy |
| ml-17-04-service-prediction | python3,numpy,pandas | pandas |
| ml-17-05-ks-shift | python3,numpy | numpy |
| ml-17-05-retrain-trigger | python3,numpy,pandas | pandas |
| ml-17-06-shadow-delta | python3,numpy | numpy |
| ml-17-06-canary-rollback | python3,stdlib | python |
| ml-17-07-evidence-gate | python3,stdlib | python |
| ml-17-07-registry-alias | python3,stdlib | python |

- role은 자료값 그대로 전부 `practice`. intentional_error 전부 `false`. hints: 자료에 `hint` 필드 없음 → hints 필드 생략.
- `reveal_on_complete`: 자료값 그대로 `true` 채택(상위 사양 "자료값 그대로" 우선). ml-track v2 헤더는 false 권장이라 **판단 지점**으로 검수 인계.

## 시각자료 렌더 대장 (설계안 42 전량 렌더 · frames)

프레임 규격: matplotlib 1280×720 고정(figsize 12.8×7.2, dpi 100, webp, bbox 미지정), vizstyle 팔레트 인라인, 프레임 내 한글 0(영문 도메인어만), src 자기완결 커밋. viz_id = `{section_id}-v{n}` (자료 V17-n → v{n}, 절 offset 반영).

| 자료 | viz_id | bound_section | 상태 수 |
|---|---|---|---|
| V17-1 | artifact-registry-v1 | artifact-registry | 3 |
| V17-2 | artifact-registry-v2 | artifact-registry | 3 |
| V17-3 | artifact-registry-v3 | artifact-registry | 2 |
| V17-4 | artifact-registry-v4 | artifact-registry | 2 |
| V17-5 | artifact-registry-v5 | artifact-registry | 2 |
| V17-6 | artifact-registry-v6 | artifact-registry | 2 |
| V17-7 | deployment-form-selection-v1 | deployment-form-selection | 3 |
| V17-8 | deployment-form-selection-v2 | deployment-form-selection | 3 |
| V17-9 | deployment-form-selection-v3 | deployment-form-selection | 2 |
| V17-10 | deployment-form-selection-v4 | deployment-form-selection | 2 |
| V17-11 | deployment-form-selection-v5 | deployment-form-selection | 2 |
| V17-12 | deployment-form-selection-v6 | deployment-form-selection | 3 |
| V17-13 | serving-contract-v1 | serving-contract | 3 |
| V17-14 | serving-contract-v2 | serving-contract | 2 |
| V17-15 | serving-contract-v3 | serving-contract | 2 |
| V17-16 | serving-contract-v4 | serving-contract | 3 |
| V17-17 | serving-contract-v5 | serving-contract | 2 |
| V17-18 | serving-contract-v6 | serving-contract | 2 |
| V17-19 | monitoring-v1 | monitoring | 2 |
| V17-20 | monitoring-v2 | monitoring | 2 |
| V17-21 | monitoring-v3 | monitoring | 2 |
| V17-22 | monitoring-v4 | monitoring | 2 |
| V17-23 | monitoring-v5 | monitoring | 2 |
| V17-24 | monitoring-v6 | monitoring | 2 |
| V17-25 | drift-retraining-conditions-v1 | drift-retraining-conditions | 3 |
| V17-26 | drift-retraining-conditions-v2 | drift-retraining-conditions | 2 |
| V17-27 | drift-retraining-conditions-v3 | drift-retraining-conditions | 3 |
| V17-28 | drift-retraining-conditions-v4 | drift-retraining-conditions | 2 |
| V17-29 | drift-retraining-conditions-v5 | drift-retraining-conditions | 3 |
| V17-30 | drift-retraining-conditions-v6 | drift-retraining-conditions | 2 |
| V17-31 | rollout-security-v1 | rollout-security | 2 |
| V17-32 | rollout-security-v2 | rollout-security | 2 |
| V17-33 | rollout-security-v3 | rollout-security | 3 |
| V17-34 | rollout-security-v4 | rollout-security | 2 |
| V17-35 | rollout-security-v5 | rollout-security | 2 |
| V17-36 | rollout-security-v6 | rollout-security | 2 |
| V17-37 | retraining-ci-harness-v1 | retraining-ci-harness | 2 |
| V17-38 | retraining-ci-harness-v2 | retraining-ci-harness | 3 |
| V17-39 | retraining-ci-harness-v3 | retraining-ci-harness | 2 |
| V17-40 | retraining-ci-harness-v4 | retraining-ci-harness | 2 |
| V17-41 | retraining-ci-harness-v5 | retraining-ci-harness | 2 |
| V17-42 | retraining-ci-harness-v6 | retraining-ci-harness | 2 |

- 총 42 viz / 96 frames. 전량 frames(정적 상태 비교/토글) — 도식·DAG·표·diff·타임라인·matrix·state machine·ECDF/quadrant 이므로 결정론 SVG 인터랙션은 불필요(연속 조작-반응 학습 포인트 없음).
- output_visual_ref(자료 V17-n → viz_id) 셀 바인딩: manifest→v1, schema-check→artifact-registry-v3, deployment-choice→deployment-form-selection-v1, batch-idempotency→…-v2, request-idempotency→serving-contract-v4, latency-budget→serving-contract-v5, psi-monitor→monitoring-v4, service-prediction→monitoring-v2, ks-shift→drift-…-v2, retrain-trigger→drift-…-v5, shadow-delta→rollout-security-v2, canary-rollback→rollout-security-v3, evidence-gate→retraining-ci-harness-v4, registry-alias→retraining-ci-harness-v6.

## 판단 지점 (사람 검수 인계)

1. `reveal_on_complete: true` — 자료값 그대로 채택(상위 사양 우선). ml-track v2 헤더의 false 권장과 상충하므로 정책 최종 확인 요망.
2. `related_lessons: []` — 확신 없는 실재 레슨 링크는 비움(검수가 보완). prerequisites는 curriculum 정본대로 `ml.gradient-boosting-gbdt`, `programming.ai-data-pipeline`.
3. 합성 telemetry·MLflow 미실행·deprecated stage 표현은 전부 자료 문면 그대로. 문구 검수 시 "실제 관측처럼 읽히지 않는지" 최종 확인(라이선스 매트릭스 17장 주의).
4. 프레임 내 텍스트는 전부 영문 도메인어(manifest/schema/champion/alias/hash/shadow/canary/PSI/KS 등). 한글 해설은 concept의 visual `body_md`(관찰 명세 3요소)에만.

## 자료 대비 누락 계수 (0 = 정상)

- 절: 자료 7 = concept sections 7 = notebook 절 7 → 0
- 실습: 자료 14(절×2) = notebook cells 14 → 0
- 시각 설계안: 자료 42(절×6) = 렌더 42 → 0
- Flow: 각 절 Flow 01~10 전량 이관(메타 불릿·저작자 자체 점검은 학습자 비노출로 flow 미포함) → 0

## 자체 검증 결과 (F-verify.py --run)

`② sections OK(7) · ③ hooks 7/7 · ④ contract cells=14 · ⑥ binds OK · ⑦ viz 42==42 · ⑧ stack enum OK · ⑨ sections=7 practicals(14==14) viz(42==42) · ⑤ ran cells fails=0` → **PASS**.
