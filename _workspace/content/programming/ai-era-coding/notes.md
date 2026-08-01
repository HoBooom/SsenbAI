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


---

# 개선 라운드 R1 (2026-07-30) — 1절 `what-ai-does-well`

`ssenbai-refine` / `content-refinement` 규율. 대상은 스테이징
`_workspace/refine/programming-ai-era-coding/sections/01-what-ai-does-well.json` +
이 절이 소유한 viz `role-split-loop-states` 뿐이다. **`concept.json`·`notebook.json`·다른 절 스테이징·
다른 절 bound viz·미배치 viz 5건은 손대지 않았다.**

## A. 분량 (브리프 §2 보정식 = (본문+md셀)/600 + viz×1.0 + code×2.5)

| | 본문(주 흐름) | 접기 안 | md셀 | code | viz | 추정 |
|---|---:|---:|---:|---:|---:|---:|
| before | 3,114 | 0 | 3,346 | 2 | 1 | **16.8분** |
| after (본문 개선만) | **2,495** | 436 | 3,346 | 2 | 1 | 15.7분 |
| **최종** (R1·R2 적용, R3 승인 철회, R4·R5 거절) | **2,475** | 436 | **3,146** | 2 | 1 | **15.4분** |

**최종 15.4분 — 대역(10~15분) 상단을 0.4분 넘는다. 리더가 수용 판정했고 "더 깎지 말 것"을 지시했다**
(2026-07-30). 고정비만 6.0분(viz 1.0 + code 5.0)이고 md셀 3,146자가 5.2분이라, 본문을 0자로 만들어도
11.2분이다. 본문 쪽 잔여 레버는 전부 규율 위반이다(§G-1). 요구는 **평균** 10~15이며 이 절은 장에서
가장 가벼운 축이다.

## B. 지운 것 / 접은 것 (기계적 diff 전건 — 블록 단위 SequenceMatcher)

**[정정 2026-07-30]** 1차에 `25 → 23블록 / 유지 13·수정 8·삭제 4·신설 2`로 보고했으나 **접기 자식
2개를 최상위와 섞어 세었다.** 최상위 기준(=`collapse`를 1개로)으로 다시 센다:

| | 수 | 판정 기준 |
|---|---:|---|
| 원문 그대로 유지 | **13** | 바이트 동일 |
| 다시 쓴 것 | **8** | 같은 자리를 새 문면으로 |
| 신설 | **1** | `collapse` 1개 |
| 원본에서 사라진 블록 | **12** | = 다시 쓴 것의 원문 8 + 접기로 옮긴 표 1 + **진짜 삭제 3** |

**최상위 25 → 22.** 접기 자식까지 펼쳐 세면 25 → 23이다. 아래 표는 **후속 블록이 없는 진짜 삭제 3건**과
후속 블록으로 대체된 1건을 구분한다.

**지운 것(후속 블록이 없는 것)**

| 대상 | 자 | 근거 |
|---|---:|---|
| `되돌리기 어려운 작업일수록 사람의 확인 지점도 앞당깁니다…` 문단 | 170 | 바로 아래 §4의 `승인 경계` 문단이 같은 이분법(되돌릴 수 있는 일 / 어려운 일)을 용어와 함께 다시 말한다. 같은 논지가 한 절에 두 번 |
| `좋은 분업은 한 번의 요청으로 끝나지 않습니다.` | 26 | 자산 해설 `**[한 바퀴]**` 마지막 문장이 **글자 그대로** 같은 말을 한다(`좋은 분업은 한 번의 요청으로 끝나지 않는 왕복입니다`). 자산을 열어 확인했다 |
| 5단계 루프 번호 목록(`1. 사람이 목표와 정책을 정합니다 …`) | 120 | 자산 loop 상태가 화면에서 그 다섯 단계를 이미 보여 준다(요구사항→AI 초안→diff·출력→사람 검토→다음 요청). **되풀이일 뿐 아니라 판본이 어긋나 있었다** — 본문 4번째 항목은 `테스트가 완료 조건을 확인합니다`인데 자산 4번째 노드는 `사람 검토`다(결함 ②) |

(위 3건이 진짜 삭제다. 아래는 삭제가 아니라 재작성이므로 구분해 둔다.)

| 대체된 것 | 자 | 처리 |
|---|---:|---|
| 산문 `이 흐름에서 AI는 속도를 높이고…` | 78 | 새 블록으로 다시 씀(내용 보존 — `판단의 위임` 앵커 유지) |

> **의도적 소실 1건을 기록한다.** 위 5단계 목록의 `테스트가 완료 조건을 확인합니다`는 자산 노드에
> 없다. 그 뜻은 §3 네 종류의 **승인** 항목(`행 수·합계·테스트·diff 가운데 무엇을 확인해야 완료로
> 인정할지`)과 우측 `nb-s1-checks` 셀이 받는다. 자산의 상태·노드는 이관 범위 밖이라 늘리지 않았다
> (visualization-standard §9). 다음 라운드에서 이 소실이 아프면 자산 개정으로 다뤄야 한다.

**접은 것 (1건, 436자)**

- `맡기기 좋은 작업 다섯 가지 — 무엇을 주고 무엇으로 확인하나` — §2의 5행 표.
  §2의 논지는 앞 두 블록(`이미 규칙이 정해져 있고, 결과를 기계적으로 확인할 수 있습니다` + `paid`/`refunded`
  구체 장면)에서 완결되고, 표는 같은 공통점의 **예시 다섯 개**다(`content-refinement` §3 ② "같은 논지의
  두 번째·세 번째 예시"). 접힘 통독으로 §2 학습 목표 도달을 확인했다.
- **접기에 앵커를 넣지 않았다** — 게이트가 `CITED_BY_DOWNSTREAM`을 **주 흐름에서만** 찾는다.
  회귀 케이스 ②(앵커를 지우지 않고 접기 안으로 옮김)가 실제로 실패하는 것을 확인했다.

**다시 쓴 것 중 판본 정렬 3건 (결함 ②) + 정밀화 1건 (결함 ⑦)** — 1차에 소제목이 `3건`인데 5항목이
달려 있던 것을 정정한다. 아래 1·2·4가 ②, 5가 ⑦이며 **3은 R1 검증에서 [중대]로 반려돼 철회했다**(§H).

1. **사람이 쥘 네 종류의 이름**을 자산·해설과 글자 단위로 통일했다 —
   `목적 / 의미 / 위험과 권한 / 완료 판정` → **`목적 / 데이터 의미 / 권한 / 승인`**.
   자산 오른쪽 열·`visual.body_md`·훅이 전부 같은 넷을 같은 순서로 부른다. 하류 영향 없음(`위험과 권한`·
   `완료 판정` 두 문면은 이 절 밖 어디에도 없다 — grep 확인).
2. **훅의 "AI가 잘하는 일" 예시**를 자산 왼쪽 열과 동일 문면으로(`규칙을 코드로 옮기기, 반복 수정,
   테스트 초안`). 이전에는 훅 5개 / 표 5개 / 자산 3개로 **세 판본**이었다.
3. ~~**§1의 다섯 질문 ↔ 네 요인**을 잇는 한 구(`이 다섯 줄이 묻는 것은 결국 넷입니다`)~~
   → **철회(R1 검증 [중대]2).** 대응이 실재하지 않는데 개수 동일을 단정했다. 검수 통과 원문으로
   복원했고 `결국 넷`을 게이트 금지 문면에 등록했다. 상세는 §H.
4. **승인 3칸 이름**을 §4 본문에 명시했다(`AI 실행 가능·실행 전 승인·사람만 결정`) — 본문은 2갈래,
   `nb-s1-cards` 표는 3칸이라 학습자가 대응을 만들 수 없었다. 셀 표 헤더와 글자 단위 일치.
5. ⑦ 정밀화 1건 — 접힌 표의 `로그와 코드의 흔한 패턴을 연결합니다` → `로그 메시지와 코드의 반복되는
   형태를 연결합니다`(어근 `흔` 단독 검사에 걸린 유일한 건).

## C. 하류 인용 계약 (저작 **전에** 만들고 빌드 assert로 고정)

`content-refinement` §4. 스크립트: `{scratchpad}/gate01.py`(앵커마다 **어느 절이 어떤 문면으로
부르는지** 주석). 유사도 탐지는 이 유형을 못 잡으므로 수기 등록이 1차 방어선이다.

**`CITED_BY_DOWNSTREAM` 8건**

| 앵커 | 부르는 곳 |
|---|---|
| `허용된 범위 안에서 파일을 읽고, 코드를 수정하고, 테스트를 실행하고` | 2절 훅 "파일을 직접 읽고 수정할 수 있는 도구일수록", 5절 훅 "에이전트가 파일과 명령에 접근한다면" |
| `명령을 실행하거나 네트워크에 연결할 수 있습니까?` | 5절 블록26 "저장소 전체, 환경변수, 네트워크에 접근" → **최소 권한 원칙** |
| `주어진 맥락, 허용된 도구, 권한의 범위, 검증 기준` | 2절이 `검증 기준`을 네 조각 중 하나로 승격(9회), 블록38이 `컨텍스트(context)` 정식 정의 |
| `판단의 위임` | 3절 소제목 "코드를 받는 순간이 아니라 승인하는 순간이 중요합니다" |
| `승인 경계` | 6절 `nb-s6-skill`의 `승인: 자동 수정·발행·원본 덮어쓰기는 사람 승인 전 금지` + `approval=pending` 해설 |
| `정책표에 없는 상태` | 1절 `nb-s1-cards` STOP 로그 사유, 6절 `nb-s6-skill` `중단: 정책 미확정`·순서2 `정책표를 읽습니다` |
| `근거가 고객 약속, 업무 정책, 보안 등 코드 밖에 있으면 사람이 쥐어야 합니다` | 4절 `nb-s4-evidence` "기계는 구현의 일관성을, 사람은 지표의 뜻을 승인", 3절 "되묻기는 코드로 결정하면 안 되는 곳에서 멈추는 기술" |
| `한 번의 요청으로 끝나지 않` | 3절 블록5 "네 동작은 한 번씩 지나가는 체크박스가 아닙니다 … 다음 바퀴가 시작됩니다" |

**`REVIEW_FIXES` 6건** — 훅 3라벨(`**TL;DR**`/`**왜 배우나요?**`/`**AI 어디에 쓰이나요?**`,
math-track §2b 게이트), `> **핵심 감각**`(v2 §1 "md 라벨 그대로 독립 블록 유지"),
`“AI는 단순한 일, 사람은 어려운 일”이라는 구분이 아닙니다`(v1 판단지점7 트랙 정체성 §1),
`**AI 코딩 에이전트**`(트랙 §1 용어 정의).

**`FORBIDDEN` 7건** — 제품명 4종(`Codex`/`Claude Code`/`Copilot`/`Cursor`, 트랙 §5·v3에서 제거),
개념 본문의 ```` ```python ````(트랙 §3 좌우 역할 분리), 폐지 블록 2종.

**회귀 (§6 — "통과한다"가 아니라 "깨뜨린 판본이 실패하는가")** — `{scratchpad}/regress.py`, 10케이스 전건 OK:

```
OK 현재 원고 / 개선 전 원본(오탐 0)                          → 통과
OK ① 앵커 블록 삭제  ② 앵커를 접기 안으로 이동  ③ 검수 반영분 삭제
OK ④ 제품명 재도입   ⑤ 자산에 없는 상태 라벨 인용  ⑥ binds_cells 변경
OK ⑦ 구분선 삭제(1차 구조)  ⑧ index.json 항목 1건 유실           → 전부 실패
```

개선 **전** 원본도 게이트를 통과한다 = 앵커 14건이 전부 실재 문면이고 오탐 0이다.

## D. 노트북 셀 판단 (읽기 전용 — 리더 요청 사항)

**code 셀 2개는 각각 다른 학습 포인트다. 합치거나 빼지 않기를 권한다.**
`nb-s1-netsales` = 확정된 정책을 분기문으로 옮기기(§2 "맡기기 좋은 일"의 실물),
`nb-s1-checks` = 완료 조건을 assert로 확인(§3 **승인** 항목의 실물). 둘을 합치면 "정책→코드"와
"완료 판정"이 한 셀에 섞여 §3의 네 번째 항목이 실습에서 사라진다.

**typed output(`outputs[]`) 승격 대상 없음.** 두 셀의 `static_output`은
`O101: +12000 …/net_sales: 30000`과 `5 policy checks passed` — DataFrame 표도 그림도 아닌
print 스트림이라 계약 D2/D3의 `table`·`image`에 해당하지 않는다(`stream` 유지가 맞다).

**markdown 셀 축소 요청 — 리더 판정(2026-07-30): R1·R2 승인, R3 승인 후 철회, R4·R5 거절.**
리더가 직접 적용했다(`notebook.json`은 저자 권한 밖). 최종 삭제는 **R1·R2 둘**(−200자,
`git diff` 2/2, `validate_notebook` 0건). 결과 md셀 3,346 → **3,146자**, 추정 **15.4분**.

| # | 셀 | 지울 것 | 자 | 근거 |
|---|---|---|---:|---|
| R1 | `nb-s1-outro` | `### 데이터 안내` 소제목 + 그 문단 전체 | 95 | 같은 고지가 절 안에서 두 번. `nb-s1-intro` 2행이 이미 "이 절을 위해 만든 합성 주문 데이터입니다. 실제 고객이나 회사의 정보가 아닙니다"라고 말한다 |
| R2 | `nb-s1-request` | `다음 요청에서는 방금 분류한 경계만 더 분명히 합니다.` + 이어지는 두 번째 요청 blockquote | 105 | **바로 앞 셀 `nb-s1-cards`가 그 세 칸 분류표를 이미 완성해 보여 준 뒤다.** 이미 화면에 있는 결과를 다시 요청하는 프롬프트라 학습자가 얻는 새 판단이 없다 |
| ~~R3~~ | `nb-s1-intro` | ~~마지막 줄 `정책이 정해진 뒤에는…`~~ | — | **승인 철회·원상 복구(바이트 일치).** 리더가 R5를 *"'개념 본문에 같은 취지의 문장이 있다'만으로 노트북 문장을 중복이라 판정하면 안 된다"*로 거절해 놓고 R3은 **정확히 그 금지된 논거**(`개념 §2 재진술`)로 승인했다. 정본에 서로를 부정하는 두 판정을 남길 수 없다 |
| R4 | `nb-s1-intro` | `여기서 사람만 정할 수 있는 질문이 있습니다.` + 세 질문 목록 | 162 | 바로 아래 `확정된 규칙` 표 5행이 그 세 질문의 답을 그대로 담는다(1행↔Q1, 3행↔Q2, 5행↔Q3). **다만 질문→답 리듬을 잃는 대가가 있어 R1~R3보다 판단이 갈린다 — 리더 결정 요청** |
| R5 | `nb-s1-draft` | `이 문제는 코드 생성 능력의 부족보다 **정책 정보의 부족**에서 생겼습니다.` | 44 | 개념 §2 예시 마지막 문장 + §3 핵심 감각과 삼중. 다음 문장(`사람은 "잘못 계산했네"에서 멈추지 않고…`)만 남겨도 이 셀 고유의 행동 지침은 남는다 |

R2 적용 후 `AI 실행 가능·실행 전 승인·사람만 결정` 세 칸 문면이 개념 §4와 `nb-s1-cards` 표에
남아 있음을 **적용 뒤에 다시 확인**했다(둘 다 True). 판본 깨짐 없음.

**거절 2건의 사유를 남긴다 — 다음 라운드에서 같은 제안을 반복하지 않기 위해서다.**
- **R4 거절**: 162자로 0.27분을 얻는 대신 **질문→답 리듬**을 잃는다. 세 질문이 없으면 바로 아래
  확정 규칙 표가 *근거 없는 결정 목록*이 된다. 중복처럼 보인 것은 실제로는 질문과 그 답이었다.
- **R5 거절**: `관찰 → 진단 → 행동` 사슬의 **진단** 자리이고 다음 문장이 그것을 받는다. 개념 본문과
  겹쳐 보여도 **노트북 셀은 실물(초안 코드·diff)을 보며 읽는 자리**라 역할이 다르다.
  → 저자 교훈: "개념 본문에 같은 취지의 문장이 있다"만으로 노트북 문장을 중복이라 판정하면 안 된다.
  좌·우는 **같은 말을 다른 근거 위에서** 하도록 설계돼 있다(트랙 §3 좌우 역할 분리의 이면).

## E. 시각자료 이관 — `role-split-loop-states` frames → v3.1 interactive

**경로 A(직접 저작)**를 골랐다. 이 자산은 2열 대비 + 박스-화살표 루프이고 축·눈금·곡선이 없다 —
visualization-standard §2 표의 "박스&화살표 · 상태 비교 · 자유 배치가 본질"에 해당한다. 경로 C는
플롯 전용이라 억지로 matplotlib에 배치하면 오히려 반려 사유다(§8 체크리스트).

**보존(§9 "보존한다" 열)** — 왼쪽 3항목·오른쪽 4항목·루프 5단계와 그 문면, 상태 3개와 각 상태의 뜻,
하단 두 문구(`왼쪽에서 속도가, 오른쪽에서 방향이 나옵니다` / `한 번으로 끝나지 않습니다 — 검증을
통과할 때까지 돕니다`), 마지막→처음 되돌아가는 화살표. 데이터를 바꾸지 않았다.

**다시 본 것(§9 "다시 본다" 열) — 각각 근거**

1. **라벨 한국어화**(2026-07-28 전환). 영어 원문은 `data-en` 속성에 전건 보존.
2. **`근거가 있는 곳`을 화면 상단 제목에서 열 머리로 옮겼다 — 이번 이관의 실질 개선.**

   > **[정정 2026-07-30 — 1차 기록이 거짓이었다. 2~6절 이관 저자는 이 문단을 반드시 읽으십시오.]**
   > 1차에는 *"레거시는 세 상태 모두 같은 7상자를 색만 바꿔 보여 줬고, 판정 변수가 **화면 어디에도
   > 없었다**"*라고 적었다. **틀렸다.** `.py.bak` 41~45·79~84행과 `frames/*.webp` 3장을 실제로
   > 열어 대조하면 레거시도 판정 변수를 진술한다 —
   > `ai` 제목 `AI is good at rules that are already **decided**` + 힌트 `decided rules -> code and tests`,
   > `human` 제목 `You keep the judgments that **live outside the code**` + 힌트
   > `goal, meaning, permission, approval`.
   >
   > **실제 약점은 다른 것이다.** 그 진술이 (가) 열 옆이 아니라 화면 상단 제목에 있어 항목과
   > 결속되지 않았고, (나) **두 열이 함께 켜지는 `loop` 상태에서 제목이
   > `One loop: you decide, it drafts, you approve`로 바뀌며 사라졌다**(힌트 줄도 `loop`에는 없다).
   > 정작 두 열을 나란히 놓고 "왜 이쪽인가"를 읽어야 하는 상태에서 기준이 없었다 — ④는
   > 세 상태 전부가 아니라 **`loop` 한 상태에** 해당한다.
   >
   > **개선은 옳고 근거만 틀렸다.** 새 자산은 기준을 열 머리로 옮겨 세 상태 모두에서 상시 읽히게
   > 했고, 레거시 제목 3종의 뜻은 `story`·`readout`이 전부 받으므로 잃은 것은 없다.
   >
   > **이 오류의 성격**: 자산 소스를 읽고 판단했으나 `frames/*.webp`를 열어 확인하지 않았다.
   > 같은 라운드에서 ML `index.json` 표본 둘로 "전건 `states` 없음"을 단정했다가 실제 9/35임이
   > 드러난 것과 **같은 실패 모드**다(defect-taxonomy ⑩ 실패모드 C — 없는 선례를 근거로 듦).
   > **레거시를 진단할 때는 소스가 아니라 렌더된 프레임을 연다.** `.py.bak`과 `frames/*.webp`를
   > 보존하는 이유가 이것이고, 실제로 이 보존 덕에 반증됐다.

   이 절이 세우는 기준(`근거가 코드 안 / 코드 밖`)을 두 열 머리에 한 번씩 적었고,
   `visual.body_md`가 그것을 인용한다.
3. **폭 반응형**(레거시는 1280×720 래스터라 좁은 폭에서 글자가 함께 줄었다). 590px 이하에서
   글자·여백만 줄이고 **2열은 유지**한다 — 1열로 접었더니 250px 문서 높이가 1,009px까지 자라
   넓은 폭(628px)과 381px 벌어졌다. `max_height_px`는 고정 높이라 그 최대치가 모든 폭에 적용된다.
4. **루프 띠는 loop 상태에서만 `visibility:visible`**(§5 다음 상태 답 미노출). 브라우저
   `innerText`로 ai·human 상태에서 루프 문자열이 **DOM에 나오지 않음**을 확인했다.
   반대로 두 열은 반대 상태에서 faint로 남긴다 — 대비 자체가 레거시의 학습 의도라 감추지 않았다.
5. **칩 사이 화살표는 590px 이하에서 감춘다.** 줄바꿈된 자리의 화살표는 방향을 거짓으로 읽히게
   한다. 그 폭에서는 `①~⑤` 번호와 `⑤ 다음 요청 → ① 요구사항` 띠가 순서를 나른다.

   > **[R1 검증 [중대]1 — 이 설계가 본문·alt를 거짓으로 만들었다]** 이 반응형 설계를 해 놓고
   > `visual.body_md`에 `…다음 요청이 **한 줄로** 이어지고`, `states[loop].alt`에
   > `다섯 칸이 **화살표로** 이어지며`라고 썼다. **개념 pane 하한은 `ResizableSplit MIN_RATIO=0.3`
   > 기준 약 295px이고, 1024~1180px 노트북의 기본 50:50 분할(pane 492~570px)과 스플리터를 왼쪽으로
   > 당긴 모든 경우가 590px 이하에 든다** — 즉 흔한 폭에서 화면은 3열 2행이고 화살표가 없다.
   > 대조군은 `한 바퀴로 이어지고`라 폭과 무관하게 참이었으므로 **개선이 없던 거짓을 만든 것**이다.
   > 하필 이 절은 "화면을 읽고 손으로 세라"를 훈련시키는 자리이고 트랙의 첫 화면이다.
   >
   > 고쳤다 — 본문은 `①부터 ⑤까지 차례로 이어지고, ⑤에서 다시 ①로 돌아옵니다`, alt는
   > `다섯 칸이 번호 순서로 놓이며…`로. **번호와 되돌아가는 띠는 전 폭에서 보인다.**
   > 게이트에 `LAYOUT_CLAIMS`(`한 줄로`·`한 행으로`·`가로로`·`일렬로`)를 등록해 `visual.body_md`와
   > `states[].alt` 양쪽에서 막는다(회귀 ⑬·⑬-b).
   >
   > **일반 교훈**: 반응형 자산에서 본문이 참조해도 되는 것은 **전 폭에서 불변인 것**(번호·라벨·
   > 색·존재 여부)뿐이다. 배치(줄·행·나란히·화살표)는 참조하지 않는다.

**색 — 챕터 전체 감사(defect ⑥·⑨)**

이 절 자산은 **파랑 = AI에게 맡길 것 / 주황 = 사람이 쥘 것**이다(레거시 유지). 같은 챕터의 배치
자산 5건 소스를 전부 읽어 대조했다:

| 자산 | 파랑 | 주황 |
|---|---|---|
| 2절 `request-blanks-states` | 사람이 확인한 사실 | AI가 추측으로 채운 칸 |
| 3절 `approval-loop-states` | 정상 루프 | 테스트 실패 → 되묻기 |
| 4절 `failure-paths-states` | 일반 경로 | 즉시 실패 경로 |
| 5절 `minimize-info-states` | 안전한 단계 | 위험한 원본 값 |
| 6절 `prompt-specify-states` | 확정·개선 | 추측·문제(`GUESSES LEFT`) |

챕터의 색 문법은 **파랑 = 이미 확정되어 기계가 확인할 수 있는 것 / 주황 = 코드 밖에 근거가 있어
추측하면 안 되는 자리**로 읽힌다. 1절의 배정(파랑 = 규칙이 확정된 일 / 주황 = 사람이 정해야 할 판단)은
이 문법과 **일치**하므로 바꾸지 않았다. 문자열 충돌은 현재 0이다 — 나머지 5건은 아직 frames(영문
라벨 래스터)라 한국어 문자열이 겹치지 않는다. **다만 2~6절을 이관할 때 이 색 문법을 명시적으로
유지해야 한다**(특히 2절의 주황 = "AI가 채운 칸"과 1절의 주황 = "사람이 쥘 것"이 같은 영역을
다른 정서로 가리키므로, 2절 이관 저자가 이 표를 읽어야 한다).

**`max_height_px` 실측 (250~840px · 10px 간격 60폭 × 전 3상태 클릭, Playwright/Chromium)**

실습 셀이 있는 절이므로 개념 pane 하한 260~295px을 포함했다(`ResizableSplit MIN_RATIO=0.3`).

| 폭 | 250 | 260 | 280 | 300 | 350~550 | 590 | 600 | 650~700 | 800~840 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 최대 높이 | **685** | 649 | 649 | 619 | 601 | 601 | 648 | 648 | 628 |

**MAX 685px(250px 폭) → 선언 `max_height_px: 697`**(폰트 폴백 여유 +12). HTML 카드 자산이라
좁을수록 높다. 콘솔 에러 0 · pageerror 0 · 레이아웃 점프 없음(상태 간 최대 3px, `.note` 문장 길이 차).

**등록** — `index.json`을 **통째로 다시 쓰지 않았다**(§5). 읽고 → 이 항목만 고치고 → 썼다.
1차 시도에서 `indent=1`로 재직렬화해 727줄 diff가 났고, **`git checkout` 대신 편집 직전 자기 백업본
(`{scratchpad}/bak/viz-index.json`)으로 되돌린 뒤** 원본 형식으로 다시 썼다. `states` 추가(2차)도
같은 절차를 거쳤고, 두 번 모두 최종 diff는 **해당 1개 항목 안에서만** 발생한다(백업 대비 `diff` 전문 확인).

> **직렬화 형식은 레슨 단위가 아니라 파일 단위다.** 되돌릴 때 형식을 잘못 가정하면 §5의 727줄 사고가
> 재발하므로 **파일마다 왕복 바이트 동일 여부를 직접 재고 쓴다.** 실측:
>
> | 파일 | indent | 끝 개행 |
> |---|---:|---|
> | `programming/ai-era-coding/visualizations/index.json` | **2** | **있음** |
> | `refine/.../sections/01-what-ai-does-well.json` | 1 | 없음 |
> | `ml/problem-design/visualizations/index.json` | 2 | 없음 |

- 불변식 확인 — **쓰기 전 11건 `{frames:11}` → 쓰기 후 11건 `{frames:10, interactive:1}`**, id 순서 동일.
- `states` 배열 **있음**(`id`·`label`·`label_en`·`alt`·`alt_en` × 3상태). `legacy_frames` 키는 넣지
  않았다 — 리뷰 이력은 §9가 지시한 대로 `src/role-split-loop-states.v2-frames.py.bak`과
  `frames/role-split-loop-states/*.webp` 3장으로 보존했다(둘 다 삭제하지 않음).
  > **[자기 정정 — R1 1차 보고의 오류]** 1차에서는 "content-schema §6.2 등록 예시와 현행
  > `ml/problem-design` 인터랙티브 항목 전건이 `states`를 갖지 않는다"며 넣지 않았다. **틀렸다.**
  > ML 1장 `index.json`은 35항목 중 **9건이 실제로 `states`를 쓴다**(`label`·`label_en`·`alt`·
  > `alt_en` 포함). 두 항목만 열어 보고 "전건"이라 단정한 것이 원인이다 — defect-taxonomy ⑩
  > 실패 모드 C(없는 선례를 근거로 듦)에 해당한다. 리더 판정(2026-07-30)에 따라
  > **`visualization-standard` §4가 정본**이고 content-schema §6.2에 예시가 없는 것은 그 문서의
  > 누락이다. `states`를 추가했다.
  > **content-schema §6.2의 "자산 안 텍스트는 영문·숫자·수식만"은 구 문구가 맞았고, 리더가
  > 정본 651행을 2026-07-28 한국어 전환 규율로 교체했다**(저작 정본 = visualization-standard §4).
- **`states` ↔ 자산 정합을 게이트에 못 박았다.** 자산 JS의 `STATES` 리터럴에서 `(label, en)` 쌍을
  뽑아 `index.json`의 `label`·`label_en`과 **순서까지 글자 단위로** 대조하고, `alt`·`alt_en`이
  큰따옴표로 인용한 화면 문구(`근거가 있는 곳 — 코드와 테스트 안` 등)가 자산에 실재하는지 확인한다.
  회귀 케이스 ⑨~⑫(states 누락 / label 어긋남 / label_en 어긋남 / 없는 문구 인용)로 실패를 확인했다.

**mathcheck** — `python3 tools/viz/mathcheck.py _workspace/content/programming/ai-era-coding/visualizations`
→ `✓ role-split-loop-states.html / 1/1 통과`, **exit 0**.
인터프리터: **`python3` = CPython 3.13.5**(시스템), 자산 JS 단독 실행 **`node` = v20.17.0**.
이 자산은 화면에 계산 결과가 없는 순수 도식이라 `kind:"diagram"` · `claims:[]`로 선언했다.
나머지 10건은 `type:"frames"`(webp)라 mathcheck 대상이 아니다(이 절 소유 자산만 exit 0 판정).

## F. 결함 10유형 자가 점검

| # | 결과 | 확인 방법 |
|---|---|---|
| ① 본문 주장이 그림에서 거짓 | **1건 반려·교정**(2차) | 문자열 17개는 렌더 DOM에서 전건 확인했으나 **배치 주장**(`한 줄로`·`화살표로`)을 검사하지 않았다. 좁은 폭에서 거짓이었다 — §E-5. 문자열 실재만 보고 "그림이 그렇게 생겼는가"를 안 본 것이 구멍이었다 |
| ② 목록 판본 | **3건 발견·교정** | 위 §B "판본 정렬". 훅/표/자산 3판본 → 정렬, 네 종류 이름 통일, 5단계 목록 이중화 제거, 승인 3칸 명시. 본문·자산·md셀·code셀 전부 grep 대조 |
| ③ 인용 문자열 | 통과 | 상태 라벨 3 + 큰따옴표 인용 1 + 백틱 인라인 4(`status`/`paid`/`refunded`/`0`)를 자산 소스·렌더 DOM·노트북에서 확인. 게이트에 assert로 상시 고정 |
| ④ 결론 가르는 변수 | **교정**(진단 문면은 2차에서 정정) | 레거시는 판정 변수를 **제목에** 두었고 `loop` 상태에서 그것이 사라졌다 — ④는 세 상태 전부가 아니라 `loop` 한 상태에 해당한다. 새 자산은 열 머리로 옮겨 상시 노출한다. 1차 기록(`화면 어디에도 없었다`)은 거짓이었고 §E-2에서 정정했다 |
| ⑤ 고정 높이 잘림 | 통과 | §E 실측표. 60폭 × 3상태, 하한 250px 포함. **2차에서 게이트에 편입** — 기록된 수치와 대조하지 않고 게이트가 폭 스윕을 직접 다시 잰다(자산 sha256 캐시). 선언 400으로 낮춘 판본·900으로 과대 선언한 판본이 모두 실패함을 확인(회귀 ⑮·⑯) |
| ⑥ 색 규약 | 통과 | §E 색 감사표(챕터 6자산 소스 전건 대조) |
| ⑦ 무출처 빈도·최상급 | **1건 교정** | 어근 14종 단독 grep → `흔`(접힌 표) 1건. 정밀화(§B-5). 나머지 0 |
| ⑧ 순서 없는 것에 순서 주장 | 통과 | 다섯 질문은 불릿(순서 주장 없음). 네 종류는 번호를 쓰되 본문이 `네 종류입니다`라고만 하고 순서를 주장하지 않는다. 순서를 주장하는 것은 루프 5단계뿐이고 그것은 실제로 순서다(다음 요청이 요구사항으로 돌아온다) |
| ⑨ 자산 간 상호작용 | 통과(조건부) | 이 절 배치 자산은 1건이라 쌍이 없다. 챕터 6자산 쌍 대조는 §E 색 감사로 대신했다. **2~6절 이관 시 재검사 필요** — 리더가 §E 색 감사표를 브리프로 옮겨 2절 이관 저자가 읽게 한다(2026-07-30) |
| ⑩ 반영 검증 | 통과 | 게이트·회귀·mathcheck·DOM 확인을 **파일을 다시 읽어** 수행. 변경은 의도가 아니라 **블록 단위 기계 diff**로 셌다(유지 13·수정 8·삭제 4·신설 2). 인용한 표준 조항은 실제로 열어 확인했고, 어긋난 2건은 §E에 그대로 적었다 |

**접힘 통독 검사** — 접기를 열지 않는 경로로 처음부터 끝까지 읽어, 학습 목표
(에이전트는 권한을 가진 도구다 → 잘하는 일의 공통점 → 사람이 쥘 넷 → 왕복과 승인 경계)에
도달하는 것을 확인했다. 접힌 표에 의존하는 바깥 블록은 없다.

## G. 스스로 약하다고 보는 지점

1. **최종 15.4분으로 대역 상단을 0.4분 넘는다**(리더 수용, 추가 압축 금지 지시). 본문 잔여 레버는
   (a) §1 다섯 질문 접기 — **불가**(5절이 부르는 앵커라 §4 위반, 회귀 ②가 실패시킨다),
   (b) 훅 축소 — 게이트 필수 3라벨이라 실효 30자 내외, (c) §3 네 종류 예시 제거 — 브리프 §0
   "추상 서술 하나에 구체 장면 하나" 위반. 노트북 쪽은 R4·R5가 거절돼 소진됐다.
2. ~~**`테스트가 완료 조건을 확인합니다` 소실**~~ → **종결(2026-07-30).** R1 검증이 네 근거로
   "아프지 않다"고 독립 판정했고 리더가 받았다. **저자의 자가신고가 과대평가였다** — 그 뜻은
   §3 `승인` 항목(`행 수·합계·테스트·diff 가운데…`)과 `nb-s1-checks`가 이미 받는다.
   **자산 개정하지 않는다.** (참고: 브리프 §7의 "자산 노드가 4개뿐"은 리더 기록 오류였고
   레거시·신규 둘 다 루프 칩은 5개다. 실제 사정은 "칩이 모자란다"가 아니라 "다섯 칸에 기계 검증
   칸이 따로 없다"이며, 그것이 이 절의 결함은 아니다.)
3. **§2가 얇아졌다.** 표를 접은 뒤 주 흐름은 소제목 + 주장 1문장 + 예시 1문단이다. 학습 목표는
   닿지만, 네 소제목 중 유일하게 "읽고 나서 손에 남는 것"이 적다.
4. **`scripts/sync-viz-assets.py` 미실행 · backend 재시드 미수행.** 담당 디렉토리 밖 산출물을
   건드리므로 리더 일괄 처리 대상으로 남긴다(이전 회차 선례). 실행 전에는 학습 화면에 반영되지 않는다.
5. **⑨는 조건부 통과다.** 이 절 자산이 1건이라 쌍 검사를 색 감사로 대체했다. 2~6절이 이관되면
   한국어 문자열이 자산 간에 실제로 겹치기 시작하므로 그때 전 쌍을 다시 훑어야 한다.

---

## H. R1 검증 FAIL 반영 (2026-07-30)

`refinement-critic` 판정 **FAIL** — [중대] 3건, **전부 이번 개선이 새로 만든 것**이다.
셋 다 저자가 직접 재확인한 뒤 고쳤다. 검증 지적은 옳았고 반박할 것이 없다.

| # | 지적 | 조치 |
|---|---|---|
| 1 | 자산이 "한 줄"이 아닌 폭에서 본문이 `한 줄로 이어진다`고 말함 | `visual.body_md`·`states[loop].alt` 문면 교체 + 게이트 `LAYOUT_CLAIMS` (§E-5) |
| 2 | `결국 넷입니다`가 실재하지 않는 5↔4 대응을 단정 | 검수 통과 원문으로 복원 + 게이트 금지 문면 등록 (§B 판본정렬 3) |
| 3 | 이관 근거로 기록한 레거시 진단이 거짓 | 자산 주석·`notes.md` §E-2·§F ④ 전부 정정 (§E-2) |

### 세 건을 관통하는 원인

셋 다 **"확인하지 않고 단정한 것"**이고, 이 라운드에서 네 번째 사례다
(ML `states` 표본 둘 → "전건" 단정, 리더가 잡음).

- **1번**: 반응형 설계를 *내가 직접* 해 놓고(`@media`·`notes.md`에 근거까지 적어 놓고) 본문을 쓸 때
  넓은 폭 렌더만 보고 썼다. **자기가 만든 조건을 자기 문장에 적용하지 않았다.**
- **2번**: `5개 목록 + 4개 목록`이라는 **형태**를 결함 ②로 보고 다리를 놓았으나, 대응을
  **실제로 만들어 보지 않았다.** 만들어 봤다면 `변경 전에 승인을 받습니까…`가 네 요인 어디에도
  안 들어간다는 것이 즉시 드러났다. **표시되지 않던 어긋남을 표시된 어긋남으로 바꿨다.**
- **3번**: `.py.bak` 소스는 읽었으나 `frames/*.webp` **렌더를 열지 않았다.** 소스에서 상자·색 로직만
  훑고 `title(...)`·`note(...)` 호출을 판정 변수로 세지 않았다.

**공통 규칙으로 남긴다 — 다음 절 이관 저자에게:**

1. **레거시 진단은 렌더된 프레임을 열고 한다.** 소스만으로 "화면에 없다"고 쓰지 않는다.
2. **개수 대응을 주장하기 전에 대응을 실제로 표로 만들어 본다.** 한 항목이라도 두 곳에 걸치거나
   어디에도 안 들어가면 그 주장은 쓰지 않는다.
3. **반응형 자산에서 본문이 참조해도 되는 것은 전 폭 불변인 것뿐이다**(번호·라벨·색·존재 여부).
   배치(줄·행·나란히·화살표)는 참조하지 않는다.

### 게이트 보강 (리더 지시 (c) + 위 재발 방지)

`{scratchpad}/gate01.py`에 3종을 추가했다. **회귀 19케이스 전건 통과**(현재 원고·개선 전 원본 통과,
돌연변이 17종 전부 실패):

| 추가 | 내용 |
|---|---|
| `max_height_px` **직접 재측정** | 기록된 수치와 대조하지 않는다. 게이트가 250~840px 10px 간격 60폭 × 전 상태를 **다시 재고** 선언값과 비교한다(자산 sha256 캐시 — 같은 바이트면 같은 레이아웃). 미달(`선언 < 실측`)뿐 아니라 **과대 선언(여유 160px 초과)**도 반려한다. 검증이 "선언 400 판본이 exit 0으로 통과했다"고 지적한 구멍이 이것으로 닫힌다 |
| `LAYOUT_CLAIMS` | `한 줄로`·`한 행으로`·`가로로`·`일렬로`를 `visual.body_md`와 `states[].alt` 양쪽에서 금지 |
| `결국 넷` 금지 | 근거 없는 개수 대응 주장의 재도입 차단 |

> **왜 "기록된 값 대조"가 아니라 "다시 재기"인가** — 리더 지시대로다. 기록된 값을 믿는 방어는
> 이번 [중대]3이 보여 준 실패 모드(기록을 사실로 받음)와 정확히 같다. 게이트가 스스로 재야
> 기록이 틀려도 잡힌다.

### 되돌리지 말 것 (검증 지정 8건) — 이번 수정에서 전건 보존 확인

1. `목적/데이터 의미/권한/승인` **4판본 일치** — TL;DR·§3 리드·§3 목록·`visual.body_md`·자산 오른쪽 열
2. `규칙을 코드로 옮기기/반복 수정/테스트 초안` **3판본 일치**
3. 자산 두 열 머리 `근거가 있는 곳 — …`
4. `승인 3칸`을 §4 본문에 명시(`nb-s1-cards` 헤더와 글자 일치)
5. 앵커 게이트 — 특히 **앵커를 접기 안으로 옮긴 판본**을 잡는 경로(회귀 ②)
6. `.py.bak`·`frames/*.webp` 보존 — **이번에 [중대]3을 반증할 수 있었던 것이 정확히 이 보존 덕이다**
7. `data-en` 전건 보존 + `label_en`/`alt_en` 등록
8. `흔한 패턴` → `반복되는 형태`

전건 자동 확인(게이트 assert) 또는 육안 대조로 확인했다. 2·8은 문자열 grep, 1·3·4·7은 게이트가
상시 감시한다(회귀 ⑤·⑩·⑪·⑫·⑬-b).

---

# 개선 라운드 R1 (2026-07-30) — 2절 `anatomy-of-a-good-request`

`ssenbai-refine` / `content-refinement` 규율. 대상은 스테이징
`_workspace/refine/programming-ai-era-coding/sections/02-anatomy-of-a-good-request.json` +
이 절이 소유한 viz `request-blanks-states` 뿐이다. **`concept.json`·`notebook.json`·다른 절 스테이징·
다른 절 bound viz·미배치 viz 5건은 손대지 않았다.**

## A. 분량 (브리프 §2 보정식 = (본문+md셀)/600 + viz×1.0 + code×2.5)

**[정정 2026-07-30 — R1 검증 반영 후 실값. 이전 판의 `19.2분 / md셀 3,483` 은 리더의 노트북
−148자 편집 전 수치였다. 사용자 중간평가에 쓰이는 숫자이므로 게이트 출력을 정본으로 삼는다.]**

| | 본문(주 흐름) | 접기 안 | md셀 | code | viz | 추정 |
|---|---:|---:|---:|---:|---:|---:|
| before | 3,461 | 0 | 3,483 | 3 | 1 | **20.1분** |
| R1 개선 | 2,948 | 244 | 3,335 | 3 | 1 | 19.0분 |
| **최종** (R1 검증 [중대] 반영) | **3,027** | 244 | **3,335** | 3 | 1 | **19.1분** |

**최종이 R1 개선보다 79자 늘었다.** 검증 [중대]를 고치려면 자산 캡션이 색 규칙과 상시 문장을
다시 진술해야 했고(§I), 리더 판정 (b)의 "AI가 열 이름을 모른다"도 주 흐름에 복원했다.
리더는 "19.0분을 더 깎지 말라"고 했으므로 +0.1분은 **결함 교정의 대가로 받아들인 것**이며,
분량을 되돌리려고 그 문장들을 다시 지우지 않는다.

**대역(10~15분)에 들지 못한다. 근거를 산술로 남긴다**(`content-refinement` §2 "대역에 못 들 때").
사용자가 기준을 완화해(2026-07-30) 이것은 더 이상 FAIL 사유가 아니다.

- **고정비 8.5분** = viz 1.0 + code 2.5×3. 1절보다 code 셀이 하나 많아 2.5분이 더 붙는다.
- **md셀 3,335자 = 5.56분.** 개념 본문을 **한 글자도 쓰지 않아도 14.06분**이다.
- 따라서 15분 상한에 들려면 본문 예산이 **0.94분 = 565자**뿐이다. 네 조각을 정의하고
  각 조각에 무엇을 적는지 가르치는 절에서 565자는 표 하나와 훅도 못 담는다.
- **주 흐름 3,027자 중 상당 부분이 앵커·검수 반영분으로 잠겨 있다**(검증 실측: 개선분 2,597자 중
  1,209자 = 47%). code 셀 3개를 유지하는 한 대역 진입은 구조적으로 불가능하고,
  그 3개는 각각 다른 조각의 실물이라 합칠 수 없다(§D).

## B. 지운 것 / 접은 것 (기계적 diff 전건 — 최상위 블록 SequenceMatcher)

**39블록 → 34블록.** 바이트 동일 유지 **22** · 원본에서 사라진 블록 **17** · 신설/재작성 **12**.
(사라진 17 중 16은 재작성으로 대체됐고, **후속 블록이 없는 진짜 삭제는 1건**이다.)

**진짜 삭제 (1건)**

| 대상 | 자 | 근거 |
|---|---:|---|
| `효과적인 제약은 다음과 같습니다.` | 18 | 바로 앞 문단이 이미 "제약은 …조건을 막는 데 집중합니다"로 끝나고 곧바로 목록이 온다. 목록 도입만 하는 빈 문장 |

**재작성하며 본문에서 사라진 내용 (근거와 함께 기록한다)**

| 사라진 문면 | 자 | 어디로 갔나 |
|---|---:|---|
| `날짜 열을 \`date\`라고 가정하고, 환불을 제외하거나 양수로 더하고, 결측 금액을 0으로 채운 코드를 곧바로 만들 수도 있습니다` | 약 70 | **자산이 화면에서 말한다.** `ai-guess` 슬롯이 `날짜 열은 date 일 것`·`환불도 양수로 더함`·`없음`을 보인다(렌더 DOM 확인). 단 **`결측 금액을 0으로 채움`은 자산에 없다** — 그 선택지는 `nb-s2-choices` 표의 `빈 금액 \| 0으로 채움 \| 제외하고 건수 보고` 행과 §4 검증 기준 `제외한 결측 금액의 행 수를 출력해야 합니다`가 받는다. **의도적 이동이며 소실은 아니다** |
| 5단계 목록 `1. 필요한 맥락과 경계를 주고 요청합니다 … 5. 기준을 통과하지 못하면 새 증거를 추가해 다시 요청합니다` | 145 | **1절이 자산 `loop` 다섯 칸으로 이미 세운 왕복이고, 3절이 `읽기·검토·테스트·되묻기` 네 동작으로 다시 정밀화한다.** 2절이 중간에서 또 다섯을 세우면 학습자가 1절 5칸 / 2절 5단계 / 3절 4동작을 대응시키려 한다 — 브리프가 금지한 지점이다. 한 문장(`그래서 좋은 요청은 여기서 끝나지 않습니다. 초안을 받으면 …`)으로 대체했고, 역참조 어휘를 쓰지 않아 중간 진입 학습자에게도 자립한다 |
| `좋은 프롬프트를 버리는 것이 아니라, 반복 부분을 안정된 자리로 옮겨 다음 프롬프트를 더 정확하게 만드는 관계입니다` | 55 | **1차에 통째로 지웠다가 되살렸다.** 이 문장은 "하네스가 프롬프트를 대신한다"는 오개념을 막는 유일한 장치였다. `하네스가 좋은 프롬프트를 대신하지는 않습니다.`(24자)로 축약해 복원 |
| `빠진 정보가 있다는 사실을 알면 AI에게 질문부터 하라고 요청할 수도 있습니다.` | 36 | **[정정 2026-07-30 — 1차 §B가 이 건을 빠뜨렸다.]** §1 헤지 블록을 압축하며 사라졌다. 같은 뜻이 §3 제약 목록의 `비즈니스 규칙이 불명확하면 추측하지 말고 질문으로 남깁니다`(하류 앵커, 주 흐름 유지)에 있어 학습 손실은 없다고 본다. **다만 §B가 전수라고 읽히므로 기록을 채운다** — 블록 단위 diff 로는 "재작성"에 묻히고 문장 단위 diff 로만 보이는 유형이다 |

**접은 것 (2건, 244자)**

| 제목 | 자 | 근거 |
|---|---:|---|
| `월별 매출 요청이라면 어떤 증거를 넣나` | 101 | §2의 논지(`결과를 바꿀 수 있는 증거만 골라 넣어야 합니다`)는 앞 블록에서 완결되고, 5불릿은 **이 사례의 구체 목록**이다. 접힌 뒤 바깥 문단이 `반대로`로 시작하던 것을 없애 의존을 끊었다(원문 `반대로 고객 이름…` → `고객 이름…`) |
| `과정을 고정하는 지시와 실패를 막는 경계` | 143 | §3 논지는 소제목 + 앞 문단이 세우고 5불릿이 실물을 준다. 이 문단은 그 논지의 **대조 예시**(`content-refinement` §3② "같은 논지의 두 번째 예시") |

**접을 수 있는 것이 이것뿐인 이유** — §3·§4의 목록은 접을 수 없다. §3 5불릿에는 하류 앵커가 **4개** 들어
있고(§C), §4 4불릿은 바로 다음 블록이 `이 문장들은 그대로 assert가 됩니다`로 **지시대명사로 부른다**
(접기 바깥이 접힌 내용에 의존 — 하드 규칙 위반). §1 표는 절의 핵심이다.

**결함 ⑦ 정밀화 2건** — 어근 13종 단독 grep에서 걸린 것 전부:
`거의 모든 작업에 쓰입니다` → `작업 전반에 쓰입니다`, `대부분의 질문을 설명할 수 있습니다` →
`같은 질문을 설명할 수 있습니다`. 최종 원고의 어근 잔여는 `모든 구현 단계`(저자가 잡은 범위),
`반드시 같은 제목으로 적을 필요는 없습니다`(요구의 부정 — 앵커), `"반드시 다섯 단계로"`(인용된
나쁜 프롬프트) 셋이며 **셋 다 세계에 대한 무출처 주장이 아니다**(defect ⑦ "표적을 가른다").

## C. 하류 인용 계약 (저작 **전에** 만들고 빌드 assert로 고정)

스크립트: `{scratchpad}/s2/gate02.py`. **이 챕터의 하류 절 본문에는 `N절에서`류 역참조 어휘가 0건이다**
(1~6절 전 절 정규식 grep). 그래서 §4의 방법 ①(역참조 찾기)만으로는 앵커가 하나도 안 나온다.
하류는 대신 **(가) 2절이 유일하게 정의한 용어를 그대로 쓰거나 (나) 2절이 세운 목록 문면을 자기
화면·프롬프트에 반복하는** 방식으로 의존한다. 앵커를 그 두 형태로 뽑았다.

**`CITED_BY_DOWNSTREAM` 11건**

| 앵커 | 부르는 곳 |
|---|---|
| `하네스(harness)` | **챕터에서 `하네스`가 나오는 곳은 이 절 본문과 `nb-s6-outro` 둘뿐이다**(grep). `nb-s6-outro` "다음 장에서는 하네스 이름을 더 늘리기보다"가 정의 없이 쓴다 |
| `컨텍스트(context)` | 1절 게이트(`gate01.py`)가 자기 앵커 `주어진 맥락, 허용된 도구, 권한의 범위, 검증 기준`의 소비처로 "블록38이 `컨텍스트(context)` 정식 정의"를 명시 기록 |
| `추측하지 말고 질문으로 남깁니다` | 3절 "임시 결정을 영구 코드로 만들지 않습니다"·"질문으로 남아야 합니다", `nb-s6-skill` "5. 미확정 정책은 질문으로 남깁니다", `nb-s6-request` "확정되지 않은 규칙은 추측하지 말고 질문으로 남기세요" |
| `원본 파일을 덮어쓰지 않습니다` | 5절 "쓰기 허용: 위 두 파일만", 6절 기준선 표 "원본 입력 \| 수정하지 않습니다", `nb-s6-request` "원본 7행이 바뀌지 않았는지" |
| `외부 API를 호출하거나 새 패키지를 설치하지 않습니다` | 4절 "새 패키지 설치를 허용하는지 여부", 5절 "네트워크: 사용하지 않음"·"설치: 새 패키지 설치하지 않음", 6절 "새 라이브러리를 설치해도 됩니까?" |
| `요청한 파일 밖의 코드는 수정하지 않습니다` | 5절 "저장소를 전부 살펴보고 알아서 고쳐 주세요는 … 권한과 범위가 비어 있는 요청", 6절 "어느 파일까지 바꿀 수 있습니까?"·"요청하지 않은 파일이 수정되었습니까?" |
| `고객 이름, 전화번호, 전체 원본 파일, API 키는 필요하지 않습니다` | **5절 전체가 이 한 줄을 절 하나로 펼친다**(훅 "API 키·비밀번호·개인정보", 표 인증정보/직접식별자) |
| `열 이름·타입·결측률과 가상의 샘플 행` | 5절 `값 대신 구조를 전달합니다` 표(열 이름·타입 / 규모 / 범위 / 품질 신호 / 합성 행) + "스키마와 직접 만든 합성 행으로 바꿉니다" |
| `네 조각을 반드시 같은 제목으로 적을 필요는 없습니다` | **6절은 `목표·현재 상태·규칙·제약·검증` 다섯 칸을 쓴다.** 이 헤지가 사라지면 4↔5 판본 충돌이 결함 ②가 된다 |
| `프롬프트 품질과 결과 검증은 서로 다른 문제입니다` | 3절 전체(훅 "받은 코드는 완성품이 아니라 검토할 초안")가 이 경계 위에 선다 |
| `파일을 직접 읽고 수정할 수 있는 도구일수록` | 1절 게이트가 자기 앵커 `허용된 범위 안에서 파일을 읽고…`의 소비처로 이 훅 문면을 기록 |

**`REVIEW_FIXES` 6건** — 훅 3라벨(v3 "훅 합성", math-track §2b), `> **핵심 감각**`(v2 §1
"md 라벨 그대로 독립 블록 유지"), 그리고 **`이 문장들은 그대로 \`assert\`가 됩니다` +
`오른쪽 노트북의 검증 셀에서 직접 작성하고 실행합니다`** — v4 판단지점이 좌우 역할 분리(트랙 §3)로
개념부 python assert 3줄을 **정확히 이 두 문장으로 대체**한 것이라 되돌리면 python 이 좌측에 되살아난다.

**`FORBIDDEN` 9건** — 제품명 4종, ```` ```python ````(트랙 §3), 폐지 블록 2종,
**`### 데이터 안내`**(v2 §6-4 — "1.2 원문에 그 절이 없어 만들지 않았다", 창작 금지),
**`결국 넷`**(1절 R1 검증 [중대]2 에서 등록. 이 장은 넷이 여러 벌 나와 재발 위험이 크다).

**오탐 0 확인** — 이관 **전에** 개선 전 원본을 게이트에 넣어 **앵커 11 + 검수 6 + 금지 9 + 구조 전건이
통과**했다(그때 유일한 실패는 이관 후에야 성립하는 `index.json {frames:9, interactive:2}` 불변식).
즉 앵커 목록은 전부 원본에 실재하던 문면이다. 이관 후 같은 원본을 넣으면 상태 라벨 1건만 실패하는데,
그것은 자산 라벨이 한국어로 바뀐 결과이고 오탐이 아니다.

**회귀 (§6 — "통과한다"가 아니라 "깨뜨린 판본이 실패하는가")** — `{scratchpad}/s2/regress02.py`,
**27케이스 전건 통과**(현재 원고 통과 + 돌연변이 26종 전부 실패):

```
①앵커 블록 삭제  ②앵커를 접기로 이동  ③`하네스` 정의를 접기로 이동  ④검수 반영분 삭제
⑤python 펜스 재도입  ⑥제품명 재도입  ⑦개수 대응 단정  ⑧없는 상태 라벨 인용
⑨없는 백틱 문구 인용  ⑩body_md 배치 단정  ㉖줄 수 단정  ⑪binds_cells  ⑫title
⑬구분선 삭제  ⑭접기 중첩  ⑮index 항목 유실  ⑯states 누락  ⑰label 어긋남
⑱label_en 어긋남  ⑲states 순서 뒤바뀜  ⑳alt 없는 문구  ㉑alt 배치 단정
㉒**alt_en** 배치 단정(1절 게이트가 놓쳤던 경로)  ㉓max_height 미달  ㉔max_height 과대 선언
㉕자산 파일의 빈칸을 3→2칸으로 훼손
```

**회귀가 게이트 구멍 두 개를 실제로 잡았다 — 통과만 봤으면 못 잡았을 것들이다.**

1. **⑨** — 자산을 `read_text()` 로 대조하니 **이관 근거를 적은 HTML 주석 안의 레거시 라벨**
   (`GOAL`·`CHECK` 등)이 "화면에 있다"로 판정돼 exit 0 이 나왔다. `screen_text()` 로 주석을
   제거한 뒤 대조하도록 고쳤다.
2. **⑧ 이후 추가 확인** — `lab in html` 만으로는 **영어 상태 라벨**이 `data-en` 에 걸려 통과한다
   (개선 전 원본의 `**[One line]**` 이 실제로 통과했다). `body_md` 의 `**[라벨]**` 목록이
   `index.json` 의 `states[].label` 과 **순서까지** 같아야 하도록 조였다
   (visualization-standard §6 "라벨은 자산 버튼의 label 과 글자 그대로 일치").

## D. 노트북 셀 판단 (읽기 전용 — 리더 요청 사항)

**code 셀 3개는 각각 다른 조각의 실물이다. 합치거나 빼지 않기를 권한다.**

| 셀 | 대응하는 조각 | 합쳤을 때 잃는 것 |
|---|---|---|
| `nb-s2-inspect` | **현재 상태** — dtypes·중복 수를 눈으로 확인 | §2 "필요한 증거를 넣는다"의 실물이 사라진다 |
| `nb-s2-clean` | **제약** — 원본 보존·중복 제거·환불 부호를 코드로 | §3 제약 목록이 실습에서 사라진다 |
| `nb-s2-checks` | **검증 기준** — 요청에 적은 문장이 그대로 assert | §4 전체와 자산 `human-filled` 상태가 착지할 곳이 사라진다 |

**md셀 축소 요청 — `nb-s2-harness` 1건.** 이 셀 혼자 md셀 3,483자 중 **1,749자**다.

| # | 셀 | 지울 것 | 자 | 근거 |
|---|---|---|---:|---|
| R1 | `nb-s2-harness` | ```` ```text ```` 전후 비교 블록 전체(`[이전 요청]`/`[지속 자산으로 이동]`/`[다음 프롬프트]`) + 도입 문장 `다음은 기존 긴 요청에서 반복 여섯 항목을 분리한 전후 모습입니다.` | 약 600 | **바로 위 4행 표가 같은 분해를 이미 마쳤다.** 표는 `AGENTS.md`/`CLAUDE.md`/`docs/task-request-template.md`/`tests/…` 각각에 대해 `반복해서 맡길 내용`과 `이번 요청에 남길 내용`을 나눠 놓았고, fence 의 `[지속 자산으로 이동]` 세 줄은 그 표의 1·2·4행을 다른 문법으로 다시 적은 것이다. `[다음 프롬프트]` 예시만은 표에 없는 것을 주므로 **그 4줄은 남기고 앞 두 블록만 지우기**를 권한다 |

**거절한 후보 2건 — 근거를 남긴다**(1절 R4·R5 교훈: "개념 본문에 같은 취지의 문장이 있다"만으로
노트북 문장을 중복이라 판정하지 않는다).

- `nb-s2-choices` 도입 2문장(`날짜와 금액이 모두 문자열이고, A005가 두 번 등장합니다…`) —
  바로 앞 `nb-s2-inspect` 의 `static_output` 이 같은 사실을 출력하지만, 이것은 **출력 → 관찰 → 진단**
  사슬의 관찰 자리다. 1절 R5 거절과 같은 이유.
- `nb-s2-md-inspect` 의 6행 표 — 개념 §1 표와 성격이 다르다(전자는 원본 데이터, 후자는 요청 명세).

**typed output 승격 대상 없음.** 세 셀의 `static_output` 은 `dtypes` print 스트림,
`to_string(index=False)` 로 찍은 텍스트, `all checks passed` 다. `nb-s2-clean` 의 월별 결과는
DataFrame 이지만 **셀이 `print(monthly.to_string(index=False))` 로 문자열화해 내보내므로**
계약 D2 의 `table` 이 아니라 `stream` 이 맞다. 표로 승격하려면 셀 코드를 바꿔야 하고, 그것은
학습 목표(출력을 손으로 검산)와 무관한 변경이다.

**리더 확인 요망 — 내가 판단하지 못한 것 1건.** `notes.md` 「델타 이관(2026-07-21)」은 §1 빈자리
목록에 `- 날짜와 금액이 어느 열인지 모릅니다.` 를 **2번째로 추가해 5항목으로 만들었다**고 기록한다.
**현재 원고(개선 전 기준선 포함)는 4항목이고 그 문면이 없다.** 그 사이에 v3(7/21)·v4(7/22) 전면
재이관이 있었으므로 **v4 가 의도적으로 4항목으로 되돌린 것인지 델타가 유실된 것인지 나는 모른다.**
임의로 되살리지 않았다(원고를 늘리는 방향이고 이번 임무는 압축이다). 판단이 필요하다.

## E. 시각자료 이관 — `request-blanks-states` frames → v3.1 interactive

**경로 A(직접 저작)**를 골랐다. 이 자산은 슬롯 카드 4칸 + 고정폭 요청/코드 프레임 + 연결 화살표이고
축·눈금·곡선이 없다 — visualization-standard §2 "박스&화살표 · 상태 비교 · 자유 배치가 본질" +
§3 programming 행 "터미널·로그·traceback → 고정폭 텍스트 프레임(A)"에 해당한다. 경로 C는 플롯 전용이라
억지로 matplotlib에 배치하면 그 자체가 반려 사유다(§8 체크리스트).

**보존(§9 "보존한다" 열)** — 슬롯 4칸과 그 순서, 상태 3개(`goal-only`/`ai-guess`/`human-filled`)와
각 상태의 값, 세 칸이 비는 구성, `AI가 추측함` 표시, 검증 기준 칸 → assert 화살표, assert 3문장의 문면
(`nb-s2-checks` 와 결속). **데이터를 바꾸지 않았다.**

### E-1. 레거시 진단 — **`frames/*.webp` 3장을 실제로 열어서 했다**

1절에서 `.py.bak` 소스만 읽고 "판정 변수가 화면에 없었다"고 쓴 것이 거짓으로 드러난 선례가 있다
(§E-2). 그래서 이번에는 소스를 읽기 **전에** 프레임 3장을 열었다. 확인한 사실:

| 프레임 | 실제로 화면에 있는 것 |
|---|---|
| `goal-only` | 상단 제목 `One line: only the goal is filled in` · GOAL 파랑 1칸 · 점선 빈칸 3칸(`?`) · 하단 `three blanks left -> someone will fill them` |
| `ai-guess` | 제목 `AI never stops at a blank -- it guesses` · 주황 3칸 + 각 칸 오른쪽에 `<- guessed by AI` · 하단 `the code runs, the meaning of 'sales' changed` |
| `human-filled` | 제목 `Facts and policy fill the blanks, not adjectives` · 파랑 4칸 · CHECK→assert 3줄 화살표 · `the check becomes the test` |

**레거시에도 판정 문장은 있었고 세 상태 모두에 있었다**(1절과 달리 사라지는 상태가 없다).
따라서 "판정 변수가 화면에 없다"(결함 ④)는 **이 자산에는 해당하지 않는다.** 실제 약점은 셋이다:

1. **색이 무엇을 뜻하는지 말하는 범례가 세 프레임 어디에도 없다.** 제목은 상태 서술이지 색 규약이 아니다.
2. **슬롯 이름이 `GOAL/CURRENT STATE/CONSTRAINTS/CHECK` 로 개념 본문 표의 행 이름과 다르다.**
   본문은 `목표/현재 상태/제약/검증 기준`이라 부른다 — 학습자가 대응을 스스로 만들어야 했다.
3. **1280×720 래스터**라 좁은 폭에서 11pt 고정폭 글자가 함께 축소돼 읽히지 않는다.
   `goal-only`·`ai-guess` 에서는 캔버스 좌하단 약 절반이 빈 공간이다(`human-filled` 의 assert 자리).

### E-2. 색 규약 — **1차 결정이 틀렸다. R1 검증 [중대]로 반려됐고 아래가 정정본이다**

> **[정정 2026-07-30 — 3~6절 이관 저자는 이 항목을 반드시 읽으십시오. 1차 기록은 자기 화면에서
> 거짓이었습니다.]**
>
> 1차에는 1절 §E 감사표의 축(**파랑 = 근거가 코드·테스트 안 / 주황 = 근거가 코드 밖**)을 2절 범례에
> 그대로 얹고 "두 절의 주황이 같은 것을 가리킨다"고 적었다. **틀렸다.** 색을 결정하는 것은
> `.slot.set` / `.slot.guess` / `.slot.blank`, 즉 **채움 상태**이지 근거의 위치가 아니다.
> 그 결과 같은 화면에서:
>
> - `목표` 슬롯이 **세 상태 전부 파랑**이다. `goal-only` 에서 값이 `월별 매출을 어떻게든`인
>   상태에서도 파랑이다.
> - `human-filled` 에서 업무 정책인 `제약`(`원본 보존, 환불은 음수`)이 **파랑**이다.
> - `현재 상태` 는 근거의 위치가 하나도 변하지 않은 채 주황 → 파랑으로 **색만** 바뀐다.
>
> **1절은 `목적`·`데이터 의미`·`권한`·`승인` 을 주황으로 칠하며 열 머리에
> `근거가 있는 곳 — 코드 밖(고객 약속·업무 정책·보안)`, story 에 `코드를 아무리 읽어도 답이
> 나오지 않습니다` 라고 못 박는다.** 2절 1차본은 그중 `목적`(→`목표`)·업무 정책(→`제약`)·
> 데이터 의미(→`현재 상태`)를 파랑으로 칠하고 범례로 `근거가 코드와 테스트 안` 이라 선언했다.
> 학습자에게 남는 결론은 **"요청에 적어 넣는 순간 목표와 정책의 근거가 코드·테스트 안으로 들어온다"**
> 이고, 그것은 이 절의 마지막 소제목(`좋은 요청도 정답을 보장하지는 않습니다`), 착지
> (`하네스가 좋은 프롬프트를 대신하지는 않습니다`), 그리고 `nb-s2-harness` 의 `두 파일의 문장은
> 행동 지침이며 운영체제 수준의 권한 차단을 자동으로 보장하지는 않습니다` 가 정확히 막으려는 오개념이다.
> **자산이 절의 결론과 반대 방향으로 학습자를 밀어냈다.**
>
> **1차 교차 검증이 이것을 잡을 수 없었던 이유**: 나는 두 자산의 한국어 문자열 교집합이 0건임을
> 근거로 들었는데, 1절은 `목적`·`데이터 의미`, 2절은 `목표`·`현재 상태` 를 쓰므로 **문자열은 애초에
> 겹치지 않는다.** defect ⑥은 "문자열은 달라도 **같은 개념**이면 충돌"을 명시한다.
> 문자열 대조는 개념 충돌의 검사가 아니다.
>
> **1차의 성격**: 소스 주석에 *"1절 자산에서 주황은 '사람이 쥘 것'이었으므로 여기서 주황이 'AI'를
> 뜻한다고 읽히면 절을 넘어 색이 다른 개념이 된다"* 고 **위험을 정확히 적어 놓고 주황 쪽만 방어했다.**
> 파랑이 같은 규칙을 깨는 것은 검사하지 않았다. **색 규약은 양방향으로 본다.**

**정정된 결정 — 축을 바꾸는 것이 아니라 축이 무엇인지 바로 본다.**

이 자산에서 **"근거가 어디 있는가"는 변수가 아니라 상수다.** 네 조각은 전부 코드 밖에 근거가 있어서
사람이 채워야 하는 것들이고 — 그것이 이 절이 가르치는 내용 자체다 — 상태에 따라 변하는 것은
**"누가 그 칸을 채웠는가"** 뿐이다. 1차 오류의 뿌리는 1절의 축을 변수가 아닌 곳에 얹은 것이다.

| 무엇 | 어디가 맡나 | 문면 |
|---|---|---|
| **근거의 위치**(상수) | `.axis` 상시 문장 — 세 상태 모두에 노출 | `네 조각은 모두 근거가 코드 밖에 있습니다 — 코드를 읽어서는 답이 나오지 않습니다` |
| **누가 채웠나**(변수) | 범례 = 색 | `파랑 ■ 사람이 쓴 칸` / `주황 ■ AI가 추측으로 채운 칸` / `회색 점선 ■ 아직 빈칸` |
| **위반 표시** | 슬롯 안 태그 · readout | `AI가 추측함` · `빈칸을 채운 쪽`(아직 아무도/AI/사람) · `AI가 추측으로 채운 칸`(없음/세 칸/없음) |

이렇게 하면 **화면의 어떤 문장도 거짓이 아니고**, 1절이 주황으로 가르친 것
(`목적·데이터 의미·권한·승인 = 코드 밖`)이 부정되지 않고 **상시 문장으로 승계된다.**
주황이 절을 넘어 다른 개념을 가리키는 문제도 사라진다 — 2절 주황은 이제 근거의 위치를 주장하지 않는다.

**게이트에 못 박았다**(회귀 ㉘·㉙): ① 범례 텍스트에 `근거가` 가 들어가면 반려한다
(색이 채움 상태를 따르는 자산에서 범례가 근거를 말하면 자기 화면에서 거짓이 된다).
② `.axis` 와 `근거가 코드 밖에 있습니다` 가 사라지면 반려한다(1절 개념 소실).

**3~6절 이관 저작자에게** — 승계할 것은 "파랑/주황을 이렇게 칠하라"가 아니라 **절차**다:
**자산에서 실제로 색을 결정하는 코드 경로를 먼저 읽고, 범례가 그 축을 말하는지 확인하고,
변하지 않는 사실은 색이 아니라 상시 문장으로 올린다.** 그리고 1절 자산과 대조할 때는 문자열이
아니라 **개념**으로 맞춰 본다.

### E-3. 다시 본 것 (§9 "다시 본다" 열) — 각각 근거

1. **라벨 한국어화**(2026-07-28 전환). 영어 원문은 `data-en` 에 전건 보존.
   **슬롯 이름을 개념 본문 표의 행 이름과 글자 단위로 일치**시켰다(E-1 ②).
2. **색 규약을 범례로, 근거의 위치를 `.axis` 상시 문장으로 올렸다**(E-2 정정본).
3. **`AI가 추측함` 표시를 슬롯 안 요소로 두었다.** v2 자가검수 이력(notes.md §3)에
   *"request-blanks-states/ai-guess — guessed 라벨이 상자 밖으로 넘침 → 상자 안 우측 정렬로 이동"*이
   기록돼 있다. HTML 에서는 정렬이 아니라 슬롯 내부 요소이므로 폭과 무관하게 넘치지 않는다
   (280px 렌더로 확인).
4. **레거시의 빈 캔버스를 코드 패널로 예약**했다. `goal-only`·`ai-guess` 에서도 같은 자리에
   `검증 기준이 비어 있어 만들 수 있는 테스트가 없습니다.` 한 줄이 있고, assert 3문장은
   `human-filled` 에서만 나온다 — **다음 상태의 답 미노출(§5)과 상태 간 높이 점프 없음을 동시에** 만족한다.
   렌더 DOM 확인: `assert len(monthly)` 는 `human-filled` 에서만, `AI가 추측함` 은 `ai-guess` 에서만 나온다.
5. **폭 반응형.** 배치는 **전 폭에서 동일한 세로 스택**이고 550px 이하에서 글자·여백만 줄인다.
   1절이 2열→1열로 접었다가 좁은 폭 문서 높이가 1,009px 까지 자란 선례가 있어 열 전환을 아예 두지 않았다.

### E-4. 반응형 주장 검증 (브리프 §6-3 — **부정어 목록으로 대체하지 않는다**)

자산 `@media` 분기점은 **550px**로 250~840px 안에 있다. 따라서 **분기점 아래 폭에서 렌더를 직접 열어**
본문·`alt`·`alt_en` 의 자산 주장을 대조했다. 스크린샷: `{scratchpad}/s2-280-s{1,2,3}.png`(분기 아래),
`s2-520-*`(분기 아래 상단), `s2-700-*`(분기 위).

| 주장 | 어디 | 280px에서 참인가 |
|---|---|---|
| `채워진 칸은 \`목표\` 하나이고 나머지 셋은 물음표입니다` | body_md | **참** — 파랑 1칸 + 점선 3칸(`?`) |
| `세 칸이 채워졌고, 각 칸에 “AI가 추측함”이 붙어 있습니다` | body_md | **참** — 세 주황 칸 모두 상자 **안**에 표시 |
| `네 칸이 다 차면 \`검증 기준\` 칸이 assert 세 문장으로 이어집니다` | body_md | **참**(아래 정정 참조) |
| `물음표가 든 점선 빈칸으로 남은 상태` | `states[goal-only].alt` | **참** |
| 슬롯 4개의 이름·순서·색 | 전부 | **참** — 280px 와 700px 이 동일 |

> **[좁은 폭 렌더를 열어서 잡은 결함 1건 — 부정어 목록으로는 못 잡았을 것이다]**
> 1차 문면은 `assert **세 줄**로 이어집니다`(본문·`alt`·`alt_en`)였다. **280px 에서 assert 3문장이
> 6줄로 접힌다** — 줄을 세는 학습자에게 "세 줄"은 거짓이다. `세 문장`으로 바꿨다(문장 수는 전 폭 불변).
> 게이트 `LAYOUT_CLAIMS` 에 `줄로 이어`·`두 줄`·`세 줄`·`네 줄`·`다섯 줄`을 등록하고 회귀 ㉖으로
> 실패를 확인했다. **이것은 부정어 목록이 먼저 잡은 것이 아니라, 렌더를 열어 보고 목록에 추가한 것이다.**

`LAYOUT_CLAIMS` 는 `visual.body_md` · `states[].alt` · **`states[].alt_en`** 셋 모두에 적용한다
(1절 게이트는 `alt_en` 이 빠져 있었다). 회귀 ㉒가 그 경로를 실패시킨다.

### E-5. `max_height_px` 실측 (250~840px · 10px 간격 60폭 × 전 3상태 클릭, Playwright/Chromium)

실습 셀이 있는 절이므로 개념 pane 하한 260~295px 을 포함했다(`ResizableSplit MIN_RATIO=0.3`).

**[갱신 2026-07-30 — E-2 정정으로 `.axis` 한 줄이 늘어 전 폭 높이가 올랐다. 재측정값이다.]**

| 폭 | 250 | 260~270 | 280 | 290~350 | 400 | 450~550 | 590~840 |
|---|---:|---:|---:|---:|---:|---:|---:|
| 최대 높이 | **734** | 714 | 698 | 668 | 654 | 638 | 666 |

**MAX 734px(250px 폭) → 선언 `max_height_px: 746`**(폰트 폴백 여유 +12).
HTML 카드 자산이라 좁을수록 높다. 넓은 폭(666px)과의 차는 68px.
콘솔 에러 0 · pageerror 0 · 상태 간 레이아웃 점프 없음.

> **게이트가 이 값을 두 번 잡았다.** 처음 선언은 685 기준 697 이었는데, E-2 의 색 규약 문장을
> `ai-guess` story 에 추가하자 높이가 701 로 늘었고 **게이트가 폭 스윕을 다시 재서
> `선언 697 < 실측 701` 로 반려**했다. 기록된 값을 대조하는 방식이었으면 놓쳤을 자리다
> (브리프 §6-4 "기록된 수치를 믿지 말고 직접 재라"의 실제 사례).

### E-6. 등록·보존

- `index.json` 을 **통째로 다시 쓰지 않았다**(`content-refinement` §5). 읽고 → 이 항목만 고치고 → 썼다.
  형식은 **이 파일에서 직접 왕복 바이트 동일 여부를 재서** 확정했다 — `indent=2` + **끝 개행 있음**
  (브리프 §6-1 표와 일치했으나 표를 근거로 삼지 않고 직접 쟀다).
  스테이징 섹션은 `indent=1` + 끝 개행 **없음**으로 따로 쟀다.
- **불변식 — 쓰기 전 11건 `{frames:10, interactive:1}` → 쓰기 후 11건 `{frames:9, interactive:2}`.**
  id 순서 동일. 편집 직전 백업(`{scratchpad}/s2/bak/viz-index.prewrite.json`) 대비 `diff` 전문을 읽어
  **변경이 `request-blanks-states` 항목 안에서만** 발생함을 확인했고, 항목 단위 비교로 나머지 10건과
  최상위 키가 바이트 동일함을 별도 확인했다. `git checkout` 은 쓰지 않았다.
- 레거시 보존 — `src/request-blanks-states.v2-frames.py.bak` 신설,
  `src/request-blanks-states.py` 와 `frames/request-blanks-states/*.webp` 3장 **그대로 둔다.**
  1절에서 이 보존 덕에 거짓 진단이 반증됐다.
- `states` 배열 등록(`id`·`label`·`label_en`·`alt`·`alt_en` × 3상태). `legacy_frames` 키는 넣지 않았다.
- **레거시 `alt` 에 있던 배치 단정을 제거했다** — `CHECK 칸에서 **아래** assert 세 줄로` 의 `아래`는
  폭 의존 배치 참조다(§6-3). 새 `alt` 는 `검증 기준 칸에서 assert 세 문장으로 화살표가 이어진 상태`.

**mathcheck** — `python3 tools/viz/mathcheck.py …/visualizations` → **`✓ request-blanks-states.html` ·
`✓ role-split-loop-states.html` · 2/2 통과 · exit 0**. 이 자산은 화면에 계산 결과가 없는 순수 도식이라
`kind:"diagram"` · `claims:[]` 로 선언했다. 나머지 9건은 `type:"frames"` 라 mathcheck 대상이 아니다.

## F. 결함 10유형 자가 점검

| # | 결과 | 확인 방법 |
|---|---|---|
| ① 본문 주장이 그림에서 거짓 | **1건 자가 발견 + 1건 검증 반려·교정** | 자가 발견: 좁은 폭 렌더를 열어 `세 줄` → `세 문장`(§E-4). **반려**: 범례가 선언한 색 규칙이 자기 화면에서 거짓이었다(§E-2·§I). 게이트가 자산 물음표 칸을 세고(회귀 ㉕) 범례 축을 검사한다(회귀 ㉘·㉙) |
| ② 목록 판본 | 통과 | 슬롯 4칸을 **개념 본문 표 행 이름과 글자 단위로 통일**(§E-3 ①). `네 조각` ↔ 6절 `다섯 칸` 충돌은 헤지 앵커가 막고 게이트가 상시 감시한다 |
| ③ 인용 문자열 | 통과 | **렌더 DOM**에서 확인(`{scratchpad}/s2/domcheck.py`) — 백틱 2 + 큰따옴표 1 + 상태 라벨 3은 `innerText`, `alt_en` 인용은 `data-en` 값과 대조. 소스 grep 만으로는 잡히지 않는 항목이라 브라우저를 띄웠다 |
| ④ 결론 가르는 변수 | **해당 없음(원래 있었다)** | 레거시 프레임 3장을 열어 확인한 결과 판정 문장이 세 상태 모두에 있었다. 1절과 달리 사라지는 상태가 없다 — §E-1. 이번 이관은 결함 교정이 아니라 **색 규약 노출과 이름 정렬**이 개선점이다 |
| ⑤ 고정 높이 잘림 | 통과 | §E-5 실측표. 게이트가 기록을 대조하지 않고 **직접 다시 잰다**(자산 sha256 캐시). 미달·과대 양쪽 반려(회귀 ㉓·㉔) |
| ⑥ 색 규약 | **반려·교정**(§I) | 1차 판정 "통과"는 **잘못된 근거** 위에 있었다 — 문자열 교집합 0건은 1절이 `목적`, 2절이 `목표` 를 쓰기 때문이지 개념이 안 겹쳐서가 아니다. defect ⑥은 "문자열은 달라도 같은 개념이면 충돌"을 명시한다. **문자열 대조는 개념 충돌의 검사가 아니다.** 정정본은 §E-2 |
| ⑦ 무출처 빈도·최상급 | **2건 교정** | 어근 13종 단독 grep. `거의 모든`·`대부분의` 제거. 잔여 3건은 표적 아님(§B) |
| ⑧ 순서 없는 것에 순서 주장 | 통과 | 네 조각에 순서를 주장하지 않는다. 자산 슬롯에도 번호를 붙이지 않았다(라벨만) — 번호를 붙였다면 순서 주장으로 읽힐 자리다 |
| ⑨ 자산 간 상호작용 | **1건 반려·교정** | 유일한 쌍(1절↔2절)에서 개념 충돌이 났고 문자열 대조로는 못 잡았다(§E-2). 교정 후 재대조: 1절 주황 = `근거가 코드 밖`, 2절 주황 = `AI가 추측으로 채운 칸`이고 **2절은 이제 근거의 위치를 색으로 주장하지 않으므로** 두 축이 충돌하지 않는다. 1절 개념은 2절 `.axis` 상시 문장이 승계한다. **3~6절이 이관되면 전 쌍을 다시 훑어야 한다** |
| ⑩ 반영 검증 | 통과 | 게이트·회귀·mathcheck·DOM·렌더를 **파일을 다시 읽어** 수행. 변경은 의도가 아니라 **블록 단위 기계 diff**로 셌다(§B: 유지 22·사라짐 17·신설 12). 인용한 표준 조항(`content-refinement` §2·§3·§4·§5·§6, `visualization-standard` §2·§3·§5·§6·§8·§9, defect ⑤·⑦, content-schema §3.2)은 전부 열어 확인했다 |

**접힘 통독 검사** — 접기를 열지 않는 경로로 처음부터 끝까지 읽어 학습 목표(네 조각의 이름과 각 조각에
무엇을 적는가)에 도달함을 확인했다. 접기 바깥 블록이 접힌 내용에 의존하지 않는다 —
`반대로`(§2)를 제거해 유일한 의존을 끊었고, 지시대명사 `이 문장들`(§4)은 **주 흐름 목록**을 가리킨다.

## G. 스스로 약하다고 보는 지점

1. ~~**19.2분으로 대역 상단을 넘는다**~~ → **종결(2026-07-30).** 사용자가 기준을 완화했고
   리더가 "더 깎지 말 것"을 지시했다. 검증이 주 흐름의 **47%가 앵커·검수 반영분으로 잠겨** 있음을
   독립 실측했고, 접기가 244자에 그친 구조적 이유 둘(§4는 다음 블록이 `이 문장들은`으로 부름,
   §3은 앵커 4개 포함)을 **참**으로 판정했다. 자가신고는 변명이 아니었다. 실값 **19.1분**(§A).
2. ~~**접기가 244자로 얇다**~~ → **종결.** 검증이 구조적 이유 둘을 참으로 판정했다(위 1번).
3. **§2가 얇아졌다.** 5불릿을 접은 뒤 주 흐름은 소제목 + 논지 1문단 + "넣지 않을 것" + 착지다.
   1절 §G-3이 자기 §2에 대해 적은 것과 같은 상태다. 학습 목표에는 닿지만 손에 남는 목록이 접혀 있다.
4. **`결측 금액을 0으로 채움`이 개념 본문에서 사라졌다.** 자산에도 없고 `nb-s2-choices` 표와 §4
   검증 기준이 받는다고 판단했다. **아프지 않다고 단정하지 않는다.** 같은 계열의 다른 건
   (`AI가 열 이름을 모른다`)은 검증이 짚어 §I에서 복원했고, 이 건은 검증이 짚지 않았다 —
   **내가 놓쳤을 가능성이 남아 있다는 뜻이 아니라, 아직 아무도 확인하지 않았다는 뜻이다.**

8. **[신설] 내가 만든 검사 도구가 검사하려던 결함을 구조적으로 못 잡은 사례가 이번에 나왔다.**
   문자열 교집합 0건을 색 충돌 없음의 근거로 삼았는데, 두 절이 같은 개념을 다른 단어로 부르면
   그 검사는 항상 0을 낸다(§E-2). **"검사가 통과했다"가 아니라 "이 검사가 이 결함을 잡을 수 있는
   설계인가"를 먼저 물어야 했다.** 회귀 규율(§6)을 자산 검사 쪽에도 같은 강도로 적용해야 한다 —
   이번에 게이트 구멍 둘은 회귀가 잡았지만, 색 축 검사는 **회귀 케이스 자체가 없었다.**
5. **§B의 델타 이관 5항목 문제(§D 마지막)는 내가 판단하지 못했다.**
6. **`scripts/sync-viz-assets.py` 미실행 · backend 재시드 미수행.** 담당 디렉토리 밖 산출물을
   건드리므로 리더 일괄 처리 대상으로 남긴다(1절 선례). 실행 전에는 학습 화면에 반영되지 않는다.
7. **⑨는 조건부 통과다.** 현재 한국어 interactive 가 둘뿐이라 쌍이 1개다. 3~6절이 이관되면
   한국어 문자열이 자산 간에 겹치기 시작한다.

## H. 재현 커맨드

```bash
S={scratchpad}/s2
python3 $S/build02.py        # 스테이징 섹션 저작(형식 직접 실측 후 기록)
python3 $S/gate02.py         # 앵커·검수·금지·구조·자산·높이 게이트
python3 $S/domcheck.py       # 결함 ③ — 렌더 DOM 대조 + 다음 상태 답 미노출
python3 $S/regress02.py      # 회귀 27케이스(현재 통과 + 돌연변이 26 실패)
python3 {scratchpad}/measure.py .../request-blanks-states.html   # 폭 스윕
python3 {scratchpad}/s2/shot2.py 280   # 좁은 폭 렌더(§6-3 증거)
python3 tools/viz/mathcheck.py _workspace/content/programming/ai-era-coding/visualizations
```

---

## I. R1 검증 FAIL 반영 (2026-07-30)

`refinement-critic` 판정 **FAIL** — [중대] 1건. **이번 개선이 새로 만든 것**이다.
저자가 코드로 직접 재확인한 뒤 고쳤다. 지적은 옳았고 반박할 것이 없다.

### [중대] 범례가 선언한 색 규칙이 같은 화면에서 거짓 · 1절이 주황으로 가르친 개념을 파랑으로 칠함

정정 전문은 **§E-2**. 요약과 조치:

| | 내용 |
|---|---|
| 무엇 | 범례가 `파랑 = 근거가 코드와 테스트 안` 을 선언하는데 색은 `.slot.set/.guess/.blank` = **채움 상태**를 따른다. `목표` 는 세 상태 전부 파랑, `제약` 은 `human-filled` 에서 파랑, `현재 상태` 는 근거가 그대로인 채 색만 바뀐다 |
| 왜 아픈가 | 1절이 `목적·데이터 의미·권한·승인` 을 **주황**으로 칠하며 "코드를 아무리 읽어도 답이 나오지 않습니다"라고 가르친 그 개념을 2절이 파랑으로 뒤집는다. 남는 결론 "요청에 적어 넣으면 근거가 코드 안으로 들어온다"는 이 절의 착지와 `nb-s2-harness` 가 정확히 막으려는 오개념이다 |
| 조치 | **축을 바로 봤다.** 근거의 위치는 네 칸 전부에 참인 **상수**이므로 `.axis` 상시 문장으로 올리고(`네 조각은 모두 근거가 코드 밖에 있습니다 — 코드를 읽어서는 답이 나오지 않습니다`), 범례는 실제로 변하는 축만 말한다(`사람이 쓴 칸`/`AI가 추측으로 채운 칸`/`아직 빈칸`) |
| 게이트 | 회귀 **㉘**(범례가 근거를 말함 = 1차 결함 재현) · **㉙**(`.axis` 문장 제거)로 실패 확인 |

### 원인 — 1절에서 나온 그 원인이 다른 방향으로 반복됐다

1차본은 소스 주석에 *"주황이 절을 넘어 다른 개념이 되면 안 된다"* 고 **위험을 정확히 적어 놓고
주황 쪽만 검사했다.** 파랑이 같은 규칙을 깨는 것은 보지 않았다. 그리고 검사 도구로 고른
**문자열 교집합은 이 유형을 구조적으로 못 잡는다** — 1절은 `목적`, 2절은 `목표` 를 쓰므로
문자열이 애초에 겹치지 않는다. defect ⑥이 명시하는 "문자열은 달라도 같은 개념이면 충돌"을
검사 설계에 반영하지 못한 것이다.

**다음 절 이관 저자에게 남기는 규칙 3가지:**

1. **색 규약은 양방향으로 본다.** 한 색의 충돌을 방어했으면 다른 색도 같은 강도로 검사한다.
2. **자산에서 색을 실제로 결정하는 코드 경로를 먼저 읽는다**(`.slot.set` 같은 CSS 클래스와
   그것을 붙이는 JS). 범례는 그 축을 말해야 한다. 내가 의도한 축이 아니라 **코드가 하는 축**이다.
3. **상태에 따라 변하지 않는 사실은 색으로 나르지 않는다** — 상시 문장으로 올린다.
   색은 변수 전용 채널이다.

### 리더 판정 반영

| 항목 | 조치 |
|---|---|
| **(a) 노트북 부분 승인** | `nb-s2-harness` 요청 유지. 도입 문장과 `[이전 요청]` 은 남기는 것이 옳다는 판정을 받아들인다 |
| **(b) "AI가 열 이름을 모른다"** | **복원했다.** 자산 `ai-guess` 첫 주황 칸이 `날짜 열은 date 일 것` 을 보이는데 주 흐름이 예고하지 않던 상태였다. 캡션 `**[AI가 빈칸을 채움]**` 문단에 `AI는 우리 열 이름을 모르면서도 \`날짜 열은 date 일 것\`이라고 적어 넣습니다.` 를 넣고, 자산 story 도 `AI는 우리 열 이름도 환불 부호도 모르지만 빈칸에서 멈추지 않습니다` 로 바꿔 화면과 본문 양쪽이 같은 말을 하게 했다. 기준선 5항목 목록 복원은 **하지 않았다**(리더 판정) |
| **(c) §A 수치** | 정정 완료. **실값 19.1분**(md셀 3,335 · 고정비 14.06분 · 본문 예산 565자). 리더가 말한 19.0에서 +0.1인 것은 [중대] 교정으로 캡션이 79자 늘었기 때문이며, 분량을 되돌리려고 그 문장을 다시 지우지 않았다 |
| **(d) 분량** | 더 깎지 않았다 |
| **(e) 브리프 §6-2** | **실제와 맞지 않는다. 리더 조치 필요 — §I 끝에 별도로 적었다** |

### 검증이 남긴 관찰 4건 — 전부 처리

| 관찰 | 조치 |
|---|---|
| 검증 기준 계수가 3/4/5로 갈리는데 캡션이 세는 학습자를 새로 만들었다 | 캡션 마지막 문장을 `요청에 적은 문장이 곧 테스트입니다` → **`요청에 적은 기준이 실행 가능한 검사로 옮겨집니다`** 로 바꿔 1:1 대응 뉘앙스를 뺐다. `assert 세 문장` 은 **그 화면에 실제로 있는 수**라 유지한다. 본문 4불릿 ↔ 자산 3 ↔ 셀 5의 대응은 어디에서도 주장하지 않는다 |
| `LAYOUT_CLAIMS` 13종이 전부 한국어라 `alt_en` 에 실질적으로 비어 있다 | `LAYOUT_CLAIMS_EN` 14종을 단어 경계 정규식으로 추가(`side by side`·`\bleft\b`·`\bacross\b`·`\blines?\b` 등), `alt_en` 에만 적용. 회귀 **㉗**(영문 배치 단정)로 실패 확인. 현행 `alt_en` 3건은 0건 통과 |
| `index.description` 의 `나란히 두고` — 세 상태는 토글이라 동시에 놓이지 않는다 | `…채운 상태와 …채운 상태로 견주고` 로 정정. 프론트 렌더 대상이 아니라 화면 영향은 없으나 기록 정확성 문제라 고쳤다 |
| `readout` 키는 추측을 묻는데 `goal-only` 값은 공백을 답한다(그 상태의 추측은 0건) | 키를 `AI가 추측으로 채운 칸` 으로, 값을 `없음 — 세 칸이 아직 빈칸` / `세 칸` / `없음` 으로 정렬 |

### 되돌리지 말 것 (검증 지정 10건 + 이번 교정분)

검증이 지목한 10건(레거시 진단 §E-1 표 · `assert 세 문장` · 회귀가 잡은 게이트 구멍 둘 ·
`max_height_px` 독립 스윕 · 하류 앵커 11건 · 검수 반영분 6건 · 금지 문면 9건 · 접기 2건의 구조적 이유 ·
`.py.bak`·`frames/*.webp` 보존 · `data-en` 전건 보존)에 **이번 교정분 4건**을 더한다:

1. `.axis` 상시 문장 `네 조각은 모두 근거가 코드 밖에 있습니다 — 코드를 읽어서는 답이 나오지 않습니다`
2. 범례가 **채움 상태**만 말하는 것(`사람이 쓴 칸`/`AI가 추측으로 채운 칸`/`아직 빈칸`)
3. 회귀 ㉘·㉙(범례 축 검사) · ㉗(영문 배치 단정)
4. 캡션의 `AI는 우리 열 이름을 모르면서도 …` 문장

**전건 자동 확인** — 1·2·3은 게이트가 상시 감시하고(회귀 ㉘·㉙·㉗), 4는 게이트의
자산 백틱 인용 검사가 `날짜 열은 date 일 것` 을 렌더 DOM에서 확인한다.

---

### 리더 조치 필요 — 브리프 §6-2가 지금 **틀린 규칙**을 챕터 전체 규율로 굳히고 있다

현행 §6-2는 *"색은 **actor가 아니라 근거의 위치**를 가리킨다(2절 결정). 1절 주황과 2절 주황이
이 축에서 같은 것을 가리킨다"* 라고 적혀 있다. **그것이 바로 R1에서 [중대]로 반려된 내 1차 결정이다.**
이대로 두면 3~6절 이관 저자가 같은 결함을 재생산한다.

드롭인 교체안:

```markdown
## 6-2. 색 규약

- **파랑 = 확정된 것 · 기계로 확인할 수 있는 것**
- **주황 = 아직 확정되지 않았거나 추측이 들어간 것**

**색이 무엇을 가리키는지는 자산마다 다를 수 있다. 규칙은 "무엇을 칠하라"가 아니라 절차다:**

1. **자산에서 색을 실제로 결정하는 코드 경로를 먼저 읽는다**(CSS 클래스 + 그것을 붙이는 JS).
   범례는 내가 의도한 축이 아니라 **코드가 하는 축**을 말해야 한다.
   2절 1차본은 색이 채움 상태를 따르는데 범례가 근거의 위치를 선언해 자기 화면에서 거짓이 됐다.
2. **상태에 따라 변하지 않는 사실은 색으로 나르지 않는다** — 상시 문장으로 올린다.
   2절은 `네 조각은 모두 근거가 코드 밖에 있습니다`를 `.axis` 문장으로 두고 색은 채움 상태만 나른다.
3. **색 규약은 양방향으로 검사한다.** 한 색의 절 간 충돌을 방어했으면 다른 색도 같은 강도로 본다.
4. **앞 절 자산과 대조할 때는 문자열이 아니라 개념으로 맞춘다.**
   1절 `목적`·`데이터 의미` ↔ 2절 `목표`·`현재 상태` 는 문자열이 겹치지 않아 교집합 검사로는
   안 잡힌다. defect ⑥은 "문자열은 달라도 같은 개념이면 충돌"을 명시한다.

결정을 `notes.md`에 기록한다(결함 ⑥·⑨). 2절의 반려와 정정 전문은 `notes.md` §E-2·§I.
```

**저자 권한으로 브리프를 고치지 않았다** — 두 에이전트가 공유하는 리더 소유 문서이고,
리더 지시는 "확인해 달라"였다. 다만 **3~6절 착수 전 블로킹 항목**으로 본다.

---

# 개선 라운드 R1 (2026-07-30) — 3절 `read-review-test-ask`

`ssenbai-refine` / `content-refinement` 규율. 대상은 스테이징
`_workspace/refine/programming-ai-era-coding/sections/03-read-review-test-ask.json` +
이 절이 소유한 viz `approval-loop-states` 뿐이다. **`concept.json`·`notebook.json`·다른 절 스테이징·
다른 절 bound viz·미배치 viz 5건은 손대지 않았다.**

## A. 분량 (브리프 §2 보정식 = (본문+md셀)/600 + viz×1.0 + code×2.5)

| | 본문(주 흐름) | 접기 안 | md셀 | code | viz | 추정 |
|---|---:|---:|---:|---:|---:|---:|
| before | 3,001 | 0 | 4,140 | 4 | 1 | **22.9분** |
| **R1 개선** | **2,965** | 214 | 4,140 | 4 | 1 | **22.8분** |

**세는 법**: 주 흐름 = `collapse` 아닌 블록의 `body_md`+`explanation_md` 글자수 합(블록 join 개행 제외).
접기 안은 따로 센다. 값은 게이트 출력(`gate03.py`)을 정본으로 삼는다.

**분량이 거의 안 줄었다. 사실대로 적는다.** 브리프 §1이 "숫자는 목표가 아니다"라고 재확정했고
사용자가 미달을 FAIL 사유에서 뺐으므로, 나는 **일하지 않는 문장을 찾는 쪽으로만** 손댔다.
이 절에서 그런 문장을 넷밖에 찾지 못했다.

- **고정비 11.0분** = viz 1.0 + code 2.5×4. 챕터에서 code 셀이 가장 많은 절이다.
- **md셀 4,140자 = 6.90분.** 개념 본문을 **한 글자도 안 써도 17.9분**이다.
  15분 상한에 들려면 본문 예산이 **음수**다 — 구조적으로 불가능하다.
- 줄일 수 있는 레버와 각각의 대가:
  | 레버 | 절감 | 대가 |
  |---|---:|---|
  | 네 동작 표(블록4) 삭제 | 0.5분 | `남길 증거` 열이 유일한 출처다. nb-s3 네 셀이 그 증거를 만든다 |
  | 되묻기 예시 인용(블록28) 삭제 | 0.4분 | "좋은 되묻기"의 유일한 실물. 추상만 남는다 |
  | 훅 3라벨 축소 | 0.4분 | math-track §2b 필수 + 검수 반영분 |
  | code 셀 4→3 | 2.5분 | 저자 권한 밖(§D) |
  넷 다 보호 항목을 깬다. 그래서 하지 않았다.

## B. 지운 것 / 접은 것 (기계적 diff — 최상위 블록 SequenceMatcher, 의도가 아니라 실제 차이)

**31블록 → 31블록.** 바이트 동일 유지 **27** · 사라진 블록 **4** · 신설/재작성 **4**.
**본문에서 통째로 지운 블록은 0건**이다. 넷은 전부 재작성 또는 접기 이동이다.

1. **`visual.body_md` 전면 재작성** (194자 → 372자, +178) — §E가 이유다.
   레거시 캡션은 (가) 영어 버튼 문면을 라벨로 썼고 (나) 화면 여섯 칸을 `다섯 단계`로 불렀으며
   (다) 화살표 도착지를 화면과 반대로 적었다. 셋 다 캡션을 고치지 않으면 자산 이관이 무의미하다.
   **캡션이 늘어난 만큼이 이 절 본문이 줄지 못한 주된 이유다.** 대신 색 세 가지의 뜻은
   화면 범례가 상시로 말하므로 **본문에서 되풀이하지 않았다**(§3 ① — 전 폭 렌더에서 범례 가시성 확인).
2. **참조 목록을 접기로 이동** (214자) — `행과 값을 조용히 바꾸는 파이썬 표현`.
   바로 다음 소절의 "검토 다섯 순서"와 초점이 겹치는 **반복 확인용 표**다(§3 ②).
   접기 바깥이 접힌 내용에 의존하지 않도록 앞 블록의 `특히 다음 표현은…` 문장을 자립형으로 고쳤다.
   **접힘 통독 검사 통과** — 접기를 열지 않고 처음부터 끝까지 읽어 "읽기 = 한 문장 번역"에 도달한다.
3. **무출처 빈도 단정 제거**(결함 ⑦) — `코드에서 사고가 **자주** 나는 자리는 정해져 있습니다`는
   세계에 대한 무출처 주장이다. 소제목이 이미 "모든 줄을 같은 강도로 보지 않습니다"를 세우므로
   `검토는 어디를 먼저 볼지 정하는 데서 시작합니다`로 바꿔 순서 도입만 남겼다.

## C. 하류 인용 계약 (저작 **전에** 만들고 빌드 assert로 고정 — `gate03.py`)

**이 챕터는 하류 절 본문의 역참조 어휘가 0건이다**(4~6절 `concept.json` + `nb-s4/5/6` 재확인).
그래서 §4 방법 ①로는 앵커가 나오지 않는다. 두 축으로 뽑았고 앵커마다 소비처를 주석에 적었다.

**(가) 이 절만 정의한 용어의 재사용**

- `**회귀 테스트(regression test)**` — 챕터에서 `회귀`는 이 절 본문(2) · nb-s2 예고(1) · nb-s3(3) ·
  nb-s6-outro(1)에만 나오고 **정의하는 곳은 이 문장 하나다.** nb-s6-outro
  `지속 지침·도메인 문서·회귀 테스트·첫 스킬까지 도달했습니다`가 정의 없이 쓴다.
- `작은 반례` — 4절 표 `손계산 가능한 반례`, nb-s4 `반례와 업무 정의`, nb-s6 `작은 합성 반례`가
  정의 없이 쓴다(4절 본문에 `반례` 정의 없음, grep 확인).

**(나) 목록 문면 의존 — 이 절에서 새로 찾은 것: 하류가 아니라 *상류*가 이 절을 부른다**

- `시작일 포함, 테스트 계정 제외, 결측 건수 보고, 원본 불변, 합계` —
  **nb-s2 마지막 문장이 이 절을 예고한다**: *"다음 절에서는 이 요청에서 확정한
  시작일·테스트 계정·결측·원본·합계를 실제 회귀 테스트로 바꾸고, 정책이 미확정이면 계속 질문으로
  남깁니다."* 이 다섯이 이 문면으로 착지하지 않으면 2절의 예고가 허공에 뜨고, nb-s3-tests의
  다섯 테스트와 판본이 갈린다(결함 ②). **앵커는 아래로만 보는 것이 아니다.**
- `질문으로 남아야 합니다` — 2절 앵커 `추측하지 말고 질문으로 남깁니다`의 착지점.
  nb-s6-skill `5. 미확정 정책은 질문으로 남깁니다`가 같은 규칙을 부른다.

**(다) 앞 절 게이트가 자기 앵커의 소비처로 이 절 문장을 명시 기록해 둔 것 넷** — 계약의 반대편이라
여기서 지키지 않으면 앞 절 게이트의 근거 기록이 허위가 된다.

| 이 절의 문장 | 기록한 곳 |
|---|---|
| `답이 오기 전까지 임시 결정을 영구 코드로 만들지 않습니다` | `gate02.py` 38~41행 |
| `한 번씩 지나가는 체크박스가 아닙니다` | `gate01.py` 41행 (앵커 `한 번의 요청으로 끝나지 않`) |
| `코드를 받는 순간이 아니라 승인하는 순간이 중요합니다` | `gate01.py` 30행 (앵커 `판단의 위임`) |
| `되묻기는 코드로 결정하면 안 되는 곳에서 멈추는 기술입니다` | `gate01.py` 38~39행 |
| `완성품이 아니라 검토할 초안입니다` | `gate02.py` 60행 |

+ `코드 표현, 영향받는 행, 기대 규칙을 연결해야 합니다` — nb-s3-md-assert가 이 진단 형식을
그대로 실습한다(`` `>` 때문에 시작일 A01이 빠졌습니다``).

**FORBIDDEN(되살아나면 안 되는 것)**: 제품명 4종 · ```` ```python ```` · 폐지 블록 2종 · `결국 넷` +
이번에 고친 것 여섯 — `위험 표시` · `다시 읽기로 돌아오는` · `자주 나는` · 영어 상태 라벨 3종.

## D. 노트북 셀 판단 (읽기 전용 — 리더에게 요청)

`notebook.json`은 손대지 않았다. 근거와 함께 둘을 올린다. **둘 다 반려 사유로 단정하지 않는다** —
내가 못 본 이력이 있을 수 있다.

1. **[중]  `nb-s3-md-checks` 소제목 `요구사항과 테스트를 한 줄씩 대응시킵니다` ↔ `nb-s3-checks`의
   다섯 assert가 한 줄씩 대응하지 않는다.**
   - `usable == ["A01","A02"]` 한 줄이 **시작일 포함 + 테스트 계정 제외 둘**을 겸하고,
     `len(rows)==6` 과 `rows[0]["ordered_at"]=="2026-06-01"` **두 줄이 원본 불변 하나**를 본다.
   - 정작 한 줄씩 대응하는 판본은 `nb-s3-tests` 안의 테스트 파일 조각이다(boundary / test_account /
     missing / input_preserved / net_sales 다섯이 정확히 1:1).
   - 학습자가 소제목대로 세면 5 ↔ 5인데 대응이 어긋난다(결함 ②).
   - 판단: `nb-s3-checks`의 첫 assert를 둘로 쪼개고 `len(rows)`/`rows[0]`를 한 줄로 합치면
     실제로 1:1이 된다. 다만 `static_output`(`5 review checks passed`)까지 걸리므로 리더 권한이다.
2. **[소] `nb-s3-md-fixed`의 diff 블록이 `nb-s3-fixed` 실제 코드와 다르다.**
   - diff는 `missing_amount = sum(<네 조건> for row in rows)`로 그렸는데 실제 코드는
     `missing_amount = sum(row["amount"] is None for row in eligible)` + `usable = [...]` 두 줄이다.
   - 값은 둘 다 1이라 **결과는 맞고**, diff는 예시임이 문맥상 읽힌다. 다만 바로 다음 문장이
     `"각 요구사항이 어느 줄에 구현되었는가"를 찾습니다`라고 지시하는데, 결측을 합계에서 빼는
     `usable` 줄이 diff에 없어 그 지시가 한 항목에서 착지하지 않는다.

**분량 관점**: md셀 4,140자 중 `nb-s3-tests`가 1,775자(43%)다. 여기에 정적 테스트 파일 조각·
정적 실행 결과·되묻기 예시 두 개가 몰려 있다. 두 번째 되묻기 예시(`검토에서 확정한 다섯 주장을
회귀 테스트로 옮기고…`)는 첫 예시와 같은 논지의 두 번째 사례라 **접기 후보**로 보이지만,
노트북 md셀에 접기가 있는지 확인하지 못했다. 리더 판단으로 넘긴다.

## E. 시각자료 이관 — `approval-loop-states` frames → v3.1 interactive

### E-1. 레거시 진단 — **렌더된 프레임 3장을 실제로 열어서** 했다

`frames/approval-loop-states/{draft,loop,fail}.webp`를 PNG로 변환해 눈으로 봤다
(`.py.bak` 소스만 읽고 오진한 1절 사고의 재발 방지). 확인한 것:

| | 화면에서 본 것 |
|---|---|
| 텍스트 | 제목·라벨·부제·꼬리말 **전부 영어**(`AI DRAFT / READ / MARK RISK / TEST / ASK OWNER / FIX DIFF`) |
| draft | `AI DRAFT`만 **파랑**, 나머지 다섯은 faint. 중앙에 `not approved yet` |
| loop | 여섯 전부 파랑. 중앙 `APPROVE ONLY / AFTER ONE FULL TURN` |
| fail | `TEST`·`ASK OWNER`가 주황, `TEST → ASK OWNER` 화살표가 굵음 |
| 화살표 | 링이 `i → (i+1) % 6`이라 **`FIX DIFF` → `AI DRAFT`**로 간다 |

**여기서 결함 셋이 나왔다.**

1. **[①] 캡션·`alt`·소스 docstring이 화면과 반대를 말한다.** 셋 다 "**다시 읽기로** 돌아오는 고리"라고
   적었지만 화면 화살표는 `FIX DIFF`에서 **`AI DRAFT`**로 간다. 옳은 쪽은 화면이다 —
   수정 요청을 보내면 오는 것은 새 **초안**이다. 새 자산은 `⑥ → ①`로 그리고 캡션도 그렇게 쓴다.
2. **[②] 본문은 넷을 세는데 화면은 여섯 칸이고 그중 둘은 다른 이름이다.** 본문 `검토`↔화면
   `MARK RISK`, 본문 `되묻기`↔화면 `ASK OWNER`. 캡션은 그 차이를 설명하지 않고 `다섯 단계`라는
   **세 번째 개수**를 꺼낸다. `defect-taxonomy` ② 사례 A(다섯 질문 ↔ 여섯 칸)와 같은 구조다.
   새 자산은 ②~⑤를 본문 네 동작과 **글자 그대로** 맞추고, 캡션 첫 문장이 ①·⑥의 몫을 밝힌다.
3. **[⑥] `AI DRAFT`가 파랑이다.** §E-2 참조.

### E-2. 색 축 결정 — **코드 경로를 읽고 무엇이 변수인지 판정한 과정**

**① 색을 실제로 결정하는 코드 경로를 먼저 정했다.** 새 자산에서 색을 정하는 것은
CSS `.c.hot / .c.done / .c.off` 셋과 그것을 붙이는 JS `STATES[i].c` 배열 **하나뿐**이다.
`.back` 띠도 같은 3단계만 쓴다. 그 배열이 나르는 변수는 **"이 칸이 지금 사람의 확인을 기다리는가"**다.

**② 상수를 색으로 나르지 않았다**(§6-2 ②). 여섯 칸이 세 상태에서 **모두** 값을 바꾼다.
게이트가 이것을 배열에서 직접 검산한다(회귀 ㉔). 상태와 무관하게 참인 사실
`AI 초안은 한 바퀴를 돌기 전까지 승인된 코드가 아닙니다`는 색이 아니라 `.axis` 상시 문장이 진다.

**③ 레거시가 `AI DRAFT`를 파랑으로 칠한 것이 결함이라고 판단한 근거.**
2절이 `AI가 추측으로 채운 칸`을 **주황**으로 가르쳤다. `AI 초안`은 문자열은 다르지만
**AI가 추측으로 만든 것**이라는 같은 개념이다 — 결함 ⑥은 "문자열은 달라도 같은 개념이면 충돌"을
명시한다(2절 저자의 `문자열 교집합 0건`이 구조적으로 못 잡는 유형이 정확히 이것이다).
게다가 이 절의 논지가 `받은 코드는 완성품이 아니라 검토할 초안입니다`인데, 초안을 파랑으로 칠하면
**절의 주장을 색으로 부정한다.** 새 자산은 ①을 **주황으로 시작**한다.

**④ 양방향으로 검사했다** — 주황만 보고 파랑을 안 봐서 반려된 2절 사례 때문이다.

| | 1절 | 2절 | 3절(이번) | 공통 |
|---|---|---|---|---|
| **파랑** | 근거가 코드·테스트 안 | 사람이 써서 확정됨 | 확인이 끝난 단계 | **확인된 것** |
| **주황** | 근거가 코드 밖 | AI 추측 → 미검증 | 사람이 확인해야 하는 것 | **사람이 확인해야 하는 것** |

BRIEF §6-2의 신뢰 축과 같은 방향이다. **actor를 물려받지 않았다** — 1절 파랑=AI 몫,
2절 파랑=사람 몫이라 actor로 고정하면 여기서 반드시 깨진다.

**⑤ 한 자산 안에 색 문법은 하나뿐이다.** 1절 자산은 되돌아가는 띠가 주황이지만 그것은 그 자산에서
`다음 요청`이 사람 몫이기 때문이고, 여기서 되돌아오는 것은 AI의 새 초안이므로 주황이 아니다.
게이트가 `.back`의 계산된 테두리 색이 주황이 아님을 전 폭·전 상태에서 확인한다(회귀 ⑲).

**⑥ 상태별 색 배정과 그 근거**

| 상태 | ① AI 초안 | ② 읽기 | ③ 검토 | ④ 테스트 | ⑤ 되묻기 | ⑥ 수정 diff |
|---|---|---|---|---|---|---|
| AI 초안만 | **주황** | 흐림 | 흐림 | 흐림 | 흐림 | 흐림 |
| 검토 한 바퀴 | 파랑 | 파랑 | 파랑 | 파랑 | 파랑 | 파랑 |
| 테스트 실패 | 파랑 | 파랑 | 파랑 | **파랑** | **주황** | **흐림** |

- `테스트 실패`에서 ④가 파랑인 이유: **실패 자체는 관찰된 사실**이라 확인이 끝났다.
  사람이 확인해야 하는 것은 그 실패가 **연 질문**이므로 주황은 ⑤에 간다. 캡션과 자산 story가
  이 판정을 명시한다 — 학습자가 "실패인데 왜 파랑?"에서 멈추지 않게 하는 유일한 장치다.
- ⑥이 다시 **흐림**으로 돌아가는 것은 본문 `답이 오기 전까지 임시 결정을 영구 코드로 만들지
  않습니다`가 화면에서 읽히게 한 것이다. 레거시에는 이 대응이 없었다.

### E-3. 경로 판단

**경로 A(직접 저작).** 축·눈금·곡선이 없는 자유 배치 도식이라 경로 C(matplotlib)가 아니다
(visualization-standard §2 표: `programming / 박스-화살표·diff·터미널` → A).
1·2절 자산과 같은 HTML/CSS 골격을 썼다. 계산으로 얻는 값이 화면에 없어
`viz-math`는 `{"kind":"diagram","claims":[]}`이고 `mathcheck.py` **exit 0**.

**보존한 것**(§9): 칸 6개와 그 뜻 · 상태 3개(`draft`/`loop`/`fail`)와 id · 학습 의도 ·
실패가 되묻기로 되돌아온다는 논지 · 되돌아가는 고리.
**다시 본 것**: 라벨 한국어화(영어는 `data-en`·`label_en`·`alt_en`에 보존) · 칸 문면을 본문에 정렬 ·
화살표 도착지 정정 · 색 축 · 반응형.

**레거시 보존**: `src/approval-loop-states.v2-frames.py.bak` · `frames/approval-loop-states/*.webp` 그대로.

### E-4. 반응형 — 폭 스윕 실측표와 좁은 폭 확인

자산에 `@media (max-width:590px)`가 있으므로 **분기점 아래에서 렌더를 직접 열었다**(§6-3 의무).
250~840px를 10px 간격 60폭 × 3상태 = **180점 실측**.

| 폭 | AI 초안만 | 검토 한 바퀴 | 테스트 실패 |
|---:|---:|---:|---:|
| 250 | 558 | 558 | **575 ← 최대** |
| 300 | 500 | 500 | 517 |
| 350 | 446 | 446 | 448 |
| 450 | 430 | 430 | 448 |
| 590 | 412 | 430 | 430 |
| 600 | 507 | 507 | 507 |
| 700 | 488 | 488 | 507 |
| 840 | 488 | 488 | 507 |

**실측 최대 575px(250px·테스트 실패) → `max_height_px: 575`.** 최소 412px이라 폭 간 편차 163px이고,
넓은 폭에서 최대 68px이 빈다(게이트 과대 임계 160px 이내). 게이트는 **기록을 믿지 않고 매번 다시 잰다.**

**칸 배치는 250~840px 전 폭에서 3열 2행으로 바뀌지 않는다.** 폭에 따라 읽는 규칙이 달라지지 않게
한 것이고(§6-3), 590px 이하에서는 글자·여백만 줄인다. 실제 개념 pane 하한(약 295px)과
250px 양쪽에서 스크린샷을 확인했다 — 여섯 칸·범례 3종·상시 문장·되돌아가는 띠·readout 둘이 모두 읽힌다.

**좁은 폭 렌더 증거**(게이트가 매 실행 재수집, 250/295/400/589/591/840 × 3상태 = 18프레임):
전 프레임에서 `.axis` 가시 + 문면 일치, 범례 3종 일치, 칸 6개 전부 가시,
주황 칸이 `draft→①` `loop→없음` `fail→⑤`, `.back` 주황 아님. **본문·`alt`·`alt_en`은 배치를
참조하지 않는다** — 번호·라벨·색·존재 여부만 부른다.

### E-5. `index.json` 불변식

**쓰기 전 11건 `{frames:9, interactive:2}` → 쓰기 후 11건 `{frames:8, interactive:3}`.**
자기 항목 하나만 교체했고(다른 10건 딕셔너리 동일성 확인), 기계적 diff **57줄**.
쓰기 전 `json.dumps(..., indent=2)+"\n" == raw` 왕복 바이트 동일을 **그 파일에서 직접 재고** 썼다.
`title`은 바꾸지 않았고(1·2절 관행) 자산 `h1`을 거기에 맞췄다.

## F. 결함 10유형 자가 점검

| # | 결과 |
|---|---|
| ① 본문 주장이 그림에서 거짓 | **레거시에서 1건 발견·수정**(화살표 도착지, §E-1). 새 캡션 주장은 18프레임 렌더로 전건 대조 |
| ② 목록 판본 어긋남 | **레거시에서 1건 발견·수정**(넷 vs 여섯 vs 다섯, §E-1). 게이트가 본문 표 ↔ 자산 칸 ②~⑤를 상시 대조. **미해결 1건은 노트북이라 §D로 올림** |
| ③ 인용 문자열이 화면에 없음 | 상태 라벨·백틱·큰따옴표 전건을 **HTML 주석 제거 후** 대조(회귀 ⑨) |
| ④ 결론 가르는 변수가 화면에 없음 | 상태를 가르는 것(어느 칸이 주황인가)이 화면 자체다. readout 두 칸이 판정을 말로도 준다 |
| ⑤ 좁은 폭 잘림 | 180점 실측 → 575 선언. 게이트가 매번 재측정(회귀 ⑭⑮) |
| ⑥ 같은 문자열이 두 자산에서 다른 색 | §E-2. 개념 단위 대조(문자열 아님) + 렌더 색 검사(회귀 ⑰⑱⑲㉑㉔) |
| ⑦ 무출처 빈도·최상급 | **1건 발견·수정**(`자주`). 어근 단독 스캔을 게이트에 상설화. `가장 작은 반례`는 저자의 판단이라 warn만 |
| ⑧ 순서 없는 것에 순서 주장 | 이 절은 순서를 주장한다 — 근거가 있다: 되묻기 답이 코드를 바꾸고 그 코드를 다시 읽는다(블록5). ①~⑥ 번호도 같은 사슬이다 |
| ⑨ 자산 간 상호작용 | 배치 자산은 절당 1개라 쌍은 1·2절 자산과의 2쌍. 색 축을 개념 단위로 대조(§E-2 ④), `.back` 주황 차이는 근거를 §E-2 ⑤에 남김 |
| ⑩ 반영이 실제로 반영됐는가 | 빌드 스크립트가 쓰기 후 **되읽어** 확인. 자산은 소스·렌더 DOM·스크린샷 셋에서 확인 |

## G. 스스로 약하다고 보는 지점

1. **분량이 0.1분밖에 안 줄었다.** 캡션이 178자 늘었고 그것이 §E의 결함 셋을 고치는 대가다.
   "더 못 줄인다"의 산술과 레버별 대가는 §A에 적었지만, 검증자가 "캡션이 과하다"고 볼 여지는 있다.
2. **접기가 얇다**(214자, 1건). 브리프 §1이 "얇은 것 자체는 결함이 아니다"라고 했지만,
   접을 만한 두 번째 후보(`nb-s3-tests`의 둘째 되묻기 예시)가 노트북에 있어 내 권한 밖이었다.
3. **`draft` 상태에서 흐린 다섯 칸이 이름을 보인다.** visualization-standard §5의
   "다음 상태의 답 미노출"에 걸릴 여지가 있다. 나는 그 조항이 **학습자가 예측해야 하는 값**을
   겨냥한다고 읽었고, 여기서 여섯 칸의 이름은 바로 위 본문 표가 이미 말하므로 감추지 않았다.
   흐린 칸이 하는 일은 "초안은 여섯 중 하나일 뿐"을 세는 것이다. **이 해석은 내 판단이고 확정이 아니다.**
4. **④ 테스트가 실패했는데 파랑**인 것은 캡션과 story가 설명하지 않으면 오해를 산다.
   둘 다 설명하지만, 캡션을 안 읽고 색만 보는 학습자에게는 여전히 걸릴 수 있다.
5. **확인하지 못한 것**: 노트북 md셀에 `collapse`가 지원되는지 확인하지 못했다(§D).
   `sync-viz-assets.py`·프론트 미러·backend 재시드는 **실행하지 않았다**(리더 몫, 브리프 §7).
   따라서 **화면에는 아직 반영되지 않았다.**

## H. 재현 커맨드

```bash
SP=<scratchpad>/s3
python3 $SP/build03.py     # 백업본에서 다시 만든다(멱등). 직렬화 형식은 실행 시 실측
python3 $SP/gate03.py      # 앵커 10 + 검수 4 + 금지 14 + 구조/자산/렌더
python3 $SP/regress03.py   # 회귀 26건 — 기대 실패 25 / 기대 통과 1
python3 $SP/measure.py     # 250~840px × 3상태 높이 스윕
python3 $SP/shot.py $SP t  # 250/295/700px × 3상태 스크린샷
python3 tools/viz/mathcheck.py _workspace/content/programming/ai-era-coding/visualizations/approval-loop-states.html
```

**회귀 26건 결과: 기대와 다른 것 0건.** 특히 다음이 실제로 잡히는 것을 확인했다 —
개선 전 판본(FAIL 11건) · 앵커 삭제 · **앵커를 접기 안으로 이동** · 금지 문면 재도입 ·
없는 상태 라벨 인용 · `states` 정합 4종 · `max_height_px` 미달/과대 · `LAYOUT_CLAIMS`(한국어) ·
`LAYOUT_CLAIMS_EN`(`alt_en`) · **HTML 주석 속 문자열을 화면 문자열로 인정하지 않기** ·
`body_md` 라벨 목록 순서 · **`.axis{display:none}`(문자열은 남기고 화면에서만 지우는 우회)** ·
**범례를 actor 축으로 재선언** · **`.back`에 주황 도입** · **상수를 색으로 나르기** · 자산 칸 수 축소.

**게이트를 만들 때 먼저 물은 것**: "이 검사가 이 결함을 잡을 수 있는 설계인가."
브리프 §6-2 끝이 지적한 대로 **물려받은 색 회귀는 문자열 하나만 지켜서 `display:none` 우회가
통과했다.** 그래서 이 절 게이트는 색과 상시 문장을 **문자열이 아니라 playwright `getComputedStyle`로**
잰다(6폭 × 3상태 = 18프레임). 회귀 ⑰이 그 경로를 실제로 때려 반려되는 것을 확인했다.

**회귀 자체의 함정도 하나 걸렸다.** 원고를 고치자 케이스 ⑧의 지목 문자열이 말없이 빗나가
**아무것도 변조하지 않은 채 "통과"**가 나왔다. `sec_mut`/`file_mut`에 **"변조가 실제로 일어났는가"
단언**을 넣어 막았다. 표본 통과를 작동 증거로 읽지 않는다는 §6의 요지가 회귀 하네스 자신에게도 적용된다.

---

# 개선 라운드 R1 (2026-07-30) — 4절 `confident-wrong-answers`

**스테이징**: `_workspace/refine/programming-ai-era-coding/sections/04-confident-wrong-answers.json`
**대조군**: `<scratchpad>/s4-BASELINE.json` (원본 40블록)
`concept.json`·다른 절 스테이징·`notebook.json`은 손대지 않았다(무변경을 파일 비교로 확인).

## A. 분량 (브리프 §2 보정식 = (본문+md셀)/600 + viz×1.0 + code×2.5)

| | 주 흐름 본문 | 접기 안 | md셀 | code | viz | 추정 |
|---|---:|---:|---:|---:|---:|---:|
| 기준선 | 3,641자 | 0 | 2,744자 | 5 | 1 | **24.1분** |
| 현재 | 3,714자 | 58자 | 2,744자 | 5 | 1 | **24.3분** |

**세는 법**: `body.flow`에서 `type != "collapse"`인 블록의 `body_md`+`explanation_md` 글자수 합(주 흐름),
`collapse`의 내부 블록은 따로 합산. md셀은 `binds_cells` 중 `type=="markdown"`인 셀 `source` 길이 합.
`gate04.py` §7이 매 실행마다 다시 센다.

**분량이 +73자 늘었다.** 늘어난 것은 전부 자산 캡션이다(212자 → 340자). 본문 산문에서는
지운 문장 2개(병합), 늘린 문장 0개다. 캡션이 커진 이유는 그 자리에서 하는 일이 늘었기 때문이다 —
기준선 캡션은 상태 셋을 서술만 했고 **첫 문장이 화면에 대해 거짓**이었다(§E). 새 캡션은
①표 다섯 줄 ↔ 화면 다섯 칸의 대응을 글자로 확인시키고 ②색 축이 무엇인지 선언하고
③상태마다 "왜 그 색인가"를 준다. 숫자를 맞추려고 이 셋 중 하나를 빼는 것은 손해라고 판단했다.

## B. 지운 것 / 접은 것 (기계적 diff — 최상위 블록 SequenceMatcher, 의도가 아니라 실제 차이)

**삭제 0 · 교체 10 · 삽입 0.** 40블록 → 40블록(한 블록이 `collapse` 래퍼가 됨).

| 블록 | 무엇 | 왜 |
|---|---|---|
| 6 | 자산 캡션 전면 재저작 | §E |
| 9 | `흔히 쓰이는 이름` → `있는 이름`, `이를 흔히 환각` → `이를 환각` | ⑦ 무출처 빈도 |
| 10 | `대체로 실행 즉시 드러납니다. 그래서 발견하기는 쉽습니다` → 한 문장 병합 | ⑦ + 두 번째 문장이 첫 문장의 되풀이 |
| 12 | `흔한 스키마` → `그럴듯한 스키마` | ⑦ |
| 13 | `흔한 열 이름` → `이름` | ⑦ |
| 14 | `같은 이름의 열이 존재하지만 뜻이 다를 수 있습니다.` + 예시 → 한 문장 | 앞 문장이 뒤 문장의 요약일 뿐이었다 |
| 19 | `가장 위험한 실패입니다` → `이 실패는 화면에 답처럼 생긴 값을 남깁니다` | ⑦ 무근거 최상급. 새 문장은 ③에만 참이고 화면에서 검산된다(④는 `이 환경에서는 통과`, ⑤는 값이 아예 없음) — taxonomy ⑧ "범위를 좁힌 새 주장이 더 강하다" |
| 33 | 성능 범위 4항목 → **접기** `성능 주장에서 함께 받아야 할 네 가지` | §3 ② — 이 절 "함께 요구할 항목" 목록 셋 중 **세 번째**. 앞의 둘(실패 2 스키마 다섯 질문, 실패 4 환경 다섯 정보)은 남겼다: 전자는 이 절에만 있는 내용이고 후자는 gate02가 소비처로 기록한 문면을 담는다 |
| 37 | `**정상 출력**은 가장 조심해서 해석해야 합니다` → `말해 주는 것은 프로그램이 끝났다는 사실 하나뿐입니다` | ⑦ |
| 38 | `아래 이익률 예시처럼` → `앞의 실패 3 예시처럼` | 오른쪽 노트북을 `아래`로 부르는 창 의존 참조. `실패 3`은 읽기 순서상 항상 앞이다 |

**접힘 통독 검사**: 접기를 열지 않는 경로로 `### 실패 5`의 학습 목표
(측정·테스트 없는 성능/완전성 주장은 주장일 뿐)에 도달한다 — 도입 문장·결론 문장이 모두 주 흐름에 있다.
게이트가 매번 다시 확인한다.

## C. 하류 인용 계약 (저작 **전에** 만들고 빌드 assert로 고정 — `gate04.py`)

이 챕터의 하류 절 본문에는 `N절에서`류 역참조 어휘가 **0건**이다(5·6절 `concept.json` + `nb-s5/s6` 전량 grep).
그래서 (가) 이 절만 정의한 것의 재사용 (나) 목록·문면 반복 두 축으로 뽑았다. 앵커 9 + 검수 4.

| 앵커 | 누가 어떤 문면으로 부르는가 |
|---|---|
| `` `docs/evidence-policy.md` `` | (가) 챕터에서 이 파일이 나오는 곳은 이 문장과 `nb-s4-evidence` 뿐. 노트북은 표 머리 "…의 최소 증거"와 마지막 프롬프트에서 정의 없이 쓴다 |
| `API 존재는 최소 실행, 실제 열은 스키마, 계산 정의는 반례와 대조식, 환경 호환은 잠금 파일과 지정 테스트, 성능은 같은 입력의 반복 측정` | (나) `nb-s4-evidence` 표 다섯 행과 마지막 프롬프트 `다섯 증거 유형`의 **유일한 정의원** |
| `측정하지 않은 성능 주장은 다음 자동화 단계로 넘기지 않습니다` | (나) `nb-s4-evidence` 로그 `performance_claim: UNVERIFIED` · `자동화 승격 금지` 행의 근거 |
| `손계산 가능한 반례` | **gate03.py 41~42행이 자기 앵커 `작은 반례`의 소비처로 4절 표의 이 문면을 명시 기록했다** — 지우면 3절 게이트의 근거 기록이 허위가 된다 |
| `새 패키지 설치를 허용하는지 여부` | **gate02.py 46행이 자기 앵커 `외부 API를 호출하거나 새 패키지를 설치하지 않습니다`의 소비처로 이 항목을 명시 기록했다** |
| `서로 다른 지표입니다` | (나) `nb-s4-md-margin`·`nb-s4-md-schema` 전체가 이 구분 위에 선다 |
| `` `net_sales`, `unit_price`, `qty`, `ordered_at` `` | (나) `nb-s4-md-keyerror`의 합성 스키마와 `nb-s4-keyerror`의 `revenue` KeyError 가 이 대비에서 나온다 |
| `` `0.250` `` · `` `0.130` `` | (나) `nb-s4-margin` static_output · 본문 · **새 자산** 셋이 같은 두 값을 쓴다. 하나만 바뀌면 판본이 갈린다(결함 ②) |

`REVIEW_FIXES` 4: `**TL;DR**`·`**왜 배우나요?**`·`**AI 어디에 쓰이나요?**`(math-track §2b 훅 3라벨) +
`**환각(hallucination)**`(브리프 §0 전문 용어 영문 병기 — 챕터에서 이 용어를 정의하는 유일한 자리).

`FORBIDDEN` 16: 제품명 4 · ```` ```python ```` · 폐지 블록 2 · `결국 넷` +
**이 절에서 고친 것** `가운데에 놓입니다`(레거시 거짓 배치 주장) · `네 갈래`(5 vs 4 개수 어긋남) ·
영어 상태 라벨 3 · 레거시 라벨 `NAME EXISTS`·`AI ANSWER` · `아래 이익률 예시`.

**⑦ 무출처 빈도 어근은 왼쪽 경계를 둔다.** 이 절은 `증거의`·`증거를`처럼 어근 `거의`를
부분문자열로 품는 낱말을 많이 쓴다. 경계 없이 재면 정상 문장이 걸려 규칙이 무력화되므로
`(?<![가-힣])어근`으로 재고, **경계 없이만 걸린 것은 warn 으로 함께 찍어** 조용히 사라지지 않게 했다.
현재 원고에 `대개`·`보통`·`상당수`·`흔히`·`흔한`·`자주`·`대부분`·`종종`·`대체로`·`가장`은 **0건**이다.

## D. 노트북 셀 판단 (읽기 전용 — 리더에게 요청)

- **[요청] `nb-s4-evidence` 첫 문장 `이번 절의 세 실패를 지속 기준과 대조하면 다음과 같습니다`.**
  이어지는 표는 **다섯 행**이고, 절 본문은 `실패 1`~`실패 5` 다섯을 세우며 새 자산도 다섯 칸이다.
  `세 실패`는 노트북이 **직접 실행해 본** 셋(없는 메서드·없는 열·두 이익률)을 가리키는 것으로 읽히지만,
  문면만 보면 절이 세운 다섯과 어긋난다 — 결함 ② 개수 어긋남 계열이다.
  절 저자 권한 밖이라 고치지 않았다. 예: `이번 절에서 직접 실행해 본 세 가지를 다섯 증거 유형과 대조하면`.
- **[판단] code 셀 5개는 유지.** `nb-s4-method`(AttributeError) ↔ `nb-s4-mean`(실제 있는 `statistics.mean`)은
  관찰 → 수정의 짝이라 중복이 아니다. `nb-s4-keyerror`·`nb-s4-margin`·`nb-s4-schema`도 각각 실패 2·3과
  "스키마 검증과 지표 선택의 분리"를 맡는다. 학습 포인트가 겹치는 셀은 없다.
- **[판단] 실패 4(환경)·5(성능)에 code 셀이 없는 것은 정당하다.** MVP 실행 계층이 전면 STATIC이라
  환경 차이·성능 측정을 재현할 수 없다. 새 자산이 그 사실을 화면에서 말한다 —
  ④ `이 환경에서는 통과했습니다`, ⑤ `실행은 빠르기를 재 주지 않습니다`.
- **[기록] `nb-s4-outro`의 `### 데이터 안내`**는 gate01·gate02의 `FORBIDDEN`에 있는 문면이지만,
  그 금지 사유는 "1.1·1.2 원문에 그 절이 없어 창작하지 않는다"이므로 4절 노트북에 있는 것은 모순이 아니다.
  4절 게이트에는 넣지 않았다.

## E. 시각자료 이관 — `failure-paths-states` frames → v3.1 interactive

**경로 A(직접 저작).** 다섯 개의 주장 칸과 상태별 관찰을 자유 배치하는 도식이고 축·눈금·곡선이 없다.
플롯이 아니므로 경로 C가 아니고, 좌표 계산으로 환원되지 않으므로 경로 B도 아니다.
레거시 소스는 `src/failure-paths-states.v2-frames.py.bak`으로 보존, `frames/*.webp` 3장도 그대로 뒀다.

### 레거시 진단 — **렌더된 webp 3장을 실제로 열어서** 했다

`frames/failure-paths-states/{answer,fast-fail,silent}.webp`를 열어 본 것:

1. **색 축이 챕터의 신뢰 축과 정확히 반대였다.**
   `fast-fail` 상태의 두 갈래(`NAME EXISTS?`·`SCHEMA MATCHES?`)가 **주황**인데 그 화면의 캡션은
   `solid path: the run stops and names the problem` — 기계가 판정해 주는 쪽이다.
   `silent` 상태의 두 갈래(`MEANING MATCHES?`·`SAME ENVIRONMENT?`)는 **파랑**인데 캡션은
   `dashed path: the run finishes and you must decide` — 사람이 판정해야 하는 쪽이다.
   즉 레거시는 `기계가 확인해 준 것`을 주황으로, `사람이 확인해야 하는 것`을 파랑으로 칠했다.
   브리프 §6-2의 신뢰 축(파랑=확인된 것 / 주황=사람이 확인해야 하는 것)과 **문자열은 달라도
   같은 개념을 반대 색으로 뒤집는 것**이다(결함 ⑥은 "문자열은 달라도 같은 개념이면 충돌"을 명시).
   소스 `color = (ORANGE if fast else PRIMARY) if on else FAINT`도 화면과 같았다 —
   3절처럼 주석이 화면과 반대인 경우는 **아니었다**.
2. **본문 캡션 첫 문장이 화면에서 거짓이었다.** `매끄러운 AI 답변이 가운데에 놓입니다`라고 했는데
   `AI ANSWER` 상자는 화면 **맨 왼쪽**에 있다(소스 `box(ax, 3.0, 36.0, …)`, 소스 주석조차
   `중앙(왼쪽)`이라 스스로 어긋나 있었다). defect-taxonomy ①.
3. **갈래가 넷인데 절은 다섯을 센다.** 본문은 `실패 1`~`실패 5` 다섯 소제목 + 다섯 줄짜리 주장/증거 표,
   `nb-s4-evidence`는 다섯 행 표 + `다섯 증거 유형`. 화면만 넷이고 **성능 주장이 통째로 없었다**.
   학습자가 칸을 세면 5와 4가 맞지 않는데 본문이 그 차이를 설명하지 않았다 — defect ② 사례 A와 같은 구조.
4. 상태 라벨이 영어(`One fluent answer` 등). 2026-07-28 한국어 전환 이전 자산.

### 다시 본 것 (visualization-standard §9)

- **보존**: 상태 3개와 그 학습 의도(하나의 매끄러운 답변 → 실행이 잡아 주는 것 → 실행이 못 잡는 것) ·
  `0.250`/`0.130` 데이터 · "즉시 에러 경로와 조용한 경로를 가른다"는 논지.
- **갈래 4 → 5**: 다섯 칸의 주장 문면을 **본문 표 1열과 글자 그대로** 같게 하고,
  `사람이 확인한 뒤` 상태의 관찰에 **표 3열(확인 방법)을 그대로** 담았다. 캡션이 주장하는
  5 ↔ 5 대응이 화면에서 글자로 확인된다(브리프의 "항목이 화면에서 글자 그대로 확인되는 방식").
  §9는 상태 수 증감을 이관 범위 밖으로 두는데, 여기서 바꾼 것은 상태가 아니라 fixture 행이고
  그 근거는 **기존 defect ②의 교정**이다(3절이 `MARK RISK`→`검토`로 4 vs 6을 고친 것과 같은 성격).
- **캡션 배치 주장 제거**: 상시 문장 한 줄이 그 자리를 받는다.
- **폭 반응형**: 다섯 칸은 250~840px 전 폭에서 세로 스택 그대로다. 590px 이하는 글자·여백만 줄인다.

### 색 축 결정과 근거 — **코드 경로를 먼저 읽었다**

색을 결정하는 코드 경로는 CSS `.r.hot` / `.r.done` 와 그것을 붙이는 JS `STATES[i].c` 배열 하나뿐이다
(`render()`의 `rs[i].className='r '+st.c[i]`). 그 배열이 나르는 **변수**는
**"이 주장이 지금도 사람의 확인을 기다리는가"**이고, 다섯 칸이 세 상태에서 모두 값을 바꾼다.

| 상태 | ① 함수 존재 | ② 열 사용 | ③ 평균 이익률 | ④ 현재 프로젝트 | ⑤ 더 빠름 |
|---|---|---|---|---|---|
| 답을 받은 직후 | 주황 | 주황 | 주황 | 주황 | 주황 |
| 실행해 본 뒤 | 파랑 | 파랑 | 주황 | 주황 | 주황 |
| 사람이 확인한 뒤 | 파랑 | 파랑 | 파랑 | 파랑 | 파랑 |

범례는 코드가 하는 축을 그대로 말한다: `주황 = 사람이 확인해야 하는 주장` / `파랑 = 확인이 끝난 주장`.

**상수는 색이 아니라 상시 문장으로**(§6-2 ②). 이 화면에서 상태에 따라 변하지 않는 사실은
"한 답변이 다섯 주장을 담고 있고 다섯 곳의 말투가 같다"이다. 그것은 `.axis` 한 줄이 상시로 나른다.
레거시가 색으로 나르던 `즉시 에러 갈래 / 조용한 갈래`도 상수이므로, 색에서 떼어
각 칸의 **관찰 문면**(`실행하면 AttributeError 로 즉시 갈립니다` / `0.250 과 0.130 이 모두 정상 출력됩니다`)에 실었다.

**양방향 검사**(§6-2 ③) — 파랑 쪽: 1절 = 근거가 코드·테스트 안(기계로 확인 가능), 2절 = 사람이 써서 확정,
3절 = 확인이 끝난 단계, 여기 = 확인이 끝난 주장. 넷 다 **확인된 것**이다.
주황 쪽: 1절 = 근거가 코드 밖, 2절 = AI 추측, 3절 = ① AI 초안·실패가 연 질문, 여기 = 아직 증거가 없는 주장.
넷 다 **사람이 확인해야 하는 것**이다. **문자열이 아니라 개념으로 대조**했다.

**3절과 갈릴 뻔한 자리**: 3절 `fail` 상태에서 ④ 테스트는 파랑인데(관찰이 끝난 **동작**),
여기 `실행해 본 뒤`에서 ③은 실행됐는데도 주황이다(아직 증거가 없는 **주장**). 칸의 성격이 다르므로
충돌이 아니다. **그 차이를 화면에서 나르는 것은 두 가지다** — ① 범례의 명사가 절마다 갈린다
(3절 `확인이 끝난 단계` / 여기 `확인이 끝난 주장`), ② 상시 문장이 `한 답변이 서로 다른 다섯 주장을
담고 있습니다`로 칸이 무엇인지 말한다. 둘 다 전 상태에서 상시로 보이고 게이트가 문면을 고정한다
(`LEGEND_WANT`·`AXIS_TEXT`).

> **[R1 검증 정정 2026-07-30]** 이 자리에 원래 상시 문장을 `검토 단계가 아니라 AI가 한 주장`으로
> 인용해 뒀는데, **그 문면은 리포지터리 어디에도 없다**(검증 grep — 이 `notes.md` 두 곳이 전부였다).
> 실제 `.axis`는 `한 답변이 서로 다른 다섯 주장을 담고 있습니다. 말투는 다섯 곳에서 모두 같고,
> 갈리는 것은 무엇이 판정해 주는가입니다`이다. **결론(충돌 아님)은 검증의 독립 판정으로도 같지만
> 근거가 달랐다.** `content-refinement` §7 — 허위 `notes.md` 기록은 다음 저작자가 재인용한다.

### 폭 스윕 실측 (250~840px, 10px 간격 60폭 × 3상태 = 180측정)

| 폭 | 답을 받은 직후 | 실행해 본 뒤 | 사람이 확인한 뒤 |
|---:|---:|---:|---:|
| 250 | 717 | **719** | 719 |
| 300 | 654 | 654 | 654 |
| 400 | 603 | 605 | 620 |
| 500 | 587 | 587 | 587 |
| 580 | 572 | 572 | 572 |
| 590 | 572 | 572 | 572 |
| 600 | 705 | 705 | 705 |
| 700 | 688 | 688 | 688 |
| 840 | 669 | 688 | 688 |

**최대 719px(250px · `실행해 본 뒤`)** → `max_height_px: 719`(여유 0). 최소 572px.
590→600에서 튀는 것은 `@media (max-width:590px)` 글자 축소가 풀리기 때문이다.
게이트는 기록된 수치를 믿지 않고 **자산 sha256이 바뀔 때마다 스윕을 다시 잰다**.
문면을 고칠 때마다 다시 쟀고, `run` story 한 문장을 줄였을 때 755 → 719로 내려간 것을 반영했다.

### 좁은 폭 렌더 확인 증거 (§6-3)

`@media`가 250~840px 안(590px)에 있으므로 분기점 아래에서 렌더를 직접 열었다.
`<scratchpad>/s4/final-{250,295,589,591,700,840}-{answer,run,human}.png` **18장**.
250px과 840px 모두에서 다섯 칸은 세로로 하나씩 쌓이고 각 칸이 한 줄을 통째로 쓴다 —
배치가 폭에 대해 불변이다. 게이트가 이것을 `getBoundingClientRect`로 실측해 단언한다
(`order`·`stacked`·`full_width`·`same_left`가 250px과 840px에서 동일). 콘솔 에러 0.
본문·`alt`·`alt_en`은 번호·라벨·색·존재 여부만 참조한다.

### 등록

`index.json`은 **내 항목 하나만** 고쳤다(읽고 → 그 항목만 교체 → indent 2 + 끝 개행으로 저장).
백업본 대비 diff는 `failure-paths-states` 항목 59줄뿐이고 다른 10개 항목은 딕셔너리 비교로 무변경 확인.
불변식: **11건 유지**, `{frames: 8, interactive: 3}` → **`{frames: 7, interactive: 4}`**.

> `git diff --stat`은 이 파일에서 125+/105− 로 뜬다. 1~3절 이관분이 아직 커밋되지 않아
> HEAD 기준선이 낮기 때문이다. **정합성 근거로 쓰지 않았다**(§5) — 자기 백업본 대비 diff와
> 항목별 딕셔너리 비교로 확인했다.

`mathcheck.py` exit 0. `viz-math`는 `kind:"numeric"`이고 claim 둘(`row_mean_margin`=0.250,
`aggregate_margin`=0.130)을 선언한다. `ref`는 JS를 옮겨 적지 않고 정의에서 다시 세웠다 —
행별 이익률의 산술평균 / 총매출 기준 이익률. 값은 `nb-s4-margin`의 `static_output`과 같다.

**아직 안 한 것**: `scripts/sync-viz-assets.py` → 프론트 미러 → backend 재시드.
브리프 §7대로 리더 몫이다. 실행 전에는 화면에 반영되지 않는다.

## F. 결함 10유형 자가 점검

1. **본문 주장이 그림에서 거짓** — 레거시 `가운데에 놓입니다`를 제거하고 `FORBIDDEN`에 등록.
   캡션의 모든 색 주장을 렌더 DOM 색과 기계 대조(§H 구멍 ②). readout 숫자도 실제 주황 칸 수와 대조.
2. **목록 판본** — 본문 표 5행 ↔ 자산 5칸(1열 글자 일치, 3열이 `human` 관찰에 포함)을 게이트가 파싱해 대조.
   `nb-s4-evidence`의 `세 실패` 문면은 §D로 리더에게 올렸다.
3. **인용 문자열** — `body_md`의 백틱·따옴표 인용, `alt`의 따옴표 인용을 자산 화면 텍스트에서 확인
   (HTML 주석 제거 후 — 2절 회귀가 뚫었던 경로).
4. **결론을 가르는 변수가 화면에** — 각 칸이 왜 그 색인지가 관찰 문면으로 화면에 있다.
   `③은 0.250과 0.130이 모두 정상 출력` 처럼 결론을 가르는 값이 fixture가 아니라 화면에 있다.
5. **고정 높이** — 180측정 스윕, 719px 선언(여유 0).
6. **같은 문자열이 두 자산에서 다른 색** — 개념으로 대조(§E). 한 자산 안 색 문법은 `hot`/`done` 하나뿐.
7. **무출처 빈도·최상급** — 어근 10종 0건 확인. `가장` 0건.
8. **순서 없는 것에 순서 주장** — 다섯 주장에 순서를 주장하지 않았다. 자산은 번호를 붙이지만
   그것은 본문 표의 행 번호이고, 캡션은 "①→②→③" 같은 진행을 말하지 않는다.
   상태 셋(받음 → 실행 → 사람 확인)에는 순서가 있고 그 논거는 "실행이 판정하는 것이 둘뿐"이라는 관찰이다.
9. **자산 간 상호작용** — 이 절 배치 자산은 1개. 1·2·3절 자산과의 쌍은 §E의 개념 대조로 훑었다.
   같은 fixture(`0.250`/`0.130`, `net_sales`)를 쓰는 자산은 없다.
10. **반영 검증** — 자산 소스·`index.json`·**렌더 DOM** 셋에서 각각 문자열을 확인. 패치 스크립트는
    저장 후 되읽어 비교한다.

## G. 스스로 약하다고 보는 지점

- **분량이 줄지 않고 +73자 늘었다.** 이유는 §A에 적었지만, "캡션이 그만한 값을 하는가"는
  내 판단이지 검증된 사실이 아니다.
- **§6-2 ②(상수를 색으로 나르지 않기) 검사는 이 자산에서 구조적으로 도달 불가능하다.**
  `HOT_BY_STATE`가 세 상태의 색을 전부 고정하고 `answer`=전부 주황 / `human`=전부 파랑이므로
  어떤 칸도 상수가 될 수 없다. 회귀 ㉕는 그 검사가 아니라 `HOT_BY_STATE`에 먼저 걸린다.
  이 검사는 독립 판정이 아니라 방어층이다 — `HOT_BY_STATE`를 느슨하게 바꾸는 날에만 값을 한다.
- **구멍 ③(`LAYOUT_CLAIMS` 우회)은 목록으로 닫지 못했다.** 대신 배치 자체를 폭 불변으로 만들고
  실측 단언을 걸었다. 여전히 거짓 배치 주장을 쓸 수는 있지만(예: "두 묶음으로 놓입니다"),
  그 주장은 **모든 폭에서 거짓**이라 폭 의존 거짓은 생기지 않는다. 나머지는 사람 검수 몫이다.
- **3절 여섯 칸(동작)과 4절 다섯 칸(주장)의 관계를 주장하지 않았다.** 둘을 갈라 두는 일을 실제로
  하는 것은 ① **범례 명사가 화면에서 갈리는 것**(3절 `확인이 끝난 단계` / 4절 `확인이 끝난 주장`)과
  ② `.axis`의 `한 답변이 서로 다른 다섯 주장을 담고 있습니다`이다. 근거 없는 개수 대응을
  만들지 않으려는 선택이고(1절 반려 사례), 3절 미결 판정과 같은 성격이다. 6절 종합에서 다시 볼 자리다.
  *(원래 여기에 `검토 단계가 아니라 AI가 한 주장`을 상시 문장인 양 적어 뒀다 — 실재하지 않는 문면이고
  R1 검증이 잡았다. §E 정정 상자 참조.)*
- **열지 않은 것**: 미배치 고아 자산 5건(`hallucination-check-states` 포함)의 소스·프레임.
  브리프 §7이 절 저자 권한 밖으로 뒀다.
- **확인하지 못한 것**: 프론트 미러·backend 시드 반영 후의 실제 학습 화면.
  `sync-viz-assets.py`를 돌리지 않았으므로 개념 pane 안에서의 최종 모습은 보지 못했다.
  높이·색·배치는 자산을 단독 렌더해서 잰 값이다.

## H. 재현 커맨드

```bash
SP=<scratchpad>/s4
python3 $SP/build04.py     # 백업본(bak/04-section.pre.json)에서 다시 만들 때. 직렬화 형식은 실행 시 실측
python3 $SP/gate04.py      # 앵커 9 + 검수 4 + 금지 16 + 구조/자산/렌더/캡션색
python3 $SP/regress04.py   # 회귀 31건 — 기대 실패 28 / 기대 통과 3
python3 $SP/measure.py     # 250~840px × 3상태 높이 스윕 + 콘솔 에러
python3 $SP/shot.py $SP t  # 250/295/589/591/700/840px × 3상태 스크린샷 18장
python3 tools/viz/mathcheck.py _workspace/content/programming/ai-era-coding/visualizations/failure-paths-states.html
```

**회귀 결과: 기대와 다른 것 0건.** 케이스 수와 "무엇이 닫혔는가"의 정확한 범위는 **§I**에 있다.

> **[R1 검증 정정 2026-07-30]** 이 자리에 원래 "3절이 남긴 잔여 구멍 셋 중 **둘을 메웠다**"고
> 적어 뒀다. **과한 기록이었다** — 검증이 같은 두 구멍을 **여섯 경로**로 다시 뚫었다.
> 지금은 그 여섯도 막았지만, 그것 역시 **알려진 형태의 재발 방지**이지 의미 판정이 아니다.
> 다음 절 저자가 "캡션 색 주장은 게이트가 본다"로 믿으면 `확인하지 않고 단정함`이
> **도구 신뢰의 형태로** 되돌아온다 — 1·2절에서 다섯 번 났던 그 원인이다.
> **닫힌 형태와 열린 형태를 §I에 목록으로 적었다. 그 목록 밖은 사람이 본다.**

회귀 하네스는 3절의 **"변조가 실제로 일어났는가" 단언**을 그대로 승계했다.

## I. R1 검증 지적 반영 (2026-07-30) — 세 건

4절 원고는 **PASS(아쉬운 점 0건)로 병합**됐다. 아래 셋은 전부 **자산 선언값과 기록**의 문제다.

### I-1. `max_height_px` — 폰트 집합의 최댓값으로 다시 선언 (4자산)

**기전**(리더 검산으로 확인): `VisualizationFrame` 이 `sandbox="allow-scripts"`(**`allow-same-origin` 없음**)
+ `srcDoc` 으로 띄우므로 iframe 은 **opaque origin** 이고, 자산 CSP 는 `default-src 'none'` 이다.
iframe 은 부모와 별개 문서이므로 앱이 self-host 하는 `/fonts/PretendardVariable.woff2` 의
`@font-face` 가 **상속되지 않는다.** 따라서 `'Inter','Pretendard',-apple-system,system-ui,sans-serif`
는 **열람자 OS 로컬 설치분만** 잡고, 실제 글꼴은 기기마다 다르다.
`max_height_px` 는 최댓값이 아니라 **고정 높이**(`style={{height: maxH}}`)이므로,
한 폰트로 잰 값을 선언하면 다른 폰트를 쓰는 기기에서 **아래가 조용히 잘린다.**

**이 개발 기기는 예외다.** `fc-list` 확인 — **Pretendard 설치됨 / Inter 없음.**
즉 앞서 잰 719px 은 선언 스택이 **Pretendard 로 해석된 값**이고, 그것이 소수 기기의 값이다.
**폰트 집합을 기준으로 삼지 않고 최댓값을 쓴다.**

폰트 10종 × 250~840px(10px 간격) × 전 상태 실측:

| 자산 | Pretendard(=declared, 이 기기) | sans-serif / Apple SD | Arial | system-ui | Helv. Neue | Trebuchet | **Tahoma** | **Verdana** | **선언** |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `role-split-loop-states` | 685 | 683 | 684 | 690 | 690 | 704 | **711** | **711** | 697 → **711** |
| `request-blanks-states` | 734 | 733 | 756 | 741 | 760 | 756 | **767** | **767** | 746 → **767** |
| `approval-loop-states` | 575 | 573 | 592 | 596 | 596 | 593 | 598 | **633** | 575 → **633** |
| `failure-paths-states` | 719 | 715 | 733 | 737 | 737 | 735 | **741** | **741** | 719 → **741** |

- 상향폭 +14 / +21 / **+58** / +22. `approval-loop-states` 는 Pretendard 기준 여유 0이었으므로
  Verdana 기기에서 **58px 이 잘리고 있었다.**
- `index.json` 은 **네 항목의 `sandbox.max_height_px` 한 필드만** 고쳤다(리더 한시 허가).
  백업본 대비 필드 단위 diff 로 확인: 다른 세 자산은 `sandbox.max_height_px` 외 변경 0.
  불변식 **11건 `{frames:7, interactive:4}`** 유지.
- **게이트가 폰트 집합을 순회한다.** `gate04.py` `FONT_SETS`(10종) → `probe()` 가 폰트마다 스윕하고
  **집합 최댓값**을 `max_h` 로 쓴다. 색·배치 측정은 선언 폰트로 하고(폰트와 무관), 실패 메시지에
  폰트별 실측값을 함께 찍는다. 캐시 키에 `PROBE_VER` 를 넣어 옛 캐시가 재사용되지 않게 했다.

**측정의 한계 — 확인하지 못한 것.** 이 기기에 **없는** 폰트는 진짜로 시험하지 못했다:
`Inter`·`Segoe UI`(Windows 기본)·`Roboto`(Android)·`Noto Sans`·`DejaVu Sans`(Linux)·`Malgun Gothic`(Windows 한글).
요청해도 폴백으로 해석된다. 특히 **한글 글리프**는 Verdana·Tahoma 에 없어 여기서는
`Apple SD Gothic Neo` 로 떨어지는데, Windows 라면 `Malgun Gothic` 으로 떨어진다 — **그 조합은 미측정이다.**
Verdana 가 라틴 폭이 가장 넓어 상한 근사로는 타당하지만, 상한임을 증명한 것은 아니다.

### I-2. `notes.md` 허위 인용 2건 정정

`검토 단계가 아니라 AI가 한 주장` — **리포지터리에 존재하지 않는 문면**이었고,
이 `notes.md` 두 곳(§E·§G)이 전부였다. 실제 `.axis` 는
`한 답변이 서로 다른 다섯 주장을 담고 있습니다. 말투는 다섯 곳에서 모두 같고, 갈리는 것은 무엇이 판정해 주는가입니다`.

결론(3절 여섯 칸과 4절 다섯 칸이 충돌하지 않는다)은 검증의 독립 판정으로도 같지만 **근거가 달랐다.**
실제로 그 일을 하는 것은 ① **범례 명사가 화면에서 갈리는 것**(3절 `확인이 끝난 단계` /
4절 `확인이 끝난 주장` — 둘 다 렌더에서 확인) ② `.axis` 의 `다섯 주장` 이다.
두 곳 모두 실제 문면·실제 근거로 고쳤고, **무엇이 틀렸었는지를 남겨** 다음 저자가 재인용하지 않게 했다.
`content-refinement` §7.

### I-3. 게이트 강화 — **닫힌 것은 이 형태뿐이다**

검증이 구멍 ①·②를 **여섯 경로**로 다시 뚫었다. 여섯 다 막았고, 회귀에 케이스로 박았다.
아래 표가 이 게이트의 **정확한 사정거리**다. 오른쪽 칸이 다음 절 저자가 알아야 할 것이다.

| 구멍 | 닫은 형태 (회귀 케이스) | **여전히 열린 형태** |
|---|---|---|
| ① `vis()` | `display:none`(⑳) · `left:-9999px`(㉑) · `color:transparent`(㉒) · **`color:#fff` 종이색 동일(㉛)** · **`clip-path:inset(100%)`(㉜)** · **`font-size:.01px`(㉝)** | 배경색을 글자색에 맞춰 **양쪽 다** 바꾸기 · 다른 요소로 덮기(z-index) · `text-indent` · 부모 `overflow:hidden` + 밀어내기 |
| ② `check_color_claims()` | 색 낱말 `주황`/`파랑` + **변형 `파란색`·`푸른`(㉘)** · 범례 뜻을 쓴 **색 낱말 없는 서술**(`확인을 기다립니다` 등, ㉚) · **상태 문단 밖 배치**(리드 문단 → 전 상태 교집합과 대조, ㉙) · 배타 표현 `②만`·`⑤ 칸만` → 부분집합이 아니라 **같은 집합** 요구 · 칸을 지목하지 않는 색 주장(⑪) | **임의 패러프레이즈**(`①은 이미 해결됐습니다`·`③만 남았습니다`) · `뿐`·`밖에` 등 번호에 붙지 않은 배타 표현 · 영문 `alt_en` 의 색 주장(현재 `LAYOUT_CLAIMS_EN` 만 본다) · 색을 **부정문**으로 말하기(`③은 파랑이 아닙니다`) |
| ③ `LAYOUT_CLAIMS` | (목록으로 닫지 못함) | 목록 밖 배치 어휘 전부. **대신 이 자산은 배치를 폭 불변으로 만들고 `getBoundingClientRect` 로 단언한다** — 배치 주장이 폭에 따라 참/거짓이 갈리는 일은 없다. 모든 폭에서 거짓인 주장은 여전히 쓸 수 있고, 그건 사람이 본다 |

**"닫혔다"의 증명 형식**: 새 검사로 **반려**되고 같은 변조가 `GATE04_OLD_VIS=1`(3절 `vis()`)로는
**통과**하는 것을 나란히 보인다(㉑'·㉒'·㉛'·㉜'·㉝'). 통과 사실만으로 작동을 단정하지 않는다.

**COLOR_WORDS·배타 정규식은 열거다.** 게이트 소스에 그렇게 주석을 달았다 —
`이 검사는 알려진 형태의 재발을 막는 장치이지 의미 판정기가 아니다`.

### I-4. 재현 커맨드 (갱신)

```bash
SP=<scratchpad>/s4
python3 $SP/gate04.py        # 앵커 9 + 검수 4 + 금지 16 + 구조/자산/렌더/캡션색 + 폰트 10종 높이
python3 $SP/regress04.py     # 회귀 40건 — 기대 실패 34 / 기대 통과 6(현재 원고 + 옛 vis 대조 5)
python3 $SP/fontsweep.py x.json   # 4자산 × 폰트 10종 × 250~840px 고정 높이 실측표
python3 $SP/shot.py $SP t    # 250/295/589/591/700/840px × 3상태 스크린샷 18장
python3 tools/viz/mathcheck.py _workspace/content/programming/ai-era-coding/visualizations/failure-paths-states.html
```
