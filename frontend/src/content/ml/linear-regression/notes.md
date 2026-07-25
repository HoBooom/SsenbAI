# notes — ml/linear-regression (4장 선형회귀)

상태: `in_review` (발행 전 사람 검수 필수). 자료 정본: `chapters/04_선형회귀/`.

## 데이터 카드

- **UCI Concrete Compressive Strength** (I-Cheng Yeh, 1998). 1,030행, 입력 8개, 연속 타깃
  압축강도(MPa), 결측 없음. 라이선스 **CC BY 4.0**, DOI `10.24432/C5PK67`.
  Attribution: Yeh, I. (1998). *Concrete Compressive Strength* [Dataset]. UCI ML Repository.
- 절 내 추출본은 원본 XLS의 0-based `linspace(0,1029,24,dtype=int)` 고정 인덱스(원본 행 1·45·…·1030),
  소수 여섯째 자리 기록. 24행은 API·학습 흐름·재현성 교육용이며 전체 분포/산업 안전 대표가 아님.
- **California Housing — 재배포 보류(심의 결과)**: 공식 loader 페이지에 데이터 자체 라이선스 문구
  없음(2026-07-23 확인). footer BSD는 sklearn 소프트웨어 표시로 데이터 재배포 근거로 쓰지 않음.
  4.7 제목·API 비교는 유지하되 모든 번들 행·실측은 CC BY 4.0 Concrete로 대체(concept 준수).

## 시각자료 렌더 대장 (설계안 36 ↔ 렌더 36, frames 70장, 전량 1280×720)

공용 헬퍼 `visualizations/src/_lrviz.py`(1280×720 강제·bbox 미사용·ASCII/mathtext만). 절별 렌더
스크립트는 `visualizations/src/<viz_id>.py`(section 1~2, 10개)와 신규 26개(section 3~7).
재현: `tools/viz/.venv/bin/python <viz_id>.py` (py3.13/numpy2.5.1/sklearn1.9.0/pandas3.0.3).
index.json은 7개 절 concept `visual.viz` 순서로 36 items 조립(전량 frames).

| 절(bound_section) | viz id | states |
|---|---|---|
| line-and-hyperplane | line-candidates-slope | w-small, w-mid, w-large |
| | intercept-slope-roles | roles |
| | line-to-hyperplane | s1-line, s2-plane, s8-hyperplane |
| | weighted-sum-receipt | step-1, step-2, step-3, total |
| | shape-schema-contract | normal, missing-col, swapped-cols |
| mse-least-squares | residual-bars-cancellation | signed-sum, absolute-sum, squared-sum |
| | squared-error-area | residual, square, mean |
| | five-row-mse-table | table |
| | mae-vs-mse-penalty | at-2, at-10 |
| | train-loss-report-metric-rails | rails |
| gradient-descent-and-fit | mse-contour-descent | step0, step1, step5 |
| | minus-sign-role | minus, plus |
| | three-learning-rates | lr-002, lr-02, lr-12 |
| | standardize-loss-valley | raw, standardized |
| | principle-practice-rails | rails |
| residual-diagnostics | same-mean-different-pattern | random, u-shape, funnel |
| | residual-diagnostic-dashboard | dashboard |
| | straight-line-misses-curve | linear, quadratic |
| | error-width-by-bucket | widths |
| | fold-rmse-pairs | linear, quadratic |
| coefficients-multicollinearity | coef-says-not-says | observational, experimental |
| | raw-coef-translation | cement, water, age |
| | raw-vs-standardized-coef | raw, standardized |
| | same-prediction-coef-swap | alloc-a, alloc-b, alloc-c |
| | coef-vs-prediction-stability | stability |
| regularized-models | ridge-l2-constraint | alpha-01, alpha-1, alpha-10 |
| | lasso-l1-sparsity | alpha-1, alpha-4, alpha-8 |
| | regularization-coef-paths | paths |
| | unit-penalty-distortion | distortion |
| | error-norm-sparsity-matrix | matrix |
| regression-e2e-review | api-vs-redistribution-gates | gates |
| | provenance-chain | chain |
| | e2e-approval-rail | rail |
| | point-to-interval | intervals |
| | model-artifact-envelope | envelope |
| | immediate-vs-delayed-signals | timeline |

## 실측 수치 결속 (frame ↔ concept 일치 확인)

data-derived 프레임은 고정 24/16행에서 in-script 계산해 concept.json body_md와 문자 단위 일치 확인:
minus-sign-role 손실 1.0000→0.9015(정), →1.1479(오); mse-contour-descent 1.0000→0.9015→0.8470;
residual-diagnostic-dashboard 구간 평균 −8.260/+4.837/−0.224(n 5/9/10), 전체 0.000000;
fold-rmse-pairs 평균 18.896 vs 18.322(fold3 quad worse); raw coef [0.1178,−0.6456,0.2276],
표준화 |coef| 물12.5924>시멘트12.3678>재령8.4675; error-norm-sparsity-matrix train RMSE
OLS 7.493/Ridge 7.635/Lasso 9.365/EN 10.037; coef-vs-prediction-stability 계수 ±1070 vs
예측 최대차 9.611; point-to-interval half-width 24.210, coverage 0.833(5/6), row5 OUT;
immediate-vs-delayed-signals MAE 8.364; principle-practice-rails RMSE 6.729 / R² 0.929.

## 자료 대비 보정

- 없음(설계안 36 전량 렌더, 절 7·Flow·실습 14·viz 36 자료와 일치). concept·notebook·lesson 미수정.

## 판단 지점 (사람 검수 인계)

- `standardize-loss-valley`·`same-mean-different-pattern`·`error-width-by-bucket`·
  `same-prediction-coef-swap`는 자료 설계 명세(04/05 `### 시각자료 설계`)가 승인한 **고정 교육용
  도식(schematic)**이며 특정 fitted 수치를 표기하지 않는다(concept와 모순되는 수치 없음).
- `point-to-interval`의 축 내부 legend가 상단 제목과 미세하게 겹친다(가독성 유지). 검수 시 legend
  위치 조정 여부만 확인하면 됨(수치·의미 영향 없음).
- California Housing 재배포 보류·Concrete 대체 판단, 계수의 조건부 연관(비인과) 서술, 작은 추출
  R²·coverage의 배포 성능 비일반화는 concept 본문에 반영됨 — 사업/도메인 관점 최종 승인 필요.
## 2026-07-24 v2 표준 개선 (content_version 2)

DESIGN.md v2(2026-07-24) 기준으로 시각자료를 재정비했다. frames 36종 70장을 vizstyle.py v2 팔레트(Paper & Ink)로 전량 재렌더했고, 렌더 소스의 구팔레트 hex(#1a1a1a·#0066cc·#e8730c 등)를 v2 값(#37352f·#2a6fdb·#e07b16)으로 치환했다(_lrviz.py 경유 렌더 경로 포함, 1280x720 webp 규격 유지). 이 레슨에는 인터랙티브 HTML이 없고, 기계학습 자료 06장에는 `주경로와 심화` 콜아웃·`(심화)` 소제목이 없어 concept.json 본문 이식 대상도 없다(차분 0건 확인). index.json 인터랙티브 sandbox 규칙은 해당 항목이 없어 적용 대상 아님. seed 게이트(외부참조 0)를 재확인하고 프론트(src/content·public/content/frames)를 동기화했다.
