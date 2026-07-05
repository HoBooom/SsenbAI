# SsenbAI 아키텍처 계약 (MVP P0 — 핵심 학습 루프)

> 정본. 변경 시 api-spec.md·db-schema.sql·shared-types.md와 함께 갱신하고 관련 구현자에게 통지한다.

## 1. 컴포넌트와 경계

```
┌─────────────┐  HTTP(JSON)   ┌──────────────────┐  HTTP(JSON)  ┌─────────────────┐
│  frontend    │ ────────────▶ │  backend          │ ───────────▶ │  engine          │
│  Next.js 15  │  :8000        │  Core API         │  :8100       │  블록 검증 엔진   │
│  (localhost  │               │  FastAPI          │              │  FastAPI(순수)   │
│   :3000)     │               │  PostgreSQL/Redis │              │  DB·Redis 무접근 │
└─────────────┘               └──────────────────┘              └─────────────────┘
                                    │        │
                              ┌─────▼──┐ ┌───▼────┐
                              │Postgres│ │ Redis  │
                              │ :5433  │ │ :6379  │
                              │pgvector│ │streams │
                              └────────┘ └────────┘
```

- **backend (Core API, 포트 8000)** — 인증/RBAC, 커리큘럼·레슨 직렬화, 진도, 검증 프록시.
  모듈러 모놀리식: `app/domains/{auth,users,curriculum,progress,billing,classes,execution_proxy,ops}`.
- **engine (블록 검증 엔진, 포트 8100)** — 독립 서비스. **DB·Redis·LLM 무접근 순수 결정론 함수 서비스.**
  Core가 DB에서 cell variant를 로드해 `variant + placements`를 통째로 전달하고, engine은 슬롯 매칭
  판정만 반환한다. 상태 없음 → <100ms NFR·결정론 테스트 자명, 향후 AI 컴파일러(F-CORE-001)로
  교체 시 이 경계가 그대로 유지된다.
- **frontend (Next.js)** — `src/lib/api.ts`가 유일한 데이터 진입점.
  `NEXT_PUBLIC_DATA_SOURCE=mock|api` 스위치로 픽스처/실 API 전환(shape 동일).

## 2. 블록 검증 한 번의 여정 (명세 §1.3의 MVP 형태)

1. FE: 학습자가 블록 배치 → `POST {API}/notebooks/{lesson_id}/cells/{cell_id}/validate`
   (Bearer access 토큰, body: framework/difficulty/placements).
2. backend `execution_proxy`: 인증 → `cell_variants` 단일 행 조회((cell, framework, difficulty) UNIQUE)
   → engine `POST :8100/validate`에 `{cell_id, difficulty, framework, intentional_error, variant, placements}` 전달(타임아웃 2s).
3. engine: 결정론 슬롯 매칭(frontend `verify.ts`/`cell.ts` 시맨틱과 동일) → `BlockVerifyResponse` 반환.
4. backend: 응답 패스스루(+ 정답 시 `user_cell_state` upsert는 FE의 `PUT /me/progress` 별도 호출).
5. FE: slot_results 렌더, correct && reveal_on_complete 정책에 따라 static_output 표시.

## 3. 인증·세션

- access JWT 15분(claims: `sub`(user uuid), `role`, `jti`), HS256, `SECRET_KEY` env.
- refresh: 불투명 토큰(`{jti}.{secret}`, secret=`token_urlsafe(48)`), **SHA-256 해시만**
  `sessions.refresh_token_hash`에 저장(세션 단위 회전 — 다중 기기·OAuth 지원, 0002).
  고엔트로피 랜덤이라 bcrypt 불필요·72바이트 제한 회피. `auth_identities.refresh_token_hash`는 사용 중단.
- 소셜 로그인(F-AUTH-002): authorization code flow — Core가 confidential client(secret 서버 보관),
  state는 Redis TTL 600s 일회성, 토큰쌍은 FE `/oauth/callback`에 **URL fragment**로 전달(서버 로그 비노출).
  회전형 — `/auth/refresh` 성공 시 새 쌍 발급+해시 교체, **구 refresh 재사용 감지 시 해당 유저 세션 전체 무효화**.
- MVP 토큰 보관: FE localStorage(계약상 허용, 하드닝 후속). CORS: `http://localhost:3000` 허용.

## 4. 환경·포트 (로컬 개발)

| 서비스 | 기동 | 포트 |
|---|---|---|
| postgres | docker compose (`pgvector/pgvector:pg15`) | **5433**→5432 (5432는 타 프로젝트 점유) |
| redis | docker compose (`redis:7-alpine`) | 6379 (env `REDIS_PORT` 오버라이드) |
| backend | 로컬 uvicorn | 8000 |
| engine | 로컬 uvicorn | 8100 |
| frontend | npm run dev | 3000 |

DSN 등 설정은 `backend/.env`(pydantic-settings) 일원화. DB: `ssenbai`/`ssenbai`/`ssenbai`.

## 5. 비-목표 (MVP에서 하지 않는 것)

- LLM 시뮬레이션·골든 캐시·SIMULATE 라우팅([향후] F-CORE-001), WSS 스트리밍(F-CORE-003),
  REAL 셀 샌드박스(F-EXEC-001), CI/CD(F-INFRA-004).
- slots 정답의 응답 리댁션(안티치트): MVP는 FE 프로토타입과 동일 shape 유지(slots.answer 포함 직렬화).
  서버 셔플+리댁션은 후속 하드닝 항목.
