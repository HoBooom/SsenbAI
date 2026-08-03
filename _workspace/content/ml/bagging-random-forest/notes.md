# 8장 배깅과 랜덤포레스트 — 저작 notes (검수자용)

- slug: `bagging-random-forest` / lesson_id `ml.bagging-random-forest` / level L3 / is_model_lesson true
- section_ids(순서 고정): bootstrap-samples · bagging-variance-reduction · feature-subsampling-rf · oob-evaluation-tuning · error-correlation-importance · forest-model-review
- 정본 자료: `ssenbai_학습자료/기계학습/chapters/08_배깅과_랜덤포레스트/`(읽기 전용)
- status: `in_review` (사람 검수 대기). manifest = concept/notebook/visualizations/notes (assessment·applied 미저작 — v2 정책).

## 데이터 카드 (자료 라이선스 결정 인용)

- **UCI WDBC** (Breast Cancer Wisconsin Diagnostic), DOI 10.24432/C5DW2B, UCI 페이지상 **CC BY 4.0**. 1993년 공개 교육용 분류 맥락이며 **의료 진단 도구가 아님**. 본문(10.1·10.2·10.3·10.4·10.6)에서 "의료 진단에 사용 불가"를 반복 명시.
- **UCI Adult**, DOI 10.24432/C5XW20, UCI 페이지상 **CC BY 4.0**. 1994 Census 추출본(48,842행·14특징, 결측 있음)으로 2026년 현실·공정성을 증명하지 않음. 채용·대출·복지 판단 배포 금지를 본문에 명시.
- **실행 코드의 데이터는 실제 WDBC/Adult 행이 아니라 고정 교육 fixture**다(자료 계약). 전 실습이 `sklearn.datasets.make_classification`(고정 seed)으로 자기완결 fixture를 생성 — 개인정보·재배포 위험 없음. 공개 데이터셋은 본문 맥락(어떤 문제에 쓰는가·금지 용도)으로만 인용.

## static_output 실측 (하드 규칙 준수)

- 실행 환경: `/Users/hobongs/Desktop/SsenbAI/tools/viz/.venv/bin/python` — py3.13 / **numpy 2.5.1 / pandas 3.0.3 / sklearn 1.9.0** (자료 README는 sklearn 1.6.1 기준).
- 재현 커맨드: 각 셀 `full_solution`을 독립 파일로 저장 후 `.venv/bin/python cN.py`로 실행, stdout을 문자 단위 채택. (스크래치: `bag_cells/c1..c12.py`, 재캡처 `bag_static_outputs.json`.)
- **결과: 12개 셀 전부 자료 README의 참고 static_output과 문자 단위로 일치**(sklearn 1.6.1→1.9.0 결과 불변). 실측 차이로 인한 본문 수치 보정 없음. 경고/stderr 0.
  - 대표 실측: c5 `train accuracy: 0.706` · c6 `0.407 / 0.744` · c7 `0.925 / 0.790 / [200, 2]` · c8 `548 / 1102 / 5484` · c9 MDI `0.580…0.071` · c10 perm `0.359…0.006` · c11 `660 / 5838` · c12 `contract features: 6 … total nodes: 1708`. 모두 자료값과 동일.
- 본문·시각자료에 인용된 수치(MDI 0.071, perm 0.006, node 660/5838, OOB 0.790 등)는 모두 실측과 결속.

## 블록 계약(§3.2) 보정 — 내용 불변, 경계만

자료는 각 실습에 두 표현을 함께 제공한다: (A) `template`의 `___` 서브식 단위 `slots`, (B) 산문 주석이 붙은 라인 단위 `block_split.blocks`. 둘은 서로 granularity가 다르고 플랫폼 계약(§3.2: `block_split.blocks == slots[].answer`, 앵커 유일·비중첩·문서 순서 — 레퍼런스 `programming/numpy-tensor-sense`가 statement-line 단위)과 충돌한다. 따라서 **statement-line 단위로 정규화**했다(slots == block_split.blocks, 산문·`...` 제거해 full_solution의 실제 코드 substring으로 복원, fixed scaffolding=import/데이터생성 일부는 슬롯 아님으로 표시).

- 자료 `slots`의 서브식이 다른 서브식에 **중첩**되는 셀은 그 라인으로 병합(경계 보정):
  - **c2**(ml-08-01-oob-sets): `np.unique(sample)`⊂`np.setdiff1d(...)` → oob 라인 1블록으로 병합.
  - **c4**(ml-08-02-soft-average): `tree_probability.std(axis=0)`⊂세 번째 print → 3-print 1블록으로 병합.
  - **c6**(ml-08-03-tree-correlation): `np.triu_indices_from(...)`⊂mean_correlation 라인 → 병합.
- **c10·c12**: 자료가 "make_classification…부터 train_test_split"을 한 블록으로 묶어 그대로 data-region 1블록으로 복원.
- 코드 내용(full_solution)은 전혀 바꾸지 않았고, 슬롯 경계만 조정했다. 전 12셀 §3.2 통과(스크립트 검증 ④).
- reveal_on_complete: 자료값 그대로 전부 `true`. hints: 자료에 `hint` 필드 없음 → 키 생략. distractor 없음(단일 easy).

## stack enum 매핑 (§3.1 하드 규칙: sklearn>xgboost>pandas>numpy>python)

| cell | 자료 stack | 채택 | role |
|---|---|---|---|
| ml-08-01-bootstrap | python3,numpy | numpy | practice |
| ml-08-01-oob-sets | python3,numpy | numpy | practice |
| ml-08-02-variance-formula | python3 | python | practice |
| ml-08-02-soft-average | python3,numpy | numpy | practice |
| ml-08-03-root-features | python3,numpy,scikit-learn | sklearn | practice |
| ml-08-03-tree-correlation | …,scikit-learn | sklearn | practice |
| ml-08-04-oob-score | python3,scikit-learn | sklearn | practice |
| ml-08-04-capacity-table | python3,scikit-learn | sklearn | practice |
| ml-08-05-mdi | …,scikit-learn | sklearn | practice |
| ml-08-05-permutation | …,scikit-learn | sklearn | practice |
| ml-08-06-capacity-review | python3,scikit-learn | sklearn | practice |
| ml-08-06-serving-contract | python3,scikit-learn | sklearn | practice |

트리 스크래치 구현 없음(자료가 "분기 로직 읽기"로 대체 — `tree_.feature[0]`, `tree_.node_count` 읽기). 전부 practice(원리 scratch 셀 없음).

## 시각자료 렌더 대장 (설계안 전량 = 31개, 전부 frames)

표현 판단: 자료 설계의 "변화 요소"가 상태 전환(버튼)으로 충분히 성립하고 결정론·품질을 보장하려 **전 31개를 frames**로 렌더(빌드 가이드 §5.1 "애매하면 frames" + math-track 기본값). 조작-반응 SVG는 미채택(0개) — SVG 외부 http 참조 검사는 자동 통과. 프레임: 1280×720, ASCII/mathtext만(프레임 내 한글 0), Paper & Ink 팔레트(white/ink/blue+orange). 렌더 소스: `src/_bagviz.py`(공용 헬퍼) + `src/<viz_id>.py`(스텁, 커밋). alt는 index.json에 한글로 제공(접근성).

| 자료 VN | viz_id | 절 | states |
|---|---|---|---|
| V8-1 | ml-08-01-lottery-to-sample | bootstrap-samples | 2 |
| V8-2 | ml-08-01-three-bootstraps-trees | bootstrap-samples | 3 |
| V8-3 | ml-08-01-row-tree-grid | bootstrap-samples | 3 |
| V8-4 | ml-08-01-unique-oob-ratio | bootstrap-samples | 3 |
| V8-5 | ml-08-01-group-boundary | bootstrap-samples | 2 |
| V8-6 | ml-08-02-wobbling-boundary | bagging-variance-reduction | 2 |
| V8-7 | ml-08-02-variance-surface | bagging-variance-reduction | 3 |
| V8-8 | ml-08-02-voting-board | bagging-variance-reduction | 2 |
| V8-9 | ml-08-02-independent-common-error | bagging-variance-reduction | 2 |
| V8-10 | ml-08-02-plateau-cost | bagging-variance-reduction | 2 |
| V8-11 | ml-08-03-double-lottery | feature-subsampling-rf | 2 |
| V8-12 | ml-08-03-monopoly-vs-spread | feature-subsampling-rf | 2 |
| V8-13 | ml-08-03-maxfeatures-acc-corr | feature-subsampling-rf | 1 |
| V8-14 | ml-08-03-signal-miss-prob | feature-subsampling-rf | 2 |
| V8-15 | ml-08-03-correlated-substitute | feature-subsampling-rf | 3 |
| V8-16 | ml-08-04-oob-vote-assembler | oob-evaluation-tuning | 3 |
| V8-17 | ml-08-04-accuracy-hidden-cost | oob-evaluation-tuning | 2 |
| V8-18 | ml-08-04-group-time-before-oob | oob-evaluation-tuning | 2 |
| V8-19 | ml-08-04-oob-plateau-budget | oob-evaluation-tuning | 2 |
| V8-20 | ml-08-04-depth-leaf-nodes | oob-evaluation-tuning | 3 |
| V8-21 | ml-08-05-error-matrix-stripe | error-correlation-importance | 2 |
| V8-22 | ml-08-05-mdi-accumulation | error-correlation-importance | 3 |
| V8-23 | ml-08-05-mdi-illusion | error-correlation-importance | 2 |
| V8-24 | ml-08-05-permutation-lab | error-correlation-importance | 4 |
| V8-25 | ml-08-05-single-group-permutation | error-correlation-importance | 3 |
| V8-26 | ml-08-06-artifact-lineage | forest-model-review | 3 |
| V8-27 | ml-08-06-dataset-cards | forest-model-review | 2 |
| V8-28 | ml-08-06-review-dashboard | forest-model-review | 2 |
| V8-29 | ml-08-06-accuracy-latency-pareto | forest-model-review | 2 |
| V8-30 | ml-08-06-tree-memory-blocks | forest-model-review | 2 |
| V8-31 | ml-08-06-request-schema-gate | forest-model-review | 4 |

- output_visual_ref(자료 실습↔설계): c1→V8-1, c2→V8-3, c3→V8-7, c4→V8-8, c5→V8-12, c6→V8-13, c7→V8-16, c8→V8-19, c9→V8-23, c10→V8-24, c11→V8-29, c12→V8-31.
- 시각자료 수치는 실측 셀 값과 결속(예: mdi-illusion=c9/c10 값, depth-leaf-nodes node 총합, variance-surface=공식 계산, lottery=seed 7 실측 [5,3,4,5,3,4]).

## 콘텐츠 축 적용/생략 (절별 1줄)

- 10.1: 개념·AI연결·bootstrap 실패(누수/편향)·실무 provenance 전개. 수식=OOB 포함확률 공식 formula 1개. 코드축=실습 2(numpy). 시각 5.
- 10.2: 개념·분산 공식(formula, σ²[1+(T-1)ρ]/T)·투표vs확률·자원 절충. 코드=variance 공식·soft average 2. 시각 5.
- 10.3: RF 이중 무작위성·max_features 절충·상관 특징. 코드=sklearn 루트/상관 2. 서사 절(Flow 07·08·09)은 코드 0 허용. 시각 5.
- 10.4: OOB 조건·group/time·plateau·깊이. 코드=OOB 점수·용량표 2(sklearn). 시각 5.
- 10.5: 오류 상관·MDI vs permutation·해석 한계. 코드=MDI·permutation 2(sklearn). 시각 5.
- 10.6: 심의 전 계약(데이터카드·평가·지연·메모리·serving·배포·모니터링). 코드=용량 비교·serving fixture 2. 시각 6.

## 판단 지점 (사람 검수 인계)

1. **prerequisites=`ml.decision-trees`**(커리큘럼·task 지정) 사용. 현재 `_workspace/content/ml/`에 `decision-trees` 콘텐츠 dir 미존재(v2 배치 병행 저작 대상). related_lessons는 실재 확인 레슨이 없어 **키 생략**(스텁 금지 원칙).
2. **`실제 사용 흐름` 4단계 블록이 6개 절에 동일 반복** — 자료가 각 절에 동일 수록(빌드 가이드 §2.1 이관 지시 준수). 자료의 "첨부 이미지 4단계 카드" 메타 문구는 플랫폼 맥락에 맞게 축약(이미지 참조 문장 제거, 4단계·연결 안내는 유지).
3. **전 시각자료 frames 채택**(SVG 0). 자료 설계 중 대시보드형(V8-28)·실험실형(V8-24)·게이트형(V8-31)은 조작-반응 성격이 있으나 결정론·품질 위해 상태 프레임으로 표현. 인터랙티브 SVG 승격이 필요하면 검수 후 재작업 가능.
4. **블록 statement-line 정규화**(위 §블록 계약) — 자료의 서브식 slots를 라인 단위로 통일. 학습 경험상 라인 배치가 적절한지 검수 확인 요망(레퍼런스 numpy-tensor-sense와 동일 방식).
5. 시각자료 프레임은 교육 schematic(합성 예시 값·seed 고정)이며 실제 WDBC/Adult 행이 아님 — dataset-cards만 공개 metadata(연도·라이선스·행수) 표기.

## v2 표준 개선 (2026-07-24)

tools/viz DESIGN.md v2 기준으로 레슨을 재정비했다. _bagviz.py의 구팔레트 상수(#1a1a1a·#0066cc·#e8730c 계열)를 v2 Paper & Ink 팔레트(#37352f·#2a6fdb·#e07b16 계열)로 치환하고 frames 31종 75장을 클라우드에서 전량 재렌더해 교체했다. 이 레슨에는 인터랙티브 HTML 항목이 없어 sandbox 보강 대상은 없었고, index.json frames 참조와 재렌더 산출물 75장이 1:1로 일치함을 검증했다. 본문 차분 결과 10장 md에는 '주경로와 심화' 콜아웃·(심화) 소제목이 없어 concept.json 이식 대상이 0절이었다. 프론트(src/content·public frames) 동기화 및 content_version 2 반영.

## 「코드로 이해하기」 7파트 재저작 (2026-07-31)

### 무엇을 했는가

`notebook.json`을 18셀(code 12 · markdown 6)에서 **48셀(code 12 · markdown 36)**로 확장했다. 절마다
`상황 → 왜 이 접근 → 구조 → 코드 → bridge → 코드 → 프롬프트·실수 → 하네스화` 7파트 그룹을 세웠다.
**기존 셀 id는 하나도 바꾸거나 지우지 않았다.** 기존 `nb-<section>-intro` 6셀은 새로 만들지 않고
**성격을 다시 써서 파트 1(상황) 자리로 편입**했다(4장 선례). 신설 30셀은
`nb-<section-id>-{approach,structure,bridge,pitfalls,harness}` 규약을 따른다.

| 절 | binds 순서(8셀) |
|---|---|
| bootstrap-samples | intro · approach · structure · `ml-08-01-bootstrap` · bridge · `ml-08-01-oob-sets` · pitfalls · harness |
| bagging-variance-reduction | intro · approach · structure · `ml-08-02-variance-formula` · bridge · `ml-08-02-soft-average` · pitfalls · harness |
| feature-subsampling-rf | intro · approach · structure · `ml-08-03-root-features` · bridge · `ml-08-03-tree-correlation` · pitfalls · harness |
| oob-evaluation-tuning | intro · approach · structure · `ml-08-04-oob-score` · bridge · `ml-08-04-capacity-table` · pitfalls · harness |
| error-correlation-importance | intro · approach · structure · `ml-08-05-mdi` · bridge · `ml-08-05-permutation` · pitfalls · harness |
| forest-model-review | intro · approach · structure · `ml-08-06-capacity-review` · bridge · `ml-08-06-serving-contract` · pitfalls · harness |

### 설계 의도

- **관통 시나리오**: 부품 검사 라인의 불량 판정 모델 하나를 6절이 이어서 다룬다. group key는 `lot_id`,
  카나리아 열은 부품 일련번호, 배포 환경은 라인 엣지 PC(요청당 50ms). 실행 데이터는 종전대로 전부
  `make_classification` 고정 fixture이며 실제 검사 로그가 아니다(자료 계약 유지).
- **버린 대안은 실무에서 실제로 갈리는 선택지만** 실었고, 6절 중 5절에서 "부분적으로만 맞습니다" 판정을
  최소 하나 이상 뒀다(pasting·random subspace·k-겹·열 제거 후 재학습·SHAP·지연 병기).
- **하네스화 형태를 절마다 다르게** 했다 — 10.1 YAML 게이트 선언 · 10.2 python 함수 · 10.3 순서 있는 관문
  목록 + CSV 근거 열 · 10.4 Makefile 의존 관계 · 10.5 pytest · 10.6 JSON manifest.

### 수치 결속 — 기존 인용 전부 보존

`concept.json`의 시각자료 설명이 인용하는 셀 값(voting-board `[0.25, 0.65, 0.75]`, depth-leaf-nodes
`548/1102/5484`, tree-memory-blocks `660/5838`, pareto `0.844/0.867`, mdi-illusion `0.071`,
permutation-lab `0.879`·`0.359`·`0.006`)을 **한 개도 바꾸지 않았다.** 코드 재저작은 주석 추가와
`print`·표·그림 추가에 한정했고, 모든 fixture(`random_state`·행 수·열 수·트리 수)는 원본 그대로다.
전 12셀을 `tools/viz/.venv/bin/python`(py3.13 / numpy 2.5.1 / pandas 3.0.3 / sklearn 1.9.0 /
matplotlib 3.11.0)으로 재실행해 stdout을 문자 단위로 다시 채웠다. 경고·stderr 0.

### outputs[] — 타입별 개수

`stream` 13 · `table` 8 · `image` 5(총 26원소). **모든 셀에 그림을 넣지 않았다** — 행렬·곡선·
before/after인 다섯 자리에만 `image`를 뒀다.

| 셀 | outputs | 그림이 보여 주는 것 |
|---|---|---|
| `ml-08-01-oob-sets` | stream · image | (트리×행) in-bag 횟수 격자 — 0인 칸이 OOB |
| `ml-08-02-variance-formula` | table · stream · image | T=1~25 분산 곡선 3개와 rho 바닥 점선 |
| `ml-08-03-tree-correlation` | stream · image | 12×12 트리 상관 행렬 두 장(max_features 1 vs None) |
| `ml-08-04-capacity-table` | stream · table · image | 총 node 대비 OOB 정확도 꺾은선 |
| `ml-08-05-permutation` | stream · image | MDI vs held-out permutation 짝 막대 + 반복 표준편차 오차막대 |

- 이미지는 `outputs/src/<cell_id>.py`(Agg · 고정 seed · `figsize`/`dpi` 상수 · `facecolor="white"` ·
  `bbox_inches` 미사용 · **기본 matplotlib 스타일**)로 재현하고 `outputs/<cell_id>/<stack>-1.webp`로
  저장했다. 선언 `width`/`height`는 실제 픽셀과 일치한다(1280×480 · 1280×640 · 1440×680 · 1280×640 ·
  1360×680). 라벨은 전부 ASCII라 한글 폰트 등록이 필요 없었다.
- **`outputs`가 `static_output`을 전부 덮는지** 자동 검사했다. `[matplotlib figure]` 줄을 뺀 모든 줄이
  `stream` 텍스트이거나 `table` 셀 값 토큰으로 복원된다. 고정 소수 자릿수(`0.783`·`0.844`·`0.112` 등)는
  `table`에 **문자열로** 저장해 렌더에서 `0.78`로 잘리지 않게 했다.

### bridge 셀 — fixture 차이 명시

6개 bridge 모두 앞 셀의 **실제 출력 숫자를 인용**해 축을 튼다. 그리고 10.1·10.5를 뺀 네 절은 두 코드 셀의
fixture가 다르므로 "견주지 마십시오"를 문면에 박았다.

| 절 | 두 셀의 관계 |
|---|---|
| 10.1 | 같은 fixture·같은 크기, seed만 1·2·3 |
| 10.2 | ①은 데이터 없는 공식, ②는 확률 표. `tree_std`와 곡선 세로축은 **다른 양**임을 명시 |
| 10.3 | 180×6 → 240×8(+잡음 3%), 트리 6→12. `0.706`과 견주지 말라고 명시 |
| 10.4 | 200×6 → 240×8. `oob 0.790`과 견주지 말라고 명시 |
| 10.5 | **fixture·seed·포레스트가 전부 동일.** 이 챕터에서 두 셀 값을 직접 비교해도 되는 유일한 자리 |
| 10.6 | 300×10 → 240×6. 확인 대상이 점수에서 입력 계약으로 바뀜을 명시 |

### 검사 5 — 산문이 제안한 검사를 12개 모범 답안 전부에 실행

| 검사(출처) | 결과 | 처리 |
|---|---|---|
| `bootstrap_after_split`(10.1 YAML) | **4셀 FAIL** — `ml-08-01-bootstrap`·`ml-08-01-oob-sets`·`ml-08-03-root-features`·`ml-08-04-oob-score` | 무르게 고치지 않고 `paths: ["src/**/*.py"]`로 **적용 경로를 자름**. 넷은 뽑기 자체를 보는 원리 fixture라 split이 없다는 사실을 10.1 하네스 본문에 그대로 적었다 |
| `assert len(oob) == round(0.368*n)`(10.1 실수 표) | **FAIL** — 6행 fixture의 OOB는 3행, 기대는 2행 | 게이트에서 뺐다. 비율은 `record_always`에 **기록만** 하고 통과 조건으로 쓰지 않는다 |
| 관문 ④ 보고 점수는 holdout에서(10.3 순서 목록) | **3셀 FAIL** — `ml-08-03-root-features`·`ml-08-03-tree-correlation`·`ml-08-04-oob-score`가 `forest.score(X, y)` | 검사를 유지하고, 관문의 실제 형태를 "코드에 `score(X, y)` 금지"가 아니라 **"`adopt_basis` 열이 가리키는 점수의 출처가 holdout인가"**로 정정해 본문에 적었다 |
| `holdout_touches --max 1`(10.4 Makefile) | **1셀 FAIL** — `ml-08-05-permutation`이 `permutation_importance(...)`와 `score(X_test, y_test)` 두 지점 | 예외를 **조건부**로 등록(`purpose=interpretation` + `selects_model=false`). 모델 선택에 쓰이면 예외 자격 상실 |
| 같은 게이트 — 부수 발견 | `ml-08-06-capacity-review`가 같은 `score(X_test, y_test)`를 표용·출력용으로 **두 번** 호출 | **코드를 고쳤다**(한 번 재서 `accuracy` 변수에 담음). 값 변화 없음. 이 사실을 10.4 하네스 본문에 적었다 |
| `test_baseline_is_usable`(10.5 pytest) | PASS — `0.879 >= 0.70` | 유지 |
| `test_canary_is_not_influential`(10.5) | PASS — `random_id` perm `0.006` ≤ std `0.007` | 유지. MDI가 `0.071`을 준 것과 결론이 반대라는 점이 이 절의 교육 지점 |
| `test_rank_gap_between_mdi_and_permutation`(10.5) | **처음 형태 FAIL** — `random_id`가 MDI 5위 → perm 3위(간격 2) | 허용 간격을 늘리지 않고 **순위 매길 자격**을 먼저 물었다(`perm > perm_std`인 열만 비교). `random_id`·`noise_0`·`noise_1`이 빠지고 `signal_*` 둘만 남아 PASS. 기준을 낮춘 것이 아니라 0과 구분되지 않는 값에 순위를 매기던 것이 잘못이었다는 판정 |
| manifest 규칙 ① `value` 있는데 `source` 없으면 반려(10.6 JSON) | PASS | 다만 **통과 이유가 "이 절이 지연을 재지 않았기 때문"**임을 본문에 적었다. 실제 발행을 여는 것은 규칙 ②(서명)이며, 규칙 ①은 거짓말만 막는다 |
| `variance_evidence`(10.2 python 함수) | 실행 완료 — 단일 트리 `0.228` · T=12 `0.076` · T=100 `0.026` | 10.2 두 셀에는 학습하는 추정기가 없어 **10.3 fixture**로 측정했고 그 사실을 본문에 적었다. 독립 가정값 `0.228/√12 ≈ 0.066`보다 실측이 높다는 점을 `rho > 0`의 증거로 사용 |

### 판단 지점 (검수 인계 추가분)

6. **10.3·10.4 셀이 학습 데이터에서 점수를 찍는다.** 목적이 상관 비교와 학습·OOB 격차 제시라 그대로 뒀고,
   그 사실을 10.3 실수 표와 10.3 하네스에 명시했다. 검수에서 holdout 분할 추가가 낫다고 판단되면 10.3의
   두 셀은 `train_test_split` 도입이 가능하나, `0.407 / 0.744` 상관 값이 바뀌므로 `ml-08-03-maxfeatures-acc-corr`
   시각자료 설명과의 정합을 다시 봐야 한다.
7. **`ml-08-04-capacity-table` 셀 파라미터와 `ml-08-04-depth-leaf-nodes` 시각자료 설명의 축이 다르다**
   (셀은 트리 수와 깊이를 함께 바꾸고, 시각자료 설명은 `depth 2/4/None`으로 적혀 있는데 node 총합
   `548/1102/5484`는 같다). 이번 작업에서 만들지 않은 기존 불일치이며, 셀 값을 바꾸지 않아 악화시키지도
   않았다. 별도 정정 대상으로 남긴다.
8. **10.5 하네스 pytest 조각의 `_rank`는 본문에 정의하지 않았다.** 순위 부여 헬퍼이고 이 절의 논점이 아니라
   생략했다.

### 검증 (전부 실행)

- 전 12 코드 셀 재실행 → stdout이 `static_output`(figure 줄 제외)과 **문자 단위 일치**, stderr 0.
- 블록 계약 전 셀 통과 — `block_split.blocks == [slot answers]`, 각 답이 `full_solution`의 **유일한**
  연속 부분문자열, 문서 순서 보존.
- `binds_cells` 총집합(48) == 셀 id 집합(48), 중복 0, 절마다 8셀.
- `outputs` 커버리지 검사 통과 — `[matplotlib figure]` 외 모든 출력 줄이 `stream`/`table`로 복원됨.
- image 5개: `src`·`source` 실재, 선언 크기 == 실제 픽셀, 재현 소스에 `matplotlib.use("Agg")` 존재.
- `python3 scratchpad/validate_concept.py …/concept.json` → 게이트 통과.
- `python3 scripts/sync-viz-assets.py` → `frontend/public/content/ml/bagging-random-forest/outputs/`에
  webp 5장 착지(`src/`는 제외). 미러 `frontend/src/content/ml/bagging-random-forest/` 동기화.
- webp 5장을 직접 열어 라벨 잘림·겹침을 확인했고, `ml-08-03-tree-correlation`(두 번째 subplot의 중복
  ylabel 제거)과 `ml-08-04-capacity-table`(마지막 점 라벨이 오른쪽으로 잘림 → 왼쪽 정렬 + xlim/ylim 고정)
  두 그림을 고쳐 다시 구웠다.
- `concept.json` 변경분은 `binds_cells` 6개뿐이다. 절 `id`·`title`·`한 줄 정리`·다음 절 예고·`visual`
  블록·접기는 손대지 않았다. 기계적 하네스 소제목(`### 2026 하네스` 류)과 `주경로와 심화` 콜아웃은
  이미 0건이라 삭제 대상이 없었다.

## 절 번호 재번호 + warning 정정 라운드 (2026-07-31)

### `8.N` → `10.N` (리더 확정)

`bagging-random-forest`는 **10번째 레슨**인데 노트북 절 번호가 `8.1`~`8.6`이라 8장 `decision-trees`(실제 `8.1`~`8.6`)와 정면 충돌했다. 6장 `6.x`, 8장 `8.x`, 9장 `9.x`는 레슨 순번과 일치하고 10장만 어긋나 있었다.

기계적 일괄 치환을 하지 않고 한 건씩 문맥을 확인했다.

| 대상 | 건수 |
|---|---|
| 학습자에게 보이는 `## 8.N 실습` 제목 | **6** |
| `notebook.json` 본문 안 상호참조 | **24** |
| `notebook.json` 합계 | **30** |
| `concept.json` 절 참조 | **0**(원래 없었다) |
| `notes.md`(내부 문서) 절 참조 | 44 — 함께 갱신 |

**바꾸지 않은 것**: `8.8배`(node 비율, 5곳 — `nb-model-review-...` 본문 3곳 + `ml-08-06-capacity-review` 표 caption 1곳 + 실수 표 1곳)는 수치이지 절 번호가 아니다. 셀 id `ml-08-*`(12개)와 `outputs/` 디렉터리 이름은 `binds_cells`·`image.src`가 참조하므로 그대로다.

재번호 후 `8.N` 잔존은 위 `8.8` 5건뿐이고 `10.N`은 30건이다.

### warning ① — 10.2 `outputs[]` table 첫 열이 `""` (`ml-08-02-variance-formula`)

`T=1`~`T=20`을 이름 없는 열로 싣고 있었다. 계약 §2.2에 pandas 인덱스용 `index` 필드가 따로 있다. `columns`에서 빈 열을 빼고 행 첫 값을 `index: ["T=1","T=2","T=5","T=10","T=20"]`로 옮겼다. 키 순서는 계약대로 `columns → rows → index → caption`. `static_output`·`caption`·값은 변화 없고 `outputs` 커버리지도 그대로 통과한다.

### warning ② — 10.4 개념 시각자료와 셀의 숫자 충돌 (선재, 이전 notes 판단 지점 7번)

**실행으로 어느 쪽이 참인지 확인했다.** 같은 fixture(`make_classification(n_samples=240, n_features=8, n_informative=5, n_redundant=1, random_state=9)`)에 `RandomForestClassifier(random_state=2)`를 돌린 실측:

| 설정 | 총 node | 트리 0번 잎 수 | 표본 6 미만 잎 |
|---|---:|---:|---:|
| 40그루 · depth 3 | **548** | — | — |
| 80그루 · depth 3 | **1102** | 7 | 0 |
| 80그루 · depth None | **5484** | 39 | 31 |
| 80그루 · depth 2 | **556** | 4 | 1 |
| 80그루 · depth 4 | **1856** | 12 | 5 |
| 80그루 · depth 6 | **3666** | 25 | 17 |

셀 `ml-08-04-capacity-table`의 548/1102/5484가 **참**이다(트리 수와 깊이를 함께 바꾼 세 설정). 시각자료 `ml-08-04-depth-leaf-nodes`는 그 세 숫자를 빌려다 `depth 2/4/None`에 붙여 놓은 것이었다 — depth 2의 실제 총 node는 548이 아니라 **556**이고, depth 4는 1102가 아니라 **1856**이다.

시각자료 쪽을 실측으로 고쳤다(`visualizations/src/_bagviz.py::viz_ml_08_04_depth_leaf_nodes`).

- 상태를 `depth 2 / depth 4 / depth 6`(80그루 고정)으로 두고 총 node를 **556 / 1856 / 3666**으로 교체했다. `depth None`을 뺀 이유는 잎이 39개라 막대가 읽히지 않기 때문이고, 깊어질수록 작은 잎과 node가 는다는 이 자료의 논지는 2→4→6에서 그대로 성립한다(주황 잎 1 → 5 → 17).
- 막대를 도식값에서 **트리 0번의 실제 잎별 표본 수**로 바꿨고, 부제에 `트리 0번의 잎 표본 크기; 포레스트 80그루 전체 node = N`을 적어 "잎은 한 그루, node는 포레스트 전체"라는 단위를 화면에서 밝혔다.
- 막대 25개 상태만 값 라벨 폰트를 줄였다(`fs=9`). `bars()` 헬퍼 자체는 다른 30개 viz가 함께 쓰므로 손대지 않았다.
- s1·s2·s3 세 프레임을 다시 굽고 **직접 열어** 라벨 잘림·겹침을 확인했다.
- `visualizations/index.json`의 s3 label을 `depth 6`으로 바꾸고 세 상태의 `alt`를 실측 수치로 다시 썼다.
- `concept.json`의 해당 `visual` 설명을 렌더 내용과 일치시키고, **두 자료가 다른 실험임을 본문에서 명시**했다 — "10.4 실습 셀은 같은 fixture를 쓰지만 깊이만이 아니라 트리 수까지 함께 바꾸므로 node 합이 548·1102·5484로 다르게 나옵니다".

**앵커 영향 0**: 548/1102/5484는 실행 정본인 `ml-08-04-capacity-table`의 `static_output`·`outputs.table`에 그대로 있고, `concept.json`에서는 원래 이 `visual` 설명에만 있었다. 이제 그 설명은 세 숫자를 **셀의 값으로서** 인용한다.

### 검증

- 전 12 코드 셀 재실행 → stdout이 `static_output`(figure 줄 제외)과 일치. `binds_cells` 48 == 셀 id 48 · 블록 계약 · `outputs` 커버리지 · 이미지 자산 실재 전부 통과.
- `validate_concept.py` 두 챕터 게이트 통과. `sync-viz-assets.py` 실행 후 미러 동기화.
- 재번호 후 `8.N` 잔존 0건(셀 id·`outputs/` 경로·`8.8배` 수치 제외).
- 개념 앵커 파손 0 — `[0.25,0.65,0.75]`·548/1102/5484·660/5838·0.844/0.867·0.071/0.359/0.006/0.879 전부 유지.
- **관측(이번 범위 밖)**: 7개 셀(`ml-08-01-bootstrap`·`ml-08-02-soft-average`·`ml-08-03-root-features`·`ml-08-04-oob-score`·`ml-08-05-mdi`·`ml-08-06-capacity-review`·`ml-08-06-serving-contract`)의 `static_output`이 마지막 개행 하나를 빠뜨리고 있다. 내용은 stdout과 완전히 같고 렌더·커버리지에 영향이 없어 이번 라운드에서는 건드리지 않았다.

## 「코드로 이해하기」 사고 흐름 재구성 (2026-08-01)

### 새 순서 — 48셀 → 59셀

절마다 `상황 → 후보와 판단 → 구조 → 프롬프트+하네스화 판단 → [코드①] → 전환 → [코드②] → 읽는 법 → 실수 → (하네스)`.

| 구분 | 규모 | 내용 |
|---|---|---|
| 신설 | 12셀 | 절마다 `-prompt` · `-reading` |
| 삭제 | 1셀 | `nb-bagging-variance-reduction-harness`(10.2 — 굳히지 않기로 판단) |
| 이동 | 6셀분 | 프롬프트 블록이 `-pitfalls` 머리 → 신설 `-prompt`로. 문면 불변 |
| 불변 | 12 코드 셀 | `full_solution`·`slots`·`block_split`·`static_output`·`outputs` 바이트 동일(검증기 대조) |

셀 id는 하나도 바꾸지 않았다. `-intro`(상황)를 `-situation`으로 개명하지 않은 것은 `binds_cells` 파손을 피하기 위해서다.

### 하네스화 판단 — 6절 중 1절이 "안 한다", 1절이 부분

**10.2 안 한다(하네스 셀 삭제).** 셋을 따졌고 셋 다 굳히는 쪽이 손해였다. ① "분산이 줄었는가"는 포레스트를 도입할 때 한 번 답하는 질문이라 반복되지 않는다. ② 검사가 낼 수 있는 것은 "값이 존재한다"뿐인데, 의미를 만든 것은 `0.076`이 독립 가정의 `0.066`보다 **위**라는 대조이고 그 대조는 통과·실패로 접히지 않는다. ③ $\rho$를 실제로 만지는 장치는 10.3의 `max_features`라, 지금 게이트를 걸면 10.3에서 기준선을 느슨하게 고쳐 통과시키게 된다. 남긴 것은 검사가 아니라 `reports/variance_evidence.json` 기록과 "인용할 파일이 없으면 그 문장을 쓰지 않는다"는 글 쓰는 규율.

- 삭제한 셀의 살릴 사실은 버리지 않았다. 실측 표(`0.228`/`0.076`/`0.026`)와 $\rho > 0$ 대조는 **판단의 근거로서** `-prompt`에 옮겼고("한 번 재 봤기 때문에 다시 잴 필요가 없다"), "트리 수 절충은 사람이 한다"는 문장은 `-pitfalls` 말미로 옮겼다.
- **판단↔구조 일치**: 10.2 `-structure` 폴더 트리에서 `src/checks/variance_audit.py`를 지우고, 왜 거기 없는지를 한 줄 적었다. `reports/variance_evidence.json`은 검사가 아니라 기록이라 남겼다.
- 10.2 `-approach` 후보 ③의 판정 "10.2 하네스로 보냅니다"도 함께 정정했다("이 절 안에서 한 번 재고 끝냅니다").

**10.6 부분(싼 절반만).** 굳히는 것은 manifest의 **모양**(`value`↔`source` 짝, `signoff` 칸)이고, 미루는 것은 게이트 실행기다. 근거는 이 챕터가 스스로 폭로한 사각이다 — **규칙 ①이 통과하는 이유가 "이 절이 지연을 재지 않았기 때문"**이라 지금 이 게이트는 아무 것도 막아 본 적이 없다. 이 자백을 `-harness`에서 `-prompt`의 판단으로 옮겼고, 마저 하려면 무엇이 갖춰져야 하는지(배포 대상 하드웨어 실측 절차)를 명시했다. `-harness`는 "굳히기로 한 절반의 모양"으로 다시 썼고 `signoff`에 `성능 예산 확인` 항목을 넣어 `measurements`가 전부 `null`인 동안 발행이 막히는 경로를 파일 구조로 드러냈다.

**10.1·10.3·10.4·10.5는 "한다".** 넷 다 판정이 참·거짓이고 사람이 볼 것이 남지 않는다(호출의 위아래 관계 / 같은 조건에서 비교됐는가 / 조회 지점 수 / 카나리아가 자기 잡음 폭 안인가). 하네스 형태는 절마다 다르게 유지했다 — yaml 선언 · 순서 있는 관문+CSV 열 · Makefile · pytest · JSON manifest.

**유예 회수 명시**: 10.3 `-prompt`가 "10.2에서는 굳히지 않았다, 이 절은 성격이 다르다"로 시작하고 10.2 실수 표의 baseline 항목이 관문 ②·④로 흡수됨을 적었다. 10.5 `-prompt`가 10.4 게이트에 진 빚(permutation의 held-out 반복 조회)을 갚는 자리가 되어, `.ci/holdout-exceptions.txt` 등록 블록을 10.4 `-harness`에서 10.5 `-prompt`로 옮겼다(10.4에는 "10.5에서 정한다"는 한 줄만 남김).

### `-reading` — 위험 줄과 판정 값

습관 서술("확인합니다")을 쓰지 않고 절마다 **실제 줄**과 **실제로 찍힌 값**을 지목했다.

| 절 | 위험을 지는 줄 | 잘 끝났음을 말해 주는 값 |
|---|---|---|
| 10.1 | `rng.integers(0, 6, size=6)`의 범위·크기 출처 / `oob = np.where(counts == 0)[0]`(OOB의 정의) | `sample size 6  unique rows 3` — 두 수가 갈리는 것이 복원추출의 증거. `oob tree count per row`의 `0` 두 칸(평가할 트리가 없는 행) |
| 10.2 | `(1.0 / trees) * (1.0 + (trees - 1) * rho)`의 `- 1` / `>= 0.5`가 `.mean(axis=0)` 앞인가 뒤인가 | `T=1` 행이 세 열 모두 `1.0000`(`- 1`이 빠지면 `1.25`·`1.75`로 갈림). `r1`·`r2`가 같은 `4`표에 `0.65`/`0.75` |
| 10.3 | `tree_.feature[0]`의 `[0]` / `np.triu_indices_from(correlation, k=1)`의 `k=1` | `unique roots: [1, 2, 3, 4]`(6그루가 네 열로). `0.744→0.407`과 `0.892→0.871`이 **같은 방향**으로 움직임 |
| 10.4 | `oob_score=True, bootstrap=True` 짝 / `oob_decision_function_[:4, 1]`의 열 인덱스 | `0.925` 대 `0.790`(격차 `0.135`). node `×2`에 `+0.034` 대 node `×5`에 `+0.041` |
| 10.5 | `permutation_importance(forest, X_test, y_test, ...)`의 2·3번 인자 / `feature_importances_`에 인자가 없다는 사실 | `random_id: mdi 0.071 perm 0.006 +/- 0.007` — 감소가 자기 잡음 폭 안. `baseline 0.879` == 첫 셀 `heldout 0.879` |
| 10.6 | `accuracy = forest.score(...)`를 변수에 담아 두 곳에서 재사용(조회 1회) / `except ValueError` 하나로 좁힌 것 | `contract features: 6` + `schema gate: REJECT ValueError (sent 5 features)`. `max_depth` 칸의 `11`은 설정이 아니라 실측 |

`-reading`이 인용한 비율·확률은 코드가 계산하는 식과 방향을 대조했다. 10.1 여사건 $(1-1/n)^n$은 `rng.integers(0, 6)`의 한 번 미선택 확률 $5/6$의 6제곱이 맞고(`0.3349`), 10.5 permutation은 "섞으면 점수가 **떨어지는** 양"이라 음수 `-0.001`·`-0.003`이 잡음열의 정상적인 모습이라는 방향으로 썼다.

### 리드인

12개 코드 셀 전부 직전 markdown이 `**아래 셀** — …` 한 줄로 끝난다. 코드①의 리드인은 `-prompt` 말미, 코드②는 `-bridge` 말미다. 그러면서 `-intro`(상황) 끝에 있던 선행 리드인 6줄("아래 셀은 …")을 지웠다 — 코드 셀이 markdown 셋 뒤로 밀려 더 이상 "아래"가 아니고, 상황 셀은 `**요청**`으로 끝나는 것이 형태 정본이다.

`-pitfalls`가 코드 두 셀 **뒤**로 확정되면서 "아래 셀"로 가리키던 참조 4건을 "둘째 셀"로 정정했다(10.2 두 건 · 10.5 두 건 · 10.6 한 건).

### 보존한 것 (직전 6/6 PASS가 짚은 것)

- `-bridge` 6개는 앞 셀의 실제 출력 숫자를 인용하고 fixture 차이를 명시하는 형태 그대로다(`[5, 3, 4, 5, 3, 4]` · `0.7625` · `train accuracy: 0.706`을 다음 셀과 견주지 말 것 · `0.135` · `0.844`/`0.867`). 10.5 bridge의 "이 챕터에서 두 셀의 값을 나란히 비교해도 되는 유일한 자리"도 그대로이고, `-reading`이 `baseline 0.879 == heldout 0.879`로 그 주장을 화면에서 확인해 준다.
- `-structure` 6개의 서로 다른 중심 artifact(sampling_manifest / ensemble.yaml / tree_corr.csv / holdout_access.log / importance.json / serving_contract.json)는 10.2의 `checks/` 한 줄 삭제 외에 변경 없다.
- 하네스가 자기 오탐을 자백하는 대목(10.1 네 셀 · 10.3 세 셀 · 10.4 한 셀 · 10.5 순위 테스트 실패)은 전부 유지했다.
- 절 번호는 전부 `10.N`. 신설 markdown에 `8.N` 절 참조 0건이고 `8.8배`(node 비율)는 수치라 그대로다.

### 검증 (전부 실행)

- `binds_cells` 총집합 == 셀 id 집합(59) · 중복 0 · 각 셀 정확히 한 절 · `binds_cells` 순서 == 셀 배열 순서.
- 실습 있는 6절 전부에 `-intro`·`-approach`·`-structure`·`-prompt`·`-reading`·`-pitfalls` 존재.
- 코드 셀 12개 직전 markdown이 전부 `**아래 셀** —`로 끝남.
- 코드 셀 12개를 재구성 전 파일과 정렬 JSON으로 대조 → **완전 동일**. `static_output` 12개 비어 있지 않음.
- `8.[1-7]` 절 참조 잔존 0건.
- `validate_concept.py` 게이트 통과(6절 전부, `flow` 오류 0).
- `sync-viz-assets.py` 실행 — 이 라운드는 markdown만 바꿨으므로 자산 변화 없음.


---

## 채점 반려 수정 라운드 (2026-08-01) — markdown 전용

### FAIL 7 — 10.5 `-pitfalls` 5행이 모범 답안 자신을 규탄함

원고: "`permutation_importance(...)` 앞에 `forest.score(X_test, y_test)`가 없음 … 둘째 셀은
`baseline accuracy: 0.879`를 먼저 찍습니다." 실제 `ml-08-05-permutation`은
`permutation_importance`가 **L24**, `forest.score`가 **L33**이고, `baseline accuracy: 0.879`는
출력 **여섯째 줄**(다섯 중요도 뒤)이다. 모범 답안이 이 행이 규탄하는 형태 그 자체이고 마무리 절이
화면과 반대를 주장한다.

행이 잡으려던 실수를 참인 형태로 다시 썼다 — "baseline을 **아예 재지 않음**"(`forest.score`가
코드 어디에도 없음). 증상도 `test_baseline_is_usable`이 볼 값을 잃는다로 바꿨다. 그리고 실제 순서
사실은 `-reading`에 참으로 실었다: 이 줄은 화면에서 다섯 중요도 뒤 여섯째 줄이고 코드에서도
`permutation_importance` 아래에 있으므로 **읽는 순서는 실행 순서와 반대**다 — 이 줄을 먼저 보고
위로 올라가며, 하네스의 `MIN_BASELINE 0.70`에 못 미치면 위 순위는 폐기할 값이다.

### warning

- **10.3의 회수 선언이 실제보다 넓었다.** 10.2의 "baseline 없이 개선 주장" 빚을 관문 ②·④가 흡수한다고
  적었으나 ②는 비교 행의 **비교 가능성**만, ④는 채택 근거 점수의 **출처**만 본다. 둘 다 비교할 줄이
  이미 표에 있을 때 성립하므로 **표에 줄이 하나뿐인 경우는 넷 중 무엇에도 걸리지 않는다.** 회수되는
  것은 "비교가 공정한가"까지이고 "비교 대상이 실려는 있는가"는 사람이 본다고 명시했다.
- **10.2 `-prompt` 과적재 해소.** 프롬프트 + 판정 + 함수 + 측정표 + 사유 셋 + 리드인이 한 셀이었고
  중간 30여 줄이 10.3 fixture 이야기라 코드①로 가는 이음매가 늘어졌다. 측정 블록(fixture 설명 ·
  세 줄 표 · $0.228/\sqrt{12}\approx0.066$ 대조)을 `-pitfalls` 말미의 새 소절
  "그 실측을 여기 남겨 둡니다"로 옮겼다 — 그 문단이 이미 "절충에 쓸 숫자가 실측이라는 사실"로
  끝나 착지점이 맞는다. `-prompt`에는 판단 셋과 `reports/variance_evidence.json` 한 줄만 남는다.
  **사실은 하나도 사라지지 않았다.**
- 잔가지: 10.6 `-prompt`의 "규칙 ①"은 번호가 부여된 적 없어 `value`/`source` 짝 규칙으로 고쳤다.

### 검증

- 코드 셀 12개 무변경 · `binds_cells` == 셀 id 59 · 리드인 12/12 · `validate_concept.py` 통과.
- 10.5 하네스가 주장하는 세 테스트를 답안 값으로 재확인: `0.879 >= 0.70` 통과,
  `random_id` perm `0.006` <= std `0.007` 통과, `ranked` 적용 시 남는 두 열의 두 자 순위가 1·2로 일치.

---

## 손잡이 돌리기(`-tuning`) 파트 신설 라운드 (2026-08-01) — markdown 전용

### 넣은 절 2 / 넣지 않은 절 4

여섯 절 중 **둘만 자격을 통과했다.** 후보를 코드에서 고른 뒤 그 절 fixture로 직접 돌려 판정했고,
탈락 사유는 전부 실측이다. 재현 스크립트는 `outputs/tuning/<section-id>.py`.

**10.3 `nb-feature-subsampling-rf-tuning`** — 손잡이는 `max_features`. 둘째 셀이 이미 재 놓은 것은
축의 **양 끝**(`1`, `None`)뿐이라 sklearn 기본값 `'sqrt'`(=2, 열 8개) 한 점을 가운데에 끼웠다.
같은 fixture·같은 seed·같은 `n_estimators=12`·`max_depth=3`에서:

| 후보 | 평균 트리 상관 | 개별 트리 정확도 평균 | 포레스트 학습 정확도 | 서로 다른 루트 열 |
|---|---|---|---|---|
| `1` | 0.407 | 0.741 | 0.871 | 7 |
| `'sqrt'` | 0.613 | 0.800 | 0.896 | 6 |
| `None` | 0.744 | 0.841 | 0.892 | 2 |

셀이 찍지 않는 축(**개별 트리 하나하나의 정확도 평균**)을 스크립트에서 같이 열었다 — 이 절 `-approach`가
"상관과 개별 성능 두 곡선이 만나는 자리"라고 적어 두고 화면에는 점이 둘뿐이던 빚을 여기서 갚는다.
포레스트 정확도가 단조가 아니라는 것(가운데 0.896이 양 끝보다 높음)이 가운데 점을 재야 했던 이유다.
고른 값은 `'sqrt'`, 치르는 것은 벌어 둔 상관 폭의 60% 남짓. **채택 근거는 아니라고 명시**했다 —
세 줄 전부 train 정확도라 `-pitfalls` 4행·관문 ④에 그대로 걸리고, `tree_corr.csv`의 `holdout_acc`
`<필수>` 칸이 비어 있는 이유가 그것이다.

**10.5 `nb-error-correlation-importance-tuning`** — 손잡이는 `max_depth`. `-bridge`가 카나리아의
MDI를 "깊이 제한이 없어서"로 설명하므로 처방이 곧바로 따라 나오는데, **실제로 걸어 보면 듣지 않는다.**

| `max_depth`(실제 도달) | held-out | `random_id` MDI | `noise_1`/`noise_0` MDI | 카나리아 MDI 순위 | permutation |
|---|---|---|---|---|---|
| `None`(15) | 0.879 | 0.071 | 0.073 / 0.072 | 5위 | 0.006 ± 0.007 |
| `6`(6) | 0.864 | 0.060 | 0.064 / 0.059 | **4위** | 0.006 ± 0.007 |
| `3`(3) | 0.829 | 0.043 | 0.059 / 0.047 | 5위 | 0.000 ± 0.000 |

held-out은 0.050 떨어지는데 카나리아 MDI는 0.028 내려갈 뿐 표에서 사라지지 않고, `6`에서는 진짜
잡음열 `noise_0`(0.059)을 넘어 **순위가 오히려 오른다**. `3`에서 MDI 0.043인데 permutation 반복
10회가 전부 정확히 0인 것(그 깊이에서도 `random_id`를 분기에 쓴 트리는 있다)이 "두 자가 서로 다른
것을 잰다"를 가장 선명하게 만든다. 고른 값은 `None` — **손잡이를 돌리지 않는 것**이고, 치르는 것은
MDI 표 한 장으로는 심의에 못 간다는 사실이다. permutation이 세 설정 전부에서 같은 판정을 낸다는
점이 `test_canary_is_not_influential`이 MDI가 아니라 permutation을 보는 근거로 이어진다.

### 넣지 않은 절과 실측 근거 (각각 `-reading` 말미 한 문단)

| 절 | 사유 |
|---|---|
| 10.1 bootstrap-samples | `size=6`·트리 3그루는 손으로 셀 수 있는 크기를 만드는 값. 키워도 `sample size`≠`unique rows`라는 정의는 그대로 |
| 10.2 bagging-variance-reduction | 화면을 움직이는 값 rho가 인자가 아니라 첫 셀의 **가정 열**이고 둘째 셀에서는 트리 4그루의 성질. rho를 실제로 손대는 장치는 10.3의 후보 열 제한 — 유예·회수 사슬을 `-tuning`으로 잇는다 |
| 10.4 oob-evaluation-tuning | **둘째 셀 자체가 3설정 비교표**(`(40,3)`·`(80,3)`·`(80,None)`, `oob`+`nodes` 동일 줄). 같은 표를 한 번 더 만들 자리가 없다 |
| 10.6 forest-model-review | `large`에 깊이 6을 걸어 재측정 — held-out `0.867` 그대로이고 node 총합만 내려간다. **잃는 칸이 없어 읽을 절충이 없다.** 이 절이 만드는 것은 고르는 근거가 아니라 심의가 고르도록 내놓는 증거 |

### 검증

- `check_tuning_tables.py bagging-random-forest` → **0 실패**(2셀 / 표 수치 14 · 28개 전량 실측 대조).
- 인용 대조: 손잡이 줄 4건이 해당 `full_solution`에 실재, 인용한 첫 결과 값 8건이 `static_output`에 실재.
- 코드 셀 12개 **무변경**(직렬화 동일성 확인) · 셀 61 == `binds_cells` 61(중복 0, 순서 일치) ·
  리드인 12/12 · `validate_concept.py` 게이트 통과 · `check_prose_citations.py` 미해결 11건은
  변경 전과 **동일**(신규 인용 0건 추가) · `check_risk_lines.py`·`check_deferral_ledger.py` 일관.
- `sync-viz-assets.py` 실행(자산 변화 없음, markdown 전용) · `frontend/src/content/ml/bagging-random-forest/`
  미러에 `notebook.json`·`concept.json` 동기화.


## 손잡이 라운드 후속 정정 (2026-08-01) — 신설 0건, 탈락 사유 2건 교체

브리프: `scratchpad/TUNING-BRIEF.md` (채점 지적 반영). 셀 수 61 그대로.

- **10.1 정정.** 초판 사유의 "트리 세 그루도 키워 보면 명부만 길어진다"가 틀렸다. 열 그루로 늘리면
  `oob tree count per row`가 `[5, 5, 5, 4, 2, 2]`가 되어 **0인 칸이 2개에서 0개**가 되고, 둘째 셀의
  표제(`[0, 1, 1, 2, 0, 1]`)가 사라진다. 첫 셀의 `size=6`은 반대로 키워도 안전하다(20 → unique 14,
  100 → unique 65). 두 숫자의 성격이 다르다는 것으로 문면을 나눴다. **탈락은 유지** — 키우면
  보여 주려던 것이 지워지므로 조정할 값이 아니라 셀 수 있게 고정한 값이다.
- **10.6 사유 교체.** 초판은 깊이 6에서 멈춰 "잃는 칸이 없다"고 적었는데 한 칸 더 가면 교환이 보인다
  (깊이 5 → 0.856 / 3682, 3 → 0.844 / 1626). 실측과 부딪치지 않는 더 나은 사유로 바꿨다 —
  **이 절은 held-out을 후보당 한 번만 여는 규율이라 깊이 sweep을 held-out으로 읽는 것 자체가 위반**이다.
  다섯 줄을 채우려면 held-out을 다섯 번 열어야 하고, 10.4의 `holdout_touches`가 세는 것이 그 호출이다.
  후보 안쪽을 훑는 일은 OOB·검증 fold가 있는 10.4의 자리다.
- 두 사유의 실측 재현을 `outputs/tuning/_excluded-sections.py`로 신설했다.
- **형식 (D4).** 10.3·10.5 `-tuning`의 파트 4 첫 문장과 마무리 출처 줄을 서로 다른 문형으로 바꿨다.
- `outputs/tuning/*.py` 세 파일 머리에 검증 환경 한 줄을 넣었다.

**검증** — `check_tuning_tables.py bagging-random-forest` 2셀 · 실패 0(표 수치 무변경) ·
`check_prose_citations.py` 0 · `check_risk_lines.py`·`check_deferral_ledger.py` 일관 ·
`validate_concept.py` 통과 · `binds_cells` == 셀 id 61 · 중복 0 · 리드인 12/12 ·
코드 셀 무변경 · 프론트 미러 동기화.


## 작업 기록 `.md` 재정의 + `-tuning` 개명 라운드 (2026-08-01) — markdown 전용

브리프: `scratchpad/RECORD-TUNING-BRIEF.md`. 형태 정본은 8장(`decision-trees`).
**셀 61 → 56**(`-harness` 5개 폐기). 코드 셀 12개 무변경.

### 변경 1 — `-tuning` 개명·재작성 (2셀, 표·수치·재현 스크립트 전량 유지)

"손잡이 돌리기"를 문면에서 전량 제거했다(`grep -c "손잡이"` → 0). 제목·여는 문장·비유·마무리만
고쳤고 표 14 + 28개 수치와 `outputs/tuning/*.py`는 손대지 않았다.

- **10.3** `### 하이퍼파라미터 조정 — sklearn 기본값이 앉는 가운데 자리를 비워 두었습니다`.
  여는 시각을 "잘 안 나와서 돌려 본다"에서 **"축을 몇 점 재 보는 일"**로 바꿨다. 마무리는
  최댓값이 아니라 결정으로 닫는다 — `configs/forest.yaml`의 `max_features: 1`을 `'sqrt'`로
  바꾸는 것이 이 표의 제안이고, **오늘 적용하지 않는다**(세 줄 전부 train 값). 이유는
  `0.896`이 최고여서가 아니라 요청이 물은 두 축을 함께 만족하는 유일한 줄이어서다.
- **10.5** `### 하이퍼파라미터 조정 — 깊이를 걸어 보고 이 인자로는 안 잡힌다는 것을 확인합니다`.
  여는 시각을 10.3·8장과 겹치지 않게 **"처방이 듣는지 확인하려고 재는 경우"**로 잡았다.
  결론은 `max_depth=None` 유지 — 조정 대상 목록에서 빼는 것이 결정이다.
- 폐기한 참조 정정: 10.3은 "아래 관문 ④" → 아래 실수 표 4행 + 위 작업 기록,
  10.5는 "아래 하네스의 `test_canary_is_not_influential`" → 위 작업 기록.
- `-reading` 2건의 잔여 비유도 정리(10.1 "돌릴 손잡이가 없는데" → "조정할 하이퍼파라미터가 없는데").

### 변경 2 — 하네스 → 작업 기록 `.md` (전면 재정의)

`-prompt` 안 "이 단계는 하네스로 굳힐까요" 판단 문단과 마지막 `-harness` 셀을 **둘 다 폐기**했다
(`grep -c "하네스로 굳"` → 0, 문서 전체에서 "하네스"·"관문"·"CI"·"Makefile" 0). 자리는 그대로
코드 앞(`-prompt` 셀 안)이고, 들어간 것은 코딩 에이전트가 읽는 의사결정 `.md` 다섯 항목이다.

**갈림은 하나 — 이 결정이 이미 계약 파일에 실려 있는가.** 이전 라운드의 "반복되는가 / 사람이 볼
것이 남는가" 축은 폐기했고, 그 결과 10.2의 판정은 **결론만 같고 근거가 다르다**(반복성이 아니라
`ensemble.yaml`·`tree_curve.csv`가 이미 그 답을 들고 있다는 것).

| 절 | 기록 | 파일 | 무게가 실린 항목 |
|---|---|---|---|
| 10.1 | O | `docs/decisions/bootstrap-sampling.md` | **상황** — 위험이 알고리즘이 아니라 표의 생김새(로트 형제 행) |
| 10.2 | **X** | — | 결정 둘이 `ensemble.yaml` 한 줄과 `tree_curve.csv`에 이미 실려 있음 |
| 10.3 | O | `docs/decisions/max-features-selection.md` | **고른 것과 그 이유** — "아직 고르지 않았다 + 고르게 되는 조건" |
| 10.4 | O | `docs/decisions/oob-and-holdout.md` | **하지 말아야 할 것** — 다섯 줄 전부 오류를 내지 않는 사고 |
| 10.5 | O | `docs/decisions/importance-two-rulers.md` | **후보에 있던 것** — 네 자를 견준 목록 자체가 산출물 |
| 10.6 | O | `docs/review_decisions.md` | **실험 과정** — 돌려 보고 그 통과를 근거로 안 쓰기로 한 판단 |

- **10.2는 `-structure`에 `docs/` 경로가 원래 없다** — 기록을 안 만든다는 문면과 폴더 트리가 일치.
  나머지 다섯 절의 `-structure` 트리에는 위 경로를 등록했다.
- **10.6이 핵심 재료였다.** manifest 규칙 ①이 "이 절이 지연을 재지 않았기 때문에 통과했다"고
  자백하던 문면을 CI 서술이 아니라 **기록의 경고**로 옮겼다 — 실험 과정 3·4번이
  "통과 → 그 통과를 근거로 쓰지 않기로 함"이고, 하지 말 것에 "통과 기록을 안전의 증거로
  인용하지 않는다"가 선다.

### 폐기한 `-harness` 5개에서 살린 사실의 행선지

| 출처 | 살린 사실 | 간 곳 |
|---|---|---|
| 10.1 | 그룹 정의는 코드가 못 정한다(로트·설비·작업조) | 10.1 기록 **상황** 마지막 줄 + 닫는 문단 |
| 10.1 | 36.8%는 기록할 값이지 통과 조건 아님 | 10.1 기록 **하지 말 것** |
| 10.3 | `adopt_basis`로 근거 칸을 따로 만든다 | 10.3 `-structure` 신설 문단 + `tree_corr.csv` 열 이름 |
| 10.3 | 대체 가능한 열 묶음은 설비 담당자 지식 | 10.3 닫는 문단 |
| 10.4 | held-out은 후보당 한 번 / 같은 점수 두 번 재지 않기 | 10.4 기록 **하지 말 것** (10.6 `-reading`이 이 줄을 인용) |
| 10.4 | 누수 열 목록은 업무 지식(`repair_log`) | 10.4 닫는 문단 |
| 10.5 | `MIN_BASELINE 0.70` | 10.5 기록 **하지 말 것** + 10.5 `-reading` 인용 정정 |
| 10.5 | 0과 구분되지 않는 값에 순위를 매기지 않는다 | 10.5 기록 **하지 말 것** |
| 10.5 | permutation 예외 조건 `selects_model=false` | 10.5 기록 마지막 줄 + `-structure` 주석 |
| 10.6 | `value`/`source` 짝, signoff가 발행을 연다 | 10.6 기록 **하지 말 것** 마지막 두 줄 |

### 보존 확인

- **10.5 `-bridge`의 "이 챕터에서 두 셀의 값을 나란히 비교해도 되는 유일한 자리" 선언** 무변경.
- **유예-회수 10.2 → 10.3** 유지, 축만 갱신: 10.2가 "후보표에 견줄 대상이 실려 있는가"를 미루고
  (두 셀에 학습하는 추정기가 없어 후보표 자체가 없음), 10.3 기록의 하지 말 것이
  "후보표에서 baseline 줄을 빼지 않습니다 — 10.2가 미룬 항목"으로 받는다.
- **10.4 → 10.5 예외 등록 사슬**도 기록 대 기록으로 옮겨 유지(10.4가 규율과 예외 조건을 선언,
  10.5가 그 예외를 자기 파일에 한 곳만 적음).
- 절 번호 `10.N` 유지 — `8.[1-7]` 형태 절 참조 0건(`8.8배`는 node 비율 수치라 정상).
- permutation은 "섞으면 **떨어지는** 양"이라는 방향 서술 유지, 잡음열 음수가 정상이라는 문면 보존.

### 검증 (전부 실행)

- `grep -c "손잡이"` **0** · `grep -c "하네스로 굳"` **0** · "하네스"·"관문"·"CI"·"Makefile" 각 0.
- `8.[1-7]` 절 참조 **0건**.
- `check_tuning_tables.py bagging-random-forest` → 2셀 · 실패 0 · 누락 0(표 수치 14·28 전량 실측 대조).
- `check_prose_citations.py` → 미해결 **11 → 7**(신규 0건; 줄어든 4건은 삭제된 하네스 인용
  `nodes * 0.002`·`holdout_touches`와, 기록 안에 실측이 들어와 해소된 `0.135` 2건).
  남은 7건은 변경 전부터 있던 파생·축약 인용.
- `check_deferral_ledger.py` consistent · `check_risk_lines.py` all consistent ·
  `validate_concept.py` 게이트 통과.
- `binds_cells` 총집합 == 셀 id **56**, 중복 0, 순서 일치 · 코드 셀 직전 markdown 12/12가
  `**아래 셀** —`로 끝남 · **코드 셀 12개 직렬화 동일**(무변경).
- `frontend/src/content/ml/bagging-random-forest/`에 `notebook.json`·`concept.json` 미러 동기화.

## 개념부 용어 정리 라운드 — "하네스"·"손잡이" 폐기 (2026-08-01, `concept.json` 전용)

사용자 지시로 **"하네스"는 `.md` 작업·의사결정 기록**이라는 새 뜻만 갖는다. 옛 뜻(배포를 막는
자동 검사)으로 쓰인 개념부 문면에서 낱말을 걷어 냈다. 검사가 하는 일 자체는 참이므로 내용은
그대로 두고 호칭만 바꿨다. **"손잡이 돌리기" 비유도 폐기** — 학습자가 실제로 타이핑하는 이름
(`하이퍼파라미터`/`파라미터`)으로 바꿨다. sklearn 생성자 인자면 하이퍼파라미터, 직접 쓴 상수나
표시 인자면 파라미터라는 노트북 쪽 구분을 따랐다. 이번 라운드는 **`notebook.json`을 열지 않았다**
(동시 작업 중). 개념부에 실습부의 새 뜻(`.md` 기록)을 새로 설명하지도 않았다.

**교체 2건** — 전부 하네스. 손잡이·노브 0.

- 10.1 접기 「하네스는 train row ID 집합과 각 partition의 교집합이 0인지…」 → 「**자동 검사는** …」.
- 10.6 접기 「하네스는 artifact hash, dependency lock, …을 검증합니다」 → 「**발행 게이트는** …」.
  같은 접기의 마지막 블록이 이미 「영향받은 gate만 재실행」으로 게이트 어휘를 쓰고 있어 맞췄다.
- 검증 항목 목록(row ID 교집합·2회 실행 비교·warning/version drift·artifact hash·dependency lock·
  seed·thread·exact stdout·schema fixture·benchmark trace)은 그대로 참이라 유지했다.

### 검증

- `concept.json` `grep -o "손잡이|노브|하네스"` → **0**(ML 2~10장 9챕터 전부, 원본·프론트 미러 양쪽).
- `curriculum.json` ML 2~10장 항목 잔존 **0** · 각 챕터 viz `index.json` 잔존 **0**.
- `validate_concept.py` 9챕터 전부 **PASS**.
- `binds_cells`·절 `id` 백업 대비 **완전 동일**(9챕터 전수 비교) — `notebook.json` 미열람.
- `concept.json` 직렬화 왕복 바이트 동일 확인 후 저장(indent 2, 파일별 끝 개행 유지).
- 패치 스크립트를 재실행하면 첫 앵커에서 `AssertionError`로 멈춘다(교체 대상이 실제로 사라졌다는
  역방향 확인).
- `sync-viz-assets.py` 실행 · 미러 `frontend/src/content/ml/<slug>/concept.json` 동기화.


## 2026-08-01 작업 기록(`-prompt`)의 지어낸 사실 정정

기록 `.md`는 코딩 에이전트가 읽고 행동의 근거로 삼는 문서다. 없는 키·없는 경로·재현 안 되는
수치가 들어가면 에이전트는 그것을 사실로 믿는다. 아래는 **그 절의 코드·`static_output`·
`-structure` 트리를 실제로 열어 대조한 뒤** 고친 것이다. 처리 원칙은 셋 —
①실측으로 고친다 ②근거를 못 만들면 지운다 ③아직 없는 산출물은 "아직 없음 / 만들 것"으로
표시하고 `## 실험 과정`에는 넣지 않는다.

**markdown 전용 수정이다. code 셀은 한 개도 바꾸지 않았다**(백업 대비 전수 비교로 확인).

| 절 | 지어낸 것 | 대조한 근거 | 처리 |
|---|---|---|---|
| 10.1 | "불량은 전체의 6%" | 이 절 데이터 표가 **"열 — 이 절에서는 보지 않습니다"**라고 못 박고 code 셀 둘 다 라벨이 없음. `6%`는 **10.4**의 값(그 절 `-intro`·기록에 실재) | 해당 줄을 **삭제** |
| 10.4 | "held-out 은 **후보당** 한 번만 엽니다" | 계약은 **총 1회** — `configs/tuning.yaml`의 `confirm_on: holdout  # 확정은 holdout 에서 1회`, 프롬프트 "holdout 은 확정 1회만 엽니다" | "**전 과정에서 한 번, 확정할 때만**"으로 정정. 기록이 계약과 반대를 적어 이 절이 막으려는 행동을 허용된 것으로 읽히던 자리 |
| 10.5 | "반려된 초안"(세 곳) | `-intro`는 "심의에 낼 자료로 뽑았습니다 … 그대로 내도 되는지 **확인해 주세요**" — **심의가 아직 열리지 않았다**. 반려는 없던 사건 | 세 곳 모두 "지금 손에 있는 초안"으로 바꾸고, 심의 미개최를 명시 |

`check_record_facts.py bagging-random-forest` 잔여 항목은 전부 **참**이다 — `repair_log`는
프롬프트 예시가 기술하는 **실제 표의 누수 금지 열**이고(두 절 모두 "fixture는 축소본, 실제 표는
더 크다"를 명시), `10.5`는 permutation importance 절 상호참조다.

### 검증

- `check_record_facts.py` 5챕터 재실행 — 남은 항목은 위 표 아래에 **왜 참인지** 한 줄씩 적었다.
  0으로 만들려고 참인 문장을 지우지 않았다.
- `check_tuning_tables.py`·`check_deferral_ledger.py`·`check_risk_lines.py` 5챕터 전부 exit 0.
- `check_prose_citations.py`는 이번 작업 **전후 미해결 건수가 동일**하다
  (linear-regression 2 · model-studio 3 · bagging-random-forest 7 · 나머지 0).
  전부 내가 건드리지 않은 `-reading`/`-bridge` 셀의 기존 항목이다.
- `validate_concept.py` 5챕터 게이트 통과 · `binds_cells` 총집합 == 셀 id 집합 · 중복 0 ·
  code 셀 변경 0 · JSON 왕복 바이트 동일(indent 2, 파일별 끝 개행 유지) ·
  `frontend/src/content/ml/<slug>/notebook.json` 미러 동기화.

## 2026-08-01 프롬프트·하네스·읽는 법·하이퍼파라미터 재구성

사용자 지시에 따라 10장의 `-prompt` 6개를 실제 사용자가 AI에 입력하는 짧은 요청으로 바꾸고,
각 요청 아래에 코딩 에이전트가 읽는 `.md`형 하네스를 분리했다. 프롬프트는 인용문이 아닌 일반
문단이며 `<span data-color="primary">**prompt &gt;**</span>` 표지만 색을 적용했다. 하네스는
절마다 `## 상황`·`## 계약`·`## 요구`·`## 금지` 네 섹션으로 통일했고, 기존의 회고성
`작업 기록`·`실험 과정`·후보 선택 서술은 삭제했다.

- `-reading` 6개는 서술형 개조식으로 압축하고, 실제 코드 한 줄은 `python`, 실제 출력은 `text`
  코드 영역으로 분리했다. bootstrap/OOB·오차 상관·특성 부분추출·OOB 규율·MDI 대 permutation·
  검토 계약의 위험과 한계는 유지했다.
- `-tuning` 2개는 첫 실행을 출발점으로 두고 `**조정할 코드**` → 실측 3설정 표 →
  `**변화**`·`**대가**`·`**결정**` 순서로 재구성했다. 기존 수치와 채택 판단은 바꾸지 않았다.
- 코드 셀 12개 전체 JSON, 셀 id와 순서, `static_output`은 백업 대비 동일하다.

검증 결과 JSON 파싱, 셀 id·순서/코드 셀 직렬화 대조, 프롬프트 표지·하네스 4섹션,
읽는 법의 코드·출력 원문 대조를 통과했다. `check_prose_citations.py`의 현재 미해결 6건은 모두
이번에 수정하지 않은 기존 `-bridge` 셀이다. `check_tuning_tables.py`는 저장소가 지정한
`tools/viz/.venv/bin/python`이 없어 재실행하지 못했지만, 표 숫자와 재현 스크립트의 대응은 유지했다.
이번 작업 범위가 원본 6파일로 제한되어 프런트 미러 동기화와 브라우저 렌더 확인은 통합 단계에
남겼다. 하네스 파일명은 실제 경로라고 주장하지 않는 복사 가능한 예시 이름으로 두었다.

### 후속 범위 보정 — 삭제된 작업 기록 참조 정리

프롬프트 속 `.md`는 복사용 task spec이며 저장 위치가 정해진 실제 파일이 아니다. 따라서
`-structure`에 남아 있던 옛 decision-record 경로 5곳(`docs/decisions/` 4곳과
`review_decisions.md` 1곳)을 삭제하고 폴더 트리 연결선만 바로잡았다. `-pitfalls`의 끊어진
`위 작업 기록`은 **위 하네스**로 정정했다. 결과적으로 10장 `notebook.json`의
`작업 기록`·`docs/decisions/`·`tasks/`는 모두 0건이다.

## 2026-08-01 critic 1차 FAIL 보정 — 재현·거버넌스·서명 계약 복원

앞 라운드에서 “위험과 한계를 유지했다”고 적은 범위를 하네스의 **재현·거버넌스 계약까지
보존했다는 뜻으로 넓힌 것은 과도했다.** 프롬프트를 짧게 만드는 과정에서 코드 생성과 심의의
경계를 실제로 지탱하던 필드가 여러 절에서 빠졌다.

- 10.2: 트리 수 후보 `[40, 80, 120, 200, 300]`, `random_state=20260731`·`n_jobs=1`,
  후보별 CSV와 단일 트리 baseline 계약을 복원했다.
- 10.4: 모델 파일 200MB·요청당 50ms 예산과 **실측값으로만 판정**한다는 조건을 복원했다.
- 10.5: model artifact·eval split hash, 금지 열, 상관 묶음, slice 최소 support 30,
  해석 하한 0.70, `purpose=interpretation`·`selects_model=false` held-out 예외를 복원했다.
  구조 yaml과 실수 표에도 같은 모델·분할 증명, 작은 slice, 해석→선택 경계를 다시 표시했다.
- 10.6: data card, group/time split manifest+hash, 비용표·slice, `checklist[]{item,owner,evidence_path}`,
  `measurements[]{name,value,source}`, 공정성·안전 사람 서명 경계를 복원했다.

자연어 프롬프트·읽는 법·튜닝·코드·출력은 바꾸지 않았다.

## 2026-08-02 선재 정합성 부채 재검증

이전 기록의 `check_prose_citations.py` 미해결 인용을 현재 검사기로 다시 대조했습니다. 10장의
파생 수치와 API 축약 인용을 산문 표기로 정리해 미해결 0건이 되었고, 튜닝 재현 스크립트
docstring의 폐기 용어 `손잡이`도 현재 명칭으로 통일했습니다. 계산 코드와 실측 출력은 바꾸지 않았습니다.


## 2026-08-03 개선 라운드 — 활용 절 재작성 (`ssenbai-refine`)

- 마지막 활용 절 제목의 "심의"(review 기계번역)를 걷어내고 `실전 사례 — ` 접두로 통일했습니다. `curriculum.json` sub_topic·요약, 시각자료 `index.json` title/label, 실습 셀 문면까지 함께 맞췄습니다.
- 본문을 "영어 용어 나열식 체크리스트"에서 **사례 장면 + 인과 서술**로 다시 썼습니다. `어디에 쓰이나요?/TL;DR` 훅 틀은 이 절에 한해 해제하고 상황 서술로 교체했습니다.
- 영어 용어는 처음 나올 때 한국어로 밝히는 규칙을 적용했습니다.
- **개선↔검증 루프에서 baseline 자체의 결함이 다수 드러났습니다** — 자세한 내역은 각 절 항목 참조.
- 회귀 게이트를 `_workspace/refine/ml-review-sections/checks/`에 두었습니다. 다음 저작자는 편집 전후로 실행하세요.

### 이 절에서 확인된 것
- **"산림"은 Random Forest의 오번역**이었습니다. 이 레슨 전체 69곳을 `포레스트`로 교정했고, `산림`은 받침이 있고 `포레스트`는 없어 **조사가 깨진 23곳**(`포레스트을`→`포레스트를` 등)도 함께 고쳤습니다. 시각자료 라벨 포함, `ml-08-04-depth-leaf-nodes` 재렌더 완료.
- `rollback`을 `shadow → canary`와 한 줄에 묶으면 "canary 다음 마지막 배포 단계"로 읽힙니다. **되돌림은 배포 전에 갖춰 두는 장치**라는 것을 별도 문단으로 분리했습니다.
- pareto 자산은 축 눈금도 좌표값도 렌더하지 않는데 자산 설명이 `12ms에 0.844`를 인용해 "구조 수치 → 밀리초" 환산표를 만들고 있었습니다. 화면 인용을 걷어냈습니다.
