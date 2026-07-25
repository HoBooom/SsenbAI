# 저작 노트 — ml.feature-engineering-pipeline (10장 특성공학과 안전한 Pipeline)

- 상태: `in_review` (사람 검수 대기). 단일 구성 variants.easy (ML 트랙 v2), assessment 미포함(F-QUIZ-001 미구축).
- 자료 정본: `/Users/hobongs/Desktop/ssenbai_학습자료/기계학습/chapters/10_특성공학과_안전한_Pipeline/` (읽기 전용).
- 섹션 순서(curriculum정본): numeric-transforms-missing → categorical-encoding → target-encoding-leakage → time-lag-aggregation → columntransformer-pipeline → schema-test-parity (자료 01→06).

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
