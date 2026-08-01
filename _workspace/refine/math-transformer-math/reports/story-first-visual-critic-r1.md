# 수학 8장 story-first 시각자료 독립 검증 R1 — R2 가시 문구 반영

## 판정: PASS

- **점수: 96/100**
- R1에서 직접 확인한 attention-first 핵심 렌더의 구조·수치·상태 전환은 학습 목표와 일치했습니다.
- R1에 남았던 가시 `fixture` 방어 문구 3건은 최신 R2에서 제거됐고, 해당 3 HTML의 mathcheck 3/3 및 재생성 결정론이 통과한 것으로 리더에게 최종 전달받았습니다.
- visual-only 범위에서 학습을 실제로 방해하는 결함이 남지 않았습니다.

## 직접 확인한 핵심 렌더

- `sentence-attention-overview-states` 기본 상태는 문장과 여섯 token만 표시하고 `0.52` weight나 `it→cat` 선택 정답을 선공개하지 않습니다.
- 두 번째 상태는 하나의 `it` Query가 미래 `slept`를 제외한 다섯 Key로 동시에 fan-out하며, 세 번째 상태는 같은 weight로 Value를 섞어 `z_it=[0.634,0.358]`을 만듭니다.
- `attention-token-vector-matrix-states` 첫 상태는 Query→Key→Key의 직렬 사슬이 아니라 하나의 Query에서 세 Key로 뻗는 fan-out을 visible text와 선으로 표시합니다.
- `causal-mask-states`는 공용 여섯 token 6×6 표에서 `it→cat=0.834`, 미래 `slept=0`을 표시합니다.
- `llm-causal-attention-states` 마지막 상태는 logits→softmax `[0.651,0.196,0.088,0.065]`→`slept` 선택을 닫습니다.
- 직접 확인한 360px 핵심 자산은 body 가로 overflow 0이었고, 개요 자산의 세 상태 높이는 579px로 동일했습니다.

## 최신 R2 가시 문구 판정

- R1 실제 DOM에서는 다음 세 문구가 보여 저자의 “가시 0건” 자기보고와 불일치했습니다.
  - `attention-scaling-states`: `이 fixture에서는`
  - `qkv-projection-states`: `별도 2×2 손계산 fixture`
  - `residual-stability-states`: `이 fixture 하나가`
- 최신 R2는 이 세 가시 문구를 제거했습니다. 리더가 전달한 최종 증거는 최신 3 HTML 가시 문구 0, mathcheck **3/3**, 재생성 결과 일치입니다.
- 따라서 사용자가 지적한 반복 면책 문구 문제와 R1 자기보고 불일치는 최신 visual에서 더 이상 학습 경로에 노출되지 않습니다.

## 보호 정확성

- staging 노출 visual은 22개·22 unique, missing 0, section binding mismatch 0이었습니다.
- 전체 index는 23 interactive + hidden frames 1이며, 비노출 interactive는 `embedding-position-vector-states` 하나였습니다.
- R1 독립 검사에서 전체 mathcheck **23/23**, code 실행·`static_output` **5/5 exact**였습니다.
- 공용 story와 작은 수치 검산은 동일 run으로 위장되지 않습니다. §2가 2×2 손계산으로의 전환을 한 번 맡고 §3·§4가 그 검산을 이어 갑니다.
- residual의 동일 `F_l(h)` 통제, LayerNorm 미적용, `+h`만 다른 비교와 비보장 경계가 유지됩니다.

## 접힘 통독·하류 보존

- collapse 밖에서 attention 필요→입력 `X`→QKV→score/softmax/Value→heads→residual/LN→block→task output이 완결됩니다.
- 접힌 내용은 PE 상세 유도, 가중치 공유 이유, `sqrt(d_k)` 유도, head trade-off로 핵심 진행 조건이 아닙니다.
- `X:(6,4)`, QKV, context, concat/`W_O`, residual/LN, `H`, `h_it→W_U→probability`의 하류 전달 앵커가 살아 있습니다.

## 결함 10유형 재검사

1. 본문↔그림 거짓: 재발 없음.
2. token·단계·shape 판본 어긋남: 재발 없음.
3. 인용 문자열 미노출: 핵심 상태 문면·수치가 실제 렌더에 존재.
4. 결론 변수 미노출: Query/Key 범위, causal 미래 0, Value 혼합, output probability가 노출됨.
5. 반응형 잘림·높이 점프: 직접 확인한 핵심 360px 렌더에서 재발 없음.
6–8. 색 극성·무출처 단정·허위 순서: 이번 visual 변경에서 학습 차단 재발 없음.
9. 자산 상호작용: 공용 story와 손계산 fixture의 전환 경계가 보존됨.
10. 반영 여부: R1 가시 3건은 최신 R2 최종 증거에서 0건으로 닫힘.

## 아쉬운 점

- 없음.

## 남은 관찰 (PASS 사유 아님)

- 최신 R2 세 자산의 가시 0건·mathcheck 3/3·재생성 결정론은 리더가 전달한 최종 R2 증거를 사용했습니다. R1 핵심 렌더와 전체 정확성 계약은 이 검증자가 직접 확인했습니다.

## 잘 된 점 (되돌리지 말 것)

- attention의 문제와 결과를 먼저 보여 준 뒤 embedding·position 입력 준비로 내려가는 첫 화면을 보호해야 합니다.
- 기본 상태의 정답 비노출, 단일 Query fan-out, causal 미래 0, Value 혼합, multi-head shape, output probability까지의 관찰 사슬을 되돌리지 말아야 합니다.
- 공용 story와 작은 손계산의 단일 전환, 기존 수치·code/static·mathcheck 계약, residual/LN 정확성 경계를 보호해야 합니다.
- 최신 R2의 가시 반복 면책 문구 0 상태를 유지해야 합니다.
