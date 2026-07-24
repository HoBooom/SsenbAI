# notes — programming/ai-era-coding (1장 AI 시대의 코딩 방식)

## 2026-07-19 1장 개념 본문 저작

산출물: `concept.json` 6절 + frames viz 5종(13프레임) + 소스 6개(`textframe.py` 포함).
`notebook.json`은 스펙 §1·§6에 따라 저작하지 않았다(스키마 블로커).
`lesson.json`은 `metadata.status`만 `draft` → `in_review`로 변경했다.

이 장은 트랙 표준 §2에서 **개념 전용(마인드셋)**으로 분류된 장이다. 스펙 지시대로 code 블록을 최소로
(총 2개) 두고, **AI 협업 대화 예시(§5 규약)를 본문의 중심축**으로 삼았다. 대화 예시는 총 7쌍/개다.

### 섹션별 콘텐츠 축 적용/생략

| 절 | ①개념 | ②AI 연결 | ③표기 차이 | ④코드 | ⑤실무 |
|---|---|---|---|---|---|
| 1 what-ai-does-well | 정보 소재(코드 안/밖)로 나눈 작업 경계 | 절 전체가 AI 연결 | 생략 — 이 장에 수식 없음 | 0개(마인드셋 절, 억지 코드화 금지) | 월별 매출 집계 작업 배분표 |
| 2 anatomy-of-a-good-request | 목표·현재 상태·제약·검증 기준 네 조각 | 나쁜/좋은 요청 짝 + 30초 점검 | 생략 | 0개 | `orders.csv` 12,480행 시나리오, 검증 기준→4장 assert 예고 |
| 3 read-review-test-ask | 읽기·검토·테스트·되묻기 루프 | 되묻기 요청 짝(수정 요청 vs 설명 요청) | 생략 | 0개 | 의심 자리 5종 표(7·8장 예고), 소형 데이터 테스트 |
| 4 confident-wrong-answers | 환각·데이터 가정·낡은 사용법 | 절 전체가 AI 한계 | 생략 | 1개(없는 메서드 → AttributeError 실측) | 검토 5분일 때의 의심 순서 3단계 |
| 5 what-not-to-paste | 3종 금지 정보 + 대체 4종 | 위험한/안전한 요청 짝 | 생략 | 0개(환경·보안 소재 — 실행 검증 불가) | 키 폐기·마스킹·팀 정책, `.env`는 3장 예고 |
| 6 rewrite-a-vague-request | 네 조각 재작성 4단계 | 요청 3종(출발점·재작성·AI 응답 발췌) | 생략 | 1개(행 수 확인 3줄) | 60줄 스크립트 개선 시나리오, 1~5절 회수 |

축 ③(수학 표기 vs 코드 표기)은 6절 모두 생략했다 — 이 장에 수식이 없다.
`body.katex`는 전 절 `false`, `formula` 블록 0개(트랙 표준 §3 기본값).
축 ④는 1·2·3·5절에서 생략했다. 네 절 모두 판단·습관이 내용이라 실행 가능한 최소 예제를 만들면
개념과 무관한 장식 코드가 된다(트랙 표준 §3 "억지 코드화 금지" + 스펙의 "code 0~2개" 지시).

### 시각자료 — 난점 → 표현 → 상태

난점 스캔에서 6절을 훑어 "글로는 구조가 안 잡히는 지점"만 골랐다. 5개 절에 1개씩, 6절은 0개다.

1. **`work-split-states`** (1절, 3상태) — 난점: AI/사람 역할이 목록 두 개로 제시되면 병렬 나열로 읽혀
   둘이 맞물려 도는 구조가 안 보인다. 표현: 박스-화살표 다이어그램(트랙 표준 §6 구조·흐름).
   `ai`(왼쪽 강조) → `human`(오른쪽 강조) → `handoff`(`draft` / `next ask` 왕복 화살표).
   본문의 "사람이 정하고, AI가 쓰고, 사람이 확인한다"가 프레임 하단 문구와 결속된다.
2. **`request-anatomy-states`** (2절, 3상태) — 난점: "좋은 요청"이 문장력 문제로 읽혀, 결과가 갈리는
   원인이 빈칸이라는 점이 안 보인다. 표현: 왼쪽 고정폭 요청 텍스트 + 오른쪽 네 슬롯.
   `vague`(네 칸 비고 `guessed by AI`) → `parts`(각 칸의 정의) → `filled`(요청 4줄이 각 칸에 연결).
   `filled` 프레임의 네 줄은 본문 "나은 쪽 요청"의 요약(`orders.csv`, 12,480행)과 같은 시나리오다.
3. **`review-loop-states`** (3절, 2상태) — 난점: 네 동작이 조언 목록으로 읽히고, 건너뛴 대가가 뒤로
   밀린다는 구조가 안 보인다. 표현: 박스-화살표. `paste`(직선 + `BUG FOUND LATER`) vs
   `loop`(READ·REVIEW·TEST 삽입 + TEST→ASK 되돌림 화살표 = 네 번째 동작 "되묻기").
4. **`hallucination-check-states`** (4절, 3상태) — 난점: "실행이 잡아 주는 실수"와 "에러 없이 통과해
   사람만 잡는 실수"의 차이가 글로는 안 잡힌다. 표현: 고정폭 코드 프레임 + 의심 지점 상태 분해.
   `answer`(전문) → `api`(`scores.average()` — 본문 code 블록과 같은 실수) → `data`(`profit`/`revenue`
   컬럼 가정 + 0 나눗셈). 프레임은 **예시 코드**이며 `AI ANSWER (illustrative)` 라벨을 프레임 안에 박았다.
5. **`paste-risk-states`** (5절, 3상태) — 난점: 금지 목록만으로는 "그럼 무엇을 넣어야 맥락이 전달되나"가
   안 보인다. 표현: 고정폭 텍스트 3단계 + 위험 마커. `raw`(키·비밀번호·PII에 `!` 마커) →
   `masked`(자리표시자) → `schema`(컬럼·타입·범위·결측률 + 지어낸 예시 행). 프레임의 값은 전부 가공값이다.

**viz 0개 절과 사유**
- 6절 rewrite-a-vague-request — 요청 before/after 도식은 2절 `request-anatomy-states`와 정확히 같은
  표현이 된다(중복 반려 회피). 이 절의 학습 포인트는 구조가 아니라 **문장을 실제로 고쳐 쓰는 과정**이라
  본문의 요청 블록 3개(출발점 → 4단계 → 재작성)가 도식보다 정보량이 많다.

디자인: 전 프레임 `textframe.py`(4장에서 복사) 팔레트 상수(DESIGN.md), 프레임 내 한글 0,
각진 Rectangle, 다중 상태 고정 캔버스 1280×720(`bbox_inches` 미사용). 고정폭은 DejaVu Sans Mono,
라벨은 DejaVu Sans. 전 13프레임을 Read로 열어 자가 검수했고 2건을 수정 후 재렌더했다 —
① `request-anatomy-states` vague/parts의 요청 한 줄이 프레임 세로 중앙에 떠 있어 GOAL 슬롯 높이로 정렬,
② `review-loop-states` paste의 `BUG FOUND LATER` 상자가 프레임 우측 테두리에 닿아 폭 축소.
프레임 제목·라벨의 em dash(`—`)는 4장 승인 선례를 따랐다(한글 금지 규칙의 대상이 아님).

`scripts/sync-viz-assets.py`는 담당 디렉토리 밖 산출물을 건드리므로 실행하지 않았다(스펙 §6 — 리더 일괄).

### code 블록 static_output 검증

2개 블록을 `tools/viz/.venv/bin/python`(Python 3.13.3)으로 실제 실행해 대조했다. **2/2 PASS**.

```
[PASS] confident-wrong-answers / summarize.py    (AttributeError traceback)
[PASS] rewrite-a-vague-request / check_rows.py   (in 6 / out 4 / dropped 2)
```

traceback은 지어내지 않았다 — 실제로 `list.average()`를 호출하는 최소 스크립트를 실행해 받아왔다.

**경로 일반화(트랙 표준 §4 예외 규정 적용):** 실행 디렉토리 절대경로 → `/home/user/project/summarize.py`로
치환했다. 행 번호·앵커(`~~~^^^`, `^^^^`)·메시지·프레임 순서는 실측 그대로다. 이 장에는 표준 라이브러리
프레임이 등장하는 traceback이 없어 `/usr/lib/...` 치환은 발생하지 않았다.

**파이썬 버전 의존(3.13.3 기준):** `~~~^^^`·`^^^^` 앵커 표시는 3.11+에서만 나온다. `summarize.py`의
6행 프레임은 `print(report(scores))`에서 호출 부분만 앵커가 찍히고, 4행 프레임은 f-string 안의
`values.average` 부분만 찍힌다 — 둘 다 실측 그대로다.

### 판단이 필요했던 지점

1. **code 블록을 어디에 둘지.** 스펙은 0~2개를 허용했고, "AI 응답 예시 검증 장면 등 꼭 필요할 때만"이라는
   단서를 달았다. 4절(환각이 실제로 어떻게 드러나는가)과 6절(검증 기준을 실제로 확인하는 장면)이 정확히
   그 조건이라 판단해 각 1개씩 배치했다. 1·2·3·5절은 0개다.
2. **4절 code 블록과 4장(에러 구조)의 중복 우려.** 4장이 traceback 읽는 법 자체를 다루므로, 이 장에서는
   traceback을 **구조 해설 없이 "환각이 실행에서 드러나는 증거"로만** 썼다(마지막 줄과 `^^^^` 표시만 언급).
   해설 문장도 "어디를 어떻게 읽는가"가 아니라 "이 유형은 실행하면 즉시 잡힌다"에 초점을 맞췄다.
3. **의도적 오류의 정체 명시(트랙 표준 §5).** 4절 code 블록 앞 문장에 emphasis 스팬으로
   "이 코드는 일부러 틀린 예시입니다"를 박았고, `explanation_md`에서 올바른 대안(`statistics.mean`,
   `sum/len`)까지 제시했다. `hallucination-check-states` 프레임에도 `AI ANSWER (illustrative)` 라벨을
   넣어, 프레임만 따로 보는 학습자도 예시임을 알 수 있게 했다.
4. **5절의 예시 데이터.** 실명·실제 키가 들어가면 콘텐츠 자체가 이 절의 규칙을 어기게 된다. 프레임과 본문의
   키·전화번호·이메일·주소는 전부 형식만 맞춘 가공값이며(`sk-live-...`는 실재하지 않는 문자열),
   `example.com` 도메인을 썼다.
5. **한 줄 정리 개수.** 1·2·3·4·5절 각 2개, 6절(종합) 0개다. 트랙 표준 §3의 "소제목 4개 이상이면 3개까지"
   여유를 쓰지 않고 2개로 맞췄다 — 이 장은 소제목 단위가 서로 강하게 이어져서 정리를 더 넣으면 흐름이 끊겼다.
6. **`### 흔한 오해`의 적용 범위.** 오해가 실제로 존재하는 1~5절에 두고 6절은 생략했다(종합·마무리 절).
7. **트랙 정체성 톤(§1).** "AI가 해 주니 몰라도 된다"와 "AI 없이 다 짜야 한다"를 둘 다 명시적으로
   부정하는 문장을 1절에 넣고("맡기려면 확인할 줄 알아야 합니다"), 6절 마무리에서 다음 장들의 학습 이유를
   "AI를 대신하기 위해서가 아니라 확인할 수 있게 되기 위해서"로 회수했다.
8. **다른 장으로의 예고 연결.** 2절→4장(assert), 3절→7·8장(결측·JOIN), 4절→3장(환경·버전),
   5절→3장(`.env`), 6절→4장(assert). 모두 한 줄 언급이며 내용 선행은 하지 않았다.

### 재현 커맨드

```bash
# 개념 본문 생성 (생성기는 scratchpad에 있고 산출물만 커밋 대상)
python3 <scratchpad>/ch1/build_concept.py

# static_output 검증 (concept.json에서 code 추출 → 실행 → 경로 정규화 → 대조)
python3 <scratchpad>/ch1/verify_ch1.py

# 시각자료 렌더
cd _workspace/content/programming/ai-era-coding/visualizations/src
/Users/hobongs/Desktop/SsenbAI/tools/viz/.venv/bin/python work-split-states.py
/Users/hobongs/Desktop/SsenbAI/tools/viz/.venv/bin/python request-anatomy-states.py
/Users/hobongs/Desktop/SsenbAI/tools/viz/.venv/bin/python review-loop-states.py
/Users/hobongs/Desktop/SsenbAI/tools/viz/.venv/bin/python hallucination-check-states.py
/Users/hobongs/Desktop/SsenbAI/tools/viz/.venv/bin/python paste-risk-states.py
```

---

# v2 전면 재저작 (2026-07-20) — 새 학습자료 이관

소스: `ssenbai_학습자료/프로그래밍.데이터 for 인공지능/01_AI_시대의_코딩_방식/1.1.md ~ 1.6.md`
표준: `prog-v2-spec.md`(§10 파일럿 학습 사항 우선) + programming-data-track.md + subjects/01.

## 0. 이 회차의 구조 변화

기존 1장은 "개념 전용"이라 노트북이 없었다. 새 자료는 **전 절에 `## 코드로 이해하기`가 있어
notebook.json을 신규 생성**했다(스펙 §1-1). concept.json·visualizations/index.json도 새 자료로 덮어썼다.

- concept.json: 6섹션, 블록 197개(24/38/30/39/39/27), 소제목 33개, visual 6개
- notebook.json: 61셀 (code 21 · markdown 40) — md의 python 블록 21개와 1:1
- 변형: 21셀 × 3변형(easy·medium·hard) = 63변형, 전부 `role: "practice"`

## 1. 절별 이관 메모

| 절 | 섹션 id | concept 블록/소제목 | 노트북 셀(code/md) |
|---|---|---:|---|
| 1.1 | what-ai-does-well | 24 / 4 | 9 (3/6) |
| 1.2 | anatomy-of-a-good-request | 38 / 5 | 10 (3/7) |
| 1.3 | read-review-test-ask | 30 / 5 | 11 (4/7) |
| 1.4 | confident-wrong-answers | 39 / 7 | 13 (5/8) |
| 1.5 | what-not-to-paste | 39 / 7 | 8 (3/5) |
| 1.6 | rewrite-a-vague-request | 27 / 5 | 10 (3/7) |

- 훅은 md의 `> **TL;DR**: …` 콜론 형식을 우리 표준(emphasis 스팬 + em dash)으로 변환. 문장 내용은 md 그대로.
- `### 소제목`은 각각 독립 text 블록, 소제목 사이에 구분선 블록(`<br>\n\n---\n\n<br>`) 삽입(첫 소제목 앞 제외).
- 마크다운 표는 **그대로 유지**(remark-gfm 렌더). 목록으로 풀어쓰지 않았다.
- `> **핵심 감각**` 인용(1.1·1.2)은 md 라벨 그대로 독립 블록으로 유지. **`한 줄 정리`는 md에 없으므로 만들지 않았다**(§10.4).
- `> **이 절의 결론**`과 `### 데이터 안내`는 전부 노트북 마지막 markdown 셀로 이관(스펙 §2).
- 개념 파트에 남긴 코드는 좌우 역할 분리(track §3)에 따라 **실행 흐름이 아닌 관용구 2건**뿐이며, 둘 다 `code` 블록이 아니라 text 블록 안의 fenced 예시로 두었다:
  1.2의 `assert` 3줄(검증 기준이 테스트가 된다는 예시 — 변수가 노트북 소유라 단독 실행 불가), 1.5의 환경변수 diff.
  나머지 흐름 코드는 전부 우측 노트북 소유이며 좌·우 코드 중복은 없다.
- 학습목표 블록·`### 스스로 확인하기`는 도입하지 않았다(폐지 규칙).

## 2. 노트북 셀 귀속 규칙 적용(§10.1)

`[직전 코드 해설] + [다음 ### 소제목] + [그 아래 산문]`을 한 markdown 셀로 묶었다.
예: `nb-s1-md-diff`는 초안 해설 + diff + diff 해설 + `### 확정된 정책을 코드로 옮깁니다`를 한 셀에 담는다.

예외로 나눈 곳(성격이 확연히 다른 경우):
- AI 요청 예시는 **자체 markdown 셀**로 분리했다(track §5 대화 규약 — 요청/응답/해설 독립 블록).
  라벨은 `**[요청]**`, 나쁜 요청↔좋은 요청 짝은 `**[요청 — 나쁜 예]**`/`**[요청 — 좋은 예]**`, 되묻기는 `**[되묻기]**`.
- AI 초안 코드 앞에는 `**[AI 응답(예시) — 초안]**` 라벨 셀을 두었다(1.1 `nb-s1-md-draft`, 1.3 `nb-s3-md-draft`).
- 1.2에서는 나쁜 요청과 좋은 요청이 셀로 떨어지므로, `nb-s2-md-read`에 **두 요청의 차이(무엇이 추가됐는지)를 짚는 해설 한 문장**을 두어 track §5의 "짝 제시 + 차이 명시"를 만족시켰다.

**의도적 오류의 정체 명시(track §5 반려 사유 대응)** — 학습자가 틀린 코드를 정답으로 기억하지 않도록 전부 직후 해설에서 해소:
- 1.1 `draft_net_sales`: 환불 "요청"을 환불 "완료"로 취급하는 가정 → `nb-s1-md-diff`에서 지적 + diff 제시.
- 1.3 `ai_draft`: `>` 경계 누락 + `is_test` 필터 없음 → `nb-s3-md-read`에서 3개 항목으로 지적.
- 1.4 `scores.average()` / `row["revenue"]`: md 본문이 "일부러 틀리게 만들었습니다"라고 먼저 밝힘.
- 1.6 `current_monthly_sales`: 레거시 코드(AI 산출물 아님)라 별도 라벨 없이 문제 5가지를 직후 셀에서 열거.

## 3. static_output 실측 검증

검증 방식: 21개 code 셀의 `full_solution`을 **절 순서대로 이어붙여 한 네임스페이스에서 연속 실행**하고
셀별 stdout을 `static_output`과 문자 단위 대조. 의도적 종료 셀은 없다(1.3·1.4의 실패 셀은 모두
`try/except`로 스스로 잡아 출력하므로 스크립트가 끊기지 않는다) → 분할 실행 불필요, 1회 통과.

```bash
# 연속 실행 + 셀별 출력 수집
tools/viz/.venv/bin/python <scratchpad>/ch1v2/run.py
# 산출물 전체 검증(스펙 §7 전항목, 916 checks)
tools/viz/.venv/bin/python <scratchpad>/ch1v2/verify.py
```

환경: `tools/viz/.venv/bin/python` — Python 3.13.3 / pandas 3.0.3 / numpy 2.5.1 / matplotlib 3.11.0.

### md와 달라진 점 (실측 우선 — 1건)

**`nb-s2-inspect`(1.2)의 dtype 표기.** md의 ```text 는 pandas 2.x 기준으로

```
order_id      object
ordered_at    object
status        object
amount        object
```

이지만, 검증 환경(pandas 3.0.3)의 실측은 `object`가 아니라 **`str`**이다. 스펙 §3-2에 따라
**실행 결과를 `static_output`으로 채택**했다(4줄 모두 `str`, 마지막 `dtype: object` 줄은 실측 그대로 유지 —
이 줄은 Series 자체의 dtype이라 pandas 3.x에서도 `object`다).

§10.6의 "본문도 함께 보정" 점검 결과 **보정 대상 문장은 없었다.** 이 출력을 설명하는 md 문장은
"날짜와 금액이 모두 문자열이고, `A005`가 두 번 등장합니다"인데, `str` 표기는 오히려 이 서술과 더 정확히
일치한다. `object`라는 단어를 본문에서 쓰는 곳이 없어 수정할 문장이 발생하지 않았다.
그 외 20개 셀은 md의 ```text 와 실측이 문자 단위로 일치했다.

- traceback 경로 치환: **해당 없음.** 이 장의 에러 출력은 모두 `except`로 잡아 메시지만 출력하는 형태라
  파일 경로가 찍히는 traceback이 없다(치환한 곳 0건).
- 난수·외부 파일·네트워크: 없음. 전 데이터가 코드 안에서 생성되는 합성 데이터라 §10.2의 소스 파일 생성 셀도 불필요했다.
- 출력 없는 셀: `nb-s1-draft`(함수 정의만) → `static_output: ""`(§10.3, 억지 print 추가 안 함).

### intentional_error 표식 (4건)

`static_output`이 에러로 끝나는 셀만 `true`(track §7 판단 기준 — "버그를 심었는가"가 아니라 "출력이 에러로 끝나는가"):
`nb-s3-boundary`(AssertionError) · `nb-s4-attr`(AttributeError) · `nb-s4-key`(KeyError).
`nb-s1-draft`·`nb-s3-draft`는 **버그가 있지만 정상 출력으로 끝나므로 `false`** 로 두었다 —
"조용히 틀리는 코드"가 이 장의 소재라 오히려 에러 스타일로 그려지면 안 된다. 이 판단은 검수 확인 요망.

## 4. 시각자료 — 전 6종 신규 렌더 (기존 5종은 미참조로 남김)

**기존 5종은 전부 재사용 불가로 판정**했다(§4·§10.5에 따라 실물 프레임을 Read로 열어 확인):

| 기존 viz | 실물 프레임 확인 결과 | 판정 |
|---|---|---|
| `work-split-states` | 좌열이 BOILERPLATE/SYNTAX TRANSLATION/API RECALL/FIRST DRAFT — 새 md의 `규칙을 코드로 옮기기·반복 수정·테스트 초안`과 항목이 다르고, 우열에 `권한·승인`이 없다. 새 메모가 요구하는 5단계 왕복 흐름도 없음(화살표 2개뿐) | 신규 |
| `request-anatomy-states` | 2번 상태가 "네 슬롯 설명"인데 새 메모는 "AI가 임의 가정으로 채움"을 요구. 데이터도 `orders.csv, 12480 rows`로 새 md(`ordered_at`/월별 순매출)와 불일치 | 신규 |
| `review-loop-states` | `paste and ship` 대비 구조로, 새 메모의 `되묻기·수정 diff·다시 읽기` 고리와 테스트 실패 되먹임이 없음 | 신규 |
| `hallucination-check-states` | **폐기 데이터 기반** — `sales.csv`/`profit`/`revenue`로 그려졌는데 새 md는 `net_sales·cost·units`와 이익률 두 정의를 쓴다(§10.5 재사용 불가) | 신규 |
| `paste-risk-states` | 값이 `sk-live-9f2c…`, `Kim Minji, 010-2345-6789, minji@corp.co.kr`, 스키마도 `customer_id/amount/last_order`로 새 md(`<API_KEY>` 자리표시자, `order_id/ordered_at/amount/status`)와 불일치. 새 메모의 4단계 하단 흐름도 없음 | 신규 |

기존 5종 엔트리는 **index.json에서 삭제하지 않았다**(스펙 §4 — 미참조는 자동 미노출). 총 items 11개(신규 6 + 레거시 5).

### 신규 6종 — 난점 → 표현 → 상태

| id | bound_section | 난점 | 표현(track §6) | 상태 |
|---|---|---|---|---|
| `role-split-loop-states` | what-ai-does-well | 역할 경계가 "쉬움/어려움"이 아니라 "근거가 코드 안/밖"이라는 점 + 1회성이 아닌 왕복 | 2열 대비 + 박스-화살표 파이프라인 | ai / human / loop |
| `request-blanks-states` | anatomy-of-a-good-request | 빈칸은 사라지지 않고 채우는 주체만 바뀐다 | 슬롯 채움 상태 전환(점선 빈칸→주황 추측→파랑 사실) | goal-only / ai-guess / human-filled |
| `approval-loop-states` | read-review-test-ask | 테스트 실패가 사고가 아니라 루프 입력이라는 점 | 6노드 고리 다이어그램 | draft / loop / fail |
| `failure-paths-states` | confident-wrong-answers | 즉시 에러 경로와 조용히 숫자가 나오는 경로의 구분 | 분기 다이어그램 + **실선/점선 선 모양 구분**(메모 요구) | answer / fast-fail / silent |
| `minimize-info-states` | what-not-to-paste | 마스킹보다 "아예 안 보내기"가 기본값 | 고정폭 텍스트 프레임 3단 + 하단 4단계 진행 띠 | raw / placeholder / schema |
| `prompt-specify-states` | rewrite-a-vague-request | 프롬프트가 길어지는 게 아니라 빈칸이 줄어든다 | 5슬롯 + `GUESSES LEFT` 카운터(7→0) + diff/output 연결 | one-line / five-parts / wired |

디자인 준수: vizstyle 팔레트(`textframe.py` 공용 헬퍼 재사용), 각진 형태, 고정 캔버스 1280×720
(`bbox_inches` 미사용 — 다중 상태 전부), 상태 2~4개, **프레임 내 한글 0**(ASCII·숫자만).
기하 은유는 쓰지 않았다(track §6 — 이 트랙 소재 아님).

**자가 검수**: 18개 프레임을 모두 Read로 열어 확인했고, 3건을 발견해 재렌더했다.
① `role-split-loop-states/loop` — 되돌아가는 화살표가 상자를 관통하고 마지막 상자가 캔버스 밖으로 나감 → 흐름을 하단 가로 사슬로 재배치.
② `request-blanks-states/ai-guess` — `guessed` 라벨이 상자 밖으로 넘침 → 상자 안 우측 정렬로 이동.
③ `prompt-specify-states/wired` — OUTPUT 마지막 줄이 패널 테두리에 걸침 → 패널 높이 확장.
본문 수치 결속 확인: `0.250 vs 0.130`(1.4), `03=5000, 04=15000, total=20000`(1.6), `<API_KEY>`·`ordered_at` 스키마(1.5) 모두 좌측 본문·우측 노트북 실측과 일치.

각 viz는 **visual 블록 하나로만** 배치했고(track §6, 2026-07-19), `visual.body_md`에서 상태 라벨을 `**[상태]**`로 회수했다.

## 5. binds_cells

절↔셀 1:N, 절 간 중복 0. 6개 절의 `binds_cells` 합집합 = 노트북 61셀 전부(누락 0·중복 0)이며
순서도 노트북 등장 순서와 완전히 일치한다(markdown 셀 포함). 검증 스크립트에서 자동 확인.

## 6. 판단 지점 (검수 확인 요망)

1. **`stack` 값 — 1.2의 3개 셀만 `pandas`.** 스펙 §3-1의 장별 매핑은 "1장 = `python`"이지만,
   새 자료 1.2의 코드는 실제로 `pd.DataFrame`·`groupby`·`to_period`를 쓰는 pandas 코드다.
   track §4는 "`framework`는 그 블록의 **학습 대상**을 가리킨다 — 표는 `pandas`"라고 규정하므로
   `nb-s2-inspect`·`nb-s2-monthly`·`nb-s2-checks` 3셀만 `pandas`, 나머지 18셀은 `python`으로 두었다.
   (스펙의 장별 매핑은 1장에 pandas가 없던 구자료 기준으로 보이며, `pandas`는 등록 enum이라 게이트 위반은 아니다.)
   장 전체를 `python`으로 통일해야 한다면 이 3셀만 바꾸면 된다.
2. **visual 블록 위치.** 1.2·1.3·1.4의 `> [시각자료 예정]` 메모는 "위치: … 표 바로 아래"라고 적었지만
   메모 자체는 그 표보다 뒤(핵심 감각/해설 문단 다음)에 놓여 있다. 1.1·1.5·1.6은 둘이 일치한다.
   산문 흐름이 끊기지 않도록 **메모가 실제로 놓인 자리**를 채택했다(1.1과 동일한 처리로 통일).
3. **`nb-s1-draft`·`nb-s3-draft`의 `intentional_error: false`** — 위 §3 참조. 버그는 있으나 출력이 정상이라
   에러 스타일 렌더가 부적절하다고 판단했다.
4. **`### 데이터 안내`는 1.2에만 없다.** 1.2 md 원문에 그 절이 없어 만들지 않았다(§8 창작 금지 —
   대신 노트북 도입 셀이 "학습을 위해 만든 가상 주문 로그"임을 밝힌다). 나머지 5개 절은 md 원문대로
   각 절 마지막 markdown 셀에 넣었다.

## 7. 재현 커맨드

```bash
# 산출물 빌드
python3 <scratchpad>/ch1v2/build_nb.py         # notebook.json
python3 <scratchpad>/ch1v2/build_concept.py    # concept.json
python3 <scratchpad>/ch1v2/build_viz_index.py  # visualizations/index.json + lesson.json manifest

# 시각자료 렌더 (신규 6종)
cd _workspace/content/programming/ai-era-coding/visualizations/src
V=/Users/hobongs/Desktop/SsenbAI/tools/viz/.venv/bin/python
$V role-split-loop-states.py
$V request-blanks-states.py
$V approval-loop-states.py
$V failure-paths-states.py
$V minimize-info-states.py
$V prompt-specify-states.py

# 검증 (스펙 §7 전항목 — 916 checks)
tools/viz/.venv/bin/python <scratchpad>/ch1v2/verify.py
```


---

## 델타 이관 (2026-07-21) — 절 1.2 `anatomy-of-a-good-request`

사용자 "정리" 개정판 md(`01_.../1.2.md`)와 기존 산출물을 정규화 대조(문장 집합 diff + 코드 블록 대조)해 실제 델타만 반영. 취지(수정내용.md): 장문 하네스 구조 제거, 좋은 요청 4요소 + 2문장 과목 연결 표지만 유지.

**바뀐 블록/셀 수**
- concept.json: 1개 text 블록 수정(0 신규/0 삭제). "빈자리가 많습니다" 뒤 목록 블록에 누락돼 있던 항목 `- 날짜와 금액이 어느 열인지 모릅니다.`를 2번째로 추가(기존 4항목 → md와 동일한 5항목).
- notebook.json: 1개 markdown 셀 수정(`nb-s2-md-read`). 기존 저자 작성 문단("두 요청의 차이는 길이가 아닙니다…")을 md 원문("이 요청은 코드를 어떻게 한 줄씩… / ### 반복 업무에서는 지속 규칙을 분리합니다 / 하네스는 LLM·에이전트 코어에서 다룸")으로 교체 — 이것이 수정내용.md가 말한 "2문장 과목 연결 표지".
- 코드 셀 3개(nb-s2-inspect/monthly/checks) full_solution·static_output = md의 python 블록과 문자 단위 일치 → 무변경.

**출력 실측 차이**: 없음. 노트북 전 셀 연속 실행(`tools/viz/.venv/bin/python`, 노트북 순서) 결과 nb-s2-inspect/monthly/checks 모두 static_output 문자 단위 일치. (dtype은 이미 pandas 3.x `str` 표기로 기존 반영됨.)

**viz 판단**: `request-blanks-states` 재사용. 새 md의 viz 메모(goal-only→ai-guess→human-filled) = 기존 3상태 프레임과 동일. 프레임 실물 Read로 한글 없음·팔레트·메모 정합 확인.

**판단 지점**: 노트북 접착 markdown(§7)은 md에 없는 우리 저작층이므로, md 교체 시에도 코드 셀 분해·연속성 설계·접착 문구는 보존. 이번 델타는 md가 실제로 바꾼 2곳(목록 1항목 + nb-s2-md-read 문단)만 반영.


---

# v3 전면 재이관 (2026-07-21, 담당 A)

사용자가 전면 재작성한 새 `01_AI_시대의_코딩_방식/1.1~1.6.md` 기준으로 concept.json·notebook.json을 전면 교체했다. 이전 산출물은 구 md 기반(제거된 도구·권한 설명, `Codex/Claude Code`·`GPT/Claude` 제품명 포함)이라 stale였다.

## 장 전체 판단 (v3 규칙 2·5)
- **1장 = 파이썬 선행 없음**: 새 1.x md에 ```python이 0개다(전 절 확인). 따라서 노트북 파트는 **markdown 셀만**으로 구성했다 — 각 `### 소제목`(코드로 이해하기) + ```text/```diff/표를 markdown 셀 본문의 fenced/표로 담았다. code 셀·변형·static_output 없음. 이전 노트북의 code 셀(nb-s1-draft 등)은 전량 markdown 셀로 대체.
- **훅 합성**: 새 1.x md에는 `> **TL;DR**` 훅 인용이 없다(개념부가 산문 도입으로 시작). 그러나 검증 게이트(훅 3라벨 전 절 필수)와 math-track §2b 표준을 지키기 위해, 각 절 개념부 내용을 우리 3라벨(TL;DR/왜/AI 어디에) 형식으로 **충실 변환**했다(새 주장 창작 없음, 제품명 배제 — 트랙 §5). → 판단 지점.
- **viz 전량 제거**: 새 1.x md에 `> [시각자료 …]` 메모가 **한 절도 없다**(grep 확인). v3 규칙 5에 따라 개념 flow의 visual 블록을 전 절 제거. `visualizations/index.json`의 기존 11개 엔트리(work-split-states 등)는 **보존**(미참조 = 자동 미노출).
- static_output 실측 대상 없음(1장 ```text는 markdown 셀 안의 정적 예시 — v3 규칙 6 예외). 표·로그·diff의 수치는 손 검산.

## 수정내용.md '검증 기록' 재검산 (v3 규칙 7)
- 1.1 승인 합계 30,000원 = O101 10,000 + O103 20,000 ✔ (nb-s1-checks: approved_refund_total 30000)
- 1.2 월별 5,000 + 15,000 = 전체 20,000 ✔
- 1.4 전체 이익률 (40+90)/(100+900)=0.130, 행 평균 (0.400+0.100)/2=0.250 ✔
- 1.6 기준선 63,000(8,000+12,000+12,000+9,000+7,000+15,000) / 정책 합계 20,000(8,000+12,000) ✔
모두 본문 수치와 결속 일치.

## 절별 셀 구성 (전부 markdown)
- 1.1: concept 훅+3소제목 / notebook 5셀(intro·draft표·states로그·checks·outro)
- 1.2: concept 훅+4소제목 / notebook 5셀(inspect·compare-diff·checks·contract·outro)
- 1.3: concept 훅+3소제목 / notebook 5셀(fail·ask·diff·checklist·outro)
- 1.4: concept 훅+4소제목 / notebook 5셀(method·schema·margin·ask·outro)
- 1.5: concept 훅+3소제목 / notebook 6셀(intro·compare·scan·minimize·final·outro)
- 1.6: concept 훅+3소제목 / notebook 6셀(baseline·request·diff·boundary·checks·outro)
총 notebook 32 markdown 셀, code 0. binds 합집합==전 셀(누락·중복 0).

# v4 전면 재이관 (2026-07-22, 담당 A)

기존 산출물은 stale(구버전) md 기준(노트북 markdown 전용·code 0, 데이터 서사 상이 — 환불승인 O201 등)이라 증분이 아니라 현재 v4 md(1.1~1.6)를 소스로 concept.json·notebook.json을 **전면 재작성**했다. 섹션 id·순서·title, lesson.json(status=in_review) 무변경. viz index.json은 6개 재사용·신규 0이라 무수정(11개 엔트리 보존).

## 절별 요약

| 절 | concept 블록(소제목/구분선/visual) | 노트북 셀 | 변형 | viz |
|---|---|---|---|---|
| 1.1 what-ai-does-well | 26블록(소제목 4·구분선 3·visual 1) | 9셀(code 2·md 7) | practice easy/medium/hard | role-split-loop-states 재사용 |
| 1.2 anatomy-of-a-good-request | 39블록(소제목 5·구분선 4·visual 1) | 10셀(code 3·md 7) | practice 3변형 | request-blanks-states 재사용 |
| 1.3 read-review-test-ask | 31블록(소제목 5·구분선 4·visual 1) | 10셀(code 4·md 6) | practice 3변형 | approval-loop-states 재사용 |
| 1.4 confident-wrong-answers | 40블록(소제목 7·구분선 6·visual 1) | 12셀(code 5·md 7) | practice 3변형 | failure-paths-states 재사용 |
| 1.5 what-not-to-paste | 42블록(소제목 7·구분선 6·visual 1) | 8셀(code 3·md 5) | practice 3변형 | minimize-info-states 재사용 |
| 1.6 rewrite-a-vague-request | 27블록(소제목 5·구분선 4·visual 1) | 9셀(code 3·md 6) | practice 3변형 | prompt-specify-states 재사용 |

합계: notebook 58셀(code 20·markdown 38). 전 code 셀 3변형(easy/medium/hard). binds 합집합==전 셀(누락·중복 0, 순서 부분수열).

## viz 판정 (6개 전부 재사용)
각 절의 `> [시각자료 예정]` 메모와 기존 프레임을 Read로 실물 대조해 상태·데이터·수치가 v4 md와 일치함을 확인하고 재사용했다.
- 1.1 role-split-loop-states: loop 프레임 = RULE→CODE/REPEATED EDITS/TEST DRAFT | PURPOSE/DATA MEANING/PERMISSION/APPROVAL | REQUIREMENTS→…→NEXT REQUEST 왕복 — 메모와 1:1.
- 1.2 request-blanks-states: human-filled = GOAL/CURRENT STATE(ordered_at·amount str)/CONSTRAINTS/CHECK→assert 3줄 — v4 데이터와 결속.
- 1.3 approval-loop-states: loop = AI DRAFT/READ/MARK RISK/TEST/ASK OWNER/FIX DIFF 고리.
- 1.4 failure-paths-states: silent = MEANING MATCHES 0.250 vs 0.130, SAME ENVIRONMENT lock file+tests — 1.4 이익률 수치와 결속.
- 1.5 minimize-info-states: schema = order_id/ordered_at/amount/status·48,000행 6열·amount 결측 3%·made-up row + NO RAW SHARE→MINIMIZE→SYNTHESIZE→RECHECK 띠.
- 1.6 prompt-specify-states: five-parts = 7 rows dup1/missing1/bad date1, RULES paid+/refunded-/cancelled out, CHECK 03=5000·04=15000·total=20000, GUESSES LEFT 0.
미참조가 된 기존 엔트리(work-split-states, request-anatomy-states, review-loop-states, hallucination-check-states, paste-risk-states)는 index.json에 보존(자동 미노출).

## static_output 실측 (연속 실행, tools/viz/.venv py3.13.3/pandas3.0.3)
20개 code 셀을 절 순서로 한 네임스페이스에서 이어 실행해 실측. md ```text와 모두 일치했으나 **1건 예외**:
- **1.2 nb-s2-inspect `orders.dtypes`**: md는 `object`로 표기했으나 pandas 3.x는 문자열 열을 `str` dtype으로 찍는다(`order_id/ordered_at/status/amount` 모두 `str`, 시리즈 dtype 헤더는 `dtype: object`). 실측 채택. 본문 문장은 "날짜와 금액이 모두 문자열이고"(nb-s2-choices)·"모두 문자열입니다"(concept 요청)로 이미 str과 일관 — object 표기 문장이 없어 별도 본문 보정 불필요(track §10.6 대상 아님).
- 그 외(30000 / all checks passed / 5 review checks passed / 0.250·0.130 / 63000·20000 / mean=4.25 등) md와 문자 단위 일치.

## intentional_error 셀 (3개, 전부 try/except 캐치·raise 아님)
- nb-s3-assert: `AssertionError: boundary-date order A01 disappeared` (초안이 시작일 A01을 놓침을 관찰)
- nb-s4-method: `AttributeError: 'list' object has no attribute 'average'` (없는 메서드)
- nb-s4-keyerror: `KeyError: 'revenue'` (가정한 열 부재)
셋 다 print로 잡아 출력 → 검증기 exec은 raise 없이 stdout 일치. 우발적 raise 셀이 없어 subprocess traceback 실측/경로 일반화 불필요.

## 판단 지점
- **1.2 개념부 파이썬 assert(좌측)**: md 개념 파트의 `assert len(monthly)==...` 3줄 python은 좌우 역할 분리(track §3)에 따라 좌측 concept에서 제거하고 "이 문장들은 그대로 assert가 됩니다. 실제 assert 코드는 오른쪽 노트북의 검증 셀에서 직접 작성하고 실행합니다."로 대체. 실제 asserts는 노트북 nb-s2-checks가 소유.
- **AI 잘못된 초안(1.1 draft_net_sales) + diff**: 실행 산물 없는 illustration → markdown 셀(nb-s1-draft) fenced. code 셀 아님.
- **정적 로그/예시**: state=chargeback…STOP(1.1), tests/test_monthly_sales_boundaries.py + `2 failed…`(1.3), api_exists: REJECTED…(1.4), AGENTS.md/CLAUDE.md/security-boundary.md(1.5), SKILL.md/파일 트리/`6/6 PASS approval=pending`(1.6) → 전부 markdown 셀 fenced(실행 검증 대상 아님, v4 spec 규칙2 + track §4).
- **1.5 개념부 `비밀을 코드와 분리합니다` diff**: 개념 파트(코드로 이해하기 이전)에 속한 illustration diff라 concept flow text 블록의 fenced ```diff로 유지(파이썬 실행 코드 아님).
- **stack**: 1.2 pandas 코드(pd.DataFrame/groupby/to_datetime/to_period) 3셀 = `pandas`, 나머지 17셀 = `python`.
- **셀 접착(track §10.1)**: 코드 셀 직후 해설 산문은 다음 `### 소제목` markdown 셀 앞머리에 병합(md-checks/md-margin/md-schema/evidence/outro 등)해 셀 수 배가 방지.
- **§10.1 예외 분리**: 1.6 코드 파트 후반 정적 예시가 길어 nb-s6-request(5조각 프롬프트)·nb-s6-skill(AGENTS/트리/SKILL/승인로그)·nb-s6-md-improved(diff)로 3개 markdown 셀 분할(리듬 유지).

## 재현 커맨드
- 빌드/실측: `tools/viz/.venv/bin/python {scratchpad}/assemble.py` (build.py 실측 → md_cells.py → concept_cells.py → concept.json·notebook.json 기록)
- 검증: `tools/viz/.venv/bin/python {scratchpad}/prog_v4_verify.py ai-era-coding` → RESULT: PASS (code cells=20, total cells=58), 새 md 누락 계수 GAP 0.


---

## 2026-07-23 흐름 주석·타입 어노테이션 패스 (트랙 표준 §4)

우측 노트북(`## 코드로 이해하기`) code 셀의 흐름 주석을 보강했다. **1장은 파이썬 입문 이전 단계이므로 타입 어노테이션은 부여하지 않고(스펙 §2 절제 규칙 — 2.4 함수 계약부터 적극), 흐름 주석만** 추가했다.

- **주석 추가 셀: 20/20** (전 code 셀). 셀당 1~4개(codeLOC에 비례): 44행 improved 4개, 31행 netsales 4개, 23행 draft 4개 … 6~7행 짧은 셀 1~2개. "왜 이 단계인가·어떤 판단인가"만 적고 줄 번역은 배제(예: netsales `# 규칙에 없는 상태는 조용히 넘기지 않고 오류로 세워 둔다`, margin `# 방식 A/B` 대비 주석으로 두 마진이 갈리는 이유 표시).
- **어노테이션 부여 def: 0** (의도적 — 1장 학습 진도상 def 시그니처 어노테이션은 아직 이르다. net_sales_by_order·ai_draft·summarize_orders·current_monthly_sales·monthly_net_sales·mask_for_example 모두 미부여).
- **easy/medium 슬롯 answer 갱신: 0**. 주석은 전부 슬롯이 아닌 라인 위 독립 주석 줄로 삽입 → 슬롯 answer(코드 라인) 문자열 불변, 앵커 유일성 유지. 오답 블록이 있는 elif/if 슬롯 라인도 주석을 섞지 않음.
- **hard**: 3변형 공유 `full_solution`이 바뀌었으므로 hard 1슬롯 answer==새 full, block_split은 빈 줄 경계 문단 분할로 재생성(''.join==full 재보장). distractors·hints·reveal 불변.
- **의도적 에러 셀(nb-s3-assert/nb-s4-method/nb-s4-keyerror)**: 전부 try/except로 잡아 메시지만 print → 출력에 파일 경로·행번호가 없어 주석 위치 제약 없음. 자유롭게 흐름 주석 부여.
- **재검증**: 전 20 code 셀을 공유 네임스페이스 절 순서 연속 실행(`tools/viz/.venv/bin/python`, Py3.13.3)해 static_output **문자 단위 20/20 일치**. 어노테이션 무부여이므로 런타임 무영향. 백업 대조로 static_output·easy/medium 슬롯·distractors·hints·reveal·intentional_error·markdown **전부 불변** 확인. 코드/데이터/셀 순서 무변경. concept.json·lesson.json 무변경.
