---
name: ssenbai-dev
description: "SsenbAI ML 교육 플랫폼 개발 에이전트 팀을 조율하는 오케스트레이터. [MVP] 노트북 학습 페이지(블록 배치형 빈칸 채우기), 블록 검증 엔진, Core API(인증·결제·진도·반), 관리/교수자 콘솔, 블록 빌더 구현을 tech-lead·backend·ai-compiler·frontend·qa 팀으로 수행. AI 컴파일러 실행 엔진은 [향후 고도화 — 게이트] 페이즈. SsenbAI 기능 개발·구현·기능 추가 요청 시 반드시 이 스킬을 사용. 후속 작업: 결과 수정, 부분 재실행, 업데이트, 보완, 다시 실행, 이전 구현 개선, 특정 모듈만 다시 구현, 버그 수정 요청 시에도 이 스킬을 사용."
---

# SsenbAI Dev Orchestrator

SsenbAI 플랫폼(명세서 `docs/개발명세서.md`, 기획서 `docs/개발기획서.md`)을 구현하는 5인 에이전트 팀을 조율한다. **계약 우선 → 병렬 구현 → 점진 검증**으로 경계면 버그를 최소화한다.

> **경계:** 콘텐츠 관리 *시스템*(CMS·상태머신 API·CI/CD 파이프라인)을 **코드로 구현**하는 것은 이 스킬이다(`content-pipeline` 표준 참조). 실제 **학습 콘텐츠를 저작**하는 것(레슨 추가·골든 생성·콘텐츠 업데이트)은 `ssenbai-content` 스킬이다.

## 실행 모드: 에이전트 팀

복합 패턴(파이프라인 + 팬아웃 + 생성-검증): tech-lead가 계약을 먼저 확정(파이프라인 선행) → 3개 엔지니어가 병렬 구현(팬아웃) → qa가 각 모듈 완성 직후 교차검증(생성-검증). 팀원은 SendMessage로 직접 통신하고 공유 작업 목록으로 자체 조율한다.

## 에이전트 구성

| 팀원 | 타입 | 역할 | 스킬 | 출력 |
|------|------|------|------|------|
| `tech-lead` | 커스텀 | 아키텍처·API/DB 계약·공유 타입 | system-architecture | `_workspace/contracts/` |
| `backend-engineer` | 커스텀 | Core API(인증·코스·결제·진도·반·콘텐츠 상태머신) | core-api-backend, content-pipeline | 백엔드 코드 + `_workspace/backend/` |
| `ai-compiler-engineer` | 커스텀 | [MVP] 블록 검증 엔진(슬롯 매칭·결정론·static_output 반환) / [향후 고도화] AI 컴파일러(분류·VKS·보정·캐싱) | ai-compiler-engine | 엔진 코드 + `_workspace/compiler/` |
| `frontend-engineer` | 커스텀 | 학습자 웹·콘솔(노트북·빌더·CMS) | learner-web-frontend, paper-and-ink-design-system, content-pipeline | 프론트 코드 + `_workspace/frontend/` |
| `qa-integration` | general-purpose | 경계면 교차검증(점진 QA) | integration-qa | `_workspace/qa/` |

모든 팀원은 `model: "opus"`로 생성한다.

## 워크플로우

### Phase 0: 컨텍스트 확인 (후속 작업 지원)

0. **개발 레저 확인(단일 진실원천)**: `_workspace/dev-ledger/index.json`을 읽는다. `rules.single_active_feature` 준수 — 현재 `in_progress` 기능을 활성 작업으로 삼는다(없으면 `depends_on`이 모두 passing인 not_started 중 priority 최상위를 착수). 사용자 요청이 특정 기능을 지목하면 그 기능을 활성화하되 다른 in_progress가 없도록 보장한다. 활성 기능의 `layers`가 작업 분해 단위이고 `layer_order`(data→backend→engine→frontend→cloud)로 진행한다. 직군별 큐는 `by-discipline/`·`by-tag/` 파생 뷰로 볼 수 있다(자동 생성 — 소스는 phase-*.json, 변경 후 `python3 gen-views.py`로 재생성, 직접 편집 금지).
1. `_workspace/` 존재 여부 확인.
2. 실행 모드 결정:
   - **`_workspace/` 미존재** → 초기 실행. Phase 1로.
   - **존재 + 부분 수정/버그 수정 요청** → 부분 재실행. 해당 모듈 담당 팀원만 구성하고, 기존 계약·코드를 읽어 변경 대상만 수정.
   - **존재 + 새 기능 범위 제공** → 새 실행. 기존 `_workspace/`를 `_workspace_{YYYYMMDD_HHMMSS}/`로 이동 후 Phase 1.
3. 부분 재실행 시: 이전 산출물·QA 리포트 경로를 팀원 프롬프트에 포함하여 기존 결과를 읽고 개선하도록 지시.

### Phase 1: 범위 분석 및 준비

1. 사용자 요청에서 **이번에 구현할 범위**를 식별한다. 명세 §16 우선순위를 기준으로:
   - P0: 블록 배치형 학습 루프(학습 페이지 + 블록 배치형 콘텐츠 + 블록 검증 엔진(슬롯 매칭)). AI 컴파일러 코어는 [향후 고도화 — 게이트] 페이즈
   - P1: 결제·구독·커리큘럼·진도 + 관리 대시보드(CMS+LLM 비용) — 콘텐츠 CMS·상태머신·CI/CD 파이프라인은 `content-pipeline` 스킬을 따른다
   - P2: 블록 빌더+성능 예측, 논문 분석(RAG), 뉴스 에이전트
   - P3: 교수자/기관 콘솔, SSO, 채점
   - 사용자가 범위를 명시하지 않으면 **레저의 활성 기능**(Phase 0에서 식별)을 이번 범위로 삼는다. 그 기능의 `layers`가 작업 분해 단위이며 `layer_order`로 진행한다.
2. `_workspace/` 생성(초기) 또는 보관 이동 후 재생성(새 실행). `_workspace/00_input/`에 요청 범위 기록.

### Phase 2: 팀 구성

1. 팀 생성:
   ```
   TeamCreate(team_name: "ssenbai-dev", members: [
     { name: "tech-lead", agent_type: "tech-lead", model: "opus",
       prompt: "system-architecture 스킬을 따라 이번 범위의 계약(architecture/api-spec/db-schema/shared-types)을 _workspace/contracts/에 먼저 확정하고 엔지니어들에게 통지하라." },
     { name: "backend-engineer", agent_type: "backend-engineer", model: "opus",
       prompt: "core-api-backend 스킬을 따라 계약 확정 후 Core API를 구현하라. 완성 즉시 실제 응답 shape을 frontend·qa에 통지." },
     { name: "ai-compiler-engineer", agent_type: "ai-compiler-engineer", model: "opus",
       prompt: "ai-compiler-engine 스킬을 따라 실행 엔진을 구현하라. 실행응답 스키마 변경 시 즉시 통지." },
     { name: "frontend-engineer", agent_type: "frontend-engineer", model: "opus",
       prompt: "learner-web-frontend + paper-and-ink-design-system 스킬을 따라 UI를 구현하라. 통지된 실제 응답 shape에 정확히 맞춰라." },
     { name: "qa-integration", agent_type: "general-purpose", model: "opus",
       prompt: "integration-qa 스킬을 따라 각 모듈 완성 직후 경계면을 교차검증하라. 발견 즉시 양쪽 에이전트에 파일:라인+수정법을 통지." }
   ])
   ```
2. 작업 등록(TaskCreate) — 의존성을 `depends_on`으로 명시:
   - `[tech-lead]` 계약 확정 (선행, 다른 모든 작업의 의존)
   - `[backend]` 인증·도메인 API 구현 (depends_on: 계약)
   - `[ai-compiler]` 분류기·VKS·보정·캐싱 구현 (depends_on: shared-types)
   - `[frontend]` 노트북·학습페이지·콘솔 구현 (depends_on: 계약 + 실행응답 스키마)
   - `[qa]` 각 모듈 경계면 검증 (depends_on: 각 모듈 완성, 점진 실행)

   > 팀원당 4~6개 작업이 적정. 이번 범위에 맞춰 작업을 분해한다.

### Phase 3: 계약 확정 → 병렬 구현 → 점진 검증

**실행 방식:** 팀원 자체 조율.

1. **계약 선행**: tech-lead가 `_workspace/contracts/`를 모듈 단위로 빠르게 확정하고 점진 공개한다(병목 방지). 계약 준비된 부분부터 엔지니어가 착수.
2. **병렬 구현**: backend·ai-compiler·frontend가 공유 작업 목록에서 작업을 claim하여 독립 구현.
3. **점진 QA**: 각 모듈 완성 통지 시 qa가 즉시 해당 경계면을 검증한다(전체 완성 대기 금지).

**팀원 간 통신 규칙:**
- tech-lead: 계약 확정/변경 시 영향받는 엔지니어 전원에게 경로 통지.
- backend·ai-compiler: API/실행응답 완성 시 **실제 shape**을 frontend·qa에 통지(타입 정의가 아닌 실제 직렬화 형태).
- frontend: 응답 shape이 렌더에 부적합하면 생산자에게 조정 요청.
- qa: 경계면 이슈는 생산자·소비자 **양쪽 모두**에게 `파일:라인 + 수정법`을 SendMessage.
- 계약 충돌·시뮬 불가 등 판단 필요 사항은 리더에게 보고.

**산출물 저장:**
| 팀원 | 출력 경로 |
|------|----------|
| tech-lead | `_workspace/contracts/*` |
| backend-engineer | 코드 + `_workspace/backend/notes.md` |
| ai-compiler-engineer | 코드 + `_workspace/compiler/notes.md` |
| frontend-engineer | 코드 + `_workspace/frontend/notes.md` |
| qa-integration | `_workspace/qa/report-{모듈}.md` |

**리더 모니터링:** 팀원 유휴 알림 수신 시 다음 작업 할당. 막힌 팀원은 SendMessage로 지원하거나 작업 재할당. 진행률은 TaskGet으로 확인.

### Phase 4: 통합 검증 및 마무리

1. 모든 범위 작업 완료 대기(TaskGet).
2. qa의 최종 경계면 검증 통과 확인 — 미해결 경계면 이슈가 있으면 해당 팀원에게 수정 요청 후 재검증(최대 2~3회 루프).
3. 이번 범위의 통합 동작을 점검: 셀 실행 한 번의 여정(명세 §1.3)이 계약대로 흐르는지 드라이런 확인.
4. **레저 갱신(증거 기반)**: 통과한 각 레이어의 `_workspace/dev-ledger/`(해당 phase 파일) `layers.{x}.verification`을 `✅ [날짜]`로 체크하고 `evidence`(파일경로·명령·결과)를 기록한 뒤 `status=passing`으로 올린다. **증거 없이 passing 금지·검증 생략 금지.** 모든 레이어 passing이면 기능 `status=passing`, `index.json` roadmap도 동기화하고, single_active 유지를 위해 다음 우선순위 기능으로만 이동한다. 소스(phase-*.json) 갱신 후에는 `python3 _workspace/dev-ledger/gen-views.py`로 직군 뷰(by-discipline/·by-tag/)를 재생성한다.
5. 결과 요약을 사용자에게 보고: 구현 범위, 핵심 결정, 미해결/다음 우선순위.

### Phase 5: 정리

1. 팀원 종료(SendMessage) 후 팀 정리(TeamDelete).
2. `_workspace/` 보존(중간 산출물·QA 리포트는 사후 추적용).
3. 사용자에게 피드백 요청: "구현·팀 구성·워크플로우에서 바꾸고 싶은 점이 있나요?" (하네스 진화 입력).

## 데이터 흐름

```
[리더] → TeamCreate
  tech-lead → contracts/ ──통지──→ backend · ai-compiler · frontend
                                      │  실제 응답/실행 shape 통지  │
                                      └──────────────┬─────────────┘
                                                     ↓
                                         qa: 경계면 교차검증
                                       (양쪽 에이전트에 수정 통지)
                                                     ↓
                                          [리더: 통합 드라이런 + 보고]
```

## 에러 핸들링

| 상황 | 전략 |
|------|------|
| 팀원 1명 실패/중지 | 리더 감지 → SendMessage 상태 확인 → 재시작 또는 작업 재할당 |
| 계약 모호/충돌 | tech-lead가 명세 권장안 채택 + 근거 병기. 임의 삭제 금지, 양쪽 의도 병기 후 리더 판단 |
| 경계면 불일치 | qa가 양쪽에 통지 → 수정 → 재검증(최대 2~3회). 무한 루프 방지 |
| 실행 엔진 시뮬 불가 입력 | 의도적 에러로 노출(디버깅 학습) 또는 리더 보고 |
| 타임아웃 | 현재까지 완성 모듈로 진행, 미완료 범위를 보고서에 명시 |

## 테스트 시나리오

**정상 흐름 (P0 초기 실행, [MVP]):**
1. 사용자: "블록 배치형 학습 페이지 + 블록 검증 엔진을 구현해줘".
2. Phase 1: 범위 = P0(블록 배치형 학습 루프). `_workspace/` 생성.
3. Phase 2: 5인 팀 구성, 작업 등록(계약 선행 + 병렬 구현 + 점진 QA).
4. Phase 3: tech-lead가 블록 검증 계약(/verify 슬롯 매칭 응답 + static_output) 확정 → ai-compiler가 블록 검증 엔진(결정론 슬롯 매칭) 구현, frontend가 블록 배치 캔버스(슬롯+블록 팔레트)+static_output 표시 구현 → qa가 검증응답↔블록 렌더 경계면 검증.
5. Phase 4: 블록 배치 여정 드라이런 통과 확인.
6. 예상 결과: 동작하는 P0 블록 배치 학습 루프 + `_workspace/qa/` 통과 리포트.

**에러 흐름 (경계면 불일치):**
1. ai-compiler가 실행응답 `outputs[].type`에 `curve`를 쓰는데 frontend는 `chart`를 기대.
2. qa가 실행응답↔노트북 렌더 검증 중 불일치 발견.
3. 양쪽에 `파일:라인 + 수정법` 통지 → tech-lead 계약(`shared-types.md`)을 단일 진실로 정정 → 양쪽 수정.
4. qa 재검증 통과. 보고서에 "경계면 1건 수정" 기록.

## 후속 작업

description의 후속 키워드(수정·재실행·업데이트·보완·부분 재구현·버그 수정)로 트리거된다. Phase 0에서 `_workspace/` 존재를 보고 부분 재실행/새 실행을 분기하므로, 첫 구현 후에도 같은 스킬로 계속 발전시킨다.
