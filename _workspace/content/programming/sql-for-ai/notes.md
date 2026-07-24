# notes — programming/sql-for-ai (8장 SQL for AI)

## 2026-07-19 8장 개념 본문 저작

산출물: `concept.json` 6절(블록 155개) + frames viz 6종(16프레임) + 소스 7개(공용 헬퍼 `sqlframe.py` 포함).
`notebook.json`은 스펙 §6에 따라 저작하지 않았다(스키마 블로커).

### 장 전체 설계 — 공유 스키마 연속성

트랙 표준 §7의 "공유 스키마형"에 맞춰 **1절에서 만든 세 테이블(`users` 5행 / `items` 4행 / `events` 12행)을 6절 끝까지 그대로** 쓴다. 파이썬 내장 `sqlite3` 인메모리 DB로 만들고, 모든 질의는 방언 중립 표준 SQL이다(예외: 없음 — `sqlite_master` 같은 제품 고유 테이블은 쓰지 않았다).

- 데이터는 2026-02 한 달치로 설계했고 예측 시점(cutoff)은 `2026-02-15`다. 5·6절의 시간 윈도우 서사가 성립하도록 **cutoff 전후에 조회·구매가 모두 존재**하게 배치했다(1번 유저: 전 2회 조회 + 후 1회 조회, 후 1회 구매 → 누수 대비가 숫자 하나로 드러남).
- `users`의 5번 유저는 `country`가 `NULL`이고 이벤트가 0건이다. 이 한 행이 1절(NULL 비교), 2절(LEFT/INNER 차이), 3절(`COUNT(*)` vs `COUNT(열)`), 6절(행 수 검증)에서 반복해 쓰인다 — 절 간 연속성의 축.
- 4번 유저는 cutoff 이전 조회 1건 + 구매 없음(`y=0`)이다. 5절 최종 학습 테이블이 "조회가 있으면 무조건 구매"라는 비현실적 완전분리로 보이지 않게 하려고 넣은 행이다.

### 섹션별 콘텐츠 축 적용/생략

| 절 | ①개념 | ②AI 연결 | ③표기 차이 | ④코드 | ⑤실무 |
|---|---|---|---|---|---|
| 1 select-and-where | 스키마 → SELECT/WHERE/NULL | AI에게 SQL 시킬 때 첫 입력은 스키마(없는 열 지어내기 방지) | 생략 — 수식 없음 | 5개(DDL·INSERT·show 헬퍼·WHERE·NULL 대비) | `SELECT *`를 학습 테이블에 쓰지 않는 이유 |
| 2 joins | INNER/LEFT/ON vs WHERE/1:N | 학습 테이블의 뼈대가 JOIN | 생략 | 5개(INNER·행수대비·ON조건·WHERE함정·팬아웃) | JOIN 전후 행 수 비교 습관 |
| 3 group-by | 묶기+집계함수·HAVING | 행동 피처가 이 문장 하나로 생성됨 | 생략 | 5개(COUNT·다중집계·COUNT(*)vs열·HAVING·JOIN+GROUP) | 5천만 행을 내려받지 않고 DB에서 줄이기 |
| 4 cte-and-subquery | 서브쿼리 vs CTE·단계 검증 | 긴 질의를 CTE로 요청하는 프롬프트(나쁜/좋은 짝) | 생략 | 3개(IN 서브쿼리·CTE·단계별 행수) | 각 단계 기대 행 수를 먼저 말하기 |
| 5 time-windows | 예측 시점·피처창/라벨창 | 시점 기준 데이터셋 구성 = 추천·이탈·구매 예측 공통 | 생략 | 4개(cutoff 없음·있음·라벨·최종표) | 7장 누수 회수 + 9장 분리 설계 예고 |
| 6 reviewing-ai-sql | 행수→JOIN→시점 3질문 리뷰 | 절 전체가 AI 산출물 검증(요청/응답/재요청) | 생략 | 3개(결함 질의·행수 진단·수정본) | 검증 기준을 요청에 넣어야 판정이 가능 |

축 ③(수학 표기 vs 코드 표기)은 6절 모두 생략했다 — 이 장에 수식이 없다. `body.katex`는 전 절 `false`, `formula` 블록 0개(트랙 표준 §3 기본값).

**누수 나선(7.6 → 8.5·8.6 → 9.3)**: 5절 도입에서 7장 라벨 누수를 1문장으로 회수하고, SQL 고유의 형태("시점 조건을 빠뜨리면 미래가 섞인다")로 전개한 뒤 마무리에서 9장 분리 설계를 예고했다. 6절은 그 누수를 AI 산출물 리뷰 장면으로 한 번 더 실전화하고, 마무리에서 9장으로 넘긴다.

### 시각자료 — 난점 → 표현 → 상태

난점 스캔에서 6절을 훑어 "그림이 있어야 명확해지는 지점"을 골랐다. 결과적으로 6절 모두 1개씩이 되었지만 기계 배치가 아니라 지점별 판단의 결과다(0개로 둘 만한 절이 없었다 — 이 장의 난점은 전부 §6 표현 매핑의 "표·JOIN·구조·흐름"에 정확히 해당한다).

1. **`schema-tables-states`** (1절, 2상태) — 난점: SQL 입문의 첫 장벽은 문법이 아니라 "지금 어떤 테이블에 뭐가 있는지" 머릿속에 없는 상태. 표현: 테이블 구조 격자 + 키 화살표. `tables`(세 표의 열) → `keys`(events.user_id→users, events.item_id→items). 2절 JOIN이 "이 화살표를 따라가는 연산"임을 선반영.
2. **`join-rows-states`** (2절, 4상태) — 난점: JOIN을 "옆으로 붙이기"로 이해하면 행 수 변화가 안 보인다. 표현: 두 원본 표 → 결과 표 상태 전환(트랙 표준 §6 지정). `tables`(5행+4행, "몇 행 나올까?") → `inner`(4행, 유저 4·5 소멸) → `left`(6행, NULL 2행) → `fanout`(user 1 두 행). 프레임 숫자는 본문 `left-on-condition` 출력과 동일.
3. **`group-by-states`** (3절, 3상태) — 난점: 결과가 왜 짧아지는지, "묶는다"가 무엇인지. 표현: 행 격자 → 묶음 → 집계 결과. `rows`(12행) → `buckets`(user_id별 4묶음 + 묶음별 행 수) → `agg`(COUNT(*) 4행). 결과 표는 본문 `count-per-user` 출력과 동일.
4. **`cte-steps-states`** (4절, 2상태) — 난점: "왜 굳이 나누나"가 안 와닿는다. 표현: 박스-화살표 + 단계별 행 수 배지. `one-shot`(확인 지점 없음) vs `staged`(4행→3행→5행). 배지 숫자는 본문 `step-counts`(4, 3)·`cte-steps`(5행) 실측과 동일.
5. **`time-window-states`** (5절, 3상태) — 난점: "미래가 섞인다"가 질의문만으로는 안 보인다. 표현: 시간축 다이어그램 + 창 전환. `leaky`(창 없음, 02-18 조회 유입, n_view=3) → `windowed`(cutoff 이전만, n_view=2) → `labeled`(피처창+라벨창). 마커 위치는 events 12행의 실제 `ts`와 동일.
6. **`sql-review-states`** (6절, 3상태) — 난점: 결과가 나오는 질의는 "맞아 보인다", 어느 줄부터 볼지 순서가 없다. 표현: 고정폭 SQL 텍스트 + 확인 포인트 마커(4장 `diff-review-states` 계보). `query`(features?/label?/join? 표시) → `join`(INNER 줄, 5명→4행) → `window`(ts 조건 부재). 프레임의 SQL은 본문 `ai-query` 블록과 동일(들여쓰기만 프레임 폭 조정).

디자인: 전 프레임 vizstyle 팔레트 상수(DESIGN.md), 프레임 내 한글 0, 각진 `Rectangle`, 다중 상태 고정 캔버스 1280×720(`bbox_inches` 미사용, 상태별 동일 `ylim`). 고정폭 텍스트·표 셀은 DejaVu Sans Mono, 라벨은 DejaVu Sans.
공용 헬퍼는 `src/sqlframe.py`(4장 `textframe.py`를 표 격자·박스·화살표로 확장 — 다른 장 재사용 가능). `canvas(ylim=…)` 인자를 추가해 상태 간 프레임 크기를 고정했다.

렌더: `tools/viz/.venv/bin/python <src>.py` (src 디렉토리에서 실행 — `sqlframe` import 때문).
**16프레임 전부 Read로 열어 자가 검수**했다(한글 유입 0, 잘림·치우침 없음, 본문 수치와 결속 확인). 초안에서 잡아 고친 것: JOIN 프레임 하단 여백 과다(ylim 고정), 시간축 프레임의 레인 라벨 좌측 잘림·cutoff 점선과 눈금 라벨 충돌, CTE 프레임의 행 수 배지와 화살표 겹침, GROUP BY 프레임 "1 rows" 복수형, CTE 프레임의 근거 없는 "3 joins" 문구.
`scripts/sync-viz-assets.py`는 담당 디렉토리 밖 산출물을 건드리므로 실행하지 않았다(스펙 §6 — 리더 일괄).

### code 블록 static_output 검증

**25/25 PASS.** 검증 방식은 트랙 표준 §7의 연속성 규칙을 개념 본문에 적용한 것이다 — `concept.json`의 code 블록 25개를 절 순서대로 **이어붙여 한 번에 실행**하고 각 블록이 낸 출력을 `static_output`과 문자 단위로 대조했다(1절 블록이 만든 `con`·`show()`를 이후 전 블록이 이어받으므로, 이어붙이면 그대로 도는 하나의 스크립트다).

```bash
tools/viz/.venv/bin/python <scratchpad>/check_ch8.py   # 스키마·하드규칙 + static_output 25/25 대조
```

실행 환경은 `tools/viz/.venv` (Python 3.13.3, `sqlite3` 표준 라이브러리). 4장과 달리 **traceback·에러 출력이 없어 경로 일반화가 필요 없었다**(실측 일치 예외 적용 0건). 난수·타임스탬프·네트워크 의존도 없어 출력은 완전 결정론이다.

- 출력 형식은 본문 `show()` 헬퍼가 만든 것이다(열 이름 → 구분선 → 행 → `(n rows)`). 마지막 줄에 행 수를 항상 찍게 만든 것은 의도적 설계다 — 이 장의 오류(JOIN 방향·시점 조건)가 전부 행 수·값 대비로 드러나야 하기 때문이다.
- 파이썬 `None` → `NULL` 치환도 헬퍼가 한다(SQL 의미에 맞춤). 코드에 그 줄이 보이므로 출력 위조가 아니다.
- `(1 rows)`처럼 단수/복수를 구분하지 않는 표기는 헬퍼의 실제 동작 그대로 두었다(출력을 손으로 다듬지 않는다는 원칙 우선).

### 판단이 필요했던 지점

1. **code 블록 `framework` 값 — `python`과 `sql` 혼용.** 트랙 표준 §4는 기본 `"python"`, 스택 enum에 있는 라이브러리를 쓰면 그 값이라고 정한다. 이 장의 블록은 전부 파이썬 코드지만 **내용의 주어가 SQL 문장인 블록**(질의 23개)에는 `"sql"`을, 순수 파이썬 뼈대인 블록(`events-insert`의 `executemany`, `show-helper` 정의)에는 `"python"`을 넣었다. `language`는 전 블록 `"python"`이다(실행되는 언어). 렌더는 자유 문자열 칩이라 문제없으나, **"SQL 질의를 담은 파이썬 블록의 framework"를 표준에 한 줄 명시**해 두면 9장 이후에 갈리지 않는다.
2. **`show()` 헬퍼를 본문 코드로 노출할 것인가.** 감췄다면 code 블록이 SQL만 담아 더 깔끔했겠지만, 출력 형식의 출처가 불분명해지고 "실행 검증 가능한 것만 code 블록으로"(§4) 원칙과 어긋난다. 11줄을 감수하고 3번째 블록에서 정의를 그대로 보였다. 노트북 저작 시에도 첫 셀에 같은 헬퍼를 두면 좌·우 형식이 일치한다.
3. **의도적 결함 질의의 처리(트랙 표준 §5).** 6절 `ai-query` 블록에는 결함이 **셋**이다 — (1) `INNER JOIN`으로 유저 5→4행, (2) `COUNT(e.event_id) AS n_view`가 조회가 아닌 전체 이벤트를 셈(이름과 계산 불일치), (3) 시점 조건 전무(피처에 미래 유입 + cutoff 이전 구매가 `y=1`). 정체는 네 곳에서 밝혔다: 제시 직전 본문("결함이 세 개 있습니다"), 해당 code 블록 `explanation_md`("의도적으로 결함을 담은 예시 — 정답으로 기억하지 마세요"), 확인 1~3 소제목 각각, 그리고 `fixed-query` 블록에서 결함 번호별 해소 지점을 명시. 학습자가 틀린 질의를 정답으로 기억할 여지를 없앴다.
4. **결함 (2)는 원래 설계에 없었다.** AI 질의를 작성하다 `COUNT(e.event_id)`에 `n_view` 이름을 붙이면 실제로 이름과 계산이 어긋난다는 것을 실행 결과(1번 유저 `n_view=5`, 실제 조회는 3)에서 발견했다. 지우지 않고 **세 번째 확인 항목으로 승격**했다 — 실무에서 가장 자주 통과되는 결함 유형이고, 실측이 그 값을 뒷받침한다.
5. **`### 흔한 오해`의 적용 범위.** 오해가 실재하는 1·2·3·5절에만 두고 4·6절은 생략했다("있을 때만"). 4절은 문법 소개 성격이라 오해보다 요청 설계로 닫는 편이 자연스러웠고, 6절은 절 전체가 오해 교정이라 별도 소제목이 중복이었다.
6. **한 줄 정리 개수.** 2절만 3개(소제목 5개 — 트랙 표준 §3의 "4개 이상 절 3개 허용" 적용), 나머지는 2개, 종합 절인 6절은 1개다.
7. **수학 트랙과의 중복 없음.** 이 장은 수식·shape·부동소수점을 다루지 않아 역할 분담(§2) 충돌이 없다. pandas(6·7장)와의 중복은 3절 도입에서 "목적은 같고 계산이 일어나는 장소가 다르다"로 한 문장 연결만 하고 `groupby` 문법 재설명은 하지 않았다.
8. **`items` 테이블이 본문 질의에 등장하지 않는다.** 스키마·시각자료에는 있으나 실제 질의는 `users`×`events`만 쓴다(카테고리별 집계를 넣으면 절마다 축이 하나 늘어 [코드→출력→해설] 리듬이 무너졌다). 스키마 제시 규칙은 충족하지만, **실습 노트북 저작 시 `items`를 쓰는 3-way JOIN 셀을 두면** 장 전체가 균형이 맞는다 — 후속 저작에 남기는 메모.
9. **노트북 저작 시 중복 주의.** 이 장은 스펙 §3에 따라 개념 전용으로 [코드→출력→해설]을 좌측에서 온전히 썼다. 실습 셀을 저작할 때 좌측 25개 블록과 겹치지 않도록, 같은 스키마·다른 질문(예: `items` 3-way JOIN, 카테고리별 집계, 유저별 첫 구매까지의 일수)으로 구성해야 한다.

### 재현 커맨드

```bash
# static_output 검증 + 스키마/하드규칙 자가 검수
tools/viz/.venv/bin/python <scratchpad>/check_ch8.py

# 시각자료 렌더
cd _workspace/content/programming/sql-for-ai/visualizations/src
/Users/hobongs/Desktop/SsenbAI/tools/viz/.venv/bin/python schema-tables-states.py
/Users/hobongs/Desktop/SsenbAI/tools/viz/.venv/bin/python join-rows-states.py
/Users/hobongs/Desktop/SsenbAI/tools/viz/.venv/bin/python group-by-states.py
/Users/hobongs/Desktop/SsenbAI/tools/viz/.venv/bin/python cte-steps-states.py
/Users/hobongs/Desktop/SsenbAI/tools/viz/.venv/bin/python time-window-states.py
/Users/hobongs/Desktop/SsenbAI/tools/viz/.venv/bin/python sql-review-states.py
```

---

## 2026-07-19 8장 실습 노트북 저작 (`notebook.json`)

산출물: `notebook.json` — markdown 6 + code 6(총 12셀). 전 code 셀 `stack: "sql"` / `role: "practice"` / easy·medium·hard 3변형(스펙 §1·§4.2). 탭 병기 0건.
개념 저작 때 남긴 "스키마 블로커로 notebook 미저작"(위 2026-07-19 항목)은 스펙 배포로 해소됐다 — 그 메모는 폐기한다(스펙 §11-6).

### 서사 — 공유 스키마형

좌측과 **같은 세 테이블(`users`/`items`/`events`) 스키마**를 첫 셀에서 다시 만들되, **데이터는 다른 달치(2026-03, 유저 6·아이템 5·이벤트 14행)**로 새로 넣었다. 예측 시점(cutoff)은 `2026-04-01`.
착지점: SELECT/WHERE(`items`) → 3-way JOIN → GROUP BY(카테고리 요약) → 시점 조건(`feat` CTAS) → 학습 테이블(피처+라벨).

| 셀 | 내용 | 판단 포인트 |
|---|---|---|
| `cell-setup` | 스키마 DDL + 적재 + `show()` + 테이블별 행 수 확인(`UNION ALL`) | 스키마 제시(subjects/01 §3) + 적재 검증 습관 |
| `cell-items` | `items` SELECT/WHERE/ORDER BY | 좌측이 한 번도 질의하지 않은 테이블 |
| `cell-join3` | events×users×items 3-way JOIN | 좌측 notes #8 메모 회수 |
| `cell-groupby` | 카테고리별 `COUNT(*)`·`SUM(CASE)`·`COUNT(DISTINCT)` | COUNT vs SUM(CASE) 구분 |
| `cell-feat` | `CREATE TABLE feat AS` — cutoff 이전 조회만 카테고리 피처로 | 시점 조건이 곧 누수 차단 |
| `cell-final` | `feat` + label CTE를 users 기준 LEFT JOIN → `(user_id, n_book, n_toy, y)` 6행 | 기준 테이블 행 수 보존 |

데이터 설계 의도: 5번 유저는 이벤트 0건(LEFT JOIN 검증축), 6번 유저는 **cutoff 이후 조회만**(시점 조건이 피처를 0으로 만드는 것을 보여줌), 2번 유저는 **cutoff 이전 구매**(피처창의 구매는 라벨이 아니라는 점) — 세 행이 각각 마지막 셀 출력에서 눈으로 확인된다.

### 좌우 중복 회피

- 좌측 25개 code 블록과 **전체 코드·질의 문자열 단위 자동 대조**(공백 정규화)로 중복 0 확인. 좌측은 `users`×`events`만, 우측은 `items`를 포함한 3-way·카테고리 축이다.
- 공유가 불가피한 것은 둘뿐이다: (1) **CREATE TABLE DDL** — 스키마 자체이므로 동일해야 한다(공유 스키마형의 전제), (2) `show()` 헬퍼 — 출력 형식을 좌우 일치시키되(좌측 notes #2 메모) **코드는 다시 썼다**(`fetchall` 후 튜플 변환·`width`/`fmt` 구성이 다름). 출력 형식은 동일, 구현은 비중복.
- 좌측 최종 학습 테이블(`n_view` + `y`)과 마지막 셀(`n_book`/`n_toy` + `y`)은 같은 패턴을 다른 피처로 반복한다 — 5절 서사의 의도적 회수이고 질의문은 다르다.

### distractor 설계 (medium, 정답 N개당 오답 N개)

스펙 §6 소재를 셀별로 배치했다: **LEFT/INNER 뒤바꿈**(`cell-join3`의 `LEFT JOIN users/items`, `cell-final`의 `INNER JOIN feat/label` — 각각 유저 소멸), **시점 조건 누락·반전**(`cell-feat`의 `WHERE ... 'view'`만, `cell-final`의 `ts < cutoff` 라벨), **집계 전 무의미 정렬**(`cell-groupby`의 `ORDER BY e.ts DESC` — 집계 결과에 없는 열), 그 외 `COUNT(조건식)`이 전부를 세는 함정, `ELSE 0` 누락으로 값이 0이 아닌 NULL이 되는 함정, `SELECT *`, `GROUP BY` 과세분, 문자열/숫자 비교(`price >= '5000'`), `UNION`/`UNION ALL` 혼동, JOIN 키 타입 불일치 DDL. 전부 **문법은 통과하고 결과만 조용히 틀리는** 형태다.

### 검증 (스펙 §8 전항목)

```bash
tools/viz/.venv/bin/python <scratchpad>/build_ch8_nb.py    # full_solution 단일 소스 → 연속 실행 → notebook.json 생성
tools/viz/.venv/bin/python <scratchpad>/verify_ch8_nb.py   # 블록 정합·앵커 불변식·연속 실행 대조·좌우 중복
```

결과: **연속 실행 대조 6/6 PASS, 그 외 전 단언 ALL PASS.** 실행 환경 `tools/viz/.venv`(Python 3.13.3, 표준 `sqlite3`). 난수·시각·네트워크 의존 0 — 완전 결정론.

검증기가 강제하는 것: ① easy/medium은 **인라인 모드**(`blocks == [s.answer for s in slots]`, whole 판별 미성립) ② hard는 **전체 재구성 모드**(슬롯 1개 answer==full_solution, 블록이 full 안에 순서대로·비중첩 등장, 블록 2개 이상) ③ **슬롯 앵커 불변식** — 슬롯이 코드 등장 순서대로 나열되고 각 정답이 `full_solution`에 **정확히 1회**만 등장(순차 `indexOf` 오배치 방지; SQL 장은 `show(`·`COUNT(*)` 반복이 많아 실제 위험) ④ distractors는 medium만·정답 수와 동수·정답과 교집합 0 ⑤ hints는 easy=슬롯 수, medium=1, hard 없음 ⑥ `reveal_on_complete` easy=false/그 외 true ⑦ 세 변형의 `full_solution`·`static_output` 동일 + easy 빈칸 수 < medium ⑧ 스택 enum(`tensorflow` 미사용).

`static_output`은 **노트북 JSON에서 코드를 다시 읽어 셀 순서대로 이어붙여 1회 실행**한 실측이다(셀 단독 실행 아님 — 스펙 §3 연속성 규칙). `cell-feat`이 만든 `feat` 테이블을 `cell-final`이 이어받으므로 순서가 곧 계약이다.

### 판단이 필요했던 지점

1. **첫 셀을 실습 셀로 둘 것인가.** markdown으로 빼면 "이어붙이면 도는 스크립트" 규칙이 깨진다(스펙 §3). code 셀로 두되 빈칸은 **판단이 필요한 자리**(메모리 DB 연결, 키 타입이 맞는 events DDL, 적재 검증 질의)에만 뚫고, 데이터 리터럴은 고정 문맥으로 남겼다. hard 블록은 `\n\n` 경계의 논리 덩어리 4개(import / 연결+스키마·적재 / `show` 정의 / 검증 질의)로, 타이핑 재현이 되지 않게 굵게 잡았다(스펙 §11-3).
2. **`CREATE TABLE feat AS`(CTAS)를 쓴 이유.** 마지막 셀에 CTE 두 개를 넣으면 질의가 20줄을 넘어 블록 입도가 무너진다. 중간 산출을 테이블로 떨어뜨리면 ① 셀 사이 상태 연속이 명시적이고 ② 피처를 눈으로 검증한 뒤 라벨을 붙이는 실무 순서와 같다. 좌측은 CTE만 썼으므로 기법도 겹치지 않는다.
3. **`cell-groupby`의 정렬 tie.** book·toy가 둘 다 6이라 `ORDER BY n_events DESC` 단독이면 순서가 방언에 따라 흔들린다. `, i.category`를 붙여 결정론을 확보했다(출력 재현성 규칙).
4. **`items` 3-way JOIN 셀에 `WHERE event_type = 'purchase'`를 건 것**은 결과를 3행으로 줄여 학습자가 JOIN 결과를 손으로 대조할 수 있게 하기 위함이다. 전체 이벤트(14행)를 붙이면 표가 길어져 "행 수가 어떻게 변했나"라는 핵심 질문이 흐려진다.
5. **`role: "scratch"` 0건.** subjects/01 §2의 스크래치 소유는 벡터화뿐이므로 이 장은 전부 practice다(억지 원리 셀 금지).


---

## `binds_cells` 절↔셀 바인딩 (2026-07-20, B안 계약)

`concept.json` 각 절에 `binds_cells`를 저작해 섹션 페이지(`/lessons/{id}/s/{no}`)에서 그 절의 실습을 만나게 했다.
매핑 근거는 **셀 `learning_objective` ↔ 절 제목·본문의 학습 목표 일치**이며, markdown 셀은 계약 §3에 따라 **바로 뒤 코드 셀과 같은 절**(마무리 markdown은 직전 코드 셀의 절)에 붙였다.

### 절 → 셀 매핑

| # | 절 | 바인딩된 셀 |
|---|---|---|
| 1 | SELECT와 WHERE — 필요한 행과 열 가져오기 (`select-and-where`) | `cell-intro` · `cell-setup` · `cell-md-items` · `cell-items` |
| 2 | JOIN — 유저, 아이템, 로그 테이블 잇기 (`joins`) | `cell-md-join3` · `cell-join3` |
| 3 | GROUP BY — DB에서 바로 요약하기 (`group-by`) | `cell-md-groupby` · `cell-groupby` |
| 4 | CTE와 서브쿼리 — 복잡한 질의를 단계로 나누기 (`cte-and-subquery`) | — (실습 없음) |
| 5 | 시간 윈도우 — 특정 시점 이전 데이터만 쓰기 (`time-windows`) | `cell-md-feat` · `cell-feat` |
| 6 | 실무: AI가 만든 SQL에서 누수와 JOIN 오류 찾기 (`reviewing-ai-sql`) | `cell-md-final` · `cell-final` |

### 판단이 필요했던 지점

- **4절 `cte-and-subquery`는 `binds_cells` 없음.** 노트북에서 CTE(`WITH label AS ...`)를 실제로 쓰는 셀은 마지막 `cell-final` 하나인데, 이 셀은 노트북의 결말이라 4절에 붙이면 5절(`cell-feat`, 9·10번 셀)보다 앞서게 되어 계약 §4의 부분수열 조건을 깬다.
- **`cell-final`은 6절 `reviewing-ai-sql`로 보냈다.** 이 셀이 하는 일은 CTE 문법 학습이 아니라 **`users` 기준 LEFT JOIN으로 행 수를 보존하고, 라벨 창(`ts >= cutoff`)이 피처 창과 겹치지 않게 붙이는 것** — 6절이 제시하는 검증 세 질문(행 수 → JOIN 방향 → 시점 조건)과 그대로 대응한다.
- 1절에 코드 셀 2개가 붙는다. `cell-setup`은 스키마 정의·적재 셀이지만 테이블별 행 수를 `SELECT`로 확인하며 끝나고, 1절 본문이 "문법보다 스키마를 먼저 본다"로 시작하므로 1절 도입 실습으로 맞다.

---

# 2026-07-20 — 개선본 v2 전면 재저작 (8장 SQL for AI)

새 학습자료 `08_SQL_for_AI_DB에서_학습_테이블_뽑기/8.1.md ~ 8.6.md`로 **concept.json·notebook.json·visualizations를 전면 교체**했다(부분 보완 아님). 위 2026-07-19 저작분의 셀 id·binds 설계는 모두 폐기됐다 — 아래 판단 기록만 유지 가치가 있다.

## 1. SQL 실행 하네스 설계 (이 장 고유 사안)

md의 코드 블록이 ```python이 아니라 대부분 ```sql이다. 스펙 §3에 따라 파이썬 내장 `sqlite3`로 감쌌고, 구조는 트랙 표준 §4 **"공유 스캐폴딩 연속"**을 장 전체에 적용했다.

- **`con` 하나를 8.1~8.6이 공유한다.** 8.1 첫 셀(`nb-sw-create`)이 `sqlite3.connect(":memory:")`로 연결을 만들고 `users`·`items`·`events`를 적재한다. 이후 절은 테이블을 다시 만들지 않는다.
- **`show()` 헬퍼를 8.1의 두 번째 셀(`nb-sw-show`)에서 한 번만 정의**한다. 이후 SQL 셀의 `full_solution`은 `show("""<질의>""")` 형태뿐이라 **학습 대상(질의문)만 블록으로 배치**된다. 배관 코드가 셀마다 반복되지 않는다.
  - `show()`는 열 이름 줄 → 구분선 → 값 줄 → `(N rows)` 순으로 찍고, 열 너비 = `max(헤더 길이, 값 최대 길이)`, 열 간격 2칸, 줄 끝 `rstrip()`, `None` → `NULL` 표기다. **md의 ```text 출력 포맷을 헬퍼 설계로 맞춘 것**이며, 아래 §4의 포맷 차이는 여기서 나온다.
- **스택 태깅**: 배관 셀(`nb-sw-create`·`nb-sw-show`·`nb-jn-create`·`nb-*-check`·`nb-rv-tags`)은 `stack: "python"`, 질의 셀 전부는 `stack: "sql"`(sqlite3로 실행되는 파이썬 코드라도 배우는 것이 SQL이므로 — 트랙 표준 §4 `framework` 규칙과 동일 계보). 8장 code 셀 38개 = python 8 + sql 30.
- **스키마 제시**(subjects/01 §3 하드 규칙): 각 절 도입 markdown 셀이 그 절이 쓰는 표를 마크다운 표로 먼저 제시한다 — 8.1(users/items/events), 8.2(customers/products/transactions), 8.3(카테고리 표), 8.5(기간별 건수 표), 8.6(3표 + `item_tags` 특징). 좌측 개념 1절에도 세 테이블 스키마 표 + `schema-tables-states` viz가 있다. 스키마 없는 SQL 셀은 0개다.
- **8.2만 다른 도메인**: 8.2는 UCI Online Retail II 기반 `customers`/`products`/`transactions`를 쓴다(8.1·8.3~8.6의 합성 `users`/`items`/`events`와 별개 도메인). 테이블 이름이 겹치지 않으므로 **같은 `con`에 추가 적재**해 단일 스크립트 연속성을 깨지 않았다. 8.6의 `item_tags`도 같은 방식으로 추가한다.

## 2. md → 산출물 이관 (절별)

| 절 | section_id | concept 블록/소제목/viz | 노트북 셀(code/md) |
|---|---|---|---|
| 8.1 | `select-and-where` | 34 / 6 / 1 | 17 (code 7, md 10) |
| 8.2 | `joins` | 33 / 6 / 1 | 23 (code 10, md 13) |
| 8.3 | `group-by` | 28 / 6 / 1 | 13 (code 5, md 8) |
| 8.4 | `cte-and-subquery` | 28 / 6 / 1 | 15 (code 6, md 9) |
| 8.5 | `time-windows` | 33 / 6 / 1 | 13 (code 5, md 8) |
| 8.6 | `reviewing-ai-sql` | 37 / 6 / 1 | 13 (code 5, md 8) |

합계: concept 193블록 / 노트북 94셀(code 38, md 56) / 변형 114개.

- 섹션 id·순서는 `curriculum.json` programming 트랙 `sub_topics[].section_id`를 그대로 썼다(변경 0).
- 훅은 md의 `**라벨**:` 콜론 형식 → 우리 표준 `<span data-color="emphasis">**라벨**</span> — ` 스팬 + em dash로 변환. 문장 내용은 md 그대로.
- `> **핵심 감각**: …` 인용은 md 라벨을 존중해 그대로 독립 text 블록으로 유지했다(§10-4 — `한 줄 정리`를 새로 만들지 않았다).
- `### 데이터 출처`는 각 절 노트북의 마지막 markdown 셀(`nb-*-outro`)에 `> **이 절의 결론**`과 함께 배치.
- 학습목표·`### 스스로 확인하기` 블록 0건.

### 좌측 개념의 code 블록 = 0개 (판단 지점)

md 개념 파트의 ```sql 조각들은 **flow `code` 블록이 아니라 text 블록 안의 fenced ```sql**로 넣었다. 근거 두 가지:
1. 트랙 표준 §3 좌우 역할 분리 — 실행 코드는 우측 노트북 소유이고, 같은 코드가 좌·우에 중복되면 반려다.
2. md 개념 파트의 SQL 조각 상당수가 **실행 불가능한 단편**이다(예: 8.2의 `FROM customers AS c LEFT JOIN ...`, 8.3의 `GROUP BY user_id` 한 줄). flow `code` 블록은 `static_output`이 실제 실행과 일치해야 하므로 이런 단편에는 쓸 수 없다.

결과적으로 좌측은 "왜 이렇게 하나"(그레인·NULL 정책·반개방 구간·검토 순서), 우측은 "실제로 어떻게 흘러가나"로 갈린다.

### md 코드를 조정한 3곳 (§10-2 적용, 창작 아님)

1. **8.3·8.4·8.5·8.6의 DB 재생성문 삭제.** md는 절마다 같은 `CREATE TABLE`+`INSERT`를 반복하지만, 공유 스캐폴딩 연속에서는 중복이자 리듬 파괴다. **md가 그 셀에서 찍던 확인 출력(`print`)만 남겼다** — 출력값은 md와 동일(`users 6 / events 14`, `14`, `events 14`). 8.6의 `item_tags`는 새 테이블이므로 CREATE/INSERT를 유지했다.
2. **8.4·8.5의 확인 셀을 2줄로 폈다.** 원래 `print(con.execute(...).fetchone()[0])` 한 줄인데, 한 줄짜리 셀은 hard 변형(전체 재구성)에서 의미 단위 블록이 1개뿐이라 스펙 §3-1("의미 단위 1개·최소 1행", 인자 단위 분해 금지)을 만족시킬 수 없다. `n_events = ...` / `print(n_events)` 2줄로 폈고 **출력은 문자 단위로 동일**하다.
3. **`show()` 헬퍼 셀 신설**(8.1). md에 없는 셀이지만 SQL 결과를 표로 렌더하기 위한 필수 배관이며, 없으면 모든 SQL 셀이 튜플 목록을 찍는다. 출력이 없는 정의 셀이라 `static_output: ""`(§10-3, 억지 print 금지).

## 3. 변형·블록 설계

- 전 code 셀 `role: "practice"` 3변형(easy/medium/hard) — 생략 0.
- **인라인 모드(easy·medium)**: `block_split.blocks == [s.answer for s in slots]`. 슬롯 정답은 SQL **절 단위**(`WHERE …`, `ORDER BY …`, `LEFT JOIN … AS …`, `COALESCE(…) AS …`)로 잡았다. 전 슬롯이 `full_solution.count(answer) == 1`(앵커 유일)과 등장 순서를 만족한다 — 빌더가 assert로 강제하고 검증 스크립트가 재확인한다.
  - 빌드 중 실제로 3건이 걸렸다: `nb-gb-allusers`·`nb-ct-rowcounts`의 슬롯 순서 역전(`COALESCE`가 `LEFT JOIN`보다 먼저 등장, `FROM users AS u`가 스칼라 서브쿼리들보다 먼저 등장), `nb-ct-check`의 1줄 셀. 모두 수정했다.
- **전체 재구성 모드(hard)**: `slots` 1개(정답 = 전체), `blocks`는 순서대로·비중첩으로 코드 전체를 덮는 논리 덩어리. 셀당 2~8블록이며 **`SELECT` 한 줄만·`)` 한 줄만·`""")` 한 줄만 같은 무의미 블록이 0개**가 되도록 11개 셀의 분할 경계를 재조정했다(예: `SELECT`는 뒤따르는 열 목록과, 닫는 `)`·`""")`는 직전 절과 묶음).
- **오답 블록은 medium만**, 정답 수와 동수. 소재는 이 장의 실제 오개념이다:
  - `INNER`↔`LEFT` 뒤바꿈(subjects/01 §5 명시 소재) — `nb-jn-inner`·`nb-jn-left`·`nb-jn-missing`·`nb-rv-fix`
  - `ON` 조건을 `WHERE`로 옮기기 — `nb-jn-on`·`nb-jn-where`
  - `IS NULL` 대신 `= NULL` — `nb-sw-null-keep`·`nb-sw-verify`·`nb-jn-verify`
  - 경계 포함/제외 뒤바꿈(`>=`↔`>`, `<`↔`<=`) — `nb-tw-cutoff`·`nb-tw-assemble`
  - `COUNT(*)`↔`COUNT(col)`↔`COUNT(DISTINCT col)` 혼동 — `nb-jn-count`·`nb-gb-category`·`nb-rv-fanout`
  - `COALESCE` 생략(→ 0건 사용자가 `NULL`로 남음) — `nb-gb-allusers`·`nb-ct-cte`·`nb-rv-fix`
  - 집계 전 필터를 `HAVING`에, 집계 후 필터를 `WHERE`에 — `nb-gb-having`
- easy 힌트 = 슬롯 수, medium 힌트 1개, hard 힌트 없음. `reveal_on_complete`: easy=false, medium/hard=true.

### `intentional_error` 판단 — `nb-rv-flawed`는 `false`다

8.6의 결함 SQL 셀은 **버그를 심은 셀이지만 `static_output`이 에러로 끝나지 않는다**(5행짜리 깔끔한 표가 나온다). 트랙 표준 §7의 기준은 "버그를 심었는가"가 아니라 "출력이 의도적으로 에러로 끝나는가"이므로 `intentional_error: false`로 뒀다. 렌더러가 이 셀을 에러 스타일로 그리면 오히려 이 절의 논지("위험한 SQL 오류는 에러를 내지 않는다")가 무너진다. 이 장에 에러로 끝나는 셀은 0개다.

## 4. static_output 실측 검증 — md와 달라진 점

- **실행 환경**: `tools/viz/.venv/bin/python`(Python 3.13.3, 표준 라이브러리 `sqlite3`만 사용 — numpy/pandas 무관).
- **검증 방식**: `notebook.json`의 code 셀 38개 `full_solution`을 **노트북 순서대로 하나의 네임스페이스에서 이어 실행**하고 stdout을 저장된 `static_output`과 문자 단위 비교. 결과 **38/38 일치**(3변형 모두 동일 출력 공유). 재현: `scratchpad/v2ch8/verify.py` §5.
- **행 값·행 수는 md와 100% 일치**했다. 다른 것은 **출력 포맷 3가지**뿐이며, 모두 `show()` 헬퍼 설계에서 나온 것이라 실측을 채택했다:
  1. **8.2 열 너비.** md의 ```text는 손으로 패딩해 열 폭이 들쭉날쭉하다(`invoice` 헤더 7자에 구분선 8개, `description` 최대값 35자에 구분선 39개). `show()`는 `max(헤더, 값)`으로 일관 계산하므로 구분선이 각각 7·35다. 값·행 수는 동일.
  2. **`(N rows)` 트레일러.** md는 집계 결과 일부(8.2의 `input_rows` 표, `n_rows/n_customers` 표)에 트레일러를 생략했다. `show()`는 항상 찍는다(1행일 때 `(1 row)`).
  3. **8.2 `gross_amount`의 0.** md는 고객 12682의 `COALESCE(pc.gross_amount, 0)`을 `0.0`으로 적었지만, SQLite에서 이 `COALESCE`는 정수 리터럴 `0`을 돌려주므로 실측은 `0`이다. 같은 열의 다른 행(`164.4`, `-45.3`)은 md와 동일.
- traceback 경로 치환 대상 없음(이 장에 에러 출력 0건). 난수·외부 파일·네트워크 의존 0.

## 5. 시각자료 — 기존 6종 전부 신규 렌더(재사용 0)

**기존 프레임은 전부 폐기 데이터 기반이라 재사용 불가**로 판정했다(§10-5). 실물 프레임을 Read로 열어 확인한 근거: `schema-tables-states/keys`가 `users (5 rows)` / `items (4 rows)` / `events (12 rows)`로 적혀 있는데 새 자료는 6 / 5 / 14다. `join-rows-states/left`는 users×purchase 이벤트 구성이었는데 새 8.2는 customers×transactions(Online Retail II)로 **도메인 자체가 바뀌었다**. viz id 6개는 유지하고 내용·상태를 새로 설계했다.

| viz id | 절 | 상태 | 난점 → 표현 | 본문 결속 수치 |
|---|---|---|---|---|
| `schema-tables-states` | 8.1 | tables / keys / select-where | "어느 표에 무엇이 있나"가 머리에 없다 → 구조 격자 + 키 화살표, 그리고 WHERE(가로)·SELECT(세로) 두 방향을 한 그림에 | 6·5·14행, `price >= 5000` → 3행 |
| `join-rows-states` | 8.2 | keys / inner / left / fanout | 같은 두 표에서 행 수가 4·5·5로 갈리는데 SQL만 보면 구분이 안 된다 → 원본 2표 → 결과표 상태 전환 | `(4 rows)`·`(5 rows)`·`n_rows 5 / n_customers 3` |
| `group-by-states` | 8.3 | rows / buckets / agg / restore | 14행이 5행으로 접히는 과정과, **0건 사용자가 왜 저절로 안 생기는지** → 카드 묶음 → 접기 → LEFT JOIN 복원 4단 | `nb-gb-allusers` 6행 전값(1:(4,1)…6:(1,0)) |
| `cte-steps-states` | 8.4 | events / purchases / per-user / final | 단계마다 행 수와 **한 행의 뜻**이 따로 논다(3→3인데 뜻이 바뀜) → 박스-화살표 4단, 상자 위치 고정·활성만 전환 | 14→3→3→6 (`nb-ct-rowcounts`) |
| `time-window-states` | 8.5 | all / feature / label | 반개방 구간과 "어느 창에도 안 들어가는 행"이 글로는 안 잡힌다 → 시간축 + `[ )` 표기 + 3단 강조 | `feature_events 9 / label_events 2`, 03-20 구매, 04-02·04-06 조회 |
| `sql-review-states` | 8.6 | query / join / name / time | 결함이 에러가 아니라 **숫자 차이**로만 나타난다 → SQL 8줄 고정 + 줄별 확대 + 결과표 대조 | 5행 결과, 6→5행, user1 3↔5, user2 y=1 |

- 디자인: `visualizations/src/sqlframe.py`(기존 공용 헬퍼) 재사용, vizstyle 팔레트, 각진 고대비, **다중 상태 고정 캔버스 1280×720**(`bbox_inches` 미사용, viz별 단일 xlim/ylim). 22프레임 전부 1280×720 확인.
- **프레임 내 한글 0** — 검증 스크립트가 각 `src/*.py`를 AST 파싱해 docstring을 제외한 모든 문자열 리터럴에서 한글을 탐지한다(0건).
- 렌더 중 자가 검수로 잡아 고친 결함: `group-by/restore`의 `row_styles`가 `table()`에 전달되지 않아 강조가 통째로 누락됐던 버그, `group-by/buckets`의 묶음 테두리 겹침, `time-window`의 `label end` 캡션 우측 잘림, `sql-review`의 SQL 마지막 줄과 캡션 충돌, `cte-steps/final` 미니표 하단 마진 침범.
- 배치: 한 viz는 `visual` 블록 하나로만(중복 배치 0). 각 `visual`에 `body_md` 해설 필수 충족.

## 6. 검증 결과 (스펙 §7 전항목)

`scratchpad/v2ch8/verify.py` 1회 실행 — **ALL PASS**.

| 항목 | 결과 |
|---|---|
| JSON 유효성 3종(+lesson.json) | PASS |
| 섹션 id·순서·개수 == curriculum.json | PASS (6/6 완전 일치) |
| 훅 3라벨 전 절 존재 + emphasis 스팬 + em dash 3개 | PASS (6/6) |
| 학습목표·스스로 확인하기 0 / citations 0 / 레거시 필드 0 | PASS |
| 블록 정합 — 인라인 모드(easy·medium) | PASS (76변형) |
| 블록 정합 — 전체 재구성 모드(hard, 결합 == full_solution, 빈 블록 0) | PASS (38변형) |
| 슬롯 앵커 유일성 + 등장 순서 | PASS (전 인라인 슬롯) |
| distractor 규칙(medium 전용·정답과 동수·정답과 비중복) | PASS |
| hints(easy=슬롯 수, medium=1, hard=없음) / reveal 관례 | PASS |
| 변형 간 full_solution·static_output 동일, easy 슬롯 ≤ medium 슬롯 | PASS |
| **연속 실행 static_output 대조** | PASS (code 38/38) |
| binds_cells 합집합 == 전 셀(누락 0·중복 0) + 순서 부분수열 | PASS (94/94) |
| viz 참조 실재·프레임 파일 실재·bound_section 정합·상태 2~4 | PASS (6 viz / 22 프레임) |
| 스택 enum 내(`tensorflow` 0) | PASS (python 8 / sql 30) |
| 프레임 내 한글 0 | PASS |

담당 디렉토리 밖 수정 0(`curriculum.json`·`frontend/`·다른 레슨 무변경). `lesson.json`은 `metadata.status: in_review` 포함 전 필드 무변경.

## 7. 판단이 필요했던 지점 (검수자 확인 요청)

1. **좌측 개념 code 블록 0개** — 위 §2 근거. 트랙 표준 §3 좌우 역할 분리를 우선했으나, "SQL 문법 절인데 좌측에 실행 코드가 하나도 없어도 되는가"는 검수 판단을 받고 싶다. 좌측에 fenced ```sql 조각은 절당 2~5개 있어 문법 자체는 좌측에서 읽힌다.
2. **8.2의 도메인 이질성** — 8.2만 Online Retail II(customers/products/transactions)를 쓰고 나머지 5절은 합성 users/items/events다. md 자체가 그렇게 쓰여 있어 따랐고, 같은 `con`에 병존시켜 연속성은 지켰다. 학습자가 8.1→8.2에서 표가 갈아엎이는 느낌을 받을 수 있어 8.2 도입 markdown 셀에 "JOIN을 관찰하려면 나뉘어 저장된 표가 필요합니다"로 전환 이유를 명시했다.
3. **`show()` 출력 포맷을 md와 다르게 확정** — §4-1·2. md ```text의 손 패딩을 재현하려면 헬퍼가 열별 하드코딩 폭을 받아야 해서 학습 대상이 아닌 복잡도가 늘어난다. 일관 규칙(`max(헤더, 값)` + 항상 `(N rows)`)을 택했다.
4. **8.3~8.6의 DB 재생성문 삭제** — §2 조정 1. md 충실성보다 트랙 표준 §4 "공유 스캐폴딩 연속"을 우선한 판단이다. 되돌린다면 절마다 40줄짜리 동일 적재 셀이 4번 더 생긴다.
5. **`nb-rv-flawed`의 `intentional_error: false`** — §3 마지막. 렌더 스타일이 절의 논지와 직결되는 지점이라 명시적 확인을 받고 싶다.

---

## 8.6 reviewing-ai-sql — v2 정리 델타 이관 (담당 D, 2026-07-21)

델타 스펙(정리 판정): 하네스 구조 제거 후 그레인·카디널리티·시간·`event_id` 보존 수치만 남긴 현재 md에 맞춰 재대조.

- **concept.json**: reviewing-ai-sql `body.flow`는 현재 md 개념 파트(## 개념 ~ ## 코드로 이해하기)와 블록 단위로 이미 1:1 일치(37블록). 훅·소제목·확인 1~4·item_tags 표·카디널리티 표·`핵심 감각`까지 동일. **flow 무변경**, `binds_cells`만 신규 셀 반영해 갱신.
- **notebook.json 셀 수: 13 → 14**(markdown 8→9, code 5→5, 변형 무변경). 현재 md에 있으나 기존 노트북에 **누락됐던** `### 네 가지 SQL 검토 항목으로 승인합니다`(검토 항목 표 + "AI에게는 …") 섹션을 markdown 셀 `nb-rv-md-approve`로 신설해 `nb-rv-md-request`와 `nb-rv-md-verify` 사이에 배치. 기존 노트북은 pre-정리 md에서 생성돼 이 구획이 통째로 없었음(grep 0건 확인).
- `nb-rv-md-verify` 재작성: md에 없던 저작 접착 문단("이 요청은 수정 코드만 요구하지 않습니다…") 제거, `### 수정 결과의 그레인과 값 범위를 검증합니다` 헤딩만 남겨 md 흐름과 일치.
- **viz 판단(재사용)**: `sql-review-states`(states query/join/name/time) — 현재 md `> [시각자료 예정 | 2D SQL 리뷰 상태도]` 메모와 상태·수치 일치. 프레임(join.webp 등) Read 자가검수: 결과표 5행·user5 drop·n_view 5 등 md 데이터와 결속, 프레임 내 한글 없음(ASCII), 잘림 없음 → **신규 렌더 불필요**. bound_section=reviewing-ai-sql.
- **static_output 실측(연속 실행)**: 8.1~8.6 전 code 셀을 노트북 순서대로 이어붙여 `tools/viz/.venv/bin/python`(pandas 3.0.3)로 1회 실행 → 8.6 코드 셀 4개(`nb-rv-tags/flawed/fanout/fix/verify`) 모두 static_output과 문자 단위 일치(0 mismatch/38셀). `con`·`show()`는 8.1의 `nb-sw-create`·`nb-sw-show` 공유 스캐폴딩을 이어받음. md ```text와의 차이 없음.
- **검증 ①~⑥**: ① JSON 유효 ② 훅 3라벨 존재·학습목표/스스로확인하기 0 ③ 전 변형 블록 정합(인라인 blocks==slot answers, hard 1슬롯·순서 커버, 앵커 유일, distractor medium만·동수, hints slots/1/none, reveal F/T/T) ④ binds 합집합==노트북 전 셀·중복0·순서 부분수열 ⑤ 연속 실행 실측 일치 ⑥ viz 실재·프레임 실재·bound 정합 — 전부 PASS.
- **판단 지점**: (a) 접착 문단 삭제는 md 충실성 우선(§8 창작 금지)이나, 진행 안내 성격이라 유지도 가능했음 — 검토 항목 섹션이 그 역할을 대체하므로 삭제. (b) `nb-rv-md-approve`의 검토 항목 표는 md 표 원문 그대로(remark-gfm 렌더), 곡선따옴표("…")도 md 표기 존중.

---

## v3 전면 재이관 (2026-07-21, 담당 D)

사용자가 재작성한 `08_SQL_.../8.1~8.6.md`를 정본으로 concept.json·notebook.json 전면 재저작. 섹션 id·순서 고정(select-and-where/joins/group-by/cte-and-subquery/time-windows/reviewing-ai-sql).

**v3 rule 3 — 공유 스캐폴딩 단일화**: 8.1 `nb-sw-create` 한 셀이 단일 `con`·`show()`·`sql_ledger`·`schema_version="sql-ai-v2"`와 네 테이블(users6/items5/events14/item_tags7)을 생성. 8.2~8.6의 어느 셀도 `sqlite3.connect`/`CREATE`/`INSERT`를 반복하지 않음(grep 확인). 8.5 `nb-tw-timesafe`의 `time_safe_sql`·`time_safe_rows`를 8.6 `nb-rv-reuse`가 재사용. 26개 code 셀을 노트북 순서대로 단일 네임스페이스에서 연속 실행 → 전 static_output 문자 단위 일치.

**절별 (concept flow / 셀 code+md / viz)**
- 8.1 select-and-where: flow 15 / 셀 9(code 5·md 4) / viz `schema-map-states` **신규 렌더**. 사유: 기존 `schema-tables-states`는 item_tags·세 관계 화살표·경계 표식(item 999·user 5)이 없어 새 md "스키마 지도" 메모와 불일치 → 3상태(tables/keys/boundaries) 신규.
- 8.2 joins: flow 8 / 셀 13(code 7·md 6) / viz `join-miss-states` **신규 렌더**. 사유: 기존 `join-rows-states`는 옛 Online Retail 도메인(customers/transactions, 5→4행)이라 새 events/users/items DB와 불일치 → 3상태(inner 14→13·51000→42000 / left missing_item=1 / tags 20→14) 신규.
- 8.3 group-by: flow 9 / 셀 8(code 4·md 4) / viz `group-by-states` **재사용**(프레임 Read: user 1~6, user5 highlight 0/0, 5 aggregated→6 rows·COALESCE — 새 md 복원 쿼리와 일치).
- 8.4 cte-and-subquery: flow 8 / 셀 6(code 3·md 3) / viz `cte-steps-states` **재사용**(events14→purchases3→per_user3→final6·user5).
- 8.5 time-windows: flow 9 / 셀 6(code 3·md 3) / viz `time-window-states` **재사용**(feature [03-01,04-01) 9건·user1 4→3).
- 8.6 reviewing-ai-sql: flow 8 / 셀 9(code 4·md 5) / viz `sql-review-states` **재사용**(query/join/name/time, 5행·user2 03-20 구매→라벨1·"no ts").

**static_output 실측 / 검증 기록 재검산**: 8.1 union counts 6/5/14/7, 8.2 INNER 14→13·51,000→42,000·미등록 상품 1건/9,000·태그 20→14, 8.3 복원 (6,6,14), 8.4 CTE (3,3,6), 8.5 피처9/라벨2/누수0·경계 2026-03-05~2026-03-22 / 2026-04-03~2026-04-05, 8.6 결함 5행·태그(4/3/2)·수정 (6,6,0) — 전부 md ```text와 실측 동일(차이 0). show() 출력은 `" | "` 파이프 형식.

**stack**: 질의 학습 셀 = `sql`(create/py 검증/장부 셀은 `python`). 8.5 `nb-tw-timesafe`는 SQL 문자열 조립+실행이 학습 대상이라 `sql`.

**신규 viz 자가검수**: 6프레임 전부 Read — 1280×720 고정 캔버스, 프레임 내 한글 0(ASCII/숫자만), 잘림·치우침 없음, 본문 수치(14→13·51000→42000·20/14·item 999·user 5) 결속. src 커밋: `src/schema-map-states.py`·`src/join-miss-states.py`.

**검증(verifyD.py)**: 전 항목 PASS(0 fail).

**판단 지점**: (a) 8.1/8.2 viz는 rule 5 "다름/신규→신규 렌더" 적용; 옛 `schema-tables-states`·`join-rows-states` 엔트리는 index.json에 보존(미참조 자동 미노출). (b) 새 md 8.x concept가 v2보다 tighter(AI 요청 반복 섹션 삭제)라 새 md 충실 재저작, 훅 왜/AI 라벨은 섹션 내용에서 도출. (c) concept의 짧은 SQL 관용구는 노트북 실행 쿼리와 형태가 달라(§3 좌우 중복 아님) 유지.

---

## v4 증분 반영 (2026-07-22) — 모드·판단 기록

**진행 모드: 6개 절 전부 "증분 유지"(전면 재이관 아님).** 리더 정정(v4 md의 "기준본"이 우리 v3가 아닌 별도 확장 계보일 수 있음, 크게 어긋나면 전면 재이관 승격)을 절별로 적용해 판정했다. 결론: v4 md의 서사·소제목·코드 코어는 v3 산출물과 실질적으로 일치하며(users/items/events/item_tags 합성 fixture, INNER/LEFT/fanout/ON-vs-WHERE/CTE/시간창/리뷰 5계약이 동일), 새로 추가된 것은 전부 **하네스 정적 예시**(docs 발췌·SQL 테스트 PASS 로그·SKILL 발췌·읽기전용 MCP 설정·CI 로그·짧아진 다음 요청)다. 따라서 전면 재저작이 아니라 증분 삽입이 정확한 처리다.

**8.2 데이터모델 divergence 판정(핵심 판단 지점):** v4 md 8.2는 별도 `customers/products/transactions`(3/4/5행) fixture와 **새 `conn = sqlite3.connect(...)`**로 독립 실행을 구성한다. 그러나 8장 공유 스캐폴딩 단일화 불변식(리더가 "어느 모드든 유지"로 명시 — `con`·`show()`·`sql_ledger`를 8.1에서만 생성, 8.2~8.6 재생성 금지)은 md 8.2의 두 번째 연결을 **금지**한다. v3 노트북은 이 충돌을 이미 올바른 유일 해법으로 해소했다 — 8.2의 JOIN 개념(그레인·INNER/LEFT·누락키·ON vs WHERE·1:N 팬아웃·선집계 후 JOIN·그레인 검증)을 공유 DB의 `item 999`(미등록 상품 경계)와 `item_tags`(1:N 팬아웃)로 가르친다. 즉 md 8.2를 "전면 재이관"해도 불변식 때문에 지금과 같은 단일소스 적응을 다시 만들 수밖에 없다(더 md에 가까워지지 않음). 따라서 8.2의 divergence는 "결함"이 아니라 불변식이 강제한 이미-해소된 적응이며, 증분 유지가 정답. **8.2 setup 셀(customers/products/transactions)은 신설하지 않았다.**

**절별 증분(추가 셀 = 노트북 markdown 셀만, code 셀 0개 변경):**

- **8.1 select-and-where**: `nb-sw-schema-doc`(md) 신설 — `nb-sw-april` 뒤. docs/db-schema.md 정적 발췌 + fixture 계약표(4테이블) + schema-contract check 로그 + 짧은 다음 요청. 로그 수치를 우리 공유 DB(4테이블)에 맞춰 `rows=6,5,14,7`로 기재(md 원본은 3테이블 `6,5,14` — item_tags 추가는 단일소스 4테이블 현실 반영).
- **8.2 joins**: `nb-jn-grain-test`(md) 신설 — `nb-jn-preagg` 뒤. test_join_grain.sql 정적 발췌 + PASS 로그를 **공유 테이블(users/items/events/item_tags)에 결속**해 재작성(md의 customer/product/transaction 검사를 우리 DB 등가로: `event_key_duplicates=0`, `event_rows_after_left_join=14`, `max_item_tag_duplicates=2`, `missing_item_rows=1; missing_item_amount=9000`). 실측 대조(nb-jn-verify assert와 일치).
- **8.3 group-by**: `nb-gb-feature-contract`(md) 신설 — `nb-gb-py` 뒤. 피처명-계산식-그레인 계약표 + test_user_features.sql 로그(`feature_rows=6; unique_users=6; recovered_events=14; users_without_events=1`) + 다음 요청. 수치는 우리 DB와 md 8.3 검증 기록이 동일.
- **8.4 cte-and-subquery**: `nb-ct-review-skill`(md) 신설 — `nb-ct-py` 뒤. CTE 계약표 + review-feature-sql/SKILL.md 발췌 + 로그(`feat_rows=4; label_rows=2; final_rows=6; final_unique_users=6`) + 다음 요청. 수치 우리 DB 실측 일치.
- **8.5 time-windows**: `nb-tw-ci-gate`(md) 신설 — `nb-tw-py` 뒤. SQL CI PASS 로그(`feature_events=9; label_events=2; future_feature_rows=0; boundary_overlap=0`) + `BETWEEN` 의도적 변형 `BLOCKED` 로그(`boundary_overlap=1`, recovery) + 다음 요청. 정적 게이트 예시(실행 검증 대상 아님)로 명시.
- **8.6 reviewing-ai-sql**: `nb-rv-mcp-contract`(md) 신설 — `nb-rv-final` 뒤. docs/sql-feature-contract.md(yaml) + validation/review_feature_table.sql(sql) + 읽기전용 MCP 설정(yaml, `allowed_tables:[users,events,item_tags]` — 수정내용 교정본 반영, items 제거·item_tags 추가) + readonly-db review 로그(`n_rows=6; n_users=6; duplicate_users=0; future_feature_events=0; invalid_labels=0; event_id_loss=0; READY_FOR_HUMAN_REVIEW`) + 짧아진 다음 요청 2건. 또 `nb-rv-md-defective` 문면 강화.

**`intentional_wrong_result` 스키마 결정:** content-schema를 확인한 결과 `intentional_wrong_result`는 **스키마 미지원 필드**(§4.1/§8은 `intentional_error`만 지원). 코드베이스 grep에도 소비처 없음. 따라서 md 8.6이 결함 SQL에 붙인 `intentional_wrong_result: true; intentional_error: false` 표지에서 **미지원 필드를 신설하지 않고** 결함 셀 `nb-rv-defective`의 `intentional_error: false`(v3부터 유지)를 그대로 두고, "에러(트레이스백)로 끝나지 않고 정상 실행되어 그럴듯한 5행을 반환하는 오답 — 결함은 실행 실패가 아니라 결과 숫자로만 드러남"을 `nb-rv-md-defective` markdown 해설에 명시했다.

**8장 연속성 재검증:** 26개 code 셀 `full_solution`을 절 순서로 이어붙여 `tools/viz/.venv/bin/python`으로 1회 실행 — 단일 `con`·`show()`·`sql_ledger`가 8.1→8.6 전 구간 유지되고 각 셀 `static_output`이 문자 일치(0 mismatch). 검증 커맨드: `/private/tmp/.../continuity.py`(및 통합 `verify_all.py`).

**블록 정합 재검증:** 26 code 셀 × 3변형 전부 — 슬롯 코드 등장순·앵커 유일(`count==1`), hard 1슬롯 `answer==full_solution` 및 `''.join(blocks)==full_solution`, inline `blocks==[slot answers]`, distractor medium만 동수, hints easy=슬롯수/medium=1/hard=0, reveal easy=false else true. 0 fail. (증분은 markdown 셀만이라 code 셀 변경 0 — 재저작 없음.)

**viz 판단:** 신규 md의 `> [시각자료 예정 …]` 6개 메모를 기존 8 frames 엔트리와 대조 — 상태·수치가 모두 일치(8.1 스키마지도, 8.2 join-rows(customers/transactions 3/5)·join-miss(공유DB item999), 8.3 group-by, 8.4 cte-steps 14·3·3·6, 8.5 time-window, 8.6 sql-review). **전부 무변경 — 손대지 않음.** 28/28 프레임·8/8 src 실재 확인.

**binds_cells:** 6개 절에 신설 셀 id를 앵커 직후 삽입 — 합집합==전 57셀(누락·중복 0), 절별 순서는 노트북 순서의 부분수열.

**새 md 누락 검사(v4 ADDED CHECK):** 각 md의 code-part `#### 다음 요청`(6/6)·하네스 정적 로그/발췌 fence·계약표를 대응 신설 셀에서 계수 대조 — 전부 반영. **의도적 미반영 2건**: (1) md 8.1 code-part의 items/users/events 데이터 미리보기 표 → v3가 CREATE/INSERT 코드로 직접 보여 주므로 별도 미리보기 표 미신설(중복 회피). (2) md 8.2 code-part의 customers/products/transactions 미리보기 표·setup → 단일소스 불변식으로 미신설(위 판단 지점). concept-part ###(절당 6개)는 v3 concept에 이미 반영된 코어라 무변경.

---

## 흐름 주석·타입 어노테이션 패스 (2026-07-23, 담당 D)

트랙 표준 §4 "흐름 주석·타입 어노테이션"(2026-07-23 확정) + prog-comments-spec 적용. **notebook.json code 셀만** 수정, 로직·데이터·static_output·셀 구성 불변.

- **SQL/파이썬 주석 구분(과제 지시 반영)**: 질의문 자체가 학습 대상이므로 **SQL 셀은 질의 문자열 내부 `--` 주석**(질의 판단: JOIN 종류·ON vs WHERE·팬아웃/사전집계·반개방 시간경계·집계 그레인 등)을 우선. **파이썬 층은 `#` 주석**(검증 불변식·HOLD 결정·재사용 등). SQLite가 `--`를 무시하므로 실행 출력 불변(재실행으로 확인).
- **대상**: code 셀 26개(전부, 이전엔 주석 0개). concept.json에 ``` fence 6개가 있으나 code 셀 패스 범위 밖(별도 확인: 정적 계약/로그/발췌라 손대지 않음). 노트북 md 셀에 fenced python 없음.
- **방식**: `full_solution`에 전줄 주석만 삽입(인라인 없음) — 원본 라인 바이트 불변으로 easy/medium 슬롯 answer·block_split 자동 정합. `--` 주석은 감싸는 SQL 들여쓰기에 맞춤.
- **셀당 주석 수 분포**(comments→cells): {1:3, 2:15, 3:5, 4:1, 5:2}. 1개는 짧은 검증/재사용 셀(nb-sw-verify, nb-ct-stages, nb-rv-reuse).
- **타입 어노테이션**: `nb-sw-create`의 `def show(sql):` → `def show(sql: str) -> None:` 1건(장 전체 공용 헬퍼, 슬롯 answer 아님 → easy/medium slots 무변경).
- **hard 블록 재조립**: 원 블록 경계 보존, 주석을 설명 대상 라인의 블록에 귀속, `''.join(blocks)==full_solution` 보장.
- **세 변형 동기화**: 공유 full_solution 3변형 동일 갱신, easy/medium 슬롯 answer 갱신 0건, distractors/hints/reveal 불변.

**검증 ①~⑤ (전부 PASS)**: ① JSON 유효(57셀). ② 블록 정합 26×3변형(inline blocks==answers·hard concat==full·앵커 유일·distractor≠answer·동수). ③ 연속 실행 static_output 문자 일치 — easy/medium/hard 각각 26/26 match, 0 mismatch(단일 `con`·`show()`·`sql_ledger`가 8.1→8.6 유지). ④ static_output·hints·reveal 스냅샷 대비 무변경. ⑤ 주석 없는 3행+ code 셀 0개(SQL `--`도 주석으로 계수). binds 필드 없음.
