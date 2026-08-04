# SsenbAI 콘텐츠 스키마 v1 (정본)

학습하기 페이지 콘텐츠의 **데이터 형식 정본**. 저작(`curriculum-authoring`)·파이프라인(`content-pipeline`)·실행 엔진(`ai-compiler-engine`)·아키텍처(`system-architecture`) 스킬이 이 문서를 참조한다. 스키마 변경 시 이 문서를 먼저 갱신하고 의존 스킬을 동기화한다.

> 이 문서는 "어떻게 콘텐츠를 생성할지의 틀"이다. 실제 콘텐츠 예시는 레퍼런스 레슨 `_workspace/content/cv/image-classifier-cnn/` 참조.

> **[변경됨 2026-07-12 — 사업전략 문서 v1.1 반영]** ① **TensorFlow는 MVP 기본 탭에서 제외** — 프레임워크 필수 축이 `numpy`·`pytorch` 2종으로 축소된다(§0·§4·게이트 단언 1 개정, 기존 3종 저작분은 보존). ② `applied.json`(응용예제+아키텍처)이 **Production Lens**(실무 응용 섹션)의 데이터 그릇이 된다 — 모든 챕터가 아니라 실무 연결이 명확한 챕터에만 저작(§5). ③ **진단·퀴즈 문항 스키마 `assessment.v1` 확정**(§10 — 진단 뱅크 + 레슨 퀴즈 통합, MVP Beta 2026.08 대상). ④ **[2차 개정] 개념 설명 이중 깊이(easy/master) 폐지** — 타깃이 "AI 엔지니어 지망 성인" 단일층으로 확정되어 이중 본문은 이중학습(어느 쪽을 읽어야 할지 혼란)·저작 2배 문제를 낳음. 전 트랙이 수학 선례(2026-07-06 단일 body)를 따라 **`body` 단일 본문 표준**(§3 개정, master급 심화는 단일 본문에 필요한 만큼 통합). 의존 스킬(`curriculum-authoring`·`content-pipeline`/quality-gates·`learner-web-frontend`) 동기화 완료 — 프론트 DepthToggle 제거는 dev-ledger F-DEPTH-001.

> **[3차 개정 2026-07-12 — 실습(코드) 구성 체계 확정]** ⑤ **프레임워크 고정 축 → 구현(implementation) 배열**(§4 재개정): 셀 = 구현 1개 이상, 스택은 등록 enum(§4.0), 탭 병기는 "셀 단위 1:1 대응"일 때만(원리 셀 vs 실무 셀은 별도 셀 순차 배치). "numpy·pytorch 필수 2종"(2차 개정)은 딥러닝 계열에만 맞는 계약이었으므로 폐기·일반화. ⑥ **실행 계층 전면 STATIC** — REAL 셀 샌드박스 실행은 MVP 제거([향후 검토 — Phase G 동반]). ⑦ **출력 규격 확장**: `image` 타입·`is_illustrative` 플래그·출력 재현성 규칙(§4.5). *(**§4.5 본문 확정 2026-07-29** — `outputs[]`(stream/table/image/error)·이미지 파일 참조·재현 소스 커밋 규율로 실체화. `is_illustrative`는 MVP 실행 0에서 셀별로 값이 갈리지 않아 P-Gate로 유예.)* ⑧ **난이도 변형 정책 차등**: 실무 셀 3변형 / 원리 셀 2변형 허용(§4.2). ⑨ 과목별 저작 표준 분리: `curriculum-authoring/references/subjects/`(9과목 — 스택 프로파일·원리 소유·문항 포인트).

---

## 0. 설계 원칙: 직교 축과 출력 모델 [변경됨]

콘텐츠는 여러 축으로 변주된다. **[MVP] 실습 검증은 블록 배치형 빈칸 채우기의 결정론적 슬롯 매칭이므로 LLM·골든·캐시가 불필요하다.** 셀 출력은 저작 시점에 확정한 정적 기대출력(`static_output`)을 그대로 표시한다.

| 축 | 위치 | 값 | [MVP] 검증/출력 | 비고 |
|----|------|----|------------------|------|
| **설명 본문** | 개념(좌) | **전 트랙 `body` 단일 본문** [변경됨 2026-07-12 — easy/master 폐지] | 단일 렌더, 실행 없음 | 이중 깊이는 이중학습 유발로 폐지. 기존 easy/master 저작분은 레거시 유예(재저작 시 단일 body 이관). |
| **연습 난이도** | 코드 셀(우) | `easy` → `medium` → `hard` | 슬롯 매칭(결정론) | 2축(빈칸 수·오답 유무), 시스템 순차 졸업(§4.2). |
| **구현(스택)** | 코드 셀(우) | **구현 배열 1개+** — 스택은 등록 enum(§4.0) [3차 개정 2026-07-12] | 정적 블록셋 | 과목별 실무 스택(subjects/ 가이드). 구현 2개 = 탭 병기(셀 단위 1:1일 때만), 기본은 구현 1개·순차 배치. 기존 frameworks 저작분은 이관 규칙(§4.0). |

- **[MVP] 어떤 축도 `cache_key`/골든을 만들지 않는다.** 정답 검증 = `full_solution`(또는 `slots` 정답 토큰) 대비 배치 블록 매칭. 출력 = `static_output`(항상 저작, LLM 0).
- 설명 본문은 실행되지 않으므로 어떤 단계에서도 캐시·골든에 무관하다. [MVP] 수학 concept-only 레슨은 학습자 혼란과 저작 비용을 줄이기 위해 `body` 단일 본문만 렌더한다.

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
      concept.json                         # 개념 섹션(단일 body — 2026-07-12 전 트랙 표준, §3)
      notebook.json                        # 셀 × 구현(스택) × 난이도 (§4)
      outputs/                             # static_output image 에셋(.webp/.png) + 재현 소스 (§4.5)
      assessment.json                      # 레슨 퀴즈 문항(assessment.v1, 선택 — §10)
      applied.json                         # applied_example + architecture (§5) — 모델 레슨만
      visualizations/
        index.json                         # viz 레지스트리 + 샌드박스/바인딩 (§6)
        frames/{viz_id}/{state_id}.webp    # [math 신규 표준] 사전 렌더 프레임 (§6.1)
        frames/{viz_id}/{from}__{to}.webm  # 선택 — 상태 전환 클립 (§6.1)
        src/{viz_id}.py                    # frames 렌더 소스(Manim/matplotlib — 커밋 필수, §6.1)
        {viz_id}.html                      # 자체완결 샌드박스 에셋 (레거시·일반 트랙, §6)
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
    "prerequisites": ["cv.cnn-fundamentals", "ml.training-loop-optimization"],  // 권장 선행(표시용) — 접근 잠금 아님 (§7)
    "related_lessons": [                            // 선택(2026-07-21) — "관련 개념 같이보기" 데이터. 없으면 키 생략
      { "lesson_id": "math.optimization", "note": "SGD·Adam이 어떤 원리로 손실을 낮추는지" }
    ],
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
    "assessment": "assessment.json",               // 선택(2026-07-12) — 레슨 퀴즈 문항(§10), 없으면 생략
    "golden": "golden/",
    "notes": "notes.md"
  }
}
```

`metadata`는 `lesson.json`에 단일 소스로 둔다(별도 metadata.json 금지). `status`/`content_version`은 `content-pipeline` 라이프사이클이 관리한다.

**`related_lessons` (선택, 2026-07-21):** "관련 개념 같이보기" 기능의 데이터 소스다. `prerequisites`(학습 순서 추천)와 별개 축으로, **다른 챕터(주로 타 교과목)가 이 챕터의 배경 개념을 설명할 때** 그 챕터를 가리킨다 — 예: CNN 실습 챕터 ↔ 수학 트랙의 최적화 챕터. `lesson_id`는 `{track}.{slug}` 정규형이며 **저작 콘텐츠가 실재하는 레슨만** 가리킨다(스텁 금지 — 학습 페이지가 개념 문서를 탭으로 띄우므로). `note`는 드롭다운에 보이는 한 줄 이유(선택). 관계가 없으면 키를 생략한다(빈 배열 금지 — 왕복 무손실).

---

## 3. `concept.json` — 개념 본문(좌측)

각 섹션은 **단일 순서 아웃라인**을 유지한다. **[변경됨 2026-07-12] 전 트랙 = `body` 단일 본문**(신규 저작은 **`body.flow` 블록 흐름** — §3.2, 긴 `body_md` 산문은 레거시 유예). **이중 깊이(`depth.easy/master`)는 폐지한다** — 타깃(AI 엔지니어 지망 성인) 단일화로 이중 본문은 이중학습·저작 2배 문제만 남음. 목표 깊이 = **실무·AI 엔지니어 활용에 충분한 수준**(수학 트랙 2026-07-07 기준의 전 트랙 확대) — 기존 master급 심화(수식 유도·핵심 인용·엣지케이스)는 별도 본문이 아니라 **단일 본문에 필요한 만큼 통합**하고 나머지는 덜어낸다. 기존 easy/master 저작분(cv/image-classifier-cnn 레퍼런스)은 레거시 유예 — 재저작 시 단일 body로 이관, 그때까지 렌더 폴백 유지. 본문은 markdown+KaTeX 문자열이며 **실행되지 않는다 → 골든 미생성 → cache_key 무관.**

> **개념 전용(concept-only) 레슨 (2026-07-04 신설, 2026-07-06 MVP 단일 본문 확정)**: 코드가 등장하지 않는 레슨(수학 트랙 기본 유형)은
> **notebook.json을 저작하지 않는다** — manifest에 `concept`만 존재하고 블록 배치형·퀴즈형 실습 셀이 없다.
> `binds_cells`도 사용하지 않는다. API는 `GET /lessons/{id}/notebook` → 404 `NOTEBOOK_NOT_FOUND`가 정상
> 케이스이며, 학습 페이지는 개념 단독 레이아웃으로 렌더한다. 수학 레슨의 세부 목차(sub_topics)가 곧
> 개념 섹션 골격이 된다. [MVP] concept-only 레슨은 `body` 하나만 저작한다. (Easy/Master 토글은 2026-07-12 전면 폐지 — 프론트 DepthToggle 제거는 F-DEPTH-001.)
> **(2026-07-07 확정)** 수학 신규 저작의 본문 형식은 `body.flow`([시각→설명] 교차 블록 흐름, §3.2)다 — 긴 `body_md` 단일 산문은 레거시(기존 4챕터 유예, 재저작 시 flow로 이관).

```jsonc
{
  "schema_version": "concept.v1",
  "sections": [
    {
      "id": "conv-operation",
      "title": "합성곱 연산",
      "body": {
        "body_md": "수학 개념을 AI 사용 맥락과 기하학적 직관 중심으로 설명합니다...",
        "katex": true,
        "media": ["conv-arithmetic"],
        "citations": ["LeCun1998-gradient-based"]
      },
      "depth": {                                       // [레거시 2026-07-12 폐지 — 신규 저작 금지, 재저작 시 body로 이관]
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
- 수학 concept-only 레슨은 `body.flow`(신규 표준, §3.2)가 비어있지 않거나 `body.body_md`(레거시 유예)가 비어있지 않아야 한다.
- **수학 깊이 기준(2026-07-07 확정)**: **리서치 수준의 깊이는 다루지 않는다.** 목표 깊이 = **실무·AI 엔지니어 활용에 충분한 수준**. 핵심 가치는 **수학적 직관·기하학적 직관을 키우는 경험** — "수학 개념을 쉽게 풀어 설명하는 동영상을 보는 느낌"으로, 시각자료와 그 해설이 교차하며 전개된다(§3.2). 증명 중심 전개는 줄이고 공식·직관·사용 장면을 우선한다.
- **수학 콘텐츠 축(각 개념마다, 저작 가이드·검수 대상)**: ① 이것이 어떤 개념·내용인지 ② 인공지능과 어떻게 연결되는지 ③ 수학적 표현 vs 코드적(AI 분야) 표현에 차이가 있다면 어떤 차이인지 ④ 코드로 표현되면 코드로도 보여주기 ⑤ 실무에서(데이터를 다룰 때) 어떤 식으로 활용하는지. ③~⑤는 해당할 때만(억지 코드화 금지) — 블록 타입으로 강제하지 않고 저작 체크리스트+검수로 보장한다(curriculum-authoring `references/math-track.md`).
- **[변경됨 2026-07-12] 신규 저작은 트랙 무관 `depth` 금지, `body` 단일 본문 필수.** 기존 easy/master 저작분은 레거시 유예(게이트 단언 2 개정 참조) — 재저작 시 단일 body로 이관하며, 통합 기준은 "실무·AI 엔지니어 활용에 충분한 수준"(리서치 깊이 배제).
- **설명 톤(단일 본문 기준, 2026-07-12 개정)**: 독자 = **AI 엔지니어 지망 성인(비전공 포함 입문~초중급 — 페르소나 A~D)**. 배경지식 없이도 따라올 수 있게 **친절하고 자세하게** 쓰되 실무 어휘로 착지한다 — 전문용어는 첫 등장 시 한 줄로 풀어 도입하고, 논리 비약 없이 단계적으로 전개한다. **어체는 ~습니다체(존댓말)로 통일한다(2026-07-06 확정)** — 학습자 노출 산문 전체(body_md·summary·explanation_md·sub_topics summary)에 적용, "~이다/~한다" 반말 서술체 금지(제목·기호표의 간결한 명사형 종결은 허용). 챕터 간 어체 혼용은 검수 반려 사유.
- 깊이 배분(단일 본문 안에서): 직관·비유로 열고 → 정확한 정의·수식으로 착지하고 → AI/실무 사용 장면으로 닫는다. 수식 유도·내부 구현·엣지케이스는 **엔지니어 실무에 필요한 만큼만** 포함(리서치 깊이 ✗). `citations`(내부 전용) 규칙은 유지.
- `citations`는 **내부 전용**(검수·근거 추적용) — 데이터에는 성실히 기록하되 **학습자 화면에는 표시하지 않는다**(출처 표기로 인한 시비·문의 예방, 운영 결정 2026-07-05). 저작 시 근거 논문/교과서 키 기록 규칙은 유지된다.
- `binds_cells`로 개념과 우측 셀을 1:1로 잇는다. `media`로 viz를 섹션에 바인딩한다.

### 3.1 섹션 상단 정리 카드 · 예시 코드 셀 (2026-07-06 신설 — 수학 트랙 우선) [math 신규 사용 중단]

> **⚠ deprecated for math (2026-07-07)**: 수학 신규 저작에서 `summary`(정리 카드·`narrative` 포함)와 `code_illustration`은 **사용을 중단한다** — 공식 정리는 §3.2 `flow`의 `formula` 블록으로, 코드 시연은 `code` 블록으로 흐름 안에 통합한다. 기존 데이터(수학 챕터2 파일럿 등)는 재저작 시 이관하며 그때까지 렌더 폴백을 유지한다. 필드 자체는 삭제하지 않는다(레거시 + 비수학 트랙 보존). `flow`가 있는 섹션에 이 필드들이 공존하면 게이트가 반려한다(§8-13-1).

각 개념 섹션은 본문(`body`) 위에 **정리 카드**(`summary`)를, 코드로 표현 가능한 개념이면 본문 아래에 **예시 코드 셀**(`code_illustration`)을 **선택적으로** 가질 수 있다. 둘 다 **섹션 레벨** — 본문과 별개로 항상 노출된다(공식·기호·한줄정리는 공통 참조물이므로). **모든 섹션이 이 둘을 가질 필요는 없다**(모든 개념이 한 줄 공식이나 코드로 환원되진 않는다). 게이트는 "존재하면 형식 검증"만 강제한다(§8-11·12).

> **개념 전용(concept-only) 원칙과 충돌하지 않음:** `code_illustration`은 **읽기 전용 정적 표시**다 — notebook.json·블록 배치형 실습 셀·실행 엔진을 도입하지 않는다. 코드는 하이라이트되어 보이고 출력은 저작 시 확정한 `static_output` 문자열을 그대로 표시한다(LLM 0, 실행 0). 수학 레슨은 여전히 manifest에 `concept`만 갖는다.

```jsonc
{
  "id": "matrix-vector-product",
  "title": "행렬-벡터 곱",
  "summary": {                                  // 선택 — 섹션 상단 정리 카드 (고등학교 개념서 스타일, 2026-07-06 개편)
    "one_liner": "행렬은 벡터를 선형 변환하는 함수입니다.", // 1문장 한줄정리(필수, summary 있을 때)
    "formulas": [                                        // 대표 공식(0개 이상), katex 순수식(달러 없이)
      {
        "katex": "y = Wx",
        "note": "출력 y의 각 성분 = W의 행과 x의 내적",   // 공식 한 줄 해석(짧게)
        "plain": "표(행렬)에 화살표(벡터)를 통과시키면 새 화살표"  // 선택 — "쉽게 말하면" 일상어 풀이(구 단위)
      }
    ],
    "cautions": [                                        // 선택 — 필수 조건·주의점(짧은 구, 0~3개)
      "W의 열 수 = x의 차원(일치해야 곱 성립)"
    ],
    "symbols": [                                         // 기호표 — 이 개념에 실제 등장한 기호만
      { "sym": "W", "meaning": "가중치 행렬 ($m\\times n$)" },
      { "sym": "x", "meaning": "입력 벡터 ($n$)" }
    ],
    "media": "matrix-vector-anim",                       // 선택 — 대표 시각자료 1개(viz id, index.json 실재)
    "narrative": {                                       // 선택 — What·Why·When·How 서사형 카드(2026-07-06 신설, 파일럿)
      "what_md": "행렬-벡터 곱은 벡터를 행렬이라는 규칙에 통과시켜 새 벡터를 얻는 연산입니다.",  // 필수 — 무엇인지, 1~3문장
      "what_formulas": [                                 // 선택 — 대표 공식 1~2개(formulas와 동일 구조, katex 순수식)
        { "label": "행렬-벡터 곱", "katex": "y = Wx", "vars": [{ "sym": "W", "meaning": "가중치 행렬 ($m\\times n$)" }] }
      ],
      "why_md": "...",                                   // 필수 — 왜 배우는지·이름의 유래·공식이 이렇게 생길 수밖에 없는 이유, 2~5문장
      "when_md": "...",                                  // 필수 — 언제 쓰는지, 대표 장면 2~4개(md 목록 허용)
      "how_md": "...",                                   // 필수 — 공식 유도 스케치(엄밀 증명 아님, 논리 흐름), 2~5문장 또는 짧은 단계 목록
      "recap_md": "..."                                  // 필수 — 위 전체를 1~3줄로 압축한 마무리 정리
    }
  },
  "code_illustration": {                        // 선택 — 개념을 나타내는 읽기 전용 예시 코드
    "language": "python",                              // 현재 "python"만
    "framework": "numpy",                              // 현재 "numpy"만(수학 직관 전달용)
    "code": "import numpy as np\nW = np.array([[1., 2.], [0., 1.]])\nx = np.array([3., 4.])\ny = W @ x\nprint(y)",
    "explanation_md": "`@`는 행렬 곱. 각 출력 성분은 W의 한 행과 x의 내적이다.",  // markdown+KaTeX
    "static_output": "[11.  4.]"                        // 선택 — 저작 시 확정한 정적 기대출력(실행 0)
  },
  "body": { "body_md": "..." }                  // 단일 본문(2026-07-12) — depth는 레거시
}
```

규칙:
- `summary`가 있으면 `one_liner`(1문장)는 **필수**, `formulas`/`cautions`/`symbols`/`media`는 선택. `formulas[].katex`는 **순수 KaTeX 식**(양쪽 `$` 없이 저장; 렌더러가 display 수식으로 감쌈), `note`는 선택. `symbols[]`는 각 `{sym, meaning}` — **개념 본문에 실제 등장한 기호만**(과잉 나열 금지).
- **개념서 스타일 원칙(2026-07-06)**: 정리 카드의 모든 텍스트는 **짧아야 한다** — `note`(공식 한 줄 해석)·`plain`·`cautions[]`·`meaning`은 문장이 아닌 **구 단위**(대략 30자 이내 권장, 긴 서술은 본문으로). 카드 구성은 ①단원 제목(카드 밖 섹션 제목이 담당 — 카드 안 중복 금지) ②한 줄 개념 요약(`one_liner`) ③핵심 공식(`katex`) ④공식 한 줄 해석(`note`) + **"쉽게 말하면" 일상어 풀이(`plain`, 예: $A^{-1}A=I$ → "되돌리기 × 변환 = 원래 상태")** ⑤필수 조건·주의점(`cautions`, 0~3개) ⑥기호 정리(`symbols`). `plain`은 공식이 직관 번역될 수 있을 때만(억지 비유 금지). 렌더 정책: **한줄정리·공식·해석·plain은 가운데 정렬**(중요 내용 중앙 배치), cautions·기호표는 좌측 정렬.
- **`formulas[].note`·`symbols[].meaning`은 markdown+KaTeX로 렌더된다(2026-07-06)** — 산문 속 수식 조각은 반드시 `$...$`로 감싼다(예: `"A의 역행렬 — $AA^{-1}=A^{-1}A=I$"`, 차원은 `($m\times n$)`). 생짜 TeX(`A^{-1}` 등)를 달러 없이 두면 표기가 그대로 노출된다(검수 반려 대상). `symbols[].sym`은 렌더러가 `$`로 감싸므로 순수 식으로 저장.
- **`summary.narrative` — What·Why·When·How 서사형 카드(2026-07-06 신설, 파일럿: 수학 챕터2 §1·§2)**: 존재 시 렌더러는 표형(grid) 대신 **서사형 세로 흐름**으로 카드를 렌더한다(문답 헤더 + 산문 블록, 표/좌측 라벨 열 없음). 읽기 순서 고정: **What?**(무엇인지, 1~3문장 + 대표 공식 display) → **Why?**(①왜 배우는지(AI·실전 필요) ②이름의 유래·명명 배경 ③공식이 이렇게 생길 수밖에 없는 이유) → **When?**(대표 사용 장면 2~4개, AI/ML 맥락 우선) → **How?**(유도·도출 스케치 — 엄밀 증명 아님, 논리 흐름) → **간략 정리**(`recap_md`, 1~3줄 압축). 산문은 markdown+KaTeX(수식 조각은 `$...$` 래핑), **~습니다체**(§2b), 문답당 **2~5문장 내**(장황 금지 — "구 단위 짧게" 규칙은 서사형에는 적용하지 않되 본문 수준 장문은 반려). `what_formulas[]`는 `formulas[]`와 동일 구조(katex 순수식·vars). `narrative`가 있어도 `one_liner`는 여전히 필수(목록·메타·폴백용)이며 기존 `formulas`/`cautions`/`symbols`는 공존 가능하나 렌더러는 narrative 우선 시 표형 행을 렌더하지 않는다. 파일럿 미적용 섹션은 narrative 없이 기존 표형 카드를 유지한다.
- `summary.media`는 **1개**(대표 시각자료). 기존 viz 레지스트리(`visualizations/index.json`) id를 재사용하거나 신규 `.html`을 저작해 등록한다. `body.media[]`(본문 보조 시각화)와 **별개**다. **렌더 정책(2026-07-06): 정리 카드는 media를 렌더하지 않는다** — 본문 시각자료와의 중복 노출 방지. 필드는 대표 시각자료 지정 메타데이터로 데이터에만 보존.
- `code_illustration.code`는 **손으로 따라갈 소규모·결정론**(랜덤·파일 I/O·네트워크 금지). `static_output`은 그 코드를 실제로 돌린 출력과 일치해야 한다(검수 대상). `explanation_md`는 코드가 개념을 어떻게 구현하는지 짧게 설명.
- 두 필드 모두 **저작 톤은 §2b 공통**(고등학생도 이해 가능한 친절·자세함).

### 3.2 수학 본문 블록 흐름 `body.flow` (2026-07-07 신설 — math 신규 저작 표준)

수학 concept-only 섹션의 본문을 **[시각 → 설명 → 시각 → 설명 …] 교차 반복**의 블록 시퀀스로 저작한다 — "수학 개념을 쉽게 풀어 설명하는 동영상을 보는 느낌"이 목표 경험이다. concept.v1 additive 확장이며, **`flow`가 존재하는 섹션은 flow가 렌더 정본**이고 그 섹션에서 `body_md`·`media`·`summary`·`code_illustration`을 함께 쓰지 않는다(게이트 §8-13-1 배타 반려 — 이중 렌더·혼합 모델 방지).

```jsonc
{
  "id": "vector-addition",
  "title": "벡터 덧셈과 평행사변형",
  "body": {
    "katex": true,
    "citations": ["Strang2016-linear-algebra"],        // 내부 전용 규칙 유지(§3)
    "flow": [
      // ① 어떤 개념인지 — 도입 산문
      { "type": "text",
        "body_md": "벡터 두 개를 더한다는 건 무슨 뜻일까요? ..." },

      // [시각 → 설명] 단위: visual 블록 = 시각자료 + 바로 아래 해설(필수)
      { "type": "visual",
        "viz": "vector-addition-paths",                 // §6 viz id (신규는 §6.2 자체완결 HTML, frames는 동결 레거시)
        "caption": "a 먼저? b 먼저? 도착점은 같습니다",  // 선택 — 짧은 캡션 한 구
        "body_md": "위 그림의 버튼으로 두 경로를 비교해 보세요. a를 먼저 가든 b를 먼저 가든 ..." },

      // ② AI 연결
      { "type": "text", "body_md": "임베딩 공간에서 두 의미 벡터를 더하는 것이 바로 ..." },

      // 공식 정리(구 summary.formulas 흡수) — 중앙 display 패널로 렌더
      { "type": "formula",
        "katex": "a + b = b + a",                       // 순수 KaTeX 식($ 없이)
        "note": "덧셈 순서는 결과를 바꾸지 않음",        // 선택 — 한 줄 해석(구 단위, md+KaTeX)
        "plain": "어느 길로 가도 도착점은 같음",          // 선택 — "쉽게 말하면"(정직한 직역만)
        "vars": [{ "sym": "a", "meaning": "벡터 ($n$차원)" }] },  // 선택 — 기호 뜻

      // ③④ 수학 표기 vs 코드 표기 + 코드 시연(구 code_illustration 흡수)
      { "type": "code",
        "language": "python", "framework": "numpy",     // 생략 시 기본값 python/numpy
        "code": "import numpy as np\na = np.array([1., 2.])\nb = np.array([3., -1.])\nprint(a + b)",
        "explanation_md": "수학의 $a+b$가 코드에서는 성분별 `+` 하나로 끝납니다. ...",
        "static_output": "[4. 1.]" },                   // 실제 실행 출력과 일치(§3.1 규칙 이관)

      // ⑤ 실무 활용
      { "type": "text", "body_md": "실무에서는 사용자 행동 벡터를 합산해 ..." }
    ]
  }
}
```

블록 5종(판별 필드 `type`):

| 타입 | 필수 | 선택 | 렌더 |
|------|------|------|------|
| `text` | `body_md`(비어있지 않음) | — | 산문(markdown+KaTeX) |
| `visual` | `viz`(index.json 실재 id), `body_md`(**시각자료 바로 아래 해설 — 필수**, [시각→설명] 단위 강제) | `caption` | FrameViewer(frames) 또는 iframe(레거시 html) + 해설 |
| `formula` | `katex`(순수식, `$` 없이) | `note`, `plain`, `vars[]` | 중앙 display 공식 패널(구 정리 카드 공식 스타일) |
| `code` | `code`, `explanation_md` | `static_output`, `language`(기본 `"python"`), `framework`(기본 `"numpy"`) | 읽기 전용 코드 + 정적 출력(구 code_illustration 렌더) |
| `collapse` | `title`(비어있지 않음), `blocks[]`(1개 이상) | `default_open`(기본 `false`) | 접기 영역 — 제목 줄 클릭으로 내부 블록 묶음을 접고 편다 |

#### `collapse` — 접기 영역 (2026-07-28 신설)

심화·보충·긴 유도·참고처럼 **모든 학습자가 매번 읽을 필요는 없는 묶음**을 접어 둔다. 본문 길이를 줄이지 않고도 첫 화면의 인지 부하를 낮추는 장치다.

```jsonc
{ "type": "collapse",
  "title": "더 깊이 — 정규방정식 유도",          // 필수. 접힌 상태에서 보이는 유일한 단서라 내용을 예고해야 한다
  "default_open": false,                        // 선택(기본 false = 접힘). true면 펼친 상태로 진입
  "blocks": [                                   // 필수, 1개 이상. text·visual·formula·code
    { "type": "text", "body_md": "…" },
    { "type": "formula", "katex": "X^\\top X w = X^\\top y" }
  ] }
```

- **중첩 깊이는 1**이다 — `collapse` 안에 `collapse`를 넣을 수 없다(게이트 반려). 접기 안의 접기는 학습자가 무엇을 놓쳤는지 알 수 없게 만든다.
- **핵심 개념을 접지 않는다.** 접힌 내용만 읽지 않아도 그 절의 학습 목표에 도달할 수 있어야 한다 — 접기는 *심화·곁가지·반복 확인*용이고, 절의 논지가 접혀 있으면 검수가 반려한다.
- `title`은 "더 보기" 같은 빈 라벨이 아니라 **무엇이 들어 있는지** 말한다(예: "왜 로그를 쓰나 — 수치 안정성", "선택 — pandas로 같은 계산").
- 빈 `blocks`(내용 없는 접기)는 저장 시 폐기된다(편집기), 게이트에서는 반려된다.
- 접힌 상태로도 **검색·인쇄·스크린리더 접근이 가능해야 한다** — 렌더러는 내용을 DOM에 유지하고 시각적으로만 접는다.

규칙:
- **[시각→설명] 교차가 기본형**이다 — 긴 text 블록 연속(글 벽)이나 visual 블록 연속(시각 벽)을 피하고, 시각자료마다 그 아래 해설(`visual.body_md`)이 따라붙는다. visual 블록이 0개인 섹션은 게이트 warning(반려 아님 — 드물게 순수 서사 섹션 허용, 검수가 판단).
- 콘텐츠 축 ①~⑤(§3 규칙)를 흐름 안에서 다룬다 — 블록 타입으로 강제하지 않으며(억지 공식화·억지 코드화 금지), 축 적용/생략 사유를 `notes.md`에 섹션별 1줄로 기록해 검수자가 판단하게 한다.
- `formula`/`code` 블록의 세부 저작 규칙(katex 순수식·`$...$` 래핑·구 단위 짧게·소규모 결정론 코드·static_output 실제 실행 일치)은 §3.1의 해당 규칙을 그대로 이관 적용한다.
- 산문 전체 ~습니다체(§3 톤 규칙 공통).
- **제한 스타일 스팬(2026-07-07, 인라인 편집 2차)**: 학습자 산문 md 필드에 한해 제한된 인라인 스타일을 허용한다 —
  `<span data-color="primary|emphasis|muted|ink">…</span>`(폰트 색), `<span data-size="small|large">…</span>`(폰트 크기),
  `<span data-align="left|center|right">…</span>`(문단 정렬 — **문단 전체를 감싸는 단일 래퍼**로만; `<p>` HTML 블록은 내부 markdown/KaTeX 처리를 죽이므로 금지).
  값은 **디자인 토큰 enum만** — 원시 hex·`style=` 속성·`<font>` 등 그 외 표현은 게이트 반려(§8-16, paper-and-ink-design-system 토큰 규칙 정합).
  렌더러는 이 3패턴만 요소로 변환하고 **그 외 원시 HTML은 기존대로 literal 텍스트**(전면 rehype-raw 금지 — 기존 콘텐츠 렌더 시맨틱 불변).
  중첩은 color·size 조합까지(align은 최상위 래퍼만). 남용 주의 — 색·크기는 강조 보조 수단이고 본문 위계는 블록 구조가 담당한다.
- 저작 상세 가이드: curriculum-authoring 스킬 `references/math-track.md`.

---

## 4. `notebook.json` — 블록 배치형 빈칸 채우기 셀(우측) [변경됨]

[MVP] 실습은 **블록 배치형 빈칸 채우기(Parsons)**다. 셀 코드 일부를 빈칸(슬롯)으로 비우고, 셀 하단에 제시된 코드 **블록**을 클릭/배치해 채운다. 검증은 **슬롯 매칭(결정론, 실행 불필요)**이며 LLM·골든·샌드박스가 필요 없다 — **[3차 개정 2026-07-12] 실행 계층은 전면 STATIC**(REAL 셀 실제 실행은 MVP 제거, [향후 검토 — Phase G 동반]).

### 4.0 구현(implementation) 배열 [3차 개정 2026-07-12 — frameworks 고정 축 폐기]

각 코드 셀은 `implementations[]` **1개 이상**을 갖는다. 각 구현 = `{stack, role, variants{...}}`.

- **`stack`(등록 enum)**: `python, numpy, pandas, sql, matplotlib, seaborn, sklearn, xgboost, pytorch, torchvision, transformers, openai_compat_api, diffusers, gymnasium, dockerfile, yaml, cli, onnx, cpp(Production Lens 전용), tensorflow(보존 전용 — 신규 저작 금지, 아래 이관 규칙 참조)`. 미등록 스택은 게이트 반려. 과목별 사용 스택은 `curriculum-authoring/references/subjects/` 가이드가 정본.
  > **[2026-07-19 보정]** `tensorflow`는 3차 개정 당시 enum에서 누락됐으나, 같은 절의 이관 규칙이 "tensorflow 구현은 보존"을 요구해 **등록 enum과 보존 요구가 서로 모순**했다(구현 시 CHECK 제약과 충돌로 발견). enum에 추가해 해소하되, 신규 저작은 금지하고 `archived_implementations[]`로만 보존한다 — 렌더·검증 경로에는 올라오지 않는다.
- **`role`**: `"practice"`(실무 — 기본) | `"scratch"`(원리). 원리 구현은 **결정적 개념 화이트리스트**(subjects/ 가이드의 소유표)에만 허용 — 억지 스크래치(실무 라이브러리의 from-scratch 재현) 반려.
- **구현 1개 = 순차 배치형 셀(기본)**. 원리와 실무는 학습 목표가 다르므로 **별도 셀로 순차 배치**한다.
- **구현 2개 = 탭 병기형 셀** — 허용 기준은 **셀 단위 1:1 대응**: 두 구현이 같은 학습 목표·같은 입출력 의미의 셀을 각자 완결되게 표현할 때만(예: ④DL 학습 루프 numpy↔pytorch, ①벡터화 python↔numpy). 줄 단위 대응은 요구하지 않음. 렌더러는 구현 개수로 자동 분기(모드 플래그 없음). 탭 셀은 notes.md에 사유 기록 + 게이트 warning + 검수 승인(math HTML viz 예외와 동일 패턴).
- **기존 `frameworks{numpy,pytorch,tensorflow}` 저작분 이관 규칙**: `frameworks.X.variants` → `implementations[]`의 `{stack:"X", role:(numpy면 "scratch" 판단, 그 외 "practice"), variants}`로 기계 변환. 이관 전 데이터는 렌더 폴백 유지, tensorflow 구현은 보존·미렌더.

각 구현은 `variants.{easy,medium,hard}`(연습 난이도)를 갖는다 — 변형 수 정책은 §4.2.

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
      "implementations": [
        { "stack": "numpy", "role": "scratch",          // 구현 배열(§4.0) — 구 frameworks 폐기(이관 규칙 참조)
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
        },
        { "stack": "pytorch", "role": "practice", "variants": { "easy": {}, "medium": {}, "hard": {} } }
        // 구현 2개 = 탭 병기(셀 단위 1:1 대응일 때만 — §4.0). 기본은 구현 1개(순차 배치).
      ]
    }
  ]
}
```

탭 병기 셀의 두 구현은 **동일 학습 목표**를 가지며(§4.0 셀 단위 1:1), 코드는 실제로 달라야 한다(형식적 복붙 반려). `full_solution`/`slots`/`block_split`/`static_output`은 존재하는 모든 구현·변형에 **항상** 존재한다.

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

**난이도 운영 = 시스템 순차 졸업**(easy → medium → hard). 단일 학습 경로이며 유저가 임의로 고르는 토글이 아니다. easy는 숙련자가 빠르게 통과하도록 가볍게 설계해 초반 이탈을 줄인다(이는 개념 본문 `body`와는 **별개 축**이다).

**변형 수 정책 [3차 개정 2026-07-12 — 역할별 차등]:** `role:"practice"`(실무) 구현 = **3변형 필수**(순차 졸업의 본체). `role:"scratch"`(원리) 구현 = **easy·medium 2변형까지 허용**(hard 생략 가능 — hard 회차에는 medium 폴백 서빙). 근거: 원리 구현의 목적은 개념 확인이라 전체 재구성(hard)의 훈련 가치가 낮고 저작 비용은 최대 — "억지 hard" 방지. 생략 시 notes.md에 기록.

**[4차 개정 2026-07-24 — 단일 구성 허용(트랙별 선택)]:** 트랙 표준이 채택하면 셀을 **단일 변형**(`variants`에 난이도 키 1개, 관례상 `easy`·`reveal_on_complete:false`·distractor 없음)으로 저작할 수 있다 — 난이도 축 없이 한 회차로 완결하는 관찰 중심 실습. 렌더러는 미저작 난이도 요청에 medium→easy 순 폴백으로 서빙하고, 노트북의 전 셀이 단일 변형이면 문제 풀기의 졸업 바를 숨긴다(2026-07-24, resolveVariant·ProblemView). 현재 채택: **ML 트랙**(ml-track.md v2 — 사용자 확정). math·programming·cv 기존 3변형 계약은 불변.

### 4.3 졸업 가능(graduation-ready) 원칙 [신규]

`full_solution` + `slots` + `block_split`을 **항상** 저장하므로, 향후 AI 컴파일러 연동 시 **추가 제작 없이** '블록 배치 → 빈칸 직접 타이핑 → 셀 전체 작성' 모드로 무비용 확장된다. MVP는 블록 배치 모드만 제공한다. 구현 배열 계약(§4.0 — 2026-07-12 3차)과 개념 본문 계약(`body` 단일 본문 — 2026-07-12)은 유지된다.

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

### 4.5 출력 규격 — typed output `outputs[]` [신설 2026-07-29, additive]

> 3차 개정(2026-07-12) ⑦이 예약해 두고 본문이 없던 절이다. §1 디렉토리 레이아웃의 `outputs/`도 같은 절을 가리키고 있었다. 계약 정본 = `_workspace/contracts/notebook-cell-outputs.md`.

`static_output`(문자열, **항상 필수**)은 출력의 **평문 표현**이다. 표·그림처럼 평문으로 표현할 수 없는 출력은 형제 필드 `outputs[]`(선택)에 구조화해 저작한다. **`outputs`가 있으면 렌더 정본**이고 `static_output`은 폴백·대체텍스트·검색 텍스트로 남는다. `outputs`가 없으면 기존 동작과 완전히 동일하다(**하위호환 하드 요구** — 기존 저작분은 수정 대상이 아니다).

원소 타입은 `stream | table | image | error` 4종이며 배열 순서 = 렌더 순서(주피터와 동일하게 한 셀이 출력 여러 개를 낼 수 있다).

```jsonc
{
  "static_output": "[matplotlib figure] 2×5 격자: CIFAR-10 샘플 10장…",   // 불변 — 폴백·alt 소스
  "outputs": [                                                            // additive(선택)
    { "type": "stream", "text": "epoch 0 loss=2.31\n" },
    { "type": "table",
      "columns": ["passenger_count", "trip_distance"],
      "rows": [[1, 2.4], [2, 0.9]],                    // 각 행 길이 == columns 길이(직사각)
      "index": ["0", "1"],                              // 선택 — pandas 인덱스 라벨
      "dtypes": ["int64", "float64"],                   // 선택 — 표 하단 dtype 줄
      "caption": "2 rows × 2 columns",                  // 선택
      "truncated": { "rows_total": 995 } },             // 선택 — 생략 행 표시
    { "type": "image",
      "src": "cell-sample-plot/pytorch-1.webp",         // outputs/ 기준 상대 경로(.webp | .png)
      "alt": "CIFAR-10 샘플 2×5 격자. 각 이미지 위에 클래스 이름.",  // 필수 — 빈 문자열 반려
      "width": 2000, "height": 800,                     // 내재 픽셀 — 레이아웃 박스 예약
      "source": "src/cell-sample-plot.py",              // 재현 소스 — 커밋 필수
      "caption": "학습 데이터 앞 10장" },                 // 선택
    { "type": "error", "text": "Traceback (most recent call last):\n…",
      "ename": "ValueError", "evalue": "shapes not aligned" }   // ename/evalue는 선택
  ]
}
```

| type | 필수 | 선택 |
|------|------|------|
| `stream` | `text`(비어있지 않은 문자열) | — |
| `table` | `columns`(1개+), `rows`(각 행 길이 == columns 길이) | `index`, `dtypes`, `caption`, `truncated` |
| `image` | `src`, `alt`, `width`, `height`, `source` | `caption` |
| `error` | `text` | `ename`, `evalue` |

`outputs`가 존재하면 **길이 1 이상**이어야 한다. 출력이 없는 셀은 필드를 아예 두지 않고 `static_output: ""`로 남긴다(빈 배열은 저작 실수로 본다).

**이미지 자산**은 레슨 `outputs/` 하위 **파일**이다(data URI 금지 — 페이로드 33% 인플레이션·HTTP 캐시/lazy 상실·git diff 불능). `src`·`source`는 `outputs/` 기준 상대 경로이며 base URL은 문서에 싣지 않는다(레슨 id에서 파생 — 문서에 필드를 더하면 시드 왕복 무손실이 깨진다).

```
{lesson}/outputs/{cell_id}/{stack}-{n}.webp    # 이미지(.webp 1순위, .png 허용)
{lesson}/outputs/src/{cell_id}.py              # 재현 소스 — 커밋 필수
```

경로는 파생하지 않고 `src`로 **명시 선언**한다 — 같은 그림을 easy/medium/hard 3변형이 **공유**해야 하기 때문이다(정답 동작은 난이도 불변 — §4.4의 난이도-불변 원칙). 규약 경로는 권고이고 게이트가 단언하는 것은 "선언된 경로에 파일이 실재하는가"다.

**재현성**: 모든 `image` 출력은 그것을 만든 `.py`를 함께 커밋하고 `source`로 선언한다. 재실행 시 동일 산출이 나오도록 `matplotlib.use("Agg")` · 명시 시드(`np.random.seed(0)` 등, 무시드 난수·`datetime.now`/`time.time` 금지) · `figsize`/`dpi` 상수 고정 · `bbox_inches="tight"` 금지(폰트 메트릭에 따라 크기가 흔들린다) · `facecolor="white"` 고정을 지킨다. 게이트는 "소스 실재 + 선언 크기와 실제 파일 일치"까지 단언한다 — 바이트 동일성은 matplotlib 버전 종속이라 단언하지 않는다(규율이지 게이트가 아니다).

**시각자료(§6)와의 구분**: viz는 교육적 삽화이므로 토큰화 SVG(경로 C, `tools/viz/mplsvg.py`)로 테마에 반응한다. 셀 출력은 **학습자가 주피터에서 볼 그림의 재현**이므로 matplotlib이 실제로 그린 래스터를 그대로 쓴다 — 셀 출력은 **코드가 화면에 같이 있어서**, 팔레트를 브랜드 토큰으로 치환하면 `color='tab:orange'`라 쓰인 코드 옆에 coral 막대가 놓이는 셈이라 콘텐츠가 학습자를 속이게 된다. `imshow` 계열(픽셀 데이터)은 SVG화 이득이 원리적으로 0이기도 하다. 다크 테마에서도 **반전하지 않고** 흰 그림에 프레임을 두른다(실제 주피터 다크 테마와 동일 동작).

`reveal_on_complete` 시맨틱은 불변이다. "출력 있음" 판정만 `outputs[] 비어있지 않음 ∨ static_output 비어있지 않음`으로 확장되며, 공개 전에는 이미지를 DOM에 렌더하지 않는다.

> **[유예] `is_illustrative`**: 3차 개정 ⑦이 함께 예약했으나 이번 슬라이스에서는 도입하지 않는다. MVP는 실행 계층이 전면 STATIC이라 전 출력이 저작 산출물이므로 셀별로 값이 갈리지 않는다(정보량 0). REAL 실행 셀과 저작 셀이 공존하는 P-Gate에서 부활시킨다.

> **[유예] 다크 변형 `src_dark`·백엔드 이미지 서빙 라우트**: 전자는 저작 2배 비용 대비 이득 미검증, 후자는 이미지가 git 커밋 자산이고 `outputs`가 편집기 잠금 필드라 DB 경유 이유가 없다. 둘 다 additive로 나중에 붙일 수 있어 이 계약이 막지 않는다.

---

## 5. `applied.json` — 응용 예제 + 아키텍처 = **Production Lens** (모델 레슨 한정)

`metadata.is_model_lesson == true`일 때만 존재한다(기초 레슨은 생략). 아키텍처는 **구조화된 nodes/edges가 정본**이며 `mermaid`는 파생 렌더, `svg_cache`는 선택적 사전렌더다. 구조화 그래프는 블록빌더 DAG·성능 예측기(`system-architecture` §4)가 재사용한다.

> **[변경됨 2026-07-12] Production Lens 매핑:** 전략 v1.1의 **Production Lens**(모델이 실제 서비스에서 어떻게 쓰이는지 보여주는 실무 응용 섹션 — 예: XGBoost 신용평가/이탈예측 파이프라인, CNN 전이학습+ONNX/TensorRT 추론, LLM RAG, 추천 배치 추론)는 이 `applied.json`을 데이터 그릇으로 사용한다. **모든 챕터에 저작하지 않는다** — 실무 연결이 명확한 챕터에만(콘텐츠 제작 부담 관리, 확정). C++/ONNX/TensorRT 심화도 기본 탭이 아니라 이 축으로만 등장한다. Pro 플랜 노출 정책(Free 미노출)은 렌더/권한 계층 소관이며 스키마는 불변.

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

## 6. 시각화 — `visualizations/index.json` + 에셋

시각화는 에셋 파일로 저장하고 id로 참조한다(인라인 문자열 금지 — JSON 비대화·diff 불가·CSP 샌드박스 곤란). 레지스트리(`index.json`)가 메타데이터·바인딩·샌드박스를 선언한다.

**[개정 2026-07-27 — DESIGN v3 §1] 신규 저작은 트랙·정적/조작 구분 없이 `type:"interactive"` 자체완결 HTML 하나다.**
정적 도식과 조작형이 도구로 갈리던 v2 이원화를 폐기한다. 판단 기준은 아래 두 줄이 전부다:

- **신규·재저작 → §6.2 자체완결 HTML(`type:"interactive"`)**. 2D는 순수 SVG/CSS/vanilla JS, 3D는 Plotly(WebGL). 수식은 MathML. **matplotlib 신규 저작 금지.**
- **`type:"frames"` → §6.1 동결 레거시**. 렌더러(FrameViewer)는 계속 지원하나 **신규 등록 금지**. 해당 절을 손댈 때 HTML로 이관한다(일괄 변환하지 않음).

v2의 "math 트랙 HTML viz 신규 억제" 조항은 **폐기**한다 — 이제 HTML이 전 트랙 표준이다.

**[개정 2026-07-30 — CSP 소유권 계약] `sandbox`에서 저작자가 적는 것은 `max_height_px` 하나다.**
`csp`·`iframe_attrs`·`design_tokens`는 렌더러 소유이거나 무시되는 필드이며 신규 저작에 적지 않는다.
기존 자산의 해당 필드는 무해한 잔여로 남기고 일괄 제거하지 않는다. 규약 전문은 §6.3, 계약 근거는
`_workspace/contracts/viz-sandbox-csp.md`.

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
        "max_height_px": 480                     // 첫 보고 전 폴백 + 콘텐츠별 안전 상한(§6.3)
      }
    }
  ]
}
```

샌드박스·디자인 제약(`tools/viz/DESIGN.md` / 수학 트랙 시각자료 표준 정합 — UI용 `design.md`와 별도):
- iframe `sandbox="allow-scripts"`만(no `allow-same-origin`, no top-navigation). **외부 네트워크 호출 금지**(자체완결).
- viz는 **인라인 hex 금지**, `var(--viz-*)` 토큰만 사용하며 `tools/viz/DESIGN.md` 팔레트를 따른다.
- 품질 게이트가 에셋의 `sandbox` 선언 존재와 외부 `http(s)://` 페치 부재를 검사한다(§8-3).

### 6.1 `type:"frames"` — 사전 렌더 프레임 상태 시각자료 [**동결 레거시 · 신규 등록 금지 (2026-07-27 DESIGN v3)**]

아래는 기존 686건 자산을 계속 렌더하기 위한 규격이다. 신규 저작은 §6.2를 쓴다. 이관 시 `frames/*.webp`·`src/*.py`는 삭제하지 않고 남기되 `index.json` 참조만 끊는다.

**실시간 인터랙션 없음.** 필요한 개념에만 **상태 전환 버튼**을 두고, 버튼이 **미리 렌더된 프레임(이미지 src)을 교체**한다(예: [경로 a→b] / [b→a] / [겹침]). 상태별로 **개별 프레임**(또는 짧은 전환 클립)을 렌더한다 — **하나의 긴 GIF로 묶지 않는다**(임의 상태 점프·되돌아가기를 위함). 기하학적 내용의 렌더 도구는 **Manim**을 표준으로 한다.

```jsonc
{
  "id": "vector-addition-paths",
  "title": "벡터 덧셈 — 두 경로",
  "type": "frames",
  "bound_section": "vector-addition",
  "frames": {
    "default_state": "a-then-b",
    "aspect_ratio": "16:9",                              // 프레임 로드 전 박스 확보(레이아웃 시프트 방지)
    "source": "src/vector_addition_paths.py",            // Manim/matplotlib 소스 — 함께 커밋(재렌더 재현성)
    "renderer": "manim",                                  // "manim" | "matplotlib" (검수·재렌더 참고)
    "states": [
      { "id": "a-then-b", "label": "경로 a→b",
        "frame": "frames/vector-addition-paths/a-then-b.webp",
        "alt": "a를 먼저 이동한 뒤 b를 이동한 경로" },
      { "id": "b-then-a", "label": "경로 b→a",
        "frame": "frames/vector-addition-paths/b-then-a.webp", "alt": "..." },
      { "id": "overlap", "label": "겹침",
        "frame": "frames/vector-addition-paths/overlap.webp", "alt": "..." }
    ],
    "clips": [                                            // 선택 — 상태쌍별 짧은 전환 클립(없으면 즉시 교체)
      { "from": "a-then-b", "to": "b-then-a",
        "asset": "frames/vector-addition-paths/a-then-b__b-then-a.webm" }
    ]
  }
  // frames 타입은 asset·sandbox·params 불요(정적 이미지 — 스크립트 0, 샌드박스 무의미)
}
```

규칙:
- `states`는 **1개 이상** — 1개면 정적 그림(버튼 없음, Manim 스틸도 이 타입으로 통일). **2개 이상이면 각 상태에 `label` 필수**(상태 버튼 텍스트). 상태는 2~4개 권장(비교·전환·겹침이 학습 포인트일 때만 다중 상태).
- 파일 형식: 프레임 = `.webp`/`.png`, 클립 = `.webm`/`.mp4`(상태 전환마다 **개별 파일**). **`.gif` 전면 금지**(게이트 §8-15 — 긴 GIF로 상태를 묶는 우회 차단).
- 파일 레이아웃: `visualizations/frames/{viz_id}/{state_id}.webp` · `visualizations/frames/{viz_id}/{from}__{to}.webm`(클립) · `visualizations/src/{viz_id}.py`(**소스 커밋 필수**).
- **Manim 정책**: 저작자가 로컬에서 렌더 → 프레임 + `.py` 소스를 함께 커밋. **파이프라인·게이트는 Manim을 실행하지 않는다** — 파일 실재·확장자·참조 정합만 검증(§8-14). 렌더 이미지에는 토큰 주입이 불가하므로 디자인 정합(화이트 캔버스·`#1d1d1f` ink·단일 블루 `#0066cc`)은 저작 표준(math-track.md 팔레트 상수)으로 강제하고 검수가 육안 확인한다.
- `alt`는 모든 프레임에 필수(접근성 — 그 상태가 무엇을 보여주는지 1문장).
- **[additive 2026-07-28] 자산 텍스트 언어 = 한국어**: 상태 버튼 `label`·`alt`·자산 안 라벨은 본문과 같은 한국어로 쓴다(구 "영문 전용" 규율 폐기 — 사용자 결정). 전문 용어는 `정밀도(precision)`처럼 영문 병기. **영어 원문은 폐기하지 않고 숨겨 보존**한다(추후 글로벌 버전) — 선택 필드 `label_en`·`alt_en`(states·steps 공통)에 남기며 **렌더러는 이 필드를 표시하지 않는다**. 자산 파일 안의 영어 원문은 생성 소스의 `L(ko, en)`(파이썬) 또는 `data-en` 속성(손저작 HTML)에 보존한다(tools/viz/DESIGN.md §3-1). 게이트의 "자산 내 한글 0" 검사는 함께 폐지됐다(§8-15-4).
- **[additive 2026-07-16] `states[].steps`** — 상태 **내부** 세부 스텝 배열(`[{id,label,frame,alt?}]`, 2개 이상). 렌더러(FrameViewer)가 컨트롤을 **2줄**로 구성한다 — **윗줄 = 각 상태 열 위의 step 버튼, 아랫줄 = 상태 버튼**. step 버튼 클릭 = 그 상태로 전환 + 해당 스텝 프레임 표시. 상태 버튼은 굵은 축(예: CPU/GPU), steps는 그 안의 세밀한 진행(예: CPU step 20→21→22 = 한 스텝에 픽셀 1칸, GPU 발사 전→발사)일 때 사용. `frame`은 반드시 `steps[0].frame`과 동일(미지원 렌더러 폴백), step `alt` 생략 시 상태 alt 사용. 게이트: 배열 2개 이상 · 각 step `id`/`label` 존재 · 전 프레임 실재·`.webp|.png` · `steps[0].frame==frame`(§8-14 확장). 여전히 사전 렌더 정적 이미지만 사용(인터랙티브 HTML 아님).
- 개념 섹션과의 바인딩은 기존과 동일(`bound_section` + §3.2 `visual.viz` 참조).

### 6.2 자체완결 HTML — 신규 표준 (2026-07-27 신설, DESIGN v3)

2D·3D, 정적·조작형을 가리지 않고 **한 자산 = 한 `.html` 파일**이다. 등록은 §6 상단 예시와 동일한
`asset`/`type:"interactive"`/`sandbox` 형태를 쓰며 `frames` 블록은 두지 않는다.

```jsonc
{
  "id": "weighted-sum-receipt",
  "title": "한 행의 가중합 영수증",
  "type": "interactive",                    // 정적 도식도 동일 — "상태 1개"일 뿐이다
  "bound_section": "line-and-hyperplane",
  "asset": "weighted-sum-receipt.html",     // visualizations/ 바로 아래
  "sandbox": {
    "max_height_px": 600                    // 자동 맞춤 폴백 + 안전 상한(§6.3). csp·iframe_attrs는 적지 않는다
  }
}
```

규칙(전문은 `tools/viz/DESIGN.md` §4·§5):

- **자체완결**: 외부 `http(s)://` 요청 0. 스크립트·이미지는 인라인. 예외는 MathML/SVG 네임스페이스(`www.w3.org`)뿐. **웹폰트는 자산이 싣지 않는다** — 렌더러가 주입한다(§6.3-3).
- **토큰만 사용**: `tokens.css` 내용을 `:root`로 인라인 복사하되 값을 고치지 않는다. `:root` 블록 밖 **inline hex 금지** — `var(--viz-*)`만 쓴다. **[정정 2026-07-30]** 이 `:root` 복사본은 iframe 밖에서 파일을 직접 열 때의 **폴백**이다. 현재 렌더러는 `--color-*` 계열만 주입하고 `--viz-*`는 주입하지 않으므로, 색 토큰은 사실상 자산의 이 복사본이 최종값이다(구 문면 "부모가 iframe에 토큰을 주입해 덮어쓴다"는 실제 동작과 달라 폐기 — 색 토큰 주입 방향은 미결, `_workspace/contracts/viz-sandbox-csp.md` §8-2). 폰트 토큰(`--viz-font`·`--viz-mono`)은 예외로 **렌더러 주입이 이긴다**(§6.3-3).
- **수식은 MathML**. 이미지로 굽지 않는다(텍스트·검색·스크린리더·확대 보존).
- **자산 안 텍스트는 한국어** [개정 2026-07-28 — 구 "영문·숫자·수식만" 규율 폐기]. 라벨·범례·버튼·readout을 본문과 같은 언어로 읽게 한다. 전문 용어는 `정밀도(precision)`처럼 영문 병기. 라벨은 짧게(구 단위), 긴 해설은 여전히 `concept.json`의 `visual.body_md` 몫이다. **영어 원문은 숨겨서 보존**한다(글로벌 버전용) — 파이썬 생성은 `L("손실", "loss")`, 손저작 HTML은 `<text data-en="loss">손실</text>`, 상태 라벨·alt는 `index.json`의 `label_en`·`alt_en`. 저작 규율 정본은 `curriculum-authoring/references/visualization-standard.md` §4다.
- **상태**는 유한 개 버튼(`<button aria-pressed>`)으로 표현한다. 정적 도식이면 버튼 블록을 두지 않는다. 상태 2~4개 권장.
- **결정론**: `Math.random()`·`Date.now()`·`new Date()` 금지(diff·리뷰 재현성).
- **수학 정확도 선언 필수**: `<script type="application/json" id="viz-math">` 블록. 수치가 하나라도 있으면 `kind:"numeric"` + `claims[]`, 순수 도식이면 `kind:"diagram"` + `claims:[]`. 수치 자산은 DOM을 건드리지 않는 순수 함수 블록 `<script id="viz-math-js">`를 함께 둔다. 검증은 `python3 tools/viz/mathcheck.py <경로>` — 자산의 JS를 node로 단독 실행한 값과 `claims[].ref`(sympy로 정의에서 다시 세운 식)가 허용오차 안에서 일치해야 통과한다(게이트 15-4).
- 파일 레이아웃: `visualizations/{viz_id}.html` · 생성 경로일 때만 `visualizations/src/{viz_id}.py`(`tools/viz/svgkit.py` 사용).
- 뼈대는 `tools/viz/template2d.html`을 복사해 시작한다.

### 6.3 `sandbox` — CSP·높이·폰트의 소유권 [신설 2026-07-30, 계약 `_workspace/contracts/viz-sandbox-csp.md`]

`type:"interactive"|"plot"|"animation"` 자산은 `sandbox="allow-scripts"` + `srcDoc` iframe으로
렌더된다(`type:"frames"`는 iframe을 쓰지 않으므로 이 절의 대상이 아니다 — §6.1). 이 iframe은
`allow-same-origin`이 없어 **opaque origin**이며, 그래서 부모 문서의 CSS·`@font-face`·오리진 권한이
**하나도 상속되지 않는다.** 이 절은 그 결과로 무엇을 렌더러가 책임지고 무엇을 저작자가 적는지를
정한다.

**저작자가 적는 것은 `max_height_px` 하나다.**

| 필드 | 소유 | 신규 저작 |
|---|---|---|
| `max_height_px` | 저작자 | **적는다**(생략 시 480) |
| `csp` | **렌더러** | **적지 않는다** — 아래 (1) |
| `iframe_attrs` | 렌더러 | 적지 않는다 — 렌더러가 `allow-scripts`로 하드코딩하며 자산 값을 읽지 않는다 |
| `design_tokens`(항목 직속) | — | 적지 않는다 — 읽는 코드가 없다. 116건에 `"inherit"`로 남아 있으나 무시된다 |

`sandbox` 블록 자체는 계속 필수다(게이트 §8-3). `max_height_px`만 담아도 통과한다.

**(1) `csp`는 deprecated — 렌더러 단독 소유다.**
유효 CSP는 렌더러가 계산해 srcDoc `<head>` 최상단 `<meta http-equiv="Content-Security-Policy">`로
집행한다. base는 `default-src 'none'; img-src data:; script-src 'unsafe-inline'; style-src 'unsafe-inline'; font-src <오리진>`이며,
`font-src` 오리진 목록은 배포 토폴로지에 달려 있어 저작자가 알 수 없다. **자산의 `csp` 값은 읽지
않는다** — 병합하지도, 좁힘을 허용하지도 않는다. 기존 자산 136건의 `csp`는 무해한 잔여 필드로
남으며 일괄 제거하지 않는다(해당 레슨을 다른 사유로 손댈 때 함께 정리).
`img-src data:`는 커밋된 래스터를 자체완결 HTML에 내장한 이관 자산만 렌더하며 네트워크 이미지
오리진은 열지 않는다. 그 밖에 base보다 넓은 권한이 필요하면 렌더러 쪽 허용 목록으로 확장하고
계약을 개정한다 — 자산에 자유 문자열로 되돌리지 않는다.

> 근거: 이 필드는 136건 전부에 선언돼 있었으나 렌더러가 한 번도 읽지 않아 **집행된 적이 없고**,
> 값이 그 자산에 맞는지 검사하는 게이트도 없다. 검증되지 않는 보안 정책 입력을 유효 정책에
> 병합하지 않는다.

**(2) `max_height_px`는 자동 맞춤 전 폴백이자 콘텐츠별 안전 상한이다.**
opaque origin iframe의 DOM을 부모가 직접 읽지는 않는다. 대신 렌더러가 주입한 브리지가
`postMessage`로 자연 높이를 보고하고, 부모가 iframe source·opaque origin·메시지 판별자·일회성
channel·finite 값을 모두 검증한 뒤 viewport를 맞춘다. 정상 높이는
`min(보고한 자연 높이 + 측정 여유, max_height_px)`이며 120px 이상, 전역 1600px 이하로 제한한다.

- 첫 유효 보고 전이나 브리지 실패 시에는 `max_height_px`가 그대로 폴백 높이가 된다.
- 자산이 더 작으면 iframe도 줄어 하단의 의미 없는 공백을 없앤다.
- 상태·폰트·폭 변화로 자산이 커지거나 작아지면 다시 보고해 양방향으로 맞춘다.
- 보고 높이가 안전 상한을 넘으면 스크롤을 숨기지 않는다. 잘림을 막는 실패 안전장치로 남기고,
  자산을 압축하거나 검수 근거와 함께 상한을 올린다.
- 자동 맞춤 자산은 `html/body`나 주 컨테이너 높이를 `100vh`·`height:100%`처럼 현재 iframe
  viewport에 결합하지 않는다. 이 패턴은 기존 높이를 자연 높이로 다시 보고해 축소를 막는다.

세부 메시지·측정·검증 계약은 `_workspace/contracts/viz-sandbox-csp.md` §5를 따른다. 필드명은
호환을 위해 유지한다.

**(3) 폰트는 렌더러 보장 사항이다.**
opaque origin iframe에는 부모의 `@font-face`가 상속되지 않는다. 렌더러가 (i) srcDoc에 `@font-face`를
주입하고 (ii) 그 오리진을 CSP `font-src`에 넣고 (iii) 그 오리진이 CORS 헤더를 보내도록 보장한다 —
셋 중 하나라도 빠지면 열람자 OS 로컬 폰트로 폴백해 자연 높이와 줄바꿈이 흔들린다. 자산이 할 일은
하나뿐이다:

- 본문 텍스트는 `font-family: var(--viz-font)`, 등폭은 `var(--viz-mono)`. **폰트 패밀리 이름을
  자산이 직접 적지 않는다.**
- 자산 `:root`의 `--viz-font` 값은 iframe 밖에서 파일을 직접 열 때만 쓰이는 **폴백**이다.
  최종 값은 렌더러가 정하며, 렌더러 주입이 자산 `:root`를 이긴다.

> **미해결(2026-07-30)**: `--viz-mono`는 `tools/viz/tokens.css`·`template2d.html` 어디에도 정의가
> 없는데 9개 자산이 이미 사용 중이다. 렌더러 주입 대상에 포함되면 자산 변경 없이 해결된다.
> 그때까지 신규 자산은 `var(--viz-mono, ui-monospace, Menlo, monospace)`처럼 폴백을 함께 적는다.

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

**커리큘럼 자유 접근 정책 (2026-07-06):** `prerequisites`는 **권장 선행(표시용)** 메타데이터다 — 학습 순서를 추천할 뿐, 서버·클라이언트 어디서도 레슨 접근을 잠그는 데 사용하지 않는다(모든 발행 레슨은 누구나 즉시 접근 가능; AI 백그라운드가 있는 학습자는 원하는 레슨만 골라 학습). 저작 시에는 여전히 점증적 설계(앞 레슨 개념 재사용)를 전제로 채우되, 이는 추천 경로이지 잠금 조건이 아니다. 문제 난이도 easy→medium→hard **시스템 순차 졸업(§4.2)은 별개 축으로 그대로 유지**된다.

**루트(추천 경로) 레이어 (2026-07-06 확정, [향후] 스키마 설계):** 커리큘럼의 최종 형태는 **공통 기초(Foundation: 데이터 핸들링·AI 수학·핵심 ML·딥러닝 기초) → 3루트(AI 엔지니어★콘텐츠 MVP / AI 리서치 / 응용 도메인(무순서))** 체계다(기획서 §5). 과목 트랙(`tracks[]`: math/ml/nlp/cv 등)은 **콘텐츠 저장·표시 축으로 유지**하고, 루트는 그 위에서 레슨들을 추천 순서로 엮는 큐레이션 레이어다 — [향후] `routes.v1`(루트→스테이지→레슨 참조, curriculum.v1에 additive) 설계 예정이며 이 문서에서는 아직 스키마를 확정하지 않는다. 루트는 자유 접근 정책과 정합해야 한다: **선수강 강제·접근 잠금에 사용 금지**(추천 표시 전용). math 트랙의 태그 정리(F-CURR-001 `tags`)가 이 "순서를 모르는 학습자에게 정돈된 추천을 제공"하는 방식의 선례다.

---

## 8. 품질 게이트 단언 (요약 — 상세는 content-pipeline/references/quality-gates.md)

단계 2(Validate) 단언:
1. **[재개정 2026-07-19] 구현 배열 존재**: 모든 코드 셀에 `implementations[]`가 **1개 이상** 존재하고 각 구현의 `variants`가 비어있지 않음. `stack`은 §4.0 등록 enum 18종 중 하나(미등록 반려), `role`은 `practice|scratch`. **특정 스택을 필수로 요구하지 않는다** — 과목이 쓰는 스택은 `curriculum-authoring/references/subjects/` 가이드가 정본이며(①은 python·pandas·sql·matplotlib, ④는 numpy·pytorch 등), 셀에 필요한 스택만 저작한다. 구현 2개는 §4.0의 "셀 단위 1:1 대응" 기준을 만족할 때만(warning + notes 사유 + 검수 승인), 3개 이상은 반려. *(구 문구 "모든 코드 셀에 numpy·pytorch 변형 필수"는 2차 개정 잔여로, 고정 프레임워크 축을 폐기한 §4.0 3차 개정과 충돌해 폐기한다 — 그대로 두면 python/pandas/sql 노트북이 저작 즉시 반려된다.)*
2. **개념 본문 존재 [2026-07-12 재개정]**: 전 트랙 — `body.flow`(신규 표준)가 비어있지 않거나 `body.body_md`(레거시 유예)가 비어있지 않음. **신규 저작에 `depth.easy/master`가 있으면 반려**(이중 깊이 폐지). 기존 depth 저작분은 레거시 유예 — `body`가 없고 `depth`만 있으면 warning(재저작 시 단일 body 이관 대상 플래그, 하드 반려 ✗). 구 `depth_parity` 단언은 폐기.
3. **viz 샌드박스**: 모든 viz 에셋이 `sandbox` 선언을 갖고 외부 네트워크 참조가 없음.
4. **모델 레슨 정합**: `is_model_lesson`이면 `applied.json`의 `applied_example`·`architecture`가 존재.

단계 2(Validate) 블록 배치형 신규 단언 [변경됨]:
5. **`full_solution` 존재**: 모든 코드 셀의 모든 변형(easy/medium/hard)에 `full_solution`이 존재하고 비어있지 않음.
6. **`block_split` ↔ `full_solution` 정합**: `block_split.blocks`를 정답 순서로 결합하면 `slots` 정답 토큰을 포함해 `full_solution`을 재구성함(불일치 시 반려).
7. **`distractors`는 medium만**: easy·hard 변형에는 `distractors`가 없고 정답 블록만 존재. medium은 오답 수 = 정답 블록 수(총 2N).
8. **`static_output` 존재**: 모든 코드 셀의 모든 변형에 `static_output`과 `reveal_on_complete`가 존재(easy=`false`, medium/hard=`true`). **`outputs`가 있어도 이 단언은 완화되지 않는다**(§4.5 — `static_output`은 평문 표현·폴백·대체텍스트로 항상 필수).
8-1. **`outputs` 형식·자산·재현 정합(존재 시, 2026-07-29 신설 — §4.5)**: `outputs`는 **비어있지 않은 배열**이고 각 원소의 `type`이 `stream|table|image|error` 중 하나. · `stream`/`error`는 `text`가 비어있지 않은 문자열(`error`의 `ename`/`evalue`는 있으면 문자열). · `table`은 `columns`가 1개 이상의 문자열 배열 + `rows`의 **모든 행 길이 == columns 길이**(직사각) + 셀 값이 `string|number|boolean|null` + (있으면) `index` 길이 == rows 길이 · `dtypes` 길이 == columns 길이 · `truncated.rows_total`이 음이 아닌 정수. · `image`는 `src`·`source`가 상대 경로 형식(`^[A-Za-z0-9][A-Za-z0-9._/-]*$`, `..` 미포함)이고 확장자가 각각 `.webp|.png` / `.py` + `alt`가 비어있지 않은 문자열(**접근성 — 빈 alt 반려**) + `width`·`height`가 양의 정수 + **`outputs/{src}` 파일이 실재**하고 **선언 크기가 실제 이미지 픽셀 크기와 일치** + **`outputs/{source}` 재현 소스가 실재**하고 그 소스가 `matplotlib.use("Agg")`를 선언하며 무시드 난수(`random.`/`np.random.`)·`datetime.now`/`time.time`을 쓰지 않음. · **`outputs/` 트리 전체에 `.gif` 존재 시 반려**(단언 15의 GIF 금지를 `outputs/`로 확장). `outputs` 부재는 통과(선택 필드).
   > **검증 2계층**: 위 단언 중 **구조 검사**(타입·필수 필드·직사각·경로 형식)는 저장 API(`validate_notebook`)가 함께 수행하고, **자산 실재·크기 일치·재현 소스 검사**는 발행 게이트에서만 수행한다. 저장 API가 개발자 워킹트리의 바이너리 유무로 422를 내면 안 되고, 반대로 발행이 깨진 `<img>`를 학습자에게 내보내면 안 되기 때문이다.
9. **2축 난이도 규칙**: easy=일부 빈칸·오답 없음, medium=빈칸 증가·오답 2N, hard=전체 빈칸·오답 없음·힌트 없음. (easy/hard 오답 없음은 정상.)
10. **졸업 가능성**: `full_solution`+`slots`+`block_split`이 모든 변형에 항상 존재(타이핑 모드 확장 보장).

단계 2(Validate) 섹션 정리 카드·예시 코드 단언 [2026-07-06 신설 — §3.1]:
11. **`summary` 형식(존재 시)**: `one_liner`가 비어있지 않음 + `formulas[].katex`가 KaTeX로 파싱 가능 + 각 `symbols[].{sym,meaning}` 존재 + `note`/`plain`/`meaning`/`cautions[]` 산문 속 수식 조각이 `$...$`로 감싸짐(생짜 TeX 노출 금지) + **`note`·`plain`·`cautions[]`는 구 단위로 짧음**(긴 서술 문장은 반려, §3.1 개념서 원칙) + `cautions`는 3개 이하 + `media`가 있으면 `visualizations/index.json`에 실재하는 id(렌더는 안 하되 대표 지정 정합성 유지). (선택 필드이므로 부재는 통과.)
11-1. **`summary.narrative` 형식(존재 시, 2026-07-06 신설)**: `what_md`·`why_md`·`when_md`·`how_md`·`recap_md` **5필드 모두 비어있지 않음** + `what_formulas[].katex`가 KaTeX로 파싱 가능(순수식, `$` 없음) + 각 `what_formulas[].vars[].{sym,meaning}` 존재 + 산문(`*_md`) 속 수식 조각이 `$...$`로 감싸짐(생짜 TeX 노출 금지) + 산문 어체가 ~습니다체(§2b) + **문답당 2~5문장 내**(본문 수준 장문 반려) + `recap_md`는 1~3줄. narrative가 있어도 `one_liner` 필수는 유지(단언 11과 중첩 적용). (선택 필드이므로 부재는 통과 — 부재 시 기존 표형 카드로 렌더.)
12. **`code_illustration` 형식(존재 시)**: `code`가 파이썬 AST로 파싱 가능 + `language=="python"` + `framework=="numpy"` + `explanation_md` 존재 + `static_output`이 있으면 문자열. (선택 필드이므로 부재는 통과. 읽기 전용 정적 셀이므로 실행·골든 없음.)

단계 2(Validate) 수학 flow·frames 단언 [2026-07-07 신설 — §3.2·§6.1]:
13. **`flow` 형식(존재 시)**: 각 블록의 `type`이 `text|visual|formula|code|collapse` 중 하나 · `text.body_md`·`visual.body_md` 비어있지 않음([시각→설명] 단위 — visual 아래 해설 필수) · `visual.viz`가 `visualizations/index.json`에 실재하는 id · `formula.katex`가 KaTeX로 파싱 가능(순수식, `$` 없음) + `note`/`plain`/`vars[].meaning` 산문 속 수식 조각 `$...$` 래핑·구 단위 짧게(단언 11 규칙 이관) · `code.code`가 파이썬 AST로 파싱 가능 + `explanation_md` 존재 + `static_output`이 있으면 문자열(단언 12 규칙 이관) · 산문 어체 ~습니다체. **visual 블록이 0개인 섹션은 warning**(반려 아님 — 검수 플래그).
13-0. **`collapse` 형식(2026-07-28 신설 — §3.2)**: `title`이 비어있지 않은 문자열 · `blocks`가 1개 이상의 배열 · `blocks[]` 각 원소는 `text|visual|formula|code`(**중첩 `collapse` 반려 — 깊이 1 고정**)이며 단언 13의 타입별 규칙을 그대로 적용 · `default_open`이 있으면 불리언. **접힌 묶음이 그 절의 학습 목표 달성에 필수인지**는 기계가 판정할 수 없으므로 사람 검수 항목이다(심화·곁가지만 접는다 — §3.2).

13-1. **flow-레거시 배타**: `flow`가 있는 섹션에 `body_md`(flow 밖 직속)·`media`(body 직속)·`summary`·`code_illustration`이 함께 존재하면 반려(이중 렌더·혼합 모델 방지 — math 신규 정리 카드 사용 중단의 기계적 강제. 레거시 섹션은 flow가 없으므로 자동 유예되며 단언 2·11·11-1·12가 그대로 적용).
14. **`frames` 형식(`type:"frames"` 존재 시 — 동결 레거시)**: `frames.states`가 1개 이상 · `default_state`가 states에 실재 · 각 `states[].frame` 파일이 실재하고 확장자가 `.webp|.png` · 각 `states[].alt` 존재 · states 2개 이상이면 각 `label` 존재 · `clips[].{from,to}`가 states에 실재하는 id + `clips[].asset` 파일 실재·확장자 `.webm|.mp4` · `frames.source`(`src/*.py`) 파일 실재. frames 타입에는 `asset`/`sandbox` 불요(HTML 계열은 단언 3 그대로).
15. **GIF 금지**: `visualizations/` 트리 전체에 `.gif` 파일이 존재하면 반려(하나의 긴 GIF로 상태를 묶는 우회 차단 — 상태 점프·되돌아가기 보장).
15-1. ~~math HTML viz 신규 억제(warning)~~ — **[폐기 2026-07-27 — DESIGN v3]** HTML이 전 트랙 신규 표준이 되면서 이 warning은 제거한다. 반대로 **신규 `type:"frames"` 등록**이 warning 대상이다(15-3).

15-3. **`frames` 신규 등록 억제(warning, 2026-07-27 신설)**: 새로 추가된 `type:"frames"` 항목은 warning. 기존 항목의 수정·재렌더는 대상 아님(동결 레거시 유지보수는 허용). 신규는 §6.2 HTML로 저작한다.

15-4. **수학 정확도 게이트(2026-07-27 신설 — DESIGN v3 §5)**: `type:"interactive"|"animation"|"plot"` 자산 전부에 대해 `python3 tools/viz/mathcheck.py <visualizations 경로>` 를 실행해 exit 0이어야 통과. 검사 항목 = `viz-math` 선언 존재·JSON 유효 · `kind:"numeric"`이면 `claims[]` 비지 않음 + `viz-math-js` 존재 · 자산 JS(node 단독 실행)와 `claims[].ref`(sympy 독립 재계산) 값 일치(`tol`) · 선언 `value`와 sympy 값 일치 · `in_asset` 값이 실제 자산 텍스트에 존재 · 외부 `https://` 참조 없음(`www.w3.org` 예외) · `:root` 밖 inline hex 없음 · `Math.random`/`Date.now`/`new Date(` 없음 · `<svg>`에 `viewBox` 존재 · 상태 버튼에 `aria-pressed` 존재. 레거시 frames만 있는 디렉토리는 `--legacy-ok`로 건너뛴다.
16. **제한 스타일 스팬 형식(존재 시, 2026-07-07 신설 — §3.2)**: 산문 md 필드의 `<span data-*>`는 `data-color`(primary|emphasis|muted|ink)·`data-size`(small|large)·`data-align`(left|center|right)만 허용 + 값이 enum에 실재. `style=` 속성·`<font>`·원시 hex(`#RGB`) 포함 시 반려. `data-align` 스팬은 문단 전체 단일 래퍼일 것.

[향후 고도화 — AI 컴파일러] 단계 3(Golden-Gen): 골든은 `framework × difficulty × seed`로 생성. 단계 4(Auto-Verify): 단언은 프레임워크 변형별로 실행하며 현실 지표 상한은 데이터셋 기준. **MVP에서는 골든 단언을 실행하지 않는다**(검증=결정론 슬롯 매칭, 출력=`static_output`).

---

## 9. 버전·캐시 [변경됨]

- **[MVP]** 발행 시 `content_version++` → 콘텐츠 재배포(셀 `full_solution`/`block_split`/`static_output` 갱신). 검증이 결정론 슬롯 매칭이므로 골든/캐시 무효화는 불필요하다.
- **[향후 고도화 — AI 컴파일러]** LLM 시뮬레이션 도입 시: 발행 → `content_version++` → cache_key 변경 → 구 골든 orphan(롤백용 보존, 상세는 `content-pipeline` §5). `golden_outputs` 컬럼 = `cache_key, status, content_version, difficulty, framework, seed, source, content, reviewed_at, reviewer_id`(cache_key 구성요소와 1:1).

---

## 10. 문항 스키마 `assessment.v1` — 진단 뱅크 + 레슨 퀴즈 통합 [확정 2026-07-12, MVP Beta 2026.08 대상]

> 전략 v1.1 확정: 진단은 SsenbAI의 차별화 핵심(MVP Beta 문항 20~30개). **하나의 스키마가 두 용도를 담당한다** — (a) **진단/실력 점검 문항 뱅크**(레슨 독립), (b) **레슨 퀴즈**(섹션 말미 판단 문제 — North Star "판단 문제 1개 완료"의 데이터 그릇). `usage`로 구분하며 한 문항이 겸용 가능하다.

**저장 위치:** 진단 뱅크 = `_workspace/content/assessments/{bank_slug}.json`(레슨 독립) · 레슨 퀴즈 = 레슨 디렉토리 `assessment.json`(manifest `assessment` 참조, 선택). 시드(`backend/scripts/seed.py`)가 **두 경로를 모두** 스캔해 `diagnostic_items`에 적재한다. 레슨 퀴즈 `id` 관례는 `quiz-{track}-{chapter-slug}-{section-no}-{nnn}`.

```jsonc
{
  "schema_version": "assessment.v1",
  "items": [
    {
      "id": "diag-overfit-prompt-001",              // 전역 유일
      "usage": ["diagnostic"],                       // "diagnostic" | "lesson_quiz" (겸용 = 둘 다)
      "item_type": "next_prompt_choice",             // 6유형(아래)
      "difficulty": "medium",                        // easy | medium | hard
      "concept_tags": ["ml.overfitting", "ml.train-val-split"],  // 개념 그래프 연결(필수 1개+)
      "binds_lesson": "ml.evaluation-validation",    // 선택 — 추천 시작 챕터 매핑 명시(부재 시 concept_tags로 유도)
      "bound_section": "eval-overfitting",           // lesson_quiz일 때 — 섹션 말미 삽입 위치
      "stem_md": "train 정확도 98%, validation 정확도 61%입니다. GPT가 작성한 학습 코드는 정상 실행됩니다. 다음에 AI에게 요청할 가장 적절한 프롬프트는 무엇일까요?",  // ~습니다체·KaTeX $..$
      "stimulus": {                                  // 선택 — 코드 읽기/검증형 제시 자료
        "code": "...",                               // 파이썬 AST 파싱 가능(의도적 버그는 intentional_error)
        "language": "python",
        "intentional_error": true
      },
      "answer_format": "single_choice",              // single_choice | multi_choice | block_placement
      "options": [                                   // single/multi_choice일 때
        { "id": "a", "body_md": "정확도 더 높이는 코드 짜줘.", "correct": false,
          "explanation_md": "원인 진단 없이 개선을 요청하면 같은 문제를 반복합니다 — ..." },   // 오답별 "왜 아닌지" 필수
        { "id": "b", "body_md": "train/validation 격차 기준으로 overfitting·leakage·split 관점의 점검 체크리스트와 수정 후보를 제시해줘.", "correct": true,
          "explanation_md": "격차의 원인 가설을 세우고 검증 절차를 요청하는 프롬프트입니다 — ..." }
      ],
      "block_placement": null,                       // answer_format=block_placement일 때 — notebook.v1 변형 필드(full_solution·slots·block_split·distractors) 재사용
      "explanation_md": "...",                       // 종합 해설(정답의 원리 — 검증 역량 훈련 목적)
      "status": "draft",                             // content-pipeline 상태머신 공유(draft→in_review→approved→published)
      "content_version": 1
    }
  ]
}
```

**문항 유형 7종(`item_type`):** `math_model_link`(수학-모델 연결) · `code_reading`(코드 읽기) · `data_eval_judgment`(데이터/평가 판단) · `ai_code_verification`(AI 생성 코드 검증) · `next_prompt_choice`(다음 프롬프트 선택) · `pipeline_judgment`(실무 파이프라인 판단) · `concept_check`(개념 이해 확인).

> **[개정 2026-08-03 — F-QUIZ-001 섹션 점검 문제]** 기존 6종은 전부 AI 엔지니어링 **판단형**이라 "이 개념을 이해했는가"를 담을 그릇이 없었다. 수학 트랙 섹션 점검 문제의 절반이 여기 해당하므로 `concept_check`를 추가한다(AI 연결 문항은 기존 `math_model_link`가 그대로 담당). 함께 `answer_format`에 **`true_false`**(OX)를 추가한다 — 2선택지 `single_choice`로 위장하면 UI가 O/X 2버튼 렌더를 판단할 계약상 근거가 없다. `true_false`의 `options`는 **id `"o"`(참)·`"x"`(거짓) 두 개로 고정**하며 검증은 `single_choice`와 동일하다. 선택 필드 **`hint_md`**(있을 때만 모달에 힌트 버튼)와 **`viz_ref`**(섹션 시각자료 재사용 — 해당 레슨 `visualizations/index.json`의 `items[].id`)도 추가한다. 계약 정본: `_workspace/contracts/decision-section-quiz.md`.

규칙:
- **채점 = 결정론**(선택지 매칭 또는 notebook.v1 슬롯 매칭 재사용 — LLM 0·골든 불요). 콘텐츠 정본 원칙(사람 저작·정적 해설) 동일.
- **`concept_tags`는 커리큘럼에 실재하는 개념이어야 한다** — 표기는 `{track}.{concept-slug}`. 진단 결과 "부족한 개념 → 추천 시작 챕터" 매핑과 실력 점검·복습 큐 출제의 근간이므로 태그 정합이 곧 제품 정확성이다. 정규 태그 사전은 curriculum.json의 `key_concepts` 승격으로 구축(저작 가이드 참조).
- **오답 설계가 변별력의 핵심**: 오답은 "그럴듯한 실수"(흔한 오개념·습관)여야 하며, 각 오답에 `explanation_md`("왜 아닌지") 필수 — AI 시대 검증 역량 훈련이 목적이므로 해설이 본체다.
- 산문 규칙 상속: ~습니다체, KaTeX `$...$` 래핑, `stimulus.code`는 파이썬 AST 파싱 가능(의도적 버그는 `intentional_error: true` 표식).
- **미확정(열린 결정)**: 영역별 가중치·점수 구간·적응형 출제 — MVP 오답 데이터로 보정(전략 §15.6). 채점 정책은 스키마 밖(백엔드 소관).

**게이트 단언 [2026-07-12 신설 — 단계 2(Validate)]:**
17. **문항 형식**: `id` 전역 유일 · `usage`/`item_type`/`answer_format`/`difficulty`가 enum에 실재 · `concept_tags` 1개 이상이고 각 태그가 커리큘럼 개념 사전에 실재 · `stem_md` 비어있지 않음 · 산문 ~습니다체·`$...$` 래핑.
18. **정답 유일성·해설 완결성**: single_choice는 `correct:true`가 정확히 1개(multi는 1개 이상) · **모든 오답 option에 `explanation_md` 존재** · 종합 `explanation_md` 존재 · block_placement면 notebook.v1 변형 단언(5~10) 재사용.
19. **바인딩·커버리지 정합**: `binds_lesson`/`bound_section`이 있으면 커리큘럼/레슨에 실재 · `usage`에 `lesson_quiz`가 있으면 `bound_section` 필수 · `stimulus.code`는 AST 파싱 가능(intentional_error 예외) · **[커버리지 제약 2026-07-12] `usage`에 `diagnostic`이 있으면 `concept_tags`·`binds_lesson`이 발행(published) 콘텐츠 범위 내여야 함** — 추천 시작 챕터가 미발행 과목을 가리키면 진단 결과 페이지(전환 핵심)가 깨진다(MVP Beta = 수학+①③④ 범위).

20. **레슨 퀴즈 바인딩**: `usage`에 `lesson_quiz`가 있으면 `binds_lesson`·`bound_section` 필수이고, `bound_section`이 해당 레슨 `concept.json`의 `sections[].id`에 실재해야 한다.
21. **OX 형식**: `answer_format`이 `true_false`면 `options`가 정확히 2개이고 id가 `o`·`x`여야 한다.
22. **시각자료 참조**: `viz_ref`가 있으면 해당 레슨 `visualizations/index.json`의 `items[].id`에 실재해야 한다.
