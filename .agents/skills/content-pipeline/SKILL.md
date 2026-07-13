---
name: content-pipeline
description: "SsenbAI 학습 콘텐츠 CI/CD 파이프라인 표준 — 콘텐츠 라이프사이클 상태머신(draft→in_review→approved→published), [MVP] 품질 게이트(스키마+블록 정합 검증 → 사람 검수 → 발행), content_version 버전관리, 하이브리드 저장(CMS UI + git content-as-code), 검수 큐·RBAC. 골든 생성·자동 정합성·캐시 무효화는 [향후 고도화 — AI 컴파일러]. 콘텐츠 상태머신·발행·검수 큐·콘텐츠 CI/CD·content_version 작업 시 반드시 이 스킬을 사용. backend·frontend·content 팀 공유."
---

# Content Pipeline — 학습 콘텐츠 CI/CD 표준

SsenbAI 콘텐츠는 일반 CMS와 다르다. [MVP] 코드 셀은 **블록 배치형 빈칸 채우기**이고 출력은 저작 시 확정한 **정적 기대출력(`static_output`)**이다. 검증은 결정론 슬롯 매칭이므로 LLM·골든·캐시가 불필요하다 — *스키마+블록 정합 자동 검증 + 사람 100% 검수*(NFR §15)를 통과해야 발행된다. 즉 콘텐츠의 "빌드+테스트+배포"가 곧 **검증(스키마+블록 정합) → 사람 검수 → 버전 증분(content_version++) + 재배포**다.

> 핵심 원칙: **자동 게이트가 콘텐츠의 테스트 스위트다.** 스키마·블록 정합(full_solution↔block_split, distractors medium만, static_output 존재, 2축 규칙)이 깨진 콘텐츠는 사람 검수 큐에 도달하기 전에 차단한다. 사람은 교육적 판단에 집중하고, 정합성은 기계가 보증한다.

> **[향후 고도화 — AI 컴파일러]**: LLM GPU 시뮬레이션은 로드맵 최후방 게이트 페이즈다(MVP 제외, 리텐션 ≥ 기준 시 착수). 그 단계에서만 골든 생성·수학적 정합성 자동 검증·캐시 무효화가 파이프라인에 합류한다. 아래 골든 관련 단계·단언은 [향후 고도화]로 재라벨한다(내용 보존).

## 1. 콘텐츠 라이프사이클 상태머신

```
draft ──submit──▶ in_review ──approve──▶ approved ──publish──▶ published
  ▲                   │                                            │
  └──changes_requested─┘                                           │
  └───────────────────── new version (content_version++) ◀─────────┘
```

| 상태 | 의미 | 가시성 |
|------|------|--------|
| `draft` | 저작 중 | author만 |
| `in_review` | 자동 게이트 통과, 검수 큐 대기 | author·reviewer |
| `approved` | 사람 검수 승인, 발행 대기 | author·reviewer·publisher |
| `published` | 학습자 노출 | 전체 |

상태 전이는 명시적 전이 맵으로 관리한다 — 무단 전이·죽은 전이를 QA(`integration-qa`)가 검증한다. 전이 코드는 모두 전이 맵에 정의돼야 한다.

**[2026-07-13]** 진단 문항 뱅크(`_workspace/content/assessments/*.json`, assessment.v1)도 동일 상태머신을 적용한다 — 진단 API 서빙(출제)은 `published` 문항 전용이며, 개발 편의용 `DIAG_INCLUDE_IN_REVIEW` 플래그로만 in_review 포함 가능.

## 2. 품질 게이트 (CI/CD)

**[MVP] 파이프라인**(골든 생성·자동 정합성 단계 없음 — 검증은 결정론 슬롯 매칭):

```
1. Author        CMS UI(DB draft) 또는 git PR(markdown + notebook JSON)
2. Validate(CI)  스키마 검증 · AST 파싱 · 블록 정합(full_solution↔block_split) · distractors medium만 · static_output+reveal_on_complete 존재 · 2축 난이도 규칙(easy/hard 오답 없음·medium 2N) · 졸업 가능성(full_solution+slots+block_split 항상) · 필수 프레임워크(numpy·pytorch) 완전성 — tensorflow 선택(2026-07-12 MVP 기본 탭 제외) · 개념 본문 완전성(전 트랙 단일 `body` — flow 또는 레거시 body_md; depth.easy/master는 2026-07-12 폐지·신규 반려) · math flow 형식·flow-레거시 배타(§3.2) · frames 형식·GIF 금지(§6.1) · 섹션 정리 카드·예시 코드 형식(§3.1 — 레거시 한정) · viz 샌드박스·외부 네트워크 금지 · 모델 레슨 응용/아키텍처 정합 · **문항 단언 17~19**(assessment.v1 — 형식·정답 유일성·오답 해설 완결·태그/바인딩 정합, 2026-07-12 신설)
3. Human Review   검수 큐(review_tasks). NFR: 표준 콘텐츠 100% 사람 승인. content-reviewer 사전 심사(블록 정합·졸업 가능성·static_output 품질)
4. Publish(CD)    status→published · content_version++ · 콘텐츠 재배포 · staging→prod
5. Observe        빌드 상태 · 검수 백로그 · 리텐션(D1/D7·난이도 진행 깊이)
```

단계 2는 자동(머지/제출 시 트리거)이며, 실패하면 검수 큐로 올리지 않고 저작자에게 반려한다. 게이트별 단언 상세는 → **[references/quality-gates.md](references/quality-gates.md)**.

**[향후 고도화 — AI 컴파일러]**: LLM 시뮬레이션 단계가 착수되면 단계 2와 사람 검수 사이에 **Golden-Gen**(ai-compiler 엔진으로 프레임워크별·난이도별·seed별 골든 생성, 결정론 재현)과 **Auto-Verify**(불가능 shape 없음·지표 [0,1]+현실상한·loss 단조·param 일치)가 삽입된다. 골든 생성은 **기존 `ai-compiler-engine` 스킬/엔진을 그대로 호출**하며 보정 공식·캐시 키를 중복 구현하지 않는다. 관측에 골든 커버리지·실행당 LLM 원가(`llm_usage_logs`)가 추가된다.

## 3. 하이브리드 저장 (CMS UI + git)

두 진입점이 **단일 파이프라인**으로 수렴한다:
- **CMS UI 저작**: DB에 draft 기록 → 제출 시 content-as-code 레포로 직렬화(markdown+notebook JSON) → 파이프라인 트리거. 비개발 저작자 친화.
- **git PR 저작**: 레포에 직접 PR → GitHub Actions가 동일 게이트 실행. 엔지니어·버전관리 친화.

`content_version`은 git SHA 또는 DB 버전 시퀀스에서 도출하여 양 진입점이 일관된 버전을 갖게 한다. git 직렬화로 모든 변경에 감사 추적·diff·롤백을 확보한다. GitHub Actions 워크플로우 템플릿은 → **[assets/content-ci.yml](assets/content-ci.yml)**.

## 4. 데이터 모델 (콘텐츠 라이프사이클)

`system-architecture` 스킬의 DB 표준과 정합. 핵심:

- `courses`/`lessons`/`cells`: `status`, `content_version`(int), `created_by`, `updated_at`. [MVP] 셀 변형은 `full_solution`/`slots`/`block_split`/`distractors`(medium만)/`static_output`/`reveal_on_complete`를 보유.
- `content_versions` (이력/롤백/감사): `content_id, content_type, version, git_sha, author_id, summary, committed_at, snapshot_ref`.
- `review_tasks` (검수 큐): `content_id, version, status(pending/approved/rejected/changes_requested), reviewer_id, auto_check_result(jsonb), notes, created_at`.
- **[향후 고도화 — AI 컴파일러]** `golden_outputs`: `cache_key, status, content_version, difficulty(easy/medium/hard), framework(numpy/pytorch — tensorflow는 선택, 2026-07-12 기본 탭 제외), seed, source, content, reviewed_at, reviewer_id`. 난이도별·프레임워크별·버전별 독립 저장. **MVP는 미사용**(출력=`static_output`).

**[향후 고도화 — AI 컴파일러]** 캐시 키 = `hash(normalize(code) + vks_digest + seed + difficulty + framework + content_version)` — `golden_outputs`의 컬럼과 1:1 정합해야 조회가 성립한다. **[MVP] 블록 검증은 결정론(슬롯 매칭)이라 캐시/골든이 불필요하다.** 스키마 정본은 [docs/content-schema.md](../../../docs/content-schema.md).

## 5. 버전관리 (+ [향후] 캐시 무효화)

- **[MVP]** 발행 시 `content_version++` → 콘텐츠 재배포(셀 `full_solution`/`block_split`/`static_output` 갱신). 검증이 결정론 슬롯 매칭이라 골든/캐시 무효화는 불필요하다.
- **[MVP]** 롤백: `content_versions`에서 이전 버전을 다시 `published`로 승격(콘텐츠 스냅샷 교체).
- **[향후 고도화 — AI 컴파일러]** LLM 시뮬레이션 도입 시: 발행 → `content_version++` → 캐시 키 변경 → 구 `golden_outputs` orphan. 단계 Golden-Gen에서 생성한 새 골든을 발행과 함께 캐시에 즉시 워밍해 NFR(캐시 히트 <300ms)을 유지(첫 학습자도 LLM 호출 0). 구 골든은 롤백용 보존 후 GC, 하드 삭제 금지. 롤백 시 해당 골든을 재워밍.

## 6. CRUD 규칙

- **Create/Update**: CMS API 또는 git PR. 항상 `draft`에서 시작, 파이프라인을 거쳐 `published`.
- **Read(학습자)**: 조회/실행 API는 `status='published'` + 현재 `content_version`만 노출. 미발행은 author/reviewer/publisher 역할에게만.
- **Delete**: 소프트 삭제(`deleted_at`) + 이력 보존. 발행된 콘텐츠 삭제는 학습자 진도 영향이 있으므로 deprecation 플래그 우선 검토.

## 7. 권한 (RBAC, 내부팀)

명세 §11 역할 매트릭스를 확장한다: `author`(작성·제출) / `reviewer`(승인·반려) / `publisher`(발행). 동일인 자기 검수 차단을 옵션으로 둔다(품질 안전장치). 교수자 저작은 Phase 3 후속이며 그때 검수 게이트를 강화한다.

## 8. 관측 (단계 7)

**[MVP]** 콘텐츠 빌드 상태·검수 백로그(`review_tasks` pending 수)·리텐션(D1/D7 달력 재방문·난이도 진행 깊이)을 관리 대시보드에 노출한다. MVP는 런타임 LLM 원가가 0이다(출력=`static_output`). **[향후 고도화 — AI 컴파일러]** 골든 커버리지(발행 콘텐츠 중 골든 보유 비율)·콘텐츠별 실행당 LLM 원가(명세 §9 LLM 비용 모니터링)가 추가된다 — 골든 커버리지가 100%에 가까울수록 런타임 LLM 원가가 0에 수렴한다(단위 경제).

## 경계면 주의 (QA 검증 대상)

- 상태 전이: 모든 `status` 업데이트가 전이 맵에 정의됐는지, 중간→최종 전이 누락 없는지.
- [MVP] 조회/검증 경로가 `status='published'` + 현재 `content_version`을 정확히 적용하는지(미발행 노출 사고 방지). 블록 검증 응답이 `static_output`을 `reveal_on_complete` 규칙대로 반환하는지.
- [향후 고도화 — AI 컴파일러] 실행 엔진의 골든 조회 필터·캐시 키 구성요소와 `golden_outputs` 컬럼의 1:1 정합(불일치 시 영구 캐시 미스).
