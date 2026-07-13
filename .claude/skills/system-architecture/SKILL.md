---
name: system-architecture
description: "SsenbAI 플랫폼의 시스템 아키텍처·API 계약·DB 스키마·공유 타입 표준. 모듈러 모놀리식 + 실행 엔진 격리 구조, contract-first 인터페이스, PostgreSQL 핵심 엔터티, 비용 귀속 태깅을 정의. 아키텍처 설계·API 계약 확정·DB 스키마·서비스 경계·타입 표준 작업 시 반드시 이 스킬을 사용. tech-lead 전용."
---

# System Architecture — SsenbAI 계약 표준

SsenbAI는 명세서 §1의 **모듈러 모놀리식 → 점진적 분리** 원칙을 따른다. 이 스킬은 tech-lead가 팀의 단일 진실 원천이 되는 계약을 생성하는 표준을 정의한다.

## 1. 서비스 경계 (반드시 분리)

```
API Gateway(BFF: AuthN/Z·rate limit·라우팅·과금태깅)
  ├─ Core API           : 코스/유저/결제/진도/반/채점 (backend-engineer)
  ├─ Execution Engine   : [MVP] 블록 검증 엔진(슬롯 매칭·결정론·static_output 반환) / [향후 고도화] AI 컴파일러·셀 분류·샌드박스 (ai-compiler-engineer)
  └─ AI Service Layer   : Paper Analyzer / News Agent / Perf Predictor
Infra: PostgreSQL · Redis · [향후 고도화] Sandbox Kernels · VectorDB(pgvector) · S3 · LLM Provider(티어링)
```

**격리 이유**: [MVP] 블록 검증 엔진은 경량·결정론(LLM·샌드박스 없음)이나 실행 경계는 분리해 둔다. [향후 고도화 — AI 컴파일러] LLM·샌드박스 실행 엔진은 보안·비용·확장성 때문에 Core API와 반드시 분리하며 독립 오토스케일 풀로 운영(명세 §14). Core API는 실행 엔진을 HTTP/큐 경계로만 호출한다 — 임의 코드 실행 경로를 Core에 두지 않는다.

**기술 스택 확정**(명세 §2, 열린질문 §17): Backend = **Python FastAPI**(ML/LLM SDK 친화), 실행 엔진 = FastAPI + Celery/RQ 워커, Frontend = Next.js/TS, DB = PostgreSQL, 캐시/큐 = Redis, Vector = pgvector, 오브젝트 = S3 호환.

## 2. Contract-First 원칙

엔지니어들이 병렬로 일하려면 경계면이 먼저 고정되어야 한다. 구현보다 인터페이스를 먼저 확정하고, `_workspace/contracts/`에 저장한다. 계약 산출물 4종:

| 파일 | 내용 |
|------|------|
| `architecture.md` | 컴포넌트 구성, 서비스 경계, 셀 실행 데이터 흐름(명세 §1.3) |
| `api-spec.md` | 엔드포인트별 요청/응답 스키마 (아래 §3) |
| `db-schema.sql` | 핵심 테이블 정의 (아래 §4) |
| `shared-types.md` | VKS·Cell·Notebook·실행응답 타입 (FE/BE/엔진 공용) |

## 3. API 계약 표준

REST 기준, 실시간은 WSS 병행, 인증은 Bearer 토큰(명세 §10). 대표 엔드포인트:

```
POST /auth/login · /auth/refresh
GET  /tracks · /courses/{id} · /lessons/{id}
POST /notebooks/{id}/cells/{cid}/verify     # [MVP] 블록 배치 검증(슬롯 매칭) → 결과 + static_output (동기)
POST /notebooks/{id}/cells/{cid}/execute    # [향후 고도화] 셀 실행(컴파일러 라우팅)
WSS  /ws/exec/{run_id}                       # [향후 고도화] 실행 로그 스트리밍
GET/PUT /me/progress
POST /architectures/predict                 # 블록 빌더 성능 예측
POST /analysis/competition                  # 과제·대회 분석 + 논문 5편
GET  /news
POST /classes · /classes/{id}/assignments   # 반·과제(교수자)
POST /billing/subscribe · /billing/webhook
GET  /admin/llm-usage                       # 비용·캐시 지표
```

**응답 계약 규칙 (경계면 버그 예방 — QA의 주요 검사 대상):**
- 케이스 컨벤션을 **하나로 고정**한다. API 응답은 camelCase 또는 snake_case 중 택1하여 계약에 명시. DB(snake) → API 변환 지점을 명확히.
- 리스트 응답의 래핑 여부를 명시한다. `{ items: [...], total, page }` vs 순수 배열 — 계약에 적고 프론트가 unwrap하도록 일치시킨다.
- [MVP] 블록 검증은 **동기 응답**이다. [향후 고도화] 즉시 응답(202)과 비동기 최종 결과의 shape을 구분해 정의한다(셀 실행은 즉시 `run_id` + WSS 스트리밍 + 최종 응답).

**[MVP] 블록 검증 응답 예시:**
```jsonc
{ "cell_id": "cell-train", "difficulty": "medium", "framework": "pytorch",
  "correct": true,
  "slot_results": [ {"slot_id":"s1","placed":"grad = backward(loss)","correct":true},
                    {"slot_id":"s2","placed":"w -= lr * grad","correct":true} ],
  "outputs": [ {"type":"stream","text":"epoch 0 loss=2.31 ... epoch N loss=0.42\n"} ],  // static_output
  "reveal_on_complete": true,                                                          // 정답 구성 시 공개
  "meta": { "deterministic": true, "llm_cost_usd": 0.0 } }
```
검증=결정론 슬롯 매칭(실행·LLM 0). `outputs`는 `static_output`을 그대로 담고 `reveal_on_complete` 규칙대로 노출한다.

**[향후 고도화 — AI 컴파일러] 셀 실행 응답 예시(명세 §10):**
```jsonc
{ "run_id": "r_123", "classification": "SIMULATE",
  "outputs": [ {"type":"stream","text":"Epoch 1/3 - loss: 1.85 - acc: 0.44\n"},
               {"type":"chart","name":"loss_curve","data":[...]} ],
  "metrics": { "final_acc": 0.81 },
  "meta": { "cache_hit": true, "llm_cost_usd": 0.0 } }
```
그 단계에서 `meta.cache_hit`·`meta.llm_cost_usd`는 모든 실행 응답에 필수 — 비용 모니터링의 근간.

## 4. DB 스키마 표준 (PostgreSQL)

명세 §8의 핵심 엔터티. 전 테이블 공통: `id`(UUID/bigint), `created_at`, `updated_at`. 소프트삭제가 필요한 도메인은 `deleted_at`.

| 도메인 | 테이블 |
|--------|--------|
| 사용자/인증 | `users`(role: learner/instructor/admin), `auth_identities`, `sessions` |
| 구독/결제 | `plans`, `subscriptions`, `payments` |
| 커리큘럼 | `tracks`(과목 축: ml/nlp/cv/math — 콘텐츠 저장 단위), `courses`, `lessons`, `cells` — 루트(공통 기초→AI 엔지니어/AI 리서치/응용 도메인, 기획서 §5)는 과목 트랙 위의 추천 큐레이션 레이어([향후] routes 모델), 접근 잠금에 사용 금지. `lessons.prerequisites`는 권장 선행(표시용) 메타데이터, 접근 잠금에 사용 금지(커리큘럼 자유 접근 정책; 접근 가드는 발행 상태뿐. 난이도 easy→medium→hard 순차 졸업은 별개 축으로 유지) |
| 노트북 | `notebooks`, `cells`([MVP] full_solution·slots·block_split·distractors·static_output·reveal_on_complete), [향후 고도화] `golden_outputs`(classification, source, cache_key) |
| 콘텐츠 라이프사이클 | `content_versions`(이력/롤백/감사), `review_tasks`(검수 큐) — 아래 §4.1 |
| 학습상태 | `enrollments`, `progress`, `user_cell_state` |
| 반/수업 | `classes`, `class_members`, `assignments`, `submissions`, `grades` |
| 빌더 | `architectures`(graph_json), `predictions`(predicted_metrics) |
| RAG | `papers`, `paper_embeddings`(vector), `analysis_reports` |
| 뉴스 | `news_items` |
| 운영 | `llm_usage_logs`, `audit_logs`, `experiments` |

**[향후 고도화 — AI 컴파일러] `llm_usage_logs`는 호출마다 적재한다** — `tokens, cost, cache_hit, model_tier, user_id, course_id, cell_id`. 비용 귀속·캐시 적중률 분석의 근간이므로 모든 실행 경로가 이 적재를 보장하도록 설계(명세 §8, §9). MVP는 런타임 LLM 0이라 미사용.

### 4.1 콘텐츠 라이프사이클 (CMS·검수·발행)

학습 콘텐츠는 일반 데이터와 달리 *생성→검증→검수→발행* 파이프라인을 거친다. 상세 표준은 `content-pipeline` 스킬이며, 스키마 표준은 다음을 포함한다:

- `courses`/`lessons`/`cells`: `status`(draft/in_review/approved/published), `content_version`(int), `created_by`, `updated_at` 추가. [MVP] 셀 변형은 `full_solution`/`slots`/`block_split`/`distractors`(medium만)/`static_output`/`reveal_on_complete`를 보유(검증=결정론 슬롯 매칭).
- **[향후 고도화 — AI 컴파일러]** `golden_outputs`: `status, content_version, difficulty(easy/medium/hard), framework(numpy/pytorch — tensorflow는 선택, 2026-07-12 기본 탭 제외), seed` 추가 — 난이도별·프레임워크별·버전별 독립 저장. 캐시 키(`hash(...+difficulty+framework+content_version)`)와 컬럼이 1:1 정합해야 조회 성립(불일치 시 영구 캐시 미스). **MVP는 미사용**(출력=`static_output`).
- `content_versions`(신규): `content_id, content_type, version, git_sha, author_id, summary, committed_at, snapshot_ref` — 이력·롤백·감사.
- `review_tasks`(신규): `content_id, version, status(pending/approved/rejected/changes_requested), reviewer_id, auto_check_result(jsonb), notes, created_at` — 사람 검수 큐.

**조회 격리**: 학습자 노출 경로(실행 엔진·조회 API)는 `status='published'` + 현재 `content_version`만 반환한다(미발행 콘텐츠 노출 사고 방지). **RBAC 확장**(내부팀): 명세 §11 역할에 콘텐츠 `author`/`reviewer`/`publisher` 권한을 더한다(동일인 자기 검수 차단 옵션).

## 5. [향후 고도화 — AI 컴파일러] 비용 가시성 태깅 (횡단 관심사)

> **[MVP]는 런타임 LLM 호출이 0이므로**(검증=결정론 슬롯 매칭, 출력=`static_output`) 이 태깅이 필요 없다. AI 컴파일러 게이트 착수 시 활성화한다.

API Gateway에서 모든 LLM 호출 경로에 코스/유저/셀 태그를 부여하고, 실행 엔진이 `llm_usage_logs`로 적재한다. 이 태깅이 누락되면 단위 경제(실행당 LLM 원가, 캐시 적중률, 명세 §9)를 측정할 수 없다.

## 6. 비기능 요구(NFR)를 설계 제약으로

| 항목 | 목표 | 설계 함의 |
|------|------|----------|
| **[MVP]** 블록 검증 응답 | <100ms | 결정론 슬롯 매칭(실행·LLM 0), 동기 응답 |
| [향후 고도화] 셀 실행(캐시 히트) | <300ms | 골든출력/Redis 캐시를 실행 경로 앞단에 |
| [향후 고도화] 셀 실행(LLM 스트리밍 시작) | <2s | WSS 즉시 연결 + 점진 스트리밍 |
| 동시 실행 | 1k+ | 실행 엔진 독립 오토스케일 |
| 가용성 | 99.5%+ | 상태 비저장 서비스, 외부 의존 폴백 |

## 출력 형식

각 계약 파일은 엔지니어가 바로 구현에 쓸 수 있을 만큼 구체적으로 작성한다. 모호한 결정(명세 §17 열린 질문)은 명세 권장안을 채택하고 채택 근거를 1줄로 병기한다. **[MVP] 우선순위 = 블록 배치형 학습 루프**(학습 페이지 + 블록 배치형 콘텐츠 + 블록 검증 엔진(슬롯 매칭)). **AI 컴파일러 코어는 로드맵 최후방 게이트 페이즈로 이동**(MVP 제외, 리텐션 ≥ 기준 시 착수 — 명세 §16 갱신).
