# ML 2~10장 「코드로 이해하기」 prompt→harness 재구성 브리프

## 대상 학습자와 이번 목표

- 대상: AI 엔지니어 입문~초중급 성인 학습자입니다.
- 범위: ML 1~10장 가운데 실습이 있는 2~10장 `notebook.json`의 `-prompt` 62개, `-reading` 62개, `-tuning` 17개입니다. 1장은 개념 전용이므로 제외합니다.
- 목표: 실제 사람이 AI에 넣는 짧고 상황별인 프롬프트와, 생성 코드를 통제하는 작업용 하네스 문서를 분리합니다. 회고성 작업 기록은 삭제합니다. 읽는 법과 조정 영역은 서술형 개조식 및 코드 영역으로 재구성합니다.
- 이번 라운드는 markdown 전용입니다. `concept.json`, 시각자료, 코드 셀과 출력은 바꾸지 않습니다.

## 형식 계약

### `-prompt`

1. 제목은 `### 프롬프트`입니다.
2. 바로 아래 같은 문단에서 `<span data-color="primary">**prompt &gt;**</span>` 표식 뒤에 1~4문장의 실제 대화형 요청을 둡니다. Markdown 인용부호 `>`를 앞에 붙이지 않습니다. 표식만 파랑이며 나머지 문면에는 색 span을 쓰지 않습니다.
3. 프롬프트는 `~해줘`, `~로 만들어 줘`, `~이면 좋겠어`, 짧은 명사형 등 실제 사용자 어체입니다. 단순 반말 치환이 아니라 `상황 + 이 절의 핵심 개념 행동`을 담습니다.
4. 이어서 `### 하네스 — <작업명>`과 `markdown` 코드 영역을 둡니다. 기존 프롬프트의 계약·요구·금지를 작업 `.md`의 `상황/계약/요구/금지`로 옮깁니다.
5. 기존 `작업 기록`, `실험 과정`, `후보에 있던 것`, `고른 것과 그 이유`, 날짜형 회고 문서는 전부 삭제합니다.
6. 마지막 `**아래 셀** — …` 리드인은 보존합니다.

### `-reading`

- `### 읽는 법 — …` 아래를 `코드에서 먼저 볼 곳` → `python` fence → 위험 설명 → `출력에서 확인할 값` → `text` fence → 판정 순으로 정리합니다.
- 완전한 코드/출력 줄은 인라인 색상이나 인라인 코드 나열이 아니라 코드 영역에 둡니다.
- 2~5개의 서술형 bullet로 읽으며, 기존 수치·인과·한계는 보존합니다.

### `-tuning`

- 첫 실행이 출발점인 이유 → 실제 파라미터 줄 `python` fence → 기존 실측 3설정 비교표 → `변화/대가/결정`의 서술형 bullet 순서입니다.
- 기존 재현 수치와 선택은 바꾸지 않습니다. 새 실험이나 수치를 만들지 않습니다.

## 절·장 인계

| 장 | slug | prompt/reading/tuning | 다음 장에 넘길 것 |
|---|---|---:|---|
| 2 | `data-contract-eda` | 8/8/1 | grain·schema·결측·중복·분포·label·PII·snapshot 계약 |
| 3 | `splits-baselines-leakage` | 6/6/1 | split 역할·그룹/시간 구조·baseline·leakage·일반화 |
| 4 | `feature-engineering-pipeline` | 7/7/2 | 변환 fit 범위·시간 feature·ColumnTransformer·schema parity |
| 5 | `evaluation-tuning-uncertainty` | 9/9/3 | 비용·threshold·지표·CV·tuning·calibration·release 계약 |
| 6 | `linear-regression` | 7/7/2 | shape·loss·fit·잔차·계수·규제·E2E 계약 |
| 7 | `logistic-regression` | 7/7/2 | logit·loss·경계·threshold·imbalance·calibration·slice |
| 8 | `decision-trees` | 6/6/1 | rule·split·growth·missing/category·importance·policy review |
| 9 | `model-studio` | 6/6/3 | KNN·NB·SVM·kernel·model selection |
| 10 | `bagging-random-forest` | 6/6/2 | bootstrap·variance·feature subsampling·OOB·importance·review |

## 되돌리지 말 것

- 기존 코드 셀의 `id`, `full_solution`, `variants`, `slots`, `block_split`, `static_output`, `outputs` 전부입니다.
- `concept.json.binds_cells` 순서 및 모든 code/markdown id입니다.
- `-reading`의 실제 코드 줄, 실측 출력값, 무엇을 증명하고 무엇을 증명하지 못하는지의 한계입니다.
- `-tuning`의 재현된 세 설정, 표 수치, 최종 결정과 대가입니다.
- `-structure`의 경로와 현재 파일 존재 여부입니다. 새 하네스 파일명은 구조에 없는 경로를 사실처럼 주장하지 않도록 일반적인 `task.md` 이름을 씁니다.
- 데이터 출처·라이선스·분할 극성·seed·비용·임계값·행 수·shape 등 장별 고정 fixture입니다.

## 자가검사와 미해결 항목

- 결함 10유형 전부 재검사하되 특히 ② 목록 버전, ③ 화면에 없는 인용, ⑦ 근거 없는 빈도 주장, ⑩ 적용 사실을 확인합니다.
- `prompt &gt;`는 각 `-prompt`마다 정확히 1개, `### 하네스`도 1개, `작업 기록`은 0개여야 합니다.
- `-reading`마다 `python`/`text` fence가 있어야 하며 fence 안 줄은 같은 절 코드/출력에 실제로 존재해야 합니다.
- 구조 문서와 새 하네스의 파일명을 1:1 정합시키는 것은 이번 라운드의 열린 검사항목입니다. 없는 실제 경로를 새로 주장하지 않습니다.
