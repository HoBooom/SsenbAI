# §6 `ai-link-embeddings` 개선 자기보고 — R2

## 이전 지적 해소 표

| R1 critic 지적 | 원인 | R2 반영 | 검증 |
|---|---|---|---|
| 학습자 index가 구판 `words/subtract/add`를 연결함 | 새 `words`와 구판 `subtract/add`가 한 상태열에 섞임 | `embedding-analogy` 항목의 source와 states를 새 판본으로 국소 교체 | index가 `words/gender/analogy` 세 상태와 새 webp만 연결함 |
| 본문 상태 라벨과 버튼 라벨 불일치 | 본문은 `[의미 방향]/[유추 결과]`, index는 `[− man]/[+ woman → queen]` | 버튼 라벨을 `낱말 지도/의미 방향/유추 결과`로 결속 | staging visual의 세 괄호 라벨과 index label 문자 일치 |
| 마지막 화면은 거리 0, code는 거리 0.022 | 마지막 버튼이 구판 `add.webp`를 가리킴 | 마지막 상태를 새 `analogy.webp`에 연결 | 실제 화면 `|result - queen| = 0.022`, code/static `0.022` 일치 |
| source 메타가 구판 생성기를 가리킴 | `src/ch1-vectors.py` 잔존 | `src/embedding-analogy.py`로 교체 | source 존재·실행 결과 `[0.98,0.97]`, 거리 `0.0224` 확인 |

critic이 “잘 된 점”으로 판정한 다음 항목은 모두 보호했습니다.

- §1~§5를 재강의하지 않고 단일 임베딩 검색의 역할로 결합한 구조
- 의미의 지도 비유 하나와 위치=의미·가까움=닮음의 수학적 착지
- 2D 설명용 fixture이며 실제 학습 임베딩의 보편 법칙이 아니라는 정직성
- `[0.98,0.97]`, queen `0.022`, apple `0.975`, 최근접 `queen` 판본
- 거리와 코사인의 기준 차이, 벡터 DB의 저장 역할, ANN의 후보 축소와 속도-정확도 절충
- $(N,d)$·$(d,)$ shape 계약과 다음 장 행렬곱·전치 연결

## R2 실제 diff

### staging 본문

- `_workspace/refine/math-data-representation/sections/06-ai-link-embeddings.json`은 R1에서 변경하지 않았습니다.
- 이유: critic은 산문 흐름·수학·fixture·하류 연결을 모두 통과시켰고, 실패 원인은 index가 실제로 연결하는 상태열 하나였습니다.
- 블록 구성은 18개(`text` 15, `visual` 1, `formula` 1, `code` 1), collapse 0개로 R1과 같습니다.
- 공백 제외 노출 산문 3,017자, visual 1개로 예상 시간은 `3017/600+1 = 약 6.0분`입니다.

### index의 허가된 국소 변경

`visualizations/index.json`에서 `id="embedding-analogy"`인 항목 하나만 수정했습니다.

- source: `src/ch1-vectors.py` → `src/embedding-analogy.py`
- state 1: `words / 낱말 지도 / words.webp` 유지, alt를 새 다섯 좌표 판본으로 교체
- state 2: `subtract / − man (남자 빼기) / subtract.webp` → `gender / 의미 방향 / gender.webp`
- state 3: `add / + woman → queen / add.webp` → `analogy / 유추 결과 / analogy.webp`
- 세 alt를 새 화면의 판단 변수와 맞춰 갱신했습니다.
- `title`, `type`, `bound_section`, `default_state`, `aspect_ratio`, `renderer`는 바꾸지 않았습니다.
- 다른 index 항목과 파일 포매팅은 수정하지 않았습니다.

### 자산·source

- R1에서 생성한 `words.webp`, `gender.webp`, `analogy.webp`와 `src/embedding-analogy.py`를 그대로 보호했습니다.
- R2에서는 자산 바이너리와 source를 다시 수정하지 않았습니다.
- 구판 `subtract.webp`, `add.webp`는 삭제하지 않았지만 index에서 더 이상 참조하지 않습니다.

## index 불변식

R2 직전 항목을 새 항목으로 일대일 치환했으므로 전후 구조는 다음과 같습니다.

| 검사 | R2 전 | R2 후 |
|---|---:|---:|
| 전체 item 수 | 13 | 13 |
| `animation` | 1 | 1 |
| `frames` | 9 | 9 |
| `interactive` | 3 | 3 |
| `embedding-analogy` 항목 수 | 1 | 1 |
| 전체 ID 고유성 | PASS | PASS |

추가 검사:

- index JSON parse: PASS
- `embedding-analogy.frames.default_state=words`가 states 안에 존재: PASS
- source 경로 존재: PASS
- 세 frame 경로 존재: PASS
- 세 state ID 고유성: PASS
- staging `visual.viz=embedding-analogy`가 index에 정확히 1개 존재: PASS

## 그림↔코드 fixture 재검산

공유 좌표:

- `king=(0.99,0.02)`
- `man=(0.02,0.03)`
- `woman=(0.01,0.98)`
- `queen=(0.97,0.95)`
- `apple=(0.10,0.55)`

독립 계산:

- `king-man+woman=(0.98,0.97)`
- queen 거리: $\sqrt{(0.98-0.97)^2+(0.97-0.95)^2}=0.0223606\ldots\to0.022$
- apple 거리: $\sqrt{(0.98-0.10)^2+(0.97-0.55)^2}=0.9750897\ldots\to0.975$
- 따라서 두 후보 중 최근접은 queen입니다.

실제 staging code 출력:

```text
king - man + woman = [0.98 0.97]
queen  까지 거리: 0.022
apple  까지 거리: 0.975
가장 가까운 단어: queen
```

- code 실제 출력과 `static_output`: 바이트 일치 PASS
- `src/embedding-analogy.py` 실행 결과: `[0.98,0.97]`, queen 거리 `0.0224` PASS
- `analogy.webp` 화면 문자열: `|result - queen| = 0.022` PASS
- 본문 상태 라벨과 index: `[낱말 지도]/[의미 방향]/[유추 결과]` PASS
- source→index→webp→본문→code/static이 한 fixture로 결속됐습니다.

## 접힘 통독과 하류 보호

- collapse는 0개이므로 접힌 경로와 전체 통독 경로가 같습니다.
- 임베딩 정의 → 다섯 개념의 검색 파이프라인 → 관계 방향 fixture → 최근접 수식·코드 → 벡터 DB·ANN → 다음 장 행렬곱의 흐름을 유지했습니다.
- 다음 장이 회수하는 $(N,d)$ 문서 행렬과 “많은 벡터를 행렬로 쌓아 한꺼번에 변환” 연결은 변하지 않았습니다.
- 삭제·변경된 R1 산문이 없으므로 하류 인용 단절도 새로 생기지 않았습니다.

## 결함 10유형 R2 재점검

1. **본문 주장↔화면:** 새 index가 새 세 프레임만 연결하며 본문 좌표·거리와 일치합니다.
2. **목록 판본:** 본문·index·source는 `words/gender/analogy` 한 판본입니다.
3. **화면 문자열:** 마지막 화면과 code가 모두 거리 `0.022`를 보입니다.
4. **결론 변수:** 결과점·queen점·거리 `0.022`가 마지막 화면에 함께 있습니다.
5. **잘림:** 원본 해상도 열람에서 세 프레임의 핵심 점·화살표·거리 라벨이 프레임 안에 있습니다.
6. **색 의미:** 검정 단어점, 파랑 의미 이동·result, 연한 파랑 비교 이동이 상태 간 유지됩니다.
7. **무출처 단정:** R1에서 제한한 적용 범위와 fixture 정직성을 그대로 유지했습니다.
8. **순서 근거:** 후보 경계→벡터화→shape→비교→선택의 계산 의존성을 유지했습니다.
9. **상태 쌍:** `words-gender`, `words-analogy`, `gender-analogy` 세 쌍 모두 같은 좌표를 사용합니다.
10. **실제 반영:** index parse·경로 존재·버튼 라벨·source·webp·code/static을 다시 확인했습니다.

## 재검증

- staging JSON parse: PASS
- index JSON parse: PASS
- formula 및 R1 보호 내용 불변: PASS
- code/static byte match: PASS
- fixture 독립 재계산: PASS
- index item/type/ID 불변식: PASS
- source와 세 frame 경로: PASS
- `git diff --check`: PASS

## 자가신고

- 구판 `subtract.webp`, `add.webp`는 디스크에 남아 있지만 index에서 참조하지 않아 학습자 상태열에는 노출되지 않습니다. 삭제는 요청 범위가 아니어서 보존했습니다.
- `embedding-analogy`는 레거시 frames 형식입니다. critic이 확인했듯 형식 자체는 이번 FAIL 사유가 아니며, R2는 실제 상태 메타와 파일 판본의 불일치를 해소했습니다.
- 원본 `concept.json`에는 여전히 stale code/static이 있습니다. 공유 concept 수정 권한이 없어 staging에만 최신 보호 판본이 있으며, 통합할 때 code와 static output을 함께 반영해야 합니다.
- index에는 §1의 동시 변경이 이미 존재합니다. R2는 그 변경을 건드리지 않고 `embedding-analogy` 객체 내부만 국소 수정했습니다.
