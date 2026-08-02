# 저작 노트 — ml.feature-engineering-pipeline (10장 특성공학과 안전한 Pipeline)

- 상태: `in_review` (사람 검수 대기). 단일 구성 variants.easy (ML 트랙 v2), assessment 미포함(F-QUIZ-001 미구축).
- 자료 정본: `/Users/hobongs/Desktop/ssenbai_학습자료/기계학습/chapters/10_특성공학과_안전한_Pipeline/` (읽기 전용).
- 섹션 순서(curriculum정본): numeric-transforms-missing → categorical-encoding → target-encoding-leakage → time-lag-aggregation → columntransformer-pipeline → schema-test-parity (자료 01→06).

**2026-07-30 카드뉴스 전환.** 절당 블록을 45~46 → 59~73으로 늘리고 뭉친 3~5문장 문단을 개조식 카드로 쪼갰습니다.
- API 이름 밀도가 높은 챕터이므로 본문은 **"이 도구가 무엇을 막아 주는가"**를 리드인으로 앞세우고, 동작 메커니즘은 접기로 내렸습니다.
- `쉽게 풀어보기 — <질문>` 접기 36개 신설(`default_open: false`, 깊이 1). 위험 절에는 `(숫자로 보기)` 접기를 두어 **틀린 순서로 했을 때 어떤 숫자가 좋아 보이는지**를 수치로 시연합니다 — naive target encoding(train 0.99 / CV 0.93 / 배포 0.68 vs 올바른 순서 0.81 / 0.74 / 0.72), 시간 데이터에 random KFold(0.88 vs 0.74), schema failure율 2%→12%에서 MAE 4.9→4.3으로 **개선돼 보이는** selection bias. 이 표들은 실측이 아니라 방향을 보이는 예시이므로 헤더에 `(예시 값)`을 표기했습니다.
- `visual` 블록 20개는 문면 무변경(HEAD와 바이트 동일). 3절 '주경로와 심화' 인용 블록과 `(심화)` 접두어 소제목도 하류 인용 앵커이므로 유지했습니다.
- 이 챕터 6개 절은 `body.katex: false`이나, 렌더러(`MarkdownKatex`)는 플래그와 무관하게 `rehype-katex`를 적용합니다. 즉 `$...$`도 수식으로 렌더되며, 이 챕터가 수식을 백틱·코드펜스로 적은 것은 선택입니다(제약이 아님).

## 데이터 카드 (자료 라이선스/데이터 결정 인용)

- 10장 데이터: **UCI Adult (CC BY 4.0)** + **UCI Bike Sharing (CC BY 4.0)** (라이선스 매트릭스 §33). Adult로 수치·결측·one-hot·ordinal·고카디널리티를, Bike로 시간·lag·rolling 집계를 맥락으로 다룬다.
- **코드 행은 모두 고정 합성 fixture** — 장 README·라이선스 매트릭스 결정 그대로. 공개 데이터 원문 행을 재배포하지 않고, Adult형/Bike형 범위를 본뜬 소형 합성 값만 셀에 내장한다. 개인정보·재식별 위험 열(ID)은 등장하지 않는다.
- 안전 계약(자료): encoder/scaler/target 통계는 train fold에서만 fit, 미래 날씨·prediction time 후 집계·자기 라벨 포함 target encoding·합계 열 차단, unseen category/dtype/열 순서/timezone/artifact hash/feature names를 schema·parity 하네스로 검증.
- **leakage 방지 장**: 정답 블록에는 leakage 패턴을 넣지 않았다. 자료가 leakage를 오답/금지 소재로 서술한 부분(naive target encoding, 전체 fit median, shift 없는 rolling 등)은 본문 서술로만 남기고, 실습 정답 블록은 모두 안전 패턴(train-only fit, out-of-fold cross-fitting, shift 뒤 rolling, 시간 cutoff, 이름 기반 reindex)으로 구성.

## 실측 재현 커맨드

```
/Users/hobongs/Desktop/SsenbAI/tools/viz/.venv/bin/python \
  /private/tmp/.../scratchpad/measure_fe.py     # 전 12셀 stdout 실측 (py3.13.3/numpy2.5.1/pandas3.0.3/sklearn1.9.0/xgboost3.3.0)
```

각 셀은 자기완결(독립 실행). static_output은 실측 stdout에서 마지막 개행 1개만 제거해 저장(레퍼런스 관례).

## 스택 매핑 결정 (하드 규칙: sklearn>xgboost>pandas>numpy>python — full_solution의 최상위 라이브러리)

자료의 `stack: python` 라벨은 무시하고 셀이 실제로 배우는 최상위 라이브러리로 재매핑:

| cell id | 자료 stack | import | 채택 stack | 사유 |
|---|---|---|---|---|
| ml-10-01-impute-scale | python | numpy, **sklearn** | `sklearn` | SimpleImputer·StandardScaler |
| ml-10-01-clip | python | **pandas** | `pandas` | pd.Series·quantile·clip |
| ml-10-02-onehot | python | pandas, **sklearn** | `sklearn` | OneHotEncoder |
| ml-10-02-ordinal | python | numpy, **sklearn** | `sklearn` | OrdinalEncoder |
| ml-10-03-crossfit | python | pandas, **sklearn** | `sklearn` | KFold |
| ml-10-03-rare | python | **pandas** | `pandas` | value_counts·where·map |
| ml-10-04-lag | python | **pandas** | `pandas` | shift·rolling |
| ml-10-04-cutoff | python | **pandas** | `pandas` | Timestamp·boolean filter |
| ml-10-05-pipeline | python | numpy, pandas, **sklearn** | `sklearn` | ColumnTransformer·Pipeline·LogisticRegression |
| ml-10-05-lineage | python | pandas, **sklearn** | `sklearn` | ColumnTransformer·get_feature_names_out |
| ml-10-06-schema | python | **pandas** | `pandas` | DataFrame dtype 감사 |
| ml-10-06-parity | python | numpy, pandas, **sklearn** | `sklearn` | ColumnTransformer·Pipeline·predict |

role: 전 셀 `practice`(자료 값 그대로). scratch 없음(자료가 원리 셀을 두지 않음 — 전부 실무 라이브러리 사용 셀).

## 자료 대비 보정 사항

### 1. static_output 실측 차이 — ml-10-06-schema (채택: 실측)

- 자료 참고값:
  ```
  {'missing': [], 'extra': [], 'dtype_ok': True}
  {'missing': [], 'extra': [], 'dtype_ok': False}
  ```
- **실측(pandas 3.0.3):**
  ```
  {'missing': [], 'extra': [], 'dtype_ok': False}
  {'missing': [], 'extra': [], 'dtype_ok': False}
  ```
- 원인: pandas 3.0에서 문자열 리스트 `["admin"]`의 기본 dtype이 `object` → **`str`**로 변경됨(`str(good["job"].dtype)=="str"`). 자료의 `expected={"job":"object"}`가 더는 일치하지 않아 `good` 프레임도 `dtype_ok:False`가 된다.
- 처리: 하드 규칙(§4 "version diff → adopt measured")에 따라 **실측값 채택**. 코드는 자료 그대로 보존(내용 불변). 본문에 이 출력 수치를 인용한 문장은 없어 개념 보정 불필요.
- **판단 지점(사람 검수):** 이 셀의 의도된 대비(good=PASS / bad=FAIL)가 pandas 3.0에서 약화됨(둘 다 False). 검수자가 (a) 현 상태 유지(실측 정직) 또는 (b) `expected`의 job dtype을 `"str"`로 갱신해 원 의도를 복원 중 택일 권장. 저작 범위상 자료 코드를 임의 변경하지 않고 실측+플래그로 남김.

### 2. 벤라인 경고 — ml-10-04-lag (stdout 영향 없음)

- `df[["date","demand","lag1","roll3"]].round(2)`가 datetime `date` 열에 대해 `UserWarning: obj.round has no effect with datetime...`를 stderr로 낸다. **stdout(=static_output)은 자료와 완전 일치**(표 6행). 결정론적·양성 경고.
- 처리: 자료 코드 보존(내용 불변), static_output은 clean stdout. 판단 지점으로 기록.

### 3. 블록 계약 보정

- 없음. 전 12셀에서 `block_split.blocks == slots answers`(3블록=3슬롯), 각 answer는 full_solution에 정확히 1회 등장, 문서 순서 일치. 자료 명세가 계약을 이미 만족해 경계 보정 불필요.

## viz 렌더 대장 (설계안 VN ↔ 렌더 viz id ↔ 표현)

frames 29 + interactive SVG 1 = 30(절당 5). 자료 설계안 삽입 위치(Flow 뒤) = concept flow 배치. frames는 1280×720·ASCII·화이트/블루 팔레트. src/*.py 커밋.

| 절 | 설계안 | 렌더 viz id | 표현 |
|---|---|---|---|
| 01 | V1 결측 원인 분기 | numeric-missing-cause-branches | frames(3상태 flowchart) |
| 01 | V2 train median 경계 | numeric-train-median-boundary | frames(2상태 pipeline 비교) |
| 01 | V3 표준화 자 | numeric-standardize-ruler | frames(3상태 z-score) |
| 01 | V4 극단값 심의대 | numeric-outlier-review-gate | frames(3상태 decision) |
| 01 | V5 운영 분포 계기판 | numeric-ops-distribution-dashboard | frames(2상태 line) |
| 02 | V1 명목/순서 갈림길 | categorical-nominal-ordinal-fork | frames(2상태) |
| 02 | V2 one-hot 스위치판 | categorical-onehot-switchboard | frames(3상태) |
| 02 | V4 ordinal 계단 | categorical-ordinal-stairs | frames(4상태) |
| 02 | V3 unknown 빈 벡터 | categorical-unknown-empty-vector | frames(2상태) |
| 02 | V5 범주 사전 drift | categorical-dictionary-drift | frames(3상태 stacked bar) |
| 03 | V1 자기 정답 누수 고리 | target-self-label-leak-loop | frames(2상태) |
| 03 | V2 3-fold cross-fit 회전문 | target-crossfit-rotation | frames(3상태) |
| 03 | V3 smoothing 저울 | target-smoothing-scale | **interactive SVG**(count 슬라이더 — 연속 조작-반응) |
| 03 | V4 rare 병합 전후 | target-rare-merge-sankey | frames(2상태) |
| 03 | V5 encoding lineage 감사표 | target-encoding-lineage-audit | frames(2상태 PASS/FAIL) |
| 04 | V1 예측 시점 문 | time-prediction-gate | frames(3상태 timeline) |
| 04 | V2 shift 전후 표 | time-shift-lag-table | frames(3상태 table) |
| 04 | V3 as-of 집계 창 | time-asof-window | frames(3상태) |
| 04 | V4 예보와 관측 갈림길 | time-forecast-vs-observed | frames(2상태) |
| 04 | V5 DST 시계 | time-dst-clock | frames(2상태) |
| 05 | V1 열별 분기 레일 | pipeline-column-rails | frames(3상태 DAG) |
| 05 | V2 fold 안의 Pipeline | pipeline-fold-fit-transform | frames(3상태 fit/transform) |
| 05 | V3 feature 이름 펼침 | pipeline-feature-name-tree | frames(2상태 tree) |
| 05 | V4 artifact 봉인 상자 | pipeline-artifact-seal | frames(2상태 hash) |
| 05 | V5 raw→transformed 모니터 | pipeline-raw-transformed-monitor | frames(2상태 2패널) |
| 06 | V1 schema 여권 | schema-passport | frames(3상태 card) |
| 06 | V2 missing/extra/dtype gate | schema-missing-extra-dtype-gate | frames(3상태 gate) |
| 06 | V3 열 순서 셔플 | schema-column-order-shuffle | frames(3상태) |
| 06 | V4 timezone parity | schema-timezone-parity | frames(2상태) |
| 06 | V5 E2E parity 신호등 | schema-e2e-parity-signal | frames(3상태 train/batch/online) |

**표현 판단 근거:** V3 smoothing만 "count 슬라이더가 연속 값으로 결과를 구동"하는 조작-반응이 학습 포인트 그 자체라 결정론 SVG(ml-track §6)로 저작. 나머지 29개는 정적/상태 비교(카드·flowchart·decision table·표·bar·line 스냅샷·timeline)라 frames. SVG는 Math.random/Date/네트워크 없음, Paper&Ink 토큰 인라인, sandbox(allow-scripts + CSP) 선언.

## 판단 지점 (사람 검수 인계)

1. **ml-10-06-schema 출력 약화(위 보정 §1):** pandas 3.0 dtype 변경으로 good/bad 대비가 약해짐. `expected` job dtype을 `"str"`로 갱신할지 검수 결정.
2. **ml-10-04-lag 경고(위 보정 §2):** datetime round UserWarning(stderr, 출력 무영향). 자료 코드 보존. 원하면 `df[["demand","lag1","roll3"]].round(2)`로 수치 열만 반올림해 경고 제거 가능(출력 동일) — 자료 원문 변경이라 검수 승인 필요.
3. **시각자료 육안 검수:** frames 29개는 렌더 이미지라 토큰 자동 주입 불가 → 화이트 캔버스·단일 블루·ASCII·1280×720를 저작 표준으로 강제했으나 디자인 정합은 검수 육안 확인 필요(math-track §6.1 정책). SVG 1개는 초기 상태만으로 정적 의미 성립(JS 실패 폴백).
4. **binds_cells:** 절마다 intro 마크다운 1 + 코드 2 + 중간 마크다운 1 = 4개 셀을 바인딩. 자료의 output_visual_ref(예: 실습1→V2·V3)는 개념 시각자료가 이미 해당 절에 모두 배치돼 별도 셀↔viz 링크 필드는 두지 않음.
5. **활용 상태/역사 서사:** 10장은 운영·배포 관점 절이라 수식 6단계·활용 상태 선언은 해당 없음(워크플로 절 visual 면제 원칙, ml-track §9b·§5). 코드-출력-판단 리듬으로 저작.

## 2026-07-24 v2 표준 개정

DESIGN.md v2(2026-07-24)에 맞춰 개정했다: 인터랙티브 HTML 1종(target-smoothing-scale)을 v2 스켈레톤(토큰 :root·영문 전용·프리셋 step+양자화 슬라이더·readout 카드·결정론 fixture)으로 재작성하고, frames 29종을 v2 팔레트로 재렌더했다(tableframe·textframe 공용 헬퍼 팔레트 교체 포함). concept.json에는 4장 md의 '주경로와 심화' 콜아웃 1절(target encoding)을 삽입하고 대응 소제목 2개(고카디널리티 병합·다중 클래스)에 '(심화)' 접두를 붙였다. index.json sandbox(allow-scripts, default-src 'none' CSP)는 기존 값 검증 완료. playwright pageerror 0·외부 요청 0·seed 게이트 통과. content_version 1→2.

## 2026-07-31 「코드로 이해하기」 전면 고도화

`notebook.json`을 24셀(markdown 12 + code 12)에서 **52셀(markdown 40 + code 12)**로 확장하고, 3장(`splits-baselines-leakage`)에서 확정된 7파트 그룹 형태(`notebook-authoring.md` §Fixed form)를 그대로 적용했습니다. 절마다 **상황 → 왜 이 접근 → 구조 → 코드 → (bridge) → 코드 → 프롬프트·실수 → 하네스화** 순으로 바인딩합니다. `pipeline-serialization-parity`는 개념 전용이라 실습을 만들지 않았습니다(`binds_cells: []`).

- 기존 셀 id는 하나도 바꾸지 않았습니다. `nb-10-0N-intro`는 **상황 셀**로, `nb-10-0N-md-*`는 **bridge 셀**로 성격만 다시 썼고, 신설 28개는 `nb-<section-id>-{approach,structure,pitfalls,harness}` 규칙을 씁니다(3장과 동일).
- 코드 12셀을 주석 달린 형태로 다시 썼습니다. 주석은 문법이 아니라 **왜 이 줄이 여기 있는가**를 적습니다. 모든 `full_solution`을 `tools/viz/.venv/bin/python`으로 실행해 stdout이 `static_output`과 **글자 단위로 일치**함을 확인했습니다(`scratchpad/ch4/verify.py`).
- **실행으로 드러난 정정 2건.** ① `ml-10-06-schema`의 기존 `static_output`은 good 요청도 `dtype_ok: False`로 적혀 있었습니다(실행하면 True). pandas 3.0에서 문자열 열 dtype이 `object`→`str`로 바뀌어 문자열 직접 비교 자체가 환경에 흔들리므로, `pd.api.types.is_integer_dtype`/`is_string_dtype` **종류 판정**으로 바꿨습니다(notes 판단지점 1 해소). ② `ml-10-04-lag` 픽스처를 `[10,14,20,26,24,30]`으로 바꿔 개념 본문의 검증 수치 `shift(1).rolling(3)=14.67` / `rolling(3)=20.00`과 같은 표에서 재현되게 했습니다(round UserWarning도 함께 사라짐 — 판단지점 2 해소).
- **`outputs[]` 도입(계약 §2·§5).** 12셀 모두에 typed output을 넣었습니다 — `table` 7개, `stream` 12개, `image` 4개. 이미지는 `ml-10-01-clip`(clip 경계와 분포), `ml-10-03-crossfit`(naive가 라벨에 닿는 자리), `ml-10-04-lag`(두 집계 창의 위치), `ml-10-06-parity`(열 순서가 어긋난 vector)뿐입니다 — 그림이라야 읽히는 넷만 골랐습니다. `static_output`은 그대로 두고 끝에 `[matplotlib figure] …` 한 줄을 붙였습니다.
- 셀 출력 래스터는 **기본 matplotlib 스타일**입니다(계약 §5.2 — 학습자의 주피터가 만들 그림). `visualization-standard.md` 토큰은 적용하지 않았습니다. 축·범례 라벨은 전부 ASCII 원어(`train`/`demand`/`num__age`)라 한글 폰트 설정이 필요 없습니다. 재현 소스는 `outputs/src/<cell_id>.py`(Agg·고정 seed·`facecolor="white"`·`bbox_inches` 미사용).
- **개념에서 삭제한 하네스 8곳**(`scratchpad/harness-salvage-ch4.md`)을 전부 배치했습니다. 1·2·3·5·6절은 각 절 하네스 파트로, 4절은 `lineage_audit` 함수로, 7절(개념 전용)의 직렬화 parity 항목은 8절 하네스의 이관 절차 3단계로 흡수했습니다.
- 하네스 형태를 절마다 바꿨습니다 — 1절 함수+표, 2절 순서 목록, 3절 대조 표, 4절 함수+표, 5절 순서 목록, 6절 대조 표, 8절 함수+fixture 목록.
- **산문이 제안한 검사 규칙을 전부 모범 답안에 돌려 봤습니다**(`scratchpad/ch4/prose_checks.py`). 여기서 실제 오탐 1건이 나왔습니다 — 6절의 "선언 순서 ↔ 실제 estimator graph" 검사는 `pre.transformers_`에 `remainder` 항목이 섞여 **정상 Pipeline에서도 실패**합니다. 검사를 고치는 대신 그 사실을 6절 하네스 본문에 적고 `if step != "remainder"` 필터를 함께 두었습니다. 4절 `lineage_audit`의 정답-복사 검사는 `oof`에서 0건(통과), `naive`에서 1건(의도된 실패)으로 갈립니다.
- 개념 본문의 검증 수치와 어긋나지 않게 맞췄습니다 — target encoding 0.99/0.93/0.68, log1p 6.91/9.21/11.51, 대치→clip `[10,15,15,15]` vs clip→대치 `[10,15,15,20]`, smoothing 0.855/0.80/0.445, `shift(1).rolling(3)`=14.67, Pipeline 0.876/0.851, parity 0.71/0.63, schema failure 4.9→4.3. 예시 값 표에는 개념과 같이 `(예시 값)` 표기를 유지했습니다.

## 2026-08-01 「코드로 이해하기」 사고 흐름 재구성 (형태 정본 파일럿)

`notebook-authoring.md` §The cell group is a train of thought / §Fixed form(2026-07-31 개정)에 맞춰 52셀 → **64셀**로 재구성했습니다. 나머지 8챕터로 확산할 형태 정본을 이 챕터에서 먼저 확정합니다. **코드 12셀은 한 바이트도 건드리지 않았습니다**(`full_solution`·`slots`·`block_split`·`static_output`·`outputs` 전부 백업과 동일 확인). 이번 라운드는 markdown 재배치입니다.

### 새 순서

절마다 `상황 → 후보와 판단 → 구조 → 프롬프트와 하네스화 판단 → [코드①] → (전환) → [코드②] → 읽는 법 → 실수 → (하네스)`.

- **신설 14셀** — `nb-<section-id>-prompt` 7개, `nb-<section-id>-reading` 7개.
- **삭제 2셀** — `nb-outlier-clip-log-transforms-harness`, `nb-categorical-encoding-harness`(아래 참조). `binds_cells`에서도 뺐습니다.
- 나머지 기존 셀 id는 변경 없음. `nb-10-0N-md-*` 전환 셀 5개는 내용을 유지하고 끝에 코드② 리드인만 붙였습니다.

### `-approach`를 결론에서 저울질로

기존 `왜 이 접근 — 검토하고 버린 대안`은 판정이 먼저 오는 형태였습니다(`**버렸습니다.**` 라벨이 볼드를 독점). 표 열 이름을 `판단` → **`이 상황에서 치르는 값`**으로 바꾸고, 후보마다 **얻는 것을 먼저 적은 뒤 대가**를 적고, **고르는 문장을 표 아래 별도 문단**으로 내렸습니다. 버린 쪽을 깎아내리지 않는 것을 규칙으로 뒀습니다 — 2절 ①(행 삭제)은 "분포가 즉시 얌전해진다"가 먼저 오고, 3절 ②(`handle_unknown` 없음)는 "조용한 오염보다 큰 소리로 실패하는 것이 나은 성질"로 남긴 뒤 **심사 화면이라면 오히려 적합할 수 있다**고 적었습니다. `부분적으로만 맞습니다` 판정을 1·2·3·4·6·7절에 하나씩 뒀습니다.

### 하네스화 판단 — 7절 중 2절은 "안 합니다"

`-prompt` 셀 끝에서 실제로 따졌고, 기준은 둘입니다 — **(a) 반복되는가, (b) 사람이 눈으로 볼 것이 남는가.** (b)가 남는 단계는 통과·실패로 접으면 판단이 사라지므로 굳히지 않습니다.

| 절 | 판단 | 사유 |
|---|---|---|
| 1 numeric | 굳힘 | 저장 통계 ↔ 실행 대조는 숫자 두 벌 비교뿐. 눈이 할 일이 없음 |
| **2 outlier-clip** | **안 함** | 경계 두 값은 심의 서명에 딸린 값이라 자동화 대상 아님 · 그룹별 clip률은 어차피 사람이 읽어야 함(전체 한 줄은 이미 안전 근거로 못 쓴다고 결론) · 순서 대조는 **대조할 실행 객체가 이 절에 없음**(6절 Pipeline이 그 자리). 지금 만들면 아무도 읽지 않는 YAML + 파서를 쓰고 6절에서 다시 씀 |
| **3 categorical** | **안 함** | 굳힐 후보가 이름 대조 하나인데, 이 절의 `OneHotEncoder`는 6절에서 `ColumnTransformer`의 step이 되고 이름도 `cat__job_admin` 형식으로 **바뀜** → 곧 사라질 이름 형식을 대상으로 검사를 씀. 실제로 반복되는 것은 검사가 아니라 **정책 고르기**(`ignore` vs 요청 거절)인데 자동화하면 기본값이 다시 묻히지 않고 상속됨 |
| 4 target-encoding | 굳힘 | 점수로 안 잡히는 사고 = 사람이 볼 것이 없음. 검사 대상이 값이 아니라 참조 관계 |
| 5 time-lag | 굳힘(부분) | 출력이 정상으로 보일수록 위험. 단 `available_at`·`label_resolved_at` 없는 fixture라 켤 항목/못 켤 항목을 나눠 명시 |
| 6 pipeline | 굳힘 | **2·3절에서 미룬 두 검사가 여기서 대상을 얻음**(순서·이름이 한 객체 안) |
| 7 schema-parity | 굳힘 | 반복 단위가 배포가 아니라 **요청**. 단 `atol`·fixture를 함께 고정(오차를 결과 본 뒤 넓히면 검사만 남고 판정력 사라짐) |

2·3절에서 살릴 내용은 버리지 않고 옮겼습니다 — 2절의 "값의 업무 의미는 사람이 서명한다 / `clip_rate.csv`는 통과·실패가 아니라 읽는 리포트"는 `-pitfalls` 말미로, 3절의 "공급자 코드 개편을 drift로 오해하지 않는 triage 순서"도 `-pitfalls` 말미로. **`-structure` 트리에서도 아직 만들지 않는 `checks/order_audit.py`·`checks/name_audit.py`를 지우고**, 왜 여기 없는지(6절이 그 자리)를 한 줄로 적었습니다 — 판단과 폴더 그림이 어긋나면 판단이 무효가 됩니다.

### `-reading` — 습관 서술 금지

절마다 **코드에서 위험을 지는 줄(실제 줄 인용)** + **출력에서 잘 끝났음을 말해 주는 값(실제 찍힌 값 인용)** 둘만 씁니다. "결과를 확인합니다"는 쓰지 않았습니다. 지목한 위험 줄과 판정 값의 짝:

| 절 | 위험 줄 | 판정 값 |
|---|---|---|
| 1 | `.fit(` 두 줄의 괄호 안이 모두 `X_train`인가 · 아래 두 줄이 `transform`만인가 | `imputer.statistics_ [45.0, 52.5]`의 `52.5` == 표 `new_2` `hours_filled 52.5` |
| 2 | `train.quantile([0.1, 0.9])`의 **앞에 붙은 이름** · 마지막 두 줄의 호출 순서 | `high=59.0`(새 행의 `200`을 안 봤다는 증거) · `[...,15]` vs `[...,20]` 네 번째 칸 |
| 3 | `handle_unknown` 인자 존재 · `names`가 fitted encoder에서만 오는가 · `categories=[grades]` | `['job_admin','job_service','job_tech']`이 **등장 순서가 아닌 사전순** · `categories_ ['low','medium','high']`(사전순이면 `high`가 0) |
| 4 | `df.iloc[train_idx]`의 인덱서 · `fillna(global_mean)` | `copied_y`의 `yes` 1건(범주 C) · **`A` 세 행 `oof`가 0.444/0.444/0.833으로 갈림**(범주 안 값이 전부 같으면 cross-fitting 미적용) |
| 5 | `.shift(1)`이 `.rolling` **앞**인가 · `- pd.Timedelta(days=GAP_DAYS)` | `leak window [14, 20, 26]`에 정답 `26`이 있음 · 두 열의 `NaN` 개수 차 정확히 1 · `gap rows 2` |
| 6 | 세 번째 자리가 글자 열 목록인가 · `remainder="drop"` 명기 · `named_steps`로 **이미 학습된** 객체를 꺼내는가 | 입력 4열 → 출력 5열에 `request_id` **없음** · `{'age':1,'hours':1,'job':3}` 합 = 5 |
| 7 | dtype을 **함수로** 판정 · `missing`/`extra`/`bad_dtype` 분리 계산 · `request[train.columns]` · `pipeline[:-1]` | `extra:['channel']`과 `bad_dtype:['age']`가 **다른 칸** · `missing:[]`인데 FAIL · `class 같음 True` 바로 아래 `vector parity False` |

### 코드 셀 리드인

모든 코드 셀 직전 markdown이 `**아래 셀** — <무엇을 하고 무엇을 찍는지>` 한 줄로 끝납니다(코드① = `-prompt` 말미, 코드② = 전환 셀 말미). 스크립트로 12/12 확인했습니다. 1·2절 상황 셀의 기존 말미 리드인은 이제 코드와 붙어 있지 않으므로 제거했습니다.

### 검증

`binds_cells` 총집합 == 셀 id 집합(순서까지 일치) · 중복 0 · 절마다 `-situation`(=`intro`/`md-clip`)·`-approach`·`-structure`·`-prompt`·`-reading`·`-pitfalls` 존재 · 코드 셀 12개 백업 대비 완전 동일 · `validate_concept.py` 게이트 통과 · `scripts/sync-viz-assets.py` 재실행 · `frontend/src/content/ml/feature-engineering-pipeline/` 미러 4파일 동기화.


## 3차 — 채점 반려분 수정 (markdown 전용, warning 2건)

- 4.3 `-prompt` — "검사는 6절의 Pipeline과 **7절**의 parity fixture" → **8절**. 4.7은 실습이 없는 개념 전용 절이라 검사가 붙을 자리가 없다는 한 줄을 함께 적었다.
- 4.2 `-reading` — 그림 판정 문면 "상한 `59` 점선 **안쪽**" 정정. `clip`은 넘긴 값을 경계값 그 자체로 바꾸므로 결과는 정확히 59이고, 점은 안쪽이 아니라 **선 위에 겹친다**. 선보다 오른쪽에 남아 있으면 상한 미적용이라는 판정 기준으로 바꿨다.
- 형식화 압력 — `-reading` 7개의 동일 제목·동일 도입과 `-prompt` 2개의 "이 절의 프롬프트는…" 틀을 절마다 다르게 교체했다.

**남은 관찰(이번 라운드에서 고치지 않음).** 4.2가 미룬 `order: [impute, clip, log1p, scale]` 검사를 4.6이 회수하지만, 4.6 파이프라인의 step은 `SimpleImputer → StandardScaler`뿐이라 `clip`·`log1p`은 검사 대상에 오르지 않는다. 정책 파일 이름도 4.2 `configs/transform_policy.yaml` ↔ 4.6 `configs/columns.yaml`로 갈린다. 회수의 종류(순서 대조 일반)는 참이나 대상 범위가 좁다.


## 손잡이 돌리기(`-tuning`) 라운드 (2026-08-01) — 신설 2건 / 7절

브리프: `scratchpad/TUNING-BRIEF.md`. 표준: `notebook-authoring.md` §손잡이 돌리기.
초판은 "7절 전부 탈락"이었고, 재판정에서 **둘이 자격을 통과했다.** 아래 표는 재판정 결과다.
실행 환경은 `tools/viz/.venv/bin/python`(python 3.13.3 · scikit-learn 1.9.0 · pandas 3.0.3).

### 신설 2건

**4.3 `nb-categorical-encoding-tuning`** — 손잡이는 `OneHotEncoder`에 **적혀 있지 않은 `min_frequency`**.
초판 탈락 사유("이 절의 두 셀에는 돌릴 값 자체가 없습니다")가 거짓이었다. `handle_unknown="ignore"`를
그대로 둔 채 1(=기본)·2·3으로 돌리면 `feature names`가 3→2→1개로 바뀐다 — 이 절이 판정에 쓰는 바로 그 줄이다.

| 설정 | `feature names` | train 4행이 받는 서로 다른 벡터 | `artist`의 `is_unknown` |
|---|---|---|---|
| 적지 않음 | 3개 | 3가지 | 1 |
| `min_frequency=2` | 2개 (`job_infrequent_sklearn`) | 2가지 | 1 |
| `min_frequency=3` | 1개 | 1가지 | 1 |

교환이 양쪽이다 — 열이 줄고 각 열을 받치는 행이 늘어나는 대신 `tech`와 `service`를 구별할 수 없게 되고,
`3`에서는 train 4행이 전부 `[1]`이라 열이 상수가 된다. 반대로 **unseen 탐지 계약은 세 설정 전부에서
살아 있다**(`infrequent` 묶음은 train의 드문 범주 자리이지 처음 보는 범주 자리가 아니다).
`max_categories`는 같은 눈금의 다른 표현(`2` → 가운데 줄과 동일). 재현 `outputs/tuning/categorical-encoding.py`.

**4.4 `nb-target-encoding-leakage-tuning`** — 초판 근거가 공허했다. `naive`는 `df.groupby("cat")["y"].mean()`이라
**구조적으로 m이 닿지 않는 열**이고, 안 움직이는 것을 재고 "안 움직인다"고 적은 셈이었다. 진짜 교환은 `oof` 열에 있다.

| smoothing | 범주 A 세 행의 `oof` | `oof` 폭 | `copied_y` yes |
|---|---|---|---|
| `0` | 0.000 · 0.000 · 1.000 | 1.000 | 1건 |
| `2`(현재) | 0.444 · 0.444 · 0.833 | 0.389 | 1건 |
| `50` | 0.654 · 0.654 · 0.679 | 0.026 | 1건 |

양 끝이 눈에 보이게 나쁘다 — m=0은 라벨과 **부호가 반대**이고, m=50은 여섯 행이 전역 평균 0.667로 붕괴한다.
`copied_y`가 세 줄 다 같다는 것은 유지했다(그 칸을 정하는 것은 m이 아니라 fold 안/밖).
셀의 결론은 "어떤 m도 여섯 행을 고치지 못한다 — 고칠 것은 범주당 행 수이고 그것이 다음 셀의 `MIN_COUNT`다".
재현 `outputs/tuning/target-encoding-leakage.py`.

### 탈락 5절 — 사유 문면 정정

초판 표의 사실 오류 네 건을 실측으로 고쳤다. **결론(탈락)은 다섯 절 모두 유지한다.**

| 절 | 후보 | 실측(정정본) | 왜 손잡이가 아닌가 |
|---|---|---|---|
| 4.1 | `strategy="median"` | mean이면 대치값 52.5→51.25, `hours_z` 0.151→0.000 | 값은 움직이지만 어느 쪽이 나은지 판정할 지표가 셀 출력에 없다 |
| 4.2 | `quantile([0.1, 0.9])` | 0.05/0.95 → 상한 79.5 · 0.25/0.75 → 12.5~17.5이고 **`test clipped`가 `[12.5, 17.5, 17.5]`로 찍힌다** | 초판의 "어느 쪽이 옳은지는 어떤 출력도 말해 주지 않는다"는 **거짓**이었다. 멀쩡한 20이 17.5로 끌려온 것이 화면에 그대로 있다. 그래도 100을 살릴지 자를지는 심의가 서명한 판정이라 계약이지 손잡이가 아니다 |
| 4.5 | `rolling(3)`, `GAP_DAYS=2` | 창 2 → 사용 가능 행 4/6(4시 17.00) · 창 3 → 3/6(14.67) · 창 4 → 2/6(4시가 NaN) | 초판이 "결론 불변"만 적었으나 **매끄러움 대 사용 가능 행**이라는 얇은 교환이 실재한다. 6행에서 그 교환의 한쪽 끝이 "판정 행이 사라짐"이라 고를 지점이 없어 탈락은 유지 |
| 4.6 | `remainder="drop"` | passthrough면 열이 6개가 되는 게 아니라 **`ValueError: could not convert string to float: 'r1'`로 죽는다**(이름 목록만 보면 `remainder__request_id`가 붙는다) | 초판보다 결론이 오히려 강해진다 — 조정이 아니라 사고 |
| 4.8 | `np.allclose` 허용 오차 | base↔swapped 최대 차 **0.2704**, atol `0.2704`는 False / `0.2705`는 True | 초판 "0.3까지 열어야"는 느슨했다. 어느 값이든 손잡이를 돌린 것이 아니라 검사를 끈 것 |

브리프가 지목한 4.5 `alpha`는 후보가 아니다 — 이 장의 `alpha`는 전부 matplotlib 투명도다.

### 남은 구멍 (리더 판단 필요)

**이 장에는 `-reading` 파트가 없다.** 다른 장은 탈락 사유 한 줄을 `-reading` 말미에 남기는데,
4장 실습 셀은 `-approach`/`-structure`/code/`-pitfalls`/`-harness` 구성이라 그 자리가 존재하지 않는다.
초판 notes가 "각 절 `-reading` 말미에 한 문단씩 붙였다"고 적었으나 **실제로는 붙지 않았다**(그 셀이 없다).
그래서 탈락 5절의 사유는 지금도 **이 notes에만 있고 학습자 화면에는 없다.** 이번 라운드 브리프가
4장을 B(근거 줄 신설) 대상으로 지목하지 않아 임의로 자리를 만들지 않았다. 자리를 정하면 5줄을 넣는다.

### 검증

`check_tuning_tables.py` — 이 장 tuning cells 2 · 실패 0 · 값 30개 전량 실측 대조 ·
`check_prose_citations.py` 0 · `validate_concept.py` 게이트 통과 ·
`binds_cells` 총집합 == 셀 id 집합(54, 중복 0) · 코드 셀 12개 백업 대비 **완전 동일** ·
코드 셀 리드인 상태 변화 없음(이 장은 원래 `**아래 셀** —` 규약을 쓰지 않는다) · 프론트 미러 동기화.


## 작업 기록(.md) 재정의 + `-tuning` 개명 라운드 (2026-08-01) — 66셀 → 61셀

브리프: `scratchpad/RECORD-TUNING-BRIEF.md`. 표준: `notebook-authoring.md`
§작업 기록 / §하이퍼파라미터 조정. 형태 정본은 8장 `decision-trees`(파일럿).
**markdown 전용 라운드다** — code 12셀은 `source` 키 자체가 없어 이번 편집이 닿지 않았고,
필드 패리티(markdown 49 / code 12) 재확인했다.

### 판단 축이 바뀌었다

이전 라운드의 기준은 **(a) 반복되는가 · (b) 사람이 볼 것이 남는가**(= CI 검사를 만들 값이 있는가)였다.
이번 기준은 하나다 — **이 결정이 이미 계약 파일에 실려 있는가.** 실려 있으면 기록을 만들지 않고
`-structure` 트리에도 `docs/` 경로를 두지 않는다. 그래서 이전 라운드의 "2·3절은 안 만든다" 결론을
그대로 승계하지 않았고, 실제로 **4.2는 뒤집혔다.**

| 절 | 기록 | 무게가 실린 항목 | 판단 근거 |
|---|---|---|---|
| 4.1 numeric | `docs/decisions/preprocess-stats.md` | 실험 과정 | `configs/preprocess.yaml`은 `strategy: median`을 들지만 **그 숫자가 계산되는 자리**는 들지 못한다. `serve.py` 재계산은 개선처럼 보인다 |
| 4.2 outlier-clip | `docs/decisions/capital-gain-bounds.md` | 고른 것과 그 이유 | **이전 라운드 결론 뒤집음.** `0.1`/`0.9`가 심의 서명에 딸린 값이라는 것이 CI 검사를 만들지 않을 사유였는데, 새 축에서는 정확히 **기록에 남겨야 할 사실**이다. yaml은 값을 들고 출처는 못 든다 |
| 4.3 categorical | **없음** | — | `configs/categorical.yaml` 두 줄의 네 칸(semantic·encoder·unknown·order)이 이 절이 정한 넷과 1:1이다. 구조 트리에 `docs/` 경로 없음(의도) |
| 4.4 target-encoding | `docs/decisions/seller-target-encoding.md` | 고르지 않은 것과 하지 말아야 할 것 | `oof_features.parquet` ↔ `serving_map.json` 병합이 "코드를 짧게 만드는 정리"로 제안된다. 계약 파일이 막지 못하는 종류 |
| 4.5 time-lag | `docs/decisions/demand-time-features.md` | 상황 | `available_at`이 `event_time` 중복 열로 보여 정리 대상 1순위가 된다. 지워도 학습은 돌고 MAE는 작아진다 |
| 4.6 pipeline | `docs/decisions/preprocess-pipeline.md` | 후보에 있던 것 | 되돌아오는 제안이 "Pipeline이 과하니 함수 공유(hstack)로"이고, 그것을 막는 것은 결론이 아니라 **왜 그 후보에서 멈추면 안 되는지**다 |
| 4.8 schema-parity | `docs/decisions/request-schema-parity.md` | 고르지 않은 것과 하지 말아야 할 것 | `atol` 값은 파일에 있지만 **"결과를 본 뒤 넓히지 않는다"**는 값이 담지 못한다. diff 한 글자로 판정력만 사라진다 |

무게 항목 다섯 중 넷을 서로 다르게 배치했고, 4.4와 4.8만 같은 항목을 쓴다(6절 기록 / 5항목).
두 문서의 결이 다르다 — 4.4는 artifact 혼동, 4.8은 초록으로 보이는 검사의 판정력 상실.

### 삭제한 `-harness` 5셀과 살린 사실의 행선지

`nb-numeric-transforms-missing-harness` · `nb-target-encoding-leakage-harness` ·
`nb-time-lag-aggregation-harness` · `nb-columntransformer-pipeline-harness` ·
`nb-schema-test-parity-harness`. `binds_cells`에서도 뺐다. 살린 사실은 전부 같은 절 기록 `.md`로:

- 4.1 `stats_audit` → "저장 통계 ↔ 실행" 대조는 기록의 실험 과정 3·4번(`52.5`가 두 자리에 같은 숫자)으로.
  fixture `known`·`missing`은 실험 과정 5번. **결측률 채널별 판단**은 하지 말아야 할 것 마지막 줄.
- 4.4 `lineage_audit` → 판정 기준("예측력의 크기가 아니라 시점·출처 위반")과 자기 참조 검사는
  하지 말아야 할 것 마지막 줄. **두 artifact 혼용 금지**는 첫 줄. 운영 triage는 문서의 한계 문단.
- 4.5 검사 5항목 → 정렬 확인·gap 폭·as-served view는 하지 말아야 할 것으로, **fixture에 두 열이 없다**는
  사실은 상황 항목(이 절의 무게)으로. `freshness.csv`/stale age/휴일은 문서의 한계 문단.
- 4.6 대조 4항목 표 → 하지 말아야 할 것. **`remainder` 항목 때문에 정상 Pipeline에서도 순서 검사가
  실패한다**는 오탐 사실은 첫 줄에 그대로 남겼다(이전 라운드에서 실측으로 확인한 것). owner·수집 권리는 한계 문단.
- 4.8 `parity_check`·이관 3단계 → `atol`·fixture 고정, pickle 로드 = 코드 실행 경계, 이관 차단이
  하지 말아야 할 것. release 구성은 그 아래 문단. 새 열 승인은 한계 문단.

`-structure` 트리에는 기존 `checks/*.py` 경로를 그대로 뒀다. 그 파일들은 절이 실제로 만드는 산출물이고,
폐기한 것은 파일이 아니라 **"반복되면 하네스로 굳힙니다"라는 서술 형태**다.

### `-tuning` 2건 — 개명·재작성

**표·수치·재현 스크립트는 한 자도 건드리지 않았다**(`check_tuning_tables.py` 30값 전량 재통과).
바꾼 것은 제목·여는 문장·비유·마무리다.

- 4.3 → `### 하이퍼파라미터 조정 — …`(`min_frequency`는 sklearn 생성자 인자).
  여는 문장을 "첫 실행의 출력은 판정만 내려 주는 것이 아니라 질문도 하나 남긴다"로.
  마무리를 최댓값이 아니라 **설정 결정**으로 닫았다 — `configs/categorical.yaml`에 들어가는 값은
  "`min_frequency` 없음"이고, 사유는 점수가 아니라 이 절의 업무 요청("죽지 않게, 다만 숨기지 말고").
  비워 두며 치르는 값(한 행짜리 열의 계수)과 실제 표에서의 판단 기준을 함께 적었다.
- 4.4 → `### 파라미터 조정 — …`(우리가 직접 쓴 평활식 안의 상수라 교과서 하이퍼파라미터가 아니다).
  여는 문장은 "검사를 통과했다고 그 열이 쓸 만해진 것은 아니다".
  두 여는 문장 모두 8장(`한 번 학습해서 나온 값은 다음 실험의 입력`)과 겹치지 않는다.
- "손잡이" 비유 6회 전부 제거 — tuning 2셀의 제목·본문 5회 + `nb-10-03-md-rare`의 "다른 손잡이를 잡습니다" 1회
  (→ "건드리는 자리를 옮깁니다").

### 이전 라운드의 "남은 관찰" 처리

4.2가 미룬 `order` 대조를 4.6이 회수하지만 **4.6이 받아 주는 것은 `impute`·`scale` 둘뿐**이고
`clip`·`log1p`을 기계가 보게 하려면 `FunctionTransformer`로 감싸야 한다는 정정을 유지했고,
그 사실을 4.2 기록의 하지 말아야 할 것에 **금지 줄로** 옮겼다("감싸기 전에 대조부터 붙이면
정상 상태에서 실패하는 검사가 된다"). 유예-회수 장부는 code cell 토큰을 보므로 무영향.

### 검증

`grep -c "손잡이"` **0** · `grep -c "하네스로 굳"` **0** · `grep -o "하네스" | wc -l` **0**(챕터 전체) ·
`check_tuning_tables.py` 2셀 실패 0 · `check_prose_citations.py` 0 ·
`check_deferral_ledger.py` **4장 두 행(4.2 변환 순서 · 4.3 이름 목록) OK** — 다만 스크립트 전체는 현재 `5.5 selected_on` 행에서 `KeyError: HARNESS:nb-model-comparison-harness-harness`로 죽는다. 같은 라운드를 적용 중인 5장 세션이 그 `-harness` 셀을 삭제해 장부의 회수 지점이 사라진 것으로, **4장 편집과 무관하다.** `LEDGER`의 5.5 행 갱신은 5장 담당이 한다. ·
`check_risk_lines.py` all consistent ·
`validate_concept.py` 게이트 통과 · 셀 61 · `binds_cells` 61 · 중복 0 · 미바인딩 0 ·
코드 셀 직전 markdown 12개 전부 `**아래 셀** —`로 끝남 · 코드 12셀 무변경 ·
필드 패리티(markdown 3키 / code 5키) · 프론트 미러 동기화.

## 개념부 용어 정리 라운드 (2026-08-01) — 이 챕터는 `curriculum.json` 1건만

`concept.json`에는 "하네스"·"손잡이"·"노브"가 원래 0건이라 본문 변경이 없다. 다만
`curriculum.json`의 ch4 `sub_topics[7].summary` 「…불일치를 **하네스가** 잡아냅니다」가 옛 뜻
(배포를 막는 자동 검사)으로 남아 있어 「…불일치를 **자동 검사가** 잡아냅니다」로 고쳤다.
검사가 잡는 항목(unseen 범주·dtype·열 순서·timezone)은 그대로다.


## 라운드 — 기록 `.md` 사실성 감사 (2·3·4·5장)

`scripts/check_record_facts.py`(기록이 인용한 backtick 토큰·수치가 그 절 코드·`static_output`·
다른 markdown에 실재하는지 대조) 결과와 본 채점 지적을 함께 처리했다. **markdown 셀만 수정했고
code cell은 한 셀도 열지 않았다**(백업 대비 전수 비교로 확인). 원칙은 셋 — 실측으로 고치거나,
근거를 만들 수 없으면 지우거나, 아직 없는 산출물은 "제안"임이 문면에서 분명하게.

### 고친 것 (4장)

- **4.6 `## 실험 과정` 4 삭제** — "선언과 실제 step 목록을 대조하는 코드를 시험 → 정상
  파이프라인에서 실패(아래 참조)". 이 절이 바인딩한 셀 어디에도 그 대조가 없다.
  `transformers_`의 유일한 용도는 `source_of` 딕셔너리이고 실패하지도 않는다. **하지 않은 단계라
  버렸다.**
- **4.6 금지 1 재작성** — "이 절 답안에서 바로 재현됩니다"를 걷어 냈다. 실측 확인:
  `remainder="drop"`이라도 **버릴 열이 남을 때만** 학습된 `transformers_`에 `remainder` 항목이
  붙는다(첫 셀은 `request_id`가 남아 3항목, lineage 셀은 세 열을 다 써서 2항목). 그래서 규칙
  자체는 참이지만 이 절 답안에서 실패가 재현되지는 않는다 → "이 절 답안에는 그 대조를 아직
  넣지 않았습니다"로 상태를 명시했다. 4.2 기록이 같은 대조를 미뤄 둔 서술과도 방향이 맞는다.
- **4.6 닫는 문단 `owner`** — 이 절 lineage 표에 없는 칸을 있는 것처럼 불렀다. "위 lineage 표에는
  아직 책임자 칸이 없습니다 — 운영에서는 그 칸을 두고"로 제안임을 드러냈다.
- **4.4 `-structure` `smoothing_m: 10` → `2`** — 코드(`... + 2 * global_mean) / (count + 2)`),
  `-tuning` 표의 결론(`2`를 그대로 둔다), 기록(`2 채택`)이 모두 2인데 계약 파일만 10이었다.
  기록의 유일한 직무가 "설정 파일에 들어가는 값과 그 이유"라 계약 쪽을 실측에 맞췄다.
  `-approach`의 `m = 10`은 **다른 예제**(전체 평균 0.4, 2/2 · 100/90 판매자)의 산수이고
  0.50 · 0.855 · 0.80 · 0.445가 전부 맞아 그대로 두었다.
- **4.1 `## 실험 과정` 5** — "known · missing 두 행을 승인본 fixture 로 고정". 그 두 행의 실제
  이름은 `new_1`·`new_2`이고 트리에 fixture 파일도 없다. 실제로 한 일(두 경우가 다 들어가게
  요청 fixture를 구성)로 바꿨다.
- **4.1 리드인 `SimpleImputer(median)` → `SimpleImputer(strategy="median")`** — 첫 인자는
  `missing_values`라 원래 표기대로 쓰면 동작하지 않는다.
- **4.3 "만들지 않는다" 닫는 문장** — `order` 한 줄이 바뀐 날 diff는 계약만 보여 주고 산문은
  조용히 낡는다는, 이 절의 사유로 바꿨다.

### 참으로 판정해 그대로 둔 것 (검사기 잔여 항목)

- `4.2`(4.1) · `4.6`(4.2) · `4.4`(4.6) — 전부 실재하는 절 번호를 가리키는 상호 참조다.
  4.2는 극단값, 4.6은 파이프라인, 4.4는 target encoding으로 내용도 맞는다.
- 4.3 "만들지 않는다"가 위임한 `configs/categorical.yaml`이 `-structure` 트리에 실재한다.

### 검증

- `check_record_facts.py` 2·3·4·5장 — 남은 항목은 위에 한 줄씩 참/제안 사유를 적은 것뿐.
  0으로 만들려고 참인 문장을 지우지 않았다.
- `check_tuning_tables.py`(17셀 unmeasured 0) · `check_prose_citations.py`(0) ·
  `check_deferral_ledger.py`(consistent) · `check_risk_lines.py`(all consistent) 전부 통과.
- `validate_concept.py` 4챕터 전부 게이트 통과 · `binds_cells` 총집합 == 셀 id 집합 · 중복 0.
- 백업 대비 전수 비교 — **code cell 변경 0**, 리드인(`**아래 셀**`) 수 불변,
  5항목 기록 수 불변(2장 6 · 3장 5 · 4장 6 · 5장 7).
- 직렬화는 파일별 원형 유지(indent 2, 4·5장은 끝 개행 없음) · 프론트 미러 동기화.

## 2026-08-01 프롬프트→하네스·읽는 법 재구성 (markdown 전용)

공통 브리프 `_workspace/refine/ml-code-understanding/BRIEF.md`와 갱신된 `notebook-authoring.md`를 적용했습니다. 변경 대상은 `-prompt` 7개, `-reading` 7개, `-tuning` 2개로 **총 16개 markdown 셀**입니다.

- 프롬프트는 수치 전처리·clip 순서·범주 인코딩·target encoding·시간 feature·ColumnTransformer·schema parity의 실제 업무 요청체로 줄였습니다. 각 셀에 인용부호 없는 `<span data-color="primary">**prompt &gt;**</span>` 표식을 정확히 한 번만 두었습니다.
- 기존 계약·요구·금지는 이어지는 복사 가능한 작업 하네스 `.md`의 `상황/계약/요구/금지`로 옮겼습니다. 회고성 `작업 기록`·실험 과정·후보·결정·날짜 문단을 삭제하고, 코드 직전 `**아래 셀** —` 리드인을 유지했습니다.
- `-reading` 7개는 실제 코드 `python` fence와 실측 `text` fence, 서술형 `위험/판정/한계`로 정리했습니다. 저장 median 52.5, clip 11/59와 순서 결과 15/20, one-hot 세 열·unknown, OOF 0.444/0.833·C fallback 0.667, safe/leak 14.67/20.0·gap 2, 입력 4→출력 5와 lineage 1+1+3, schema FAIL·vector parity True/False를 보존했습니다.
- `-tuning` 2개 모두 정확한 파라미터 줄 → 기존 3설정 실측표 → `변화/대가/결정` 순입니다. `min_frequency` 없음/2/3과 최종 미설정, smoothing 0/2/50과 최종 2, 모든 표 수치와 대가를 유지했습니다.
- 모든 코드 셀 객체와 전체 cell id·순서는 라운드 전 백업과 완전 동일합니다. 기존 4.2 순서 대조가 4.6의 impute·scale만 회수한다는 범위 한계와, fixture에 `available_at`·`label_resolved_at`이 없다는 한계도 되돌리지 않았습니다.

자가검사: JSON parse 통과 · prompt마다 표식 1/하네스 1/회고 기록 0 · reading마다 python/text fence · tuning마다 fence/3설정 표/변화·대가·결정 · fence 안 모든 코드·출력 줄의 실재 확인을 통과했습니다. 새 하네스 이름은 실제 경로로 주장하지 않는 복사용 작업명이며, 물리 파일 생성과 구조 문서 연결은 이번 markdown 라운드 범위 밖입니다.

추가 실행 검증: backend `validate_notebook`·`validate_concept` 위반 0 · 외부 검증 venv로 tuning 재현 스크립트 2개 재실행 후 표 30값 전량 대조 · `check_prose_citations.py` unresolved 0 · `check_risk_lines.py` all consistent · `check_deferral_ledger.py` consistent.

## 2026-08-01 크리틱 1차 반영 — 레거시 기록 경로 제거

크리틱이 지적한 구조 문서 회귀만 국소 수정했습니다. **6개 `-structure` markdown 셀**에서 `docs/decisions/*.md` 행과 `작업 기록` 설명을 제거했습니다.

- 수치 전처리, clip·log, target encoding, 시간 feature, ColumnTransformer, schema parity의 구조도는 실제 코드·설정·artifact·report 경로만 남깁니다.
- 프롬프트 아래 하네스는 복사 가능한 문서 본문으로 유지하되, 새 물리 경로를 구조도에 주장하지 않습니다.
- 직전 기록의 잘못된 `+##` 헤더를 정상 Markdown 헤더로 바로잡았습니다.

코드 셀 객체·출력·cell id·순서·`binds_cells`는 수정하지 않았고, 새 파일도 만들지 않았습니다.
