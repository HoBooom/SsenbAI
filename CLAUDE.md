# SsenbAI

GPU 없이 체화하는 AI 교육 플랫폼. 명세: `docs/개발명세서.md` · 기획: `docs/개발기획서.md` · 디자인: `design.md`.

## 하네스: SsenbAI 플랫폼 개발

**목표:** 명세서/기획서가 정의한 ML 교육 플랫폼(AI 컴파일러 실행 엔진, 노트북 학습 페이지, 블록 빌더, Core API, 관리/교수자 콘솔)을 계약 우선 → 병렬 구현 → 점진 검증으로 구현한다.

**트리거:** SsenbAI 기능 개발·구현·기능 추가·버그 수정·부분 재구현 요청 시 `ssenbai-dev` 스킬을 사용하라. 단순 질문(명세 해석, 단일 파일 조회 등)은 직접 응답 가능.

**팀(에이전트 팀 모드):** tech-lead(계약) → backend-engineer · ai-compiler-engineer · frontend-engineer(병렬 구현) → qa-integration(점진 경계면 검증). 상세는 `ssenbai-dev` 오케스트레이터 스킬과 `.claude/agents/`, `.claude/skills/` 참조.

**확정 결정:** Backend = Python FastAPI(명세 권장), Frontend = Next.js/TS, 실행 엔진 = 독립 서비스(격리), DB = PostgreSQL + pgvector, 캐시/큐 = Redis.

**개발 레저(단일 진실원천):** 모든 플랫폼 개발은 `_workspace/dev-ledger/`(index + phase-0/1/2-3 + phase-future)를 기준으로 진행한다. 기능은 **기능별 + 레이어(data/backend/engine/frontend/cloud) 중첩** 구조로 관리한다. 규칙: **single_active_feature**(동시에 한 기능만 in_progress) · **passing_requires_evidence**(증거 없이 passing 금지) · **do_not_skip_verification**(검증 생략 금지) · 레이어 순서 **data→backend→engine→frontend→cloud**. 착수 전 `index.json`을 읽어 활성 기능을 정하고, 레이어 통과 시 해당 `layers.{x}.verification` 체크·`evidence` 기록·`status` 갱신, 모든 레이어 passing이면 기능 passing 후 다음 우선순위로만 이동. **직군별 보기**는 `by-discipline/`(frontend·backend·data·engine·cloud)·`by-tag/`(security 등) — **파생 뷰(자동 생성·읽기 전용)**, 소스(phase-*.json) 변경 후 `python3 _workspace/dev-ledger/gen-views.py`로 재생성. 직접 편집 금지.

## 하네스: SsenbAI 학습 콘텐츠 저작·운영

**목표:** 학습 콘텐츠(레슨·코스)를 저작하고 골든 출력을 생성·검증해 사람 검수-준비 상태로 산출한다. 콘텐츠 라이프사이클: 저작→골든 생성→자동 정합성 게이트→사람 검수→발행(content_version++·캐시 무효화).

**트리거:** 레슨 추가·콘텐츠 작성/업데이트·난이도 보완·골든 재생성·커리큘럼 확장·논문/뉴스 반영 요청 시 `ssenbai-content` 스킬을 사용하라. **경계:** 콘텐츠 관리 *시스템*(CMS·상태머신 API·CI/CD)을 **코드로 구현**하는 것은 `ssenbai-dev`, 실제 **콘텐츠를 저작**하는 것은 `ssenbai-content`. 둘은 `content-pipeline` 표준을 공유한다.

**확정 결정(콘텐츠):** 저장 = 하이브리드(CMS UI + git content-as-code, 공통 CI/CD 게이트), 저작자 = 내부팀만(author/reviewer/publisher 분리; 교수자 저작은 Phase 3 후속), 사람 검수 = NFR 100% 필수(에이전트는 사전 심사만).

**변경 이력:**
| 날짜 | 변경 내용 | 대상 | 사유 |
|------|----------|------|------|
| 2026-06-25 | 초기 구성 (5인 팀 + 6 스킬 + 오케스트레이터) | 전체 | 명세서 기반 개발 하네스 신규 구축 |
| 2026-06-25 | 콘텐츠 저작·운영 하네스 추가 (에이전트 2 + 스킬 2 + 오케스트레이터 1, 기존 4파일 수정) | content-pipeline·curriculum-authoring·ssenbai-content·curriculum-author·content-reviewer | 학습 콘텐츠 CRUD+CI/CD 관리 요구 |
| 2026-06-26 | 콘텐츠 스키마 v1 "틀" 구축 — 이중 깊이(easy/master)·3프레임워크 병기·동적 HTML 시각화·응용예제/아키텍처 축 신설, cache_key에 framework 추가. 신규 docs/content-schema.md + 스킬 5개 확장 + 레퍼런스 레슨(cv/image-classifier-cnn) | content-schema·curriculum-authoring·content-pipeline(+quality-gates)·ai-compiler-engine(+caching-and-cost)·system-architecture | 학습하기 페이지 콘텐츠 생성 틀 정의 |
| 2026-06-29 | 개발 관리 레저 구축 — 증거기반 기능관리(single_active_feature·passing_requires_evidence·do_not_skip_verification), 기능별+레이어 중첩 구조, 명세 기반 ~30개 백로그 시드. 신규 _workspace/dev-ledger/ + ssenbai-dev 레저 구동 연동 | dev-ledger·ssenbai-dev·CLAUDE.md | 플랫폼 개발 착수 전 진행관리 체계 도입 |
| 2026-07-01 | 직군별 보기 추가 — layer infra→cloud 정렬, 직군(frontend/backend/data/engine/cloud) 파생 뷰 by-discipline/ + 횡단 태그 by-tag/(security), gen-views.py 자동 생성기. 진실원천은 phase-*.json 유지 | dev-ledger·ssenbai-dev·CLAUDE.md | 조직 직군별 작업 큐 관점 제공 |
| 2026-07-04 | 개념 설명 깊이(easy/master) 톤 기준 확정 — 두 깊이 모두 고등학생 이해 가능한 친절·자세한 서술 공통, easy=직관·비유 밀도↑, master=같은 친절함으로 대학 전공생·석사 수준 학문적 깊이. 저작 기준(§2b)+검수 반려 기준 추가 | content-schema·curriculum-authoring(§2b 신설)·curriculum-author·content-reviewer | 설명 톤/깊이 기준 사용자 확정 |
