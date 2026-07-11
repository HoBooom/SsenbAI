# 요청 기록 — 2026-07-07 수학 챕터1 §1·챕터2 §1 flow 재저작

- **요청**: "수학 커리큘럼의 1.1, 2.1만 다시 만들어봐" — 신규 표준(body.flow [시각→설명] 교차 블록 + type:"frames" 시각자료)으로 부분 재저작.
- **대상**:
  - 챕터1 §1: `math/data-representation` `sets-and-data`(집합과 데이터 — 수학의 언어로 담기). 현재 레거시 body_md 산문, 바인딩 viz 없음.
  - 챕터2 §1: `math/linear-algebra-numerics` `matmul-transpose`(행렬곱과 전치). 현재 레거시 summary(narrative 파일럿)+code_illustration+body_md+media(matmul-stepper interactive HTML) — flow 이관 시 레거시 필드 제거(§8-13-1 배타), 좋은 내용은 math-track.md §6 매핑으로 이관.
- **표준**: content-schema §3.2(flow)·§6.1(frames), curriculum-authoring references/math-track.md. 레퍼런스 파일럿 = math/optimization §1(gradient-descent) + gd-lr-frames.
- **범위 밖**: 두 레슨의 §2 이후 섹션은 무변경.
