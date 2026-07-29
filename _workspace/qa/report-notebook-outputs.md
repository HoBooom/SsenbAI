# QA 리포트 — 노트북 셀 typed output 경계면 교차검증

**일자**: 2026-07-29 · **판정**: 경계면 7/7 일치, 미해결 이슈 7건(즉시 1 · 중 1 · 저 3 · 범위 밖 2)

정본: `_workspace/contracts/notebook-cell-outputs.md`, `shared-types.md`, `api-spec.md` §3, `docs/content-schema.md` §4.5·§8 단언 8-1
방식: 생산자·소비자 동시 읽기 + 실행 재현(엔진 in-process, 백엔드 seed·pytest, 프론트 build, 라이브 API)

## 1. 경계면 판정 표

| # | 경계면 | 생산자 | 소비자 | 판정 |
|---|---|---|---|---|
| 1 | `error` 판정 규칙 3자 일치 | `engine/app/matcher.py:60-78` | `frontend/src/lib/verify.ts:30-54` | **일치** (계약 문구 정정 권고) |
| 2 | 분류 결과 실측 일치 | 엔진 `classify_output` | FE `classifyOutput` | **일치** — 1061/1061 동일 |
| 3 | 선택 필드 null 정책 | `service.py:794-894` | 엔진 `_OmitNoneModel` / FE `types.ts:515-562` | **일치** (비대칭은 안전 방향) |
| 4 | 빈 출력 처리 | 엔진 `resolve_outputs` / 백엔드 V17 | FE `resolveOutputs`·`OutputPanel` | **일치** |
| 5 | URL 규약 | `sync-viz-assets.py:34-53` | `frontend/src/lib/outputs.ts:10-31` | **일치** |
| 6 | 하위호환 | 백엔드 직렬화·엔진 응답 | FE 렌더 | **일치** — 회귀 0 |
| 7 | `_canonical_outputs` | `service.py:196-220` | git dual-write export | **일치** — 필요성·정확성 실증 |

**미검증**: 발행 게이트 8-1(계층 B)은 구현이 존재하지 않아 검증 대상이 없음(이슈 3).

## 2. 독립 재현한 실측 수치

| 항목 | 실측값 |
|---|---|
| 전체 변형 | 1061 (`implementations[]` 1037 + `archived_implementations[]` 24) |
| 1037 기준 OLD | stream 913 · chart 6 · error 113 · table 5 |
| 1037 기준 NEW | stream 962 · error 75 |
| `error` 오탐 교정 | **38건** (계약 기재와 일치) |
| 공백뿐 `static_output` | 39변형 |
| 엔진↔FE 변형 단위 판정 불일치 | **0 / 1061** |
| 정규식 소스 문자 비교 | engine == frontend (True) |
| seed 왕복 | `roundtrip deep-diff=0` |
| 백엔드 pytest | 5 failed / 279 passed |
| `tests/test_notebook_outputs.py` | 27 passed |
| 엔진 pytest | 1 failed / 50 passed ← 이슈 1 |
| 프론트 `npm run build` | 성공 |

## 3. 핵심 검증 상세

### 3-1. `error` 판정 3자 일치
정규식 소스를 파일에서 프로그램 추출해 문자열 비교 — `engine == frontend: True`. 후행 공백 없음(과거 이력 해소), `toLowerCase()`/`.lower()` 선처리 폐기 양쪽 적용, 분기 순서 동일.

**정정 권고(blocker 아님)**: 계약 §6.3:361만 캡처 그룹(`(Error|...)`)이고 구현 양쪽은 비캡처(`(?:Error|...)`). 동작은 동일하나 계약이 "문자 단위 동일"을 요구하므로 계약 문구를 `(?:...)`로 맞추는 것이 옳다. 담당: tech-lead.

**잠재 발산 2건(현재 무해)**: `\s`의 정규식 엔진별 의미 차이 — `U+FEFF`(BOM)는 JS만 매칭, `U+001C`는 Python만 매칭. 콘텐츠 전량 출현 0건이라 현재 불일치 없음. 근본 제거를 원하면 양쪽을 `^[ \t]*`로 좁히면 된다.

### 3-2. `_canonical_outputs`의 필요성 실증
- JSONB 키 재정렬 실측: DB raw `['alt','src','type','width','height','source']` → canonical 후 `['type','src','alt','width','height','source']`(계약 §2.2 순서)
- **`deep_diff`는 구조적으로 못 잡는다** — `seed.py:685-694`가 `sorted(keys())`로 순회해 키 **집합**만 비교. 순서는 관측 대상이 아님
- 결론: 계약 밖 코드 추가 판단이 **옳다**. 없으면 dual-write 바이트 불일치가 `deep-diff=0`을 통과하며 조용히 샌다

### 3-3. 하위호환 회귀 0
seed 왕복 `deep-diff=0` · 라이브 응답에서 레거시 변형 `outputs` 키 부재 · 엔진 응답 `[{"type":"stream","text":"…"}]` 동형 · FE 빌드 성공 · `isVerifyResponse`가 `text` 없는 `table`/`image` 원소를 오탐 거부하지 않음 · 렌더 경로가 `resolveOutputs` 단일 seam으로 수렴

## 4. 미해결 이슈

### 이슈 1 — [실패 · 즉시] 엔진 픽스처 테스트가 다중 출력에서 깨진다
`engine/tests/test_fixture_variants.py:76`의 `assert len(body["outputs"]) == 1`이 계약 §2.2("한 변형이 여러 출력을 순서대로 가질 수 있다")와 충돌. 라인 77은 올바르게 분기 처리됐는데 **위의 길이 단언 76을 함께 옮기지 않았다**. 엔진 구현이 계약에 맞으므로 고칠 것은 테스트.
**담당: ai-compiler-engineer**

### 이슈 2 — [해결됨 · 리더 조치] cv typed 임시 픽스처 원복
`_workspace/content/cv/image-classifier-cnn/notebook.json` + `outputs/`에 검증용 임시 픽스처가 남아 있었다(39바이트 스텁 webp, 2줄 재현 소스, §4.4 난이도-불변 골든 위반, `intentional_error:false` 셀에 typed `error`, 스택 교차 자산 참조).
**리더가 2026-07-29 원복 완료** — `git checkout` + `outputs/` 삭제 + 프론트 public 사본 제거. typed outputs 보유 변형 **0** 확인.

### 이슈 3 — [갭 · 중] 발행 게이트 8-1(계층 B)이 문서만 있고 구현이 없다
`docs/content-schema.md:709`에 단언 8-1이 있으나 실행 코드가 저장소에 없다. 계층 A는 계약 D9에 따라 의도적으로 FS를 만지지 않으므로(`test_validation_does_not_touch_filesystem`으로 고정), **자산 실재·선언 크기 일치·재현 소스 규율에 현재 자동 검증이 없다**. 이슈 2의 39바이트 스텁이 `validate_notebook` 위반 0으로 통과한 것이 실증.
**담당 제안: tech-lead(게이트 러너 소재·실행 시점) → backend-engineer(구현)**

### 이슈 4 — [저 · 잠재] 엔진이 `outputs` 원소의 미지 키를 침묵 제거한다
실측: `{"type":"stream","text":"hi","future_field":1}` → 엔진 응답에서 `future_field` 소실. 백엔드 `_canonical_outputs`는 보존, FE는 통과 — 셋 중 엔진만 소실. MVP에서 FE는 `resolveOutputs(variant)`로 렌더하므로 사용자 영향 0이나, 계약 §5.2가 `src_dark`를 향후 additive로 명시해 실제로 도래할 경로.
**담당: ai-compiler-engineer** (`engine/app/schemas.py`에 `extra="allow"` 검토)

### 이슈 5 — [저 · 절차] mock 미러에 typed 미반영
`frontend/src/content/**/notebook.json`(mock 미러) 갱신 경로 확인 필요. 이슈 2 원복으로 현재 무증상.
**담당 제안: frontend-engineer**

### 이슈 6 — [환경 · 해결됨] `localhost:8000` 백엔드 스테일
PID 27161이 2026-07-21 기동 — 이번 슬라이스 코드가 아님. 이 서버로 검증하면 typed 변형에도 `outputs` 키가 안 보여 **오진하기 쉽다**. **리더가 재기동 조치.** 이후 팀 검증은 재기동 인스턴스에 대고 수행.

### 이슈 7 — [사전 · 범위 밖] dual-write 바이트 동형이 17개 레슨에서 이미 깨져 있다
`outputs`와 무관한 사전 결함. 원인 3종: ① 저작 파일 indent 1스페이스 vs `_serialize_notebook`의 `indent=2` (6레슨) ② 말미 개행 누락 1문자 (7레슨, `ml.problem-design` 포함) ③ 변형 키 순서가 계약 §7.1과 다름 (4레슨 — `distractors`가 `static_output` 뒤에 옴).
계약 §3-2의 "dual-write가 기존 파일을 재작성해도 바이트가 변하지 않는다"가 **이번 슬라이스 이전부터** 성립하지 않는다. 이번 슬라이스가 추가한 회귀는 아니다.
**별도 착수 항목**

## 5. 사전 실패 16건의 커버리지 공백 — 영향 없음 (전제 해소)

통지받은 "21건 실패 / `test_notebook_edit.py` 16건 `StopIteration`"이 **재현되지 않는다**. 실측 백엔드 전량 **5 failed / 279 passed**이고 `test_notebook_edit.py`는 **30 passed 전량 통과**. 인라인 편집 잠금 가드 커버리지는 복구된 상태.

`outputs` 잠금은 **이중으로 덮여 있다** — `test_notebook_outputs.py:344-358`이 독립적으로 실 API `PUT`에 `outputs` 추가 시도 → 422 단언 → 반려 `detail.changes[].path` 포함까지 단언하며 통과. `_LOCKED_VARIANT_FIELDS`(`service.py:711-721`) 등재도 확인.

결론: 계약 §6.1이 경고한 "인라인 편집기의 무가드 경로"는 열려 있지 않으며, 사전 실패 커버리지 공백은 `outputs`로 전이되지 않는다.
