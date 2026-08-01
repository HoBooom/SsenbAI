# 8.2 개선본 독립 검증 보고서

## 판정: FAIL

핵심 과장 표현은 해소됐고 세 시각자료의 난점 분리도 좋아졌지만, multi-head의 중심 계산 경로에서 본문과 화면·코드가 서로 다른 내용을 가르칩니다. 같은 두 head의 번호도 자산 사이에서 바뀝니다. 또한 Route C 생성물의 재생성 소스와 독립 수학 검증 계약이 실제 파일에서 성립하지 않습니다. 세 항목 모두 이번 절의 학습 목표 또는 시각자료 하드 게이트를 직접 훼손하므로 PASS할 수 없습니다.

## 직전 확정본 대비 diff 요약 (직접 확인한 것)

- `id`·`title`·citations는 전부 동일합니다. flow는 **16→19블록**, 배치 visual은 **1→3개**, code는 **1개 유지**입니다.
- “attention 하나=관계 하나”, “head 역할이 저절로 분화”, 모델별 head 수의 포괄 범위 단정은 주 흐름에서 제거됐습니다. 대신 “여러 표현 부분공간에서 서로 다른 패턴을 탐색할 기회”와 “해석 가능한 역할이 보장되지 않음”이 반복 확인됩니다.
- 새 주 흐름은 `head-split-concat-states` → `multi-head-pattern-states` → `head-loop-vs-parallel-states` 순입니다. `multi-head-roles-states`는 staging index에는 남지만 section flow에는 없습니다.
- 세 visual의 상태 수는 **4·2·2**입니다. 각 HTML 버튼 라벨과 `visual.body_md`의 `**[라벨]**` 문단은 글자와 순서가 일치합니다.
- 코드 실제 stdout은 `static_output`과 바이트 단위로 일치합니다. `(3,2)+(3,2)→(3,4)`, `d_model=h×d_head`, Concat, $W^O$, head 수 증가가 무조건 개선이 아니라는 보호 항목도 남아 있습니다.
- 독립 분량 측정은 주 흐름 약 **4,234자**, visual 3, code 1, collapse 0으로 `4,234/600 + 3 + 2.5 ≈ 12.56분`입니다. 목표 10~15분 안입니다.

## 접힘 통독 검사 (접힌 내용 없이 학습 목표에 도달하는가)

`collapse`는 0개입니다. 표현 부분공간, head별 attention, Concat+$W^O$, 수학 나열과 병렬 텐서, 실무 주의가 모두 주 흐름에 있어 접힘 없이 목표에 도달합니다. 아래 FAIL은 접힘 때문이 아니라 주 흐름 자체의 계산 경로 불일치 때문입니다.

## 하류 인용 보존 확인

- 8.1 마지막의 “attention을 여러 묶음(head)으로 나누어 서로 다른 관계를 동시에 찾는다”는 연결과 모순되지 않습니다.
- 8.2 보호 앵커 `여러 표현 부분공간`·`Concat`·`W^O`·`d_model`·`d_head`는 모두 주 흐름에 남아 있습니다.
- staging 파일은 section 하나만 담고 있으며 현 `concept.json`의 다른 절은 바뀌지 않았습니다. 현재 공유 `index.json`도 구 frames 상태 그대로이고, 제안된 8.2 index 항목은 별도 `02-viz-index-items.json`에 격리돼 있습니다.
- 8.6의 옛 절 번호 참조는 이번 보호 대상이 아닌 기존 장 마감 부채로 남아 있습니다.

## 결함 10유형 재검사 (유형별 한 줄: 재발 여부 + 근거)

1. **그림에 대한 거짓 주장 — 재발**: 본문은 head별 학습 투영으로 Q·K·V를 만든다고 하지만 첫 시각과 코드는 원본 X를 바로 reshape해 Q=K=V로 사용합니다.
2. **목록 정합 — 재발**: 같은 `heads=2` fixture가 첫 시각·코드에서는 head 0/1, 패턴 시각에서는 head 1/2로 표기됩니다. 개별 visual 안의 상태 라벨↔해설 일치는 통과합니다.
3. **본문 인용 문자열의 화면 부재 — 없음**: 입력·QKV·attention·Concat·$W^O$ 및 각 상태명이 HTML에 존재합니다.
4. **결론 변수 미노출 — 없음**: seq·d_model·heads·d_head, head별 (3,3) weight와 (3,2) 출력, 최종 (3,4)가 화면에 드러납니다.
5. **좁은 폭 잘림 위험 — 재발 증거 없음**: Route A는 단일 반응형 viewBox, Route C는 상태별 동일 viewBox이며 staging max height 안입니다.
6. **문자열별 색 충돌 — 학습 방해 증거 없음**: 첫 파이프라인의 head 0/1은 primary/orange, 결합 결과는 accent로 유지됩니다. 히트맵 단색조는 weight 크기를 나타냅니다.
7. **무출처 빈도·최상급 단정 — 해소**: 8~96개 일반화와 자동 역할 분화 단정이 사라지고 pruning 관찰도 제한된 보고로 서술됩니다.
8. **순서 없는 것에 순서 주장 — 없음**: 분할→attention→Concat→$W^O$ 순서는 계산 의존성이 있습니다.
9. **자산 간 상호작용 — 재발**: head 번호가 0/1에서 1/2로 바뀌어 동일 fixture의 두 자산을 연속해서 읽을 때 대응이 끊깁니다.
10. **자기보고의 실제 반영 — 재발**: HTML 4종은 존재하지만 현 `.py` 4개는 모두 `.v2-frames.py.bak`과 동일하고 webp만 생성합니다. “생성 소스 재실행 전후 HTML SHA-256 동일” 보고는 현재 파일로 재현되지 않습니다.

## 아쉬운 점

### [심각도: 치명] 학습 투영과 단순 reshape가 같은 Q·K·V 생성 과정처럼 연결됩니다

- **위치**: 개선본 flow 2·3·11·13 / `head-split-concat-states` ②·③ 상태
- **무엇이 아쉬운가**: flow 2는 입력에 head마다 다른 학습 행렬을 곱해 Q·K·V를 만든다고 설명합니다. 그러나 다음 시각은 원본 X의 네 열을 두 묶음으로 그대로 나눈 뒤 `Q₀=K₀=V₀`, `Q₁=K₁=V₁`로 표시하고, 코드 역시 `H = X.reshape(...).transpose(...)`를 Q·K·V 모두로 사용합니다. 학습 투영 행렬은 시각과 코드 계산에 존재하지 않으며, 이를 고정된 항등 투영 예시로 제한하는 설명도 없습니다.
- **왜 문제인가**: 이 절의 핵심은 여러 head가 서로 다른 **학습된 표현 부분공간**에서 attention을 계산한다는 것입니다. 현재 연속 흐름을 따르면 학습자는 multi-head가 원본 임베딩 열을 단순 분할하고 reshape만 하면 Q·K·V가 생긴다고 받아들입니다. 이는 앞 절의 $Q=XW_Q$, $K=XW_K$, $V=XW_V$와도 충돌하며 실제 구현에서 projection과 head-axis reshape의 역할을 구분하지 못하게 합니다.

### [심각도: 중대] 동일한 두 head의 번호 체계가 시각자료 사이에서 바뀝니다

- **위치**: flow 2·3·8·13 / `head-split-concat-states` / `multi-head-pattern-states`
- **무엇이 아쉬운가**: 공유 fixture는 `heads=2`인데 첫 파이프라인과 코드는 두 head를 `head 0`, `head 1`로 부릅니다. 바로 다음 패턴 히트맵과 해설은 이를 `head 1`, `head 2`로 부릅니다. 번호 체계가 바뀐다는 안내는 없습니다.
- **왜 문제인가**: 학습자는 세 시각이 같은 작은 fixture의 연속 설명이라고 안내받습니다. 그 상태에서 `head 1`이 앞 자산의 주황 head인지 뒤 자산의 첫 파랑 패턴인지 대응할 수 없고, 두 head가 세 head처럼 보일 수 있습니다. 이는 shape와 값의 이동을 눈으로 따라가야 하는 대상 학습자의 핵심 학습 경로를 끊습니다.

### [심각도: 중대] Route C 재생성·독립 mathcheck 증거가 현재 산출물과 맞지 않습니다

- **위치**: `visualizations/src/{multi-head-pattern-states,multi-head-roles-states}.py`, 네 `.v2-frames.py.bak`, 네 HTML의 `viz-math.claims`, 저자 보고서 “생성 소스 재실행 전후 SHA-256 동일”
- **무엇이 아쉬운가**: pattern/roles HTML은 `mplsvg` Route C 생성물이라고 표시되지만 같은 이름의 현 `.py`는 `mplsvg`나 HTML을 생성하지 않고 구 webp를 출력하며 `.v2-frames.py.bak`과 바이트가 같습니다. `mathcheck`는 4/4 exit 0이지만 pattern/roles의 `ref`는 fixture 행렬을 다시 flatten하는 동일 데이터 자기복사이고, split의 출력 claim도 fixture Y를 그대로 참조합니다.
- **왜 문제인가**: Route C는 생성 소스 재실행과 정의로부터 독립 재유도가 수학 시각자료의 회귀 방지 계약입니다. 현재 PASS는 HTML이 다시 생성되는지와 표시 attention 값이 정의에서 도출됐는지를 검증하지 못합니다. 이후 텍스트·fixture·화면 중 하나가 바뀌어도 잘못된 수치가 정상으로 통과할 수 있으므로 시각자료 하드 게이트의 신뢰성이 없습니다.

## 남은 관찰 (PASS 사유 아님)

- 실제 HTML에는 사용자가 요구한 입력→head별 Q·K·V/attention→head 출력→Concat→$W^O$의 네 상태가 모두 존재하고, 출력 숫자는 현재 X를 Q=K=V로 둔 단순 fixture를 독립 계산했을 때 표시된 반올림값과 일치합니다. 문제는 숫자 자체보다 이 fixture와 본문이 선언한 학습 투영의 관계입니다.
- `multi-head-roles-states`를 주 흐름에 넣지 않은 판단은 타당합니다. 이미 pattern 자산이 가능한 두 패턴과 “역할 보장 아님”을 보여 주므로, 세 역할 후보 자산을 추가하면 같은 난점을 반복하고 역할 고정 해석을 다시 강화할 위험이 있습니다.
- 브라우저 상호작용을 별도 자동화하지는 않았습니다. HTML DOM·CSS·JS에서 Route A 상태 전환, Route C 버튼/`aria-pressed`, 단일 viewBox와 외부 요청 0을 직접 확인했습니다.

## 자가신고 8건에 대한 판단

1. **메타데이터·블록 수 보존** — 사실입니다. id/title/citations 동일, 16→19블록, visual 1→3, code 1 유지입니다.
2. **분량 12.53분** — 사실상 맞습니다. 독립 산식은 약 12.56분으로 목표 대역 안입니다.
3. **one-head=one-relation·자동 역할 분화 제거** — 사실입니다. 부정·제한 문장까지 주 흐름에 남아 있습니다.
4. **입력→head별 QKV/attention→Concat+$W^O$ 추가** — 화면 요소의 존재는 사실이나, 본문이 선언한 학습 투영과 시각·코드 계산이 같은 경로라는 점은 사실이 아닙니다.
5. **Route A 2종·Route C 2종 이관** — HTML 결과의 표현 경로는 맞지만 Route C 재생성 소스가 현재 파일에 없어 완료 주장으로 받을 수 없습니다.
6. **mathcheck 4/4·소스 재실행 SHA 동일** — mathcheck 4/4는 재현됐습니다. 소스 재실행 보고는 현 `.py`가 HTML을 생성하지 않아 재현되지 않았고, 독립 ref 요건도 충족하지 않습니다.
7. **X fixture 교체와 shape·상태·학습 의도 보존** — X·shape·상태 수와 표시 수치는 확인됐습니다. 다만 QKV 학습 투영이라는 학습 의도는 raw-X reshape로 축소돼 본문과 불일치합니다.
8. **roles 자산 비배치·공유 파일 미수정** — 사실입니다. roles는 staging index에만 있고 flow에는 없으며, concept/index/다른 절은 staging 단계에서 불변입니다.

## 잘 된 점 (되돌리지 말 것)

- “attention 하나=관계 하나”와 “head가 사람이 해석 가능한 역할로 자동 분화”라는 기존 과장을 명시적으로 부정한 문장.
- multi-head를 “여러 표현 부분공간에서 서로 다른 패턴을 탐색할 기회”로 제한하고, 관찰된 패턴을 가능한 사례로만 제시한 설명.
- 입력·head 분할·head별 attention 출력·Concat·$W^O$를 하나의 4상태 화면에 모아 기존 논증 단절을 드러낸 구성 의도.
- pattern visual의 두 상태와 상태별 분리 해설, 각 행의 합 1 및 본문 수치의 화면 일치.
- 수학의 head 나열과 `(batch, heads, seq, d_head)` 병렬 텐서를 분리한 세 번째 시각자료와 실제 batch matmul 설명.
- `MultiHead=Concat(head_i)W^O`, `d_model=h×d_head`, `(3,2)+(3,2)→(3,4)`, code `static_output`, head 수 증가가 무조건 개선이 아니라는 실무 주의.
- 12.56분 분량, 접기 없이도 핵심 목표가 모두 주 흐름에 놓인 점, 중복 roles 자산을 억지 배치하지 않은 판단.

---

# 2차 재검수 — FAIL 해소 확인

## 판정: FAIL

1차의 치명 결함이었던 **학습 투영→head 축→attention 경로 불일치**와 중대 결함이었던 **Route C 재생성·독립 mathcheck 계약 부재**는 실제 파일에서 해소됐습니다. 다만 같은 두 head의 번호 체계는 배치 시각·코드에서는 0/1로 통일됐지만, 바로 인접한 대표 공식과 산문이 여전히 `head_1, head_2, …, head_h`를 사용합니다. 1기반 수학 표기와 0기반 고정 예시의 경계가 설명되지 않아 이전 번호 결함이 주 흐름에 부분 잔존합니다.

## 이전 FAIL 3건 해소 확인

| 이전 지적 | 판정 | 직접 재현한 근거 |
|---|---:|---|
| 학습 투영과 단순 reshape 혼동 | **해소** | 본문·시각·코드가 모두 `XW_i^{Q,K,V}` 투영 → `(heads,seq,d_head)` 축 배치 → head별 scaled dot-product attention 순서입니다. 고정 fixture는 열 선택 W와 `Q=K=V`를 쓰며, 실제 모델은 서로 다른 학습 가능한 dense W를 쓴다는 경계가 본문·visual 해설·HTML note·code 주석에 반복 명시됩니다. |
| 같은 두 head의 0/1↔1/2 혼용 | **부분 해소** | 세 배치 visual과 코드 출력은 head 0/1로 통일됐고 상태 라벨도 일치합니다. 그러나 대표 공식은 `head_1,…,head_h`, 이후 산문은 `head_1,head_2,…`를 그대로 사용해, `h=2`인 같은 절에서 head 2가 다시 보입니다. |
| Route C source·독립 mathcheck 미재현 | **해소** | 정확한 asset-id `.py` 4개를 격리 임시 트리에서 실행했고, 생성 HTML SHA-256이 원본과 **4/4 동일**했습니다. mathcheck도 **4/4 통과**했습니다. split은 X·W에서 투영과 attention을 재계산하고, pattern은 원시 부분공간에서 scaled dot-product를, roles는 원시 score에서 row-softmax를 JS와 SymPy가 각각 계산합니다. |

## 직전 확정본 대비 diff 요약 (직접 확인한 것)

- flow 19블록, visual 3, code 1, collapse 0을 유지합니다. id·title·citations도 기준선과 동일합니다.
- `head-split-concat-states`의 ② 상태가 X와 열 선택 W의 실제 행렬곱을 보여 주며, ③ 상태는 이 fixture에 한정해 `Q_i=K_i=V_i=XW_i`를 사용합니다.
- 코드는 W를 명시하고 `np.einsum("sd,hdk->hsk", ...)`로 Q·K·V를 만든 뒤 배치 행렬곱을 실행합니다. 실제 stdout은 `static_output`과 바이트 단위로 일치합니다.
- 배치 visual 상태 수 4·2·2와 `visual.body_md`의 상태별 문단 라벨은 전부 글자·순서가 일치합니다. 활성 외부 요청 0, 랜덤·시간 의존 0, 상태별 viewBox 일치입니다.
- 주 흐름 독립 집계는 약 4,622자, visual 3, code 1로 `4,622/600 + 3 + 2.5 ≈ 13.20분`이며 10~15분 안입니다.

## 접힘 통독 검사 (접힌 내용 없이 학습 목표에 도달하는가)

collapse는 0개입니다. 투영·head 축·attention·Concat·$W^O$·병렬 텐서·실무 주의가 모두 주 흐름에 있어 접힘 없이 목표에 도달합니다. 현재 FAIL은 핵심 내용 누락이 아니라 동일 head의 표기 대응이 설명 없이 바뀌는 문제입니다.

## 하류 인용 보존 확인

- 8.1의 “여러 묶음(head)으로 나누어 서로 다른 관계를 동시에 찾는다” 연결을 이어받습니다.
- `여러 표현 부분공간`·`Concat`·`W^O`·`d_model`·`d_head`, `(3,2)+(3,2)→(3,4)`, head 수 증가가 무조건 개선이 아니라는 보호 앵커가 모두 주 흐름에 남아 있습니다.
- 개선본은 staging section 한 개와 staging index fragment로 격리돼 있고, 현 concept의 다른 절·공유 index·frontend·notes는 바뀌지 않았습니다.

## 결함 10유형 재검사 (유형별 한 줄: 재발 여부 + 근거)

1. **그림에 대한 거짓 주장 — 해소**: 학습 투영과 고정 열 선택 fixture의 경계가 본문·그림·코드에서 일치합니다.
2. **목록 정합 — 부분 재발**: 배치 visual·상태 해설·코드는 0/1이지만 대표 공식·산문은 1/2…h입니다.
3. **화면에 없는 문자열 인용 — 없음**: X·W·QKV·attention·Concat·$W^O$와 모든 상태명이 HTML에 있습니다.
4. **결론 변수 미노출 — 없음**: shape, W 투영, head별 score/output, 최종 너비가 화면에 보입니다.
5. **좁은 폭 잘림 — 재발 증거 없음**: 단일 반응형 viewBox와 staging max height가 정합합니다.
6. **색 충돌 — 없음**: head 0 primary, head 1 orange, 결합 accent, heatmap weight 단색조가 유지됩니다.
7. **무출처·과장 — 해소 유지**: one-head=one-relation 및 역할 자동 분화 단정이 없습니다.
8. **근거 없는 순서 — 없음**: 투영→축 배치→attention→Concat→$W^O$는 계산 의존 순서입니다.
9. **자산 간 상호작용 — 부분 재발**: 자산끼리는 0/1로 맞지만 인접 대표 공식과 번호가 맞지 않습니다.
10. **자기보고 실제 반영 — 부분 재발**: source/SHA/mathcheck 보고는 재현됐지만 “본문·수식까지 0기반 통일”은 대표 공식과 산문 때문에 문자 그대로 성립하지 않습니다.

## 아쉬운 점

### [심각도: 중대] 0기반 고정 예시와 1기반 대표 공식의 경계가 설명 없이 남아 있습니다

- **위치**: 개선본 formula 블록 `MultiHead=Concat(head_1,…,head_h)W^O`, “수학의 head 나열과 코드의 병렬 텐서” 산문 / 인접 세 visual·code
- **무엇이 아쉬운가**: 같은 절의 고정 예시는 두 head를 끝까지 head 0과 head 1로 부르고, 수학 나열 시각도 `head₀`, `head₁`, `headₕ₋₁`로 바뀌었습니다. 그러나 대표 공식은 `head_1,…,head_h`, 이어지는 산문은 `head_1,head_2,…`를 사용합니다. 수학과 코드가 서로 다른 시작 번호를 쓴다는 설명은 없습니다.
- **왜 문제인가**: 대상 학습자는 값과 shape을 화면 사이에서 직접 대응해야 합니다. `h=2` 예시에서 head 0/1을 본 직후 head 1/2가 나타나면 head 1이 어느 화면과 대응하는지, head 2가 새로운 세 번째 head인지 구분할 근거가 없습니다. 이전 라운드의 자산 간 번호 혼용은 줄었지만, 동일한 대응 단절이 대표 공식 경계로 이동했습니다.

## 남은 관찰 (PASS 사유 아님)

- `multi-head-pattern-states` 내부 state id `head-1`·`head-2`는 DOM 식별자이고, 학습자에게 보이는 버튼·aria·본문은 head 0/1이므로 판정 결함에 포함하지 않았습니다.
- 네 asset-id wrapper는 공용 Route A/C generator를 호출해 자기 자산뿐 아니라 같은 경로의 짝 자산도 함께 재생성합니다. 결과는 4/4 결정론적이며 현재 학습이나 계약을 깨는 증거가 없어 FAIL 사유로 삼지 않았습니다.
- `multi-head-roles-states`를 주 흐름에 두지 않은 판단은 계속 타당합니다. 배치된 pattern 자산과 난점이 겹치며 고정 역할 해석을 강화할 수 있기 때문입니다.

## 자가신고 8건에 대한 판단

1. **학습 투영→head 축→attention 분리** — 사실입니다.
2. **고정 fixture의 단순화 경계** — 충분하며 실제 모델과 혼동되지 않게 네 매체에 명시됩니다.
3. **본문·시각·수식의 head 0/1 통일** — 배치 시각과 코드는 사실이나 대표 공식·산문까지 포함하면 사실이 아닙니다.
4. **정확한 asset-id source 4종** — 사실입니다. 네 entry point가 존재하고 해당 HTML 생성 여부를 확인합니다.
5. **source 재실행 SHA 동일** — 격리 재실행으로 4/4 재현했습니다.
6. **독립 mathcheck 정의·4/4 PASS** — 사실입니다. 이전 fixture 자기복사 ref가 원시 입력/수식 재유도로 바뀌었습니다.
7. **코드 출력·상태 라벨·분량** — stdout 일치, 라벨 4·2·2 전건 일치, 약 13.20분으로 모두 통과합니다.
8. **roles 비배치·다른 절/공유 파일 불변** — 사실입니다.

## 잘 된 점 (되돌리지 말 것)

- 투영 $XW_i^{Q,K,V}$와 head-axis reshape를 서로 다른 단계로 분리한 핵심 문장.
- 열 선택 W와 `Q=K=V`는 손계산 fixture에만 적용되고 실제 모델은 서로 다른 학습 dense W를 쓴다는 경계 설명.
- X→W 투영→head별 attention→Concat→$W^O$를 같은 fixture로 연결한 4상태 시각과 실제 einsum 코드.
- 과장 제거, 가능한 attention 패턴으로만 제한한 히트맵 해설, 역할 자동 분화 부정.
- asset-id source 4종의 결정론적 재생성, 독립 수학 ref, mathcheck 4/4 통과.
- 4·2·2 상태 라벨 정합, static_output, 13.20분 분량, 보호 앵커, roles 숨김 판단.

---

# 3차 최종 재검수

## 판정: PASS

2차의 유일 잔존 결함이 해소됐습니다. 대표 공식은 `head_0,…,head_{h-1}`로 바뀌었고, 인접 산문도 이 절이 코드·시각자료와 같은 0기반 번호를 사용한다고 명시합니다. 세 배치 시각과 code의 head 0/1에 그대로 대응하며, 이전에 통과한 투영 경로·source/SHA·mathcheck·상태 라벨·보호 앵커도 회귀하지 않았습니다.

## 직전 확정본 대비 diff 요약 (직접 확인한 것)

- formula: `Concat(head_0,…,head_{h-1})W^O`로 통일됐습니다.
- 인접 산문: `head_0,head_1,…,head_{h-1}`를 사용한다고 명시하며, 구 `head_1,head_2,…,head_h` 나열은 없습니다.
- 세 배치 visual의 학습자 노출 라벨은 head 0/1이며, 4·2·2 상태와 `body_md` 라벨이 전건 일치합니다.
- section 코드 stdout은 `static_output`과 일치하고, staging section을 병합한 concept는 backend validation violation 0입니다.
- HTML 4종 SHA-256은 2차 source 격리 재실행 때 일치한 값과 동일합니다. 정확한 asset-id source 4종의 Route A/C 진입점도 유지됩니다.
- 배치 HTML 3종 mathcheck 3/3을 최소 재실행해 통과했습니다. 숨김 roles HTML은 SHA가 2차 검증값과 동일해 2차의 source 재생성·mathcheck PASS 증거가 보존됩니다.

## 접힘 통독 검사 (접힌 내용 없이 학습 목표에 도달하는가)

collapse 0개 상태가 유지됩니다. 학습 투영→head 축→attention→Concat+$W^O$, 병렬 텐서, 실무 주의가 모두 주 흐름에 있습니다.

## 하류 인용 보존 확인

8.1 연결과 `여러 표현 부분공간`·`Concat`·`W^O`·`d_model`·`d_head` 보호 앵커가 모두 남아 있습니다. staging 범위 밖의 concept 절·공유 index·frontend·notes는 이번 재검수에서 수정되지 않았습니다.

## 결함 10유형 재검사 (유형별 한 줄: 재발 여부 + 근거)

1. **그림에 대한 거짓 주장 — 없음**: XW 투영과 fixture 단순화 경계가 본문·화면·코드에서 일치합니다.
2. **목록 정합 — 해소**: 대표 공식·산문·배치 visual·code가 0기반 head 표기를 공유합니다.
3. **화면 문자열 부재 — 없음**: QKV·attention·Concat·$W^O$와 상태명이 HTML에 있습니다.
4. **결론 변수 미노출 — 없음**: 투영 W, shape, head별 출력, 최종 너비가 화면에 드러납니다.
5. **좁은 폭 잘림 — 재발 없음**: 반응형 단일 viewBox와 staging max height가 유지됩니다.
6. **색 충돌 — 없음**: head 0 primary, head 1 orange, 결합 accent가 유지됩니다.
7. **무출처·과장 — 재발 없음**: one-head=one-relation·역할 자동 분화 단정이 없습니다.
8. **근거 없는 순서 — 없음**: 단계 순서는 계산 의존성과 일치합니다.
9. **자산 간 상호작용 — 해소**: 모든 배치 자산과 대표 공식의 head 대응이 0/1로 이어집니다.
10. **자기보고 실제 반영 — 확인**: formula·산문 수정과 이전 PASS 항목을 실제 파일에서 재현했습니다.

## 아쉬운 점

없습니다.

## 남은 관찰 (PASS 사유 아님)

- Route C의 내부 DOM state id `head-1`·`head-2`는 생성기 식별자이고 학습자 노출 라벨은 head 0/1입니다. 학습 대응을 방해하지 않습니다.
- worktree `tools/viz/.venv`의 matplotlib 누락은 환경 문제이며, 2차에서 별도 정상 venv와 격리 임시 트리로 검증한 콘텐츠 source/SHA 정합과 구분됩니다.

## 자가신고 5건에 대한 판단

1. **대표 공식 0기반 통일** — 사실입니다.
2. **인접 산문의 0기반 명시** — 사실입니다.
3. **투영 경로·단순화 경계 유지** — 사실입니다.
4. **source/SHA/mathcheck 유지** — SHA·entry point·최소 mathcheck 회귀로 확인했습니다.
5. **상태 라벨·보호 앵커·static_output 유지** — 사실입니다.

## 잘 된 점 (되돌리지 말 것)

- `head_0,…,head_{h-1}` 대표 공식과 0기반 표기임을 명시한 인접 산문.
- 학습 투영과 head-axis reshape를 분리하고, 열 선택 W·`Q=K=V`를 손계산 fixture로만 제한한 설명.
- X→QKV 투영→head별 attention→Concat→$W^O$의 4상태 시각과 einsum 코드.
- one-head=one-relation·역할 자동 분화 과장을 부정한 문장과 가능한 패턴으로 제한한 해설.
- 결정론적 asset-id source, 독립 mathcheck 정의, 4·2·2 상태 라벨, static_output, 분량·하류 앵커, roles 비배치 판단.
