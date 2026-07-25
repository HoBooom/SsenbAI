# notes — ml.gradient-boosting-gbdt (9장 Gradient Boosting과 GBDT)

이 문서는 index.json·lesson.json 조립 시점의 자료 대비 대장이다. concept.json·notebook.json·frames·src는
선행 저작 산출물이며 이 조립 단계에서 변경하지 않았다.

## 데이터 카드 (자료 README 계약 인용)

- 출처: UCI Iranian Churn (archive.ics.uci.edu/dataset/563), DOI 10.24432/C5JW3Z.
- 라이선스: UCI 공식 페이지 명시 **CC BY 4.0**.
- 규모: 3,150행, 입력 13개 + `Churn` 타깃. 고객 1명 = 1행.
- 시점: 특징은 처음 9개월 집계, 다음 3개월 planning gap, 라벨은 12개월 말 이탈 상태.
- 결측: UCI 원본은 결측 없음. 9.2의 `NaN`은 결측 라우팅을 검사하는 **저자 내구성 테스트 fixture**(원본 행 아님).
- 제외: 익명 고객 ID, `Status`(라벨 대리 위험), `Age Group`(`Age`와 중복).
- 24행 층화 추출은 API·artifact 계약 확인용 교육 fixture이며 원본 이탈률/산업 성능을 대표하지 않는다.

## 실행 계약 (자료 README)

- 모든 실습 네트워크 없이 독립 실행, 절당 코드 실습 정확히 2개.
- 9.2는 XGBoost 3.3.0 CPU `tree_method="hist"`, `random_state=7`, `n_jobs=1`, `verbosity=0` 실제 실행.
- 9.3(LightGBM)·9.4(CatBoost)는 런타임 미설치 — NumPy·표준 Python으로 원리 관찰 + 공식 API 계약 검사.
  해당 라이브러리가 실행됐다고 표현하지 않는다.
- 정적 출력 검증 환경: Python 3.13 / NumPy 2.5.1 / pandas 3.0.3 / scikit-learn 1.9.0 / XGBoost 3.3.0. 경고·stderr 불허.
- static_output 실측 채택은 리더 일괄 소관(본 조립 단계에서 셀 재실행 없음).

## viz 렌더 대장 (설계안 ↔ 렌더 산출)

- 절당 설계안 5개 × 7절 = **35개 설계안**. 전량 `type:"frames"`, matplotlib 렌더, 인터랙티브 HTML 0개.
- 렌더 산출: `frames/{viz_id}/*.webp` 35개 디렉터리, `src/{viz_id}.py` 35개. **설계안 수 == 렌더 수(35)**.
- 전 프레임 1280×720(16:9), 프레임 내 텍스트 ASCII/mathtext만(CJK 없음, 자료 지침 준수).
- 상태 순서·default_state는 각 src의 render/STATES 정의 순서를 따랐다. 조정 사항:
  - `ml-09-02-gh-receipt`: 상태 순서를 parent→left→right→final(가법 논리 순)로 배치, default=final(gain 결과).
  - `ml-09-06-version-chain`: STATES 정의 순서 model→calibrator→threshold→slice로 배치, default=model.
  - `ml-09-02-hist-bins`: raw-points→binned→best-boundary(관찰 진행 순), default=raw-points.
  - `ml-09-02-row-lineage`·`ml-09-04-combination-grid`: 원본/단일 상태를 첫 상태로.
- alt 텍스트는 각 src docstring·caption()의 결정론 수치(예: gh-receipt gain=left+right−parent, function-space-step 보폭,
  logit→prob 0.4626/0.5/0.5374, raw-to-bin support 6/12/3/1/2·churn 0.667…)를 근거로 1문장 영문 작성.

## lesson.json 판단 지점 (사람 검수 인계)

- level=L3: 형제 모델 장(decision-trees·bagging-random-forest 동일 L3)과 정렬.
- prerequisites: `ml.decision-trees`(base learner)·`ml.bagging-random-forest`(직전 앙상블) — 커리큘럼 흐름상 실재 레슨.
- related_lessons: `ml.feature-engineering-pipeline`(CatBoost/target encoding 누수)·`ml.evaluation-tuning-uncertainty`
  (early stopping·calibration·slice) — 실재 레슨만.
- assessment 미선언(F-QUIZ-001 미구축, v2 정책).

## v2 표준 개선 기록 (2026-07-24)

DESIGN.md v2 기준으로 레슨을 재정비했다: 11장 정본의 `주경로와 심화` 콜아웃 2개(11.2 XGBoost·11.4 CatBoost)를 concept.json 대응 섹션 상단에 이식하고 Flow 번호 참조를 소제목 이름 참조로 바꿨으며, 심화 소제목 5개(2차 근사·exact vs hist·ordered statistic·ordered boosting·category 조합)에 `(심화)` 접두를 달았고, frames 35종 92장을 v2 팔레트(ink #37352f·primary #2a6fdb·orange #e07b16 계열)로 전량 재렌더했다. 이 레슨은 인터랙티브 HTML 없이 frames 전용이며 외부 참조 0건·영문 전용 프레임·결정론 렌더를 확인했다(content_version 2).
