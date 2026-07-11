# QA 리포트 — F-CONTENT-001 슬라이스1 인라인 편집 (2026-07-07)

정적 3자 대조(계약↔백엔드↔프론트) + 라이브 e2e(포트 8010 임시 인스턴스). 24개 단언 중 23 PASS, 1 FAIL.

## 판정표

| # | 경계면 | 판정 |
|---|--------|------|
| B1 | 요청 shape `{concept, expected_updated_at?}` 3자 일치 | PASS |
| B2 | 응답 shape `{lesson_id,status,content_version,updated_at,concept}` + 프론트 런타임 가드 | PASS |
| B3 | 에러 envelope `{error:{code,message,detail}}` | PASS |
| B4 | 에러 코드 6종 매핑(describeSaveError 분기 = 백엔드 raise, 죽은 분기 0) | PASS |
| B5 | detail shape(status/updated_at/violations) 실측 | PASS |
| B6 | RBAC content.edit=instructor+ (learner 403 실측) | PASS |
| B7 | 낙관적 잠금 토큰 왕복(μs 정밀 바이트 동일) | PASS |
| B8 | updated_at 가시성(instructor+만, anon 키 부재) | PASS |
| B9 | 상태 가드(published→409 EDIT_FORBIDDEN_STATUS) | PASS |
| B10 | 422 CONCEPT_INVALID violations[] (flow-레거시 배타) | PASS |
| B11 | git dual-write(마커 기록·포맷 유지) | PASS |
| B12 | 재시드 보존(마커 상태 seed → DB 보존, 무손실 재임포트) | PASS |
| B13 | 미편집 필드 보존(deep-diff = 편집분만) | PASS |
| B14 | dual-write 키 순서 원본 동형(계약 D7) | **FAIL — FINDING-1** |

## FINDING-1 [Medium · CONFIRMED] dual-write 키 순서 비보존

- **증상**: GET(JSONB 정규화 순서) → PUT → export가 요청 dict를 그대로 기록 → 한 글자 편집에도 concept.json 전체가 키 재정렬(길이→바이트순)로 재작성. 데이터·렌더 무손실(deep-equal)이나 **git diff가 비의미 변경으로 오염**(내구 소스·검수 diff 목적 훼손).
- **근본 원인**: PostgreSQL JSONB의 키 순서 정규화 + export의 정준화 부재. seed 왕복 검증은 deep-diff(순서 무관)라 미검출.
- **위치**: `backend/app/domains/curriculum/service.py` `_serialize_concept`(L348-350)·`edit_concept` export(L424·431).
- **수정 방향**: ① `_serialize_concept`에 concept.v1 **정준 키 순서 정규화기**(스키마 필드 순서 재귀 정렬) 적용 ② 커밋된 저작 concept.json 전부를 같은 정규화기로 1회 재직렬화(의미 무변경) → 이후 모든 편집이 최소 diff.
- **처리**: backend-engineer 반려(2026-07-07) → **수정 완료·재검증 통과(같은 날)** — `normalize_concept_key_order` 정준 정규화기(미지 키 보존·멱등) 도입, DB 저장·git export·응답 에코 모두 정준 순서. 저작 파일 10개 일회 정규화(파일별 deep-diff==0 확인 후 기록). 회귀 테스트 2건 추가(스크램블 입력→정준 바이트 동일 export·멱등 / 미지 키 무손실), pytest 161 통과(독립 재실행 확인). **B14 → PASS.**

## 원상 복구

- 의미 잔여 변경 0(마커 제거·DB 재시드 원상). optimization/concept.json은 FINDING-1로 인해 바이트 원상 불가 — 의미 동일 재직렬화 상태로 정리(정규화기 도입 시 정준형으로 수렴).
- 임시 8010 인스턴스 종료, 기존 8000 프로세스 무접촉.

---

# QA 리포트 — F-CONTENT-001 슬라이스2 제한 스타일 스팬 (2026-07-07)

계약 = content-schema §3.2(제한 스타일 스팬) + §8-16. enum 3자 정합(정본↔프론트↔백엔드) + 라이브 e2e(포트 8011 임시 인스턴스, 기존 8000 무접촉) + 렌더 경계(헤드리스 react-markdown). 전 항목 PASS, 이슈 0.

## 판정표

| # | 경계면 | 판정 |
|---|--------|------|
| S1 | 색 enum `primary\|emphasis\|muted` 4자 일치(정본·inline-md·inline-dom·remark·backend·CSS) | PASS |
| S2 | 크기 enum `small\|large` 동일 6소스 일치 | PASS |
| S3 | 정렬 enum `left\|center\|right` 일치(inline-dom는 `left` 미직렬화로 center/right만, 의도적) | PASS |
| S4 | 정준 속성 순서 `data-color`→`data-size` 고정(inline-md serialize L529-531·inline-dom L26-27) | PASS |
| S5 | align = 문단 전체 단일 래퍼 규칙(inline-md serialize L540-542 블록레벨·inline-dom wrapAlign·backend 태그 무관 통과) | PASS |
| S6 | 프론트 직렬화 가능 全형태(색/크기/조합/align래퍼/중첩/볼드·수식 포함) → 백엔드 검증 통과 | PASS(e2e 실측) |
| S7 | e2e 정준형 3종 PUT → 200 + GET 바이트 보존 + git 파일 반영 | PASS |
| S8 | 금지형 4종(style=·<font>·data-color="red"·hex) PUT → 422 CONCEPT_INVALID violations | PASS(실측) |
| S9 | 렌더: 정준형 → 요소 변환, `<span style=>`·`<div>` → escaped literal(rehype-raw 미도입) | PASS(독립 프로브) |
| S10 | 백엔드 산문 필드 커버리지 = 에디터 편집 가능 필드 집합과 일치 | PASS |
| S11 | 프론트 자체 하네스 roundtrip-check.mjs 재확인 | PASS(0 failure) |
| S12 | 원상 복구 — 원본 재PUT 후 파일 바이트 동일(sha 일치) + 8011 kill | PASS |

## enum 3자 정합(정적)

6개 소스 문자 단위 대조 — 전부 동일:
- 정본: content-schema §3.2/§8-16 — color `primary|emphasis|muted`, size `small|large`, align `left|center|right`.
- `frontend/src/lib/inline-md.ts` L27-29·L68-70 (`SpanColor`/`SpanSize`/`Align` + `COLORS`/`SIZES`/`ALIGNS`).
- `frontend/src/lib/inline-dom.ts` L14-16 — `ALIGNS = {center,right}`(left=기본값이라 미직렬화, 의도적·계약 정합).
- `frontend/src/lib/remark-style-spans.ts` L20-22.
- `frontend/src/lib/inline-edit-commands.ts` L10-12 (툴바 값 타입).
- `backend/app/domains/curriculum/service.py` L269-273 `_STYLE_SPAN_ENUM`.
- `frontend/src/app/globals.css` L482-511 data-attr 규칙(토큰 `--color-primary/-emphasis/-muted` 실재 L24/30/57).

정준 속성 순서 color→size: 두 직렬화기(inline-md `serializeInline` span 케이스, inline-dom `styleSpanMarkdown`)가 color 먼저 size 나중으로 고정 출력 → 정본 §3.2 "`data-color`→`data-size`" 일치. align은 최상위 문단 래퍼로만(중첩 color·size는 허용, align 중첩은 소스 폴백).

## 라이브 e2e(포트 8011, DB 5433 공유, content_dir=repo)

admin@ssenbai.dev 로그인 → `math.optimization` concept GET(200) → sec0 flow[0] `body_md`에 색·크기 스팬 삽입 + align 래퍼 문단(볼드·`$x^2$` 포함) append → PUT(lock token 왕복):
- **PUT 200**; GET 재조회 — `data-color="primary"`·`data-size="large"`·align 래퍼 문자열 바이트 보존(정확 일치); git 파일(concept.json) 디스크에도 동일 반영.
- 금지형 4종 PUT → **전부 422 CONCEPT_INVALID**, violations 실측:
  - `style=` → `...body_md: style= 속성 금지(<span>)`
  - `<font>` → `...body_md: <font> 태그 금지`
  - `data-color="red"` → `...body_md: data-color="red" 비허용 값(emphasis|muted|primary)`
  - hex `data-color="#ff0000"` → 2건(`원시 hex 색상 리터럴 금지(디자인 토큰 enum만)` + `data-color="#ff0000" 비허용 값(...)`)
- **원상 복구**: 원본 재PUT → `_workspace/content/math/optimization/concept.json` sha256 = QA 착수 전 baseline(`1fd9bfe7…`)과 바이트 동일. 8011 kill 확인, 8000 무접촉.

## 렌더 경계(헤드리스)

- 프론트 자체 하네스 `frontend/scripts/roundtrip-check.mjs`: corpus 회귀 78필드 0실패(wysiwyg 63/source 15), slice2 스팬 20/20, 렌더 9/9 — **PASS 0 failure**.
- 독립 프로브(react-markdown 실스택, e2e에서 저장한 정확 문자열):
  - color+size 인라인 → `<span data-color="primary">…</span> <span data-size="large">…</span>` 요소.
  - align 래퍼 → `<span data-align="center">…<strong>볼드</strong> …KaTeX(x²)… 수식</span>`(볼드·수식 정상 렌더).
  - `<span style="color:red">`·`<div>` → `&lt;span style=…&gt;`/`&lt;div&gt;` escaped literal(요소 미변환, rehype-raw 미도입 확인).

## 관찰(비결함 · 확인 필요 아님, 참고)

- 백엔드 `_iter_prose_md`(service.py L310-323)의 산문 필드 판정 = key가 `_md`로 끝나거나 `{note,plain,one_liner}`. 인라인 에디터가 실제로 스팬을 쓸 수 있는 필드(`body_md`/`explanation_md`/`formula.note`/`formula.plain`/`summary.one_liner` — ConceptFlow·FormulaDisplay·SummaryCard의 `EditableMarkdown`/`InlineEditor` 대상)와 정확히 일치. `vars[].meaning`·`caption`은 MarkdownKatex로 렌더되지만 **에디터 편집 대상이 아니므로** 이 슬라이스의 생산자↔소비자 경계에는 갭 없음. 단, 파일 직접 저작으로 그 두 필드에 스팬이 들어갈 경우 런타임 PUT 게이트는 스캔하지 않는다 — §8-16의 파일 발행 게이트(content-pipeline) 소관. 슬라이스2 범위 밖이나 리더 참고용으로 기록.

## 원상 복구

- optimization/concept.json 바이트 원상(sha256 baseline 동일). 임시 8011 인스턴스 종료, 기존 8000 프로세스 무접촉. 프론트 임시 프로브 스크립트 삭제.
