# notes — ml.model-studio (7장 kNN·Naive Bayes·SVM 모델 스튜디오)

정본 자료: `ssenbai_학습자료/기계학습/chapters/07_kNN_Naive_Bayes_SVM_모델_스튜디오/`
(README + 01~06 절, 읽기 전용). v2 단일 구성(variants.easy)·훅 `어디에 쓰이나요?`·viz 전량 렌더·assessment 제외.

## 데이터 카드 (자료 라이선스 결정 인용)

### UCI Breast Cancer Wisconsin (Diagnostic) — WDBC
- 출처: <https://archive.ics.uci.edu/dataset/17/breast-cancer-wisconsin-diagnostic>, DOI 10.24432/C5DW2B
- 라이선스: CC BY 4.0. 규모 569행·30 실수 특징·결측 없음.
- 실행: scikit-learn `load_breast_cancer` 오프라인 복사본(네트워크 미사용).
- 한계(자료 인용): 1995년 기증 세침흡인 영상 특징. **알고리즘 교육용이며 진단·치료·최신 임상 일반화에 사용하지 않음.** ID는 feature 아님. 본문 전 절에 비진단 문구를 유지.
- Attribution: Wolberg, W., Mangasarian, O., Street, N., & Street, W. (1993). *Breast Cancer Wisconsin (Diagnostic)* [Dataset]. UCI ML Repository.

### UCI SMS Spam Collection
- 출처: <https://archive.ics.uci.edu/dataset/228/sms+spam+collection>, DOI 10.24432/C5CC84
- 라이선스: CC BY 4.0. 규모 5,574 라벨 메시지.
- 최소 추출(자료 결정): 숫자·URL·placeholder 없고 100자 이하인 실제 행 16개만 셀에 내장(spam 8 / ham 8). 원본 corpus·전화번호·URL·긴 개인 대화 미복제. 8/8 균형은 원본 클래스 비율을 대표하지 않으며 **corpus 성능 주장 금지**(실습 2 accuracy 0.750은 4개 test 메시지 실행값).
- Attribution: Almeida, T. & Hidalgo, J. (2011). *SMS Spam Collection* [Dataset]. UCI ML Repository.

## 「코드로 이해하기」 전면 고도화 (2026-07-31)

### 형태

18셀(code 12 · markdown 6) → **48셀(code 12 · markdown 36)**. 절마다 7파트 그룹으로 재편했다.

```
상황(기존 -intro id 유지) → 왜 이 접근 → 구조 → 코드① → bridge → 코드② → 프롬프트·실수 → 하네스화
```

- **기존 셀 id 0개 변경·삭제.** 기존 markdown 6개(`nb-*-intro`)는 삭제하지 않고 **상황 셀로 성격을 다시 썼다**(ch4 선례). 신설 30개는 `nb-<section-id>-{approach,structure,bridge,pitfalls,harness}`.
- 코드 12셀은 id·역할을 유지한 채 **실무 시나리오·주석·판정 출력**을 넣어 재저작했다. static_output은 전량 재실행 실측이다.

### static_output 실측 재현

env: py3.13.3 / numpy2.5.1 / pandas3.0.3 / sklearn1.9.0 / matplotlib3.11.0.

```
tools/viz/.venv/bin/python scratchpad/ch9build.py     # 12셀 실행 + 슬롯 계약 + webp 재현
tools/viz/.venv/bin/python scratchpad/ch9verify.py    # 실행 일치 · 블록 계약 · binds · outputs 커버리지
tools/viz/.venv/bin/python scratchpad/ch9checks.py    # 검사 5 — 하네스 검사 6종을 12셀 전체에
```

12셀 전량 stdout == static_output(`[matplotlib figure]` 줄 제외) 문자 단위 일치, stderr 0.

새로 생긴 판정 출력(재저작에서 추가된 것):
c1 `worst area` 몫 0.809→0.031 · c2 FN 2/FP 3 분리 · c3 ratio_change 0.264→0.392 · c4 self 제거 후 [77,25,108]·`deterministic True` · c5 `free_in_ham_docs 0` + alpha1 확률 0.00592 · c6 `unseen_tokens 24` + `claim_scope` 줄 · c7 `test_inside_margin 7 of 114` · c8 `gap 0.001 < spread 0.014 → 구분 불가` · c9 `brier_naive 0.079` vs `brier_calibrated 0.023` · c10 `largest_n_within_budget 5000` · c11 `separable False` · c12 `rejected_because` 열.

기존 개념 본문이 인용하던 값(0.956·0.950·0.974·0.972·0.971·0.966·0.326·0.023·0.750·0.954·0.967·0.926·0.264·0.348·0.392·conf[[39,3],[2,70]])은 **전부 보존**했다 — 하류 인용 앵커 파손 0.

### outputs[] (typed output 계약 §2)

**stream 14 · table 9 · image 7 · error 0.**

이미지는 분포·경계·곡선·행렬·before/after인 자리에만 넣었다(전 셀 삽입 금지). 그림 없는 5셀은 `ml-07-02-exact-neighbor-audit`(id 표) · `ml-07-03-sms-pipeline`(판정 표) · `ml-07-04-c-validation`(fold 표) · `ml-07-05-kernel-cost`(비용 표) · `ml-07-06-selection-harness`(결정 표)로, 전부 표 결과라 `table`이 맞다.

- 재현 소스 `outputs/src/<cell_id>.py` 7개는 셀 `full_solution`에서 `plt.show()`만 `savefig`로 바꿔 **기계 생성**한다(`ch9build.py`의 `SRC_HEADER`/`SRC_TAIL`). 손으로 베끼지 않으므로 셀과 그림이 갈라질 수 없다.
- 래스터는 **기본 matplotlib**이다. `visualization-standard.md` 토큰은 적용하지 않는다(계약 §5.2 — 코드가 옆에 있어 팔레트 치환이 거짓말이 된다). 라벨은 전부 원어(`train`/`margin`/`balanced accuracy`)라 한글 폰트 등록이 필요 없다.
- **outputs가 static_output을 전부 덮는지** `ch9verify.py`가 토큰 단위로 단언한다(실패 0). 고정 소수 자릿수(`538.0`·`0.410`·`2.5`·`0.971`)는 렌더에서 잘리지 않도록 `table` 셀 값을 **문자열**로 저장했다.

### bridge 셀 6개 — 축을 트는 지점과 fixture 경고

| 절 | 인용한 실제 출력 | 다음 셀에서 바뀌는 것 |
|---|---|---|
| 9.1 | 0.809 → 0.031, top1 row_1→row_2 | 후보 5건 → train455/test114. 거리 값과 정확도는 견줄 수 없음 |
| 9.2 | ratio 0.264 → 0.392 | 분포 → 이웃 id·비용. `0.392`(비율)와 `4.830`(거리) 비교 금지 |
| 9.3 | reply +1.150, free ham 0회에 0.00592 | 사전이 119 → 99로 바뀜. **log 확률 값이 더 이상 같지 않음** |
| 9.4 | SV 32건, 1/‖w‖ 0.326, 띠 안 7건 | 단일 분할 accuracy 0.974 vs 4-fold balanced 0.972 — 다른 데이터·다른 지표 |
| 9.5 | best C10/gamma0.01, brier 0.079 vs 0.023 | **fixture 동일**(같은 분할·격자). 단 SV 52(RBF)와 9.4의 32(linear)는 다른 모델 |
| 9.6 | gap 0.013 < spread 0.017, separable False | 데이터가 아예 없는 규칙 셀. 두 셀은 이어지는 계산이 아님 |

### 검사 5 — 하네스 검사를 챕터 전체 모범 답안에 실행한 결과

| 검사 | 절 | 결과 |
|---|---|---|
| K1 표 전체 fit | 9.1 | **3셀에서 걸림** — `ml-07-01-scale-neighbors` · `ml-07-02-distance-concentration` · `ml-07-02-exact-neighbor-audit` |
| K2 self-match 제거 | 9.2 | 통과(대상 1셀) |
| K3 PII 리터럴 | 9.3 | 통과 — fixture 선별이 곧 이 검사가 지키는 상태라 우연 아님 |
| K4 공유 fold | 9.4 | 통과(대상 2셀). 들여쓰기 깊이 판정이라 함수 안 정상 코드도 잡는 한계 명시 |
| K5 test 격리 | 9.5 | 통과. `.fit(` 8셀 전부 인자가 `X`/`Z`/`X_train` — **챕터에서는 아무것도 잡지 못함**을 본문에 기록 |
| K6 흔들림 보고 | 9.6 | 통과. 단 `.mean()`이 있는 셀이 2개뿐이라 나머지 10셀은 조건 미해당 통과 — 게이트 범위를 명시하도록 본문에 적음 |

**K1을 무르게 고치지 않았다.** 걸린 3셀은 평가 주장이 없는 기하 측정이라 실제 누수가 아니지만 코드만으로는 구분되지 않으므로, 세 셀 전부에 "평가 주장이 없으므로 표 전체로 fit합니다" **선언 주석**을 넣고 9.1 하네스 파트가 이 사실을 그대로 학습 자료로 서술한다. K5·K6은 "통과했으나 통과 이유가 조건 미해당"임을 각 하네스 본문에 적어 게이트 범위를 좁혔다.

### 하네스화 형태 (절마다 다르게)

9.1 표 · 9.2 JSON manifest · 9.3 pytest · 9.4 순서 목록 · 9.5 yaml(model card) · 9.6 Makefile.

### 「왜 이 접근」의 버린 대안 — "부분적으로만 맞다" 판정

| 절 | 부분 판정 대안 | 근거 |
|---|---|---|
| 9.1 | min-max 정규화 | 범위 고정 열에서는 오히려 이쪽이 정직 |
| 9.2 | PCA 선(先) 축소 | 분산 큰 축과 이웃을 가르는 축은 다를 수 있음 |
| 9.3 | 키워드 규칙 목록 | 오늘 돌고 설명도 완벽. 임계값을 손으로 정하게 되는 지점에서 갈림 |
| 9.4 | k를 키움(5→25) | 흔들림은 실제로 줄지만 근거를 지목할 수 없음 |
| 9.5 | `SVC(probability=True)` · 순위만 사용 | 결과는 비슷하나 보정 fold 통제 불가 / 정렬만이면 오히려 정직 |
| 9.6 | 벤치마크 1등 · 최단순 | 실측이 `separable False`라 1등 선택이 반올림이 됨 |

### 자료 대비 보정 (블록 계약)

전 12셀의 slot을 재저작 코드에 맞춰 다시 잡았고, `ch9build.py`가 **앵커 유일성(count==1)과 문서 순서**를 빌드마다 단언한다. `block_split.blocks == [slot answers]`는 조립 시점에 같은 배열을 쓰므로 구조적으로 보장된다. reveal_on_complete=true, distractor·hints 없음, 전 셀 단일 `variants.easy` 유지.

### 개념 본문 하네스 소제목

9장 6곳의 `### 2026 prompt+harness …` 소제목은 **이미 제거된 상태**였고(잔존 0건 확인), `주경로와 심화` 콜아웃도 9장에는 존재하지 않아 인용 파손이 없었다. `scratchpad/harness-salvage-ch9.md`의 프롬프트·검증 요지는 절별 파트 6·7로 전량 이전했다(프롬프트 6개·검증 항목 6묶음).

## stack / role

- 12개 code 셀 중 11개 top import에 sklearn 존재 → stack `sklearn`(우선순위 sklearn>xgboost>pandas>numpy>python). c12(`ml-07-06-selection-harness`)는 순수 파이썬 함수 → stack `python`.
- role: 전 셀 `practice`. 자료가 role 필드를 명시하지 않았고, sklearn/실무 API를 실제로 쓰는 셀(원리 재현 numpy 전용 셀 아님)이므로 practice로 판단(subjects/03 §2 — sklearn 주). 이 절은 numpy-only 스크래치 셀을 자료가 두지 않았다.

## 시각자료 렌더 대장 (설계안 VN ↔ viz_id ↔ 렌더)

전 30 설계안 렌더. frames 29종(matplotlib, webp 1280×720 기반·화이트 캔버스·단일 블루+주황 보조·프레임 내 한글 0), interactive 1종(결정론 SVG).
소스: `src/ch07-0N.py`(절별 1파일, math 트랙 공유-소스 관례 상속) + `ml-07-01-k-vote.html`.

| 절 | 설계 | viz_id | 유형 | states |
|---|---|---|---|---|
| 7.1 | V1 거리 원 | ml-07-01-distance-circle | frames | r-small/r-mid/r-large |
| 7.1 | V2 스케일 전후 순위 | ml-07-01-scale-rank-slope | frames | slope |
| 7.1 | V3 k 투표 변화 | ml-07-01-k-vote | interactive SVG | k=1/3/5/9 버튼 |
| 7.1 | V4 균등표/거리 가중표 | ml-07-01-uniform-vs-weighted | frames | compare |
| 7.1 | V5 투표→confusion | ml-07-01-vote-to-confusion | frames | vote/confusion |
| 7.2 | V1 차원별 거리 띠 | ml-07-02-distance-strip | frames | strip |
| 7.2 | V2 신호/잡음 차원 | ml-07-02-signal-noise-dims | frames | signal/with-noise |
| 7.2 | V3 exact 계산 장부 | ml-07-02-exact-cost-ledger | frames | ledger |
| 7.2 | V4 exact/approx 경로 | ml-07-02-exact-vs-approx | frames | paths |
| 7.2 | V5 임베딩 검색 계약 | ml-07-02-embedding-contract | frames | chain |
| 7.3 | V1 prior→posterior | ml-07-03-prior-to-posterior | frames | prior/add-free/add-reply |
| 7.3 | V2 결합/분해표 | ml-07-03-joint-vs-decomposed | frames | compare |
| 7.3 | V3 0 확률/smoothing | ml-07-03-zero-prob-smoothing | frames | alpha-0/alpha-1 |
| 7.3 | V4 PII 필터 | ml-07-03-pii-filter | frames | rail |
| 7.3 | V5 sparse 문서-단어 | ml-07-03-sparse-doc-term | frames | matrix |
| 7.4 | V1 두 경계와 margin | ml-07-04-margin-boundaries | frames | narrow/max-margin |
| 7.4 | V2 결정점수와 거리 | ml-07-04-decision-score-distance | frames | score |
| 7.4 | V3 C 위반 비용 | ml-07-04-c-violation | frames | C-0_1/C-1/C-10 |
| 7.4 | V4 w norm/margin | ml-07-04-wnorm-margin | frames | bars |
| 7.4 | V5 C별 fold 점수 | ml-07-04-c-fold | frames | folds |
| 7.5 | V1 gamma 반경 | ml-07-05-gamma-radius | frames | gamma-small/mid/large |
| 7.5 | V2 C×gamma 표 | ml-07-05-c-gamma-table | frames | table |
| 7.5 | V3 score→probability | ml-07-05-score-to-prob | frames | map |
| 7.5 | V4 calibration fold | ml-07-05-calibration-fold | frames | folds |
| 7.5 | V5 n² 비용 벽 | ml-07-05-n2-cost | frames | wall |
| 7.6 | V1 n×p 지도 | ml-07-06-np-map | frames | map |
| 7.6 | V2 fit/serve 저울 | ml-07-06-fit-serve-scale | frames | cards |
| 7.6 | V3 score·vote·prob | ml-07-06-score-vote-prob | frames | outputs |
| 7.6 | V4 모델 카드 | ml-07-06-model-card | frames | cards |
| 7.6 | V5 evidence ledger | ml-07-06-evidence-ledger | frames | ledger |

### viz 데이터 출처(실측 vs 도식)
- **실측 데이터 기반**: distance-circle·scale-rank-slope·distance-strip·exact-cost-ledger·vote-to-confusion(conf [[39,3],[2,70]])·prior-to-posterior(실제 NB log-prob)·sparse-doc-term(실제 CountVectorizer 이진 행렬)·c-gamma-table(실제 GridSearchCV mean_test_score 0.969/0.963/0.961/0.974)·c-fold(cell8)·n2-cost(cell10)·model-card(cell11)·margin-boundaries/c-violation/wnorm-margin(고정 2D 좌표에 실제 linear SVC fit).
- **공식 기반 도식(자료가 '교육용 도식'으로 명시)**: k-vote(고정 라벨 시퀀스), uniform-vs-weighted(고정 거리 배열), signal-noise-dims(고정 잡음 배열), joint-vs-decomposed, zero-prob-smoothing, pii-filter, exact-vs-approx, embedding-contract, decision-score-distance, gamma-radius, score-to-prob, calibration-fold, np-map, fit-serve-scale, score-vote-prob, evidence-ledger.

## 콘텐츠 축 적용/생략 (절별 1줄)

- 7.1: ①개념(거리·투표) ②AI(유사 사례 검색) ③수학표기 d(x,z) formula ④코드(실습1·2) ⑤실무(누수·confusion). 전 축 적용.
- 7.2: ①차원의 저주 ②임베딩 최근접 검색 ④exact 이웃/비용 ⑤ANN 운영 계약. ③수식은 O(np) 인라인만(공식 블록 생략 — 자료가 display 공식 없음).
- 7.3: ①조건부 확률 ②희소 텍스트 baseline ③Bayes formula ④prior/likelihood 관찰 ⑤PII·drift. 전 축 적용.
- 7.4: ①최대 margin ②경계 강건성 ③f(x)=w^Tx+b formula ④SV/margin proxy ⑤C 검증. 전 축 적용.
- 7.5: ①kernel 비선형 ②RBF 유사도 ③RBF·Brier formula ④튜닝/calibration/비용 ⑤n² 예산. 전 축 적용.
- 7.6: ①모델 선택 축 ②2026 조건부 사용 ④benchmark/선택 규칙 ⑤모니터. ③display 공식 없음(선택 축 서술 절 — 억지 공식화 금지).

## 사람 검수 인계(판단 지점)

1. **비진단 안전 문구**: WDBC 전 절 "알고리즘 교육용·비진단" 문구 유지 여부 최종 확인(의료 주장 0).
2. **k-vote 고정 라벨 시퀀스**: `[M,M,B,B,B,B,B,M,B]`는 자료 V3 설계('고정 라벨 시퀀스·교육용 투표 도식')를 구현한 인스턴스. k=1/3→M, k=5/9→B로 '가까운 소수가 먼 다수에 뒤집힘'을 재현. 라벨 값 자체는 자료 미명시분의 저작 인스턴스 → 검수 확인.
3. **distance-circle 이웃 선택**: 자료 V1은 '행 0~5'를 예시했으나 rows 0~8이 모두 malignant라 클래스 대비가 안 보임. 클래스 M/B 관찰(자료 관찰 포인트)을 살리려 질의 row0 + (f0,f1) 2D 최근접 malignant 4 + benign 4 실제 행으로 대체. 전부 실제 WDBC 행(지어낸 값 0). 검수 확인.
4. **margin/c-violation 2D 좌표**: SVM 기하 설명용 고정 2D 좌표(schematic)에 **실제 linear SVC fit** 결과(경계·margin·위반)를 그림. 좌표는 도식, 경계 계산은 실측.
5. **c-gamma-table 값**: 자료는 best {C:10,gamma:0.01}만 제시. 나머지 3셀은 동일 GridSearchCV의 실제 mean_test_score를 실측 채움(0.969/0.963/0.961/0.974) — 자료 미제시분의 실측 보강.
6. **assessment 미저작**(v2 정책), frontend 미러·시드는 리더 소관(미수행).

## v2 표준 개선 (2026-07-24)

tools/viz DESIGN.md v2 기준으로 레슨을 재정비했다. frames 29종 41장(ch07-01~06)을 vizstyle.py v2 팔레트로 클라우드 재렌더해 전량 교체했고, 인터랙티브 ml-07-01-k-vote.html을 v2 완전판(영문 전용, --viz-* 토큰 :root, k=1/3/5/9 스텝 버튼, M/B 득표·예측 readout 카드, 고정 이웃 fixture M M B B B B B M B 결정론)으로 전면 재작성했다(파일명·id 유지, chromium pageerror 0 확인). index.json 인터랙티브 항목의 sandbox를 표준 키(allow-scripts, default-src 'none' CSP, max_height_px 520)로 보강했고 외부 참조 0건 게이트를 통과했다. 본문 차분 결과 09장 md에 '주경로와 심화' 콜아웃·(심화) 소제목이 없어 이식 대상 0절이었고, 09장 신설 '학습 목표 〔편집자용〕' 블록은 편집자 전용이라 이식하지 않았다. 프론트 동기화 및 content_version 2 반영.

## 채점 반려 정정 라운드 (2026-07-31) — FAIL 2건 · warning 2건

전부 **실제 실행·열람한 값**으로 고쳤다. 서술을 대조 없이 적어 생긴 지적이라 근거를 먼저 만들고 문장을 뒤에 붙였다.

### FAIL 1 — 9.5 reliability diagram 서술이 그림과 반대 (`ml-07-05-rbf-calibration`)

`calibration_curve(n_bins=5, strategy="uniform")` 좌표를 다시 계산했다(test 114건).

| 곡선 | mean_pred | true_rate | 대각선 편차 | 단순 평균 | bin별 표본 |
|---|---|---|---|---|---|
| min-max | 0.127·0.288·0.502·0.704·0.874 | 0.000·0.000·0.417·0.978·1.000 | 0.126·0.288·0.085·0.274·0.126 | **0.180** | 18·16·12·45·23 |
| sigmoid 보정 | 0.013·0.299·0.566·0.748·0.954 | 0.000·0.167·1.000·1.000·0.985 | 0.013·0.132·**0.434**·0.253·0.031 | **0.173** | 36·6·4·1·**67** |

- **"주황이 대각선에 훨씬 가깝다"는 거짓**이다. 단순 평균이 사실상 같고, 화면에서 대각선과 가장 먼 점(0.434)이 주황 점이다.
- **표본 가중 평균은 min-max 0.203 · sigmoid 0.047**로 크게 갈린다. 보정된 확률이 114건 중 **103건**을 양 끝 두 bin(36·67)에 몰아넣고 그 두 점을 대각선 위에 올려놓기 때문이다. Brier 0.079 → 0.023의 출처가 여기다 — **자신 있게 맞힌 다수 행**이지 5개 bin의 곡선 간격이 아니다.
- 주황의 가운데 세 점은 표본 **6·4·1건** 위에 서 있다. 눈에 크게 보이지만 근거가 거의 없는 점이고, reliability diagram이 왜 눈으로 판정하는 도구가 아닌지가 이 절의 재료가 된다.

고친 곳 **4자리**(과제가 지목한 3자리 + 같은 거짓을 실은 `image.alt`):
`nb-svm-kernel-tuning-cost-bridge` 본문 · `outputs[].image.caption` · `outputs[].image.alt` · `static_output`의 `[matplotlib figure]` 줄.
결론("범위가 0~1인 것이 확률이라는 뜻은 아니다")은 참이라 그대로 두고 **근거만 그림 → Brier 수치로 옮겼다.**
webp(`outputs/ml-07-05-rbf-calibration/sklearn-1.webp`)는 다시 굽지 않았다 — 그림은 옳고 서술이 틀렸다.

### FAIL 2 — K1 적발 셀이 세 곳이 아니라 네 곳 (`nb-knn-distance-scale-vote-harness`)

K1을 12개 모범 답안 전체에 직접 돌렸다. 표 전체 변수에 `.fit`/`fit_transform`하는 줄:

| 셀 | 걸린 줄 |
|---|---|
| `ml-07-01-scale-neighbors` | `StandardScaler().fit(X)` |
| `ml-07-02-distance-concentration` | `StandardScaler().fit_transform(X)` |
| `ml-07-02-exact-neighbor-audit` | 같은 줄 + `NearestNeighbors(...).fit(Z)` |
| **`ml-07-03-nb-terms`** | `vectorizer.fit_transform(texts)` + `MultinomialNB(...).fit(X, y)` |

`ml-07-03-nb-terms`는 vocab·`class_log_prior_`·단어별 log prob만 출력하고 **성능 지표를 주장하지 않는다**(분할 없는 16행 표 전체). 앞의 셋과 같은 범주라 **적발이 아니라 선언 예외**로 두는 것이 맞다고 판정하고, 셀에 선언 주석을 넣었다.

곁들여 규칙 자체의 사각을 막았다.

- 선언 문구를 리터럴 `9.1 하네스의 선언 예외`로 **고정**했다(`ml-07-02-distance-concentration`에는 없어서 추가). 검사가 문장을 세려면 리터럴이어야 한다.
- 규칙 범위를 **"그 주석이 있는 줄"** → **"그 선언이 있는 셀의 fit 줄"**로 정정했다. 줄 단위로 읽으면 `ml-07-02-exact-neighbor-audit`의 `NearestNeighbors(...).fit(Z)`가 선언과 다른 줄이라 **모범 답안이 반려된다** — 이 절이 경고하는 바로 그 실패다.
- 하네스 표의 K1 통과 조건에도 예외 절을 적었다.

결과: K1을 12셀에 돌리면 네 셀이 걸리고 **네 셀 모두 선언 예외로 통과**한다. 화면의 열거·숫자·주석이 일치한다. 9.3 bridge의 "위 셀은 16건 전부로 사전을 만들었습니다"와도 어긋나지 않는다.

### warning 처리

- **9.2 실수 표 6행** — 가운데 열이 `리뷰 코멘트 "실측 결과 충분히 빠릅니다"`로 보고 산출물이었다(표준이 배제한 형태). 행을 버리지 않고 **실제 코드 형태의 같은 계열 실수**로 바꿨다: `t0 = time.time(); index.kneighbors(...); print(f"{time.time() - t0:.4f}s")` 만 남기고 `len(X)`·`Z.nbytes` 출력이 없음 → 라벨도 `비용을 픽스처 시간으로 보고`로 정정. 증상 열("569행에서 빠른 것이 100만 행에서 빠르다는 뜻이 아닙니다")은 그대로 맞는다. 나머지 35행은 손대지 않았다.
- **9.6 "점 네 개"** — 실측: kNN fold `[0.976, 0.928, 0.957, 0.957]`(범위 0.928~0.976), RBF_SVM `[0.974, 0.938, 0.976, 0.981]`(범위 0.938~0.981). 여덟 점 중 **여섯**이 서로의 범위 안이고 벗어난 것은 각 모델에서 하나씩(kNN 0.928 · RBF_SVM 0.981)이다. `nb-model-selection-2026-bridge`와 benchmark `image.caption` 두 곳을 그대로 고쳤다. `separable False`는 코드 산출이라 결론은 그대로다. `static_output`의 figure 줄("RBF_SVM의 최저 fold가 kNN 범위 안")은 0.938 ∈ [0.928, 0.976]이라 참이므로 두었다.

### 검증

- 전 12 코드 셀 재실행 → stdout이 `static_output`(figure 줄 제외)과 **문자 단위 일치**, 실패 0.
- 블록 계약 전 셀 통과 · `binds_cells` 48 == 셀 id 48 · `outputs` 커버리지 통과 · 이미지 자산 실재.
- `validate_concept.py` 게이트 통과. `sync-viz-assets.py` 실행 후 미러 동기화.
- 개념 앵커 파손 0 — 0.956·0.950·`[[39,3],[2,70]]`·0.264/0.348/0.392·0.750·0.326 및 이번에 다룬 0.079/0.023·0.974/0.981·0.954/0.967/0.926 전부 유지.
- **미해결(이번 범위 밖)**: `tools/viz/mathcheck.py`가 `visualizations/ml-07-01-k-vote.html`에 `viz-math` 선언 블록 없음으로 반려한다. 이번 라운드에서 건드리지 않은 선재 상태다.

## 사고 흐름 재구성 (2026-08-01)

### 형태

48셀 → **59셀**(code 12 · markdown 47). 코드 셀·`full_solution`·`slots`·`block_split`·`static_output`·`outputs`는 **한 글자도 건드리지 않았다**(재덤프 diff 0). 이번 라운드는 markdown 재구성이다.

```
-intro(상황, id 유지) → -approach(후보와 판단) → -structure(구조)
→ -prompt(프롬프트 + 작업 기록 .md, 끝에 코드① 리드인)   ← 2026-08-01 기록 라운드에서 대체
→ [코드①] → -bridge(전환, 끝에 코드② 리드인) → [코드②]
→ -reading(읽는 법) → -tuning(있는 절만) → -pitfalls(실수)
```

- 신설 12셀: `nb-<section>-prompt` 6 + `nb-<section>-reading` 6.
- 삭제 1셀: `nb-svm-max-margin-harness` — 9.4의 하네스화 판단이 "만들지 않는다"로 나왔고, `binds_cells`에서도 뺐다. 살릴 내용(구분 불가일 때 더 단순·더 싼 쪽 고르기, 비용비 사람 서명, margin 증거 기록 습관)은 `-pitfalls` 말미로 옮겼다.
- 기존 id 변경 0. 이 챕터의 상황 셀 id는 다른 챕터의 `-situation`이 아니라 `-intro`이며 그대로 두었다.
- 프롬프트 블록 6개는 기존 `-pitfalls` 앞머리(`### 이 상황에서 쓸 프롬프트`)에서 신설 `-prompt`로 **이동**했다. `-pitfalls`는 실수 표 + 꼬리만 남는다.

### 하네스화 판단 — 절마다 실제로 따졌다 (폐기 — 아래 「작업 기록 재정의」 라운드가 대체)

| 절 | 판단 | 근거 |
|---|---|---|
| 9.1 | 한다 | K1이 12셀에서 **실제로 네 번 울리고** 네 번 모두 선언을 요구했다. 아무도 걸리지 않는 검사가 아니다 |
| 9.2 | **절반만 한다**(의도된 부분 적용) | manifest·예산 단위는 실측값(569·136560)이 있어 지금 굳힌다. `04_eval_recall.py`의 recall 게이트는 만들지 않는다 — exact만 쓰는 동안 recall은 정의상 1.0이라 늘 통과한다. ANN 색인과 표본 질의 목록이 생기는 시점에 마저 한다 |
| 9.3 | 한다 | 정본이 사전(99단어)이고 리뷰에서 아무도 읽지 않는다. 모델을 갈아타도 사전이 지켜야 할 성질은 남아 검사 대상이 사라지지 않는다 |
| 9.4 | **안 한다**(셀 삭제) | K4가 지키는 대상이 두 줄뿐이고 그 둘이 이미 옳다. 들여쓰기 깊이 판정이라 함수 안 정상 코드도 잡아 오탐이 첫 경험이 된다. 여기서 반복되는 것은 검사가 아니라 C 선택 판단이고 마지막 줄이 사람 서명이다 |
| 9.5 | 한다(굳히는 것은 검사가 아니라 **선언**) | 반복되는 것은 "어느 데이터가 어느 단계에 들어갔는지 적는 일". 자동 검사는 K7(두 Brier의 대소) 하나. K5가 챕터에서 아무것도 잡지 못한다는 자백은 그대로 두었다 |
| 9.6 | 한다 + **9.4의 유예 회수** | 후보가 셋이 되고 fold가 어긋나면 순위가 바뀐다(gap 0.013). `k4_shared_folds`가 이 절 `make gate`에 들어간다. K6의 "10셀은 조건 미해당 통과" 자백도 유지 |

`-structure`와 판단을 일치시켰다: 9.4의 `src/checks/margin_report.py` 경로를 삭제하고 "왜 여기 없는지" 한 줄을 넣었다(`reports/`의 두 기록물은 유지). 9.2의 `04_eval_recall.py`는 "자리만 잡아 둔 빈 단계"로 명시했다.

### `-reading`이 지목한 위험 줄 (예)

- 9.2 ① `Z[1:, :dims]`의 `1:` — `Z[:, :dims]`로 한 글자 바뀌면 min이 항상 0.000이 되어 비가 0으로 떨어지고 **"차원을 늘려도 안전하다"는 정반대 결론**이 오류 없이 나온다. 판정 값은 `ratio_change 0.264 -> 0.392`이고, `nearest`(0.664→4.830)만 보면 안 되는 이유가 같은 줄의 `median`(2.518→12.322)에 있다.
- 9.4 ② `cv = StratifiedKFold(...)`가 루프 밖인지 + `cross_val_score(..., cv=cv)`가 정수가 아닌 그 객체인지. 판정은 `mean 0.972`가 아니라 `gap_to_second 0.001` < `fold_spread 0.014`이고, 같은 fold를 봤다는 직접 증거는 표의 `fold2` 열이 세 C에서 전부 `0.953`인 것이다.
- 9.5 ① 두 `fit`의 인자가 **둘 다 `X_train`**인 것과 `cv=3`이 `cv="prefit"`으로 바뀌는 자리. 판정은 그림이 아니라 `brier_naive 0.079 / brier_calibrated 0.023`이다 — 주황의 가운데 세 점은 표본 6·4·1건이라 위치를 읽는 대상이 아니고, 보정본이 번 곳은 114건 중 **103건**이 들어간 양 끝 두 점(`(0.01,0.00)`·`(0.95,0.99)`)이다. `prob_range [0.0, 1.0]`는 아무것도 증명하지 않는다.
- 9.3 ① `y = np.array([1]*8 + [0]*8)` — 라벨이 리스트 순서에 손으로 맞춰져 있어 메시지 한 줄을 끼우면 오류 없이 전 결과가 뒤집힌다.

### 검증

- `binds_cells` 총집합 59 == 셀 id 59 · 중복 0 · 각 셀 한 절에만 소속.
- 실습 있는 6개 절 전부 `-approach`·`-structure`·`-prompt`·`-reading`·`-pitfalls` 존재.
- **코드 셀 12개 직전 markdown이 전부 `**아래 셀** —` 한 줄로 끝남**(누락 0).
- 코드 셀 `full_solution`/`static_output` 재덤프 diff 0 — 이번 라운드에서 코드 변경 없음.
- 본문이 주장하는 검사를 모범 답안 12셀에 그대로 실행: K1 4셀 적발/4셀 모두 선언 보유 · `StratifiedKFold(` 2셀·들여쓰기 안쪽 0 · `.fit(` 8셀 인자 전부 `X`/`Z`/`X_train`(X_test 0) · `.mean()` 2셀 모두 spread 동반. 화면 서술과 실행 결과가 일치한다.
- `static_output` 전 셀 비어 있지 않음 · `outputs` 이미지 자산 7개 실재.
- `validate_concept.py` 게이트 통과 · `sync-viz-assets.py` 실행 · `frontend/src/content/ml/model-studio/` 미러 3파일 동기화(내용 동일 확인).
- 개념 앵커 파손 0 — `concept.json`은 `binds_cells` 외 변경 없음.


---

## 채점 반려 수정 라운드 (2026-08-01) — markdown 전용

### FAIL 6 — 9.4 `-pitfalls` 마지막 문단이 다른 시스템의 오류를 정의함

원고: "오탐(정상을 차단)과 미탐(**스팸을 통과**) … 서명이 없으면 **4단계**의 판정 자체가 성립하지
않습니다." 9.4는 WDBC 사례 검토 큐이고 스팸은 9.3의 도메인이다(`스팸`은 이 절에서 이 셀에만 등장).
`N단계`도 챕터 전체에서 이 한 곳뿐이라 가리키는 대상이 없다.

이 절의 실제 도메인으로 다시 썼다. 점수로 구분되지 않는 두 후보 `C=0.1`·`C=1.0`을 실습 ①의 분할에
넣어 실행했다.

```text
C=0.1  support=51  margin_proxy=0.722  |score|<1 인 test 행 16 of 114
C=1.0  support=32  margin_proxy=0.326  |score|<1 인 test 행  7 of 114
```

즉 `gap_to_second 0.001 < fold_spread 0.014`로 점수가 갈리지 않을 때 실제로 갈리는 것은 **재검토
큐의 크기(16 vs 7)**다. 두 오류를 이 절의 것으로 정의했다 — 경계에서 먼 건까지 띠 안으로 끌어들여
검토자 시간을 쓰는 것 / 실제로 흔들리는 건이 띠 밖에 남아 재검토 없이 지나가는 것.
`4단계` 참조는 화면에 있는 `verdict` 줄로 바꿨다.

### warning

- **9.5 `-bridge`가 `-reading`을 선불 지급**하던 문단(6·4·1, 103건, `(0.01,0.00)`/`(0.95,0.99)`,
  두 문장 축자 반복)을 걷어 내고 bridge는 전환과 "판정한 것은 그림이 아니라 두 Brier"까지만 남겼다.
  표본 수까지 따지는 판정은 `-reading`이 단독으로 한다. 그 결과 `-reading`의 실습 ②
  (`float(mb)` 서식 문자열 왕복)가 드러나며, `n = 8195`가 실제 `512.375`MB인데 서식이 `:.0f`이면
  문자열 `"512"`가 되어 512MB 예산을 통과한다는 구체 사례를 덧붙였다(산술 확인).
- **9.5의 판정 근거를 스크린리더·골든 경로에 실었다.** `ml-07-05-rbf-calibration`의 `image.alt`와
  `caption`만 고쳐 다섯 점의 좌표 `(0.01,0.00)·(0.30,0.17)·(0.57,1.00)·(0.75,1.00)·(0.95,0.99)`,
  구간별 표본 `36·6·4·1·67`, 양 끝 `103건`, 최대 편차 `0.43`을 넣었다. 전부 실행으로 재현해 확인했고
  `static_output`·`full_solution`·webp는 건드리지 않았다(그림은 옳다).
- **게이트 번호 구멍**: K2가 없고 K4는 9.6 Makefile 파일명으로만 존재했다. 번호 부여 규칙을 명시하고
  (번호는 검사를 **제안한** 절에서 붙고 파일은 만드는 절에서 생김) 9.2 결정론 검사에 **K2**를,
  9.4 `-prompt`의 미룬 fold 검사에 **K4**를 명시적으로 붙였다. 9.6은 "K4의 번호는 9.4에서 붙었고
  파일은 여기서 생긴다"로 받는다. K1~K9 빈칸 없음.
- 9.4 `margin_evidence.md` 3회 → `-structure`와 `-pitfalls` 마지막 문단에 남기고 `-prompt`는
  "위 구조에 이미 세워 둔 두 기록물"로 줄였다.
- 잔가지: 9.2 `-reading`의 `served_id = neighbor_id[0][1:]` → 실제 줄
  `served_id, served_distance = neighbor_id[0][1:], distance[0][1:]`로 정정.
  9.1 `-bridge` 리드인의 `KNeighborsClassifier(k=5, ...)` → 코드대로 `n_neighbors=5`
  (sklearn에 `k` 인자는 없어 그대로 베끼면 `TypeError`).
  9.1 `-pitfalls`가 인용한 `4.83`은 9.2의 값이라 이 절 화면의 `scaled_distance 10.318`로 교체.
  9.3 `-reading`의 `+0.052` → 화면 표기대로 `spam_minus_ham` 값 `0.052`.

### 검증

- 코드 셀 12개의 `full_solution`·`slots`·`block_split`·`static_output` 무변경.
  `outputs`는 9.5 이미지의 `alt`·`caption` 두 필드만 변경.
- `binds_cells` == 셀 id 59 · 리드인 12/12 · `validate_concept.py` 통과 · `sync-viz-assets.py` 실행.

## `-tuning` 신설 (2026-08-01) — 당시 명칭 「손잡이 돌리기」, 아래 기록 라운드에서 「하이퍼파라미터/파라미터 조정」으로 개명

### 자리와 밀도

`-reading` 다음, `-pitfalls` 앞. 6개 절 중 **3개만 자격을 통과**했다(9.1 · 9.3 · 9.5).
셀 59 → 62. `binds_cells`만 바뀌었고 코드 셀은 `full_solution`·`slots`·`block_split`·
`static_output`·`outputs` 전부 무변경(추출 diff로 대조 — 12셀 글자 단위 동일).
넣지 않은 세 절은 `-reading` 말미에 **실측 근거 한 문단**을 붙였다.

### 넣은 절 — 손잡이와 3설정 (전부 실측)

| 절 | 손잡이 | 3설정 | 움직인 것 / 치른 것 |
|---|---|---|---|
| 9.1 | `n_neighbors=5` (`weights`는 탈락) | `1` · `5` · `25` | test 0.939·0.956·0.974인데 **4-fold로 재측정하면 0.940·0.954·0.936으로 순서가 뒤집힌다.** 치르는 값은 이 분할의 `false_negative 2`와 이웃 목록 끝자락 거리 2.982→3.772. `51`은 0.947로 꺾인다 |
| 9.3 | `alpha=1.0` | `0.1` · `1.0` · `10.0` | **예측 벡터가 alpha 0.01~100 전 구간에서 `[1, 1, 0, 1]`로 불변** — accuracy 0.750도 불변. 움직이는 것은 확신뿐(오답 행 1.000 / 0.875 / 0.564). 결론은 "틀린 한 건은 fit 인자로 못 고친다, 고칠 것은 `unseen_tokens 24`" |
| 9.5 | `calibration_curve(..., n_bins=5)` | `3` · `5` · `10` | 점 3·5·8개, 표본 최소 6·1·1건, 양 끝 몫 108·103·89/114. **`brier_calibrated`는 세 설정 모두 0.023** — 표시 인자는 판정을 못 움직인다. 곁가지로 `method="isotonic"`은 brier 0.023→0.028·bacc 0.981→0.953 |

9.1의 `weights`는 후보였다가 실측 탈락 — uniform/distance가 k = 1·3·5·11·51에서
정확도 동일, k=25에서만 0.965/0.974로 갈린다(교환이 없어 표에 넣지 않고 산문 한 단락).

9.5는 절의 핵심 자산(103/114가 양 끝 두 bin, 가운데 6·4·1건, 판정은 brier 0.079/0.023)을
**깨지 않고 그 위에 선다** — 표의 brier 열이 세 줄 다 0.023이라는 것이 "그림 손잡이는 판정을
건드리지 않는다"의 증거이고, `3`으로 줄이면 103건 관찰이 108/114로 뭉개진다는 것이 유지 사유다.

### 넣지 않은 절 — 실측 근거

- **9.2** — 실습 ①의 `for dims in (2, 10, 30):`이 이미 3설정 비교. `metric`은 돌리면 결과가
  크게 달라지지만(manhattan으로 바꾸면 상위 3건 집합이 그대로인 행이 569 중 146행) 어느 쪽이
  옳은지 판정할 라벨이 이 셀에 없다 → 손잡이가 아니라 **선언**. `algorithm`은 brute·kd_tree·
  ball_tree가 같은 상위 3건을 돌려주어 결과가 안 움직인다.
- **9.4** — 실습 ②가 이미 `for C in (0.1, 1.0, 10.0):`을 같은 fold로 돌리고 `gap_to_second 0.001`
  < `fold_spread 0.014`까지 화면에 올려 둔다(8.3과 같은 사유). `-pitfalls`가 이미 C=0.1/1.0의
  margin 띠 16건/7건 대비까지 인용한다. 하네스화 "안 한다" 판단은 건드리지 않았다.
- **9.6** — RBF SVM의 `C`를 0.1·1.0·10으로 돌리면 4-fold 0.932·0.967·0.972. 위로 얻는 0.005는
  화면의 `spread_of_top 0.017`보다 작아 이길 수 없고, 아래쪽 0.932는 kNN 0.954보다 낮아 `rank`를
  뒤집는다. kNN의 k도 1·5·25에서 0.940·0.954·0.934로 같은 모양. 표에 C 열을 붙이는 일은 새
  판정이 아니라 같은 표를 다시 그리는 일이라 셀을 만들지 않고, 남는 교훈("기본값으로 세운 순위는
  기본값의 순위")만 `-reading` 말미에 남겼다.

### 재현 스크립트

`outputs/tuning/{knn-distance-scale-vote,naive-bayes-spam,svm-kernel-tuning-cost}.py` —
각 절 code cell과 fixture·분할·seed·탐색 격자가 글자 그대로 같다.
넣지 않은 세 절의 근거 숫자는 `outputs/tuning/_excluded-sections.py`가 찍는다.

### 검증

- `check_tuning_tables.py model-studio` → 3셀 · 실측 89값 · 실패 0 · 누락 0.
- `binds_cells` == 셀 id 62 · 중복 0 · 순서 일치 · 리드인 12/12 · 코드 셀 무변경.
- `validate_concept.py` 통과. `check_prose_citations.py`는 기존 4건(9.5 `-bridge` 3 ·
  9.2 `-reading` 1)이 그대로 남아 있고 **이번 신설분이 늘린 건은 0건**(신설 전후 동일 4건 대조).


## `-tuning` 후속 정정 (2026-08-01) — 신설 0건, 문면 4건

브리프: `scratchpad/TUNING-BRIEF.md` (채점 지적 반영). 셀 수 62 그대로.

- **9.1 ↔ 9.6 `k=25` 불일치 해소.** 9.1 표는 `0.936`, 9.6 `-reading`은 `0.934`인데 원인(`weights`)을
  어느 쪽도 말하지 않았다. 하필 9.1 `-tuning`이 "9.6 실습 ①의 kNN 행과 글자 그대로 같은 값"이라며
  프로토콜 동일성을 광고하는 셀이다. 두 자리 모두에 한 문장씩 넣었다 — 이 표는 `distance`, 9.6은 기본값
  `uniform`이고 4-fold에서 두 값은 `k=1`·`k=5`에서 소수 셋째 자리까지 같고 `k=25`에서만 0.936/0.934로
  갈린다. 9.1이 이미 `weights`를 표에서 뺀 근거와 같은 사실이다.
  `outputs/tuning/knn-distance-scale-vote.py`가 k별 두 weights를 4-fold로 함께 찍도록 확장했다.
- **9.6 탈락 사유 정정.** 수치는 정확했으나 "C 열을 붙이는 일은 같은 표를 다시 그리는 일"이 부정확했다.
  `C=10`에서 fold spread가 0.017→0.011로 줄어 `separable` 판정이 **True로 뒤집힌다.**
  다만 shuffle seed 0~19로 반복하면 그 뒤집힘이 6/20이고 방향이 일정하지 않다 — C가 판정을 바꾼 것이
  아니라 판정이 seed에 흔들릴 만큼 얇았던 것이다. **탈락은 유지**, 사유를 "재현되지 않는 결론이 하나
  생긴다"로 바꿨다. `outputs/tuning/_excluded-sections.py`에 seed 전수 블록을 추가했다.
- **9.3 인용 정정.** `true 0 · pred 1 · spam_prob 0.875`는 출력 표 행을 다시 쓴 문자열이지 화면에 그
  형태로 있지 않다. 화면에 실재하는 `I HAVE A DATE ON SUNDAY WITH…` 행과 세 열 이름으로 바꿨다.
- **형식 (D4).** 9.1·9.3·9.5 `-tuning`의 파트 4 첫 문장("고르는 값은 X이고, 치르는 것은 Y입니다")과
  마무리 출처 줄을 셋 다 서로 다른 문형으로 교체했다.
- `outputs/tuning/*.py` 네 파일 머리에 검증 환경 한 줄(python 3.13.3 · scikit-learn 1.9.0 ·
  numpy 2.5.1 · pandas 3.0.3)을 넣었다.

**검증** — `check_tuning_tables.py model-studio` 3셀 · 실패 0(표 수치 무변경) ·
`check_prose_citations.py` 0 · `validate_concept.py` 통과 · `binds_cells` == 셀 id 62 · 중복 0 ·
리드인 12/12 · 코드 셀 무변경 · 프론트 미러 동기화.


## 작업 기록 재정의 + `-tuning` 개명 (2026-08-01)

브리프: `scratchpad/RECORD-TUNING-BRIEF.md`. **markdown 전용 라운드** — 코드 셀 12개의
`full_solution`·`slots`·`block_split`·`static_output`·`outputs`는 한 글자도 바뀌지 않았다(추출 diff 0).
셀 **62 → 57**.

### ① `-tuning` 개명·재작성 (3셀)

"손잡이 돌리기"라는 비유를 전부 없앴다. 학습자가 찾는 것은 실제 설정 파일에 타이핑할 이름이다.
notebook.json의 `손잡이` 19회 → **0회**. **표·수치·재현 스크립트는 무변경**(`check_tuning_tables.py` 89값 그대로 통과).
제목·여는 문장·마무리만 바꿨고, 셋이 서로 다른 논지 위에 서도록 갈랐다.

| 셀 | 새 제목 | 여는 시각 (첫 결과를 무엇으로 보는가) |
|---|---|---|
| 9.1 | `### 하이퍼파라미터 조정 — k를 키우면 이 화면에서는 이기고, 4-fold로 다시 재면 집니다` | 0.956은 "어디를 더 볼지 정해 주는 출발점" — 틀린 다섯 건이 어디서 났는지 셀 수 있어서. 마무리는 **한 분할의 이득이 프로토콜을 바꿔도 남는가** |
| 9.3 | `### 하이퍼파라미터 조정 — alpha는 답을 고치지 않고 목소리 크기만 고칩니다` | 첫 실행 결과는 "다음 실험의 입력". 값을 몇 단계 바꿔 보는 것이 실무의 다음 동작이고, 여기서는 그 답이 **아니오**인 것 자체가 결과 |
| 9.5 | `### 파라미터 조정 — 모델 쪽은 이미 탐색이 끝났고, 남은 값은 그림 쪽에 있습니다` | 하이퍼파라미터는 GridSearchCV가 이미 탐색했다. 남은 `n_bins`는 교과서적 하이퍼파라미터가 아니라 **표시 인자**라 제목도 `파라미터 조정` |

- 8장(`한 번 학습해서 나온 값은 다음 실험의 입력`)과 겹치지 않게 세 여는 문장을 전부 다르게 썼다.
- 9.5의 핵심 자산은 그대로다 — 103/114가 양 끝 두 bin · 가운데 6·4·1건 · 판정은 `brier 0.079 / 0.023` ·
  대각선에서 가장 먼 점은 4건짜리 `0.566`(간격 0.434)이고 `0.747`은 0.253.
- 9.3의 `원값 0.999520`, 9.1 표의 `distance` ↔ 9.6 `uniform` 차이 설명도 유지.

### ② 하네스 → 작업 기록 `.md` (전면 재정의)

폐기한 것 둘: `-prompt` 안의 "이 단계는 하네스로 굳힐까요" 판단 문단 6개, 마지막 `-harness` 셀 5개.
notebook.json의 `하네스로 굳` 9회 → **0회**. 남은 `하네스` 문자열은 코드 주석 리터럴
`9.1 하네스의 선언 예외`(코드 셀 4곳, 변경 불가)와 그것을 가리키는 산문 2곳뿐이다.

**삭제한 `-harness` 5셀** — `nb-{knn-distance-scale-vote, knn-curse-search-embedding,
naive-bayes-spam, svm-kernel-tuning-cost, model-selection-2026}-harness`. `binds_cells`에서도 뺐다.
K1~K9 게이트 번호는 검사와 함께 사라졌고, 남은 참조 0(9.4 `-prompt`의 K4 예고와 9.6의 K4/K6/K9 회수 문단도
같은 라운드에서 재작성되어 끊긴 번호가 없다).

**기록을 만든 절 (5) — 무게 실린 항목이 절마다 다르다**

| 절 | 문서 | 무게 | 그 항목이 지키는 것 |
|---|---|---|---|
| 9.1 | `docs/decisions/neighbor-coordinate-system.md` | **고른 것과 그 이유** | min-max 대 표준화를 가른 것은 알고리즘이 아니라 "30열 중 물리적 상한이 있는 열이 0개". 범위가 규정으로 정해진 열이 오면 결정을 다시 연다 |
| 9.2 | `docs/decisions/neighbor-index.md` | **고르지 않은 것과 하지 말아야 할 것** | 하지 않기로 한 일은 저장소에 흔적이 없다 — 빈 `04_eval_recall.py`는 미완성으로 보이고 `algorithm="brute"`는 느린 코드로 보인다. 둘 다 되돌림이 "친절"의 얼굴로 온다 |
| 9.3 | `docs/decisions/spam-baseline-vocabulary.md` | **상황** | 16행·8:8·숫자와 URL 0건이 전부 손으로 고른 결과인데 코드엔 이유가 없다. 행을 몇 개 더 붙이면 코드는 그대로인 채 그 성질만 사라진다 |
| 9.4 | `docs/decisions/margin-and-c.md` | **실험 과정** | `C=1.0`을 고른 것은 점수가 아니라 5단계(띠 안 16건 대 7건)다. 4단계에서 멈췄다면 `0.001 < 0.014`인 채로 "이겼다"가 결론이 됐다 |
| 9.5 | `docs/decisions/risk-score-calibration.md` | **후보에 있던 것** | 넷이 전부 0~1 숫자를 만들어 화면으로는 구분되지 않는다. 특히 `SVC(probability=True)` 한 인자로 두 줄을 줄이는 수정이 언제든 되돌아온다 |

**만들지 않은 절 (1) — 9.6.** 이 절의 산출물이 이미 그 문서다(`decisions/2026-07-31/evidence_ledger.md`
+ `monitors.yaml`). 같은 내용을 `docs/` 아래에 한 번 더 적으면 갈리는 날 정본이 없어진다. 그래서
9.6 `-structure` 폴더 트리에도 `docs/` 경로가 없다(빠뜨린 것이 아님을 문면에 명시). 대신 이 절이 파일로
남기는 것은 결정이 아니라 **재현 명령의 순서**(`Makefile`)라고 적었다.

**9.4의 이전 결론을 승계하지 않았다.** 이전 라운드는 "K4가 지킬 대상이 두 줄뿐이라 검사를 안 만든다"였는데,
그것은 *검사* 이야기이고 *기록*이 필요한지는 다른 질문이다. 9.4는 `C` 선택이 사람 서명이고
오탐/미탐 비용비가 걸린 절이라 기록이 오히려 필요했다.

### ③ 게이트가 아무것도 막지 못한다는 자백의 행선지

이 챕터의 최대 자산이라 폐기하지 않고 기록 쪽으로 옮겼다.

- **K5**(fit 인자에 `X_test` 없음) → 9.5 기록의 「하지 말아야 할 것」 마지막 줄 + 그 아래 산문.
  `.fit(`이 있는 셀 8개, 인자는 전부 `X`·`Z`·`X_train` — **여기서 초록의 뜻은 "지켰다"가 아니라
  "잴 대상이 없었다"이고, 둘은 같은 색으로 보인다.**
- **K6**(mean 옆에 spread) → 9.6 `-pitfalls` 말미. 12셀 전 통과인데 `.mean()`을 부르는 셀은 둘뿐이고
  나머지 열 개는 조건 미해당으로 "통과"에 세어졌다. **몇 개가 통과했는지가 아니라 몇 개가 판정
  대상이었는지를 같이 세라**로 닫는다.
- **K4**(fold 객체가 루프 밖) → 9.4 기록의 「하지 말아야 할 것」. 규율 자체는 남기고 검사만 접었다 —
  들여쓰기 깊이 판정이라 함수 안 정상 코드까지 잡히고, 오탐이 첫 경험인 검사는 다음 사람이 조용히 끈다.
- **K1**(표 전체 fit) → 9.1 기록의 「하지 말아야 할 것」 마지막 줄. `9.1 하네스의 선언 예외` 리터럴은
  코드 주석에 그대로 있고, 그 문구의 뜻과 적용 범위(4셀)를 이제 이 문서가 정의한다.
- K2(결정론)·K3(PII)·K7(두 Brier 대소)·K8(예산)·K9(탈락 사유) → 각 절 기록의 실험 과정·금지 줄,
  또는 이미 `-prompt` 계약·`-reading`이 들고 있던 자리로.

### 구조 셀 ↔ 기록 일치

기록을 만든 5개 절의 `-structure` 폴더 트리에 `docs/decisions/*.md`를 넣었고, 9.6에는 넣지 않았다.
곁들여 정리한 것: 9.2 "언제 채우는지는 아래 하네스화 판단에서" → "아래 작업 기록이 조건으로 적어 둔다",
9.3 `checks/test_vocab.py` 주석의 "아래 하네스 파트" → "사전이 지켜야 할 성질을 pytest로 겁니다",
9.4 "`src/checks/`가 비어 있는 이유" 문단을 판단이 아닌 사정 서술로, 9.5 `checks/prob_contract.py` 삭제.

### 검증

- `grep -c "손잡이" notebook.json` → **0** · `grep -c "하네스로 굳" notebook.json` → **0**.
- `check_tuning_tables.py model-studio` → 3셀 · 실측값 28+26+35 · 실패 0 · 누락 0.
- `check_deferral_ledger.py` → consistent(이 장부는 2~5장 대상이라 이번 변경과 무관, 무영향 확인).
- `binds_cells` 총집합 **57** == 셀 id 57 · 중복 0 · 각 셀 한 절에만 소속.
- 코드 셀 직전 markdown 12/12가 `**아래 셀** —` 줄로 끝남(위반 0).
- 코드 셀 12개 전체 JSON 비교 diff **0**(id·`full_solution`·`slots`·`block_split`·`static_output`·`outputs`).
- `validate_concept.py` 게이트 통과. `concept.json`은 `binds_cells` 외 변경 0.
- `sync-viz-assets.py` 실행(model-studio 11파일) · `backend/scripts/seed.py` 재시드 OK
  (`ml.model-studio(in_review)`, roundtrip deep-diff 0).
- `check_prose_citations.py` — 라운드 전 5건 → 후 **3건**. 이번 라운드가 늘린 건 0이며, 남은 셋은
  검사기 자체의 알려진 한계다: `C=10`(9.6 `-reading`, 튜닝 실험값이라 code cell에 없음)·
  `C=1.0`(9.5 `-bridge`, 9.4 코드를 가리키는 절 간 참조인데 haystack이 절 단위)·
  `Z[1:]`(9.2 `-reading`, 코드는 `Z[1:, :dims]`). 셋 다 문면이 참이고, 검사기를 초록으로 만들려고
  참인 문장을 고치는 것은 이 챕터가 경고하는 바로 그 동작이라 손대지 않았다.

## 개념부 용어 정리 라운드 — "하네스"·"손잡이" 폐기 (2026-08-01, `concept.json` 전용)

사용자 지시로 **"하네스"는 `.md` 작업·의사결정 기록**이라는 새 뜻만 갖는다. 옛 뜻(배포를 막는
자동 검사)으로 쓰인 개념부 문면에서 낱말을 걷어 냈다. 검사가 하는 일 자체는 참이므로 내용은
그대로 두고 호칭만 바꿨다. **"손잡이 돌리기" 비유도 폐기** — 학습자가 실제로 타이핑하는 이름
(`하이퍼파라미터`/`파라미터`)으로 바꿨다. sklearn 생성자 인자면 하이퍼파라미터, 직접 쓴 상수나
표시 인자면 파라미터라는 노트북 쪽 구분을 따랐다. 이번 라운드는 **`notebook.json`을 열지 않았다**
(동시 작업 중). 개념부에 실습부의 새 뜻(`.md` 기록)을 새로 설명하지도 않았다.

**교체 6건** — 손잡이 5 + **노브 1**. 하네스 0. 개념부가 `k`를 세 번 "손잡이"로 부르고 같은 절
노트북 `-tuning`은 `n_neighbors`를 하이퍼파라미터로 부르던 갈림이 해소됐다.

- 9.1 소제목 `### k는 편향과 변동의 손잡이입니다` → `### k는 편향과 변동을 맞바꾸는
  하이퍼파라미터입니다`. 9.1 「사람이 고르는 손잡이」 → 「사람이 고르는 하이퍼파라미터」.
- **접기 제목 변경**: 「쉽게 풀어보기 — k가 '편향과 변동의 손잡이'라는 게 무슨 뜻인가요」 →
  「… k가 '편향과 변동을 맞바꾼다'는 게 무슨 뜻인가요」. 이 제목을 인용하는 하류는 없다
  (`편향과 변동` 전수 grep = 이 파일 2곳뿐).
- 접기 본문 「성능을 올리는 **노브**가 아니라 두 종류의 오류를 맞바꾸는 **손잡이**」 →
  「성능을 올리는 **값**이 아니라 … 맞바꾸는 **하이퍼파라미터**」. 이웃 배열 `M M B B B B B M B`와
  k별 표(1/3/5/9 → M/M/B/B)는 그대로다.
- 9.5 「손잡이가 $C$ 하나에서 $C$와 `gamma` 둘로」 → 「조정할 하이퍼파라미터가 …」.
- 자체완결 HTML `ml-07-01-k-vote.html`의 안내 문구 「k는 세부 설정이 아니라 매끄럽게 만드는
  손잡이입니다」 → 「… 경계를 매끄럽게 만드는 하이퍼파라미터입니다」 — 그림과 문면 일치.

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
| 9.2 | `recall 0.99` | 이 절 recall은 **정의상 1.0**이고 `04_eval_recall.py`는 빈 단계. `0.99`는 어디서도 재지 않음 | 수치를 지우고 "recall 이 높다는 것은"이라는 일반 서술로 — 문장의 논지는 유지 |
| 9.5 | `model_card.yaml`의 `stages` 키 | 실제 키는 `search`·`calibration`·`holdout`·`budget` | 순서 주장 자체는 참이므로 **키 이름만** 실제 키로 정정 |

`check_record_facts.py model-studio` 잔여 항목은 전부 **참**이다 — `|decision_function| < 1`은
같은 절 프롬프트·bridge 문면에 있고 `static_output`이 `test_inside_margin 7 of 114`로 뒷받침한다.
`GridSearchCV(cv=3)`는 코드 `GridSearchCV(base, {...}, cv=3, ...)`와 같은 뜻(문자열 형태만 다름).
`9.3`·`9.6`은 절 상호참조.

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

사용자 지시에 따라 9장의 `-prompt` 6개를 실제 사용자가 AI에 입력하는 짧은 요청으로 바꾸고,
각 요청 아래에 코딩 에이전트가 읽는 `.md`형 하네스를 분리했다. 프롬프트는 인용문이 아닌 일반
문단이며 `<span data-color="primary">**prompt &gt;**</span>` 표지만 색을 적용했다. 하네스는
절마다 `## 상황`·`## 계약`·`## 요구`·`## 금지` 네 섹션으로 통일했고, 기존의 회고성
`작업 기록`·`실험 과정`·후보 선택 서술은 삭제했다.

- `-reading` 6개는 서술형 개조식으로 압축하고, 실제 코드 한 줄은 `python`, 실제 출력은 `text`
  코드 영역으로 분리했다. 거리 스케일·학습 범위·마진·fold·Brier score·후보 비교의 위험과
  한계는 유지했다.
- `-tuning` 3개는 첫 실행을 출발점으로 두고 `**조정할 코드**` → 실측 3설정 표 →
  `**변화**`·`**대가**`·`**결정**` 순서로 재구성했다. 기존 수치와 채택 판단은 바꾸지 않았다.
- 코드 셀 12개 전체 JSON, 셀 id와 순서, `static_output`은 백업 대비 동일하다.

검증 결과 JSON 파싱, 셀 id·순서/코드 셀 직렬화 대조, 프롬프트 표지·하네스 4섹션,
읽는 법의 코드·출력 원문 대조를 통과했다. `check_prose_citations.py`의 현재 미해결 3건은 모두
이번에 수정하지 않은 기존 `-bridge` 셀이다. `check_tuning_tables.py`는 저장소가 지정한
`tools/viz/.venv/bin/python`이 없어 재실행하지 못했지만, 표 숫자와 재현 스크립트의 대응은 유지했다.
이번 작업 범위가 원본 6파일로 제한되어 프런트 미러 동기화와 브라우저 렌더 확인은 통합 단계에
남겼다. 하네스 파일명은 실제 경로라고 주장하지 않는 복사 가능한 예시 이름으로 두었다.

### 후속 범위 보정 — 삭제된 작업 기록 참조 정리

프롬프트 속 `.md`는 복사용 task spec이며 저장 위치가 정해진 실제 파일이 아니다. 따라서
`-structure`에 남아 있던 옛 decision-record 경로 5곳을 삭제하고 폴더 트리 연결선만 바로잡았다.
9.2·9.4의 끊어진 `아래 작업 기록` 두 문장은 물리 파일명이 아닌 **아래 하네스**를 가리키도록
정정했다. 결과적으로 9장 `notebook.json`의 `작업 기록`·`docs/decisions/`·`tasks/`는 모두 0건이다.

## 2026-08-01 critic 1차 FAIL 보정 — 재현 계약 복원

앞 라운드에서 “위험과 한계를 유지했다”고 적은 범위를 하네스의 **재현 계약까지 보존했다는
뜻으로 넓힌 것은 과도했다.** 9.4·9.5의 하네스를 압축하며 `test_size=0.2`·`stratify=y`·
`random_state=42`가 빠져 같은 train/test 분할을 재현할 수 없었고, 9.2에서는 exact-only 상태의
recall이 늘 1.0이라는 설명만 남고 게이트를 열어도 되는 전제 두 가지가 소실됐다.

이번 보정에서는 9.4·9.5의 정확한 분할 계약을 복원했다. 9.2에는 **ANN 색인이 실제로 도입되고
표본 질의 id 목록이 파일로 고정된 뒤에만** recall 게이트를 활성화하며, 그전에는
`04_eval_recall.py`를 빈 단계로 유지한다는 계약·금지를 구조와 하네스에 함께 복원했다.
자연어 프롬프트·읽는 법·튜닝·코드·출력은 바꾸지 않았다.

## 2026-08-02 선재 정합성 부채 재검증

이전 기록의 `check_prose_citations.py` 미해결 인용을 현재 검사기로 다시 대조했습니다. 9장의
파생값·설정 축약 표기는 산문 표기로 정리해 미해결 0건이 되었고, 튜닝 재현 스크립트 docstring의
폐기 용어 `손잡이`도 현재 명칭으로 통일했습니다. 계산 코드·실측 출력·셀 식별자는 바꾸지 않았습니다.
