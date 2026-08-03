# notes — ml/anomaly-detection (14장 이상탐지와 희귀 사건)

상태: `in_review` — 발행 전 사람 검수 필수. 원자료: `chapters/14_이상탐지와_희귀_사건/`.

## 보호 계약

- **AI4I 2020 Predictive Maintenance** — UCI, 10,000행, 6개 모델 입력 특징, DOI
  `10.24432/C5HS5C`, CC BY 4.0. 실제 설비 이력이 아닌 **합성 데이터**입니다.
- `machine_failure`와 TWF·HDF·PWF·OSF·RNF target은 비지도 fit·feature 선택·threshold에서
  제외하고, detector와 policy를 잠근 회고 window에서만 엽니다.
- anomaly score는 조사 우선순위이지 fault probability가 아닙니다. 실제 설비 release에는 현장
  shadow·canary·사람 review·rollback 증거가 필요합니다.
- 시각자료의 sklearn 계산과 illustrative 정책 수치를 본문에서 구분합니다.

## 2026-08-02 개선 라운드 — 절 분량

분량식: `main chars / 600 + visuals × 1.0 + practice cells × 2.5`. collapse 내부는 main에서
제외했습니다. 각 절은 코드 셀 2개가 고정이며, 14.6은 visual 6개라 fixed cost만 11분입니다.

| 절 | 이전 main | 개선 main | collapse | visuals | 예상 시간 |
|---|---:|---:|---:|---:|---:|
| 14.1 이상 정의 | 4,341 | 2,121 | 144 | 5 | 13.5분 |
| 14.2 Isolation Forest | 4,592 | 2,006 | 148 | 5 | 13.3분 |
| 14.3 LOF·OCSVM | 4,937 | 1,927 | 155 | 5 | 13.2분 |
| 14.4 threshold | 4,794 | 2,056 | 185 | 5 | 13.4분 |
| 14.5 희소 label 평가 | 4,769 | 2,372 | 199 | 5 | 14.0분 |
| 14.6 운영 심의 | 5,190 | 2,413 | 239 | 6 | 15.0분 |

삭제 우선으로 반복 도입·마무리 재진술·asset과 겹치는 설명을 걷어냈습니다. collapse는 수식 보정,
두 번째 detector의 비용, proxy·lead-time, retraining·보안 같은 심화만 담습니다. **접기 0개 통독**에서도
score≠probability, label lock, episode, model↔policy 분리, 사람 검토와 release gate까지 이어집니다.

## 코드로 이해하기

- 6절 × 1개 문제해결 그룹: `-situation` → `-approach` → `-structure` → `-prompt`+하네스 →
  code 1 → `-bridge` → code 2 → `-reading` → `-pitfalls`.
- prompt만 실제 사용자 어체이고 나머지는 한국어 `~습니다체`입니다. 모든 prompt는 문제·핵심 개념을
  직접 말하며, 하네스는 상황·계약·요구·금지를 복사 가능한 `.md`로 제공합니다.
- detector·data가 바뀌는 bridge를 6개 모두 명시했습니다. reading은 실제 코드와 output을 fenced 영역에서
  인용하며, score·label·illustrative 수치의 해석 경계를 남겼습니다.
- 이 단락이 기록한 1차 개선 시점에는 12 code cell payload가 불변이었습니다. 후속 라운드에서
  `full_solution`·typed output을 다시 저작했으므로 당시 hash는 현재 검증값으로 사용하지 않습니다.
- 고정 환경 재실행에서 12/12 `static_output` 일치. prompt 6·bridge 6·reading 6·pitfalls 6,
  prose citation unresolved 0, block answer mismatch 0입니다.

## 시각자료 DESIGN v3.1 이관

31개 legacy `frames` 등록을 31개 자체완결 `interactive` HTML로 전환했습니다. 기존 75개 webp와
`visualizations/src/render_all.v2-frames.py.bak`은 삭제하지 않았습니다. 새 렌더러는 기존 fixture·seed·
상태 ID·상태 수·순서를 그대로 계산해 tokenized SVG로 내보내고, 화면 문구와 상태 UI를 한국어로 표시합니다.
`VIZ_LANG=en`이면 source의 영문 원문으로 재렌더할 수 있습니다.

| 절 | 난점·표현 | storyboard 위치 | 관찰 뒤 결정 | 수 |
|---|---|---|---|---:|
| 14.1 | 맥락·유형·episode·provenance·오염을 흐름/시계열/카드로 비교 | 각 핵심 정의 직후 | 값보다 mode·window·가용 시점을 계약합니다 | 5 |
| 14.2 | cut·path ledger·score 축·stability/cost·noise를 산점/축/곡선으로 비교 | 메커니즘→API→운영 순 | score 방향을 잠그고 tree budget의 plateau를 고릅니다 | 5 |
| 14.3 | 지역 밀도·k·LOF mode·RBF boundary·scaling 비교 | LOF 역할 뒤, OCSVM 역할 뒤 | train 탐색과 신규 scoring artifact를 분리합니다 | 5 |
| 14.4 | offset·contamination·방향·drift·비용 비교 | model 판정에서 policy로 이동 | threshold와 top-k를 capacity·비용에 맞춰 versioning합니다 | 5 |
| 14.5 | evidence source·top-k·audit·time lock·interval 비교 | label 생성→표본→시간→불확실성 | alert-only 평가를 거부하고 maturity·audit를 요구합니다 | 5 |
| 14.6 | episode·schema gate·version matrix·review UI·lineage·monitor | ingestion에서 release 직전까지 | 자동 retraining보다 원인 분해·사람 심의를 먼저 둡니다 | 6 |

수치 출처는 section 단위로 뭉뚱그리지 않고 asset 단위로 표시합니다. 특히 다음 여섯 자산은
scikit-learn 측정값이 아닙니다.

| asset | 실제 생성 방식과 해석 경계 |
|---|---|
| `isolation-forest-v1` | 수동 cut·path 길이 교육 도식 |
| `isolation-forest-v4` | Jaccard·latency trade-off용 고정 illustrative 배열, benchmark 아님 |
| `isolation-forest-v5` | 잡음 차원 경향용 고정 illustrative 배열, benchmark 아님 |
| `lof-ocsvm-density-v2` | 고정 seed NumPy 점의 유클리드 이웃 거리, LOF 성능 측정 아님 |
| `lof-ocsvm-density-v3` | scikit-learn LOF API 계약 도식, 측정 benchmark 아님 |
| `lof-ocsvm-density-v5` | 세 행 고정 NumPy fixture의 거리·RBF 계산, benchmark 아님 |

반면 `isolation-forest-v2/v3`, `lof-ocsvm-density-v1/v4`,
`contamination-alert-threshold-v1/v2`는 각 asset boundary에 고정 seed scikit-learn 측정임을 명시했습니다.
그 밖 policy·cost·review·monitor 수치는 교육용 결정론 fixture이며 실제 고장률·현장 KPI가 아닙니다.

### 2026-08-02 크리틱 반려 보완 — 숫자 claim 전수표

화면에 숫자가 있는 29개 자산은 모두 `kind:numeric`이며 fixture→순수 JS 계산과 정의에서 다시 세운
`ref`를 교차 검증합니다. 숫자 없는 evidence-source·LOF-API 도식 2개만 `kind:diagram`입니다.

| asset | 독립 claim의 정의 |
|---|---|
| `defining-anomalies-v1` | torque와 mode 상한 비교에 따른 alert 수 |
| `defining-anomalies-v2` | 60분 point fixture의 peak-threshold 초과량 |
| `defining-anomalies-v3` | threshold hit 수와 cooldown 2·4분 episode 수 |
| `defining-anomalies-v4` | AI4I 모델 입력 feature 목록의 길이 6 |
| `defining-anomalies-v5` | 두 train window 중 incident day를 포함하는 수 |
| `isolation-forest-v1` | 수동 path 길이의 최솟값 |
| `isolation-forest-v2` | sklearn tree×probe path 행렬의 중심·외곽 평균 |
| `isolation-forest-v3` | 정상·외곽 행의 `raw-offset=decision` |
| `isolation-forest-v4` | 100→200 tree의 Jaccard 한계 이득과 latency 증가량 |
| `isolation-forest-v5` | noise 0→100에서 signal 선택률 감소량 |
| `lof-ocsvm-density-v1` | 이웃 lrd 평균/target lrd로 다시 계산한 두 LOF |
| `lof-ocsvm-density-v2` | probe에서 정렬한 3·10·30-neighbor 거리 |
| `lof-ocsvm-density-v4` | 고정 probe [4,4]의 표준화·support vector RBF 합으로 재계산한 gamma별 OCSVM decision |
| `lof-ocsvm-density-v5` | 원 단위 두 거리와 population z-score 뒤 거리 |
| `contamination-alert-threshold-v1` | offset 아래·엄격/느슨 threshold 아래 행 수 |
| `contamination-alert-threshold-v2` | 1·5·10 percentile cutoff 이하 행 수 |
| `contamination-alert-threshold-v3` | score 최솟값·최댓값 queue head index |
| `contamination-alert-threshold-v4` | baseline·shifted에서 고정 threshold 이상 행 수 |
| `contamination-alert-threshold-v5` | capacity 안에서 두 miss-cost별 최소 총비용 alert 수 |
| `evaluation-scarce-labels-v2` | k=5·10·20의 caught·precision·recall 9개 |
| `evaluation-scarce-labels-v3` | top cutoff 이상 queue 크기 20 |
| `evaluation-scarce-labels-v4` | 셋째 window 정의에서 다시 읽은 화면의 성숙 fault 5건 |
| `evaluation-scarce-labels-v5` | n=4·400·effective 100의 Wilson interval 폭 |
| `sensor-anomaly-ops-review-v1` | threshold hit 수와 cooldown 2·8분 episode 수 |
| `sensor-anomaly-ops-review-v2` | 표시한 0..1000 Nm 계약에 대한 4500 입력 위반 |
| `sensor-anomaly-ops-review-v3` | detector 고정 policy delta와 policy 고정 detector delta |
| `sensor-anomaly-ops-review-v4` | EP-A·EP-B 시작/종료 시각의 지속 분 |
| `sensor-anomaly-ops-review-v5` | lineage ID 네 개의 유일성 수 |
| `sensor-anomaly-ops-review-v6` | alert rate·성숙 precision·recall·평균 lead time |

총 29 numeric asset·65 claims이며 `mathcheck` 31/31을 통과했습니다.

검증 결과: index 31 items·전량 `interactive`, 6 bound sections, legacy 대비 asset ID/order 31/31과
state ID/order 75/75 보존, state commentary↔button label 75/75 일치, asset별 viewBox 1개,
inline token 외 hex 0, nondeterministic API 0, `mathcheck` 31/31 통과. `max_height_px=820`으로 16:9 SVG와
상단 상태 UI·해설을 포함합니다.

재현:

```bash
env MPLCONFIGDIR=/tmp/ssenbai-ml14-mpl \
  tools/viz/.venv/bin/python \
  _workspace/content/ml/anomaly-detection/visualizations/src/render_all.py
```

## 남은 사람 검수 위험

- v3.1 HTML·token·한글·접근성·상태 계약은 자동 검증했습니다. 다만 31개 전체의 narrow/wide 브라우저
  육안 검수와 모든 상태 클릭은 리더의 통합 렌더 단계에서 한 번 더 확인해야 합니다.
- legacy 자유 배치 도식도 fixture 보존을 위해 같은 matplotlib 좌표를 SVG로 이관했습니다. 출력은 tokenized
  vector이지만 path A의 손저작 HTML로 전면 재배치한 것은 아니므로, 최종 시각 검수에서 정보 밀도와 라벨
  충돌을 우선 확인합니다.

## 2026-08-02 후속 라운드 — 학습 서사·현업형 코드 출력

round2 baseline을 대조군으로 두고 6개 staging 절의 시각 ID·caption·formula·citation·`binds_cells`를
그대로 보존했습니다. 본문은 “이상은 정답 열이 아니라 운영 목적이 만든 정의”에서 시작해
point/contextual/collective→detector score→threshold·alert budget→희소 label 평가→사람 review로
이어집니다. 첫 절에는 이 6단계의 순서와 이유를 설명하는 깊이 1 collapse를 추가했습니다.

| 절 | main chars | collapse chars | visuals | code cells | 예상 시간 |
|---|---:|---:|---:|---:|---:|
| 14.1 이상 정의 | 2,593 | 753 | 5 | 2 | 14.32분 |
| 14.2 Isolation Forest | 2,628 | 148 | 5 | 2 | 14.38분 |
| 14.3 LOF·OCSVM | 2,453 | 155 | 5 | 2 | 14.09분 |
| 14.4 threshold | 2,554 | 185 | 5 | 2 | 14.26분 |
| 14.5 희소 label 평가 | 2,936 | 199 | 5 | 2 | 14.89분 |
| 14.6 운영 심의 | 2,400 | 239 | 6 | 2 | 15.00분 |

시간식은 `main / 600 + visuals × 1.0 + code cells × 2.5`이며 collapse 내부는 main에서 제외했습니다.
14.2의 main은 flow 산문과 화면 caption을 함께 센 실제 2,628자로 정정했습니다.
14.6은 고정 visual 6개라 main을 2,400자로 맞춰 정확히 15.0분입니다.

### 코드·출력 계약

- 12/12 셀을 고정 환경에서 실제 실행했고 `[matplotlib figure]` 설명 줄을 제외한 stdout이
  `static_output`과 모두 일치했습니다. 12개 셀 모두 판단 이유를 설명하는 한국어 주석 2~3개를 갖습니다.
- typed output은 table 6·image 6·stream 11입니다. 모든 셀에 `outputs[]`가 있으며, 그림은 절마다 1개입니다.
  표는 맥락 rule·Isolation score·LOF 밀도·offset 검산·precision@k·monitor feedback을 구조화합니다.
- 6개 그림은 `full_solution`의 matplotlib 계산에서 만들며 재현 소스는 `outputs/src/{cell-id}.py`입니다.
  모두 `matplotlib.use("Agg")`·고정 seed·고정 figsize/dpi·white facecolor를 사용하고 `bbox_inches="tight"`를
  쓰지 않습니다. 두 번 연속 렌더한 SHA-256이 6/6 일치했습니다.
- 크리틱 반려 뒤 그림 셀은 58·51·59·54·50·52줄에서 **36·36·38·37·39·38줄**로 줄였습니다.
  그중 `plt`/`ax`/`fig` 호출 줄은 **8·6·8·9·9·10줄**입니다. contour grid·두 패널·tree별 점 같은
  시각화 배관을 덜고, 맥락 비교·평균 path·decision 0·budget trade-off·시간 잠금·episode 판단은 유지했습니다.

| 셀 | 파일 | 픽셀 | bytes | SHA-256 앞 12자 |
|---|---|---:|---:|---|
| `ml-14-01-context-zscore` | `numpy-1.webp` | 1080×600 | 16,304 | `8af14f57c069` |
| `ml-14-02-path-length` | `sklearn-1.webp` | 1080×600 | 11,962 | `9b6391c54374` |
| `ml-14-03-novelty-boundary` | `sklearn-1.webp` | 1500×630 | 15,512 | `796a9fdf072f` |
| `ml-14-04-alert-budget` | `numpy-1.webp` | 1380×600 | 28,552 | `9f4803de738b` |
| `ml-14-05-temporal-evaluation` | `sklearn-1.webp` | 1200×600 | 25,208 | `d824c5cdbd9` |
| `ml-14-06-alert-cooldown` | `pandas-1.webp` | 1080×600 | 23,572 | `716021079779` |

이미지 6종은 렌더 뒤 육안으로 확인했고 한글 라벨·threshold·강조 marker가 잘리지 않았습니다. 선언한
`width`·`height`도 실제 webp 픽셀과 6/6 일치합니다.

- code ID 12개·실행 순서·easy `reveal_on_complete=true`를 유지했습니다. 12/12에서
  `block_split.blocks == slots[].answer`이고, 모든 answer가 `full_solution`에 순서대로 **정확히 1회**
  존재합니다. `ml-14-03-lof-outlier`의 주석에서는 슬롯 정답 `novelty=False`를 제거해 빈칸 위 정답 노출을
  막았습니다.
- hash 규약은 하나만 씁니다. notebook 순서의 `type == "code"` 객체 12개 전체를
  `json.dumps(code_cells, sort_keys=True, ensure_ascii=False).encode()`로 직렬화한 SHA-256이며, 현재 값은
  `6eb7bcc0f97521ca0d0a706f7d8f0a3913686f07a0060ed7a5ea778ac8d19713`입니다.
- 6개 그룹은 situation→approach→structure→prompt+하네스→code→bridge→code→reading→pitfalls 순서입니다.
  prompt 6개는 실제 요청 어체(`~줘`, `~마`)이며 marker는
  `<span data-color="primary">**prompt &gt;**</span>`입니다. 작업 기록은 0개이고, prompt 아래에는
  상황·계약·요구·금지를 가진 복사 가능한 하네스 6개가 있습니다.
- bridge 6개는 fixture·detector·평가 window가 바뀌는 지점을 명시합니다. reading 6개는 실제
  `python`·`text` fence로 코드와 출력을 연결합니다. prose citation unresolved 0,
  backend `validate_notebook` 0, in-memory staging merge `validate_concept` 0입니다.

### 결함 10유형 자가검사

| 유형 | 결과·근거 |
|---|---|
| 1. 본문 claim↔figure 불일치 | 새 그림 6종의 수치가 실행 stdout과 일치하고, 기존 visual claim은 round2에서 보존했습니다 |
| 2. body/asset/cell 버전 불일치 | 시각 ID·caption·formula·binds를 baseline과 6/6 대조했습니다 |
| 3. 화면에 없는 문자열 인용 | `check_prose_citations.py` unresolved 0입니다 |
| 4. 결정 변수가 화면에 없음 | mode 상한·path·score 방향·budget·maturity·cooldown을 table/image에 표시했습니다 |
| 5. 좁은 화면 fixed-height 잘림 | output 이미지는 고정 픽셀과 alt를 선언했고 렌더 자체의 잘림을 육안 점검했습니다 |
| 6. 같은 문자열의 색 의미 불일치 | 새 그림은 app blue=선택·coral=경계/주의 문법을 유지하며 기존 자산 색은 변경하지 않았습니다 |
| 7. 출처 없는 빈도·최상급 | 현장 빈도 주장을 추가하지 않았고 AI4I·illustrative fixture 경계를 유지했습니다 |
| 8. 없는 순서를 주장 | 순위·path·top-k·시간 순서는 실제 코드 출력으로 검산했습니다 |
| 9. asset pair 상호작용 | visual 순서·state 수를 건드리지 않고, 본문→cell 전환만 baseline 대비 확인했습니다 |
| 10. 적용했다고 했지만 미적용 | 12/12 실제 실행·6/6 재렌더·typed output·block anchor 검사로 확인했습니다 |

### 남은 약점과 되돌리지 말 것

- 31개 DESIGN v3.1 HTML의 narrow/wide 전수 클릭 검수는 이전 라운드와 같은 사람 검수 과제로 남습니다.
  이번 후속 라운드는 해당 HTML·index를 수정하지 않았습니다.
- 14.5의 완벽한 top-10 결과는 고정 합성 fixture의 절차 검산값이며 현장 성능 보장이 아닙니다.
- 실제 설비 release에는 계속 shadow·canary·사람 review·rollback 증거가 필요합니다. AI4I 합성 데이터 경계,
  target 비지도 입력 금지, score≠fault probability, 잠긴 회고 window를 되돌리지 않습니다.
- 이 라운드는 `concept.json`과 `visualizations/**`를 수정하지 않았습니다. 다른 작업자가 병렬로 만든 해당 파일의
  변경과 round2 baseline 파일을 되돌리지 않습니다.

## 2026-08-02 후속 라운드 — CSV 로딩과 상위 5행 확인

센서 사건·detector 입력·score·회고 평가 window를 코드 안의 `np.array`·`DataFrame` 리터럴·난수 생성에서
분리해 레슨의 커밋 CSV로 옮겼습니다. 여섯 파일은 AI4I 행 추출이 아니라 기존 수치와 그림 의미를 보존한
**결정론적 교육 fixture**입니다. AI4I는 계속 UCI의 10,000행 합성 데이터이며, target은 detector·threshold를
잠근 회고 window에서만 엽니다.

| 파일 | 데이터 행 | fixture 구성 | 성격 |
|---|---:|---|---|
| `data/14-01-contextual-events.csv` | 16 | `context_rule` 6 + `context_z` 10 | 설비 mode별 rule·z-score 검산 |
| `data/14-02-isolation-reference.csv` | 11 | `train` 8 + `probe` 3 | Isolation score·path 검산 |
| `data/14-03-density-reference.csv` | 108 | `explore` 5 + `reference` 100 + `probe` 3 | LOF 탐색·novelty/OCSVM 검산 |
| `data/14-04-score-policy.csv` | 34 | `model_reference` 22 + `queue` 12 | offset·검토 예산 정책 검산 |
| `data/14-05-evaluation-windows.csv` | 320 | `queue` 20 + `past_normal` 200 + `future_locked` 100 | top-k·잠긴 시간 평가 |
| `data/14-06-ops-events.csv` | 28 | `episode` 7 + `baseline/current` 각 8 + `review` 5 | cooldown·성숙 feedback |

6개 `-situation`은 데이터 상황 표 직후에 코드의 `DATA_PATH`와 같은 전체 경로, 해당 첫 셀의
`REQUIRED_COLUMNS`, 그리고 CSV의 실제 상위 5행을 표시합니다. 기계 대조에서 6/6 표가 열 순서·5행·값까지
CSV와 일치했습니다. structure·prompt/하네스·bridge·reading도 같은 경로와 fixture 이름으로 맞췄습니다.

12개 `full_solution`은 모두 파일 존재 경로를 선언하고 required 열, `event_time` 파싱, 수치 dtype, fixture별
행 수·결측을 모델 계산 전에 검사합니다. 평가 셀은 `past_normal`에 fit하고 `future_locked` score 상위 10개를
잠근 뒤에만 `fault`를 배열로 엽니다. threshold 0.90/0.60, contamination 0.125/0.2/0.1,
cooldown 4분, 검토 예산 2·4·6과 k=3·5·8은 정책 상수로 코드에 남겼습니다.

고정 환경에서 12/12 셀의 stdout이 기존 `static_output`과 일치했습니다. 셀 ID·순서·학습목표·static/typed
output·slots·`block_split`·reveal은 baseline과 동일합니다. backend `validate_notebook` 위반 0,
`blocks == answers` 12/12, slot answer가 `full_solution`에 정확히 한 번 등장 48/48입니다. 이미지 source 6개도
같은 CSV를 읽으며 두 번 연속 재생성한 SHA-256이 6/6 일치했고, 선언 픽셀 6/6·육안 의미 6/6을 확인했습니다.
현재 source 줄 수 73·79·81·85·86·77은 추가된 로딩 검증 때문이며 기존 matplotlib 판단 배관은 유지했습니다.

### 이번 라운드에서 되돌리지 말 것

- `data/*.csv`를 다시 코드 리터럴이나 `rng`로 되돌리지 않습니다.
- AI4I 합성 데이터 경계, target 비지도 입력 금지, score≠fault probability, 잠긴 회고 window를 유지합니다.
- threshold·contamination·cooldown·검토 예산은 데이터 열로 숨기지 않고 versioned 정책 상수로 남깁니다.
- `concept.json`·`visualizations/**`·다른 장·frontend의 병렬 변경을 되돌리지 않습니다.

## 2026-08-02 검증 반려 보완 — 외부 CSV 실패 닫기

CSV 로딩 계약이 dtype·결측까지만 검사해 `inf/-inf`와 잘못된 라벨 가용 상태를 통과시키던 결함을
셀 12개와 그림 재현 source 6개에서 보완했습니다. 수치 배열은 모델 fit·정렬·비율 계산 전에
`np.isfinite`로 검사합니다. 라벨을 열지 않는 fixture는 `unavailable` 또는 `not_applicable`, 미성숙 review는
`pending`과 빈 fault를 요구합니다. 회고 label이 있는 queue·future·mature review는 ISO 시각으로 파싱한 뒤
`label_available_at > event_time`을 확인하고 나서 fault를 엽니다.

추가 반례 검수에서 `context_rule`의 미등록 설비가 `map`의 `NaN`을 거쳐 alert false로 사라지는 문제와,
monitor baseline/current의 `machine`·`event_time` 결측이 score 검사만 통과하는 문제도 확인했습니다.
상한 매핑 직후 미등록 설비를 거부하고, monitor score fixture의 역할별 필수 열을 함께 검사하도록 닫았습니다.
프롬프트 하네스·구조·읽는 법도 이 실행 계약과 같은 표현으로 맞췄습니다.

회귀 결과는 다음과 같습니다.

- 현재 CSV의 실제 stdout은 그림 설명 줄을 제외해 `static_output`과 12/12 일치합니다.
- `inf` 주입 12/12와 fixture별 라벨 상태·시점 변조 12/12가 명시적 `ValueError`로 실패합니다.
- 미등록 machine과 baseline machine 결측 반례도 각각 `unknown machine has no context limit`,
  `monitor score fixture contains missing required values`로 실패합니다.
- source 6개는 temp mirror에서 정상 exit 0, `inf` 6/6 실패, 라벨 변조 6/6 실패입니다. 정상 렌더 hash는
  기존 WebP와 6/6 같으며 canonical WebP·CSV는 수정하지 않았습니다.
- backend `validate_notebook` 위반 0, `blocks == answers` 12/12, slot answer 정확히 한 번 48/48입니다.
  새 code-cell hash는 `6eb7bcc0f97521ca0d0a706f7d8f0a3913686f07a0060ed7a5ea778ac8d19713`입니다.

### 이번 보완에서 되돌리지 말 것

- 외부 수치는 dtype·결측만으로 신뢰하지 않고 사용 직전 유한값을 확인합니다.
- sentinel을 일괄 datetime으로 바꾸지 않습니다. fixture 역할에 따라 상태 문자열 또는 ISO 시각을 검증합니다.
- label 시각은 사건과 같아도 통과시키지 않으며 반드시 사건 뒤에 있어야 합니다.
- 미등록 설비와 운영 계보 식별자 결측을 정상·비alert로 조용히 통과시키지 않습니다.

## 이전 이력

- 2026-07-24 — DESIGN v2 frames 31종·75장 렌더, content version 2. 당시 자산은 영문 1280×720
  webp였으며 이번 라운드의 migration source로 보존했습니다.


## 2026-08-03 개선 라운드 — 활용 절 재작성 (`ssenbai-refine`)

- 마지막 활용 절 제목의 "심의"(review 기계번역)를 걷어내고 `실전 사례 — ` 접두로 통일했습니다. `curriculum.json` sub_topic·요약, 시각자료 `index.json` title/label, 실습 셀 문면까지 함께 맞췄습니다.
- 본문을 "영어 용어 나열식 체크리스트"에서 **사례 장면 + 인과 서술**로 다시 썼습니다. `어디에 쓰이나요?/TL;DR` 훅 틀은 이 절에 한해 해제하고 상황 서술로 교체했습니다.
- 영어 용어는 처음 나올 때 한국어로 밝히는 규칙을 적용했습니다.
- **개선↔검증 루프에서 baseline 자체의 결함이 다수 드러났습니다** — 자세한 내역은 각 절 항목 참조.
- 회귀 게이트를 `_workspace/refine/ml-review-sections/checks/`에 두었습니다. 다음 저작자는 편집 전후로 실행하세요.

### 이 절에서 확인된 것
- **시각자료 6개의 caption이 전부 화면에 없는 영문 문자열**이었습니다(`raw hit에서 episode ticket까지` 등). 자산이 한국어로 재작성될 때 caption만 영문 시절 그대로 남은 이관 잔여입니다. 화면 제목으로 교체했습니다.
- 자산 텍스트의 한국어화 패스가 **두 번 적용**되어 `정밀도(정밀도(precision))@k`처럼 찍히고 있었습니다. 이 레슨 자산 23개 204곳을 교정했습니다.
- 본문이 v4 화면에 없는 `운전 모드`를 필수 근거로 열거하고 있었습니다.
- 분량 상한이 판단 문장 삭제를 강요하면 **상한이 집니다.** 이 원칙으로 4개 문장을 되살렸습니다.
