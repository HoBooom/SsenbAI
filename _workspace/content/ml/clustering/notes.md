# ml.clustering — 저작 노트 (12장 군집 모델)

정본 자료: `/Users/hobongs/Desktop/ssenbai_학습자료/기계학습/chapters/12_군집_모델/` (읽기 전용).
6절, 절당 실습 2개(총 12셀), 절당 시각자료 설계 5개(총 30개). 단일 구성(`variants.easy`).

## 데이터 카드 (자료 라이선스 결정 인용)

### UCI Online Retail II
- 출처: https://archive.ics.uci.edu/dataset/502/online+retail+ii · DOI 10.24432/C5CG6D · **CC BY 4.0**.
- 규모/기간: 1,067,371 거래 행, 2009-12-01 07:45 ~ 2011-12-09 12:50, Excel 두 시트.
- 통화: `Price`는 sterling(GBP) 단가. `monetary_gbp = Quantity × Price`, 통화 변환 없음.
- 정제(독립 계수, 겹침 있어 단순 합산 금지): 취소 prefix `C` 19,494행 · `Quantity<=0` 22,950행 · `Price<=0` 6,207행 · `Customer ID` 결측 243,007행.
- 통과 양수 구매 805,549행 · 고유 invoice 36,969 · RFM 고객 5,878명.
- 기준일: 마지막 유효 거래일(2011-12-09) 다음 날 **2011-12-10** 고정. 실행일 오늘 날짜 미사용.
- 12.6 실습1은 UCI 실제 행의 RFM 열 projection 14행(축약 slice — 전체 고객 RFM 아님)을 `data/online_retail_projection_14.csv`에서 읽음. 실습2는 전체 정제 RFM 5,878명에서 `sample(15, random_state=12)`로 뽑은 실제 파생 15행을 `data/online_retail_rfm_sample_15.csv`에서 읽음.

### Palmer Penguins
- 출처: https://allisonhorst.github.io/palmerpenguins/ · **CC0**.
- 규모: 344행, 세 종, 수치 4개가 모두 결측인 행 2개.
- **사용 경계: `species`는 군집 학습 입력에 넣지 않음.** 실습1·실습2는 네 수치 측정값만 fit하고 species는 post-hoc audit(ARI)에만 사용. 종별 4행씩 균형 12행 표본의 ARI 1.0은 표본 관찰이며 전체 성능·예측력·인과 아님.

## 실측 재현 (하드 규칙)
- 인터프리터: `/Users/hobongs/Desktop/SsenbAI/tools/viz/.venv/bin/python` (numpy 2.5.1 · pandas 3.0.3 · scikit-learn 1.9.0 · xgboost 3.3.0).
- 각 실습은 자기완결(연속 상태 없음). 셀 코드를 그대로 실행해 stdout 실측 → `static_output`으로 문자 단위 채택.
- KMeans: `n_init`·`random_state`·`algorithm="lloyd"` 고정. GMM: `n_init=10`·`random_state=12`·`reg_covar=1e-4`. DBSCAN: 고정 행 순서·`eps`·`min_samples=3|5`·`algorithm="brute"`·`n_jobs=1`. HDBSCAN(`from sklearn.cluster import HDBSCAN`): `min_cluster_size=10`·`min_samples=5`·`cluster_selection_method="eom"`.
- 재현 스크립트: 12개 셀 코드 각각을 위 인터프리터로 실행(경고·stderr 0 확인).

## 자료 대비 보정

### 실측-vs-자료 (버전 차이 포함)
- 자료 명시 런타임: py3.13.5 / np2.2.6 / pd2.3.2 / sk1.6.1. 실측 런타임: np2.5.1 / pd3.0.3 / sk1.9.0.
- **12개 셀 전부 자료 `static_output`과 문자 단위 일치, 경고/stderr 0.** 버전 상승에도 결정론 출력 불변 → 본문 수치 보정 불필요(0건).

### 블록 계약 보정
- `full_solution`은 자료 코드 그대로(코드펜스 직후의 장식용 선행 빈 줄만 정규화 — 내용 불변).
- 슬롯 answer는 자료의 slot 의도(s1~s4)를 실제 유니크 substring으로 확정. 인라인 blocks==slot answers·앵커 유일(count==1)·문서 순서 자동 검증 통과.
- 보정 1건: `ml-12-06-retail-clean-rfm`의 s4 후보 `current["money"] += quantity * price`의 들여쓰기를 8→4칸으로 맞춰 `full_solution`과 일치(경계만 조정, 내용 불변).

### stack 매핑 (하드 규칙: sklearn>xgboost>pandas>numpy>python)
자료의 결합 표기(`python3, numpy, scikit-learn` 등)를 학습 대상 최상위 라이브러리 단일 값으로 축약.

| cell id | 자료 stack | 채택 stack | 자료 role | 채택 role |
|---|---|---|---|---|
| ml-12-01-palmer-unlabeled-audit | python3,numpy,sklearn | sklearn | concept-observation | practice |
| ml-12-01-label-permutation | python3,numpy,sklearn | sklearn | invariance-harness | practice |
| ml-12-02-manual-kmeans | python3,numpy | **numpy** | algorithm-observation | **scratch** |
| ml-12-02-palmer-scaling | python3,numpy,sklearn | sklearn | scale-contract | practice |
| ml-12-03-manual-em | python3,numpy | **numpy** | algorithm-observation | **scratch** |
| ml-12-03-sklearn-gmm | python3,numpy,sklearn | sklearn | api-contract | practice |
| ml-12-04-dbscan-density | python3,numpy,sklearn | sklearn | density-observation | practice |
| ml-12-04-hdbscan-hierarchy | python3,numpy,sklearn | sklearn | api-contract | practice |
| ml-12-05-kmeans-stability | python3,numpy,sklearn | sklearn | stability-harness | practice |
| ml-12-05-eps-stability | python3,numpy,sklearn | sklearn | parameter-review | practice |
| ml-12-06-retail-clean-rfm | python3 | **python** | data-contract | practice |
| ml-12-06-profile-action-contract | python3,numpy,sklearn | sklearn | end-to-end-harness | practice |

role 매핑 근거: 자료의 role 명칭은 schema enum(practice|scratch)이 아니므로 ml-track §7 기준으로 매핑 — numpy 수동 메커니즘 노출 셀(manual K-means 한 iteration, manual EM E/M step)만 `scratch`(원리 노출, sklearn 재현 아님), 라이브러리·파이프라인 셀은 `practice`.

## 판단 지점 (사람 검수 인계)
1. **`reveal_on_complete = true` (전 셀).** 리더 스펙(ml-authoring-spec-v2 · 태스크 §3)의 "자료 값 그대로(자료가 true면 true)"를 최우선 정본으로 따름. 단, ml-track.md v2 헤더(§2)와 content-schema §4.2 단일구성 관례는 `false`를 명시 → **충돌**. 최신 리더 결정 우선 원칙으로 true 채택. 최종 값은 검수자 확정 요망.
2. **활용 상태 선언(12.1)**은 자료 README "사용 상태"(2026 활발·조건 명시)를 근거로 서술. ml-track §3의 "저작 시 WebSearch 최신 근거 확인"은 자료 밖 창작 금지 정책과 상충하므로 자료 정본을 인용(별도 WebSearch 미수행). 검수 시 최신성 확인 가능.
3. **"실제 사용 흐름" 4단계 카드**는 자료가 전 절에 반복 배치한 고정 학습 장치이나, 6회 동일 반복을 피해 12.1에만 표로 수록. Flow·실습·설계안 계수에는 영향 없음(해당 4단계는 Flow 번호 밖 장치).
4. **시각자료 결정론**: 설계안이 "schema만/정성 곡선만"이라 명시한 자료(contract map · success-criteria · profile-action · likelihood-complexity · k-candidate-board · parameter-map · gate machine · gmm-hdbscan-schema)는 허위 후보 점수·uplift를 만들지 않음. 실데이터 산점도·표는 실측값만 사용.
5. **해석 안전 계약**을 본문 전반에 반영: cluster label 0/1/2에 크기·가치·순서 없음, noise `-1`은 오류·저가치 아님, 자동 가치명(VIP/이탈/충성) 금지, `production_approval=false`·holdout 필수·human_review_fixture≠human_reviewed.

## viz 렌더 대장 (설계안 ↔ 렌더 id, 전량 frames · 1280×720 webp · ASCII 프레임)
| 절 | 설계안 | viz id | states |
|---|---|---|---|
| 12.1 | V12-1-1 | labeled-vs-unlabeled-contract | campaign, inventory |
| 12.1 | V12-1-2 | scaling-distance-ellipse | raw, standardized |
| 12.1 | V12-1-3 | success-criteria-layers | intrinsic, stability, holdout, action |
| 12.1 | V12-1-4 | label-permutation-partition | run-A, run-B |
| 12.1 | V12-1-5 | profile-to-action-evidence | profile, eligibility, holdout, outcome |
| 12.2 | V12-2-1 | assignment-update-cycle | iter0, iter1, iter2 |
| 12.2 | V12-2-2 | voronoi-boundary | point-1, point-2, point-3 |
| 12.2 | V12-2-3 | init-random-vs-kmeanspp | random, kmeanspp |
| 12.2 | V12-2-4 | raw-vs-standardized-partition | raw, standardized |
| 12.2 | V12-2-5 | full-vs-minibatch-path | step1, step2, step3 |
| 12.3 | V12-3-1 | hard-boundary-vs-soft-band | x1, x2, x3 |
| 12.3 | V12-3-2 | density-to-responsibility | x1, x2, x3 |
| 12.3 | V12-3-3 | covariance-four-shapes | full, tied, diag, spherical |
| 12.3 | V12-3-4 | likelihood-complexity-review | k2, k3, k4 |
| 12.3 | V12-3-5 | responsibility-vs-density | in-range, boundary, far-out |
| 12.4 | V12-4-1 | core-border-noise-radius | core, border, noise |
| 12.4 | V12-4-2 | eps-fragment-vs-merge | small, review, large |
| 12.4 | V12-4-3 | metric-neighborhood-shape | euclidean, manhattan |
| 12.4 | V12-4-4 | density-tree-persistence | high-cut, mid-cut, low-cut |
| 12.4 | V12-4-5 | gmm-vs-hdbscan-schema | clustered, boundary, noise |
| 12.5 | V12-5-1 | parameter-to-partition-map | k, eps, seed, window |
| 12.5 | V12-5-2 | k-candidate-evidence-board | k2, k3, k4 |
| 12.5 | V12-5-3 | kdistance-knee-eps-plateau | eps012, eps025, eps045 |
| 12.5 | V12-5-4 | seed-subsample-stability-matrix | seed-matrix, subsample-match |
| 12.5 | V12-5-5 | stability-to-action-gate | data-gate, seed-gate, time-gate, action-gate |
| 12.6 | V12-6-1 | transaction-to-customer-lineage | cancel, quantity, price, id-missing |
| 12.6 | V12-6-2 | cancel-return-missing-tree | purchase, return-audit, unidentified, invalid-price |
| 12.6 | V12-6-3 | rfm-calculation-receipt | recency, frequency, monetary |
| 12.6 | V12-6-4 | raw-label-to-neutral-registry | p-9cf78ad3, p-f037864d, p-fb6189f8 |
| 12.6 | V12-6-5 | profile-review-holdout-monitoring | profile, review, holdout, monitoring |

렌더 소스는 `visualizations/src/{id}.py`(공용 헬퍼 `clusterviz.py` 사용, DESIGN.md 팔레트·한국어 기본·다중 상태 1280×720 고정)입니다. `VIZ_LANG=en`을 지정하면 생성 소스에 보존한 영어 원문을 재생성할 수 있습니다. 파이프라인/게이트는 matplotlib을 실행하지 않고 파일 실재·확장자·참조 정합만 검증합니다.

## v2 표준 개선 기록 (2026-07-24)

DESIGN.md v2 기준으로 레슨을 재정비했다: 12장 정본의 `주경로와 심화` 콜아웃 1개(12.4 DBSCAN·HDBSCAN)를 concept.json 대응 섹션 상단에 이식하고 Flow 번호 참조를 소제목 이름 참조로 바꿨으며, HDBSCAN 내부 이론 소제목 3개(밀도 적분·min_cluster_size 분리·membership strength)에 `(심화)` 접두를 달았고, frames 30종 91장을 v2 팔레트(ink #37352f·primary #2a6fdb·orange #e07b16 계열)로 전량 재렌더했다. 이 레슨은 인터랙티브 HTML 없이 frames 전용이며 외부 참조 0건·영문 전용 프레임·결정론 렌더를 확인했다(content_version 2).

## 2026-08-02 고도화 — 절 압축·코드 이해·DESIGN v3.1 이관

- 6절의 difficulty scan은 공통으로 `5 visuals + 2 cells = 10분`의 고정비가 있으므로, main-flow prose를 약 3,000자 이하로 줄이고 두 번째 예·운영 edge case만 제목이 구체적인 collapse 1개로 옮겼습니다. 접기를 열지 않아도 각 절의 핵심 판단과 오른쪽 실습 연결이 완결됩니다.
- 12 code cell의 객체(`id`, `learning_objective`, `intentional_error`, `implementations` 전체)는 변경하지 않고, 절마다 situation→approach→structure→prompt+harness→code→bridge→code→reading→pitfalls 마크다운을 배치했습니다. `binds_cells`는 이 학습 순서와 일치합니다.
- 30개 `frames` 등록은 상태 ID·순서·fixture·구조적 도식을 보존한 self-contained `interactive` 자산입니다. 2026-08-02 critic 보완에서 91개 핵심 WebP의 제목·노드·게이트·계산·판단 라벨을 한국어로 재렌더했습니다. 영어 원문은 `VIZ_LANG=en`으로 재생성할 수 있고 `data-en`·`*_en`·source별 `.v2-frames.py.bak`에도 보존했습니다.
- 표현 선택: 기존 raster를 임의의 공통 도식으로 바꾸지 않고 Path A 상태 비교 shell을 씌웠습니다. learner decision은 “같은 fixture에서 상태를 바꿨을 때 무엇이 변하며, 그 변화가 자동 승인으로 이어지지 않는 이유를 말할 수 있는가”입니다. 숫자 계산이 있는 18개 자산은 centroid·inertia·거리·책임도·공분산 모수 수·지지 불균형·AIC/BIC 최소 후보·노이즈 수·eps 평탄대·ARI·행 수·RFM 합계처럼 화면 값의 정의로 돌아가는 fixture/claim을 선언했고, 나머지 12개는 `diagram`으로 선언했습니다.
- 절별 storyboard는 기존 5개 시각자료 순서를 유지합니다. 12.1 계약→스케일→성공 기준→번호 불변→행동, 12.2 할당→경계→초기화→스케일→미니배치, 12.3 소속도→계산→공분산→복잡도→밀도, 12.4 core/noise→ε→metric→계층→출력 계약, 12.5 통제 축→k→ε→안정성→행동 게이트, 12.6 계보→감사 분기→RFM→중립 registry→심의 순서입니다.
- 데이터·안전 경계는 유지했습니다: Palmer `species` post-hoc only, Online Retail II 출처·라이선스·규모·정제 계수·실제 행 경계, label 비서열, noise≠오류/저가치, `human_review_fixture != human_reviewed`, `production_approval=false`입니다.
- 출처 없는 현재성 주장은 제거했습니다. 12.1은 이 장에서 네 알고리즘을 탐색·프로필링 후보로 다룬다는 범위 한정 설명으로 바꿨습니다.
- 검증: Anaconda Python으로 `tools/viz/mathcheck.py .../visualizations` 30/30 exit 0를 확인했습니다. 91/91 내장 payload는 현재 WebP와 byte 단위로 일치하고, 한국어 재렌더 프레임은 이전 영문 WebP와 SHA-256 91/91이 다릅니다. 같은 렌더 명령을 두 번 실행한 121개 파일(91 WebP+30 HTML)의 SHA-256 목록은 완전히 일치했습니다. OCR은 91/91에서 한글을 인식했고 대체 글리프 신호는 0건이었습니다. 브라우저 QA는 1024px·280px에서 60개 페이지 조합·182개 상태 전환을 검사해 수평 오버플로 0건, 최대 문서 높이 789px, 로컬 페이지 warning/error 0건을 확인했습니다.

## 2026-08-02 후속 개선 — 현업 질문 서사와 typed cell outputs

- 후속 브리프가 위 라운드의 “코드 payload 유지”를 덮어쓰므로 셀 ID·학습 목표·stack/role·실데이터 경계는 보존하고, 12개 `full_solution`에 판단 이유를 설명하는 한국어 흐름 주석 2~5개를 넣었습니다. 절마다 한 셀에는 matplotlib 판단 그림을 추가했습니다.
- 여섯 절은 업무 질문에서 시작해 정답 라벨이 없을 때의 성공 기준을 먼저 정하고, 스케일/알고리즘 가정 → seed·부분표본·파라미터 안정성 → 사람 심의·홀드아웃 순서로 인과를 잇습니다. 12.1의 깊이 1 collapse는 장의 목적과 6절 순서, 알고리즘보다 기준이 먼저이고 행동 승인이 마지막이어야 하는 이유를 설명합니다. 접기를 열지 않은 본문도 같은 결론에 도달합니다.
- 분량 실측(`main chars/600 + 5 visuals + 2 cells×2.5`):

| 절 | main chars | collapse chars | 예상 시간 |
|---|---:|---:|---:|
| 12.1 | 2,741 | 521 | 14.57분 |
| 12.2 | 2,928 | 163 | 14.88분 |
| 12.3 | 2,789 | 147 | 14.65분 |
| 12.4 | 2,976 | 162 | 14.96분 |
| 12.5 | 2,904 | 144 | 14.84분 |
| 12.6 | 2,710 | 187 | 14.52분 |

### 셀 출력 설계와 재현

- difficulty scan: 표만으로 할당 결과는 읽을 수 있지만 중심 이동·책임도 교차·ε 이웃·seed 쌍 안정성·RFM 프로필 위치는 원인을 찾기 어렵습니다. 따라서 12셀 모두 measured `stream+table`을 주고 절당 1개, 총 6셀에만 실제 판단용 image를 배치했습니다.
- representation: 군집·중심·RFM 위치는 scatter, responsibility는 line, seed 안정성은 heatmap을 사용했습니다. 그림은 cell output이므로 브랜드 SVG가 아니라 셀 코드와 같은 matplotlib 래스터를 보존했습니다.
- storyboard: Palmer 분할 → 중심 이동 → responsibility 교차 → core/noise 이웃 → seed ARI 행렬 → 중립 RFM 분포 순서입니다. 각 그림은 해당 절의 첫 판단을 보여 주고 다음 표가 수치·승인 경계를 완성합니다.
- decision after observation: 학습자는 species 누수 없이 분할됐는지, 중심이 왜 이동했는지, 어느 점이 경계인지, noise가 왜 생겼는지, 가장 약한 seed 쌍이 무엇인지, 중립 profile이 실제 RFM 어디에 놓였는지를 판단할 수 있습니다. 어떤 그림도 가치 순서나 production 승인을 말하지 않습니다.
- typed output 합계는 `stream 12 · table 12 · image 6`입니다. 이미지 6개는 모두 864×504 WebP이며 JSON 선언 크기와 실제 픽셀이 일치합니다. `static_output`의 비그림 줄은 실제 stdout과 문자 단위로 일치하고, 그림 셀은 마지막에 `[matplotlib figure] …` 대체 문장을 가집니다.
- 재현 source는 `outputs/src/{cell_id}.py`이며 `matplotlib.use("Agg")`, 고정 fixture/seed, `figsize=(7.2, 4.2)`, `dpi=120`, 흰 facecolor, `bbox_inches="tight"` 미사용을 지킵니다. 재현 명령은 다음과 같습니다.

```bash
for src in _workspace/content/ml/clustering/outputs/src/ml-12-{01-palmer-unlabeled-audit,02-manual-kmeans,03-manual-em,04-dbscan-density,05-kmeans-stability,06-profile-action-contract}.py; do
  MPLCONFIGDIR=/tmp/ssenbai-mpl-cache LOKY_MAX_CPU_COUNT=1 /Users/hobongs/Desktop/SsenbAI/tools/viz/.venv/bin/python "$src"
done
```

- 위 명령을 연속 두 번 실행해 6/6 WebP SHA-256 byte 동일을 확인했습니다. 12개 `full_solution`은 같은 인터프리터에서 `MPLBACKEND=Agg`, `LOKY_MAX_CPU_COUNT=1`, Agg `show()` 경고만 억제해 실행했고 12/12 exit 0, stdout 일치, stderr 0이었습니다.
- 블록 계약은 전 셀에서 `block_split.blocks == slots[].answer`, 각 answer의 `full_solution` 내 유일성 1, 문서 순서를 통과했습니다. 54개 notebook ID와 6절 `binds_cells` 합집합도 1:1로 일치합니다.
- prompt는 절별 1개만 실제 반말 요청으로 썼고, 바로 아래 forward-looking `.md` 하네스 1개를 붙였습니다. `작업 기록`·`실험 과정`은 0건이며 bridge는 모든 데이터 교체를 명시합니다.

### 보호 계약 재확인

- Palmer `species`는 fit 입력에 들어가지 않고 post-hoc audit에만 쓰며, ARI 1.0은 균형 12행 표본 관찰로만 설명합니다.
- Online Retail II의 CC BY 4.0·1,067,371행·독립 정제 계수·805,549 유효 행·36,969 invoice·5,878명·GBP·2011-12-10 기준일·14행 projection·실제 파생 15행 경계를 그대로 유지합니다.
- cluster ID는 비서열이고 noise `-1`은 오류·저가치가 아닙니다. `human_review_fixture=True`와 실제 사람 검토를 구분하며 `production_approval=False`, holdout 필수, 자동 가치 이름 금지를 유지합니다.
- 기존 concept.json과 30개 HTML 시각자료·index는 이 후속 라운드에서 수정하지 않았습니다.

## 2026-08-02 후속 개선 — 커밋 CSV 로딩과 head(5)

- 12개 `full_solution`의 관측 행은 모두 저장소 상대경로 `data/*.csv`에서 `csv.DictReader`로 읽습니다. 모델 호출 전에 필수 열·행 수·dtype 변환·결측·비유한값을 검사합니다. 중심 초기값·`eps`·component 수·seed·부분표본 mask는 데이터가 아닌 알고리즘 상수로 코드에 유지했습니다.
- 실제/파생 데이터는 `palmer_penguins_12.csv`(12행, Palmer 실제 행), `online_retail_projection_14.csv`(14행, UCI 실제 거래 projection), `online_retail_rfm_sample_15.csv`(15행, 전체 RFM의 seed 12 실제 파생 표본)입니다.
- 교육용 합성 fixture는 `label_permutation_points_9.csv`(9행), `kmeans_iteration_points_6.csv`(6행), `manual_em_points_7.csv`(7행), `gmm_overlap_points_60.csv`(60행, seed 12), `dbscan_points_12.csv`(12행), `density_points_63.csv`(63행, seed 12), `kmeans_stability_points_90.csv`(90행, seed 12)입니다. 마지막 세 종의 seed 기반 행은 이전 난수 생성결과를 순서·정밀도 그대로 CSV에 고정했습니다.
- 6개 `-situation`의 데이터 상황 표 바로 뒤에 두 셀의 실제 입력 head(5)를 각각 추가했습니다. 표의 열 이름·단위·값은 CSV와 문자 단위로 일치하며, Online Retail `customer_id`는 CSV 빈 문자열 `""` 2건만 결측으로 허용합니다.
- 실행 결과: 지정 venv로 12/12 `full_solution` exit 0, `static_output` 비그림 stdout 문자 일치, stderr 0입니다. 6개 `outputs/src/*.py`도 같은 CSV를 읽어 864×504 WebP를 재생성했고, 이전 이미지 SHA-256 6/6 보존·연속 실행 SHA-256 6/6 일치를 확인했습니다.
- 셀 ID·학습 목표·`static_output`·typed `outputs[]`·스택/역할·안전 판정은 보존했습니다. 데이터 생성을 묻던 `ml-12-03-sklearn-gmm` s1만 CSV 행→`X` 변환 블록으로 교체했고, 전체 슬롯 answer는 각 `full_solution`에서 1회·`block_split.blocks == slots[].answer`·문서 순서를 통과했습니다.
- critic 후속 보완: `ml-12-06-retail-clean-rfm`은 `float()` 변환 후 `unit_price_gbp`에 `isfinite`를 적용해 `nan`·`inf`·`-inf`를 결함 계수 전에 거부합니다. 12개 셀×6종 음성 주입 72/72건이 non-zero exit로 fail-closed하는 것을 실행 확인했습니다.


## 2026-08-03 개선 라운드 — 활용 절 재작성 (`ssenbai-refine`)

- 마지막 활용 절 제목의 "심의"(review 기계번역)를 걷어내고 `실전 사례 — ` 접두로 통일했습니다. `curriculum.json` sub_topic·요약, 시각자료 `index.json` title/label, 실습 셀 문면까지 함께 맞췄습니다.
- 본문을 "영어 용어 나열식 체크리스트"에서 **사례 장면 + 인과 서술**로 다시 썼습니다. `어디에 쓰이나요?/TL;DR` 훅 틀은 이 절에 한해 해제하고 상황 서술로 교체했습니다.
- 영어 용어는 처음 나올 때 한국어로 밝히는 규칙을 적용했습니다.
- **개선↔검증 루프에서 baseline 자체의 결함이 다수 드러났습니다** — 자세한 내역은 각 절 항목 참조.
- 회귀 게이트를 `_workspace/refine/ml-review-sections/checks/`에 두었습니다. 다음 저작자는 편집 전후로 실행하세요.

### 이 절에서 확인된 것
- "매출에 더하면 반품이 잦은 고객이 금액 상위로 올라온다"는 인과가 **이 데이터의 부호와 반대**였습니다. 취소 line은 수량이 음수라 더하면 금액이 내려갑니다. CSV로 검산해 다시 세웠습니다.
- 레슨 제목의 `세그먼트 심의`도 `세그먼트 판단`으로 바꿨습니다(`lesson.json`·`curriculum.json` 동기화).
- 겹침의 크기를 산술로 드러낸 블록(`네 수를 그냥 더하면 291,658행이지만 실제로 빠지는 행은 261,822행`)이 이번 라운드 최대 성과로 평가됐습니다. 되돌리지 마세요.
