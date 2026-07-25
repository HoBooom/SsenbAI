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
- 12.6 실습1은 UCI 실제 행의 RFM 열 projection 14행(축약 slice — 전체 고객 RFM 아님). 실습2는 전체 정제 RFM 5,878명에서 `sample(15, random_state=12)`로 뽑은 실제 파생 15행(코드에는 그 15행이 하드코딩됨 — pandas 실행 불요).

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

렌더 소스는 `visualizations/src/{id}.py`(공용 헬퍼 `clusterviz.py` 사용, DESIGN.md 팔레트·프레임 내 한글 금지·다중 상태 1280×720 고정). 파이프라인/게이트는 matplotlib을 실행하지 않고 파일 실재·확장자·참조 정합만 검증.

## v2 표준 개선 기록 (2026-07-24)

DESIGN.md v2 기준으로 레슨을 재정비했다: 12장 정본의 `주경로와 심화` 콜아웃 1개(12.4 DBSCAN·HDBSCAN)를 concept.json 대응 섹션 상단에 이식하고 Flow 번호 참조를 소제목 이름 참조로 바꿨으며, HDBSCAN 내부 이론 소제목 3개(밀도 적분·min_cluster_size 분리·membership strength)에 `(심화)` 접두를 달았고, frames 30종 91장을 v2 팔레트(ink #37352f·primary #2a6fdb·orange #e07b16 계열)로 전량 재렌더했다. 이 레슨은 인터랙티브 HTML 없이 frames 전용이며 외부 참조 0건·영문 전용 프레임·결정론 렌더를 확인했다(content_version 2).
