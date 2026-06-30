# 실행 엔진 노트 — 골든 생성: `cv/image-classifier-cnn`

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
