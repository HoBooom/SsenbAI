# SsenbAI 콘텐츠 스키마 v1 (정본)

학습하기 페이지 콘텐츠의 **데이터 형식 정본**. 저작(`curriculum-authoring`)·파이프라인(`content-pipeline`)·실행 엔진(`ai-compiler-engine`)·아키텍처(`system-architecture`) 스킬이 이 문서를 참조한다. 스키마 변경 시 이 문서를 먼저 갱신하고 의존 스킬을 동기화한다.

> 이 문서는 "어떻게 콘텐츠를 생성할지의 틀"이다. 실제 콘텐츠 예시는 레퍼런스 레슨 `_workspace/content/cv/image-classifier-cnn/` 참조.

---

## 0. 설계 원칙: 직교 축과 출력 모델 [변경됨]

콘텐츠는 여러 축으로 변주된다. **[MVP] 실습 검증은 블록 배치형 빈칸 채우기의 결정론적 슬롯 매칭이므로 LLM·골든·캐시가 불필요하다.** 셀 출력은 저작 시점에 확정한 정적 기대출력(`static_output`)을 그대로 표시한다.

| 축 | 위치 | 값 | [MVP] 검증/출력 | 비고 |
|----|------|----|------------------|------|
| **설명 깊이** | 개념(좌) | `easy`, `master` | 렌더 토글, 실행 없음 | 순수 markdown+KaTeX. 캐시 무관. 두 깊이 모두 고등학생 이해 가능한 친절한 서술(§3 규칙). |
| **연습 난이도** | 코드 셀(우) | `easy` → `medium` → `hard` | 슬롯 매칭(결정론) | 2축(빈칸 수·오답 유무), 시스템 순차 졸업(§4.2). |
| **프레임워크** | 코드 셀(우) | `numpy`, `pytorch`, `tensorflow` | 정적 블록셋 | 셀당 3종 동등 병기. |

- **[MVP] 어떤 축도 `cache_key`/골든을 만들지 않는다.** 정답 검증 = `full_solution`(또는 `slots` 정답 토큰) 대비 배치 블록 매칭. 출력 = `static_output`(항상 저작, LLM 0).
- 설명 깊이(easy/master)는 실행되지 않으므로 어떤 단계에서도 캐시·골든에 무관하다.

### 0.1 [향후 고도화 — AI 컴파일러] 캐시·골든 축

> AI 컴파일러(LLM GPU 시뮬레이션)는 로드맵 **최후방 게이트 페이즈**다(폐기 아님 — MVP 리텐션 ≥ 기준 시 착수). 아래 `vks_digest`·골든·`framework` 캐시 축은 그 단계에서만 활성화되며 **MVP는 적용하지 않는다.**

LLM 시뮬레이션 셀이 도입되면 연습 난이도·프레임워크가 골든 출력을 바꾸므로 `cache_key`가 필요해진다:

```
cache_key = hash(normalize(code) + vks_digest + seed + difficulty + framework + content_version)
```

- `golden_outputs` 테이블의 `framework` 컬럼이 캐시 축과 1:1 대응(불일치 시 영구 캐시 미스).
- 설명 깊이는 이 단계에서도 키에 들어가지 않는다(개념 비실행).

---

## 1. 디렉토리 레이아웃

기존 `_workspace/content/{lesson}/` 규약을 `{track}/{lesson_slug}/`로 확장한다. 트랙 하위 디렉토리는 가산적이며, 레슨 디렉토리 계약(개념+노트북 JSON + 메타 + notes)은 보존·확장된다.

```
_workspace/content/
  curriculum.json                          # 전체 트랙→레벨→레슨 맵 (§7)
  {track}/                                  # ml | nlp | cv
    {lesson_slug}/
      lesson.json                          # 루트 매니페스트 + metadata (§2)
      concept.json                         # 이중 깊이 섹션 (§3)
      notebook.json                        # 셀 × 프레임워크 × 난이도 (§4)
      applied.json                         # applied_example + architecture (§5) — 모델 레슨만
      visualizations/
        index.json                         # viz 레지스트리 + 샌드박스/바인딩 (§6)
        {viz_id}.html                      # 자체완결 샌드박스 에셋
      golden/                                # [향후 고도화 — AI 컴파일러] MVP 미사용(static_output로 대체)
        {cell}__{framework}__{difficulty}__seed{N}__v{V}.json   # 캐시 축과 1:1
      notes.md                             # 분류·난이도·깊이 설계 의도 (검수자용)
```

저작 템플릿(빈 양식)은 `_workspace/templates/lesson-template/`에 있다. 새 레슨은 이를 복사해 시작한다.

---

## 2. `lesson.json` — 루트 매니페스트 + 메타데이터

```jsonc
{
  "schema_version": "lesson.v1",
  "lesson_id": "cv.image-classifier-cnn",         // "{track}.{slug}"
  "metadata": {
    "track": "cv",                                 // "ml" | "nlp" | "cv"
    "level": "L3",                                 // "L1".."L5"
    "title": "CNN 이미지 분류기 (CIFAR-10)",
    "slug": "image-classifier-cnn",
    "prerequisites": ["cv.cnn-fundamentals", "ml.training-loop-optimization"],
    "tags": ["cnn", "image-classification", "cifar-10", "supervised"],
    "is_model_lesson": true,                        // true면 applied.json 필수 (§5)
    "content_version": 1,
    "status": "draft"                               // content-pipeline 상태머신과 동일
  },
  "manifest": {                                      // 파일 참조(소스 분리)
    "concept": "concept.json",
    "notebook": "notebook.json",
    "applied": "applied.json",                      // is_model_lesson일 때만 존재
    "visualizations": "visualizations/index.json",
    "golden": "golden/",
    "notes": "notes.md"
  }
}
```

`metadata`는 `lesson.json`에 단일 소스로 둔다(별도 metadata.json 금지). `status`/`content_version`은 `content-pipeline` 라이프사이클이 관리한다.

---

## 3. `concept.json` — 이중 깊이 개념(좌측)

각 섹션은 **단일 순서 아웃라인**을 유지하면서 `easy`·`master` 두 깊이의 본문을 갖는다(좌측 내비게이션은 두 모드에서 동일). 본문은 markdown+KaTeX 문자열이며 **실행되지 않는다 → 골든 미생성 → cache_key 무관.**

> **개념 전용(concept-only) 레슨 (2026-07-04 신설)**: 코드가 등장하지 않는 레슨(수학 트랙 기본 유형)은
> **notebook.json을 저작하지 않는다** — manifest에 `concept`만 존재하고 블록 배치형·퀴즈형 실습 셀이 없다.
> `binds_cells`도 사용하지 않는다. API는 `GET /lessons/{id}/notebook` → 404 `NOTEBOOK_NOT_FOUND`가 정상
> 케이스이며, 학습 페이지는 개념 단독 레이아웃으로 렌더한다. 수학 레슨의 세부 목차(sub_topics)가 곧
> 개념 섹션 골격이 된다.

```jsonc
{
  "schema_version": "concept.v1",
  "sections": [
    {
      "id": "conv-operation",
      "title": "합성곱 연산",
      "depth": {
        "easy": {
          "body_md": "필터가 이미지를 훑으며 패턴을 찾는다... (직관/비유)",
          "katex": true,
          "media": ["conv-arithmetic"]              // viz id (§6) 바인딩
        },
        "master": {
          "body_md": "출력 크기 $O=\\lfloor (W-K+2P)/S \\rfloor + 1$. 수용영역·파라미터 공유 유도... [LeCun98]",
          "katex": true,
          "citations": ["LeCun1998-gradient-based", "Krizhevsky2012-alexnet"],
          "media": ["conv-arithmetic"]
        }
      },
      "binds_cells": ["cell-define-model", "cell-summary"]   // 개념↔실습 1:1 (curriculum-authoring §2)
    }
  ]
}
```

규칙:
- `easy`·`master` 양쪽 모두 비어있지 않아야 한다(품질 게이트 단언). 직관==엄밀이 같은 드문 경우 `master`를 생략할 수 있으나 `depth_parity: false`로 표기해 검수자 주의를 받는다.
- **설명 톤(두 깊이 공통)**: 고등학생도 이해할 수 있는 수준으로 **친절하고 자세하게** 쓴다 — 전문용어는 첫 등장 시 한 줄로 풀어 도입하고, 논리 비약 없이 단계적으로 전개한다.
- `easy`: 직관·**비유를 더 많이** 사용해 이해가 더 쉽게(그림 활용, 수식 최소).
- `master`: 같은 친절한 문체를 유지하되 **학문적 깊이는 대학 전공생·석사 수준**까지 — 수식 유도, 논문 인용(`citations`), 내부 구현, 엣지케이스. 두 깊이의 차이는 "비유 밀도"와 "학문적 깊이"이지 **불친절함이 아니다**(어렵게 쓰기 ✗, 깊은 내용을 고등학생도 따라오게 풀어내기 ✓).
- `citations`는 **내부 전용**(검수·근거 추적용) — 데이터에는 성실히 기록하되 **학습자 화면에는 표시하지 않는다**(출처 표기로 인한 시비·문의 예방, 운영 결정 2026-07-05). 저작 시 근거 논문/교과서 키 기록 규칙은 유지된다.
- `binds_cells`로 개념과 우측 셀을 1:1로 잇는다. `media`로 viz를 섹션에 바인딩한다.

---

## 4. `notebook.json` — 블록 배치형 빈칸 채우기 셀(우측) [변경됨]

[MVP] 실습은 **블록 배치형 빈칸 채우기(Parsons)**다. 셀 코드 일부를 빈칸(슬롯)으로 비우고, 셀 하단에 제시된 코드 **블록**을 클릭/배치해 채운다. 검증은 **슬롯 매칭(결정론, 실행 불필요)**이며 LLM·골든이 필요 없다('객관식/보기 중 택1'이 아니라 블록을 올바른 위치·순서로 배치하는 방식). 각 코드 셀은 `frameworks.{numpy,pytorch,tensorflow}`를 **모두** 가지며(3종 동등 병기), 각 프레임워크는 다시 `variants.{easy,medium,hard}`(연습 난이도)를 갖는다.

### 4.1 셀 변형(variant) 필드

| 필드 | 저장 시점 | 설명 |
|------|----------|------|
| `full_solution` | **항상** | 빈칸 없는 전체 정답 코드. 검증·졸업의 기준. |
| `slots` | **항상** | 빈칸 위치·식별자·정답 토큰(`full_solution`에서 무엇을 비웠는지). |
| `block_split` | **항상** | 배치 가능한 정답 코드 블록 분할(`blocks`). 정답 순서로 결합하면 `full_solution`과 일치. |
| `distractors` | **medium만** | 오답 블록(변별용). easy/hard에는 없음(정답 블록만). |
| `static_output` | **항상** | 정답 구성 시 표시할 정적 기대출력(LLM 0). |
| `reveal_on_complete` | **항상** | `static_output` 노출 타이밍. easy=`false`(항상 표시), medium/hard=`true`(정답 구성 시 공개). |
| `hints` | easy 위주 | 빈칸별 힌트. easy=각 빈칸 주석 힌트, medium=축소, hard=없음. |

```jsonc
{
  "schema_version": "notebook.v1",
  "cells": [
    {
      "id": "cell-train",
      "type": "code",                         // "code" | "markdown"
      "intentional_error": false,
      "learning_objective": "학습 루프 구성(블록 배치)",
      "frameworks": {
        "numpy": {
          "variants": {
            "easy": {
              "full_solution": "for epoch in range(N):\n    grad = backward(loss)\n    w -= lr * grad",
              "slots": [ { "id": "s1", "answer": "w -= lr * grad" } ],   // 일부 빈칸
              "block_split": { "blocks": ["w -= lr * grad"] },           // 정답 블록만
              "static_output": "epoch 0 loss=2.31 ... epoch N loss=0.42",
              "reveal_on_complete": false,                                // easy: 항상 표시
              "hints": ["가중치를 음의 그래디언트 방향으로 갱신"]
            },
            "medium": {
              "full_solution": "...",
              "slots": [ { "id": "s1", "answer": "grad = backward(loss)" }, { "id": "s2", "answer": "w -= lr * grad" } ],
              "block_split": { "blocks": ["grad = backward(loss)", "w -= lr * grad"] },
              "distractors": ["grad = forward(loss)", "w += lr * grad"],  // 정답 N개당 오답 N개(총 2N)
              "static_output": "...",
              "reveal_on_complete": true,                                 // medium: 정답 구성 시 공개
              "hints": ["역전파로 그래디언트 계산"]
            },
            "hard": {
              "full_solution": "...",
              "slots": [ { "id": "s1", "answer": "..." } ],               // 셀 전체 빈칸
              "block_split": { "blocks": ["for epoch in range(N):", "grad = backward(loss)", "w -= lr * grad"] },
              "static_output": "...",
              "reveal_on_complete": true                                  // 오답 블록 없음·힌트 없음
            }
          }
        },
        "pytorch":    { "variants": { "easy": {}, "medium": {}, "hard": {} } },
        "tensorflow": { "variants": { "easy": {}, "medium": {}, "hard": {} } }
      }
    }
  ]
}
```

3종 프레임워크는 **동일 학습 목표**를 가지며 블록셋만 다르다. `full_solution`/`slots`/`block_split`/`static_output`은 모든 변형에 **항상** 존재한다.

### 4.2 두 난이도 축과 순차 졸업 [변경됨]

난이도는 **두 직교 축**으로 구성된다:
- (a) **재구성량** = 빈칸(슬롯) 수.
- (b) **변별 난이도** = 오답 블록(`distractors`) 유무.

| 난이도 | (a) 빈칸 | (b) 오답 블록 | 힌트 | 배치 동작 |
|--------|----------|--------------|------|-----------|
| **easy** | 일부 셀만 빈칸 | **없음(정답 블록만)** | 각 빈칸 주석 | 정답 블록을 올바른 순서로 배치 |
| **medium** | 빈칸 수 증가 | **포함(정답 N + 오답 N = 2N)** | 축소 | 변별 배치 |
| **hard** | 셀 전체 빈칸 | **없음(정답 블록만)** | 없음 | 전체 순서 재구성 |

> **주의(오해 방지):** easy·hard에 오답 블록이 없는 것은 **의도된 설계이지 누락이 아니다.** 변별 난이도 축(b)은 medium에서만 작동하고, hard의 난이도는 재구성량 축(a — 셀 전체 빈칸)에서 온다. "hard에 오답이 없다"를 실수로 읽지 말 것.

**난이도 운영 = 시스템 순차 졸업**(easy → medium → hard). 단일 학습 경로이며 유저가 임의로 고르는 토글이 아니다. easy는 숙련자가 빠르게 통과하도록 가볍게 설계해 초반 이탈을 줄인다(이는 개념의 설명 깊이 easy/master 토글과는 **별개 축**이다).

### 4.3 졸업 가능(graduation-ready) 원칙 [신규]

`full_solution` + `slots` + `block_split`을 **항상** 저장하므로, 향후 AI 컴파일러 연동 시 **추가 제작 없이** '블록 배치 → 빈칸 직접 타이핑 → 셀 전체 작성' 모드로 무비용 확장된다. MVP는 블록 배치 모드만 제공한다. 3프레임워크·Easy/Master 개념 깊이는 유지된다.

### 4.4 [향후 고도화 — AI 컴파일러] classification·골든

> 아래는 LLM 시뮬레이션 단계에서만 적용한다. **MVP 셀은 `classification`이 불필요하다**(검증=슬롯 매칭, 출력=`static_output`).

AI 컴파일러 도입 시 셀에 `classification`(REAL|SIMULATE|HYBRID|DETERMINISTIC)과 `golden_required`가 부활하며 둘은 정합해야 한다.

| classification | 처리 | 골든 | 비고 |
|----------------|------|------|------|
| **REAL** | 샌드박스 실제 실행(import, np 연산, matplotlib, shape 출력) | 불필요 | numpy 변형이 자주 REAL |
| **DETERMINISTIC** | 수식 엔진(`summary()`, param/shape 계산) | 불필요, LLM 0 | 적극 활용해 비용 절감 |
| **SIMULATE** | LLM 시뮬레이션(train/forward/backward/추론, ONNX/TensorRT) | **프레임워크×난이도×seed별 필수** | 비용 발생 |
| **HYBRID** | 실제+시뮬 혼합 | 시뮬 부분만 | 가능하면 셀 분리 권장 |

> **난이도-불변 골든**: 정답 동작이 난이도 무관이므로 SIMULATE 셀의 골든 *content*는 3난이도에서 동일하나, `cache_key`에 `difficulty`가 포함되므로 난이도별 골든 행을 모두 생성한다(어느 난이도든 캐시 히트).

---

## 5. `applied.json` — 응용 예제 + 아키텍처 (모델 레슨 한정)

`metadata.is_model_lesson == true`일 때만 존재한다(기초 레슨은 생략). 아키텍처는 **구조화된 nodes/edges가 정본**이며 `mermaid`는 파생 렌더, `svg_cache`는 선택적 사전렌더다. 구조화 그래프는 블록빌더 DAG·성능 예측기(`system-architecture` §4)가 재사용한다.

```jsonc
{
  "schema_version": "applied.v1",
  "applied_example": {
    "problem_statement": "32x32 컬러 이미지를 10개 범주로 분류한다.",
    "dataset": {
      "name": "CIFAR-10",
      "description": "60,000 32x32 컬러 이미지, 10 클래스",
      "source": "https://www.cs.toronto.edu/~kriz/cifar.html",
      "license": "research",
      "splits": { "train": 50000, "test": 10000 }
    },
    "pipeline": [
      { "step": "ingest",   "desc": "CIFAR-10 로드/정규화", "ref_cells": ["cell-data-load"] },
      { "step": "augment",  "desc": "random crop/flip" },
      { "step": "model",    "desc": "Conv-Pool×N → FC → Softmax", "ref_cells": ["cell-define-model"] },
      { "step": "train",    "desc": "Adam, N epochs", "ref_cells": ["cell-train"] },
      { "step": "evaluate", "desc": "test accuracy, confusion matrix", "ref_cells": ["cell-eval"] },
      { "step": "export",   "desc": "ONNX export(심화)", "ref_cells": ["cell-onnx"] }
    ],
    "expected_outcome": { "metric": "test_accuracy", "realistic_range": [0.78, 0.85] },  // correction-formulas 상한 정합
    "references": ["Krizhevsky2012-alexnet", "He2015-resnet"]
  },
  "architecture": {
    "format": "graph",
    "nodes": [
      { "id": "in",  "label": "Input 32x32x3", "type": "input",  "shape": [32, 32, 3] },
      { "id": "c1",  "label": "Conv 3x3, 32",  "type": "conv",   "shape": [32, 32, 32] },
      { "id": "p1",  "label": "MaxPool 2x2",   "type": "pool",   "shape": [16, 16, 32] },
      { "id": "fc",  "label": "FC 256",        "type": "dense",  "shape": [256] },
      { "id": "out", "label": "Softmax 10",    "type": "output", "shape": [10] }
    ],
    "edges": [
      { "from": "in", "to": "c1" }, { "from": "c1", "to": "p1" },
      { "from": "p1", "to": "fc" }, { "from": "fc", "to": "out" }
    ],
    "mermaid": "graph LR; in-->c1-->p1-->fc-->out",   // 파생
    "svg_cache": "architecture.svg"                    // 선택
  }
}
```

---

## 6. 시각화 — `visualizations/index.json` + `{viz_id}.html`

동적/인터랙티브 시각화는 **자체완결 `.html` 에셋**으로 저장하고 id로 참조한다(인라인 HTML 문자열 금지 — JSON 비대화·diff 불가·CSP 샌드박스 곤란). 레지스트리가 메타데이터·바인딩·샌드박스를 선언한다.

```jsonc
{
  "schema_version": "viz.v1",
  "items": [
    {
      "id": "conv-arithmetic",
      "title": "합성곱 출력 크기 시뮬레이터",
      "asset": "conv-arithmetic.html",          // 자체완결 HTML+CSS+JS, 외부 네트워크 없음
      "type": "interactive",                     // "interactive" | "animation" | "plot"
      "bound_section": "conv-operation",         // concept §3 섹션 id
      "params": { "max_kernel": 7 },
      "sandbox": {
        "iframe_attrs": "allow-scripts",         // allow-same-origin 금지 → 부모 접근 불가
        "csp": "default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'",
        "max_height_px": 480
      },
      "design_tokens": "inherit"                 // 부모가 Apple 토큰을 CSS 변수로 주입
    }
  ]
}
```

샌드박스·디자인 제약(`design.md` / `apple-design-system` 정합):
- iframe `sandbox="allow-scripts"`만(no `allow-same-origin`, no top-navigation). **외부 네트워크 호출 금지**(자체완결).
- 부모가 디자인 토큰을 CSS 커스텀 속성으로 주입: `--color-primary:#0066cc`, `--canvas:#ffffff`, `--ink:#1d1d1f`, SF Pro/Inter 스택, 8px 간격 스케일. viz는 **인라인 hex 금지**, 토큰만 사용, 단일 블루 액센트.
- 품질 게이트가 에셋의 `sandbox` 선언 존재와 외부 `http(s)://` 페치 부재를 검사한다.

---

## 7. `_workspace/content/curriculum.json` — 커리큘럼 맵

전역 트랙→레벨→레슨 트리(내비게이션/순서의 소스). 각 레슨 디렉토리가 콘텐츠 소스이며, 맵은 라우팅/순서 메타만 담는다.

```jsonc
{
  "schema_version": "curriculum.v1",
  "tracks": [
    {
      "id": "ml", "title": "기계학습",
      "levels": [
        { "level": "L1", "title": "기초", "lessons": [
          { "slug": "python-numpy-foundations", "title": "파이썬·넘파이 기초", "is_model_lesson": false, "prerequisites": [], "status": "draft" }
        ]}
      ]
    }
  ]
}
```

**LessonRef 선택 필드 (F-CURR-001 — math 트랙 커리큘럼 표시용, 2026-07-04):**
`tags?: string[]`(정규 태그 — UI 태그 필터 대상, 예: `["AI필수","NLP/LLM","CV"]`),
`key_concepts?: string[]`(주요 개념 칩), `ai_links?: string[]`(이 수학이 쓰이는 AI 응용),
`sub_topics?: [{title, summary}]`(세부 목차 — 챕터당 4~6개, summary는 고등학생 친절 톤 1~2문장 —
챕터 펼침 영역에 렌더, 레슨 본문 저작 후 실제 섹션/셀 링크로 승격).
원본에 없는 트랙(ml/nlp/cv)에서는 생략한다(직렬화 왕복 무손실 규칙).
DB 컬럼: `lessons.curriculum_tags/key_concepts/ai_links`(0004) + `lessons.sub_topics`(0005).

`prerequisites`는 `{track}.{slug}` 또는 동일 트랙 내 `{slug}`로 표기한다.

---

## 8. 품질 게이트 단언 (요약 — 상세는 content-pipeline/references/quality-gates.md)

단계 2(Validate) 단언:
1. **3프레임워크 존재**: 모든 코드 셀에 `numpy`·`pytorch`·`tensorflow` 변형이 모두 존재하고 비어있지 않음.
2. **이중 깊이 존재**: 모든 개념 섹션에 `depth.easy`·`depth.master`가 존재(예외는 `depth_parity:false` 표기).
3. **viz 샌드박스**: 모든 viz 에셋이 `sandbox` 선언을 갖고 외부 네트워크 참조가 없음.
4. **모델 레슨 정합**: `is_model_lesson`이면 `applied.json`의 `applied_example`·`architecture`가 존재.

단계 2(Validate) 블록 배치형 신규 단언 [변경됨]:
5. **`full_solution` 존재**: 모든 코드 셀의 모든 변형(easy/medium/hard)에 `full_solution`이 존재하고 비어있지 않음.
6. **`block_split` ↔ `full_solution` 정합**: `block_split.blocks`를 정답 순서로 결합하면 `slots` 정답 토큰을 포함해 `full_solution`을 재구성함(불일치 시 반려).
7. **`distractors`는 medium만**: easy·hard 변형에는 `distractors`가 없고 정답 블록만 존재. medium은 오답 수 = 정답 블록 수(총 2N).
8. **`static_output` 존재**: 모든 코드 셀의 모든 변형에 `static_output`과 `reveal_on_complete`가 존재(easy=`false`, medium/hard=`true`).
9. **2축 난이도 규칙**: easy=일부 빈칸·오답 없음, medium=빈칸 증가·오답 2N, hard=전체 빈칸·오답 없음·힌트 없음. (easy/hard 오답 없음은 정상.)
10. **졸업 가능성**: `full_solution`+`slots`+`block_split`이 모든 변형에 항상 존재(타이핑 모드 확장 보장).

[향후 고도화 — AI 컴파일러] 단계 3(Golden-Gen): 골든은 `framework × difficulty × seed`로 생성. 단계 4(Auto-Verify): 단언은 프레임워크 변형별로 실행하며 현실 지표 상한은 데이터셋 기준. **MVP에서는 골든 단언을 실행하지 않는다**(검증=결정론 슬롯 매칭, 출력=`static_output`).

---

## 9. 버전·캐시 [변경됨]

- **[MVP]** 발행 시 `content_version++` → 콘텐츠 재배포(셀 `full_solution`/`block_split`/`static_output` 갱신). 검증이 결정론 슬롯 매칭이므로 골든/캐시 무효화는 불필요하다.
- **[향후 고도화 — AI 컴파일러]** LLM 시뮬레이션 도입 시: 발행 → `content_version++` → cache_key 변경 → 구 골든 orphan(롤백용 보존, 상세는 `content-pipeline` §5). `golden_outputs` 컬럼 = `cache_key, status, content_version, difficulty, framework, seed, source, content, reviewed_at, reviewer_id`(cache_key 구성요소와 1:1).
