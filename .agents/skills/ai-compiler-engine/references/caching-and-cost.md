# 캐싱·골든출력·비용 제어 (Caching & Cost Control)

실행당 LLM 원가를 낮추는 것이 단위 경제의 핵심 변수다(기획 §6.3). SKILL.md §6에서 조건부 로드.

## 목차
1. 캐시 키 설계
2. 골든 출력 (Golden Output)
3. 모델 티어링
4. 결정론 우회
5. 레이트 리밋·무료 한도
6. 비용 로깅 (llm_usage_logs)

---

## 1. 캐시 키 설계

```
cache_key = hash(normalize(code) + vks_digest + seed + difficulty + framework + content_version)
```

| 구성 요소 | 이유 |
|----------|------|
| `normalize(code)` | 공백·주석·포맷 차이를 제거해 의미 동일 코드가 같은 키를 갖게 함 |
| `vks_digest` | 셀 간 누적 상태가 다르면 출력도 달라야 하므로 VKS 요지를 포함 |
| `seed` | rng_seed 고정으로 동일 시드 = 동일 출력(재현성) |
| `difficulty` | Easy/Medium/Hard에 따라 출력이 달라질 수 있음 |
| `framework` | numpy/pytorch/tensorflow별 코드·출력이 다르므로 키에 포함 (`golden_outputs.framework`와 1:1, 불일치 시 영구 캐시 미스) |
| `content_version` | 콘텐츠 개정 시 캐시 무효화 |

**원칙**: 동일 입력 → 동일 출력. 같은 정답 셀은 학습자가 누구든 항상 같은 결과를 본다(학습자 간 혼선·재현성 문제 방지, 명세 §3.5). 캐시는 Redis(핫) + DB(`golden_outputs`, 영속).

`normalize(code)`는 결정론적이어야 한다 — AST 기반 정규화(변수명 보존, 공백/주석 제거)를 권장. 정규화가 비결정적이면 캐시 적중률이 떨어진다.

## 2. 골든 출력 (Golden Output)

표준 코스 콘텐츠의 정답 셀은 **사전 생성한 골든 출력**을 고정 캐시로 둔다. 런타임 LLM 호출이 0이 되어 원가와 품질을 동시에 확보한다.

- CMS(관리 대시보드)에서 셀 작성 시 골든 출력을 생성·사람 검수·고정(명세 §9 콘텐츠 저작).
- 골든 출력은 `golden_outputs` 테이블에 `cache_key`로 색인. 실행 시 가장 먼저 조회한다.
- 골든 적중 시 응답 `meta.cache_hit = true`, `meta.llm_cost_usd = 0`.
- 골든이 없는 자유 코드만 LLM 파이프라인으로 흘려보낸다.

표준 콘텐츠의 골든 출력은 100% 사람 검수가 목표(명세 §15 NFR).

## 3. 모델 티어링

작업 복잡도에 따라 모델을 선택해 토큰 단가를 낮춘다:

| 티어 | 용도 | 모델 성격 |
|------|------|----------|
| 저가/소형 | 단순 stdout, 정형 로그, 분류 폴백 | 저비용 소형 |
| 고급 | 복잡 추론, 에러 진단·트레이스백 생성, 심화 변환 서술 | 고품질 대형 |

다중 프로바이더 추상화 레이어로 구현하여 티어링·폴백을 지원한다(명세 §2). 프로바이더 장애 시 동급 대체 모델로 폴백. 선택한 티어를 `llm_usage_logs.model_tier`에 기록.

> AI 애플리케이션 구현 시 최신·고품질 Claude 모델을 기본으로 고려한다. 정확한 모델 ID·가격·기능은 추측하지 말고 `claude-api` 스킬을 참조한다.

## 4. 결정론 우회

LLM을 아예 호출하지 않는 경로를 최대화한다:
- shape/param/summary → 수식 엔진(`correction-formulas.md`).
- 분류 결과가 DETERMINISTIC이면 LLM 0회.
- 캐시/골든 적중이면 LLM 0회.

이 우회가 비용의 대부분을 절감한다 — 셀 분류기가 보수적으로 DETERMINISTIC/캐시 경로를 우선 시도하게 한다.

## 5. 레이트 리밋·무료 한도

무료 유저 폭주를 방지한다(명세 §3.6). 일 무료 실행 한도를 Redis 카운터로 관리하고, 초과 시 업셀. 이 가드는 Core API(`core-api-backend`)와 협력해 구현하되, 실행 엔진도 자체 토큰 예산 상한을 둔다.

## 6. 비용 로깅 (llm_usage_logs)

모든 실행 경로가 `llm_usage_logs`에 호출 메타를 적재한다 — 캐시 히트(LLM 0회)도 적재한다(적중률 분모).

적재 필드: `tokens, cost, cache_hit, model_tier, user_id, course_id, cell_id, run_id, created_at`.

KPI(관리 대시보드 §9, 명세 §15): **실행당 평균 LLM 원가**, **캐시 적중률**, 모델 티어별 사용량, 코스별 비용. 이 로깅이 누락되면 단위 경제를 측정할 수 없으므로, 적재 실패는 사일런트로 넘기지 말고 별도 알림.
