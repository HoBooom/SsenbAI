# 저작 노트 — 배포·운영 (MLOps / LLMOps) 20문항

- 산출: `_workspace/content/assessments/mvp-subjects/mlops.json`
- `schema_version`: `assessment.v1` · `bank_slug`: `mvp-mlops-v1`
- 출제 근거: `frontend/src/content/roadmap.ts` 259~278행 (`id: "mlops"`) 의 `chapters[].title` + `hint` + `subs[]`. **목차 밖 소재는 쓰지 않았습니다.**
- 사양서: `_workspace/content/00_input/2026-08-04-mvp-items-3subjects.md`
- **개정 이력: rev1 사전 심사(반려 11건) → §7 · rev2 재심사(잔여 반려 2건 + 비차단 2건) → §9. 심사서 `_workspace/content/qa/review-mvp-mlops.md`.**
- 전 문항 `usage: ["lesson_quiz"]` · `status: "draft"` · `content_version: 1`.
- 레슨 미저작이므로 `binds_lesson`(`mlops.{chapter-slug}`)·`bound_section`은 **예약 id**입니다.

---

## 1. 문항 ↔ 장·절 매핑

| # | id | 장(chapter-slug) | 절 | bound_section | item_type | answer_format | 난이도 | 정답 |
|---|---|---|---|---|---|---|---|---|
| 1 | `quiz-mlops-serving-problem-2-001` | 1 서빙이라는 문제 | 2 배치와 실시간 | `batch-vs-realtime` | concept_check | single_choice | medium | d |
| 2 | `quiz-mlops-serving-problem-3-002` | 1 서빙이라는 문제 | 3 지연·처리량·비용 | `latency-throughput-cost` | next_prompt_choice | single_choice | hard | b |
| 3 | `quiz-mlops-git-cli-collab-3-003` | 2 Git·CLI와 협업 | 3 브랜치와 PR | `branch-and-pr` | concept_check | true_false | easy | x |
| 4 | `quiz-mlops-git-cli-collab-5-004` | 2 Git·CLI와 협업 | 5 AI 연결: AI가 쓴 코드 리뷰 PR | `ai-code-review-pr` | concept_check | single_choice | medium | c |
| 5 | `quiz-mlops-fastapi-serving-1-005` | 3 FastAPI 모델 서빙 | 1 추론 API의 구조 | `inference-api-structure` | code_reading | block_placement | medium | — |
| 6 | `quiz-mlops-fastapi-serving-2-006` | 3 FastAPI 모델 서빙 | 2 직렬화 — 모델을 파일로 | `serialization-model-to-file` | code_reading | block_placement | medium | — |
| 7 | `quiz-mlops-fastapi-serving-3-007` | 3 FastAPI 모델 서빙 | 3 비동기 처리 | `async-processing` | ai_code_verification | block_placement | medium | — |
| 8 | `quiz-mlops-docker-reproducibility-1-008` | 4 Docker와 환경 재현 | 1 컨테이너 — 환경째로 포장 | `container-packaging` | next_prompt_choice | single_choice | medium | c |
| 9 | `quiz-mlops-docker-reproducibility-3-009` | 4 Docker와 환경 재현 | 3 실무: 학습≠서빙 문제 해결 | `training-serving-gap` | ai_code_verification | block_placement | medium | — |
| 10 | `quiz-mlops-experiment-tracking-1-010` | 5 실험·모델 계보 관리 | 1 실험 추적 — MLflow·W&B | `experiment-tracking` | code_reading | block_placement | medium | — |
| 11 | `quiz-mlops-experiment-tracking-2-011` | 5 실험·모델 계보 관리 | 2 모델 레지스트리 | `model-registry` | concept_check | single_choice | medium | b |
| 12 | `quiz-mlops-inference-optimization-1-012` | 6 추론 최적화 | 1 양자화 | `quantization` | concept_check | single_choice | easy | a |
| 13 | `quiz-mlops-inference-optimization-2-013` | 6 추론 최적화 | 2 ONNX | `onnx` | concept_check | true_false | medium | o |
| 14 | `quiz-mlops-observability-monitoring-1-014` | 7 관측과 모니터링 | 1 로깅과 tracing | `logging-and-tracing` | concept_check | single_choice | medium | d |
| 15 | `quiz-mlops-observability-monitoring-2-015` | 7 관측과 모니터링 | 2 드리프트 | `drift` | next_prompt_choice | single_choice | hard | c |
| 16 | `quiz-mlops-guardrails-safety-1-016` | 8 가드레일과 안전 | 1 입출력 필터 | `io-filtering` | ai_code_verification | block_placement | medium | — |
| 17 | `quiz-mlops-guardrails-safety-2-017` | 8 가드레일과 안전 | 2 PII 보호 | `pii-protection` | concept_check | true_false | easy | x |
| 18 | `quiz-mlops-ops-automation-1-018` | 9 운영 자동화 | 1 CI/CD | `ci-cd` | code_reading | block_placement | medium | — |
| 19 | `quiz-mlops-ops-automation-3-019` | 9 운영 자동화 | 3 A/B 테스트 | `ab-testing` | next_prompt_choice | single_choice | hard | d |
| 20 | `quiz-mlops-capstone-full-cycle-1-020` | 10 통합: 풀 사이클 (졸업) | (subs 없음 → 1) | `full-cycle` | next_prompt_choice | single_choice | hard | a |

### 장별 커버리지 (개정에서 변경 없음)

1장 2 · 2장 2 · **3장 3** · 4장 2 · 5장 2 · 6장 2 · 7장 2 · 8장 2 · 9장 2 · **10장 1** = 20.
10개 장 전부 커버, 한 장 최대 3문항(요구 ≤3), 졸업 장 1문항(요구 ≤1).

---

## 2. 유형·분포

| 유형 | 요구 | 실제 |
|---|---|---|
| `concept_check` | 8 (single_choice 5 + true_false 3) | 8 (5 + 3) ✓ |
| 블록배치 | 7 (`code_reading` 4 + `ai_code_verification` 3) | 7 (4 + 3) ✓ |
| `next_prompt_choice` | 5 | 5 ✓ |

**블록배치 길이 스펙트럼** (요구 3 / 2 / 2 — 개정 후에도 유지)

| id | 코드 줄 수(공백 제외) | 슬롯 | 오답 블록 |
|---|---|---|---|
| 006 직렬화 | 2 | 1 | 2 |
| 009 서빙 스큐 | 2 | 1 | 2 |
| 018 CI 단계 | 2 | 1 | 2 |
| 007 비동기 | 5 | 2 | 2 |
| 010 실험 추적 | 5 | 2 | 2 |
| 005 추론 API 골격 | 8 | 3 | 3 |
| 016 입출력 필터 | 7 | 3 | 3 |

**난이도**: easy 3 · medium 13 · hard 4. 블록배치 7문항은 전부 `medium` 고정(단언 7).

**정답 위치**: `single_choice` a 2 · b 2 · c 3 · d 3 / `true_false` o 1 · x 2.

**정답 길이 분포**(A-1 대응 — §7-1 측정표): 정답이 최장인 문항 **3/10**(우연 기대치 2.5), 문항 내 최대·최소 비 **최대 1.33배**.

**정답 종결부 분포**(F-2 대응 — §9-2): `next_prompt_choice` 5문항 전건에서 "정리·정함"으로 닫는 선택지가 **정답 1 + 오답 1 = 2/4**. 종결 동사로는 정답이 갈리지 않습니다.

---

## 3. 사용한 `concept_tags` 전체 목록 (34개, 개정에서 변경 없음)

`mlops.ab-testing` · `mlops.ai-code-review` · `mlops.async-serving` · `mlops.batch-vs-realtime` · `mlops.branch-and-pr` · `mlops.ci-cd` · `mlops.containerization` · `mlops.data-drift` · `mlops.deployment-pipeline` · `mlops.event-loop-blocking` · `mlops.experiment-tracking` · `mlops.git-workflow` · `mlops.inference-api` · `mlops.inference-optimization` · `mlops.inference-runtime` · `mlops.io-filtering` · `mlops.latency-throughput-cost` · `mlops.logging-tracing` · `mlops.model-lineage` · `mlops.model-loading` · `mlops.model-registry` · `mlops.model-serialization` · `mlops.observability` · `mlops.offline-online-gap` · `mlops.online-evaluation` · `mlops.onnx` · `mlops.pii-protection` · `mlops.prompt-injection` · `mlops.quantization` · `mlops.reproducibility` · `mlops.retraining-pipeline` · `mlops.serving-modes` · `mlops.tail-latency` · `mlops.training-serving-skew`

향후 `curriculum.json`의 `key_concepts` 승격 입력으로 씁니다.

---

## 4. 설계 의도

### 계산 문제 배제

지연 시간 계산·처리량 산식·양자화 절감량 계산 같은 **손계산 문항은 하나도 없습니다.** 8개 `concept_check`는 전부 운영 판단의 근거를 묻습니다 — 001 배치·실시간을 가르는 기준 / 004 AI가 쓴 PR에서 사람만 확인할 수 있는 것 / 011 레지스트리가 아니면 대신할 수 없는 것 / 012 양자화가 팔고 사는 것 / 014 로그로는 못 답하고 tracing이 있어야 답하는 질문 / 003·013·017(OX).

### `true_false` 3문항 — 얕게 스치는 소재

- **003 브랜치와 PR**(2장 §3) — "CI가 있으니 main 직접 커밋과 같다" → 거짓
- **013 ONNX의 위치**(6장 §2) — "형식이고 속도는 런타임이 만든다" → 참(유일한 `o` 정답)
- **017 PII 보호**(8장 §2) — "원문 로그 + 접근 권한이면 충분" → 거짓

브랜치와 PR은 목차 2장 `subs[2]`에 실재하는 소재입니다(심사 C-2 확인). 사양서의 OX 소재 목록은 "예:"로 열거된 예시이고 장별 커버리지 균등은 명시 요구라, 커버리지를 우선한 대체입니다(§6-5).

### 블록배치 7문항 — 오답 블록 = 운영에서 실제로 터지는 실수 (개정 반영본)

| id | 소재 | 심는 오개념(오답 블록) |
|---|---|---|
| 005 추론 API 골격 | 모듈 최상단 1회 로딩 · `POST` · 확률 반환 | `pickle.load("경로문자열")`(파일 객체 대신 경로 → 즉시 실패) · `@app.get`(로컬은 통과하나 프록시가 본문 폐기 + OpenAPI `requestBody` 달린 GET) · `predict()` 라벨 반환(임계값 조정 불가 + numpy 직렬화 실패) |
| 006 직렬화 | 모델 + 전처리기를 한 번들로 | **모델만 저장** · **통계값(`mean`·`std`)만 따로 저장** ← 개정: 인자 순서 반전(기계적 실수)에서 스큐 축 두 번째 오답으로 교체 |
| 007 비동기 | `await` 비동기 클라이언트 + `run_in_threadpool` | 동기 블로킹 `requests.get`을 async 핸들러 안에 · CPU 바운드 추론을 이벤트 루프에서 직접 호출 |
| 009 서빙 스큐 | 저장된 전처리기를 `transform`만 | 서빙에서 `StandardScaler().fit_transform` · 번들에서 꺼낸 전처리기에 다시 `fit_transform` |
| 010 실험 추적 | run 안에 params + metric + model | **`set_tag`로 파라미터 기록**(정렬·필터 불가) ← 개정: `print`(허수)에서 교체 · run 밖 `joblib.dump`(계보 단절) |
| 016 입출력 필터 | 입력 필터 → 해시 로깅 → 출력 필터 | 입력에 출력 필터(인젝션 미탐) · 원문 로깅(PII 유출) · `answer.startswith("죄송")`(증상 기반 필터) |
| 018 CI 단계 | lint→test→build→smoke→deploy | **스모크 테스트를 이미지 빌드 앞에**(돌릴 대상 없음) · **빌드를 린트 앞에**(오타 하나에 빌드 시간 낭비) ← 개정: 배포를 검증 앞에 둔 두 오답에서 교체 |

`ai_code_verification` 3문항(007·009·016)은 전부 `stimulus.intentional_error: true`로 결함 있는 AI 작성 코드를 먼저 보여 준 뒤 그 결함을 없앤 코드를 조립하게 합니다. 세 결함 모두 **에러 없이 통과하는 종류**(동시 요청에서만 발현 / 성능만 조용히 하락 / 필터 우회)입니다.

**셸·Dockerfile·YAML 소재는 전부 회피**했고, 7개 `full_solution`·3개 `stimulus.code` 전부 `ast.parse()` 통과를 실행 검증했습니다.

### `next_prompt_choice` 5문항 — 운영 장애 상황

| id | 상황 | 정답의 형태 | 오답 계열 |
|---|---|---|---|
| 002 | 배포 후 **p99만** 180ms→1.4초 | 꼬리 지연 원인 후보 분해 + 지표별 구분 순서 | 진단 없는 전면 최적화 · 타임아웃/재시도로 알림 지우기 · 원인 단정 롤백 |
| 015 | **드리프트 알림**, 라벨 2주 지연 | 사용자 변화 vs 데이터 사고를 가르는 흔적·순서 | 라벨 없는 재학습·자동 승격 · 임계값 상향 · "모델이 낡았다" 단정 |
| 020 | 오프라인 AUC $0.91$ → **서빙만 낮음**(졸업) | 학습→서빙 경로를 단계로 나눠 갈린 지점 특정 | 데이터 증량 재학습 · 임계값으로 숫자 맞추기 · 무관한 캐시·배치 |
| 008 | 컨테이너는 뜨는데 **예측이 전부 0.5** | 요청 파싱·전처리·모델 세 지점 값 확인 절차 | 재학습·재배포 · 자원 증설 · "캐시 때문" 단정 |
| 019 | **A/B에서 신모델이 초반에만** 좋음 | 신규성 효과·조기 판정·배정 불균형·외부 요인 구분 | 초기 결과로 전량 전환 · 원인 모른 채 종료 · 사후 지표 갈아타기 |

오답은 네 계열로 심었습니다 — ① 진단 없는 개선 ② 증상만 지우기 ③ 원인 이미 단정 ④ 지표·범위 갈아타기. **개정에서 네 계열 모두 "잘못된 방향으로 똑같이 상세한 절차를 제시하는" 형태로 다시 썼습니다**(§7-1).

### 타 과목과의 소재 중복 회피

드리프트·서빙·양자화·가드레일·CI/CD·A/B는 mlops 전담이고, dl(어텐션·학습 실패)·llm(RAG 평가·환각·도구 오호출) 소재는 쓰지 않았습니다. `deep-learning.json`·`llm-agent.json`과 실제 대조 결과 dl과 겹치는 concept-slug 0건, llm과 `prompt-injection` 1건이며 소재는 다릅니다 — llm 쪽(`quiz-llm-context-engineering-5-001`)은 프롬프트 조립의 지시/데이터 분리, mlops 016은 필터를 모델 호출 앞뒤 어디에 세우고 로그에 원문을 남기지 않는 문제입니다.

---

## 5. `hint_md` 설계 기준 (개정에서 전면 재점검 — 심사 D-3)

블록배치 7문항의 힌트를 **개념 방향만 제시하고 API 시그니처·배제 근거는 주지 않는다**는 기준으로 통일했습니다. 힌트 하나가 오답 하나 이상을 무력화하지 않도록, 여러 슬롯을 동시에 겨냥하던 힌트는 한 지점으로 좁혔습니다.

| id | 개정 전 문제 | 개정 후 힌트가 겨냥하는 것 |
|---|---|---|
| 005 | 슬롯 3개 중 2개의 정답 방향을 직접 지시 | 임계값 조정 가능성(s3 개념)만 |
| 006 | 두 문장이 오답 2개를 1:1 무력화(`dump` 인자 순서까지 명시) | "파일 하나로 예측을 재현하려면 무엇이 필요한가"(개념) |
| 007 | 두 슬롯의 해법을 모두 서술 | "기다리는 동안 무엇을 붙잡고 있는가"(원인 방향) |
| 009 | "그 한 건으로 평균과 표준편차를 다시 구하면?" — 정답을 거의 확정 | "모델이 본 적 있는 기준은 어느 쪽인가" |
| 010 | 필요한 세 요소를 모두 열거 | "두 달 뒤 무엇에 답해야 하는가"(목적) |
| 016 | 필터 위치와 로깅 처리 둘 다 지시 | 필터 위치(s1)만 |
| 018 | 두 오답의 배제 근거를 각각 제공 | 실패 비용 축 하나(두 번째 오답만 겨냥) |

---

## 6. 사양서 대비 편차와 근거

1. **N=1 블록배치의 `distractors`를 2개로** (006 · 009 · 018) — 단언 7의 `오답 수 = N`을 따르면 2지선다가 되어 변별이 죽습니다. 사양서 §2가 명시 허용한 편차입니다(참조 UI = 정답 1 + 오답 2). 나머지 4문항(005·007·010·016)은 오답 수 = N을 지켰습니다.

2. **`block_placement`에 `static_output`·`reveal_on_complete` 미포함** — 사양서 §2가 규정한 4필드를 따랐습니다. notebook.v1 단언 중 **단언 8만 미적용**이고 5·6·7·9·10은 충족합니다. API 골격·필터 파이프라인처럼 실행 출력이 없는 코드가 다수라, 게이트를 맞추려 출력을 지어내면 "현실적 `static_output`만 허용" 규율과 충돌합니다.

3. **`options`를 빈 배열로 둠(블록배치 7문항)** — `block_placement`에는 선택지가 없습니다. 키를 생략하는 대신 `[]`로 두어 필수 키 존재를 지켰습니다.

4. **3장 3문항 · 10장 1문항** — 사양서가 블록배치 소재로 지목한 세 가지(엔드포인트 골격·직렬화·비동기)가 모두 3장 §1~§3의 별개 절입니다(상한 3 이내). 나머지 8개 장은 정확히 2문항씩입니다.

5. **OX를 이미지 레이어·feature store 대신 브랜치와 PR에 배정** — 사양서 후보 5개를 그대로 쓰면 4·5·8장이 3문항이 되고 2장이 1문항으로 떨어집니다. 커버리지 균등이 명시 요구인 반면 OX 소재 목록은 예시이므로 커버리지를 우선했습니다. 미출제 절(이미지 레이어 4장 §2 · feature store 5장 §5 · 워크플로 오케스트레이션 5장 §4 · TensorRT 6장 §3 · vLLM 6장 §4 · 프롬프트 인젝션 방어 8장 §3 · 재학습 파이프라인 9장 §2)은 레슨 저작 후 **1순위 보강 대상**입니다.

6. **10장 `bound_section`을 `full-cycle`로 신설** — 10장은 목차에 `subs[]`가 없어 절번호 1, slug는 장 제목에서 유도했습니다. 레슨 저작 시 재확인이 필요합니다.

---

## 7. 개정 이력 — 1차 사전 심사 반려 11건 대응

심사서: `_workspace/content/qa/review-mvp-mlops.md`(판정 FAIL · 치명 3 · 변별 5 · 정합 3).

### 7-1. A-1 [치명] 길이 텔레그래핑 — `single_choice` 10문항 전면 재작성

심사 지적: 10/10에서 정답이 최장이고 오답 평균 대비 최대 **5.04배**. 정답 위치는 분산했으나 **형태 축이 고정**되어 stem을 읽지 않고 "가장 길고 열거된 것"만 골라도 만점.

**수정 방향은 정답을 줄이는 쪽이 아니라 오답을 늘리는 쪽으로 잡았습니다** — 심사 권고대로, `next_prompt_choice`가 측정하려는 "좋은 프롬프트의 구조"를 훼손하지 않기 위해서입니다. 각 오답의 `explanation_md`에만 있던 정교한 근거를 `body_md`로 끌어올려, **잘못된 방향으로 똑같이 상세한 절차를 제시하는** 형태로 다시 썼습니다(예: 원인을 단정한 채 그 단정 아래 하위 조치를 3개 열거하는 오답).

문항 간 패턴 반복(정답이 전부 "A·B·C·D로 나누고 정리해줘" 형태)도 함께 깼습니다 — 이제 오답도 동일하게 열거 구조를 갖기 때문에 "열거된 것 = 정답" 휴리스틱이 작동하지 않습니다.

**개정 후 측정 결과**(빌드 시 자동 산출, `max/min > 1.5`면 빌드 실패하도록 단언 삽입):

| id | 정답 | 정답 길이 | a | b | c | d | max/min | 정답이 최장 |
|---|---|---|---|---|---|---|---|---|
| ...-2-001 | d | 78 | 78 | 86 | 82 | 78 | 1.10 | |
| ...-3-002 | b | 91 | 80 | 91 | 82 | 89 | 1.14 | ● |
| ...-5-004 | c | 78 | 82 | 64 | 78 | 69 | 1.28 | |
| ...-1-008 | c | 80 | 74 | 74 | 80 | 77 | 1.08 | ● |
| ...-2-011 | b | 49 | 55 | 49 | 48 | 42 | 1.31 | |
| ...-1-012 | a | 65 | 65 | 69 | 61 | 69 | 1.13 | |
| ...-1-014 | d | 39 | 42 | 41 | 43 | 39 | 1.10 | |
| ...-2-015 | c | 77 | 74 | 66 | 77 | 75 | 1.17 | ● |
| ...-3-019 | d | 78 | 79 | 67 | 73 | 78 | 1.18 | |
| ...-1-020 | a | 80 | 80 | 69 | 61 | 81 | 1.33 | |

**최대 편차 5.04배 → 1.33배**(목표 1.5배 이내 충족). **정답이 최장인 문항 10/10 → 3/10**(우연 기대치 2.5/10). 정답이 최단인 문항도 0/10이라 "가장 짧은 것"이라는 반대 신호도 생기지 않았습니다. *(표는 rev2 수정분 반영값입니다 — 011은 §9-1로 문항 구조가 바뀌었고 002·015·019·020은 오답 하나씩이 §9-2로 교체됐습니다.)*

### 7-2. A-2 [치명] `016` 모범답안 크래시 — 슬롯 토큰만 교체

`sha256(user_text)`는 `TypeError: Strings must be encoded before hashing`으로 매 요청 실패하고, 인코딩해도 반환값이 hash 객체라 로그에 `<sha256 ... object at 0x...>`가 찍힙니다. 심사 지적을 재현 확인한 뒤 슬롯 s2 정답 토큰을 다음으로 교체했습니다.

```
logger.info("request_hash=%s len=%d", hashlib.sha256(user_text.encode()).hexdigest()[:12], len(user_text))
```

**실제 실행 검증**: `request_hash=edb8c75b86a3 len=25` — 정상 문자열 출력 확인. `007`이 `client`를 stem에서 선언한 선례에 맞춰 stem에 "(`hashlib`은 이미 import돼 있습니다.)"를 명시했고, 해설에 `encode()`→`hexdigest()` 두 단계가 왜 필요한지를 넣어 이 토큰 자체가 학습 지점이 되게 했습니다.

심사가 "7문항 중 설계 완성도가 가장 높다"고 평가한 **슬롯 교차 배치(`input_filter`/`output_filter` × `user_text`/`answer`)와 오답 블록 3종은 그대로 두었습니다.**

### 7-3. A-3 [치명] `005` 해설이 일어나지 않는 기제를 진술

심사가 FastAPI 0.120.1로 실측한 대로 `@app.get`으로 바꿔도 `features: list[float]`는 쿼리 문자열이 되지 않습니다(본문 파싱 유지). **저작 측에서도 프로젝트 환경으로 재확인했습니다** — `GET ?features=1&features=2` → 422, `GET` + JSON 본문 → 200, OpenAPI에 `requestBody` 달린 `GET` 생성됨.

심사가 제시한 두 갈래 중 **(나) 기각 근거를 사실에 맞게 재구성**을 택했습니다. `@app.get` 오답은 "AI가 실제로 자주 쓰는, 로컬에서만 맞는 코드"로서 이 문항의 다른 결함들(에러 없이 통과하는 종류)과 결이 같기 때문입니다. 해설에서 "쿼리 문자열에 실린다 → 캐시·로그에 남는다"를 삭제하고 다음으로 교체했습니다.

> 프록시·CDN·일부 HTTP 클라이언트가 `GET` 요청의 본문을 보장하지 않고 버리며, 생성되는 OpenAPI 문서에 `requestBody`가 달린 `GET`이 남아 클라이언트 코드 생성기와 API 게이트웨이가 이를 처리하지 못한다 — **로컬에서만 맞는 코드**.

`pickle.load("경로문자열")`이 즉시 실패한다는 점도 해설에 명시해, 세 오답의 실패 방식(즉시 실패 / 로컬만 통과 / 운영 제약)이 서로 다르다는 것이 드러나게 했습니다.

### 7-4. 허수 오답 교체 5건 (A-4~A-6 · A-8 · A-9) — A-1과 동시 진행

심사 D-1 권고대로 길이 균등화와 **한 번에** 처리해, 늘어난 오답이 다시 허수가 되지 않게 했습니다.

- **A-4 `011`** — 오답 3개(학습 속도·파일 용량·GPU 메모리)가 소재부터 무관해 해설 스스로 "무관합니다"라고 적던 문제. 오답을 실무에서 실제로 나오는 세 반론으로 교체 — ① 파일명에 날짜·커밋 해시를 넣어 관리 ② MLflow run이 있으니 중복 ③ 컨테이너 이미지 태그가 곧 모델 버전. **재료는 rev2 재심사에서 "훌륭하고 전부 실무 실재"로 통과했으나, 이때 함께 바꾼 stem이 새 결함을 만들어 rev2에서 재설계했습니다 — §9-1.**
- **A-5 `012`** — 허수 오답 2개를 양자화 주변의 실제 오개념으로 교체: **혼합 정밀도 학습과 혼동**(학습 단계) · **프루닝과 동일시**(가중치 제거) · **"양자화는 공짜"**(반올림 오차 누적 무시). 정답 문면도 심사 지적대로 "메모리·지연을 얻습니다" → "메모리 사용량과 지연의 **절감**을 얻습니다"로 고쳐 거래 방향을 확정했습니다.
- **A-6 `014`** — 관측 대상 밖 소재였던 `c`(모델 파일 크기)를 "피처 조회 서비스의 시간대별 평균 응답 시간"으로 교체. 이제 오답 3개가 모두 **관측 가능하되 요청 관통이 불필요한** 질문이라, 판단이 "관측 가능한가"에서 "요청 하나를 따라가야 하는가"로 좁혀집니다.
- **A-8 `006`** — 교육 목표(서빙 스큐)와 무관한 기계적 실수였던 인자 순서 반전을 **통계값(`mean`·`std`)만 따로 저장**으로 교체. 실무에서 실제로 나오고, 서빙 쪽이 변환 공식을 다시 구현해야 하며 범주형 인코더처럼 숫자로 담기지 않는 처리는 재현할 수 없어 여전히 스큐를 만듭니다. 힌트에서 `dump` 인자 순서 정보도 제거했습니다(§5).
- **A-9 `010`** — `with mlflow.start_run()` 안에서 아무도 고르지 않을 `print`를 **`mlflow.set_tag("params", {...})`** 로 교체. 실행은 되지만 문자열 메타데이터라 run을 파라미터 축으로 정렬·필터할 수 없어, "실행은 되는데 나중에 비교가 안 되는" 문항 취지와 정확히 맞습니다.

### 7-5. A-7 `018` — 단일 원칙으로 두 오답이 동시 배제되던 문제

오답 두 개가 모두 "deploy를 검증 앞에" 형태라 실질 1지선다였습니다. **배포 위치는 세 후보 모두 마지막으로 고정**하고 앞쪽 검증 단계들 사이의 순서로 변별을 옮겼습니다.

- 정답 `["lint", "unit-test", "build-image", "smoke-test", "deploy"]`
- 오답 ① `["lint", "smoke-test", "unit-test", "build-image", "deploy"]` — 스모크 테스트를 빌드 앞에(돌릴 이미지가 없음)
- 오답 ② `["build-image", "lint", "unit-test", "smoke-test", "deploy"]` — 빌드를 린트 앞에(오타 하나에 빌드 시간 낭비)

두 오답이 서로 다른 원칙(산출물 의존 / 실패 비용)에 걸리므로 하나를 지워도 다른 하나가 남습니다. stem에 "세 후보 모두 배포를 마지막에 두었습니다"를 명시해 판단 축을 앞쪽으로 옮겼고, 힌트는 두 번째 오답 하나만 겨냥하도록 좁혔습니다.

### 7-6. A-10 `009` — 고친 코드가 stimulus보다 짧아 예측이 사라지던 문제

`full_solution`에 예측 줄을 넣어 stimulus와 대응시켰습니다.

```
x = bundle["scaler"].transform([features])
score = bundle["model"].predict_proba(x)[0][1]
```

`bundle["model"]`이 실제로 쓰이므로 "번들은 로드했는데 모델은 안 쓴다"는 어색함도 사라졌습니다. **길이 스펙트럼(2줄·슬롯 1)을 유지하기 위해** 번들 로드 줄은 stem에서 `007`과 같은 방식으로 선언했습니다("`bundle`은 모듈 최상단에서 `joblib.load`로 읽어 둔 모델·전처리기 번들입니다"). stimulus의 첫 줄(`scaler = StandardScaler()`)이 사라지는 것이 이 문항의 교육 지점이므로, 남는 두 줄이 stimulus의 2~3줄과 정확히 대응합니다.

### 7-7. A-11 `004` — stem이 오답을 이미 배제하던 문제

stem이 "로컬에서도 정상 실행됩니다"라고 못박은 뒤 오답 `b`가 "로컬에서 에러 없이 실행되는지"였습니다. 심사 권고대로 **"테스트가 통과했더라도 줄·분기 커버리지가 충분한지 재본다"**로 교체했습니다. 통과 사실과 양립하면서, "같은 전제 위에서 테스트를 늘리는 일"이라 전제 확인보다 후순위임을 실제로 판단해야 합니다.

### 7-8. 심사 B(사람 판단 필요) 항목 — 저작 측 조치

심사가 검수자 판단으로 넘긴 6건은 임의로 바꾸지 않았습니다. 다만 한 건은 저작 범위에서 다룰 수 있는 만큼만 손봤습니다.

- **B-2 해시가 PII 대책으로 충분한가** — 016 해설에서 해시를 무조건 안전한 처리로 단정하지 않도록 문면을 "조사에 필요한 **해시 앞자리와 길이**만 남깁니다"로 두고, 실제 토큰도 `[:12]`로 잘라 원문 대조 여지를 줄였습니다. **솔트 없는 해시가 저엔트로피 PII(전화번호·이메일)에서 역산 가능하다는 단서를 본문에 달지 여부는 검수자 결정으로 남깁니다** — 같은 장 017이 PII를 정면으로 다루므로 그쪽에 배치하는 편이 나을 수 있습니다.
- **B-1 MLflow 버전 정책**(`artifact_path` vs `name`) · **B-3 `features: list[float]` 시그니처 관용성** · **B-4 `018`의 `item_type`** · **B-5 `013` 재인 경계** · **B-6 미출제 절 보강 순위** — 커리큘럼 전체 기준선이 정해져야 하는 사안이라 현행 유지하고 여기 기록만 남깁니다.

---

## 8. 검증 기록 (개정 후 재실행)

빌드 시 자동 검사 + 산출 JSON에 대한 독립 재검을 모두 통과했습니다.

- `id` 20개 전역 유일 · `quiz-mlops-{chapter-slug}-{절번호}-{nnn}` 정규식 일치
- `item_type`·`answer_format`·`difficulty` enum 실재 / `concept_tags` 전부 `mlops.` 접두 1개 이상
- **게이트 18**: `correct:true` 정확히 1개 · 모든 option에 `explanation_md` 존재 · 종합 `explanation_md` 존재
- **게이트 21**: `true_false` option id가 `o`·`x` 정확히 2개
- **블록배치**: `full_solution` 7건 `ast.parse()` 통과 · `block_split.blocks == slots[].answer` · 모든 블록이 `full_solution` 안에 정답 순서대로 실재(단언 6) · 오답 블록이 정답 블록·`full_solution`과 겹치지 않음 · 난이도 전부 `medium`(단언 7) · 오답 수 = N(N=1이면 2)
- `stimulus.code` 3건 `ast.parse()` 통과 · `intentional_error: true`
- 어체: 반말 서술체 검출 **0건** · 달러 없는 생짜 TeX **0건**
- **A-1 길이 단언**: 문항 내 max/min 최대 **1.28**(빌드 단언 `<= 1.5`) · 정답이 최장인 문항 **3/10**
- **A-2 실행 검증**: 수정한 로깅 줄을 실제 실행 → `request_hash=edb8c75b86a3 len=25`, hash 객체 노출 없음
- **A-3 실측 재확인**: FastAPI 0.120.1에서 `GET ?features=...` → 422, `GET` + 본문 → 200, OpenAPI `requestBody` 존재 → 해설을 이 사실에 맞춰 재작성
- 장별 문항 수 ≤ 3 · 10개 장 전부 커버 · 유형 배분 8/7/5 · 블록배치 길이 스펙트럼 3/2/2 유지

> 시드 경로 밖(`assessments/mvp-subjects/`)에 두는 이유: `backend/scripts/seed.py`의 `discover_assessment_banks()`가 `assessments/*.json`을 비재귀로만 스캔하고, 레슨이 없어 `binds_lesson`/`bound_section` 실존 게이트(G20)를 통과할 수 없기 때문입니다. 레슨 저작 후 각 레슨 디렉토리 `assessment.json`으로 이관합니다.

---

## 9. 개정 이력 — rev2 재심사 대응 (잔여 반려 2건 + 비차단 2건)

심사서 §E~§J. 판정 **FAIL(국소)** — rev1 반려 11건 중 9건 완전 해소, 18/20 문항 큐 이관 가능. 잔여 2건은 **rev1에서 제거한 결함(길이 축)이 다른 축으로 옮겨 붙은** 형태였습니다.

### 9-1. F-1 [반려] `011` — stem 재구성이 측정 대상을 바꿈

rev1 수정에서 오답 재료(세 반론)는 심사자가 "훌륭하고 전부 실무 실재"로 통과시켰지만, 함께 바꾼 stem("반론이 아닌 것을 고르라")이 새 결함을 만들었습니다. 오답 셋이 전부 "…필요 없습니다 / 해결돼 있습니다 / 중복일 뿐입니다"로 닫고 정답만 "…정하지 못합니다"로 닫아, **문장의 어조만 분류하면 풀렸습니다.** 질문이 지식에서 독해로 바뀌어 확보한 재료가 채점에 기여하지 않는 상태였습니다.

심사 권고대로 **세 반론을 stem으로 올리고 선택지를 동일 형태로 재작성**했습니다.

- stem: 세 반론 A(파일명에 날짜·커밋 해시) · B(MLflow run) · C(이미지 태그)를 시나리오로 제시 → **"세 방식은 각각 계보의 일부를 실제로 담고 있습니다. 셋 다 담지 못하는 것은 무엇일까요?"**
- 선택지 4개를 **전부 명사구 종결**로 통일 — 생성 시점 기록 / 상태 포인터 / 값의 묶음 / 공용 저장 위치. "충분함 주장 vs 결핍 진술"로 갈리는 어조 차이가 사라졌습니다(빌드 단언: 선택지에 `습니다` 종결 0건).

무엇보다 **오답 셋이 각각 A·B·C 중 무엇에 의해 무력화되는지가 갈립니다** — 세 반론을 실제로 읽고 각각이 무엇을 담는지 판단해야 풀립니다.

| 선택지 | 무력화하는 반론 | 근거 |
|---|---|---|
| a 생성 시점 기록 | **A·B** | 파일명의 커밋 해시와 run 메타데이터가 이미 담음 |
| b 상태 포인터 (정답) | — | 셋 중 어느 것도 "지금 무엇이 쓰이는가"에 답하지 못함 |
| c 값의 묶음 | **B** | MLflow run이 정확히 이걸 위해 있는 도구 |
| d 공용 저장 위치 | **A·C** | 공유 스토리지와 이미지 레지스트리가 이미 제공 |

종합 해설도 질문을 되풀이하지 않도록 다시 썼습니다 — A·B·C가 각각 무엇을 담는지 짚고 나서 셋의 공통 공백이 왜 상태 포인터인지를 설명하는 순서입니다. 정답은 최장이 아니며(a 55 > b 49) 문항 내 비는 1.31입니다.

### 9-2. F-2 [반려] `next_prompt_choice` 5문항 — 종결 동사 텔레그래프

길이 축을 지웠더니 신호가 종결 동사로 옮겨 갔습니다 — 5/5에서 정답만 *정리·정함*을 요청하고(정리해줘 / 정해줘) 오답은 전부 *산출물 생성*을 요청했습니다(만들어줘 / 짜줘 / 써줘 / 넣어줘 / 돌려줘).

심사는 3건 이상이면 상관이 끊긴다고 했으나 **5문항 전부**를 손봤습니다 — 뱅크 단위 패턴을 완전히 없애기 위해서입니다. 각 문항에서 오답 하나를 **"잘못된 범위의 정리 요청"** 으로 바꿨습니다. 종결부는 정답과 같게 하되, **stem이 반박하는 거짓 전제를 명시한 뒤 그 전제 아래에서만 범위를 좁히는** 형태입니다(J-2 요구: 종결부만 맞추고 내용이 합리적이면 정답 유일성이 흔들림).

| id | 교체한 오답 | 거짓 전제 절 | stem의 반박 | 오답 계열(유지) |
|---|---|---|---|---|
| 002 | d | "새 모델이 무거워서 생긴 문제이니" | 평균 지연은 92ms 그대로 | 원인 단정 |
| 008 | d | "같은 값이 나오는 건 응답 캐시가 재사용되기 때문이니" | 확인 한 번이면 갈리는데 건너뜀 | 원인 단정 |
| 015 | b | "이 정도 분포 이동은 정상 범위이니" | 라벨이 없어 성능 영향 미확인 | 증상 지우기 |
| 019 | c | "전환율로는 결론이 나지 않으니" | 사후 지표 갈아타기 | 범위 갈아타기 |
| 020 | c | "오프라인과 비슷해 보이도록 임계값을 옮길지" | 순위가 무너진 상황이면 지표만 가려짐 | 숫자 맞추기 |

**결과: 5문항 전건에서 "정리·정함" 종결이 정답 1 + 오답 1 = 2/4** (빌드 단언으로 고정 — 정답만 정리형이면 빌드 실패). 오답 계열 4종(진단 없는 개선 · 증상 지우기 · 원인 단정 · 범위 갈아타기)은 그대로 유지했고, 각 오답의 `explanation_md`도 "형태는 정답과 같지만 전제가 틀렸다"를 명시하도록 다시 썼습니다.

### 9-3. G-1 [비차단] `006` 통계값 저장 오답의 해설 — ddof 불일치를 중심으로

심사 지적 두 가지를 **저작 측 실측으로 재확인**했습니다(sklearn 1.6.1 / pandas 2.3.2).

```
scaler.scale_ (ddof=0) : [ 0.9612  5.1264 19.9931]
X.std()       (ddof=1) : [ 0.9636  5.1393 20.0432]     ← 값이 다름
mean 일치: True · X.std() 반환형: Series(컬럼별 벡터)
```

- 부정확했던 **"숫자 두 개로 담기지 않는"** 문면을 삭제했습니다 — `X_train`이 DataFrame이면 `.mean()`·`.std()`는 컬럼별 벡터라 컬럼마다 다른 처리도 상당 부분 담깁니다. 오답을 실제보다 무르게 그려 반박의 힘을 빼고 있었습니다.
- 대신 **ddof 불일치를 기각 근거의 중심**에 놓았습니다: pandas `.std()`는 표본 표준편차(`ddof=1`)인데 `StandardScaler.scale_`은 모표준편차(`ddof=0`)이므로 **저장하는 순간 이미 학습 때와 다른 스케일**이 됩니다(평균은 일치). "재현이 번거롭다"가 아니라 **에러 없이 조용히 틀린다** — 이 문항이 가르치려는 서빙 스큐의 정의 그 자체입니다. 학습자가 "숫자만 옮겨 적으면 되지 않나"라고 생각하는 지점을 정면으로 칩니다.
- 범주형 인코더 논거는 보조로 남겼습니다(평균·표준편차로는 표현되지 않는 변환).

### 9-4. G-2 [비차단] `010` MLflow 필터링 주장 — 검증 가능한 선으로 하향

심사 J-3이 "**mlflow 실행 환경에서 확인한 뒤** 고치라, 확인 없이 고치면 반대 방향의 부정확이 될 수 있다"고 했습니다. **프로젝트 환경에 mlflow가 설치돼 있지 않아 실행 검증을 하지 못했으므로**(`mlflow: NOT INSTALLED` 확인), 심사 권고의 두 번째 갈래를 택해 **확인 불가한 수치 비교 주장을 삭제**했습니다.

- 삭제: "`max_depth`가 8 이상인 run 같은 조건으로 거를 수 없고" — MLflow가 params도 문자열로 저장하고 `params.*` 비교가 사전식일 수 있다면 `log_params`를 써도 성립하지 않아, 두 선택지를 가르는 근거가 되지 못합니다.
- 교체: **키별 구조화 컬럼 vs 하나의 불투명한 문자열 덩어리** — `set_tag("params", {...})`는 값 전체를 태그 하나에 넣어 run 목록에 `max_depth`·`n_estimators` 컬럼이 생기지 않고, `log_params`는 키마다 컬럼을 만들어 스무 번의 실행을 나란히 놓고 볼 수 있게 합니다. 저장 구조의 차이라 버전·검색 의미론과 무관하게 성립합니다.

이 건은 **B-1(MLflow 버전 정책 `artifact_path` vs `name`)과 함께 검수자가 실제 환경에서 확인**해 주셔야 합니다. 확인 후 더 강한 근거로 올릴 여지는 남아 있습니다.

### 9-5. 리더 정정 반영

`016`의 `static_output` 대조 요청은 대상이 존재하지 않아(이 뱅크의 `block_placement`는 `content-schema.md` §10대로 4필드만 재사용 — §6-2) 수행하지 않았습니다. 심사 I-1에서 슬롯 교차 판단 유지와 해설↔실측 실패 모드 일치가 확인됐습니다.

### 9-6. rev2에서 건드리지 않은 것 (심사 통과분)

`016` 슬롯 교차 배치 · `005` 새 기각 근거(프록시 본문 폐기 + OpenAPI `requestBody`) · `018` 두 오답의 원칙 분리 · `009` stimulus 대응 · `004` 커버리지 오답 · `012` 세 오답 축 · `014` 오답 계열 · 힌트 7건 · 장 커버리지 10장 · 유형 배분 8/7/5 · 블록배치 길이 스펙트럼 3/2/2 — 전부 원형 유지했습니다.

### 9-7. rev2 검증 기록

- 게이트 전건 재통과: `id` 유일·정규식 · enum · 정답 유일성 · 모든 option `explanation_md` · OX id(`o`/`x`) · `full_solution` 7건 + `stimulus` 3건 `ast.parse()` · `block_split ↔ slots ↔ full_solution` 순서 정합 · 오답 블록 비중복 · 반말 0건 · 생짜 TeX 0건
- **길이 재측정**: 정답이 최장 **3/10** 유지 · 최대 max/min **1.33**(빌드 단언 ≤1.5)
- **F-2 빌드 단언 신설**: `next_prompt_choice` 전건에서 정답이 "정리·정함" 종결이고 같은 종결의 선택지가 2개 이상 — 미달 시 빌드 실패
- **F-1 빌드 단언 신설**: `011` 선택지에 `습니다` 평서문 종결 0건(명사구 통일)
- **G-1 실측**: sklearn `scale_`(ddof=0) vs pandas `.std()`(ddof=1) 값 불일치 · 평균 일치 · `.std()`는 컬럼별 Series
- **G-2**: mlflow 미설치 확인 → 수치 비교 주장 삭제, 저장 구조 주장으로 하향
