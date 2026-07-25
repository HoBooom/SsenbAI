# 저작 노트 — ml.splits-baselines-leakage (3장 분할·기준선·누수)

- **트랙/레벨**: ml / L1, slug `splits-baselines-leakage`, status `in_review`(발행 아님, 사람 검수 대기).
- **정본 자료**: `/Users/hobongs/Desktop/ssenbai_학습자료/기계학습/chapters/03_분할_기준선_누수/` (읽기 전용). 6개 절 md + README.
- **구성**: concept.json(6 섹션, `body.flow` [text/visual] 블록) + notebook.json(12 실습, 단일 `easy` 구성) + visualizations(31 자료: 25 frames + 6 결정론 SVG) + lesson.json + notes.md. assessment/applied/golden 미저작(v2 정책).
- **개념 본문 = 자료 Flow 시퀀스 이관**: 각 절의 훅(`어디에 쓰이나요?`)·TL;DR·Flow 산문·`한 줄 정리`를 순서대로 flow 블록으로 옮기고, 각 시각자료 설계(VN)를 자료의 삽입 위치에 visual 블록으로 배치했습니다. 훅 문면은 자료 그대로입니다.

## 데이터 카드 (provenance)

| 데이터 | 사용 | 출처·주의 |
|---|---|---|
| Wisconsin Diagnostic Breast Cancer (WDBC) | 3.1 분할, 3.4 Dummy baseline, 3.6 learning curve·seed 변동 | scikit-learn 내장 복사본(`load_breast_cancer`). 원본은 UCI ML Repository. **진단·임상 배포 성능으로 해석 금지** — 본문·관찰에 교육용임을 명시. 569 표본·30 수치형 feature, 타깃 1=양성(benign) 약 63%. |
| UCI Human Activity Recognition (HAR) | 3.2 group split **설명 맥락만** | 사람별 반복 측정을 나눠야 하는 예시로만 인용. 코드 행은 합성 customer fixture(12행). UCI 행 미복제. |
| UCI Bike Sharing | 3.3 시간 분할 **설명 맥락만** | 날짜·시각별 대여량 예측 맥락만 인용. 코드 수요량은 합성 10행 fixture. |
| UCI Bank Marketing | 3.5 leakage **설명 맥락만** | `duration`이 통화 종료 후에만 가용하다는 원 데이터 문서 주의를 feature audit로 재구성. 코드 행은 합성 feature metadata. |
| 물류 주문 fixture | 3.4 규칙·업무 baseline | 거리·약속 일수·지연 라벨을 저작자가 고정한 8행 교육용 데이터. 실제 물류 성능 아님. |
| 합성 leakage fixture | 3.5 target leak 실습 | `np.random.default_rng(42)`로 생성한 200행. 누수 효과 분리용, 실제 업무 성능 아님. |

fixture 수치를 실제 도메인 성능으로 해석하지 않습니다(본문 관찰마다 명시).

## static_output 실측 (하드 규칙)

- 실행 환경: `tools/viz/.venv/bin/python` = **py3.13.3 / numpy2.5.1 / pandas3.0.3 / sklearn1.9.0 / xgboost3.3.0**.
- **자료는 scikit-learn 1.6.1에서 검증**되었고 venv는 **1.9.0**입니다. WDBC accuracy·split 개수가 달라질 수 있어 12셀 전량 재실행했습니다.
- **결과: 12/12 셀 모두 자료의 static_output과 문자 단위 일치(diff 0).** 버전 상승(1.6.1→1.9.0)에도 WDBC 로지스틱/RandomForest/learning_curve/Dummy 및 합성·fixture 셀 출력이 모두 동일했습니다 → **자료값을 그대로 실측 채택**, 본문 인용 수치(0.629/0.500, 0.567/1.000, gap 0.022/0.014/0.009, seed 0.958±0.012 등) 보정 불필요.
- 재현 커맨드(각 셀 자기완결, 자료 설계대로 독립 실행):
  ```
  # 12개 셀을 개별 스크립트로 실행해 stdout이 notebook.json의 static_output과 일치하는지 비교
  /Users/hobongs/Desktop/SsenbAI/tools/viz/.venv/bin/python <각 cell full_solution>
  ```
  전량 실측 스크립트: 저작 시 scratch에서 12셀 실행 → 본 notes의 표와 일치 확인.

## 블록 계약 (단일 easy 구성)

- 12셀 모두 `implementations:[{stack, role, variants:{"easy":{...}}}]` — 난이도 키 1개(`easy`), distractor 없음, `reveal_on_complete: true`(**자료 값 그대로**), `hints`는 자료 `hint` 1개를 단일 원소 배열로.
- slot 답은 full_solution의 **정확한 부분 문자열**(줄 범위 추출)로 정의 → 각 답 `count==1`(앵커 유일)·문서 순서·비중첩·`blocks==slot answers`를 빌드시 assert 통과. 자료 명세가 계약을 위반한 곳은 없었음(경계 보정 불필요).
- **stack enum 단일 매핑**(학습 대상 최상위 lib): train_test_split/LogisticRegression/Dummy/RandomForest/TimeSeriesSplit/learning_curve 셀 → `sklearn`; pandas만 쓰는 셀(3.3 cutoff, 3.5 feature audit) → `pandas`. 결과: sklearn 10 · pandas 2. role은 자료대로 전부 `practice`.

## 시각자료 렌더 대장 (설계안 31 = 렌더 31)

- 표현 판단: 정적/상태 비교 → **frames**(matplotlib → 1280×720 webp, 프레임 내 한글 0, vizstyle 팔레트), 연속 조작-반응(슬라이더/카드 배치/트리 탐색) → **결정론 SVG**(inline SVG+JS, 외부 참조 0, Math.random/Date 금지, sandbox 선언).
- **frames 25**: test-budget-gauge, split-audit-panel, selection-log-report, row-shuffle-baskets, stratify-ratio-mirror, group-measurement-placement, group-stratify-tension, time-reversal-shuffle, label-horizon-gap, expanding-vs-rolling, backtest-score-calendar, dummy-three-strategies, accuracy-balance-mirror, baseline-ladder, metric-ranking-shift, baseline-contract-card, full-vs-asof-aggregate, scaler-crossing-split, selection-max-boxplot, feature-lifecycle-cards, leakage-score-cliff, growing-train-cards, learning-gap-ribbon, seed-scatter, improvement-vs-variation-scale.
- **SVG 6**: split-roles-cards, two-stage-split-ratio, deployment-question-tree, cutoff-timeline, target-copy-detour, extrapolation-fan.
- 데이터 결속: split-audit-panel(비층화 3분할 seed 42/1/7 → 341/114/114 · 비율 드리프트 0.633/0.614/0.623·0.619/0.649/0.632·0.592/0.711/0.649, venv 실측), selection-log-report(0.939/0.974/0.991→C1.0→test 0.982), stratify-ratio-mirror·row-shuffle-baskets(seed 10/0/3), accuracy-balance-mirror(0.629/0.500), leakage-score-cliff(0.567/1.000), learning-gap-ribbon·growing-train-cards(91/227/455, gap 0.022/0.014/0.009), seed-scatter(0.958±0.012, 0.937~0.979), improvement-vs-variation-scale(0.003/0.012/0.010) 모두 자료·실측 수치와 결속.

## 자료 대비 보정 (typo)

전사 과정에서 자료의 명백한 오타만 조용히 교정(내용 불변): "어려움를→어려움을"(3.3 Flow02), "무작성→무작위성"(3.6 Flow06·07·TL;DR), "더 나다고→더 낫다고"(3.6 Flow09), "본뜨→본뜬"(3.2 Flow05), "바뀌 날짜→바뀐 날짜"(3.4 Flow09), "나눌 자체가→나누는 것 자체가"(3.2 Flow03). 수치·코드·개념은 무변경.

## 판단 지점 (사람 검수 인계)

1. **활용 상태 선언 미부착(의도)**: ml-track §3의 '활용 상태 선언'은 모델·기법 장 대상입니다. 3장은 분할·기준선·누수 **방법론 장**으로 특정 모델이 없고 자료에도 선언이 없어, "자료에 없는 내용 창작 금지"에 따라 부착하지 않았습니다. (해당 방법론은 전 모델 공통·상시 사용.)
2. **prerequisites 축소**: 커리큘럼은 `ml.data-contract-eda`·`programming.pandas-features`를 권장 선행으로 둡니다. 그러나 `ml.data-contract-eda`는 아직 저작 콘텐츠가 없어(디렉토리 부재), "실재 레슨만" 규칙에 따라 lesson.json에는 `programming.pandas-features`만 남겼습니다. `ml.data-contract-eda` 저작 후 리더가 prerequisites에 추가 검토 필요. related_lessons는 명확한 실재 대상이 없어 생략.
3. **flow visual 배치**: 자료의 삽입 위치(Flow XX 뒤)를 그대로 따랐습니다. 방법론 장 특성상 수식이 거의 없어 수식 6단계의 '② 시각' 강제 대상이 아니며, visual은 자료 설계 그대로 배치(억지 아님).
4. **frames 상태 수치의 결정론**: 데이터 결속 frames는 venv sklearn/numpy로 실측한 값을 사용했고, seed·fixture가 소스에 하드코딩되어 재렌더 재현 가능합니다. 프레임 내 한글 0 원칙상 모든 라벨을 ASCII/mathtext로 표기했으므로 육안 검수 시 한글 부재를 확인해 주세요.
5. **SVG 결정론**: 6개 인터랙션은 Math.random/Date/외부 참조 없이 고정 매핑·고정 데이터로 동작합니다. JS 비활성 시 초기 정적 상태로도 의미가 성립하도록 저작했습니다.

## 커버리지 계수 (자료 대비)

- 절: 6/6 (train-val-test-split · random-stratified-group-split · time-based-split · baseline-models · leakage-catalog · generalization-diagnostics — 커리큘럼 sub_topics 순서·id 일치).
- Flow: 3.1~3.6 = 11·11·11·11·12·11 = 67개 전량 flow 블록으로 이관.
- 실습: 12/12 (절당 2), 단일 easy 구성, static_output 실측 일치.
- 시각자료 설계: 31/31 렌더(25 frames + 6 SVG).

## 2026-07-24 v2 표준 개정

DESIGN.md v2(2026-07-24)에 맞춰 개정했다: 인터랙티브 HTML 6종(split-roles-cards·two-stage-split-ratio·deployment-question-tree·cutoff-timeline·target-copy-detour·extrapolation-fan)을 v2 스켈레톤(토큰 :root·영문 전용·step 버튼 유한 상태·readout 카드·결정론 fixture)으로 전부 재작성하고, frames 25종을 v2 팔레트로 재렌더했다(구팔레트 hex 치환 포함). 3장 md에는 '주경로와 심화' 콜아웃이 없어 concept.json 본문은 변경하지 않았다. index.json sandbox(allow-scripts, default-src 'none' CSP)는 기존 값 검증 완료. playwright pageerror 0·외부 요청 0·seed 게이트 통과. content_version 1→2.
