---
name: ssenbai-content
description: "SsenbAI 학습 콘텐츠 저작·운영 Codex 오케스트레이터. 레슨·코스·문항 작성, 콘텐츠 업데이트, 난이도 보완, 커리큘럼 확장, 검수 반려분 수정 시 저작자→독립 검수자 순서로 조율해 사람 검수 준비 상태를 만든다. MVP는 블록 배치형 셀과 static_output을 사용하며 골든·AI 컴파일러는 P-Gate 전에는 사용하지 않는다. CMS·API 구현은 ssenbai-dev를 사용한다."
---

# SsenbAI Content Orchestrator — Codex

콘텐츠를 **범위 확인 → 저작 → 구조·블록 정합 검증 → 독립 교육 검수 → 사람 검수 준비** 순서로 처리한다.

> 콘텐츠 관리 시스템을 코드로 구현하는 일은 `ssenbai-dev`다. 이 스킬은 실제 콘텐츠 데이터를 저작·수정한다.

## 필수 컨텍스트

항상 `curriculum-authoring`, `content-pipeline`, `docs/content-schema.md`를 읽는다. 작업 유형에 따라 다음도 읽는다.

- 수학: `curriculum-authoring/references/math-track.md`
- 문항·진단·퀴즈: `references/assessment-authoring.md`
- 과목별 실습: 대응 `references/subjects/*.md`
- 기존 콘텐츠 수정: 대상 레슨 전체와 이전 검수 노트

## 현재 MVP 계약

- 전 트랙 개념 본문은 단일 `body`; 신규 수학 본문은 `body.flow`를 사용한다.
- 실습은 `implementations[]` 기반 블록 배치형 셀이다.
- practice는 easy/medium/hard, scratch는 정책에 따라 2변형을 허용한다.
- 각 변형은 `full_solution`, `slots`, `block_split`, `static_output`, `reveal_on_complete`를 갖는다.
- `distractors`는 medium에만 두고 정답 블록 수와 정책을 맞춘다.
- 런타임은 STATIC이며 LLM·GPU·골든 생성이 없다.
- 최종 승인과 발행은 사람 검수자·publisher 권한의 책임이다.

## Codex 역할 운용

| 역할 | 순서 | 책임 |
|---|---|---|
| `curriculum-author` | 1 | 요청 범위만 저작·수정하고 자체 정합 검사 |
| `content-reviewer` | 2 | 저작 결과를 독립적으로 읽고 구조·교육 품질 검수 |
| `ai-compiler-engineer` | P-Gate 이후만 | 골든 생성·결정론 보정 검증 |

복합 콘텐츠 작업은 `curriculum-author`를 먼저 실행하고 결과가 준비된 뒤 `content-reviewer`를 새 작업으로 실행한다. reviewer에게 의도한 정답이나 예상 판정을 주입하지 말고 원본 콘텐츠·스키마·검수 기준만 제공한다. reviewer는 기본적으로 읽기 중심이며, 결함을 직접 고치지 않고 구체적 반려를 반환한다.

현재 슬롯 한도 안에서 레슨 파일 소유권이 완전히 분리된 경우에만 여러 author를 병렬화한다. 같은 레슨이나 공유 curriculum/index 파일은 한 역할만 수정한다.

## 실행 절차

### 1. 범위 확인

- 신규 저작인지 부분 수정인지 구분한다.
- 부분 수정은 지적된 섹션·셀·변형만 고치고 나머지를 보존한다.
- 모호한 범위를 기존 파일·커리큘럼에서 확인할 수 있으면 확인하고 진행한다. 학습 목표가 달라지는 선택만 사용자에게 묻는다.

### 2. 저작

- 커리큘럼·과목 가이드에 맞춰 개념, 시각자료, 코드, 문항을 작성한다.
- 수학은 직관→수학적 정의→심화→`### 코드로 확인하기` 순서를 따르고, 서사형 섹션에는 억지 코드를 넣지 않는다.
- 시각자료는 난점 단위로 0~N개 배치한다. 수학 프레임은 소스와 산출물을 함께 유지한다.
- `static_output`은 고정 seed로 재현 가능한 실제 측정값 또는 명확한 illustrative 출력이어야 한다.

### 3. 자동·구조 검증

- 스키마 필수 필드, `full_solution`↔`block_split` 재구성, 슬롯·블록 ID, distractor 정책, 출력 공개 타이밍을 검사한다.
- 콘텐츠 저장·시드 왕복이 있으면 deep-diff 0을 확인한다.
- 실패 상태에서는 교육 검수로 넘기지 않는다.

### 4. 독립 사전 검수

- 개념↔실습, 오개념 위험, 설명 깊이, ~습니다체, 난이도 졸업 가능성, distractor 변별력, static_output 현실성을 함께 읽는다.
- 수학은 flow 리듬·시각 정확성·소제목 구성·코드 필요성을 별도 확인한다.
- 결과를 통과/조건부/반려로 구분하고 `파일·섹션·셀 + 문제 + 수정 방향`을 남긴다.
- 반려는 author 역할에 `followup_task`로 돌려보내고 동일 기준으로 재검증한다. 루프는 보통 2~3회 이내로 제한한다.

### 5. 사람 검수 준비

- 자동 정합 통과와 에이전트 사전 심사를 구분해 기록한다.
- 사람이 판단해야 할 교육적 사안을 명시한다.
- 사람 승인 전 `approved`·`published`로 바꾸지 않는다.

## 금지

- P-Gate 전 골든 생성·AI 컴파일러·LLM 검증 요청
- 신규 easy/master 개념 깊이 분기
- 전면 재작성으로 승인된 기존 내용을 불필요하게 변경
- 에이전트 사전 심사를 사람 검수로 표현
- Claude의 `TeamCreate`·`TaskCreate`·`TaskGet`·`TeamDelete` 문법 사용 금지
