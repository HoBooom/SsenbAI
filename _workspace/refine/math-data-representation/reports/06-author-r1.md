# §6 `ai-link-embeddings` 개선 자기보고 — R1

## 범위와 정본 충돌 처리

- 원본: `_workspace/content/math/data-representation/concept.json`의 `ai-link-embeddings` 객체 하나
- staging: `_workspace/refine/math-data-representation/sections/06-ai-link-embeddings.json`
- 시각 생성물: `visualizations/frames/embedding-analogy/words.webp`, `gender.webp`, `analogy.webp`
- `id`, `title`, `body.katex`, `body.citations`는 원본과 같습니다.
- formula의 `katex`·`vars`·`note`·`plain`은 바이트 동일합니다.

원본 `concept.json`의 code/static output은 현재 notes·QA·전용 시각 소스와 충돌했습니다.

- 원본 잔존 판본: `(3,1)` 계열 좌표, 결과 `[3,3]`, queen 거리 `0.000`, apple 거리 `2.571`
- 최신 notes·QA·이번 보호 지시·`src/embedding-analogy.py`: 결과 `[0.98,0.97]`, queen 거리 `0.022`, apple 거리 `0.975`

최신 사용자 지시가 원본 잔존물보다 우선하므로 staging의 code/static output을 `0.022/0.975` 판본으로 결속했습니다. code는 실제 실행 결과와 static output이 바이트 동일합니다. 이 변경은 임의 fixture 교체가 아니라 notes의 “§6 code와 그림 100% 공유” 계약과 QA가 이미 검증한 판본을 복구한 것입니다.

보호한 수학·하류 앵커:

- 의미의 지도 비유 하나: 위치=의미, 가까움=닮음이라는 1:1 대응과 벡터 좌표·거리/코사인 착지
- 집합 $D$의 후보 경계
- 벡터·행렬·텐서라는 숫자 그릇
- $(N,d)$와 $(d,)$의 shape 계산 계약
- norm/거리 최근접과 코사인 방향 유사도의 역할 구분
- `king-man+woman` 2D fixture, 결과 `[0.98,0.97]`, 거리 `0.022/0.975`, 최근접 `queen`
- 학습된 실제 임베딩이 아니라 설명용 fixture라는 정직성
- 벡터 데이터베이스·ANN 연결
- 다음 장의 행렬곱·전치 연결

## 실제 diff

원본과 staging을 기계적으로 대조한 결과:

- 원본: 18블록 — `text` 15, `visual` 1, `formula` 1, `code` 1
- 개선본: 18블록 — `text` 15, `visual` 1, `formula` 1, `code` 1

### 지운 것

- 내용 없이 화면만 늘리던 `<br> → --- → <br>` 전용 text 블록 4개를 삭제했습니다.
- 집합·텐서·shape·거리·코사인을 마지막에 다시 한 번 나열하던 중복 요약을 한 파이프라인 설명으로 통합했습니다.
- “모든 것이 하나로 환원”, “검색 엔진의 심장”, “수백만~수십억”, “완전히 똑같다”처럼 범위·규모·동일성을 과장하던 표현을 삭제했습니다.
- 벡터 덧셈·뺄셈을 2절에서 배웠다고 잘못 회수하던 참조를 제거했습니다.
- 실제 임베딩에서 `king-man+woman=queen`이 정확히 성립하는 것처럼 읽히던 서술을 삭제했습니다.

### 접은 것

- collapse는 0개입니다.
- 이 절은 장 전체의 결합 경로를 보여 주는 종합편이므로, 다섯 앵커·fixture 검산·ANN 연결을 접으면 통독이 끊깁니다.
- 엄밀 증명이나 두 번째 사례가 없어 선택 보충을 새로 만들지 않았습니다.

### 추가·강화한 것

- 앞의 다섯 절을 재강의하지 않고 임베딩 검색 한 번에서 맡는 역할로 묶었습니다.
  1. $D$가 후보 경계를 정합니다.
  2. 벡터·행렬·텐서가 숫자를 담습니다.
  3. shape이 비교 가능성을 보장합니다.
  4. norm/거리 또는 코사인이 닮음을 계산합니다.
  5. 거리 최솟값 또는 코사인 최댓값의 후보를 고릅니다.
- 거리와 코사인을 같은 “가까움”으로 뭉개지 않고 크기 차이를 포함한 거리와 방향 유사도의 선택으로 구분했습니다.
- 2D fixture임을 그림 앞·code 주석·code 해설에서 명시해 실제 학습 임베딩과 혼동하지 않게 했습니다.
- 벡터 DB의 저장 역할과 ANN의 후보 축소 역할을 분리하고, ANN의 속도-정확도 절충을 한 문장으로 설명했습니다.
- 다음 장이 시작하는 “많은 벡터를 행렬로 쌓아 한꺼번에 변환” 문제로 자연스럽게 연결했습니다.

## 시각자료 개선과 대조

### 난점 스캔

1. 임베딩을 단순한 수제 좌표 배정으로 오해할 수 있습니다.
2. 위치의 가까움과 이동 방향의 의미 관계를 같은 주장으로 섞을 수 있습니다.
3. 그림·코드 fixture가 다르면 `0.022`라는 최근접 결론을 화면에서 검산할 수 없습니다.
4. 다섯 개념이 실제 검색에서 어느 순서와 역할로 결합되는지 놓칠 수 있습니다.

### 전용 source로 재생성

- 기존 배치 webp는 `src/ch1-vectors.py`의 오래된 `(3,1)` 좌표, 정확 일치 거리 0 판본이었습니다.
- notes·QA·보호 지시와 일치하는 `src/embedding-analogy.py`를 확인했습니다. 이 source는 code와 같은 좌표 및 결과 `[0.98,0.97]`, queen 거리 `0.0224`를 사용합니다.
- 시스템 Python에 matplotlib이 없어 첫 실행은 실패했습니다. 임시 경로 `/tmp/ssenbai-mpl`에 렌더 의존성을 설치한 뒤 전용 source를 실행해 세 프레임을 재생성했습니다.
- 생성 결과:
  - `words.webp`: 574×574
  - `gender.webp`: 630×574
  - `analogy.webp`: 619×574
- 세 프레임을 직접 열었습니다. 낱말 좌표, `man→woman`과 `king→queen` 방향, `king-man+woman` 결과 원, 화면의 `|result - queen| = 0.022`가 source·code와 일치하며 핵심 라벨 잘림은 없습니다.

### index 변경 제안 — 공유 파일에는 미반영

현재 index의 `embedding-analogy`는 오래된 `src/ch1-vectors.py`와 `[낱말 지도] / [− man (남자 빼기)] / [+ woman → queen]` 상태를 가리킵니다. 새 프레임·staging visual 해설과 결속하려면 해당 엔트리만 다음처럼 바꿔야 합니다.

- `frames.source`: `src/embedding-analogy.py`
- `default_state`: `words`
- states:
  - `words` / label `낱말 지도` / `frames/embedding-analogy/words.webp`
  - `gender` / label `의미 방향` / `frames/embedding-analogy/gender.webp`
  - `analogy` / label `유추 결과` / `frames/embedding-analogy/analogy.webp`
- alt에는 각각 다섯 좌표의 의미 지도, 두 관계 이동의 유사 방향, 결과 `(0.98,0.97)`과 queen 거리 `0.022`를 기록해야 합니다.

공유 index는 다른 절의 동시 변경이 존재하고 이번 소유 범위에서 금지되어 수정하지 않았습니다. 기존 `subtract.webp`, `add.webp`는 삭제하지 않았으며, index 교체 뒤에는 미참조 레거시 프레임이 됩니다.

## 분량

- before: 공용 브리프 기준 주 흐름 3,030자, 접기 0자, visual 1개 → 약 6.0분
- after: 공백 제외 노출 산문(`body_md`·formula note/plain·code explanation) 3,017자, 접기 0자, visual 1개 → `3017/600 + 1 = 약 6.0분`
- concept code는 실습 셀이 아니므로 실습 셀 0개입니다.
- 분량은 거의 같지만, 반복 요약을 줄이고 그 자리에 다섯 앵커의 파이프라인 역할·fixture 정직성·ANN 판단을 넣었습니다.

## 접힘 통독

- collapse가 없으므로 접힌 상태와 전체 통독 경로가 같습니다.
- 임베딩 정의 → 다섯 개념의 검색 파이프라인 → 이동 방향 fixture → 최근접 수식 → code 검산 → 벡터 DB·ANN → 다음 장 행렬곱으로 도달합니다.
- 접힌 내용에 의존하는 핵심 개념이나 하류 앵커는 없습니다.

## 하류 인용 보호

- 다음 장 첫 절은 많은 데이터를 행렬로 쌓아 한꺼번에 변환하는 행렬곱을 도입합니다. 개선본은 임베딩 벡터를 $(N,d)$ 행렬로 쌓는 장면을 세우고 “한꺼번에 변환”이라는 다음 질문을 넘겼습니다.
- 다음 장의 임베딩 테이블·shape 설명이 전제할 벡터, 행렬, 축 길이 개념을 새로 재강의하지 않고 정확히 회수했습니다.
- `king-man+woman`을 보편 법칙으로 만들지 않아 이후 학습된 표현과 선형 연산을 다룰 때 잘못된 보장을 남기지 않습니다.

## 결함 10유형 자가점검

1. **본문 주장↔그림:** 새 webp 3개를 열어 좌표·이동 방향·결과·거리 `0.022`를 확인했습니다.
2. **목록 판본:** staging·source·새 프레임은 `words/gender/analogy` 판본으로 일치합니다. 공유 index는 아직 오래된 판본이라 교체안을 명시했습니다.
3. **화면 문자열:** `gender`, `royalty`, 단어 5개, `king - man + woman`, `|result - queen| = 0.022`를 실제 프레임에서 확인했습니다.
4. **결론 변수:** 결과점과 queen 점, 두 점의 거리 `0.022`가 analogy 화면에 함께 노출됩니다.
5. **잘림:** 세 프레임을 원본 해상도로 열었고 핵심 점·화살표·거리 라벨이 프레임 안에 있습니다.
6. **색 의미:** 검정은 단어 점, 파랑은 의미 이동·result, 연한 파랑 점선은 비교 이동으로 세 상태에서 유지됩니다.
7. **무출처 단정:** 노출 산문에서 `대개·보통·상당수·흔히·자주·대부분·거의 모든·종종·절반` 검색 결과 0건입니다.
8. **순서 주장:** $D$ 확정→벡터화→shape 확인→비교→선택은 각 계산의 입력 의존성으로 근거를 댔습니다. ANN 흐름도 저장된 동일-shape 벡터가 있어야 후보 탐색이 가능하다는 의존성을 따릅니다.
9. **자산 간 상호작용:** 세 상태는 같은 좌표를 유지하며 지도→관계 방향→유추 결과로 정보를 누적합니다. code도 동일 fixture입니다.
10. **실제 반영:** staging 재읽기, 보호 메타/formula assert, code 실행, source 실행, webp 열람, index 대조를 완료했습니다.

## 재검증

- staging JSON parse: PASS
- `id/title/katex/citations` 및 formula 동일성: PASS
- 최신 보호 fixture code 실제 실행과 static output: PASS (`[0.98 0.97]`, `0.022`, `0.975`, `queen`)
- actual 새 webp 3개 열람: PASS
- source 실행 계산: PASS (`queen` 거리 `0.0224` → 화면·출력 3자리 `0.022`)
- `git diff --check`: PASS
- 공유 concept/index/notes 및 다른 절: 수정하지 않음

## 자가신고 — 남은 약점

- 공유 index가 아직 오래된 `subtract/add` 판본을 가리켜, index 교체 전에는 새 `gender/analogy` 프레임이 학습자 화면에 연결되지 않습니다. 통합 시 위 변경 제안 반영이 필수입니다.
- `words.webp`는 새 fixture로 교체되었지만 현재 index의 뒤 두 상태는 오래된 fixture라, 통합 전 현재 자산 묶음은 혼합 판본입니다. 이는 index를 동시에 바꾸지 못한 권한 경계의 결과입니다.
- 원본 `concept.json`의 code/static output은 stale 판본입니다. staging 통합 시 code와 static output을 함께 교체해야 하며 한쪽만 반영하면 그림·출력 정합이 다시 깨집니다.
- 두 자산은 동결 레거시인 `frames` 형식입니다. 이번에는 정본으로 지정된 기존 Matplotlib source를 사용해 정합을 복구했지만, 신규 시각 표준으로 이관할 때는 토큰화 SVG 또는 자체완결 HTML 계약을 다시 세워야 합니다.
