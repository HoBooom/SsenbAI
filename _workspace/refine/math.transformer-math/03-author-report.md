# 8.3 저자 보고 — masking과 autoregression

## 산출물

- 스테이징 절: `sections/03-masking-and-autoregression.json`
- 시각자료 후보 인덱스: `03-viz-index-items.json`
- 자체완결 HTML 3개:
  - `visualizations/mask-purpose-compare-states.html`
  - `visualizations/causal-mask-numeric-states.html`
  - `visualizations/teacher-forcing-autoregressive-states.html`
- 재현 소스 4개: 위 3개 진입점과 공용 생성기 `src/masking_v3_common.py`

공유 `concept.json`·`visualizations/index.json`·frontend·notes·QA·다른 절은 수정하지 않았습니다.

## 분량과 구조

- 기존: planned 안내문 1블록, visual 0, code 0.
- 개선: complete flow 20블록, visual 3, deterministic NumPy code 1, collapse 0.
- 주 흐름 글자 수:
  - `body_md + explanation_md` 4,300자
  - caption·formula note/plain/vars까지 포함 4,656자
- 추정 시간:
  - 좁은 집계 `4,300/600 + 3 + 2.5 = 12.67분`
  - 보조 해설 포함 `4,656/600 + 3 + 2.5 = 13.26분`
- 접기 글자 수 0자입니다. padding/causal 구분, $-\infty\to softmax\to0$, teacher forcing과 자기회귀 차이는 모두 주 흐름에 남겼습니다.

## 설계-우선 4항목

### 1. 난점 스캔

1. mask라는 같은 이름 때문에 padding과 causal의 목적을 하나로 섞기 쉽습니다.
2. causal mask의 삼각형 방향을 외우면 행=query·열=key 축이 바뀌는 순간 틀리기 쉽습니다.
3. 왜 점수를 0이 아니라 $-\infty$로 바꾸는지, softmax 전후가 어떻게 연결되는지 숫자가 없으면 받아들이기 어렵습니다.
4. teacher forcing을 미래 정답을 보여 주는 것으로 오해하거나, 병렬 학습과 순차 추론의 차이를 연결하지 못하기 쉽습니다.

### 2. 표현 선택과 근거

- mask 목적 비교: 자유 배치 숫자 격자·설명 상자인 Route A가 목적과 축을 직접 대비하기에 적합합니다.
- causal 계산: 행렬의 칸 변화가 핵심이므로 Route A 숫자 격자를 사용했습니다. 플롯·3D는 축의 의미를 흐립니다.
- 학습/추론: token 행과 단계 흐름이 핵심이므로 Route A 파이프라인을 사용했습니다.

### 3. 스토리보드

1. `padding mask`와 `causal mask` 버튼으로 같은 4×4 격자의 가려지는 모양을 비교합니다.
2. 같은 점수 fixture에서 `① 원점수 → ② 미래에 −∞ → ③ softmax 후 0`을 따라갑니다.
3. 같은 문장을 `① 한 칸 shift → ② causal mask를 유지한 병렬 학습 → ③ 자기 출력을 되먹이는 순차 추론`으로 연결합니다.

### 4. 관찰 뒤의 결정

- 학습자는 회색 칸의 모양만 보고도 padding인지 causal인지와 그 이유를 구분할 수 있습니다.
- 행=query·열=key를 기준으로 $j>i$만 가리는지 판단할 수 있습니다.
- 점수 0은 확률 0이 아니며, softmax 전에 $-\infty$를 더해야 함을 설명할 수 있습니다.
- teacher forcing 중에도 causal mask가 유지되고, 학습 병렬성과 추론 순차성이 모순이 아님을 판단할 수 있습니다.

## 수학·코드 정합

- 고정 점수 fixture:
  `[[2,1,0,-1],[1,2,1,0],[0,1,2,1],[-1,0,1,2]]`.
- 행 $i$=query, 열 $j$=key를 본문·시각자료·코드에서 동일하게 사용했습니다.
- `np.triu(..., k=1)`이 정확히 $j>i$의 6칸을 선택합니다.
- 코드 출력은 실제 실행과 문자열까지 정확히 일치했습니다(`exact=True`).
- code 결과의 미래 weight 6개는 모두 0이고 각 query 행의 합은 1입니다.

## 검증 결과

- backend `validate_concept`: 스테이징 절을 기존 concept의 8.3에 메모리상 교체해 위반 `[]`.
- 생성 재현성: 세 진입점 재실행 전후 HTML SHA-256 동일.
- `tools/viz/.venv/bin/python tools/viz/mathcheck.py ...`: 3/3 PASS.
- `/Users/hobongs/Desktop/SsenbAI/tools/viz/.venv/bin/python tools/viz/mathcheck.py ...`: 3/3 PASS.
- HTML 상태 수/동일 viewBox:
  - 목적 비교 2상태, `0 0 920 430` 1종
  - 숫자 행렬 3상태, `0 0 920 480` 1종
  - 학습/추론 3상태, `0 0 920 450` 1종
- 외부 요청·CDN·`allow-same-origin`·`Math.random`·`Date.now`: 0건.
- 색상 hex는 `:root` 디자인 토큰 선언에만 있고 도형·텍스트는 `var(--viz-*)`를 사용합니다.

## 결함 10유형 자가 점검

1. 그림 주장 거짓: 세 HTML의 fixture와 본문 수치를 직접 대조했습니다.
2. 목록 어긋남: 버튼 2/3/3개와 visual body의 상태 문단 2/3/3개가 같은 라벨·순서입니다.
3. 화면 미노출 문자열: `$j>i$`, 6개 미래 칸, 10개 허용 칸, 4회 추론이 실제 자산에 표시됩니다.
4. 결론 변수 누락: 모든 행렬에 `행=query · 열=key`가 표시되고, padding key 열과 causal 미래 삼각형이 구분됩니다.
5. 좁은 폭 잘림: SVG는 고정 viewBox와 `width:100%;height:auto`, stage overflow 보호를 사용합니다.
6. 같은 문자열 색 충돌: 입력/정답/생성 색을 파랑/주황/파랑 계열로 일관되게 썼고 회색은 mask만 뜻합니다.
7. 무출처 단정: 모델 성능·빈도·최상급에 관한 외부 세계 단정은 없습니다.
8. 순서 주장: 점수→mask→softmax와 shift→병렬학습/순차추론은 계산 의존성이 있는 순서이며 본문에서 이유를 설명합니다.
9. 자산 상호작용: 첫 자산은 목적, 둘째는 숫자 계산, 셋째는 학습/추론 흐름으로 판단 목표가 겹치지 않습니다.
10. 실제 반영: staging JSON·HTML·소스·후보 index를 다시 읽고 상태 수·문자열·mathcheck를 확인했습니다.

## 보호 앵커와 자가신고

- 주 흐름에 `padding mask`, `causal mask`, `$-\infty$`, `softmax`, `teacher forcing`, `shift`가 모두 남아 있습니다.
- 8.2가 넘긴 attention 점수→softmax 계산을 다시 정의하기보다 mask가 삽입되는 위치만 연결했습니다.
- 마지막 문단에서 8.4의 residual·layer norm으로 넘어갑니다.
- 자가신고: 기존 공유 index의 레거시 `causal-mask-states`는 소유 범위 밖이므로 삭제·재바인딩하지 않았습니다. 새 숫자 행렬 자산은 별도 id로 후보 index에만 제출했습니다.
- 자가신고: 시각자료 재현 소스는 stdlib만 사용해 worktree 기본 Python으로 생성됩니다. mathcheck는 SymPy가 있는 두 viz venv에서 모두 통과했습니다.
