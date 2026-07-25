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

## static_output 실측 재현 커맨드

env: py3.13.3 / numpy2.5.1 / pandas3.0.3 / sklearn1.9.0 (자료 참고값과 문자 단위 비교).

```
tools/viz/.venv/bin/python <각 셀 full_solution.py>   # 셀별 독립 실행(자료 설계 = 각 실습 자기완결)
```

- 12개 셀 전량 실행 결과가 자료 static_output과 **문자 단위 일치**(차이 0). stderr/경고 0.
- 셀별 실측 요약: c1 raw_order[1,2,4,5,3]/scaled_order[2,5,4,1,3] · c2 acc0.956 bal0.950 conf[[39,3],[2,70]] · c3 ratio 0.264/0.348/0.392 · c4 indices[0,77,25,108] · c5 vocab119 prior[-0.693,-0.693] · c6 acc0.750 · c7 SV32 margin0.326 acc0.974 · c8 mean0.971/0.972/0.966 · c9 best C10/gamma0.01 brier0.023 · c10 mb2.5/190.7/19073.5 SVops5928 · c11 kNN0.954/GNB0.926/SVM0.967 · c12 SVM/MultinomialNB/kNN-index.

## 자료 대비 보정 (블록 계약)

자료 slot 명세가 full_solution의 실제 줄바꿈/중복과 어긋난 곳을 **내용 불변·경계만 보정**(build-guide §3.2):

1. `ml-07-05-rbf-calibration` s1(GridSearchCV): 자료 slot은 한 줄로 적혔으나 full_solution은 2줄(`cv=3,`↵`scoring=...`). anchor를 full_solution의 실제 2줄 문자열로 확장(count==1).
2. `ml-07-05-kernel-cost` s2: 자료 block `n * n`이 full_solution에 2회(`n * n * 8 / 1024 ** 2` 안, `"pair_scores", n * n`)로 앵커 유일성 위반. anchor를 `"pair_scores", n * n`로 확장(count==1). 내용(=pair 수 계산)은 불변.
3. `ml-07-06-studio-benchmark` s2(models dict): 자료 slot 한 줄 vs full_solution 다줄 dict. anchor를 full_solution의 실제 다줄 dict 문자열로 확장(count==1).
4. `ml-07-06-selection-harness` s1·s2(if/return): 자료 slot 한 줄 vs full_solution 2줄(if↵return). anchor를 실제 2줄 문자열로 확장(count==1).

그 외 8개 셀은 자료 slot/block_split 그대로. reveal_on_complete=true(자료값), distractor·hints 없음(자료 미제공), 전 셀 단일 `variants.easy`.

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
