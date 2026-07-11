# 요청 기록 — 2026-07-07 수학 챕터1(data-representation) 나머지 5섹션 flow 재저작

- **요청**: "수학 챕터1 컨텐츠(지금 생성한 1.1 말고 나머지) 생성해줘" — §1(sets-and-data)은 이미 flow 전환 완료, §2~§6을 신규 표준으로.
- **대상**: `math/data-representation` — scalar-vector-matrix-tensor(§2) · shape(§3) · norm-and-distance(§4) · similarity-cosine(§5) · ai-link-embeddings(§6).
- **레거시 viz 처리**: 기존 tensor-shapes(§2·§3 공용)·norm-distance(§4)·cosine-similarity(§5) interactive/animation HTML은 math-track.md §6 "재저작 시 frames로 이관" 원칙에 따라 flow에서 참조 해제하고 섹션별 신규 frames viz로 교체. 기존 엔트리는 index.json에 레거시 유예로 보존(§8-15-1 warning).
- **§6은 종합/개관 섹션**(math-track.md §6 "종합/개관 섹션은 미부착이 기본값") — 신규 frames 강제하지 않음.
- **실행 방식**: 병렬 저작 에이전트 5개가 각자 독립 파일(frames 이미지·렌더 소스)만 직접 쓰고, `concept.json`/`visualizations/index.json`/`notes.md`(레슨 공유 파일)는 건드리지 않고 결과를 텍스트로 반환 → 오케스트레이터(나)가 일괄 통합해 동시쓰기 경합을 방지.
