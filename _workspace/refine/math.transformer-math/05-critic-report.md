# 8.5 독립 재검증 보고 — Transformer block flow

## 판정: PASS

이전 FAIL의 단일 원인이었던 `transformer-family-compare-states`의 `box()` 인자 오류가 해소되었습니다. 세 계열의 attention 범위·cross-attention 연결·출력 목표가 실제 화면 텍스트와 토큰 색으로 정상 노출되며, 수정 과정에서 기존 통과 항목의 회귀도 발견되지 않았습니다.

## 이전 FAIL 해소 확인

| 확인 항목 | 독립 실측 | 결과 |
|---|---|---|
| `family_states()`의 `box()` 호출 | `cls=`와 `sub=`를 명시해 의미 라벨과 시각 class가 분리됨 | 해소 |
| 의미 라벨 10개 | 모두 실제 `<text>` 1회 이상, `<rect class>` 0회 | 해소 |
| rect class | 10개 모두 정의된 `box`·`soft`·`orange`만 사용 | 해소 |
| literal `soft`·`orange` | `<text>` 노출 0건 | 해소 |
| family 상태·접근성 | 버튼 3, SVG 3, `role="img"` 3, `aria-label` 3, 초기 `aria-hidden=false/true/true` | 통과 |
| family mathcheck | 1/1 PASS | 통과 |

## 직전 확정본 대비 diff 요약 (직접 확인한 것)

- 변경 범위는 `transformer_block_v3_common.py`의 `family_states()` 호출과 재생성된 `transformer-family-compare-states.html`에 한정됩니다.
- `앞·뒤 문맥`, `모든 위치 참고`, `분류·검색`, `현재·과거`, `미래 mask`, `생성 분포`, `양방향 self`, `causal self`, `Q=decoder · K,V=encoder`, `번역·요약`이 모두 보조 `<text>`로 생성됩니다.
- staging section은 flow 18블록, visual 3개, code 1개와 기존 수식·본문을 유지합니다. schema violation 0건, code stdout은 `static_output`과 정확히 일치합니다.

## 접힘 통독 검사 (접힌 내용 없이 학습 목표에 도달하는가)

- collapse 블록은 0개입니다.
- 주 흐름 4,364자, visual 3개, code 1개로 예상 12.77분이며 10~15분 예산 안입니다.
- pre-LN decoder 흐름, FFN tokenwise 성질, 세 Transformer 계열 비교가 모두 주 흐름에 있습니다.

## 하류 인용 보존 확인

- 8.4의 pre-LN·residual을 받아 `x→LN→causal MHA→+x=r→LN→FFN→+r=y`로 조립하는 연결이 유지되었습니다.
- 보호 앵커 `attention`, `FFN`, `residual`, `layer norm`, `(batch, seq, d_model)`, `encoder-only`, `decoder-only`, `encoder-decoder`가 모두 남아 있습니다.
- 마지막 문단이 8.6의 이미지 patch·사용자 행동·그래프 이웃으로 넘기는 연결도 유지되었습니다.

## 결함 10유형 재검사

1. **그림 주장 거짓 — 해소.** family 본문의 세 계열 설명이 실제 박스·보조 라벨과 일치합니다.
2. **목록 어긋남 — 해소.** 버튼·본문 상태 문단·SVG 상태가 4/3/3으로 일치하고 family 내부 비교 항목도 모두 노출됩니다.
3. **화면 미노출 문자열 — 해소.** 이전 누락 10개 의미 라벨이 전부 `<text>`로 확인됩니다.
4. **결론 변수 누락 — 해소.** 양방향·causal 범위, decoder Q와 encoder K/V, 대표 출력 목표가 화면에 있습니다.
5. **좁은 폭 잘림 — 재발 없음.** 세 자산은 상태별 동일 `0 0 920 430` viewBox를 유지합니다.
6. **색 충돌 — 해소.** family rect는 `box/soft/orange` 토큰 class만 사용하고 미정의 class는 0건입니다.
7. **무출처 단정 — 재발 없음.** BERT·GPT는 대표 예시로만 한정됩니다.
8. **순서 주장 — 재발 없음.** pre-LN의 두 묶음과 residual 기준이 수식·본문·pipeline 자산에서 일치합니다.
9. **자산 상호작용 — 해소.** pipeline의 전체 흐름, FFN의 tokenwise 처리, family의 계열 비교가 각 판단 목표를 완결합니다.
10. **실제 반영 누락 — 해소.** source와 재생성 HTML 양쪽에서 수정 결과를 직접 확인했습니다.

## 아쉬운 점

없음.

## 남은 관찰 (PASS 사유 아님)

- code의 FFN은 $b_1,b_2$를 별도 배열로 두지 않은 0-bias 특수 경우지만 shape·tokenwise 검산을 깨지 않습니다.
- Route A 자산의 영어 원문 보존용 `data-en` 부재는 현재 한국어 학습 목표를 방해하지 않는 운영 관찰입니다.

## 자가신고 1건에 대한 판단

1. **`causal_context`가 실제 MHA가 아니라 현재·과거 token만 섞는 결정론적 shape 대역이라는 신고:** 사실과 일치하며 explanation이 범위를 명확히 제한합니다.

## 잘 된 점 (되돌리지 말 것)

- `family_states()`에서 `cls=`와 `sub=`를 명시해 시각 class와 학습 문구를 분리한 이번 수정분을 보존해야 합니다.
- 세 계열의 10개 의미 라벨을 실제 `<text>`로 노출하고 rect class를 `box/soft/orange`로 한정한 회귀 수정분을 보존해야 합니다.
- 대표 경로를 pre-LN decoder-only로 한정하고 원조 post-LN까지 같은 순서라고 일반화하지 않는 문장을 보존해야 합니다.
- 두 residual 기준을 $x$와 $r$로 분리한 수식과 `x→LN→causal MHA→+x=r→LN→FFN→+r=y` 흐름을 보존해야 합니다.
- attention은 token 사이를 섞고 FFN은 같은 MLP를 각 token에 독립 적용한다는 역할 구분과 $d_{model}\to d_{ff}\to d_{model}$ shape를 보존해야 합니다.
- encoder-only의 양방향 self-attention, decoder-only의 causal self-attention, encoder-decoder의 encoder self+decoder causal self+cross-attention 구분을 보존해야 합니다.
- 특정 모델을 구조의 유일한 정의와 등치하지 않는 제한 문장을 보존해야 합니다.
- schema violation 0, mathcheck 3/3, code exact, 상태별 body label 4/3/3, 예상 12.77분, 외부 요청·난수·연속 조작 0인 통과 항목을 보존해야 합니다.
- 8.4의 pre-LN·residual에서 출발해 8.6의 도메인별 token 역할로 넘기는 절 간 연결을 보존해야 합니다.
