# notes — programming/python-bridge (2장 파이썬 브리지)

## 2026-07-19 2장 개념 본문 저작

산출물: `concept.json` 6절(블록 168개) + frames viz 5종(15프레임) + 소스 5개 + 공용 헬퍼 1개.
`notebook.json`은 스펙 §6(스키마 블로커)에 따라 저작하지 않았다. `lesson.json`은 `metadata.status`만 `draft` → `in_review`로 변경.

이 장은 이후 모든 장의 **코드 읽기 전제**라서 트랙 표준 §3의 [코드 → 출력 → 해설] 리듬을 좌측에서 온전히 썼다(스펙 §3 마지막 항목 — 개념 전용 저작). 모든 예제 데이터는 순수 문법 연습이 되지 않도록 **행/레코드/컬럼 맥락**(센서 관측 행 `id`·`city`·`temp`, LLM API 응답, 점수 리스트)으로 통일했고, 절이 진행되며 같은 `rows` 데이터가 재등장하도록 묶었다.

### 섹션별 콘텐츠 축 적용/생략

| 절 | ①개념 | ②AI 연결 | ③표기 차이 | ④코드 | ⑤실무 |
|---|---|---|---|---|---|
| 1 variables-and-types | 변수·4개 기본 타입·None | 파일에서 읽은 학습 데이터·API 토큰 수·설정값이 전부 타입 확인에서 시작 | 생략(수식 없음) | 5개(변수/타입 `+`/문자열 max 함정/ValueError/None·bool) | csv는 숫자도 문자열, `"nan"` 문자열 결측 |
| 2 lists-and-dicts | 리스트·딕셔너리·중첩 | LLM 응답 JSON 파싱, 설정 딕셔너리, pandas DataFrame의 전신 | 생략 | 5개(리스트/딕셔너리/list of dict/중첩 응답/KeyError) | `len()` 행수 검증, `.get()` 기본값의 위험 |
| 3 loops-and-conditionals | for·if/elif/else·누적기 | 결측 행 제거·길이 필터·라벨 카운트 전처리 스크립트 | 생략 | 4개(for/분기 순서/필터링/반복 중 remove 함정) | 필터 뒤 원본·잔여 행수 대조 습관, pandas·SQL WHERE의 전신 |
| 4 functions-and-return | def·return·기본값·검증 단위 | "함수 하나만 고쳐 줘"가 "스크립트 개선해 줘"보다 안전한 이유 | 생략 | 4개(정의/return vs print/기본값/assert+경계 입력) | 기본값이 결측을 조용히 채우는 위험, 빈 입력 경계 |
| 5 comprehensions | 리스트·딕셔너리 컴프리헨션, 읽는 순서 | AI 생성 전처리 코드에 이 한 줄이 흔함 — 못 읽으면 검증 불가 | 생략 | 4개(대응/뒤 if 필터/앞 if-else 치환/dict comp) | 한 줄일수록 사라진 행이 안 보임 → 개수 확인, 중첩은 AI에게 for문 환원 요청 |
| 6 ai-link-explain-and-verify | 설명 = 확인할 주장 목록 | 절 전체가 AI 연결 | 생략 | 3개(AI 코드 실행 대조/부수효과 확인/고친 함수+assert) | 요청의 확인 항목이 그대로 `assert`가 되는 흐름 |

축 ③(수학 표기 vs 코드 표기)은 6절 모두 생략 — 이 장에 수식이 없어 대응시킬 표기가 없다. 전 절 `body.katex: false`, `formula` 블록 0개(트랙 표준 §3 기본값).

### 범위 판단

- **5절 절제(목차 정본 "읽을 수 있을 만큼만")**: 중첩 컴프리헨션·다중 `for`·`zip`/`enumerate` 결합은 전부 배제했다. 마지막 소제목 `### 여기서 멈춥니다`에서 그 경계를 명시적으로 선언하고, 중첩을 만났을 때의 대응을 "AI에게 for문으로 풀어 달라고 요청"으로 안내했다. 딕셔너리 컴프리헨션은 실무 코드 읽기 빈도가 높아 기본형 1개만 포함했다.
- **4장(에러 구조)과의 중복 회피**: 1절 `ValueError`·2절 `KeyError`·4절 `ZeroDivisionError` traceback을 실측으로 실었지만, 세 층 읽기·발췌·재현 방법은 다루지 않고 "4장에서 다룹니다"로 넘겼다. 여기서는 "타입/키/경계가 여기서 드러난다"는 데이터 관점만 쓴다.
- **6장 pandas와의 관계**: 2절 viz 해설과 마무리에서 "pandas가 이 구조를 표로 다듬은 것"이라고만 연결하고 pandas 문법은 쓰지 않았다.
- **얕은 복사 성질의 나선**: 1절 흔한 오해에서 예고 → 2절 흔한 오해에서 재예고 → 6절에서 AI 코드의 실제 부수효과로 회수한다(의도된 반복).
- **용어 첫 등장 한 줄 풀이**: 변수·타입·형변환·슬라이싱·누적기·인자·함수·컴프리헨션·중첩·들여쓰기·`continue`·`isinstance`를 첫 등장 자리에서 한 줄로 풀었다.

### AI 대화 예시(6절) — §5 규약 적용

- 요청/AI 응답/해설을 **각각 독립 text 블록**으로 분리(콜아웃에 산문 미혼입).
- 나쁜 요청("이 코드 뭐 하는 건지 설명해줘") ↔ 좋은 요청(입력 명시·확인 항목 번호 지정·답 형식 지정·불필요 내용 제외)을 짝으로 제시하고, 무엇이 추가됐는지를 해설 블록에서 네 가지로 짚었다.
- **의도적 오류 해소**: AI 응답 예시의 주장 3개 중 ①(2행이 된다) ②(float 변환된다)는 거짓, ③(원본 미수정)은 절반만 참이다. 응답 블록 직후 해설에서 "학습을 위해 어긋나는 부분이 일부러 들어 있다"고 먼저 밝히고, 이어지는 code 블록 2개의 실측 출력으로 각 주장의 참거짓을 하나씩 판정한 뒤, 마지막 code 블록에서 세 주장을 모두 만족하는 고친 함수 + `assert` 3줄로 닫았다 — 학습자가 틀린 코드를 정답으로 기억한 채 떠나지 않도록 정정 코드를 반드시 뒤에 두었다.
- 특정 상용 제품명·UI 의존 없음("AI 코딩 도구"로 일반화).

### 시각자료 — 난점 → 표현 → 상태

난점 스캔에서 6절을 훑어 "코드+출력만으로는 안 잡히는 지점"만 골랐다. 5개 절에 1개씩, 6절은 0개다.

1. **`text-vs-number-states`** (1절, 3상태) — 난점: `"9"`가 `9`보다 크다는 결과를 코드 출력만 보면 오타로 오해한다. 표현: 값 격자 + 타입 배지 + 결과 띠(§6 "숫자 격자" 계보). `text`(문자열 열 활성, `max() -> "9"`) → `number`(정수 열 활성, `max() -> 10`) → `compare`(양쪽 동시). 본문 code `looks_like_number.py`의 값·출력과 동일.
2. **`record-shapes-states`** (2절, 3상태) — 난점: "표 = 리스트 안의 딕셔너리"라는 대응이 코드만으로는 머릿속에서 표로 복원되지 않는다. 표현: 숫자/문자 격자 + 코드 대응(§6 DataFrame 매핑). `table`(표만) → `python`(표+코드, list→행순서/dict→컬럼명 라벨) → `access`(`rows[1]["city"]`가 표 칸과 코드 줄을 동시 강조). 본문 `rows.py`와 동일 데이터.
3. **`filter-trace-states`** (3절, 4상태) — 난점: 반복이 "도는" 과정과 누적기가 자라는 시점이 정적 코드에서 보이지 않는다. 특히 조건 불일치 회전에서 **아무 일도 일어나지 않는다**는 사실이 "행이 삭제된다"는 오개념으로 굳는다. 표현: 행 격자 + 현재 행 포커스 + 누적기 상자를 회전별 상태로 분해. `pass1`→`pass2`(SKIP, 누적기 정지)→`pass3`→`done`(3행 in, 2값 out). 본문 `filter.py`와 동일.
4. **`return-vs-print-states`** (4절, 2상태) — 난점: 화면에 답이 보이는데 변수는 `None`인 상황이 글로는 안 잡힌다. 표현: 박스-화살표 다이어그램(§6 흐름·구조). `print`(값이 화면 상자로 빠지고 `return None`이 돌아옴 → `a + 1 -> TypeError`) vs `return`(값이 호출자로 되돌아와 `b + give(50) -> 30.0`으로 재사용). 본문 `return_vs_print.py`의 값(20.0/None/30.0)과 결속.
5. **`comprehension-map-states`** (5절, 3상태) — 난점: 컴프리헨션이 새 문법으로 보이고, for문의 어느 조각이 어디로 갔는지 대응이 안 잡힌다. 표현: 2블록 코드 + 조각 단위 색 띠 + 대응 화살표(§6 diff 읽기 계보). `loop` → `comprehension` → `mapping`(append 안의 식 → 앞쪽, `for` 줄 → 뒤쪽). 본문 `comprehension.py`와 동일하며 결과 `[22, 24, 20]`도 실측 일치.

**viz 0개 절과 사유**
- 6절 ai-link-explain-and-verify — 이 절의 학습 포인트는 "주장 ↔ 실측 출력의 대조"이고, 그 대조는 AI 응답 블록과 바로 아래 code 블록 출력이 이미 나란히 보여 준다. 도식화하면 주장 3개와 판정 3개를 옮겨 적은 표가 되어 정보량이 본문보다 적다(트랙 표준 §3 "visual 0개 허용 폭이 넓다").

디자인: 전 프레임 `tools/viz/DESIGN.md` 팔레트 상수, **프레임 내 한글 0**, 각진 `Rectangle`(joinstyle=miter), 다중 상태 고정 캔버스 1280×720(`bbox_inches` 미사용 — 상태 간 크기 흔들림 방지). 고정폭은 DejaVu Sans Mono, 라벨은 DejaVu Sans. 공용 헬퍼 `src/textframe.py`는 4장(error-to-verification)에서 그대로 가져왔다.
`comprehension-map-states.py`의 조각 좌표 계산에 쓰는 mono 문자폭 상수는 실제 렌더를 측정해 `CW = 0.996`(0..100 좌표계, fontsize 16)으로 고정했다 — 추정값으로는 조각 띠가 어긋난다.

렌더: `tools/viz/.venv/bin/python <src>.py` (반드시 `src/` 디렉토리에서 실행 — `textframe` import 때문).
`scripts/sync-viz-assets.py`는 담당 디렉토리 밖(`frontend/public/`)을 건드리므로 실행하지 않았다(스펙 §6 — 리더 일괄).
15프레임 전부 Read로 자가 검수했다(한글 유입 없음, 잘림 없음, 좌우 대칭, 본문 수치와 결속).

### code 블록 static_output 검증

전 **25개** 블록을 `tools/viz/.venv/bin/python`(Python 3.13.3)으로 실제 실행해 대조했다. 검증 스크립트는 concept.json에서 code를 추출·파일로 저장·실행·정규화·비교하며, 결과는 **25/25 PASS**. 구조 규칙(section_id/title 정합, 훅 TL;DR 존재, 소제목·콜아웃 블록 독립성, `katex:false`인데 `$...$` 사용 여부, visual↔index.json viz 실재·`bound_section` 일치, 프레임·소스 파일 실재)도 같은 스크립트에서 함께 점검해 위반 0.

**traceback 경로 일반화(실측 일치의 유일한 예외 — 트랙 표준 §4)**: 3개 블록(`convert.py` ValueError, `parse_response.py` KeyError, `average.py` ZeroDivisionError)의 **파일 경로만** `/home/user/project/{name}.py`로 치환했다. 행 번호·앵커(`~~~^^^`)·메시지 본문·프레임 순서는 실측 그대로다. 표준 라이브러리 프레임이 등장하는 traceback은 이 장에 없다.

**파이썬 버전 의존 항목(3.13.3 기준):**
- 앵커(`~~~^^^`, `~~~~~~~~~~~~^~~~~~~~~~~~~`) 표시는 3.11+에서만 나온다. 3.10 이하에서는 해당 줄이 없다.
- `average.py`의 최심 프레임 앵커는 나눗셈 전체를 덮는 형태(`~~~~~~~~~~~~^~~~~~~~~~~~~`)로 찍혔다 — 실측 그대로다.
- `round()`는 은행가 반올림이라 `round(21.5) == 22`, `round(19.8) == 20`이다(5절 `[22, 24, 20]`). 이 값은 파이썬 3 공통 동작이며 viz `comprehension` 상태 캡션과도 일치시켰다.
- 딕셔너리 키 순서 유지(`list(row.keys())` → `['id', 'city', 'temp']`)는 3.7+ 보장 동작이다.

### 판단이 필요했던 지점

1. **한 줄 정리 개수** — 1·3·4·5절은 소제목이 4개 이상이라 트랙 표준 §3 예외(3개까지)를 적용했다. 2절은 2개, 종합 절인 6절은 1개로 줄였다.
2. **문자열 `max()` 예제 선택** — "숫자처럼 보이는 문자열"의 위험을 보이는 방법으로 `sum()` 실패(에러로 끝남)보다 `max()`의 조용한 오답을 골랐다. 트랙 정체성(§1 "조용히 틀리는 코드")에 더 맞고, 에러 처리로 흐르지 않기 때문이다. 5절 컴프리헨션이 아직 안 나온 시점이라 변환 예제는 리터럴 리스트 2개를 나란히 두는 형태로 썼다.
3. **`bool("nan")` 포함 여부** — 결측이 `"nan"` 문자열로 저장된 파일이 실무에서 흔하고, 이것이 조건문에서 참이 되는 사고가 잦아 1절 `missing.py`에 넣었다. 다만 `float("nan")`·NaN 전파는 수학 트랙·9장 소관이라 언급만 하지 않고 문자열 사례로만 한정했다.
4. **6절 AI 응답 예시의 오류 개수** — 주장 3개 중 2개를 명백한 거짓, 1개를 "절반만 참"으로 설계했다. 전부 거짓이면 "AI는 못 믿는다" 톤(§8 반려 사유)으로 읽히고, 하나만 거짓이면 대조 훈련의 밀도가 낮아진다. 절반만 참인 항목(`out is rows`는 False인데 원본 딕셔너리는 변경됨)은 얕은 복사 나선을 회수하는 자리이기도 하다.
5. **에러로 끝나는 code 블록 배치** — 절마다 최대 1개로 제한했다(1·2·4절). 문법 입문 장에서 실패 출력이 반복되면 "파이썬은 자꾸 터지는 언어"라는 인상이 남기 때문에, 실패는 그 절의 개념이 실무에서 처음 드러나는 자리에만 두고 나머지는 정상 출력으로 구성했다.

### 미해결 / 후속

- 실습 노트북(`notebook.json`)은 스키마 블로커 해소 후 별도 저작. 트랙 표준 §7 기준 이 장은 **독립형**(개념별 자기완결 셀)이며, 좌우 코드 중복을 피하려면 우측 셀은 본문에서 쓴 `rows`·`temps` 데이터를 이어받되 **다른 과제**(예: 도시별 개수 세기, 결측 채우기 함수 완성)로 구성해야 한다.
- `scripts/sync-viz-assets.py` 실행(`frontend/public/` 미러) 및 curriculum.json status 반영은 리더 일괄 작업으로 남겨 둔다.

---

## 2026-07-19 2장 실습 노트북(notebook.json) 저작

산출물: `notebook.json` — **code 셀 6개 + markdown 셀 7개(도입 1 + 절 접착 6)**. 전 셀 `stack: "python"`, `role: "practice"`, **easy·medium·hard 3변형**(구현 1개 = 순차 배치, 탭 셀 0). `intentional_error`는 전 셀 `false`.

이 장은 트랙 표준 §7 **독립형**이므로 연속성 규칙(이어붙여 실행되는 단일 스크립트)을 적용하지 않았다. 각 셀이 자기 데이터를 스스로 만들고 **단독 실행**되며, markdown 셀은 서사 접착이 아니라 "이 셀에서 무엇을 왜 하는지"만 1~2문장으로 안내한다(좌측 개념 재설명 없음). 도입 markdown 셀에 독립형이라는 사실과 난이도 순차 졸업 규칙을 밝혔다.

### 셀 구성

| # | id | 학습 목표 | easy 빈칸 | medium 빈칸(+오답) | hard 블록 |
|---|---|---|---|---|---|
| 1 | `cell-config-types` | 문자열 설정값의 명시적 float/int 변환, 미변환 값과 대조 | 2 | 3(+3) | 4 |
| 2 | `cell-run-records` | 딕셔너리 리스트 인덱스·키 접근, `.get()` 기본값 | 2 | 3(+3) | 4 |
| 3 | `cell-label-counts` | 딕셔너리 카운터 + `continue`, 총합 대조 | 2 | 3(+3) | 4 |
| 4 | `cell-accuracy-fn` | 기본값 인자로 0 나누기 경계 방어 + `assert` | 2 | 3(+3) | 4 |
| 5 | `cell-clean-labels` | 컴프리헨션 정규화·필터 + 개수 대조 + dict comp | 2 | 3(+3) | 4 |
| 6 | `cell-summarize-runs` | 필터·최댓값 탐색·평균을 한 함수로 + 빈 결과 경계 | 2 | 3(+3) | 5 |

### 좌우 중복 회피

좌측 `concept.json`의 code 블록 25개는 **센서 관측 행**(`city`/`temp`), LLM 응답 딕셔너리, 점수 리스트를 쓴다. 우측은 전부 **모델 학습 실험 기록** 축으로 갈아탔다 — 실험 설정(`lr`/`epochs`/`steps_per_epoch`), 실행 결과 레코드(`run-a/b/c`, `acc`), 이미지 라벨 목록(`cat`/`dog`/`bird`), 학습률 트라이얼(`lr-1e-3` …). 과제도 다르다:

- 좌측 "문자열 `max()`의 조용한 오답" ↔ 우측 "문자열 × 정수가 반복이 되는 조용한 오답 + 총 스텝 계산"
- 좌측 "결측 온도 필터링(리스트 누적)" ↔ 우측 "라벨 카운트(딕셔너리 누적) + `continue`로 제외한 만큼 총합이 어긋남"
- 좌측 "화씨→섭씨 변환·`clean_temp` 기본값" ↔ 우측 "정확도 함수의 0 나누기 경계 + `default`로 '0%'와 '계산 불가' 구분"
- 좌측 "온도 반올림/도시 필터 컴프리헨션" ↔ 우측 "라벨 문자열 `strip().lower()` 정규화 + 공백-only 제거 + 길이 dict comp"
- 6번 셀(요약 함수)은 좌측에 대응 블록이 없는 신규 종합 과제다.

검증 스크립트가 라인 단위 겹침(12자 초과 라인 3개 이상 공유)까지 자동 대조했고 **겹침 0**이다.

### 블록 정합 — 렌더러 실제 계약(스펙 §2 정정본) 적용

- **easy·medium = 인라인 모드**: `slots[]`가 드롭 위치를 정하므로 `block_split.blocks == [s.answer for s in slots]`로 정확히 맞췄다(전체 타일링 금지 — 갈 곳 없는 팔레트 블록 방지).
- **hard = 전체 재구성 모드**: `slots`는 1개이고 `answer == full_solution`(렌더러 `isWholeCell` 판별 조건). 블록은 `full_solution` 안에 **순서대로·비중첩** 등장하며, 블록이 덮지 않은 잔여는 **공백·빈 줄뿐**이도록 구성했다(검증 스크립트가 잔여 문자를 리포트).
- **슬롯 앵커 불변식**: 렌더러 `CodeSkeleton.buildSegments`가 `full.indexOf(answer, cursor)`로 순차 검색하므로 ① `slots[]`를 코드 등장 순서대로 나열하고 ② 모든 슬롯 정답에 대해 `full_solution.count(answer) == 1`을 강제했다. 특히 `best.get("f1")`와 `best.get("f1", 0.0)`은 서로의 접두이므로 **긴 쪽만 슬롯으로 쓰고** 짧은 쪽은 고정 문맥으로 남겼다(짧은 쪽을 슬롯으로 쓰면 앞자리에 먼저 걸려 빈칸이 엉뚱한 곳에 뚫린다).
- `reveal_on_complete`: easy `false`, medium/hard `true`. hints: easy = 슬롯 수 동수(2개), medium = 1개, hard = 없음.

### distractor 설계 (medium — 정답 N개당 오답 N개)

문법 오류·무관 코드는 배제하고 **그럴듯하게 틀린 것**만 썼다(subjects/01 §5 계열의 "조용히 틀리는 코드").

| 셀 | 오답 | 재현하는 오개념 |
|---|---|---|
| types | `int(cfg["lr"])` / `float(cfg["epochs"])` / `epochs * cfg["steps_per_epoch"]` | 변환 함수 짝 오인, 문자열 × 정수 = 반복(조용한 오답) |
| records | `runs[2]` / `runs[1]["name"]` / `best["f1"]` | 0-기반 인덱스 off-by-one, 음수 인덱스 대신 고정 인덱스, `.get()` 기본값 대신 KeyError |
| counts | `break` / `counts[label] + 1` / `len(counts.values())` | `continue`↔`break` 혼동, 최초 키 KeyError, 합계 대신 종류 수 |
| accuracy | `default=0.0` / `if correct == 0:` / `return None` | 기본값이 "정확도 0%"를 위장, 방어할 분모를 분자로 착각, 호출자 기본값 무시 |
| comprehension | `name.lower()` / `if name != ""` / `{... for name in raw}` | 공백 미제거, 공백-only 행 통과, 정제 전 원본으로 요약(정제 결과 유실) |
| summarize | `if r["acc"] > min_acc` / `if r["acc"] < best["acc"]:` / `sum(accs) / len(runs)` | 경계값 탈락, 최고↔최저 뒤바꿈, **필터 후 합을 필터 전 개수로 나눠 평균 왜곡** |

### 검증

- 실행: `tools/viz/.venv/bin/python`(Python 3.13.3). 셀별 단독 실행 스크립트를 만들어 실행하고 `static_output`을 문자 단위 대조 — **6/6 PASS**(세 변형이 같은 `full_solution`을 공유하므로 변형 18개 전부 동일 출력으로 검증).
  - 실행/생성: `python3 <scratch>/ch2nb_run.py` → `python3 <scratch>/ch2nb_build.py`
  - 검증: `python3 <scratch>/ch2nb_validate.py` → `ALL CHECKS PASS`
- 검증 스크립트가 확인한 항목: JSON 유효성 · cell id 유일성 · 스택 enum 19종 내(`tensorflow` 미사용) · role enum · practice 3변형 필수 · 필수 필드 5종 · `full_solution` AST 파싱 · 변형 간 `full_solution` 동일 · easy 빈칸 < medium 빈칸 · `reveal_on_complete` 값 · distractors medium 전용 + 개수 == 정답 블록 수 + 정답과 불일치 · hints 개수 관례 · **모드 판별(easy/medium 인라인, hard whole)** · 인라인 `blocks == slot answers` · 슬롯 유일성·순차 검색·id 중복 · hard 블록 순서·비중첩·잔여 코드 0·입도 하한 · static_output 실측 일치 · 좌측 concept 코드 중복(전문·라인 단위).
- 난수·외부 파일·네트워크 없음(데이터는 전부 셀 안 리터럴). 이미지 출력 셀 없음.

### 판단이 필요했던 지점

1. **독립형에서 markdown 셀을 쓸지** — §7의 접착 셀 규칙은 흐름형 하드 규칙이지만, 셀 6개가 아무 안내 없이 이어지면 "왜 지금 이걸 하는지"가 사라진다. 서사 접착이 아니라 **절 표지**(`## 1. 설정값을 숫자로 바꾸기`) 용도로 6개를 넣었고, 좌측 개념 재설명은 하지 않았다.
2. **의도적 에러 셀 미배치** — 좌측 본문이 이미 `ValueError`·`KeyError`·`ZeroDivisionError` traceback을 실었고, 에러 구조 읽기·재현은 4장 소관이다(장 경계 존중). 대신 4번 셀에서 0 나누기를 **터뜨리지 않고 방어하는** 쪽으로 다뤘다.
3. **`lambda` 배제** — 6번 셀 최댓값 탐색을 `max(..., key=lambda ...)` 대신 명시적 for 루프로 썼다. 2장 범위에 `lambda`가 없고, 루프로 쓰면 3번 셀의 누적기 패턴을 회수한다.
4. **중첩 컴프리헨션 배제** — 좌측 5절이 "여기서 멈춥니다"로 그은 경계를 우측도 지켰다. 5번 셀은 필터 하나 + dict comp 기본형까지만.
5. **hard 블록 입도** — 스펙 §11.3에 따라 최소 1행·의미 단위로 잡았다. 4번 셀은 `def` 헤더+가드(3행) / 정상 반환(1행) / 호출부 / 검증부로 쪼개 "가드와 본 계산이 별개 결정"이라는 점이 배치에서 드러나게 했다. 인자·딕셔너리 항목 단위 분해는 하지 않았다.
6. **후속 메모와 스펙의 관계** — 앞 회차 notes의 "우측 셀은 본문의 `rows`·`temps` 데이터를 이어받되 다른 과제로" 메모는, 스펙 §4(다른 데이터·다른 과제)가 더 강한 요구여서 **데이터까지 실험 기록 축으로 교체**하는 쪽으로 갱신했다(메모 폐기).

`lesson.json`은 `manifest.notebook`만 추가했고 다른 필드는 건드리지 않았다.


---

## `binds_cells` 절↔셀 바인딩 (2026-07-20, B안 계약)

`concept.json` 각 절에 `binds_cells`를 저작해 섹션 페이지(`/lessons/{id}/s/{no}`)에서 그 절의 실습을 만나게 했다.
매핑 근거는 **셀 `learning_objective` ↔ 절 제목·본문의 학습 목표 일치**이며, markdown 셀은 계약 §3에 따라 **바로 뒤 코드 셀과 같은 절**(마무리 markdown은 직전 코드 셀의 절)에 붙였다.

### 절 → 셀 매핑

| # | 절 | 바인딩된 셀 |
|---|---|---|
| 1 | 변수와 타입 — 숫자, 문자열, 참거짓 (`variables-and-types`) | `cell-intro` · `cell-md-types` · `cell-config-types` |
| 2 | 리스트와 딕셔너리 — 데이터를 담는 기본 구조 (`lists-and-dicts`) | `cell-md-records` · `cell-run-records` |
| 3 | 반복문과 조건문 — 행을 하나씩 판단하기 (`loops-and-conditionals`) | `cell-md-count` · `cell-label-counts` |
| 4 | 함수와 반환 — 같은 처리를 재사용하기 (`functions-and-return`) | `cell-md-function` · `cell-accuracy-fn` |
| 5 | 컴프리헨션 — 읽을 수 있을 만큼만 익히기 (`comprehensions`) | `cell-md-comprehension` · `cell-clean-labels` |
| 6 | AI 연결 — AI가 만든 파이썬 코드의 흐름 설명시키고 검증하기 (`ai-link-explain-and-verify`) | `cell-md-summarize` · `cell-summarize-runs` |

### 판단이 필요했던 지점

- **6절(AI 연결)에 `cell-md-summarize`+`cell-summarize-runs`를 붙인 것은 순서대로가 아니라 판단의 결과다.** 이 셀의 지배적 개념은 "필터·반복·함수·기본값을 한 함수로 묶기"여서 내용만 보면 4절(함수와 반환)에 가깝다. 그러나 4절에 붙이면 절 순서대로 이어붙인 바인딩이 노트북 셀 순서의 부분수열이 아니게 된다(계약 §4 위반: 12·13번 셀이 10·11번보다 앞서게 됨). 5절(컴프리헨션)에 붙이면 이미 `cell-clean-labels`가 그 절의 정확한 실습인데 종합 셀이 컴프리헨션 연습처럼 오독된다. 6절은 "설명에서 뽑은 주장을 실행 결과와 대조한다"는 절이고, 이 셀도 **정상 입력과 빈 결과 두 경우를 함께 출력해 함수의 주장을 대조**시키므로 종합·검증 성격이 맞아 6절로 정했다.
- 1절에는 노트북 표지 셀 `cell-intro`가 함께 붙는다(첫 코드 셀의 도입 역할).

---

# v2 전면 재저작 (2026-07-20) — 새 학습자료 이관

소스: `~/Desktop/ssenbai_학습자료/프로그래밍.데이터 for 인공지능/02_파이썬_브리지/2.1.md ~ 2.6.md`
표준: `prog-v2-spec.md`(리더 배포) §0~§10. 위쪽 v1 메모는 폐기된 이전 저작분에 대한 것이며, 아래가 현재 산출물의 정본 메모다.
`concept.json`·`notebook.json`·`visualizations/`는 이 자료로 **교체**했다(부분 보완 아님).

## 절별 이관 결과

| 절 | 섹션 id | concept 블록(소제목) | 노트북 셀(code/md) | viz |
|---|---|---|---|---|
| 2.1 | `variables-and-types` | 32 (6) | 7 (3/4) | text-vs-number-states |
| 2.2 | `lists-and-dicts` | 31 (6) | 7 (3/4) | record-shapes-states |
| 2.3 | `loops-and-conditionals` | 33 (7) | 5 (2/3) | filter-trace-states |
| 2.4 | `functions-and-return` | 35 (7) | 6 (3/3) | return-vs-print-states |
| 2.5 | `comprehensions` | 35 (6) | 5 (2/3) | comprehension-map-states |
| 2.6 | `ai-link-explain-and-verify` | 9 (1) | 16 (6/10) | claim-verify-pipeline-states |

합계: concept 175블록(코드 54 · visual 6) / 노트북 47셀(code 19 · markdown 28) / 코드 셀 변형 57개(19×3).
섹션 id·순서는 `curriculum.json` programming 트랙 `sub_topics[].section_id`를 그대로 사용했다(변경 없음).

## 판단 지점

1. **개념 파트의 코드 블록을 좌측에 남긴 것** — 스펙 §2는 "개념 파트에 파이썬 코드가 있으면(드묾) 좌측 code 블록을 최소화"하라고 한다. 그러나 2장은 파일럿(6장, 절당 0~2개)과 달리 **절당 10~11개**이고, 그 코드가 곧 문법 설명 자체다(`items[-1]`, `bool("False")`, `.copy()` 얕은 복사 등 3~8줄짜리 관용구). 전부 노트북으로 옮기면 좌측이 "문법을 말로만 설명하는 글 벽"이 되고 md 구조가 무너진다. 결정적으로 **좌측 코드와 우측 노트북 코드는 하나도 겹치지 않는다** — 좌측은 문법 단위 최소 예제, 우측은 4~6행 주문 데이터를 정제·검증하는 연속 파이프라인이다. 트랙 표준 §3의 반려 사유("같은 코드가 좌·우에 중복 등장")에 해당하지 않으므로 md 그대로 유지했다. 검수자가 다르게 판단하면 좌측 코드 블록 수를 줄이는 방향으로 조정 가능하다.
2. **2.6의 시각자료 메모 위치** — 메모(`> [시각자료 예정 | 2D AI 설명 검증 파이프라인]`)가 md의 **코드 파트**(주문표 아래)에 있으나, `visual` 블록은 concept flow에만 존재할 수 있다. 2.6 개념 파트가 31줄로 매우 얇은 점도 고려해 **concept flow 마지막**("답을 …다섯 주장으로 바꿉니다" 직후)에 배치했다. 주문표 자체는 다른 절과 동일하게 노트북 도입 md 셀에 두었다.
3. **2.6 첫 코드 블록의 중복 제거** — md는 버그 함수 `def summarize_paid`를 블록 1(정의만)과 블록 2(정의+데이터+실행)에 두 번 싣는다. 노트북은 하나의 연속 스크립트이므로 `nb-s6-buggy-def`(정의, 출력 없음)와 `nb-s6-run-buggy`(데이터+실행)로 나눠 정의 중복을 없앴다. 실행 결과는 md와 동일하다.
4. **`orders` 재정의를 그대로 유지** — `nb-s2-deep`과 `nb-s6-fixed`는 md대로 `orders` 리터럴을 다시 선언한다. 이는 중복이 아니라 **필수**다. 앞 셀(`nb-s2-shallow`·`nb-s6-run-buggy`)이 원본 딕셔너리를 오염시키므로(`needs_review`·`amount` 키 추가), 재선언하지 않으면 뒤 셀의 출력이 md와 달라진다. 두 지점의 md 접착 셀에 재선언 사유를 한 문장으로 밝혔다.
5. **`한 줄 정리` 콜아웃 미생성** — §10.4에 따라 md에 없으므로 만들지 않았다. md의 `> **이 절의 결론**`은 §2·§3에 따라 각 절 노트북의 마지막 markdown 셀에 두었고, `### 데이터 출처`도 같은 셀에 두었다.
6. **`nb-s6-empty-input`의 medium 빈칸 수** — 이 셀의 `full_solution`은 md 원문 그대로 `print(summarize_paid([]))` 한 줄이라 슬롯을 2개 이상 만들 수 없다. easy/medium 모두 슬롯 1개이며, 난이도 축 (b)(오답 블록)만으로 변별한다(medium distractor 1개). 스펙 §3-1의 "medium 빈칸↑"을 만족하지 못하는 유일한 셀이며, 억지로 줄을 늘리는 것은 §8 창작 금지에 걸리므로 현행 유지했다. 검증 스크립트에서 WARN으로 노출된다.
7. **개념 flow `code` 블록의 절 내 연속** — md가 그렇게 쓴 대로, 한 절 안의 개념 코드 블록은 앞 블록의 변수를 이어받는 곳이 있다(2.3의 `quantities`, 2.5의 `orders`·`paid_ids`·`pairs`). 절을 넘는 연속은 없다. `static_output`은 **절 단위로 이어붙여 실행한 실측**이다.

## static_output 실측 검증

- 실행 인터프리터: `tools/viz/.venv/bin/python` (Python 3.13.3). 이 장은 순수 파이썬만 쓰므로 numpy/pandas 버전 의존 없음.
- **노트북**: 47셀 중 code 19셀의 `full_solution`을 **절 순서대로 하나의 네임스페이스에서 연속 실행**해 각 셀의 stdout을 채취했다. 의도적 종료 셀(3개)은 예외를 잡고 같은 네임스페이스로 이어 실행했다(트랙 표준 §7의 분할 실행에 해당).
- **개념**: 54개 flow code 블록을 **절 단위 연속 실행**으로 채취했다.
- **md 대비 차이는 traceback 6곳뿐이다.** md는 모두 `  ...`로 프레임을 생략했으나, 우리 표준은 실측 전문을 요구하므로 실제 traceback으로 교체했다. 그 외 stdout은 md의 ```text 블록과 **문자 단위로 100% 일치**했다(개념 50/50, 노트북 19/19).
  - 개념: 2.1 `ValueError: invalid literal for int()` · 2.2 `KeyError: 'coupon_code'` · 2.3 `NameError: name 'paid_total'` · 2.4 `ZeroDivisionError: division by zero`
  - 노트북: `nb-s4-bad-input`(`ValueError: quantity must be positive`) · `nb-s6-empty-input`(`UnboundLocalError`) · `nb-s6-unknown`(`ValueError: is_paid must be 'true' or 'false'`)
- **traceback 경로 일반화**: 파일 경로만 `/home/user/project/{name}.py`로 치환했다. 행 번호·앵커(`~~~^^^`)·메시지·프레임 순서는 실측 그대로다. 프레임 파일명은 그 코드를 담은 셀의 의미로 지었다 — `parse_quantity.py`, `read_order.py`, `sum_amounts.py`, `mean_empty.py`, `net_amount.py`, `check_bad_order.py`, `summarize_paid.py`, `check_empty.py`, `summarize_paid_fixed.py`, `check_unknown.py`. 여러 셀에 걸친 traceback(예: `check_bad_order.py` → `net_amount.py`)은 함수를 정의한 셀의 파일명이 두 번째 프레임에 나타난다.
- **앵커 없는 traceback은 정상이다**: 2.1의 `ValueError`는 `~~~^^^` 앵커 줄이 없다. 문제 표현식이 줄 전체를 덮으면 CPython이 앵커를 생략하기 때문이며(트랙 표준 §4), 누락이 아니다.
- 난수·외부 파일·네트워크 없음(전 데이터가 코드 안 리터럴). 3변형은 같은 `full_solution`·`static_output`을 공유한다.

## 시각자료

기존 5개 viz(`text-vs-number-states`·`record-shapes-states`·`filter-trace-states`·`return-vs-print-states`·`comprehension-map-states`)의 프레임을 실물로 열어 확인한 결과, **모두 폐기된 v1 예제 데이터(기온 21.5/19.8, 화씨 변환 `(f-32)*5/9`, `id/city/temp` 표, `round(t)`)에 묶여 있어 §10.5에 따라 재사용 불가**로 판정했다. 새 md는 전 절이 주문 데이터를 쓴다. **id를 유지한 채 전량 재렌더**(src 재작성 포함)해 미참조 엔트리가 생기지 않게 했고, 2.6용으로 `claim-verify-pipeline-states`를 신설했다. `filter-trace-states`는 상태 구성도 바뀌어(루프 회전 추적 → 판단 지점 분기) 구 프레임 파일 4개를 삭제했다.

| viz id | 난점 | 표현(트랙 표준 §6) | 상태 | 신규/재사용 |
|---|---|---|---|---|
| `text-vs-number-states` | 같은 값이 타입에 따라 다른 답에 도달하고 **에러가 안 난다** | 박스-화살표 분기 | number / text / compare | 재렌더(신규 내용) |
| `record-shapes-states` | 표 ↔ 리스트+딕셔너리 대응과 `orders[1]["item"]` 2단 경로 | 숫자 격자(고정폭 표) + 행·열 띠 | table / python / access | 재렌더(신규 내용) |
| `filter-trace-states` | 한 행이 **첫 제외 사유 하나에만** 집계된다 | 박스-화살표 파이프라인 | gates / pass / excluded | 재렌더(상태 재설계) |
| `return-vs-print-states` | 화면에 보이는 값과 손에 쥔 값이 다르다 | 박스-화살표 경로 대비 | print / return | 재렌더(신규 내용) |
| `comprehension-map-states` | for문 세 조각이 한 줄의 어느 자리로 가는가 | 고정폭 코드 + 조각 띠 + 대응 화살표 | loop / comprehension / mapping | 재렌더(신규 데이터) |
| `claim-verify-pipeline-states` | 설명 → 판정 가능한 주장 → 증거 대조 → 판정 | 파이프라인 격자(주장 열 ↔ 증거 열) | claims / verify / verdict | **신규** |

- 렌더: `tools/viz/.venv/bin/python .../visualizations/src/{viz_id}.py`. 공용 헬퍼는 기존 `src/textframe.py`(vizstyle 팔레트 상속, 고정 캔버스 1280×720, `bbox_inches` 미사용).
- 전 프레임(17장)을 Read로 열어 자가 검수했다. 한글 유입 0, 각진 형태·고대비 유지, 잘림·치우침 교정 3회(`text-vs-number` 부제 겹침, `record-shapes` access 상태의 표 관통 화살표 → 행/열 마커로 교체, `claim-verify` PASS/FAIL 우측 잘림 → 열 폭 축소).
- **`claim-verify-pipeline-states`의 판정은 실측에 결속돼 있다** — verdict 상태의 PASS/FAIL은 `nb-s6-run-buggy`·`nb-s6-empty-input`의 실제 출력에서 나온 값이다(다섯 주장 중 "테스트 주문 제외"만 PASS, `total: 0`·`original keys: [..., "amount"]`·`UnboundLocalError`가 나머지 넷을 FAIL로 만든다).
- 한 viz는 concept flow의 `visual` 블록 하나로만 배치했다(뷰어 중복 없음).

## 검증 (스펙 §7 — 스크립트, 총 1107건 통과 / FAIL 0 / WARN 1)

| 항목 | 결과 |
|---|---|
| JSON 유효성 3종 | 통과 |
| 섹션 id·순서·개수 == `curriculum.json` | 통과(6/6 일치) |
| 훅 3라벨 전 절 존재 / 학습목표·스스로 확인하기 0 | 통과 |
| flow 배타(`depth`·`body_md`·`media`·`summary`·`code_illustration` 부재) | 통과 |
| flow 블록 형식(text·visual 해설·code AST·viz 실재) | 통과 |
| 제한 스타일 스팬 enum / `style=`·원시 hex 부재 | 통과 |
| 구현 1개·`stack` enum(`python`)·`role`·3변형 | 통과(19셀) |
| 블록 정합 — easy/medium `blocks == [s.answer]`, hard 결합 == `full_solution` | 통과(57변형) |
| 슬롯 앵커 유일성(`count == 1`) + 등장 순서 | 통과 |
| distractor medium 전용·정답 수와 동수 | 통과 |
| hints(easy=슬롯 수 / medium=1 / hard 없음)·`reveal_on_complete` | 통과 |
| medium 빈칸 증가 | 18/19 통과, `nb-s6-empty-input` WARN(판단 지점 6) |
| **연속 실행 `static_output` 대조 — 노트북 19셀** | 통과(전 셀 문자 일치) |
| **연속 실행 `static_output` 대조 — 개념 54블록** | 통과 |
| `intentional_error` ↔ traceback 정합 | 통과(3셀) |
| `binds_cells` 합집합 == 전 셀 id(누락·중복 0) | 통과(47/47) |
| `binds_cells` 순서 부분수열 / 셀당 절 1개 | 통과 |
| viz 참조 실재·프레임 파일 실재·`src` 실재·`bound_section` 정합·alt·label | 통과(6 viz / 17 프레임) |
| GIF 부재 / 미참조 프레임 파일 0 | 통과 |
| `lesson.json` status `in_review`·manifest 4종 | 통과(무변경) |

담당 디렉토리 밖은 수정하지 않았다(`curriculum.json`·`frontend/`·다른 레슨 무변경). 프론트 미러(`sync-viz-assets.py`)는 리더 일괄 소관이라 실행하지 않았다.


---

## 델타 이관 (2026-07-21) — 절 2.6 `ai-link-explain-and-verify`

정규화 대조로 델타 확정. 취지(수정내용.md): 하네스 구조 제거, 함수 흐름·반환값·입력 불변·경계값 판단만 유지.

**바뀐 블록/셀 수**
- concept.json: 3개 text 블록 신규 추가(0 삭제). viz 블록 뒤에 구분선(`<br>---<br>`) + `### 반복 설명도 같은 검증 항목으로 확인합니다` 소제목 + 본문 문단. 기존 concept에 이 소제목이 누락돼 있었음(md 개념부 §"반복 설명도…" 반영). 소제목 2개가 되므로 §2b 구분선 리듬 적용.
- notebook.json: 무변경. md 코드부 프로세스·python 블록 전부와 기존 셀이 일치. 기존 노트북에만 있는 접착 문구(도입 흐름 개요, "다음 셀은 의도적으로 실패합니다", "앞 셀에서 버그 함수가 amount 키를 남겼으므로 orders 재생성" 연속성 노트)는 §7 노트북 접착층이며 md에 없어도 보존.

**출력 실측 차이**: 없음. 연속 실행 결과 — nb-s6-buggy-def/run-buggy/fixed/assert = static_output 문자 단위 일치. 의도적 에러 셀 2개: nb-s6-empty-input(선행 stdout `selected: 0` + `UnboundLocalError` 메시지 일치), nb-s6-unknown(선행 stdout 없음 + `ValueError: is_paid must be 'true' or 'false'` 일치). traceback 경로·앵커 프레임은 2026-07-20 실측분(경로 `/home/user/project/*.py` 일반화)으로 이 셀들은 미변경이라 유지.

**viz 판단**: `claim-verify-pipeline-states` 재사용. 새 md 메모는 코드부(합성 주문표 아래)에 위치하나, 우리 아키텍처상 visual은 개념 flow(좌측 페인) 소유이므로 개념부 유지. 3상태(claims/verify/verdict) = 메모(다섯 주장→증거 대조→판정) 정합. 프레임 Read로 확인(한글 없음, PASS/FAIL 카드).

**판단 지점**: viz는 소제목1(판정 항목 묻기)을 그림으로 마무리하는 위치가 자연스러워 기존 위치 유지하고, 신규 `### 반복 설명도` 소제목을 viz 뒤 구분선 다음에 배치.


---

# v3 전면 재이관 (2026-07-21, 담당 A)

새 `02_파이썬_브리지/2.1~2.6.md` 기준으로 concept.json·notebook.json을 전면 교체. 이전 산출물은 구 md 기반(개념부에 code 블록 다수, 소제목 상이)이라 stale였다.

## 장 전체 판단
- **2.1~2.5 재저작**: 개념부(하나의 body.flow, 훅 합성 — 새 2.1~2.5 md에 훅 인용 없음 → 개념 내용을 3라벨로 충실 변환) + 노트북(python code 셀 3변형 + markdown 접착). 좌측 개념부에는 code 블록 0(트랙 §3 좌우 역할 분리 — 새 개념 md에 파이썬 코드 없음, 2.3·2.5의 ```text 의사표기만 text 블록으로).
- **2.6 유지 재사용**: 수정내용.md가 "2.6 본문·노트북 변경 없음(유지 판정)"이라 명시. 기존 concept 섹션(ai-link-explain-and-verify) + 노트북 셀(nb-s6-*)을 **그대로 재사용**했다. 기존 산출물이 새 2.6 md와 정합함을 확인(TL;DR/소제목/AI 요청 인용/버그 함수/assert 일치). 재사용 셀도 연속 실행에 포함해 재검증.
- **viz**: 새 md에서 `> [시각자료]` 메모는 **2.6 한 곳뿐**(grep). 2.1~2.5 개념 flow의 visual 블록 제거(index.json 엔트리 text-vs-number-states 등 5개 보존, 미참조=미노출). 2.6 `claim-verify-pipeline-states` 재사용 — 프레임 3장(claims/verify/verdict) 실물 Read로 새 md 정합 확인: 다섯 주장(false rows/test dropped/total 28500/input unchanged/empty→0), 증거(ids/O-1005 not in/total:0/original keys[..amount]/UnboundLocalError), 판정 = 테스트 주문 제외만 PASS·나머지 4 FAIL. 새 md 2.6 서술과 완전 일치.

## static_output 실측 (v3 규칙 6, tools/viz/.venv py3.13.3 / numpy2.5.1 / pandas3.0.3)
- 절별로 code 셀 full_solution을 순서대로 이어붙여 공유 네임스페이스에서 연속 실행 → 비오류 셀 전부 **바이트 단위 일치**. md ```text와 차이 없음.
- **오류 셀 traceback = md와 다름(실측 채택)**: md는 오류 셀 출력을 축약(예: 2.1 `ValueError: invalid literal...` 한 줄, 2.2 `KeyError: 'customer_id'` 한 줄, 2.4 예외 한 줄, 2.6 `Traceback...\n  ...`). 검증 환경에서 **실제 전체 traceback**을 subprocess로 측정해 채택하고, **경로만** `/home/user/project/{name}.py`로 일반화(트랙 §4). 모듈 프레임 행번호는 셀 상대(각 오류 셀의 실패문이 셀 line 1)로 두고, 함수 프레임 행번호는 실측 유지(discounted_amount.py raise = line 3/5). 앵커(`~~~^^^`)·소스행·메시지는 실측 그대로. 대상 8셀: nb-s1-err-empty/err-three, nb-s2-keyerror, nb-s4-err-range/err-none/err-missing, nb-s6-empty-input, nb-s6-unknown.
  - int("") / int("three"): 실패문이 줄 전체를 덮어 앵커 `~~~^^^^` 표시됨(정상).

## 수정내용.md '검증 기록' 재검산 (v3 규칙 7)
- 2.1 total 7,500(3*2500) ✔ / 2.3 두 정책 처리1·제외3·오류1·합계8,000 ✔(A counts 1 3 1 8000) / 2.4 할인율0.2→8,000(10000*0.8) ✔ / 2.5 두 표현 합계20,000 ✔ / 2.6 합계28,500(24000+4500) ✔
모두 실측과 일치.

## 절별 셀 구성 (code / markdown, 변형 3)
- 2.1: code 6(raw-types·convert·bool·err-empty·err-three·outside) + md 6
- 2.2: code 4(index·keyerror·shallow·rowcopy) + md 5
- 2.3: code 4(data·compare·counts·break) + md 5
- 2.4: code 6(func·printreturn·err-range·err-none·err-missing·verify) + md 6
- 2.5: code 3(compare·longform·dictdup) + md 4
- 2.6: (재사용) code 6 + md 10
code 29 / markdown 36 / 총 65. binds 합집합==전 셀(누락·중복 0), 순서 부분수열.

## 판단 지점
- 오류 셀도 role=practice 3변형 필수(subjects/01)라, 1~2행짜리 셀은 easy/medium 1슬롯 + medium distractor 1(그럴듯한 오개념: `int("0")`·`.get()`·in-range 값), hard 1블록으로 최소 구성.
- distractor 소재는 오개념 재현: 문자열 곱셈(`quantity_text * price`), `bool(str)` 참, 얕은복사 alias(`= orders`), 원본 직접 변경(`order[..]=`), `is`/`==` 혼동, 조건 순서 뒤바꿈.
- 두 컴프리헨션 절(2.5)에서 동일 라인 `    if order["status"] == "paid":`이 2회 등장 → 슬롯 앵커 유일성 위배 소지. 해당 라인은 슬롯으로 쓰지 않고 append 대상 라인만 슬롯화(유일).

### 2026-07-21 리더 검증 보정
- `nb-s3-compare` medium 슬롯 순서가 문서 등장 순서(렌더러 순차 앵커 계약)와 어긋나 재정렬(continue → canceled → quantity==0). blocks 동기화.


# v4 전면 재이관 (2026-07-22, 담당 A)

새 v4 학습자료(`.../02_파이썬_브리지/2.1~2.6.md` + `수정내용.md`) 기준으로 concept.json·notebook.json을 전면 재저작했다. 기존 산출물은 옛 버전 데이터("3"/2500/O201)를 써 새 md("2"/12000/O-1001~O-1006/28500)와 어긋났으므로 prog-v4 §5 "code 셀이 실제로 바뀐 경우" 규칙에 따라 셀·3변형·static_output을 전부 재저작했다(id는 새 md 흐름에 맞춰 nb-s{N}-* 로 재부여). 빌더: `scratchpad/pb_build.py`(공유 네임스페이스 연속 실행으로 static_output 자동 산출 — 검증기 §6과 동일 방식), 에러 트레이스백: `scratchpad/pb_capture_err.py`(subprocess 실측 + 경로 `/home/user/project/{name}.py` 일반화).

## 절별 요약 (concept 블록 / 노트북 셀 code+md / viz)

- **2.1 variables-and-types**: concept 20블록(훅+소제목 6 + 산문/표 + viz 1). 노트북 10셀(code 4: read/err-empty/clean/verify, md 6). viz `text-vs-number-states` 재사용(S1 concept). intentional_error: nb-s1-err-empty(int 빈문자열 ValueError). static_output 실측 = md ```text와 전부 일치(22/12000500/True, rows 4->4, paid total 28500).
- **2.2 lists-and-dicts**: concept 18블록(소제목 6 + viz 1). 노트북 11셀(code 5: keyerror/bad/good/obj/verify, md 6). viz `record-shapes-states` 재사용. intentional_error: nb-s2-keyerror(KeyError). `docs/order-record.md`는 markdown 셀 ```markdown fenced. 실측 일치(second row differs True, shallow tags shared True, independent False, original preserved).
- **2.3 loops-and-conditionals**: concept 20블록(소제목 7 + viz 1). 노트북 7셀(code 3: classify/verify/set, md 4). viz `filter-trace-states` 재사용. 에러셀 없음(md 코드부에 raise 없음 — NameError는 개념부라 좌측 산문으로). 실측 일치(kept O-1001/O-1003, excluded {2,1,1}, paid total 28500, union 6/intersection 0/matches input True).
- **2.4 functions-and-return**: concept 22블록(소제목 7 + viz 1). 노트북 14셀(code 6: mean-empty/mean-fixed/net/verify/bad/recovered, md 8). viz `return-vs-print-states` 재사용. intentional_error 2: nb-s4-mean-empty(ZeroDivisionError, 개념부 경계입력), nb-s4-bad(net_amount ValueError, 코드부). v4 증분 반영: nb-s4-recovered(`{**bad_order,"quantity":1}` → `recovered amount: 10800`), tests 파일(`tests/test_order_amount.py` 5테스트 + `1 failed, 4 passed → 5 passed` 정적 로그)는 nb-s4-md-tests markdown ```python/```text fenced(실행 대상 아님). 실측 일치(usable [21600,4500], total 26100).
- **2.5 comprehensions**: concept 22블록(소제목 6 + viz 1 + ```text 의사표기 3). 노트북 7셀(code 3: paidrows/long/equiv, md 4). viz `comprehension-map-states` 재사용. 에러셀 없음. 실측 일치(rows 5->2, same result True, paid total 28500, duplicate_keys 1, rows->keys 3->2).
- **2.6 ai-link-explain-and-verify**: concept 12블록(소제목 2 + viz 1). 노트북 12셀(code 5: buggy/empty/fixed/assert/unknown, md 7). viz `claim-verify-pipeline-states` 재사용. intentional_error 2: nb-s6-empty(UnboundLocalError), nb-s6-unknown(ValueError). v4 증분 반영: 다섯 주장 표·`AGENTS.md/CLAUDE.md` 4줄·`docs/order-function-contract.md` 등 공유 자산 트리·계약-코드-테스트 `MISMATCH/STOP` 표·unified diff는 nb-s6-md-claims/md-diff markdown ```text/표/```diff fenced(실행 대상 아님). buggy 셀(nb-s6-buggy)은 정상처럼 끝나므로(출력 `total: 0`, 트레이스백 아님) intentional_error=false — 렌더러 계약(`static_output이 에러로 끝나는가`)과 정합. 실측 일치(buggy total 0, fixed 28500, empty {orders:[],total:0}).

## v4 하네스 증분 반영 확인

- 2.1 관찰 카드 표(파이썬 타입/원문 값/업무 의미/아직 미확정): nb-s1-md-card 마크다운 표.
- 2.4 recovery 셀·`recovered amount: 10800`·5테스트·`1 failed, 4 passed → 5 passed`: 반영.
- 2.6 AGENTS.md/CLAUDE.md 4줄·문서 트리·MISMATCH/STOP·diff·다섯 주장 표: 반영(markdown fenced).
- 훅: 6절 모두 새 md TL;DR 3라벨을 emphasis 스팬+em dash로 변환, 문장 내용 md 그대로(구 합성 훅 "1.6의 데이터 계약을 값 하나의 계약으로…" 등 폐기).

## static_output 실측 차이

- md ```text와 달라진 실측 없음 — 6절 26개 code 셀 전부 공유 네임스페이스 연속 실행 결과가 md ```text와 문자 단위 일치. pandas/버전 의존 표기 해당 없음(2장 순수 파이썬).

## intentional_error / traceback 실측

- 우발적 raise 6셀(err-empty·keyerror·mean-empty·bad·s6-empty·s6-unknown) 모두 subprocess 실측 트레이스백. 파일 경로만 `/home/user/project/{name}.py`로 일반화(행번호·앵커 `~~~^^^`·메시지 실측 그대로). nb-s4-bad는 net_amount이 이전 셀 정의라, 실측 트레이스백은 net_amount 정의를 포함한 자기완결 파일로 재현(두 프레임 모두 net_amount.py) — 노트북 단일 파일 모델과 정합.

## viz 판정

- 6개 기존 엔트리(text-vs-number/record-shapes/filter-trace/return-vs-print/comprehension-map/claim-verify) 전부 **재사용**. src .py grep + 프레임 실물 Read(compare.webp·verdict.webp) 대조 결과 새 md 데이터(12000→15000/120003000, O-1001~O-1005, not_paid 2/test 1/non_positive 1, get_amount 24000→27000, with_tax 컴프리헨션, 5주장 중 test-order만 PASS)와 완전 일치. 신규 렌더·index.json 수정 없음. 6절 모두 `> [시각자료 예정]` 메모 존재 → 각 concept 섹션에 visual 블록 1개 배치(math-track §4.4 상태별 문단 분리 준수). 프레임 전부 ASCII·1280×720·상태 2~4.

## 판단 지점

- **좌우 역할 분리(track §3)**: 개념부 python 예시(2.1~2.5 각 10여 개)는 좌측에 코드 없이 산문+```text 의사표기로만 남기고, 시연/흐름 코드는 우측 노트북이 소유. 우측 노트북 = md `## 코드로 이해하기`의 코드부 블록 전량 + 디버깅 학습용 intentional_error 셀(개념부의 int("")·KeyError·mean([]) 포함). 좌우 코드 중복 없음.
- **새 md 없는 셀 폐기**: 구 notebook의 raw-types/convert/bool/outside/err-three(int("three")) 등은 새 md 2.1에 없거나(int("three") 부재) 옛 데이터 기반이라 미이관. 구 2.4 err-range/none/missing(discount_rate 필수화 TypeError 등)도 새 md가 discount_rate 기본값 0.0로 되돌리고 코드부 raise를 quantity ValueError·경계 mean ZeroDivisionError로 한정하여 폐기.
- **검증기 새-md 누락 검사 GAP 2건은 false positive**: 2.2 block2(`print("row objects differ:"...`)·2.4 block3(`recovered_order = {**bad_order, "quantity": 1}`)은 첫 줄에 `"`가 있어, 검증기 norm이 공백만 제거하고 JSON 이스케이프(`\"`)는 풀지 않아 매칭 실패. 두 블록 모두 nb-s2-obj·nb-s4-recovered로 **실재하며 출력 실측 완료**(검증기 §6 통과). 첫 줄에 큰따옴표가 있는 코드부 블록은 구조적으로 이 검사를 통과할 수 없음(검증기 한계). 나머지 24/26 codepart-py 및 63/63 ### 헤드 정상 계수.
- 재현 커맨드: `tools/viz/.venv/bin/python scratchpad/prog_v4_verify.py python-bridge` → RESULT: PASS (code cells=26, total cells=61).


---

## 2026-07-23 흐름 주석·타입 어노테이션 패스 (트랙 표준 §4)

우측 노트북 code 셀의 흐름 주석 + **2.4(함수 계약)~2.6 def 시그니처 타입 어노테이션**을 보강했다. 2.1~2.3은 파이썬 입문 초반이라 어노테이션 없이 흐름 주석만(스펙 §2), 2.4부터 적극 부여.

- **주석 추가 셀: 23/26**. 생략 3개는 모두 1~2행 미니 오류 셀(nb-s1-err-empty 2행·nb-s2-keyerror 2행·nb-s6-empty 1행) — 스펙 §1 "1~2행 0~1개" + ⑤ "3행 이상만 필수" 대상 밖. 3행 이상 code 셀 주석 누락 **0**.
- **어노테이션 부여 def: 5** — nb-s4-mean-empty `def mean(values: list[float]) -> float`(방어 없는 버전), nb-s4-mean-fixed `-> float | None`(계약이 정직해짐), nb-s4-net `def net_amount(order: dict) -> int | None`, nb-s6-buggy·nb-s6-fixed `def summarize_paid(orders: list[dict]) -> dict`. 전부 builtin 제네릭/`| None`만 사용(런타임 평가 안전, NameError 없음). 변수 어노테이션은 과용 방지로 미부여.
- **easy/medium 슬롯 answer 갱신: 0**. 시그니처 어노테이션을 붙인 def 라인·인라인 주석을 넣은 라인은 모두 슬롯 answer가 아니었음 → easy/medium 슬롯·block_split(인라인 blocks==answers)·앵커 유일성 불변. (hard 1슬롯 answer는 설계상 ==full로 갱신, 23셀.)
- **의도적 종료(traceback) 셀의 행번호 불변 제약(하드)**: nb-s4-bad·nb-s6-empty·nb-s6-unknown의 traceback은 각각 nb-s4-net·nb-s6-buggy·nb-s6-fixed의 **def를 자기완결 파일로 재구성**해 실측된 것이라(파일 경로만 `/home/user/project/*.py` 일반화, 행번호·앵커 실측), 그 def의 **행 수·표시 소스행이 바뀌면 downstream traceback이 깨진다**. 따라서:
  - 세 def(net_amount·summarize_paid buggy/fixed) **내부에는 새 줄을 추가하지 않고**(시그니처 어노테이션은 라인 수·표시 무영향), 표시되지 않는 비-슬롯 라인에만 **인라인 주석**(net: 할인율 가드/gross, fixed: 값 검증/미결제 가드, buggy: for 루프)을 달았다. traceback에 표시되는 raise/return 소스행(net line10, buggy return line16, fixed raise line8)은 한 글자도 손대지 않음.
  - 흐름 설명이 더 필요한 부분은 def **밖의 trailing 영역**(orders 리터럴·실행/결과 print) 위에 독립 주석으로 배치 — 재구성 파일에 포함되지 않아 안전.
  - 미니 오류 셀 3개(err-empty·keyerror·s6-empty)는 표시 라인이 곧 슬롯이라 주석 삽입 시 행번호/표시행이 바뀌므로 주석 생략(2행 이하, 스펙 허용).
- **재검증**: 비오류 20셀은 공유 네임스페이스 연속 실행, 오류 6셀은 def 재구성 서브프로세스 실측(경로 일반화) — static_output **26/26 문자 단위 일치**. 백업 대조로 static_output·easy/medium 슬롯·distractors·hints·reveal·intentional_error·markdown **전부 불변**. concept.json(코드부 없음 — text/visual만; 컴프리헨션 의사표기·diff fence는 스펙 §5 제외 대상)·lesson.json 무변경.
