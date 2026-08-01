# 8.4 독립 검증 보고 — residual과 layer norm

## 판정: PASS

학습을 실제로 망가뜨리는 결함은 발견되지 않았습니다. 개선본은 residual의 직접 경로, layer norm의 토큰별 feature 정규화, residual+layer norm 결합 실험을 서로 분리해 설명하며, 어느 결과도 residual 단독의 안정성 보장으로 과장하지 않습니다.

## 직전 확정본 대비 diff 요약 (직접 확인한 것)

- 직전 확정본은 flow 17블록, visual 1개, code 1개였습니다. 개선본은 flow 22블록, visual 3개, code 1개로 재구성되었고 `status: complete`입니다.
- 기존의 “gradient가 1이라는 지름길을 타고 손실 없이 흐른다”, “두 장치가 깊이에 관계없이 안전 구간에 붙잡아 둔다” 같은 보장형 표현이 제거되었습니다. 개선본은 $\partial y/\partial x=I+\partial F/\partial x$의 직접항을 설명하면서도 소실·폭발 제거와 정보 무손실을 보장하지 않는다고 명시합니다.
- layer norm 설명은 평균·분산을 구하는 축을 한 토큰의 feature 차원으로 고정하고 batch·sequence 축과 분리했습니다. 대표식에는 $\epsilon$, feature별 $\gamma_i$, $\beta_i$가 모두 포함되었습니다.
- 기존 결합 플롯은 제목·본문·코드에서 모두 `residual 없음` 대 `residual + layer norm` 비교로 다시 명명되었습니다. 곡선의 안정성이 residual 단독의 증거가 아니라는 제한이 주 흐름과 자산 안에 반복 확인됩니다.
- 레거시 frames 3종의 상태 수 3/3/2와 핵심 fixture·seed가 자체완결 HTML로 이관되었고, `.v2-frames.py.bak` 및 기존 webp는 남아 있습니다. 신규 표현은 Route A 2종과 Route C 1종으로 분리되었습니다.
- 개선본을 기존 concept의 8.4에 메모리상 교체해 backend `validate_concept`를 실행한 결과 violation은 0건이었습니다.

## 접힘 통독 검사 (접힌 내용 없이 학습 목표에 도달하는가)

- collapse 블록은 0개입니다. 접힌 내용을 열어야 핵심 인과를 복원하는 문제는 없습니다.
- 주 흐름만으로 residual의 순전파·역전파 직접 경로, layer norm의 계산 축과 완전식, 결합 실험의 해석 한계, pre-LN/post-LN의 연산 순서에 도달합니다.
- `body_md + explanation_md` 4,849자, visual 3개, code 1개로 계산한 예상 학습 시간은 13.58분입니다. formula 보조 해설까지 포함하면 5,530자, 14.72분으로 모두 10~15분 예산 안입니다.

## 하류 인용 보존 확인

- 8.3 마지막의 “깊게 쌓을 때 값과 gradient가 불안정해질 수 있음”을 첫 도입에서 그대로 받아 residual과 layer norm의 필요성으로 연결합니다.
- 보호 앵커 `residual`, `gradient`, `layer norm`, `\gamma`, `\beta`, `pre-LN`, `post-LN`이 모두 주 흐름에 남아 있습니다.
- 마지막 문단은 8.3의 causal attention과 이 절의 pre-LN·residual을 함께 지목하고, 8.5에서 attention과 FFN을 pre-LN decoder 블록으로 조립한다고 넘깁니다. 실제 8.5의 예정 목표와 일치합니다.
- 삭제된 보장형 문장은 하류 절의 전제가 아니라 이번 개선에서 제거해야 했던 오개념 위험이므로 하류 인용 손실이 아닙니다.

## 결함 10유형 재검사

1. **그림 주장 거짓 — 재발 없음.** residual 출력 `[2.3, 0.8]`, LN 평균 4·분산 $8/3$·정규화값 $[-1.225,0,1.225]$, 결합 플롯의 40층 범위가 source와 일치하며 mathcheck 3/3 PASS입니다.
2. **목록 어긋남 — 재발 없음.** HTML 버튼과 visual 상태 문단이 3/3/2개이며 라벨·순서가 글자 그대로 일치합니다.
3. **화면 미노출 문자열 — 재발 없음.** `I 직접항`, `feature 축 d=3`, `residual + layer norm`, 결합 결과를 분리할 수 없다는 제한이 실제 화면에 표시됩니다.
4. **결론 변수 누락 — 재발 없음.** 첫 자산은 skip path와 두 gradient 경로, 둘째는 token·feature 축, 셋째는 두 실험 조건·동일 축·층 수·경로 수를 화면에 제공합니다.
5. **좁은 폭 잘림 — 재발 없음.** Route A 각 3상태는 `0 0 920 430`, Route C 2상태는 `0 0 462.036459 274.369717`의 동일 viewBox를 쓰고 SVG는 반응형으로 축소됩니다.
6. **같은 문자열 색 충돌 — 재발 없음.** 파랑은 순전파·활성값, 주황은 gradient·기준선, 회색은 보조 구조로 세 자산의 의미가 일관됩니다.
7. **무출처 단정 — 재발 없음.** 특정 모델·층 수를 보편 법칙으로 사용하지 않고, 안정성 결과를 고정 fixture의 결합 관찰로 한정합니다.
8. **순서 주장 — 재발 없음.** LN의 중심화→표준편차 나눗셈과 pre-LN/post-LN의 연산 순서가 수식과 상태 화면으로 근거화됩니다.
9. **자산 상호작용 — 재발 없음.** residual 단독 구조, layer norm 단독 계산, 결합 stability 비교가 서로 다른 판단을 맡으며 결합 플롯이 앞 두 자산의 단독 인과를 덮어쓰지 않습니다.
10. **실제 반영 누락 — 재발 없음.** staging section·candidate index·HTML·재현 source·legacy bak을 직접 읽고 schema, 코드 stdout, 두 환경의 mathcheck, 상태·ARIA·외부 요청·색 토큰·결정론을 재검사했습니다.

## 아쉬운 점

없음.

## 남은 관찰 (PASS 사유 아님)

- 레거시 stability source는 layer norm 분모에 `1e-8`을 더했지만 신규 Route C fixture는 분산이 0이 되지 않는 조건에서 $\epsilon=0$을 사용합니다. 표시 정밀도와 결론은 바뀌지 않고 본문·자산·저자 보고가 이 조건을 공개하므로 학습 결함으로 보지 않습니다.
- Route A HTML의 일부 한국어 SVG 라벨에는 `data-en` 원문이 없지만, 한국어 학습 화면의 의미·접근성·계산 정합에는 손실이 없습니다. 이는 현재 PASS를 뒤집는 학습 결함이 아니라 향후 글로벌 재생성 경로에서 확인할 운영 관찰입니다.
- Route C는 상태별 `<svg>`가 `role="img"`와 `aria-label`을 갖고 비활성 frame이 `display:none`이며 버튼의 `aria-pressed`가 전환됩니다. Route A처럼 개별 `aria-hidden`을 갱신하지는 않지만 비활성 frame이 접근성 트리에서도 제외되므로 현재 상호작용을 막지 않습니다.

## 자가신고 1건에 대한 판단

1. **stability fixture가 $\gamma=1,\beta=0,\epsilon=0$인 설명용 선형 stack이라는 신고:** 사실과 일치하며 적절히 한정되었습니다. source의 `layer_norm`과 결합 경로를 직접 확인했고, 본문·visual 해설·자산 note·code 설명이 모두 이를 실제 Transformer 일반 보장이 아닌 고정 fixture의 결합 관찰로 제한합니다.

저자 보고의 나머지 실행 주장도 독립 재검사했습니다. schema violation 0건, code `actual == static_output`, worktree와 Desktop viz venv의 mathcheck 각각 3/3 PASS, 상태 3/3/2, 외부 요청·CDN·`allow-same-origin`·토큰 밖 inline hex·`Math.random`·`Date.now`는 모두 0건입니다. pre-LN/post-LN 서술은 원조 Transformer의 post-LN 정의, pre-LN의 초기 gradient·최적화 분석, 최근의 다른 normalization 배치도 존재한다는 1차 문헌과 일치해 “많은 모델이 쓰지만 모두 같지는 않다”는 현재 문면이 과장되지 않습니다.

## 잘 된 점 (되돌리지 말 것)

- residual을 $y=x+F(x)$의 순전파와 $I+\partial F/\partial x$의 역전파로 나눠 보여주고, 직접항이 우회로이지 무손실·완전 안정성 보장이 아니라고 제한한 설명을 보존해야 합니다.
- `residual 없음 → 순전파 skip → 역전파 gradient`의 세 상태에서 같은 구조를 단계적으로 확장하는 시각 서사를 보존해야 합니다.
- layer norm을 batch나 sequence 평균과 명시적으로 구분하고, **각 토큰의 feature 차원 내부**에서 계산한다고 본문·화면·공식·코드에 반복 고정한 축 일관성을 보존해야 합니다.
- $\operatorname{LN}(x)_i=\gamma_i(x_i-\mu)/\sqrt{\sigma^2+\epsilon}+\beta_i$의 완전식과 $\epsilon$, $\gamma_i$, $\beta_i$의 역할을 보존해야 합니다.
- `[2,4,6] → [-2,0,2] → [-1.225,0,1.225]` 손계산이 시각자료와 코드에 정확히 대응하고, 손계산의 $\epsilon=0$과 실제 식의 작은 양수 $\epsilon$을 구분한 설명을 보존해야 합니다.
- 안정성 플롯의 제목·h1·버튼·readout·note·본문·code 설명을 모두 `residual + layer norm` 결합 조건으로 묶고 residual 단독 효과로 분리할 수 없다고 반복한 보호 문장을 보존해야 합니다.
- pre-LN $y=x+F(\operatorname{LN}(x))$와 post-LN $y=\operatorname{LN}(x+F(x))$를 식으로 나란히 두고, 원조 Transformer는 post-LN이지만 현대 구조가 하나로 통일된 것은 아니라고 한정한 서술을 보존해야 합니다.
- code의 마지막 비교를 `residual 없음` 대 `residual + layer norm`으로 명명하고 평평한 norm을 결합 효과라고 못 박은 설명을 보존해야 합니다.
- 세 자산의 고정 seed·동일 상태별 viewBox·버튼 `aria-pressed`·SVG 접근성·외부 요청 0·토큰 색·결정론을 보존해야 합니다.
- 8.3의 깊은 블록 안정성 문제를 받아 8.5의 pre-LN decoder 블록 조립으로 넘기는 절 간 연결을 보존해야 합니다.
