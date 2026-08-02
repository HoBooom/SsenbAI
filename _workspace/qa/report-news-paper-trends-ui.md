# F-NEWS-001 — Paper 경향 기반 Tech 뉴스 UI QA

- 날짜: 2026-08-02
- 브랜치: `design-v2` (Tech 뉴스 + AI Paper Trend 통합)
- 범위: `news.v2` DB/API/UI와 `paper-trends.v2` DB/API/UI 통합

## 결과

- `npx tsc --noEmit --incremental false`: PASS
- `npm run build`: PASS (`/news` dynamic 3.54kB, `/papers` dynamic 7.49kB)
- `GET http://127.0.0.1:3011/news`: HTTP 200
- `GET http://127.0.0.1:3011/papers`: HTTP 200
- fixture: `news.v2`, 5주, 주차당 rank 1~10, TL;DR 3개 40건 + 4개 10건
- TL;DR: 전 항목 3~5개·각 문장 120자 이하

## 브라우저 교차검증

- 주차 선택: `7월 1주`~`7월 5주` 5개, active 상태 1개
- 주차 전환: `7월 5주` → `7월 1주` 후 제목·기간·10개 목록 교체 확인
- 뉴스 전환: 최신 주차 4개·과거 주차 3개 TL;DR과 `핵심 포인트 n개` 표시 확인
- 읽기 안내: 0건
- 왼쪽 목록: `role=region`, 키보드 포커스 가능, 1280×720에서 `clientHeight=590 < scrollHeight=1353`, `overflow-y=auto`
- 링크: `target=_blank`, `rel="noopener noreferrer"`
- 카테고리 필터·난이도·연관 레슨 UI: 0
- 기본 viewport: 문서 가로 overflow 0
- 390×844 override(실측 clientWidth 375): 문서 가로 overflow 0, 주차 컨트롤만 의도적 가로 스크롤

## 디자인 정합

- Paper 경향과 같은 1200px 컨테이너, 기간 타일, 4.5:5.5 목록/열람 패널, 8px 패널, 3px 태그·컨트롤, hairline 경계를 사용합니다.
- 데스크톱 목록의 독립 스크롤과 sticky 목록 헤더로 열람 패널을 유지한 채 10건을 빠르게 탐색할 수 있습니다.
- 뉴스 태그는 계획대로 색상 분류 없이 중립 칩으로 표시합니다.
- 상단은 `AI 관련 TECH 뉴스`와 한 줄 설명만 두어 기존 요청의 간결함을 유지합니다.

## 통합 결과

- 뉴스 `0017` 뒤 Paper `0018→0019→0020`으로 이어지는 단일 Alembic head를 구성했습니다.
- 실제 정본 동기화와 fixture 검사를 통과했고, 격리 PostgreSQL 뉴스·Paper DB→API 테스트 67건을 통과했습니다.
- `design-v2`의 F-NEWS-001과 F-PAPER-001은 data→backend→frontend 계약이 함께 반영됐습니다.
