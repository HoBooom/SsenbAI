---
name: ssenbai-dev
description: "SsenbAI ML 교육 플랫폼 개발 오케스트레이터. 계약 우선, 개발 레저의 단일 활성 기능과 data→backend→engine→frontend→cloud 순서를 지키며 Codex 서브에이전트를 단계형으로 조율한다. Next.js·FastAPI·블록 검증 엔진·진단·진도·결제·CMS·콘솔의 기능 개발, 버그 수정, 부분 재구현, 후속 보완 시 반드시 사용한다. AI 컴파일러는 명시적 P-Gate 착수 전에는 구현하지 않는다."
---

# SsenbAI Dev Orchestrator — Codex

플랫폼 기능을 **계약 우선 → 활성 레이어 구현 → 점진 경계면 QA → 증거 기반 레저 갱신**으로 처리한다.

> 실제 레슨·문항·코스 데이터를 저작하는 일은 `ssenbai-content`다. CMS·상태머신·API·CI/CD를 코드로 구현하는 일은 이 스킬이다.

## 필수 컨텍스트

작업 전 다음을 읽는다.

1. `_workspace/dev-ledger/index.json`
2. 활성 기능이 들어 있는 `phase-*.json` 항목
3. `docs/개발기획서.md`, `docs/개발명세서.md`의 관련 절
4. `_workspace/contracts/`의 관련 계약
5. 담당 역할 스킬

UI 작업은 `learner-web-frontend`와 `paper-and-ink-design-system`, 백엔드는 `core-api-backend`, 계약은 `system-architecture`, 콘텐츠 상태머신은 `content-pipeline`, 경계면 QA는 `integration-qa`를 사용한다. `ai-compiler-engine`은 P-Gate가 명시적으로 열린 경우에만 사용한다.

## 레저 불변식

- 전체 `in_progress` 기능은 하나만 유지한다.
- 사용자가 특정 기능을 지목하면 기존 활성 기능과 충돌하는지 먼저 확인한다.
- 레이어는 data → backend → engine → frontend → cloud 순서로 통과시킨다.
- 한 레이어의 독립 작업은 병렬화할 수 있지만, 다음 레이어를 먼저 `passing` 처리하지 않는다.
- 검증 명령·결과·파일 경로가 없는 `passing`은 금지한다.
- `by-discipline/`·`by-tag/`는 읽기 전용 파생 뷰다.
- 레저와 파생 뷰 갱신은 루트 에이전트 한 명만 수행한다.

## Codex 팀 운용

커스텀 역할 정의는 `.codex/agents/*.toml`에 있다. 현재 사용 가능한 동시 슬롯 수를 넘지 말고 단계형 웨이브로 운용한다.

| 역할 | 사용 조건 | 주요 산출물 |
|---|---|---|
| `tech-lead` | API·DB·공유 타입·서비스 경계 변경 | `_workspace/contracts/` |
| `backend-engineer` | data/backend 레이어 | 백엔드 코드·테스트 |
| `ai-compiler-engineer` | MVP engine 레이어의 결정론 블록 검증; P-Gate가 열리면 AI 컴파일러 | 엔진 코드·결정론 테스트 |
| `frontend-engineer` | frontend 레이어 | Next.js UI·타입·렌더 검증 |
| `qa-integration` | 생산자↔소비자 경계가 생긴 직후 | `_workspace/qa/` 또는 명확한 QA 결과 |

작은 단일 레이어 작업은 루트가 직접 처리할 수 있다. 복합 작업에서는 독립적이고 경계가 명확한 하위 작업만 `spawn_agent`로 위임한다. 같은 파일을 여러 에이전트가 동시에 수정하게 하지 않는다.

Codex 통신은 다음 의미로 사용한다.

- `spawn_agent`: 구체적 산출물·허용 파일·검증 명령이 있는 새 역할 작업
- `send_message`: 진행 중 역할에 계약·경계면·주의사항 전달
- `followup_task`: 완료 또는 유휴 역할에 수정·재검증 요청
- `list_agents`·`wait_agent`: 상태 확인과 결과 수집
- `interrupt_agent`: 범위 이탈·충돌 수정이 발생한 경우에만 중단

Claude의 `TeamCreate`·`TaskCreate`·`TaskGet`·`TeamDelete` 문법이나 `model: "opus"`를 사용하지 않는다.

## 실행 절차

### 1. 범위와 활성 기능

- 요청을 레저 기능·레이어에 매핑한다.
- 활성 기능이 없으면 의존성이 모두 `passing`인 최우선 기능을 선택한다.
- 작업 계획은 현재 요청 범위만 포함한다. `_workspace/`를 새 이름으로 이동하거나 기존 산출물을 초기화하지 않는다.

### 2. 계약 확정

- 경계가 바뀌면 구현 전에 tech-lead 역할로 계약을 확정한다.
- 계약 변경이 없으면 기존 계약을 읽고 소비자·생산자 양쪽 기대 shape을 기록한다.
- 계약 변경 내용을 영향받는 역할에 즉시 전달한다.

### 3. 활성 레이어 구현

- 현재 레이어의 담당 스킬을 완전히 읽고 구현한다.
- 병렬 위임은 파일 소유권이 겹치지 않는 독립 작업에만 사용한다.
- 각 역할은 실제 응답 shape·마이그레이션·라우트·공유 타입 변경을 결과에 명시한다.
- MVP에서는 블록 검증·진단·학습 루프에 LLM·GPU·REAL 샌드박스·WSS 실행을 도입하지 않는다.

### 4. 점진 QA

- API↔프론트, DB↔API, 블록 검증응답↔실습 렌더, 라우팅, 상태전이를 생산자·소비자 양쪽 코드로 대조한다.
- QA는 가능하면 구현자와 다른 역할이 읽기 중심으로 수행한다.
- 실패는 `파일:라인 + 실제 계약 + 기대 계약 + 수정 방향`으로 반환한다.
- 소유 역할이 수정한 뒤 같은 검증을 다시 실행한다.

### 5. 검증과 레저 갱신

- 변경 위험에 맞는 테스트·타입 검사·빌드·드라이런을 실행한다.
- 통과한 레이어의 `verification`과 `evidence`를 phase 소스에 기록한다.
- 모든 존재 레이어가 통과한 경우에만 기능을 `passing`으로 올린다.
- phase 소스 변경 후 `python3 _workspace/dev-ledger/gen-views.py`를 실행하고 파생 뷰 정합을 확인한다.

## 완료 보고

구현 결과, 변경된 계약, 실행한 검증과 결과, 레저 상태, 남은 위험만 보고한다. 검증하지 못한 항목을 통과로 표현하지 않는다.
