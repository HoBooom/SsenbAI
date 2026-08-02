# F-NEWS-001 Tech News MVP v2 통합 QA

> **design-v2 통합 후속(2026-08-03):** 공개·DB 계약을 TL;DR 정확히 3개에서 3~5개로 확장했습니다. 최신 주차 10건은 4개, 과거 40건은 3개이며 canonical `evidence_urls`도 각 TL;DR과 같은 개수로 검증합니다. 최신 UI/UX 증거는 `_workspace/qa/report-news-paper-trends-ui.md`를 정본으로 봅니다.

> **Live 적용 후속(2026-08-02):** 실제 DB가 `0016`이어서 전환 마이그레이션을 `0017`로 포팅해 적용했습니다. 뉴스 전용 시드 2회가 각각 50건·deep-diff 0으로 통과했고, API PID 72593 재시작 후 `GET /news`가 `news.v2` exact 9키로 응답합니다. 브라우저 `/news`도 5주·50카드·160 TLDR·50개 안전한 원문 링크로 확인돼 아래 stale 서버 주의사항은 해소됐습니다.

- 검증일: 2026-08-02
- 결론: **PASS — 구현 계약 정합**
- 콘텐츠 상태: **사람 최종 검수 준비됨**(자동 발행 승인 아님)

## 경계면 교차검증

| 경계 | 결과 | 근거 |
|---|---|---|
| canonical → 생성 mirror | PASS | `_workspace/content/news.json` 50건을 `scripts/sync-news-content.py`로 동기화; 공개 mirror는 `evidence_urls`를 제거한 exact 9키 |
| canonical → seed → DB | PASS | `public_news_doc`이 TLDR과 같은 수의 HTTPS evidence를 검증 후 제거; `news_key` upsert·legacy prune; 빈 격리 DB seed 2회 각각 50건·deep-diff 0 |
| DB → GET `/news` | PASS | `week_start DESC, rank ASC`; `NewsDoc(extra=forbid)` exact 9키; 빈 DB도 `news.v2/items:[]` |
| API/mock → frontend guard | PASS | `NewsItemV2`와 런타임 shape·날짜·주차·rank·HTTPS·주당 10건 검증 일치 |
| frontend → `/news` UI | PASS | 최신 주차 우선 그룹, 주차 내 rank 순서, 중립 태그, 제목, TLDR 3~5개, 출처·날짜, 안전한 외부 링크 순으로 렌더; 필터 없음 |
| 권리·정정 안내 | PASS | `support@ssenbai.dev`, 출처·권리 안내, 원문 확인 링크 노출 |

## 데이터·콘텐츠 게이트

- 5개 주차 × 정확히 10건 = 50건, 각 주차 rank 1..10 중복 없음
- 원문 URL·ID 전체 중복 없음; URL과 evidence URL은 HTTPS
- 태그 1..4개·허용 목록 준수; 매주 `AI 기술` ≥5, `AI 사회` ≥2, `GitHub` ≥2
- TLDR 3~5문장(현재 3개 40건·4개 10건), 각 문장 120자 제한 이내
- 게시일은 각 월요일~일요일 주차 안에 포함
- 원문 50건 링크 점검: 45건 직접 접근, OpenAI 공식 5건 403 보호 응답, 하드 실패 0건
- 독립 콘텐츠 사전 심사에서 발견된 `frontier` 오역 3건과 캐나다달러 단위 1건을 수정했고 재심사에서 차단 해소
- 요약은 사실 중심 독립 서술이며 원문 이미지·본문·리드·도표를 저장하거나 렌더하지 않음

## 실행 증거

- Backend: 빈 임시 PostgreSQL에서 Alembic `0001→0010` 실제 적용 PASS
- Backend: 같은 DB에서 seed 2회 연속 50건·roundtrip deep-diff 0
- Backend: 뉴스·레슨 30 passed, 전체 회귀 185 passed(기존 JWT 키 길이 경고만)
- Frontend: `npm run check:news` PASS — 50 items, mirror current
- Frontend: `npm run typecheck` PASS
- Frontend: `npm run build` PASS — Next.js 15.5.19, `/news` dynamic route 생성
- Repository: `git diff --check` PASS, news 스크립트 `py_compile` PASS

## 병합 후 init 회귀 보정 — 2026-08-03

- 이미 적용된 `0017` 파일을 `= 3`에서 `3~5`로 수정해도 기존 DB 제약은 바뀌지 않는 문제를 확인했습니다. `0017`은 원형으로 복구하고 `0021_news_tldr_cardinality.py` 전진 마이그레이션을 추가했습니다.
- 실제 `ssenbai_design_v2` DB에서 `0020→0021` 적용 후 `bash init.sh`가 뉴스 50건·논문 이슈 31건·논문 랭킹 8건·37개 레슨을 적재하고 `roundtrip deep-diff=0`으로 완료됐습니다.
- 같은 init 경로에서 최신 시각자료의 `sandbox: {max_height_px}` 형식을 seed가 구형 `iframe_attrs` 필수 규칙으로 반려하던 경계도 content-schema §6.3에 맞췄습니다. `allow-same-origin` 금지는 유지됩니다.
- 실제 PostgreSQL을 연결한 `test_news_v2.py`와 시각자료 seed 회귀 테스트는 합계 23건 모두 통과했습니다.

## UI/UX 개선 후속 — 2026-08-02

- 뉴스 화면을 플랫폼 정본 `design.md`의 Paper & Ink 편집물 문법으로 재구성했습니다. 흰 캔버스·웜 잉크·헤어라인·3~8px 라운드·중립 태그를 사용하며 뉴스 카드의 반복 그림자를 제거했습니다.
- 상단은 `AI 관련 TECH 뉴스` 제목과 한 줄 설명만 남기고 부가 통계·발행물 장식을 제거했습니다.
- 최신 뉴스 위에 `7월 1주`~`7월 5주` 주차 앵커 내비게이션을 추가했습니다. 모든 주차는 계속 렌더되며 현재 읽는 주차만 강조됩니다.
- 주차 헤더는 `이번 주 주요 뉴스` 또는 해당 월·주차명, 월요일~일요일 기간, 10건 메타를 제공하고 카드 내부는 계약 순서인 태그→제목→TLDR 3~5개→출처·날짜→원문 링크를 유지합니다.
- 3~5개 요약은 순번 읽기 리듬으로 표시하고, 50개의 채움 버튼을 텍스트형 원문 링크로 바꿔 반복 액션의 시각 소음을 줄였습니다.
- 로딩·빈 상태·오류 상태와 권리 안내도 동일한 헤어라인/각진 라운드 문법으로 정합화했습니다.
- 검증: `npm run check` PASS(뉴스 50건 mirror + TypeScript), `npm run build` PASS, production `/news` HTTP 200.
- 브라우저 실측: 주차 링크 5개(`7월 1주`~`7월 5주`)·주차 섹션 5개·50카드·160 TLDR·190 중립 태그·50개 `noopener noreferrer` 원문 링크, 필터 컨트롤 0, 현재 데스크톱 뷰 가로 overflow 0. 첫 주/최신 주 링크의 hash 이동·active 표시·128px 고정 헤더 offset을 확인했습니다.
- computed style: 카드 `border-radius:8px`, `border:1px`, `box-shadow:none`; 태그 `border-radius:3px`, 중립 gray 표면; 원문 링크는 투명 배경 + 앱 액센트 텍스트.
- 모바일은 mobile-first 단일열(`lg:grid-cols-2`)·스택형 메타/푸터·44px 링크 타깃으로 구현했습니다. 인앱 브라우저의 viewport override가 적용되지 않아 이번 후속의 별도 390px 캡처는 확보하지 못했으며, 출시 전 실기기 시각 확인을 권장합니다.

## 발견 및 조치

1. DB 문서에 ORM·마이그레이션의 canonical 문자열 식별자 `news_key`가 누락돼 있었습니다. `varchar(160) NOT NULL UNIQUE`와 공개 `id` 매핑을 문서에 추가해 해결했습니다.
2. 개발 레저의 “순위 표시” 표현이 사용자 확정 카드 순서와 충돌했습니다. 숫자 배지를 추가하지 않고, 계약대로 주차별 `rank ASC` 정렬 요구로 교정했습니다.
3. 기본 `ssenbai_test`에는 외부 테이블(`diagnostic_sessions`, `funnel_events`)이 남아 `drop_all`을 방해해 QA 재실행 일부가 skip됐습니다. 기능 검증은 격리 빈 DB의 185/185 PASS로 대체했으며, 공용 테스트 DB 격리는 별도 하네스 개선 사항입니다.
4. ~~`127.0.0.1:8000`의 구형 `news.v1` 프로세스~~ — **해소됨.** 실제 DB 체인에 맞춘 0017 적용 → 뉴스 전용 seed → API 재시작을 완료했습니다.

## 출시 전 운영 조건

- 사람 편집자가 원문의 수치·제품 범위·번역 뉘앙스를 대조하고 발행 담당자가 승인해야 합니다.
- OpenAI 403 보호 페이지를 실제 브라우저에서 최종 확인해야 합니다.
- 상용 출시 전 뉴스 템플릿·운영정책에 대한 국내 변호사 1회 검토를 권장합니다.
- 이 QA는 구현 정합성과 사전 콘텐츠 게이트 결과이며 사람 발행 승인이나 법률 자문을 대체하지 않습니다.
