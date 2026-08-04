# SsenbAI

AI 엔지니어 지망생을 위한 **진단 기반 성장 플랫폼**입니다. MVP 학습 루프는 GPU·LLM 호출 없이 결정론적으로 동작합니다.

## 정본과 우선순위

- 사업전략 정본: SsenbAI 내부 사업전략 문서 v1.1(구글 드라이브)
- 제품 기획: `docs/개발기획서.md`
- 기술 명세: `docs/개발명세서.md`
- 콘텐츠 스키마: `docs/content-schema.md`
- 디자인: `design.md` — **Paper & Ink**
- 개발 진행: `_workspace/dev-ledger/`
- 장기 변경 기록: `docs/하네스-변경이력.md`

충돌하면 최신 사용자 결정 → 사업전략 → 기획·명세·스키마·디자인 정본 → 스킬·에이전트 지침 → 레거시 산출물 순으로 판단합니다. 과거 변경 이력은 현재 규칙을 덮어쓰지 않습니다.

## 현재 확정 결정

- Backend: Python FastAPI
- Frontend: Next.js/TypeScript
- DB: PostgreSQL + pgvector, 캐시·큐: Redis
- MVP 실습: 블록 배치형 빈칸 채우기 + 결정론 슬롯 매칭 + `static_output`
- MVP 실행 계층: 전면 STATIC. REAL 샌드박스·WSS 코드 실행·AI 컴파일러는 P-Gate 이후입니다.
- 개념 본문: 전 트랙 단일 `body`; 신규 수학 콘텐츠는 `body.flow` 우선입니다.
- 커리큘럼: 자유 접근. `prerequisites`는 권장 선행 정보이며 접근 잠금이 아닙니다.
- 연습 난이도: easy→medium→hard 시스템 순차 졸업입니다.
- UI: Paper & Ink 토큰을 사용합니다. 마케팅 CTA는 coral, 제품 내 액션은 app blue이며 pill 형태를 일반 버튼·카드에 사용하지 않습니다.
- 콘텐츠 발행: 내부 author/reviewer/publisher 분리, 사람 검수 100% 필수입니다.

## 플랫폼 개발 하네스

SsenbAI 기능 개발·기능 추가·버그 수정·부분 재구현에는 `ssenbai-dev` 스킬을 사용합니다. 단순 조회·설명·진단은 직접 처리할 수 있습니다.

착수 전 `_workspace/dev-ledger/index.json`을 읽습니다.

- `single_active_feature`: 전체에서 `in_progress` 기능은 하나만 유지합니다.
- `passing_requires_evidence`: 검증 증거 없이 `passing`으로 바꾸지 않습니다.
- `do_not_skip_verification`: 검증 단계를 생략하지 않습니다.
- 레이어 순서: data → backend → engine → frontend → cloud
- `by-discipline/`·`by-tag/`는 파생 뷰입니다. 직접 편집하지 않습니다.
- phase 소스 변경 후 `python3 _workspace/dev-ledger/gen-views.py`를 실행합니다.

복합 작업은 계약 우선 → 현재 레이어 안의 독립 작업만 병렬화 → 경계면 점진 QA로 진행합니다. 서로 겹치는 파일을 여러 에이전트가 동시에 수정하지 않으며, 개발 레저 갱신은 리더가 단독으로 수행합니다.

## 콘텐츠 저작 하네스

레슨·코스 작성, 콘텐츠 업데이트, 난이도 보완, 커리큘럼 확장, 문항 저작에는 `ssenbai-content` 스킬을 사용합니다. CMS·상태머신·API·CI/CD를 코드로 구현하는 작업은 `ssenbai-dev`입니다.

MVP 흐름은 저작 → 스키마·블록 정합 검증 → 에이전트 사전 심사 → 사람 검수 → 발행입니다. 골든 생성·AI 컴파일러 검증은 P-Gate 전에는 수행하지 않습니다. 수학 콘텐츠 작업은 `curriculum-authoring/references/math-track.md`, 프로그래밍·데이터 트랙 작업은 `references/programming-data-track.md`, 문항 작업은 `references/assessment-authoring.md`, 과목별 실습은 대응 `references/subjects/` 가이드를 반드시 읽습니다.

## 콘텐츠 개선 하네스

**목표:** 이미 저작·검수를 통과한 콘텐츠를 개선↔검증 루프로 끌어올립니다. 전 트랙 공통입니다.

**트리거:** 기존 레슨 개선, 분량 압축, 접기 도입, 품질 끌어올리기, 2차 개선, 검증 반려분 수정 요청 시 `ssenbai-refine` 스킬을 사용합니다. 신규 저작은 `ssenbai-content`입니다.

절 단위로 `curriculum-author`(개선) ↔ `refinement-critic`(검증)을 통과할 때까지 반복하며, 두 에이전트는 직접 대화하지 않고 리더가 중계합니다. 검증은 수정 방법을 지시하지 않고 "왜 아쉬운가"의 인과만 진술합니다. 규율 정본은 `content-refinement` 스킬입니다.

**변경 이력:**

| 날짜 | 변경 내용 | 대상 | 사유 |
|------|----------|------|------|
| 2026-07-29 | 초기 구성 | `ssenbai-refine`·`content-refinement`·`refinement-critic` | ML 1장 개선에서 검증된 루프·규율을 전 과목 재사용 가능하게 하네스화 |
| 2026-07-30 | 콘텐츠 하네스 덜어내기 — 저작·개선 스킬 22개 문서 영어 재작성·압축 | 콘텐츠 스킬·에이전트 전체 | 스킬 문서 비대화(사용자 지시: 100줄 이내·영어) |
| 2026-08-04 | 코드 미니 사전 고도화 — ① **라이브러리 import 목적**: `kind:"library"` + `purpose`(왜 불러오나)·`typicalUses`·`importForms` 신설, import 문 전체(모듈 경로·별칭·from-import 이름)를 클릭 대상으로 렉싱, 2차 패스로 **그 코드에서 실제 쓰인 API·별칭**을 팝오버에 표시 ② **커버리지 전수 확장**: 콘텐츠 코드 셀 579조각(13,841줄) 감사 후 미등록분 저작 — **matplotlib 신규**(라이브러리·pyplot·Axes/Figure 메소드), **scikit-learn 신규**(루트+18모듈+70심볼+추정기 공통 메소드·학습결과 속성), 파이썬 문법 키워드 29개, 예외 클래스 11개, 표준 모듈(hashlib·re·io·math·collections·time), numpy·pandas·ndarray·pytorch 보강, 공통 파라미터 24개(random_state·label·color·figsize …). 사전 **271→593항목** ③ **버그 수정**: 수신자 루트 엔트리(`Axes.*`·`DataFrame.*`)의 함수별 kwarg가 영영 해석되지 않던 `resolveKwarg` 결함, `.fit` 후보가 sklearn 대신 Keras로 가던 우선순위 ④ 키워드·빌트인은 클릭 가능해져도 구문 색 유지, 힌트 배지 문구 갱신, 관리자 편집·오버라이드 API에 신규 필드 허용 ⑤ 검증: 미해석 토큰 **import 839→49·dotted 1022→74·method 1823→151회**(잔여는 전부 레슨이 자체 정의한 함수·속성), 사전 정합성 553항목 통과, tsc·build·브라우저 렌더 확인 | frontend(code-dictionary types·lookup·index·aliases·entries/{matplotlib·sklearn·python-keywords 신규, numpy·ndarray·pandas·pytorch·python·params·scipy·sql 보강} / PyCode·DictPopover·globals.css)·backend(curriculum service 검증)·learner-web-frontend | 콘텐츠 코드량 증가로 사전 커버리지 부족 + 라이브러리를 왜 import했는지 알고 싶음(사용자) |

## Claude 하네스 관리

- Claude 에이전트: `.claude/agents/*.md`
- Claude 스킬: `.claude/skills/`
- 공유 도메인 스킬은 `.claude/skills/`를 정본으로 관리합니다.
- **스킬·에이전트 문서는 영어로, 문서당 100줄 이내로 작성합니다**(토큰 절약 — 2026-07-30 사용자 확정). 예외: `visualization-standard.md`는 더 길어도 되나 보수적으로 유지합니다. **학습자 노출 콘텐츠는 한글(~습니다체)** — 스킬 안의 한국어 문면 규칙(훅 라벨·어체·라벨 리터럴)은 한글 그대로 둡니다.
- Codex 역할 파일 `.codex/agents/*.toml`은 Claude 역할 정본에서 생성합니다.
- `ssenbai-dev`·`ssenbai-content` 오케스트레이터는 도구 문법이 달라 `.claude/skills/`와 `.agents/skills/`에서 플랫폼별로 유지합니다.

하네스 변경 후 다음을 실행합니다.

```bash
python3 scripts/sync-agent-harness.py --sync
python3 scripts/sync-agent-harness.py --check
```

생성된 `.codex/agents/*.toml`과 파생 레저 뷰는 직접 편집하지 않습니다.
