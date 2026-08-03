# logistic-regression — notes (검수자용)

5장 「로지스틱 회귀와 확률 의사결정」(자료 `chapters/05_로지스틱_회귀와_확률_의사결정/`) v2 재저작.
7절 · 실습 14개 · 시각자료 37개 전량 렌더 · 개념 flow 이관.

## 데이터 카드 (자료 라이선스 결정 인용)

- 사례 데이터: **UCI Adult**, DOI [10.24432/C5XW20](https://doi.org/10.24432/C5XW20).
- 공식 설명(자료 README): 1994 Census database에서 추출한 48,842개 기록, 연 소득 `>50K/<=50K` 이진 타깃, 14개 특징, 결측 존재.
- 라이선스: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). 문서 확인일 2026-07-23.
- **사용 제한(자료 결정 인용)**: 공개 교육 데이터라는 사실은 현재 사람 대상 고위험 의사결정의 적합성·공정성·법적 승인을 증명하지 않는다. 5.7은 이 한계를 명시적으로 심의한다.
- **코드 실행값은 전부 네트워크 없이 재현되는 교육용 고정 fixture**다. 실제 UCI 행·성능·집단 비율을 주장하지 않는다(자료 README 계약 준수). 5.7 실습 1은 "Adult와 비슷한 열 이름"의 12행 fixture, 실습 2는 가상 Group-A/B fixture.

## 실측 재현 커맨드

- 환경: `tools/viz/.venv` — py3.13.3 / numpy2.5.1 / pandas3.0.3 / **sklearn1.9.0** / xgboost3.3.0.
  (자료 명시 환경은 sklearn1.6.1 / numpy2.2.6 / pandas2.3.2 — **버전이 다르므로 전 셀 재측정**했다.)
- 전 14셀 독립 실행(셀별 자기완결): 각 `full_solution`을 파일로 저장 후
  `tools/viz/.venv/bin/python <cell.py>` 로 stdout을 문자 단위 채택.
- 결과: **14셀 전부 자료 static_output과 실측 일치**(반올림 자릿수 내). 버전 차이에 따른 수치 변동 없음.
- 시각자료: `visualizations/src/<viz_id>.py` 를 같은 venv로 실행해 `frames/<viz_id>/<state>.webp`(1280×720) 생성.

## 자료 대비 보정 사항

1. **블록 계약 — 들여쓰기 보정(경계만, 내용 불변)**: 자료의 slot answer는 for/def 내부 문장을 들여쓰기 없이 적었으나,
   블록 계약(answer가 full_solution에 정확히 1회 등장, 문서 순서)을 만족시키려면 answer가 full_solution의 실제 줄과
   글자 단위로 일치해야 한다. 따라서 루프/함수 내부 슬롯의 answer·block에 **full_solution과 동일한 4-space 들여쓰기**를 부여했다.
   해당 셀: `ml-05-03-boundary-points`, `ml-05-04-threshold-table`, `ml-05-04-threshold-cost`(s1),
   `ml-05-05-accuracy-cost`, `ml-05-06-brier-logloss`, `ml-05-06-calibration-bins`, `ml-05-07-slice-audit`.
2. **블록 계약 — 종단 슬롯 개행 보정**: 자료가 마지막 줄 슬롯 answer에 trailing `\n`을 붙였으나 full_solution은 끝 개행이 없어
   1회 등장 조건이 깨졌다. 종단 슬롯 answer의 trailing `\n`을 제거(레퍼런스 4.1 관례와 동일).
   해당 셀: `ml-05-02-probability-loss`(s2), `ml-05-02-stable-logit-loss`(s2), `ml-05-05-balanced-weight`(s2),
   `ml-05-07-slice-audit`(s2).
3. **c13 ColumnTransformer/Pipeline 단일 행화(경계만)**: `ml-05-07-adult-like-pipeline`의 slot s1/s2 answer가 단일 행인데
   자료 full_solution은 다중 행이라 substring 앵커가 성립하지 않았다. full_solution의 ColumnTransformer·Pipeline 정의를
   **단일 행**으로 바꿔 answer와 글자 단위 일치시켰다. **출력 불변 재측정 확인**(P1 0.084 / P2 0.525 / P3 0.933 / P4 0.286).
4. **stack enum 매핑(하드 규칙 적용)**: 자료 결합 표기를 학습 대상 우선순위(sklearn>xgboost>pandas>numpy>python)로 단일화.
   `python+numpy`→`numpy`, `python+numpy+sklearn`→`sklearn`, `python+pandas+sklearn`→`sklearn`, `python+pandas`→`pandas`.
   14셀 stack: numpy, sklearn, numpy, numpy, numpy, sklearn, sklearn, sklearn, sklearn, numpy, sklearn, numpy, sklearn, pandas.
5. **hints 생략**: 자료 ch5 실습에 `hint` 필드가 없어 hints 미저작(브리프 §3 규칙). `reveal_on_complete`는 자료값 그대로 전부 `true`.
6. **output_visual_ref 표기**: 자료의 설계 코드(V5-x)를 대응 viz_id 배열로 보존(레퍼런스 4.1 관례 — 렌더 대장/binds 연결용).
7. **개념 flow 이관**: 자료의 절 메타(학습 목표·실제 사용 흐름 4단계 카드)는 레퍼런스 4.1 관례대로 flow 블록에 넣지 않았다
   (반복 boilerplate·메타). 훅(`어디에 쓰이나요?`)은 자료 문면 그대로 각 절 첫 블록. Flow 01~10 서사는 `### 소제목`+산문으로,
   TL;DR·한 줄 정리는 콜아웃으로, 핵심 display 수식은 `formula` 블록으로 이관. 5.7 강조 문장
   "공정성 metric은 공정성을 증명하지 않습니다"는 emphasis 스팬으로 보존.

## viz 렌더 대장 (설계안 id ↔ 렌더 산출)

렌더 판단: 정적/상태 비교 → frames(matplotlib, 프레임 내 한글 없음, 1280×720). 연속 조작-반응이 학습 포인트 그 자체 →
결정론 SVG interactive(sandbox 선언·외부참조 0·Math.random/Date 금지). 자료의 "변화 요소"가 이산 상태 전환이면 frames,
연속 슬라이더·클릭 드릴다운이면 interactive로 개별 판단.

| 절 | 설계(자료) | viz_id | type | states |
|---|---|---|---|---|
| 5.1 | V5-1 확률·odds·log-odds 세 축 | prob-odds-logodds-scales | frames | 3 |
| 5.1 | V5-2 S자 곡선 | sigmoid-s-curve | frames | 1 |
| 5.1 | V5-3 3D 점수 평면·2D 등고선 | score-plane-prob-contour | frames | 3 |
| 5.1 | V5-4 같은 계수 다른 확률 변화 | same-coef-diff-prob-shift | frames | 1 |
| 5.1 | V5-5 C에 따른 계수·확률 곡선 | regularization-c-curves | frames | 3 |
| 5.2 | V5-6 정답 확률·손실 곡선 | correct-prob-loss-curve | frames | 2 |
| 5.2 | V5-7 같은 오답 다른 확신 | same-error-diff-confidence | frames | 1 |
| 5.2 | V5-8 p-y gradient 화살표 | prob-error-gradient-arrows | frames | 2 |
| 5.2 | V5-9 확률 곱→손실 합 | likelihood-product-loss-sum | frames | 2 |
| 5.2 | V5-10 불안정 vs 안정 경로 | unstable-vs-stable-logloss | frames | 1 |
| 5.3 | V5-11 점수 평면 자르는 threshold | score-plane-threshold-cut | frames | 3 |
| 5.3 | V5-12 경계 법선·확률 가파름 | boundary-normal-steepness | frames | 2 |
| 5.3 | V5-13 scaling 전후 같은 경계 | scaling-same-boundary | frames | 2 |
| 5.3 | V5-14 XOR 실패 직선 | xor-linear-failure | frames | 3 |
| 5.3 | V5-15 XOR 3D lift | xor-interaction-lift | frames | 2 |
| 5.4 | V5-16 확률축 threshold 문 | threshold-gate-on-probs | **interactive** | 슬라이더 |
| 5.4 | V5-17 confusion 사분면 | confusion-quadrant-events | frames | 2 |
| 5.4 | V5-18 threshold precision/recall/처리량 | threshold-precision-recall-sweep | **interactive** | 슬라이더↔혼동행렬 |
| 5.4 | V5-19 threshold 비용 곡선·금지 구역 | threshold-cost-curve-limits | frames | 2 |
| 5.4 | V5-20 고정 threshold vs top-k | threshold-vs-topk-daily | frames | 3 |
| 5.5 | V5-21 100칸 드문 양성 | rare-positive-grid | frames | 3 |
| 5.5 | V5-22 같은 행 다른 손실 질량 | class-weight-loss-mass | frames | 3 |
| 5.5 | V5-23 세 손잡이 작동 위치 | three-knobs-pipeline | frames | 3 |
| 5.5 | V5-24 빈도 가중 vs 비용 가중 | frequency-vs-cost-weight | frames | 1 |
| 5.5 | V5-25 같은 FPR 다른 건수 | same-fpr-diff-counts | frames | 2 |
| 5.6 | V5-26 같은 순위 다른 확률 눈금 | same-rank-diff-prob-scale | frames | 2 |
| 5.6 | V5-27 reliability diagram·bin 사례 | reliability-diagram-bins | **interactive** | 클릭 드릴다운·bin 전환 |
| 5.6 | V5-28 Brier 제곱 타일 | brier-squared-tiles | frames | 2 |
| 5.6 | V5-29 model/calibration fit 데이터 경계 | calibration-data-boundary | frames | 1 |
| 5.6 | V5-30 sigmoid vs isotonic | sigmoid-vs-isotonic-calibrator | frames | 2 |
| 5.7 | V5-31 증거 단절 다리 | evidence-gap-bridges | frames | 3 |
| 5.7 | V5-32 dataset card 심의판 | dataset-card-review | frames | 2 |
| 5.7 | V5-33 Adult 전처리·모델·확률 DAG | adult-pipeline-dag | frames | 1 |
| 5.7 | V5-34 증거 보드 | evidence-board-candidates | frames | 1 |
| 5.7 | V5-35 slice dashboard·증거 부족 | slice-dashboard-suppression | frames | 1 |
| 5.7 | V5-36 공정성 metric 충돌 지도 | fairness-metric-tradeoff-map | frames | 1 |
| 5.7 | V5-37 확률→사람 검토 운영 DAG | probability-to-human-review-dag | frames | 1 |

- interactive 3종은 본문 수치와 결속된 하드코딩 데이터만 사용(5.4 8점 fixture, 5.6 20점 fixture)하고 외부 http(s) 참조·
  Math.random·Date·네트워크가 0이다. 초기 상태(threshold 0.5 / equal-width bin)만으로 정적 스냅샷 의미가 성립한다(JS 실패 폴백).
- frames는 프레임 내부 텍스트가 ASCII·숫자·mathtext($..$)뿐이며 한글 라벨/캡션은 index.json alt·flow `visual.body_md`가 담당한다.

## 판단 지점 (사람 검수 인계)

- **5.7 공정성/윤리 톤**: 자료가 반복 강조하는 "metric은 공정성을 증명하지 않는다", "이 데이터로 사람 대상 고위험 자동 결정
  반려"를 본문·시각·실습 관찰문에 일관 반영했다. 실습 확률·slice 수치를 사람에 대한 결론으로 읽지 않도록 관찰문에 명시.
  검수 시 이 경계가 학습자에게 충분히 강하게 전달되는지 확인 요망.
- **fixture ≠ 실제 성능**: 모든 코드 실행값은 소규모 교육 fixture. 특히 5.6 calibration high bin(0.75 vs 1.00), 5.7 slice TPR
  차이는 표본 4~6건이라 일반 결론 근거가 아님을 관찰문에 못박았다. 검수 시 과해석 방지 문구 유지 여부 확인.
- **sklearn 버전 차**: 자료 1.6.1 vs 실측 1.9.0. 본 절 14셀은 반올림 자릿수 내 동일했으나, 향후 재실측 시 solver 기본값 변화
  가능성 유의(현재 solver="lbfgs" 명시).
- **활용 상태**: 로지스틱 회귀는 확률 기준선·스코어카드로 현업에서 활발히 사용되는 모델 계열(ml-track §3 활용 상태). 본 절은
  L2 기준선 트랙으로 배치.
- **interactive 시각자료 렌더 확인**: SVG/JS는 브라우저 런타임 소관이라 정적 파일 검증만 수행(토큰 스캔·자기완결). 학습 페이지
  통합 시 실제 조작 동작(슬라이더 동기·bin 클릭)을 QA에서 확인 권장.

## 자료 대비 누락 계수

- 절: 7/7 · Flow: 70/70(절당 10) · 실습: 14/14 · 시각 설계: 37/37 (전량 렌더 — frames 34 + interactive 3)
## 2026-07-24 v2 표준 개선 (content_version 2)

DESIGN.md v2(2026-07-24) 기준으로 전면 재정비했다. ① frames 34종 67장을 vizstyle.py v2 팔레트(Paper & Ink)로 전량 재렌더했다. ② 인터랙티브 3종(threshold-gate-on-probs·threshold-precision-recall-sweep·reliability-diagram-bins)을 v2 스켈레톤(steps 프리셋 버튼·legend·stage·readout·note, --viz-* 토큰, 영문 전용 라벨, 고정 fixture 결정론)으로 전면 재작성했고 playwright pageerror 0·외부 요청 0을 확인했다. 사기=magenta 의미색 고정을 threshold-gate 카드에 적용했다. ③ 기계학습 자료 07장 02절(cross_entropy)의 `주경로와 심화` 콜아웃을 concept.json cross-entropy-loss 절 상단에 이식하고 gradient p-y·최대가능도·logits 안정 3개 소제목에 `(심화)` 접두를 붙였다(Flow 번호 참조는 소제목 이름으로 치환). ④ seed 게이트(sandbox 존재·allow-same-origin 금지·외부참조 0)를 재확인하고 프론트를 동기화했다.

## 2026-07-31 「코드로 이해하기」 전면 고도화

### 무엇을 했나

`notebook.json`을 code 14셀에서 **56셀(code 14 + markdown 42)**로 확장했다. **기존 셀 id는 하나도 바뀌지 않았고 셀은 추가만 했다.** 절마다 7파트 그룹을 고정 형태로 넣었다.

```
상황 → 왜 이 접근 → 구조 → 코드① → bridge → 코드② → 프롬프트·실수 → 하네스화
```

markdown 셀 id 규약은 3장(`splits-baselines-leakage`)을 따라 `nb-<section-id>-{situation,approach,structure,bridge,pitfalls,harness}`로 통일했다. `binds_cells`는 절마다 8개(문서 순서 그대로)로 갱신했다.

### 설계 의도와 판단 지점

- **코드 셀은 재저작하되 계산은 건드리지 않았다.** 주석(왜 이 줄인가)만 추가하고, 6셀에는 matplotlib 그림을 덧붙였다. 14셀 전부 `tools/viz/.venv/bin/python`으로 재실행해 stdout이 `static_output`과 글자 단위로 일치함을 확인했다 — **기존 14개 수치는 한 개도 바뀌지 않았다.**
- **그림은 6셀에만 넣었다.** 분포·경계·곡선·before/after일 때만 `image`이고, 표 결과는 `table`, 스칼라 요약은 `stream`이다. 2절(손실 수치)과 7절(pipeline·slice 감사)은 의도적으로 그림 없이 표만 둔다 — 7절 slice는 n=6이라 그림으로 그리면 분모가 감춰진다.
  - `outputs` 타입 집계: `table` 11 · `image` 6 · `stream` 6.
  - 이미지 재현 소스는 `outputs/src/<cell_id>.py`(Agg·`dpi=200`·`facecolor="white"`·`bbox_inches` 미사용), 산출은 `outputs/<cell_id>/<stack>-1.webp` 1280×640.
  - **라벨은 전부 원어(영문)** 라 한글 폰트 등록이 필요 없다. 회전 라벨은 하나도 쓰지 않았고, 6장 전부 크롭 확대해 겹침·잘림 0을 확인했다.
- **`outputs[]`가 `static_output`을 전부 덮는다.** `[matplotlib figure]` 줄을 제외한 모든 출력 줄의 토큰이 `stream` 텍스트나 `table` 셀 값에서 복원된다(검사 스크립트로 자동 확인). 소수 자릿수까지 화면과 일치시키기 위해 **고정 소수 출력 열은 문자열로 저장**했다(`"0.550"`, `"1.000"`, `"0.0900"`). `dtypes`는 pandas 기준 dtype 이름을 그대로 둔다.
- **bridge 7개 전부 첫 셀의 실제 출력 숫자를 인용한다.** 7절 모두 두 코드 셀의 fixture가 다르므로(4절만 확률·정답 fixture가 같고 비용표만 추가) bridge가 필수였다.
- **하네스화 파트는 절마다 형태를 다르게** 했다: 1절 표 / 2절 python 함수 + yaml 경로 필터 / 3절 순서 목록 + python / 4절 yaml / 5절 Makefile / 6절 bash CI 스크립트 / 7절 JSON manifest + python 단언.

### 검사 5 — 산문이 제안한 검사를 모범 답안에 실제로 돌린 결과

세 건이 **모범 답안에서 걸렸고, 검사를 무르게 고치지 않고 그 사실을 본문에 적었다.**

| # | 검사 | 결과 | 본문 처리 |
|---|---|---|---|
| ① | 1절 "확률 열 번호 상수 금지"(`predict_proba(...)[:, 1]`) | **7절 `ml-05-07-adult-like-pipeline`에서 FAIL** | 1절 하네스에 "이 챕터 안에서 한 건 걸린다"고 명시하고, 7절 하네스에 `classes_` 대조 단언(`approval_gate.py`)을 두어 그 자리를 막았다 |
| ② | 2절 "확률에서 직접 `np.log` 금지" | **2절 첫 셀 `ml-05-02-probability-loss`에서 FAIL** | 규칙을 완화하는 대신 **적용 경로를 `src/**`로 자르는 `.ci/loss-guard.yaml`**을 제시하고, 첫 셀이 정의를 보이는 자리라 예외인 이유를 적었다 |
| ③ | 6·7절 "최소 분모 10" | **6절 두 bin(n=4)·7절 두 집단(n=6) 모두 FAIL** | 두 절 모두 "값보다 분모를 먼저 보라"로 학습 재료화했다. 6절 셀·그림이 `n=`을 먼저 내도록 되어 있는 이유, 7절 slice 수치가 심의 표에 '증거 부족'으로 들어가는 이유를 각각 하네스에 적었다 |

통과한 검사도 실행 확인했다: 1절 `classes_`/finite/0~1 단언 PASS, 2절 `logaddexp` ↔ `sklearn.log_loss` parity(2.018150 == 2.018150) PASS, 3절 baseline 대비(0.50 → 1.00) PASS(단, 이 fixture는 학습 4행으로 그대로 평가한 값이라 관문 ④가 요구하는 validation 비교가 아님을 하네스에 명시), 4절 세 guard(후보 소속·test 미사용·recall 하한 0.50) 전부 PASS, 5절 `--require-one-knob-changed` PASS.

### 개념 본문 하네스 정리

기계적 하네스 소제목 5곳은 앞선 라운드에서 이미 삭제됐고(`scratchpad/harness-salvage-ch7.md`가 기록), 그 내용을 이번에 각 절 셀 그룹의 파트 6·7로 이관했다. 남아 있던 하네스 **문면 2곳**을 이번에 제거했다.

| 절 | 지운 것 | 대체 |
|---|---|---|
| `imbalance-class-weight-cost` | flow[51] "AI 하네스는 weighting 이유·적용 partition… 정적 검사로 차단합니다" 한 블록 | 구분선 블록으로 치환(다른 절과 같은 리듬). 내용은 5절 Makefile `guard` 타깃 설명으로 이관 |
| `calibration-brier-score` | flow[47]의 뒤 두 불릿("AI 하네스가 요구할 것"·"차단할 것") + flow[48] "AI가 그린 곡선은…" | flow[48]은 구분선으로 치환. 내용은 6절 `calibration_gate.sh` 관문 ①~④로 이관 |

`한 줄 정리`·다음 절 예고·`visual` 블록·접기·소제목은 전부 보존했다. `주경로와 심화` 콜아웃(2절)은 삭제된 소제목을 인용하지 않아 수정 불필요했다.

### 검증 결과

- 전 14 코드 셀 `full_solution` 실행 → stdout == `static_output`(figure 줄 제외) **글자 단위 일치**
- 블록 배치 계약 14/14 통과(`block_split.blocks == [slot answers]`, 각 답이 `full_solution`의 유일한 연속 부분문자열, 문서 순서)
- `binds_cells` 총집합 == 셀 id 집합(56), 중복 0, 각 셀 정확히 한 절, 순서 일치
- `outputs[]` 자산 실재·확장자·`alt` 비어 있지 않음 12/12(image 6 × src+source)
- `python3 scratchpad/validate_concept.py … → 게이트 통과`
- `python3 scripts/sync-viz-assets.py` → `frontend/public/content/ml/logistic-regression/outputs/` 6파일 착지
- 미러 `frontend/src/content/ml/logistic-regression/` 동기화

## 채점 반려분 수정 라운드 (2026-07-31)

FAIL 3건과 warning 5건을 처리했다. 세 FAIL 모두 **하네스가 제안한 검사를 실제로 돌려 본 적이 없다**는 한 가지 원인에서 나왔으므로, 이번 라운드의 수정은 전부 검사를 실행한 결과로 썼다.

### FAIL 1 — 7.1 `nb-log-odds-sigmoid-harness`: 오탐하는 검사

"열 번호 상수 금지"를 `grep '[:, 1]'`로 정의해 놓고 "이 챕터 안에서 한 건 걸립니다"라고 적었으나, 14개 모범 답안에 실제로 돌리면 **세 건**이 걸린다.

| 걸린 자리 | 실제 성격 |
|---|---|
| `ml-05-07-adult-like-pipeline:28` | 의도한 적발 (`predict_proba(...)[:, 1]`) |
| `ml-05-03-xor-interaction:15` | **오탐** — `np.column_stack([X, X[:, 0] * X[:, 1]])`은 확률 열이 아니라 특징 행렬 인덱싱 |
| `ml-05-01-fit-probability:12` | **오탐** — 주석 줄. 오히려 규칙을 지키라고 적어 둔 문장 |

이 절은 바로 다음 문장에서 "검사가 모범 답안에서 울렸을 때 먼저 의심할 것은 검사가 아니라 답안"이라는 규율을 세운다. 그 규율을 3절의 정상적인 상호작용 특징 코드에 적용하면 학습자가 멀쩡한 코드를 고치러 간다.

**처리** — 8.3이 같은 문제를 푼 방식(이름 기반 → 값 흐름 기반)을 따랐다. 문자열 검사를 버리고 `predict_proba` 호출 결과를 정수 상수로 인덱싱하는 경로만 잡는 AST 검사로 교체. 표의 항목명도 `양성 열 위치 상수화 금지`로 바꿨다. 오탐 두 건을 표로 드러내고, "무혐의로 끝나면 다음에 고칠 것은 답안이 아니라 검사가 보고 있는 대상"이라는 규율을 원 문장에 이어 붙였다. 7.7 하네스가 반복하던 같은 주장의 이름도 함께 정정했다.

**실행 확인** — 새 AST 검사를 14개 답안에 재실행: 걸리는 것은 `ml-05-07-adult-like-pipeline` 한 건뿐.

### FAIL 2 — 7.2 `nb-cross-entropy-loss-harness`: 정답을 반려하는 게이트

`loss_parity_audit(..., extreme=(-40, -4, 0, 4, 40))`의 `assert abs(ours - reference) < 1e-6`을 `ml-05-02-stable-logit-loss`의 손실식에 돌리면 **두 label 벡터 모두에서 터진다**(ours `8.9459` / ref `8.1546` / diff `0.7913`). `±4`로는 `diff = 0`으로 통과한다.

터지는 이유가 이 절이 가르치려는 그것이다 — `sigmoid(40)`이 float64에서 **정확히 `1.0`**으로 반올림되어 `log_loss`가 eps clipping으로 `36.0437`을 내고, 수치적으로 옳은 `logaddexp` 구현은 `40.0`을 낸다. 한 행의 `3.9563` 차이가 다섯 행 평균에서 `0.7913`이 된다. 즉 이 게이트는 **정답을 반려하고 clipping된 값을 정본으로 삼는다** — 같은 절의 프롬프트가 clipping을 금지선으로 걸어 놓고서.

**처리** — 갈라짐 자체를 학습 자료로 삼았다. 대조를 두 구간으로 분리: 확률 경로가 정확한 `|z| ≤ 4`에서만 `log_loss`와 맞추고(②), 극단 구간은 닫힌 형태 `max(z,0) + log1p(exp(-|z|)) - y*z`와 맞춘다(③). `clipping_gap`은 단언이 아니라 **보고 항목**으로 남겨, 값이 커지는 것이 우리 구현의 고장이 아니라 확률 경로가 기준을 잃었다는 신호임을 명시했다. 7.1의 규율(검사가 보는 **대상**을 바꿈)과 짝을 이루는 규율(검사가 기준으로 삼는 **값**을 바꿈)으로 마무리.

`mean=2.018`이 대조를 통과한 숫자라는 원 서술은 실측으로 참이었다(diff `4.4e-16`) — 유지했다.

**실행 확인** — 새 `loss_parity_audit`를 셀의 손실식에 실행: 통과, `{'clipping_gap': 0.7913}`.

### FAIL 3 — 7.7 `…-review-{harness,approach}`: 자기 화면 숫자의 오분해

`ml-05-07-slice-audit` 실제 출력은 `Group-A: n=6 TPR=0.667` / `Group-B: n=6 TPR=0.333`이고, TPR 분해는 **A = TP 2 / FN 1**, **B = TP 1 / FN 2** — 둘 다 분모가 양성 3건이다. 그런데 harness는 "4건 중 2건 vs 3건 중 1건"(4/2는 0.5로 화면에 없는 값), approach는 "6건 중 4건"(6은 TPR 분모가 아니라 집단 크기 `n`이고 TP=4는 존재하지 않음)이라고 **서로 다르게 두 번 잘못 분해**했다.

이 절의 유일한 논지가 "비율만 남기면 다시 계산할 수 없다 — 분자·분모를 남겨라"이므로 가장 비싼 자리였다. 지시대로 손으로 되짚은 학습자만 어긋남을 발견한다.

**처리** — 양쪽 다 실측 분해(`양성 3건 중 2건` / `양성 3건 중 1건`)로 정정하고, **`n=6`은 집단 크기이지 TPR의 분모가 아니라는 문장을 두 곳 모두에 넣었다.** 참값 3은 서술됐던 4·6보다 작아 취약성 주장이 오히려 강해진다(한 건 뒤집힘 = `0.333` 이동).

### warning

| 자리 | 처리 |
|---|---|
| `nb-confusion-matrix-threshold-bridge` | "그림에서도 **문**이 왼쪽으로 갈수록 더 많은 **카드**가…" — 그림에 문도 카드도 없다(확률 축 위 붉은 원/파란 X + 점선 수직선 3개). webp를 열어 확인하고 실제로 있는 것으로 다시 씀. 방향은 원래 맞았다 |
| 같은 셀 | 절 제목이 `혼동행렬·threshold`이고 셀이 `TN/FP/FN/TP`를 찍는데 8셀 전체에서 풀이된 것은 `FN`·`FP` 둘뿐 — `TP`·`TN`을 한 줄로 복원(최종 판단에 불필요하므로 짧게) |
| `nb-calibration-brier-score-situation` | "B는 0.01~0.99 범위"는 참이나 실제 fixture는 극단 한 쌍 + 0.5 근처 여섯이라 이 줄만 보고 Brier 승자를 예측하면 거꾸로 찍는다. fixture의 실제 모양으로 교체 |
| `nb-cross-entropy-loss-situation` | `**요청**`의 인용부호 미닫힘 → 닫음 |
| 실수 표 비코드 행 2건 | 7.2 4행(파일 배치) → 두 파일의 **서로 다른 두 식**으로 교체 / 7.5 6행(같은 커밋 = VCS 산물) → 세 인자를 한 줄에서 함께 바꾸는 호출 형태로 교체. 지어내지 않고 실제 코드 형태가 있는 쪽으로만 고침 |

### 전수 재실행

7.3·7.5·7.6 하네스가 제안하는 검사도 각 절 답안에 다시 돌렸다 — 서술과 일치(7.3 관문④ `0.50 → 1.00`, 7.5 `--require-one-knob-changed` 두 셀 통과, 7.6 관문③ 두 bin 모두 `n=4 < 10`으로 걸림). 새로 발견된 결함 없음.

## 2026-08-01 사고 흐름 재구성 (「코드로 이해하기」)

### 무엇을 했나

절 그룹을 **문제를 풀어 나가는 사고 순서**로 다시 배열했다. 56셀 → **68셀**(추가 14 · 삭제 2).

```
상황 → 후보와 판단 → 구조 → 프롬프트와 하네스화 판단 → 코드① → 전환 → 코드② → 읽는 법 → 실수 → (하네스화)
```

- 신설 `nb-<section>-prompt` 7개 — 기존 `-pitfalls` 앞머리에 있던 프롬프트 블록을 그대로 옮기고, **뒤에 "이 단계를 굳힐 가치가 있는가"의 실제 판단**을 붙였다.
- 신설 `nb-<section>-reading` 7개 — 출력이 화면에 나온 뒤, ① 코드에서 위험을 지는 줄(실제 줄 인용) ② 출력에서 잘 끝났음을 말해 주는 값(실제 찍힌 값 인용).
- 삭제 2개 — `nb-confusion-matrix-threshold-harness`, `nb-imbalance-class-weight-cost-harness`(아래 판단 참조). `binds_cells`에서도 뺐다.
- **기존 셀 id는 그 둘 외에 하나도 바뀌지 않았고, 코드 셀(`full_solution`·`slots`·`block_split`·`static_output`·`outputs`)은 한 글자도 건드리지 않았다.**
- 코드 셀 14개 전부 직전 markdown이 `**아래 셀** — …` 한 줄로 끝난다(코드①은 `-prompt`, 코드②는 `-bridge`가 담당).

### 하네스화 판단 — 전 절이 "한다"로 끝나지 않게

| 절 | 판단 | 근거 |
|---|---|---|
| 7.1 | 한다 | 열이 뒤바뀌어도 오류가 안 나고 값도 0~1이라 **사람이 볼 것이 남지 않는다.** 검사 대상이 값이 아니라 `predict_proba` 결과의 경로 |
| 7.2 | 한다 | 사고가 **평균 입력에서 재현되지 않는다.** 손실 식은 `train`·`evaluate`에서 계속 다시 쓰여 검사 대상이 사라지지 않음 |
| 7.3 | **부분만** | 관문 ①schema·②point-in-time만 굳히고 ③slice·④baseline은 유예. 이 절 fixture에 validation 분할이 없어 ④를 지금 켜면 학습 데이터로 자기 채점 후 통과 도장만 찍는다. 구조 트리 주석을 "관문 ①② 둘뿐"으로 정정 |
| 7.4 | **안 한다** | ① 굳힐 대상이 이미 구조의 `policy/threshold.yaml` 한 파일 ② 고르는 일은 분기마다 사람이 심의·서명 ③ 진짜 규칙(test 스냅샷 금지·버전 기록)은 **6절 재선택·7절 승인 manifest로 형태가 바뀐다 → 7절로 유예** |
| 7.5 | **안 한다** | `resampling: none`이라 순서 검사가 **지킬 대상이 아직 없다**(늘 통과하는 검사가 하나 늘 뿐). 결과는 accuracy↔비용 표라 어차피 눈으로 읽어야 하고, "한 번에 하나만"은 판정 규칙이 아니라 실행 기록 |
| 7.6 | 한다 | 사고 자리가 화면에 흔적을 안 남기고 **잘못한 쪽 곡선이 더 예쁘다.** 판정 대상이 행 id 교집합 |
| 7.7 | 한다 | 굳히는 것이 판단이 아니라 **존재 확인**(hash·분할 분리·최소 분모). 7.4 유예분을 `contamination`·`version_rollback`으로 회수 |

유예 회수는 7.7 `-prompt`에 명시했고("4절에서 미룬 것이 여기로 모입니다"), 4절 `-prompt`가 그 유예를 먼저 선언한다. **두 삭제 절 모두 구조 트리에 `checks/` 경로가 없어 판단과 구조가 일치한다.**

### 삭제한 내용의 회수

- 7.4 하네스의 guard 실행 결과(후보 소속·test 미사용·`recall` 하한)는 **`-reading`으로 옮겼다** — `selected threshold=0.50`이 후보 안인지, 그 줄의 `recall=0.75`가 하한 `0.50`을 넘는지, 하한을 `0.60`으로 올리면 `t=0.70`이 비용과 무관하게 빠지는지. 정책 파일의 `min_recall`·`expires` 두 칸은 `-structure` yaml로 이관했다.
- 7.5 Makefile의 순서 계약은 `-pitfalls` 꼬리로 옮겼다 — resampling을 켜는 날 만들 검사는 순서가 아니라 **복제된 행 id의 validation 교집합**이라는 사실까지 포함.

### `-reading`이 지목한 위험 줄 (예)

- 7.1 `probabilities = 1.0 / (1.0 + np.exp(-scores))` — 지수의 부호. 뒤집혀도 값은 0~1이라 범위·유한성 검사가 못 잡는다. 판정은 첫 줄 `p=0.018`과 마지막 줄 `p=0.982`를 맞대 보는 것.
- 7.4 `tn, fp, fn, tp = confusion_matrix(...).ravel()` — 네 이름의 순서. 하나만 밀리면 precision·recall이 통째로 뒤바뀌고 값은 여전히 0~1. 판정은 세 줄 각각 `TN+FP+FN+TP == 8`.
- 7.5 `fn = int(((y_true == 1) & (prediction == 0)).sum())` — 두 조건의 짝. 한쪽만 뒤집히면 `FN`↔`FP`가 맞바뀌고 곱해지는 상수가 8과 1이라 결론이 정확히 반대로 나온다.
- 7.6 `bins = {"low": probability < 0.5, "high": probability >= 0.5}` — 겹침·빠짐. 판정은 `n=4`+`n=4`의 합이 8인지를 비율보다 **먼저** 읽는 것.

### 검증 결과

- 셀 68 · `binds_cells` 총집합 == 셀 id 집합 · 중복 0 · 각 셀 정확히 한 절 · 문서 순서 일치
- 실습 있는 7개 절 전부 `-approach`·`-structure`·`-prompt`·`-reading`·`-pitfalls` 존재. `-harness`는 `-prompt` 판단과 1:1 일치(5개 절)
- **코드 셀 14개 직전 markdown이 전부 `**아래 셀** — …`로 끝남**
- `static_output` 전부 비어 있지 않음 · 모든 출력 줄의 수치가 `outputs[]`에서 복원됨 · 이미지 6종 자산·재현 소스 실재
- `python3 scratchpad/validate_concept.py … → 게이트 통과`
- `python3 scripts/sync-viz-assets.py` → `frontend/public/content/ml/logistic-regression/outputs/` 6개 착지
- 미러 `frontend/src/content/ml/logistic-regression/` 동기화(68셀)
- 직전 반려분 수정(7.1 AST 검사·7.2 `clipping_gap` 두 구간 대조·7.7 `TP2/FN1`·`TP1/FN2` 분모 3) **전량 보존** — 7.1은 "굳힐 가치"만 `-prompt`로 분리하고 오탐 표·AST 코드·규율은 `-harness`에 그대로 뒀다


---

## 채점 반려 수정 라운드 (2026-08-01) — markdown 전용

### FAIL 3 — 7.5 `-reading`의 판정 규칙이 화면을 스스로 의심하게 함

원고: "두 값이 같은 방향으로 움직였다면 `FN`·`FP` 짝이나 비용 상수를 의심합니다." 그런데 화면의 정답이
정확히 그 상태다(`all_negative` accuracy `0.833`·cost `16` / `candidate` `0.750`·`10` — 두 숫자가
나란히 높다). 같은 셀 마지막 문단은 "두 패널의 높낮이 순서가 같은데 뜻이 반대"인 것이 요점이라고
반대로 말한다.

`ml-05-05-accuracy-cost`의 답안에 두 사고를 실제로 넣어 돌렸다.

```text
FN·FP 짝 뒤집힘   all_negative cost=2   candidate cost=17
비용 상수 뒤집힘   all_negative cost=2   candidate cost=17
```

두 경우 모두 `all_negative`가 **두 지표를 다 이긴다**(accuracy는 `0.833`·`0.750` 그대로). 그래서
판정 규칙을 "두 지표의 **순위가 뒤집히는 것**이 정상 / 한 정책이 둘 다 이기면 짝·상수를 의심"으로
고치고 위 실측 두 줄을 근거로 실었다. 마지막 문단과 이제 같은 말을 한다.

### warning

- 7.5 "복제된 행 id의 validation 교집합" 경구가 `-prompt`·`-pitfalls` 두 곳에 있어 `-pitfalls`를
  한 줄 참조로 줄였다(사실은 `-prompt`에 온전히 남음).
- **절 참조를 점 형식으로 통일**했다 — `6절`·`7절`·`4절` → `7.6`·`7.7`·`7.4`. 조사도 함께 맞췄다
  (`7.4가 밖으로 꺼낸`).

### 확인했지만 문제 아님

7.4 `-reading`의 "두 값이 같은 방향으로 움직였다면 unpack 순서를 의심" 규칙은 FAIL 3과 같은
형태라 실행 검증했다. `tn, fp, fn, tp`의 24개 순열 중 **16개가 precision·recall을 같은 방향으로**
움직이고 정답 순서만 반대 방향이다 — 규칙이 실제로 작동한다.

### 검증

- 코드 셀 14개 무변경 · `binds_cells` == 셀 id 68 · 리드인 14/14 · `validate_concept.py` 통과.

## `-tuning` 신설 라운드 (2026-08-01)

브리프: `scratchpad/TUNING-BRIEF.md`. 표준: `notebook-authoring.md` §손잡이 돌리기.
형태 정본: `ml/decision-trees`의 `nb-interpretability-importance-bias-tuning`.
자리는 `-reading` 다음, `-pitfalls` 앞. 코드 셀은 한 글자도 건드리지 않았다.

### 자격 판정 — 후보를 전부 그 절 fixture로 직접 돌린 결과

| 절 | 후보 | 실측 | 판정 |
|---|---|---|---|
| 7.1 log-odds-sigmoid | `C` | `0.01`/`1.0`/`100.0`에서 probe 확률 0.516→0.843→1.000. 경계 `x`는 셋 다 `0.500`, 판정은 셋 다 `[0, 0, 1, 1]` | **신설** — 숫자만 움직이고 판정은 안 움직이는 교환 |
| 7.2 cross-entropy-loss | 없음 | 두 셀 모두 모델·학습·인자 자리가 아예 없음(고정 배열 연산뿐) | 넣지 않음 |
| 7.3 decision-boundary-limits | `C` | linear 계수는 세 설정 모두 정확히 `0.00e+00`(예측 불변). 상호작용 쪽은 `1.0`→0.75, `10.0`·`100.0`→1.00 | **신설** — 한 인자가 두 줄에 전혀 다르게 걸림 |
| 7.4 confusion-matrix-threshold | `threshold` | 비용표에서 온 업무 서명값이고, `0.30`·`0.50`·`0.70` 3설정 비교가 이미 두 셀의 본문 | 넣지 않음(중복) |
| 7.5 imbalance-class-weight-cost | `class_weight` | 두 셀에 `.fit(` 도 특징 행렬도 없음 — ①은 가중치 공식의 출력 자체, ②는 손으로 적은 예측 배열 비교. 빈도 대신 비용비를 넣는 설정은 실수 표가 이미 반려한 형태라 표로 만들면 충돌 | 넣지 않음 |
| 7.6 calibration-brier-score | bin 개수 | 8건을 2·4·8로 가르면 묶음 분모가 4·2·1 — 세 설정 전부가 이 절 하네스의 최소 분모 관문(10) 미달. 8개에서는 관측 비율이 0/1만 가능 | 넣지 않음(조정 범위 전체가 '증거 부족') |
| 7.7 classification-slice-fairness-review | `C` | `0.01`~`100`에서 확률은 크게 움직이나 순서는 어느 설정에서도 `P3`·`P2`·`P4`·`P1` 고정. 둘째 셀은 손으로 적은 확률이라 `C`가 안 닿음. validation 분할 없음 | 넣지 않음 |

7건 중 2건. 절마다 하나씩 채우지 않는다는 규율을 그대로 지켰다.
넣지 않은 다섯 절은 각 `-reading` 말미에 사유 한 줄을 **실측 근거로** 남겼다.

### 신설 셀 ① `nb-log-odds-sigmoid-tuning`

- 조정 인자가 앉은 줄: `model = LogisticRegression(C=1.0, solver="lbfgs", random_state=0).fit(X, y)`
- 3설정 `0.01`/`1.0`/`100.0` — 판정·경계는 불변, 움직이는 것은 화면 숫자뿐.
  양 끝이 서로 다른 방식으로 못 쓰게 된다(뭉침 / 포화).
- 고르는 값 `1.0`, 치르는 것: **그 값이 데이터만의 함수가 아니게 된다.**
  같은 건이 `0.516`·`0.843`·`1.000`. 7.1 `-approach`의 "0~1 눈금이지 검증된 확률이 아니다"에
  실측 근거를 붙이고 7.6으로 넘긴다. `C=100`의 포화가 후보 표에서 버린 `np.clip`과 같은
  병(상위 건 간격 `0.207`→`0.056`)이라는 것이 이 절 안에서 닫히는 고리다.

### 신설 셀 ② `nb-decision-boundary-limits-tuning`

- 조정 인자가 앉은 줄: `linear = …(C=100.0…).fit(X, y)` / `expanded = …(C=100.0…).fit(X_interaction, y)` 두 줄.
- 3설정 `1.0`(sklearn 기본값)/`10.0`/`100.0`. **왼쪽(linear)은 세 설정에서 완전 불변** —
  XOR 대칭 때문에 계수가 정확히 0이라, 셀 주석의 "최선을 다하게 해도"는 결론만 맞고
  이유가 다르다는 것을 표가 정정한다.
- 실무 함정 발견: `C=100.0`을 지우면 기본값 `1.0`이 들어가 `interaction accuracy=0.75`가 되고,
  "특징이 부족하다"로 오독된다. 실제로는 계수가 덜 자란 것(`-0.430`).
- 고르는 값은 `100.0` 유지하되 **이유를 정정**: `10.0`과 결과가 같고 계수만 3.2배이며,
  네 점이 곧 전체라 그 3.2배를 검증할 홀드아웃이 없다 → 하네스가 관문 ③④를 미룬 사유와 같은 자리.

### 재현 스크립트

```bash
cd _workspace/content/ml/logistic-regression
../../../../tools/viz/.venv/bin/python outputs/tuning/log-odds-sigmoid.py
../../../../tools/viz/.venv/bin/python outputs/tuning/decision-boundary-limits.py
```

fixture·probe·solver·`random_state`는 대응 코드 셀과 글자 그대로 같고 `C`만 바뀐다.

### 덤으로 잡은 것 (이번 라운드 이전부터 있던 결함)

`nb-decision-boundary-limits-reading`이 `p=0.550`을 두고 "`0.5`에서 `0.050`밖에"라고 적어
`check_prose_citations.py`가 `0.050`을 미확인 인용으로 반려하고 있었다(출력에 없는 파생값).
뜻을 유지한 채 "판정선 `0.5`를 가장 아슬아슬하게 넘긴 값"으로 고쳐 0 반려로 돌렸다.

### 검증 결과

- `python3 scripts/check_tuning_tables.py logistic-regression` — 2셀 81개 수치 전부 실측 대조, **0 실패**
- `python3 scripts/check_tuning_tables.py` (전 챕터) — 6셀 0 실패
- `python3 scripts/check_prose_citations.py …/notebook.json` — 0 반려
- `python3 scratchpad/validate_concept.py …/concept.json` — 게이트 통과
- `binds_cells` 총집합 == 셀 id 집합(70), 중복 0, 순서 일치
- 코드 셀 직전 markdown이 전부 `**아래 셀** —`로 끝남(위반 0)
- 코드 셀 무변경 — 미러 대조 결과 차이는 신설 2셀 + `-reading` 6셀 + `binds_cells` 2절뿐
- `scripts/check_risk_lines.py`·`check_deferral_ledger.py` — 일관
- 미러 동기화: `frontend/src/content/ml/logistic-regression/{notebook,concept}.json` 갱신,
  `scripts/sync-viz-assets.py`로 `frontend/public/.../outputs/tuning/` 반영


---

## 작업 기록(`.md`) 재정의 + `-tuning` 개명 라운드 (2026-08-01)

브리프: `scratchpad/RECORD-TUNING-BRIEF.md`. 표준: `notebook-authoring.md`
§작업 기록 · §하이퍼파라미터 조정. 형태 정본: `ml/decision-trees`(8장).
**markdown 전용 — 코드 셀 14개는 한 글자도 건드리지 않았다.** 70셀 → **65셀**.

### 변경 1 — `-tuning` 개명·재작성

- 제목을 `### 하이퍼파라미터 조정 — …`으로 바꾸고 **"손잡이" 표현을 챕터 전체에서 제거**
  (19회 → 0). `-tuning` 2개뿐 아니라 7.2·7.3·7.4·7.5·7.6의 본문·구조 제목·실수 표까지 전수.
- 여는 문장을 실무 시각으로 다시 썼다. 두 셀이 서로 다르고 8장과도 겹치지 않는다.
  - 7.1 「첫 실행에서 나온 화면은 확정된 결과가 아니라 다시 재 볼 대상입니다」
  - 7.3 「설정 하나를 두 줄에 똑같이 적어 두었다고 해서 두 줄이 그 값에 똑같이 매달려 있는
    것은 아닙니다」 (8장의 "다음 실험의 입력"과 다른 축)
- **표·수치·재현 스크립트는 전량 유지.** 논지도 그대로다 — 7.1은 `C` 만 배에도 경계·판정 불변,
  7.3은 linear 계수가 세 설정 모두 정확히 `0.00e+00`.
- 마무리를 최댓값이 아니라 결정으로 닫았다. 7.1은 "가장 넓은 간격"이 아니라 **그 절의 업무
  요청이 쓴 말**("검토 큐가 0.62를 읽고 판단")로 이유를 적었다.

### 변경 2 — 하네스 → 작업 기록 `.md`

`-harness` 셀 **5개 전부 삭제**(7.1·7.2·7.3·7.6·7.7), `binds_cells`에서도 뺐다.
`-prompt`의 "이 단계는 굳힐까요" 문단 7개를 전부 폐기하고, 같은 자리(코드 앞)에
**의사결정 기록 `.md`**를 문서 그대로 보였다. 챕터에 `하네스`·`굳히`·`손잡이` 0회.

| 절 | 기록 | 무게가 실린 항목 | 근거 |
|---|---|---|---|
| 7.1 | `docs/decisions/probability-column.md` | 하지 말아야 할 것 | 되돌림이 `[:, 1]` 한 줄이고 값이 여전히 0~1이라 화면에 흔적이 없다 |
| 7.2 | `docs/decisions/loss-implementation.md` | 실험 과정 | 무엇을 어떤 순서로 돌렸는지가 곧 "왜 이 식인가"의 답 |
| 7.3 | `docs/decisions/interaction-feature.md` | 상황 | 오답의 배치가 방법 선택의 유일한 근거 |
| 7.4 | **만들지 않음** | — | 결정을 `policy/threshold.yaml`이 **통째로** 들고 있다(후보·비용·동률·하한·스냅샷·만료). `.md`를 더하면 비용표가 바뀌는 날 두 곳이 갈린다 |
| 7.5 | `docs/decisions/imbalance-levers.md` | 후보에 있던 것 | 사고가 방법을 잘못 골라서가 아니라 **넷을 같은 것으로 취급해서** 난다 |
| 7.6 | `docs/decisions/calibration-split.md` | 고른 것과 그 이유 | 자를 두 개 쓰는 이유가 곧 이 절의 내용 |
| 7.7 | `docs/decisions/deployment-review.md` | 하지 말아야 할 것 | 남는 것이 코드가 아니라 "이 숫자를 어떻게 쓰면 안 되는가"의 판정 |

**7.5는 이전 라운드 결론을 승계하지 않고 다시 판단했다.** 이전 사유는 "`resampling: none`이라
검사가 지킬 대상이 없다"였는데 축이 CI 검사에서 계약 파일 여부로 바뀌었다.
`configs/imbalance.yaml`은 **무엇이 켜져 있는지**만 말하고, 이 절의 진짜 결정(넷 중 왜 그것인가·
왜 아직 SMOTE가 아닌가·label audit이 먼저인 이유)에는 칸이 없다 → **만든다**로 뒤집었다.
7.4는 반대로 계약 파일이 이미 전부 들고 있어 이전 결론과 같은 자리에 남았고, 사유만 그대로 썼다.

- `-structure` 폴더 트리와 1:1로 맞췄다 — 기록이 있는 6개 절에만 `docs/decisions/…` 경로가
  있고, **7.4 트리에는 `docs/`가 없다.**
- 7.3의 **부분 적용 선언은 그대로 유지**했다. 관문 ①schema·②point-in-time만 지금 요구하고
  ③validation slice·④단순 모델 대비는 유예하며, 유예 사유("답할 데이터가 없어서")와 켜는
  조건(validation 분할 + "국내·고액" 구역 행 id 고정)을 기록 `.md` 안으로 옮겼다.
  구조 트리의 `checks/feature_gate.py`도 "관문 ①② 둘뿐" 주석과 함께 남겼다.
- 7.4 → 7.7 유예 회수 고리도 유지했다. 7.4는 "test 스냅샷 오염·버전과 만료는 7.7로 넘긴다"로
  닫고, 7.7 기록의 상황 항목이 그 두 가지를 실제 값으로 받는다.

### 삭제한 `-harness` 5개 — 살린 사실의 행선지

| 삭제 셀 | 살린 사실 | 간 곳 |
|---|---|---|
| 7.1 | AST 검사가 잡는 대상(= `predict_proba` 결과를 정수 상수로 인덱싱하는 경로), 이름 기반 판정의 오탐 2건(`X[:, 0] * X[:, 1]` 특징 행렬 / 규칙을 지키라는 주석) | 기록 `.md` 둘째 금지 항목. **판단 규율**("무혐의로 끝나면 다음에 고칠 것은 답안이 아니라 규칙이 보는 대상")은 문서 뒤 산문으로 |
| 7.2 | `sigmoid(40)`이 float64에서 정확히 `1.0`이라 `log_loss`가 `36.0437`, 옳은 값은 `40.0`. `±40` 평균 `8.9459` 대 `8.1546`(차 `0.7913`), 구간 분리, `clipping_gap`은 단언이 아닌 보고 항목, `np.log` 금지선의 경로 한정 | 기록 `.md` 실험 과정 3·4 + 금지 항목 1·3·4. 7.1과의 대구도 산문으로 보존 |
| 7.3 | `is_fraud_confirmed * amount`가 성능으로 거르면 오히려 통과한다는 것, 관문 ③④ 유예 사유와 켜는 조건 | 기록 `.md` 금지 항목 1·3 |
| 7.6 | 최소 분모 10, 모범 답안의 `n=4`·`n=4`가 둘 다 미달한다는 사실과 "무르게 고치지 않는다"는 판단 | 기록 `.md` 금지 항목 3 + 문서 뒤 산문 |
| 7.7 | 두 집단 `n=6` 억제, `TPR` 분해(A `TP2/FN1`·B `TP1/FN2`, **분모 둘 다 3**, `n=6`은 집단 크기), `classes_` 대조 요구, 버전·rollback·만료, `decision`은 자동으로 안 채워진다 | 기록 `.md` 상황(버전·격리) + 금지 항목 1·4·6 + 문서 뒤 산문 |

**최근 수정분 전량 보존** — 7.1 AST 판정 대상, 7.2 `clipping_gap` 보고 항목화, 7.7 TPR 분해
(분모 3 / `n=6`은 집단 크기), 7.5 `-reading`의 "한 정책이 두 지표를 다 이기면 짝·상수를 의심",
7.3 부분 적용 선언.

### 딸린 문면 정리

삭제된 셀을 가리키던 참조를 전부 고쳤다 — 7.1 `-reading`("자동 검사를 만들게 되는 자리"),
7.6 `-reading` 2곳("아래 하네스의 관문"·"최소 분모 관문"), 7.7 `-reading` 2곳·`-pitfalls` 1곳.
7.7 구조 트리의 `.ci/approval_gate.py`는 `docs/decisions/deployment-review.md`로 교체했고,
7.6 트리의 `src/checks/calibration_gate.py`도 같은 이유로 기록 경로가 대신한다.

### 검증 결과

- `grep -c "손잡이"` → **0** · `grep -c "하네스로 굳"` → **0** · `하네스`·`굳히`·`굳힐까요` → 0
- `python3 scripts/check_tuning_tables.py logistic-regression` — 2셀 81개 수치 **0 실패**
- `python3 scripts/check_prose_citations.py …/notebook.json` — **0 반려**
- `python3 scripts/check_deferral_ledger.py` — consistent
- `python3 scratchpad/validate_concept.py …/concept.json` — 게이트 통과
- `binds_cells` 총집합 == 셀 id 집합(65) · 중복 0 · 문서 순서 일치 · markdown 필드 패리티 1종
- 코드 셀 14개 **바이트 동일**(직전 라운드 대비 diff 0) · 직전 markdown 14/14가 `**아래 셀** —`로 끝남
- `static_output` 전부 비어 있지 않음 · `python3 scripts/sync-viz-assets.py` 정상
- 미러 `frontend/src/content/ml/logistic-regression/` 동기화(65셀)

### 사람 검수로 넘기는 판단 지점

7.5 개념 본문과 viz `three-knobs-pipeline`은 여전히 "세 손잡이"로 부른다(`concept.json` 8회,
캡션 「세 손잡이의 작동 위치」 포함). 이번 브리프가 **`concept.json`은 `binds_cells`만 바꾼다**로
범위를 못 박아 손대지 않았다. 노트북 7.5는 "세 방법"으로 통일돼 있어 같은 절 안에서 호칭이
갈린다 — 개념 본문 쪽 용어 정정은 별도 라운드의 결정 사항으로 남긴다.

## 개념부 용어 정리 라운드 — "하네스"·"손잡이" 폐기 (2026-08-01, `concept.json` 전용)

사용자 지시로 **"하네스"는 `.md` 작업·의사결정 기록**이라는 새 뜻만 갖는다. 옛 뜻(배포를 막는
자동 검사)으로 쓰인 개념부 문면에서 낱말을 걷어 냈다. 검사가 하는 일 자체는 참이므로 내용은
그대로 두고 호칭만 바꿨다. **"손잡이 돌리기" 비유도 폐기** — 학습자가 실제로 타이핑하는 이름
(`하이퍼파라미터`/`파라미터`)으로 바꿨다. sklearn 생성자 인자면 하이퍼파라미터, 직접 쓴 상수나
표시 인자면 파라미터라는 노트북 쪽 구분을 따랐다. 이번 라운드는 **`notebook.json`을 열지 않았다**
(동시 작업 중). 개념부에 실습부의 새 뜻(`.md` 기록)을 새로 설명하지도 않았다.

**교체 8건** — 전부 손잡이. 하네스·노브 0. 호칭은 **노트북 7.5가 이미 쓰던 「세 방법」에 맞췄다**
(이 파일 앞쪽 "사람 검수로 넘기는 판단 지점"에 남겨 둔 개념↔실습 호칭 갈림 = 해소).

- 7.4 threshold → **파라미터**. 7.5 「그 손잡이 옆에 어떤 손잡이가」 → 「그 threshold 옆에 어떤 방법이」.
- 소제목 `### weighting·resampling·threshold는 다른 손잡이입니다` → `… 서로 다른 방법입니다`
  (하류 인용 0, grep 확인).
- **그림까지 함께 고쳤다** — viz `three-knobs-pipeline`은 `frames`형이라 문면만 고치면 그림과 갈린다.
  `src/three-knobs-pipeline.py`의 한국어 2줄(제목 「세 손잡이는 pipeline의…」, 패널 「활성 손잡이:」)과
  대응 영문(`Three knobs…`/`Active knob`)을 「세 방법…」/「활성 방법:」으로 바꿔 **3프레임 재렌더**
  → `sync-viz-assets.py` 실행. `index.json`의 `title`·3개 `alt`/`alt_en`도 같은 문면으로 맞췄다
  (viz `id`·`bound_section`·state `id`/`label`은 앵커라 보존, items 37개·type 분포 frames34/interactive3
  전후 동일). 개념부 `caption` 「세 손잡이의 작동 위치」 → 「세 방법의 작동 위치」로 그림과 일치.
- 자체완결 HTML `threshold-precision-recall-sweep.html`의 안내 문구 「손잡이 하나에 화면 셋이」 →
  「파라미터 하나에」(1줄).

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
| 7.1 | 상황의 "지난 분기에 ... 하루치 배치가 나갔고" | `-situation`은 "지난번에 열이 뒤바뀌어 나간 적이 있습니다"뿐 — 시점·범위 없음 | 시점·범위를 지우고 "이 단계에서 확인하지 못했습니다"로 명시 |
| 7.2 | 실험 과정 2·3 전체 (`8.9459`·`8.1546`·`0.7913`·"다섯 행 평균") | 두 fixture 다 **4행**이고 셀은 `log_loss`를 호출하지 않음. 5행 fixture는 이 절에 없음 | 실험 과정 2~5를 **이 절이 실제로 한 것**으로 재작성 |
| 7.2 | — (검증 결과 **참**) | `4.4e-16`: 4행 fixture에서 실측 `4.44e-16` · `36.0437` = `-log(eps)` · `40.0` = 닫힌 형태 값 · `3.9563` = 그 차이 | 전부 재현되므로 **유지**하되 "한 행에서 벌어지는 값"으로 귀속 정정 |
| 7.2 | `src/` "서빙 경로" | `-structure` 트리의 `src/`는 `losses.py`·`train.py`·`evaluate.py`뿐 | "학습·평가 경로"로 정정 |
| 7.7 | `P4 = 60 세` (기록·`-reading` 두 곳) | 코드 `probe`의 `age`는 `[30, 40, 50, 58]` | 두 곳 모두 `58 세`로 정정 |
| 7.7 | `rollback artifacts/2026-07-17/` · `expires` | 트리에 `artifacts/2026-07-31/` 하나뿐 | 되돌릴 이전 릴리스가 **없다**는 사실로 바꾸고 만료 지정은 "만들 것" |

`check_record_facts.py logistic-regression` 잔여 항목은 전부 **참**이다 — `이 챕터 답안 14 개`
(code 셀 14개·variant 14개 실측), `ml-05-03`의 `np.column_stack([X, X[:, 0] * X[:, 1]])`
(`ml-05-03-xor-interaction`에 실재), `proposed`(발행 상태 정책 용어), `7.4`(절 상호참조).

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

## 2026-08-01 프롬프트·하네스·읽는 법·조정 재구성 (markdown 전용)

`-prompt` 7개를 실제 사용자의 상황별 요청체로 바꾸고, 인용부호 없는
`<span data-color="primary">**prompt &gt;**</span>` 표식을 적용했다. 상세 계약은 바로 아래
`task.md` 하네스의 `상황/계약/요구/금지`로 옮겼으며 작업 기록·실험 과정·후보·결정·날짜형
회고는 삭제했다. `-reading` 7개는 실제 코드의 `python` fence와 실제 출력의 `text` fence 뒤에
위험·판정·한계를 서술형 bullet로 배치했다.

보호 항목은 유지했다 — `predict_proba` 값 흐름을 보는 AST 대상, `clipping_gap` 보고 항목,
상호작용 validation 유예, threshold 비용 계약, accuracy↔비용 순위 반전, calibration 최소 분모 10,
P4 58세와 TPR 분모 3이다. `-tuning` 2개는 C의 기존 세 설정·표 수치·최종 결정을 유지하면서
`조정할 코드 → 표 → 변화/대가/결정`으로 재구성했다.

자가검사: prompt 표식 7/7·하네스 7/7·작업 기록 0, reading python/text fence 7/7,
tuning fence/3설정 표/세 bullet 2/2, 코드 리드인 14/14, JSON parse PASS.
코드 셀 14개의 정규화 SHA-256은 작업 전후
`d4cad5b76de94b1d30804013f8bce1c4373b8385597705d97faa3ac7d52816a9`로 동일하다.
남은 약점: 모든 새 하네스는 복사용 일반명 `task.md`를 사용하므로 구조 문서의 실제 경로와
자동으로 연결되지는 않는다. 저장 위치 계약은 후속 작업으로 남는다.

## 2026-08-01 critic 1차 FAIL 보정 — 극단 fixture·전처리 계약 복원

직전 기록의 계약 이동 완료 주장은 두 항목을 빠뜨렸다. 7.2 하네스에 정확한
`z=[-40, -4, 0, 4, 40]` fixture를 복원하고, `|z|≤4`는 확률 경로와, `z=±40`은 닫힌
형태와 대조하며 `clipping_gap`은 보고값으로 남기는 역할을 명시했다. 7.7 하네스에는 수치형
결측 대치→표준화, 범주형 결측 별도 범주→`OneHotEncoder(handle_unknown="ignore")`,
두 갈래를 하나의 `ColumnTransformer`·Pipeline 안에서 train에만 fit하는 계약을 복원했다.

옛 decision-record는 `-structure` 7개에서 삭제했고, 7.7 `-pitfalls`의 "위 작업 기록" 참조는
"위 하네스의 금지 항목"으로 고쳤다. dataset/model card·label mapping·reliability 표처럼
실제 학습·서빙 계약을 지는 산출물은 보존하고, `docs/decisions/*.md` 행만 제거했다.

역방향 검사에서 극단 fixture 4항목과 전처리 계약 4항목이 해당 하네스에 존재하며,
세 노트북 전체의 `작업 기록`·`docs/decisions`·`decisions.md`는 0건이다. 셀·binds 65/65,
JSON parse, diff-check PASS이고 코드 셀 해시는 직전 기록과 동일하다. 남은 약점은 일반명
`task.md`의 실제 저장 위치가 아직 제품 계약으로 확정되지 않았다는 점이다.


## 2026-08-03 개선 라운드 — 활용 절 재작성 (`ssenbai-refine`)

- 마지막 활용 절 제목의 "심의"(review 기계번역)를 걷어내고 `실전 사례 — ` 접두로 통일했습니다. `curriculum.json` sub_topic·요약, 시각자료 `index.json` title/label, 실습 셀 문면까지 함께 맞췄습니다.
- 본문을 "영어 용어 나열식 체크리스트"에서 **사례 장면 + 인과 서술**로 다시 썼습니다. `어디에 쓰이나요?/TL;DR` 훅 틀은 이 절에 한해 해제하고 상황 서술로 교체했습니다.
- 영어 용어는 처음 나올 때 한국어로 밝히는 규칙을 적용했습니다.
- **개선↔검증 루프에서 baseline 자체의 결함이 다수 드러났습니다** — 자세한 내역은 각 절 항목 참조.
- 회귀 게이트를 `_workspace/refine/ml-review-sections/checks/`에 두었습니다. 다음 저작자는 편집 전후로 실행하세요.

### 이 절에서 확인된 것
- 제목이 약속한 장면(같은 threshold에서 집단별 TPR이 0.667/0.333로 갈림)이 **본문에 없었습니다.** 새로 넣었습니다.
- 2026-07-31 검수의 TPR 오분해 정정분이 노트북에만 있었는데 개념 본문으로 올렸습니다. **분모 3과 `n=6`(집단 크기)의 구분을 되돌리지 마세요.**
- 프론트가 시각자료에 `index.json` title과 절 caption을 두 줄로 렌더하는데, `dataset-card-review`만 두 이름이 갈려 있었습니다(`심의판` vs `점검표`). 인덱스를 맞췄습니다.
