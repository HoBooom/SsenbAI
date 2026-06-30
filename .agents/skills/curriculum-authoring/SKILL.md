---
name: curriculum-authoring
description: "SsenbAI 학습 콘텐츠 저작 표준 — 트랙×레벨 커리큘럼 정렬, 개념+실습 통합 레슨 구조, 코드 셀 classification 태깅, 난이도 3종(Easy/Medium/Hard) 변형 설계, 골든 출력 저작 원칙, 의도적 에러 셀. 레슨·코스·셀 저작, 커리큘럼 콘텐츠 작성, 난이도 변형, 학습 콘텐츠 초안 작성 시 반드시 이 스킬을 사용. curriculum-author 전용."
---

# Curriculum Authoring — 학습 콘텐츠 저작 표준

교육적으로 탄탄하고 파이프라인(`content-pipeline`)을 통과하는 학습 콘텐츠를 저작하는 표준. SsenbAI의 기본 단위는 **좌측 개념 + 우측 실습(노트북 셀)** 의 통합 레슨이다(기획 F1).

> 핵심 원칙: 콘텐츠는 "읽고 끝나는 글"이 아니라 **학습자가 직접 돌려보며 체화하는 루프**다. 모든 개념은 우측 셀에서 실제로 실행·관찰되어야 한다. 개념 따로, 코드 따로는 실패다.

## 1. 커리큘럼 정렬 (트랙 × 레벨)

명세 §5의 매트릭스에 맞춰 콘텐츠를 배치한다:

- **공통 기초**: 파이썬/넘파이 → 텐서·자동미분 → 선형/로지스틱 회귀 → MLP → 학습 루프·최적화 → 평가 지표.
- **Researcher 트랙**: CV(CNN→Detection→Segmentation), NLP(RNN→Attention→Transformer→BERT/GPT), 생성/심화(VAE/GAN/Diffusion/NAS), 연구역량(논문 구현·재현).
- **Engineer 트랙**: 경량화·배포(ONNX/양자화/TensorRT/C++), 서빙(Triton/REST/gRPC), MLOps(버전관리·파이프라인·CI/CD), RAG(벡터DB·임베딩·LLM 운영).
- 레벨(L1 입문~L5 전문)을 명시하고, 선행 레슨을 전제로 점증적으로 쌓는다(앞 레슨의 개념을 뒤에서 재사용).

## 2. 레슨 구조

각 레슨 = 개념(좌) + 노트북(우, `Cell[]`). 정확한 JSON 스키마·파일 레이아웃은 **[docs/content-schema.md](../../../docs/content-schema.md)** 가 정본이다. 셀 모델: `id, type(code/markdown), classification, frameworks{numpy|pytorch|tensorflow}, difficulty변형`.

- **개념(좌)**: 텍스트·수식(KaTeX)·다이어그램. 각 섹션은 **이중 깊이**로 저작한다 — `easy`(직관/비유/그림, 수식 최소)와 `master`(수식 유도·논문 인용·내부 구현·엣지케이스) 두 본문을 **모두** 채운다. 깊이는 렌더 토글일 뿐 실행되지 않으므로 골든·캐시(cache_key)와 무관하다. 양쪽 모두 비어있지 않아야 한다(드물게 직관==엄밀이면 `depth_parity:false` 표기).
- **노트북(우)**: 셀을 학습 흐름대로 배열 — `import`/데이터 로딩(REAL) → 모델 정의 → 학습(SIMULATE) → 평가·시각화. 한 셀은 한 개념.
- **개념↔실습 정합**: 좌측에서 설명한 개념이 우측 셀에서 실제로 실행·관찰되도록 1:1로 잇는다.

## 2a. 코드 3프레임워크 동등 제시

모든 코드 셀은 **numpy · PyTorch · TensorFlow 세 프레임워크를 동등 탭으로 항상 병기**한다(`frameworks.{numpy,pytorch,tensorflow}`). 셋은 같은 학습 목표·같은 정답 동작을 갖되 코드는 실제로 다르게(numpy from-scratch / `torch.nn` / `tf.keras`) 작성한다 — 형식적 복붙 금지. 각 프레임워크는 다시 난이도 3종(§4)을 갖는다.

- 프레임워크는 cache_key 축이다(schema §0). 같은 논리 셀이라도 프레임워크별 골든이 따로 생성된다.
- 프레임워크별 `classification` 오버라이드 가능(예: numpy 변형은 REAL/DETERMINISTIC, pytorch/tf 변형은 SIMULATE). `golden_required`(SIMULATE만 true)는 프레임워크별 classification에서 파생한다.

## 3. 셀 classification 태깅 (명세 §3.1)

각 코드 셀에 올바른 분류를 부여한다 — 이것이 실행 엔진 라우팅과 비용을 결정한다:

| 분류 | 저작 시 용도 |
|------|------|
| **REAL** | import, 데이터 로딩, numpy 연산, shape 출력, matplotlib 시각화 — 샌드박스 실제 실행. 가볍고 안전하게 |
| **SIMULATE** | `model.train()`, forward/backward, 추론 루프, ONNX/TensorRT — LLM 시뮬레이션 |
| **HYBRID** | 데이터 준비(실제) + 학습(시뮬)이 한 셀에 섞임. 가능하면 셀을 분리해 단순화 |
| **DETERMINISTIC** | `summary()`, param/shape 계산 — 수식 엔진(LLM 0). 적극 활용해 비용 절감 |

저작 원칙: **DETERMINISTIC/REAL로 처리 가능한 것을 SIMULATE로 만들지 않는다.** shape·param·summary는 결정론 경로로 가게 설계하면 골든 생성·실행 원가가 낮아진다. 분류는 셀 기본값을 두되 **프레임워크별 오버라이드**가 가능하며(§2a), `golden_required`는 이 분류에서 파생되어 둘이 정합해야 한다(게이트 교차검증).

## 4. 난이도 3종 변형 설계 (Easy/Medium/Hard)

난이도는 가이드 양·빈칸 코드량으로 조절한다(기획 F1). 같은 학습 목표를 3단계로 변형한다:

| 난이도 | 가이드 | 코드 골격 |
|--------|--------|----------|
| **Easy** | 상세 설명 + 힌트 | 거의 완성된 코드, 핵심 1~2줄만 빈칸 |
| **Medium** | 핵심 개념만 안내 | 구조는 제공, 주요 로직 빈칸 |
| **Hard** | 목표만 제시 | 최소 스캐폴드, 학습자가 대부분 작성 |

- 3종은 **동일한 학습 목표와 동일한 정답 동작**을 가져야 한다(난이도는 비계의 양만 다름). 골든 출력은 난이도별로 별도 생성되지만 정답 셀의 본질 결과는 일관.
- 3종 모두 비어있지 않게 채운다 — 파이프라인 단계 2(난이도 완전성)에서 검증한다.

## 4a. 동적 HTML 시각화

개념을 체화시키는 **인터랙티브 시각화**를 `visualizations/`에 자체완결 `.html` 에셋으로 저작하고 `index.json`에 등록한다(인라인 HTML 문자열 금지). 개념 섹션의 `media`/viz의 `bound_section`으로 1:1 바인딩한다.

- 샌드박스: iframe `sandbox="allow-scripts"`만(no `allow-same-origin`, no top-navigation), **외부 네트워크/CDN 금지**(모든 코드 인라인).
- 디자인: 부모가 주입하는 Apple 디자인 토큰(CSS 변수)만 사용 — `var(--color-primary)` 등. **인라인 hex 금지**, 단일 블루 액센트, 8px 간격(`apple-design-system` 정합).

## 4b. 응용 예제·아키텍처 (모델 레슨 한정)

`is_model_lesson` 레슨(기초를 넘어선 실제 모델)은 `applied.json`에 **응용 예제 + 시스템 아키텍처**를 저작한다. 기초 레슨은 생략한다.

- `applied_example`: 문제 정의·데이터셋(출처/라이선스/splits)·해결 파이프라인(`pipeline[]`, `ref_cells`로 셀 연결)·`expected_outcome`(현실 지표 범위)·`references`.
- `architecture`: 구조화 `nodes`/`edges`(정본) + 파생 `mermaid`. 블록빌더 DAG·성능 예측기가 재사용한다.

## 5. 골든 출력 저작 원칙

표준 콘텐츠의 정답 셀은 골든 출력으로 고정되어 런타임 LLM 호출을 0으로 만든다. 저작 시:

- 정답 셀의 코드는 **결정론적**이게(고정 seed 전제). 같은 입력이 같은 골든을 내야 캐시·검수가 성립.
- 출력이 **현실적**이도록 설계: 데이터셋·모델에 맞는 합리적 지표(CIFAR-10 AlexNet ~80%대 등). 비현실적 기대값을 코드 주석/기대 출력에 박지 않는다 — 자동 정합성 게이트(단계 4)가 반려한다.
- 학습 곡선이 **연속**되도록 셀 순서를 설계(이어지는 학습 셀은 loss가 이어서 감소). VKS 상태가 누적됨을 전제로 셀을 배치.

## 6. 의도적 에러 셀 (디버깅 학습 — 교육적 핵심)

학습자가 디버깅을 배우도록 **의도적으로 버그가 있는 셀**을 둘 수 있다(명세 §3.4). 저작 시:

- 흔한 실수를 재현: 차원 불일치(shape mismatch), 미정의 변수, 잘못된 손실 함수 등.
- 셀 메타에 `intentional_error: true`를 표식한다 — 자동 게이트가 이를 정상 에러로 인식(아니면 단계 2/4에서 반려).
- 좌측 개념/이어지는 셀에서 **에러의 원인과 수정법**을 다룬다. 에러를 내고 방치하지 않는다.

## 7. 출력 형식 (검수-준비 산출물)

저작 결과는 `content-pipeline`이 소비할 수 있는 형태로 `_workspace/content/{track}/{lesson_slug}/`에 저장한다(트랙=ml/nlp/cv). 정확한 스키마는 [docs/content-schema.md](../../../docs/content-schema.md). 파일 세트:
- `lesson.json`(매니페스트+메타: track·level L1~L5·prerequisites·tags·`is_model_lesson`·content_version·status), `concept.json`(이중 깊이 섹션), `notebook.json`(셀×3프레임워크×난이도), `applied.json`(모델 레슨만), `visualizations/`(index.json+`.html`), `golden/`, `notes.md`.
- 새 레슨은 `_workspace/templates/lesson-template/`를 복사해 시작한다.
- 정답 셀에는 기대 동작을 명시하되 비현실적 수치는 박지 않는다(게이트가 보정·검증).
- 저작 노트(`notes.md`)에 분류·난이도·깊이(easy/master) 설계 의도를 1~2줄로 남겨 검수자가 빠르게 이해하게 한다.

## 후속 저작 (유지보수)

기존 레슨이 있으면 읽고 변경분만 수정한다 — 전면 재작성은 골든 재생성 비용을 키운다. "난이도 보완"은 해당 변형만, "최신 논문/뉴스 반영"은 해당 개념·셀만 갱신하고 `content_version` 증분이 캐시 무효화를 처리하게 한다.
