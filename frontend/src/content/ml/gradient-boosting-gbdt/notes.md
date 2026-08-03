# notes — ml.gradient-boosting-gbdt (11장 Gradient Boosting과 GBDT)

## 데이터·실행 계약 — 되돌리지 말 것

- 출처: UCI Iranian Churn (`archive.ics.uci.edu/dataset/563`, DOI `10.24432/C5JW3Z`), **CC BY 4.0**.
- 규모: 3,150행, 입력 13개 + `Churn`; 고객 1명 = 1행.
- 시점: 특징은 처음 9개월 집계, 다음 3개월 planning gap, 라벨은 12개월 말 이탈 상태.
- UCI 원본 결측은 없습니다. 11.2의 `NaN` 한 값은 결측 라우팅을 검사하는 저자 내구성 fixture입니다.
- 익명 고객 ID, `Status`(라벨 대리 위험), `Age Group`(`Age`와 중복)은 제외합니다.
- 24행 층화 추출은 API·artifact 계약 확인용이며 원본 이탈률·산업 성능을 대표하지 않습니다.
- 11.2만 XGBoost 3.3.0 CPU `hist`, seed 7, thread 1로 실제 실행했습니다. 11.3 LightGBM·11.4 CatBoost는 미설치 경계를 출력에 명시하고 원리·API 계약만 관찰합니다.
- 정적 출력 승인 환경: Python 3.13 / NumPy 2.5.1 / pandas 3.0.3 / scikit-learn 1.9.0 / XGBoost 3.3.0.

## 2026-08-02 후속 개선 — 학습 서사와 코드 출력

`concept.json`과 35개 기존 시각자료는 직접 수정하지 않았습니다. `_workspace/refine/ml-gradient-boosting-gbdt/sections/*.json`의 현재본 7개를 실제 문제 장면 → 필요성 → 직관 → 정확한 개념 → 다음 판단이 이어지는 서술형 흐름으로 다시 썼습니다. 절마다 시각자료 5개와 코드 셀 2개를 유지했고, 첫 절의 깊이 1 collapse에는 장의 목적·7절 순서·그 순서가 필요한 이유를 실제 렌더 계약인 `blocks[]`로 넣었습니다. 나머지 collapse도 주경로 밖의 재현·심의 세부를 `blocks[]`로 렌더합니다.

| 절 | main chars | collapse chars | 시각 | 셀 | 예상 시간 |
|---|---:|---:|---:|---:|---:|
| 11.1 residual boosting | 2,999 | 876 | 5 | 2 | 15.00분 |
| 11.2 XGBoost | 2,694 | 491 | 5 | 2 | 14.49분 |
| 11.3 LightGBM | 2,536 | 520 | 5 | 2 | 14.23분 |
| 11.4 CatBoost | 2,816 | 506 | 5 | 2 | 14.69분 |
| 11.5 early stopping | 2,990 | 453 | 5 | 2 | 14.98분 |
| 11.6 comparison·calibration | 2,877 | 477 | 5 | 2 | 14.79분 |
| 11.7 E2E review | 2,992 | 483 | 5 | 2 | 14.99분 |

계산은 `main/600 + visuals×1 + cells×2.5`입니다. 접기를 하나도 열지 않아도 각 절의 정의·핵심 수치·판단 기준·실습 연결·마무리에 도달합니다. collapse는 역사·세부 노브·실행 환경·추가 심의처럼 주경로 이후 다시 찾을 내용만 담습니다.

## notebook·출력 개선

- 기존 markdown intro 7개와 code cell 14개를 모두 절별 `binds_cells`에 묶었습니다.
- 각 절은 `intro → situation → approach → structure → prompt+harness → code → bridge → code → reading → pitfalls` 순서입니다.
- 프롬프트만 실제 AI 요청처럼 반말·`~해줘`로 썼고, 하네스는 앞으로 실행할 `.md` 계약의 상황·계약·요구·출력·금지로 분리했습니다. `작업 기록`은 0건입니다. 7개 prompt marker와 하네스가 각각 1개씩이며 모든 prompt 셀은 `**아래 셀**`로 닫힙니다.
- 14개 `full_solution`은 fixture·수치·실행 경계를 유지하면서 초보자가 계산 목적을 따라갈 수 있도록 한국어 판단 주석 2~5개를 가집니다. 셀 ID·학습 목표·slot answer·block 순서·`reveal_on_complete:true`는 유지했습니다.
- typed output은 **stream 14 + table 14 + image 7**입니다. 이미지가 판단에 필요한 셀만 절별 1개 선택했으며, 나머지 7개 셀에는 표와 로그만 둡니다. 모든 이미지는 실제 셀과 같은 fixture의 matplotlib 코드로 생성하며 한국어 제목·축·범례, Korean alt·caption, `1280×640` 메타데이터를 가집니다.
- image cell의 `static_output`은 실제 stdout 뒤 `[matplotlib figure] {src}`로 끝납니다. 14개 셀을 다시 실행한 결과 stdout과 `static_output` 본문이 **14/14 byte equality**였고, typed stream도 같은 문자열입니다. XGBoost만 실제 실행하며 LightGBM·CatBoost 셀은 `library_executed False`를 계속 출력합니다.

### 출력 재생성과 실측 파일

승인 Python 환경에서 lesson 디렉터리를 현재 작업 디렉터리로 두고 다음 source를 실행합니다.

```bash
cd _workspace/content/ml/gradient-boosting-gbdt
MPLCONFIGDIR=/tmp/ssenbai-ch11-code python3 outputs/src/ml-09-01-residual-step.py
MPLCONFIGDIR=/tmp/ssenbai-ch11-code python3 outputs/src/ml-09-02-xgb-missing.py
MPLCONFIGDIR=/tmp/ssenbai-ch11-code python3 outputs/src/ml-09-03-hist-contract.py
MPLCONFIGDIR=/tmp/ssenbai-ch11-code python3 outputs/src/ml-09-04-ordered-statistic.py
MPLCONFIGDIR=/tmp/ssenbai-ch11-code python3 outputs/src/ml-09-05-early-stop-state.py
MPLCONFIGDIR=/tmp/ssenbai-ch11-code python3 outputs/src/ml-09-06-calibration.py
MPLCONFIGDIR=/tmp/ssenbai-ch11-code python3 outputs/src/ml-09-07-artifact-roundtrip.py
```

| cell | WebP bytes | SHA-256 |
|---|---:|---|
| `ml-09-01-residual-step` | 13,056 | `9f640eee7da2696fbebe0a0c62f1125ae5ca7147bb093e47640377c0becfa296` |
| `ml-09-02-xgb-missing` | 20,948 | `53524aeff3fb75af968443c074225fc3d669423424b2a3a0d43a181630d400cf` |
| `ml-09-03-hist-contract` | 23,648 | `5d7cf2a129eb87e3b2d5255e76106ba73c9843e305c4f4a6221bb3ae0a262b98` |
| `ml-09-04-ordered-statistic` | 25,390 | `bfbf0eea2744beed32e8b9ed00d1c18a3ef6e60839ced003e828e72fdac98407` |
| `ml-09-05-early-stop-state` | 18,418 | `2684f5315734edd8864218bb43d468e44911f44b6c84dda9da4979a9d8ef215f` |
| `ml-09-06-calibration` | 21,490 | `ea6d54f41dbde46f3237f00dd2e5b7536f543e39ca0ea7e47e91b40709cc2b45` |
| `ml-09-07-artifact-roundtrip` | 18,686 | `484ce2cf77b5e3f3c36dab5854ee48d618a70e0a0d2e10b8dca3d9bc78617867` |

실제 재검증은 Python 3.13.5 / NumPy 1.26.4 / scikit-learn 1.8.0 / XGBoost 3.2.0 / matplotlib 3.10.9의 기존 로컬 캐시 환경에서도 한 번 더 수행했습니다. 상단의 승인 환경과 버전은 다르지만 14개 stdout이 모두 기존 승인 수치와 정확히 같았습니다. WebP 7개는 모두 `1280×640`이며 경고를 오류로 승격한 실행에서도 통과했습니다.

### binding·block 검증

- staging 7개 `binds_cells`를 이어 붙이면 notebook 70개 ID와 순서까지 정확히 같습니다. 중복·고아 셀은 0건입니다.
- code cell 14개는 implementation 1개·easy variant 1개이며, 모든 `slots[].answer` 배열이 `block_split.blocks`와 값·순서까지 같습니다. 각 answer는 변경된 `full_solution` 안에 존재합니다.
- `reveal_on_complete:true` 14/14, `intentional_error:false` 14/14, 비어 있는 `outputs[]` 0건입니다.

### 결함 10유형 자가검사

1. 본문과 그림의 주장 불일치 0건 — 7개 출력 이미지를 실제 생성본으로 눈검사했습니다.
2. 목록·버전 불일치 0건 — UCI 행·feature 순서·round·bin·slice 값이 표·로그·본문에서 같습니다.
3. 화면에 없는 문자열 인용 0건 — reading의 코드·출력 인용을 실제 셀과 대조했습니다.
4. 판단 변수가 화면에 없음 0건 — 손실·gain·support·best/stop·Brier·slice·왕복 동등성을 표 또는 그림에 노출했습니다.
5. 좁은 화면 clipping 신규 위험 0건 — 새 이미지는 고정 `1280×640` raster와 width/height 메타데이터를 사용하며 여백을 눈검사했습니다.
6. 같은 의미의 색 불일치 0건 — 파랑은 현재 결과, coral은 타깃·주의·정지, 회색은 기준선으로 유지했습니다.
7. 출처 없는 빈도·최상급 0건 — `check_prose_citations.py` unresolved 0건입니다.
8. 근거 없는 순서 주장 0건 — boosting round·ordered prefix·early stopping·chapter dependency만 순서로 표현했습니다.
9. asset pair 상호작용 결함 0건 — 각 셀은 단일 정적 이미지이며 표·로그와 같은 fixture인지 7쌍을 대조했습니다.
10. 적용했다고 썼지만 미적용 0건 — 7개 source와 WebP, 14개 typed output, 70개 binding을 파일 존재와 계약 검사로 확인했습니다.

## 시각자료 DESIGN v3.1 이관

기존 35개 `frames` 자산의 fixture, 상태 집합·수·순서, default state와 학습 의도를 보존했습니다. 기존 `.webp`와 개별 source는 삭제하지 않았고, `src/index.v2-frames.json.bak`에 등록 계약을 보존했습니다. `src/render-v3.py`는 기존 결정론 matplotlib source를 실행해 각 상태를 tokenized inline SVG로 가로채고, 한국어 라벨·상태 버튼·ARIA·영어 원문 숨김 `learner_strings_en` provenance를 넣은 self-contained HTML 35개를 생성합니다. index의 item 수 35와 절별 5개 분포는 그대로이며 `type:"interactive"`, `sandbox:"allow-scripts"`, `design_tokens:"inherit"`로 전환했습니다.

| 절 | 어려운 지점 | 표현 선택 | 관찰 뒤 결정 |
|---|---|---|---|
| 11.1 | 병렬 평균과 순차 수정, logit 공간 | 상태 비교 + 잔차·sigmoid 수치 플롯 | 트리 출력이 답이 아닌 수정량인지 판단합니다. |
| 11.2 | gain 영수증, 결측 방향, bin 후보 | 저울·영수증·라우팅·bin 상태 | 분할 이득과 데이터 변형 provenance를 분리합니다. |
| 11.3 | 전역 leaf 우선순위와 작은 support | 성장 스케줄·우선순위·support 지도 | 빠른 손실 감소가 일반화 증거인지 판단합니다. |
| 11.4 | 자기 label 누수와 두 ordered 장치 | 접두사 영수증·두 레일·schema | 통계 계산 시점과 serving category 계약을 확인합니다. |
| 11.5 | best/stop 차이와 test 봉인 | 곡선·상태 기계·partition 열쇠 | 복원 round와 제품 budget 통과 여부를 나눕니다. |
| 11.6 | accuracy 착시·보정·slice support | 심의 격자·reliability·heatmap | 평균 점수 밖의 확률·집단 위험을 판단합니다. |
| 11.7 | 모델 파일보다 큰 배포 단위 | 증거 사슬·시간창·manifest·canary | bundle 전체의 승격·롤백 증거를 확인합니다. |

재생성:

```bash
MPLCONFIGDIR=/tmp/ssenbai-ch11-mpl XDG_CACHE_HOME=/tmp/ssenbai-ch11-cache \
  /opt/homebrew/anaconda3/bin/python3 \
  _workspace/content/ml/gradient-boosting-gbdt/visualizations/src/render-v3.py
```

검증: `python3 tools/viz/mathcheck.py .../visualizations`와 동일한 검사기를 Anaconda 환경에서 실행해 **35/35 exit 0**을 확인했습니다. 모든 자산은 inline SVG, 토큰 색, 고정 viewBox, 상태 버튼 `aria-pressed`, 외부 네트워크 0, 비결정론 호출 0입니다. 원래 frame 수는 92이며 HTML 내부 상태 수도 합계 92로 동일합니다. 생성기는 Python 해시 시드도 고정하며, 연속 두 번 재생성한 live HTML 35개의 결합 SHA-256은 `47acfbc10af3085dd4b1222eade93fdde17e00df66e829223b90082dcffec611`, index SHA-256은 `05528546a2eb5d49e67093ca28c6cae0434019221d783fed05eed53191edee18`로 각각 일치했습니다.

최종 DOM은 92상태를 260·295·360·840px에서 모두 검사해 총 **368/368 렌더**를 확인했습니다. 실측 body 최대 높이는 자산별 732~922px이며, 각 최악값에 32px 이상 여유를 둔 자산별 `max_height_px` 770~960px를 index와 생성기에 반영했습니다. clipping·pageerror·버튼 pressed·ARIA 연결·문서 overflow·좁은 화면 stage scroll 오류는 모두 0건이고, SVG 최소 글자 높이는 8px입니다. 모델·API·수식·변수·단위로 정의한 허용 기술 토큰을 제외한 rendered visible-text union의 자연어 영문·혼합 문장도 0건입니다.

## 남은 사람 검수 지점

- `reveal_on_complete:true`는 기존 검수 판단을 존중해 변경하지 않았습니다.
- 출력 source는 절대경로 대신 `AppleGothic` → `Noto Sans CJK KR` → `Noto Sans KR` → `Arial Unicode MS` 순서로 설치 글꼴을 탐색하며, 아무 글꼴도 없으면 깨진 글리프로 조용히 진행하지 않고 오류를 냅니다. 현재 macOS에서는 기존 AppleGothic을 찾아 조기 정지 이외 여섯 WebP의 byte hash가 이전과 동일했습니다.
- 후속 검증 환경의 XGBoost 3.2.0과 상단 승인 환경 3.3.0은 이 fixture에서 같은 확률을 냈지만, 발행 gate에서는 정본 환경으로 한 번 더 실행하는 것이 안전합니다.
- 루트 병합·seed 뒤 레슨 페이지에서는 호스트 iframe이 index의 자산별 높이 770~960px를 그대로 적용하는지만 통합 확인하면 됩니다.
- `concept.json` 병합, frontend mirror 최종 동기화, content_version·발행 상태 변경은 리더 소관입니다.

후속 라운드에서도 UCI 출처·라이선스·3,150행·관측/라벨 시점·제외 열·24행 fixture 경계, XGBoost만 실제 실행한다는 경계, 14개 셀 ID·학습 목표·기존 수치, 35개 시각자료의 fixture·상태 순서·결정론은 되돌리지 않았습니다.

## 2026-08-02 · 독립 검증 FAIL 4건 보완

- 일곱 collapse에서 렌더되지 않던 최상위 `body_md`·`depth`를 제거하고 정본 `blocks[]`로 옮겼습니다. 실제 렌더 block 수·글자 수는 11.1부터 `3/876`, `2/491`, `2/520`, `2/506`, `2/453`, `2/477`, `2/483`입니다. 모두 `default_open:false`이며 기존 핵심 block을 마지막에 보존했습니다. 특히 11.1의 첫 두 block은 장의 목적, 1~7절 순서, 순서의 이유, UCI 시점·24행 fixture 경계를 실제 화면에 노출합니다.
- 11.1 hook 바로 다음에 `현재 사용 상태 — 활발히 사용`을 두고 세 문장으로 표 데이터 후보라는 근거와 선형 모델·규칙·신경망 비교 조건을 명시했습니다. 이 추가 뒤 11.1 main은 2,999자로 예상 시간 15.00분이며 다른 절도 14.23~14.99분입니다.
- 일곱 `-situation`은 각각 `## 11.x 실습`과 `셀 | 단위·shape | grain | 경계` 표를 가집니다. 일곱 `-pitfalls`는 `실수 | 코드에서의 모습 | 증상` 표로 교체했습니다. 일곱 `-bridge`는 두 셀이 상태를 공유하지 않는 독립 fixture임을 명시하고, 일곱 `-reading`의 Python 줄과 출력 줄은 해당 두 `full_solution`·`static_output`에서 줄 단위로 전량 찾았습니다.
- `ml-09-05-early-stop-state`의 loss를 실제 관측한 7개로 잘랐습니다. code·stream·table은 round 1~7, prompt는 `validation loss 7개`, alt는 `7개 validation loss`, 그림 x축은 1~7만 표시합니다. 새 WebP는 18,418 bytes·1280×640·SHA-256 `2684f5315734edd8864218bb43d468e44911f44b6c84dda9da4979a9d8ef215f`이며 직접 열어 best 5·stop 7과 stop 이후 점 0개를 확인했습니다.
- 이미지 source의 macOS 절대 글꼴 경로를 네 font family 탐색으로 교체했습니다. 같은 환경에서 다시 생성했을 때 early-stop 이외 기존 여섯 WebP는 보완 전 SHA-256과 byte 단위로 같았습니다. 이미지 7개 모두 1280×640입니다.
- 보조 환경 Python 3.13.5·NumPy 1.26.4·scikit-learn 1.8.0·XGBoost 3.2.0·matplotlib 3.10.9에서 14개 셀을 재실행해 stdout 본문과 `static_output` 본문이 14/14 일치했습니다. `block_split.blocks == slots[].answer`, 정답 앵커 유일성·순서 14/14, staging `binds_cells`와 notebook 70개 ID의 집합·순서 일치, typed output `stream 14 + table 14 + image 7`을 다시 확인했습니다.
- 착수 백업 대비 baseline 7개와 round2-baseline 7개는 각각 7/7 byte 동일합니다. `concept.json`, 35개 기존 visualization, index, frontend와 다른 장은 이 보완에서 수정하지 않았습니다. `check_prose_citations.py`는 미해결 0건, `check_deferral_ledger.py`는 consistent입니다.

## 2026-08-02 · 현재 사용 상태 근거

학습자 본문의 `현재 사용 상태 — 활발히 사용`은 시장 점유율이나 사용 빈도를 수치로 주장하는 문장이 아닙니다. 이 과정에서는 **공식 프로젝트가 현재 릴리스·설치 문서와 표 형식 데이터의 학습·예측 API를 유지해, 분류·회귀·순위 문제에서 비교 후보로 검토할 수 있는 상태**를 `활발히 사용`으로 분류합니다. 따라서 같은 문단에서 데이터가 작거나 규칙으로 충분한 문제, 지연·설명 비용이 더 중요한 문제는 선형 모델·규칙·신경망과 같은 조건으로 비교해야 한다고 범위를 제한합니다.

확인일은 **2026-08-02**이며 공식 자료만 확인했습니다.

- XGBoost 공식 3.3.0 릴리스 노트: https://xgboost.readthedocs.io/en/stable/changes/v3.3.0.html — 2026-06-17 릴리스와 현재 유지되는 기능 변경을 확인했습니다.
- LightGBM 공식 stable 설치 가이드: https://lightgbm.readthedocs.io/en/stable/Installation-Guide.html — stable 4.7.0 문서의 설치·빌드 경로를 확인했습니다.
- CatBoost 공식 문서: https://catboost.ai/docs/en/ — 분류·회귀·순위 학습 및 모델 적용 문서가 현재 제공됨을 확인했습니다.
- CatBoost 공식 CLI 설치 문서: https://catboost.ai/docs/en/concepts/cli-installation — 릴리스 패키지 1.2.10의 설치 경로를 확인했습니다.

## 2026-08-02 · 독립 검증 2차 FAIL 보완

- 일곱 `-approach`를 절별 상황에 맞는 두 후보로 다시 썼습니다. 각 후보는 현재 환경에서 실제로 수행할 수 있는 방법과 그 절에서의 비용을 함께 밝히며, 선택 문장은 왜 그 후보가 해당 학습 목표에 더 직접적인지 설명합니다. LightGBM·CatBoost 미설치 절은 다른 라이브러리나 수기 검산을 해당 라이브러리의 실행 결과로 오인하지 않도록 경계를 명시했습니다. 일곱 source는 서로 다릅니다.
- `ml-09-05-train-val-divergence`의 source·staging `visual.body_md`·math fixture·HTML을 관측 trace 1~7 round로 통일했습니다. validation은 `[.681,.642,.615,.604,.603,.605,.607]`, best는 5, stop은 7이며 stop 이후 점은 없습니다. 기존 ID·상태 순서 `best-round → stop-round`·기본 상태·스타일은 유지했습니다.
- target HTML SHA-256은 `14738b33320963a8b96fc07fcc4f31793ebda2e689f952a2db73fde616cddadd`입니다. targeted `mathcheck.py`는 **1/1 통과**했습니다. 브라우저에서 두 버튼을 전환해 `aria-pressed`, active frame·설명, 1~7 축, best 5·stop 7, `0.606`·round 8 부재를 확인했습니다. 840px에서 body 높이 692.125px·문서 가로 넘침 없음, 360px에서 798.969px·문서 가로 넘침 없음·stage만 의도한 가로 탐색·세로 넘침 없음이었습니다. 페이지 자체 오류는 0건이며 관찰된 경고는 브라우저 확장 프로그램 content script에서만 발생했습니다.
- 이번 라운드 전후 code cell 묶음을 `json.dumps(code_cells, sort_keys=True, ensure_ascii=False)`로 직렬화한 SHA-256은 모두 `c990dcab9002ac9494ad1952f670462e66f5ad5f986d36f53f676899e2b3894e`로 같습니다. `check_prose_citations.py` 미해결 0건, deferral ledger consistent, JSON parse를 다시 확인했습니다.

## 2026-08-02 · 파일 로딩·head(5) 후속 개선

최신 사용자 결정에 따라 관측 행과 학습 표본을 코드 리터럴에서 커밋 CSV로 옮겼습니다. 모든 로딩 셀은 계산보다 먼저 상대 경로의 존재, 정확한 필수 열 순서, dtype, 결측 계약을 검사합니다. gain·bin 경계·threshold·하이퍼파라미터·요청 schema처럼 데이터가 아닌 알고리즘·심의 정책 fixture는 억지 CSV로 만들지 않았습니다.

### 데이터 파일 카드

| 파일 | 행수 | 출처·라이선스 | 코드에서의 역할 |
|---|---:|---|---|
| `data/iranian_churn_24.csv` | 24 | UCI Iranian Churn 3,150행에서 기존에 검증한 원본 행 24개, DOI `10.24432/C5JW3Z`, CC BY 4.0 | 11.2 XGBoost 결측 route, 11.3 histogram, 11.7 artifact 왕복의 공통 입력입니다. `source_row`는 원본 1-based 행 계보입니다. |
| `data/boosting_one_step_fixture.csv` | 8 | 저자 교육 fixture, 외부 데이터 아님 | `task=residual` 4행과 `task=logistic` 4행을 분리해 기존 MSE·logloss 산술을 보존합니다. |
| `data/ordered_categorical_fixture.csv` | 6 | 저자 교육 fixture, 외부 데이터 아님 | ordered statistic의 여섯 행 순서·범주·label을 보존합니다. |
| `data/early_stopping_trace.csv` | 7 | 저자 관측 trace fixture, 외부 모델 benchmark 아님 | 실제로 관측했다고 정의한 round 1~7 validation loss만 저장합니다. |
| `data/model_review_fixture.csv` | 24 | `source_row`·`churn`·`age`·`complains`는 위 UCI 24행(CC BY 4.0), 확률 열은 저자 심의 fixture | 24개 `slice_probability`와 앞 12행의 `calibration_*`를 함께 보존합니다. 뒤 12행의 빈 `calibration_*`는 의도된 결측이며 세 열이 함께 비는지 검사합니다. |

CSV 행수는 헤더를 제외한 실측입니다. SHA-256은 각각 `iranian_churn_24.csv`=`4a6ac385fe30183031932bfc630dcc653defeb8cdc1c9646872743bc07260d2d`, `boosting_one_step_fixture.csv`=`2f39c36e1dae71d8a8f06c7fda1d65cb28887513dabc0ce85bcfec6c1531f076`, `ordered_categorical_fixture.csv`=`f70efae241b428772da08c5673b564c4f5bd3b3886f1c941aba97e2a999bffaf`, `early_stopping_trace.csv`=`ffb93f8db15bfa4dfee9e6283ab9da2a58209e915348e38938d12c89494bc487`, `model_review_fixture.csv`=`8f68ec6d11a108aa7231e6cb44e04464d12936be819c2ddb87c7905c75cd4436`입니다.

### 셀별 데이터·정책 fixture 자가보고

| 셀 | 변환한 데이터 입력 | 코드에 유지한 비데이터 fixture와 이유 |
|---|---|---|
| `ml-09-01-residual-step` | CSV의 residual 4행 | `weak_tree` 분기·수정량과 `eta=0.4`는 한 단계 계산을 고정하는 알고리즘 상수입니다. |
| `ml-09-01-logistic-gradient` | 같은 CSV의 logistic label 4행 | 0 logit 초기상태와 `eta=0.3`은 logistic 수정 방향을 비교하는 알고리즘 상수입니다. |
| `ml-09-02-regularized-gain` | 없음 | `G,H,lambda,gamma`는 실제 고객 행이 아니라 정규화 gain 영수증을 손계산하는 수식 fixture입니다. |
| `ml-09-02-xgb-missing` | UCI CSV 24행 | train/test 위치, row 2297의 단일 `NaN` 주입, XGBoost 설정은 재현·내구성 정책입니다. 원본 결측으로 오인하지 않습니다. |
| `ml-09-03-leaf-schedule` | 없음 | round별 leaf gain 사전은 실제 LightGBM 학습 로그가 아니라 전역 최대 선택 규칙을 고정하는 정책 fixture입니다. |
| `ml-09-03-hist-contract` | UCI CSV의 `seconds_of_use`,`churn` | 다섯 bin의 `edges`는 관측 행이 아니라 집계 경계를 고정하는 알고리즘 상수입니다. |
| `ml-09-04-ordered-statistic` | 범주·label 6행 | `prior=0.5`는 접두사 smoothing 정책이며 관측값이 아닙니다. |
| `ml-09-04-category-contract` | 없음 | 3개 `records`는 학습 표본이 아니라 문자열 mapping·dtype을 검사하는 API 요청 schema fixture이며, mapping·CatBoost config도 실행 전 정책 계약입니다. |
| `ml-09-05-early-stop-state` | validation loss 7행 | `patience=2`,`min_delta=0.0005`는 상태 기계의 정지 정책입니다. |
| `ml-09-05-tuning-contract` | 없음 | 9-key `request`는 측정 데이터가 아니라 test 봉인·seed·thread·필수 필드를 심의하는 설정 fixture입니다. |
| `ml-09-06-calibration` | CSV의 calibration 12행 | `n_bins=3`,`strategy=uniform`은 reliability 집계 정책입니다. |
| `ml-09-06-error-slices` | CSV의 UCI slice 열 24행과 저자 score 24행 | threshold `0.5`와 네 slice 정의는 오류 감사를 고정하는 심의 정책입니다. |
| `ml-09-07-artifact-roundtrip` | UCI CSV 24행 | train/serve 위치, estimator 설정, manifest, pickle protocol은 bundle 재현 계약입니다. |
| `ml-09-07-serving-monitor` | 없음 | 정상·추가열 요청은 schema 거부용 API fixture이고 ref/live count는 PSI 산술용 정책 fixture입니다. 관측 고객 행이나 모델 성능으로 해석하지 않습니다. |

### 노트북 서사·head(5)

- 일곱 `-situation`의 데이터 상황 표 바로 뒤에 `### 로드 파일의 상위 5행` 표를 넣었습니다. 11.1·11.2·11.3·11.4·11.5·11.6·11.7의 표를 `csv.reader`로 실제 파일 헤더와 앞 5행에 대조해 **7/7 열·문자열 값·순서 일치**를 확인했습니다.
- 일곱 `-structure`는 `CSV → path·열·dtype·결측 gate → 계산`을 명시합니다. 일곱 prompt+harness는 CSV 검증과 관측 행 리터럴 금지를 요청·계약에 포함합니다.
- 일곱 bridge는 두 셀이 같은 CSV의 다른 열을 읽는지, 한쪽만 CSV를 읽는지, 비데이터 정책 fixture를 왜 코드에 남기는지 밝힙니다. 일곱 reading에는 해당 `data_path`, `pd.read_csv`, schema/결측 줄을 실제 `full_solution`과 줄 단위로 일치시켰습니다.

### 실행·계약 검증

승인 환경 `/Users/hobongs/Desktop/SsenbAI/tools/viz/.venv/bin/python`(Python 3.13.3, pandas 3.0.3, NumPy 2.5.1, scikit-learn 1.9.0, XGBoost 3.3.0, matplotlib 3.11.0)에서 lesson 디렉터리를 cwd로 두고 `PYTHONWARNINGS=error`, 별도 `MPLCONFIGDIR`로 14개 변경 `full_solution`을 각각 새 전역에서 실행했습니다.

- stdout 본문=`static_output` 본문=`outputs[type=stream].text`: **14/14 byte equality**입니다.
- 셀 ID·순서·`learning_objective`·기존 `static_output`·typed `outputs[]`: 착수 백업 대비 **14/14 동일**합니다. XGBoost 확률·아티팩트 확률·Brier·slice·gain·best/stop 등 기존 실측 수치가 모두 유지됐습니다.
- `block_split.blocks == slots[].answer`, answer별 `full_solution` 내 출현 횟수 정확히 1회, answer 위치 문서 순서: **14/14 통과**했습니다.
- 이미지 셀의 `full_solution == outputs/src/{cell_id}.py`: **7/7 byte equality**이며 임시 출력 경로로 7개 이미지를 다시 만들었습니다. 모두 1280×640이고 육안으로 기존 판단 의미·축·라벨·상태를 확인했습니다.
- 커밋된 WebP 7개는 데이터와 시각 의미가 바뀌지 않아 착수 백업에서 복원해 **7/7 byte-identical**로 보존했습니다. 기존 SHA-256 7개가 모두 유지됩니다. matplotlib 3.11.0 임시 재생성본은 렌더러 버전 차이로 바이트가 달라 커밋하지 않았습니다.
- `check_prose_citations.py` 미해결 0건, deferral ledger consistent, notebook JSON parse 통과입니다.

### 되돌리지 말 것 — 파일 로딩 계약

- 관측 행·학습 표본은 위 CSV에서 읽고 코드 안 `np.array`·`DataFrame`·rows list로 되돌리지 않습니다. 상대 경로 존재·필수 열 순서·dtype·결측 검사는 계산보다 먼저 둡니다.
- UCI 출처·CC BY 4.0·3,150행·24행 층화 extract 경계와 `source_row`, 원본 결측 0·11.2 단일 `NaN` 주입을 유지합니다.
- gain·bin 경계·threshold·하이퍼파라미터·API 요청·PSI count 같은 비데이터 정책 fixture는 셀별 사유 없이 CSV로 옮기지 않습니다.
- 일곱 situation의 head(5), prompt/harness/structure/bridge/reading 로딩 서사, 14개 셀 ID·학습목표·실측 출력·typed output·block 정답·XGBoost 실행 경계를 함께 보존합니다.


## 2026-08-03 개선 라운드 — 활용 절 재작성 (`ssenbai-refine`)

- 마지막 활용 절 제목의 "심의"(review 기계번역)를 걷어내고 `실전 사례 — ` 접두로 통일했습니다. `curriculum.json` sub_topic·요약, 시각자료 `index.json` title/label, 실습 셀 문면까지 함께 맞췄습니다.
- 본문을 "영어 용어 나열식 체크리스트"에서 **사례 장면 + 인과 서술**로 다시 썼습니다. `어디에 쓰이나요?/TL;DR` 훅 틀은 이 절에 한해 해제하고 상황 서술로 교체했습니다.
- 영어 용어는 처음 나올 때 한국어로 밝히는 규칙을 적용했습니다.
- **개선↔검증 루프에서 baseline 자체의 결함이 다수 드러났습니다** — 자세한 내역은 각 절 항목 참조.
- 회귀 게이트를 `_workspace/refine/ml-review-sections/checks/`에 두었습니다. 다음 저작자는 편집 전후로 실행하세요.

### 이 절에서 확인된 것
- 본문이 시각자료에 없는 `created_at` 필드를 설명하고, 자산 5개의 조작부가 전부 상태 버튼인데 "노드를 선택 / 월 구간을 선택"으로 서술하고 있었습니다.
- **"고정" 진술이 다섯 자산 중 세 곳에서 거짓**이었습니다(canary 트래픽·evidence-chain 버전·delayed-label 잠금). "고정인 것은 값이 아니라 구성"으로 통일했고, **다섯 자산 전수 대조 표를 만들어야 하나가 빠지는 사고를 막았습니다.**
- 게이트에 분량 상한을 두면 내용 오류가 "길다"로 가려집니다. 분량을 게이트에서 빼고 보고 항목으로 옮겼습니다.
- `checks/regress-gradient-boosting-gbdt.py`에 변조 17건과 **잡히지 않는 4계열**을 함께 기록했습니다. 게이트 PASS는 "본문이 그림과 일치한다"가 아니라 "검사된 축 중 위반이 없다"는 뜻입니다.
