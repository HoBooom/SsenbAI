# 저작 노트 — ml.splits-baselines-leakage (3장 분할·기준선·누수)

- **트랙/레벨**: ml / L1, slug `splits-baselines-leakage`, status `in_review`(발행 아님, 사람 검수 대기).
- **정본 자료**: `/Users/hobongs/Desktop/ssenbai_학습자료/기계학습/chapters/03_분할_기준선_누수/` (읽기 전용). 6개 절 md + README.
- **구성**: concept.json(6 섹션, `body.flow` [text/visual] 블록) + notebook.json(12 실습, 단일 `easy` 구성) + visualizations(31 자료: 25 frames + 6 결정론 SVG) + lesson.json + notes.md. assessment/applied/golden 미저작(v2 정책).
- **개념 본문 = 자료 Flow 시퀀스 이관**: 각 절의 훅(`어디에 쓰이나요?`)·Flow 산문·`한 줄 정리`를 순서대로 flow 블록으로 옮기고, 각 시각자료 설계(VN)를 자료의 삽입 위치에 visual 블록으로 배치했습니다.
- **2026-07-30 카드뉴스 전환**: 절당 블록을 27~30 → 53~59로 잘게 쪼개고 설명을 개조식으로 바꿨습니다. 자료의 TL;DR 블록은 삭제하고 그 내용을 본문 개조식·`한 줄 정리`로 분산 보존했습니다(6개 절 전부 대조 확인). 절 훅은 자료 문면 대신 숫자가 붙은 실패 장면으로 재작성했고, 절당 `쉽게 풀어보기 — <질문>` 접기 5~6개(`default_open: false`, 깊이 1)를 신설해 "왜 그런가"를 담았습니다. 접기를 열지 않고 본문만 읽어도 각 절 학습 목표에 도달합니다.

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

## 2026-07-31 「코드로 이해하기」 전면 고도화 (notebook.json)

**지시**: 실습 영역을 단순 코드 실행이 아니라 실무 역량을 올리는 영역으로. 문제 상황·데이터 상황 → 왜 이 접근(버린 대안 포함) → 아키텍처·파이프라인·폴더 → 주석 달린 코드 → 시각화된 결과 → 프롬프트·자주 하는 실수 → 하네스화.

**규율 정본**: `curriculum-authoring/references/notebook-authoring.md`(7파트 셀 그룹) · `_workspace/contracts/notebook-cell-outputs.md` §2 (`outputs[]`).

- **셀 12 → 45** (markdown **33 신설**, code 12 유지). 기존 코드 셀 id는 하나도 바꾸지 않았고 `concept.json`은 `binds_cells`만 갱신했다(본문·visual·접기 무변경). 렌더 순서는 `SectionView.tsx`가 `binds_cells` 배열 순서를 따르므로 markdown/code를 그 배열에서 교대 배치했다.
- **파트 6·7의 출처**: 3장 개념에는 하네스 소제목이 0곳이라 이전할 삭제분이 없다. 프롬프트·실수·하네스는 **각 절의 실제 사고 장면에서 새로 도출**했다 — 1절 test 반복 열람, 2절 group 무시·`groups=` 누락·ID를 feature로, 3절 `sort_values` 누락·`gap=0`, 4절 baseline 누수(기준선이 *높아지는* 방향)·지표 사후 선택, 5절 `SELECT *`·`fit_transform` 위치, 6절 최고 seed 보고·raw estimator 곡선. 하네스는 `split_index.json`·`assert_group_disjoint`·`time_audit`·`baselines.yaml`+`test_index_hash`·`feature_contract.csv`·실험 리포트 템플릿.
- **코드 셀 재작성**: 12셀 모두 `print` 나열을 **감사 DataFrame**으로 바꾸고 "왜"를 설명하는 주석을 넣었다. `static_output`은 `tools/viz/.venv`(sklearn 1.9.0 / pandas 3.0.3)에서 **전량 실측**했고 개념 본문 수치와 일치한다(341/114/114·0.628/0.623/0.632, 0.629/0.500, 0.567/1.000, 91·227·455 gap 0.022/0.014/0.009, 0.958±0.012 / 0.937~0.979). 학습곡선 gap은 반올림 전 값끼리 빼야 자료의 0.022/0.009가 나온다(먼저 반올림하면 0.021/0.008).
- **`outputs[]` 첫 사용**: table 11 · image 3 · stream 6. `static_output`은 전 변형에서 그대로 필수 유지(평문 폴백·스크린리더·골든 기준).
- **이미지 3장**: `ml-03-03-time-series-split`(fold 타임라인 1400×560) · `ml-03-06-learning-curve`(1200×720) · `ml-03-06-seed-variability`(1200×640). 재현 소스 `outputs/src/*.py`(Agg·고정 figsize/dpi=200·`facecolor="white"`·`bbox_inches` 미사용·시드 고정). **라스터 안 텍스트는 영문**이다 — 계약 §5.2가 셀 출력 라스터를 "학습자의 주피터가 실제로 만들 그림"으로 규정하므로, 한글 폰트 설정이 없는 환경에서 두부가 될 라벨을 넣지 않았다. 뜻은 한글 `alt`·`caption`이 싣는다(개념 `visualizations/`의 한글 원칙과 적용 대상이 다르다).
- **파트 생략**: 7파트는 6개 절 모두 유지했다. 코드 셀 사이의 연결 markdown(bridge)은 두 번째 셀이 **데이터·모드를 바꾸는 3개 절에만** 두었다(2절 20행→고객 12행, 4절 WDBC→배송 8건, 5절 재현→계약 검사). 1·3·6절은 구조 셀이 실습 ①②를 이미 지정해 bridge가 중복이라 넣지 않았다.
- **2026-07-31 채점 반영(FAIL 0 · 3건 보완)**: ① 1절 `grep -c "y_test"`가 같은 그룹의 모범 답안(분할 줄 + 최종 보고 줄 = 2회)에서 오탐 나는 것을 확인해 `grep -c "accuracy_score(y_test"`(모범 답안 1회)로 좁히고, 왜 이름이 아니라 평가 호출을 세는지를 본문에 남겼다. 같은 유형 점검에서 3절 `time_audit` ③④·`is_monotonic_increasing`, 4절 `test_index_hash` 단언이 실습 fixture에는 없는 열을 가리킬 수 있어 **적용 범위를 명시**했다(오탐이 아니라 KeyError 유형). ② 이미지 3셀 `static_output` 끝에 `[matplotlib figure] …` 한 줄 추가 — 계약 §2.1의 폴백·스크린리더·골든 경로에서 그림이 사라지지 않게 한다(2장 형태 정본). ③ 6절 `mean=0.958`이 상황의 "후보 A 0.958"과 같은 숫자라 A/B 비교로 오독될 여지를 `구조` 셀의 "아래 두 셀이 재현하지 않는 것" 문단으로 해소 — 셀은 **후보 A 하나**만 돌려 결론의 오른쪽 항(흔들림 0.012)만 만들고, 왼쪽 항(차이 0.003)은 B로 한 번 더 돌려야 나온다는 점을 명시(수치 무변경).
- **검증**: `validate_concept.py` 통과 · 백엔드 `_validate_outputs`(V17~V23) 위반 0 · `block_split.blocks == [slot answers]`·유일 연속 부분문자열·문서 순서 전량 통과 · `binds_cells` 총집합 == 셀 id 집합(45, 중복 0) · 선언 `width/height` == 실제 webp 픽셀 · `sync-viz-assets.py`로 `frontend/public/content/ml/splits-baselines-leakage/outputs/` 3파일 반영 · 프론트 미러(`frontend/src/content/...`) 동기화.

## 2026-08-01 「코드로 이해하기」 사고 흐름 재구성 (notebook.json)

**지시**: 실습 그룹을 "문제 → 후보와 판단 → 구조 → 프롬프트와 하네스화 판단 → 코드 → 읽는 법 → 실수 → (하네스)"의 **한 줄기 사고 흐름**으로 다시 놓는다. 코드 셀이 맨몸으로 시작하지 않게 직전 markdown이 리드인 한 줄로 끝난다. 형태 정본은 4장 `feature-engineering-pipeline/notebook.json`(파일럿).

- **셀 45 → 58.** 신설 15(`-prompt` 6 · `-reading` 6 · `-bridge` 3), 삭제 2(`-harness` 1·4절). 코드 셀 12개의 `full_solution`·`slots`·`block_split`·`static_output`·`outputs`는 **한 바이트도 건드리지 않았다**(실측 대조본과 diff 0 확인). `concept.json`은 `binds_cells` 6줄만 갱신.
- **절 내 순서(전 절 동일)**: `situation → approach → structure → prompt → code① → bridge → code② → reading → pitfalls → (harness)`.
- **`-prompt` 신설**: 기존 `-pitfalls` 셀 앞머리에 있던 「이 상황에서 쓸 프롬프트」를 그대로 떼어 옮기고(문면 무변경), 뒤에 **하네스화 판단**과 코드① 리드인을 붙였다. `-pitfalls`는 「자주 하는 실수」 표부터 시작한다.
- **하네스화 판단 — "안 한다" 2절.**
  - **1절(안 한다)**: 배타성 assert는 `train_test_split`이 구조로 보장해 *실패할 수 없고*, 비율 임계 0.05는 근거 없이 고른 숫자이며, 실제로 사고가 난 "test 열람 횟수"는 코드가 셀 수 없다(파일의 호출 횟수 ≠ 사람이 본 횟수). 굳히는 것은 검사가 아니라 기록 두 장(`split_index.json`·`test_open_log.md`)이고, 구조 트리에 `checks/`가 없는 것이 그 판단의 결과다. 실패할 수 있는 배타성 검사는 **2절에서 대상(개체)을 얻는다**고 명시.
  - **4절(안 한다)**: 임계값 20은 계산 결과가 아니라 물류팀 인터뷰의 서명값이고(하네스가 정하면 baseline이 아니라 작은 모델이 된다), `test_index_hash` 대조는 이 절 실습에 대조할 객체가 없으며(②는 분할 없음, ①은 견줄 후보 없음), "넘었는가" 판정은 월 건수·유지비로 사람이 읽어야 한다. 굳히는 것은 등록부 `configs/baselines.yaml` 한 장. 삭제한 하네스 셀의 살릴 사실(근거 출처·버전·규칙 변경 이력)은 이 판단 문단으로 이관했다.
  - **3절(부분)**: 시간 계약 ①② 부등식만 지금 굳히고 ③④는 `available_at`·`label_resolved_at` 열이 없어 미룬다 → **5절 feature 계약서에서 켠다**고 양쪽(`3절 -prompt`·`3절 -harness`·`5절 -prompt`)에 명시.
  - 2·5·6절은 굳힌다. 6절은 "검사가 아니라 리포트 빈칸을 굳히고, 기계가 할 수 있는 것은 선언 seed 집합 == 보고 seed 집합 하나"로 범위를 좁혔다.
- **`-bridge` 3절 신설(1·3·6)**: 직전 라운드에 "구조 셀이 실습 ①②를 지정하니 중복"이라 뺐던 판단을 뒤집었다 — 두 코드 셀 사이에 앞 출력의 실제 값을 인용하고 축을 트는 셀이 없으면 두 실행이 한 흐름으로 읽힌다. 1절은 데이터·분할 동일(축만 전환: 나누기→지키기), 3절은 **fixture가 바뀌므로**(날짜 10행 프레임 → 정수 12행 배열, 정렬 책임 이동) 필수, 6절도 모델·프로토콜이 바뀌어(LogReg 5-fold → RF 25% 홀드아웃 ×10) "두 점수를 서로 빼지 말 것"을 못박았다.
- **`-reading` 신설 6**: 코드에서 위험을 지는 줄을 **인용**하고, 출력에서 잘 끝났음을 말해 주는 **실제 찍힌 값**을 지목한다. 예 — 2절 `groups=df["customer"]`(빼면 즉시 터지지만 `groups=df["row"]`는 조용히 무작위와 같아짐) + `test_pos 0→1`·`overlap ACD→-`, 그리고 대가로 `test_customers`가 `C` 한 명이 된 사실. 3절 `TimeSeriesSplit(..., gap=1)` + fold 1의 `0..4 / 5 / 6..7`에서 **5가 어느 쪽에도 없는 것**. 6절 `curve["gap"]`이 `.round(3)` 앞인지 + `std=0.012` 대 후보 차이 0.003 → 판정은 "보류".
- **`-approach` 재작성**: 「왜 이 접근입니까 — 검토하고 버린 대안」을 「후보와 판단」으로 바꾸고, 판단 열을 **이 상황에서 치르는 값**으로 통일했다. 누가 봐도 나쁜 선택지는 후보에서 뺐다 — 1절 ①은 "test로 튜닝"(증상 그 자체)에서 "test는 마지막 한 번만"으로 고쳐 **부분적으로 맞는** 후보가 되게 했고, 2절 ①(규제)은 가설 자체의 자연스러움을 먼저 인정한 뒤 값을 적었다.
- **검증**: `binds_cells` 총집합 == 셀 id 집합(58, 중복 0, 각 셀 1개 절) · 12개 코드 셀 직전 markdown이 모두 `**아래 셀** —`로 끝남 · `block_split.blocks == [slot answers]`·유일 부분문자열·문서 순서 전량 통과 · `static_output` 전 셀 비어 있지 않음 · `validate_concept.py` 게이트 통과 · 하네스화 판정 ↔ `-harness` 셀 존재 ↔ 구조 트리 `checks/` 경로 3자 일치 · 프론트 미러 동기화.


## 3차 — 채점 반려분 수정 (markdown 전용)

**FAIL 2 · 3.3 `time_audit`의 "①·②만 돌아갑니다"가 거짓이었다.** 함수가 네 검사를 단일 dict 리터럴에 즉시 평가해 이 절 fixture에서는 `KeyError: 'label_resolved_at'`으로 **아무것도 돌지 않았다**(실행 확인). 함수를 `strict=False` 분기 구조로 고쳐 ①·②만 계산하게 했고, 같은 fixture에서 `{'order': True, 'gap': True}`가 나오는 것과 `strict=True`에서 `KeyError`가 나는 것을 둘 다 돌려 확인한 뒤 그 결과를 문면에 적었다. `-prompt`가 약속한 "의도된 부분 적용 · 켜는 조건"을 함수 주석에 실제로 넣었다. `-harness` 표의 실행 위치도 "fold 생성 직후"에서 "날짜 열이 있는 train/valid 프레임"으로 정정했다(실습 ②의 정수 인덱스 배열에는 걸리지 않는다).

**연쇄 · 유예-회수 장부를 정직하게 닫았다.** `available_at`은 5절 계약서가 실제로 만들므로 ③의 회수는 참이다. `label_resolved_at`은 5절 계약서(`feature`·`available_at`·`target_relation`·`deployable`)에도, 이 장 어느 코드 셀에도 없다. 그래서 **③만 회수, ④는 이 장에서 켜지지 않음**을 3.3 `-prompt`·3.3 `-harness`·3.5 `-prompt` 세 곳에 같은 내용으로 적었다. 기계 검사: `scripts/check_deferral_ledger.py`.

**warning 처리.**
- 3.6 `-structure` — 트리에 `src/checks/report_audit.py`를 추가해 `-harness`의 assert 둘이 놓일 자리를 만들었다. 코드 세 셀보다 먼저 나오던 `mean=0.958`/`std 0.012`/`0.003` 삼중값을 지우고 "B는 이 노트북 어디에서도 학습되지 않는다"는 사실만 남겼다(같은 값의 4중 반복 해소).
- 3.1 `-approach` — "그 폭은 6절에서 잽니다"는 6절이 다른 프로토콜(143행 test)을 재므로 교차참조를 걷고 "이 절이 재지 않는다"로 바꿨다.
- 3.4 — 삭제된 `-harness`의 잔여 사실(등록부·`test_index_hash` 부착 시점)을 `-prompt` 판단 문단에서 떼어 `-pitfalls` 말미의 소제목(`### 검사를 만들지 않은 대신 남기는 것`) 아래로 옮겼다.

**형식화 압력.** `-reading` 6개의 동일 제목·동일 도입, `-prompt` 2개의 "…맡길 때 먼저 실어야 하는 것은" 틀을 절마다 다르게 바꿨다.


## 손잡이 돌리기(`-tuning`) 신설 라운드 (2026-08-01)

브리프: `scratchpad/TUNING-BRIEF.md`. 표준: `notebook-authoring.md` §손잡이 돌리기. 형태 정본은
8장 `nb-interpretability-importance-bias-tuning`. **6개 절 중 1개만 자격을 통과했다.**

### 판정표 — 후보를 전부 그 절 fixture로 직접 돌려 봤다

| 절 | 후보 | 실측 | 판정 |
|---|---|---|---|
| 3.1 | `C`, `max_iter` | `C`는 셀 안에서 이미 3설정 비교(0.939·0.974·0.991). `max_iter`는 100~5000에서 세 점수 전부 동일 | 안 넣음 — 중복 + 수렴 가드 |
| 3.2 | `test_size` | 20행에서 0.2·0.25·0.3 전부 `test_pos`가 1로 동일 | 안 넣음 — 판정 칸이 안 움직임 |
| 3.3 | `n_splits`, `gap` | `n_splits=5`면 첫 fold train이 행 0 하나. `gap`은 label horizon이 서명 | 안 넣음 — 프로토콜 |
| 3.4 | 규칙 임계값 20, dummy strategy | 임계 15에서 acc·f1 둘 다 1.000(8행 암기). uniform·prior 추가해도 0.629~0.517 범위 | 안 넣음 — 돌리는 순간 baseline이 모델이 됨 |
| 3.5 | `C`, 누수 열 잡음 | `C` 0.001~100에서 delta 0.433 불변. 잡음 0.01→1.0은 1.000→0.733이지만 그건 fixture 약화 | 안 넣음 — 학습 손잡이 없음 |
| 3.6 | `max_depth`, `n_estimators` | `1`/`4`/`None` → mean 0.929·0.958·0.966, std 0.009·0.012·0.014, 노드 240·1702·2696. `n_estimators` 5~300은 0.952~0.958로 std 안에서 제자리 | **신설** |

`alpha`는 후보가 아니었다 — 이 장의 `alpha`는 전부 matplotlib 투명도이고 하이퍼파라미터가 없다.

### 신설 셀 — `nb-generalization-diagnostics-tuning`

- 자리: `-reading` 다음, `-pitfalls` 앞. `concept.json`은 `binds_cells` 한 줄만 추가.
- 손잡이 줄: 반복문 안 `RandomForestClassifier(n_estimators=80, max_depth=4, random_state=seed, n_jobs=1)`.
  네 인자 중 `random_state`는 이 셀이 재는 **축**, `n_jobs`는 재현성 설정이라 손잡이가 둘뿐임을 명시.
- 교환의 모양: **아래로는 판정 가능한 크기(−0.029 > std 0.009), 위로는 판정 불가능한 크기(+0.008 < std 0.014).**
  절의 하네스 규칙 `차이 > std`를 손잡이 자신에게 적용한 형태라 절의 주제와 어긋나지 않는다.
- 넷째 열(같은 seed 짝비교)은 손잡이가 아니라 **비교 방식**을 바꿔 얻은 열이다 — `None`이 10번 중
  5승 5무 0패. "이득이 없다"가 아니라 "10번으로는 우세라 부를 수 없다"가 정확한 결론이고,
  표를 본 뒤 seed를 늘리는 것은 이 절이 ②로 버린 선택과 같은 모양이라는 경고를 붙였다.
- 치르는 값: 실제로 있었을지 모르는 +0.008 포기, 반대로 `None`을 고르면 노드 1702→2696.

### 재현·검증

```bash
tools/viz/.venv/bin/python _workspace/content/ml/splits-baselines-leakage/outputs/tuning/generalization-diagnostics.py
python3 scripts/check_tuning_tables.py splits-baselines-leakage   # ok (23 values)
```

`check_prose_citations.py` 0 · `validate_concept.py` 게이트 통과 · `binds_cells` 총집합 == 셀 id 집합(59, 중복 0) ·
코드 셀 12개 백업 대비 **완전 동일**(dict 비교) · 코드 셀 직전 markdown 전부 `**아래 셀** —` 유지 ·
`check_risk_lines.py` 일관 · 프론트 미러 동기화.

### 안 넣은 절의 근거를 `-reading` 말미에 남겼다

3.1~3.5 다섯 `-reading` 끝에 "왜 손잡이가 없는가" 한 문단씩(전부 실측 문장). 5개 문면을 서로 다르게
썼다 — 중복(3.1) / 판정 칸 불변(3.2) / 프로토콜(3.3) / **돌리면 baseline이 아니게 됨**(3.4) /
누수는 조정 대상이 아님(3.5). 3.4가 이 장에서 가장 값이 큰 탈락이다.

---

## 작업 기록(`.md`) 재정의 + `-tuning` 개명 라운드 (2026-08-01)

브리프: `scratchpad/RECORD-TUNING-BRIEF.md`. 표준: `notebook-authoring.md`
§`작업 기록 — the .md a coding agent reads`·§`하이퍼파라미터 조정 (-tuning)`.
형태 정본은 8장 `decision-trees/notebook.json`(파일럿).

**셀 59 → 55.** 삭제 4(`-harness` — 3.2·3.3·3.5·3.6). 코드 셀 12개는 dict 비교로
**백업과 완전 동일**. `concept.json`은 `binds_cells` 4줄만 갱신.

### ① `-tuning` 개명·재작성 (`nb-generalization-diagnostics-tuning`)

- 제목 `### 손잡이 돌리기 — …` → **`### 하이퍼파라미터 조정 — 아래로는 판정 가능한 하락,
  위로는 판정 불가능한 상승`**. 본문의 "손잡이" 비유를 전부 제거하고 "조정할 인자 / 탐색 대상 /
  설정 파일에 넣는 값"으로 바꿨다.
- 여는 문장을 실무 시각으로 다시 썼다 — "기본 설정으로 한 번 돌린 숫자를 그대로 회의에 들고 가는
  일은 실무에서 거의 없습니다. 인자를 몇 개 바꿔 다시 재고 나란히 놓아 본 뒤에야 …".
  8장의 여는 문장("한 번 학습해서 나온 값은 다음 실험의 입력")과 겹치지 않는다.
- 마무리를 "설정 파일에 넣는 값은 `max_depth=4`"로 닫고, 이 절의 요청("무엇을 배포할지")의 말로
  이유를 적었다.
- **표·수치·재현 스크립트는 무변경.** `check_tuning_tables.py` ok(23 values).
  삭제한 `-harness`를 가리키던 "하네스 칸의 판정 규칙"만 "보고 템플릿의 판정 규칙"으로 정정.
- 3.1~3.5 `-reading` 말미의 "왜 없는가" 다섯 문단도 "하이퍼파라미터 조정 파트"로 개명(문면은
  여전히 다섯 개가 서로 다르다).

### ② 하네스 → 작업 기록 `.md`

판단 축이 **CI 검사 → 의사결정 기록**으로 바뀌어 이전 라운드의 "안 만든다" 결론(3.1·3.4)을
승계하지 않았다. 갈림은 하나 — **이 결정이 이미 계약 파일에 실려 있는가.**

| 절 | 기록 | 파일 | 무게가 실린 항목 |
|---|---|---|---|
| 3.1 | 만든다 | `docs/decisions/wdbc-split-protocol.md` | **실험 과정** — "test를 오늘 처음 열었다"는 코드가 증명할 수 없다 |
| 3.2 | 만든다 | `docs/decisions/exam-split-unit.md` | **상황** — 3,000행이 300명이라는 사실 하나가 방법을 정한다 |
| 3.3 | 만든다 | `docs/decisions/bike-backtest-time-contract.md` | **하지 말아야 할 것** — 꺼 둔 ③·④를 켜진 것처럼 적지 않는다 |
| 3.4 | 만든다 | `docs/decisions/delivery-baselines.md` | **고른 것과 그 이유** — 20은 물류팀 인터뷰의 서명값 |
| 3.5 | 만든다 | `docs/decisions/churn-feature-contract.md` | **후보에 있던 것** — 상관·중요도·이름규칙 셋이 전부 이 표에서 틀린다 |
| 3.6 | **안 만든다** | — | 결정이 `configs/experiment.yaml`(실험 **전** 커밋)과 `reports/model_report.md`에 이미 실려 있다 |

- 3.6은 "문서를 하나 더 만들면 두 곳이 갈리는 날 정본이 없어진다"로 닫고, `-structure` 트리에
  `docs/` 경로를 두지 않았다(대신 `reports/model_report.md`를 트리에 올렸다). 삭제한 `-harness`의
  보고 템플릿은 그 자리에서 살아 있고, `min_meaningful_delta`를 사람이 채운다는 규율도 유지.
- 3.1~3.5는 `-structure` 트리에 각각 `docs/decisions/…​.md`를 신설해 **파트 3↔파트 4 경로 일치**.
- 삭제한 `-harness` 4개의 살릴 사실 행선지: 3.2 `assert_group_disjoint`·정책 3줄 → 기록의 실험
  과정·하지 말아야 할 것 + `-pitfalls` 말미(배타성은 `assert`, 나머지 둘은 순서 문제). 3.3
  `time_audit`의 `strict` 분기·켜는 조건 → 기록의 하지 말아야 할 것 첫 두 줄. 3.5 계약서 스키마·
  `owner` 예외·문화 한 줄("점수가 떨어지는 것은 성과") → 기록. 3.6 보고 템플릿 → `-prompt`,
  seed 집합 대조 assert → `-pitfalls` 말미.
- 3.4 `-pitfalls`의 `### 검사를 만들지 않은 대신 남기는 것` 소제목은 기록과 중복이라 한 문장으로
  줄였다.

### 유예 선언 보존

3.3의 **④ `label_resolved_at`은 이 장에서 회수되지 않는다**를 기록의 "하지 말아야 할 것"
첫 줄에 그대로 옮겼고, 3.5 `-prompt` 첫 문단의 "③은 여기서 켜지고 ④는 여기서도 켜지지 않는다"도
유지했다. `check_deferral_ledger.py` consistent.

### 검증

```bash
grep -c "손잡이" notebook.json        # 0
grep -c "하네스로 굳" notebook.json    # 0   ("하네스" 자체가 0회)
python3 scripts/check_deferral_ledger.py      # consistent
python3 scripts/check_tuning_tables.py splits-baselines-leakage   # ok (23 values)
python3 scripts/check_prose_citations.py .../notebook.json        # 0
python3 scripts/check_risk_lines.py                               # all consistent
python3 scratchpad/validate_concept.py .../concept.json           # 게이트 통과
```

`binds_cells` 총집합 == 셀 id 집합(55, 중복 0, 각 셀 1개 절) · 코드 셀 12개 직전 markdown 전부
`**아래 셀** —`로 끝남 · 코드 셀 백업 대비 완전 동일 · 프론트 미러 동기화.


## 라운드 — 기록 `.md` 사실성 감사 (2·3·4·5장)

`scripts/check_record_facts.py`(기록이 인용한 backtick 토큰·수치가 그 절 코드·`static_output`·
다른 markdown에 실재하는지 대조) 결과와 본 채점 지적을 함께 처리했다. **markdown 셀만 수정했고
code cell은 한 셀도 열지 않았다**(백업 대비 전수 비교로 확인). 원칙은 셋 — 실측으로 고치거나,
근거를 만들 수 없으면 지우거나, 아직 없는 산출물은 "제안"임이 문면에서 분명하게.

### 고친 것 (3장)

- **3.6 "만들지 않는다" 닫는 문장** — 여러 절에서 반복되던 두 문장을 이 절의 사유로 바꿨다.
  `configs/experiment.yaml`은 "먼저 적혔다", `reports/model_report.md`는 "빈칸이 보인다"로 일을
  하는데 사후에 쓰는 `.md`는 둘 중 어느 성질도 갖지 못한다는 대비.

### 참으로 판정해 그대로 둔 것 (검사기 잔여 항목)

- `0.05`(3.1) — 문면이 이미 "편차 임계 `0.05`는 계산 결과가 아니라 손으로 고른 숫자"라고
  **스스로 판정**하고 있다. 직전 라운드의 결론과 어긋나지 않는다.
- `stratify=None`(3.2) — 리드인이 셀의 `("random", None)` 분기를 설명한 말. 코드의 호출은
  `train_test_split(..., stratify=stratify)`이고 첫 분기의 `stratify`가 `None`이다.

### 대조해 참을 확인한 것

- 3.1 `## 실험 과정` 전 단계 — 569 / test 114 / dev 455 / train 341 · val 114,
  pos_rate 0.628 · 0.623 · 0.632(최대-최소 0.009), C 후보 0.939 · 0.974 · 0.991 → C=1.0,
  test 0.982. 두 셀의 `static_output`과 전부 일치.
- 3.6 "만들지 않는다"가 위임한 두 파일(`configs/experiment.yaml`·`reports/model_report.md`)이
  `-structure` 트리에 실재한다.

### 검증

- `check_record_facts.py` 2·3·4·5장 — 남은 항목은 위에 한 줄씩 참/제안 사유를 적은 것뿐.
  0으로 만들려고 참인 문장을 지우지 않았다.
- `check_tuning_tables.py`(17셀 unmeasured 0) · `check_prose_citations.py`(0) ·
  `check_deferral_ledger.py`(consistent) · `check_risk_lines.py`(all consistent) 전부 통과.
- `validate_concept.py` 4챕터 전부 게이트 통과 · `binds_cells` 총집합 == 셀 id 집합 · 중복 0.
- 백업 대비 전수 비교 — **code cell 변경 0**, 리드인(`**아래 셀**`) 수 불변,
  5항목 기록 수 불변(2장 6 · 3장 5 · 4장 6 · 5장 7).
- 직렬화는 파일별 원형 유지(indent 2, 4·5장은 끝 개행 없음) · 프론트 미러 동기화.

## 2026-08-01 프롬프트→하네스·읽는 법 재구성 (markdown 전용)

공통 브리프 `_workspace/refine/ml-code-understanding/BRIEF.md`와 갱신된 `notebook-authoring.md`를 적용했습니다. 변경 대상은 `-prompt` 6개, `-reading` 6개, `-tuning` 1개로 **총 13개 markdown 셀**입니다.

- 6개 프롬프트를 실제 요청체 1~4문장으로 줄이고, 인용부호 없는 `<span data-color="primary">**prompt &gt;**</span>` 표식을 셀마다 한 번만 넣었습니다. 3분할·group·시간·baseline·누수·일반화의 핵심 행동을 각각 직접 요청합니다.
- 기존 계약·요구·금지는 바로 아래 복사 가능한 작업 하네스 `.md`의 `상황/계약/요구/금지`로 옮겼습니다. 회고성 `작업 기록`·실험 과정·후보·결정·날짜 문단은 삭제했고, 마지막 `**아래 셀** —` 리드인은 보존했습니다.
- `-reading` 6개는 실제 코드 `python` fence, 실측 `text` fence, 서술형 `위험/판정/한계`로 재구성했습니다. 341/114/114와 C=1.0·test 0.982, stratified 양성 1·group overlap 없음, cutoff와 gap 1, Dummy 0.629/0.500·규칙 F1 0.857, 누수 delta 0.433·차단 2열, 학습 곡선 gap 0.022→0.009·seed std 0.012를 보존했습니다. 꺼진 `label_resolved_at` 검사와 후보 B 미학습 한계도 유지했습니다.
- `-tuning`은 정확한 RandomForest 생성 줄 → 기존 `max_depth` 1/4/None 실측표 → `변화/대가/결정` 순으로 정리했습니다. mean/std/range·짝비교·노드 수와 최종 `max_depth=4` 선택은 무변경입니다.
- 모든 코드 셀 객체와 전체 cell id·순서는 라운드 전 백업과 완전 동일합니다.

자가검사: JSON parse 통과 · prompt마다 표식 1/하네스 1/회고 기록 0 · reading마다 python/text fence · tuning의 fence/3설정 표/변화·대가·결정 · fence 안 모든 코드·출력 줄의 실재 확인을 통과했습니다. 새 하네스 이름은 실제 저장소 경로가 아니라 복사용 작업명이므로, 이를 물리 파일로 생성·연결하는 일은 이번 markdown 라운드에 포함하지 않았습니다.

추가 실행 검증: backend `validate_notebook`·`validate_concept` 위반 0 · 외부 검증 venv로 tuning 재현 스크립트 재실행 후 표 23값 전량 대조 · `check_prose_citations.py` unresolved 0 · `check_risk_lines.py` all consistent · `check_deferral_ledger.py` consistent.

## 2026-08-01 크리틱 1차 반영 — 레거시 기록 참조 정리

크리틱이 지적한 하네스 연결 누락만 국소 수정했습니다. 변경 대상은 `-structure` 5개, `-pitfalls` 2개, `-prompt` 1개로 **총 8개 markdown 셀**입니다.

- 다섯 구조 셀에서 `docs/decisions/*.md` 행을 제거해, 물리 파일을 만든 것처럼 보이는 레거시 작업 기록 경로를 없앴습니다.
- group 분할과 baseline의 `-pitfalls`가 `위 작업 기록` 대신 실제로 존재하는 **위 하네스**의 금지·요구를 가리키게 했습니다.
- baseline 하네스 요구에 후보 향상폭을 월 처리 건수와 유지비로 환산하는 조건을 넣어, 아래 실수 설명의 근거가 같은 셀 안에 존재하도록 맞췄습니다.
- 직전 기록의 잘못된 `+##` 헤더를 정상 Markdown 헤더로 바로잡았습니다.

코드 셀 객체·출력·cell id·순서·`binds_cells`는 수정하지 않았습니다. 새 `docs/decisions/` 파일은 만들지 않았습니다.
