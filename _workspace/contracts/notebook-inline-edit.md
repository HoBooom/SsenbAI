# 계약 — 노트북(실습) 인라인 편집 (F-CONTENT-001 슬라이스4)

> 선행 계약: `decision-inline-editor.md`(슬라이스1 결정), `api-spec.md §7`(개념 편집), `notebook-implementations-migration.md`(stack 이관), `docs/content-schema.md §4.0~§4.3`
> 원칙: contract-first · 개념 편집 선례와 동형 · **기계 검증 가능한 불변식은 서버가 확정 차단**
> 상태: 계약 확정. 구현 미착수.

---

## 0. 한 줄 요약

노트북 편집은 **산문 3필드(markdown `source`·`learning_objective`·`hints[]`)와 markdown 셀의 구조(추가·삭제·이동)만** 허용한다. `full_solution`/`slots`/`block_split`/`distractors`/`static_output`/`outputs`(2026-07-29 additive)과 코드 셀의 집합·순서는 **1차 잠금**이며, 요청에서 변경되면 **422로 하드 반려**한다(조용한 무시 금지).

---

## 1. 잠금 정책 (확정 + 근거)

### 1.1 편집 가능 / 잠금 표

| 경로 | 슬라이스4 | 근거 |
|---|---|---|
| `cells[].source` (markdown 셀) | **편집 가능** | 순수 산문. `MarkdownKatex`로만 렌더된다(`StudyView.tsx:41`·`ProblemView.tsx:94`). 어떤 불변식도 참조하지 않음. |
| `cells[].learning_objective` (code 셀) | **편집 가능** | 표시 전용(`BlockCell.tsx:173`·`StudyView.tsx:63`). 검증·매칭 경로에 진입하지 않음. |
| `implementations[].variants[].hints[]` | **편집 가능** | 표시 전용 목록(`BlockCell.tsx:191-193`). `verify.ts`는 `hints`를 읽지 않는다. |
| `full_solution` | **잠금** | (a) 인라인 모드 렌더러가 `full.indexOf(pos.expected, cursor)`로 슬롯 앵커를 순차 탐색한다(`CodeSkeleton.tsx:82`). 코드 한 글자만 바뀌어도 앵커가 유실되고 `at === -1` 분기로 빠져 빈칸이 **엉뚱한 위치에 조용히** 붙는다. (b) `isWholeCell`이 `slots[0].answer.trim() === full_solution.trim()`로 hard 모드를 판정한다(`cell.ts:34-39`) — full만 고치면 hard 셀이 inline 모드로 강등된다. |
| `slots[]` | **잠금** | 위와 동일한 앵커 계약의 반대편. 추가로 `getPositions`가 슬롯 순서를 그대로 드롭 순서로 쓴다(`cell.ts:49`). |
| `block_split.blocks[]` | **잠금** | easy/medium은 `blocks == [s.answer for s in slots]`, hard는 blocks가 full을 순서대로·비중첩 커버해야 한다. 팔레트가 blocks에서 직접 만들어진다(`cell.ts:57-64`). |
| `distractors[]` | **잠금** | medium 전용 + 정답 블록과 동수 + 정답과 비겹침. 편집 UI에서 이 3조건을 동시에 지킬 방법이 없다. |
| `static_output` | **잠금** | **실측 진실**. 트랙 표준이 "실제 실행 출력과 문자 단위 일치"를 요구하는데 **브라우저는 코드를 실행할 수 없다**. 편집을 허용하면 이 불변식을 지킬 수단이 원리적으로 없다. 또 `classifyOutput`이 문자열 내용으로 출력 유형(error/chart/table/stream)을 판정하므로(`verify.ts:20-33`) 텍스트 수정이 출력 렌더 유형까지 바꾼다. |
| `reveal_on_complete` | **잠금** | §4.2가 난이도별로 값을 고정(easy=false, medium/hard=true). 저작 자유도가 아니라 난이도 정의의 일부. |
| `intentional_error` | **잠금** | `verifyPlacement`의 출력 분류 입력(`verify.ts:64`). 의미 = 셀 설계 의도. |
| `stack`·`role`·`archived`·구현 순서 | **잠금** | enum·역할 화이트리스트(§4.0)와 탭 표시 순서 계약. 변경은 재저작이지 편집이 아니다. |
| 코드 셀의 **집합·상대 순서** | **잠금** | 노트북은 흐름형이라 앞 셀 상태를 이어받는다(`SectionPractice.tsx`의 "이전 단계 보기" 선행 컨텍스트가 이 전제 위에 있다). 순서 변경은 코드의 의미를 바꾼다. |
| markdown 셀 **추가·삭제·이동** | **편집 가능(조건부)** | 순수 산문이므로 안전. 단 삭제는 §3.2 D-6 가드(binds_cells 참조) 통과 시에만. |

### 1.2 개념 선례와의 대응

개념 슬라이스1은 "산문만 그 자리 편집, `formula.katex`·`code.code`·`visual.viz`는 1차 잠금"이었다(`api-spec.md §7.3`). 노트북은 **같은 축**을 적용하되 잠금 범위가 넓다 — 개념의 코드는 **읽기용 예시**라 틀려도 화면이 깨지지 않지만, 노트북의 코드는 **렌더러의 입력 데이터**라 틀리면 빈칸 배치가 깨진다.

또 개념 슬라이스1은 "신규 코드 셀 작성 미지원, 숨김/재배치만"을 이미 채택했다(`SectionView.tsx:236-238`, 2026-07-16 사용자 확정). 노트북의 코드 셀 구조 잠금은 그 결정의 자연스러운 연장이다.

### 1.3 LockBadge 부착 지점

`LockBadge`는 `useConceptEdit().editing`만 읽으므로(`LockBadge.tsx`) 노트북 트리에서도 그대로 동작한다. 재작성 불필요.

| 위치 | label | 컨테이너 요구 |
|---|---|---|
| `CodeSkeleton` 루트(`<pre>` / whole 모드 `<div>`) | `"코드 원본"` | 부모에 `relative` 추가 |
| `CellOutput`/`OutputPanel` 루트 | `"실행 출력"` | 부모에 `relative` 추가 |
| `BlockPalette` 루트 | `"블록"` | 부모에 `relative` 추가 |
| `StudyView`의 `full_solution` 코드 블록 | `"코드 원본"` | 부모에 `relative` 추가 |

배지는 셀당 최대 1개가 보이도록 배치한다(코드+출력+팔레트에 3개가 동시에 뜨면 소음). **원칙: 학습 모드(study)에서는 코드 블록에, 문제 모드(problem)에서는 CodeSkeleton에만 렌더**하고 팔레트·출력에는 붙이지 않는다.

---

## 2. API 계약

### 2.1 엔드포인트

`PUT /lessons/{lesson_key}/notebook` 🔒 (권한 `content.edit` — 라우터 가드 `ContentEditor`, 개념과 동일)

전체 문서 교체(PUT). 근거는 개념 D1과 동일 축이지만 저장 구조는 다르다(개념=단일 JSONB, 노트북=`cells`+`cell_variants` 정규화 행). 그럼에도 **요청은 전체 `notebook.v1` 문서**로 받는다 — 부분 PATCH를 받으면 잠금 필드 diff 가드(§3.2)를 수행할 기준 문서가 요청에 없어 "무엇이 바뀌었는가"를 서버가 판정할 수 없다.

### 2.2 요청 (`NotebookEditRequest`)

```jsonc
{
  "notebook": {
    "schema_version": "notebook.v1",
    "cells": [
      {
        "id": "md-intro",
        "type": "markdown",
        "source": "## 학습 루프\n\n이번 절에서는 **경사하강**의 한 스텝을 직접 구성합니다."
      },
      {
        "id": "cell-train",
        "type": "code",
        "intentional_error": false,
        "learning_objective": "학습 루프 한 스텝 구성(블록 배치)",
        "implementations": [
          {
            "stack": "numpy",
            "role": "scratch",
            "variants": {
              "easy": {
                "full_solution": "for epoch in range(N):\n    grad = backward(loss)\n    w -= lr * grad",
                "slots": [{ "id": "s1", "answer": "w -= lr * grad" }],
                "block_split": { "blocks": ["w -= lr * grad"] },
                "static_output": "epoch 0 loss=2.31\nepoch 9 loss=0.42",
                "reveal_on_complete": false,
                "hints": ["가중치를 음의 그래디언트 방향으로 갱신합니다."]
              },
              "medium": {
                "full_solution": "for epoch in range(N):\n    grad = backward(loss)\n    w -= lr * grad",
                "slots": [
                  { "id": "s1", "answer": "grad = backward(loss)" },
                  { "id": "s2", "answer": "w -= lr * grad" }
                ],
                "block_split": { "blocks": ["grad = backward(loss)", "w -= lr * grad"] },
                "distractors": ["grad = forward(loss)", "w += lr * grad"],
                "static_output": "epoch 0 loss=2.31\nepoch 9 loss=0.42",
                "reveal_on_complete": true,
                "hints": ["역전파로 그래디언트를 먼저 구합니다."]
              }
            }
          }
        ]
      }
    ]
  },
  "expected_updated_at": "2026-07-20T04:12:33.120000+00:00"
}
```

- `expected_updated_at`: **선택**(advisory, 개념 D5와 동일 정책). 단 **토큰의 출처가 다르다** — §2.5.
- 응답에서 생략되는 optional 키(`distractors`·`hints`·`archived_implementations`)는 요청에서도 생략한 상태 그대로 왕복해야 한다. `null` 명시와 키 생략을 서버는 **동일 취급**한다(`variant_to_dict`가 `None`이면 키를 생략하므로, `null` 명시를 받아도 저장·재직렬화 결과는 키 생략으로 수렴).

### 2.3 성공 응답 200 (`NotebookEditResponse`)

```jsonc
{
  "lesson_id": "math.linear-algebra-numerics",
  "status": "in_review",
  "content_version": 1,
  "updated_at": "2026-07-20T04:15:02.880000+00:00",
  "notebook": {
    "schema_version": "notebook.v1",
    "cells": [ /* 서버가 DB에서 재조립한 정규 문서 에코 */ ]
  }
}
```

- `status`·`content_version`은 **레슨의 값**이며 편집으로 **불변**(개념 D3/D4와 동일 — 발행 경계 소유).
- `updated_at`은 **`notebooks.updated_at`**이며, 다음 저장의 `expected_updated_at`이다. `lessons.updated_at`이 아니다(§2.5).
- `notebook`은 요청 dict의 에코가 아니라 **저장 후 `get_notebook_doc`으로 재조립한 문서**다. 이유는 §5.2(정준 직렬화).

### 2.4 에러 코드

| HTTP | code | 조건 |
|---|---|---|
| 404 | `LESSON_NOT_FOUND` | `get_visible_lesson` 가드 실패(부재 또는 비가시) |
| 404 | `NOTEBOOK_NOT_FOUND` | 레슨은 있으나 `notebooks` 행 없음(개념 전용 레슨). 노트북 신규 생성은 슬라이스4 범위 밖 |
| 403 | `FORBIDDEN` | `content.edit` 미보유 |
| 409 | `EDIT_FORBIDDEN_STATUS` | `lessons.status ∉ {draft, in_review}`. detail=`{status}` |
| 409 | `EDIT_CONFLICT` | `expected_updated_at` 제공 + `notebooks.updated_at` 불일치. detail=`{updated_at}` |
| 422 | `NOTEBOOK_INVALID` | §3.1 구조 검증 위반. detail=`{violations: [...]}` |
| 422 | `NOTEBOOK_LOCKED_FIELD_MODIFIED` | §3.2 잠금 필드 변경 시도. detail=`{changes: [{path, stored, submitted}]}` |
| 507 | `CONTENT_EXPORT_FAILED` | git dual-write 실패 → DB 롤백. detail=`{reason}` |

`NOTEBOOK_LOCKED_FIELD_MODIFIED`를 `NOTEBOOK_INVALID`와 **분리**하는 이유: 프론트가 "문서가 깨졌다"(사용자 입력 문제)와 "편집 불가 영역이 바뀌었다"(클라이언트 버그 또는 stale 문서)를 다른 문구로 안내해야 하고, 후자는 재조회 후 재시도가 정답이다.

### 2.5 낙관적 잠금 — 개념과 노트북의 토큰 분리 (핵심 결정)

**문제**: 개념 편집은 `lessons.updated_at`을 토큰으로 쓴다(`service.py:558`, `lesson_doc`이 편집자에게만 노출). 노트북 편집이 같은 토큰을 쓰거나 같은 행을 갱신하면, 한쪽 저장이 다른 쪽의 토큰을 즉시 stale로 만들어 **아무도 두 번째 저장을 못 한다**. `TimestampMixin.updated_at`은 `onupdate=func.now()`이므로 `lessons` 행을 **건드리기만 해도** 토큰이 밀린다(`backend/app/core/db.py:30`).

**결정 D-A. 두 문서는 독립 토큰을 갖는다.**

| 문서 | 토큰 소스 | 노출 위치 |
|---|---|---|
| concept | `lessons.updated_at` | `GET /lessons/{key}` → `metadata.updated_at` (기존, 무변경) |
| notebook | **`notebooks.updated_at`** | `GET /lessons/{key}/notebook` → 최상위 `updated_at` (신규, 편집자 한정) |

`Notebook`은 이미 `TimestampMixin`을 상속하므로(`models.py:95`) 컬럼 추가 마이그레이션이 필요 없다.

**결정 D-B. 노트북 PUT은 `lessons` 행을 절대 쓰지 않는다.**
`lessons.updated_by` 갱신도 하지 않는다 — `onupdate` 때문에 개념 토큰이 밀리기 때문이다. 편집자 귀속은 (a) `audit_logs.actor_id`와 (b) 신규 컬럼 `notebooks.updated_by`가 담당한다(§4.4 마이그레이션).

**결정 D-C. 노트북 PUT은 `notebooks.updated_at`을 명시적으로 `now`로 설정한다.**
셀·변형만 바뀌면 `notebooks` 행은 UPDATE되지 않아 `onupdate`가 발화하지 않는다 → 토큰이 전진하지 않아 낙관적 잠금이 무력화된다. `edit_concept`이 `lesson.updated_at = now`를 명시 지정하는 것과 같은 이유(`service.py:586`)이며, 여기서는 **필수**다.

**결정 D-D. 토큰은 편집자에게만 노출한다.**
`get_notebook_doc(db, lesson, viewer=None)`로 시그니처를 확장하고, `can_read_unpublished(viewer)`일 때만 최상위 `"updated_at"` 키를 붙인다(`lesson_doc`의 기존 패턴과 동형, `service.py:166`). **`seed.py:805`의 왕복 검증은 `viewer` 없이 호출하므로 픽스처 deep-equal이 유지된다** — 이 호출부를 바꾸지 말 것. git export도 `viewer=None`으로 호출해 토큰 키가 파일에 새지 않게 한다(§5.2).

---

## 3. 서버 검증 규칙 (`validate_notebook`)

`validate_concept`과 동일 철학: **부패 방지 최소 단언만**, 품질 게이트는 발행에 위임. 단 노트북은 "부패"의 정의가 넓다 — 렌더러가 조용히 오작동하는 조건이 전부 부패다.

### 3.1 구조 검증 → 422 `NOTEBOOK_INVALID`

| # | 항목 | 판정 | 근거 |
|---|---|---|---|
| V1 | `schema_version == "notebook.v1"` | 하드 반려 | 저장 시 `notebooks.schema_version`과도 일치해야 함 |
| V2 | `cells` 비어있지 않은 배열 | 하드 반려 | |
| V3 | 각 셀 `id`가 문자열·문서 내 유일·`^[A-Za-z0-9][A-Za-z0-9._-]{0,79}$` | 하드 반려 | `uq_cells_notebook_id_cell_key`(길이 80) + `lesson_cell_path`의 ltree 라벨 제약(`app/shared/ltree.py:32`) |
| V4 | `type ∈ {code, markdown}` | 하드 반려 | `ck_cells_type` |
| V5 | markdown 셀은 `source`가 비어있지 않은 문자열 | 하드 반려 | 빈 셀은 렌더 시 빈 블록 |
| V6 | code 셀은 `learning_objective`가 비어있지 않은 문자열 | 하드 반려 | `BlockCell:173`이 무조건 렌더 |
| V7 | code 셀 `implementations[]` 길이 ≥ 1 | 하드 반려 | §4.0 |
| V8 | `hints`가 존재하면 문자열 배열이고 각 원소 비어있지 않음 | 하드 반려 | `BlockCell:193`이 문자열로 렌더 |
| V9 | 산문 md 필드(`source`)에 제한 스타일 스팬 게이트(§8-16) 적용 | 하드 반려 | 기존 `_restricted_span_violations`를 그대로 재사용 — 개념과 같은 sanitize 표면 유지 |

> **불변식 V10~V14(블록 계약·슬롯 앵커·distractor 규칙)는 `validate_notebook`이 검사하되 `NOTEBOOK_INVALID`가 아니라 §3.2의 잠금 가드가 먼저 걸러낸다.** 즉 정상 경로에서는 도달 불가능한 방어선이다. 그럼에도 **반드시 구현한다** — 슬라이스5에서 잠금이 완화될 때 이 함수가 유일한 방어선이 되고, 그때 계약을 다시 쓰지 않기 위해서다.

| # | 항목 (방어선) | 판정 |
|---|---|---|
| V10 | `isWholeCell`이 false면 `block_split.blocks == [s.answer for s in slots]`(순서 포함) | 하드 반려 |
| V11 | `isWholeCell`이 true면 `slots` 길이 1 + `slots[0].answer.trim() == full_solution.trim()` | 하드 반려 |
| V12 | inline 모드에서 `full.indexOf(answer, cursor)` 순차 탐색이 모든 슬롯에 대해 성공 (= 슬롯이 코드 등장 순서대로, 앵커 유일) — **`CodeSkeleton.buildSegments`의 파이썬 이식으로 검사** | 하드 반려 |
| V13 | whole 모드에서 `"".join(blocks)`가 공백 정규화 기준 `full_solution`을 순서대로·비중첩 커버 | 하드 반려 |
| V14 | `distractors`는 `difficulty == "medium"`에만 존재 + `len == len(block_split.blocks)` + `set(distractors) ∩ set(blocks) == ∅` | 하드 반려 |
| V15 | `stack ∈ STACKS`, `role ∈ IMPLEMENTATION_ROLES`, `implementations[]`에 `PRESERVED_ONLY_STACKS`(tensorflow) 금지 | 하드 반려 |
| V16 | `role == "practice"`면 `variants`에 easy·medium·hard 전부, `role == "scratch"`면 easy·medium 필수(hard 선택) | **경고(반려 아님)** — §4.2가 "생략 시 notes.md 기록"으로 운영을 허용하므로 저장을 막지 않는다 |

V12/V13은 **`frontend/src/lib/cell.ts`·`CodeSkeleton.tsx`가 실제 계약**이므로, 백엔드 이식본과 프론트 원본이 드리프트하면 무의미해진다. QA 항목 §8.4 참조.

### 3.2 잠금 필드 diff 가드 → 422 `NOTEBOOK_LOCKED_FIELD_MODIFIED`

**결정 D-E. 잠금 필드가 변경되면 무시하지 않고 422로 반려한다.**

근거:
1. 조용한 무시는 **사용자가 "저장됐다"고 믿는데 변경분이 사라지는** 최악의 실패 양식이다. 슬라이스1이 이미 "조용한 재작성 절대 금지"를 채택했다(`decision-inline-editor.md §3.1`).
2. 잠금 필드가 바뀌어 도착했다는 것은 **정상 편집 UI에서 발생할 수 없는 사건**이다 — 클라이언트 버그이거나 stale 문서이거나 수동 API 호출이다. 셋 다 조용히 삼키면 안 된다.
3. 반려는 안전 방향으로 실패한다(DB 무변경). 무시는 위험 방향으로 실패한다(부분 저장).

**비교 방법**: 저장 직전 `get_notebook_doc(db, lesson, viewer=None)`로 **현재 문서**를 만들고, 요청 문서와 잠금 경로만 구조 비교(`==`)한다. Python dict 비교라 **키 순서에 영향받지 않는다** — JSONB 왕복으로 키 순서가 뒤섞이는 문제(개념 D7이 정규화 함수로 해결한 그 문제)가 여기서는 **비교 방식 선택만으로 해소**된다.

비교 대상 잠금 경로:
- 셀 수준: `id`, `type`, **셀 배열에서 code 셀만 추출한 `id` 시퀀스**(= 코드 셀 집합·상대 순서 불변), `intentional_error`
- 구현 수준: `stack`, `role`, 배열 인덱스(표시 순서), `archived_implementations` 전체
- 변형 수준: `full_solution`, `slots`, `block_split`, `distractors`, `static_output`, `outputs`, `reveal_on_complete`
  > **[additive 2026-07-29] `outputs` 추가 필수** — typed output 계약(`contracts/notebook-cell-outputs.md`)이
  > 더하는 변형 필드다. `_LOCKED_VARIANT_FIELDS`에 넣지 않으면 편집기가 이미지 경로·표 데이터를
  > **무가드로 덮어쓸 수 있다**. 잠금 사유는 `static_output`과 동일하다(실측 진실 — 브라우저는
  > 코드를 실행할 수 없고, 이미지 자산은 재현 소스와 함께 저작 파이프라인이 소유한다).
- 문서 수준: `schema_version`

허용 diff(가드 통과):
- markdown 셀의 `source` 값 변경
- markdown 셀의 추가·삭제·위치 이동
- code 셀의 `learning_objective` 값 변경
- 변형의 `hints` 값 변경(추가·삭제·수정)

**D-6 (binds_cells 가드)**: markdown 셀 삭제 시, 그 `id`가 `lessons.concept.sections[].binds_cells` 중 하나라도 참조하면 422 `NOTEBOOK_INVALID` + `violations: ["cells[{id}]: 개념 섹션 {sid}.binds_cells가 참조 중 — 먼저 개념에서 참조를 제거하세요"]`. 근거: `SectionView.tsx:143-145`가 binds_cells ∩ 노트북 셀로 실습 표시를 결정한다. 참조가 끊기면 절 페이지의 실습 pane이 조용히 사라지거나 축소된다 — 두 문서 사이의 유일한 기계 검증 가능한 교차 불변식이므로 서버가 지킨다.

---

## 4. DB 반영 규칙

### 4.1 쓰기 순서 (단일 트랜잭션)

```
1. get_visible_lesson(db, lesson_key, user)          → 404
2. status ∈ {draft, in_review}                        → 409 EDIT_FORBIDDEN_STATUS
3. notebook 행 조회                                    → 404 NOTEBOOK_NOT_FOUND
4. expected_updated_at vs notebooks.updated_at        → 409 EDIT_CONFLICT
5. validate_notebook(req)                             → 422 NOTEBOOK_INVALID
6. stored = get_notebook_doc(db, lesson, viewer=None)
   locked diff(stored, req)                           → 422 NOTEBOOK_LOCKED_FIELD_MODIFIED
   binds_cells 가드(lesson.concept)                    → 422 NOTEBOOK_INVALID
7. upsert cells / cell_variants + 프루닝  (§4.2)
8. notebook.updated_at = now (명시), notebook.updated_by = user.id
9. flush
10. doc = get_notebook_doc(db, lesson, viewer=None)
11. git export(doc)   실패 시 rollback → 507           (§5)
12. audit_logs(action="notebook_edited")
13. commit → 응답(doc + updated_at=now)
```

`lessons` 행은 어느 단계에서도 쓰지 않는다(D-B).

### 4.2 upsert + 프루닝

`seed.py:431-489`의 셀 적재 로직을 **그대로 재사용 가능한 형태로 추출**해 공유한다(중복 구현 금지 — 두 경로가 갈라지면 "시드로 넣은 노트북"과 "편집으로 저장한 노트북"이 달라진다).

권장: `backend/app/domains/curriculum/writer.py`에 `async def write_notebook_cells(db, notebook, *, track, slug, cells) -> None`를 두고, `seed.py`와 `service.edit_notebook`이 **둘 다 이것을 호출**하게 한다. 추출 시 seed의 동작을 바꾸지 말 것(시드 왕복 검증이 회귀 감지기다).

규칙:
1. **셀 upsert** — `(notebook_id, cell_key)`로 조회, 없으면 생성. `position`은 요청 배열 인덱스, `path = lesson_cell_path(track, slug, cell_key)`.
2. **변형 upsert** — `(cell_id, stack, difficulty)`로 조회. `position`은 `implementations[]`/`archived_implementations[]` **배열별로** 0부터.
3. **변형 프루닝** — 요청에 없는 `(stack, difficulty)` 행 삭제.
4. **셀 프루닝** — 요청에 없는 `cell_key` 행 삭제. `cell_variants`/`golden_outputs`/`user_cell_state`는 FK CASCADE로 정리되고, `llm_usage_logs.cell_id`만 CASCADE가 아니므로 삭제 전 `UPDATE ... SET cell_id = NULL`을 명시 실행한다(`seed.py:473-486`과 동일).

슬라이스4의 잠금 정책상 **프루닝이 실제로 발화하는 경우는 markdown 셀 삭제 하나뿐**이다(code 셀 집합은 §3.2가 고정). 그럼에도 프루닝을 완전한 형태로 구현하는 이유: 슬라이스5(코드 셀 구조 편집)에서 잠금만 완화하면 되도록 저장 계층을 미리 완성해 두기 위함이다.

> **주의(회귀 위험)**: markdown 셀 삭제는 `user_cell_state` 행을 CASCADE로 함께 지운다. markdown 셀에는 학습자 상태가 없어 실질 손실이 없지만, 슬라이스5에서 code 셀 삭제를 허용할 때는 **학습자 진도 소실**이 새 문제로 등장한다. 그때 재검토할 것.

### 4.3 정준 키 순서 정규화 함수 — **불필요**

개념은 `normalize_concept_key_order`가 필요했다. JSONB blob을 요청 dict 그대로 export하기 때문이다.

노트북은 다르다. `variant_to_dict`(`service.py:178-191`)와 `get_notebook_doc`(`service.py:238-256`)이 **이미 고정된 순서로 dict를 조립**하고, `None`인 optional 키는 생략한다. 따라서 **저장 후 `get_notebook_doc`으로 재조립한 문서를 export하면 정준 순서가 공짜로 보장**된다. 별도 정규화 함수를 추가하는 것은 같은 규칙을 두 곳에 두는 것이라 드리프트 원인이 된다.

**이것이 §2.3에서 "요청 에코가 아니라 재조립 문서를 반환"하는 이유이기도 하다** — 응답·git 파일·다음 GET이 전부 같은 함수의 출력이라 삼자가 정의상 일치한다.

### 4.4 마이그레이션 (신규 1건)

```sql
-- 00NN_notebook_edit.sql  (F-CONTENT-001 슬라이스4)
ALTER TABLE notebooks ADD COLUMN updated_by uuid REFERENCES users(id);
```

`lessons.updated_by`(0008)와 동형. `notebooks.updated_at`은 `TimestampMixin`으로 이미 존재하므로 추가 없음. `_workspace/contracts/db-schema.sql`에도 같은 변경을 반영할 것.

---

## 5. git dual-write

### 5.1 경로·원자성 — 개념과 동일 패턴

- 경로: `{content_dir}/{track}/{slug}/notebook.json` (`_concept_export_path`와 같은 규칙, `settings.content_dir` 기준)
- 방식: temp 파일 write → `os.replace` 원자 교체, 실패 시 temp unlink 후 예외 전파(`_export_concept_file`과 동일)
- 실패 시: `await db.rollback()` + 507 `CONTENT_EXPORT_FAILED`. **git 파일이 내구 소스, DB는 서빙 캐시**라는 D7 원칙을 그대로 승계한다 — 파일에 못 썼는데 DB만 바뀌면 재시드가 편집분을 되돌린다.

### 5.2 직렬화

```python
doc = await get_notebook_doc(db, lesson, viewer=None)   # 토큰 키 미포함
payload = json.dumps(doc, ensure_ascii=False, indent=2) + "\n"
```

`viewer=None`이 **필수**다. 편집자 토큰(`updated_at`)이 파일에 새면 다음 재시드가 픽스처 왕복 deep-equal에서 깨진다.

seed 왕복 규약(2-스페이스·`ensure_ascii=False`·末尾 개행)은 `_serialize_concept`과 동일.

---

## 6. 프론트 구조

### 6.1 컨텍스트 — 재사용 (신규 컨텍스트 만들지 않음)

`ConceptEditContext`는 이미 도메인 중립이다 — `{editing, register(path, getValue), unregister(path)}`뿐이고 concept 스키마를 전혀 모른다(`ConceptEditContext.tsx:18-23`). `EditableMarkdown`·`InlineEditor`·`InlineToolbar`·`LockBadge`도 마찬가지다.

**결정**: 파일·export 이름을 유지한 채(대규모 리네임 리스크 회피) **문서 주석만 "인라인 편집 공용 컨텍스트"로 갱신**하고, 노트북 편집 트리는 **자신의 `registryRef`로 두 번째 `ConceptEditProvider` 인스턴스**를 설치한다. 두 Provider는 서로 다른 서브트리(좌 pane / 우 pane)에 있어 registry가 섞이지 않는다.

### 6.2 컴포넌트별 변경 지시

| 파일 | 변경 |
|---|---|
| `components/lesson/edit/ConceptEditContext.tsx` | 주석만 갱신(공용 컨텍스트임을 명시). 코드 무변경. |
| `components/lesson/edit/EditableText.tsx` **(신규)** | 단일 행 산문 편집기(`learning_objective`·`hints[i]`용). `EditableMarkdown`은 마크다운+KaTeX 왕복이 필요한 필드용이라 한 줄 평문에는 과하다. 비편집 시 순수 텍스트 렌더로 폴백. |
| `components/lesson/edit/EditableHints.tsx` **(신규)** | `hints[]` 목록 편집(항목 추가·삭제·수정). 각 항목은 `EditableText`. registry 경로는 항목별. |
| `components/notebook/PracticePane.tsx` | `editing`·`registryRef` prop 수용 → `ConceptEditProvider`로 자식 래핑. 편집 모드에서는 **study/problem 모드 전환을 유지**한다(hints는 problem, markdown/objective는 양쪽에서 보임). |
| `components/notebook/StudyView.tsx` | markdown 셀 → `EditableMarkdown path={"cells." + cell.id + ".source"}`. `learning_objective` → `EditableText`. `full_solution` 코드 블록에 `LockBadge label="코드 원본"`. |
| `components/notebook/ProblemView.tsx` | markdown 셀 → `EditableMarkdown` (StudyView와 **같은 path**를 쓰면 registry 키가 충돌한다 → §6.3). |
| `components/notebook/BlockCell.tsx` | `learning_objective` → `EditableText`. `hints` → `EditableHints`. |
| `components/notebook/CodeSkeleton.tsx` | 루트에 `relative` + `LockBadge label="코드 원본"`. **편집 모드에서 슬롯 클릭 비활성화**(`onSlotClick` no-op) — 편집 중 배치 조작은 의미가 없고 오조작을 유발. |
| `components/notebook/BlockPalette.tsx` | 편집 모드에서 드래그·클릭 비활성화. 배지는 붙이지 않음(§1.3). |
| `components/lesson/SectionView.tsx` | 편집 상태를 개념/노트북 **2개 registry + 2개 토큰**으로 확장(§6.4). |
| `lib/api.ts` | `putNotebook(lessonId, notebook, expectedUpdatedAt)` 추가 — `putConcept`와 동형(응답 shape 런타임 검증 포함, mock 모드 throw). |
| `lib/types.ts` | `NotebookEditRequest`/`NotebookEditResponse` 추가. `Notebook`에 `updated_at?: string` 추가(편집자 한정 필드이므로 optional). |

### 6.3 registry 경로 규약 (충돌 회피)

동일 셀이 study/problem 두 모드에서 렌더될 수 있고, 같은 시점에는 **한쪽만 마운트**된다. 그러나 모드 전환 시 unmount → 이전 값 getter가 registry에서 제거되므로, **모드를 전환하면 그 모드에서만 보이던 편집분이 유실될 수 있다.**

**결정**: 경로는 모드와 무관한 **데이터 주소**로 정한다.

```
cells.{cell_key}.source
cells.{cell_key}.learning_objective
cells.{cell_key}.impl.{stack}.{difficulty}.hints.{index}
```

그리고 **`unregister`가 registry에서 값을 지우지 않고, 마지막 값을 스냅샷으로 보존**하도록 노트북 registry에 한해 래핑한다(unmount 시 `map.set(path, () => lastValue)`). 이로써 모드 전환·구현 탭 전환에도 편집분이 보존된다. 개념 registry의 동작은 바꾸지 않는다(개념은 모든 필드가 항상 마운트되어 있어 문제가 없다).

저장 시 `setByPath`는 쓰지 않는다 — 경로가 `{cell_key}`·`{stack}` 같은 **키 조회**를 포함해 배열 인덱스 dot-path 모델(`paths.ts`)에 맞지 않는다. 대신 노트북 전용 적용 함수 `applyNotebookEdits(doc, registry)`를 두고 셀·구현·변형을 명시적으로 찾아 대입한다.

### 6.4 편집 진입점과 두 PUT의 원자성 (핵심 결정)

**결정 D-F. 진입점은 헤더 버튼 **하나**(공유), 저장은 **문서별 독립 PUT 2회**, 원자성은 **보장하지 않되 부분 실패를 정직하게 보고**한다.**

근거:
- 사용자에게 "개념 편집"과 "실습 편집"을 따로 켜게 하는 것은 한 화면 한 작업 흐름을 인위적으로 쪼갠다. 진입점은 하나여야 한다.
- 반대로 저장을 **원자화하려면** 두 문서를 받는 통합 엔드포인트와 **통합 토큰**이 필요한데, 그러면 §2.5에서 분리한 토큰이 다시 합쳐진다 — 개념만 고친 저장이 노트북 토큰을 밀고, 그 반대도 성립한다. 원자성을 얻는 대가로 §2.5가 푼 문제를 되살리는 거래는 손해다.
- 두 문서는 서로 다른 git 파일·서로 다른 DB 테이블이며, 한쪽만 저장돼도 **각각은 유효한 문서**다. 개념 저장 성공 + 노트북 저장 실패는 데이터 부정합이 아니라 "작업 절반 완료"다.

저장 알고리즘:

```
onSave():
  conceptDirty  = deepEqual(builtConcept,  loadedConcept)  === false
  notebookDirty = deepEqual(builtNotebook, loadedNotebook) === false

  if (!conceptDirty && !notebookDirty) → 편집 종료(네트워크 0회)

  if (conceptDirty):
      resp = await putConcept(...)          // 실패 → 중단. 노트북 PUT 미발사.
      setConcept(resp.concept); setConceptToken(resp.updated_at)

  if (notebookDirty):
      try  resp = await putNotebook(...)
           setNotebook(resp.notebook); setNotebookToken(resp.updated_at)
      catch:
           // 개념은 이미 저장됨 — 편집 모드를 닫지 않는다
           banner: "개념은 저장되었습니다. 실습 저장에 실패했습니다: {사유}"
           return (editing 유지, 노트북 초안 유지)

  편집 종료
```

핵심 성질:
1. **dirty 검사로 흔한 경우는 PUT 1회**가 된다 → 부분 실패 표면이 대부분의 세션에서 0.
2. **개념 먼저** 저장한다. 개념 실패 시 노트북 PUT을 아예 보내지 않아 "노트북만 저장됨" 상태가 생기지 않는다(순서 고정이 상태 공간을 절반으로 줄인다).
3. 부분 실패 시 **편집 모드를 유지**하고 성공한 쪽의 토큰만 갱신한다 → 사용자가 "다시 저장"을 누르면 성공한 개념은 dirty가 아니므로 노트북만 재시도된다. 이것이 재시도를 자동으로 멱등하게 만든다.
4. 배너 문구는 **어느 쪽이 저장됐는지 명시**한다. "저장 실패"로만 표시하면 사용자가 개념 변경분까지 다시 입력한다.

`describeSaveError`는 노트북 코드(`NOTEBOOK_INVALID`·`NOTEBOOK_LOCKED_FIELD_MODIFIED`·`NOTEBOOK_NOT_FOUND`)를 추가로 매핑한다. 특히 `NOTEBOOK_LOCKED_FIELD_MODIFIED`는 "편집할 수 없는 영역(코드·빈칸·출력)이 변경된 상태로 전송되었습니다. 페이지를 새로고침한 뒤 다시 시도하세요."로 안내한다.

### 6.5 편집 모드 안내 문구

기존 개념 편집 배너에 한 문장 추가:

> 실습(우측)은 **설명 문구·학습 목표·힌트**만 편집합니다. 코드·빈칸·블록·출력은 잠금입니다 — 출력은 실제 실행 결과여야 하는데 브라우저에서는 코드를 실행할 수 없기 때문입니다.

잠금 이유를 UI에 명시하는 이유: "왜 코드는 못 고치나"는 반드시 나올 질문이고, 답을 문서에만 두면 같은 요청이 반복된다.

---

## 7. 열린 질문 처리 (명세 §17 규약 — 채택안 + 근거 1줄)

| 질문 | 채택 | 근거 |
|---|---|---|
| 노트북 신규 생성(개념 전용 → 실습형 전환) | 슬라이스4 범위 밖, 404 `NOTEBOOK_NOT_FOUND` | 새 노트북은 코드 셀 저작이 필수인데 코드 저작이 잠겨 있어 빈 노트북만 만들 수 있다 — 무의미. |
| 코드 셀 순서 변경 | 금지 | 흐름형 노트북의 상태 승계 전제를 깬다(`SectionPractice`의 선행 컨텍스트). |
| `static_output` 편집을 "검수자 책임"으로 열어줄지 | 금지 유지 | 책임 위임은 불변식을 지키지 못한다 — 실측 대조 수단 자체가 클라이언트에 없다. 출력 수정은 저작 파이프라인(재실행 → 픽스처 갱신 → 재시드)이 소유. |
| `content_version` 증분 | 미증분 | 개념 D4와 동일 — 버전은 발행 단위. |
| 감사 로그 action 이름 | `notebook_edited` | 개념의 `content_edited`와 구분해 어느 문서가 바뀌었는지 로그만으로 식별 가능하게. |

---

## 8. 구현자별 검증 항목

### 8.1 backend-engineer

- [ ] `PUT /lessons/{key}/notebook`이 learner 토큰에 403, 비인증에 401/403을 반환한다.
- [ ] `published` 레슨에 409 `EDIT_FORBIDDEN_STATUS`.
- [ ] `expected_updated_at`을 **1회 저장 후 재사용**하면 409 `EDIT_CONFLICT`가 난다 → **`notebooks.updated_at` 명시 갱신(D-C)이 실제로 동작함을 증명하는 테스트**. 이것이 빠지면 낙관적 잠금이 조용히 무력화된다.
- [ ] **개념 저장 → 노트북 저장 → 개념 재저장**이 같은 개념 토큰으로 성공한다(토큰 분리 D-A/D-B 검증). 실패하면 `lessons` 행을 어디선가 쓰고 있다는 뜻.
- [ ] `static_output`을 1글자 바꿔 PUT하면 422 `NOTEBOOK_LOCKED_FIELD_MODIFIED`, `detail.changes[0].path`가 정확한 변형을 가리킨다.
- [ ] GET → 무변경 PUT → GET이 **byte-identical 문서**를 반환한다(왕복 무손실).
- [ ] 무변경 PUT 후 `notebook.json` 파일이 **git diff 0**이다(정준 직렬화 §4.3/§5.2 검증).
- [ ] `content_dir`를 쓰기 불가로 만들고 PUT → 507 + **DB 무변경**(`get_notebook_doc` 결과가 이전과 동일).
- [ ] markdown 셀 삭제 후 해당 `cells` 행이 사라지고, `binds_cells`가 참조 중이면 422로 막힌다.
- [ ] `viewer=None`으로 부른 `get_notebook_doc`에 `updated_at` 키가 **없다** → `seed.py` 왕복 검증 통과.
- [ ] `seed.py`가 추출된 공용 writer를 쓰도록 리팩터한 뒤에도 **전체 재시드 왕복 검증이 그대로 통과**한다.

### 8.2 frontend-engineer

- [ ] 비편집 모드에서 노트북 렌더가 **DOM·스타일 무변경**(학습자 화면 회귀 0).
- [ ] 편집 모드에서 슬롯·팔레트 클릭이 배치를 일으키지 않는다.
- [ ] study ↔ problem 모드를 왕복해도 입력한 `learning_objective`·`source` 편집분이 남아 있다(§6.3 스냅샷 규약).
- [ ] 구현 탭(`ImplementationTabs`)을 전환했다 돌아와도 `hints` 편집분이 남아 있다.
- [ ] 아무것도 고치지 않고 저장 → **네트워크 요청 0회**, 편집 모드 종료.
- [ ] 개념만 고치고 저장 → `putConcept` 1회만 발사.
- [ ] 노트북 PUT을 강제 실패시켰을 때(개념은 성공) 배너가 "개념은 저장됨 / 실습 실패"를 구분해 표시하고 편집 모드가 유지되며, 재저장 시 노트북만 재시도된다.
- [ ] `LockBadge`가 셀당 1개만 보인다(§1.3).

### 8.3 ai-compiler-engineer

- [ ] `verify.ts`의 결정론 매칭 계약(정규화 규칙 `\s+ → " "` + trim)이 백엔드 V12/V13 이식본과 **동일 정규화**를 쓴다. 다르면 프론트에서 통과하는 셀이 저장에서 반려되거나 그 반대가 된다.

### 8.4 qa-integration

- [ ] **`cell.ts`/`CodeSkeleton.buildSegments`(TS 원본) ↔ `validate_notebook` V12/V13(Python 이식본) 교차검증** — 실제 콘텐츠 픽스처 전량을 양쪽에 통과시켜 판정이 100% 일치함을 확인한다. 이 두 구현의 드리프트가 이 기능의 최대 리스크다.
- [ ] `NotebookEditResponse.notebook` ↔ 이어지는 `GET /lessons/{key}/notebook` ↔ `notebook.json` 파일 — **삼자 deep-equal**(단 응답/GET의 편집자 한정 `updated_at` 키 제외).
- [ ] 편집 저장 → 재시드 → 재조회에서 편집분이 보존된다(D7 무손실 승계).
- [ ] `Stack` enum 4경계면(TS `types.ts` · Pydantic `schemas.py` · DB CHECK · 검증 V15)이 여전히 문자열 집합으로 일치한다.

---

## 9. 계약 갱신 이력

- 2026-07-20 — 최초 확정(슬라이스4). 잠금 정책·토큰 분리(D-A~D-D)·잠금 diff 하드 반려(D-E)·2 PUT 비원자 저장(D-F).
