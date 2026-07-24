# numpy와 텐서 감각 — 저작 노트

## 2026-07-19 5장 개념 본문 저작

### 장 전체 설계 — 수학 트랙 역할 분담(트랙 표준 §2)

이 장의 최상위 제약은 **규칙 재설명 금지**다. shape·axis의 정의, 브로드캐스팅 규칙의 근거,
배열 연산이 반복문보다 빠른 이유, 부동소수점 정밀도는 전부 수학 트랙 1~2장 소유이므로
본문에서 다시 강의하지 않고 참조로 넘겼다. 참조를 건 지점은 네 곳이다.

| 위치 | 넘긴 내용 | 참조 문구 |
|---|---|---|
| 1절 float32 코드 해설 | 정밀도를 줄였을 때 오차가 문제되는 계산 | "수학 트랙 2장의 부동소수점 절에서 다룹니다" |
| 2절 첫 소제목 | 축·shape의 정의 | "수학 트랙 1장(데이터 표현)에서 다룹니다" |
| 4절 훅 직후 독립 블록 | 브로드캐스팅 규칙의 이유(오른쪽부터 정렬, 크기 1 확장) | "수학 트랙 2장의 선형대수·수치 레슨이 다룹니다. 이 절에서는 규칙을 다시 설명하지 않습니다" |
| 5절 훅 직후 독립 블록 | 배열 연산이 빠른 이유(연속 메모리·병렬) | "수학 트랙 2장의 텐서·GPU 절에서 다룹니다" |

6절 브로드캐스팅 에러 해설에서도 "오른쪽 끝부터 맞춘다"는 사실을 한 줄로만 쓰고
"(그 규칙 자체는 수학 트랙 2장 소관입니다)"로 닫았다 — 진단에 필요한 최소 언급이다.

대신 이 장의 렌즈는 **조작 · 실수 패턴 · 디버깅** 셋으로 통일했고, 여섯 절이 하나의 서사를 이룬다.
그릇 고르기(dtype) → 축 고르기(axis) → 조각 꺼내기(view/copy) → 축 어긋남(브로드캐스팅) →
반복문 걷어내기(벡터화) → 실패했을 때 읽기(shape 에러). 앞 절의 실수 패턴이 다음 절의 진단
재료가 되도록 배치했다(2절 `keepdims` → 4절 `(n,1)` 혼입 사고, 4절 `assert a.shape == b.shape`
→ 6절 `assert W.shape == (10, 3)`).

### 섹션별 콘텐츠 축(①개념 ②AI 연결 ③표기 차이 ④코드 ⑤실무) 적용

- **arrays-and-dtype** — ① ndarray/dtype 정의, ② 파이프라인 단계별 dtype 관례(uint8→float32→int64),
  ③ 적용(수학의 "실수"와 코드의 `float32`/`float64`가 다른 개념이라는 점을 float32 소제목에서),
  ④ 4블록(생성·잘림·오버플로·메모리), ⑤ 전처리 경계의 `assert` + AI 요청 짝.
- **shape-and-axis** — ① shape·axis·keepdims, ② 배치 손실/특성별 표준화, ③ **생략**(수학 표기와
  코드 표기의 차이가 아니라 코드 인자 해석이 주제 — 대신 `axis=k`를 "k번째 축을 지운다"로 읽는
  코드 관용구를 축 ③ 자리에 두었다), ④ 3블록, ⑤ shape assert·축 이름 규칙.
- **indexing-and-slicing** — ① 인덱싱 4형태, ② 학습/검증 분할·클래스 필터·클리핑, ③ **생략**
  (수학 표기 대응이 없는 순수 조작 절 — notes 기록으로 갈음), ④ 3블록, ⑤ `.copy()` 습관·
  함수 인자 제자리 수정 금지·읽기 전용이면 view가 이득.
- **broadcasting-in-practice** — ① **의도적으로 축소**(규칙은 수학 트랙), ② 손실 계산·배치 정규화·
  어텐션 마스크, ③ 생략, ④ 4블록(정상·사고·진단·assert), ⑤ 실수 패턴 3종 + `np.broadcast_shapes`.
- **vectorization** — ① 벡터화의 정의를 "속도 기법이 아니라 표현 방식"으로, ② 학습 코드 내부가
  전부 벡터화라는 점, ③ **적용**(수학의 $\sum$ 표기 ↔ 코드의 배열 한 줄이라는 대응을 "반복문이
  명시하던 `for`를 numpy가 대신 돈다"로 서술 — 수식 없이), ④ 3블록, ⑤ 표준화 관용구 +
  벡터화가 손해인 4가지 경우.
- **debugging-shape-errors** — ① 에러 메시지의 3정보 구조, ② 학습 스크립트 첫 배치 실패,
  ③ 생략, ④ 4블록(matmul 에러·브로드캐스팅 에러·진단·reshape vs transpose), ⑤ 4단계 절차 +
  AI 수정 검증.

`formula` 블록은 전 절 0개(트랙 표준 §3 기본값). `katex`는 6절 전부 `false` —
`$...$`를 쓴 섹션이 없다.

### code 블록 static_output 검증

- 검증 인터프리터: `tools/viz/.venv/bin/python` (Python 3.13.3 / numpy 2.5.1).
- 검증 방법: `concept.json`의 모든 `code` 블록을 각각 임시 `.py`로 떨어뜨려 실행하고
  stdout+stderr를 `static_output`과 **문자 단위 비교**하는 스크립트를 돌렸다.
  traceback 블록은 `static_output`에 등장하는 파일명(`train.py`·`evaluate.py`·`metrics.py`)으로
  저장해 프레임의 파일명까지 일치시켰다.
- 결과: **code 블록 21개 전부 PASS(불일치 0)**.
  - 1절 4개 / 2절 3개 / 3절 3개 / 4절 4개 / 5절 3개 / 6절 4개.
- 난수는 전부 시드 고정(`np.random.default_rng(0)`, `default_rng(7)`), 데이터는 코드 안에서
  생성하는 소형 예제(최대 3×4 격자, 벡터화 절만 100,000개 1차원). 외부 파일·네트워크 없음.

**traceback 경로 일반화(§4 — 실측 일치 원칙의 유일한 예외, 3건):**

| 블록 | 실측 경로 | 게재 경로 |
|---|---|---|
| 4절 `assert` 실패 | `{scratchpad}/metrics.py` | `/home/user/project/metrics.py` |
| 6절 matmul 에러 | `{scratchpad}/train.py` | `/home/user/project/train.py` |
| 6절 브로드캐스팅 에러 | `{scratchpad}/evaluate.py` | `/home/user/project/evaluate.py` |

경로 외에는 손대지 않았다. 행 번호·앵커(`~~~^^^`)·메시지 본문·프레임 순서 전부 실측 그대로다.
버전 의존 출력 기록:

- 세 traceback 모두 앵커 줄이 찍혔다(Python 3.11+ 동작). 4절 `assert` 블록의 앵커는
  `^^^^^^^^^^^^^^^^^^`(캐럿만) 형태인데, 이는 `assert` 조건식 전체가 문제 표현식이기 때문이며
  누락이 아니다(§4 "줄 전체를 덮으면 앵커 형태가 달라진다" 조항).
- 6절 브로드캐스팅 에러의 마지막 줄은 **`(32,) ` 뒤에 공백 한 칸**으로 끝난다(numpy가 붙이는 것).
  실측 그대로 두었으므로 검수 시 trailing space를 결함으로 오판하지 말 것.
- matmul 에러 메시지 문구(`gufunc signature (n?,k),(k,m?)->(n?,m?)`)는 numpy 2.x 표현이다.

**환경 의존 출력 처리(§4):** 5절 "시간은 이렇게 재 봅니다"는 `%%timeit` 출력이 머신마다
달라지므로 **code 블록으로 만들지 않고** text 블록 안의 fenced code(예시 표기)로 넣었고,
"출력은 대략 이런 모양으로 나옵니다(숫자는 환경마다 다릅니다)"로 예시임을 명시했다.
숫자는 일반적인 규모로 적되 본문 판단은 "절대 시간이 아니라 비율을 본다"로 유도했다.

### AI 협업 대화 예시(§5)

두 절에 배치했다(1절 dtype 계약, 6절 shape 수정 검증). 3절·5절에는 넣지 않았다 —
AI 요청 장면이 매 절에 반복되면 밀도가 떨어져, 사고가 가장 잘 나는 두 지점에만 두었다.

- 요청/응답/해설을 **각각 독립 text 블록**으로 분리했다(§5 2026-07-19 조항).
- 나쁜 요청 → 좋은 요청을 **짝으로** 제시하고 무엇이 추가됐는지 해설 블록에서 명시했다
  (1절: 입력 상태·출력 계약·검증 기준 / 6절: 축의 의미·이미 확인한 사실·수정 방향 제약).
- **의도적 오류 해소(§5 필수)**: 6절 AI 응답 예시의 `W = W.reshape(X.shape[1], -1)`은
  일부러 넣은 잘못된 제안이다. 바로 다음 해설 블록 첫 문장에서
  "이 제안은 **의도적으로 잘못된 예시입니다 — 그대로 쓰면 안 됩니다**"로 정체를 밝히고
  세 가지 이유(15가 10으로 나누어떨어지지 않음 / 가중치 재배열은 층의 의미 파괴 /
  진짜 원인 미해결)를 짚었다. 학습자가 이 코드를 정답으로 기억할 여지를 남기지 않았다.
- 특정 제품명·UI 언급 없음("AI 코딩 도구"로 일반화).

### 시각자료 — 난점 스캔 → 표현 선택 → 상태 구성

난점 스캔 결과 **4개 지점**을 골랐다. 1절·5절은 0개다(사유는 아래).

| # | 절 | 난점(학습자가 막히는 지점) | 표현 선택 근거 | 상태 |
|---|---|---|---|---|
| 1 | shape-and-axis | `axis=0`을 "행 방향"으로 읽어 결과가 `(3,)`일 거라 기대. 숫자 출력만으로는 왜 `(4,)`인지 안 보인다 | 트랙 표준 §6 "shape·브로드캐스팅 → 배열 블록 대비". 실제 값이 든 격자에서 **접히는 방향**을 화살표+결과 배열로 | 3 |
| 2 | indexing-and-slicing | `0:2`와 `[0, 2]`가 화면상 한 글자 차이인데 원본 반영 여부가 정반대 | 같은 대입의 파급을 원본/조각 두 격자로 대비. 화살표 방향(양방향 vs 단방향)이 view/copy를 표현 | 2 |
| 3 | broadcasting-in-practice | `(3,)`와 `(3,1)`은 출력 숫자가 같아 보이는데 결과가 3개 vs 9개. 에러가 없어 사고를 눈치채기 어렵다 | 같은 뺄셈을 두 모양으로 나란히 계산 — 결과 격자 **크기 차이**가 곧 학습 포인트 | 2 |
| 4 | debugging-shape-errors | `operand 1`·`core dimension 0`·`gufunc signature`가 낯설어 어느 배열의 어느 축인지 못 짚는다 | 트랙 표준 §6 "traceback 읽기 → 고정폭 텍스트 프레임 + 읽기 순서를 상태로 분해" | 3 |

**visual 0개 절과 사유:**

- **arrays-and-dtype** — 난점이 "잘린 값"과 "되돌아간 값"인데, 이는 `[2 2 3]`·`[ 4 54]`라는
  **출력 자체가 이미 가장 선명한 증거**다. 격자로 다시 그리면 코드 출력의 중복이 된다.
- **vectorization** — 난점이 속도이고, 속도는 환경 의존이라 프레임에 수치를 박으면 실측 결속이
  깨진다. 구조(반복문 → 배열 한 줄)는 코드 두 블록의 대비로 충분하다.
  "왜 빠른가"의 하드웨어 다이어그램은 수학 트랙 `cpu-vs-gpu-painting`·`matmul-engine-states`가
  이미 소유하므로 중복 저작하지 않았다.

**수학 트랙 frames 재사용 검토(spec 지시):** `linear-algebra-numerics`의
`broadcast-stamp-states`·`broadcasting-viz`, `data-representation`의 `reshape-preserves-count`를
실물 프레임 목록·바인딩 섹션까지 확인했다. **재사용하지 않기로 판단**했다 —
셋 다 "규칙이 어떻게 확장을 만드는가"(작은 배열이 도장처럼 복제되는 과정, 총 칸 수 보존)를
가르치는 프레임이라, 그대로 가져오면 이 장이 피하기로 한 **규칙 재설명**을 그림으로 되풀이하게
된다. 4장의 난점은 "규칙이 조용히 성공한다"이므로 결과 크기 대비(#3)를 새로 그렸다.

**렌더 스펙 준수:**

- 전 프레임 vizstyle 팔레트 상수(`CANVAS/INK/PRIMARY/PRIMARY_FILL/ORANGE/ORANGE_FILL/MUTED/FAINT`)
  사용, 프레임 안 한글 0건(ASCII만), 각진 `Rectangle`, 고대비 테두리 2.4pt+.
- **다중 상태 전부 고정 캔버스 1280×720**(`bbox_inches` 미사용) — 상태 간 크기 흔들림 없음.
- 텍스트 프레임(#4)은 4장에서 만든 `src/textframe.py`를 그대로 복사해 썼다(동일 헬퍼 유지).
- 배열 격자용으로 `src/arrayframe.py`를 신규 작성했다. 정사각 셀을 유지하면서 1280×720
  전체를 쓰기 위해 `aspect equal` + `xlim 0..177.8`(= 100 × 16/9) 좌표계를 쓴다
  (`xlim/ylim`을 모두 0..100으로 두면 축이 정사각으로 줄어 좌우 각 280px이 버려진다).
  이후 프로그래밍·데이터 트랙에서 표·격자 프레임을 그릴 때 재사용 가능하다.
- 프레임 수치는 전부 본문 code 블록 실측 출력과 동일하다
  (#1: `default_rng(0)` 3×4 격자와 열합 `12 14 11 11`·행합 `21 3 24`,
   #2: `x[0:2,1:3]`·`x[[0,2]]` 결과, #3: `-0.5` 및 MSE `0.25` / `1.5833333333333333`,
   #4: `train.py` traceback 원문).
- **#4의 유일한 렌더 각색**: matmul 메시지 마지막 줄이 프레임 폭을 넘어 **3줄로 접어** 그렸다.
  문자열 자체는 실측 그대로이며 줄바꿈 위치만 렌더 사정이다(소스 docstring에도 기록).

**자가 검수:** 렌더된 10개 프레임(3+2+2+3)을 전부 Read로 열어 확인했다 —
한글 유입 0, 텍스트 잘림 0, 라벨 겹침 0(초기 렌더에서 발견된 axis 라벨↔화살표 겹침,
broadcast의 `true`↔`err` 라벨 충돌, shape-error의 강조 띠↔주석 겹침은 좌표 조정 후 재렌더로 해소),
`visual.body_md`의 `**[라벨]**` 인용이 index.json의 `label`과 **완전 일치**(스크립트 대조).

### 판단이 필요했던 지점

1. **2절과 4절의 경계.** `keepdims`는 축 조작(2절)인 동시에 브로드캐스팅 사고의 원인(4절)이다.
   2절에서는 "축 개수를 지켜 shape으로 검증할 수 있게 한다"는 **조작 이유**만 다루고,
   그 결과 `(n,1)`이 파이프라인에 흘러 사고를 내는 장면은 4절로 미뤘다. 4절 도입에서
   "다른 함수가 `keepdims=True`로 돌려준 결과를 넘겨받으면"으로 회수한다.
2. **3절 팬시 인덱싱의 진짜 함정 방향.** 초안은 "복사본을 고쳐도 원본이 안 바뀐다"만 다뤘는데,
   실무에서 더 흔한 사고는 그 반대(원본을 고치려던 코드가 조용히 아무 일도 안 함)라 판단해
   `x[x > 22] = 0` vs `y = x[x > 22]; y[:] = 0` 대비를 해설·오해·마무리에 걸쳐 배치했다.
3. **5절 시간 측정을 넣을지.** 트랙 표준 §4가 환경 의존 출력을 code 블록에서 금지하므로
   빼는 선택지도 있었으나, "속도가 목적"인 절에서 측정을 안 가르치면 학습자가 체감할 방법이
   없다. text 블록 예시 표기로 **방법만** 싣고 "비율을 보라"는 판단 기준을 함께 주는 쪽으로 정리했다.
4. **6절 예제에서 `W.T`가 답이 아니게 만든 것.** 전치가 정답인 예제를 쓰면 "모양 안 맞으면 전치"가
   학습된다. `W`를 `(5, 3)`으로 잡아 전치해도 안 맞게 만들면, 학습자가 "에러 난 줄이 아니라
   배열이 만들어진 줄을 고쳐야 한다"는 이 절의 핵심 판단에 강제로 도달한다. 진단 코드 블록의
   마지막 줄(`W.T (3, 5)  match? False`)이 그 장치다.
5. **한 줄 정리 개수.** 소제목이 5~7개인 절(5·6절)에서 트랙 표준 §3의 3개 허용을 쓸 수 있었으나,
   전 절 **2개로 통일**했다. 이 장은 절마다 결론이 선명해 정리 콜아웃을 늘리면 오히려
   무엇이 핵심인지 흐려진다고 판단했다.
6. **비유 사용.** 1절 "수납장 vs 알약 판"(리스트 원소별 타입 ↔ 배열 공통 dtype) 하나만 썼고
   나머지 다섯 절은 비유 0개다. 2~6절의 소재가 이미 구체물(격자·조각·에러 화면)이라
   비유를 얹으면 오히려 층이 하나 늘어난다.

### 미해결 / 후속

- **실습 노트북(`notebook.json`)은 이번 범위 밖**(spec §0 — 프론트 `Framework` enum 마이그레이션
  대기). 트랙 표준 §7 기준 이 장은 **독립형**(개념별 자기완결 셀, 억지 서사 결합 금지)이다.
  좌측 개념의 code 블록 21개와 우측 셀이 중복되지 않도록, 노트북 저작 시 좌측에서 다룬
  `s1b`(잘림)·`s3b`(view)·`s4b`(브로드캐스팅 폭발) 예제는 **다른 데이터·다른 맥락**으로 재구성할 것.
- 이 장의 assessment(문항) 저작 시 후보 유형: `code_reading`(axis 결과 shape 고르기),
  `ai_code_verification`(6절 `reshape` 제안 판정), `data_judgment`(view/copy 중 원본 오염 사례).
- `scripts/sync-viz-assets.py`(프레임 → `frontend/public/` 복사)는 담당 디렉토리 밖 작업이라
  실행하지 않았다 — 리더가 미러링 시 함께 수행 필요.

---

## 2026-07-19 5장 실습 노트북(notebook.json) 저작

### 구성 — 독립형(트랙 표준 §7)

markdown 8 + code 7 = 15셀. 이 장은 **독립형**이므로 연속성 규칙(이어붙여 실행되는 단일 스크립트)을
적용하지 않았다 — 각 code 셀은 자기 셀 안에서 `import`와 데이터를 만들고 끝난다. 학습자가 어느 셀부터
풀어도 성립한다. markdown 셀은 서사 접착제가 아니라 **셀별 과제 제시**(무엇을 만들고 왜 그것이 한 단위인지)
역할로 썼다.

| # | 셀 id | 개념(좌측 절) | 스택/role | 변형 | 과제 |
|---|---|---|---|---|---|
| 1 | `cell-dtype-contract` | 1절 dtype | numpy/practice | 3 | int16 오디오 → float32 정규화 + dtype assert |
| 2 | `cell-axis-argmax` | 2절 축 | numpy/practice | 3 | 로짓 (4,3) → `argmax(axis=1)` 예측·정확도 |
| 3 | `cell-copy-mask` | 3절 뷰/복사 | numpy/practice | 3 | `.copy()` + 불리언 마스크로 원본 보존 이상치 처리 |
| 4 | `cell-broadcast-check` | 4절 브로드캐스팅 | numpy/practice | 3 | (2,2,3) 채널 평균 빼기 + `broadcast_shapes` 사전 확인 |
| 5 | `cell-vectorize-nearest` | 5절 벡터화 | **python/scratch + numpy/practice (탭)** | 2 + 3 | 질의-문서 최근접 검색: 이중 반복문 ↔ 배열 한 줄 |
| 6 | `cell-shape-error` | 6절 shape 에러 | numpy/practice | 3 | **의도적 에러** — `(100,64) @ (32,64)` matmul 실패 traceback 읽기 |
| 7 | `cell-shape-fix` | 6절 shape 에러 | numpy/practice | 3 | 안쪽 차원 진단 후 수정 + 결과 shape assert |

6→7은 "깨뜨려 보고 → 진단해서 고친다"의 짝이다. 독립형이라 7셀은 6셀의 변수를 물려받지 않고
같은 상황을 다시 만든다(자기완결 유지).

### 탭 병기 셀 사유(§4.0 셀 단위 1:1)

`cell-vectorize-nearest` 1건만 탭이다 — subjects/01 §2가 이 트랙에 허용한 **유일한** 탭 셀(벡터화).
같은 학습 목표(질의 벡터와 가장 가까운 문서 찾기), 같은 입력(동일 query·docs 수치), 같은 결과
(거리 `[0.1, 1.005, 0.0707, 0.5477]`, 최근접 인덱스 2)를 python 이중 반복문과 numpy 배열 연산이
각자 완결되게 표현한다. "루프가 배열 연산이 되는" 비교 자체가 학습 목표이므로 순차 배치가 아닌 탭이 맞다.

- **출력 표기 차이는 의도적**: python 탭은 리스트 repr `[0.1, 1.005, ...]`, numpy 탭은 배열 repr
  `[0.1    1.005  0.0707 0.5477]`. 값은 동일하며 markdown 셀에서 표기 차이를 미리 밝혔다.
- python 구현은 `role:"scratch"` + **easy·medium 2변형**(§4.2 허용). hard를 억지로 만들지 않았고,
  hard 회차에는 플랫폼이 medium을 폴백 서빙한다(`cell.ts:resolveVariant`).
- numpy 구현은 `role:"practice"`로 3변형 전부 저작했다.

### 좌우 중복 회피(§4)

좌측 `concept.json`의 code 블록 21개와 **공유하는 코드 줄이 0줄**이다(`import numpy as np` 제외 —
검증 스크립트가 좌측 21블록의 전 줄을 우측 7셀 전 줄과 대조해 확인, 경고 0건).

개념 저작 시 남긴 메모(`s1b`·`s3b`·`s4b`는 다른 데이터·맥락으로 재구성)를 다음과 같이 이행했다:

| 좌측 | 좌측 소재 | 우측 재구성 |
|---|---|---|
| s1b(1절) | `counts[0] = 2.7` 정수 배열 잘림 | **오디오 int16 → float32 정규화**(잘림이 아니라 *변환 계약*으로 각도 전환) |
| s3b(3절) | `x[0:2,1:3]` 슬라이스 view가 원본을 바꿈 | **`.copy()` + 불리언 마스크**로 원본을 지키는 쪽(성공 패턴)을 조립 |
| s4b(4절) | `(3,)` vs `(3,1)` MSE 조용한 폭발 | **(H,W,C) 채널 평균 빼기 + `broadcast_shapes` 사전 확인**(사고 재현이 아니라 예방 습관) |

그 외 축 절도 좌측은 `sum(axis=)`·`keepdims`인 반면 우측은 `argmax(axis=1)` + 정확도로 다른 연산을 쓴다.
6절도 좌측 예제는 `X(32,10) @ W(5,3)`(전치해도 안 맞는 설계)인데 우측은 `(100,64) @ (32,64)`로
**전치가 실제 정답인** 케이스를 골랐다 — 좌측이 "모양 안 맞으면 전치" 반사를 차단했으므로, 우측에서는
전치가 옳은 상황에서도 **진단 출력(`inner dims match?`)을 근거로** 결정하게 해 판단 절차를 강화한다
(7셀 markdown에 이 취지를 명시).

### 난이도 설계(2축)

- easy: 슬롯 1개(그 셀의 핵심 한 줄), 힌트 1개(슬롯 수와 동수), `reveal_on_complete:false`.
- medium: 슬롯 3개(데이터 생성/핵심 연산/검증·출력), 오답 3개(= 정답 블록 수), 힌트 1개, reveal true.
- hard: 슬롯 1개 = `full_solution` 전체, 블록 3~4개(의미 단위, 최소 1행), 오답·힌트 없음, reveal true.
- 세 변형은 동일 `full_solution`을 공유하고 비우는 정도만 다르다(전 셀 검증).

**오답 블록 소재**(subjects/01 §5 계열의 numpy 판): 얕은 복사로 원본 오염(`raw[:]`),
축 뒤바꿈(`axis=0`↔`axis=1`, `sum(axis=0)`), 비율 대신 개수(`.mean()`→`.sum()`),
dtype 계약 대신 값 범위만 검사(`audio.max() <= 1.0`), 인덱스 대신 값(`dist.argmin()`→`dist.min()`),
축을 잘못 늘린 브로드캐스팅(`ch_mean[:, None]`), 행렬곱을 원소곱으로(`emb * W`).
전부 실행되거나 그럴듯하게 읽히는 것들이며 문법 오류·무관 코드는 넣지 않았다.

### 블록 정합 — 렌더러 모드별 계약(spec §2)

`frontend/src/lib/cell.ts`(`isWholeCell`·`getPositions`·`getPaletteBlocks`)와
`CodeSkeleton.buildSegments`를 직접 읽고 다음을 지켰다:

- **인라인 모드(easy·medium)**: `block_split.blocks == [s.answer for s in slots]`. 팔레트가
  `blocks (+medium distractors)`이므로 코드 전체를 타일링하면 갈 곳 없는 블록이 생긴다.
- **전체 재구성 모드(hard)**: `slots` 1개 & `answer == full_solution`(이 조건으로 렌더러가 모드 판별).
  블록들은 `full_solution` 안에 **순서대로·비중첩**으로 등장하며, 블록 사이 공백·빈 줄만 고정 문맥으로
  남는다(검증 스크립트가 "블록이 덮지 않은 비공백 잔여"를 0으로 확인).
- **슬롯 앵커 불변식**: `buildSegments`가 `indexOf(answer, cursor)`로 순차 검색하므로 ① 슬롯은 코드
  등장 순서대로 나열, ② 전 슬롯 정답이 `full_solution.count(answer) == 1`(검증 스크립트 강제).
  이 장은 `print(...)`가 반복되지만 슬롯 정답을 항상 인자 표현식 단위로 잡아 유일성을 확보했다.

### 검증

검증 스크립트: `{scratchpad}/nb5/validate.py` (생성 스크립트 `build.py`).
실행 인터프리터 `tools/viz/.venv/bin/python` (Python 3.13.3 / numpy 2.5.1).

```
python3 {scratchpad}/nb5/validate.py
→ cells: markdown=8 code=7 concept_code_blocks=21
→ ALL CHECKS PASS
```

검증 항목(전 23변형: practice 6셀×3 + 탭 셀 numpy 3 + python 2):
1. JSON 유효 · `schema_version: notebook.v1` · 전 `full_solution` 파이썬 AST 파싱
2. 모드별 블록 정합(위 §)과 슬롯 앵커 불변식(유일성·순서)
3. `distractors`는 medium만 존재, 개수 == 정답 블록 수, 정답 블록과 충돌 없음
4. `reveal_on_complete` easy=false / medium·hard=true, hints easy=슬롯수·medium=1·hard=0
5. easy 슬롯 수 < medium 슬롯 수, 세 변형의 `full_solution` 동일
6. 스택 enum(19종) 내 · `tensorflow` 미사용 · role enum · 구현 ≤2개
7. **`static_output` 실측 대조** — 7개 code 셀의 `full_solution`을 실제 실행해 stdout+stderr를
   문자 단위 비교(불일치 0). 의도적 에러 셀은 종료 코드 ≠ 0까지 확인.
8. 좌측 concept.json 21블록과 코드 줄 대조(중복 0)

**traceback 경로 일반화(§4 예외 1건)**: `cell-shape-error`의 `static_output`은 실행 파일 경로만
`/home/user/project/search.py`로 치환했다. 행 번호(`line 6`)·앵커(`~~~^~~`)·`gufunc signature`
메시지 본문은 실측 그대로다. 검증 스크립트도 같은 치환을 적용해 대조한다.

난수 미사용(전 셀 고정 리터럴 데이터), 외부 파일·네트워크 없음.

### 판단이 필요했던 지점

1. **에러 셀을 블록 배치로 만들 수 있는가.** 학습자가 "틀린 코드를 조립하는" 모양이 되므로
   오개념 위험이 있다. `full_solution`에 축 의미 주석(`# emb: (문서 수, 임베딩 차원) ...`)을 넣어
   **주석이 곧 사양**이 되게 하고, markdown 셀에서 "이 셀은 의도적으로 실패하며 고치는 것은 다음 셀"이라고
   못 박았다. medium 힌트도 "여기서 미리 고치면 안 됩니다"로 방향을 고정했다.
2. **에러 셀 medium 오답 블록.** `np.zeros((64, 32))`처럼 *고쳐 버린* 형태를 오답으로 뒀다 —
   주석의 축 사양을 읽지 않고 "모양을 맞추면 되겠지" 하고 미리 손대는 실수를 정확히 재현한다.
3. **7셀에서 전치가 정답인 것.** 좌측 6절은 일부러 전치가 답이 아니게 설계됐다. 우측에서 같은 구도를
   반복하면 배우는 게 없어, `W`가 `(출력, 입력)`인 흔한 실무 배치(선형층 가중치)를 골라
   **전치가 옳은 경우**를 다뤘다. 대신 정답 근거를 진단 출력에 두어 반사 학습을 막았다.
4. **셀 수.** 6절이 두 셀(에러/수정)을 가져가 7 code 셀이 됐다. 독립형이라 하한 규정은 없으나
   좌측 6개 절과 1:1 이상 대응을 유지하는 선을 지켰다.
5. **개념 notes의 후속 메모 이행 여부.** "노트북은 범위 밖(프론트 enum 마이그레이션 대기)" 메모는
   이번 spec으로 해소됐다 — `implementations[]` 이관이 완료돼 저작을 진행했다(spec §11-6에 따라
   충돌 시 spec 우선, 폐기 사실 기록).
6. **assessment(문항)은 이번 범위 밖** — 개념 notes에 적은 후보 유형(`code_reading`·
   `ai_code_verification`·`data_judgment`)은 그대로 유효하다.


---

## `binds_cells` 절↔셀 바인딩 (2026-07-20, B안 계약)

`concept.json` 각 절에 `binds_cells`를 저작해 섹션 페이지(`/lessons/{id}/s/{no}`)에서 그 절의 실습을 만나게 했다.
매핑 근거는 **셀 `learning_objective` ↔ 절 제목·본문의 학습 목표 일치**이며, markdown 셀은 계약 §3에 따라 **바로 뒤 코드 셀과 같은 절**(마무리 markdown은 직전 코드 셀의 절)에 붙였다.

### 절 → 셀 매핑

| # | 절 | 바인딩된 셀 |
|---|---|---|
| 1 | 배열과 dtype — 숫자의 그릇 고르기 (`arrays-and-dtype`) | `cell-intro` · `cell-md-dtype` · `cell-dtype-contract` |
| 2 | shape와 axis — 배치, 행, 열, 특성 읽기 (`shape-and-axis`) | `cell-md-axis` · `cell-axis-argmax` |
| 3 | 인덱싱과 슬라이싱 — 원하는 조각만 꺼내기 (`indexing-and-slicing`) | `cell-md-viewcopy` · `cell-copy-mask` |
| 4 | 브로드캐스팅 실전 — 규칙은 수학 2장, 여기서는 실수 패턴과 디버깅 (`broadcasting-in-practice`) | `cell-md-broadcast` · `cell-broadcast-check` |
| 5 | 벡터화 — 반복문을 배열 연산으로 바꾸기 (`vectorization`) | `cell-md-vectorize` · `cell-vectorize-nearest` |
| 6 | 실무 — shape 에러를 보고 수정 방향 판단하기 (`debugging-shape-errors`) | `cell-md-error` · `cell-shape-error` · `cell-md-fix` · `cell-shape-fix` |

### 판단이 필요했던 지점

- 6절만 코드 셀 2개(`cell-shape-error` → `cell-shape-fix`)가 붙는다. 의도적 에러 셀과 그 수정 셀은 한 절 안에서 연속으로 만나야 "에러 메시지 읽기 → 진단 → 수정" 리듬이 유지되므로 분리하지 않았다.
- 3절 `indexing-and-slicing`에 `cell-copy-mask`(뷰/복사 + 불리언 마스크)를 붙였다. 셀 이름은 copy지만 학습 목표가 **불리언 인덱싱으로 골라 원본 보존한 채 수정**이라 인덱싱 절이 맞다.

---

# v2 전면 재저작 (2026-07-20) — 새 학습자료 `05_numpy와_텐서_감각/5.1~5.6.md` 이관

`prog-v2-spec.md`(리더 배포, §10 파일럿 학습 사항 우선)에 따라 concept.json·notebook.json을 전면 교체했다.
섹션 id·순서는 `curriculum.json` programming 트랙 그대로(변경 없음).

## 1. 절별 산출 요약

| 절 | 섹션 id | concept 블록(소제목/시각) | 노트북 셀(code/md) |
|---|---|---|---|
| 5.1 배열과 dtype | `arrays-and-dtype` | 24 (5 / 1) | 17 (7 / 10) |
| 5.2 shape와 axis | `shape-and-axis` | 26 (5 / 1) | 19 (8 / 11) |
| 5.3 인덱싱과 슬라이싱 | `indexing-and-slicing` | 21 (5 / 1) | 20 (9 / 11) |
| 5.4 브로드캐스팅 실전 | `broadcasting-in-practice` | 24 (5 / 1) | 14 (6 / 8) |
| 5.5 벡터화 | `vectorization` | 23 (5 / 1) | 17 (7 / 10) |
| 5.6 shape 에러 판단 | `debugging-shape-errors` | 26 (5 / 1) | 14 (6 / 8) |
| **합계** | | **144 (30 / 6)** | **101 (43 / 58)** |

전 code 셀 3변형(easy/medium/hard) 필수 충족 — 43 × 3 = 129 변형. 스택은 `numpy` 42개 +
`python` 1개(`nb-s5-memory` — 순수 파이썬 산술로 메모리 크기만 세는 셀이라 numpy 미사용).

## 2. 판단 지점 — **개념부 코드 블록의 귀속** (가장 큰 결정, 검수 확인 요청)

이 장은 다른 장과 달리 **개념 파트에 python 블록이 절당 3~7개**(총 30개) 있다.
spec §2는 "개념 파트에 파이썬 코드가 있으면(드묾) 좌측 code 블록을 최소화한다 —
흐름 코드는 우측 노트북 소유이며 **나머지는 노트북으로 보낸다**"고 규정한다.

**결정: concept.json의 code 블록을 0개로 두고, 개념부 python 30블록을 전부 노트북 code 셀로 이관했다.**
근거 세 가지:

1. **파일럿 선례와 일치.** 6장(`pandas-explore`)도 개념부 python 2블록/절을 가졌으나
   concept.json의 code 블록은 0개이고, 노트북 code 셀 38개는 `## 코드로 이해하기`의 python
   블록 수 38과 정확히 일치한다. 즉 파일럿은 개념부 코드를 좌측에 남기지 않았다.
2. **좌우 중복이 반려 사유다.** 트랙 표준 §8 "좌측 개념과 우측 노트북의 코드 중복"은 반려 사유다.
3. **노트북이 단독 실행 가능해야 한다.** spec §3-2는 셀을 이어붙이면 실행되기를 요구하는데,
   5.2 `standardize_features`는 개념부에서 만든 `X`에, 5.5 `dist_vec`은 개념부 `docs`·`query`에
   의존한다. 개념부 코드를 좌측에 두면 우측에서 같은 배열을 다시 만들어야 해 (2)와 정면 충돌한다.

**md 내용 손실은 없다** — 코드는 노트북 셀로, 그 코드에 붙어 있던 해설 산문은 §10-1에 따라
`[직전 코드 해설] + [다음 ### 소제목] + [그 아래 산문]`을 묶은 markdown 셀로 옮겼다.
좌측에는 md 개념부의 산문·표·인용이 그대로 남고, 코드 출력을 지목하던 문장은 값을 인라인
코드로 품은 산문으로 바꿨다(예: "`2.7`이 `2`가 됐지만" → "첫 칸에 `2.7`을 대입하면 그 자리에는
`2`가 남지만 예외는 발생하지 않습니다"). 창작한 내용은 없다.

## 3. 그 밖의 판단 지점

- **수학 트랙 역할 분담(트랙 표준 §2).** 5.4는 제목부터 "규칙은 수학 2장"이라 선을 긋고 있으나,
  md 본문은 "오른쪽 끝 축부터 비교" 규칙을 실제로 서술한다. **md에 충실하게 그대로 옮겼다**
  (사용자 지시: md 내용 충실이 우선). 다만 좌측 서술의 무게중심은 규칙 강의가 아니라
  실수 4분류표·조용한 오답·값 불변조건 검증에 있어 트랙 정체성과는 충돌하지 않는다고 판단했다.
  수학 트랙과의 중복 여부는 검수에서 최종 판정 요청.
- **`intentional_error`는 전 셀 `false`.** 이 장의 에러 시연은 모두 `try/except` + `print` 형태라
  `static_output`이 traceback으로 끝나지 않는다(정상 stdout). 트랙 표준 §7의 판단 기준
  ("static_output이 의도적으로 에러로 끝나는가")에 따라 `true`로 두지 않았다. 구 v1 노트북에는
  에러 셀이 있었으나 새 md에는 종료형 에러 코드가 없다.
- **출력 없는 셀.** `nb-s2-name`(assert만 있는 셀)은 §10-3에 따라 `static_output: ""`.
  억지 print를 넣지 않았다.
- **`한 줄 정리` 콜아웃 미생성.** §10-4에 따라 md에 없는 콜아웃은 만들지 않았다. md 자체 라벨인
  `> **판단 기준**`(5.2)과 `> **이 절의 결론**`(전 절)은 md 표현 그대로 살렸다.
  `이 절의 결론`은 §2에 따라 노트북 마지막 markdown 셀로, `### 데이터 안내`/`### 데이터 출처`도
  같은 셀에 이어 붙였다.
- **diff 블록 귀속.** md에서 diff가 개념부에 있으면 concept(5.5 반복문↔벡터화, 5.6 W 생성 수정),
  코드부에 있으면 notebook(5.1 버퍼, 5.3 AI 한 줄, 5.4 sample_offset)으로 보냈다. 좌우 중복 0을
  스크립트로 확인했다.
- **5.3 `sensor` 재생성.** 개념부에서 view 실습이 `sensor[1, 1]`을 99로 오염시키므로, md의
  코드부가 표를 다시 만든다. 그 재생성을 그대로 살리고(`nb-s3-select`), 앞 markdown 셀에
  "앞에서 view로 한 칸을 바꿔 놓았으므로 표를 다시 만들어 시작합니다"라고 명시했다.
- **`np.uint8(60)` 유지.** md 코드는 스칼라를 `np.uint8`로 감쌌다. numpy 2.x는 파이썬 int와의
  연산에서 NEP 50 규칙이 달라지므로 md 표기를 그대로 두어 출력(`[ 4 54]`)을 재현했다.

## 4. static_output 실측 검증

- 환경: `tools/viz/.venv/bin/python` (Python 3.13.3 / numpy 2.5.1).
- **md의 ```text 값과 실측이 42블록 전부 문자 단위로 일치**했다. 보정한 출력 없음
  (파일럿 6장의 pandas 3.x dtype 표기 차이 같은 사례가 이 장에는 없었다 — numpy 표기는 안정적).
  1차 대조: md 파일별 python 블록 누적 실행 → ```text 비교(42/42 일치).
- 노트북 43개 code 셀의 `full_solution`을 **절 순서대로 이어붙여 한 프로세스에서 실행**해
  셀별 출력을 확정했고(`ch5v2/run_cells.py`), 검증 스크립트가 같은 방식으로 재실행해
  `static_output`과 대조한다(43/43 일치). 의도적 종료 셀이 없어 분할 실행은 불필요했다.
- traceback 경로 치환은 **해당 사항 없음** — 이 장의 에러는 모두 `except`로 잡아 메시지만
  출력하므로 파일 경로가 출력에 나타나지 않는다.
- 난수 없음. 외부 파일·네트워크 없음(전 데이터가 코드 안에서 생성). 신설한 소스 파일 생성 셀 없음.

## 5. 시각자료 — 신규 6개 (전부 신규 렌더)

기존 4개(`axis-collapse-states`·`view-vs-copy-states`·`broadcast-mistake-states`·
`shape-error-read-states`)는 **실물 프레임을 Read로 열어 확인한 뒤 전부 재사용 불가로 판정**했다
(§10-5). 옛 예제 데이터 기반이라 새 md의 수치와 맞지 않는다:
- `broadcast-mistake-states/exploded.webp` → `pred (3,)` / `true (3, 1)` / MSE `1.583`.
  새 5.4는 `(4,)` / `(4, 1)` / MSE `2.75`.
- `shape-error-read-states/decode.webp` → `size 5 is different from 10`.
  새 5.6은 `size 2 is different from 3`(`X (4,3) @ W (2,5)`).
미참조가 된 옛 엔트리 4개는 §4에 따라 index.json에 **남겨 두었다**(자동 미노출).

| viz id | 절 | 난점 → 표현 | 상태 |
|---|---|---|---|
| `dtype-pipeline-states` | 5.1 | 값이 그릇을 옮겨 다니며 생기는 손실 → 값 행 + 바이트/범위 라벨의 단계 파이프라인 | `raw` / `float32` / `truncated` (3) |
| `axis-meaning-states` | 5.2 | 같은 shape 표기의 다른 의미 → 4D 이미지 배치 블록 ↔ 2D 특성 격자 대비 | `batch` / `channel` / `tabular` (3) |
| `mask-shape-states` | 5.3 | 마스크 shape이 결과 구조를 정함 → 격자 + 마스크 열 / 칸별 마스크 대비 | `row-mask` / `value-mask` (2) |
| `broadcast-cases-states` | 5.4 | 한 규칙의 세 결말 → 배열 블록 확장·충돌·부풀음 | `aligned` / `mismatch` / `exploded` (3) |
| `vectorize-unfold-states` | 5.5 | 반복 두 겹이 축 연산으로 접힘 → 단계별 격자 축소 4컷 | `subtract` / `square` / `sum` / `sqrt` (4) |
| `matmul-error-read-states` | 5.6 | 메시지 판독 순서 → 격자 축 대조 → 고정폭 에러 텍스트 분해 → 수정 결과 | `inner` / `decode` / `fix` (3) |

- 렌더러 matplotlib, 공용 헬퍼 `src/arrayframe.py`(기존 자산 재사용). 고정 캔버스 1280×720
  (`bbox_inches` 미사용 — 다중 상태 크기 고정), 프레임 내 한글 0, 각진 셀·고대비, DESIGN.md 팔레트.
  브로드캐스팅/matmul 실패 상태에만 경고색 `#c81e1e`를 추가로 썼다(정상/실패 대비가 학습 포인트).
- 렌더 커맨드: `tools/viz/.venv/bin/python <src>/<viz_id>.py`.
- **18프레임 전부 Read로 자가 검수**했고, 다음 결함을 발견해 수정 후 재렌더했다:
  ① `dtype-pipeline` 제목·헤더 겹침 → 격자 y 하향. ② `axis-meaning/channel`이 0번 이미지를
  강조하면서 라벨은 `images[1,...]`이라 불일치 + 화살표가 뒤 이미지를 관통 → 강조를 1번으로
  통일하고 RGB를 아래로 세로 배치. ③ `mask-shape`·`vectorize`·`broadcast/aligned`·
  `broadcast/mismatch`·`matmul/inner`·`matmul/fix`·`axis/tabular`에서 격자가 하단 문장을 침범 →
  셀 크기·y 좌표·문장 위치 재조정. 최종 프레임은 겹침·잘림·치우침 없음, 본문 수치와 결속
  (2.75 / 0.25, `(7,)`, `size 2 is different from 3`, `nbytes` 10→20 등).

## 6. binds_cells

절↔셀 1:N, 절 간 중복 0, 미바인딩 0(101셀 = 6절 바인딩 합집합), 각 절의 순서는 노트북 등장
순서의 부분수열. markdown 셀도 전부 바인딩했다. 매핑은 md 원문 순서 그대로이므로
절 경계가 곧 셀 경계다.

## 7. 검증 (spec §7 전항목, `ch5v2/verify.py` — 2452건 / 실패 0)

JSON 유효성 3종 · 섹션 id·순서·개수 == curriculum.json · 훅 3라벨 전 절 존재 ·
학습목표/스스로 확인하기 0 · concept code 블록 0(좌우 역할 분리) · 변형 필드 존재 ·
full_solution·static_output 변형 간 동일 · 인라인 모드 `blocks == [s.answer]` ·
hard 단일 슬롯 = 전체 + 블록 재결합 일치 + 2블록 이상 · 슬롯 앵커 유일성(`count == 1`)과
순차 검색 성립 · distractor medium 전용 + 정답 블록 수 동수 + 정답과 불일치 ·
hints(easy=슬롯 수 / medium=1 / hard=없음) · reveal(easy=false, medium·hard=true) ·
**연속 실행 static_output 대조 43/43** · binds 합집합·중복·부분수열 · viz 참조/프레임 파일
실재·bound_section 정합·상태 2~4개·label/alt 존재 · 한 viz = visual 블록 하나 ·
스택 enum(tensorflow 0) · lesson.json manifest·status.
추가로 좌우 중복 문단 검사 0건(스크립트 확인).

## 8. v2 델타 이관 (2026-07-21, 담당 B) — `debugging-shape-errors` 절만

정리 판정 절 5.6의 개선 md(mtime 2026-07-20 23:07, 직전 이관 22:25/19:48 이후 재편집)를 재대조했다. 개념 파트는 현재 md와 일치(코드 블록은 §3 좌우 역할 분리로 이미 노트북 이관됨) — 변경 없음. 노트북 파트에서 현재 md와의 문면 차이 2건을 이관했다.

- **바뀐 셀 수**: markdown 2셀 갱신. code 셀·신설·삭제 0.
  - `nb-s6-md-describe`: 소제목 `### 진단 함수로 shape과 의미를 함께 출력합니다` → md 문면 `### 진단 함수를 만들어 shape과 의미를 함께 출력합니다`, 도입 문장에 md의 `실무에서는 ` 접두 복원.
  - `nb-s6-md-request`: `### AI에게 줄 진단 요청에는 네 가지를 넣습니다` 소제목과 `**[요청]**` 인용 사이에 md의 도입 문장 `다음 요청은 shape 에러 해결 범위를 명확히 합니다.` 복원(트랙 §5 `**[요청]**` 라벨 형식은 유지).
  - 나머지 소제목(`에러 메시지에서 먼저 사실만 뽑습니다`·`증상이 아니라 생성 지점을 고칩니다`·`reshape과 transpose는 다른 질문에 답합니다`)은 md 개념 파트의 코드를 노트북으로 옮기며 만든 접착 셀 헤딩으로, md 노트북 파트에는 없지만 §7 접착 셀 규칙상 정당 — 유지.
- **출력 실측(§5)**: 레슨 전체 43개 code 셀 연속 실행, 변경 절 `nb-s6-error`·`nb-s6-fix`·`nb-s6-reshape`·`nb-s6-describe`·`nb-s6-bias`·`nb-s6-probe` 포함 43/43 문자 단위 일치. 절 6은 의도적 종료(raise) 셀 없음 — matmul/broadcast 에러는 모두 try/except로 잡아 출력하므로 연속 실행이 끝까지 진행된다. `import numpy as np`는 절 첫 셀(`nb-s6-error`)에 있고 `X`가 `nb-s6-fix`로 이어지는 연속 구조 확인.
- **viz 판단(§4)**: md의 `> [시각자료 예정: 2D traceback 판독 흐름]` 메모는 기존 `matmul-error-read-states`(bound_section=debugging-shape-errors, 상태 inner·decode·fix)와 일치. `fix.webp`를 Read로 열어 `X (4,3) @ W (3,2) = scores (4,2)`, `np.zeros((3,2))`, `assert scores.shape == (4,2)`, `W.T → (5,2)` 표기가 현재 md와 일치·한글 0 확인 → **재사용**. visual body_md는 이미 §4.4 상태 문단 분리(`**[inner]**`/`**[decode]**`/`**[fix]**` 각 독립 문단) 준수 — 변경 없음.
- **검증 ①~⑥**: ① JSON 유효 ② 훅 3라벨 전 6절·학습목표/스스로 0 ③ 전 code 셀 변형·블록 정합·앵커 유일성·distractor(medium 동수)·hints·reveal 통과 ④ binds 합집합==101셀(누락·중복 0, 부분수열) ⑤ 연속 실행 43/43 일치 ⑥ visual viz·프레임 실재·bound_section 정합. 전부 통과.
- **판단 지점**: 현재 md 대비 차이가 문면 3건(소제목 1·연결 문장 2)뿐이라 code/블록/출력은 무변경으로 두고 markdown 문면만 md에 맞춰 정렬. 접착 셀 헤딩은 md 노트북 파트 부재에도 §7 근거로 유지.


## 9. v3 전면 재이관 (2026-07-21 저녁, 담당 C) — 6개 절 전부

`05_numpy와_텐서_감각/5.1~5.6.md`(2026-07-21 재작성) 기준으로 concept.json·notebook.json 전면 재저작. 섹션 id·순서 6개 고정 유지, title 무변경(md와 동일). 노트북 셀 50개(code 22 / markdown 28).

**절별 요약 (concept flow 블록 / 노트북 셀 code+md / viz 판단 / 실측 차이):**

- `arrays-and-dtype`(5.1): flow 14블록·visual 1 / 노트북 7셀(code 3: array·truncate·contract, md 4). viz **재사용** `dtype-pipeline-states`(raw/float32/truncated) — `truncated.webp` Read: raw `[0,1024,2048,3072,4095]` uint16 10B, bad `[0,0,0,0,1]` 실물 일치·한글 0. 실측: md ```text와 전부 일치(numpy 버전 안정).
- `shape-and-axis`(5.2): flow 15블록·visual 1 / 노트북 7셀(code 3: means·keepdims·probe). viz **신규** `axis-square-counterexample`(feature/sample/probe) 렌더. 기존 참조였던 `axis-meaning-states`는 축 collapse 결과값(feature_mean `[38.9,18.35,188.75,3562.5]`)을 담지 않아 메모와 불일치 → 신규. 프레임 3장 Read 자가검수(ASCII·수치결속·정렬 OK). 기존 `axis-meaning-states`·`axis-collapse-states` index 엔트리는 보존(미참조=자동 미노출).
- `indexing-and-slicing`(5.3): flow 13블록 / 노트북 9셀(code 4: rowmask·valuemask·view·empty — 5.3의 `sensor` 하나를 이어 씀). viz **재사용** `mask-shape-states`(row-mask/value-mask) — `value-mask.webp` Read: sensor 6×4·`sensor>100` → `(7,)` `[101..106,130]` 메모와 일치. 메모의 view/copy 절반은 산문+노트북 `shares_memory` 셀이 담당(한 viz=한 visual 규칙).
- `broadcasting-in-practice`(5.4): flow 12블록 / 노트북 7셀(code 3: error·mse·mask). viz **재사용** `broadcast-cases-states`(aligned/mismatch/exploded) — `exploded.webp` Read: `(4,)-(4,1)→(4,4)`·pred`[1,2,3,4]`·MSE 2.75 vs 0.25 일치.
- `vectorization`(5.5): flow 12블록 / 노트북 7셀(code 3: loop·vec·memory). **타이머 셀 삭제 반영**(md 5.5에서 환경의존 타이머 제거) — 노트북에 타이머 셀 없음. viz **재사용** `vectorize-unfold-states`(subtract/square/sum/sqrt) — `sum.webp` Read: squared `(5,3)`→`(5,)` `[0.01,1.01,0.005,0.3,0.0225]` 일치. 40GB 경계는 스칼라 계산이라 프레임화하지 않고 산문+`nb-s5-memory` 셀이 담당(억지 프레임 방지).
- `debugging-shape-errors`(5.6): flow 22블록 / 노트북 13셀(code 6: error·fix·reshape·describe·bias·probe). 개념 파트의 matmul/reshape 데모 코드는 §3 좌우 역할 분리로 노트북에 귀속(concept은 에러 메시지 인용+diff를 text 블록으로만). viz **재사용** `matmul-error-read-states`(inner/decode/fix) — `fix.webp` Read: `X(4,3)@W(3,2)=scores(4,2)`·`W.T→(5,2)` 일치.

**출력 실측(v3 §6)**: 노트북 22개 code 셀 full_solution을 셀 순서로 이어붙여 `tools/viz/.venv/bin/python`(py3.13.3/numpy2.5.1) 연속 실행, 22/22 문자 단위 일치. md ```text와도 전부 일치 — numpy 출력은 버전 안정이라 보정 0건. intentional_error 셀은 5.6 `nb-s6-error`·`nb-s6-bias`(캡처된 ValueError를 print — 출력이 에러 메시지로 끝나는 셀만 true, 앞에 정상 print가 오는 5.4 `nb-s4-error`·5.3 `nb-s3-empty`는 false로 기존 numpy 관례 일치).

**수정내용.md '검증 기록' 재검산**: ADC 정규화 `[0.,0.2501,0.5001,0.7502,1.]` ✓, 정수 버퍼 `[0,0,0,0,1]` ✓, uint8 overflow `[4,54]` ✓, 특성 평균 `[38.9,18.35,188.75,3562.5]` ✓, 표준화 열평균 0·표준편차 1 ✓, 비대칭 프로브 `[0,20,200]` ✓, view 원본변경 `23.1→99.0`·copy 보존 `23.1` ✓, 잘못 MSE `2.75`/수정 `0.25` ✓, 마스크 수정 행합 `[1,0,1]` ✓, allclose True·중간배열 `120 bytes`·`40.0GB` ✓, 유효 행 ID `[101,102,105,106]` ✓. 전부 재실행 일치.

**검증(v3 §7 전 항목, verify_c.py)**: PASS 410 / FAIL 0. ①JSON 3종 유효 ②섹션 id·순서 6개 고정 ③훅 3라벨(emphasis 스팬+em dash) 전 6절·학습목표/스스로 확인하기 0 ④전 code 셀 3변형 블록 정합(인라인 blocks==answers·hard 1슬롯==full·앵커 유일·distractor medium만 동수·hints easy=슬롯수/medium=1/hard=0·reveal easy=false/그외 true) ⑤연속 실행 22/22 일치 ⑥binds 합집합==50셀(누락·중복 0, 부분수열) ⑦visual viz·프레임 실재·bound_section 정합 ⑧스택 enum(numpy만).

**판단 지점**: (a) 5.2 viz는 기존 재사용 후보들이 collapse 결과값을 담지 못해 신규 렌더로 판단(vizstyle·수치 결속). (b) 5.3/5.5 메모가 2개 국면을 담지만 "한 viz=한 visual" 규칙상 핵심 국면(마스크 결과 구조·안전 벡터화)만 프레임화하고 나머지는 산문·노트북 셀로 회수. (c) 5.6 개념 코드는 좌우 중복 반려 방지를 위해 전부 노트북 귀속, concept은 에러 메시지 인용·diff를 text 블록으로만 담음.

### 2026-07-21 리더 검증 보정
- hard 변형 block_split.blocks가 블록 사이 빈 줄을 누락해 concat==full_solution 계약이 깨진 것을 전 code 셀에서 발견 — 갭 텍스트를 앞 블록 꼬리에 흡수하는 기계 보정 적용(내용 무변경, 경계만).


## 10. v4 전면 재이관 (2026-07-22, 담당 C) — 6개 절 전부, md 정본 재저작

리더 판정(v3 concept.json이 v4 md와 서사·소제목 수준에서 어긋남 — 5.1이 5개 소제목 대신 1단계/2단계/3단계로 재구성, 센서 표·normalize_adc 누락)에 따라 `5.1~5.6.md`(2026-07-22)를 정본으로 concept.json·notebook.json을 **전면 재이관**했다. 섹션 id·순서 6개 고정 유지. 진행 모드 = 전면 재이관(증분 아님). 노트북 셀 88개(code 37 / markdown 51), 대폭 확장(v3 50셀 → 88셀).

**개념(concept.json) — md의 실제 소제목 복원:**
- 전 6절에서 v3의 재구성 소제목(1단계/2단계/3단계, "빈 선택과 길이 불일치" 등 md에 없던 소제목)을 폐기하고 md 개념 파트의 실제 소제목을 그대로 복원. 절별 flow 블록/소제목: 5.1 22블록·5소제목, 5.2 22·5, 5.3 20·5, 5.4 21·5, 5.5 23·6, 5.6 22·5. 각 절 훅 3라벨(emphasis 스팬+em dash) + 소제목 독립 text 블록 + 소제목 사이 구분선(`<br>\n\n---\n\n<br>`).
- **복원한 핵심 누락분**: 5.1 센서 레코드 표(sample_id/adc_raw/…/usable 5행)와 dtype 권장 표를 concept에 복원. normalize_adc 계약은 좌우 역할 분리(§3)에 따라 **본문에서는 계약 내용을 산문으로 서술하고 코드 자체는 우측 노트북(nb-s1-normalize)으로 이관** — 좌·우 중복 회피. 5.2 판단 기준 콜아웃 복원. 5.4 실수 패턴 4종 표·손실 표 복원. 5.5 "반복문과 벡터화의 diff를 읽습니다" 소제목+diff 블록 복원.
- 마크다운 표는 remark-gfm 렌더 전제로 원문 그대로 유지(총 12표 전량 반영). diff 블록 5개 전량 반영(5.1 empty_like·5.3 row_mask·5.4 sample_offset·5.5 loop→vec·5.6 W 생성).

**노트북(notebook.json) — md 코드로 이해하기 + 좌측서 이관한 흐름 코드:**
- 절별 셀(code/markdown): 5.1 13(5/8), 5.2 15(6/9), 5.3 16(7/9), 5.4 16(7/9), 5.5 14(6/8), 5.6 14(6/8).
- **v3에서 누락됐던 md 코드로 이해하기 요소를 code/markdown 셀로 복원**: 계약 함수 셀(normalize_adc·standardize_features·select_rows·mse·vectorized_distance), 5.1 x64/x32 메모리·uint8 overflow 셀, 5.2 logits argmax·이미지 채널 평균 셀, 5.5 where·축별 표준화 셀, 5.4 broadcast_shapes 셀. 정적 예시(docs/·tests/·SKILL.md 발췌 + PASS 로그·NOT RUN)는 실행 대상이 아니므로 **markdown 셀 fenced로**(nb-s{N}-md-tests). AI 요청 예시·다음 요청 표지도 markdown 셀로 복원.
- **삭제**: v3의 nb-s3-empty(빈 선택/bad_mask 데모)는 md 5.3에 없어 제거(md 정본).
- 셀 id는 nb-s{N}-{약어} 접두 유지. 기존 접두를 살렸으나 절 구조가 md에 맞게 바뀌며 s1·s3·s4·s5 셀 배열은 재구성(재사용 full_solution: array·truncate·keepdims·probe·view·error·mse·mask·loop·memory·reshape·describe·probe 등은 v3 검증분을 문자 그대로 재사용, 연속성 위해 import·데이터 정의 위치만 조정).

**출력 실측(하드 규칙)**: 37개 code 셀 full_solution을 절 단위로 등장 순서대로 이어붙여 `tools/viz/.venv/bin/python`(py3.13.3/numpy2.5.1) 연속 실행해 static_output을 확정 — 빌더가 실행 출력을 그대로 임베드하므로 `run_notebook.py` 재실행 시 **ALL MATCH**. md ```text와의 차이: numpy 출력 안정으로 보정 0건. 외부 파일·네트워크 없음, 시드 불필요(결정론 합성 데이터). traceback 치환 없음 — 전 에러 셀이 try/except로 잡아 print하므로 실제 traceback(경로 노출)이 발생하지 않음.

**intentional_error 판정 근거(렌더러 계약)**: static_output이 에러 라인으로 끝나고 셀 내 복구가 없는 셀만 true. 
- true: nb-s6-error(출력 끝=`ValueError: matmul: …`), nb-s6-bias(출력 끝=`ValueError: operands could not be broadcast …`) — 에러 재현만 하고 복구 없음.
- false: nb-s4-error·nb-s4-msefn(ValueError/AssertionError를 잡아 print한 뒤 복구 성공 라인 `first column …`/`fixed mse: 0.25`로 끝남 — md가 "의도적 오류 셀"이라 부르지만 우리 셀은 에러+복구를 한 셀에 담아 성공으로 끝나므로 false). 나머지 전 셀 성공 출력 → false.

**viz 판단(절별 대조):**
- 5.1 `dtype-pipeline-states`(raw/float32/truncated) — md `2D 데이터 파이프라인` 메모와 일치 → **재사용**.
- 5.2 **판단 지점·수정**: v3 concept이 md에 없는 `axis-square-counterexample`(정사각 반례)을 참조했으나, md 5.2의 유일한 시각자료 메모는 `3D 축 분해 도식`(이미지 배치 (3,2,2,3)→다음 이미지/RGB 채널 + 표형 (배치,특성)). 기존 `axis-meaning-states`(states batch/channel/tabular)의 3프레임을 Read로 열어 데이터 일치 확인(images.shape==(3,2,2,3), 픽셀 RGB 0.9/0.4/0.1, 4×4 펭귄 39.1…, ASCII·한글 0) → **재사용으로 전환**. `axis-square-counterexample`은 미참조가 되나 index.json 엔트리 보존(자동 미노출).
- 5.3 `mask-shape-states`, 5.4 `broadcast-cases-states`, 5.5 `vectorize-unfold-states`, 5.6 `matmul-error-read-states` — 각 md 메모와 데이터 일치 → **재사용**. index.json 무변경(byte-identical), 신규 렌더 0건.

**검증 스크립트 최종 결과**: ① `validate_blocks.py` → **PASS**(cells=88 code=37; 인라인 blocks==슬롯 answers·hard 1슬롯==full 전체·''.join(hard blocks)==full·슬롯 앵커 유일·순서·distractor medium만 동수·hints easy=슬롯수/medium=1/hard=0·reveal easy=false/그외 true·binds 합집합==88 누락/중복 0·순서 부분수열). ② `run_notebook.py` → **ALL MATCH**(37 code 셀 연속 실행 실측 일치). ③ 구조 검사 → PASS(섹션 id·순서 6개, 훅 3라벨 전 6절, 학습목표/스스로 확인하기 0, viz 참조·프레임 실재·bound_section 정합, 스택 numpy 전량, intentional_error 규칙). JSON 유효 4파일.

**새 md 누락 검사(v4)**: 개념 소제목 전량 concept 반영. 코드로 이해하기 소제목 중 verbatim 미반영 4건은 모두 "### 셀 N —" 접착 헤딩으로 전환한 것으로 내용은 반영(5.2 "우측 실습 입력…"→nb-s2-means setup, 5.3 "이 선택은 세 질문…"→nb-s3-md-ai 세 질문 표, 5.5 "기준 구현을 먼저…"→nb-s5-candidate, 5.5 "벡터화 교체 조건…"→nb-s5-md-tests) — §7 접착 셀 규칙상 정당. 데이터 안내/출처 소제목은 노트북 마지막 markdown(outro)에 반영. 표 12/12·diff 5/5 반영.

**판단 지점**: (a) 5.2 viz는 md 메모가 `3D 축 분해 도식`을 요구하므로 v3의 `axis-square-counterexample` 참조를 폐기하고 실물 프레임이 일치하는 `axis-meaning-states`로 전환(신규 렌더 불필요 — 데이터 일치). (b) normalize_adc/standardize_features 등 계약 함수는 좌우 역할 분리에 따라 좌측 산문 서술 + 우측 코드 셀로 분담(좌·우 중복 반려 회피). (c) "반복문을 남겨야 하는 경우"는 md 코드로 이해하기 소재이나 순수 판단 산문이라 concept(원리/판단)에 배치. (d) 정적 docs/tests/SKILL 발췌·PASS/NOT RUN 로그는 실행 검증 대상이 아니므로 markdown fenced로 담아 code 셀 실측에서 제외.

---

## 흐름 주석·타입 어노테이션 패스 (2026-07-23, 담당 C — 트랙 표준 §4)

**대상**: notebook.json code 셀 37개 전량. concept.json은 code/`code_illustration`/python 펜스 0건이라 대상 없음.

**주석 추가**: 37/37 code 셀에 흐름 주석 부여(셀당 "왜/판단" 위주 2~4개). 분포 = 2개 28셀·3개 7셀·1개 2셀(미니 셀 `nb-s4-broadcast`·`nb-s4-offset`). ⑤ 자체 계수: 주석 없는 3행 이상 code 셀 **0개**. 주석은 세 변형이 공유하는 `full_solution`에만 삽입(슬롯 answer 라인은 손대지 않고 그 앞줄에 삽입).

**타입 어노테이션**: L2 계약 함수 6개 def 시그니처 전량에 부여(`normalize_adc`·`standardize_features`·`select_rows`·`mse`·`vectorized_distance`·`describe`) — 매개변수 `np.ndarray`, 반환 `np.ndarray`/`float`/`None`, `describe`는 `axes: tuple[str, ...]`. 어떤 def 라인도 슬롯 answer가 아니어서 슬롯 answer 갱신 0건(full_solution·hard 블록에만 반영). 런타임 무영향(def-time 평가되는 `np.ndarray`/`float`은 앞선 셀에서 import된 스코프 안).

**에러 셀 traceback 행번호**: numpy 에러 셀(`nb-s4-error`·`nb-s4-msefn`·`nb-s6-error`·`nb-s6-bias`)은 전부 try/except로 에러 **메시지 문자열만** print → 파일/행번호 raw traceback이 static_output에 없음. 따라서 주석 삽입이 행번호를 바꿀 소지 없음(재실측 불필요). 확인 완료.

**검증 ①~⑤(스크립트, tools/viz/.venv Python 3.13.3·numpy 2.5.1)**: ① JSON 유효 PASS. ② 블록 정합(인라인 blocks==슬롯 answers·hard 1슬롯==full·''.join(hard blocks)==full·앵커 유일·순서·distractor medium만) ERRORS 0. ③ 37 code 셀 절 순서 연속 실행 → static_output 문자 단위 ALL MATCH(0 mismatch). ④ binds 합집합 88개 전부 노트북 셀 id로 해소, `static_output`·`distractors`·`hints`·`reveal_on_complete`는 백업 대비 **바이트 동일**(필드 단위 diff 확인). ⑤ 위 0개. 변경 필드는 `full_solution`/`slots`/`block_split`(hard)뿐이며 markdown 셀·셀 수·id·순서 불변. 파일 포맷(indent=1·ensure_ascii=False·무말미개행) round-trip 동일.
