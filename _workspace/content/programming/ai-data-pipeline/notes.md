# notes — programming/ai-data-pipeline (10장 통합: AI-assisted 데이터 파이프라인)

## 2026-07-19 10장 개념 본문 저작

트랙 표준 §2에서 **개념 전용(리뷰형)**으로 분류된 마지막 종합 장. 새 도구를 가르치지 않고 앞선 9개 장을 하나의 작업 흐름으로 엮어 판단하게 만드는 것이 저작 목표였다.
산출물: `concept.json` 6절 + frames viz 4종(11프레임) + 소스 5개(`textframe.py` 포함). `notebook.json`은 스펙 §6에 따라 저작하지 않았다(스키마 블로커).

### 섹션별 콘텐츠 축 적용/생략

| 절 | ①개념 | ②AI 연결 | ③표기 차이 | ④코드 | ⑤실무 |
|---|---|---|---|---|---|
| 1 problem-to-data-task | 번역의 네 칸(대상·단위·시점·기간) | 소제목 4 — 나쁜/좋은 요청 짝 + AI 응답(예시)으로 "정의를 공격하라" 패턴 | 생략(수식 없음, 트랙 공통) | 0개 — 판단·정의 절이라 실행할 대상이 없다 | 이탈 정의 3종의 실제 결과 차이, 양성 비율 |
| 2 profiling-source-data | 프로파일링 5항목 순서 | 소제목 4 — "읽기만 하는 코드" 제약 요청 + 6장 숫자 검산 습관 회수 | 생략 | 1개(5항목 요약, pandas) | 파일 vs DB 원천, SQL로 같은 5항목 |
| 3 staging-the-cleanup | 단계화 기준(형식→행→값→관계) | 생략 — "AI에게 한 번에 다 시키지 않는 근거"로 훅에서만 연결 | 생략 | 1개(단계 장부, pandas — 2절 events 이어받음) | parquet 중간 저장, 순서 의존 3종 |
| 4 validation-checklist | 다섯 묶음 + 통과 기준·실패 행동 | 소제목 3 — 체크 항목을 검증 코드로 번역 요청 + 실패 데이터로 되돌려 보기 | 생략 | 0개 — 4장 assert code 블록과 중복되므로 의도적으로 0 | fail/warn 구분, 검증 배치 지점 |
| 5 feature-table-criteria | 그레인·시점·라벨 연결 + 재현성 | 생략 — AI 생성 피처 코드 검토는 6절로 몰아 중복 회피 | 생략 | 0개 — 격자 viz가 표 구조를 직접 보여 준다 | "그날 아침에 만들 수 있었나" 판정 질문 |
| 6 reviewing-ai-pipeline | 리뷰 5걸음(그레인→시점→순서→행수→검증) | 절 전체가 AI 연결 — 리뷰 요청 짝 + AI 제안 6단계 + 후속 요청 | 생략 | 0개 — 판단 훈련 절, 억지 코드 금지(트랙 표준 §7) | 부분 수정 vs 재구성 판단, 한 요청 한 변경 |

축 ③은 6절 모두 생략(수식 없는 장). `body.katex`는 전 절 `false`, `formula` 블록 0개.
code 블록은 장 전체 2개 — 스펙의 "code 최소(0~2개)"를 장 단위로 해석했다. 본문 중심은 체크리스트·판단 기준·파이프라인 구조다.

### 앞 장 회수 지점(재설명이 아니라 연결)

| 회수 대상 | 어디서 | 어떻게 썼나 |
|---|---|---|
| 1장 좋은 요청 4요소 | 1.1 | "사람↔AI 규격"과 "사람↔데이터 규격"의 선후 관계로 대비 |
| 1장 AI가 자신 있게 틀리는 순간 | 1.4 | 빈칸을 기본값으로 채우는 장면의 이름표 |
| 3장 csv/parquet, git | 2.2 / 3.2 / 5.4 | 원천 형식 판단, 중간 산출물 형식, 피처 정의 문서 커밋 |
| 4장 diff·요청하지 않은 변경 | 2.4 / 6.2 / 6.6 | 프로파일링에 대치 코드가 딸려 오는 것, 리뷰 요청에서 수정 금지, 한 요청 한 변경 |
| 4장 assert | 3.3 / 4.1 | 장부 위에 못 박기, 기억→문서→코드 승격 경로 |
| 6장 head/info/describe, AI 요약 재확인 | 2.1 / 2.4 / 6.1 | 프로파일링 항목의 출처, 재확인 나선 1단계 |
| 7장 결측·이상치·타입·groupby·merge | 3.1 / 3.4 / 5.1 | 서로 다른 판단이라 단계가 갈린다, 중복×집계 순서, merge 그레인 사고 |
| 7장 라벨 누수 | 1.2 / 5.2 | as-of 점선을 넘어온 열이라는 한 문장 정의로 재진입 |
| 8장 시간 윈도우·집계 쿼리 | 1.2 / 2.3 / 5.2 | `WHERE event_at < :as_of`가 SQL 단계의 강제 장치, DB 프로파일링 |
| 9장 schema 검증·중복/결측률 | 2.1 / 4.1 / 4.2 | 체크리스트 다섯 묶음의 재료 |
| 9장 train/valid/test 분리 순서 | 3.4 / 4.2 / 6.3 | 3절에서 예고 → 6절에서 AI 제안의 결함으로 회수 |
| 9장 EDA 리포트 발견·의심·다음 행동 | 4.3 | "의심" 항목이 체크리스트로 승격되는 경로 |
| 재확인 나선 6.6→9.6→10.6 | 6.1 | 숫자 검산 → 해석 검증 → 설계 판단으로 명시 |

### 시각자료 — 난점 → 표현 → 상태

난점 스캔(math-track §4.0)으로 6절을 훑어 "그림이 있어야 명확해지는 지점"만 골랐다. 4개 절에 1개씩, 2개 절은 0개다.

1. **`label-window-states`** (1절, 3상태) — 난점: "기준 시점을 정한다"가 추상적이라 무엇이 입력이고 무엇이 정답인지 경계가 안 잡힌다. 표현: 시간축 다이어그램(트랙 표준 §6 흐름·구조). `cutoff`(점선 + 한 행의 정체) → `features`(왼쪽 = 입력 자격) → `label`(오른쪽 = 정답, 누수 경계). 이 절에서 누수를 "점선을 넘어온 열"로 정의해 두면 5절·6절이 같은 그림을 재사용할 수 있어 1절에 배치했다.
2. **`pipeline-stages-states`** (3절, 3상태) — 난점: "정제를 단계로 나눈다"가 글로만 읽히면 이득이 안 보인다. 표현: 박스-화살표(§6 파이프라인). `monolith`(clean_data 한 상자) → `staged`(수집→정제→검증→피처 + 산출물 파일) → `checkpoints`(단계별 행 수). 프레임의 `10 → 7 → 7 PASS → 5`는 본문 code 블록 장부 출력(`00_raw` 10행 → `30_dedup` 7행)과 결속되어 있고, 5행은 사용자 5명 집계 결과로 이어진다.
3. **`feature-table-grid-states`** (5절, 3상태) — 난점: "한 행의 의미 / 시점 / 라벨 연결"을 말로 나열하면 표의 어느 칸을 보라는 것인지 알 수 없다. 표현: 숫자·문자 격자 + 열 단위 강조(§6 DataFrame 결과). `grain`(user_id·as_of) → `timing`(orders_30d·amount_30d) → `leak`(lifetime_orders 주황). `leak` 상태의 열은 6절 AI 제안의 두 번째 결함과 같은 열이다.
4. **`pipeline-order-states`** (6절, 2상태) — 난점: "코드는 맞는데 순서가 틀렸다"는 지적이 글로는 안 잡힌다. 표현: 박스-화살표 대비(§6). `wrong`(전체 평균 대치 → 분리) vs `right`(분리 → 학습셋에서 fit → 검증셋에 apply). 스펙이 지정한 "잘못된 순서 vs 올바른 순서 대비"에 해당한다.

**viz 0개 절과 사유**
- 2절 profiling-source-data — 프로파일링 결과 자체가 code 블록의 실측 출력으로 나오고, 그 다섯 줄이 곧 시각자료 역할을 한다. §6 표현 매핑에서 이 절에 해당하는 난점(구조·흐름·비교)이 따로 없다.
- 4절 validation-checklist — 내용이 항목 목록과 fail/warn 판단이라 도식화하면 라벨만 든 빈 상자가 된다. 검증 배치 지점은 3절 `pipeline-stages-states`의 `VALIDATE` 상자를 본문에서 참조하는 것으로 해결했다(같은 그림을 두 번 만들지 않았다).

디자인: 전 프레임 vizstyle 팔레트 상수(DESIGN.md), 프레임 내 한글 0, 각진 Rectangle, 다중 상태 고정 캔버스 1280×720(`bbox_inches` 미사용). 고정폭 값은 DejaVu Sans Mono, 라벨은 DejaVu Sans. 헬퍼 `src/textframe.py`는 4장 것을 그대로 복사해 왔다(레슨 전용 사본 — 4장 디렉토리를 참조하지 않아 각 레슨이 독립 렌더 가능).
렌더한 11프레임 전부를 Read로 열어 자가 검수했다: 한글 유입 0, 잘림·치우침 없음, 상태 간 캔버스 크기 동일, 본문 수치와 결속 확인.

`scripts/sync-viz-assets.py`는 담당 디렉토리 밖 산출물을 건드리므로 실행하지 않았다(스펙 §6 — 리더 일괄).

### code 블록 static_output 검증

code 블록 2개를 **순서대로 이어붙여 한 스크립트로** 실행해 대조했다(3절 블록이 2절의 `events`를 이어받는 구조라 개별 실행으로는 검증되지 않는다). 결과 **2/2 PASS**.

```
[PASS] profiling-source-data / 프로파일 5항목 (pandas)
[PASS] staging-the-cleanup   / 단계 장부 (pandas)
```

- 실행 환경: `tools/viz/.venv/bin/python` — Python 3.13.3, pandas 3.0.3.
- 난수 없음, 외부 파일·네트워크 없음, 데이터는 코드 안에서 만든 10행 예제.
- 버전 의존 항목: 두 번째 블록의 정렬은 `DataFrame.to_string(index=False)` 출력 형식에 의존한다(열 폭이 값 길이로 결정됨). pandas 메이저 버전이 올라 정렬 규칙이 바뀌면 재검증이 필요하다. `to_dict()` 출력의 키 순서는 삽입 순서라 안정적이다.
- traceback을 다루지 않는 장이라 경로 일반화(스펙 §8-1) 적용 대상이 없었다.

### 판단이 필요했던 지점

1. **code 블록 2개의 연속성.** 3절 장부 블록이 2절 `events`를 이어받게 했다(첫 줄에 주석으로 명시). 각 블록을 자기완결로 만들면 12줄짜리 DataFrame 생성이 두 번 반복돼 "한 블록 = 한 개념, 15줄 내외"(§3)를 깨뜨린다. 대신 검증은 이어붙여 실행으로 했다. 개념 본문에는 노트북 연속성 규칙(§7)이 명시돼 있지 않으므로, **개념 본문 code 블록도 같은 절 흐름 안에서는 상태를 이어받아도 되는지** 표준에 한 줄 정하면 좋겠다.
2. **4절에 code 0개를 의도적으로 선택.** 검증 절이라 `assert` 예제가 자연스럽지만, 4장 5절이 이미 assert 통과/실패 code 블록 2개를 갖고 있다. 트랙 표준 §8의 중복 반려 기준(수학 트랙 중복과 같은 계보)을 적용해 코드를 넣지 않고 "요청 → 받은 코드를 실패 데이터로 되돌려 보기"라는 판단 층위로 올렸다.
3. **6절 의도적 결함의 정체 노출 방식.** AI 제안 6단계에 결함 3개(순서·시점 없는 집계·행 수 미확인)를 심었다. 트랙 표준 §5에 따라 ① 제안 직전 블록에서 "결함 세 가지를 일부러 넣었다"고 예고하고, ② `pipeline-order-states` 해설에서 결함 1을, ③ 이어지는 산문에서 결함 2·3을 각각 이름과 함께 해소했다. 학습자가 이 6단계를 정답으로 기억할 여지는 없다고 판단한다.
4. **소제목 수.** 6절은 마무리 포함 6개(`재확인 나선` `리뷰 요청` `AI가 제안한 파이프라인` `리뷰의 다섯 걸음` `개선 방향` `마무리`)로 다른 절과 맞췄다. 초안에서 결함 2·3을 별도 소제목으로 뺐다가, 결함 1(visual)과 같은 장면이라 판단해 하나로 합쳤다.
5. **한 줄 정리 배치.** 스펙의 "종합 섹션은 0~1개"를 6절에만 적용해 0개로 두고, 1·2·4절 2개, 3·5절 3개(소제목 4개 이상 절 허용, §3)로 뒀다. 6절은 마무리 단락이 트랙 전체를 닫는 역할이라 정리 콜아웃이 오히려 무게를 분산시킨다고 판단했다.
6. **`### 흔한 오해`는 5개 절에만.** 6절은 종합·마무리 성격이라 생략하고 "개선 방향을 정합니다"로 닫았다(4장에서 6절을 같은 방식으로 처리한 선례를 따랐다).
7. **`framework` 값.** 두 code 블록 모두 pandas를 쓰므로 `"pandas"`로 명시했다(스펙 §8-4 — 스택 enum에 있는 라이브러리면 그 값). 4장의 `"python"`과 다른 것은 규칙대로다.
8. **5절 `lifetime_orders`와 6절 결함 2의 동일성은 의도적**이다. 5절에서 "이 열은 빠지거나 다시 계산되어야 한다"고 결론을 내고, 6절에서 AI가 정확히 그 열을 만들어 오는 장면을 배치했다. 검수 시 중복으로 보이지 않도록 6절 서술은 재설명 없이 "5절 그림에서 주황으로 켜졌던 그 열"로만 지시한다.
9. **미해결 — 문항 저작.** 트랙 표준 §7이 이 장의 판단 훈련을 assessment(`code_reading`·`ai_code_verification`·`pipeline_judgment`) 소관으로 넘겨 두었는데, 이번 범위(개념 본문)에는 포함되지 않았다. 6절의 결함 3종과 5절의 세 조건은 문항 소재로 그대로 쓸 수 있으므로, 문항 저작 착수 시 이 절들을 우선 참조하면 된다.

### 재현 커맨드

```bash
# concept.json 생성(저작 소스: scratchpad/build_ch10.py)
python3 <scratchpad>/build_ch10.py

# static_output 검증(code 블록 이어붙여 실행) + viz 참조·프레임 실재 검사
python3 <scratchpad>/verify_ch10.py

# 시각자료 렌더
cd _workspace/content/programming/ai-data-pipeline/visualizations/src
/Users/hobongs/Desktop/SsenbAI/tools/viz/.venv/bin/python label-window-states.py
/Users/hobongs/Desktop/SsenbAI/tools/viz/.venv/bin/python pipeline-stages-states.py
/Users/hobongs/Desktop/SsenbAI/tools/viz/.venv/bin/python feature-table-grid-states.py
/Users/hobongs/Desktop/SsenbAI/tools/viz/.venv/bin/python pipeline-order-states.py
```

---

## 2026-07-20 v2 전면 재저작 (새 학습자료 이관)

새 학습자료 `10_통합_AI_assisted_데이터_파이프라인/10.1~10.6.md`로 **concept.json 전면 교체 + notebook.json 신규 저작**. 이관 표준은 리더 배포 스펙(prog-v2-spec.md), §10 파일럿 학습 사항 우선 적용.

### 구조 변화 — 개념 전용 → 개념+실습

기존 v1은 트랙 표준 §7에서 "개념 전용(리뷰형)"으로 분류돼 `notebook.json`이 없었다. 새 자료는 **전 절에 `## 코드로 이해하기`가 있고 python 블록이 22개**라 노트북을 새로 만들었다. 트랙 표준 §7의 장별 유형표(10장 = 개념 전용)는 이 자료로 무효화됐다(스펙 §1-1).

데이터셋도 전면 교체됐다. v1은 가상의 `user_id`/`as_of 2026-03-01`/`orders_30d` 예제였고, v2는 **UCI Online Retail II 실제 8행 스냅샷**(customer 13085·16321·12682, as_of 2009-12-01 10:00)이다. 이 교체 때문에 기존 viz 4종은 전부 재사용 불가 판정(아래 참조).

### 절별 이관 결과

| 절 | section_id | concept 블록 / 소제목 / visual | 노트북 셀 (code·markdown) |
|---|---|---:|---:|
| 10.1 문제 정의 | `problem-to-data-task` | 27 / 4 / 1 | 7 (3·4) |
| 10.2 원천 프로파일 | `profiling-source-data` | 26 / 5 / 1 | 7 (3·4) |
| 10.3 정제 단계화 | `staging-the-cleanup` | 27 / 5 / 1 | 9 (4·5) |
| 10.4 검증 체크리스트 | `validation-checklist` | 22 / 4 / 1 | 7 (3·4) |
| 10.5 피처 테이블 | `feature-table-criteria` | 30 / 5 / 1 | 9 (4·5) |
| 10.6 AI 파이프라인 리뷰 | `reviewing-ai-pipeline` | 25 / 5 / 1 | 10 (5·5) |
| **합계** | | **157 / 28 / 6** | **49 (22·27)** |

- 섹션 id·순서는 `curriculum.json` programming 트랙 `sub_topics[].section_id` 그대로(변경 없음).
- 전 절 훅 3라벨을 `<span data-color="emphasis">` + em dash 형식으로 변환. md의 `**라벨**:` 콜론 형식은 우리 표준으로 치환하고 문장은 md 그대로.
- 마크다운 표 15개를 **표 그대로 유지**(remark-gfm 렌더, 스펙 §2). 목록으로 풀어쓰지 않았다.
- `> **한 줄 정리**`는 md가 절마다 정확히 1개씩 두고 있어 6절 모두 그대로 옮겼다. 추가·삭제 없음(§10-4: md에 없으면 만들지 않고, 있으면 md 표현을 존중).
- 개념 파트의 ```diff 블록 6개는 실행 대상이 아니라 좌측 text 블록의 fenced code로 유지(트랙 표준 §4 — 환경/비실행 출력은 code 블록 금지).
- 개념 파트 code 블록 **0개**. 흐름 코드는 전부 우측 노트북 소유(트랙 표준 §3 좌우 역할 분리) — 좌·우 코드 중복 없음.
- `### 데이터 출처와 라이선스`와 `> **이 절의 결론**`은 각 절 노트북의 마지막 markdown 셀(`nb-sN-outro`)로 이동(스펙 §2).

### 노트북 — 연속성과 변형

- **`full_solution` 22개를 절 순서대로 이어붙이면 그대로 실행되는 단일 스크립트**다. 각 절이 자기 첫 셀에서 `import pandas as pd` + 입력 표를 다시 만드는 구조(md 원문 유지)라 중간 진입에도 안전하고, 재할당이라 연속 실행도 깨지지 않는다.
- 출력 없는 셀 4개(`nb-s3-funcs`·`nb-s4-build`·`nb-s5-build`·`nb-s6-build`)는 `static_output: ""`(§10-3). 억지 print를 넣지 않았다.
- `intentional_error`는 전 셀 `false`. 10.4의 실패 경로 셀(`nb-s4-broken`)은 `try/except`로 잡아 `caught: duplicate line_id: [1]`을 **정상 stdout**으로 찍으므로 트레이스백으로 끝나지 않는다 — 트랙 표준 §7의 판단 기준("static_output이 에러로 끝나는가")에 따라 `false`가 맞다. 검증 스크립트가 이 정합을 자동 확인한다.
- 변형: 22셀 × 3변형 = 66. easy 슬롯 2 / medium 슬롯 4 + 오답 4 / hard 슬롯 1(전체) + 논리 블록 3~6개. hints는 easy=슬롯 수(2), medium=1, hard=없음. `reveal_on_complete`는 easy=false, medium/hard=true.
- 블록 정합은 **생성 시점에 강제**했다 — 인라인 모드는 `blocks == [s.answer for s in slots]`, hard는 `"".join(blocks) == full_solution`. 슬롯 앵커는 `full_solution.count(answer) == 1`과 등장 순서를 빌드 스크립트가 검사해 위반 시 빌드가 실패한다.
- distractor 소재는 이 장의 실제 오개념에서 뽑았다: `Invoice`를 숫자로 바꿔 `C` 소실, 결측 고객을 0으로 대치, `Quantity < 0`을 취소 판정으로 사용, `lt`/`le` 경계 혼동, LEFT→INNER JOIN 뒤바꿈, 라벨 `max`→`count`/`size`, 얕은 복사(`before = transactions`), `spend`를 `Price` 합으로 계산.
- 초안에서 `nb-s3-split`·`nb-s6-fix`의 medium distractor로 `& known["is_cancel"]` / `& ~clean_events["is_cancel"]`을 넣었다가 **그 문자열이 같은 셀의 다른 슬롯 정답과 동일**해 빌드가 반려했다. 취소 판정을 수량 부호로 바꾸는 오답(`& known["Quantity"].lt(0)`)으로 교체 — 오히려 10.1·10.2가 반복해 경고하는 오개념이라 변별력이 올라갔다.

### static_output 실측 검증

22셀을 **한 네임스페이스에 순서대로 exec**하고 셀별 stdout을 캡처해 대조했다. 결과 **22/22 일치**.

- 실행 환경: `tools/viz/.venv/bin/python` — Python 3.13.3 / pandas 3.0.3.
- **md의 ```text 18개 전부가 실측과 문자 단위로 동일**했다. md와 달라진 출력은 **없다** — 이번 장은 §10-6(pandas 3.x 실측 차이로 본문 보정)에 해당하는 지점이 없었다. dtype 표기를 출력하는 셀이 없고(`10.3`의 dtype 검사도 `dtype.kind == "M"`·`str(...) == "Int64"`로 판별해 출력하지 않는다), 시간은 전부 `Timestamp` 문자열로 찍혀 `[us]` 표기가 노출되지 않는다.
- 검증 시 `warnings.simplefilter("error")`로 실행해 **조용한 경고 0건**을 확인했다(pandas 3.x FutureWarning·SettingWithCopy 없음). md 코드가 이미 `.copy()`·`validate="one_to_one"`·`Int64`를 쓰고 있어 그대로 통과했다.
- 난수 없음, 외부 파일·네트워크 없음(데이터는 코드 안에서 생성). traceback을 출력하는 셀이 없어 경로 일반화(스펙 §3-2) 적용 대상이 없었다.
- 자료에 없는 파일을 읽는 코드가 없어 **소스 파일 생성 셀 신설(§10-2)도 필요 없었다.**

### 시각자료 — 기존 4종 재사용 판정: 전부 불가

기존 `label-window-states`·`pipeline-stages-states`·`feature-table-grid-states`·`pipeline-order-states`의 11프레임을 전부 Read로 열어 확인했다. 모두 **v1의 폐기 데이터 기반**이라 재사용 불가(§10-5):

- `label-window-states` — `as-of 2026-03-01`, 90일/30일 창. 새 자료는 `2009-12-01 10:00`, 3시간/1시간 창.
- `pipeline-stages-states` — `10 rows → 7 rows → 5 rows` 장부. 새 자료는 `8 → 8 → 6 → 4+2`.
- `feature-table-grid-states` — `user_id`·`orders_30d`·`lifetime_orders` 열. 새 자료는 `customer_id`·`spend_3h`·`cancel_next_1h`.
- `pipeline-order-states` — 평균 대치 순서 소재. 새 자료 10.6의 결함은 대치 순서가 아니라 **시간 필터 없는 전체 집계(누수)**로 바뀌었다.

미참조가 된 옛 엔트리 4개는 `index.json`에 그대로 남겼다(스펙 §4 — 삭제 금지, 자동 미노출). 신규 6종을 배열 앞에 두었다.

**신규 6종 — 난점 → 표현 → 상태** (전부 신규 렌더, 총 16프레임)

1. **`contract-windows-states`** (10.1, 3상태) — 난점: 기준 시점·두 창·한 행의 단위가 문장으로만 있으면 무엇이 입력이고 정답인지 안 잡힌다. 표현: 시간축 다이어그램 + 행 접힘 격자. `windows`(as_of 세로선과 두 창) → `events`(8줄이 실제로 어느 창에 떨어지나 — `C489449` 10:33은 주황 창에만) → `grain`(3고객 = 3행, 거래 없는 12682도 남음).
2. **`profile-lens-states`** (10.2, 3상태) — 난점: 프로파일링이 `describe()` 한 번으로 오해되고, 숫자가 어떤 결정으로 이어지는지 안 보인다. 표현: 8행 격자 + 열/셀 강조 + 결정 칩. `table`(손대지 않은 원천) → `lenses`(다섯 관측값) → `decisions`(관측값이 정제 결정으로).
3. **`cleanup-branch-states`** (10.3, 3상태) — 난점: "정제 후 6행"이라는 결과만으로는 어디서 무엇이 빠졌는지 모른다. 표현: 박스-화살표. `typed`(8→8) → `known`(8→6, `line_id 7,8` 보류 상자) → `branch`(6→4+2, `Price > 0` 게이트는 피처 갈래에만).
4. **`validation-gates-states`** (10.4, 2상태) — 난점: 검증 항목이 목록으로만 읽히면 어느 흐름 위에 서 있고 실패하면 무엇이 멈추는지 안 보인다. 표현: 흐름선 위 게이트. `pass`(여섯 게이트가 실제 관측값 `6/6 unique`·`{13085,16321}`·`min Price=2.10`·`max 07:45`·`10:33`·`overlap empty`를 달고 통과) → `fail`(중복 키에서 첫 게이트 정지, 이후 `not reached`).
5. **`feature-assembly-states`** (10.5, 3상태) — 난점: "왼쪽 조인 뒤 0으로 채운다"의 0이 무엇인지, 거래 없는 고객이 왜 남는지. 표현: 격자 + 접힘/조인 전환. `inputs`(세 입력) → `folded`(고객별 한 행으로 접힘, 취소 2줄 → 라벨 1) → `joined`(3행 + 회색 정의된 0).
6. **`leakage-path-states`** (10.6, 2상태) — 난점: AI 제안이 정상 실행되고 행 수도 맞아 결함이 코드에서 안 보인다. 결함은 문법이 아니라 **경로**에 있다. 표현: 데이터 흐름 대비. `contaminated`(`GROUP ALL`에서 `line_id 5,6`이 `spend_all=-45.3`과 `label=1`로 동시 복제) → `separated`(as_of로 갈라 교차 소멸, `spend_3h`만 `0.0`으로 바뀌고 라벨 1 유지).

**디자인·검수**: 전 프레임 `tools/viz/DESIGN.md` 팔레트 상수 + `textframe.py` 헬퍼, 프레임 내 한글 0(ASCII·숫자만), 각진 Rectangle, 다중 상태 고정 캔버스 1280×720(`bbox_inches` 미사용). 16프레임 전부를 Read로 열어 자가 검수했고, 초기 렌더에서 발견한 **겹침·잘림 7건을 수정 후 재렌더**했다(라벨이 밴드 밖으로 넘침, 마커가 프레임 우측 절단, 화살표가 표를 관통, 캡션이 제목과 충돌, 게이트 라벨 상호 겹침, 집계 박스가 원본 표 위에 얹힘, 오염 경로 점선이 `GROUP ALL` 박스 관통). 마지막 것은 직선 대신 박스를 우회하는 꺾은선으로 바꿨다.

**판단 지점 — 정지 색**: md 메모는 실패 게이트/오염 경로를 "빨간색"으로 지정했으나 `DESIGN.md` 팔레트에 적색이 없다. 팔레트를 정본으로 보고 **ORANGE(대비강조)로 렌더**했으며 각 `.py` 상단 docstring에 사유를 남겼다. 이 트랙에서 ORANGE는 이미 "라벨/미래/경고" 축으로 일관되게 쓰이므로 의미 충돌은 없다고 판단한다.

### 검증 (스펙 §7 전항목)

`verify_ch10.py`로 **1303개 어서션 전부 통과**.

| 항목 | 결과 |
|---|---|
| JSON 유효성 (concept·notebook·lesson·viz index) | PASS |
| 섹션 id·순서·개수 == `curriculum.json` | PASS (6/6) |
| 훅 3라벨 전 절 존재 / 학습목표·스스로 확인하기 0 / citations 0 | PASS |
| 블록 정합 — 인라인 모드 `blocks == slot answers` | PASS (44변형) |
| 블록 정합 — hard `"".join(blocks) == full_solution`, 블록 ≥2·최소 1행 | PASS (22변형) |
| 슬롯 앵커 유일성 + 코드 등장 순서 | PASS (132슬롯) |
| distractor 수 == 정답 수, 정답과 불일치 (medium만) | PASS (88오답) |
| hints·reveal_on_complete 관례 | PASS |
| 연속 실행 static_output 대조 | PASS (22/22) |
| `full_solution` == 실제 실행 코드 | PASS (22/22) |
| `intentional_error` == 출력이 에러로 끝나는지 | PASS (22/22) |
| `binds_cells` 합집합 == 전 셀(누락·중복 0), 순서 일치 | PASS (49셀) |
| viz 참조 실재·프레임 파일 실재·bound_section 정합·1 viz = 1 visual 블록 | PASS (6종 16프레임) |
| 스택 enum (`tensorflow` 미사용) | PASS (전 셀 `pandas`) |
| manifest 4키·`status: in_review` | PASS |

### 판단이 필요했던 지점

1. **스택 전 셀 `pandas`.** 스펙 §3-1은 10장을 "`pandas`(순수 파이썬만 쓰면 `python`)"로 지정했다. 22셀을 훑어본 결과 **순수 파이썬만 쓰는 셀이 하나도 없었다** — 가장 얇은 `nb-s3-funcs`도 `pd.to_datetime`·`astype("Int64")`를 쓰고, `nb-s6-verify` 같은 assert 셀도 `pd.Timedelta`와 DataFrame 접근이 학습 대상이다. 따라서 22셀 전부 `pandas`로 통일했다.
2. **`nb-s6-build`와 `nb-s6-proposal`이 markdown 접착 셀 없이 연속.** md에서 두 python 블록이 붙어 있고 사이에 산문이 없다. 트랙 표준 §7은 "장면이 바뀌는 지점"에 접착 셀을 요구하지만, 이 둘은 같은 장면(입력 준비 → 그 입력으로 제안 실행)이고 §8 창작 금지가 우선이라 문장을 지어내지 않았다. 대신 `nb-s6-intro`의 md 산문이 두 셀을 함께 예고한다.
3. **10.4 실패 경로 셀의 `intentional_error: false`.** "일부러 망가뜨린 입력"이라 `true`로 보일 수 있으나 렌더러(`classifyOutput`)의 기준은 출력이 에러 스타일이어야 하는지다. 이 셀은 예외를 잡아 정상 stdout으로 찍으므로 `false`가 맞다. 대신 md의 해설이 "검증 코드도 코드이므로 실패 메시지까지 확인한다"는 학습 의도를 온전히 전한다.
4. **AI 제안의 의도적 결함(10.6) 해소 확인.** 제안 파이프라인은 실행되고 3행을 만들지만 미래 취소를 피처에 섞는다. 트랙 표준 §5는 의도적 오류의 정체 명시를 요구하는데, 새 자료가 이미 ① 제안 직후 산문에서 `-45.30`의 출처를 지목하고 ② 리뷰 표에서 세 항목을 `문제 있음`으로 판정하며 ③ `nb-s6-review` 셀이 `future line_ids=[5, 6]`을 실제 값으로 찍고 ④ `nb-s6-fix`가 수정 전후를 한 표에서 대조한다. **학습자가 제안 코드를 정답으로 기억한 채 떠날 여지는 없다.** 별도 경고 문장을 신설하지 않았다.
5. **좌측 개념 code 블록 0개.** v1은 개념 전용이라 좌측에 code 2개를 뒀지만, v2는 우측 노트북이 생겼으므로 트랙 표준 §3의 좌우 역할 분리를 적용해 좌측 code를 전부 제거했다. 좌측은 계약·판단 기준·diff, 우측은 연속 실행 코드다.
6. **`### 흔한 오해`/`### 마무리` 없음.** 새 자료의 6절 어디에도 그 소제목이 없다. §8 창작 금지에 따라 신설하지 않았고, 각 절은 md대로 AI 요청 소제목이나 diff 해설로 닫힌다.
7. **미해결 — 문항 저작.** 이 장의 판단 훈련(10.6 다섯 리뷰 질문, 10.5 세 조건, 10.2의 "음수 ≠ 취소")은 `assessment.v1`의 `pipeline_judgment`·`ai_code_verification`·`data_eval_judgment` 소재로 그대로 쓸 수 있으나 이번 범위 밖이다. 문항 착수 시 10.2·10.5·10.6을 우선 참조하면 된다.

### 재현 커맨드

```bash
V=/Users/hobongs/Desktop/SsenbAI/tools/viz/.venv/bin/python
S=<scratchpad>/ch10

# 1) 22개 code 셀 연속 실행 → 셀별 stdout 캡처
$V $S/run_cells.py

# 2) notebook.json 생성(블록 정합·앵커 유일성 강제)
python3 $S/build_nb.py

# 3) concept.json 생성
python3 $S/build_concept.py

# 4) visualizations/index.json + lesson.json manifest 갱신
python3 $S/build_viz_index.py

# 5) 시각자료 렌더
cd _workspace/content/programming/ai-data-pipeline/visualizations/src
for f in contract-windows-states profile-lens-states cleanup-branch-states \
         validation-gates-states feature-assembly-states leakage-path-states; do
  $V $f.py
done

# 6) 스펙 §7 전항목 검증
$V $S/verify_ch10.py
```

`scripts/sync-viz-assets.py`는 담당 디렉토리 밖 산출물을 건드리므로 실행하지 않았다(스펙 §8 — 미러·시드는 리더 일괄).

---

## 10.6 reviewing-ai-pipeline — v2 정리 델타 이관 (담당 D, 2026-07-21)

델타 스펙(정리 판정): 하네스 구조 제거 후 최소 diff 리뷰와 한 문장의 과목 연결 표지만 남긴 현재 md에 맞춰 재대조.

- **concept.json**: reviewing-ai-pipeline `body.flow`(25블록)는 현재 md 개념 파트와 블록 단위로 일치. 훅·정상처럼 보이는 이유·다섯 질문 표·영향 먼저(`한 줄 정리` 포함)·리뷰 요청·수정 diff 블록까지 동일. flow 무변경, `binds_cells`만 갱신.
- **notebook.json 셀 수: 10 → 11**(markdown 6→7, code 4→4, 변형 무변경). 현재 md에 있으나 기존 노트북에 **누락됐던** `### 앞 장의 계약과 검증을 묶어 최종 리뷰를 요청합니다`(9장 경계+10.1~10.5 대조, AI 최종 리뷰 요청 인용, "정적 검산에서 기대할 핵심 diff…", 과목 연결 표지) 섹션을 markdown 셀 `nb-s6-md-request`로 신설해 `nb-s6-review`와 `nb-s6-md-fix` 사이에 배치(grep 0건 → 통째 누락 확인).
- 요청 인용은 md 그대로 라벨 없는 `> ` 블록쿼트로 실었다(10.6 concept의 리뷰 요청 블록과 동일 관례 — 9.6의 `**[요청]**` 라벨은 그 절의 기존 선택이라 미적용).
- **viz 판단(재사용)**: `leakage-path-states`(states contaminated/separated) — 현재 md `> [시각자료 예정 | 2D 오염 경로 도식]` 메모(clean_events 6→GROUP ALL, line_id 5·6이 spend_all=-45.3·label=1 동시 복제, as_of=10:00 분리)와 일치. contaminated.webp Read 자가검수: 수치·경로 결속, 한글 없음, 잘림 없음 → 재사용. visual body_md는 §4.4 준수. bound_section=reviewing-ai-pipeline.
- **static_output 실측(연속 실행)**: 10.1~10.6 전 code 셀 연속 실행(0 mismatch/22셀). 10.6은 `nb-s6-build`에서 pandas·customers·clean_events·as_of를 자체 재구성하는 자기완결 구획 — 실측 일치, md ```text와 차이 없음(`spend_all` -45.3, review 표 FAIL 행, 수정 후 16321 0.0/라벨1 유지 등).
- **검증 ①~⑥**: 전부 PASS.
- **판단 지점**: 최종 리뷰 요청 섹션은 헤딩+산문+인용+마무리 산문을 §10-1에 따라 한 markdown 셀로 묶었다(요청과 그 앞뒤 안내가 한 논리 단위).

---

## 2026-07-21 v3 전면 재이관 (새 md 정본 — 담당 ch10)

v3 스펙(prog-v3-spec.md) + 기반 v2 스펙으로 `concept.json`·`notebook.json`을 **새 md(10.1~10.6) 기준으로 전면 재저작**. 사용자가 md를 다시 재작성(2026-07-21 저녁)하면서 v2 대비 **개념 파트가 더 짧아지고 재편**됐다 — 특히 10.6은 v2에서 좌측 개념에 있던 다섯 질문 표·영향 표·리뷰 요청·수정 diff가 **우측 노트북 코드 셀의 출력**으로 이동했다. 그래서 기존 v2 산출물은 형식 레퍼런스로만 쓰고 좌·우 모두 새로 만들었다.

### 재현 커맨드

```bash
V=/Users/hobongs/Desktop/SsenbAI/tools/viz/.venv/bin/python
S=/private/tmp/.../scratchpad
$V $S/mybuild_ch10_v3.py     # 25 code 셀을 단일 공유 네임스페이스로 순서 실행→static_output 캡처 + 블록 정합 강제 + concept/notebook 기록
$V $S/myverify_ch10_v3.py    # §7 전 항목 검증(0 FAIL)
```

빌드 스크립트는 각 셀 `full_solution`(md 코드 그대로)을 **하나의 네임스페이스에 절 순서대로 exec**하면서 `redirect_stdout`으로 셀별 출력을 캡처해 `static_output`으로 넣는다 — 손으로 공백을 옮기지 않아 **정의상(correct-by-construction) 연속 실행 실측과 문자 단위로 일치**한다. 블록 분해는 `ast`로 최상위 문(statement) 단위(인자 리스트를 쪼개지 않음), 슬롯 앵커 유일성·distractor 수·concat 불변식은 `nbbuild`가 빌드 시 강제한다.

### 절별 이관 결과

| 절 | section_id | concept 블록/소제목/visual | 노트북 셀(code·markdown)·변형 |
|---|---|---|---|
| 10.1 | `problem-to-data-task` | 13 / 3 / 1 | 7 (3·4) · 9변형 |
| 10.2 | `profiling-source-data` | 7 / 1 / 1 | 7 (3·4) · 9변형 |
| 10.3 | `staging-the-cleanup` | 6 / 1 / 1 | 9 (4·5) · 12변형 |
| 10.4 | `validation-checklist` | 9 / 2 / 1 | 15 (7·8) · 21변형 |
| 10.5 | `feature-table-criteria` | 10 / 2 / 1 | 9 (4·5) · 12변형 |
| 10.6 | `reviewing-ai-pipeline` | 11 / 2 / 1 | 9 (4·5) · 12변형 |
| **합계** | | **56 / 11 / 6** | **56 (25·31) · 75변형** |

- 섹션 id·순서·title은 `curriculum.json`(=sub_topics)와 완전 일치(검증 통과). 소제목 수는 새 md가 절마다 2~3개로 줄어 그대로 반영.
- 훅: **새 md는 각 절 상단에 `> **TL;DR**:` 한 줄만 있고 `왜 배우나요`/`AI 어디에`가 없다.** 그러나 v3 스펙·플랫폼 표준(math-track §2b, 검수 반려 기준)이 **3라벨 훅을 필수**로 요구하고 v3 검증 게이트가 "hook 3 labels"를 확인한다. 판단: TL;DR 문장은 **md 그대로** 옮기고, `왜 배우나요`/`AI 어디에`는 **그 절 md 개념 파트 안의 근거로만 한 문장씩 도출**했다(새 사실 창작 아님 — 예: 10.1의 "막는 실패" 칼럼과 도입 문단, 10.6의 "정상 실행되지만 라벨을 미리 본다"에서 도출). 우리 형식 `<span data-color="emphasis">…</span> — {문장}`으로 변환.
- 개념 좌측 code 블록 0개(우측 노트북 소유), diff/표는 text 블록으로 유지(remark-gfm). `body.katex` 전 절 false, `citations` 없음, 학습목표·스스로 확인하기 없음.
- 새 md 개념 파트에는 v2에 있던 **AI 요청 대화 예시가 없다** — 창작 금지(§8)에 따라 신설하지 않았다. `> [시각자료 예정]` 메모는 visual 블록으로 치환하고 텍스트는 제거.
- `> **이 절의 결론**`·`### 데이터 출처와 라이선스`는 각 절 노트북 마지막 markdown 셀(`nb-sN-outro`)로, md 그대로 이관.
- 10.6의 `이 승인 절차의 자동 반복은 LLM·Agent Core에서 다룹니다.` 한 문장은 `nb-s6-outro`에 유지(허용된 과목 경계 표지, 확장 없음).

### 노트북 — 연속성·변형·출력 없는 셀

- **25개 code 셀을 절 순서로 이어붙이면 그대로 실행되는 단일 스크립트**다(장 전체 공유 네임스페이스 — 10.1이 `customers/raw_transactions/events/as_of/ledger`를 한 번만 만들고 10.2~10.6이 이어받음, v2-spec §7·track §4). 실측 검증도 이 연속 실행으로 했다.
- **출력 없는 함수 정의 셀 2개** `nb-s3-funcs`(confirm_types/link_registered_customers/split_feature_and_label)·`nb-s4-funcs`(validate_keys/validate_windows/validate_lineage)는 `static_output: ""`(파일럿 규칙 3 — 억지 print 없음). 여전히 code 셀·3변형을 가진다.
- **`intentional_error`는 25셀 전부 false.** 10.4의 의도적 실패 셀 4개(`nb-s4-fail1/2/3/3b`)는 `try/except`로 `AssertionError`를 잡아 `duplicate line_id: [1]`, `future feature line_id: [5]`, `future feature line_id: [7]`, `feature price must be >0: line_id=[7]`를 **정상 stdout**으로 찍는다 — traceback으로 끝나지 않으므로 `false`가 맞다(트랙 §7 판단 기준). 어떤 셀도 raw traceback으로 끝나지 않음(검증 확인).
- 변형: easy=1슬롯(오답 없음·주석 힌트)/medium=2슬롯(+오답 2·힌트 1)/hard=전체 1슬롯(논리 블록 분해). hints easy=슬롯수·medium=1·hard=0, reveal easy=false·나머지 true. `nb-s3-ledger`는 한 줄짜리 print 셀이라 논리 블록 1개(단일 statement — 인자 분할 불가)로 easy/medium 슬롯도 그 1블록이다(경계 셀, 의도된 것).
- distractor 소재는 이 장의 실제 오개념: 음수 수량을 취소로(`Quantity.lt(0)`), `sha256→md5`, `sum→mean/count`, `how="left"→"inner"`(12682 소실), `.copy()` 누락(별칭), `gt(0)→ge(0)`(0원 포함), `ge(as_of)→gt(as_of)`(경계 누수), `link_registered_customers` 인자 순서 뒤바꿈, 라벨 `max→count`, diff 부호 반전, `except AssertionError→ValueError`(실패 미포착), `startswith("PASS")→== "PASS"`. distractor는 정답 블록을 토큰 치환해 만들어 모양이 평행하고 정답과 반드시 다르다(검증 확인).

### static_output 실측 — md와 차이 없음

- 25 code 셀을 단일 네임스페이스로 연속 실행한 캡처가 `static_output`과 **25/25 일치**(정의상 일치). 이를 리더가 사전 검증한 `ch10_out.txt`(및 md ```text)와 대조 → sep 마커 제거 후 **73줄 문자 단위 완전 일치**.
- **md ```text와 달라진 출력은 없다.** dtype/`[us]` 표기를 찍는 셀이 없고(시간은 `Timestamp` 문자열), pandas 3.x 버전 의존 보정(§10-6) 대상 없음. traceback 경로 일반화(§3-2) 대상 없음(정상 문자열만).
- 환경: `tools/viz/.venv/bin/python` — Python 3.13.3 / numpy 2.5.1 / pandas 3.0.3. 난수·외부 파일·네트워크 없음.
- 수정내용.md '검증 기록' 재검산: 8행/유일 8, 해시 `eb86cf886cfe`, 수량합 -270, 총액 300.9, 결측 2/음수 4/취소 2/0원 2/중복 0, 8=6+2·6=4+2, 피처{1,2,3,4}·라벨{5,6}, 조인 3→3, 13085 지출 346.2, 16321 지출 0.0·라벨 1, `-45.3→0.0` diff 45.3, 다른 두 고객 diff 0.0 — **전부 실측과 일치, 어긋난 결속 없음.**

### 시각자료 — 6종 전부 재사용(재렌더 없음)

리더 판정대로 기존 retail 기반 frames 6종을 그대로 재사용했다. 각 절 새 md `[시각자료 예정]` 메모의 수치·상태가 기존 프레임(리더가 실물 확인)과 일치함을 대조: 10.1 contract-windows(windows/events/grain), 10.2 profile-lens(table/lenses/decisions), 10.3 cleanup-branch(typed/known/branch, 8→8→6→4+2), 10.4 validation-gates(pass/fail, 관측값·중복[1]), 10.5 feature-assembly(inputs/folded/joined, 346.2·라벨1·정의된 0), 10.6 leakage-path(contaminated/separated, 5·6→spend_all=-45.3&label=1). visual `body_md`는 §4.4 상태별 문단 분리 유지(기존 검수본 재사용). `visualizations/index.json`·`lesson.json`은 **무변경**(bound_section 이미 정합, 검증 통과). 미참조 구형 엔트리 4종(label-window/pipeline-stages/feature-table-grid/pipeline-order)은 그대로 보존(자동 미노출).

### §7 검증 — 전 항목 PASS(0 FAIL)

JSON 유효성 4파일 / 섹션 id·순서·개수·title == curriculum(6/6) / 훅 3라벨 6절·학습목표·스스로 확인하기·citations 0 / 블록 정합(인라인 blocks==answers·앵커 유일·코드 순서·hard 1슬롯 전체·blocks concat==full·distractor medium만 동수·정답과 상이·hints easy=슬롯수·medium=1·hard=0·reveal easy=false else true) 25셀 75변형 / 연속 실행 static_output 25/25 일치 + 그라운드트루스 값 대조 / binds 합집합==전 셀·중복 0·순서 부분수열·절별 prefix / viz 6종 참조·bound_section·16프레임 실재 / 스택 enum(전 셀 pandas) / lesson status in_review·manifest 4키.

### 판단 지점

1. **3라벨 훅 도출**(위 상술) — 새 md는 TL;DR만 제공하나 표준·검증이 3라벨 필수. md 자체 근거로만 도출, 새 사실 없음.
2. **스택 전 셀 `pandas`** — 25셀 모두 `pd.*`(Timestamp/Timedelta/DataFrame/api.types)를 학습 대상으로 쓴다. 순수 파이썬만 쓰는 셀이 없어 트랙 §3-1의 "10장=pandas(순수 파이썬만 python)"에서 전부 pandas.
3. **visual 배치 위치** — md는 `[시각자료 예정]` 메모를 개념 파트 끝에 두지만, 메모가 서술하는 내용(창/렌즈/분기/게이트/조립/누수)이 있는 소제목 바로 뒤에 visual을 배치했다(track §6 "난점 위치"). 기존 v2 검수본 배치와 동일.
4. **markdown 접착 셀의 최소 글루** — 소제목만 있는 md 지점에 노트북 진행 안내 1문장을 붙였다(track §7 허용, 개념 재설명 아님). 파일럿 규칙 1대로 `nb-s6-md-diff`는 diff 블록+해설+다음 소제목을 한 셀로 묶었다.
5. **`nb-s3-ledger` 단일 블록** — 한 줄 print 셀이라 논리 블록 1개(인자 분할 금지). easy/medium/hard 모두 그 1블록이 대상인 경계 셀.
6. **기존 파일 보호** — scratchpad에 병렬 담당(ch9)의 `build.py`가 있어 내 스크립트는 `mybuild_ch10_v3.py`/`myverify_ch10_v3.py`로 분리했다. 담당 레슨 디렉토리 밖은 무수정.

---

## 2026-07-22 v4 재이관 (담당 ch10) — 절별 대조 후 **전 절 전면 재이관**

리더 정정 스펙(v4 md는 v3 산출물의 증분이 아니라 별도 확장 기준본 계보) 반영. 절마다 새 v4 md와 기존 v3 산출물을 서사·코드·소제목 수준으로 대조한 결과 **6개 절 전부 크게 어긋남** → 전면 재이관으로 승격했다. md가 정본. 섹션 id·순서·title·viz 6종은 그대로 유지.

### 절별 대조 판정 (전부 = 전면 재이관)

| 절 | concept 소제목(기존→v4) | code(기존→v4) | 모드 |
|---|---|---|---|
| 10.1 | 3개(계약/0·모집단/장부선언) → 4개(행도열도없다/모집단·0/라벨=업무사건/AI공격) + AI 프롬프트·diff 신설 | source_hash·ledger 공유 → read_csv+`definition` 표+`feature lines` 출력 | 전면 |
| 10.2 | 1개 → 5개(다섯질문/신호구분/키후보표/산출물표/AI읽기요청) + diff | 공유 raw 재사용 → read_csv+`profile` DF | 전면 |
| 10.3 | 1개 → 5개 + diff | confirm_types(검사) → **type_events(변환)**+keep_known_customers+record 장부 | 전면 |
| 10.4 | 2개 → 4개 + diff | validate_keys/windows/lineage 3함수(PASS 문자열) → **단일 validate_events**(관찰값 DataFrame 반환)+ValueError | 전면 |
| 10.5 | 2개 → 5개(이름/라벨=사건/diff/AI근거) + diff | validated_* → per_customer groupby+merge(=md) | 전면 |
| 10.6 | 2개 → 5개(정상보이는이유/다섯질문/영향먼저/판단불가/diff경계) + diff | proposal_line_ids 자체설계 → **md의 proposal_agg/review/corrected/comparison** + **int8** | 전면 |

### 노트북 — 구조·자기완결·연속성

- **58셀**(code 23·markdown 35). code = 자기완결 CSV 생성 셀(`nb-s1-setup`, stack=`python`) + md 22 python 블록(**한 글자도 고치지 않고 그대로**, §10-2). markdown = glue(§10-1: [직전 해설]+[다음 ###]+[산문] 묶음) + v4 증분 정적 로그 7종 + outro(결론+출처).
- **자기완결(§4/§7)**: md 코드가 `pd.read_csv("data/10_01_online_retail_pipeline.csv", dtype={"Invoice":"string",...})`로 바뀌었으나 노트북은 외부 파일 의존 금지. `nb-s1-setup`이 `tempfile.mkdtemp()`+`os.chdir`로 정확한 8행 CSV(코스 자산과 바이트 동일, SHA-256 `e090c7e5…` 실측 일치)를 `data/`에 만들어 이후 모든 read_csv가 그대로 동작. md 코드는 미수정.
- 각 절 code 셀이 자기 `import pandas as pd`+`read_csv`로 재시작(md 원문). 22셀을 setup 뒤에 이어붙이면 단일 스크립트로 실행되며 연속 실행이 재할당으로 유지된다.
- 출력 없는 셀 4개(`nb-s3-funcs`·`nb-s4-setup`·`nb-s5-setup`·`nb-s6-setup`) `static_output:""`(§10-3).
- `intentional_error` 전 셀 false. 10.4 실패 셀(`nb-s4-fail`)은 `try/except ValueError`로 `caught: duplicate line_id: [1]`을 **정상 stdout**으로 찍고 `failure path verified`로 끝난다 — traceback 아님. 어떤 셀도 raw traceback으로 끝나지 않아 분할 실행 불필요.

### ★ 10.6 int8 (수정내용.md 핵심)

md 10.6 첫 셀이 `raw["is_cancel"] = raw["Invoice"].str.startswith("C").astype("int8")`로 바뀐 것을 **그대로 반영**(nb-s6-setup). md가 밝힌 nullable Boolean `fillna(0)` 실패는 pandas 2.3.2 + nullable-string CSV에서 발생하나, **검수 환경 pandas 3.0.3에서는 int8 포함 10.6 전 셀이 순차 실행·0/1 출력·라벨 의미 보존으로 정상 통과**함을 실측했다. (참고: 폐기된 기존 v3 노트북은 s1 공유 bool `is_cancel`이라 이 패턴을 재현하지 않았음 — v4는 md 계보를 그대로 따르므로 int8이 필수.)

### 변형·블록 정합

- 23 code 셀 × 3변형. easy=1슬롯(오답 없음·주석 힌트 1·reveal false), medium=2슬롯(+오답 2 동수·힌트 1·reveal true), hard=1슬롯(=full)+`ast` 최상위 문 분해 blocks(`''.join==full_solution`·≥2·reveal true·오답/힌트 없음).
- 슬롯 앵커=최상위 문(top-level statement), `full_solution.count(answer)==1` 강제, 슬롯은 코드 등장 순서. 인라인 `blocks==[slot answers]`.
- distractor(medium)는 정답 문을 이 장 실제 오개념으로 1토큰 치환: startswith("C")→Quantity.lt(0)/int8, `- Timedelta(3h)`→`+`, `+ Timedelta(1h)`→`3h`, isdisjoint→issuperset, `~is_cancel`→`is_cancel`, notna→isna, `"sum"`→`"mean"`, `"max"`→`"count"`, `how="left"`→`"inner"`, `gt(0)`→`ge(0)`, `ge(as_of)`→`gt(as_of)`, `astype("Int64")`→`astype("int64")`, 검증 기대값(2→4, 6→8, ==1→==2, ==0.0→==-45.3). 각 distractor는 정답 두 개와 반드시 상이(검증).

### static_output 실측 — 정의상 일치

- `tools/viz/.venv/bin/python`(py3.13.3/pandas3.0.3/numpy2.5.1), `warnings.simplefilter("error")`. setup 뒤 23셀을 단일 네임스페이스로 연속 exec하며 셀별 stdout을 캡처해 그대로 `static_output`에 넣음(correct-by-construction). 온디스크 notebook.json 재실행 **23/23 0 mismatch·0 경고**.
- 독립 검증: md 6절 ```python 22블록만 별도 실행한 출력과 노트북 셀 출력이 문자 단위 일치(md ```text와도 동일 — spend_all -45.3, review FAIL[5,6], 수정 후 16321 0.0/라벨1, 흐름 8→8→6→4+2, 346.2 등). pandas 3.x dtype/`[us]` 노출 셀 없음(시간은 Timestamp 문자열) → §10-6 본문 보정 대상 없음.

### 개념 flow — v4 md 충실 이관

- 각 절 flow를 v4 md 개념 파트 기준으로 재저작. 훅 3라벨(`> **TL;DR**: …` 등)을 `<span data-color="emphasis">**라벨**</span> — 문장` 형식으로 변환(문장 md 그대로). `### 소제목` 독립 블록+2번째부터 구분선 `<br>\n\n---\n\n<br>`. 마크다운 표 verbatim(remark-gfm). AI 요청 프롬프트·나쁜→좋은 diff를 concept text 블록으로 실음(track §5 — AI 대화 예시는 concept 소유). `> **한 줄 정리**: …`는 md 라벨 그대로(§10-4). `> [시각자료 예정]` 메모 자리에 visual 블록. 학습목표·스스로 확인하기·citations 0, katex 전 절 false.

### viz — 6종 전부 재사용(재렌더 없음)

기존 retail 기반 frames 6종(contract-windows/profile-lens/cleanup-branch/validation-gates/feature-assembly/leakage-path)의 상태·수치가 v4 md `[시각자료 예정]` 메모와 일치(as_of 10:00, 3h/1h 창, 8→6→4+2, 346.2, -45.3, 정의된 0)해 그대로 재사용. `visualizations/index.json`·`body_md`(§4.4 상태별 문단 분리) 무변경. 미참조 구형 4종(label-window/pipeline-stages/feature-table-grid/pipeline-order) 보존(자동 미노출). 프레임 실물·bound_section 정합 검증 통과.

### 검증 — 전 항목 PASS(0 FAIL)

JSON 유효성 3파일 / 섹션 id·순서 == 기대(6/6) / 훅 3라벨·emphasis 스팬 6절·학습목표·스스로확인하기·citations 0·katex false / 블록 정합(인라인 blocks==answers·앵커 count==1·코드 순서·hard join==full·blocks≥2·distractor medium만 동수·정답과 상이·hints easy=슬롯수 medium=1 hard=0·reveal easy=false else true) 23셀 69변형 / 연속 실행 static_output 23/23 일치 + 독립 md 실행 대조 / intentional_error 전 셀 false / binds 합집합==전 셀(58)·중복 0·절별 순서 부분수열 / viz 6종 참조·bound_section·프레임 실재 / 스택 enum(setup=python·나머지 pandas) / lesson status in_review·manifest 무변경.
- **v4 md 누락 검사**: 6절의 모든 `###`/`####` 소제목·정적 마커(cancellation-prediction-contract, AGENTS.md, profile_online_retail, build-feature-inputs, validation-report.yaml, feature-table-review, nightly-feature-table, OpenClaw, int8, SHA-256 e090c7e5…, WAITING_HUMAN_APPROVAL, heartbeat)가 concept 또는 notebook에 반영됨 확인(누락 0).

### 판단 지점

1. **전면 재이관 승격**: 6절 모두 concept 소제목 수(1~2→4~5)·AI 프롬프트/diff 신설·code 구조(함수 정체성)가 크게 어긋나 md 정본으로 재저작. v3 공유 네임스페이스+source_hash 설계는 폐기하고 md의 절별 자기완결 구조로 이관.
2. **CSV 자기완결 vs md read_csv**: md 코드 미수정 원칙과 노트북 외부파일 금지 원칙을 `nb-s1-setup`(tempfile+chdir)로 양립. 코스 CSV와 바이트 동일(SHA-256 실측 일치).
3. **setup 셀 stack=python**: 순수 stdlib(os/tempfile/file write) 셀이라 track §4 framework 규칙대로 `python`. 나머지 22셀은 pd.* 사용으로 `pandas`.
4. **10.6 int8**: md 정본을 그대로 반영. 3.0.3 실측 정상. (수정내용.md의 2.3.2 결함은 md 계보가 이미 int8로 해결.)
5. **markdown 접착**: §10-1대로 [해설]+[### 소제목]+[산문]을 한 셀로 묶음. 10.6 setup→proposal 사이만 짧은 진행 안내 신설(같은 장면이나 두 code 셀 연속 방지).

## 흐름 주석·타입 어노테이션 패스 (2026-07-23, 담당 E — 트랙 표준 §4 / prog-comments-spec)

전 23개 code 셀에 흐름 주석 추가. 파이프라인 함수(def)가 많아 어노테이션 효과가 큰 장 — def 시그니처에 적극 부여. code 로직·데이터·출력·셀 배열 무변경.

- **주석 추가 셀**: 23/23. 셀당 분포 [3,2,2,3,3,2,2,3,3,4,2,3,5,2,3,2,4,2,2,2,2,5,2] — assert/verify 미니 셀 2개, 함수·조립 셀 3~5개. "원천 읽기 전용 보장/시간 분리로 유출 차단/그레인 보존/실패 경로에 line_id 증거" 등 판단을 서술. `nb-s1-setup`의 기존 주석 1개는 보존하고 부족분만 보강. 3행 이상 무주석 셀 0개.
- **타입 어노테이션 부여 def 4개**: `nb-s3-funcs` `type_events(df: pd.DataFrame) -> pd.DataFrame`·`keep_known_customers(df: pd.DataFrame) -> tuple[pd.DataFrame, list[int]]`, `nb-s3-ledger` `record(name: str, df: pd.DataFrame) -> pd.DataFrame`, `nb-s4-validate` `validate_events(clean: pd.DataFrame, history_part: pd.DataFrame, label_part: pd.DataFrame, boundary: pd.Timestamp, end: pd.Timestamp) -> pd.DataFrame`.
- **슬롯 answer 갱신 2건 + distractor 판단**: `nb-s3-funcs`에서 두 def 시그니처가 easy/medium **슬롯 answer 라인 자체**라 answer·블록을 새 문자열로 갱신(앵커 유일 재보장). 해당 medium distractor 2개(is_cancel를 Quantity<0로 계산·isna로 뒤집기라는 오개념)는 **버그가 본문 라인 한 줄이고 차이가 시그니처가 아니므로**, 어노테이션을 동일하게 반영해 유일한 차이를 오개념 라인으로 유지(미부여 시 "시그니처만 보고" 오답을 배제하는 지름길이 생김 — 변별 품질 보호). 그 외 3개 def(record·validate_events·나머지)는 슬롯이 아닌 문맥 라인이라 슬롯 무변경.
- **블록 정합 재보장**: full_solution 3변형 공유 갱신, hard slot0.answer==새 full·block_split 재분할(''.join==full, 단독 주석 블록 0), easy/medium 슬롯/블록은 위 2건 외 무변경, hints/reveal 무변경.
- **재검증(①~⑤)**: ① JSON 유효(round-trip 바이트 동일) ② 블록 정합 23셀 69변형 PASS(distractor≠answer 포함) ③ 절 순서 연속 실행 static_output 23/23 문자 단위 일치 ④ binds 미사용 ⑤ 3행+ 무주석 셀 0. concept.json code 블록 0(text/visual만), fenced는 diff/로그 6+6로 스펙상 손대지 않음.
