# 기계학습 트랙 저작 표준 (ml-track) — v2 2026-07-24 전면 고도화 반영

> **v2 개정(2026-07-24, 사용자 확정)**: 정본 학습자료가 `/Users/hobongs/Desktop/ssenbai_학습자료/기계학습/`
> (18장·113절·Flow 1,169·시각 설계 622·실습 226)로 교체됐다. 이에 따라:
> 1. **목차 = 18장 113절**(§2의 구 10장 표는 폐기 — curriculum.json ml 트랙이 정본).
> 2. **코드 실습 = 단일 구성**: easy/medium/hard 변형·distractor 폐지. 자료가 명세한
>    `full_solution`·`slots`·`block_split`·`static_output`을 **`variants.easy` 단일 키**로 담는다
>    (플랫폼 폴백·졸업 바 숨김 지원 2026-07-24 — resolveVariant·ProblemView). hints 선택,
>    `reveal_on_complete: false`. 블록 계약(인라인 blocks==slot answers·앵커 유일·문서 순서 /
>    전체 재구성 1슬롯 join==full)은 그대로 유효하다.
> 3. **훅 라벨 변경**: 절 시작은 `어디에 쓰이나요?`(자료 규칙 — 기존 `AI 어디에 쓰이나요?` 대체).
>    TL;DR·왜 배우나요?는 자료 절 구성에 따르되 자료에 없으면 창작하지 않는다.
> 4. **시각자료 전량 렌더(사용자 확정)**: 각 절의 설계안 5~6개를 **전부** 실제 렌더한다
>    (설계 명세의 삽입 위치·이해 목표·표현·고정/변화·관찰·재현·접근성·출처를 따름).
>    표현이 정적이면 frames(vizstyle), 조작-반응이면 결정론 SVG/HTML(DESIGN v2 §4·tokens.css), **3D면 plotly 자동 회전 HTML(DESIGN v2 §5·plotly3d.py)**.
> 5. **assessment 문항 제외**(자료 정책 — 후속 단계 별도 제작). 기존 10장 퀴즈는 폐기.
> 6. 데이터는 자료의 장별 데이터·라이선스 결정을 그대로 따른다(예: 4장 California 행 재배포
>    보류 → Concrete 대체). 자료 밖 데이터 임의 채택 금지.
> 아래 v1 본문(§3~§9b)은 서사·데이터·viz·검수 원칙으로서 계속 유효하되, 변형·훅·목차 관련
> 조항은 위 v2가 우선한다.

> ML 트랙(`ml.*`) 레슨 저작 시 필독. 공통 규격은 `curriculum-authoring` SKILL.md·`docs/content-schema.md`,
> 과목 심화는 `references/subjects/03-machine-learning.md`(스택·셀 표준·오답 광맥·검수 사유)가 정본이다.
> math-track §2(본문 구성·훅·TL;DR·구분선 리듬)·§4.4(상태 해설 문단 분리)와
> programming-data-track §4(코드·출력·흐름 주석·타입 어노테이션)·§5(AI 협업 대화 표현)를 그대로 상속한다.

## 목차
1. 트랙 정체성 — 무엇을 소유하는가
2. 확정 목차와 레슨 슬러그
3. 개념 서사 표준 — 수식 6단계·활용 상태·역사 서사
4. 실제 데이터 표준 — 출처·라이선스·내장 방식
5. 파이프라인 범위 규칙
6. 시각자료 — frames + 결정론적 SVG 인터랙션(신규 허용)
7. 실습 셀 구성 — 원리 셀과 실무 셀
8. 2026 AI 협업 통합
9. 퀴즈(assessment) 표준
10. 검수 체크(반려 사유)

## 1. 트랙 정체성 — 무엇을 소유하는가

- 소유: **"학습이라는 문제" 자체** — 일반화·과적합·평가·검증·모델 선택·leakage, 그리고 현업 ML 워크플로(전처리→학습→평가→개선→운영)의 판단.
- 비소유(참조 연결): 미분·경사하강·확률 원리는 수학 트랙, python·numpy·pandas·SQL 기초와 검증 습관은 프로그래밍 트랙. **재강의 금지** — `related_lessons`(lesson.json, content-schema §2)로 연결하고 본문에는 한 문장 다리만 둔다.
- 신경망(MLP·autograd·학습 루프 심화)은 딥러닝 과목 소관 — 9장 말미 "신경망으로 가는 다리" 예고만 허용.

## 2. 확정 목차와 레슨 슬러그 (2026-07-23 사용자 승인)

| 챕터 | slug | 제목 | 활용 상태 축 |
|---|---|---|---|
| 1 | `learning-from-data` | 학습이라는 문제 — 규칙 작성에서 데이터 학습으로 | 개념 장 |
| 2 | `first-pipeline` | 첫 파이프라인 — 문제 정의부터 기준 모델까지 | 활발 |
| 3 | `linear-regression` | 선형 회귀 — 손실·경사하강·해석 | 활발(기준·해석) |
| 4 | `logistic-regression` | 로지스틱 회귀와 분류의 언어 | 활발(기준·스코어카드) |
| 5 | `evaluation-validation` | 평가와 검증 — 지표 선택·교차검증·leakage | 활발(전 모델 공통) |
| 6 | `trees-and-ensembles` | 결정트리에서 앙상블로 — RF·그래디언트 부스팅 | 활발(정형 주력) |
| 7 | `xgboost-pipeline` | XGBoost 실무 파이프라인 — 이탈 예측 종단 | 활발(전략 예시) |
| 8 | `unsupervised-learning` | 비지도 학습 — 군집·차원축소·이상 탐지 | 활발(조건 명시) |
| 9 | `model-genealogy` | 계보와 선택 — kNN·나이브 베이즈·SVM은 어디로 갔나 | 역사·제한적 |
| 10 | `ml-in-production` | 운영 관점 — 배포·모니터링·드리프트, 그리고 2026 | 활발(범위 조절) |

레벨 배치: L1(1·2) L2(3·4·5) L3(6·7) L4(8·9) L5(10). 장당 6절, 섹션 id·순서는 curriculum.json
`sub_topics[].section_id`가 정본. 구 스텁 중 `linear-regression`·`logistic-regression`은 slug 승계,
나머지(python-numpy-foundations·tensors-autograd·mlp-from-scratch·training-loop-optimization·evaluation-metrics)는 폐지.

## 3. 개념 서사 표준

**수식 6단계(하드 규칙)** — 수식이 등장하는 절은 반드시 이 순서로 전개한다:
① 해결하려는 문제와 직관 → ② 기하학적·시각적 의미(visual 블록) → ③ 핵심 수식과 각 기호의 의미(formula 블록, 기호 표) → ④ 간단한 수치 예시(손 계산 가능한 규모) → ⑤ 코드·실제 데이터 적용(노트북 셀 연결) → ⑥ 학습자가 자주 하는 오해와 판단 기준. 수식만으로 설명하는 절은 반려.

**활용 상태 선언(장 도입)** — 각 장 1절 훅 직후에 그 모델·기법의 현재 위치를 선언한다: `활발히 사용` / `조건부 사용(조건 명시)` / `역사적·교육적`. 판단 근거(활용 분야·데이터 규모·성능·계산 비용·해석 가능성·운영 환경)를 2~4문장으로 쓰고, **저작 시 WebSearch로 최신 근거를 확인**해 notes.md에 출처를 기록한다. 오래됐다는 이유만으로 "안 쓰인다"고 단정하면 반려.

**역사 서사(9장 + 해당 절)** — `이전 접근 → 등장 → 해결한 문제 → 드러난 한계 → 후속 모델 → 현재 위치` 구조를 쓰고, 변천을 성능 순위로 축소하지 않는다 — 데이터 요구량·학습/추론 비용·해석 가능성·구현 난이도·지연시간·유지보수성을 함께 비교(표 권장).

**사실·해석 구분** — 성능 수치·활용 현황은 출처 있는 사실만, 저작자 해석은 "~로 볼 수 있습니다" 류로 구분 표기.

## 4. 실제 데이터 표준

전면 STATIC·자기완결 원칙은 유지하되, **공개 데이터의 소형 추출본을 실측·검증해 셀 내 생성 코드로 내장**한다(프로그래밍 트랙 Online Retail II 방식).

- 확정 후보: Online Retail II(CC BY 4.0 — 2·7장, 프로그래밍 트랙과 연속), Palmer Penguins(CC0 — 1장), California Housing(공개, sklearn 내장 — 3장), UCI Adult(CC BY 4.0 — 4·6장), Bike Sharing(CC BY 4.0 — 필요 시). 다른 데이터 채택 시 출처·라이선스·규모·주요 특성·품질 문제·개인정보 위험을 확인하고 notes.md에 기록.
- 추출본은 원 데이터의 **실제 행 값**이어야 한다(행 수십~수백 규모). 지어낸 값 삽입 금지. 추출 방법(스크립트·시드)을 notes.md에 남긴다.
- 장 1절(또는 데이터 등장 절)에 데이터 카드(text 블록): 출처·라이선스·전체 규모 대비 추출 규모·알려진 품질 문제.
- 성능 수치는 전부 시드 고정 실측(재현 커맨드 notes.md) — 그럴듯한 임의 수치는 반려(subjects/03 §4). 비현실 정확도 게이트 유지.

## 5. 파이프라인 범위 규칙

원칙의 12단계 전체 흐름(문제 정의→…→비용·윤리)은 **7장과 10장에서 완결**한다. 다른 장은 그 장의 학습 목표에 필요한 단계까지만 — 억지로 전체 배포 시스템을 붙이지 않는다. 각 단계에는 코드 나열이 아니라 **실무자가 내리는 결정과 이유**(선택지·트레이드오프)를 text 블록으로 병기한다. 10장 일반론 심화는 ⑩배포·운영 과목 소관(중복 저작 금지, subjects/03 §7).

## 6. 시각자료 — frames + 결정론적 SVG 인터랙션 (2026-07-23 사용자 승인)

frames(미리 렌더 + 상태 버튼) 표준(math-track §4~§5)은 그대로 유지하며, **이 트랙은 결정론적 SVG 인터랙션을 추가 허용**한다.

- **허용 기준**: 연속적 조작-반응이 학습 포인트 그 자체일 때만 — 예: 경사하강 스텝 진행(스텝 버튼·이산), 분류 threshold 슬라이더 ↔ 혼동행렬/precision·recall 동기 변화, 결정경계 관찰, 트리 분기 탐색. 정적 비교로 충분하면 frames를 쓴다(기본값은 여전히 frames).
- **결정론(하드 규칙)**: 같은 입력 → 항상 같은 화면. `Math.random`·`Date`·네트워크·외부 상태 금지. 데이터·계수는 파일 안에 하드코딩(본문 수치와 결속).
- **형식**: 단일 자기완결 `.html`(inline SVG + vanilla JS + inline CSS). `visualizations/{viz_id}.html`, index.json에 `type:"interactive"` + `asset` + `sandbox:{iframe_attrs:"allow-scripts", csp:"default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'"}` + `max_height_px`(레거시 html viz와 동일 스키마, content-schema §6). 외부 `http(s)://` 참조 0(게이트 검사 대상).
- **디자인**: Paper & Ink 토큰 값을 인라인으로(화이트 캔버스·잉크 텍스트·app blue 액션·각진 모서리). SVG 내 텍스트는 한글 허용(프레임과 달리 폰트 렌더가 브라우저 소관)하되 라벨은 짧게.
- **관찰 명세(하드 규칙)**: visual 블록 `body_md`에 ① 이 자료가 무엇을 이해시키는가 ② 어떤 요소가 변하는가 ③ 학습자가 무엇을 관찰해야 하는가를 반드시 서술. 조작 안내(버튼·슬라이더)도 본문에 쓴다.
- 접근성: 슬라이더·버튼에 라벨, 초기 상태만으로도 정적 스냅샷으로 의미가 성립해야 한다(JS 실패 시 폴백).

## 7. 실습 셀 구성 — 원리 셀과 실무 셀 (subjects/03 §2~§3 정본)

- 스택: `sklearn`(주)+`xgboost`, 원리 셀만 `numpy`. **sklearn을 numpy로 재현하는 저작 금지(반려)**, 탭 병기 금지, 트리 스크래치 구현 금지("분기 로직 읽기"로 대체).
- 표준 리듬: 개념(원리) → 원리 셀(numpy 한 스텝) → 개념(현업은 라이브러리로) → 실무 셀(sklearn) → 실무 셀(파이프라인). 원리 셀은 easy·medium 2변형 허용(hard 생략 가능), 실무 셀은 3변형.
- 흐름 주석·타입 어노테이션(programming-data-track §4, 2026-07-23) 처음부터 적용.
- medium distractor는 실무 실수 광맥을 쓴다: split 전 scaler fit(leakage), test로 조기종료, 불균형에 accuracy, test에 `fit_transform`. **leakage 패턴이 정답 블록에 들어가면 치명 반려.**
- 출력: 지표 수치 실측, confusion matrix는 표, feature importance는 수치 출력(차트 이미지 금지).
- 블록 계약(전 트랙 공통): 인라인 `blocks==슬롯 answers`·슬롯 문서 등장 순서·앵커 유일(`count==1`), hard 1슬롯 `answer==full_solution`·`''.join(blocks)==full_solution`(빈 줄 포함).

## 8. 2026 AI 협업 통합

프롬프트 사용법을 별도 유행 요소로 삽입하지 않는다 — 각 장의 실제 문제 해결 지점에 배치한다(표현 표준은 programming-data-track §5). 최소 배치: 5장 "AI가 짠 학습 코드에서 leakage 찾기", 7장 "튜닝 요청과 결과 검증", 10장 "자동화할 작업 vs 사람이 판단할 작업 구분 + 데이터 유출·편향·저작권·보안 위험". 도구 제품명은 일반화("AI 코딩 도구").

## 9. 퀴즈(assessment) 표준

장당 4~6문항(`assessment.json`, content-schema §10). 소재는 판단 문제 우선(subjects/03 §6): leakage 발견, 지표 선택(불균형→precision/recall/F1), split 전략(시계열에 랜덤 split), train 98%/val 61% 다음 행동, AI 생성 코드 결함 발견. 정답 해설에 "왜 다른 선택지가 틀렸는가"를 포함.

## 9b. 파일럿(3장) 확정 사항 — 2026-07-23 리더 보정 (§3~§9보다 우선)

1. **워크플로 절 visual 면제**: sklearn 파이프라인 조립·계수 해석처럼 코드-출력-해설 리듬이 주인 절은 visual 0이 정당하다(수식 6단계의 ② 시각 단계는 "수식이 등장하는 절"에만 요구). 기계 배치 금지 원칙 유지.
2. **원리 셀(role=scratch) 범위**: 경사하강 한 스텝·손실 계산에 더해 **forward 선형 결합 등 "학습 메커니즘의 원리"를 드러내는 numpy 셀**을 허용한다. 기준은 "sklearn API의 재현이 아니라 메커니즘의 노출"인가. easy·medium 2변형(hard 생략).
3. **흐름형 노트북 허용**: 데이터 내장 셀을 장 첫 셀에 두고 이후 셀이 상태를 이어받는 프로그래밍 트랙식 흐름형을 허용한다(연속 실행 실측 검증 필수, 재내장 반복 금지).
4. **concept 태그 정규 사전**: 별도 사전 파일 확정 전까지 이 문서의 태그 대장이 정본이다. kebab-case 영문 `ml.{slug}`로 주조하고 저작 후 리더가 대장에 통합한다. assessment `usage`는 사전 확정 전 `lesson_quiz`만.
   - 대장(전 10장 통합, 2026-07-23): `ml.anomaly-detection` `ml.bagging` `ml.baseline-comparison` `ml.baseline-model` `ml.batch-inference` `ml.churn-definition` `ml.class-imbalance` `ml.cluster-selection` `ml.clustering` `ml.coefficient-interpretation` `ml.confusion-matrix` `ml.cross-entropy` `ml.cross-validation` `ml.data-drift` `ml.data-leakage` `ml.decision-boundary` `ml.decision-tree` `ml.early-stopping` `ml.eda-for-modeling` `ml.ensemble-selection` `ml.error-analysis` `ml.feature-importance` `ml.feature-scaling` `ml.generalization` `ml.gradient-boosting` `ml.gradient-descent` `ml.imbalanced-metrics` `ml.impurity` `ml.information-gain` `ml.kmeans` `ml.knn` `ml.label-delay` `ml.learning-rate` `ml.model-monitoring` `ml.model-selection` `ml.model-serving` `ml.mse` `ml.naive-bayes` `ml.odds-ratio` `ml.overfitting` `ml.pca` `ml.pipeline` `ml.pr-auc` `ml.precision-recall` `ml.preprocessing-fit-transform` `ml.probability-output` `ml.problem-definition` `ml.problem-types` `ml.psi` `ml.random-forest` `ml.realtime-inference` `ml.regularization` `ml.representation-learning` `ml.responsible-ai` `ml.retraining` `ml.roc-pr` `ml.sigmoid` `ml.silhouette` `ml.supervised-learning` `ml.svm` `ml.threshold` `ml.threshold-tuning` `ml.train-test-split` `ml.train-val-split` `ml.training-serving-skew` `ml.unsupervised-evaluation` `ml.validation-gate` `ml.xgboost`

## 10. 검수 체크(반려 사유)

subjects/03 §9(sklearn numpy 재현·탭 병기·재현 불가 수치·정답 블록 leakage·트리 스크래치) + math·programming 상속 규칙 위반에 더해:
- 수식 6단계 서사 위반(수식만으로 설명·수치 예시 부재)
- 활용 상태 선언 부재 또는 근거·출처 없는 단정
- 역사 서사를 성능 순위로 축소
- 지어낸 데이터 값·미확인 라이선스 데이터 사용
- SVG 인터랙션의 비결정론(Math.random·Date)·외부 참조·관찰 명세 부재
- 필요 없는 장에 전체 배포 파이프라인 강제 적용
- 수학·프로그래밍 트랙 재강의(§1 비소유 위반)
