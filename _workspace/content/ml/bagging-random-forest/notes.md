# 8장 배깅과 랜덤포레스트 — 저작 notes (검수자용)

- slug: `bagging-random-forest` / lesson_id `ml.bagging-random-forest` / level L3 / is_model_lesson true
- section_ids(순서 고정): bootstrap-samples · bagging-variance-reduction · feature-subsampling-rf · oob-evaluation-tuning · error-correlation-importance · forest-model-review
- 정본 자료: `ssenbai_학습자료/기계학습/chapters/08_배깅과_랜덤포레스트/`(읽기 전용)
- status: `in_review` (사람 검수 대기). manifest = concept/notebook/visualizations/notes (assessment·applied 미저작 — v2 정책).

## 데이터 카드 (자료 라이선스 결정 인용)

- **UCI WDBC** (Breast Cancer Wisconsin Diagnostic), DOI 10.24432/C5DW2B, UCI 페이지상 **CC BY 4.0**. 1993년 공개 교육용 분류 맥락이며 **의료 진단 도구가 아님**. 본문(8.1·8.2·8.3·8.4·8.6)에서 "의료 진단에 사용 불가"를 반복 명시.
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

- 8.1: 개념·AI연결·bootstrap 실패(누수/편향)·실무 provenance 전개. 수식=OOB 포함확률 공식 formula 1개. 코드축=실습 2(numpy). 시각 5.
- 8.2: 개념·분산 공식(formula, σ²[1+(T-1)ρ]/T)·투표vs확률·자원 절충. 코드=variance 공식·soft average 2. 시각 5.
- 8.3: RF 이중 무작위성·max_features 절충·상관 특징. 코드=sklearn 루트/상관 2. 서사 절(Flow 07·08·09)은 코드 0 허용. 시각 5.
- 8.4: OOB 조건·group/time·plateau·깊이. 코드=OOB 점수·용량표 2(sklearn). 시각 5.
- 8.5: 오류 상관·MDI vs permutation·해석 한계. 코드=MDI·permutation 2(sklearn). 시각 5.
- 8.6: 심의 전 계약(데이터카드·평가·지연·메모리·serving·배포·모니터링). 코드=용량 비교·serving fixture 2. 시각 6.

## 판단 지점 (사람 검수 인계)

1. **prerequisites=`ml.decision-trees`**(커리큘럼·task 지정) 사용. 현재 `_workspace/content/ml/`에 `decision-trees` 콘텐츠 dir 미존재(v2 배치 병행 저작 대상). related_lessons는 실재 확인 레슨이 없어 **키 생략**(스텁 금지 원칙).
2. **`실제 사용 흐름` 4단계 블록이 6개 절에 동일 반복** — 자료가 각 절에 동일 수록(빌드 가이드 §2.1 이관 지시 준수). 자료의 "첨부 이미지 4단계 카드" 메타 문구는 플랫폼 맥락에 맞게 축약(이미지 참조 문장 제거, 4단계·연결 안내는 유지).
3. **전 시각자료 frames 채택**(SVG 0). 자료 설계 중 대시보드형(V8-28)·실험실형(V8-24)·게이트형(V8-31)은 조작-반응 성격이 있으나 결정론·품질 위해 상태 프레임으로 표현. 인터랙티브 SVG 승격이 필요하면 검수 후 재작업 가능.
4. **블록 statement-line 정규화**(위 §블록 계약) — 자료의 서브식 slots를 라인 단위로 통일. 학습 경험상 라인 배치가 적절한지 검수 확인 요망(레퍼런스 numpy-tensor-sense와 동일 방식).
5. 시각자료 프레임은 교육 schematic(합성 예시 값·seed 고정)이며 실제 WDBC/Adult 행이 아님 — dataset-cards만 공개 metadata(연도·라이선스·행수) 표기.

## v2 표준 개선 (2026-07-24)

tools/viz DESIGN.md v2 기준으로 레슨을 재정비했다. _bagviz.py의 구팔레트 상수(#1a1a1a·#0066cc·#e8730c 계열)를 v2 Paper & Ink 팔레트(#37352f·#2a6fdb·#e07b16 계열)로 치환하고 frames 31종 75장을 클라우드에서 전량 재렌더해 교체했다. 이 레슨에는 인터랙티브 HTML 항목이 없어 sandbox 보강 대상은 없었고, index.json frames 참조와 재렌더 산출물 75장이 1:1로 일치함을 검증했다. 본문 차분 결과 10장 md에는 '주경로와 심화' 콜아웃·(심화) 소제목이 없어 concept.json 이식 대상이 0절이었다. 프론트(src/content·public frames) 동기화 및 content_version 2 반영.
