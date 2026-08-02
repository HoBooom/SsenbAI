# notes — ml.evaluation-tuning-uncertainty (검수자용)

정본 자료: `기계학습/chapters/11_평가_튜닝_불확실성/` (README + 01~07). 플랫폼 형식 = 단일 본문
`body.flow` + 절당 실습 2개(단일 구성 `variants.easy`) + 시각 설계 전량 렌더. assessment 없음(F-QUIZ-001 미구축).

**2026-07-30 카드뉴스 전환.** 절당 블록을 40~45 → 57~68로 늘리고 설명을 개조식으로 바꿨습니다.
- 7개 절에 반복되던 보일러플레이트 훅과 `TL;DR` 라벨을 삭제하고, 논지는 절 도입 개조식·훅 장면으로 이전했습니다(7개 절 전부 정보 이전 대조 확인).
- 지표는 정의 암기가 아니라 **"어떤 오판이 얼마나 비싼가"**로 리드하고, 계산 정의와 곡선 읽기는 100건·100명 같은 작은 숫자 예로 접기에 내렸습니다. `calibration`·`conformal`은 "0.95라고 말한 100일 중 실제로 비 온 날 세기", "잔차 99개를 줄 세워 작은 쪽 90번째 꺼내기"처럼 검증 가능한 문장으로 되돌렸습니다.
- `쉽게 풀어보기 — <질문>` 접기 49개 신설(절당 7개, `default_open: false`, 깊이 1). 챕터가 어려운 만큼 상한까지 썼으며, **정의·규칙·산식·판단 기준은 전부 펼친 면**에 두고 접기는 "왜 그런지"만 담았습니다.
- `formula` 블록 1개 신설 — 1절 `c_FN = V_lost × p_save`(회피 가능한 손실만 계상하는 이유). 기존 formula 6개는 산식·note·vars 무변경.
- **시각자료 39개의 상태 버튼 인용을 `index.json`의 `frames.states[].label` 실측값으로 정정**했습니다. 개선 전 원고가 화면에 없는 라벨을 인용한 사례가 다수였습니다 — `균형(50%)`→`prevalence 50%`, `FN 비용 큼`→`FN 고비용`, `빡빡한 예산`→`빠듯한 예산`, `용량 1%·5%·10%`→`top 1%·top 5%·top 10%`, `작은 support(10건)`→`support 10`, `순차 탐색`→`sequential`, `전체 fit(누수)`→`누수`. `viz` id·`caption`·순서는 전량 보존.
- 화면 사실과 어긋났던 서술도 정정했습니다 — `score-to-roc-pr`의 fixture는 20건이 아니라 **10건**(양성 4·음성 6), `same-recall-different-support`에는 cluster 축이 없고 support 10/1000만 있음, `search-space-budget`은 fold 4·seed 1 **고정**, `split-conformal-steps`는 alpha 0.1 고정에 단계 전환.
- 절 번호 상호 참조는 **1-based(절 순서 = 1~7)** 로 통일했습니다. 6·7절 소제목과 '주경로와 심화' 인용 블록 13개는 하류 인용 앵커이므로 문면 그대로 유지했습니다.
- 접기 안 계산 예(100명 중 20명 이탈, 잔차 정렬, 12만 원 × 0.25 등)는 데이터셋 실측이 아니라 **명시적 가정 예시**입니다 — 항상 "…라고 하겠습니다"로 가정을 선언한 뒤 계산합니다. 7절 `slice-score-support` 화면의 `guardrail 0.70`은 1절 계약값 `slice 재현율 0.65`와 별개의 예시 기준값이며, 그 사실을 시각자료 설명에 명시했습니다.

## 데이터 카드 (자료 라이선스 결정 인용)

- **UCI Iranian Churn**: 2020년 기증, 이란 통신사 12개월 수집, 3,150행·13특징. DOI `10.24432/C5JW3Z`,
  CC BY 4.0. 2026년 모집단 대표성은 별도 검토(자료 README·본문에 명시). 분류 실습의 서사 맥락으로만 인용.
- **UCI Concrete Compressive Strength**: 1,030행·8입력, MPa 회귀 target. DOI `10.24432/C5PK67`, CC BY 4.0.
  구조 안전 승인용이 아니라 교육 맥락으로만 사용(자료 README·본문에 명시).
- **코드 실습 데이터 = 고정 synthetic fixture만.** 외부 다운로드 없음. 실제 UCI 파일을 내려받지 않는다
  (자료 데이터·실행 계약 그대로). 분류/회귀 fixture는 `make_classification`/`make_regression`(seed 고정)과
  손으로 적은 label·probability 배열이다. 따라서 성능 수치는 데이터셋 실측이 아니라 교육용 fixture 실측이며,
  "실제 성능 주장 아님"을 각 관찰 해설·본문에 유지했다.

## static_output 실측 재현

실행: `tools/viz/.venv/bin/python`(py3.13.3 / numpy2.5.1 / pandas3.0.3 / sklearn1.9.0 / xgboost3.3.0).
각 실습은 자기완결(절 단위 독립 실행). 셀별로 아래처럼 단독 실행해 stdout을 문자 단위 채택.

```
tools/viz/.venv/bin/python <cell_full_solution>.py   # 14개 셀 각각 독립 실행
```

random_state·seed 고정, `n_jobs=1`, stderr 없음. 14개 셀 모두 실측 채택.

## 자료 대비 보정 사항

### 실측 vs 자료 수치 차이 (버전 차이 포함)

자료 static_output은 sklearn 1.6.1 / numpy 2.2.6 / pandas 2.3.2 기준. 본 저작은 위 venv(sklearn **1.9.0** 등)로
재실측했다. 결과:

- **13/14 셀은 자료와 문자 단위 동일**(confusion_matrix·precision/recall/f1·비용 곡선·lift·nested CV·final search·
  calibration·split conformal·paired·release gates·fold distribution 모두 일치 — 결정론 fixture라 버전 불변,
  또는 재현 가능한 학습 결과가 동일).
- **`ml-11-04-group-leakage` — group CV 개별 fold 값만 버전 차이:**
  - 자료: `group CV: [0.875, 0.625, 0.75, 0.625, 0.375]`
  - 실측(1.9.0): `group CV: [1.0, 0.5, 0.625, 0.625, 0.5]`
  - **평균은 0.650으로 동일**(`means: 0.981 0.650`), row CV도 동일. GroupKFold의 fold 배정 규칙이 sklearn 버전 간
    달라져 개별 fold만 이동했고 평균은 보존됐다. **실측값을 채택**했다. 본문(§4)은 개별 fold 리스트를 인용하지
    않고 "행 CV 평균 0.981 vs group CV 0.650"만 인용하므로 본문 수치 보정 불필요. 관찰 해설도 평균만 언급.

### 블록 계약 보정 (내용 불변, 경계만)

자료의 `단일 블록 구성`은 slots(4개, 정확한 코드)와 `block_split.blocks`(5개, 산문 서술 — 개념 단위 설명)를
따로 준다. 이 둘은 개수·형태가 어긋나 MVP 블록 배치 계약(인라인 blocks == slot answers, 앵커 유일, 문서 순서)을
그대로는 만족하지 못한다. **보정 규칙(전 14셀 공통):**

- `block_split.blocks` = slots의 정답 문자열을 **full_solution 등장 순서**로 나열한 배치 블록으로 정규화.
  (자료의 5개 산문 블록 서술은 개념 해설이므로 본문 flow의 소제목·해설로 흡수했고, 배치 블록은 실제 코드 조각인
  slot answer로 통일.) 내용(코드 문자)은 불변, 경계만 계약에 맞춤.
- 각 slot answer는 full_solution의 **유일 부분문자열**(count==1)이며 slots는 문서 등장 순서. 빌더가 이 계약을
  기계 검증(`build_notebook.py` — 위반 시 빌드 실패)하며 14셀 모두 통과.
- **다중 라인 슬롯 2건**: 자료의 단일 라인 표기를 full_solution의 실제(여러 줄) 부분문자열로 맞춰 채택.
  - `ml-11-05-final-search` s2 = `parameter_grid = {…}` (자료의 dict가 full_solution에서 3줄) → 3줄 부분문자열로.
  - `ml-11-06-split-conformal` s1 = `np.abs(…)` (full_solution에서 2줄) → 2줄 부분문자열로.
  둘 다 유일 부분문자열, 계약 통과. (코드 내용 불변, 표기 경계만 실제 소스에 맞춤.)

### stack 매핑 (결합 표기 → enum 단일 값, 우선순위 sklearn>xgboost>pandas>numpy>python)

자료의 `stack: python3, numpy, scikit-learn` 같은 결합 표기를 그 셀이 배우는 최상위 라이브러리로 단일화:

| cell id | 자료 stack | 채택 stack |
|---|---|---|
| ml-11-01-classification-metrics | python3+numpy+scikit-learn | **sklearn** |
| ml-11-01-cost-metric | python3+numpy+scikit-learn | **sklearn** |
| ml-11-02-threshold-confusion | python3+numpy+scikit-learn | **sklearn** |
| ml-11-02-cost-curve | python3+numpy+scikit-learn | **sklearn** |
| ml-11-03-roc-pr | python3+scikit-learn | **sklearn** |
| ml-11-03-lift | python3+numpy | **numpy** |
| ml-11-04-fold-distribution | python3+numpy+scikit-learn | **sklearn** |
| ml-11-04-group-leakage | python3+numpy+scikit-learn | **sklearn** |
| ml-11-05-nested-cv | python3+numpy+scikit-learn | **sklearn** |
| ml-11-05-final-search | python3+scikit-learn | **sklearn** |
| ml-11-06-calibration | python3+scikit-learn | **sklearn** |
| ml-11-06-split-conformal | python3+numpy+scikit-learn | **sklearn** |
| ml-11-07-paired-candidates | python3+numpy+scikit-learn | **sklearn** |
| ml-11-07-release-gates | python3+numpy | **numpy** |

role은 자료 그대로 전부 `practice`. `reveal_on_complete`는 자료대로 전부 `true`. distractor 없음, hints 없음
(자료에 hint 필드 없음 — 창작하지 않음). intentional_error 전부 false(자료대로).

## flow 콘텐츠 축 적용/생략 (검수 참고)

전 절 축 ①개념 ②AI 연결(2026 프롬프트·하네스 flow) ③수학 vs 코드 표기 ④코드 시연(노트북 셀) ⑤실무 활용을
흐름에서 다뤘다. `formula` 블록은 자료가 **명시적 수식을 제시한 절에만** 넣었다(억지 공식화 금지):
§2(비용 C(t)), §3(TPR·FPR·precision·recall·lift), §6(Brier·conformal 순위 k). §1·§4·§5·§7은 자료에 display
수식이 없어 formula 0(서사·판단 중심 절 — 정당한 코드-출력-해설/서사 리듬). visual은 자료의 "시각자료 설계 VN"
위치에 삽입.

## viz 렌더 대장 (설계안 VN ↔ viz id ↔ 산출)

전량 39개 설계(§1~§7: 5+5+5+6+6+6+6) 모두 렌더. **frames 37개**(matplotlib, 1280×720, ASCII only, DESIGN.md
팔레트), **결정론 SVG 2개**(조작-반응이 학습 포인트인 threshold 슬라이더 — ml-track §6 허용). src 커밋:
frames는 `src/{id}.py`, SVG는 `{id}.html`.

| VN | viz id | 형식 | bound_section | states |
|---|---|---|---|---|
| V11-1 | decision-to-metric-map | frames | metrics-and-business-cost | contract / recall-priority / precision-priority |
| V11-2 | same-accuracy-two-failures | frames | metrics-and-business-cost | balanced / rare |
| V11-3 | precision-recall-lever | **SVG** | metrics-and-business-cost | (threshold+용량 슬라이더, 200 fixture) |
| V11-4 | cost-scenario-surface | frames | metrics-and-business-cost | fp-cheap / symmetric / fn-costly |
| V11-5 | mae-rmse-residuals | frames | metrics-and-business-cost | small-residuals / one-large |
| V11-6 | confusion-to-action | frames | threshold-cost-curves | tp / fp / fn / tn |
| V11-7 | score-river-threshold | **SVG** | threshold-cost-curves | (threshold 슬라이더, 40 fixture) |
| V11-8 | same-recall-different-support | frames | threshold-cost-curves | small / large |
| V11-9 | cost-curve-capacity | frames | threshold-cost-curves | global-min / capacity-limited |
| V11-10 | prevalence-shift-cost | frames | threshold-cost-curves | prev-5 / prev-15 / prev-30 |
| V11-11 | score-to-roc-pr | frames | roc-pr-lift | high-t / mid-t / low-t |
| V11-12 | fpr-one-percent | frames | roc-pr-lift | n-1k / n-100k / n-1m |
| V11-13 | prevalence-pr-baseline | frames | roc-pr-lift | prev-1 / prev-10 / prev-30 |
| V11-14 | auc-vs-operating-zone | frames | roc-pr-lift | cap-1 / cap-5 / cap-10 |
| V11-15 | lift-gain-precision-anatomy | frames | roc-pr-lift | top-2 / top-5 / top-10 |
| V11-16 | kfold-rotation | frames | cross-validation-distribution | fold-1..fold-5 |
| V11-17 | stratify-vs-group | frames | cross-validation-distribution | stratified / grouped |
| V11-18 | row-vs-group-leakage | frames | cross-validation-distribution | row-cv / group-cv |
| V11-19 | expanding-time-cv | frames | cross-validation-distribution | fold-1 / fold-2 / fold-3 |
| V11-20 | fold-dot-plot | frames | cross-validation-distribution | mean-bar / dot-plot |
| V11-21 | preprocessing-leakage-pipeline | frames | cross-validation-distribution | leak / fold-local |
| V11-22 | candidate-count-optimism | frames | nested-tuning-automl | n-5 / n-50 / n-500 |
| V11-23 | outer-inner-cv | frames | nested-tuning-automl | nested-overview / fold-expanded |
| V11-24 | pipeline-fit-boundary | frames | nested-tuning-automl | fold-a / fold-b |
| V11-25 | search-space-budget | frames | nested-tuning-automl | grid / random / sequential |
| V11-26 | automl-verification-card | frames | nested-tuning-automl | complete-run / missing-fields |
| V11-27 | test-vault-access | frames | nested-tuning-automl | tuning / calibration / final-report |
| V11-28 | same-rank-different-probability | frames | calibration-conformal-uncertainty | calibrated / overconfident |
| V11-29 | reliability-bins-support | frames | calibration-conformal-uncertainty | equal-width / equal-frequency |
| V11-30 | data-role-partition | frames | calibration-conformal-uncertainty | base-fit / calibration / test |
| V11-31 | calibration-drift-timeline | frames | calibration-conformal-uncertainty | stable / drifted |
| V11-32 | split-conformal-steps | frames | calibration-conformal-uncertainty | step-1-fit / step-2-residual / step-3-quantile / step-4-interval |
| V11-33 | coverage-width-shift | frames | calibration-conformal-uncertainty | nominal / wider-alpha / shifted-slice |
| V11-34 | contract-to-evidence | frames | model-comparison-harness | logistic / forest / boosting |
| V11-35 | oof-prediction-ledger | frames | model-comparison-harness | fold-models / ledger / report |
| V11-36 | paired-fold-slope | frames | model-comparison-harness | slope / difference |
| V11-37 | slice-score-support | frames | model-comparison-harness | forest / logistic |
| V11-38 | three-layer-scorecard | frames | model-comparison-harness | baseline-cost / high-fn-cost |
| V11-39 | metric-latency-pareto | frames | model-comparison-harness | budget-loose / budget-tight |

viz 수치 출처: 측정 셀 값 그대로 하드코딩한 것 — V11-9(비용 곡선 = ml-11-02-cost-curve 실측),
V11-15(lift = ml-11-03-lift 실측), V11-18(group leakage = ml-11-04-group-leakage 실측 0.981/0.650),
V11-20(fold = ml-11-04-fold-distribution 실측 [0.807,0.896,0.979,0.778,0.844]),
V11-32(conformal = ml-11-06-split-conformal 실측 n90·q58.887·cov0.867·width117.775),
V11-36(paired = ml-11-07-paired-candidates 실측), V11-38·V11-39(release gates = ml-11-07-release-gates 값).
나머지는 자료 설계안이 명시한 고정 count(예: 전체 1,000·accuracy 95%, 음성 1천/10만/100만, 전체 100·양성 20)
또는 결정론 소규모 fixture. V11-5의 RMSE는 소스에서 잔차 리스트로 계산 — one-large RMSE = sqrt(103.5) = 10.173
(자료·프롬프트의 근사 10.149가 아니라 정확 계산값 채택, 소스가 정본).

## 판단 지점 (사람 검수 인계)

1. **group CV fold 값 버전 차이**: 자료(1.6.1) 대비 실측(1.9.0)에서 group CV 개별 fold만 이동(평균 0.650 동일).
   실측 채택. 자료를 sklearn 1.6.1 기준으로 되돌릴지 여부는 검수 결정(권장: 실측 유지 — 플랫폼 venv 정본).
2. **블록 배치 블록 = slot answer 정규화**: 자료의 5개 산문 블록 서술 대신 4개 코드 slot을 배치 블록으로 사용.
   자료의 개념 서술은 본문 flow로 흡수. 학습자가 "정답 코드 조각을 순서·위치에 배치"하는 MVP 계약에 부합하는지 확인.
3. **V11-37 slice 데이터는 교육용 illustrative**: Iranian Churn의 실제 slice 성능이 아니라(외부 파일 미다운로드)
   설계안 취지의 예시 수치. 소스 docstring·alt에 illustrative 명시. 실제 slice 주장 아님 — 검수 확인.
4. **일부 frames의 곡선·구간 수치(V11-10 비용 곡선, V11-13 PR, V11-8·V11-33 구간)**: 자료 설계안이 수치를 특정하지
   않은 부분은 결정론 illustrative(추세·부호·최적점 이동만 정확)로 구성. 실제 데이터 실측이 아니라 개념 시연.
5. **test 금지 규칙**: 정답 블록·본문 어디에도 test로 튜닝/threshold/보정을 정하지 않는다(누수 반려 대상). 전 절
   본문에 "test는 잠근 뒤 한 번"을 유지했고, 실습 ml-11-05-final-search는 development 탐색 후 test 1회 평가 구조.
## 2026-07-24 v2 표준 개선 (content_version 2)

DESIGN.md v2(2026-07-24) 기준으로 전면 재정비했다. ① frames 37종 97장을 vizstyle.py v2 팔레트(Paper & Ink: #37352f 잉크·#2a6fdb 파랑·#e07b16 주황·#EB5757 코럴)로 전량 재렌더하고 구팔레트 hex(#1a1a1a·#0066cc 계열)를 소스에서 제거했다. ② 인터랙티브 2종(precision-recall-lever·score-river-threshold)을 v2 스켈레톤(steps 시나리오 버튼·legend·stage·readout·note, --viz-* 토큰, 영문 전용 라벨, LCG seed 고정 결정론)으로 전면 재작성했고 playwright pageerror 0·외부 요청 0을 확인했다. ③ 기계학습 자료 05장 06·07절의 `주경로와 심화` 콜아웃을 concept.json 해당 절(calibration-conformal-uncertainty·model-comparison-harness) 상단에 이식하고, conformal 3개 절과 out-of-fold ledger·latency 실측 절 소제목에 `(심화)` 접두를 붙였다(Flow 번호 참조는 소제목 이름으로 치환). ④ seed 게이트(sandbox 존재·allow-same-origin 금지·외부참조 0)를 재확인하고 프론트(src/content·public/content)를 동기화했다.

## 2026-08-01 「코드로 이해하기」 사고 흐름 재구성 (64 → 80셀)

4장(feature-engineering-pipeline)에서 확정된 형태 정본을 5장에 적용했다. 코드 셀 14개의
`full_solution`·`slots`·`block_split`·`static_output`·`outputs`는 **한 바이트도 건드리지 않았고**
(적용 스크립트에서 code-cell 직렬화 동일성 검증), 변경은 전부 markdown 재구성이다.

### 절별 새 binds 순서

실습 있는 9개 절 공통:
`-situation → -approach → -structure → -prompt → [코드①] → (-md-* 전환 → [코드②]) → -reading → -pitfalls → (-harness)`

개념 전용 절 `threshold-operations-policy`(`binds_cells: []`)는 손대지 않았다.

신설 18셀: `nb-<절>-prompt` 9개 + `nb-<절>-reading` 9개. 삭제 2셀: 아래 참조.
기존 셀 id는 그 둘 외에 변경·삭제 없음.

### -prompt 신설

기존 `-pitfalls` 셀은 「이 상황에서 쓸 프롬프트」와 「자주 하는 실수」 두 덩어리였다. 앞 덩어리를
`-prompt`로 분리하고(제목만 `### 프롬프트 — …`로 절마다 다르게), 그 뒤에 **하네스화 판단**과
**코드① 리드인 한 줄**을 붙였다. `-pitfalls`에는 실수 표만 남았다. 프롬프트 문면 자체는 불변.

### 하네스화 "안 한다"로 판단한 절 (해당 `-harness` 셀 삭제 + binds에서 제거)

| 절 | 삭제 셀 | 판단 근거 |
|---|---|---|
| 5.1 metrics-and-business-cost | `nb-metrics-and-business-cost-harness` | ① 굳힐 산식은 이미 sklearn 구현이라 우리가 얹는 것은 wrapper뿐 ② fixture 대조는 **대상이 없음** — 네 칸이 계산 결과가 아니라 `np.repeat([1,0,1,0],[12,18,8,62])`로 세운 합의된 입력값이라 회귀 검사가 성립하지 않음 ③ 기계가 잡을 수 있는 유일한 사고(양성 방향)는 이미 `-pitfalls`의 `grep` 한 줄로 존재 ④ 정말 굳힐 것(산식·방향·cohort·owner·승인일)은 선언이며 5.2 `metric_contract.yaml`이 심의 서명과 함께 받음 |
| 5.5 roc-pr-lift | `nb-roc-pr-lift-harness` | ① 곡선·top-k 표는 사람이 읽어야 판단이 나오는 산출물이라 통과/실패로 접으면 후보 좁히기가 사라짐 ② 정렬·동률 규칙 대조는 기계 일이지만 **대조할 장부가 이 절에 없음**(`oof/*.parquet`은 5.6·5.10에서 생김) ③ "test 곡선 전에 threshold가 validation에 고정됐는가"는 반드시 집행돼야 하나 집행 자리가 배포 심의 파이프라인이므로 **5.10 `release_gate`가 회수**(5.10 `-prompt`에 명시) |

두 절 모두 `-structure` 트리에 `checks/` 경로가 없어 판단과 그림이 일치한다. 살릴 사실은 옮겼다 —
5.1은 네 칸 합 = cohort 항등식을 `-reading`의 판정 근거로, 5.5는 lift 기준선 비이전성과 test 곡선
순서 규율을 `-pitfalls` 말미로 이관했다.

**부분 적용 1개** — 5.8 calibration-conformal-uncertainty는 "싼 절반만 굳힙니다"로 판단했다.
역할 분리 검사·성적표 두 줄·reliability 표(1~4단계)는 굳히고, ECE 임계와 자동 조치는 굳히지
않는다(임계를 정할 운영 이력이 없고, 자동 재보정은 같은 절 프롬프트가 금지한 것). 마저 굳히는
조건 — 성숙 cohort reliability가 몇 주기 쌓일 때 — 을 `-prompt`에 적었고, `-harness` 셀 도입부를
그 부분 적용에 맞춰 한 문장 고쳤다. 나머지 6개 절은 "굳힙니다"이며 기존 `-harness` 내용 불변.

### -reading 신설 — 지목한 위험 줄과 판정 값

| 절 | 코드에서 위험을 지는 줄 | 출력에서 잘 끝났음을 말해 주는 값 |
|---|---|---|
| 5.1 | `np.repeat` 두 줄의 **두 번째 인자가 같고 첫 번째가 다른가** · `ravel()` 언패킹 이름 순서 | `tn=62 fp=18 fn=8 tp=12`를 상황 표와 대조하는 세 덧셈 — `tp+fp=30`(명단), `tp+fn=20`(실제 이탈), 합 100 |
| 5.2 | `cost_fn = int(value_lost * save_rate)`의 곱셈 · `cost` 줄에 recall·capacity 항이 없는가 · `prediction.sum()`(건수)인가 | `t=0.50 cost=57,000 blocked=['capacity']` vs `t=0.55 cost=183,000 blocked=[]` — **비용 최저 행이 채택 못 된 행** |
| 5.3 | `score = np.round(probability, 2)`가 비교보다 **위**인가 · `feasible_best`의 이중 인덱싱(`np.flatnonzero(feasible)[np.argmin(costs[feasible])]`) | 세 줄 모두 `sum=500` · `103 - 96 = 7`이 `tie at 0.55: 7 rows`와 **정확히 일치** · `global min t=0.50 contacts=112` ≠ `feasible t=0.55 contacts=99` |
| 5.5 | `predict_proba(X_test)[:, 1]`의 열 인덱스 · `np.argsort(-probability, kind="stable")`의 마이너스와 `stable` | `roc_auc=0.879`(부호 검사) · `average_precision=0.638 (baseline=0.055)`의 괄호 · `top=5 … gain=0.10 lift=2.00` 한 줄에 공존 · `baseline prevalence=0.20`은 다른 표의 값 |
| 5.6 | `make_pipeline(...)`이 통째로 `cross_val_score`에 들어가는가 · `cv`가 `cross_val_score`와 `cv.split` **같은 객체**인가 · `groups=groups`가 실제로 넘어갔는가(StratifiedKFold에 넘기면 조용히 무시) | `mean=0.877 std=0.054 min=0.802 max=0.949` · 다섯 fold `positives` 24~25로 **support가 같아** 최악 fold를 표본 부족으로 설명할 수 없음 · `row 0.938` vs `group 0.550`, `gap=0.388 (true signal: none)` |
| 5.7 | `SelectKBest(...).fit_transform(X, y)`가 CV **밖**인 줄 ↔ 같은 선택기가 `Pipeline` step으로 들어간 줄 · `search.score(X[valid_index], …)`(채점이 일어나는 유일한 줄) · `train_test_split`이 `search.fit`보다 위인가 | `leaky 0.605` / `nested outer 0.476` / `optimism = +0.128` · `chosen (k, C) …[(20,100.0),(2,1.0),(2,0.1),(2,0.01)]`(선택의 불안정성) · `final test roc_auc=0.915  (test_open_count=1)`의 **괄호** |
| 5.8 | `CalibratedClassifierCV(FrozenEstimator(base), …)`의 껍질 · `.fit(X_calibration, y_calibration)`의 인자 · `X_fit[balanced]`가 base 학습에만 붙는가 | `auc=0.927`이 raw·calibrated **두 줄에서 같은 자리** · `mean` 0.380 → 0.250이 `test prevalence=0.252`에 붙음 · `raw bin: predicted=0.58 observed=0.34` |
| 5.9 | `np.abs(y_calibration - model.predict(X_calibration))`에 `calibration`이 두 번 · `+ 1`(`k` 계산)과 `k - 1`(인덱싱)이 **한 쌍** | `calibration rows=257 … k=233`이 손계산 `⌈258×0.9⌉`와 일치 · `coverage=0.876 mean width=34.55`(= 2×17.28) · `cement<300 0.969 n=130` / `cement>=300 0.781 n=128` — 전체값이 **어느 쪽에도 없음**, n은 거의 같음 |
| 5.10 | `difference = candidate_b - candidate_a`(배열 뺄셈) · `scores.min() >= guardrail` · `gates` 각 항목이 이름 붙은 별도 배열이고 `np.logical_and.reduce`로 합치는가 · `survivors[np.argmax(mean_ap[passes])]` | `paired diff (B-A): [0.06, 0.01, -0.13, 0.04, 0.07]` 다섯 칸 생존 · `B: worst fold=0.68 … pass=False`(게이트가 실제로 하나를 떨어뜨림) · `blocked=['slice>=0.65','contacts<=100','p95<=200ms']`와 `selected: forest` ↔ `weighted-sum … winner: boosting` |

### bridge 5개 — 기존 문면 보존 + 리드인만 추가

fixture·지표가 바뀌는 것을 명시하는 기존 문장을 **한 글자도 지우지 않고**, 끝에 `**아래 셀** — …`
한 줄만 덧붙였다. 보존된 전환 문면: 5.3 반올림 세계 → 원본(`raw score at 0.55: 99 contacts`가 다음
셀 t=0.55 행), 5.5 test 800행 → 고객 100명 장부(기준선 0.055 → 0.20을 이어 읽지 말라는 경고),
5.6 600행 단일 스냅샷 → 1,000행 반복 개체(지표도 AP → accuracy), 5.7 난수 150행 → 신호 있는
300행(0.476과 0.915는 견줄 값 아님), 5.10 fold 점수표 → 세 후보 증거표.

### 코드 셀 리드인

코드 셀 14개 전부 직전 markdown이 `**아래 셀** — <무엇을 하고 무엇을 찍는지>`로 끝난다
(코드① = `-prompt` 말미, 코드② = 전환 셀 말미). 스크립트로 14/14 확인.
`-prompt`가 사이에 끼면서 코드와 떨어진 기존 리드인 문장 6곳(1·2·8·9절 상황/구조 셀,
10절 후보 표)은 "이 절은 …"·"이 실습이 …"·"둘째 실습 셀에서 …"로 고쳤다.

### 검증

`binds_cells` 총집합 == 셀 id 집합(순서까지 일치) · 중복 0 · 실습 9개 절 전부
`-approach`·`-structure`·`-prompt`·`-reading`·`-pitfalls` 존재 · 코드 셀 14개 백업 대비 직렬화
완전 동일 · 전 variant `static_output` 비어 있지 않음 · `validate_concept.py` 게이트 통과 ·
`scripts/sync-viz-assets.py` 재실행 · `frontend/src/content/ml/evaluation-tuning-uncertainty/`
미러 4파일 동기화.


## 3차 — 채점 반려분 수정 (markdown 전용)

**FAIL 3(a) · 5.10 `-reading`의 분할 동일성 지목 정정.** `folds = np.arange(1, 6)`은 기울기 그래프의 `annotate` 라벨에만 쓰이고 `candidate_a`/`candidate_b`를 인덱싱하지 않는다. 실제로 값을 갈아 돌려 stdout이 한 글자도 달라지지 않는 것을 확인했다(`scripts/check_risk_lines.py`). 문면을 **"이 셀에는 분할 동일성을 지는 줄이 없다"**로 바꾸고, 그 전제를 실제로 지는 것이 `artifacts/fold_manifest.json`과 하네스의 `fold_manifest_hash` assert임을 적었다 — 검사가 셀 밖에 있어야 하는 이유로 연결.

**FAIL 3(b) · 5.5 유예를 정직하게 갈랐다.** 5.5가 미룬 둘 중,
- **회수함** — `selected_on` 게이트. 5.10 `gate`가 `report`(test 1회)보다 앞에 서므로 집행 가능하다. 하네스 assert를 넷에서 **다섯으로 늘려** `assert all(c.artifact["selected_on"] == "validation" for c in candidates)`를 실제로 넣었다.
- **회수 못 함** — 정렬·동률 대조. 공유 `fold_manifest_hash`는 **분할**만 묶고 tie-break 순서(`kind="stable"`)는 제약하지 않는다. 대조하려면 오프라인·서빙 양쪽 명단 장부가 필요한데 이 장이 만드는 것은 `oof/*.parquet` 하나뿐이다. 5.10 `-prompt`와 `-harness`에 "이 다섯 assert 어디에도 걸리지 않는 구멍"으로 명시하고, 5.5 `-prompt`의 회수 주장도 같은 내용으로 정정했다.

**warning 처리.**
- 5.2/5.3 격자 충돌 — 5.3 `-approach`에 "5.2의 `candidate_grid`는 지난 정책의 기록이고 이번 절은 재심의라 격자를 다시 등록했다"를 적었다. 금지된 것은 *결과를 본 뒤* 넓히는 일이며, 넓힌 양끝(0.35·0.75·0.80) 어디에도 최저점이 없어 답은 0.55로 같다는 것을 증거로 함께 적었다.
- 5.9 `-reading` — "폭 34.55는 `2 × 17.28`"은 34.56이라 어긋난다. 셀을 돌려 `q=17.2759…`·`2q=34.5519…`를 확인하고, 두 값이 각각 따로 반올림된 결과라는 설명으로 바꿨다.
- 5.10 `-structure` — Makefile이 부르는 `src.*` 다섯 모듈이 놓일 `src/`를 트리에 추가했다.
- 5.6 `-approach` ① — "시드를 바꿔 최고를 채택"이라는 들러리를 걷고, 3장 6절이 실제로 쓴 방법(사전 선언 seed 전량 보고)임을 인정한 뒤 "이 절 요청에는 fold라는 고정된 이름이 남지 않는다"를 치르는 값으로 적었다.
- 5.5 `-pitfalls` — 삭제된 `-harness`의 구조 사실 둘이 줄바꿈 하나로 붙어 있던 것을 `### 하네스로 굳히지 않은 대신 문면에 남기는 것` 아래 두 항목으로 세웠다.

**형식화 압력.** `-reading` 9개의 동일 제목·동일 도입과 `-prompt` 9개의 "…맡길 때는 … 싣습니다" 틀을 절마다 다르게 교체했다.


## 4차 — 손잡이 돌리기(`-tuning`) 파트 신설 (markdown 전용, 80 → 83셀)

새 자리는 `… → [코드②] → -reading → **-tuning** → -pitfalls → (-harness)`. 코드 셀은
`full_solution`·`slots`·`block_split`·`static_output`·`outputs` 전부 무변경(직렬화 대조 완전 동일).
`concept.json`은 `binds_cells` 3줄만 늘었다.

### 자격 판정 — 9개 실습 절 중 3개 채택

후보를 코드에서 뽑은 뒤 **전부 그 절 fixture로 직접 돌려** 판정했다. 재현 스크립트는
`outputs/tuning/<section-id>.py`(고정 seed, fixture 내장, 그 셀과 동일 조건).

**채택 3절**

| 절 | 손잡이 | 3설정 | 움직인 것 / 치르는 것 |
|---|---|---|---|
| 5.6 cross-validation-distribution | `RandomForestClassifier(n_estimators=100, ...)`에 `max_depth`가 **안 적힌 자리** (둘째 셀 `ml-11-04-group-leakage` 기준) | `None`·`3`·`1` | 행 CV 0.938→0.637→0.551, gap 0.388→0.130→0.041인데 **group CV는 0.550·0.507·0.510으로 불변**. 얕게 깎으면 gap이라는 진단 자체가 사라지는 것이 치르는 값 |
| 5.8 calibration-conformal-uncertainty | `method="sigmoid"` (매핑 유연도) | 씌우지 않음·`"sigmoid"`·`"isotonic"` | Brier 0.104→0.077→0.079, 서로 다른 확률 값 708→606→**32**. 유연도의 대가는 확률 해상도이고, calibration 750→100행에서 isotonic만 0.079→0.083으로 벌어져 "유연도는 행으로 산다"가 실측으로 나옴 |
| 5.9 conformal-intervals-abstention | `RandomForestRegressor(n_estimators=200, max_depth=8, ...)`의 `max_depth` | `2`·`8`·`None` | 폭 36.03→34.55→34.77(**-4.1%뿐**), test R² 0.546→0.481→0.463, `cement>=300` coverage 0.844→0.781→0.781. 이 손잡이로는 slice 미달을 못 고친다는 것이 결론 |

5.9는 `q`가 잔차 분위수라 모델이 좋아져도 **coverage는 유지되고 폭만 움직인다**는 구조를 표가
그대로 보여 준다(전체 coverage 0.899·0.876·0.872). 8.4의 "fit 인자로 못 고친다" 교훈과 같은 모양.

**미채택 6절 — 실측 근거를 각 `-reading` 말미에 한 문단으로 남김**

| 절 | 후보 | 실측 판정 |
|---|---|---|
| 5.1 metrics-and-business-cost | 없음 | 학습되는 모델이 한 줄도 없고 네 칸이 전부 회의가 확정한 집계 상수 |
| 5.2 error-cost-and-metric-contract | threshold·비용 단가·guardrail | 셀이 **이미** 5설정 비교표(8.3 사유). 단가·한도는 비용표·팀 약속에서 온 서명값 |
| 5.3 threshold-cost-curves | 브리프의 `alpha`는 `axvspan(alpha=0.10)` 투명도라 손잡이 아님. 실질 후보는 격자 간격 | 간격을 `0.05`→`0.001`(후보 10→461개)로 줄여도 **배포되는 값은 `t=0.55` cost 183,000 contacts 99로 불변**. 움직인 것은 용량에 막혀 못 쓰는 전역 최소뿐(0.50→0.504). 게다가 결과를 보고 격자를 다시 짜는 것은 이 셀 주석이 금지한 행동 |
| 5.5 roc-pr-lift | `weights`는 데이터 유병률이라 고를 값이 아님. 실질 후보는 없는 `class_weight` | `"balanced"`로 roc_auc 0.879→0.888, AP 0.638→0.584. 방향이 갈려 교환처럼 보이나 **같은 설정의 5-fold AP가 0.505~0.741(폭 0.237)**. 폭 0.237 위에서 0.054를 두고 고르는 셈 — 5.6이 세우는 기준에 스스로 걸린다 |
| 5.7 nested-tuning-automl | `n_estimators`·탐색 예산 | 예산을 후보 2·6·72개로 갈면 inner roc_auc 0.876·0.870·0.919, 적합 8→24→288회(0.4→15.2초). 그런데 **셋을 정직하게 채점할 표면이 이 절 안에 없다** — inner는 이 절이 낙관적이라 결론 낸 값이고, test로 재면 `(test_open_count=1)`이 3이 된다. 절의 규율이 스스로 이 셀을 거부 |
| 5.10 model-comparison-harness | 없음 | 두 셀의 숫자가 전부 다른 실행이 남긴 증거 배열이고 게이트 4개는 심의 서명값 |

`threshold-operations-policy`(5.4)는 개념 전용이라 손대지 않았다. 5.1·5.5의 하네스화 "안 한다"
판단도 그대로 유지했다(`-tuning`은 별개 축).

### 형식화 방지

`-tuning` 3셀의 제목·여는 문장·표 제목을 서로 다르게 세웠다 — 5.6은 "모델을 조여서 gap을 지울 수
있는가"(제안을 반박하는 구조), 5.8은 "매핑을 더 유연하게 하면 더 잘 맞습니까"(유연도 축 3칸),
5.9는 "띠를 좁히는 손잡이는 어디에 있는가"(처방이 빗나가는 구조). 미채택 6절의 문단도 절마다
다른 사유 유형(상수 / 이미 비교표 / 불변 / 잡음 이하 / 채점 표면 부재 / 서명값)으로 갈랐다.

### 검증

`python3 scripts/check_tuning_tables.py evaluation-tuning-uncertainty` → **3셀 42값 0실패** ·
`check_prose_citations.py` 미확인 인용 0 · `validate_concept.py` 게이트 통과 ·
`binds_cells` 총집합 == 셀 id 83개(순서 일치)·중복 0 · 코드 셀 14개 직렬화 완전 동일 ·
코드 셀 리드인 14/14 · `sync-viz-assets.py` 재실행 · `frontend/src/content/ml/evaluation-tuning-uncertainty/`
미러 동기화(80→83셀).


## 5차 — 작업 기록(`.md`) 재정의 + `-tuning` 개명 (markdown 전용, 83 → 76셀)

두 축을 동시에 돌렸다. ① `-tuning` 3셀에서 "손잡이 돌리기" 비유를 걷고 실무 시각으로 다시 썼다.
② "이 단계는 하네스로 굳힐까요"(`-prompt` 9곳)와 "반복되면 하네스로 굳힙니다"(`-harness` 7셀)를
전부 폐기하고, 그 자리에 **코딩 에이전트가 읽는 의사결정 기록 `.md`**를 넣었다. `-harness` 7셀은
삭제하고 `binds_cells`에서도 뺐다. 코드 셀은 `ml-11-02-threshold-confusion`의 주석 **한 줄**
(`손잡이만 돌립니다` → `threshold만 옮깁니다`)을 뺀 전부가 직렬화 동일이며, 그 셀도
`slots`·`block_split`·`static_output`·`outputs`는 무변경(슬롯 답 4개 유일·순서 유지 재확인).

### `-tuning` 개명·재작성 (표·수치·재현 스크립트 전부 유지)

| 셀 | 새 제목 | 바꾼 것 |
|---|---|---|
| 5.6 | `### 하이퍼파라미터 조정 — 모델을 조여서 gap을 지울 수 있는가` | 여는 문장에 "첫 실행 값은 결론이 아니다 → 설정을 바꿔 두세 번 더 잰다"를 넣고, "비어 있는 그 자리가 손잡이" → "바꿀 값이 앉을 곳은 괄호 안인데 비어 있다". 마무리를 "설정에 남기는 값은 `max_depth`를 적지 않은 지금 셀 그대로"로 |
| 5.8 | `### 하이퍼파라미터 조정 — 매핑을 더 유연하게 하면 더 잘 맞습니까` | "첫 설정 하나만으로는 최선인지 판정되지 않는다"를 근거 문장에 붙이고, "돌릴 자리는 문자열 하나" → "바꿀 값은 인자 하나, 문자열 하나". 마무리를 `method="sigmoid"`로 명시 |
| 5.9 | `### 하이퍼파라미터 조정 — 띠를 좁히는 인자는 어디에 있는가` | "이 손잡이가 살 수 있는 것"·"`alpha`는 이 자리의 손잡이가 아닙니다" 등 4곳을 인자/조정 대상 표현으로. 마무리를 `max_depth=2`로 명시 |

세 셀의 여는 문장은 서로 다르고(제안 반박 / 근거 부재 / 남은 숙제) 8장의
"한 번 학습해서 나온 값은 다음 실험의 입력"과도 겹치지 않는다. `n_estimators` 문단(소수 넷째
자리, `100`·`500` 동일)과 calibration 대가 문단(여섯 구간 중 다섯이 대각선 아래, `0.89→0.94`만
위 — 가장 확신하는 구간에서 가장 손해)은 손대지 않았다.

### 작업 기록을 넣은 절 (7) — 무게가 실린 항목이 절마다 다름

| 절 | 기록 파일 | 무게 |
|---|---|---|
| 5.3 threshold-cost-curves | `docs/decisions/threshold-policy.md` | 고르지 않은 것과 하지 말아야 할 것 |
| 5.5 roc-pr-lift | `docs/decisions/ranking-report.md` | 상황 |
| 5.6 cross-validation-distribution | `docs/decisions/cv-design.md` | 후보에 있던 것 |
| 5.7 nested-tuning-automl | `docs/decisions/search-budget.md` | 실험 과정 |
| 5.8 calibration-conformal-uncertainty | `docs/decisions/probability-calibration.md` | 고른 것과 그 이유 |
| 5.9 conformal-intervals-abstention | `docs/decisions/conformal-intervals.md` | 상황 |
| 5.10 model-comparison-harness | `docs/decisions/release-review.md` | 고르지 않은 것과 하지 말아야 할 것 |

7절 전부 `-structure` 폴더 트리에 해당 `docs/decisions/*.md` 경로를 추가해 3파트와 4파트를 맞췄다.
삭제한 `-harness`의 살릴 사실은 전부 기록 항목으로 옮겼다 — 5.3 `apply_threshold`/`choose`·동률
골든 fixture·재심의 trigger, 5.6 시나리오→splitter 매핑과 감사 네 줄, 5.7 실행 기록 필드와 AutoML
심의 항목, 5.8 다섯 단계와 감시 표(임계·조치는 승인 절차로), 5.9 `fit_quantile` 규칙·배포 차단 셋·
보류 네 숫자, 5.10 파이프라인 순서와 게이트 확인 넷.

### 기록을 만들지 않은 절 (2) — 사유가 서로 다름

- **5.1 metrics-and-business-cost** — 굳힐 것이 검사가 아니라 **선언**이고, 그 선언은 위 구조의
  `config/metric_registry.yaml`이 받아 5.2 `config/metric_contract.yaml`에서 심의 서명과 함께
  계약이 된다. 한 절 뒤에 계약 파일이 받을 내용을 `.md`로 한 번 더 적으면 정본이 둘이 된다.
- **5.2 error-cost-and-metric-contract** — 결정 자체가 **이미 파일 한 장의 모양**이다. FN 단가를
  곱셈 결과가 아니라 `{value_lost, p_save}` 두 항으로 적는 것이 곧 "왜 3만 원인가"의 답이라,
  같은 말을 산문으로 옮길 자리가 없다. 대신 `policy_2026-07.json`이 함께 실어야 할 것
  (정책 값·데이터 해시·계약 버전·선택 이력·승인자)을 `-prompt`에서 파일 형태 그대로 보인다.

두 절 모두 `-structure` 트리에 `docs/` 경로가 없어 판단과 그림이 일치한다. 4차의 "5.5는 사람이
읽어야 판단이 나오는 산출물이라 굳히지 않는다"는 결론은 축이 바뀌었으므로 승계하지 않고 다시
판정했다 — 5.5가 남기는 보고 규칙(기준선 병기·gain 병기·기준선 비이전성·순서·보간 금지)은 어느
계약 파일도 들고 있지 않아 기록 대상이다. 이에 따라 5.5 `-pitfalls` 말미의
`### 하네스로 굳히지 않은 대신 문면에 남기는 것` 문단은 걷어 내고 두 사실을 기록으로 옮겼다.

### 유예-회수 장부

`selected_on` 게이트의 회수 자리가 삭제된 `-harness`에서 5.10 `-prompt`의 기록으로 옮겨 갔으므로
`scripts/check_deferral_ledger.py`의 해당 항목을 `MD:nb-model-comparison-harness-prompt`로 갱신
(마커 접두사도 `HARNESS:` → `MD:`). **정렬·동률 대조는 이 장에서 회수되지 않는다**는 선언은 5.5
기록의 닫는 문단과 5.10 기록의 닫는 문단 양쪽에 그대로 남아 있다.

### 검증

`grep -c "손잡이" notebook.json` → **0** · `grep -c "하네스로 굳" notebook.json` → **0**
(`하네스` 자체도 0) · `check_tuning_tables.py` 3셀 42값 **0실패** · `check_prose_citations.py`
미확인 인용 **0** · `check_deferral_ledger.py` **consistent** · `check_risk_lines.py` all consistent ·
`validate_concept.py` 게이트 통과 · `binds_cells` 총집합 == 셀 id **76개**(순서 일치)·중복 0 ·
코드 셀 직전 markdown 14/14가 `**아래 셀** —`로 끝남 · 코드 셀 14개 중 13개 직렬화 완전 동일,
1개는 주석 한 줄만(블록 계약 불변) · bridge 5개 문면 무변경 ·
`frontend/src/content/ml/evaluation-tuning-uncertainty/` 미러 동기화(83→76셀).

## 개념부 용어 정리 라운드 — "하네스"·"손잡이" 폐기 (2026-08-01, `concept.json` 전용)

사용자 지시로 **"하네스"는 `.md` 작업·의사결정 기록**이라는 새 뜻만 갖는다. 옛 뜻(배포를 막는
자동 검사)으로 쓰인 개념부 문면에서 낱말을 걷어 냈다. 검사가 하는 일 자체는 참이므로 내용은
그대로 두고 호칭만 바꿨다. **"손잡이 돌리기" 비유도 폐기** — 학습자가 실제로 타이핑하는 이름
(`하이퍼파라미터`/`파라미터`)으로 바꿨다. sklearn 생성자 인자면 하이퍼파라미터, 직접 쓴 상수나
표시 인자면 파라미터라는 노트북 쪽 구분을 따랐다. 이번 라운드는 **`notebook.json`을 열지 않았다**
(동시 작업 중). 개념부에 실습부의 새 뜻(`.md` 기록)을 새로 설명하지도 않았다.

**교체 8건** — 하네스 3(5.9 다음 절 예고 · **5.10 절 `title`** · 5.10 주경로 안내), 손잡이 5(5.3 도입·불릿
라벨·한 줄 정리 2회 · 5.5 도입 2회). 노브 0.

- **절 `title` 변경**: 「후보 모델 비교 **하네스** — 평균 하나를 넘어서」 → 「후보 모델 비교 **절차** —」.
  절 `id` `model-comparison-harness`는 하류 앵커라 **그대로 둔다**.
- **하류 인용 전수 처리**: 이 제목을 인용하는 곳은 `curriculum.json` 하나뿐이었다(본문 예고·회고·
  한 줄 정리에는 인용 없음, grep 확인). 같은 파일의 ch5 `description`·`key_concepts[7]`(「모델 비교
  하네스」→「모델 비교 절차」)·`sub_topics[9].summary`도 함께 고쳤고, 5.9 다음 절 예고를 새 제목에
  맞춰 「비교 절차를 만듭니다」로 맞췄다.
- threshold는 직접 쓰는 상수라 **파라미터**로 통일했다(하이퍼파라미터 아님). 5.3 한 줄 정리는
  주장 그대로 두고 낱말만 바꿨다.

### 검증

- `concept.json` `grep -o "손잡이|노브|하네스"` → **0**(ML 2~10장 9챕터 전부, 원본·프론트 미러 양쪽).
- `curriculum.json` ML 2~10장 항목 잔존 **0** · 각 챕터 viz `index.json` 잔존 **0**.
- `validate_concept.py` 9챕터 전부 **PASS**.
- `binds_cells`·절 `id` 백업 대비 **완전 동일**(9챕터 전수 비교) — `notebook.json` 미열람.
- `concept.json` 직렬화 왕복 바이트 동일 확인 후 저장(indent 2, 파일별 끝 개행 유지).
- 패치 스크립트를 재실행하면 첫 앵커에서 `AssertionError`로 멈춘다(교체 대상이 실제로 사라졌다는
  역방향 확인).
- `sync-viz-assets.py` 실행 · 미러 `frontend/src/content/ml/<slug>/concept.json` 동기화.


## 라운드 — 기록 `.md` 사실성 감사 (2·3·4·5장)

`scripts/check_record_facts.py`(기록이 인용한 backtick 토큰·수치가 그 절 코드·`static_output`·
다른 markdown에 실재하는지 대조) 결과와 본 채점 지적을 함께 처리했다. **markdown 셀만 수정했고
code cell은 한 셀도 열지 않았다**(백업 대비 전수 비교로 확인). 원칙은 셋 — 실측으로 고치거나,
근거를 만들 수 없으면 지우거나, 아직 없는 산출물은 "제안"임이 문면에서 분명하게.

### 고친 것 (5장)

- **5.10 `## 실험 과정` 4** — "순위층·확률층·결정층 3층 표를 만들고". `ml-11-07-release-gates`가
  내는 표는 후보 / mean AP / 최악 slice / recall / contacts / p95 / 차단된 게이트이고
  **Brier·reliability는 이 절 어느 셀에서도 계산되지 않는다.** 실제로 한 일(게이트 넷을 이름
  붙은 조건으로 걸어 `boosting`이 세 항목에 동시에 걸린 것)로 바꾸고, 확률층은 계산하지
  않았음을 명시했다. `scorecard.csv`의 3층은 `-structure`의 **설계**로 남는다.
- **5.8 `## 실험 과정` 1** — "집합 교집합으로 셈". 이 절 셀은 `train_test_split` 두 번뿐이고
  교집합 assert는 5.9에 있다. "두 번 나눠 세 역할이 서로 다른 행을 쓰게 했고, 겹침은 분할이
  구조로 막아 이 절에서는 따로 세지 않았다"로 고쳤다.
- **5.8 `## 실험 과정` 4** — "bin 별 (평균 예측, 실제 양성률, **support**) 표로 저장". 출력은
  `raw bin: predicted=… observed=…` 두 값뿐이고 support는 계산도 출력도 되지 않는다. 게다가
  같은 절 실수 표가 `bin support를 안 그림`을 **이 자리의 실수로** 지목한다. 출력한 두 값만
  적고 support가 없다는 사실을 그대로 남겨 실수 표와 방향을 맞췄다.
- **5.6 `## 고른 것과 그 이유`** — `new_entity → StratifiedGroupKFold`인데 이 절 코드는
  `GroupKFold(n_splits=5)`이고 `StratifiedGroupKFold`는 네 챕터에서 이 한 줄에만 있었다.
  splitter를 바꾸지 말라는 문서가 다른 이름을 부르고 있어 `GroupKFold`로 맞췄다.
- **5.3 `## 상황`** — "평가도 같은 세계에서 셉니다"가 거짓. 배포값을 고르는
  `ml-11-02-cost-curve`는 반올림 없이 훑고 사이 bridge가 "반올림을 걷어 냅니다"라고 적는다.
  "동률 규칙은 반올림된 세계, 비용 곡선은 원본 확률 — 두 세계가 갈린 채로 남아 있다"로 고쳤다.
  기록 끝의 "무엇이 정본인가는 여기서 답이 나오지 않는다"와도 이제 어긋나지 않는다.
- **5.3 `## 실험 과정` 1** — "지난 정책 artifact 의 다섯 개와 다릅니다"를 뒷받침하는 근거가 절
  어디에도 없어(직전 격자에 대한 서술 자체가 없다) 버리고, 참인 부분(훑기 **전에** 등록)만 남겼다.
- **5.3 `-reading`** — "간격을 **100분의 1**까지 줄여 후보를 10개에서 461개로". 실측: 0.01이면
  47개, **461개는 `0.001`에서만** 나온다(전역 최소 0.504, feasible은 0.55·183,000·99로 불변 —
  `-reading`의 실측 인용은 전부 참이라 그대로 두고 간격 표기만 고쳤다).
- **5.1 "만들지 않는다" 닫는 문장** — 이 절의 사유(한 절 뒤 `metric_contract.yaml`이 받을 내용을
  지금 적으면 장 초입부터 정본이 둘이 된다)로 바꿨다. 5.2는 이미 틀을 깨고 있어 두었다.

### 참으로 판정해 그대로 둔 것 (검사기 잔여 항목)

- `5.10`·`gate`(5.5) — 5.10에 `ml-11-07-release-gates` 셀이 실재하고 `blocked = [gate for gate, ok …]`로
  게이트가 실제로 후보를 떨어뜨린다.
- `oof/*.parquet`(5.5) — "이 **장**이 만드는 것"이라 적었고, 5.10 `-structure`의
  `artifacts/oof/{logistic,forest,boosting}.parquet`가 그것이다.
- `selected_on`·`selected_on == "validation"`(5.10) — 5.2 계약 파일에 `selected_on: validation`
  줄이 실재하고, 유예-회수 장부(`check_deferral_ledger.py`)가 **5.5가 미룬 게이트를 5.10 기록이
  회수한다**고 등록한 항목이다. 회수 문면("gate 단계가 report 앞에 선다")도 5.10 구조와 맞는다.
  지우면 장부가 깨진다.

### 검증

- `check_record_facts.py` 2·3·4·5장 — 남은 항목은 위에 한 줄씩 참/제안 사유를 적은 것뿐.
  0으로 만들려고 참인 문장을 지우지 않았다.
- `check_tuning_tables.py`(17셀 unmeasured 0) · `check_prose_citations.py`(0) ·
  `check_deferral_ledger.py`(consistent) · `check_risk_lines.py`(all consistent) 전부 통과.
- `validate_concept.py` 4챕터 전부 게이트 통과 · `binds_cells` 총집합 == 셀 id 집합 · 중복 0.
- 백업 대비 전수 비교 — **code cell 변경 0**, 리드인(`**아래 셀**`) 수 불변,
  5항목 기록 수 불변(2장 6 · 3장 5 · 4장 6 · 5장 7).
- 직렬화는 파일별 원형 유지(indent 2, 4·5장은 끝 개행 없음) · 프론트 미러 동기화.

## 2026-08-01 프롬프트·하네스·읽는 법·조정 재구성 (markdown 전용)

공통 브리프의 최신 표식 규칙을 적용했다. `-prompt` 9개는 실제 사용자가 입력할 법한 1~2문장
요청체로 줄였고, 인용부호 없이 `<span data-color="primary">**prompt &gt;**</span>` 표식만
색이 바뀌게 했다. 기존 상세 요청의 사실·계약·요구·금지는 바로 아래 `task.md` 하네스의
`상황/계약/요구/금지`로 옮겼다. 회고성 작업 기록·실험 과정·후보·결정·날짜 문단은 전부 삭제했다.

`-reading` 9개는 실제 코드 줄의 `python` fence와 실제 출력 줄의 `text` fence 뒤에 위험·판정·
한계를 서술형 bullet로 배치했다. 반올림 score와 원본 확률의 분리, test 1회, group CV,
`FrozenEstimator`, conformal `k/q`, paired fold와 동률 정렬 미회수 항목을 보존했다.
`-tuning` 3개는 `조정할 코드 → 기존 실측 3설정 표 → 변화/대가/결정`으로 재구성했고,
`max_depth`·calibration `method`·conformal 깊이의 표 수치와 최종 선택을 바꾸지 않았다.

자가검사: prompt 표식 9/9·하네스 9/9·작업 기록 0, reading python/text fence 9/9,
tuning fence/3설정 표/세 bullet 3/3, 코드 리드인 14/14, JSON parse PASS.
코드 셀 14개의 정규화 SHA-256은 작업 전후
`c2e30a1b1f0e2f1369d7dc86b281f3e7f64a629076f894602b4cabda1826bc89`로 동일하다.
남은 약점: 새 `task.md`는 복사 가능한 일반 파일명이며 기존 `-structure`의 실제 경로라고 주장하지
않는다. 따라서 저장 위치와 명명 규칙의 1:1 정합은 후속 제품 계약에서 확정해야 한다.

## 2026-08-01 critic 1차 FAIL 보정 — 누락 계약 복원·옛 작업 기록 제거

직전 기록의 "기존 상세 계약을 하네스로 옮겼다"는 문장은 적용 범위가 실제보다 넓었다. 세 하네스에
남은 누락을 확인해 이번 라운드에서 보정했다. 5.7 nested 탐색에는 보호 열 `age_group`과 탐색
점수로 중요도를 정당화하지 않는 금지를, 5.8 보정에는 `customer_id`·`snapshot_month` 경계와
30일 horizon이 지난 성숙 cohort만 검증하는 계약을 복원했다. 5.10 심의에는 사전 등록
`config/slices.yaml`, 사후 slice 탐색 금지, warm-up·batch·thread 측정 조건, 미측정 증거와
추가 측정 계획을 복원했다.

사용자 결정에 따라 노트북 학습 흐름의 옛 decision-record도 제거했다. `-structure` 7개에서
`docs/decisions/*.md` 행과 "이 절이 남기는 작업 기록" 주석을 삭제하고 남은 트리 연결자를
정리했다. 새 물리 경로는 만들지 않았으며 복사용 `task.md`는 `-prompt` 셀 안에만 존재한다.

역방향 검사에서 위 누락 문자열 13개가 해당 하네스에 모두 존재하고, 세 노트북 전체의
`작업 기록`·`docs/decisions`·`decisions.md`는 0건이다. 셀·binds 76/76, JSON parse,
diff-check PASS이며 코드 셀 해시는 직전 기록과 동일하다. 남은 약점은 `task.md`의 실제 저장
위치가 아직 제품 계약으로 정해지지 않았다는 점이다.
