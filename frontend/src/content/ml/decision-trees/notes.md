# decision-trees — notes (검수자용)

6장 결정트리 (자료: `ssenbai_학습자료/기계학습/chapters/06_결정트리/`, 읽기 전용). L3 · slug `decision-trees` · prerequisites `ml.logistic-regression`.

## 데이터 카드 (자료 라이선스 결정 인용)
- 맥락: **UCI Bank Marketing** 사전 접촉 성공 예측. 코드 행은 모두 **출처를 분리한 고정 교육용 fixture**(자료 README 계약) — 실제 UCI 행을 재배포하지 않는다.
- 계약: 통화 지속 시간 `duration`은 통화 후에만 확정되므로 **사전 예측 feature에서 명시적으로 제외**(자료 데이터·배포 계약). 개념 본문(6.1·6.2·6.5·6.6)과 gate 시각자료에서 이 규칙을 반복 강조.
- 합성 데이터: 6.3(`make_classification` seed 42, n=240)·6.5(`np.random.default_rng(42)`, n=500)는 자료 그대로의 결정론 시드. 6.3 mosaic 시각자료는 개념 예시용 2D `make_classification(seed=7)` — 코드 셀과 별개의 시각 전용 fixture임을 프레임 캡션·본문에 한정.
- 스택: scikit-learn 1.6.1·NumPy·pandas만 사용(자료). 실측은 아래 환경(sklearn 1.9.0)에서 재현.

## 실측 재현 커맨드
- 환경: `tools/viz/.venv` (py3.13.3 / numpy2.5.1 / pandas3.0.3 / **sklearn1.9.0** / xgboost3.3.0).
- 각 셀 `full_solution`을 독립 파일로 저장 후 `tools/viz/.venv/bin/python <cell>.py` 실행, stdout을 `static_output`과 문자 단위 비교.
- 전 12셀 셀별 **독립 실행**(자료가 각 실습 자기완결로 설계 — 연속 실행 아님). 12/12 PASS.

## 자료 대비 보정 사항
- **static_output 실측 = 자료값 (초판 전 12셀 일치)**. 자료는 sklearn 1.6.1로 검증했으나 sklearn 1.9.0에서도 12셀 모두 stdout이 자료와 문자 단위 동일했다. **2026-07-31 「코드로 이해하기」 고도화에서 12셀을 전부 재저작**했으므로 현재 `static_output`은 자료값이 아니라 재저작본의 실측이다 — 아래 v3 절 참조. 개념 본문·시각자료가 인용하는 수치는 전부 보존했다.
- **stack enum 매핑(하드 규칙 적용, 판단 지점)**: 자료는 12셀 모두 `stack: python`으로 coarse 선언. 브리프 §3 "그 셀이 배우는 최상위 라이브러리" 우선순위(sklearn>xgboost>pandas>numpy>python)를 적용해 실제 import 기준으로 매핑:
  - `numpy`: `ml-06-02-impurity`(순수 numpy 불순도 계산).
  - `pandas`: `ml-06-06-monitor`(pandas 로그 집계, sklearn 미사용).
  - `sklearn`: 나머지 10셀(DecisionTree/pipeline/permutation 등).
  - `role`은 자료값 그대로 전 셀 `practice`(자료가 scratch로 선언한 셀 없음 — numpy impurity 셀도 practice).
- **블록 계약(v3 기준)**: 12셀 모두 인라인 **2슬롯**(s1·s2) — 재저작 시 셀당 판단 지점 두 개로 좁혔다. 초판은 3슬롯이었다. 자료의 s1/s2/s3 의미 단위를 full_solution 내 **verbatim 연속 substring**으로 확정 — blocks==slot answers, 각 answer count==1(앵커 유일), 문서 순서. 자료 계약 위반 없음(경계 보정 불필요).
- **트리 스크래치 금지 준수**: 원리는 6.2 impurity 셀(numpy 불순도 공식)까지만 노출하고 트리 성장 자체는 sklearn API로 관찰(ml-track §7). sklearn을 numpy로 재현하는 셀 없음.
- 훅: 6개 절 모두 자료의 `어디에 쓰이나요?` 문면을 글자 그대로 첫 flow 블록으로 이관. 자료에 훅 라벨 없는 창작 없음.
- formula 블록: 자료가 수식을 준 6.2(Gini `G=1-Σp²`·entropy `H=-Σp log₂p`·gain), 6.3(cost-complexity `R_α(T)=R(T)+α|T̃|`)에만 추가. 나머지 절은 수식 미제공 → formula 0(억지 생성 안 함).

## viz 렌더 대장 (설계안 id ↔ 렌더 산출) — 30/30 전량 렌더
| 절 | 설계안(자료) | viz_id | type | states | 렌더 |
|---|---|---|---|---|---|
| 6.1 | V1 노드 해부도 | node-anatomy | frames | 1 | frames/node-anatomy/*.webp |
| 6.1 | V2 2D 직각 분할 | axis-parallel-split | frames | 2 | frames/axis-parallel-split/*.webp |
| 6.1 | V3 한 고객의 경로 | customer-path-highlight | frames | 2 | frames/customer-path-highlight/*.webp |
| 6.1 | V4 계산 경로와 인과 | path-vs-causal-arrow | frames | 2 | frames/path-vs-causal-arrow/*.webp |
| 6.1 | V5 사전 feature 문 | pre-feature-gate | frames | 1 | frames/pre-feature-gate/*.webp |
| 6.2 | V1 Gini 파라볼라 | gini-parabola | frames | 1 | frames/gini-parabola/*.webp |
| 6.2 | V2 Gini·entropy 중첩 | gini-entropy-overlay | frames | 1 | frames/gini-entropy-overlay/*.webp |
| 6.2 | V3 저울 위의 두 자식 | weighted-children-scale | frames | 2 | frames/weighted-children-scale/*.webp |
| 6.2 | V4 임계값 스캔 | threshold-scan-impurity | **interactive** | — | threshold-scan-impurity.html |
| 6.2 | V5 동률 분기 부채꼴 | tie-split-fan | frames | 2 | frames/tie-split-fan/*.webp |
| 6.3 | V1 깊이별 영역 모자이크 | depth-region-mosaic | frames | 3 | frames/depth-region-mosaic/*.webp |
| 6.3 | V2 성장 제어 레버 | growth-control-levers | frames | 3 | frames/growth-control-levers/*.webp |
| 6.3 | V3 alpha 가지치기 | alpha-pruning-steps | frames | 3 | frames/alpha-pruning-steps/*.webp |
| 6.3 | V4 성능-복잡도 파레토 | performance-complexity-pareto | frames | 1 | frames/performance-complexity-pareto/*.webp |
| 6.3 | V5 라벨 하나로 바뀐 트리 | one-label-changed-tree | frames | 2 | frames/one-label-changed-tree/*.webp |
| 6.4 | V1 결측 사유 네 가지 | four-missing-reasons | frames | 1 | frames/four-missing-reasons/*.webp |
| 6.4 | V2 범주 선택판 | category-encoding-board | frames | 2 | frames/category-encoding-board/*.webp |
| 6.4 | V3 하나의 파이프 | one-pipeline-train-serve | frames | 1 | frames/one-pipeline-train-serve/*.webp |
| 6.4 | V4 한 행 전후 트리 diff | one-row-tree-diff | frames | 1 | frames/one-row-tree-diff/*.webp |
| 6.4 | V5 데이터 품질 계기판 | data-quality-dashboard | frames | 1 | frames/data-quality-dashboard/*.webp |
| 6.5 | V1 MDI 누적 영수증 | mdi-cumulative-receipt | frames | 1 | frames/mdi-cumulative-receipt/*.webp |
| 6.5 | V2 signal·noise 경주 | signal-vs-noise-race | frames | 2 | frames/signal-vs-noise-race/*.webp |
| 6.5 | V3 중요도→인과 차단 | importance-causal-block | frames | 2 | frames/importance-causal-block/*.webp |
| 6.5 | V4 global/local 두 창 | global-local-windows | frames | 1 | frames/global-local-windows/*.webp |
| 6.5 | V5 중요도 심의 체크리스트 | importance-review-checklist | frames | 1 | frames/importance-review-checklist/*.webp |
| 6.6 | V1 model→policy gate | model-to-policy-gate | frames | 1 | frames/model-to-policy-gate/*.webp |
| 6.6 | V2 다중 서명 심의표 | multi-sign-review-matrix | frames | 1 | frames/multi-sign-review-matrix/*.webp |
| 6.6 | V3 가독성 예산 계기판 | readability-budget-gauges | frames | 1 | frames/readability-budget-gauges/*.webp |
| 6.6 | V4 사람 승인과 복구 로프 | human-approval-rollback-rope | frames | 1 | frames/human-approval-rollback-rope/*.webp |
| 6.6 | V5 정책 운영 계기판 | policy-ops-dashboard | frames | 1 | frames/policy-ops-dashboard/*.webp |

- 표현 판단: 29개는 정적/상태 비교(frames, 1280×720, 프레임 내 한글 0 — 라벨/alt는 index.json·본문). 1개(6.2 V4 임계값 스캔)만 결정론 SVG interactive — cutoff 슬라이더↔가중 Gini·entropy 동기 변화가 학습 포인트 그 자체(브리프 §4). Math.random·Date·네트워크·외부참조 0, 초기 상태 cutoff=3(가중 불순도 0) 정적 스냅샷 성립.
- 실측이 들어간 프레임(수치 정본): depth-region-mosaic(실 fit)·performance-complexity-pareto(셀5·6 값)·alpha-pruning-steps(nodes 47/27/9)·one-label-changed-tree·one-row-tree-diff(root 3.5→2.5)·mdi-cumulative-receipt(실 트리 감소량→MDI 0.971/0.029)·signal-vs-noise-race(0.501/0.499, 0.236/0.041)·global-local-windows(246/443 path)·policy-ops-dashboard(override 0.333 invalid 0.167 age 42.5).

## 판단 지점 (사람 검수 인계)
1. **stack enum 매핑**: 자료의 균일 `python` 선언 대신 top-library 우선순위를 적용했다(위). 검수자가 "자료 문자 그대로 python 유지" 정책을 원하면 10셀을 python으로 되돌려야 하나, 그 경우 sklearn 학습 셀이 python으로 표기되어 오해 소지 — 현 매핑 권장.
2. **6.1 axis-parallel-split·6.3 depth-region-mosaic는 개념 예시용 시각 fixture**(코드 셀의 실 트리와 별개 데이터). "코드 출력 임계값 고정" 원칙을 축 정렬 개념 전달로 대체했다(대각선 불가·영역 분할 개념 우선). 프레임/본문에 illustrative임을 한정했으나 검수 확인 필요.
3. **인과 경계**: 6.1·6.5 본문·시각자료에서 경로/중요도를 인과로 과장하지 않도록 "차단" 표현을 반복. 자연어 설명 발행 시 인과 금지 표현 검사 유지 권고(자료 하네스 계약).
4. **6.4/6.6 운영·심의 절은 코드 0 flow 다수**(워크플로 절 — 코드-출력 리듬이 아니라 판단 서사). visual 5·formula 0이 정당(ml-track §9b-1 워크플로 절 면제).
5. assessment/골든/applied 미저작(v2 정책·F-QUIZ 미구축). manifest 4개만.

## 자료 대비 누락 계수
- 절: 6/6 · Flow: 60/60(절당 10) · 실습: 12/12 · 설계안: 30/30 (전량 렌더).

## v2 표준 개선 (2026-07-24)

tools/viz DESIGN.md v2 기준으로 레슨을 재정비했다. frames 29종 44장을 vizstyle.py v2 팔레트(Paper & Ink)로 클라우드 재렌더해 전량 교체했고, 인터랙티브 threshold-scan-impurity.html을 v2 완전판(영문 전용, --viz-* 토큰 :root, cut 1–5 스텝 버튼, Gini/entropy readout 카드, 고정 fixture 0 0 0 1 1 1 결정론)으로 전면 재작성했다(파일명·id 유지, chromium pageerror 0 확인). index.json 인터랙티브 항목의 sandbox를 표준 키(allow-scripts, default-src 'none' CSP, max_height_px 520)로 보강했고 외부 참조 0건·allow-same-origin 금지 게이트를 통과했다. 본문 차분 결과 08장 md에는 '주경로와 심화' 콜아웃·(심화) 소제목이 없어 concept.json 이식 대상이 0절이었다. 프론트(src/content·public frames·assets.ts) 동기화 및 content_version 2 반영.

## v3 「코드로 이해하기」 전면 고도화 (2026-07-31)

`notebook-authoring.md`의 7파트 그룹 규율을 8장에 적용했다. **셀 12 → 48**(코드 12 유지 + markdown 36 신설). 기존 코드 셀 `id`는 하나도 바꾸거나 지우지 않았고, 12셀 전부 주석·실무 시나리오를 넣어 재저작한 뒤 `tools/viz/.venv/bin/python`으로 **실제 실행해 `static_output`을 다시 채웠다.**

### 절별 셀 순서 (`binds_cells`)

절마다 `situation → approach → structure → 코드① → bridge → 코드② → pitfalls → harness` 8셀. markdown id 규약은 `nb-<section-id>-{situation,approach,structure,bridge,pitfalls,harness}`.

### 설계 의도

- **문제 상황 우선.** 여섯 절 모두 사전 접촉(pre-contact) 캠페인이라는 한 업무를 관통한다. 1절 "왜 1순위입니까" → 2절 "임계값은 누가 정했나" → 3절 "train 1.000인데 현장 성적이 없다" → 4절 "서빙에서 500이 난다" → 5절 "중요도 2위가 고객 번호다" → 6절 "규정 문서에 넣자". 각 절의 `상황`은 `데이터 상황` 표와 리터럴 `**요청**`으로 끝난다.
- **버린 대안에 정직한 판정.** 절마다 후보 3~4개 중 **하나 이상은 "부분적으로만 맞습니다"**로 남겼다 — 1절 ① 사람이 쓴 규칙표, 2절 ① 업무 감각 임계, 3절 ① 데이터 증량, 4절 ② `-1` 센티널(트리에서는 진지한 선택지), 5절 ② 고카디널 열 삭제, 6절 ③ 앙상블+사후 설명. 4절 ②를 버린 근거를 "알고리즘"이 아니라 **"이미 배포된 하류 리포트의 수"**로 적은 것이 이 챕터에서 가장 실무적인 문장이다.
- **하네스 형태를 절마다 다르게.** 1절 JSON manifest · 2절 python 함수 · 3절 Makefile · 4절 yaml 계약 · 5절 pytest · 6절 순서 목록 7단계.
- **`outputs[]` 6/12 셀에만 그림.** 분포·곡선·구조·before/after일 때만 `image`(1·2·3절 ①, 4·5절은 ②/①, 6절 ②), 표 결과는 `table`, 요약 스칼라는 `stream`. 타입별 **stream 14 · table 12 · image 6**.
- **라벨은 전부 원어.** 챕터가 `train`/`cv`/`test`/`gini`/`entropy`/`MDI`/`permutation`/`leaf`를 원어로 쓰므로 래스터에 한글이 없다 → `tools/viz/fonts.py` 등록 불필요. `visualization-standard.md` 토큰은 **적용하지 않았다**(셀 출력은 실행 산출물, 기본 matplotlib이 정답).

### 개념 앵커 보존 — 재저작에서 가장 오래 걸린 판단

개념 본문의 `visual` 블록과 산문이 **초판 셀 출력값을 직접 인용**하고 있어, 재저작 1차본이 다음 앵커를 깨뜨렸다. 전부 되돌려 맞췄다.

| 개념 자산 | 인용 수치 | 1차본에서 깨진 이유 | 조치 |
|---|---|---|---|
| `alpha-pruning-steps` | 노드 47→27→9 · 잎 24→14→5 · test 0.833→0.819→0.875 | 3-way split로 바꿔 train이 줄었다 | 원래 2-way(`test_size=.3`)·alpha `[0.00, 0.01, 0.03]` 복원 |
| `performance-complexity-pareto` | depth=1 노드 3 acc 0.764 · alpha=0 노드 47 · alpha=.03 노드 9 acc 0.875 | 위와 같음 | `depths=[1, 3, None]` 복원 |
| `signal-vs-noise-race` · `mdi-cumulative-receipt` · `global-local-windows` | `signal` 0.501/0.971 · `noise_id` 0.499/0.029/0.041 · path 246·443 | 열 이름을 `prior_contact`/`customer_id`로 바꿨다 | 열 이름 `signal`/`noise_id` 복원(수치는 이미 동일) |
| `policy-ops-dashboard` | 요청 6 · override 0.333 · 위반 0.167 · age 평균 42.5 | 로그를 12행으로 늘렸다 | 원래 6행·같은 열값 복원 후 `leaf` 열만 **추가** |

**3절은 되돌리면서 오히려 좋아졌다.** 2-way split를 복원하되 선택 근거를 `cross_val_score(..., X_train, y_train, cv=5)`로 옮겼다. cv가 `depth=3`(0.809)과 `alpha=0.03`(0.815)을 고르는데, 이 둘은 파레토 시각자료가 이미 "지배적"이라고 표시한 바로 그 후보다 — **개념 그림과 실습 선택이 test를 한 번도 쓰지 않고 일치한다.**

`ml-06-06-policy-tree`의 fixture는 새로 설계했다(개념이 인용하지 않는 셀). 루트 `prior_contacts <= 0.5`, 2층 `age <= 30.5`, 깊이 2 · 잎 3 · 최소 잎 2. **`age`가 규칙에 올라오도록 의도했다** — 6절의 5직무 독립 veto 서사에 코드에서 나온 근거가 필요했다. `ml-06-06-monitor`의 `leaf` 열 `1`/`3`/`4`는 이 트리의 실제 잎 노드 번호이며, 예측값과도 정합한다(1·3 → class 0, 4 → class 1).

### 검사 5 — 산문이 제안한 검사를 12개 모범 답안 전부에 실행

| 검사 | 결과 | 처리 |
|---|---|---|
| 1절 `export_text`/`plot_tree`에 `feature_names` 필수 | PASS (호출 3곳 전부) | 게이트 유지 |
| 2절 `gain >= -1e-12` | PASS | 게이트 유지 |
| 2절 `weighted_entropy >= 0` | PASS **이지만 이유가 우연** — 순수 자식의 entropy가 `-0.0`이고 `-0.0 >= 0`은 `True`. `-1e-17`이어도 통과했을 검사 | **게이트에서 제외.** 2절 하네스 본문에 이유를 적었다 |
| 3절(naive) "`for` 안에 `X_test` 등장 금지" | **FIRE 3건** — `ml-06-03-depth`·`ml-06-03-prune`(파레토용 test 출력) · `ml-06-05-global-local`(holdout 두 건 경로) | **게이트에서 제외.** 셋 다 누수가 아니며, 이름 기반 검사가 보고와 선택을 구분하지 못한다는 사실을 3절 하네스에 적었다 |
| 3절(택함) "`argmax` 인자가 holdout 점수 배열이면 실패" | PASS (12/12) | 게이트 채택. 코드에 `test_scores` 배열이 아예 없다 |
| 4절 `OneHotEncoder`에 `handle_unknown` 명시 · `fit_transform` 금지 | PASS | 유효 지점이 챕터 안에 1곳뿐이라는 사실을 4절 하네스에 명시 |
| 5절 `test_mdi_never_reported_alone` | **FIRE 1건** — `ml-06-05-global-local`이 `feature_importances_`만 찍는다 | **검사를 무르게 고치지 않았다.** 게이트 범위를 `src/report/` 하위로 못 박고, 그 셀의 `0.971`이 검증되지 않은 train 구조 숫자라는 사실을 5절 하네스에 적었다 |
| 6절 정책 문구 임계값 == `tree_.threshold` | **FIRE 1건** — `ml-06-01-tree-text`가 `decimals=0`이라 텍스트 `[400.0, 0.0]` vs 실제 `[400.0, 0.5]` | 1절은 구조 학습용이라 유지하되 **1절·6절 하네스 양쪽에 기록.** 1절이 의미상 무사한 이유는 `round(0.5) == 0`(내림)이라는 부동소수 규칙 — **우연이므로 "텍스트가 그럴듯한가"는 게이트에서 제외**하고 값 대조만 남겼다 |

마지막 항목이 6절 셀 설계를 바꿨다. `ml-06-06-policy-tree`를 `decimals=0`으로 두면 실제 `[0.5, 30.5]`가 `[0.0, 30.0]`으로 찍혀 만 30세 고객의 판정이 뒤집힌다. 그래서 정책 문구가 되는 이 셀만 `decimals=1`로 고정하고, 코드 주석에 이유를 적었다. 같은 이유로 1절 셀은 텍스트(`prior <= 0`)와 그림(`prior <= 0.5`)이 **한 화면에서 서로 다르게 보이는데, 이 어긋남을 1절 「자주 하는 실수」 3행의 학습 재료로 남겨 두었다.**

### 개념 하네스 소제목

착수 시점에 4절·5절의 기계적 하네스 소제목은 이미 제거돼 있었다(`grep` 확인 — `### 하네스는 …` 잔존 0). 6절의 `### prompt와 harness는 문장이 아닌 계약을 검증합니다`는 `한 줄 정리`가 그 묶음을 직접 인용하므로 **살려 두었다**(salvage 문서 판단과 동일). `주경로와 심화` 콜아웃은 8장에 존재하지 않는다. salvage 문서의 사실 내용은 4절 하네스(`serving_contract.yaml`의 schema·imputer·encoder parity, 세 fixture 통과)와 5절 하네스(설명↔artifact 대조, `duration` allowlist)로 이관했다.

### 재현·검증

- 이미지 6장: `outputs/src/<cell_id>.py`(Agg · dpi 200 · `facecolor="white"` · 고정 seed · **기본 matplotlib 스타일**) → `outputs/<cell_id>/<stack>-1.webp`. 6장 모두 직접 열어 확인했고, 1차본에서 범례가 데이터를 가리던 `ml-06-02-impurity`·`ml-06-05-importance`는 `set_ylim` 여백을 주어 재렌더했다. `plot_tree` 두 장(`ml-06-01-tree-text` 1520×840, `ml-06-04-instability` 1920×720)은 `figsize`·`fontsize`를 키워 글자 겹침 0을 확인했다.
- 전 12셀 독립 실행 stdout == `static_output`(`[matplotlib figure]` 줄 제외) — 12/12 일치.
- 블록 계약 12/12: `block_split.blocks == [slot answers]`, 각 답이 `full_solution`의 유일한 연속 부분문자열, 문서 순서.
- `outputs[]` 커버리지 12/12: `[matplotlib figure]`를 뺀 모든 출력 줄의 값이 `stream` 텍스트나 `table` 셀에서 복원된다. 고정 소수 자릿수(`0.500`·`+0.00`)는 `table`에 **문자열**로 저장했다.
- `binds_cells` 총집합 == 셀 id 집합(48), 중복 0, 각 셀 1개 절.
- `validate_concept.py` 통과 · `sync-viz-assets.py` 후 `frontend/public/content/ml/decision-trees/outputs/` 6개 디렉터리 착지 확인 · `frontend/src/content/ml/decision-trees/` 미러 4파일 동기화.

### 검수자 판단 지점 (v3 추가)

1. **1절 `decimals=0` 유지**가 의도된 학습 재료인지 검토. 텍스트와 그림이 한 셀 안에서 다른 규칙을 말하며, 그 사실이 1절 「자주 하는 실수」와 1·6절 하네스에서 세 번 언급된다. "혼란스럽다"는 판정이 나오면 `decimals=1`로 바꾸고 세 곳의 서술을 함께 걷어내야 한다.
2. **`ml-06-05-global-local`이 MDI 단독 보고**로 5절 자체 게이트에 걸린다. 폴더 범위(`src/notebooks/`)로 정당화했으나, "모범 답안이 자기 게이트에 걸리면 안 된다"는 정책이라면 permutation을 한 줄 추가해야 한다(그 경우 5절 하네스의 검사 5 서술도 사라진다).
3. **6절 정책 트리에 `age`가 올라온 것은 의도**다. 심의 서사의 근거이지만, 나이 기반 규칙을 예제로 보여 주는 것 자체에 대한 판단은 사람 검수 영역이다.

## 채점 반려분 수정 라운드 (2026-07-31)

FAIL 2건을 처리했다. 두 건 모두 개념 앵커(`alpha-pruning-steps` 47→27→9, 잎 24→14→5, test 0.833/0.819/0.875, `signal`/`noise_id`, 0.501/0.499/0.971/0.029/0.236/0.041, `policy-ops-dashboard` 6·0.333·0.167·42.5)를 건드리지 않았다.

### FAIL 1 — 8.1 `ml-06-01-path` + `nb-rules-and-decision-path-harness`: 결함을 담은 승인 fixture

`ml-06-01-path`가 `{threshold[node]:.0f}`로 `tree_.threshold`의 `0.5`를 독립적으로 `0`으로 만들어 `node 2 | prior <= 0 ? | no`를 냈다. 이 문장은 8.1 `구조`가 **서빙 로그에 저장되는 산출물**로 지정한 바로 그 문장이다.

그 결과 하네스 manifest 한 장 안에서 정본 `"thresholds": [400.0, 0.5]`와 승인 fixture `"path": [… "prior <= 0 ? no"]`가 어긋났고, **대조 대상이 결함을 담은 채 얼어 있어 이 게이트는 설계상 절대 울리지 않았다.** 1절·6절 하네스는 `export_text`(`ml-06-01-tree-text`)만 지목하고 이 셀은 한 번도 호명하지 않았다. 학습자가 가져갈 패턴이 "모델이 갖지 않은 규칙을 고객 대응 로그에 적고, 그 문장을 승인 fixture로 얼려, 게이트가 영원히 초록"이 된다.

**처리** — `ml-06-01-tree-text`의 `decimals=0`은 **의도된 학습 재료로 채점에서 인정받았으므로 손대지 않았다.** 로그 산출물 쪽만 고쳤다.

- `ml-06-01-path` 형식자 `:.0f` → `:g` (실측: `400.0 → 400`, `0.5 → 0.5`). 코드에 이유 주석 한 줄 추가
- `static_output` `node 2 | prior <= 0.5 ? | no` · `outputs` 표 행 · 8.1 `구조` 흐름도 · manifest `fixtures.row_6.path` 동시 정정
- 하네스 산문: "바로 위 셀"이라는 모호한 지시를 **셀 id 호명**으로 바꾸고(`thresholds` 대조가 걸리는 것은 `ml-06-01-tree-text`), `fixtures.row_6`이 무엇을 지키는지를 새 문단으로 추가 — 반올림된 문장을 fixture로 얼리면 두 값이 같은 실수에서 나와 서로 일치하므로, manifest는 fixture와 `thresholds`를 **각각 `tree_.threshold`에 대조하고 서로 비교하지 않는다**. "보는 자리는 반올림해도 되지만 고객 대응 로그는 반올림하지 않는다"로 마무리

블록 계약(슬롯 s1·s2는 `decision_path`·`apply` 줄)은 형식자 변경의 영향을 받지 않으며, 셀 재실행으로 `static_output` 일치를 재확인했다.

### FAIL 2 — 8.5 `ml-06-05-importance`: 화면에 없는 열 이름

`alt`와 `static_output`의 `[matplotlib figure]` 줄이 **`prior_contact`·`customer_id`**라고 적었으나, webp의 y축 라벨과 출력은 **`signal`·`noise_id`**다. `caption`은 정확했다. `static_output`은 스크린리더 텍스트이자 비렌더 경로의 정본이자 P-Gate 골든이라, 그 경로의 학습자는 두 줄 위 출력과 이름이 어긋나는 열을 읽게 된다. 절의 상황이 "2위가 고객 번호입니다"이고 절 전체가 "어느 열이 ID인가"에 매달려 있어 가장 비싼 자리였다.

**처리** — webp를 직접 열어 y축 라벨(`noise_id` 상단 / `signal` 하단)을 확인하고 두 곳을 실제 이름으로 정정. 수치(`0.501`/`0.499`/`0.236`/`0.041`)와 그림 자체는 원래 정확해 **재렌더하지 않았다.** 개념 본문의 `prior_contacts`(allowlist 열 이름)는 별개 용어이므로 건드리지 않았다.

### 전수 재실행

8.2·8.4·8.5·8.6 하네스가 제안하는 검사를 12개 모범 답안 전부에 다시 실행했고 전부 서술과 일치했다.

- 8.2 `scan_audit`: `tie_indices == [4, 6]` (cutoff `600.0`·`1000.0`) 재현. 게이트에서 뺀 `entropy >= 0`이 무효 게이트라는 서술도 재현 — 순수 자식 entropy는 `-0.0`이고 `-0.0 >= 0`은 `True`
- 8.4 `serving_contract.yaml`: `OneHotEncoder` 사용은 `ml-06-04-pipeline` 한 곳뿐이고 `handle_unknown` 명시됨, `fit_transform` 사용 0곳 — "검사가 한 곳에서만 의미가 있다"는 서술 그대로
- 8.5 `test_mdi_never_reported_alone`은 `ml-06-05-global-local`에서만 발화, `test_permutation_uses_holdout`은 어디서도 발화하지 않음 — 서술 그대로
- 8.6 3번 검사: `ml-06-01-tree-text`만 발화. 정책 트리를 `decimals=0`으로 되돌리면 실제 `[0.5, 30.5]`가 텍스트에서 `0`·`30`으로 찍히는 것도 재현

**챕터 밖 참고** — 7.1의 새 값 흐름 검사를 8장에도 돌리면 `ml-06-04-pipeline`의 `model.predict_proba(requests)[:, 1]`이 걸린다. 8장 하네스는 이 검사를 제안하지 않으므로 산문 불일치는 아니지만, 같은 유형의 잠재 사례로 기록해 둔다.

## 사고 흐름 재구성 라운드 (2026-08-01)

「코드로 이해하기」를 4장(`feature-engineering-pipeline`)에서 확정된 사고 흐름 형태로 재구성했다. **48셀 → 58셀.** markdown 재구성만이며 **코드 셀 12개(`full_solution`·`slots`·`block_split`·`static_output`·`outputs`)는 한 글자도 건드리지 않았다** — 실행 대조·블록 계약·`outputs` 커버리지는 이전 라운드 결과가 그대로 유효하다. `situation`·`structure` 셀도 원문 유지, `concept.json`은 `binds_cells` 외 변경 없음.

### 절별 새 순서

```
situation → approach → structure → prompt → [code①] → bridge → [code②] → reading → pitfalls → (harness)
```

| 절 | 셀 수 | harness |
|---|---|---|
| 8.1 rules-and-decision-path | 10 | 유지 |
| 8.2 gini-entropy-splits | 9 | **삭제** |
| 8.3 growth-depth-pruning | 10 | 유지 |
| 8.4 missing-categorical-instability | 10 | 유지 |
| 8.5 interpretability-importance-bias | 10 | 유지 |
| 8.6 policy-tree-review | 9 | **삭제** |

### 무엇을 바꿨나

- **`-approach` 6개 재작성.** "왜 X입니까 — 검토하고 버린 대안"(판정을 내려 주는 형태)을 "후보와 판단 — 무엇을 견주고 무엇을 골랐습니까"로 바꾸고, 표의 두 번째 열을 `판단` → `이 상황에서 치르는 값`으로 돌렸다. 버린 쪽에도 **이 상황에서 실제로 얻는 것**을 먼저 적고 대가를 뒤에 적는다(`**버렸습니다.**`가 굵게를 독점하던 것을 걷어냈다). 고르는 문장은 표 뒤 별도 문단(`**④를 고릅니다.**`)으로 분리했다.
- **`-prompt` 6개 신설.** 기존 `-pitfalls` 앞머리에 있던 「이 상황에서 쓸 프롬프트」를 **글자 그대로** 옮기고, 뒤에 하네스화 판단(반복되는가 / 사람이 볼 것이 남는가)을 붙였다. 끝에 코드① 리드인 한 줄.
- **`-reading` 6개 신설.** 코드에서 위험을 지는 줄을 **실제 줄 내용으로 인용**하고, 출력에서 완료를 말해 주는 값을 **실제 찍힌 값으로 인용**한다.
- **`-pitfalls` 6개**는 「자주 하는 실수」 표부터 시작하도록 앞머리만 잘라 냈다(표·꼬리 문단 원문 유지). 하네스를 삭제한 두 절에는 살릴 사실을 꼬리에 이관했다.
- **`-bridge` 6개**는 원문을 그대로 두고 코드② 리드인 한 줄만 덧붙였다.

### 하네스화 "안 한다"로 판단한 절

**8.2 — 이 스캔은 반복되는 단계가 아니고, 붙일 수 있었던 검사가 공허했다.**
`scan_audit` 함수를 삭제했다. 근거 셋을 `-prompt`에 적었다. (1) 이 코드는 sklearn이 내부에서 하는 계산을 심의에 보이려고 손으로 한 번 되짚는 자리이고, 3절부터 스캔이 `DecisionTreeClassifier` 안으로 들어가 검사 대상 배열(`weighted_gini`)이 사라진다. (2) `assert weighted_entropy >= 0`은 순수 자식 entropy가 `-0.0`이라 **부호가 음수인 값에도 통과한다**(검사 5 표 3행에 이미 기록돼 있던 사실을 판단 근거로 승격). (3) 매번 다시 답하는 것은 검사가 아니라 후보 생성 정책이다. 남긴 것은 `configs/split_scan.yaml`의 한 줄. `-structure` 폴더 트리에 원래 `checks.py`가 없어 판단과 일치한다. 살린 사실(동률 `600.0`/`1000.0`을 리포트에 남기면 다음 분기 규칙 변경이 "예고돼 있던 동률"이 된다)은 `-pitfalls` 꼬리로 이관했다.

**8.6 — 새로 만들 것이 없다.**
7단계 순서 셀을 삭제했다. (1) 승격은 여섯 달에 한 번이고, 잊기 쉬운 뒤 두 단계(`rollback.md`·`monitors.yaml`)는 `-structure`에서 이미 **승인 폴더의 필수 파일**로 서 있다 — 검사 코드가 아니라 승인 조건이 그 일을 한다. (2) 임계값 대조는 1절 manifest의 `thresholds` 검사와 같은 검사이며, 이 절에 필요한 것은 새 검사가 아니라 그 게이트를 정책 artifact에 겨누는 것이다(같은 검사를 두 벌 만들면 갈릴 때 정본이 없다). (3) "텍스트가 그럴듯한가"는 1절이 `round(0.5)` 내림 덕에 **우연히** 통과했으므로 만들지 않는다. `policy/` 아래에 `checks/` 경로가 없는 것이 이 판단의 결과임을 `-prompt`에 명시했다. 살린 사실(`decimals=0`으로 되돌리면 `[0.5, 30.5]` → `[0.0, 30.0]`, 만 30세 판정 뒤집힘 / 지표가 울렸을 때 곧바로 재학습으로 넘어가면 원인이 가려짐)은 `-pitfalls` 꼬리로 이관했다.

8.1·8.4·8.5의 하네스는 배포·요청·보고서 생성마다 반복되고 사람이 볼 것이 남지 않아 유지했다. 8.3은 **유지하되 이름 기반 판본은 만들지 않는다**로 판단을 `-prompt`로 올렸다 — `for` 문 안 `X_test` 검사는 모범 답안 3곳(`ml-06-03-depth`·`ml-06-03-prune`·`ml-06-05-global-local`)에서 울고, 모범 답안에서 우는 검사는 꺼지기 때문이다. 하네스 형태는 절마다 다르다(1절 JSON manifest · 3절 Makefile · 4절 YAML 계약 · 5절 pytest).

### 1절 `decimals=0`을 `-reading`에서 살린 방식

의도된 학습 재료를 없애지 않고 오히려 판정 대상으로 삼았다. `nb-rules-and-decision-path-reading`은 한 화면에 임계값 표기가 셋(텍스트 `prior <= 0` · figure caption `prior <= 0.5` · 둘째 셀 `node 2 | prior <= 0.5`)이라는 사실을 먼저 세우고, **정본은 `tree_.threshold`의 `[400.0, 0.5]`**이므로 반올림을 거치지 않은 쪽을 믿는다고 판정 방법을 준다. 위험 줄로는 `decimals=0` 인자, `:g` 형식자, 그리고 비교의 오른쪽이 접히지 않은 `threshold[node]`인지를 인용했다. 1·6절 하네스·`-pitfalls` 3행·figure 줄·caption의 기존 서술은 그대로다.

### `-reading`이 지목한 위험 줄 (발췌)

| 절 | 인용한 줄 | 출력의 판정 값 |
|---|---|---|
| 8.2 | `w_left, w_right = len(left) / len(y), len(right) / len(y)` | `parent gini=0.500`(6:6이므로 정확히 0.5) · `600.0`과 `1000.0`의 `gain=0.357` 동률 · seed 표에서 `feature`만 갈리고 `threshold`는 셋 다 `600.0` |
| 8.3 | `best_depth = depths[int(np.argmax(cv_means))]` / 둘째 셀에 `test_scores` 리스트가 **없음** | test가 `0.833`·`0.833`이라 test로 골라도 **같은 답**이 나온다 — `by cv=0.809`가 근거를 출력에 박아 둔 자리 · `alpha=0.00 nodes=47 cv=0.756`이 위 표 `depth=None`과 글자 그대로 같음 |
| 8.4 | `model = make_pipeline(pre, ...).fit(df, y)`가 `fit` 붙은 유일한 줄 | `age median 44.0`과 결측 두 행 첫 칸 `44.0`이 같은 숫자(서빙에서 재계산했다면 `41.5`) · `unknown_job` 뒤 세 칸 `0.0`인데 `p=1.000` |
| 8.6 | `print(export_text(model, feature_names=ALLOWED, decimals=1).strip())` | `smallest_leaf=2 budget=2`가 딱 걸쳐 있음(한 건만 줄어도 탈락) · `leaf 3 shift=-0.25` / `leaf 4 shift=+0.25`가 부호만 다른 같은 크기 |

### 검증

- `binds_cells` 총집합 == 셀 id 집합(**58**), 중복 0, 각 셀 1개 절.
- 실습 있는 6개 절 전부에 `-situation`·`-approach`·`-structure`·`-prompt`·`-reading`·`-pitfalls` 존재.
- **코드 셀 12개 직전 markdown이 전부 `**아래 셀** — …`으로 끝남**(자동 검사 통과, 예외 0).
- 코드 셀 12개 JSON 전체가 이전 판본과 **바이트 동일**(자동 대조). `situation`·`structure` 셀 source도 동일.
- `validate_concept.py` 게이트 통과(exit 0) · `concept.json` 차이는 6개 절의 `binds_cells`뿐.
- `sync-viz-assets.py` 실행 — `ml/decision-trees` 6개 셀 출력 파일 착지. 이번 라운드는 에셋 변경이 없다.


---

## 채점 반려 수정 라운드 (2026-08-01) — markdown 전용

### FAIL 4 — 8.2 `-prompt`의 `-1e-17` 문장이 부동소수 비교를 거꾸로 가르침

원고: "부동소수 잔여값이 `-1e-17`이었어도 똑같이 통과했을 것입니다." **`-1e-17 >= 0`은 `False`다.**
단언 대상도 어긋났다 — 지목된 `weighted_entropy`는 후보 11개짜리 **리스트**이고 값은 `0.345`~`0.911`
이라 `assert weighted_entropy >= 0`은 판정이 아니라 `TypeError`다. `-0.0`이 나오는 것은
`impurity(left)[1]` 쪽이며(순수 자식 11개 중 10개), `-0.0 >= 0`은 `True`다. 전부 실행으로 확인했다.

"이 검사는 공허하다"는 결론은 유지하되 참인 근거로 다시 썼다 — (1) 리스트라 대상이 없다,
(2) 값 하나로 좁혀도 화면에서 유일하게 눈에 걸리는 `-0.0`을 그대로 통과시킨다, (3) **실패할 수 있는
상태가 이 코드에 존재하지 않는다**(entropy는 음이 아닌 항의 합). `-1e-17`이라면 오히려 잡는다는
사실도 괄호로 분리해 두 경우를 섞지 않게 했다. 하네스화 "안 한다" 판단은 나머지 두 사유
(검사 대상 배열이 8.3부터 사라짐 / 반복되는 것은 검사가 아니라 후보 생성 정책)로 그대로 선다.

### FAIL 5 — 8.6 계약의 `signals`가 코드 어디에도 없음

코드는 `ALLOWED = ["age", "prior_contacts", "balance"]`를 단언하고 통과하는데 계약 표기는 `signals`
였다(`-situation` allowlist 행 · `-prompt` 계약 · `-pitfalls` 첫 행). 이 절의 유일한 실행 게이트가
allowlist 단언이고 `-reading`이 그것을 감사하라고 가르치므로, 계약과 대조하면 계약에 없는 열이
초록불로 통과한다. 코드를 정본으로 삼아 세 곳 전부 `prior_contacts`로 정정했다
(`-structure`·`-reading`·`concept.json`에는 `signals`가 없었다).

### warning

- 8.6 `round(0.5)` 2회 → `-pitfalls`에 온전히 남기고 `-prompt`는 "반올림이 내려간 방향" 한 줄 참조로.
- 8.2 동률(`600.0`/`1000.0`) 3회 → `-bridge`(코드②를 끌어오는 자리)와 `-pitfalls` 마지막 문단을
  유지하고 `-reading`의 반복된 귀결 문장을 참조로 줄였다.
- 8.1 `-harness`: "텍스트에 찍힌 `[400.0, 0.0]`"은 화면에 없는 표기였다. 실제 화면은
  `balance <= 400`·`prior <= 0`이고 `tree_.threshold`의 내부 노드 두 값은 `400.0`·`0.5`다
  (실행 확인). 문면을 화면 그대로 고쳤다.
- **절 참조를 점 형식으로 통일** — `1절`·`4절`·`5절`·`6절` → `8.1`·`8.4`·`8.5`·`8.6`.

### 검증

- 코드 셀 12개 무변경 · `binds_cells` == 셀 id 58 · 리드인 12/12 · `validate_concept.py` 통과.

## 손잡이 돌리기(`-tuning`) 신설 라운드 (2026-08-01) — 확산 파일럿

브리프: `scratchpad/TUNING-BRIEF.md`. 표준: `notebook-authoring.md` §손잡이 돌리기.
자리는 `-reading` 다음, `-pitfalls` 앞. markdown 전용 라운드이고 **코드 셀 12개는 무변경**이다.

### 판정 — 여섯 절 중 한 절만 자격을 통과했다

후보를 코드에서 찾는 것으로 끝내지 않고 **실제로 돌려서** 출력이 움직이는지 봤다
(탐침: `max_depth`·`min_samples_leaf`·`criterion`·`ccp_alpha`를 절별 fixture 그대로).

| 절 | 후보 | 실측 | 판정 |
|---|---|---|---|
| 8.1 | `max_depth=2` | `3`·`None`도 **같은 트리**(잎 3, 규칙 텍스트 동일). `1`은 `prior` 분기 소멸, train 0.875 | 설정 — 넣지 않음 |
| 8.2 | `criterion` | `gini`/`entropy` 모두 `root=600.0`·`leaves=3`·`train=0.917` | 셀이 이미 돌려 본 값 — 넣지 않음 |
| 8.3 | `max_depth`·`ccp_alpha` | 두 코드 셀이 이미 3설정 비교표 + `by cv=` 선택 근거 | 절 전체가 `-tuning` — 넣지 않음 |
| 8.4 | `max_depth` | `1`~`None`, `min_samples_leaf` 1~4 **전부** `p=[1.0, 0.0, 1.0, 0.0]` 동일. 루트가 수치 열 하나이고 `job` 세 칸을 안 씀 | 아무것도 안 움직임 — 넣지 않음 |
| 8.5 | `max_depth`(부재) | `None`→`4`→`2`에서 test 0.766→0.800→0.811, `noise_id` mdi 0.499→0.124→0.029 | **진짜 손잡이 — 신설** |
| 8.6 | `BUDGET` 3값 | `min_samples_leaf`를 빼면 깊이 3·잎 4·`smallest_leaf=1`로 예산 검사가 깨짐 | 심의가 서명한 한도 — 넣지 않음 |

넣지 않은 다섯 절은 **왜 없는지 한 줄을 각 `-reading` 말미**에 붙였고, 다섯 줄 모두 위 실측이
근거다(추정 문장 없음). 8.1은 브리프가 보호를 요구한 임계값 표기 대비(`prior <= 0` /
`prior <= 0.5` / `tree_.threshold`)를 건드리지 않는다 — 트리를 바꾸지 않고 "바꿔도 같다"만 적었다.

### 신설 셀 — `nb-interpretability-importance-bias-tuning`

- **첫 결과의 부족함**: `test accuracy=0.766`을 `y[rng.choice(n, 80, replace=False)] ^= 1`이 만든
  상한 `1 - 80/500 = 0.840`과 대 놓고 `0.074` 차. 근거가 화면 값과 코드 줄 양쪽에 있다.
- **손잡이 줄**: `model = DecisionTreeClassifier(random_state=42).fit(X_train, y_train)` —
  `max_depth`가 **적혀 있지 않은 자리**가 손잡이라는 형태. 여는 문장이 다른 절과 겹치지 않는다.
- **3설정 실측**: `None` / `4` / `2` → test · `noise_id`의 mdi/perm · holdout 175건이 밟은
  서로 다른 경로 수(46 / 11 / 4).
- **치르는 값**: 설명의 해상도. 경로 46→4. `1`까지 내리면 test는 `0.817`(175건 중 **1건** 차)로
  더 오르지만 경로가 2가지가 되어 둘째 셀의 global↔local 대조가 소멸한다. `0.811`도 상한
  `0.840`에는 못 미친다 — 깊이는 외운 것을 걷어낼 뿐 신호를 만들지 않는다.
- **기존 자산과의 접합**: 깊이 `2` 행의 mdi `(0.971, 0.029)`가 `ml-06-05-global-local`의
  `global` 한 줄과 글자 그대로 같다. `-reading`이 "`0.971`은 permutation으로 검증되지 않은 값"
  이라고 남긴 자리를 표의 `perm 0.003`이 뒤늦게 채운다. 둘째 셀이 `max_depth=2`를 쓴 이유는
  원래 심의 가독성이었다는 순서도 명시했다(근거가 둘이 된 것이지 대체가 아니다).

### 재현

```
cd _workspace/content/ml/decision-trees
MPLBACKEND=Agg ../../../../tools/viz/.venv/bin/python outputs/tuning/interpretability-importance-bias.py
```

fixture·분할·seed는 `ml-06-05-importance` 셀과 글자 그대로 같다. 표의 12칸과 산문이 인용한
파생값(`0.074`·`0.840`·`0.817`·8건·1건·경로 수)을 스크립트가 전부 찍는다. 표 값의 뺄셈으로
재검산해도 어긋나지 않도록 `0.766 → 0.811`의 이동은 비율이 아니라 **건수(134/175 → 142/175)**로
적었다.

### 검증

- 코드 셀 12개 무변경(직렬화 전량 대조) · 셀 id 삭제·개명 0 · 신설 1개(`58 → 59`)
- `binds_cells` 총집합 == 셀 id 59, 중복 0, 절 내 순서 == 노트북 순서
- 코드 셀 직전 markdown 리드인 12/12 (`**아래 셀** —`)
- `concept.json`은 `binds_cells` 외 전 필드 무변경(직렬화 대조)
- 비교표 12칸 + `depth=1` 4값을 재현 스크립트 출력과 **한 자리씩** 대조 — 전량 일치
- `check_prose_citations.py` 0건 · `check_risk_lines.py` all consistent · `validate_concept.py` 통과
- `sync-viz-assets.py` 실행 · `frontend/src/content/ml/decision-trees/` 미러 동기화(바이트 동일)

### 하네스 공백 (확산 전에 결정할 것)

`check_prose_citations.py`의 `PROSE_SUFFIX`는 `-reading`·`-bridge`뿐이라 `-tuning`의 표 숫자를
자동 대조하지 않는다. `-tuning` 숫자는 정의상 셀 출력이 아니라 `outputs/tuning/*.py` 실행 결과라
같은 검사기로는 못 잡는다. 이번 라운드는 수동 대조로 막았고, 8장만 건드리라는 지시라
`scripts/`는 손대지 않았다.

## 작업 기록(`.md`) 재정의 + `-tuning` 개명 라운드 (2026-08-01) — 확산 형태 정본 파일럿

브리프: `scratchpad/RECORD-TUNING-BRIEF.md`. 표준: `notebook-authoring.md`
§작업 기록 · §하이퍼파라미터 조정. **markdown 전용 라운드이고 코드 셀 12개는 무변경**이다
(`full_solution`·`slots`·`block_split`·`static_output`·`outputs` 전량 직렬화 대조).

### 변경 1 — `-tuning` 개명·재작성

`nb-interpretability-importance-bias-tuning` 한 셀. **표 3행·`depth=1` 탐침 4값·재현 스크립트는
글자 그대로 유지**했고 제목·여는 문장·비유·마무리만 고쳤다.

| | 이전 | 이후 |
|---|---|---|
| 제목 | `### 손잡이 돌리기 — 깊이를 걸면 두 숫자가 같이 움직입니다` | `### 하이퍼파라미터 조정 — 깊이를 낮추면 test는 오르고 설명의 해상도는 줄어듭니다` |
| 여는 문장 | `test accuracy=0.766`의 상한 계산부터 시작 | "한 번 학습해서 나온 값은 보고할 결과가 아니라 **다음 실험의 입력**" — 실무 시각을 먼저 세우고 그 다음 상한 계산 |
| 비유 | "비어 있는 그 자리가 손잡이입니다" / "한 손잡이로" / "한 칸 더 돌려" | "조정할 인자가 앉을 줄" / "인자 하나로" / "한 칸 더 내려" |
| 마무리 | "고르는 값은 `2`" | "**설정에 넣는 값은 `max_depth=2`**" — 타이핑할 이름으로 닫음 |

논지는 그대로다 — 깊이를 낮추면 test는 오르는데 holdout 175건이 밟는 경로가 46→4가지로 줄어
둘째 셀의 global↔local 대조가 얇아진다. 제목이 그 손실을 직접 이름으로 든다.

**손잡이 비유 전면 제거.** `-tuning` 밖의 5건도 함께 고쳤다(`grep -c "손잡이"` → notebook 0 ·
concept 0). 각 자리에서 대체어가 다르다 — 8.1 "조정할 하이퍼파라미터가 없습니다" / 8.2 "조정
대상처럼 보이지만" / 8.3 "절 전체가 이미 하이퍼파라미터 조정" / 8.4 "fit 인자를 바꿔 봐도" /
8.6 "조정할 하이퍼파라미터가 아니라 심의가 서명한 한도". `concept.json`의 성장 레버 문단
"성장을 멈추는 손잡이는 하나가 아닙니다" → "인자는".

### 변경 2 — 하네스(CI 검사) → 작업 기록 `.md`

**삭제한 `-harness` 4개**와 살린 사실의 행선지:

| 삭제 셀 | 형태 | 살린 사실 → 행선지 |
|---|---|---|
| `nb-rules-and-decision-path-harness` | JSON manifest | `thresholds` 정본이 `[400.0, 0.5]`이고 `export_text(decimals=0)`의 `prior <= 0`은 반올림 산물 · "보는 자리는 반올림해도 되지만 고객 대응 로그는 반올림하지 않는다(`:g`)" · 노드 번호 배열 금지 · `duration` 금지 → **8.1 기록 §고르지 않은 것**. "경로 문장이 고객에게 읽어 줄 만한가는 기계가 못 본다 → 8.6 심의" → 8.1 `-prompt` 꼬리 |
| `nb-growth-depth-pruning-harness` | Makefile + AST 게이트 | 이름 기반 판본이 모범 답안 **3곳**(`ml-06-03-depth`·`ml-06-03-prune`·`ml-06-05-global-local`)에서 운 사실과 "막을 대상은 이름의 등장이 아니라 holdout 값이 선택에 흘러드는 경로" → **8.3 기록 §하지 말아야 할 것 셋째 줄**. `split.py` 단일 분할 → §실험 과정 1. 동점 선택은 사람 몫 → `-prompt` 꼬리 |
| `nb-missing-categorical-instability-harness` | YAML 계약 | `fitted_value 44.0` 대조 · `feature_names_out` 순서 · unknown에 `require_flag` 표시를 우리가 붙인다 · `monitors`의 `by: [channel]`(전체 3%여도 한 채널 40%) → **8.4 기록**. "결측이 왜 생겼는가는 사람이" → `-prompt` 꼬리 |
| `nb-interpretability-importance-bias-harness` | pytest | MDI 단독 금지 · permutation은 holdout · `perm_std` 유지 · **게이트 범위를 `src/report/`로 못 박는 이유**(범위 없는 규칙은 탐색 코드에서 걸려 그날 꺼진다) → **8.5 기록**. proxy 판정은 사람 → `-prompt` 꼬리 |

**기록 `.md`를 넣은 절 (5개)** — 위치는 전부 `-prompt` 안, 코드 앞. 무게가 실리는 항목을 절마다
다르게 두었다.

| 절 | 파일 | 무게 | 이 절에서만 나오는 것 |
|---|---|---|---|
| 8.1 | `docs/decisions/precontact-explanation.md` | §고르지 않은 것 | 임계값을 **어디서 읽는가** — 프롬프트 금지 줄로는 적기 애매한 종류 |
| 8.3 | `docs/decisions/tree-size-selection.md` | §실험 과정 | 무엇을 어떤 순서로 돌렸는가가 곧 "고른 근거" |
| 8.4 | `docs/decisions/serving-preprocess.md` | §고른 것과 이유 | 센티널 대 Pipeline의 갈림길을 가른 것이 **이미 배포된 하류 리포트의 수** — 사정이 바뀌면 다시 연다 |
| 8.5 | `docs/decisions/importance-reporting.md` | §상황 + §하지 말아야 할 것 | 데이터의 성질(후보 경계 499 대 1)이 곧 판정 방법의 근거 |
| 8.6 | `policy/2026-07-31/decisions.md` | §하지 말아야 할 것 | 여섯 달에 한 번이라 **아무도 기억하지 못해서** 필요 · 서명이 붙은 한도 |

**넣지 않은 절 (1개) — 8.2.** 판단 축이 바뀐 뒤에도 결론이 같았다. 이 스캔은 sklearn 내부 계산을
심의에 보이려 한 번 되짚는 자리라 다음 절부터 대상이 사라지고, 여기서 정할 것이라고는 후보 생성
방식 하나인데 그것은 이미 `configs/split_scan.yaml`의 `candidates: neighbor_midpoints` 한 줄이
들고 있다. 계약 파일이 말하는 것을 `.md`로 한 번 더 적으면 갈리는 날 정본이 없어진다.
`-structure` 폴더 트리에 `docs/` 경로가 **없음을 확인**했다(§자리와 생략 규칙).

**축이 달라져 결론이 뒤집힌 절 — 8.6.** 이전 라운드는 "CI 검사를 새로 만들 것이 없다"로 끝났는데,
기록은 검사가 아니라 **의사결정 문서**라 판단이 달라졌다. `BUDGET` 세 값·`min_samples_leaf`·
`decimals`가 전부 "다음 사람이 성능을 보고 조용히 올릴 수 있는" 값이고 그 값에 다섯 직무의 서명이
붙어 있다. 임계값 대조 규칙은 여기서 다시 정하지 않고 **8.1 기록을 겨눈다**고만 적었다(같은 규칙을
두 문서에 각각 적으면 갈리는 날 정본이 없다 — 이전 라운드의 "8.1 게이트를 겨눈다" 논리를 계승).

### `-structure` 동기화 (part-4 ↔ part-3 파일 트리 일치)

- 8.1 트리에 `docs/decisions/precontact-explanation.md` 추가
- 8.3 트리에서 `Makefile`(삭제한 하네스의 산물) 제거, `docs/decisions/tree-size-selection.md` 추가
- 8.4 yaml 블록 뒤에 한 줄 — "yaml은 정책이 무엇인지만 말하고 왜 이 구성인지는 말하지 않는다"
- 8.5 트리에서 `tests/test_importance_report.py`(삭제한 pytest) 제거, `docs/decisions/importance-reporting.md` 추가
- 8.6 `policy/2026-07-31/` 아래 `decisions.md` 추가
- 8.2 트리는 **무변경** — `docs/` 없음이 정답

### 검증

- `grep -c "손잡이"` → notebook 0 · concept 0 · `grep -c "하네스로 굳"` → 0
  (부수 확인: `하네스`·`manifest`·`selection_gate`·`test_importance_report`·`Makefile`·`굳히` 전량 0)
- 코드 셀 12개 무변경(직렬화 전량 대조) · 셀 id 개명 0 · 삭제는 `-harness` 4개뿐
- 셀 59 → **55**. `binds_cells` 총집합 == 셀 id 55, 중복 0, 절 내 순서 == 노트북 순서
- `concept.json`은 `binds_cells` 4줄 삭제 + 손잡이 1단어 외 전 필드 무변경(직렬화 대조)
- 코드 셀 직전 markdown 리드인 12/12 (`**아래 셀** —`)
- `check_tuning_tables.py decision-trees` → 15값 ok / unmeasured 0
- `check_prose_citations.py` → 0건 · `check_deferral_ledger.py` → consistent ·
  `validate_concept.py` → 게이트 통과
- `sync-viz-assets.py` 실행 · `frontend/src/content/ml/decision-trees/` 미러 동기화(직렬화 동일)

### 확산 시 유의 (나머지 8챕터)

기록 `.md`의 재료는 **폐기하는 `-harness` 셀 안에 이미 들어 있다.** 새로 지어내지 말고 그 셀의
계약·게이트 서술에서 "무엇을 하면 안 되는가"를 뽑아 §5로 옮기는 것이 이 라운드의 실제 작업이었다.
그리고 이전 라운드에서 "하네스는 만들지 않는다"로 끝난 절은 **결론을 그대로 승계하지 말고 다시
판단해야 한다** — 축이 CI 검사에서 의사결정 기록으로 바뀌었기 때문에 8.6처럼 뒤집히는 절이 있고,
8.2처럼 그대로인 절도 있다. 갈림은 "이 결정이 이미 계약 파일에 실려 있는가"이며, 실려 있으면
`.md`를 만들지 않고 `-structure`에 `docs/` 경로도 두지 않는다.

## 개념부 용어 정리 라운드 — "하네스"·"손잡이" 폐기 (2026-08-01, `concept.json` 전용)

사용자 지시로 **"하네스"는 `.md` 작업·의사결정 기록**이라는 새 뜻만 갖는다. 옛 뜻(배포를 막는
자동 검사)으로 쓰인 개념부 문면에서 낱말을 걷어 냈다. 검사가 하는 일 자체는 참이므로 내용은
그대로 두고 호칭만 바꿨다. **"손잡이 돌리기" 비유도 폐기** — 학습자가 실제로 타이핑하는 이름
(`하이퍼파라미터`/`파라미터`)으로 바꿨다. sklearn 생성자 인자면 하이퍼파라미터, 직접 쓴 상수나
표시 인자면 파라미터라는 노트북 쪽 구분을 따랐다. 이번 라운드는 **`notebook.json`을 열지 않았다**
(동시 작업 중). 개념부에 실습부의 새 뜻(`.md` 기록)을 새로 설명하지도 않았다.

**교체 3건** — 전부 하네스. 손잡이·노브 0.

- 8.1 접기: 「**자동 검사**로 확인하고, 발견되면 하네스가 즉시 leakage로 반려합니다」 →
  「… 걸리면 그 자리에서 leakage로 반려합니다」. 바로 앞의 굵은 **자동 검사**가 이미 주어라
  중복을 없애는 쪽으로 풀었다.
- 8.6 「하네스는 `export_text` hash, allowed feature, …를 구조화 필드로 검사합니다」 →
  「**배포 게이트는** …」. 검사 항목 목록·판정 규칙·서명 문장은 한 글자도 바꾸지 않았다.
- 8.6 한 줄 정리 말미 「…모니터링·하네스를 통과해야 합니다」 → 「…모니터링·**배포 게이트**를」로
  8.6 본문과 호칭을 맞췄다.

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
| 8.2 | 위임 대상 `configs/split_scan.yaml`의 `candidates: neighbor_midpoints` | `-structure` 트리에 `configs/`가 **아예 없다**(`src/`·`reports/`뿐). "계약 파일이 이미 든다"는 사유가 성립하지 않음 | 실제로 규칙을 들고 있는 **코드 한 줄**(`cutoffs = (balance[:-1] + balance[1:]) / 2.0`, 후보 11개)로 사유를 옮김 — 기록을 만들지 않는다는 결론은 유지 |
| 8.6 | 실험 과정 3 "`tree_.threshold`의 `[0.5, 30.5]`와 **대조**" | 이 절 code 셀 둘 다 `tree_.threshold`를 건드리지 않음(`n_node_samples`·`children_left`만) | `[0.5, 30.5]` 자체는 실측 재현됨(내부 노드 threshold). **대조가 셀 안에 없다**는 사실을 적고, 프롬프트가 요구한 확인 코드는 "만들 것"으로 분리 |

`check_record_facts.py decision-trees` 잔여 항목은 전부 **참**이다 — `40`은 "전체가 3%여도 한
채널만 40%면"이라는 **가정 예시**이고, `8.5`는 `ml-06-05-global-local`의
`for idx in X_test.index[:2]`를 가리키는 상호참조다(실재 확인).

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

사용자 지시에 따라 8장의 `-prompt` 6개를 실제 사용자가 AI에 입력하는 짧은 요청으로 바꾸고,
각 요청 아래에 코딩 에이전트가 읽는 `.md`형 하네스를 분리했다. 프롬프트는 인용문이 아닌 일반
문단이며 `<span data-color="primary">**prompt &gt;**</span>` 표지만 색을 적용했다. 하네스는
절마다 `## 상황`·`## 계약`·`## 요구`·`## 금지` 네 섹션으로 통일했고, 기존의 회고성
`작업 기록`·`실험 과정`·후보 선택 서술은 삭제했다.

- `-reading` 6개는 서술형 개조식으로 압축하고, 실제 코드 한 줄은 `python`, 실제 출력은 `text`
  코드 영역으로 분리했다. 트리 분기·불순도 동률·교차검증·결측 처리·중요도 해석·정책 예산의
  위험과 한계는 유지했다.
- `-tuning` 1개는 첫 실행을 출발점으로 두고 `**조정할 코드**` → 실측 3설정 표 →
  `**변화**`·`**대가**`·`**결정**` 순서로 재구성했다. 기존 수치와 채택 판단은 바꾸지 않았다.
- 코드 셀 12개 전체 JSON, 셀 id와 순서, `static_output`은 백업 대비 동일하다.

검증 결과 JSON 파싱, 셀 id·순서/코드 셀 직렬화 대조, 프롬프트 표지·하네스 4섹션,
읽는 법의 코드·출력 원문 대조를 통과했다. `check_prose_citations.py`의 현재 미해결 항목은 8장 0건이다.
`check_tuning_tables.py`는 저장소가 지정한 `tools/viz/.venv/bin/python`이 없어 재실행하지 못했지만,
표 숫자와 재현 스크립트의 대응은 유지했다. 이번 작업 범위가 원본 6파일로 제한되어 프런트 미러
동기화와 브라우저 렌더 확인은 통합 단계에 남겼다. 하네스 파일명은 실제 경로라고 주장하지 않는
복사 가능한 예시 이름으로 두었다.

### 후속 범위 보정 — 삭제된 작업 기록 참조 정리

프롬프트 속 `.md`는 복사용 task spec이며 저장 위치가 정해진 실제 파일이 아니다. 따라서
`-structure`에 남아 있던 옛 decision-record 참조 4곳을 삭제하고 폴더 트리 연결선만 바로잡았다.
전처리 yaml의 이유를 보완한다는 문장은 물리 경로 없이 **아래 하네스**를 가리키도록 바꿨다.
결과적으로 8장 `notebook.json`의 `작업 기록`·`docs/decisions/`·`tasks/`는 모두 0건이다.

## 2026-08-01 critic 1차 FAIL 보정 — 재현 계약 복원

앞 라운드에서 “위험과 한계를 유지했다”고 적은 범위는 출력 해석에 한정됐어야 했다. 이를
하네스의 **재현 계약까지 보존했다는 뜻으로 넓혀 기록한 것은 과도했다.** 8.1 하네스를 압축하면서
규칙 산출물 `rules.txt`와 요청별 로그의 `model_version` 필드가 빠져, 어느 규칙·모델 버전으로
경로 문장을 만들었는지 다시 묶을 수 없게 되었기 때문이다.

이번 보정에서는 `rules.txt`와 요청별 경로 로그를 같은 `model_version`에 묶는 계약, 로그 한 줄마다
`model_version`을 적는 요구를 복원했다. 자연어 프롬프트·읽는 법·튜닝·코드·출력은 바꾸지 않았다.


## 2026-08-03 개선 라운드 — 활용 절 재작성 (`ssenbai-refine`)

- 마지막 활용 절 제목의 "심의"(review 기계번역)를 걷어내고 `실전 사례 — ` 접두로 통일했습니다. `curriculum.json` sub_topic·요약, 시각자료 `index.json` title/label, 실습 셀 문면까지 함께 맞췄습니다.
- 본문을 "영어 용어 나열식 체크리스트"에서 **사례 장면 + 인과 서술**로 다시 썼습니다. `어디에 쓰이나요?/TL;DR` 훅 틀은 이 절에 한해 해제하고 상황 서술로 교체했습니다.
- 영어 용어는 처음 나올 때 한국어로 밝히는 규칙을 적용했습니다.
- **개선↔검증 루프에서 baseline 자체의 결함이 다수 드러났습니다** — 자세한 내역은 각 절 항목 참조.
- 회귀 게이트를 `_workspace/refine/ml-review-sections/checks/`에 두었습니다. 다음 저작자는 편집 전후로 실행하세요.

### 이 절에서 확인된 것
- **`readability-budget-gauges` 자산이 실습 셀에 대해 낡아 있었습니다.** 자산은 "실제 정책 트리에서 온 값"이라며 `깊이 1 / 잎 2`를 그렸는데 셀은 개편 뒤 `깊이 2 / 잎 3`을 출력했습니다. 예산 분모가 같아 학습자는 같은 트리로 읽을 수밖에 없었습니다. 자산을 셀 실측 3항목으로 재작성·재렌더하고 `index.json` alt도 갱신했습니다. **소스 docstring에 셀 동기 지시를 적어 두었으니 셀이 바뀌면 자산도 다시 렌더하세요.**
- 그림 아래 caption만 옛 4항목으로 남아 있었습니다. 게이트가 `caption` 필드를 수집하지 않아 46개 앵커가 전부 통과했습니다 — **게이트는 `caption`을 반드시 포함해야 합니다.**
- 마무리 패키지가 "관문마다 증거를 묶는다"고 선언하면서 **모니터링 증거가 목록에 없었습니다.** 배분 주장을 걷어내고 항목을 채웠습니다.
- 직무 라벨·관문 이름이 화면과 달랐습니다(`현업`·`법무·윤리` → 화면은 `사업`·`데이터`·`법무`·`안전`·`운영`).
