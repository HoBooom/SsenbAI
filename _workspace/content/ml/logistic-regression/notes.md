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
