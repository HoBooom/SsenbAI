# Paper source/publication v2 최종 통합 QA

- 검증일: 2026-08-02
- 대상: `paper-trends.v2` 계약, DB/ORM/migration, content-as-code 31주, fixture, OpenAlex·Crossref 편집 도구, Core API, 프런트 타입·런타임 가드·Paper UI
- 방법: `integration-qa`의 생산자/소비자 양쪽 동시 읽기 + 로더/fixture/unit/DB integration/typecheck/build/browser 검증
- 최종 판정: **PASS**
- 미해결 계약 불일치: **0건**

## 1. 경계면 판정

| 경계면 | 생산자 | 소비자 | 판정 | 근거 |
|---|---|---|---|---|
| 정본 wire shape | `_workspace/contracts/api-spec.md:389`, `_workspace/contracts/shared-types.md:294` | `backend/app/domains/papers/schemas.py:59`, `frontend/src/lib/types.ts:520` | PASS | `paper-trends.v2`, snake_case, `identifiers`/`primary_publication`/`alternate_links`와 enum이 1:1로 일치한다. legacy `source`/`venue` item 필드는 런타임 가드가 거부한다. |
| DB → ORM | `_workspace/contracts/db-schema.sql:381`, `:403`, `:423`, `:439`, `:478` | `backend/app/domains/papers/models.py:30`, `:95`, `:143`, `:180`, `:264` | PASS | provenance, hard identifier, publication, alternate link의 컬럼·enum·FK·unique/check 제약이 일치한다. |
| migration → 현재 모델 | `backend/alembic/versions/0020_paper_source_publications.py:47` | `backend/app/domains/papers/models.py:30` | PASS | 뉴스 0017 뒤 Paper 0018→0019→0020 단일 head, additive table/column 생성, legacy ID/FK 보존, arXiv만 보수적으로 preprint로 backfill하고 DOI/venue 문자열만으로 peer review를 추론하지 않는다. |
| source JSON → Pydantic | `_workspace/content/papers/2026/*.json` | `backend/app/domains/papers/content.py:267`, `backend/app/domains/papers/schemas.py:324` | PASS | 실제 로더가 31개 주간 문서·155편과 기간별 v1..v3 보관본 24개를 구조 검증하고, 현재 정본과 일치하는 최신 active 순위 8개를 import 대상으로 확정했다. hard-ID, 출판/심사 쌍, landing, 권리 필드, 중복 금지 검증을 통과했다. |
| source JSON → DB | `backend/app/domains/papers/content.py:306`, `:554`, `:596`, `:663` | DB v2 하위 테이블 | PASS | exact hard-ID로만 기존 canonical row를 찾고, published metadata 변경을 막으며, identifier/publication/link를 source signature와 동기화한다. |
| DB → API | `backend/app/domains/papers/service.py:100`, `:109`, `:141`, `:156` | `PaperTrendResponse` (`schemas.py:282`) | PASS | active canonical paper만 eager-load하며 identifier, 정확히 한 primary, 모든 alternate를 v2 shape으로 직렬화한다. primary가 0개/2개 이상이면 fail-closed한다. |
| API/mock → 프런트 guard | Core API 및 `frontend/src/content/papers.json` | `frontend/src/lib/api.ts:185`, `:202`, `:208`, `:270`, `:304`, `:425`, `:503` | PASS | timezone-aware datetime, canonical DOI/OpenAlex/arXiv, PDF 직접 경로, OpenAlex/Crossref metadata primary/evidence, publication/review/alternate/기간별 불변식을 런타임에서 검증한다. live Paper fetch는 `cache: "no-store"`다(`api.ts:918`). |
| API item → UI | `PaperTrendItem` | `frontend/src/components/papers/PaperCard.tsx:16`, `:38`, `:88`, `:107`, `:191` | PASS | publication/review badge 고정 라벨, preprint 중복 축약, primary landing CTA, peer-reviewed arXiv alternate, 접근·라이선스 정보를 계약대로 소비한다. 공개 순위 숫자/점수는 노출하지 않는다. |
| lifecycle → 공개·검수 조회 | source `status/review` + DB issue/ranking status | `backend/app/domains/papers/service.py`, `backend/app/core/config.py` 및 UI preview banner | PASS | 기본 Core API는 완전한 published issue/snapshot만 반환한다. 명시적 로컬 검수 플래그에서는 DB의 완전한 in_review/approved snapshot을 실제 상태로 반환하며 UI가 미리보기로 표시한다. |

## 2. 155편 source/publication 감사

| 검사 | 결과 | 판정 |
|---|---:|---|
| 주간 문서 / 논문 | 31 / 155 | PASS |
| 고유 paper ID / primary URL | 155 / 155 | PASS |
| 출판 형태 | Journal 149 / Conference 5 / Preprint 1 | PASS |
| 심사 상태 | Peer-reviewed 154 / Preprint 1 | PASS |
| Crossref DOI 검증 | 154 verified / 1 preprint N/A / 0 failure | PASS |
| 상업 이용 라이선스 | CC BY 144 / CC BY-SA 11 | PASS |
| 구독·unknown·NC·ND 라이선스 선정 | 0 | PASS |
| 실제 내용 source-basis | 155 / 155 | PASS |
| `paper_published_at == publication_date` | 155 | PASS |
| license fact ↔ checked_at 불일치 | 0 | PASS |

2026년 1~7월 후보 5,381편 중 AI 제목 관련성, 날짜, 명시적 상업 이용 허용 라이선스, 실제 내용 근거를 모두 통과한 846편에서 주당 5편을 재선정했다. 기존 v2 155편 중 32편을 유지하고 123편을 교체했다. DOI가 있는 154편은 Crossref에서 DOI·제목·유형을 전수 대조했고, 1편은 DOI가 없는 라이선스 확인 preprint라 검증 대상에서 제외했다. 공식 학회·저널 landing을 대표 링크로 사용하고, 별도의 CC BY/CC BY-SA 공개 원문이 있으면 보조 링크로 유지한다.

## 3. 출처 중립성과 권리 경계

- PASS — OpenAlex 후보의 기본 필터는 arXiv source를 강제하지 않고 AI/CV topic+날짜를 사용한다. `--arxiv-only`만 명시적 선택 모드다(`backend/scripts/papers_openalex.py:54`).
- PASS — 기본 수집은 OpenAlex와 Crossref journal/proceedings 후보를 합치고 exact hard key로만 중복 제거한다(`backend/scripts/papers_openalex.py:260`, `:312`, `:335`).
- PASS — 선정 게이트는 CC BY, CC BY-SA, CC0, Public Domain만 허용하고 NC·ND·unknown·구독만 가능한 후보를 배제한다. 최종 155편은 CC BY 144편, CC BY-SA 11편이다.
- PASS — journal/conference는 Crossref DOI·제목·유형과 공식 landing을 확인한 경우에만 peer-reviewed로 표시한다. DOI 154편 전수 검증에서 실패는 0건이다.
- PASS — TLDR 근거 수집은 라이선스가 명시된 공개 source와 OpenAlex 서지 초록으로 제한한다. 원문·PDF·표·그림은 API/UI에서 프록시하거나 재호스팅하지 않고 외부 landing 링크만 제공한다.
- PASS — TLDR과 한글 제목은 source-basis를 읽고 새로 작성한 필드이며 원문 abstract는 공개 wire에 포함되지 않는다. 155편 모두 4단 TLDR과 300자 이상의 실내용 근거를 갖는다.
- PASS — 독립 검수에서 W01~W31 전체가 근거 대응을 통과했다. 내용 근거가 사실상 없는 `arxiv:2503.10510`은 명시적 제외 목록에 기록하고 다른 논문으로 교체했다.

이는 현재 코드와 데이터 흐름의 계약·저작권 경계 검증이다. 개별 출판사 약관이나 향후 추가 원문 활용에 대한 법률 자문을 대체하지 않는다.

## 4. 실행 증거

| 검증 | 결과 |
|---|---|
| 실제 content loader | PASS — `weekly=31 active rankings=8 items=155`, 보관본 24개 구조 검증 |
| `backend/.venv/bin/pytest tests/test_paper_content.py -q` | PASS — 37 passed |
| PostgreSQL 뉴스·Paper 통합 | PASS — 67 passed (격리 로컬 PostgreSQL DB→API) |
| `python3 scripts/compile-paper-fixture.py --check` | PASS — fixture current |
| fixture 구조 | PASS — `paper-trends-fixture.v2`, 52 responses |
| 상업 이용 감사 | PASS — 31주·155편·고유 155편·실패 0 |
| Crossref 검증 | PASS — verified 154·preprint N/A 1·실패 0 |
| `frontend/npx tsc --noEmit` | PASS |
| `frontend/npm run build` | PASS |
| Alembic head | PASS — `0020 (head)` |
| `git diff --check` | PASS |
| 브라우저 `/papers` | PASS — W24 주차 전환, desktop/mobile 확인, console error 0 |

## 5. 검증 중 발견 후 해소된 회귀

최종 판정 전 아래 생산자/소비자 차이를 수정 후 재검증했다.

1. `frontend/src/lib/api.ts:202` — nested `/pdf/` 경로를 백엔드와 동일하게 PDF 직접 링크로 거부한다.
2. `frontend/src/lib/api.ts:270` — `10.48550/arxiv.*` DOI alias 및 비정규 arXiv wire 값을 거부한다.
3. `frontend/src/lib/api.ts:208`, `:304` — OpenAlex/Crossref metadata URL을 primary landing 및 peer-review evidence로 허용하지 않는다.
4. `frontend/src/lib/api.ts:185` — metadata/license datetime에 timezone을 요구한다.
5. `frontend/src/components/papers/PaperCard.tsx:50` — unknown review badge를 계약 고정값 `Review status unverified`로 표시한다.

## 6. 운영상 잔여 위험 및 발행 조건

- **발행 전 상태:** 31개 주간 원본은 모두 `in_review`, `reviewed_at/published_at=null`이다. 이는 사람 100% 검수 게이트를 지킨 정상 상태다. 프로덕션 기본 Core API에는 나타나지 않으며, 로컬 검수 서버만 명시적 플래그로 DB 미리보기를 제공한다. 실제 공개에는 사람 reviewer/publisher 승인 후 원자 발행이 별도로 필요하다.
- **외부 사실 시점:** 라이선스와 출판 상태는 발행 후 바뀔 수 있다. 저장된 `license_checked_at`·`metadata_checked_at`을 기준으로 정기 재검증하고, 허용 근거가 사라진 논문은 다음 발행에서 비노출 처리해야 한다.
- **법률 경계:** 본 감사는 명시적 Creative Commons 라이선스와 링크·자체 작성 해설 정책을 확인한 제품 게이트이며 법률 자문을 대체하지 않는다. 원문 재게시나 출판사 유료 본문 복제는 계속 금지한다.
- **DB 직접 쓰기:** DB unique index는 primary를 최대 하나로 제한하고, import/API가 정확히 하나를 강제한다. 이 경로를 우회한 수동 SQL은 primary 0개를 만들 수 있으므로 운영 쓰기는 content pipeline/import 경로로 제한해야 한다.

위 발행 전 운영 조건은 현재 `in_review` 콘텐츠의 정상 게이트이며, v2 구현의 통합 PASS를 뒤집는 미해결 코드 결함은 아니다.
