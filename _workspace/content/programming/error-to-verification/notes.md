# notes — programming/error-to-verification (4장 에러에서 검증까지)

## 2026-07-19 4장 개념 본문 저작

프로그래밍·데이터 트랙 첫 저작(표준 검증 파일럿). 산출물: `concept.json` 6절 + frames viz 4종(12프레임) + 소스 5개.
`notebook.json`은 스펙 §6에 따라 저작하지 않았다(스키마 블로커).

### 섹션별 콘텐츠 축 적용/생략

| 절 | ①개념 | ②AI 연결 | ③표기 차이 | ④코드 | ⑤실무 |
|---|---|---|---|---|---|
| 1 anatomy-of-an-error | traceback 3층 구조 | 마지막 소제목 = 세 층에서 뽑은 정보로 요청 쓰기 | 생략 — 수식/코드 표기 대응 없음(이 트랙 공통) | 2개(KeyError 3프레임, JSONDecodeError 라이브러리 프레임) | 학습 스크립트·전처리 실패 장면을 훅·마무리에서 | 
| 2 reading-logs | 로그 레벨·발췌 기준 | AI에게 넘길 발췌 만들기(나쁜/좋은 짝) | 생략 | 1개(logging 파이프라인 실패) | 학습 잡 로그 300줄에서 6줄 고르기 |
| 3 repro-and-expected | 최소 재현 코드·기대 동작 | 세 문장 요청 형식(나쁜/좋은 짝) | 생략 | 1개(4줄 MRE) | 결측 처리 선택지 4종의 실무 결과 |
| 4 reading-diffs | diff 문법·요청 밖 변경 | AI에게 변경 이유 되묻기 + 응답 판단 기준 | 생략 | 1개(difflib unified_diff) | `git diff` 습관, 조용히 바뀌는 것 5종 체크리스트 |
| 5 verify-with-assert | assert 문법·4대 검증 축 | "검증을 먼저 쓰고 AI 코드를 아래에서 실행"하는 순서 | 생략 | 2개(통과 / 실패-AssertionError) | 행수·범위·결측·유일성, `-O` 한계 |
| 6 when-the-error-repeats | 닫힌 루프 vs 끊는 루프 | 수정 요청 → 가정 검증 요청 전환(나쁜/좋은 짝) | 생략 | 1개(상태 관찰 4줄) | 쪼개기·환경 의심·되돌리기 |

축 ③(수학 표기 vs 코드 표기)은 6절 모두 생략했다 — 이 장에 수식이 없어 대응시킬 표기가 없다. `body.katex`는 전 절 `false`, `formula` 블록 0개(트랙 표준 §3 기본값).

### 시각자료 — 난점 → 표현 → 상태

난점 스캔에서 6절을 훑어 "그림이 있어야 명확해지는 지점"만 골랐다. 4개 절에 1개씩, 2개 절은 0개다.

1. **`traceback-layers-states`** (1절, 4상태) — 난점: 학습자가 traceback을 위에서부터 읽다가 첫 줄에서 길을 잃는다. 표현: 고정폭 텍스트 프레임 + 읽는 순서를 상태로 분해(트랙 표준 §6 "터미널·로그·traceback"). 상태 `full`(세 층 위치 표시) → `cause`(마지막 줄) → `location`(내 코드 최심 프레임) → `flow`(File 줄 3개 = call 1·2·3). 프레임 텍스트는 본문 code 블록 `preprocess.py`의 static_output과 동일 문자열(경로만 일반화).
2. **`log-triage-states`** (2절, 3상태) — 난점: "로그를 어디서 자르는가"가 글로는 안 잡힌다. 표현: 로그 텍스트 프레임 + 남길 범위를 상태로 확장. `all`(전체) → `failure`(traceback만) → `excerpt`(WARNING까지 = 실제 붙여넣을 6줄). 본문 `train.py` static_output과 동일.
3. **`diff-review-states`** (4절, 3상태) — 난점: diff를 "새 코드"로만 읽고 요청 밖 변경을 못 본다. 표현: 인라인 diff + 확인 포인트 마커. `raw` → `requested`(요청한 3줄) → `unrequested`(`[]`→`.get()` 짝). 본문 difflib static_output과 동일.
4. **`repeat-loop-states`** (6절, 2상태) — 난점: "왜 세 번째 요청도 같은 결과인가"가 구조로 안 보인다. 표현: 박스-화살표 다이어그램(트랙 표준 §6 흐름·구조). `spin`(닫힌 루프) vs `break`(OBSERVE·REFRAME 삽입).

**viz 0개 절과 사유**
- 3절 repro-and-expected — 내용이 "재현 조건·실제 동작·기대 동작 세 문장"이라 도식화하면 라벨 3개짜리 빈 상자가 된다. 정보량이 본문 요청 예시보다 적어 만들지 않았다(트랙 표준 §3 "visual 0개 허용 폭이 넓다").
- 5절 verify-with-assert — `assert` 통과/실패가 code 블록 2개의 출력 대비로 이미 드러난다. §6 표현 매핑에 해당하는 난점(구조·비교·격자)이 없다.

디자인: 전 프레임 vizstyle 팔레트 상수(DESIGN.md), 프레임 내 한글 0, 각진 Rectangle, 다중 상태 고정 캔버스 1280×720(`bbox_inches` 미사용). 고정폭 텍스트는 DejaVu Sans Mono, 라벨은 DejaVu Sans. 공용 헬퍼는 `src/textframe.py`(이 레슨 전용, 다른 장에서 재사용 가능).

렌더: `tools/viz/.venv/bin/python <src>.py` (src 디렉토리에서 실행 — `textframe` import 때문).
`scripts/sync-viz-assets.py`는 담당 디렉토리 밖 산출물을 건드리므로 실행하지 않았다(스펙 §6 — 리더 일괄).

### code 블록 static_output 검증

전 8개 블록을 `tools/viz/.venv/bin/python`(Python 3.13.3)으로 실제 실행해 대조했다. 검증 스크립트는 concept.json에서 code를 추출·실행·정규화·비교하며, 결과는 **8/8 PASS**.

```
[PASS] anatomy-of-an-error / preprocess.py
[PASS] anatomy-of-an-error / load_config.py
[PASS] reading-logs / train.py
[PASS] repro-and-expected / repro.py
[PASS] reading-diffs / (difflib)
[PASS] verify-with-assert / (assert 통과)
[PASS] verify-with-assert / verify.py
[PASS] when-the-error-repeats / (상태 관찰)
```

traceback은 지어내지 않았다 — 각 에러를 실제로 일으키는 최소 스크립트를 실행해 출력을 받아왔다.
2절 본문에서 인용한 `During handling of the above exception, another exception occurred:` 문구도 연쇄 예외를 실제로 발생시켜 문자열을 확인했다(본문에는 traceback 전문 없이 문구만 인용).

**파이썬 버전 의존 항목(3.13.3 기준):**
- 프레임의 `~~~^^^` 앵커 표시는 3.11+에서만 나온다. 3.10 이하 환경에서는 이 줄들이 없다.
- 앵커는 문제 표현식이 그 줄 전체를 덮을 때 생략된다 — 그래서 `repro.py`의 최심 프레임과 `load_config.py`의 7행 프레임에는 앵커 줄이 없다(누락이 아니라 실측 그대로).
- `AssertionError` 프레임의 `^^^^^^^^^^` 앵커도 3.11+ 동작이다.
- JSON 오류 메시지 `Illegal trailing comma before end of object`는 3.12+ 문구다(이전 버전은 `Expecting property name enclosed in double quotes`).

**경로 일반화(판단 지점 — 아래 참조):** 실행 디렉토리 절대경로 → `/home/user/project`, 표준 라이브러리 경로 → `/usr/lib/python3.13`으로 치환했다. 파일 내용·행 번호·앵커 위치는 실측 그대로다.

### 판단이 필요했던 지점 (리더 확인 요청)

1. **traceback의 파일 경로는 "문자 단위 일치"가 불가능하다.** Python 3.11+는 `__main__`의 경로를 절대경로로 만들기 때문에 상대 경로로 실행해도 실행 머신의 절대경로가 찍힌다(`/private/tmp/.../scratchpad/ch4/preprocess.py`). 트랙 표준 §4의 "환경 의존 출력은 버전·해시·타임스탬프를 일반화"를 파일 경로에도 적용해 `/home/user/project/<name>.py`로 치환했다. 표준에 **"경로 일반화"를 명시**해 두면 나머지 9장에서 판단이 갈리지 않는다. 표준 라이브러리 경로도 같은 이유로 `/usr/lib/python3.13/...`로 일반화했다.
2. **AI 대화 예시의 `>` 콜아웃과 "콜아웃은 독립 블록" 하드 규칙이 충돌한다.** math-track §2b는 산문 블록에 `>`를 섞지 말라고 하고, 트랙 표준 §5는 `**[요청]**` + 인용 콜아웃을 쓰라고 한다. **요청/응답 예시를 각각 독립 text 블록으로 두고, 해설은 바로 뒤 별도 text 블록**으로 분리해 양쪽을 만족시켰다. 이 패턴을 표준에 못 박아 두면 좋겠다(4·6장처럼 대화가 3~4개 등장하는 절에서 블록 수가 늘어난다).
3. **"한 줄 정리 2개 내외"와 절 길이의 긴장.** 실제 배치는 1~5절 각 2개, 6절(종합) 0개다(`흔한 오해`·`마무리` 제외 소제목은 절당 3~4개). 소제목이 4개인 절에서 정리 콜아웃 2개는 후반부 소제목을 맨몸으로 남긴다. 규칙대로 지켰지만, 소제목 4개 이상 절에는 3개까지 허용하는 편이 리듬에 낫다고 판단된다.
4. **`### 흔한 오해`의 적용 범위.** 오해가 실제로 존재하는 1·3·4절에만 두고 2·5·6절은 생략했다("있을 때만" 규칙대로). 6절은 종합·마무리 성격이라 오해 소제목 대신 "그래도 풀리지 않으면" 실무 소제목으로 닫았다.
5. **`framework` 필드 값.** content-schema §3.2는 code 블록 `framework` 기본값을 `numpy`로 두는데, 이 장은 순수 파이썬 표준 라이브러리만 쓴다. `"python"`으로 명시했다. 렌더러(`frontend/src/components/concept/ConceptFlow.tsx`)를 확인한 결과 concept flow의 `framework`는 enum이 아니라 자유 문자열 칩 라벨(`block.framework ?? "code"`)이라 `"python"`이 그대로 표시된다 — 렌더 문제는 없다. 다만 **스키마 게이트가 이 값을 검사하는지**는 확인이 필요하고, 트랙 표준에 "프로그래밍 트랙 기본 framework = `python`"을 한 줄 못 박아 두면 9개 장에서 값이 갈리지 않는다.
6. **의도적으로 틀린 AI 응답의 처리(트랙 표준 §5).** 4절의 `.get()` 변경은 "AI가 요청 없이 넣은 위험한 수정"으로 등장한다. `visual.body_md`와 뒤이은 해설, 그리고 5절 code 블록(AssertionError로 잡아냄)에서 세 번 정체를 밝혔다 — 학습자가 이 코드를 정답으로 기억할 여지를 없앴다.
7. **수학 트랙과의 중복 없음.** 이 장은 수식·shape·부동소수점을 다루지 않아 §2 역할 분담 충돌이 없었다. 5장(numpy)부터가 실제 위험 구간이다.
8. **4장이 "개념+실습" 레슨인데 좌측에 code 블록 8개를 썼다.** 스펙 §3 마지막 항목("이번엔 개념 전용으로 저작 — 좌측에서 [코드→출력→해설]을 온전히 쓴다")을 따랐다. 나중에 4장 실습 셀(트랙 표준 §7 "assert 조립 셀")을 저작할 때 **5절 code 블록 2개와 중복**이 생길 수 있으니, 실습은 좌측에 없는 데이터·시나리오로 구성해야 한다.

### 재현 커맨드

```bash
# static_output 검증 (concept.json에서 code 추출 → 실행 → 경로 정규화 → 대조)
python3 <scratchpad>/verify_ch4.py

# 시각자료 렌더
cd _workspace/content/programming/error-to-verification/visualizations/src
/Users/hobongs/Desktop/SsenbAI/tools/viz/.venv/bin/python traceback-layers-states.py
/Users/hobongs/Desktop/SsenbAI/tools/viz/.venv/bin/python log-triage-states.py
/Users/hobongs/Desktop/SsenbAI/tools/viz/.venv/bin/python diff-review-states.py
/Users/hobongs/Desktop/SsenbAI/tools/viz/.venv/bin/python repeat-loop-states.py
```

---

## 2026-07-19 4장 실습 노트북(notebook.json) 저작

부분 실습 유형(트랙 표준 §7) — **5절 `verify-with-assert`만** 셀로 저작했다. 1~4·6절(에러 읽기·로그 발췌·재현/기대 동작·diff 읽기)은 판단 훈련이라 assessment 소관이므로 셀을 만들지 않았다.
위 "2026-07-19 개념 본문 저작" 절의 6번 후속 메모(`notebook.json` 미저작 = 스키마 블로커)는 **폐기**한다 — `implementations[]` 이관이 완료돼 저작 가능해졌다.

### 셀 구성

markdown 4 + code 3 = 7셀. 전 코드 셀 `stack: python` / `role: practice` / easy·medium·hard 3변형.
원리(scratch) 셀 없음 — subjects/01 §2의 scratch 화이트리스트는 벡터화뿐이라 이 장에는 해당 없음. 탭 병기 셀 없음(구현 1개 순차 배치).

| 셀 | id | 역할 |
|---|---|---|
| md | `cell-intro` | 노트북 목표·시나리오(AI가 준 `normalize()` 함수)·블록 배치 안내 |
| md | `cell-md-baseline` | 장면 1 접착 — "먼저 통과시켜야 실패를 신뢰할 수 있다" |
| code | `cell-baseline-asserts` | 정상 입력 + 행 수 보존·값 범위 assert 2줄 → 통과 |
| md | `cell-md-edges` | 장면 2 접착 — 경계 입력이 실무에서 흔한 이유 |
| code | `cell-edge-cases` | **`intentional_error: true`** — 빈 입력/원소 하나/전부 같은 값 3종을 한 번에 밀어 AssertionError로 결함 노출 |
| md | `cell-md-fix` | 장면 3 접착 — 실패 원인 2종 요약 + 회귀 검증의 필요성 |
| code | `cell-fix-and-regression` | 방어 코드로 고친 `normalize_v2` + 경계 재검증 + **회귀 assert**(정상 입력 결과 불변) |

서사 축: **통과 → 실패(결함 노출) → 수정 + 회귀 확인.** 실무적 검증 포인트를 경계값(min/max 동일 → `ZeroDivisionError`)·빈 입력(`min([])` → `ValueError`)·행 수 보존·값 범위·회귀 5축으로 배치했다.

### 좌우 중복 회피

좌측 5절 code 블록 2개는 `to_score(row)` — 딕셔너리 행의 문자열 점수 파싱과 기본값 조용한 채움이다.
우측 노트북은 **다른 함수·다른 결함**을 쓴다: `normalize(values)` — 실수 리스트 min-max 정규화, 결함은 **경계 입력에서의 0 나눗셈·빈 시퀀스**다.
공유 코드 줄 0개를 스크립트로 확인했다(concept.json code 블록 전 줄 ∩ notebook full_solution 전 줄 = 공집합). 좌측 notes 6번 메모("실습은 좌측에 없는 데이터·시나리오로")를 그대로 따랐다.

### 블록 정합 (스펙 §2 모드별)

- easy·medium = **인라인 모드**: `blocks == [s.answer for s in slots]`. 슬롯은 코드 등장 순서대로 나열했고, 전 슬롯 정답이 `full_solution`에 **정확히 1회**만 등장(앵커 불변식 충분조건)함을 검증했다.
- hard = **전체 재구성 모드**: `slots` 1개, `answer == full_solution`, 블록은 빈 줄로 나뉜 논리 덩어리 3개(정의 / 데이터·호출 / 검증). 각 블록이 `full_solution` 안에 순서대로·비중첩 등장. 블록 입도는 최소 2행 이상이라 타이핑 재현 아님.
- `distractors`는 medium에만, 개수 = 정답 블록 개수(2·2·3).
- `hints`: easy = 슬롯 수와 동수, medium = 1개, hard = 없음. `reveal_on_complete`: easy `false`, medium/hard `true`.
- 세 변형은 같은 `full_solution`을 공유(스크립트로 확인).

**검증 스크립트**(전 항목 ALL PASS): `<scratchpad>/ch4nb/check.py`

### distractor 설계 (medium)

문법 오류나 무관한 코드가 아니라, **조용히 통과하는 검증**이라는 이 장 고유의 오개념을 재현했다.

| 셀 | 오답 | 왜 그럴듯하고 왜 틀렸나 |
|---|---|---|
| baseline | `assert len(scaled) > 0, ...` | 길이를 보긴 하지만 입력과 비교하지 않아 행이 줄어도 통과 |
| baseline | `assert max(scaled) == 1.0, ...` | min-max 정규화면 항상 참 — 범위를 검증하는 척만 함 |
| edge-cases | `failures[label] = str(case)` | 실패는 기록되지만 **에러 종류**가 사라져 원인 추적 불가 |
| edge-cases | `assert failures is not None, ...` | 빈 딕셔너리도 `None`이 아니므로 **영원히 통과**하는 검증 |
| fix | `return [0.0]` | 빈 입력 방어처럼 보이나 길이를 0 → 1로 바꿔 행 수 보존을 깸 |
| fix | `return [1.0 for _ in values]` | 범위 검증은 통과하지만 "차이 없음"을 최댓값으로 왜곡 |
| fix | `assert len(normalize_v2(ratings)) == len(scaled), ...` | 길이만 비교 — 값이 통째로 달라져도 회귀를 못 잡음 |

### 연속 실행 검증 (static_output 실측)

부분 실습이라 흐름형 하드 규칙 대상은 아니지만, 세 셀을 이어 실행해 실측을 취했다(Python 3.13.3, `tools/viz/.venv/bin/python`). 결과 **3/3 PASS**.

```bash
cd <scratchpad>/ch4nb
/Users/hobongs/Desktop/SsenbAI/tools/viz/.venv/bin/python runcheck.py   # notebook.json에서 full_solution 추출 → 실행 → 대조
/Users/hobongs/Desktop/SsenbAI/tools/viz/.venv/bin/python check.py      # 블록 정합·distractor·hints·모드 검증
```

- 셀1 = 단독 실행 출력.
- 셀2 = **셀1+셀2를 이어붙인 `verify_edges.py` 실행 출력**(traceback 행 번호 27이 이 이어붙인 파일 기준이므로, 셀2 단독 실행값이 아니다).
- 셀3 = 셀1 + 셀2(마지막 `assert` 제외) + 셀3을 이어붙인 실행의 마지막 줄. 셀2가 의도적으로 AssertionError로 종료하므로, 셀3 실측에서는 그 한 줄만 제외했다(노트북 실행 모델에서 학습자가 셀3에 도달한 시점 = 함수를 고친 뒤).
- traceback 경로는 트랙 표준 §4에 따라 `/home/user/project/verify_edges.py`로 일반화(행 번호·앵커 `^^^^^^^^^^^^`·메시지 본문은 실측 그대로). 앵커는 3.11+ 동작이다.
- 난수 없음, 외부 파일·네트워크 없음 — 데이터는 셀 안에서 리터럴로 생성.

### 판단이 필요했던 지점

1. **셀2를 `intentional_error: true`로 표식했다.** 이 셀은 "버그를 심어 디버깅시키는 셀"이 아니라 "검증이 결함을 잡아내는 것을 보여주는 셀"이라 표식 해석이 갈릴 수 있다. 다만 `static_output`이 traceback으로 끝나므로 렌더러가 에러 출력으로 표시해야 하고, 그것이 이 셀의 학습 가치다. 표준에 "실패가 학습 목표인 셀"의 표식 규칙을 한 줄 명시해 두면 이후 장에서 판단이 갈리지 않는다.
2. **부분 실습에서의 연속성 규칙 적용 범위.** §3 연속성은 흐름형·공유 스키마형 하드 규칙이지만, 셀2가 앞 셀의 `normalize`를, 셀3이 `edge_cases`·`ratings`·`scaled`를 이어받는 편이 서사가 훨씬 강해 연속으로 저작했다. 대신 셀2의 종료 `assert` 때문에 "이어붙이면 끝까지 실행"은 성립하지 않는다(위 검증 방식 참조). 부분 실습 유형에 대해 연속성을 "권장·검증 방식 명시"로 완화할지 리더 확인 요청.
3. **hard 블록 3개의 입도.** 파일럿 §11-3의 "의미 단위 1개, 최소 1행"을 지켜 빈 줄 경계로만 쪼갰다(각 2~6행). `assert` 한 줄씩 쪼개면 이 장에서는 사실상 타이핑 재현이 되어 버린다.


---

## `binds_cells` 절↔셀 바인딩 (2026-07-20, B안 계약)

`concept.json` 각 절에 `binds_cells`를 저작해 섹션 페이지(`/lessons/{id}/s/{no}`)에서 그 절의 실습을 만나게 했다.
매핑 근거는 **셀 `learning_objective` ↔ 절 제목·본문의 학습 목표 일치**이며, markdown 셀은 계약 §3에 따라 **바로 뒤 코드 셀과 같은 절**(마무리 markdown은 직전 코드 셀의 절)에 붙였다.

### 절 → 셀 매핑

| # | 절 | 바인딩된 셀 |
|---|---|---|
| 1 | 에러 메시지의 구조 — 위치, 원인, 호출 흐름 (`anatomy-of-an-error`) | — (실습 없음) |
| 2 | 전체 로그에서 필요한 부분만 골라내기 (`reading-logs`) | — (실습 없음) |
| 3 | '고쳐줘'가 아니라 재현 조건과 기대 동작 말하기 (`repro-and-expected`) | — (실습 없음) |
| 4 | diff 읽기 — AI가 바꾼 코드에서 확인할 것 (`reading-diffs`) | — (실습 없음) |
| 5 | 작은 테스트로 검증하기 — assert 한 줄부터 (`verify-with-assert`) | `cell-intro` · `cell-md-baseline` · `cell-baseline-asserts` · `cell-md-edges` · `cell-edge-cases` · `cell-md-fix` · `cell-fix-and-regression` |
| 6 | 실무 — 같은 에러가 반복될 때, 질문을 바꾸고 다음 요청의 핵심 정보 고르기 (`when-the-error-repeats`) | — (실습 없음) |

### 판단이 필요했던 지점

- **부분 실습 레슨이다.** 노트북은 "AI가 준 정규화 함수에 assert를 붙여 → 경계에서 깨뜨리고 → 고쳐 회귀 확인"이라는 한 흐름이고, 세 코드 셀 모두 assert 조립이므로 5절 `verify-with-assert`에만 바인딩했다.
- 3번 셀(`cell-fix-and-regression`)을 4절(diff 읽기)이나 6절(반복되는 에러)로 나눌지 검토했으나, 이 셀이 실제로 하는 일은 **수정 후 같은 검증을 다시 돌려 정상 입력 결과까지 보존됐는지 확인**하는 회귀 검증이다. diff를 읽지도, 질문을 다시 쓰지도 않으므로 5절에 남겼다. 앞 셀의 함수·검증 변수를 그대로 이어받는 흐름형이라 셋을 쪼개면 학습자가 중간부터 만나게 되는 문제도 있다.
- 2번 셀은 의도적 실패 셀(`AssertionError`)이지만 학습 목표가 "경계 입력으로 결함 드러내기"라 1절(에러 구조 읽기)이 아니라 5절 소속이다.

---

# v2 전면 재저작 (2026-07-20) — 새 학습자료 `04_에러에서_검증까지/4.1~4.6.md` 이관

이 아래 내용이 현행이며, 위 기록은 v1 저작분에 대한 것이다(concept.json·notebook.json은 v2로 교체됨).

## 1. 절별 이관 결과

| 절 | 섹션 id | concept 블록 / 소제목 | 노트북 셀(code·md) | viz |
|---|---|---|---|---|
| 4.1 | `anatomy-of-an-error` | 15 / 2 | 13 (code 4 · md 9) | `traceback-read-order-states` |
| 4.2 | `reading-logs` | 22 / 4 | 8 (code 2 · md 6) | `log-timeline-states` |
| 4.3 | `repro-and-expected` | 21 / 3 | 14 (code 5 · md 9) | `minimal-repro-states` |
| 4.4 | `reading-diffs` | 22 / 3 | 9 (code 3 · md 6) | `diff-scope-states` |
| 4.5 | `verify-with-assert` | 10 / 2 | 19 (code 8 · md 11) | `threshold-boundary-states` |
| 4.6 | `when-the-error-repeats` | 15 / 2 | 8 (code 2 · md 6) | `repeat-branch-states` |

합계 71셀(code 24 · md 47), 전 code 셀 3변형(easy/medium/hard) = 72변형. 섹션 id·순서는 `curriculum.json` 그대로 유지했다.

## 2. static_output 실측 — 검증 방법과 md와의 차이

- 검증 환경: `tools/viz/.venv/bin/python`(3.13.3).
- **연속 실행 방식**: 24개 code 셀을 등장 순서대로 **하나의 공유 globals에 순차 exec**했다. 각 셀 코드는 `build/{name}.py` 실제 파일로 쓰고 그 파일명으로 compile하므로, ① 앞 셀이 만든 함수·변수를 뒤 셀이 그대로 이어받고(노트북 연속성) ② traceback의 line 번호는 **셀-로컬**로 찍힌다(md의 독립 스크립트 표기와 동일). 의도적 종료 셀에서도 예외를 잡아 다음 셀을 계속 실행하므로, 종료 유발 문장을 제거한 재실행이 필요 없었다.
- 검증 스크립트: `verify.py`가 산출물(notebook.json)만 읽어 같은 방식으로 재실행해 전 셀 `static_output`을 문자 단위 대조한다. **991개 검사 전항목 통과.**
- **traceback 경로 일반화**: 실행 디렉토리를 `/home/user/project`로 치환했다. 해당 셀은 `prepare_features.py`(4.1) · `repro_eta.py`(4.3) · `verify_rows.py`·`verify_threshold.py`(4.5) · `verify_runtime.py`(4.6). **행 번호·앵커·메시지·프레임 순서는 실측 그대로**이며 md의 행 번호(16/7/2, 4/2, 3, 12, 23)와 전부 일치한다.
- **md와 달라진 점(실측 우선)**: md의 traceback에는 `~~~^^^` 앵커가 없으나 파이썬 3.11+ 실측에는 **앵커가 출력된다**. 지어낸 traceback을 쓸 수 없으므로 실측을 그대로 싣고, 앵커의 의미를 개념 본문 1문장(4.1 "코드 줄 아래에 붙은 `~~~^^^` 표시는…")과 노트북 `nb-s1-md-observe`에 한 줄 보정으로 추가했다(스펙 §10.6 준수). 그 외 출력은 md의 ```text 값과 전부 일치했다.
- 출력 없는 셀은 `static_output: ""`(§10.3): `nb-s3-wrong` · `nb-s5-route` · `nb-s5-weak`. 억지 print를 붙이지 않았다.
- 난수·외부 파일·네트워크 없음. 파일 생성 셀도 불필요했다(§10.2 예외 미사용).

## 3. 좌우 역할 분리 — 개념 파트 코드의 노트북 이관

트랙 표준 §3(좌우 중복 금지) + 스펙 §2에 따라, md `## 개념` 파트에 있던 **파이썬 코드 블록은 전부 우측 노트북으로 옮겼다**. 좌측에는 실행 불가능한 표기(traceback ```text, ```diff)만 남겼다.

| md 위치 | 옮긴 셀 |
|---|---|
| 4.1 개념 `to_distance`/`make_features` | `nb-s1-fail` |
| 4.3 개념 `parse_eta` 최소 재현 | `nb-s3-repro` |
| 4.4 개념 `encode_labels_proposed` + 네 행 검증 | `nb-s4-proposed` |
| 4.5 개념 `assert score` / `assert actual_rows` | `nb-s5-range` · `nb-s5-rows` |

이 이관 때문에 개념 본문에 연결 문장을 최소한으로 덧붙였다(예: 4.1 "우측 노트북 첫 셀에서 이 세 행을 그대로 변환해 보면 다음 traceback이 나옵니다", 4.3·4.4·4.5 동일 패턴 각 1문장). md에 없는 **내용**을 만든 것이 아니라 좌우 분리에 필요한 연결구다.

## 4. 실행 검증 불가 코드의 처리 (트랙 표준 §4)

4.5의 python 블록 9개 중 3개는 정의되지 않은 이름(`rows`, `ids_are_unique`, `duplicate_ids`, `invalid_scores`, `input_ids`…)을 쓰는 **예시 표기**여서 code 셀로 만들면 `NameError`가 난다. 이 셋(과다 조건 assert / 나눈 assert 4줄 / `if not ... raise ValueError` 관용구)은 `nb-s5-md-split`·`nb-s5-md-limits` **markdown 셀의 fenced code**로 실었다. 나머지 6개 + 개념에서 옮긴 2개 = code 셀 8개다. 4.1의 sklearn 프레임이 섞인 긴 traceback도 가상의 예시이므로 `nb-s1-md-lib` markdown 셀의 fenced text로 두고 "대략 이런 모양입니다"로 문맥을 밝혔다.

## 5. 난이도 설계

- easy = 핵심 1~2줄 빈칸 + 슬롯 수만큼 힌트, 오답 없음 / medium = 빈칸 2~4개 + 동수 오답 + 힌트 1 / hard = 전체 재구성(top-level 문 경계로 나눈 논리 덩어리).
- **오답 블록 소재**는 이 장의 주제인 "조용히 틀리는 수정"에서 뽑았다: `.get(key, 기본값)`으로 `KeyError` 삼키기(`nb-s3-v2`, `nb-s4-fixed`), 조건 뒤집기(`nb-s1-parse-check`, `nb-s5-v3`), 기대값을 실제 동작에 맞춰 적어 버그를 정답으로 굳히기(`nb-s5-boundary`), 검증을 무력화하는 느슨한 단언(`nb-s1-parse-check`, `nb-s4-fixed`의 sorted 비교), 예외 타입 좁히기(`nb-s1-types`).
- hard 블록은 **AST의 top-level 문 경계**로 잘랐다. 들여쓰기만 보고 자르면 여러 줄 리스트 리터럴의 닫는 `]`·`)`가 독립 블록이 되어 "괄호 맞추기 퍼즐"이 되므로, 문 단위로 잘라 각 블록이 읽을 수 있는 의미 단위가 되게 했다(예: `nb-s5-boundary` 4블록 = cases 리터럴 / 비교 루프 / 경계값 계산 / assert).
- 한 줄짜리 셀(`nb-s5-weak`, `nb-s5-route`, `nb-s3-wrong`)은 hard 블록이 1~2개로 작지만, 셀 자체가 한 문장이라 인위적 분할을 하지 않았다.
- 의도적 에러 셀 5개: `nb-s1-fail`(ValueError) · `nb-s3-repro`(ValueError) · `nb-s5-rows`(AssertionError) · `nb-s5-boundary`(AssertionError) · `nb-s6-mismatch`(AssertionError). 뒤 두 개는 "검증이 결함을 잡아 실패"하는 경우로, 트랙 표준 §7 기준(출력이 에러로 끝나면 true)에 따라 `intentional_error: true`다. `nb-s2-excerpt`는 출력 마지막 줄이 `KeyError: 'maybe'`지만 그것은 **로그 문자열의 일부를 출력한 것**이므로 false다.

## 6. 시각자료 — 난점 → 표현 → 상태

기존 4개(`traceback-layers-states`·`log-triage-states`·`diff-review-states`·`repeat-loop-states`) 프레임을 모두 Read로 열어 확인한 결과, **v1 예제 데이터(`preprocess.py`/`to_score`/`KeyError: 'score'`, `train.py` 빈 점수, 라벨 기본값 diff)에 결속**돼 있어 새 md의 데이터(`prepare_features.py`/`확인중`, `validate_events.py`/`maybe`, `encode_labels`/`sorted`+`.get`)와 맞지 않았다. 스펙 §10.5에 따라 **전부 신규 렌더**했고, 옛 엔트리는 index.json에 남겨 뒀다(미참조 = 자동 미노출).

| viz id | 난점 | 표현(트랙 §6) | 상태 |
|---|---|---|---|
| `traceback-read-order-states` | 한 traceback을 세 층으로 나눠 읽는 순서 | 고정폭 텍스트 프레임 + 읽기 순서 화살표 | what · where · how |
| `log-timeline-states` | 첫 실패와 여파의 구분, 발췌 범위 | 시간 축 박스 + 범위 괄호 | timeline · first-failure · excerpt |
| `minimal-repro-states` | "지워도 실패하면 원인이 아니다"의 축소 절차 | 파이프라인 박스 스택 + 단계적 흐림 | full · trimmed · minimal |
| `diff-scope-states` | 한 diff 안의 요청/비요청 변경 분류 | 인라인 diff 프레임 + 영역 강조 | diff · requested · swallowed · reordered |
| `threshold-boundary-states` | `>` vs `>=`가 경계 한 행을 옮김 | 수직선 임곗값 도식 | gt · ge |
| `repeat-branch-states` | 닫힌 루프 vs 관찰 후 분기 | 박스-화살표 다이어그램 | spin · diagnose |

- vizstyle 팔레트·각진 형태·고정 캔버스 1280×720(`bbox_inches` 미사용) 준수, 렌더 소스는 `visualizations/src/{id}.py`(공용 헬퍼 `src/textframe.py` 재사용).
- **프레임 내 한글 금지 규칙과 4.1의 충돌**: 4.1의 실패 값이 `'확인중'`이라 프레임에 넣을 수 없어 `ValueError: could not convert string to float: '...'`로 줄여 표기하고, 그 사실과 원문 값을 visual 블록 해설과 `alt`에 명시했다. 그 외 프레임은 전부 ASCII 실데이터 그대로다.
- 17개 프레임 전부 Read로 열어 자가 검수(한글 유입 0 · 잘림 0 · 본문 수치 결속 확인). 초판 `threshold-boundary-states`는 0.69/0.70/0.71 라벨이 겹쳐 축 범위를 0.67~0.73으로 좁히고 영역 경계를 임곗값 기준으로 재배치해 다시 렌더했다.

## 7. 판단 지점

1. **`한 줄 정리` 콜아웃을 만들지 않았다**(§10.4). md의 `> **핵심 감각**` 인용은 그대로 살렸고(4.1·4.2·4.3·4.4·4.6에 각 1개), md에 그것이 없는 4.5에는 아무것도 넣지 않았다.
2. **4.5는 개념 파트가 짧고 코드 파트가 압도적으로 길다**(python 블록 9개). md 구조를 그대로 존중해 concept 10블록 / 노트북 19셀로 이관했다 — 절 사이 분량 균형을 맞추려 내용을 옮기지 않았다.
3. **4.4의 "작은 입력으로 두 추가 변경을 드러냅니다" 소제목은 개념·노트북 양쪽에 있다.** md에서 이 소제목 아래 표는 개념 파트, 같은 이름의 검증 코드는 실행 대상이라 노트북으로 갔다. 표(좌)와 실행(우)이 역할이 다르므로 중복이 아니라고 판단했고, 좌측에는 "우측 노트북에서 이 네 행을 수정본에 그대로 넣어 봅니다" 한 구를 붙여 연결했다.
4. **markdown 셀 병합**(§10.1): 코드 뒤 해설 + 다음 소제목 + 산문을 한 셀로 묶었다. 다만 AI 요청/응답 인용은 트랙 §5의 블록 분리 원칙을 살려 **독립 markdown 셀**로 뒀다(`nb-s1-md-request`·`nb-s2-md-request`·`nb-s3-md-request`·`nb-s4-md-ask`·`nb-s6-md-good` 등).
5. **모든 셀이 정확히 한 절에 바인딩**된다(누락·중복 0). 새 자료는 6개 절 전부 코드 파트를 가지므로 v1의 "5절만 실습" 구조는 폐기됐다.

## 8. v2 델타 이관 (2026-07-21, 담당 B) — `when-the-error-repeats` 절만

정리 판정 절 4.6의 개선 md(mtime 2026-07-20 23:07, 직전 이관 22:25/19:35 이후 재편집)를 재대조했다. 개념 파트(concept.json `body.flow`)는 현재 md와 이미 일치 — 변경 없음. 노트북 파트에서 md에 **신규 소제목 `### 반복 진단은 짧은 증거 메모로 남깁니다`**(짧은 증거 메모 예시 포함)가 추가돼 이관했다.

- **바뀐 셀 수**: markdown 1셀 갱신 + markdown 1셀 신설. code 셀 변경 0.
  - `nb-s6-md-signals`: 좋은 요청 해설 뒤에 `### 반복 진단은 짧은 증거 메모로 남깁니다` 소제목 + 산문 + `expected/observed` 증거 메모(```text 예시 인용, 실행 출력이 아니라 사람이 남기는 메모이므로 markdown 셀 fenced) 추가. §10.1대로 [직전 해설]+[다음 소제목]+[산문]을 한 셀로 묶었다.
  - `nb-s6-md-symptoms`(신설): 기존 `nb-s6-md-signals`가 함께 담고 있던 `### 같은 증상이라도 질문이 달라지는 신호` 표 + `### 실행 대상이 일치한 뒤에야…` 도입부를 분리해 신설. 메모 섹션이 새 장면이라 셀을 나누는 게 리듬상 낫다고 판단.
  - 노트북 내 위치: 절 셀 자리(맨 끝, `nb-s5-outro` 뒤) 불변. 신설 셀은 `nb-s6-md-signals`와 `nb-s6-after` 사이에 삽입.
  - concept `binds_cells`(when-the-error-repeats)에 `nb-s6-md-symptoms`를 `nb-s6-md-signals` 뒤에 추가.
- **출력 실측(§5)**: 레슨 전체 24개 code 셀을 노트북 순서로 이어붙여 연속 실행(공유 네임스페이스, `tools/viz/.venv/bin/python`), 변경 절 `nb-s6-mismatch`(의도적 AssertionError, 실행 대상 불일치 진단)·`nb-s6-after`(배포·기능 검증 분리)의 static_output까지 24/24 문자 단위 일치. `nb-s6-after`는 `nb-s6-mismatch`가 정의한 `expected`를 이어받는 연속 구조로, AssertionError는 그 셀 종료 전 side-effect(변수 바인딩)가 남아 다음 셀이 정상 실행됨을 확인했다. traceback 경로 `/home/user/project/verify_runtime.py`(23행 앵커 포함)는 표준 경로 일반화 규칙 준수로 재확인 — 변경 없음.
- **viz 판단(§4)**: md의 `> [시각자료 예정: 2D 반복 루프 비교…]` 메모는 기존 `repeat-branch-states`(bound_section=when-the-error-repeats, 상태 spin·diagnose)와 사실상 동일. `diagnose.webp`를 Read로 열어 관찰값(`/workspace/src/scoring.py` vs `/opt/app/releases/2026-07-18/scoring.py`, build `2026.07.20.2` vs `2026.07.18.4`, CODE DEFECT/STALE DEPLOY 분기)이 현재 md 데이터와 일치, 프레임 내 한글 0 확인 → **재사용**. visual body_md는 이미 §4.4 상태 문단 분리(`**[Closed loop]**`/`**[Break the loop]**` 각 독립 문단) 준수 — 변경 없음.
- **검증 ①~⑥**: ① JSON 유효 ② 훅 3라벨 전 6절·학습목표/스스로 0 ③ 전 code 셀 변형·블록 정합·앵커 유일성·distractor(medium 동수)·hints·reveal 통과 ④ binds 합집합==72셀(누락·중복 0, 부분수열) ⑤ 연속 실행 24/24 일치 ⑥ visual viz·프레임 실재·bound_section 정합. 전부 통과.
- **판단 지점**: 메모 `text` 블록을 code 셀이 아닌 markdown 셀 fenced로 둔 것(사람이 손으로 남기는 진단 메모라 실행 출력이 아님, 트랙 §4·§10.3). 셀 분할(signals/symptoms) 여부 — §10.1 기본은 한 셀이나 새 장면이라 분할.

---

# v3 전면 재이관 (2026-07-21) — `04_에러에서_검증까지/4.1~4.6.md` 재작성 반영

이 아래가 현행이다. 위 v2 기록은 직전 저작분에 대한 것이다. `수정내용.md` 대조 결과 **4.1·4.2·4.3만 교육 내용이 실질 변경**됐고 4.4·4.5·4.6은 "시각자료 자리표시자 형식만 정규화"(내용 불변)였다. 따라서 4.1·4.2·4.3의 concept 섹션과 노트북 셀(nb-s1·s2·s3)을 전면 재저작하고, 4.4·4.5·4.6(nb-s4·s5·s6)은 현행 md와 일치함을 확인해 그대로 유지했다. 섹션 id·순서 6개 불변, lesson.json 무변경(status=in_review).

## 1. 절별 재이관 결과

| 절 | 섹션 id | concept 블록 / 소제목 | 노트북 셀(code·md) | 변형 | viz |
|---|---|---|---|---|---|
| 4.1 | `anatomy-of-an-error` | 17 / 3 | 11 (code 4 · md 7) | 12 | `traceback-read-order-states` (재사용) |
| 4.2 | `reading-logs` | 14 / 3 | 8 (code 2 · md 6) | 6 | `log-timeline-states` (신규 렌더) |
| 4.3 | `repro-and-expected` | 14 / 3 | 11 (code 4 · md 7) | 12 | `minimal-repro-states` (신규 렌더) |
| 4.4 | `reading-diffs` | (v2 유지) | (v2 유지 nb-s4-*) | — | `diff-scope-states` (재사용) |
| 4.5 | `verify-with-assert` | (v2 유지) | (v2 유지 nb-s5-*) | — | `threshold-boundary-states` (재사용) |
| 4.6 | `when-the-error-repeats` | (v2 유지) | (v2 유지 nb-s6-*) | — | `repeat-branch-states` (재사용) |

노트북 합계 67셀(code 23 · md 44). 신규 저작분 nb-s1/s2/s3 = 30셀(code 10 · md 20, 변형 30). 유지분 nb-s4/s5/s6 = 37셀.

## 2. static_output 실측 — 검증 방법과 md와의 차이

- 검증 환경: `tools/viz/.venv/bin/python`(Python 3.13.3). 스크립트 `<scratchpad>/ch4v3/verify_all.py`가 산출물(notebook.json)에서 23개 code 셀 full_solution을 노트북 순서로 추출해 **공유 globals에 순차 exec**(각 셀은 `{name}.py` 실파일로 써서 그 경로로 compile → traceback line 번호가 셀-로컬, 앵커 `~~~^^^`가 실측 그대로 출력)한다. **23/23 문자 단위 일치.**
- **의도적 종료 셀 연속 검증(트랙 §7)**: 실패로 끝나는 셀(nb-s5-rows·nb-s5-boundary·nb-s6-mismatch, 모두 AssertionError)은 harness가 예외를 잡아 다음 셀을 계속 실행하되, 종료 전 side-effect(변수 바인딩)는 globals에 남는다. 그래서 `nb-s6-after`가 `nb-s6-mismatch`의 종료 assert 앞에서 정의된 `expected`를 이어받아 정상 실행됨을 실측으로 확인했다(별도 문장 제거 불필요 — 예외 포획 방식으로 분할 실행을 대체).
- **traceback 경로 일반화**: 임시 디렉토리 → `/home/user/project`로 치환. 해당 셀 = `verify_rows.py`(4.5) · `verify_threshold.py`(4.5) · `verify_runtime.py`(4.6). 행 번호(3·12·23)·앵커·메시지·프레임 순서는 실측 그대로이며 md와 일치. **4.1·4.2·4.3에는 uncaught traceback 셀이 없다**(모두 try/except로 잡아 메시지를 출력하거나 정상/통과) — 경로 치환 대상 아님.
- **md ```text와 달라진 점**: 없음. 4.1·4.2·4.3의 모든 code 셀 출력이 새 md의 ```text 값과 문자 단위로 일치했다(재검산 §5 참조).
- 출력 없는 셀: 신규 저작분에는 없음(모든 code 셀이 print 출력을 낸다). 유지분 nb-s5-route·nb-s5-weak·nb-s3-wrong(→ v2, 이번 재저작에서 nb-s3-wrong은 삭제됨, 아래 §3)은 v2 그대로.
- 난수·외부 파일·네트워크 없음. 파일 생성 셀 불필요.

## 3. 셀 구성 변화 (v2 → v3)

- **4.1**: v2는 make_features 실패 셀(nb-s1-fail, intentional_error)을 노트북에 뒀으나, v3 md의 개념 traceback은 `## 개념`의 예시(실행 코드 아님)이고 `## 코드로 이해하기`는 5행 목록·inspect_distance·can_parse_float·to_distance/problem_rows 네 블록이다. 그래서 노트북 4셀은 모두 정상/캐치 출력이고 **intentional_error 셀 0개**. 개념 traceback은 `make_features(shipments)`를 실제 실행해 실측(`/home/user/project/prepare_features.py`, 앵커 포함)한 뒤 concept의 fenced ```text로 좌측에 뒀다(좌우 중복 없음 — 이 코드는 노트북에 없음).
- **4.2**: 데이터가 `events_04.csv`/`maybe`/`KeyError`(v2) → `build-41`/`S-202 eta_status='unknown'`/`ValueError: unknown ETA`(v3)로 교체. 노트북 code 2셀(발췌 로직 nb-s2-excerpt, build 구분 nb-s2-batch). 번호 로그(L01–L08)·build 비교 ```text는 markdown 셀 fenced.
- **4.3**: `eta_minutes`/`int()`/`invalid literal`(v2) → `eta_status`/`parse_eta_current`/`unknown ETA is not handled`(v3)로 교체, 계약이 6케이스(정상·경계0·unknown·음수·bad_status·키누락)로 확장. 노트북 code 4셀(repro·정상비교·수정본6케이스·assert계약). v2에 있던 `nb-s3-wrong`(에러는 사라지지만 계약 위반, static "") 소재는 새 md에 상응물이 없어 **삭제**(md 정본 원칙).
- **좌우 역할 분리**: `## 코드로 이해하기`의 실행 코드는 전부 우측 노트북, `## 개념`의 traceback/표는 좌측 concept. 4.1 개념에 좌우 연결구 1문장("…에서 세 번째 행의 거리 값이 `\"확인중\"`일 때 다음 traceback이 나옵니다")만 덧붙였다.

## 4. 시각자료 — 재사용/신규 판정 (v3 rule #5, 절마다 실물 프레임 Read 대조)

기존 6개 viz 소스(`src/*.py`)의 임베드 데이터와 실물 프레임을 절마다 새 md와 대조했다.

| viz id | 판정 | 근거 |
|---|---|---|
| `traceback-read-order-states` (4.1) | **재사용** | src TB·`what.webp` 실물이 `prepare_features.py`/`float(row["distance_km"])`/`ValueError: could not convert string to float`로 새 md 4.1 traceback과 완전 일치, 한글 0. |
| `log-timeline-states` (4.2) | **신규 렌더** | 실물이 `maybe`/`KeyError`/`FileNotFoundError`(v2)라 새 md의 `eta_status='unknown'`/`ValueError: unknown ETA`/`feature_file_not_created`와 불일치. SEGS를 build-41 데이터로 교체 후 재렌더, 4프레임 전부 Read 자가검수(한글 0·잘림 0·본문 수치 결속). fallout 박스 폭을 22로 넓혀 `feature_file_not_created` 잘림 방지. |
| `minimal-repro-states` (4.3) | **신규 렌더** | 실물이 `parse_eta({"eta_minutes": "unknown"})`/`invalid literal for int()`(v2)라 불일치. STEPS 라벨을 `parse_eta_current({"eta_status": "unknown"})`로, full 상태 하단 오류문을 `ValueError: unknown ETA is not handled`로 교체 후 재렌더, 3프레임 Read 검수. |
| `diff-scope-states` (4.4) | **재사용** | `swallowed.webp` 실물이 `LABEL_TO_ID`/`.get(row["label"].strip(), 0)`/`sorted`로 새 md 4.4와 일치. |
| `threshold-boundary-states` (4.5) | **재사용** | `gt.webp` 실물이 0.69/0.70/0.71·T-302/303/304·threshold 0.70으로 md 4.5와 일치. |
| `repeat-branch-states` (4.6) | **재사용** | `diagnose.webp` 실물이 `/workspace/src/scoring.py` vs `/opt/app/releases/2026-07-18/scoring.py`·build `2026.07.20.2` vs `2026.07.18.4`·CODE DEFECT/STALE DEPLOY로 md 4.6과 일치. |

- 신규 렌더는 `tools/viz/.venv/bin/python`으로 `log-timeline-states.py`·`minimal-repro-states.py` 실행(공용 헬퍼 `src/textframe.py` 재사용, vizstyle 팔레트·각진 형태·고정 캔버스 1280×720 `bbox_inches` 미사용). index.json 엔트리는 **상태 id·label·alt가 동일**(데이터만 갱신)이라 무변경.
- 미참조 옛 엔트리(`traceback-layers-states`·`log-triage-states`·`diff-review-states`·`repeat-loop-states`)는 index.json에 남겨 뒀다(자동 미노출).
- visual `body_md`는 §4.4 상태별 문단 분리(`**[상태 라벨]**` 문단 첫머리, 상태당 한 문단)로 재작성. 4.2/4.3은 새 데이터에 맞춰 해설 문구 교체.

## 5. 수치 재검산 (v3 rule #7, `수정내용.md` 검증 기록 대조)

- **4.1**: 5개 입력(12.5·NaN·inf·-1·확인중)의 `파싱/finite/비음수/업무확인/결정`이 실측과 일치 — S-102·S-103=REVIEW_NON_FINITE, S-104=REVIEW_NEGATIVE, S-105=REVIEW_PARSE_ERROR. `math.isfinite`·비음수 정책을 자동 유효로 합치지 않음 확인. `ValueError`(값)와 `KeyError`(스키마) 분리 확인.
- **4.2**: 8줄 로그 → **6줄 발췌**(선택 전후 표의 8→6)가 실측 일치. 발췌가 첫 실패(L04–L07)와 직전 경고(L03)+입력 식별(L01)을 보존, 여파(L08)를 제외. build-41/build-42 구분 3줄 출력 일치.
- **4.3**: parse_eta 계약 **6케이스** 출력·assert가 실측 일치(normal→35, boundary_zero→0, unknown→None, negative→ValueError, bad_status→ValueError, missing_key→KeyError). `ETA contract passed` assert 통과.
- **4.5·4.6**(유지분): 0.70 경계 `>`/`>=` 회귀와 3항목 불일치(source_file·build_id·conversion)·변환 검증(12·12.0·공백)이 v2 실측 그대로 연속 실행에서 재확인.

## 6. 판단 지점

1. **4.1·4.2·4.3에 intentional_error 셀 없음**: 새 md의 `## 코드로 이해하기` 코드는 모두 try/except로 예외를 잡아 메시지를 출력하거나(예: `nb-s3-repro`가 `ValueError: unknown ETA is not handled`를 print) 정상/통과한다. 렌더러의 에러 트레이스백 스타일은 `intentional_error` 플래그로 켜지므로, 캐치·출력된 메시지 문자열은 **false**로 뒀다(v2 `nb-s2-excerpt` 선례 준수). `nb-s2-excerpt`의 static_output에 `L05 Traceback (most recent call last):`가 들어가지만 이는 **로그 발췌 문자열의 일부**(L05 접두)이지 uncaught traceback이 아니므로 false 유지.
2. **`nb-s3-wrong` 삭제**: v2가 뒀던 "고쳐진 척 계약 위반" 셀은 새 md 4.3에 상응 코드가 없어 삭제했다(md 정본 — 창작 금지). 대신 새 md의 "미확정 입력은 질문으로 남깁니다" 산문은 `nb-s3-outro` markdown으로 보존.
3. **hard 블록 입도**: top-level 문/빈 줄 경계로만 분할(각 블록 ≥1행, 의미 단위). 여러 줄 리스트·함수 정의는 한 블록으로 유지해 "괄호 맞추기 퍼즐" 방지. `"".join(blocks) == full_solution` 스크립트 검증.
4. **medium distractor 소재**: 이 장 주제 "조용히 틀리는 수정"에서 뽑음 — `repr()` 제거로 형식 은폐(nb-s1-observe), `except ValueError`로 TypeError/KeyError 놓침(nb-s1-parse-check·nb-s1-types), 조건 뒤집기(nb-s2-batch·nb-s3-repro), 경계 `<= 0`으로 0 오거부(nb-s3-fixed), 기대값을 실제에 맞춰 `== 0`으로 굳히기·`pass`로 검증 무력화(nb-s3-contract), 스키마 오류를 값 오류로 바꾸는 키 교체(nb-s1-types).
5. **markdown 셀 병합(§10.1)**: [직전 코드 해설]+[다음 `### 소제목`]+[산문]을 한 셀로 묶되, AI 요청 인용(`nb-s1-md-request`·`nb-s2-md-request`·`nb-s3-md-request`)은 트랙 §5의 블록 분리 원칙대로 독립 markdown 셀로 뒀다.
6. **binds_cells**: 6절 합집합이 노트북 67셀과 정확히 일치(누락·중복 0), 순서가 노트북 순서(부분수열이자 전집합). 4.4·4.5·4.6 binds는 v2 유지.

## 7. 재현 커맨드

```bash
# 4.1/4.2/4.3 코드 출력 실측
/Users/hobongs/Desktop/SsenbAI/tools/viz/.venv/bin/python <scratchpad>/ch4v3/run123.py
# 전체 검증(섹션 id·훅·블록 정합·binds·viz·연속 실행 static_output 23/23)
/Users/hobongs/Desktop/SsenbAI/tools/viz/.venv/bin/python <scratchpad>/ch4v3/verify_all.py
# 신규 viz 렌더
cd _workspace/content/programming/error-to-verification/visualizations/src
/Users/hobongs/Desktop/SsenbAI/tools/viz/.venv/bin/python log-timeline-states.py
/Users/hobongs/Desktop/SsenbAI/tools/viz/.venv/bin/python minimal-repro-states.py
```

---

# v4 재이관 (2026-07-22) — `04_에러에서_검증까지/4.1~4.6.md` 재개선 반영

이 아래가 현행이다. 위 v3 기록은 직전 저작분에 대한 것이다. **리더 정정(2026-07-22)**에 따라 이번 라운드의 성격을 "증분"에서 재점검했다: 각 절 `수정내용.md`의 "기준본"은 우리 v3 산출물이 아니라 별도 확장 계보였고, 4.1·4.2·4.3은 예시(데이터 모델·함수 시그니처)가 v3 산출물과 실질적으로 어긋나 **전면 재이관으로 승격**했다. 4.4·4.5·4.6은 예시가 v4 md와 일치해 **증분(셀 재사용 + 하네스 markdown 삽입)**으로 처리했다. 섹션 id·순서 6개 불변, lesson.json 무변경(status=in_review).

## 1. 모드 판정 (절별)

| 절 | 섹션 id | 판정 | 근거 |
|---|---|---|---|
| 4.1 | anatomy-of-an-error | **전면 재이관** | v3 노트북은 5행(NaN/inf/-1/확인중) + `inspect_distance`(finite/non_negative/REVIEW_*) 확장본. v4 md는 3행(12.5/8.0/확인중) + `can_parse_float`만. 예시 모델 상이. |
| 4.2 | reading-logs | **전면 재이관** | v3는 build-41/`eta_status='unknown'`/`ValueError: unknown ETA`. v4 md는 events_04.csv/`invalid_label='maybe'`/`KeyError: 'maybe'`/features.csv `FileNotFoundError`. 데이터 상이. |
| 4.3 | repro-and-expected | **전면 재이관** | v3는 `parse_eta_current`/`eta_status` 6케이스(ready/unknown/negative/bad_status/missing_key/boundary0). v4 md는 `parse_eta`→`parse_eta_v2`/`eta_minutes` 4조건(numeric/unknown/negative/missing_key). 함수 시그니처·계약 상이. |
| 4.4 | reading-diffs | **증분** | LABEL_TO_ID/`.get(...,0)`/`sorted`/`encode_labels_fixed`/difflib 전부 v4 md와 일치. |
| 4.5 | verify-with-assert | **증분** | 0.70 임곗값 `>`/`>=`, route_transaction v2/v3, weak, boundary(의도적 실패) 전부 일치. |
| 4.6 | when-the-error-repeats | **증분** | source_file/build_id/conversion fingerprint, runtime_after 전부 일치. |

## 2. 노트북 셀 구성 (v3 → v4)

- **총 76셀**(code 22 · md 54). 섹션별 binds: anatomy 15 / reading-logs 10 / repro 14 / reading-diffs 9 / verify-assert 19 / when-repeats 9.
- **재이관 절 재저작 셀(신규 id)**:
  - 4.1(15셀): code 4(`nb-s1-setup`·`nb-s1-observe`·`nb-s1-parse`·`nb-s1-types`) + md 11. v3의 `nb-s1-inspect`(NaN/inf), `nb-s1-md-*`(파싱/유한성/비음수) 계열은 폐기, 새 id로 재구성. `nb-s1-setup`은 md의 단독 실행 setup 셀(shipments 3행 + to_distance + `setup: 3 shipments, parser=to_distance`).
  - 4.2(10셀): code 2(`nb-s2-excerpt` 상태머신 발췌 · `nb-s2-batch` 허용 라벨 검사) + md 8. `docs/runbooks/log-excerpt.md` 5필드·`included/excluded` 정적 요약은 `nb-s2-md-runbook` markdown fenced.
  - 4.3(14셀): code 3(`nb-s3-repro`·`nb-s3-fixed` parse_eta_v2·`nb-s3-contract`) + md 11. `docs/eta-status-contract.md`/`tests/test_eta_minutes.py` `2 failed, 2 passed`·`BLOCKED_BY_DOMAIN_DECISION`은 `nb-s3-md-testlog` markdown fenced(실행 대상 아님). `parse_eta_wrong` 반례는 `nb-s3-outro` markdown fenced(정의만·출력 없음).
- **증분 절 재사용/편집 셀(id 불변)**:
  - 4.4: code 3·md 6 전부 재사용. markdown 2건 편집 — `nb-s4-md-signals`(네 위험 신호 지침 markdown + `review_signals: 4/4 evaluated, 3 flagged, stage=not_run` 정적 로그 삽입), `nb-s4-outro`(짧은 다음 요청 + 4.5 전환 삽입). **신규 셀 0.**
  - 4.5: code 8·md 11 전부 재사용. markdown 4건 편집 — `nb-s5-md-boundary`(`intentional_error: true` 셀 메타 콜아웃), `nb-s5-md-fix`(`>`→`>=` 즉시 회복 문장), `nb-s5-md-limits`(`tests/test_threshold_boundary.py` `before_fix: 1 failed, 4 passed → after_fix: 5 passed` 정적 로그), `nb-s5-md-ai`(짧은 다음 요청 + 4.6 전환). 코드 셀 `nb-s5-boundary`는 이미 `intentional_error: true`(무변경). **신규 셀 0.**
  - 4.6: code 2·md 7 전부 재사용. markdown 2건 편집 — `nb-s6-md-signals`(v2델타 "짧은 증거 메모"를 v4의 `repeated-error-triage` SKILL.md + `scripts/runtime_fingerprint.py` + expected/observed JSON + `runtime_fingerprint: ... result=runtime_target_mismatch` 정적 로그로 대체), `nb-s6-outro`(5장 전환문 삽입). **신규 셀 0.**

## 3. code 셀 변경 여부 / 3변형 재저작

- 재이관 절의 code 9셀(s1 4 · s2 2 · s3 3)만 신규 3변형 저작. 증분 절 code 13셀(s4 3 · s5 8 · s6 2)은 **무변경**(재사용, 변형·static_output·id 불변).
- 3변형 하드 계약 스크립트 검증 통과: 인라인(easy·medium) `blocks==[s.answer for s in slots]`, 각 answer `full.count()==1` + 등장 순서, hard `slots` 1개(answer==full 전체)·`''.join(blocks)==full`, distractor medium만 동수, hints easy=슬롯수/medium=1/hard=0, reveal easy=false·medium/hard=true. **블록 정합 실패 0.**

## 4. static_output 실측 — 연속 실행

- 22개 code 셀을 절 순서로 이어붙여 `tools/viz/.venv/bin/python`(py3.13.3/numpy2.5.1/pandas3.0.3)로 공유 네임스페이스 순차 실행. 각 셀은 `{name}.py` 실파일로 compile해 traceback 행 번호가 셀-로컬. **static_output 불일치 0/22.**
- md ```text와 달라진 점: **없음**. 재이관 셀 9개 출력이 새 md의 ```text와 문자 단위 일치(예: `nb-s2-excerpt` 6줄 발췌, `nb-s3-repro` `ValueError: invalid literal for int() with base 10: 'unknown'`, `nb-s3-contract` `ETA 계약 검증 통과`).
- **의도적 종료 셀**: 재이관 3절(s1/s2/s3)에는 uncaught traceback 셀 **없음**(모두 try/except로 잡아 메시지 출력 또는 assert 통과) — v3 판정과 동일, `intentional_error` 0개. 증분 절의 `nb-s5-rows`·`nb-s5-boundary`·`nb-s6-mismatch`(모두 AssertionError, `intentional_error: true`)는 예외 포획 후 side-effect가 globals에 남아 다음 셀이 정상 실행됨을 연속 실행으로 재확인.
- **traceback 경로 일반화**: 증분 절 3셀(`verify_rows.py`·`verify_threshold.py`·`verify_runtime.py`)만 해당. 파일 경로만 `/home/user/project/{name}.py`로 치환, 행 번호(3·12·23)·앵커·메시지 실측 그대로 — v3 값 그대로 재확인.
- 개념(concept) 좌측 traceback 2건은 실제 실행으로 실측: 4.1 `prepare_features.py`(16/7/2행, 앵커 포함, `ValueError: could not convert string to float: '확인중'`), 4.3 `repro_eta.py`(4/2행, 앵커 포함, `ValueError: invalid literal for int() with base 10: 'unknown'`). 경로만 일반화, 그 외 실측.

## 5. 개념(concept) 재저작 — 4.1/4.2/4.3

- prog-v2 §2 규칙 적용: 훅 3라벨 emphasis 스팬 변환, `### 소제목` 독립 text 블록 + 구분선 `<br>\n\n---\n\n<br>`, 표 remark-gfm 그대로, `> [시각자료 예정]`→visual 블록, 학습목표·스스로 확인하기 0.
- **좌우 역할 분리**: `## 코드로 이해하기`의 실행 코드는 전부 우측 노트북. `## 개념`의 파이썬 코드(make_features/parse_eta 정의)는 좌측에 넣지 않고, 자기documenting traceback ```text + 연결 문장("실행 코드는 우측 노트북에 있습니다")으로 대체(트랙 §3 좌측 code 최소화). 좌우 코드 중복 없음.
- 4.4/4.5/4.6 concept는 v4 md `## 개념`과 소제목·표·구조 일치 확인 → **무변경 재사용**(binds만 갱신, 실제로 동일).

## 6. 시각자료 — 재사용/신규 (절마다 실물 프레임 Read 대조)

| viz id | 판정 | 근거 |
|---|---|---|
| `traceback-read-order-states` (4.1) | **재사용** | `what.webp` 실물이 `prepare_features.py`/`float(row["distance_km"])`/`ValueError: could not convert string to float`로 v4 md 4.1 traceback과 완전 일치, 한글 0. |
| `log-timeline-states` (4.2) | **신규 렌더** | 실물이 v3(`eta_status='unknown'`/`ValueError: unknown ETA`)이라 불일치. SEGS를 events_04.csv/`invalid_label='maybe'`/`KeyError: 'maybe'`/feature_file_not_created로 교체 후 재렌더. 3프레임 Read 자가검수(한글 0·잘림 0). |
| `minimal-repro-states` (4.3) | **신규 렌더** | 실물이 v3(`parse_eta_current({"eta_status": "unknown"})`)이라 불일치. STEPS 라벨을 `parse_eta({"eta_minutes": "unknown"})`, full 상태 오류문을 `ValueError: invalid literal for int(): 'unknown'`으로 교체 후 재렌더. Read 검수. |
| `diff-scope-states` (4.4) | **재사용** | `swallowed.webp` 실물이 `LABEL_TO_ID`/`.get(...,0)`/`sorted`로 v4 md 4.4와 일치(v3 rule #5 Read 확인 계승). |
| `threshold-boundary-states` (4.5) | **재사용** | `gt.webp` 실물이 0.69/0.70/0.71·T-302/303/304·threshold 0.70으로 일치. |
| `repeat-branch-states` (4.6) | **재사용** | `diagnose.webp` 실물이 source_file/build_id 분기로 일치. |

- 신규 렌더는 `tools/viz/.venv/bin/python`으로 `log-timeline-states.py`·`minimal-repro-states.py` 실행(공용 헬퍼 `src/textframe.py` 재사용, vizstyle·각진·고정 캔버스 1280×720). index.json 엔트리는 상태 id·label·alt가 이미 v4 데이터를 기술(FileNotFoundError/KeyError, parse_eta/ValueError)해 무변경.
- 미참조 옛 엔트리(`traceback-layers-states`·`log-triage-states`·`diff-review-states`·`repeat-loop-states`)는 index.json에 남겨 둠(자동 미노출).

## 7. v4 md 누락 검사 (### 소제목·펜스·표 계수 대조)

- 6개 md의 `### 소제목` 총 62/63 반영. **의도적 미반영 1건**: 4.4 `### 우측 노트북의 라벨 계약을 먼저 정의합니다`(전용 `LABEL_TO_ID = {'cat': 0, 'dog': 1}; print("label contract:", ...)` setup 셀). 사유 — 기존 `nb-s4-proposed`(4.4 첫 code 셀)가 상단에서 `LABEL_TO_ID`를 정의해 노트북이 이미 단독 실행 가능하며, 리더 지침 "기존에 이미 LABEL_TO_ID setup이 있으면 재사용(재작성 금지)"에 따라 중복 setup 셀을 추가하지 않음. (4.1은 재이관으로 s1 전 셀을 재작성했으므로 `nb-s1-setup` 전용 셀을 저작 — 대칭 아님이 의도적.)
- 코드 펜스·표는 개념 traceback/로그/diff/JSON, 노트북 code 셀·markdown fenced(SKILL.md·runbook·test log·fingerprint)·표에 모두 반영.

## 8. 판단 지점

1. **모드 승격의 근거**: 4.1/4.2/4.3는 데이터 모델·함수 시그니처가 v3 산출물과 상이(NaN/inf vs 3행, build-41/eta_status vs maybe/KeyError, parse_eta_current 6케이스 vs parse_eta_v2 4조건)해 하네스 증분만으로는 정합 불가 → 리더 지침대로 전면 재이관. 4.4/4.5/4.6은 예시 일치라 증분 유지.
2. **4.6 "짧은 증거 메모" 대체**: v2델타로 들어갔던 `### 반복 진단은 짧은 증거 메모로 남깁니다`(expected/observed 평문 메모)를 v4 md의 `### 실행 대상 불일치 진단을 재사용 스킬로 남깁니다`(SKILL.md + fingerprint JSON + result 로그)로 대체. 같은 데이터(source_file/build_id/conversion)라 정합. 위치는 기존 `nb-s6-md-signals`(good/bad 프롬프트 뒤)를 유지 — v4 md는 SKILL 섹션을 실패/가설 표 직후에 두지만, 셀 이동 churn을 피해 기존 위치의 "재사용 스킬 마무리" 성격으로 배치.
3. **좌측 개념 code 최소화 vs md 충실**: v4 md 개념이 보여 주는 make_features/parse_eta 실행 코드는 좌측에 넣지 않고 traceback+연결문으로 대체(트랙 §3). traceback 자체가 실패 코드 줄을 담아 grounding 유지.
4. **static_output**은 전부 실측 우선(md와 차이 0). 정적 하네스 로그(pytest·hook·fingerprint)는 code 셀이 아니라 markdown fenced(실행 대상 아님, v4 스펙 규칙 2).

---

## 흐름 주석·타입 어노테이션 패스 (2026-07-23, 트랙 표준 §4)

전 code 셀 `full_solution`에 흐름 주석과 `def` 어노테이션을 부여. 4장은 2.4 이후라 어노테이션 적극 대상.

- **주석 추가 셀**: 20 / 22 code 셀. 미부여 2셀은 미니 셀(규칙상 3+행만 필수): `nb-s5-route`(def+return 2행 — 어노테이션만), `nb-s5-weak`(1행). 분포: nb-s3-contract/s4-proposed/s4-fixed/s6-mismatch/s6-after=3, 그 외 대부분 2, 관찰형 미니셀 1.
- **타입 어노테이션 def**: 10개 — `to_distance`(s1-setup), `can_parse_float`(s1-parse, `str->bool`), `parse_eta`(s3-repro, `->int`), `parse_eta_v2`(s3-fixed, `->int|None`), `encode_labels_proposed`/`encode_labels_fixed`(s4, `list[dict]->list[dict]`), `route_transaction`/`_v2`/`_v3`(s5, `score:float,threshold:float=0.70->str`), `normalize_score`(s6-after, `str->int`). difflib 셀(nb-s4-difflib)의 삼중따옴표 문자열 안 `def encode_one`은 diff 입력 데이터라 무수정(출력 보존).
- **슬롯 answer 갱신**: 1건 — `nb-s5-route` medium 슬롯 `def route_transaction(score, threshold=0.70):` → `def route_transaction(score: float, threshold: float = 0.70) -> str:`. block_split.blocks·앵커 유일성 재보장, distractor(미어노테이션 decoy)·hints·reveal 불변.

### intentional_error 셀 traceback 처리 — **재실측(re-measurement) 채택**

주석을 assert 위에 넣어 실패 라인이 밀렸으므로, 주석 위치 보존 대신 **traceback을 재실측해 행 번호를 갱신**했다(리더 지침의 두 선택지 중 재실측). 저작 시 원본을 만든 하네스를 역설계해 바이트 재현을 먼저 확인한 뒤 신규 코드에 동일 적용:
- 하네스: 셀 소스를 `compile(src, fname, "exec")`(fname=일반화 경로) + linecache 등록으로 셀-로컬 행번호·3.11+ 앵커(`^^^`) 재현, 의존 심볼은 `init_globals`로 주입(행수 무영향), 셀 프레임만 남겨 클린 단일 프레임 출력. `nb-s5-boundary`는 `route_transaction`(nb-s5-route)을 의존으로 주입해야 재현됨.
- **경로 일반화 유지**: 실행 경로 → `/home/user/project/{verify_rows,verify_threshold,verify_runtime}.py`. 행번호·앵커·메시지·프레임 순서·경로 외 텍스트는 실측 그대로.
- **갱신된 행 번호**(주석 삽입 수만큼 이동, 앵커·나머지 전부 불변):
  - `nb-s5-rows`(verify_rows.py): line 3 → **4** (assert 위 주석 1개).
  - `nb-s5-boundary`(verify_threshold.py): line 12 → **14** (assert 위 주석 2개; 루프 출력 3행은 불변).
  - `nb-s6-mismatch`(verify_runtime.py): line 23 → **26** (assert 위 주석 3개; 앞 print 4행 불변).
  - 세 변형(easy/medium/hard) static_output 동일 갱신. 검증 환경 py3.13.3.

- **검증 ①~⑤**: ① JSON 유효 ② 블록 정합 0 위반(전 변형) ③ 연속 실행 static_output — 비에러 19셀 바이트 일치·변경 0, 에러 3셀 재실측 반영 ④ 슬롯 id(binds) 불변 ⑤ 주석 없는 3+행 셀 0.
- **markdown fenced 예시**: `>` 인용 프롬프트/콘솔 예시(md30), 1행 오답 예시(md38, 산문이 결함 명시), assert 대비 예시(md62·64, 이미 투명·주석 존재)는 무수정. 정적 하네스 로그/JSON은 무수정.
- **금지 준수**: 로직·데이터·비에러 출력·셀 배열·distractors·hints·reveal 무변경, lesson.json 무변경, 담당 밖 무수정. 미러·시드 미실행(리더 일괄).
