# 요청 기록 — 2026-07-07 관리콘솔 학습자료 인라인 편집 (F-CONTENT-001 슬라이스1)

- **동기(사용자)**: 커리큘럼 편집을 에이전트 경유 JSON 수정으로 하면 계속 오래 걸림 — UI에서 직접 편집하고 싶다.
- **요구**:
  1. 관리콘솔 권한의 학습자료 편집 기능.
  2. 화면 = 기존 학습하기 페이지 그대로, 상단에 **편집 / 저장 버튼** 추가.
  3. 편집모드 진입 시 구글독스·한글처럼 텍스트 직접 편집.
  4. 기능 패밀리: 줄바꿈·텍스트 수정·폰트 크기·볼드·폰트 색·정렬.
  5. **1차 범위 = 텍스트 관련 수정 + 저장만 구현**(폰트 크기·색·정렬은 스타일 표현 계약 확정 후 2차).
- **핵심 설계 이슈(tech-lead 계약 대상)**:
  - 콘텐츠는 markdown+KaTeX 문자열(concept.json flow 블록·레거시 body_md) — WYSIWYG 편집↔markdown **왕복 무손실** 규칙 필요.
  - 하이브리드 저장(content-pipeline): CMS UI = DB draft 편집. **seed.py 재시드가 DB 편집분을 덮어쓰는 문제** — 편집분 보존/내보내기 전략 계약 필요.
  - 상태머신 준수: published 편집 금지(draft/in_review만), 편집 = 저작 행위(author 권한 축).
  - 편집 대상 텍스트 필드 목록: flow `text.body_md`·`visual.body_md`·`code.explanation_md`·`formula.note/plain`, 레거시 `body_md`·summary 산문.
- **레저**: F-CONTENT-001 in_progress(backend·frontend 슬라이스1), engine 레이어는 이 슬라이스 무관(블록 셀 저작 시 활성).
