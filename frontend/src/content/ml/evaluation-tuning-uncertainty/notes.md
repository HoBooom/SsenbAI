# notes — ml.evaluation-tuning-uncertainty (검수자용)

정본 자료: `기계학습/chapters/11_평가_튜닝_불확실성/` (README + 01~07). 플랫폼 형식 = 단일 본문
`body.flow` + 절당 실습 2개(단일 구성 `variants.easy`) + 시각 설계 전량 렌더. assessment 없음(F-QUIZ-001 미구축).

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
