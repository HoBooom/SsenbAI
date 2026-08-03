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

## 2026-08-02 · 코드 이해와 시각자료 v3.1 개선

- 정본 `concept.json`은 건드리지 않고 `_workspace/refine/.../sections/`의 1~6절만 개선했습니다. 각 절은 훅→핵심 설명→고유 시각자료 6개→필요한 공식→심화 접기 1개→한 줄 정리로 압축했습니다.
- 1~6절 노트북은 절마다 `상황→후보와 판단→구조→실사용 프롬프트+하네스 문서→코드→브리지→코드→읽는 법→실수`의 10셀 묶음입니다. 전체 60셀(코드 12·마크다운 48)이 `binds_cells`와 일대일입니다. 프롬프트는 반말형 실제 요청으로, 기존 계약·요구·금지는 별도 `.md` 하네스로 분리했습니다.
- 코드 동결 해시는 notebook에서 순서대로 추출한 `type == "code"` 객체 12개를 `json.dumps(code_cells, sort_keys=True, ensure_ascii=False).encode()`로 직렬화해 계산합니다. HEAD·현재 정본·프론트 미러가 모두 `ece51dfd6931342151baf4aa1c2386c3235ea344874fdd59083572f3f47b0598`로 일치합니다. py3.13·numpy 2.5.1·pandas 3.0.3·sklearn 1.9.0에서 12/12 실행 출력이 `static_output`과 문자 단위로 일치했습니다.
- 예상 학습 시간(본문 600자/분+시각자료 1분+코드셀 2.5분)은 1~6절 각각 15.00·14.90·14.98·15.00·14.97·14.96분입니다. 모두 15분 안이며 접기 본문은 제외했습니다. 7~11절은 각각 5.29·8.79·3.40·3.27·4.22분이며, 이번 라운드에서는 억지 코드·시각자료로 채우지 않고 개념 전용 원문을 유지했습니다.
- Adult는 1994 Census 추출물의 역사적 레이블이라는 한계와 개인 권리 결정 금지를 1~6절 주경로에 유지했습니다. WDBC는 1993년 교육용 의료 데이터이며 비진단·진단·치료 사용 금지 경계를 유지했습니다. SHAP·Fairlearn 미설치와 NumPy/sklearn 결정론 시뮬레이션을 명시했습니다.

### 시각자료 이관 계약과 검증

- v2 영문 원본 36개를 `visualizations/src/v2-html/*.v2-en.html.bak`에 보존했습니다. v3.1 생성기는 각 자산의 고유 DOM·fixture·수치·비교 구조·버튼 상태를 원본에서 변환합니다. 단, `permutation-pdp-ale-v2`의 세 번째 행은 원본의 `n=30` 표기와 달리 수치가 동결 notebook의 `n_repeats=8` 실측값이므로 live label·반복 수·수치 설명을 8회 계약으로 바로잡았습니다. 원래 n=30 영문 provenance는 backup에만 남기고 live 숨김 메타데이터에는 이 예외를 명시했습니다. id·asset·bound_section·type 계약은 유지하며, `max_height_px`는 260px·840px 전 상태 실측값에 안전 여유를 더해 자산별로 갱신했습니다.
- 버튼 상태는 총 107개로 원본과 동일합니다. 모든 상태에 한국어 라벨과 상태별 판단문을 넣었고 원문 상태명·원본 SHA-256을 자산 메타데이터에 남겼습니다. 제목은 한국어로 정리하되 SHAP·PDP·ALE·TPR·FPR 같은 식별 가능한 기술 약어는 유지했습니다.
- 반응형 좁은 화면 규칙, `prefers-reduced-motion`, 상태별 한국어 `aria-label`·`aria-describedby`, `aria-pressed`, 원문 추적용 `data-en`을 전 자산에 적용했습니다. 외부 URL·`Math.random`·`Date.now`는 0개입니다.
- 검증: 실행 스크립트 문법 36/36, `mathcheck` 36/36, 원본 백업 일치 36/36, 산문 인용 미해결 0건입니다. 재생성 결합 해시는 `visualizations/index.json`의 items 순서대로 live HTML 36개의 raw bytes를 이어 붙인 뒤 SHA-256으로 계산하며, 두 번의 재생성에서 모두 `0f5a858b398edd537e98d1487708ef655945696205d13c2b0f81fc7a4103cb90`으로 일치했습니다.

### 리더 인계

- 리더가 staging 11절을 정본 `concept.json`에 병합하고, 시드·프런트 미러 동기화 뒤 넓은 화면/좁은 화면에서 대표 버튼 상태를 육안 확인합니다.
- 7~11절은 개념 전용 유지가 의도적입니다. 후속 비평에서 실제 학습 단절이 확인될 때만 별도 시각자료나 실습을 설계합니다.

## 2026-08-02 · 15장 후속 고도화 라운드

### 변경 범위와 서술 구조

- staging 11절(`_workspace/refine/ml-explainability-fairness-robustness/sections/*.json`, baseline류 제외), 정본 `notebook.json`, `outputs/src/*.py` 12개, 실행 WebP 6개와 이 기록만 수정했습니다. `concept.json`, 기존 인터랙티브 HTML·`visualizations/index.json`, frontend 파일은 이 라운드의 수정 범위가 아닙니다. 착수 전 `/tmp/ml15-round3.PuDwtl/`에 자체 백업을 만들었고, baseline 11개와 round2-baseline 11개는 백업 대비 각각 11/11 byte 동일합니다.
- 1~6절은 실무에서 설명·공정성·강건성을 요구하는 상황 → 도구가 답하는 범위와 답하지 못하는 범위 → 다음 판단으로 이어지는 세 개의 독립 소제목 흐름으로 재구성했습니다. 첫 절의 depth-1 접기 `이 장을 걷는 순서와 증거 경계`는 장 목적, 1~6·7~11 학습 묶음, 배치 이유, Adult·WDBC·SHAP·Fairlearn·사람 승인 경계를 실제 렌더 계약인 `blocks[]` 세 개에 담았습니다.
- 7~11절은 한 덩어리 목록을 5~6개의 독립 소제목과 연결 산문으로 풀었습니다. ML을 AI 시스템의 한 도구로 배치한 뒤 운영 하네스, 고객지원 라우팅, 비전 결함, RAG 답변 위험에서 설명·공정성·강건성 계약을 다시 요구하도록 연결했습니다. 목록은 결론 요약에만 사용했습니다.

| 절 | main chars | collapse chars | visual | code | 예상 시간(분) |
|---|---:|---:|---:|---:|---:|
| 15.1 global/local | 2,179 | 771 | 6 | 2 | 14.63 |
| 15.2 permutation/PDP/ALE | 2,339 | 160 | 6 | 2 | 14.90 |
| 15.3 SHAP/correlation | 2,204 | 192 | 6 | 2 | 14.67 |
| 15.4 sensitive slice | 2,360 | 128 | 6 | 2 | 14.93 |
| 15.5 fairness trade-off | 2,238 | 153 | 6 | 2 | 14.73 |
| 15.6 robustness/model card | 2,398 | 220 | 6 | 2 | 15.00 |
| 15.7 ML as a tool | 1,953 | 0 | 0 | 0 | 3.25 |
| 15.8 ops harness | 2,940 | 0 | 0 | 0 | 4.90 |
| 15.9 support routing | 1,870 | 0 | 0 | 0 | 3.12 |
| 15.10 vision defect | 1,553 | 0 | 0 | 0 | 2.59 |
| 15.11 RAG answer risk | 2,198 | 0 | 0 | 0 | 3.66 |

시간은 `main-flow chars / 600 + visual × 1 + code × 2.5`로 다시 읽어 계산했습니다. 1~6절은 접기를 열지 않아도 질문·범위·판단이 완결됩니다. 7~11절의 짧은 시간은 실습·시각자료를 억지로 더하지 않은 개념 전용 설계의 남은 약점으로 사람 검수에 넘깁니다.

### 코드로 확인하기와 실행 증거

- 코드 셀 12개 모두 실제 실행 stdout을 가진 `stream` 12개와 판단용 `table` 12개를 추가했습니다. 그중 global/local contribution, PDP-ALE, correlated masking, Wilson interval, threshold trade-off, robustness stress 여섯 셀은 `image` 출력도 추가했습니다. 모든 셀에는 한국어 판단 주석 2개가 있으며, 슬롯 정답 자체와 `block_split.blocks`는 유지했습니다.
- 학습자 `full_solution`에서는 figure·axis·font·save 배관을 제거했습니다. 12개 셀은 19~39줄(최대 PDP-ALE 39줄)이며 핵심 fixture·측정·판단 출력만 읽습니다. 여섯 그림의 배관은 각 `outputs[].image.source`가 가리키는 별도 재현 파일에만 남겨 같은 계산값에서 WebP를 만듭니다.
- 프롬프트는 기존의 실제 요청형 반말 어체를 유지했습니다. 여섯 하네스 문서에 `## 출력` 계약을 신설하고 bridge·읽는 법을 새 표·그림 및 SHAP·Fairlearn 미실행 경계와 동기화했습니다. 코드 셀 직전 리드인은 12/12 존재합니다.
- Python 3.13.5·NumPy 1.26.4·scikit-learn 1.8.0·matplotlib 3.10.9 보조 환경에서 `PYTHONWARNINGS=error`, `MPLCONFIGDIR=/tmp/ml15-mpl`로 learner `full_solution` 12/12와 별도 재현 source 12/12를 실행했습니다. learner stdout은 `static_output`과 문자 단위로 일치하고, image source는 같은 stdout 뒤에 생성 파일 경로 한 줄만 더 냅니다. 저장된 코드 셀 결합 SHA-256은 `d0fbf3edf56bd500f66a01100b07c952258d5311d165aab22af06b6e7e6925da`, 재현 소스 12개의 결합 SHA-256은 `5e3b87aa2a1e51bfdb826eb131f78713e28d98fc516343cea945148bde09a59a`입니다.
- WebP는 모두 1280×640이며 선언 크기와 일치합니다. 파일은 각각 12,290·21,968·13,838·13,196·20,438·14,686 bytes이고, 순서대로 SHA-256 앞 12자는 `4ecf16c90d90`·`2df152d20f0e`·`dc05d6724c12`·`f0414fe86027`·`2873979e7c6d`·`1baa6ec38e94`입니다. 여섯 파일의 순서 결합 SHA-256은 `8cc3b78337984f74d20904f66e228155b4403b8f853f9eed57ae62c1df5d96e9`입니다. 여섯 장을 실제로 열어 한글, 축, 막대·구간, 좁은 여백의 잘림이 없음을 확인했습니다.
- `block_split.blocks == slots[].answer` 12/12, 정답 앵커 유일성·문서 순서 12/12, notebook 해답이 재현 source의 계산 prefix와 일치 12/12, typed table 직사각·dtype 길이 12/12, 이미지·source 실재 6/6을 확인했습니다. staging `binds_cells`는 notebook 60개 셀과 순서·집합·중복 없이 정확히 일치합니다. `check_prose_citations.py` 미해결 0건, `check_deferral_ledger.py` consistent입니다. `check_risk_lines.py`는 이 작업과 무관한 전역 스크립트가 기본 Python의 pandas 미설치로 시작 전에 중단되어 통과 증거로 기록하지 않습니다.

### 보호 경계와 10개 결함 유형 자가 점검

- Adult는 1994 Census의 역사적 label·48,842행/14특징·결측·CC BY 4.0 맥락을 보존하고 고용·신용·복지·개인 권리 결정 금지를 유지했습니다. WDBC는 1993 FNA 이미지 유래·비진단·진단·치료·안전 승인 금지를 유지했습니다. SHAP·Fairlearn 미설치, 명시적 시뮬레이션과 sklearn 실측의 구분, 생성 도구와 hash가 사람 서명을 대신하지 않는다는 경계를 주경로·접기·prompt 하네스·stdout에 반복 고정했습니다.
- 유형 1·2: 여섯 그림의 숫자를 실제 실행값에서 다시 계산했고 stream·table·image의 값·순서·극성이 일치합니다. 유형 3·4: 읽는 법의 코드·출력 인용은 source·stdout에 있으며 판단을 바꾸는 계수·기여·operator 좌표·masking drop·support/interval·세 fairness rate·stress AUC가 화면에 있습니다. 유형 5: 1280×640 실제 렌더를 전량 열어 잘림을 확인했습니다. 유형 6: 파랑은 기준/일반 측정, coral은 위험/차이, 국소 기여의 녹색/빨강은 양/음이라는 그림 내부 문법을 유지했습니다.
- 유형 7: 빈도·최상급 bare-root를 재검색해 `자주 일어나는`과 `가장 투명` 두 주장을 각각 로그 조건부 진술과 추적 가능성 진술로 고쳤습니다. 유형 8: 11절 순서의 인과를 첫 절 접기에 명시했습니다. 유형 9: 새 그림 6개의 15개 pair를 함께 열어 동일 fixture처럼 오인시키는 색·축·label 충돌이 없음을 확인했습니다. 유형 10: notebook, source, 실제 WebP, 실제 stdout을 다시 읽어 이 기록의 수치와 대조했습니다.

### 남은 검수 항목

- 발행 정본과 동일한 Python 3.13·NumPy 2.5.1·scikit-learn 1.9.0 환경에서의 최종 재실행은 리더 발행 단계에 남습니다. 이번 보조 환경의 stdout은 기존 1.9.0 동결값과 일치했지만 버전 자체는 동일하지 않습니다.
- 재현 소스의 한글 글꼴은 macOS `AppleGothic.ttf`를 사용하므로 비-macOS runner에는 Noto Sans CJK KR 등 명시적 글꼴 설치 계약이 필요합니다. 출력 WebP 자체는 저장되어 STATIC 경로에서 외부 글꼴이나 패키지 호출이 없습니다.
- staging 11절의 정본 `concept.json` 병합, frontend 미러 및 기존 인터랙티브 시각자료 동기화는 이 작업의 소유 범위 밖이며 리더가 병합 충돌 없이 수행해야 합니다. 이 라운드에서 건드리지 않은 concept·기존 visual·frontend의 동시 작업을 되돌리지 않습니다.

## 2026-08-02 · model-card evidence 계약 보완

- `ml-15-06-model-card-gate`의 가상 AUC `0.84/0.79/0.76`과 별도 한계 `0.10`을 제거했습니다. 앞 stress 셀이 실제 측정한 baseline `0.783`, noise `0.724`, row-roll `0.648`, worst drop `0.135`와 단일 한계 `0.150`을 risks·code·stdout·typed table·bridge·그림·source·canonical hash에 공통으로 사용합니다. stress 그림 오른쪽 위에 `gate: 0.135 ≤ 0.150`을 실제로 렌더했고, 1280×640·14,686 bytes·SHA-256 `1baa6ec38e94760714a41e12223863f2e464e8550108f9ab224d3ffb9029638f`가 두 번 재생성해 동일했습니다.
- fairness gate는 `review_status == "approved"`일 때만 통과합니다. 실제 packet의 `required`는 False이며, slice support만 30으로 올려 다른 gate를 통과시킨 counterfactual도 `{'required': False, 'approved': True}`입니다. 따라서 actual release는 slice support와 fairness review 두 실패 때문에 False이며, 사람 승인 없는 상태가 열리는 역전 경로는 없습니다.
- use boundary 입력을 `adult_rights_use_allowed=False`와 `wdbc_diagnosis_use_allowed=False`로 각각 만들고 `use_boundaries`가 두 값을 모두 판정하게 했습니다. 반례 실행에서 Adult를 True로 바꾸거나 WDBC를 True로 바꾸면 각각 gate가 False가 됐습니다. 기존 Adult 고용·신용·복지·권리 결정 금지와 WDBC 진단·치료·안전 승인 금지는 약화하지 않았습니다.
- 실제 source 실행 stdout은 `static_output`과 문자 단위로 일치하며 새 card SHA-256은 `e21033821192a4bf20698adede61deeed88d5ddf0c51a3bed078650c9197c639`입니다. `block_split.blocks == slots[].answer`, 정답 앵커 유일성·순서, staging 60개 binding, typed output `stream 12 + table 12 + image 6`을 다시 확인했습니다. 이 보완에서 baseline·concept·기존 visualization·frontend·다른 장은 수정하지 않았습니다.

## 2026-08-02 · 파일 로딩과 상위 5행 후속 개선

- 실습 1~6절의 관측 행을 `data/*.csv` 11개로 물질화했습니다. `data/src/build_fixtures.py`가 기존 seed와 명시적 fixture에서 이를 재생성하며, generated float는 `%.17g`와 `pd.read_csv(..., float_precision="round_trip")`으로 기존 측정값을 보존합니다.
- 12개 코드 셀 중 데이터 셀 11개는 `Path("data/...") → 파일 존재 → 정확한 열 순서 → 결측 → dtype → 유한값 → NumPy/sklearn` 순서로 바꿨습니다. 숫자 열의 `inf/-inf`도 계산 전에 fail-closed합니다. `ml-15-06-model-card-gate`의 `risks`는 관측 데이터가 아니라 승인 정책 config라 코드에 유지했습니다.
- 여섯 `-situation`에 각 입력 파일의 상위 5행 표를 추가했습니다. 작은 fixture는 실제 전체 행만 표시하며 표의 열 이름·값 문자열을 CSV 원문과 직접 대조합니다. 15.6 stress 표도 생략 없이 8특징과 target 전 열을 표시합니다.
- 프롬프트·하네스·구조·bridge·읽는 법에 파일 경로와 schema gate를 반영했습니다. Adult/WDBC 실제 extract인 것처럼 보이지 않도록 모든 CSV를 deterministic synthetic 또는 explicit educational audit fixture로 선언했습니다.
- `/opt/homebrew/anaconda3/bin/python3`(scikit-learn 1.6.1)에서 `/tmp/audit_ml15_file_loading.py`로 12개 `full_solution`과 12개 `outputs/src`를 실행했습니다. AST·stdout/static output·slot answer 1회·`block_split.blocks == slots.answer`를 검사해 실패 0건이었습니다. 이 환경의 encoder가 만든 WebP는 기존 검수본과 byte hash가 달라 canonical 이미지는 frontend known-good mirror에서 복구했으며, 기존 여섯 hash·크기·보이는 수치는 유지했습니다.

### 되돌리지 말 것

- SHAP·Fairlearn 미실행 경계, Adult 권리 결정·WDBC 진단 금지, `0.135 <= 0.150` stress gate, 사람 fairness review 책임을 유지합니다.
- CSV를 다시 코드 리터럴이나 셀 내부 난수 생성으로 되돌리지 않습니다. 데이터가 아닌 coefficient·background·threshold·model-card config를 억지 외부 파일로 만들지도 않습니다.

### 독립 저작자 재감사 보완

- 최초 파일 로딩 개선본의 미리보기 11개가 부동소수점 값을 반올림했고, 15.6은 네 특징 열을 생략한 결함을 수정했습니다. 현재 11개 표는 각 CSV 헤더와 첫 5개 raw row를 문자 단위로 그대로 반영합니다.
- 11개 learner loader와 대응 `outputs/src/*.py`에 파일 존재·정확한 열 순서·결측·dtype·유한값 검사를 같은 순서로 넣었습니다. 슬롯 안에 있던 loader는 `slots[].answer`와 `block_split.blocks`를 함께 갱신했습니다.
- 여섯 bridge의 상태 독립 문장을 고정 리드인 앞으로 옮기고 조사와 risk-config 표현을 다듬었습니다. 구조·하네스·읽는 법은 커밋 CSV와 fail-closed schema 계약에 맞췄습니다.
- Adult·WDBC 사용 금지, SHAP·Fairlearn 미실행, 실제 `0.135 <= 0.150` gate, fairness 사람 승인 경계와 기존 typed outputs·canonical WebP는 변경하지 않습니다.
- Python 3.13.3·NumPy 2.5.1·pandas 3.0.3·scikit-learn 1.9.0·matplotlib 3.11.0에서 learner `full_solution` 12개와 임시 복사한 source 12개를 실행했습니다. stdout 12/12·typed output 12/12가 동결값과 일치했고, 11개 CSV 각각의 숫자 열에 `inf`와 `-inf`를 넣은 22개 음성 시험은 모두 계산 전에 예외로 차단됐습니다.
- `build_fixtures.py`를 임시 경로에서 실행해 CSV 11개의 SHA-256이 정본과 일치함을 확인했습니다. source 그림도 임시 경로에만 생성했으며 canonical WebP 6개의 검수 전후 hash는 `4ecf16c90d90…`, `2df152d20f0e…`, `dc05d6724c12…`, `f0414fe86027…`, `2873979e7c6d…`, `1baa6ec38e94…`로 보존됐습니다.

## 2026-08-03 라운드 3 — 15장 전면 개선 (`ssenbai-refine`)

사용자 지적 세 가지를 목표로 삼았습니다. ① 1~6절 도입부가 앞 장들과 구조가 통일되지 않음 ② 개조식 남용으로 설명의 흐름이 빈약함 ③ 15.7 이후는 학습 콘텐츠·시각자료·실전사례가 무엇을 말하려는지 안 보임.

### 1~6절 — 훅 통일·서술 보강

- 착수 전 실측: **15.1~15.6만** 인용 블록이 없고 `data-color="primary"`를 쓰며 `TL;DR` 줄이 빠져 있었습니다. 같은 장 15.7~15.11과 1·11·14장은 전부 인용 블록 + `emphasis` + TL;DR입니다. **즉 15장 안에서도 앞뒤가 달랐습니다.**
- 훅을 앞 장 형식으로 맞추되 마크업만 갈아 끼우지 않고 1장 수준의 구체적 장면으로 다시 썼습니다. `TL;DR`은 요약이 아니라 "이 절을 읽고 나면 무엇을 판단할 수 있게 되는가"로, `한 줄 정리`는 "화면을 받으면 무엇을 적는가"로 역할을 갈랐습니다.
- **신규 산문의 한국어 명사를 자산 36개·셀 60개와 기계 대조**해 본문에서만 다른 이름을 쓰는 용어 이탈 **5건**을 찾았습니다 — `선택률`→`선발률`(자산 22회·셀 14회와 어긋남), `배경`→`기준 표본`, `구간`→`신뢰구간`, `공백`→`빈칸`, `오차 균등`→`오차율 균등`. 이 대조는 `checks/term_crosscheck.py`에 있습니다. **다음 라운드도 반드시 돌리세요.**

### 7~11절 — 시각자료·실습 그룹 신설

착수 전 상태: 다섯 절 모두 **`visual` 0개 · `binds_cells: []`**. 등록 자산 36개가 전부 1~6절에만 묶여 있었습니다. 재작성 후 **절당 시각자료 4개 + 10셀 실습 그룹**을 갖습니다(자산 36→56, 셀 60→110).

- 신규 fixture 7개를 `data/`에 커밋했습니다(README 등재 완료). 전부 **교육용 감사 fixture**이며 코드 출력은 지어내지 않고 실제 실행해 확정했습니다. **15.11은 임베딩·검색기·재정렬기·언어모델을 한 번도 호출하지 않습니다.**
- 15.7의 `choose_route` 개념 블록은 `rule_blocked=False` 4-튜플만 돌려 **`if rule_blocked` 분기가 구조적으로 한 번도 실행되지 않았습니다.** 실습 셀로 옮기며 240행 CSV·사례별 귀속 출력이 생겨 죽어 있던 분기가 살아났습니다.

### 개선↔검증 루프에서 드러난 것 (다음 저작자를 위한 기록)

산문만 읽어서는 보이지 않고 **화면과 데이터를 함께 열어야** 드러난 결함들입니다.

- **시각자료가 본문과 다른 순서로 그려짐** — 15.9 v3 열이 본문 선언과 3·4번이 뒤바뀌어, 학습자가 시킨 대로 단계 번호를 옮기면 조사 시작점을 반대로 고르게 됐습니다.
- **화면이 CSV 실측과 반대 결론** — 15.10 v2의 뒤집힌 사다리가 `unit_179`(센서 고장 True)를 `통과`로 적었습니다. 원인은 "순서 뒤집기"를 **완결형 조기 반환이 아니라 사다리 재배열**로 그린 것이었고, 실제 실패 양상은 `pitfalls` 표 1행이 이미 지목하고 있었습니다.
- **시각자료가 실습 셀과 반대 배치** — 15.9 v1이 `train/test` 이름을 뒤집어 적었습니다(개수만 우연히 일치).
- **절 사이 사례 번호 충돌** — 15.7과 15.9가 `case_###` 이름공간을 공유해 `case_000`이 두 절에서 다른 문의였습니다. 15.9를 `sc_###`로 분리하고 게이트에 `case_###` 침입 검사를 넣었습니다.
- **절 사이 목록 불일치** — 15.11의 출시 묶음 아홉 항목이 15.8의 아홉 줄과 **개수만 같고 구성원이 달랐습니다.** 8절 아홉 줄을 그대로 두고 RAG 전용 둘에 `RAG 추가` 표시를 달아 열한 줄로 확장했습니다.
- **색 문법이 자산 간 뒤집힘** — 15.8 v3/v4에서 같은 판정 문자열이 primary/accent로 갈렸고, 15.10 v2에서 최악 결과가 중간 심각도 색이었습니다.
- **`else` 분기 문구가 특정 상태에서 거짓** — 15.7 v4가 회색 행 0개인 상태에서도 "회색으로 남은 두 지표는 아직 보지 않았다"고 말했습니다.

### 게이트 (`checks/`)

절별 게이트와 변조 케이스를 남겼습니다. **게이트 PASS는 "본문이 그림과 일치한다"가 아니라 "검사된 축 중 위반이 없다"는 뜻입니다.** 각 게이트 상단에 잡히지 않는 계열을 명시해 두었습니다.

라운드 중 발견한 게이트 설계 교훈:
- 앵커는 **main flow 내 유일 등장**을 강제해야 합니다. 짧은 토큰은 문단을 통째로 지워도 다른 위치에서 살아남습니다.
- `caption` 필드를 반드시 수집해야 합니다(8장에서 이것 때문에 결함이 통과했습니다).
- 용어 대조는 "있어야 할 것"만 보면 안 되고 **폐기한 동의어의 잔존**도 봐야 합니다.
- 수치는 "화면에 존재하는가"가 아니라 **양쪽 값을 실제로 비교**해야 합니다(`0.432`도 `0.462`도 화면에 있으니 "가장 높다"가 어디 붙든 통과합니다).
- **분량 상한을 게이트에 두지 마세요.** 내용 오류가 "길다"로 가려집니다.
- 문자열 고정으로 되돌림을 막으면 **다음 라운드의 정당한 개선도 막습니다.** 되돌림 방지와 개선 봉쇄가 같은 장치 위에 있습니다.

### 되돌리지 말 것

- 15.11의 종장 논지 2문장(`생성 도구가 아무리 그럴듯한 문장과 확신에 찬 요약을 내놓아도` / `증거를 대신하지도 사람의 서명을 대신하지도 책임 있는 결정을 대신하지도 않습니다`). `human_review_signed`를 계산 결과가 아니라 **별도 줄**로 둔 설계가 이 주장을 코드로 뒷받침합니다 — 위험 비율을 허용치 아래로 내려도 서명이 없으면 `release_allowed: False`입니다.
- 실행 경계 선언(SHAP/Fairlearn 미실행, 15.11의 LLM·임베딩 미호출), Adult 권리 결정·WDBC 진단 금지, 사람 승인 책임.
- 신규 fixture를 코드 리터럴이나 셀 내부 난수로 되돌리지 마세요.
