# 챕터 11 개선 보고 — Round 2

## 범위와 판정

- 대상: `math.generalization-high-dim` staging 6개 절과 챕터 11 노출 시각자료 16개
- 수정 기준: `critic-r1.md`의 결함 3건만 좁게 교정
- 저자 자체 판정: **3건 모두 해소, 독립 재검증 요청 가능**
- 이번 라운드에서 canonical `concept.json`, frontend mirror, `notes.md`, 레슨 ID·절 ID·시각자료 ref·상태 ID·상태 순서는 수정하지 않았습니다.

## critic-r1 결함 3건 반영표

| 결함 | 반영 내용 | 주 흐름에서의 최종 판본 |
|---|---|---|
| §11.5의 접힌 전제가 log-log 유도를 거짓으로 만듦 | 전체 식 `L(N)≈aN^{-α}+L∞`에서 먼저 바닥항을 빼고 `log(L-L∞)=log a-αlog N`을 얻도록 본문·formula·변수 설명을 함께 교정했습니다. 이어지는 코드가 `L∞=0`인 단순 fixture라서 `np.log(L)`을 쓰며, 실측 바닥항이 0이 아니면 `np.log(L-L_inf)`을 써야 한다는 조건도 접기 밖에 명시했습니다. | collapse를 열지 않아도 합의 로그를 분배하지 않습니다. |
| §11.6 첫·마지막 앵커의 임베딩 검색 보편화 | TL;DR의 네 번째 질문을 `서비스의 과제별 품질`로 바꾸고, 검색 기능을 쓰는 서비스에서만 임베딩 검색 품질이 들어간다고 명시했습니다. 절 도입, 네 번째 질문 제목·본문, 한 줄 정리, 마무리도 같은 조건부 판본으로 맞췄습니다. | 분류·생성처럼 검색을 하지 않는 시스템은 클래스별 오류·생성 안전성 등 실제 과제 지표를 봅니다. |
| 계산 자산의 빈 `mathcheck` 통과 | 기존 `train-val` 외에 계산 fixture를 쓰면서 `diagram/claims:[]`이던 12개 자산을 `numeric`으로 바꾸고 실제 화면·기하 주장을 계산하는 40개 claim을 추가했습니다. 기존 1개를 합쳐 노출 계산형은 13개·41 claims입니다. 순수 도식 3개는 `diagram/claims:[]`을 유지했습니다. | 노출 16개 = `numeric` 13개 + `diagram` 3개. `mathcheck` 17/17 통과. |

## 수치 계약 목록

| 자산 | kind | 검증 claim |
|---|---|---|
| `train-val-epoch-states` | numeric | `best-index` |
| `true-trend-vs-memorize` | numeric | `degree-nine-fit-rmse` |
| `bias-variance-dartboard-states` | numeric | 세 상태의 `bias-radius`, `spread` 6건 |
| `bias-variance-ushape-states` | numeric | `minimum-index`, `minimum-error` |
| `weight-decay-fit-states` | numeric | 벌점 전후 train/val MSE 4건 (`0.013/0.101 → 0.070/0.078`) |
| `layer-norm-activation-states` | numeric | 세 상태의 mean/std 6건 (`spread 1.74/4.83`, `shifted 10.04/2.90`, `normed 0.00/1.00`) |
| `sparsity-1d-2d-3d-states` | numeric | 1D·2D·3D의 점유 칸과 전체 칸 6건 (`6/6`, `9/36`, `11/216`) |
| `cosine-histogram-dims-states` | numeric | d=3/50/1000 표준편차 3건 (`0.573/0.141/0.031`) |
| `close-scores-ranking` | numeric | `top1-top3-gap=0.04` |
| `scaling-law-loglog-states` | numeric | 로그 회귀로 다시 구한 `fitted-alpha` |
| `loglog-slope-triangle` | numeric | `loglog-slope=-0.141952...`(화면 `-0.142`) |
| `compute-budget-balance-states` | numeric | 세 상태의 `N×D=12`와 loss 6건 (`2.12/1.95/1.88`) |
| `loss-pattern-diagnosis-states` | numeric | high-bias 최종 격차, high-variance 검증 최저 인덱스·최종 격차 3건 |
| `reg-vs-norm-purpose` | diagram | 순수 목적 비교 도식, claim 없음 |
| `deploy-checklist-board` | diagram | 순수 관계 도식, claim 없음 |
| `rag-eval-pipeline` | diagram | 수치 fixture가 없는 정의·파이프라인 도식, claim 없음 |

각 numeric 자산은 `<script id="viz-math-js">`의 순수 JS 계산과 `claims[].ref`의 NumPy/SymPy 재유도를 같은 fixture로 교차검증합니다. 화면에 수치가 보이는 claim은 `in_asset` 문자열도 함께 검사합니다.

## 검증 증거

### 구조·실행

- staging JSON: **6/6 parse 성공**
- 코드 셀 직접 실행: **6/6 `static_output` 문자 단위 일치**
- 생성기 문법: `python3 -m py_compile .../build-visible-html.py` 성공
- diff 위생: `git diff --check` 성공
- 상태 구조: 노출 **16 assets / 32 states**, 모든 다상태 자산의 SVG `viewBox` 공통

### 수학·재현성

실행 명령:

```bash
MPLCONFIGDIR=/private/tmp/ssenbai-mpl \
  /private/tmp/ssenbai-viz-venv/bin/python \
  tools/viz/mathcheck.py --legacy-ok \
  _workspace/content/math/generalization-high-dim/visualizations
```

결과: **17/17 통과, exit 0**. 노출 16개와 기존 hidden interactive 1개를 모두 검사했습니다.

공통 생성기 실행 전후에 hidden 기존 자산을 제외한 HTML 16개의 SHA-256을 비교했습니다.

- 생성기 재실행: `generated 16 visible HTML assets`
- 결과: **16/16 byte-identical**
- fixture·자산 ID·상태 ID·상태 순서 변경 없음

### 360px 실제 상태 전환

로컬에서 노출 HTML 16개를 viewport `360×700`로 열고, 상태 버튼을 실제로 눌러 총 32개 상태를 검사했습니다.

- `documentElement.clientWidth`: 전 상태 360px
- 문서/body/stage 가로 overflow: **0건**
- 활성 `.frame.on`: 전환 후 항상 1개
- 활성 버튼 `aria-pressed="true"`: 전환 후 항상 1개이며 기대 상태 ID와 일치
- SVG `role="img"`와 `aria-label`: **32/32 존재**
- 상태 전환 stage 높이 차이: 자산별 **0px**(허용 0.5px)
- stage 높이 범위: **165.19–332.00px**
- 브라우저 console error: **0건**

검증 뒤 임시 viewport override를 reset하고 브라우저 탭을 정리했으며, localhost 서버도 종료했습니다.

## 보존 확인

- §11.4의 `[0,1]^d` 부피 `1`, 칸 수 `6^d`, 상대 거리 대비 교정을 유지했습니다.
- §11.5 두 상태의 공통 viewBox와 무점프 전환을 유지했습니다.
- §11.6 중앙 다섯 근거, 고정 순서 없음, RAG의 `recall@k=r/R`, `precision@k=r/k`, hit@1·MRR 분리를 유지했습니다.
- 숨김 frames 3건과 기존 hidden interactive 1건을 삭제하거나 재등록하지 않았습니다.

## 남은 사항

- 산출물은 staging 개선본입니다. canonical 병합, frontend mirror 갱신, 발행 상태 변경은 이번 권한 범위 밖이므로 수행하지 않았습니다.
- 독립 `refinement-critic`의 Round 2 재검증과 사람 검수는 별도 단계입니다.
