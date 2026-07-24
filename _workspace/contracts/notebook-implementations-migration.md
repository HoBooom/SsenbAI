# 계약: notebook.json `frameworks{}` → `implementations[]` 이관

- 정본 근거: `docs/content-schema.md` §4.0(3차 개정 2026-07-12), §4.1, §4.2, §8
- 상태: **확정(구현 착수 가능)**. 이 문서가 이관 범위의 단일 진실 원천이다.
- 영향 모듈: `frontend` · `backend` · `engine` · `_workspace/content` 픽스처
- 미포함(건드리지 말 것): `CellVariant` 페이로드 필드(`full_solution`/`slots`/`block_split`/`distractors`/`static_output`/`reveal_on_complete`/`hints`), `Difficulty` enum, `golden_outputs`(P-Gate 자산 — §0.1), `concept.json`의 `code_illustration.framework`·`flow.code.framework`(개념 본문 축이며 실습 구현 축과 무관, §8 단언 12가 `framework=="numpy"`를 요구 — 그대로 둔다).

---

## 0. 결정 요약

| # | 결정 | 근거 |
|---|------|------|
| D1 | `Stack`(19종 enum)·`ImplementationRole`·`Implementation` 신설. 레거시 `Framework`·`CodeCell.frameworks`는 **완전 제거**(deprecated 유지 ✗) | 유일 저작분이 1개이고 픽스처를 함께 이관하므로 이중 형태를 런타임에 남길 이유가 없다. 남기면 프론트 컴포넌트가 두 축을 동시에 알게 되어 §4.0의 "구현 개수로 자동 분기"가 성립하지 않는다 |
| D2 | DB: `cell_variants.framework` → `stack`, `role`·`position`·`archived` 컬럼 추가. 별도 `cell_implementations` 테이블은 **채택하지 않음** | 아래 §2.4 참조 |
| D3 | 레거시 정규화는 **시드의 픽스처 로드 지점 1회**. API 응답·프론트·엔진은 `implementations[]`만 안다 | 왕복 무손실 검증(§2.5)이 "정규화된 픽스처 ↔ API 응답"을 비교해야 성립 |
| D4 | cv 픽스처는 **저장소에서 기계 변환**. `tensorflow`는 `archived_implementations[]`로 이동(보존·미렌더) | 코드에 스택 이름을 하드코딩하지 않고 보존 요구를 만족하는 유일한 지점이 데이터다. §4.0 이관 규칙 + 게이트 단언 1의 "TF는 MVP 기본 탭 제외" 동시 충족 |
| D5 | 구현 선택 상태는 **셀별(cell-scoped)**. `PracticePane`의 전역 framework state 폐기 | §4.0 — 셀마다 구현 개수·스택이 다르므로 전역 축이 성립하지 않는다 |
| D6 | `variants.hard`는 **선택**(scratch 2변형 허용). 부재 시 `medium` 폴백 서빙 | §4.2 변형 수 정책(역할별 차등) |
| D7 | 진도·검증 경로의 `framework` 필드도 `stack`으로 개명(`user_cell_state`, `VerifyRequest`, `ProgressUpdate`, engine `ValidateRequest`/`BlockVerifyResponse`) | 프론트가 stack을 보내므로 경계면 전체가 같은 축이어야 한다. 잔존 `framework`는 즉시 CHECK 위반을 낸다 |

### 0.1 리더 판단 요청 — 계약 충돌 1건

`docs/content-schema.md` **§8 게이트 단언 1**은 아직 "모든 코드 셀에 `numpy`·`pytorch` 변형이 모두 존재"를 요구한다(2차 개정 문구). 이는 §4.0 3차 개정("numpy·pytorch 필수 2종은 딥러닝 계열에만 맞는 계약이었으므로 폐기·일반화")과 정면 충돌하며, 이 충돌이 그대로 있으면 python/pandas/sql 트랙 노트북은 저작 즉시 게이트 반려된다(= 이번 이관의 목적 자체가 무산).

- 3차 개정 의도: `implementations[]` ≥ 1, `stack` ∈ 등록 enum, `role` ∈ {practice, scratch}, practice 3변형·scratch 2변형+, 탭 병기는 렌더 대상 구현 ≤ 2.
- 2차 개정 잔존 문구: numpy·pytorch 필수, tensorflow 선택.

**양쪽을 병기해 둔다. 어느 쪽을 §8 단언 1의 정본으로 삼을지는 리더 결정 사항이며, 이 문서는 코드 계약만 확정한다.** 단, 코드에는 어느 쪽도 하드코딩되지 않으므로(스택별 필수 검사는 게이트 스크립트의 몫) 구현 착수는 이 결정을 기다리지 않아도 된다.

---

## 1. TypeScript 타입 (정본)

`frontend/src/lib/types.ts` — 아래 블록으로 기존 `Framework`/`FrameworkVariants`/`CodeCell` 정의를 교체한다.

```ts
export type Difficulty = "easy" | "medium" | "hard";

/** 등록 스택 enum — content-schema §4.0. 미등록 스택은 게이트 반려. */
export type Stack =
  | "python"
  | "numpy"
  | "pandas"
  | "sql"
  | "matplotlib"
  | "sklearn"
  | "xgboost"
  | "pytorch"
  | "torchvision"
  | "transformers"
  | "openai_compat_api"
  | "diffusers"
  | "gymnasium"
  | "dockerfile"
  | "yaml"
  | "cli"
  | "onnx"
  | "cpp";

/** practice = 실무(기본, 3변형 필수) / scratch = 원리(easy·medium 2변형 허용) */
export type ImplementationRole = "practice" | "scratch";

export interface Slot {
  id: string;
  answer: string;
}

export interface BlockSplit {
  blocks: string[];
}

/** 변경 없음 — 이관 대상 아님 */
export interface CellVariant {
  full_solution: string;
  slots: Slot[];
  block_split: BlockSplit;
  distractors?: string[]; // medium only
  static_output: string;
  reveal_on_complete: boolean;
  hints?: string[];
}

/**
 * 코드 셀의 구현 1개. hard는 선택(§4.2 — role:"scratch"는 easy·medium 2변형 허용).
 * hard 부재 시 서빙은 medium 폴백(resolveVariant).
 */
export interface Implementation {
  stack: Stack;
  role: ImplementationRole;
  variants: {
    easy: CellVariant;
    medium: CellVariant;
    hard?: CellVariant;
  };
}

export interface MarkdownCell {
  id: string;
  type: "markdown";
  source: string;
}

export interface CodeCell {
  id: string;
  type: "code";
  intentional_error: boolean;
  learning_objective: string;
  /** 1개 이상. 배열 순서 = 탭 표시 순서(§4.0). 길이 1이면 탭 없음. */
  implementations: Implementation[];
  /**
   * 렌더하지 않고 보존만 하는 구현(이관 유예분). 렌더러는 이 필드를 읽지 않는다.
   * 부재가 기본 — 빈 배열로 저작하지 않는다.
   */
  archived_implementations?: Implementation[];
}

export type NotebookCell = MarkdownCell | CodeCell;

export interface Notebook {
  schema_version: string;
  cells: NotebookCell[];
}
```

검증/진도 타입의 `framework: Framework` → `stack: Stack` 개명(같은 파일):

```ts
export interface VerifyRequest {
  notebook_id: string;
  cell_id: string;
  stack: Stack;
  difficulty: Difficulty;
  placements: string[];
}

export interface BlockVerifyResponse {
  cell_id: string;
  difficulty: Difficulty;
  stack: Stack;
  correct: boolean;
  slot_results: SlotResult[];
  outputs: VerifyOutput[];
  reveal_on_complete: boolean;
  meta: { deterministic: true; llm_cost_usd: 0 };
}

export interface ProgressDoc {
  completed_lessons: string[];
  cell_states: Record<
    string,
    { stack: Stack; difficulty: Difficulty; correct_at: string }
  >;
  section_states?: Record<string, { status: SectionProgressStatus; updated_at: string }>;
}

export interface ProgressUpdate {
  lesson_id: string;
  cell_id: string;
  stack: Stack;
  difficulty: Difficulty;
  correct: true;
}
```

신규 헬퍼 (`frontend/src/lib/cell.ts`에 추가 — 기존 `getPositions`/`getPaletteBlocks`는 변경 없음):

```ts
/** §4.2 hard 폴백: hard 미저작 구현은 hard 회차에 medium을 서빙한다. */
export function resolveVariant(impl: Implementation, difficulty: Difficulty): CellVariant {
  return impl.variants[difficulty] ?? impl.variants.medium;
}

/** 폴백이 일어난 회차인지 — UI 안내 문구 표시에만 사용(검증 판정에는 영향 없음). */
export function isFallbackVariant(impl: Implementation, difficulty: Difficulty): boolean {
  return impl.variants[difficulty] === undefined;
}
```

> **주의:** `resolveVariant`가 폴백을 쓴 경우에도 서버에 보내는 `difficulty`는 학습자가 있는 회차(`hard`) 그대로다. 서버는 §3.2 규칙으로 동일 폴백을 적용하므로 양쪽 판정이 일치한다.

---

## 2. DB 스키마

### 2.1 `cell_variants` 변경

| 변경 | 내용 |
|------|------|
| 컬럼 개명 | `framework varchar(20)` → `stack varchar(24)` |
| 컬럼 추가 | `role varchar(10) NOT NULL DEFAULT 'practice'` |
| 컬럼 추가 | `position integer NOT NULL DEFAULT 0` — 같은 셀 안 구현 표시 순서(= JSON 배열 인덱스) |
| 컬럼 추가 | `archived boolean NOT NULL DEFAULT false` — true면 `implementations[]`가 아니라 `archived_implementations[]`로 직렬화 |
| CHECK 교체 | `ck_cell_variants_framework` DROP → `ck_cell_variants_stack`: `stack IN ('python','numpy','pandas','sql','matplotlib','sklearn','xgboost','pytorch','torchvision','transformers','openai_compat_api','diffusers','gymnasium','dockerfile','yaml','cli','onnx','cpp')` |
| CHECK 추가 | `ck_cell_variants_role`: `role IN ('practice','scratch')` |
| UNIQUE 개명 | `uq_cell_variants_cell_id_framework_difficulty` → `uq_cell_variants_cell_id_stack_difficulty` on `(cell_id, stack, difficulty)` |
| 인덱스 추가 | `ix_cell_variants_cell_id_position` on `(cell_id, position)` — 노트북 직렬화 시 구현 순서 조회 |
| 불변 | `difficulty` CHECK, 페이로드 컬럼 전부 |

`varchar(24)`인 이유: 최장 스택명 `openai_compat_api`(17자)에 여유. 20도 충분하나 여유 폭을 둔다.

### 2.2 `user_cell_state` 변경

| 변경 | 내용 |
|------|------|
| 컬럼 개명 | `framework` → `stack varchar(24)` |
| CHECK 교체 | `ck_user_cell_state_framework` DROP → `ck_user_cell_state_stack`(§2.1과 동일 19종 목록) |
| UNIQUE 개명 | `uq_user_cell_state_user_id_cell_id_framework_difficulty` → `..._user_id_cell_id_stack_difficulty` on `(user_id, cell_id, stack, difficulty)` |

`role`/`position`/`archived`는 진도에 불필요하므로 추가하지 않는다(진도는 "어느 구현으로 풀었는가"만 기록).

### 2.3 alembic 리비전 계획

현재 head = `0010`(`0010_diagnostics.py`, down_revision `0009`). 신규 **`0011_cell_implementations.py`**, `down_revision = "0010"`.

upgrade 순서(단일 리비전, 트랜잭션 1개):

1. `cell_variants`: `ALTER COLUMN framework TYPE varchar(24)` → `ALTER TABLE ... RENAME COLUMN framework TO stack`
2. `cell_variants`: `role`·`position`·`archived` ADD COLUMN(위 DEFAULT로 기존 행 자동 백필)
3. 기존 행 데이터 마이그레이션(아래 §2.3.1)
4. 제약 DROP/ADD, UNIQUE·INDEX 재정의
5. `user_cell_state`: 타입 확장 → RENAME → CHECK/UNIQUE 재정의

downgrade는 역순으로 완전 가역하게 작성한다. 단 **19종 → 3종으로 되돌릴 때 신규 스택 행이 있으면 CHECK가 실패**하므로, downgrade 선두에 `DELETE FROM cell_variants WHERE stack NOT IN ('numpy','pytorch','tensorflow')` + 동일 조건 `user_cell_state` DELETE를 넣고 주석으로 파괴적임을 명시한다(개발 전용 경로).

#### 2.3.1 기존 행 데이터 마이그레이션 규칙 (SQL, 스택 이름은 이 리비전 안에서만 등장)

```sql
-- role: numpy는 원리(scratch), 그 외는 실무(practice) — content-schema §4.0 이관 규칙
UPDATE cell_variants SET role = CASE WHEN stack = 'numpy' THEN 'scratch' ELSE 'practice' END;

-- position: 구 FRAMEWORK_ORDER = (numpy, pytorch, tensorflow)를 그대로 보존
UPDATE cell_variants SET position = CASE stack
    WHEN 'numpy' THEN 0 WHEN 'pytorch' THEN 1 WHEN 'tensorflow' THEN 2 ELSE 0 END;

-- archived: tensorflow는 보존·미렌더(§4.0 이관 규칙 + 게이트 단언 1)
UPDATE cell_variants SET archived = (stack = 'tensorflow');
```

> 이 세 UPDATE는 **1회성 이관 스크립트이며 애플리케이션 코드가 아니다.** "코드에 스택 이름을 하드코딩하지 않는다"는 제약은 런타임 경로(직렬화·렌더·검증)에 적용되며, 과거 데이터에 의미를 부여하는 마이그레이션은 예외다. 이관 이후의 `role`/`position`/`archived`는 전적으로 저작 데이터가 결정한다.
> 실무적으로 시드 재실행이 모든 행을 픽스처 값으로 덮어쓰므로 이 UPDATE는 시드를 돌리지 않는 환경을 위한 안전망이다.

### 2.4 채택하지 않은 대안 — 별도 `cell_implementations` 테이블

`(cell_id, stack, role, position, archived)`를 별도 테이블로 정규화하고 `cell_variants.implementation_id`를 FK로 두는 안이 더 정규적이다(`role`/`position`/`archived`가 난이도마다 반복 저장되는 이상현상 제거).

**채택하지 않은 이유:** (a) `cell_variants`의 FK 축이 바뀌어 `execution_proxy.validate_cell`의 단일 행 조회가 조인으로 바뀌고 기존 쿼리·테스트 전반이 흔들린다 — 이관 범위 대비 blast radius 과다. (b) 유일한 writer가 시드이며 시드는 한 구현의 3난이도에 항상 동일한 `role`/`position`/`archived`를 쓴다. (c) 왕복 무손실 검증이 불일치를 즉시 잡는다.

**대신 불변식을 명문화한다:** 같은 `(cell_id, stack)`의 모든 행은 `role`·`position`·`archived`가 동일해야 한다. 시드는 적재 직후 이를 단언하고(§4.2 검증 항목), 위반 시 실패한다. P-Gate 이후 구현 메타데이터가 늘어나면 이 안을 재검토한다.

---

## 3. 백엔드

### 3.1 응답 shape — `GET /lessons/{lesson_id}/notebook`

`app/domains/curriculum/service.py`의 코드 셀 조립부(현재 229행 `"frameworks": {...}`)를 교체한다.

- `FRAMEWORK_ORDER` 상수 **삭제**. 순서는 상수가 아니라 `CellVariant.position` ASC(동률 시 `stack` ASC)로 결정한다.
- `DIFFICULTY_ORDER`는 유지(변형 키 순서 보존).
- `variant_to_dict`는 **변경 없음**.
- `archived_implementations`는 archived 행이 1개 이상일 때만 키를 넣는다(없으면 키 자체를 생략 — 왕복 diff 보호).

실제 직렬화 형태:

```json
{
  "schema_version": "notebook.v1",
  "cells": [
    { "id": "cell-intro", "type": "markdown", "source": "## CIFAR-10 …" },
    {
      "id": "cell-train",
      "type": "code",
      "intentional_error": false,
      "learning_objective": "학습 루프 구성(블록 배치)",
      "implementations": [
        {
          "stack": "numpy",
          "role": "scratch",
          "variants": {
            "easy": {
              "full_solution": "for epoch in range(N):\n    grad = backward(loss)\n    w -= lr * grad",
              "slots": [{ "id": "s1", "answer": "w -= lr * grad" }],
              "block_split": { "blocks": ["w -= lr * grad"] },
              "static_output": "epoch 0 loss=2.31",
              "reveal_on_complete": false,
              "hints": ["가중치를 음의 그래디언트 방향으로 갱신"]
            },
            "medium": { "…": "CellVariant 전체" },
            "hard": { "…": "CellVariant 전체" }
          }
        },
        {
          "stack": "pytorch",
          "role": "practice",
          "variants": { "easy": {}, "medium": {}, "hard": {} }
        }
      ],
      "archived_implementations": [
        {
          "stack": "tensorflow",
          "role": "practice",
          "variants": { "easy": {}, "medium": {}, "hard": {} }
        }
      ]
    }
  ]
}
```

구현 1개 셀은 `implementations`가 원소 1개이고 `archived_implementations` 키가 없다.

### 3.2 검증 프록시 — `POST /notebooks/{id}/cells/{cid}/validate`

`app/domains/execution_proxy/`:

- `schemas.py`: `Framework` import 제거, `VerifyRequest.framework` → `stack: Stack`. `Stack`은 `app/domains/curriculum/schemas.py`에 `Literal[...19종]`으로 신설(`Framework` Literal은 삭제).
- `service.py:50-61`: `CellVariant.framework == req.framework` → `CellVariant.stack == req.stack`, **그리고 `CellVariant.archived.is_(False)` 조건 추가**(보존된 미렌더 구현은 검증 대상이 아니다 — 요청이 오면 404).
- **hard 폴백(§4.2)**: `difficulty == "hard"` 행이 없으면 `medium` 행을 재조회해 사용한다. 응답의 `difficulty`는 요청값(`hard`)을 그대로 echo한다(진도는 학습자가 있는 회차로 기록되어야 한다). medium도 없으면 기존대로 404 `VARIANT_NOT_FOUND`.
- engine 위임 payload: `"framework": req.framework` → `"stack": req.stack`.

`engine/`:

- `app/schemas.py`: `Framework` Literal → `Stack` Literal(19종), `ValidateRequest.framework`·`BlockVerifyResponse.framework` → `stack`.
- `app/matcher.py:verify_placement`: 파라미터·응답 필드 개명만. **판정 로직은 한 줄도 바뀌지 않는다**(엔진은 stack을 판정에 쓰지 않고 echo만 한다).
- `app/main.py:38`: 인자 개명.

### 3.3 진도 — `PUT /me/progress`, `GET /me/progress`

- `app/domains/progress/schemas.py`: `CellState.framework`·`ProgressUpdate.framework` → `stack: Stack`.
- `app/domains/progress/models.py`: `UserCellState.framework` → `stack`, CHECK/UNIQUE 이름·컬럼 교체(§2.2).
- `app/domains/progress/service.py:56`(직렬화)·`:128`(upsert values)·`:136`(`index_elements`) → `stack`.

### 3.4 시드 — 레거시 정규화 지점 (D3)

`backend/scripts/seed.py`. **정규화 함수는 픽스처 로드 직후 1회 적용되며, 적재와 왕복 검증이 같은 정규화 결과를 본다.** 이것이 왕복 무손실을 성립시키는 유일한 배치다(§4.2 참조).

```python
# seed.py — 레거시 어댑터. 저장소의 모든 픽스처가 implementations[]로 이관되면 통째로 삭제한다.
_LEGACY_FRAMEWORK_ORDER = ("numpy", "pytorch", "tensorflow")
_LEGACY_ROLE = {"numpy": "scratch"}  # 그 외 전부 practice — content-schema §4.0 이관 규칙


def normalize_notebook_doc(doc: dict) -> dict:
    """입력 2형태(frameworks{} | implementations[]) → 내부 1형태(implementations[]).

    이미 implementations[]인 문서는 그대로 반환한다(무연산). frameworks{}만 있는
    문서는 등록 순서대로 배열화하되 archived 판단은 하지 않는다 — 어떤 구현을
    보존·미렌더로 둘지는 저작 결정이며 코드가 추측하지 않는다(§4.0 D4).
    """
```

규칙:

| 입력 | 출력 |
|------|------|
| `cell.implementations`가 있음 | 그대로 통과. `frameworks` 키가 함께 있으면 **에러로 중단**(이중 형태 금지) |
| `cell.frameworks`만 있음 | `implementations[]`로 변환. 순서 = `_LEGACY_FRAMEWORK_ORDER` 중 존재하는 것, 그 뒤 미등록 키를 알파벳 순. `role` = `_LEGACY_ROLE.get(stack, "practice")`. `archived_implementations`는 생성하지 않음 |
| 둘 다 없음(markdown 셀) | 무연산 |
| `stack`이 19종 enum 밖 | 에러로 중단(게이트 반려 = 시드 실패) |

적재 루프(현재 372행)는 다음으로 바뀐다:

```python
for pos, impl in enumerate(cell_doc.get("implementations", [])):
    _upsert_impl(db, cell, impl, position=pos, archived=False)
for pos, impl in enumerate(cell_doc.get("archived_implementations", [])):
    _upsert_impl(db, cell, impl, position=pos, archived=True)
```

`_upsert_impl`은 기존 variant upsert와 동일하되 `stack=impl["stack"]`, `role=impl["role"]`, `position`, `archived`를 함께 쓴다. `position`은 두 배열 각각에서 0부터 매겨진다(직렬화도 배열별로 정렬하므로 충돌 없음).

**프루닝**: 픽스처에서 사라진 구현·변형 행은 삭제해야 한다(기존 레슨 프루닝 주석 242행과 같은 이유 — 미프루닝 시 왕복 diff가 깨진다). cv 픽스처 이관 후 재시드하면 `framework='tensorflow'` 행이 `stack='tensorflow', archived=true`로 갱신되므로 이 케이스는 프루닝 없이도 통과하지만, 셀별로 픽스처에 없는 `(stack, difficulty)` 조합을 DELETE하는 루프를 넣어 일반화한다.

---

## 4. 콘텐츠 픽스처 — `_workspace/content/cv/image-classifier-cnn/notebook.json`

### 4.1 결정

저장소의 픽스처를 **기계 변환해 커밋한다**(런타임 폴백에 의존하지 않는다). 셀 8개 각각:

- `frameworks.numpy` → `implementations[0] = {stack:"numpy", role:"scratch", variants:{…그대로}}`
- `frameworks.pytorch` → `implementations[1] = {stack:"pytorch", role:"practice", variants:{…그대로}}`
- `frameworks.tensorflow` → `archived_implementations[0] = {stack:"tensorflow", role:"practice", variants:{…그대로}}`
- `variants` 내부는 **한 글자도 바꾸지 않는다**. 키 순서도 보존(`easy`, `medium`, `hard`).

### 4.2 근거

1. **보존 요구 충족**: §4.0은 "tensorflow 구현은 보존·미렌더"라 했다. 파일에서 삭제하면 보존이 깨지고, `implementations[]`에 남기면 3-way 탭이 렌더되어 게이트 단언 1("TF는 MVP 기본 탭 제외")과 §4.0("구현 2개 = 탭 병기")을 동시에 위반한다. 별도 배열이 두 요구를 동시에 만족하는 유일한 배치다.
2. **하드코딩 회피**: `archived_implementations`는 스택 이름을 모르는 순수 구조적 필드다. "무엇을 미렌더할지"는 데이터가 말하고 코드는 배열을 읽을 뿐이다. 대안이었던 "렌더러가 tensorflow를 걸러낸다"는 명시적 제약 위반이며, "시드가 tensorflow를 archived로 추론한다"도 코드에 스택 이름을 남긴다(§3.4에서 런타임 어댑터가 archived 판단을 하지 않는 이유).
3. **왕복 무손실 유지**: 픽스처가 정본 형태이므로 `deep_diff(API 응답, 픽스처)`가 그대로 0이 된다. 픽스처를 구 형태로 두고 시드에서만 변환하면 API는 `implementations[]`를, 픽스처는 `frameworks{}`를 갖게 되어 deep-diff가 셀 8개 × 양방향으로 터진다. §3.4의 "정규화 결과를 적재와 검증이 함께 본다"는 배치는 *다른 미이관 픽스처*를 위한 안전망이지 cv 픽스처의 해법이 아니다.
4. **numpy=scratch / pytorch=practice**: §4.0 이관 규칙의 명시 지시("numpy면 scratch 판단, 그 외 practice"). 이 레슨의 numpy 구현은 실제로 원리 재현(수동 forward/backward)이므로 규칙과 내용이 일치한다.
5. **탭 병기 정당성**: 남는 2구현(numpy scratch ↔ pytorch practice)은 §4.0이 탭 병기 예시로 직접 든 조합("④DL 학습 루프 numpy↔pytorch")이다. 다만 §4.0은 원리/실무를 **별도 셀 순차 배치**하는 것을 기본으로 삼으므로, 이 레슨을 장기적으로 순차 배치로 재저작할지는 **콘텐츠 부채**로 남긴다 — 이관 범위 밖이며 `notes.md`에 기록한다.

### 4.3 저작 측 후속 작업(이관과 별개, 차단하지 않음)

- `_workspace/content/cv/image-classifier-cnn/notes.md`에 기록: (a) 탭 병기 사유(numpy↔pytorch 셀 단위 1:1), (b) tensorflow 보존·미렌더 상태, (c) 순차 배치 재저작 검토 부채.
- 게이트 warning 처리 및 검수 승인은 §4.0의 탭 셀 절차(math HTML viz 예외와 동일 패턴)를 따른다.

---

## 5. 프론트엔드 — 파일:함수 단위 변경 지시

### 5.1 `components/notebook/FrameworkTabs.tsx` → `ImplementationTabs.tsx`(파일 개명)

- 3종 하드코딩 상수 `FRAMEWORKS` **삭제**. 탭 목록은 props로 받은 `implementations`에서 생성한다.
- 새 시그니처:
  ```ts
  export function ImplementationTabs({
    implementations,
    activeIndex,
    onChange,
  }: {
    implementations: Implementation[];
    activeIndex: number;
    onChange: (index: number) => void;
  })
  ```
- **`implementations.length < 2`이면 `null` 반환**(§4.0 자동 분기 — 모드 플래그 없음).
- 라벨: `stack` 값의 표시명 매핑 테이블을 이 파일에 둔다(`{numpy:"NumPy", pytorch:"PyTorch", …}`, 미등록 키는 `stack` 원문 폴백). **이는 i18n성 표시 문자열이지 동작 분기가 아니다** — 이 테이블에 없는 스택도 정상 렌더돼야 한다.
- `role === "scratch"`인 탭에는 보조 라벨("원리")을 덧붙인다.

### 5.2 `components/notebook/PracticePane.tsx`

- `const [framework, setFramework] = useState<Framework>("pytorch")` **삭제**(D5 — 전역 축 폐기).
- 헤더의 `<FrameworkTabs …/>` **삭제**. 탭은 셀 헤더로 내려간다.
- 구현 선택 상태를 셀별로 보관하고 study↔problem 모드 전환 간 유지한다:
  ```ts
  const [implByCell, setImplByCell] = useState<Record<string, number>>({});
  const pickImpl = (cellId: string, index: number) =>
    setImplByCell((m) => ({ ...m, [cellId]: index }));
  ```
  `StudyView`/`ProblemView`에 `implByCell`·`pickImpl`을 내려준다. 미지정 셀은 인덱스 0.

### 5.3 `components/notebook/StudyView.tsx`

- props `framework: Framework` → `implByCell: Record<string, number>` + `onPickImpl: (cellId: string, i: number) => void`.
- 50행 `const variant = cell.frameworks[framework].variants.easy;` →
  ```ts
  const impl = cell.implementations[implByCell[cell.id] ?? 0] ?? cell.implementations[0];
  const variant = impl.variants.easy;
  ```
- 각 코드 셀 헤더(`In [n]` 줄과 `learning_objective` 사이)에 `<ImplementationTabs …/>`를 렌더한다. 구현 1개면 컴포넌트가 스스로 `null`을 반환하므로 조건 분기 불필요.
- `archived_implementations`는 **읽지 않는다**.

### 5.4 `components/notebook/ProblemView.tsx`

- props `framework` 제거, `implByCell`·`onPickImpl` 추가.
- 99행 `key={`${cell.id}:${framework}:${active}`}` → `key={`${cell.id}:${implIndex}:${active}`}` (구현 전환 시 배치 상태가 리셋되어야 하므로 key에 남긴다).
- `BlockCell`에 `framework` 대신 `implementation`(선택된 `Implementation` 객체)과 `onPickImpl`을 넘긴다.
- 졸업 로직(`solved`/`unlocked`/`NEXT`)은 **변경 없음**. 구현 선택은 졸업 축이 아니다 — 한 셀을 어느 구현으로 풀든 그 셀은 해당 난이도에서 solved다(현행 framework 동작과 동일한 시맨틱 유지).

### 5.5 `components/notebook/BlockCell.tsx`

- props: `framework: Framework` → `implementation: Implementation`, `implementations: Implementation[]`, `activeImplIndex: number`, `onPickImpl: (i: number) => void`.
- 41행 `const variant = cell.frameworks[framework].variants[difficulty];` →
  ```ts
  const variant = resolveVariant(implementation, difficulty);
  ```
- 48행 셔플 시드 `hashString(`${cell.id}:${framework}:${difficulty}`)` → `hashString(`${cell.id}:${implementation.stack}:${difficulty}`)`. **`stack`을 쓰고 배열 인덱스를 쓰지 않는다** — 인덱스는 저작 순서가 바뀌면 변하지만 셔플 배치는 안정적이어야 한다.
- 셀 헤더(`셀 {index+1}` 줄 우측, 상태 뱃지 앞)에 `<ImplementationTabs implementations={implementations} activeIndex={activeImplIndex} onChange={onPickImpl} />`.
- `runVerify`: `verifyCell({… stack: implementation.stack …})`, `putProgress({… stack: implementation.stack …})`.
- `isFallbackVariant(implementation, difficulty)`가 true면 "이 구현은 원리 확인용이라 hard 대신 medium을 풉니다" 안내 문구를 표시(§4.2).

### 5.6 `lib/verify.ts`

- `Framework` import → `Stack`. `VerifyParams.framework` → `stack`, 응답 조립 `framework` → `stack`. 판정 로직 불변.

### 5.7 `lib/api.ts`

- 469행 `const variant = cell.frameworks[req.framework].variants[req.difficulty];` →
  ```ts
  const impl = cell.implementations.find((i) => i.stack === req.stack);
  if (!impl) throw new Error(`unknown implementation: ${req.stack}`);
  const variant = resolveVariant(impl, req.difficulty);
  ```
  (mock 모드도 `archived_implementations`를 조회하지 않는다 — API 모드의 404와 동작을 맞춘다.)
- `isVerifyResponse` 가드가 `framework` 키를 본다면 `stack`으로 교체.
- mock 번들 픽스처(`lib/`에 인라인/복사본이 있다면)도 `implementations[]`로 이관 — cv 픽스처와 동일 변환.

### 5.8 손대지 않는 것

- `lib/cell.ts`의 `getPositions`/`getPaletteBlocks`/`isWholeCell`/`seededShuffle`(모두 `CellVariant`만 받음).
- `BlockPalette`·`CodeSkeleton`·`OutputPanel`·`GraduationBar`·`PyCode`·`DictPopover`.
- `components/concept/ConceptFlow.tsx`의 `block.framework`(개념 `code_illustration` 축 — §0 미포함 항목).

---

## 6. 구현자별 검증 항목

### 6.1 backend-engineer

1. `alembic upgrade head` → `0011`, 이어서 `alembic downgrade 0010` → `upgrade head` 재실행이 모두 성공.
2. `\d cell_variants`에 `stack`·`role`·`position`·`archived`가 존재하고 `framework` 컬럼이 없다. `ck_cell_variants_stack`가 19종을 허용하고 `INSERT … stack='keras'`가 CHECK 위반으로 거절된다.
3. `python backend/scripts/seed.py` 재실행(2회 연속) → **왕복 무손실 deep-diff = 0**. 이것이 이 이관의 단일 최중요 게이트다.
4. 시드 불변식 단언 통과: 같은 `(cell_id, stack)`의 모든 행이 동일한 `role`·`position`·`archived`를 갖는다(§2.4).
5. `GET /lessons/cv-image-classifier-cnn/notebook` 응답의 모든 코드 셀에 `frameworks` 키가 없고, `implementations`가 `[numpy, pytorch]` **순서대로**이며, `archived_implementations`가 `[tensorflow]` 1개다.
6. `POST …/validate`에 `{"stack":"tensorflow"}` → 404 `VARIANT_NOT_FOUND`(archived 제외 확인).
7. hard 폴백: hard 행이 없는 구현에 `difficulty:"hard"` 요청 → 200이고 응답 `difficulty == "hard"`, 사용된 블록셋은 medium.
8. `PUT /me/progress` `{stack, difficulty, correct:true}` 멱등 재호출 → 행 1개 유지(UNIQUE 개명 확인). `GET /me/progress`의 `cell_states[*]`에 `framework` 키가 없다.
9. `backend/tests/` 전체 통과 — `test_validate_proxy.py`(특히 74·81·127·136행), `test_progress.py`, `test_progress_sections.py`, `test_account.py:174`가 `stack`으로 갱신됨.
10. 저장소 전체 `grep -rn "framework" backend/ engine/`의 잔존 히트가 `curriculum/service.py`의 concept `flow.code`/`code_illustration` 키 목록(432·439행)뿐이다.

### 6.2 ai-compiler-engineer (engine)

1. `engine/tests/test_api.py`·`test_fixture_variants.py`가 `stack`으로 갱신되어 통과. `test_fixture_variants.py`는 픽스처를 `implementations[] + archived_implementations[]` 양쪽으로 순회하도록 고치고, 기대 카운트를 재계산한다(현행 주석 "8 code cells x 3 frameworks x 3 difficulties" = 72는 배열 2개를 합치면 동일 72로 유지되어야 한다 — 값이 달라지면 픽스처 변환이 손실을 냈다는 뜻).
2. `verify_placement`의 판정 결과가 이관 전후 동일(개명만 수행했음을 회귀로 증명).
3. `/validate`가 미등록 스택 문자열을 받으면 422(Pydantic Literal).

### 6.3 frontend-engineer

1. `npx tsc --noEmit` 통과 — `Framework`/`frameworks` 식별자가 `src/` 어디에도 남지 않는다(`components/concept/ConceptFlow.tsx`의 개념 축 `block.framework` 제외).
2. 구현 2개 셀에서 탭이 보이고, 탭 전환 시 **그 셀만** 코드·팔레트·출력이 바뀐다(다른 셀은 유지). 전역 전환이 일어나면 D5 위반.
3. 구현 1개짜리 셀을 임시 픽스처로 만들어 넣으면 탭 UI가 **전혀 렌더되지 않는다**(빈 컨테이너·비활성 탭도 안 됨).
4. study ↔ problem 모드를 오가도 셀별 구현 선택이 유지된다.
5. 탭 전환 시 해당 셀의 배치 상태·검증 결과가 초기화된다(key 재마운트).
6. `stack`을 담은 `VerifyRequest`/`ProgressUpdate`가 네트워크 탭에서 확인되고 200을 받는다.
7. `archived_implementations`가 있는 응답에서도 tensorflow 탭이 **나타나지 않는다**.
8. Paper & Ink 준수 — 탭은 셀 헤더 안 인라인이며 pill 남용을 피한다(`design.md` 확인 필요, 기존 `rounded-pill` 탭 스타일을 그대로 이식할지 재검토).

### 6.4 qa-integration (경계면)

1. `frontend/src/lib/types.ts`의 `Stack` 19종 ↔ `backend/app/domains/curriculum/schemas.py` Literal ↔ `engine/app/schemas.py` Literal ↔ DB CHECK **4곳 문자열 집합이 정확히 일치**.
2. API 응답 JSON ↔ `CodeCell` 타입 구조 일치(키 유무·순서 포함).
3. 픽스처 → 시드 → API 응답 → 프론트 렌더의 구현 **순서**가 4단계 모두 동일.
4. `docs/content-schema.md` §4.0 예시 JSON과 실제 응답 shape 대조.

---

## 7. 뒤따라 갱신할 계약 문서(이 이관 머지 시 tech-lead가 수행)

- `_workspace/contracts/db-schema.sql` 182–196행(`cell_variants`), 270–278행(`user_cell_state`)
- `_workspace/contracts/api-spec.md` 60·76·83·101·110·111행
- `_workspace/contracts/shared-types.md` 18·19·48·53행
- `db-schema.sql` 202–207행(`golden_outputs.framework`)은 **P-Gate 자산이므로 이번에 바꾸지 않는다**(§0.1 캐시 축). P-Gate 착수 시 `stack`으로 정렬한다 — 이 유예를 해당 라인 주석으로 남긴다.
