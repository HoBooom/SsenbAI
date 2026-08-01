# 8.3 독립 검증 보고 — 마스킹과 자기회귀

## 판정: PASS

학습을 실제로 망가뜨리는 결함은 발견되지 않았습니다. padding mask와 causal mask의 목적·축, $-\infty \rightarrow softmax \rightarrow 0$, teacher forcing의 입력/정답 shift와 causal mask 유지, 자기회귀 추론을 본문·공식·코드·세 시각자료가 같은 정의로 설명합니다.

## 직전 확정본 대비 diff 요약 (직접 확인한 것)

- 직전 확정본의 8.3은 `status: planned`인 안내문 1블록이었습니다. 개선본은 `status: complete`, flow 20블록, 시각자료 3개, deterministic NumPy 코드 1개로 확장되었습니다.
- 기존 안내문이 예고한 세 핵심 앵커인 causal mask의 삼각 행렬, $-\infty$ 마스킹과 softmax, 자기회귀 생성이 모두 실제 학습 흐름으로 구현되었습니다.
- 추가된 시각자료는 `mask-purpose-compare-states` 2상태, `causal-mask-numeric-states` 3상태, `teacher-forcing-autoregressive-states` 3상태입니다. 세 자산 모두 staging index의 `bound_section`이 `masking-and-autoregression`으로 일치합니다.
- 저자 보고의 “공유 concept/index를 직접 수정하지 않고 staging JSON과 후보 index만 제출했다”는 진술을 파일 상태와 대조했으며 일치합니다.
- 개선본을 기존 concept의 8.3에 메모리상 교체하여 backend `validate_concept`를 실행한 결과 violation은 0건이었습니다.

## 접힘 통독 검사 (접힌 내용 없이 학습 목표에 도달하는가)

- collapse 블록은 0개입니다. 따라서 접힌 내용을 열지 않아 핵심 논리가 사라지는 문제는 없습니다.
- 주 흐름만으로 padding mask와 causal mask의 목적 차이, 행=query·열=key 축, $j>i$만 가리는 규칙, softmax 전 $-\infty$의 이유, teacher forcing의 shift, 학습 병렬성과 추론 순차성에 도달합니다.
- 주 흐름 글자 수 4,377자, 시각자료 3개, 실습 코드 1개로 계산한 예상 학습 시간은 약 12.80분입니다. 섹션 예산 10~15분 안입니다.

## 하류 인용 보존 확인

- 8.2가 확정한 `attention 점수 → 행별 softmax → weight`를 다시 뒤집지 않고, 그 계산의 softmax 직전에 mask를 더하는 위치만 연결합니다.
- 보호 앵커 `padding mask`, `causal mask`, `$-\infty$`, `softmax`, `teacher forcing`, `shift`가 모두 주 흐름에 남아 있습니다.
- 마지막 문단이 “깊게 쌓을 때 값과 gradient가 불안정해질 수 있음”을 제시하고, 실제 다음 절 제목과 일치하는 residual 연결·layer norm으로 넘깁니다. 8.4 진입에 필요한 문제의식이 보존되었습니다.
- 직전 확정본은 planned 안내문뿐이어서 삭제로 끊긴 하류 인용은 없습니다.

## 결함 10유형 재검사

1. **그림 주장 거짓 — 재발 없음.** padding 8칸, causal 미래 6칸, 허용 칸 10개, 추론 forward 4회가 고정 fixture와 일치하며 mathcheck 3/3 PASS입니다.
2. **목록 어긋남 — 재발 없음.** HTML 버튼 수 2/3/3과 각 visual `body_md`의 상태별 문단 수 2/3/3, 라벨과 순서가 일치합니다.
3. **화면 미노출 문자열 — 재발 없음.** 행=query·열=key, $j>i$, `−∞`, `0.00`, shift, causal mask 유지, 4회 forward가 실제 SVG 화면에 표시됩니다.
4. **결론 변수 누락 — 재발 없음.** 공식에서 $S$, $M_{ij}$, $A$의 뜻을 명시하고, 행렬 시각자료에서 query/key 축을 반복 표기합니다.
5. **좁은 폭 잘림 — 재발 없음.** 각 자산의 상태별 viewBox가 각각 한 종류로 고정되고 SVG가 `width:100%; height:auto`로 축소됩니다.
6. **같은 문자열 색 충돌 — 재발 없음.** 회색은 mask, 주황은 학습 정답, 파랑은 입력·생성 계열로 쓰이며 목적이 다른 상태 사이에서 의미가 충돌하지 않습니다.
7. **무출처 단정 — 재발 없음.** 외부 성능 수치·최상급·시의성 주장 없이 정의와 고정 예시 계산에 집중합니다.
8. **순서 주장 — 재발 없음.** `점수 → mask → softmax`는 확률 0과 행 합 1로, `shift → 병렬 학습 / 순차 추론`은 입력 가용성 차이로 각각 인과가 설명됩니다.
9. **자산 상호작용 중복 — 재발 없음.** 첫 자산은 두 mask의 목적, 둘째는 숫자 변환, 셋째는 학습·추론 흐름을 맡아 판단 목표가 분리됩니다.
10. **실제 반영 누락 — 재발 없음.** staging section·candidate index·HTML을 직접 읽고 schema, 실행 출력, mathcheck, 상태 버튼·ARIA·외부 요청을 재검사했습니다.

## 아쉬운 점

없음.

## 남은 관찰 (PASS 사유 아님)

- padding mask 시각자료는 padding query 행의 출력 자체를 별도로 무효화하는 후처리까지 다루지 않습니다. 그러나 이 절의 학습 목표는 attention에서 padding **key 열을 후보에서 제외하는 규칙**이며, 본문과 그림이 그 범위를 명확히 유지하므로 오개념이나 논증 단절로 보지 않습니다.
- 구현에서 `-\infty` 대신 자료형의 큰 음수를 쓸 수 있다는 설명은 실제 환경별 수치 세부까지 확장하지 않습니다. 현재 수준에서는 수학적 역할과 연산 순서를 이해하는 데 충분합니다.

## 자가신고 2건에 대한 판단

1. **레거시 `causal-mask-states`를 소유 범위 밖이라 삭제·재바인딩하지 않았다는 신고:** 적절합니다. 신규 자산은 별도 id와 candidate index로 제출되어 이번 staging 절 안에서 충돌하지 않습니다.
2. **시각자료 소스는 기본 Python으로 재현되고 mathcheck는 SymPy가 있는 viz venv에서 검증했다는 신고:** 검증 범위가 타당합니다. 독립 실행에서도 세 HTML 모두 mathcheck 1/1 PASS였고, 외부 요청·CDN·`allow-same-origin`·비결정 요소는 0건이었습니다.

추가로 저자의 코드 `exact=True` 자기보고를 독립 확인했습니다. 실제 stdout은 `static_output`과 정확히 일치하며 미래 weight 6개가 모두 0, 네 행의 합이 모두 1입니다.

## 잘 된 점 (되돌리지 말 것)

- 첫 자산에서 같은 4×4 격자로 padding의 **고정 key 열**과 causal의 **상삼각 미래 영역**을 바로 비교한 구조는 두 mask를 이름이 비슷하다는 이유로 섞는 오개념을 효과적으로 막습니다.
- 행=query·열=key를 본문, 화면, 공식, 코드 주석에 반복 고정하고 $j>i$만 미래라고 연결한 축 일관성을 보존해야 합니다.
- “점수를 0으로 덮으면 $e^0=1$이라 확률 0이 아니다”에서 출발해 $-\infty$, softmax, 미래 weight 0, 행 합 1까지 이어지는 수치 서사를 보존해야 합니다.
- teacher forcing의 입력/정답 한 칸 shift를 토큰 행으로 보여준 뒤, causal mask를 유지한 병렬 학습과 자기 출력을 되먹이는 순차 추론으로 나눈 3상태 구성을 보존해야 합니다.
- “병렬 계산은 모든 query를 함께 처리한다는 뜻이지 미래 key 허용이 아니다”라는 오개념 차단 문장을 보존해야 합니다.
- `np.triu(..., k=1)`이 화면의 상삼각 영역과 공식의 $j>i$를 그대로 재현하고, stdout이 미래 0과 행 합 1을 동시에 확인하는 코드 셀을 보존해야 합니다.
- 세 시각자료 모두 상태 버튼의 `aria-pressed`, SVG의 `role="img"`·`aria-labelledby`, 동일 자산 내 고정 viewBox, 외부 요청 0, 토큰 외 inline hex 0을 만족하는 접근성·자체완결 구조를 보존해야 합니다.
- 8.2의 attention 계산을 자연스럽게 받아 8.4의 residual·layer norm 문제로 넘기는 절 간 연결을 보존해야 합니다.
