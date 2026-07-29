# 실행 엔진 노트

> 이 파일은 두 시대의 기록을 담는다. **§A는 현행 MVP(결정론 블록 검증 엔진)**,
> **§B는 P-Gate AI 컴파일러 골든 생성 기록(보존, 현행 코드와 무관)**이다.

---

# §A. MVP — 노트북 셀 typed output 계약 반영 (2026-07-29)

정본: `_workspace/contracts/notebook-cell-outputs.md` (tech-lead 확정). 담당 항목은 §7.3 engine.
**실행 0 불변** — LLM·샌드박스·WSS 경로를 만들지 않았다. 결정론 슬롯 매칭 + 정적 출력 반환 구조 유지.

## A.1 변경 요약

| 파일 | 변경 |
|---|---|
| `engine/app/schemas.py` | `OutputType`에서 `chart` 제거·`image` 추가 · `LegacyOutputType` 신설 · `Stream/Table/Image/Error Output` 판별 유니온(`CellOutputItem`) · `CellVariant.outputs` additive · `VerifyOutput`은 별칭으로 보존 |
| `engine/app/matcher.py` | `classify_output` 오탐 교정(§A.2) · `resolve_outputs` 신설(하위호환 seam 단일 지점) · `verify_placement`가 `resolve_outputs` 경유 |
| `engine/tests/test_matcher.py` | chart/table 테스트를 "폐기 확인"으로 전환 · 오탐 3종 회귀 테스트 · `resolve_outputs` 왕복 테스트 |
| `engine/tests/test_api.py` | typed outputs 왕복 · 미지원 type 거부(422) · null 키 미방출 단언 |
| `engine/tests/test_fixture_variants.py` | `outputs[0]["text"] == static_output` 단언을 `variant.get("outputs")` 유무로 분기 |
| `engine/tests/test_output_classification_corpus.py` | **신규** — 콘텐츠 전량 대상 분류 불변식 회귀 |

## A.2 채택한 error 판정 규칙 (프론트와 동일해야 함)

```python
_TRACEBACK_HEADER = "Traceback (most recent call last)"
_ERROR_LINE = re.compile(
    r"^\s*[A-Za-z_][A-Za-z0-9_]*(?:Error|Exception|Warning):", re.MULTILINE
)
```

TS 등가물(frontend/src/lib/verify.ts가 맞춰야 하는 정확한 형태):

```ts
const TRACEBACK_HEADER = "Traceback (most recent call last)";
const ERROR_LINE = /^\s*[A-Za-z_][A-Za-z0-9_]*(?:Error|Exception|Warning):/m;
```

- **대소문자 구분**한다(기존 `toLowerCase()` 선처리 폐기). `relation max error:`의 소문자 `error`가
  더 이상 매칭되지 않는 핵심.
- 계약 §6.3 원문은 캡처 그룹 `(Error|Exception|Warning)`이지만 판정에 그룹을 쓰지 않으므로
  비캡처 `(?:…)`로 두었다 — **매칭 semantics 동일**.
- `chart`/`table` 휴리스틱은 삭제. `classify_output`의 반환은 `"stream" | "error"`뿐이다.

### A.2.1 ⚠ 프론트와의 정규식 불일치 (frontend-engineer 조치 필요)

병렬 구현 중인 `frontend/src/lib/verify.ts`는 **콜론 뒤 공백을 요구**하는 형태를 채택했다:

```ts
const EXC_HEADER = /^\s*[A-Za-z_][A-Za-z0-9_]*(Error|Exception|Warning): /m;  // ← 끝에 공백
```

같은 파일의 주석이 "엔진과 **문자 단위로 동일해야 한다**"고 선언하고 있으므로 실제로 어긋난다.

- **오늘의 콘텐츠에서는 영향 0** — 코퍼스 1061변형 전체에서 두 판정 결과가 100% 일치함을 실측했다.
- **그러나 규칙은 다르다.** 메시지 없는 예외 헤더에서 갈린다:

  | 입력 | 엔진(계약 원문) | 프론트(공백 요구) |
  |---|---|---|
  | `"ValueError:"` | error | stream |
  | `"ValueError:\n  detail"` | error | stream |

  `raise ValueError` 처럼 메시지 없는 예외를 저작하면 엔진은 붉은 에러 프레임, 프론트는 평문으로
  갈린다.
- **조치**: 계약 §6.3 원문에 공백이 없으므로 **프론트가 후행 공백을 제거**하는 것이 정정 방향이다.
  엔진은 계약 원문을 유지한다.

## A.3 오탐 교정 건수 — 독립 확인 결과 **38건** (계약 §0의 47과 불일치)

교정 전 로직(git HEAD)과 교정 후 실구현을 `_workspace/content/*/*/notebook.json` 전량에
돌려 대조했다.

| 집계 범위 | 변형 | before | after | 변경 |
|---|---:|---|---|---|
| `implementations`만 (tech-lead 기준, 1037) | 1037 | stream 913 · error 113 · chart 6 · table 5 | stream 962 · error **75** | 49건 (error→stream **38** · chart→stream 6 · table→stream 5) |
| `archived_implementations` 포함 | 1061 | stream 931 · error 116 · chart 9 · table 5 | stream 983 · error 78 | 52건 (error→stream 38 · chart→stream 9 · table→stream 5) |

**계약은 `error 113 → 66`(오탐 47 해소)이라 기술했으나, 계약이 명시한 규칙 그대로를 적용하면
`113 → 75`(38건 해소)다.** 차이 9건의 정체를 특정했다 — `intentional_error=false`이지만
`static_output` 첫 줄이 **진짜 예외 메시지**인 3개 셀 × 3난이도:

| 셀 | static_output 첫 줄 |
|---|---|
| `programming/dev-env-and-git#nb-http-4` | `KeyError: 'data'` |
| `programming/numpy-tensor-sense#nb-s4-error` | `ValueError: operands could not be broadcast together with shapes (4,3) (4,)` |
| `programming/numpy-tensor-sense#nb-s4-msefn` | `AssertionError: elementwise mse requires equal shapes: (4,) vs (4, 1)` |

이들은 계약 §6.3 3번째 절(`^\s*Ident(Error|Exception|Warning):`)에 **정당하게** 매칭된다.
47은 아마 `113 − intentional_error(63) − 실제 traceback(3) = 47`로 셋째 절을 빼고 센 수치로 보인다.
**규칙(계약 §6.3)과 예상 수치(계약 §0·§7.3.4)가 서로 어긋나므로 규칙을 정본으로 채택**했고,
9건은 오탐이 아니라 정탐으로 남긴다. 이 9건을 stream으로 보내려면 규칙이 아니라
`intentional_error` 플래그를 콘텐츠에서 정정하는 편이 옳다(엔진 범위 밖 — 저작 판단).

> tech-lead 확인 필요: 계약 §7.3.4의 "error 113 → 66" 회귀 증거 문구를 **113 → 75**로 정정할 것.

## A.4 `resolve_outputs` — 하위호환 seam

```
resolve_outputs(variant, intentional_error):
  1) variant.outputs 가 비어있지 않으면        → 그대로 (렌더 정본)
  2) static_output.strip() 이 비어있지 않으면  → [{type: classify(...), text: static_output}]
  3) 그 외                                     → []
```

- 호출부(`verify_placement`)는 `static_output`을 직접 읽지 않는다. typed/레거시 분기가
  이 함수 한 곳에만 존재하는 것이 계약의 요구다.
- 빈 배열 `outputs: []`는 레거시 폴백으로 떨어진다(계약 §3 의사코드의 `length > 0` 조건).
  빈 배열 자체의 반려는 backend `_validate_variant` V17의 몫이다 — 엔진은 렌더 정본 판정만 한다.
- **동작 변화 1건**: `static_output`이 공백뿐인 39변형은 이전에 `[{"type":"stream","text":""}]`를
  반환했으나 이제 `[]`다. 프론트 `OutputPanel`이 이미 `!staticOutput.trim()`에서 `null`을
  반환하고 있어 화면 변화는 없고, 오히려 계약 §7.4.5의 `items.length > 0` 판정과 정합해진다.

## A.5 직렬화 shape (frontend·qa 통지용)

- `BlockVerifyResponse.outputs`의 원소가 `{type,text}`에서 판별 유니온으로 **확대**됐다.
  `stream`/`error`는 shape 동형이라 기존 소비자 무영향.
- 선택 필드(`ename`/`evalue`/`index`/`dtypes`/`caption`/`truncated`/`cols_total`)는
  값이 없으면 **키 자체를 방출하지 않는다**(`null` 금지). 계약 §8이 TS에서 `ename?: string`로
  선언했기 때문이다. `SlotResult.placed`는 `null`이 의미를 가지므로 그대로 `null`을 낸다
  — 전역 `exclude_none`이 아니라 모델 단위 `_OmitNoneModel` 믹스인을 쓴 이유.
- 미지원 `type`(예: 폐기된 `chart`)이 요청 변형에 들어오면 FastAPI 422로 거부된다.

## A.6 검증 증거

- `engine/.venv/bin/python -m pytest -q` → **51 passed**(교정 전 34 → 신규 17 추가, 실패 0).
  기존 34개 중 손댄 것은 (a) chart/table 분류 테스트 2개(설계상 폐기 — "폐기 확인"으로 전환),
  (b) 픽스처 `outputs[0]["text"]` 단언 1개(typed 분기 추가)뿐이고 나머지 31개는 무수정 통과.
- 픽스처 전수(`cv/image-classifier-cnn` 72변형) 정답 배치 → `correct=true` 유지,
  의도적 에러 셀 9변형 `type=="error"` 유지.
- 결정론: `verify_placement` 100회 반복 동일 dict · API 20회 반복 동일 JSON(기존 테스트 유지).
- 코퍼스 회귀(신규): 1061변형 전량에서 (a) 반환 타입 ∈ {stream, error}, (b) 계약 §6.3 규칙의
  독립 재구현과 100% 일치, (c) `"error"` 부분문자열만 가진 정상 출력은 전부 `stream`.

---

# §B. [P-Gate 보존] 골든 생성 기록 — `cv/image-classifier-cnn`

레퍼런스 레슨의 SIMULATE 셀 골든출력 생성 기록. 생성기: `scratchpad/gen_golden.py`(결정론적, 재실행 시 바이트 동일 확인됨).

## 1. 캐시 키 (신규 `framework` 축)

```
cache_key = "sha256-" + sha256( normalize(code) + "|" + vks_digest + "|seed=42|difficulty=D|framework=F|content_version=1" )
```
- `normalize(code)`: 솔루션 코드에서 주석(`#` 이후)·공백·빈 줄 제거 후 줄 join (AST 미사용, 이 레슨 코드엔 문자열 내 `#` 없음 → 안전).
- `vks_digest`: 셀 진입 시점의 VKS 요지 문자열(아래 §3). 셀 간 상태 차이를 키에 반영.
- **18개 파일 cache_key 전부 고유**. `framework` 축 검증: 동일 `cell-train medium`이 numpy/pytorch/tensorflow에서 서로 다른 키 3개 생성 → 영구 캐시 미스 없이 1:1 매핑.
- `golden_outputs` 컬럼(§9)과 1:1: `cache_key, status(pending), content_version(1), difficulty, framework, seed(42), source(llm_generated), content`.

## 2. 결정론적 보정 공식 (correction-formulas.md 적용)

- **Loss 곡선**: `base(t)=L_inf+(L0−L_inf)·exp(−k·t)`, `L0=1.75, k=0.30`, `L_inf`={numpy 0.560, pytorch 0.550, tf 0.545}. seed 기반 노이즈 ±0.012, **강제 단조감소**(각 점 < 이전, 미달 시 −0.004 보정). 10 epoch.
- **정확도 곡선**: 포화형 `A_inf−(A_inf−A0)·exp(−k2·t)`, `A0=0.42, k2=0.35`. **하드 상한 0.85**(>0.90 절대 차단). 마지막 점은 프레임워크 목표값으로 핀 → VKS 연속성.
- **최종 지표(전 프레임워크 [0.78,0.85] 내)**: numpy acc 0.803 / loss 0.642·pytorch acc 0.809 / loss 0.631·tf acc 0.812 / loss 0.624. 프레임워크별 미세차로 축의 실재를 입증하되 동일 아키텍처라 모두 현실 천장 내.
- **난이도 불변성**: easy/medium/hard는 "정답 동작"이 동일 → 동일 곡선·동일 지표. 키만 다름(difficulty가 키 구성요소). 비계량만 다르고 결과는 수렴.
- **파라미터 수(결정론 우회, LLM 0)**: SmallCNN = conv1 896 + conv2 18,496 + fc1(4096×256+256) 1,048,832 + fc2 2,570 = **1,070,794**. cell-summary/define-model은 DETERMINISTIC이라 골든 미생성.
- **혼동행렬**: 행=정답·열=예측, 각 행 합=1000(클래스당 1000장), 대각합/10000 = 보고 정확도와 정확히 일치(검산 통과). 클래스별 recall은 CIFAR-10 현실 패턴(cat 최저, car/ship 최고; cat↔dog, car↔truck, plane↔ship 혼동).
- **지연시간 추정(ONNX, §3.7)**: ~1.07M param 초소형 CNN, CPU 단일 이미지. baseline(eager)→ONNX Runtime CPU 약 2.0x 가속, **FP32 유지로 정밀도 손실 없음**(정확도 불변). pytorch 5.2→2.6ms, numpy 6.8→3.1ms, tf 5.9→2.8ms.

## 3. VKS 연속성

셀 체인: data-load(REAL) → define-model/summary(DETERMINISTIC) → **train(SIMULATE)** → shape-bug(SIMULATE/error) → eval(SIMULATE) → onnx(SIMULATE).
- train 종료 시 `history.{epoch=10, train_loss[], val_acc[]}` + `next_digest`(trained=true, val_acc) 기록.
- eval 진입 digest = train 종료 상태 → **test_acc == train 최종 val_acc**(점프 없음). 각 골든에 `vks_update.next_digest` 포함.
- shape-bug는 BuggyCNN 빌드 실패 → 기존 trained `model` VKS 불변(`vks_update.note`).
- onnx는 평가된 model 재사용(`vks_after_eval`).

## 4. 에러 시뮬레이션 (cell-shape-bug) — 실제 결함 기반

가짜 에러 아님. AST/shape 분석으로 진짜 결함 탐지 후 프레임워크 정확 트레이스백 생성. metrics는 **빈 객체**(에러 셀은 지표 날조 금지).
- numpy: `feat(128,8,8,64)=524,288` 원소를 `(128,16384)`(2,097,152 필요)로 reshape → `ValueError: cannot reshape array of size 524288 into shape (128,16384)`.
- pytorch: `x.view(128, 64*16*16)` on 524,288-원소 → `RuntimeError: shape '[128, 16384]' is invalid for input of size 524288`.
- tensorflow: `Reshape((16384,))` vs 실제 per-sample 8*8*64=4096 → `ValueError: total size of new array must be unchanged, input_shape=[8,8,64], output_shape=[16384]`.

## 5. 비용·티어링

전 골든 `meta.model_tier="golden"`, `cache_hit=false`(사전생성), `llm_cost_usd=0.0`, `simulation_flagged=true`, `simulation_label="학습용 시뮬레이션"`(§3.8 표식). 런타임엔 cache_key 조회로 LLM 0회.

## 6. ★저작자 반려 (Rejection) — 리더/저자에게 보고 필요

**`cell-shape-bug` numpy·pytorch 힌트의 기대 에러 메시지가 실제 코드 동작과 불일치.**
- 레슨 힌트(및 본 작업 브리프 예시)는 numpy/pytorch에서 *"mat1 and mat2 shapes cannot be multiplied (128x16384 and 4096x256)"* 류 **행렬곱(matmul) 에러**를 기대.
- 그러나 shape 분석 결과, 두 풀링 후 텐서는 524,288 원소뿐이라 `(128,16384)`(2,097,152 원소 필요)로의 **reshape/view 자체가 matmul 도달 전에 먼저 실패**한다. matmul 에러는 발생 불가능.
- 정확성 우선 원칙(수학적으로 틀린 출력 비노출)에 따라 골든은 **실제로 발생하는 reshape/view 에러**를 emit했다. (tf 힌트의 "total size unchanged"는 코드와 정합 → 변경 없음.)
- **요청 조치**: `notebook.json` cell-shape-bug의 numpy 힌트(`(128,16384) vs (4096,256)` 비교 문구)와 pytorch 힌트(`mat1 and mat2 ... (128x16384 and 4096x256)`)를 reshape/view total-size 불일치(524288 ≠ 128×16384) 설명으로 수정 권장. `cell-shape-bug-fix` 마크다운의 "16384 vs 4096" 설명 자체는 옳음(원인 진단은 동일). 힌트 문구만 matmul→reshape로 정정하면 됨.

## 7. 커버리지 (Round-2 완료 — full matrix, 무음 캡 없음)

Round-1은 cell-eval/onnx/shape-bug를 medium만 생성했으나, **difficulty가 cache_key 구성요소**라
easy/hard 선택은 영구 캐시 미스가 된다(Stage 3 검수 블로킹). Round-2에서 전 SIMULATE 셀을 3×3로 완성.

| 셀 | 생성 | 사유 |
|----|------|------|
| cell-train | 9 = 3 fw × 3 diff | 중심 셀, framework 축 전체 입증 |
| cell-shape-bug | 9 = 3 fw × 3 diff | 에러 골든. 난이도 불변(동일 버그·트레이스백), 내용 medium과 동일, difficulty+cache_key만 상이 |
| cell-eval | 9 = 3 fw × 3 diff | 정답 동작·결과 난이도 불변(§4), 내용 동일, 키만 상이 |
| cell-onnx | 9 = 3 fw × 3 diff | 동상 |
| (DETERMINISTIC: summary, define-model[pytorch/tf], data-load 등) | — | golden_required=false. 수식 엔진 처리, LLM 0 |
| **합계** | **36** | 전 SIMULATE 셀 difficulty 축 완전 커버 |

**난이도 불변성**(curriculum-authoring §4): 3 난이도 = 동일 정답 동작 → 동일 정답 출력. easy/hard 골든은
같은 셀+프레임워크 medium과 `content` 바이트 동일, `difficulty`+재계산 cache_key만 다름(키는 difficulty
구성요소라 항상 고유). cell-train이 이미 따르던 패턴. 검증: 36 파일·cache_key 36개 전부 고유·content 난이도
불변 동등·에러셀 metrics 빈 객체·재생성 바이트 동일.
