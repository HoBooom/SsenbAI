# notes — 18장 이탈 예측 서비스 출시 심의실 (`ml.churn-launch-review`, L5)

ML v2 재저작. 자료: `기계학습/chapters/18_이탈_예측_서비스_출시_심의실/`(읽기 전용). 단일 구성
`variants.easy`. assessment 미저작. 사람 검수 인계용 메모.

## 장 성격 (사람 검수 필수 문맥)

18장은 **개발 캡스톤이 아니라 동결 합성 evidence packet을 읽고 출시 결정을 내리는 정적 심의형**이다.
모든 score·label·FP/FN 단가·latency·error rate·dashboard·incident timeline·business cost는 **동결
합성 fixture**(실제 UCI 행·실제 회사 값 아님). 본문·시각자료·실습 주석에 "합성/frozen synthetic"
성격을 유지했고, 전 프레임에 `FROZEN SYNTHETIC FIXTURE` 배지를 넣었다. APPROVE fixture도 심의
규칙 시연일 뿐 실제 승인·traffic 전환이 아니다. 학습자에게 서비스 구축·배포를 요구하지 않는다.

## 데이터 카드 (자료 라이선스 결정 인용)

- **주 데이터: UCI Iranian Churn** — CC BY 4.0(DOI 10.24432/C5JW3Z). 시간 계약 = **9개월 관찰
  (month 1~9) → 3개월 gap(month 10~12) → month-12 churn label**. **gap 구간(month 10~12) 값은
  feature에 들어갈 수 없다**(누수). 3,150행 규모, 익명 고객 ID는 feature에서 제외. 이 레슨에서는
  실제 UCI 행을 번들하지 않고, 시간 구조를 월 index로 재구성한 **동결 합성 fixture**만 사용한다.
- **비교 데이터: UCI Online Retail II** — CC BY 4.0. **transfer 비교로만** 언급하며(거래 재구매·휴면),
  Iranian telecom churn 증거를 대신하지 않는다. entity·반품·시간 단위가 달라 새 cutoff·label 필요.
- **운영 dashboard·incident·latency·cost** = 모두 **명시적 합성값**. 실제 서비스 API·운영비·장애
  로그가 아니다(자료 매트릭스 18장 행·README 동결 합성 fixture 원칙 준수).
- 04절 모델 후보(Dummy/Logistic/RF/GBDT)는 `make_classification(seed 42)` **합성 데이터에서 실제
  sklearn 실행**(Iranian Churn 실제 성능이 아님).

## static_output 실측 (하드 규칙 — 전 셀 실행)

- 실행기: `tools/viz/.venv/bin/python` (py3.13 / numpy 2.5.1 / pandas 3.0.3 / sklearn 1.9.0).
- 12셀 전부 `full_solution`을 독립 실행해 문자 단위 채택. 재현:
  `.venv/bin/python -c "<cell full_solution>"`.
- **자료 대비 실측 차이 1건**: 04절 실습1 `ml-18-04-model-evidence` **GBDT AUC 자료값 0.933 →
  실측 0.931**(sklearn 1.9.0 HistGradientBoosting). 실측 채택하고 관련 시각자료
  `model-threshold-review-v1`(baseline ladder gbdt 상태)의 수치도 0.931로 보정. 나머지 11셀은 자료
  static_output과 실측이 정확히 일치(Dummy 0.500 / Logistic 0.858 / RF 0.914,
  pipeline replay `last [1.606, 0.0, 0.0, 1.0]` · `new [0.229, 0.0, 0.0, 0.0]`,
  packet digest `618b4f719183a9f0` 등). 본문 Flow 산문에는 특정 AUC 수치가 없어 보정 대상 없음
  (grep `0.933` = 0건).

## 블록 계약 보정 (공용 사양 §5 — 내용 불변, 경계만)

- 자료의 `full_solution`은 표시용 서식(멀티라인 DataFrame·인라인 print)이라 slots/blocks와 **문자
  단위로 불일치**했다(예: 02절 실습1은 slots가 중간 변수 `duplicate_ids`/`missing_tenure`를 쓰지만
  자료 full은 print 안에 inline). 계약(앵커 유일 `count==1`·문서 순서·blocks==slot answers)을
  만족시키기 위해, 각 셀 `full_solution`을 **imports + 슬롯 정답(s1→s2→s3) 결합**으로 정규화했다.
  코드 의미·출력은 불변(정규화 후 재실측으로 동일 출력 확인). `block_split.blocks == slot answers`,
  전 셀 앵커 count==1·문서 순서 통과.
- 자료 blocks는 이미 코드(설명 문구 아님)라 코드 교체 불요.

## stack enum 매핑 보정 (공용 사양 §5 — 하드 규칙)

자료는 12셀 stack을 모두 `python`으로 선언했으나, enum 매핑 하드 규칙(학습 대상 최상위 라이브러리
sklearn>pandas>numpy>python)에 따라 실제 사용 라이브러리로 보정:

| 셀 | 자료 stack | 채택 stack | 근거 |
|---|---|---|---|
| ml-18-01-timeline / -threshold-cost | python | `numpy` | numpy만 사용 |
| ml-18-02-row-audit / -time-audit | python | `pandas` | pandas 사용 |
| ml-18-03-pipeline-replay | python | `sklearn` | ColumnTransformer·OneHotEncoder |
| ml-18-03-schema-gate | python | `python` | stdlib dict만 |
| ml-18-04-model-evidence | python | `sklearn` | 실제 4후보 fit |
| ml-18-04-threshold-economics | python | `numpy` | numpy만 사용 |
| ml-18-05-alert-triage | python | `python` | stdlib dict만 |
| ml-18-05-delayed-label | python | `pandas` | pandas 사용 |
| ml-18-06-mandatory-gates | python | `pandas` | pandas 사용 |
| ml-18-06-packet-digest | python | `python` | hashlib·json stdlib |

role은 자료값 `practice` 그대로. `reveal_on_complete`는 자료값 `true` 그대로. hints는 자료 `hint`
단일 원소 배열.

## viz 렌더 대장 (자료 Vn ↔ viz_id ↔ 상태 수 ↔ frames)

전 42 설계안(6절 × 7)을 **전량 frames 렌더**(matplotlib, 1280×720 고정, ASCII·수식·영문 도메인어만,
프레임 내 한글 0). 공용 프리미티브 `src/_common.py` + 절·설계별 `src/{viz_id}.py`(데이터 하드코딩·
결정론). 표현은 전부 상태 토글 도식/표/타임라인/DAG/상태기계 → frames(연속 조작-반응 SVG 불요).

| bound_section | 자료 | viz_id | 상태 수 | 상태 |
|---|---|---|---|---|
| problem-contract | V1 | problem-contract-v1 | 2 | chain / shortcut |
| problem-contract | V2 | problem-contract-v2 | 2 | unit / overlap |
| problem-contract | V3 | problem-contract-v3 | 3 | m8 / m9 / m10 |
| problem-contract | V4 | problem-contract-v4 | 4 | contract-end / long-suspend / return / unknown |
| problem-contract | V5 | problem-contract-v5 | 3 | listed / cutoff / privacy |
| problem-contract | V6 | problem-contract-v6 | 3 | t03 / t05 / t07 |
| problem-contract | V7 | problem-contract-v7 | 2 | pending / arrived |
| data-room-audit | V1 | data-room-audit-v1 | 2 | complete / broken |
| data-room-audit | V2 | data-room-audit-v2 | 2 | match / mismatch |
| data-room-audit | V3 | data-room-audit-v3 | 2 | exact / valid-repeat |
| data-room-audit | V4 | data-room-audit-v4 | 2 | with-reason / no-reason |
| data-room-audit | V5 | data-room-audit-v5 | 3 | m8 / m9 / m10 |
| data-room-audit | V6 | data-room-audit-v6 | 2 | match / mismatch |
| data-room-audit | V7 | data-room-audit-v7 | 2 | group-split / row-split |
| safe-pipeline-assembly | V1 | safe-pipeline-assembly-v1 | 2 | fit / transform |
| safe-pipeline-assembly | V2 | safe-pipeline-assembly-v2 | 2 | train-only / leaked |
| safe-pipeline-assembly | V3 | safe-pipeline-assembly-v3 | 2 | seen-A / unseen-D |
| safe-pipeline-assembly | V4 | safe-pipeline-assembly-v4 | 2 | branch / joined |
| safe-pipeline-assembly | V5 | safe-pipeline-assembly-v5 | 2 | usage / plan |
| safe-pipeline-assembly | V6 | safe-pipeline-assembly-v6 | 2 | set-check / order-check |
| safe-pipeline-assembly | V7 | safe-pipeline-assembly-v7 | 2 | batch / single |
| model-threshold-review | V1 | model-threshold-review-v1 | 4 | dummy / logistic / rf / gbdt |
| model-threshold-review | V2 | model-threshold-review-v2 | 3 | coef / calibration / support |
| model-threshold-review | V3 | model-threshold-review-v3 | 2 | cfg-a / cfg-b |
| model-threshold-review | V4 | model-threshold-review-v4 | 2 | complete / empty |
| model-threshold-review | V5 | model-threshold-review-v5 | 3 | auc / calibration / cost |
| model-threshold-review | V6 | model-threshold-review-v6 | 2 | matrix / low-n |
| model-threshold-review | V7 | model-threshold-review-v7 | 3 | t03 / t05 / t07 |
| incident-response | V1 | incident-response-v1 | 3 | ready / missing / expired |
| incident-response | V2 | incident-response-v2 | 2 | baseline / breach |
| incident-response | V3 | incident-response-v3 | 2 | baseline / current |
| incident-response | V4 | incident-response-v4 | 2 | labeled / pending |
| incident-response | V5 | incident-response-v5 | 4 | t0 / t5 / t12 / t30 |
| incident-response | V6 | incident-response-v6 | 4 | healthy / degraded / rollback / verify |
| incident-response | V7 | incident-response-v7 | 3 | suspect / contain / notify |
| final-release-decision | V1 | final-release-decision-v1 | 2 | ok / broken |
| final-release-decision | V2 | final-release-decision-v2 | 2 | all-pass / security-fail |
| final-release-decision | V3 | final-release-decision-v3 | 2 | before / after |
| final-release-decision | V4 | final-release-decision-v4 | 3 | fail / owner / re-review |
| final-release-decision | V5 | final-release-decision-v5 | 3 | prohibited-use / legal / non-actionable |
| final-release-decision | V6 | final-release-decision-v6 | 2 | match / mismatch |
| final-release-decision | V7 | final-release-decision-v7 | 2 | all-pass / one-fail |

합 42 viz · 103 프레임. 재렌더: `cd visualizations/src && <repo>/tools/viz/.venv/bin/python {viz_id}.py`
(각 파일이 상위 `visualizations/frames/{viz_id}/`에 상태별 webp 생성). 팔레트·프리미티브는 `_common.py`.

## 판단 지점 (사람 검수 인계)

- **동결 합성 fixture 문면 검수**: dashboard(p95 145ms·error 0.04·score mean 0.52), incident timeline,
  business cost, latency가 실제 관측처럼 읽히지 않는지 최종 확인(자료 사람 검수 항목). 각 실습
  `provenance`·시각 프레임 배지·본문 08절/장애 dashboard Flow에 합성 성격을 유지했으나 최종 육안 확인 필요.
- **mandatory gate 판정 규칙**: schema·slice·latency·security·privacy·rollback 중 하나라도 실패면
  HOLD(평균 금지). 06절 실습1·V2·V7, 본문 Flow 02/09가 이 규칙 문면을 유지하는지 확인.
- **GBDT AUC 0.931**(실측)로 본문·viz 정합. 자료 0.933 잔존 없음(grep 확인).
- **Manim 미사용**: 전 도식이 표/체인/타임라인/DAG/상태기계라 matplotlib로 충분(math-track 기하
  Manim 규정은 해당 없음). SVG 인터랙션 미사용(연속 조작-반응 학습 포인트 없음).
- Iranian Churn 9→gap3→month12 timeline(V3/누수 달력)은 결정론 월 index. 임의 timestamp 세분화 금지.

## 자료 대비 누락 계수 (0이어야 정상)

- 절: 자료 6 = concept 6. **누락 0.**
- Flow: 각 절 10개(01~10) 전부 subheading+본문으로 이관(합 60). **누락 0.**
- 실습: 자료 12(6절×2) = notebook cells 12. **누락 0.**
- 시각자료 설계: 자료 42(6절×7) = 렌더 42. **누락 0.**
- 훅(`어디에 쓰이나요?`): 6/6절. 학습 목표·TL;DR(각 절 Flow 01) 이관 완료.
- meta 불릿(형식·경험 경계)·`## 저작자 자체 점검`은 학습자 비노출이라 flow 미포함(정상).

## 자기 검증

`F-verify.py churn-launch-review <matdir> --run` → **PASS** (①JSON ②섹션 6 ③훅 6/6 ④블록 계약
12셀 ⑤실측 fails=0 ⑥binds ⑦viz 42 ⑧stack enum ⑨누락 0).
