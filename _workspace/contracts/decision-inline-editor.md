# 결정 기록 — 학습자료 인라인 편집 (F-CONTENT-001 슬라이스1)

> 요청: `_workspace/00_input/2026-07-07-inline-editor-slice1.md`
> 계약 반영: `api-spec.md §7`, `db-schema.sql`(0008), `shared-types.md §인라인 편집`
> 원칙: contract-first · content-pipeline 상태머신 정합 · 하이브리드 저장(git = 소스, DB = 서빙 캐시)

## 1. 슬라이스 범위 경계 (사용자 확정)

| 항목 | 1차 (이번 계약 + 구현) | 2차 (이번 계약만, 구현 유예) |
|---|---|---|
| 텍스트 편집 | 줄바꿈·텍스트 수정·**볼드** | — |
| 스타일 표현 | — | 폰트 크기·색·정렬 |
| 편집 대상 | concept.v1 문서(개념 페이지) | applied/summary 확장은 후속 |
| 동시 편집·충돌 | 낙관적 잠금(선택 필드, advisory) | 실시간 협업·머지 |
| 발행·버전 승격 | 범위 밖(별도 content-pipeline 흐름) | — |

## 2. 결정 목록

### D1. 저장 엔드포인트 = `PUT /lessons/{lesson_key}/concept` 🔒
- **전체 문서 교체(PUT)**. concept은 DB에 단일 JSONB(`lessons.concept`)로 저장되므로 전체 문서 PUT이 서버를 무상태로 유지하고 검증을 전역적으로 수행할 수 있어 가장 단순하다.
- 섹션 단위 PATCH(`section_id` 주소지정·부분 머지)는 **2차 최적화**로 유예 — concept 문서 크기가 작아 전체 PUT 비용이 무의미하고, 부분 머지는 충돌 표면을 늘린다.
- **근거**: 저장 단위 = 저장 구조 단위(JSONB blob) 일치 → 변환·머지 계층 제거.

### D2. 권한(RBAC) = `content.edit` → instructor·org_admin·super_admin
- 신규 권한 `content.edit`를 `permissions.py`에 추가, 대상 = `_INSTRUCTOR_UP`(= `lesson.read_unpublished`와 동일 집합).
- **근거**: 이미 미발행 콘텐츠를 열람(`LessonPreviewClient`)할 수 있는 내부팀 집합과 편집 권한을 일치시켜 "볼 수 있으면 고칠 수 있다"의 단순 모델. content-schema §4.1의 author/reviewer/publisher 3분할은 content-pipeline RBAC 확장으로 유예(현 코드는 4역할만 존재).
- learner 편집 시도 → 403 `FORBIDDEN`.

### D3. 허용 상태 = `draft`·`in_review`만 편집 가능
- `published`·`approved` 편집 → 409 `EDIT_FORBIDDEN_STATUS`.
- **근거**: content-pipeline 상태머신상 `content_version++`는 **발행 경계에서만** 일어난다. `published`를 인플레이스 수정하면 학습자 노출 콘텐츠가 버전 증분 없이 바뀌어 감사·롤백이 깨진다. `approved`(발행 대기)도 검수 결과를 무효화하므로 잠근다. 발행본 수정은 "새 draft 버전 분기"(2차, content-pipeline) 경로로만.
- 현 데이터 정합: 수학 챕터 = `in_review`/`draft`(편집 가능), 레퍼런스 `cv.image-classifier-cnn` = `published`(편집 잠금 — 콘솔은 편집 버튼 비활성/"새 버전" 안내).

### D4. content_version 정책 = draft/in_review 편집은 **미증분**(인플레이스 변경)
- 편집은 현재 버전의 concept을 그대로 덮어쓴다. `content_version`은 오직 **발행 시 ++**(content-pipeline SKILL §69, §40).
- `content_versions` 이력 행은 편집마다 추가하지 않는다(발행 이력 테이블). 감사 추적은 `audit_logs`(action=`content_edited`)로 남긴다.
- **근거**: 버전 = 발행 단위. 저작 중(draft/in_review) 매 저장을 버전으로 세면 버전 시퀀스가 저작 키스트로크로 오염된다. content-pipeline이 이미 "저작 중 = 같은 버전 인플레이스"를 전제.

### D5. 낙관적 잠금 = advisory(선택 필드 `expected_updated_at`)
- 요청이 `expected_updated_at`를 포함하고 DB `lessons.updated_at`과 불일치 → 409 `EDIT_CONFLICT`. 미포함 시 검사 생략.
- 기준 토큰은 `lesson.v1 metadata.updated_at`(신규, GET /lessons/{id})과 PUT 응답 `updated_at`으로 왕복.
- **근거**: 슬라이스1은 로컬 단일 저작자라 동시 편집이 드물다. 그러나 저비용 advisory 가드를 넣어 두면 콘솔 탭 2개·기기 2대 사고를 막고 실시간 협업(2차)으로 무마이그레이션 확장된다.

### D6. 서버 검증 = "부패 방지" 최소 단언(422 `CONCEPT_INVALID`), 품질 게이트는 발행에 위임
- 저장 시 서버가 막는 **최소 구조 단언**:
  1. `schema_version == "concept.v1"`.
  2. `sections`가 비어있지 않은 배열, 각 원소에 `id`(문서 내 유일)·`title` 존재.
  3. 본문 존재(§8-2): 각 섹션이 `body.flow` 비어있지 않음 **또는** `body.body_md` 비어있지 않음 **또는** `depth.easy`+`depth.master` 존재(레거시).
  4. flow-레거시 배타(§8-13-1): `body.flow`가 있는 섹션에 `body.body_md`(직속)·`body.media`·`summary`·`code_illustration` 공존 금지.
  5. flow 블록 형식(§8-13, 구조만): 각 블록 `type ∈ {text,visual,formula,code}`; `text.body_md`·`visual.body_md` 비어있지 않음; `formula.katex`·`code.code` 문자열 존재.
- **발행에 위임하는 품질 게이트**(저장 시 미검사): KaTeX 파서 통과·Python AST 파싱·`visual.viz`의 index 실재·어체(~습니다체)·문장 수 제한. 이들은 부패가 아닌 품질 사안이며 content-pipeline 발행 게이트(사람 검수 포함)가 소유한다. 슬라이스1은 텍스트만 만지므로 저장 시 전량 재검증은 과하다.
- **근거**: 저장 지연(응답성)과 저작 반복성(중간 저장 허용) 우선. 부패(렌더 불가·문서 깨짐)만 서버가 확정 차단.

### D7. 재시드 유실 해소 = **저장 시 git 파일 동시 내보내기(dual-write)**
- `PUT .../concept`는 (a) DB `lessons.concept` 갱신 **+ (b) `_workspace/content/{track}/{slug}/concept.json` 파일 원자적 재작성**을 한 트랜잭션 경계로 수행. git 파일이 **내구 소스**, DB는 서빙 캐시.
- `seed.py` 재시드는 git 파일을 다시 읽어 DB에 upsert → 편집분이 이미 git에 있으므로 **재시드는 무손실 재-임포트(idempotent)**. 유실 창(window) 0.
- 내보내기 직렬화는 seed의 왕복 무손실 규약(deep-diff==0)을 따른다 — 키 순서·optional 키 생략(`distractors`/`media` 등)을 원본과 동형으로 유지(2-스페이스 들여쓰기·`ensure_ascii=false`·末尾 개행).
- **탈락 대안**:
  - *seed가 DB 편집 최신본 보호*: git↔DB 진실원천 이원화 → 드리프트·"어느 쪽이 최신?" 혼란. 기각.
  - *content_versions 스냅샷 기반 복원*: 무거움(스냅샷 저장·복원 UX). 발행 이력 용도와 혼선. 기각.
- **근거**: 사용자의 실제 목표 = "에이전트 경유 JSON 수정이 느리니 UI에서 직접" = **UI 편집 → git JSON 갱신**. dual-write가 이 목표를 직접 달성하고 재시드 위험을 원천 제거한다. content-pipeline의 "submit 시 git 직렬화"의 상위집합(매 저장 + submit 모두 직렬화)이라 파이프라인과 정합. (클라우드·다중 저작자 전환 시 내보내기를 submit-time PR로 이동 — 2차.)

## 3. 왕복 무손실 규칙 (WYSIWYG ↔ markdown+KaTeX)

### 3.1 1차 (줄바꿈·텍스트·볼드)
- **볼드** = markdown `**...**`.
- **문단** = `\n\n` 구분. **강제 줄바꿈**(Shift+Enter) = markdown 하드브레이크 `  \n`(공백 2 + 개행). 렌더러(`MarkdownKatex`)는 `  \n`을 `<br>`로 렌더해야 한다(remark-breaks 또는 gfm 하드브레이크 활성) — **프론트 계약 요구**(왕복 신뢰성 전제).
- **원자 보호 토큰(frozen inline)**: 편집기 로드 전 마크다운을 파싱해 편집 불가 인라인 구성요소를 **원자 칩(opaque 노드)**으로 동결한다 — 대상: 인라인/블록 수식 `$...$`·`$$...$$`, 코드스팬`` `...` ``, 링크·이미지, 원시 HTML(2차 스타일 span 포함). 칩은 이동/삭제만 가능, 문자 편집 불가. 직렬화 시 칩은 **원본 소스 문자열을 그대로 복원** → KaTeX·기타 마크다운이 무변경 왕복.
- **WYSIWYG-when-safe / source-mode fallback**: 편집 대상 필드 1개의 파싱 AST가 `{paragraph,text,strong,inlineMath,inlineCode,link,image,html}` 노드만 포함하면 WYSIWYG, 그 외(heading·list·blockquote·table 등)를 포함하면 **원시 마크다운 textarea(소스 모드)**로 폴백한다. slice1 편집기는 소스 모드에서 손실 없이 원문을 편집한다.
- **무손실 불변식(테스트)**: 편집하지 않은 필드에 대해 `serialize(parse(x)) == x`(바이트 동일)여야 한다. 위배 시 그 필드는 자동으로 소스 모드 폴백(절대 조용히 재작성 금지). 이것이 무손실 보증의 기계적 근거.
- 편집 대상 텍스트 필드(§8-13 정합): flow `text.body_md`·`visual.body_md`·`code.explanation_md`·`formula.note`·`formula.plain`, 레거시 `body.body_md`, `summary` 산문(`one_liner`·`narrative.*_md`). **`formula.katex`·`code.code`·`visual.viz`는 편집 대상 아님**(구조/수식 원본 — 1차 잠금).

### 3.2 2차 (폰트 크기·색·정렬) — 저장 표현 방식 결정(구현 유예)
- markdown 비원생 스타일은 **`data-*` 속성 기반 제한 인라인 HTML**로 표현한다(원시 hex/CSS 금지 — Apple 디자인 시스템 "인라인 hex 금지, 토큰 사용" 정합):
  - 색: `<span data-color="accent|muted|danger|…">…</span>` (design.md 토큰 enum)
  - 크기: `<span data-size="sm|md|lg|xl">…</span>` (타이포 스케일 토큰 enum)
  - 정렬: `<p data-align="left|center|right">…</p>` (블록 래퍼)
- 렌더: rehype-raw + **엄격 sanitizer 허용목록**(태그 `span`/`p`, 속성 `data-color`/`data-size`/`data-align`만, 값은 enum 화이트리스트) → `data-*`를 토큰화 CSS로 매핑. XSS·임의 스타일 차단, git 콘텐츠는 사람이 diff 가능·이식성 유지.
- **1차와의 전방호환**: slice1의 원자 보호 토큰이 이미 원시 HTML span을 동결 대상에 포함 → 2차 스타일 스팬은 slice1 편집기에서 자동 보호되어 손상되지 않는다(무마이그레이션 확장).
- **반려/대안**: 임의 인라인 CSS·`style="color:#..."`·`<font>`는 반려(hex 금지·sanitize 표면 확대). 커스텀 마크다운 디렉티브(`:span[..]{..}`)도 가능하나 rehype-raw 경로가 기존 스택(react-markdown)에 더 적은 의존을 추가하므로 `data-*` HTML을 채택.

## 4. 변경 파일
- `_workspace/contracts/api-spec.md` — §7 콘텐츠 인라인 편집 추가, §5 RBAC 표에 `content.edit` 행 추가.
- `_workspace/contracts/db-schema.sql` — 0008: `lessons.updated_by` 추가(편집 귀속), `lessons.updated_at` = 낙관적 잠금 토큰 용도 명기.
- `_workspace/contracts/shared-types.md` — 인라인 편집 요청/응답 타입·에러코드·왕복 규칙 요약.
- `_workspace/contracts/decision-inline-editor.md` — 본 문서.

## 추보 (2026-07-07) — 왕복 규칙 공백 정준화 예외 + Enter 명시 처리

실사용 회귀 2건 반영:
1. **serializeDom 정준 위생**: WYSIWYG 저장물의 문단 끝 trailing space·공백뿐인 문단(연속 Enter·선두/말미 빈 문단)을 직렬화 시 제거한다. 이 위생이 없으면 저장물이 다음 편집 세션의 바이트 왕복 검증에 실패해 소스 모드로 강등된다(실측: 사용자 첫 편집 저장 후 해당 필드들이 MD 소스로 전락).
2. **parseField 공백 아티팩트 자가 치유**: 바이트 동일 왕복 실패 시, `canonicalizeWs`(선두/말미 빈 문단·3+연속 개행·문단 끝 trailing space만 제거 — 의미 불변) 후 무손실이면 WYSIWYG로 수용(`normalized` 표시, 저장 시 정준형). **구조·의미 차이는 여전히 소스 폴백**(조용한 내용 재작성 금지 원칙 유지 — 예외는 markdown 시맨틱상 비의미인 공백에 한정).
3. **Enter/Shift+Enter 명시 처리**: contentEditable 기본 동작(브라우저별 편차)에 맡기지 않고 keydown에서 insertParagraph/insertLineBreak로 고정.
4. 소스 모드 textarea에 힌트 추가("새 문단 = 빈 줄, 강제 줄바꿈 = 줄 끝 공백 2개") — 소스 모드에서 단일 Enter(소프트 브레이크)가 렌더상 공백이 되는 혼란 완화.

## 추보 (2026-07-07) — 슬라이스2 정렬 표현 정정: `<p data-align>` → `<span data-align>` 문단 래퍼

§3.2(2차)는 정렬을 **블록 래퍼 `<p data-align="left|center|right">…</p>`**로 적었으나, 구현 착수 시 **`<span data-align="…">…</span>`(문단 전체를 감싸는 단일 래퍼)**로 정정 확정한다.

- **근거(치명적)**: CommonMark에서 `<p>`는 **HTML 블록**을 연다. HTML 블록 내부의 텍스트는 마크다운/인라인 파서를 거치지 않으므로 문단 안의 `$수식$`(KaTeX)·`**볼드**`가 **파싱되지 않고 원문 그대로 노출**된다(내부 마크다운 소실). 반면 `<span>`은 **인라인 원시 HTML**이라 파서가 문단을 계속 인라인으로 처리 → 내부 수식·볼드·중첩 스타일 스팬이 정상 렌더된다.
- **저장 정준형**: 정렬된 문단은 문단 전체를 `<span data-align="center">…문단 내용…</span>`로 감싼다(문단 부분 정렬 금지 — 인라인 위치의 `data-align`은 소스 폴백). `left`는 기본값이므로 미직렬화.
- **에디터 표현**: contentEditable에서는 문단 `<p>`에 `data-align` 속성으로 유지하고, DOM→markdown 직렬화(inline-dom) 시 문단 내용을 `<span data-align>`로 감싼다. 학습자 렌더는 `<span data-align>`를 `display:block; text-align:…`(토큰 CSS)로 렌더.
- 이 정정은 content-schema §3.2(2026-07-07 등재)·게이트 §8-16과 정합하며, 슬라이스2 구현이 이 정본을 따른다.

## 추보 (2026-07-07) — 슬라이스2 구현: 렌더 방식 = 표적 remark 플러그인(전면 rehype-raw 금지)

- 왕복 모델(`inline-md.ts`)에 스타일 스팬을 **1급 편집 노드**로 승격(`{t:"span", color?, size?, c}`), 정렬은 **블록 속성**(`Block{align?, nodes}`)으로 도입. 파서는 3패턴을 matchAtom보다 먼저 인식하고, 닫힘 없는 스팬·enum 밖 값·비허용 속성(`style=`/`class=`/`data-foo`)은 소스 폴백. 그 외 원시 HTML은 슬라이스1 그대로 원자(literal).
- **렌더러는 rehype-raw를 도입하지 않는다.** react-markdown이 원시 HTML을 literal escaped 텍스트로 렌더하는 기존 시맨틱을 유지한 채, remark(mdast) 단계 커스텀 플러그인(`remark-style-spans.ts`)이 **계약 3패턴+enum에 정확히 일치하는 `<span data-…>`…`</span>` 쌍만** `hName`/`hProperties` 노드로 변환한다(내부 볼드·KaTeX·중첩 스팬 정상 처리). enum 밖·비패턴 HTML은 미변환 → 기존 literal 유지(회귀 0). 값은 검증된 enum이라 XSS/임의 style 표면 없음.
- 검증: `frontend/scripts/roundtrip-check.mjs` — 콘텐츠 코퍼스 78필드 왕복 항등 실패 0(원시 HTML 필드 0), 슬라이스2 스팬 케이스 20/20, 렌더러 프로브 9/9(유효 스팬→요소, 그 외 HTML→literal).
