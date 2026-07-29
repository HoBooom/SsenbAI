---
name: ssenbai-content
description: "SsenbAI 학습 콘텐츠 저작·운영 에이전트 팀 오케스트레이터. [MVP] 레슨/코스를 블록 배치형 빈칸 채우기 셀 + 정적 기대출력(static_output)으로 저작·검증해 사람 검수-준비 상태로 산출한다. 골든 출력 생성·검증은 [향후 고도화 — AI 컴파일러]. 레슨 추가·작성, 콘텐츠 업데이트, 커리큘럼 확장, 난이도 보완, 최신 논문/뉴스 반영 요청 시 반드시 이 스킬을 사용. 후속 작업: 콘텐츠 수정, 부분 재저작, 레슨 업데이트, 다시 저작, 검수 반려분 보완처럼 **내용을 더 쓰거나 고쳐 쓰는** 작업에도 이 스킬을 사용. 단 이미 검수를 통과한 레슨을 **분량 압축·접기 도입·구조 개선**으로 끌어올리는 것은 ssenbai-refine을 사용한다. (콘텐츠 관리 시스템·CMS·API를 코드로 구현하는 것은 ssenbai-dev를 사용)"
---

# SsenbAI Content Orchestrator

[MVP] 학습 콘텐츠를 **저작(블록 배치형 셀 + static_output) → 구조·블록 정합 검증 → 사전 검수**로 처리해 사람 검수-준비 상태로 산출하는 에이전트 팀을 조율한다. `content-pipeline` 표준의 [MVP] 게이트를 에이전트 팀으로 수행한다(발행은 사람 검수 승인 후 시스템이 처리). 골든 생성·자동 정합성 게이트는 **[향후 고도화 — AI 컴파일러]**.

> 시스템(CMS·상태머신 API·CI/CD)을 **코드로 구현**하는 것은 `ssenbai-dev`다. 이 스킬은 실제 **콘텐츠를 채우는** 일을 한다.
> 콘텐츠 데이터 형식 정본은 `docs/content-schema.md`(§4 블록 배치형 셀). 실습 = 블록 배치형 빈칸 채우기(Parsons), 검증 = 결정론 슬롯 매칭(LLM·골든 0).

## 실행 모드: 에이전트 팀 (생성-검증 패턴)

[MVP] `curriculum-author`(블록 배치형 저작) ↔ `content-reviewer`(블록 정합·졸업 가능성·static_output 품질 사전 심사)가 SendMessage로 실시간 피드백 루프를 이룬다. `ai-compiler-engineer`(골든 생성)는 **[향후 고도화 — AI 컴파일러]** 단계에서만 팀에 합류한다.

## 에이전트 구성

| 팀원 | 타입 | 역할 | 스킬 |
|------|------|------|------|
| `curriculum-author` | 커스텀 | [MVP] 레슨 저작(개념 본문: 전 트랙 단일 `body.flow` [시각→설명] 블록 — easy/master 이중깊이 폐지 2026-07-12, math는 자체완결 HTML 시각자료(SVG/CSS/JS·MathML·mathcheck 통과) + 블록 배치형 셀: full_solution·slots·block_split·distractors(medium만)·static_output·reveal_on_complete·필요시 에러셀·난이도 3변형) | curriculum-authoring(+math는 references/math-track.md) |
| `content-reviewer` | 커스텀 | [MVP] 블록 정합·졸업 가능성·static_output 품질 + 교육 사전 심사 | content-pipeline, curriculum-authoring |
| `ai-compiler-engineer` | 커스텀 | **[향후 고도화]** 골든 출력 생성(난이도·프레임워크·seed별, 결정론) — MVP 미사용 | ai-compiler-engine |

모든 팀원은 `model: "opus"`로 생성한다. [MVP] 검증은 결정론 슬롯 매칭이라 골든·LLM이 없다. [향후 고도화] 골든 생성은 기존 `ai-compiler-engine`을 재사용한다(중복 구현 금지).

## 워크플로우

### Phase 0: 컨텍스트 확인 (후속 작업 지원)
1. `_workspace/content/` 존재 여부 확인.
2. 실행 모드 결정:
   - **미존재** → 초기 저작. Phase 1로.
   - **존재 + 부분 수정/보완/반려분 처리** → 부분 재저작. 해당 레슨/난이도/셀만 수정(전면 재작성 금지 — 변경분만).
   - **존재 + 새 주제** → 새 저작. 기존 산출물 보존하고 새 레슨 디렉토리 추가.
3. 부분 재저작 시: 이전 저작물·검수 노트 경로를 팀원 프롬프트에 포함해 변경분만 반영하도록 지시.

### Phase 1: 저작 범위 분석 및 준비
1. 요청에서 **주제·트랙·레벨·난이도 범위**를 식별한다(명세 §5 커리큘럼 정렬). 모호하면 사용자에게 확인.
2. `_workspace/content/` 준비. `_workspace/content/00_input/`에 요청 기록.

### Phase 2: 팀 구성
1. 팀 생성:
   ```
   TeamCreate(team_name: "ssenbai-content", members: [   // [MVP] 2인 팀
     { name: "curriculum-author", agent_type: "curriculum-author", model: "opus",
       prompt: "curriculum-authoring 스킬로 요청 주제의 레슨을 저작하라. 개념 본문(전 트랙 단일 body.flow [시각→설명] 블록 — easy/master 폐지 2026-07-12, math는 자체완결 HTML 시각자료·references/math-track.md 필독, 2D는 `visualizations/{viz_id}.html` 한 파일로 저작하고 숫자가 나오면 `python3 tools/viz/mathcheck.py` exit 0) + 블록 배치형 셀(구현 배열 — 과목별 실무 스택+원리 셀, content-schema §4.0. full_solution·slots·block_split·distractors(medium만)·static_output(+image·is_illustrative)·reveal_on_complete·필요시 에러셀, practice 3변형·scratch 2변형). **저작 전 해당 과목 가이드(curriculum-authoring references/subjects/) 필독.** 초안 완성 시 content-reviewer에 검수 요청." },
     { name: "content-reviewer", agent_type: "content-reviewer", model: "opus",
       prompt: "content-pipeline [MVP] 게이트로 블록 정합(full_solution↔block_split, distractors medium만, static_output 존재, 2축 난이도 규칙)·졸업 가능성·교육 품질을 사전 심사하라. 결함은 author에 구체적 반려, 통과분은 사람 검수-준비로 보고." }
   ])
   // [향후 고도화 — AI 컴파일러] 골든 생성 단계 착수 시 `ai-compiler-engineer`(ai-compiler-engine 스킬)를 팀에 추가해 난이도·프레임워크·seed별 골든을 생성·검증한다.
   ```
2. 작업 등록(TaskCreate), 의존성 명시:
   - `[author]` 레슨 저작(개념 본문 = 단일 body.flow(+math는 자체완결 HTML viz) + 블록 배치형 셀 3변형 + 레슨 퀴즈(assessment.v1, 해당 시)). 시각자료는 `.html` 한 파일이 곧 소스이자 산출물이며(별도 렌더 단계 없음), 파이프라인은 자체완결성·토큰·수학 교차검증(`mathcheck`)을 자동 검사한다.
   - `[reviewer]` 블록 정합·졸업 가능성·교육 사전 심사 (depends_on: 저작)
   - [향후 고도화] `[ai-compiler]` 골든 생성 (depends_on: 저작)

### Phase 3: 저작 → 정합 검증 → 사전 심사 (자체 조율)
**실행 방식:** 팀원 자체 조율, 생성-검증 루프.

`content-pipeline` [MVP] 게이트를 팀으로 수행:
1. **저작**: author가 레슨을 `_workspace/content/{track}/{slug}/`에 블록 배치형으로 저작(full_solution·slots·block_split·distractors(medium만)·static_output).
2. **구조·블록 정합 검증**: reviewer가 스키마+블록 정합(full_solution↔block_split, distractors medium만, static_output 존재, 2축 난이도 규칙, 졸업 가능성)을 확인. 실패는 즉시 author에 반려(검수 큐로 안 올림).
3. **사전 심사**: reviewer가 교육 품질(오개념·난이도 적정성·개념↔실습 정합·distractor 변별력·에러셀 가치·static_output 현실성)을 심사하고 검수 노트 작성.
4. **[향후 고도화 — AI 컴파일러]** 골든 생성·자동 정합성(불가능 shape·지표 범위·loss 단조·param)은 게이트 페이즈에서 ai-compiler가 수행.

**팀원 간 통신 규칙:**
- author → reviewer: 저작 완료 검수 요청(난이도 변형·블록 분할 의도 명시).
- reviewer → author: 블록 정합/교육 결함을 `셀/난이도:항목 + 수정 방향`으로 반려.
- 막힌 사안·범위 판단은 리더에게 보고.
- [향후 고도화] author ↔ ai-compiler: 골든 생성 요청/반려(비현실 기대값 등).

**산출물 저장:**
| 팀원 | 출력 경로 |
|------|----------|
| curriculum-author | `_workspace/content/{track}/{slug}/`(개념·노트북(블록 배치형)·static_output·메타·notes) |
| content-reviewer | `_workspace/content/qa/review-{lesson}.md` |
| [향후] ai-compiler-engineer | `_workspace/content/{track}/{slug}/golden/`(난이도·프레임워크별 골든) |

**리더 모니터링:** 팀원 유휴 알림 시 다음 작업 할당. 반려-재작업 루프는 최대 2~3회로 제한(무한 루프 방지).

### Phase 4: 검수-준비 산출 및 마무리
1. 모든 레슨이 블록 정합 검증 통과 + 사전 심사 완료인지 확인(TaskGet).
2. **검수-준비 산출물**을 정리: 레슨별 콘텐츠 + static_output + 검수 노트. 사람 검수 큐(`review_tasks`)에 등록할 형태로 요약.
3. 사용자에게 보고: 저작 범위, 정합 검증 결과, **사람 검수 필요 항목**(NFR 100% 사람 검수 — 발행 전 사람 승인 필수임을 명확히 안내). 발행은 사람 승인 후 `content-pipeline`/시스템이 처리.

### Phase 5: 정리
1. 팀원 종료(SendMessage) 후 팀 정리(TeamDelete).
2. `_workspace/content/` 보존(검수·재저작 추적용).
3. 피드백 요청: "저작 품질·난이도 설계·검수 기준에서 바꾸고 싶은 점이 있나요?"(하네스 진화 입력).

## 데이터 흐름

```
[리더] → TeamCreate ([MVP] 2인)
  curriculum-author ──블록 배치형 저작──▶ _workspace/content/{track}/{slug}/
        │  검수 요청                          │
        ▼  블록 정합 + 졸업 가능성 + 교육 심사  │
  content-reviewer ──검수 노트──▶ review-{lesson}.md
        │ (반려는 author로 SendMessage)
        ▼
  [리더: 검수-준비 산출 + 사람 검수 큐 안내]

  [향후 고도화 — AI 컴파일러] ai-compiler-engineer ──골든(난이도·프레임워크별)──▶ {slug}/golden/
```

## 에러 핸들링

| 상황 | 전략 |
|------|------|
| 블록 정합 실패(full_solution↔block_split 불일치 등) | reviewer가 즉시 반려 → author 수정 → 재검증(최대 2~3회) |
| distractor 오배치(easy/hard에 존재, medium 2N 위반 등) | reviewer 반려 → medium만 두도록·정답 N개당 오답 N개로 수정 |
| 비현실 static_output | reviewer가 author에 반려, 기대값 조정(데이터셋 현실 상한) |
| 교육적 판단 모호 | 삭제하지 않고 "사람 판단 필요"로 검수 큐에 플래그 |
| 팀원 실패/중지 | 리더 감지 → 상태 확인 → 재시작 또는 작업 재할당 |
| [향후 고도화] 골든 비결정성·비현실 기대값 | ai-compiler가 normalize/seed 점검·기대값 조정 |

## 테스트 시나리오

**정상 흐름 (레슨 1개 저작, [MVP]):**
1. 사용자: "CIFAR-10 CNN 분류 레슨 추가해줘".
2. Phase 1: 범위 = CV/L3, 블록 배치형 3변형(easy/medium/hard).
3. Phase 2~3: author가 개념 본문(단일 body.flow, math=+자체완결 HTML viz) + 블록 배치형 셀(full_solution·slots·block_split·distractors(medium만)·static_output) 저작 → reviewer가 블록 정합·졸업 가능성·static_output 현실성(정확도 ~80%대) 확인 + 교육 심사.
4. Phase 4: 검수-준비 산출 + "사람 검수 필요" 안내.
5. 예상 결과: `_workspace/content/cv/image-classifier-cnn/` + static_output + 검수 노트, 발행은 사람 승인 대기.

**에러 흐름 (블록 정합 반려):**
1. medium 셀에 distractor가 없거나 full_solution↔block_split 불일치.
2. reviewer가 블록 정합 단언 실패 검출 → author에 반려.
3. 블록 분할·distractor 수정 후 재검증 통과.
4. 보고서에 "블록 정합 1건 반려·수정" 기록.

## 후속 작업
description의 후속 키워드(콘텐츠 업데이트·난이도 보완·논문 반영·부분 재저작·검수 반려분 보완)로 트리거된다. Phase 0에서 `_workspace/content/` 존재를 보고 부분 재저작/새 저작을 분기한다. (골든 재생성은 [향후 고도화 — AI 컴파일러] 단계 키워드.)
