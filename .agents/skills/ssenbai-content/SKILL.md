---
name: ssenbai-content
description: "SsenbAI 학습 콘텐츠 저작·운영 에이전트 팀 오케스트레이터. 레슨/코스를 저작하고 골든 출력을 생성·검증해 사람 검수-준비 상태로 산출한다. 레슨 추가·작성, 콘텐츠 업데이트, 커리큘럼 확장, 난이도 보완, 골든 출력 재생성, 최신 논문/뉴스 반영 요청 시 반드시 이 스킬을 사용. 후속 작업: 콘텐츠 수정, 부분 재저작, 레슨 업데이트, 다시 저작, 검수 반려분 보완, 이전 콘텐츠 개선 시에도 이 스킬을 사용. (콘텐츠 관리 시스템·CMS·API를 코드로 구현하는 것은 ssenbai-dev를 사용)"
---

# SsenbAI Content Orchestrator

학습 콘텐츠를 **저작 → 골든 생성 → 자동 정합성 게이트 → 사전 검수**로 처리해 사람 검수-준비 상태로 산출하는 에이전트 팀을 조율한다. `content-pipeline` 표준의 단계 1~5를 에이전트 팀으로 수행한다(단계 6 발행은 사람 검수 승인 후 시스템이 처리).

> 시스템(CMS·상태머신 API·CI/CD)을 **코드로 구현**하는 것은 `ssenbai-dev`다. 이 스킬은 실제 **콘텐츠를 채우는** 일을 한다.

## 실행 모드: 에이전트 팀 (생성-검증 패턴)

`curriculum-author`(저작) ↔ `ai-compiler-engineer`(골든 생성, 기존 엔진 재사용) ↔ `content-reviewer`(자동 게이트 확인 + 교육 사전 심사)가 SendMessage로 실시간 피드백 루프를 이룬다.

## 에이전트 구성

| 팀원 | 타입 | 역할 | 스킬 |
|------|------|------|------|
| `curriculum-author` | 커스텀 | 레슨 저작(개념+셀·classification·난이도 3종·에러셀) | curriculum-authoring |
| `ai-compiler-engineer` | 커스텀 | 골든 출력 생성(난이도별·seed별, 결정론) | ai-compiler-engine |
| `content-reviewer` | 커스텀 | 자동 게이트 확인 + 교육 품질 사전 심사 | content-pipeline, curriculum-authoring |

모든 팀원은 `model: "opus"`로 생성한다. 골든 생성은 기존 `ai-compiler-engine`을 재사용한다(중복 구현 금지).

## 워크플로우

### Phase 0: 컨텍스트 확인 (후속 작업 지원)
1. `_workspace/content/` 존재 여부 확인.
2. 실행 모드 결정:
   - **미존재** → 초기 저작. Phase 1로.
   - **존재 + 부분 수정/보완/반려분 처리** → 부분 재저작. 해당 레슨/난이도/셀만 수정(전면 재작성 금지 — 골든 재생성 비용 절감).
   - **존재 + 새 주제** → 새 저작. 기존 산출물 보존하고 새 레슨 디렉토리 추가.
3. 부분 재저작 시: 이전 저작물·검수 노트 경로를 팀원 프롬프트에 포함해 변경분만 반영하도록 지시.

### Phase 1: 저작 범위 분석 및 준비
1. 요청에서 **주제·트랙·레벨·난이도 범위**를 식별한다(명세 §5 커리큘럼 정렬). 모호하면 사용자에게 확인.
2. `_workspace/content/` 준비. `_workspace/content/00_input/`에 요청 기록.

### Phase 2: 팀 구성
1. 팀 생성:
   ```
   TeamCreate(team_name: "ssenbai-content", members: [
     { name: "curriculum-author", agent_type: "curriculum-author", model: "opus",
       prompt: "curriculum-authoring 스킬로 요청 주제의 레슨을 저작하라. 개념+셀·classification·난이도 3종·필요시 에러셀. 초안 완성 시 ai-compiler-engineer에 골든 생성 요청." },
     { name: "ai-compiler-engineer", agent_type: "ai-compiler-engineer", model: "opus",
       prompt: "ai-compiler-engine 스킬로 저작된 셀의 골든 출력을 난이도별·고정seed로 생성하라. 결정론·보정 통과 출력만. 비현실 기대값이면 author에 반려." },
     { name: "content-reviewer", agent_type: "content-reviewer", model: "opus",
       prompt: "content-pipeline 게이트로 골든의 자동 정합성을 확인하고 교육 품질을 사전 심사하라. 결함은 해당 팀원에 구체적 반려, 통과분은 사람 검수-준비로 보고." }
   ])
   ```
2. 작업 등록(TaskCreate), 의존성 명시:
   - `[author]` 레슨 저작(개념+셀·난이도 3종)
   - `[ai-compiler]` 골든 생성 (depends_on: 저작)
   - `[reviewer]` 자동 게이트 확인 + 교육 사전 심사 (depends_on: 골든 생성)

### Phase 3: 저작 → 골든 생성 → 검증 (자체 조율)
**실행 방식:** 팀원 자체 조율, 생성-검증 루프.

`content-pipeline` 단계 1~5를 팀으로 수행:
1. **저작(단계1)**: author가 레슨을 `_workspace/content/{lesson}/`에 저작.
2. **검증·골든생성(단계2~3)**: ai-compiler가 구조 검증 통과분에 대해 난이도별 골든을 생성. 비결정성·비현실 기대값은 author에 반려.
3. **자동 정합성(단계4)**: reviewer가 정합성 단언(불가능 shape·지표 범위·loss 단조·param) 통과를 확인. 실패는 즉시 반려(검수 큐로 안 올림).
4. **사전 심사(단계5 전처리)**: reviewer가 교육 품질(오개념·난이도·정합·에러셀 가치)을 심사하고 검수 노트 작성.

**팀원 간 통신 규칙:**
- author → ai-compiler: 골든 생성 요청(난이도·기대 동작 명시).
- ai-compiler → author: 골든 생성 불가(비현실 기대값 등) 반려.
- reviewer → author/ai-compiler: 교육 결함/자동 게이트 실패를 `셀/난이도:항목 + 수정 방향`으로 반려.
- 막힌 사안·범위 판단은 리더에게 보고.

**산출물 저장:**
| 팀원 | 출력 경로 |
|------|----------|
| curriculum-author | `_workspace/content/{lesson}/`(개념·노트북·메타·notes) |
| ai-compiler-engineer | `_workspace/content/{lesson}/golden/`(난이도별 골든 + auto_check_result) |
| content-reviewer | `_workspace/content/qa/review-{lesson}.md` |

**리더 모니터링:** 팀원 유휴 알림 시 다음 작업 할당. 반려-재작업 루프는 최대 2~3회로 제한(무한 루프 방지).

### Phase 4: 검수-준비 산출 및 마무리
1. 모든 레슨이 자동 게이트 통과 + 사전 심사 완료인지 확인(TaskGet).
2. **검수-준비 산출물**을 정리: 레슨별 콘텐츠 + 골든 + 검수 노트. 사람 검수 큐(`review_tasks`)에 등록할 형태로 요약.
3. 사용자에게 보고: 저작 범위, 자동 게이트 결과, **사람 검수 필요 항목**(NFR 100% 사람 검수 — 발행 전 사람 승인 필수임을 명확히 안내). 발행(단계6)은 사람 승인 후 `content-pipeline`/시스템이 처리.

### Phase 5: 정리
1. 팀원 종료(SendMessage) 후 팀 정리(TeamDelete).
2. `_workspace/content/` 보존(검수·재저작 추적용).
3. 피드백 요청: "저작 품질·난이도 설계·검수 기준에서 바꾸고 싶은 점이 있나요?"(하네스 진화 입력).

## 데이터 흐름

```
[리더] → TeamCreate
  curriculum-author ──저작──▶ _workspace/content/{lesson}/
        │  골든 요청                        │
        ▼                                   │
  ai-compiler-engineer ──골든(난이도별)──▶ {lesson}/golden/
        │                                   │
        ▼  자동 게이트 + 교육 심사            │
  content-reviewer ──검수 노트──▶ review-{lesson}.md
        │ (반려는 author/ai-compiler로 SendMessage)
        ▼
  [리더: 검수-준비 산출 + 사람 검수 큐 안내]
```

## 에러 핸들링

| 상황 | 전략 |
|------|------|
| 자동 게이트 실패(불가능 shape 등) | reviewer가 즉시 반려 → author/ai-compiler 수정 → 재검증(최대 2~3회) |
| 골든 비결정성(재생성 시 불일치) | 빌드 실패 처리, normalize/seed 점검을 ai-compiler에 요청 |
| 비현실 기대값 | ai-compiler가 author에 반려, 코드/기대값 조정 |
| 교육적 판단 모호 | 삭제하지 않고 "사람 판단 필요"로 검수 큐에 플래그 |
| 팀원 실패/중지 | 리더 감지 → 상태 확인 → 재시작 또는 작업 재할당 |

## 테스트 시나리오

**정상 흐름 (레슨 1개 저작):**
1. 사용자: "CIFAR-10 AlexNet 분류 레슨 추가해줘".
2. Phase 1: 범위 = CV/Researcher/L2, 난이도 3종.
3. Phase 2~3: author가 개념+셀(데이터로딩 REAL, 학습 SIMULATE, summary DETERMINISTIC) 저작 → ai-compiler가 난이도별 골든 생성(정확도 ~80%대 현실값) → reviewer가 자동 게이트 통과 확인 + 교육 심사.
4. Phase 4: 검수-준비 산출 + "사람 검수 필요" 안내.
5. 예상 결과: `_workspace/content/cifar10-alexnet/` + 골든 + 검수 노트, 발행은 사람 승인 대기.

**에러 흐름 (자동 게이트 반려):**
1. 학습 셀 골든의 정확도가 98%로 비현실(AlexNet/CIFAR-10 상한 초과).
2. reviewer가 단계4 지표 상한 단언 실패 검출 → ai-compiler/author에 반려.
3. 기대값·보정 조정 후 재생성 → 재검증 통과.
4. 보고서에 "자동 게이트 1건 반려·수정" 기록.

## 후속 작업
description의 후속 키워드(콘텐츠 업데이트·난이도 보완·골든 재생성·논문 반영·부분 재저작·검수 반려분 보완)로 트리거된다. Phase 0에서 `_workspace/content/` 존재를 보고 부분 재저작/새 저작을 분기한다.
