# 요청 기록 — 2026-07-07 챕터2·챕터3 나머지 섹션 flow 재저작

- **요청**: "다음 챕터 개발 진행(2.1은 이미 개발했으니, 나머지 챕터2, 챕터3 진행)"
- **챕터2(linear-algebra-numerics)**: §1(matmul-transpose) 완료됨. §2 rank-inverse(레거시 정리카드+narrative+code_illustration 완전체 — 이관 대상) · §3 broadcasting · §4 floating-point-stability · §5 condition-number · §6 ai-tensor-gpu(종합 섹션, content-schema §6 자체 선례).
- **챕터3(functions-and-differentiation)**: 전체 6섹션 신규 flow 전환. §2/§3/§5는 기존 레거시 interactive/animation viz(chain-rule-pipeline/gradient-field/tangent-slope) 보유 — frames로 이관.
- **실행 방식**: 11개 병렬 저작 에이전트, 각자 독립 파일(frames 이미지·렌더 소스)만 직접 쓰고 결과는 텍스트 반환 → 오케스트레이터가 레슨별(2회) 일괄 통합.
