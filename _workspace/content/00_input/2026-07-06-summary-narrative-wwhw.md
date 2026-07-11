# 요청: 정리 카드 What·Why·When·How 서사형 개편 (파일럿: 수학 챕터2 §2.1·§2.2)

날짜: 2026-07-06 · 요청자: 사용자 · 모드: 부분 재저작 + 스키마 additive 확장 + 프론트 렌더 분기

## 원 요청 (사용자)
> 지금 상단 부분도 뭔가 마음에 안드네, 이번에는 2.1, 2.2만 한번 수정해보자 → 상단부분 What?(이 개념·공식이 뭔지) Why?(왜 배우는지, 이름의 이유, 공식이 이렇게 생길 수밖에 없던 이유) When?(언제 사용하는지) How?(어떻게 유도됐는지) 이런 느낌으로 정리하자 → what/why/how/when 이후 간략하게 정리 → 지금처럼 표 형태 x(grid가 완성도가 떨어지는 느낌) → 프롬프트 고도화 후 고도화된 프롬프트를 입력으로 수행

## 고도화된 프롬프트 (실행 입력)
- 새 카드 구조(읽기 순서 고정): **What?**(무엇인지 1~3문장 + 대표 공식 display) → **Why?**(①왜 배우는지 ②이름의 유래 ③공식의 필연성) → **When?**(사용 장면 2~4, AI/ML 우선) → **How?**(유도 스케치) → **간략 정리**(1~3줄).
- 표/grid 금지 — 문답 헤더 + 산문 블록의 세로 흐름. ~습니다체, 문답당 2~5문장, 수식 `$...$` 래핑.
- 스키마: concept.v1 additive — `summary.narrative{what_md, what_formulas[], why_md, when_md, how_md, recap_md}`. 기존 필드 공존(폴백). 정본: content-schema §3.1, 게이트 §8-11-1.
- 적용: `math/linear-algebra-numerics` §1 matmul-transpose·§2 rank-inverse의 summary만. 본문·code_illustration 무변경. §2.3~§2.6·타 챕터는 기존 표형 유지.
- 프론트: types + SummaryCard — narrative 존재 시 서사형, 부재 시 기존 grid 폴백.
- 산출 상태: in_review(사람 검수 대기), 검수자 사전 심사 포함.

## 계약 갱신 완료 (착수 전)
- docs/content-schema.md §3.1(narrative 예시+규칙)·§8-11-1(게이트 단언)
- .claude/skills/content-pipeline/references/quality-gates.md
- .claude/skills/curriculum-authoring/SKILL.md §2c
- .claude/agents/curriculum-author.md·content-reviewer.md
