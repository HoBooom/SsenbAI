# 결정론적 보정 공식 (Deterministic Correction Formulas)

LLM 출력의 수치·형태 정합성을 수식으로 덮어쓰는 보정 계층의 상세. 이 계층이 교육적 정확성의 마지막 방어선이다. SKILL.md §3에서 조건부 로드.

## 목차
1. 텐서 shape 계산
2. 파라미터 수 계산
3. Loss 곡선 템플릿
4. 정확도/지표 범위
5. 시간/속도 추정
6. 보정 적용 순서

---

## 1. 텐서 shape 계산

LLM이 생성한 shape은 신뢰하지 않고 직접 계산해 덮어쓴다. shape 전파는 블록 빌더(`learner-web-frontend`)와 공유하는 결정론 엔진으로 구현하여 재사용한다.

**Conv2d 출력 (H, W 각 차원):**
```
out = floor((in + 2*padding - dilation*(kernel - 1) - 1) / stride) + 1
```
출력 채널 = `out_channels`. 입력과 `in_channels` 불일치 시 → **의도적 shape mismatch 에러로 노출**(디버깅 학습).

**Pooling(Max/Avg) 출력:** Conv 공식에서 `dilation=1`, 채널 불변.

**Linear:** `(N, in_features) → (N, out_features)`. 앞선 flatten 크기와 `in_features` 불일치는 에러.

**Flatten:** `(N, C, H, W) → (N, C*H*W)`.

배치 차원 N은 보존. shape mismatch는 숨기지 말고 노출하는 것이 교육 목표다(명세 §3.3).

## 2. 파라미터 수 계산

레이어별 공식을 합산한다(bias 포함 여부 반영):

| 레이어 | 파라미터 수 |
|--------|-----------|
| Conv2d | `(kernel_h * kernel_w * in_ch + (1 if bias else 0)) * out_ch` |
| Linear | `in_features * out_features + (out_features if bias else 0)` |
| BatchNorm | `2 * num_features` (gamma, beta; running stat은 비학습) |
| Embedding | `num_embeddings * embedding_dim` |
| LayerNorm | `2 * normalized_shape` |

`model.summary()` / `summary(model)` 류는 DETERMINISTIC으로 분류해 이 합산만으로 출력한다(LLM 불필요).

## 3. Loss 곡선 템플릿

LLM이 무작위로 튀는 loss를 내면 보정한다. **단조 감소 경향 + 소량 노이즈 + 수렴**을 강제한다.

기본형(에폭 t, 0-index):
```
base(t) = L_inf + (L_0 - L_inf) * exp(-k * t)
loss(t) = clamp(base(t) + noise, L_inf*0.9, L_0)
noise   ~ 작은 진폭, 결정론 위해 seed 기반(rng_seed)
```
- `L_0`: 초기 loss(분류 N클래스면 ≈ ln(N) 근방). `L_inf`: 수렴 하한(데이터·모델 난이도 기반).
- `k`: 학습률·옵티마이저 기반 수렴 속도(lr 높으면 빠르게, 너무 높으면 발산 경향 일부 반영 가능).
- **연속성**: VKS의 `history.train_loss`가 존재하면 곡선이 마지막 값에서 이어지도록 t 오프셋을 적용한다. 새 학습 셀이 이전보다 높은 loss로 점프하지 않게 한다.

train_loss와 val_loss는 함께 감소하되, 과적합 구간(후반 val 정체/상승)을 난이도·에폭에 따라 선택적으로 반영해 교육적 현실성을 높인다.

## 4. 정확도/지표 범위

모든 지표는 `[0, 1]`로 클램프하고, 데이터셋·모델·에폭에 맞는 현실적 상한을 적용한다(100% 같은 비현실 값 차단).

현실 상한 예시(교육 목적의 근사 — 절대 기준 아님):
| 데이터셋 / 모델 | 대략 상한 |
|----------------|----------|
| MNIST / 간단 CNN | ~99% |
| CIFAR-10 / AlexNet급 | ~80%대 |
| CIFAR-10 / ResNet급 | ~90%대 |
| ImageNet / ResNet-50 | ~76% top-1 |

- 정확도는 loss와 **반대 방향 단조**(loss↓ → acc↑)로 일관시키고, 에폭 초반 빠른 상승 후 포화 곡선을 따른다.
- val_acc는 train_acc보다 약간 낮게(일반화 갭), 과적합 시 갭 확대.
- F1/precision/recall 등도 동일하게 [0,1] 클램프 + task별 현실 상한.

## 5. 시간/속도 추정

GPU 없이 "그럴듯한" 소요시간을 생성한다. device·배치·모델 크기 기반 추정식:
```
per_step_ms ≈ base(device) * (model_flops / ref_flops) * (batch / ref_batch)
epoch_sec   ≈ per_step_ms * steps_per_epoch / 1000
steps_per_epoch = ceil(dataset_n / batch_size)
```
- `base(device)`: cuda < mps < cpu 순으로 빠름을 반영한 상수.
- ONNX/TensorRT 최적화 후에는 추론 지연을 일정 비율 감소시켜 "최적화 효과"를 표현(명세 §3.7). 정밀도 손실(예: FP16/INT8)도 소폭 지표 하락으로 반영.

스트리밍 시 에폭 진행률을 이 추정 시간에 비례해 점진 전송하면 실제 학습 느낌이 강해진다.

## 6. 보정 적용 순서

LLM 출력 위에 순서대로 덮어쓴다:
```
1. shape 계산 → LLM의 shape/dimension 언급을 계산값으로 치환 (mismatch면 에러 생성)
2. param 수 → summary/param 출력을 계산 합산값으로 치환
3. metrics 클램프 → [0,1] + 현실 상한 적용
4. loss/acc 곡선 → 템플릿에 맞춤, VKS history와 연속성 보장
5. timing → 추정식으로 생성/치환
6. stdout 텍스트 → 보정된 수치로 로그 문자열 재조립 (LLM의 서술 톤은 유지)
```
원칙 재확인: 수치·형태는 수식이 최종 결정하고, 서술·로그의 자연스러움만 LLM 결과를 살린다.
