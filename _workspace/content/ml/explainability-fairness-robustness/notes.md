# notes — ml.explainability-fairness-robustness (ch15)

## 2026-07-25 커리큘럼 15장 재편 기록

ml 트랙을 18장→15장으로 재편하면서 이 레슨을 종장 「책임 있는 ML과 AI 시스템 통합」으로 확장했습니다(metadata.title 개칭, content_version 2→3, prerequisites=ml.anomaly-detection 1개). 자료 챕터15의 07~11 md 5개를 concept.json 신규 섹션 5개(ml-as-tool-in-ai-systems·ops-harness-repo-structure·case-support-routing-llm·case-vision-defect-risk·case-rag-answer-risk)로 이식했고, python 코드 2개의 static_output은 python3 실행 실측과 문자 단위 일치를 확인했습니다(수정 0건). production-ml이 _ml_v1_archive로 이관되어 related_lessons의 ml.production-ml 항목은 제거했습니다. 신규 섹션은 시각자료 미배치 상태(visual 블록 0 — 게이트 warning 수준)로, 시각자료 리부트 슬롯은 자료 md를 참조합니다.


저작: concept.json + visualizations(36) + lesson.json 완성. notebook.json은 기존 산출물을 유지(재작성 금지)하되 블록 계약·실측을 검증.

## 데이터 카드 (자료 README §데이터·도구·실행 계약 인용)

- **UCI Adult** — 1994 US Census 추출물, 48,842행·14특징·결측 존재. DOI `10.24432/C5XW20`, CC BY 4.0. historical label(`income >50K`)·민감 속성(sex/race/age)·proxy·대표성·공정성 한계를 본문에서 반복 명시. 고용·신용·복지 등 개인 권리 결정에 교육 모델 사용 금지.
- **UCI WDBC** — 1993 유방 종괴 세침흡인 이미지 유래 특징. DOI `10.24432/C5DW2B`, CC BY 4.0. **비진단(non-diagnostic)** — 진단·치료·안전 승인에 사용하지 않음(본문 반복 경고).
- **SHAP·Fairlearn 미설치**: 실행했다고 가장하지 않음. 실습은 sklearn permutation/PDP + 명시적 deterministic 선형 기여·공정성·stress 계산으로 원리를 학습(자료 결정 그대로). notebook 셀 `ml-15-03-*`는 주석으로 "SHAP did not run / explicit simulation"을 명시.
- 실습은 외부 다운로드 없는 synthetic fixture(`make_classification`/`default_rng` 고정 시드) + 표준 라이브러리·NumPy·pandas·scikit-learn만 사용.

## static_output 실측 재현

```bash
/Users/hobongs/Desktop/SsenbAI/tools/viz/.venv/bin/python \
  /private/tmp/.../scratchpad/verify_notebook.py   # 각 셀 full_solution 실행 → static_output 문자 단위 비교
```

- 환경: py3.13 / numpy 2.5.1 / pandas 3.0.3 / **sklearn 1.9.0**(스펙 지정과 일치).
- **12/12 셀 static_output 실측 일치** — 변경/보정 없음(자료 static_output이 이미 sklearn 1.9.0 실측과 일치).
- 각 셀은 자기완결(절 단위 독립 실행). 연속 실행 전제 없음.

## 블록 계약 검증 (notebook.json, 단일 easy 변형)

- 전 셀(12/12): `block_split.blocks == slot answers`(True), 각 slot answer가 full_solution에서 **문서 등장 순서**·**앵커 유일(count==1)** 충족.
- 구조: import 라인은 슬롯 밖 고정 prefix, 이후 본문을 3개 슬롯으로 분할(참조 v2 챕터 eval와 동일 관례). 계약 위반 없음 → 보정 없음.
- 자료 명세는 개념 slot(s1~s4: 인라인 앵커)과 block_split(5블록: 재구성 단위)을 별도로 기술했으나, notebook.json은 v2 단일구성 관례(slots==blocks, 3분할)로 이미 정규화되어 있어 그대로 채택.

## 스택 매핑 (하드 규칙 적용 결과)

| 셀 | 자료 stack | notebook stack(enum) |
|---|---|---|
| ml-15-01-global-local-linear | python+numpy+sklearn | sklearn |
| ml-15-01-local-cases | python+numpy | numpy |
| ml-15-02-permutation | python+numpy+sklearn | sklearn |
| ml-15-02-pdp-ale | python+numpy+sklearn | sklearn |
| ml-15-03-background-contribution | python+numpy | numpy |
| ml-15-03-correlated-masking | python+numpy+sklearn | sklearn |
| ml-15-04-group-errors | python+numpy+sklearn | sklearn |
| ml-15-04-support-interval | python+numpy | numpy |
| ml-15-05-fairness-gaps | python+numpy+sklearn | sklearn |
| ml-15-05-threshold-tradeoff | python+numpy+sklearn | sklearn |
| ml-15-06-robustness-stress | python+numpy+sklearn | sklearn |
| ml-15-06-model-card-gate | python+stdlib | python |

우선순위 sklearn>xgboost>pandas>numpy>python 적용. (기존 notebook.json이 이미 이 매핑을 따르고 있어 변경 없음.)

## concept.json 저작 판단

- 자료 절별 Flow 01~10을 body.flow로 이관. 훅은 자료의 `어디에 쓰이나요?` 문면 그대로(라벨 span). TL;DR은 자료 Flow 01의 TL;DR을 이관.
- **학습목표/메타 라인(상태·핵심 초점·플랫폼 형식·개념 태그)은 이관하지 않음** — 다른 완료 장과 일관(훅 다음 바로 Flow 본문).
- 각 절 Flow 01~06에 대응하는 시각 설계 V15-*가 있어 해당 위치에 visual 블록 배치(절당 6개). Flow 07~10(안정성·leakage/오류·2026 프롬프트·한 줄 정리)은 자료에 시각 설계가 없어 text만.
- 가독성 리듬(math-track §2): 훅 콜아웃 → `### 소제목` 독립 블록 → 산문 → visual → `<br>---<br>` 구분선 → 절 말미 `한 줄 정리` 콜아웃.
- formula 블록: 수식이 실제 등장하는 절만 사용 — §1 local logit(`z=b+Σwx̃`), §3 SHAP additive(`f(x)=E[f(X)]+Σφ`), §5 demographic parity(`P(Ŷ=1|A=a)`). 억지 공식화 금지.
- 영문 기술 용어(SHAP/PDP/ALE/permutation/TPR/FPR/calibration 등)는 자료를 따라 유지하되 첫 등장 시 한글 풀이 병기, ~습니다체.
- binds_cells: 절당 2셀(notebook 실재 id)과 정합.

## viz 렌더 대장 (설계안 36 ↔ 렌더 산출 36, 전량)

- 표현 판단: 36개 모두 **결정론적 interactive HTML/SVG**(type:"interactive")로 렌더. 근거: 설계안 전부가 "선택/전환/조절 → 강조·상세 갱신"의 조작-반응형이며, 표·워터폴·행렬·DAG·스코어카드가 **한글 라벨 밀도가 높음**. frames는 프레임 내 한글 금지라 부적합 → ml-track §6의 결정론 SVG 경로 채택(한글 라벨 허용). 사유를 여기 기록.
- 결정론: `Math.random`·`Date`·네트워크·외부 참조 0(게이트 검사 통과 확인). 데이터·수치는 파일 내 하드코딩(본문·notebook 수치와 결속).
- Paper & Ink 토큰 인라인(캔버스 #fff, ink #1a1a1a, primary #0066cc, orange #e8730c). sandbox: `allow-scripts` + CSP `default-src 'none'; script-src/style-src 'unsafe-inline'`, max_height 560.
- 매핑 규칙: 설계안 V15-N ↔ `{section_id}-v{((N-1)%6)+1}`.

| 설계안 | viz id | kind | 근거 데이터 |
|---|---|---|---|
| V15-1 | global-local-explanations-v1 | persona×evidence 표 | 사용자 계약 |
| V15-2 | global-local-explanations-v2 | 도구 비교 표 | 계수/permutation/PDP |
| V15-3 | global-local-explanations-v3 | 워터폴 | ml-15-01(로짓 1.852) + baseline 근처 사례(illustrative) |
| V15-4 | global-local-explanations-v4 | 워터폴 ×2 | coef[0.8,-0.5,0.3], 두 background |
| V15-5 | global-local-explanations-v5 | DAG ×2 | 예측 vs 인과 그래프 |
| V15-6 | global-local-explanations-v6 | 정책 표 | 교육/임상 use gate |
| V15-7 | permutation-pdp-ale-v1 | 조작 비교 표 | permutation/PDP/ALE |
| V15-8 | permutation-pdp-ale-v2 | 막대+수염 | ml-15-02 means/stds |
| V15-9 | permutation-pdp-ale-v3 | 막대 | 단독 0.136/0.140 vs 묶음 0.348 |
| V15-10 | permutation-pdp-ale-v4 | ICE fan lines | subgroup 반대 방향(illustrative) |
| V15-11 | permutation-pdp-ale-v5 | scatter+support | grid 강제 support 밖 |
| V15-12 | permutation-pdp-ale-v6 | 누적 step | ml-15-02 ale edges/effects/centered |
| V15-13 | shap-correlated-features-v1 | 워터폴(logit/prob) | additive sum |
| V15-14 | shap-correlated-features-v2 | coalition 표 | masker |
| V15-15 | shap-correlated-features-v3 | 워터폴 ×2 | 전체/peer baseline |
| V15-16 | shap-correlated-features-v4 | 막대(A/B) | marginal/conditional/group |
| V15-17 | shap-correlated-features-v5 | 열평균 막대 | slice별 순위 변동 |
| V15-18 | shap-correlated-features-v6 | 경계 표 | 시뮬레이션 vs 미설치 |
| V15-19 | sensitive-attributes-slice-v1 | 혼동행렬 분해 | ml-15-04 A/B counts |
| V15-20 | sensitive-attributes-slice-v2 | governance 표 | sensitive/proxy/audit |
| V15-21 | sensitive-attributes-slice-v3 | 구간 막대 | ml-15-04 Wilson 8/10·800/1000 |
| V15-22 | sensitive-attributes-slice-v4 | slice tree 표 | support pruning |
| V15-23 | sensitive-attributes-slice-v5 | 히스토그램+threshold | 집단 점수 분포 |
| V15-24 | sensitive-attributes-slice-v6 | 레이블 DAG | historical context |
| V15-25 | fairness-metrics-tradeoff-v1 | 지표 선택 표 | use case→metric |
| V15-26 | fairness-metrics-tradeoff-v2 | 혼동행렬 ×2 | ml-15-05 DP=0 오류 parity |
| V15-27 | fairness-metrics-tradeoff-v3 | 실제양성 블록 | TPR 분모 |
| V15-28 | fairness-metrics-tradeoff-v4 | ROC 곡선 | equalized odds 교점 |
| V15-29 | fairness-metrics-tradeoff-v5 | 상충 삼각형 | calibration/odds/accuracy |
| V15-30 | fairness-metrics-tradeoff-v6 | 스코어카드 표 | ml-15-05 공통/집단별 |
| V15-31 | robustness-model-card-v1 | 테스트 행렬 표 | ml-15-06 AUC drops |
| V15-32 | robustness-model-card-v2 | scatter 3패널 | 잡음 vs shift |
| V15-33 | robustness-model-card-v3 | scatter+support | feasible vs OOS |
| V15-34 | robustness-model-card-v4 | slope chart | slice별 하락 |
| V15-35 | robustness-model-card-v5 | 근거 링크 DAG | model card evidence |
| V15-36 | robustness-model-card-v6 | use gate 표 | Adult/WDBC 허용·금지 |

- **illustrative 표기 대상**(사람 검수 인계): V15-3(baseline 근처 사례), V15-10(subgroup ICE 방향), V15-17(slice 순위), V15-23(집단 점수 히스토그램·비율), V15-28(ROC 곡선), V15-29(삼각형 후보), V15-32/33(2D 점 분포)은 원리 전달용 **결정론 합성 수치**로, notebook 실측값이 아닌 교육용 예시임. 자료 설계안의 "결정론: fixed simulation" 명세와 정합. 실측 근거가 있는 viz(V15-8·9·12·19·21·26·30·31)는 notebook static_output과 일치.

## 자료 대비 누락 계수

- 절: 6/6 (자료 6절 전부).
- Flow: 각 절 Flow 01~10 전부 body.flow로 이관(시각 설계 없는 07~10 포함).
- 실습: 12/12 (notebook 기존, 재작성 없음).
- 시각 설계안: 36/36 전량 렌더.

## 판단 지점 (사람 검수 인계)

1. viz 36개를 frames가 아닌 interactive SVG로 통일한 결정(한글 라벨 밀도) — 육안 렌더 확인 권장.
2. illustrative 합성 수치 viz의 교육적 표현 적정성(위 목록) — 실측 viz와 시각적으로 구분되진 않으므로, 필요 시 캡션에 "예시" 문구 보강 검토.
3. related_lessons는 커리큘럼 실재 슬러그(ml.logistic-regression·ml.production-ml)만 사용. 발행 상태는 리더 확인.
4. 미러·시드·curriculum.json status 갱신은 리더 소관(본 저작 범위 밖).

## 2026-07-24 · v2 표준 개선 라운드

15장(01~06) 개선본 차분을 이식하고 인터랙티브 36종을 DESIGN v2로 전면 재작성했습니다. 15.1~15.3·15.5~15.6 다섯 절 상단에 '주경로와 심화' 콜아웃을 넣고 심화 소제목 8개를 '(심화)'로 표기했습니다(15.4는 원문에 콜아웃 없음). 인터랙티브는 파일명·id를 유지한 채 영문 전용·--viz-* 토큰·스텝 버튼·readout 카드·결정론(고정 fixture)의 v2 완전판(자체완결 단일 HTML, 외부 요청 0)으로 재작성했고, 클라우드 playwright(chromium)에서 전 파일 pageerror 0·전 버튼 클릭 무오류를 확인했습니다. index.json sandbox는 allow-scripts + CSP(default-src 'none'; script/style unsafe-inline)로 유지하고 max_height_px를 520으로 통일했습니다. 프론트 동기화(assets.ts 재생성 포함)까지 반영, content_version 2.
