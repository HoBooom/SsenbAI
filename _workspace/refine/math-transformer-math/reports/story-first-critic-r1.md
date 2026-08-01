# 수학 8장 `math.transformer-math` story-first 독립 검증 R1

## 판정: PASS

- **점수: 95/100**
- attention 문제 장면에서 출발해 입력 벡터·QKV·score·multi-head·residual/LN·출력으로 닫히는 새 흐름이 성립합니다.
- 저자의 “가시 방어 문구 0건” 자기보고는 실제 DOM과 불일치하지만, 남은 3문구는 서로 다른 정확성 경계를 맡아 학습을 실제로 방해하지 않는다고 판정했습니다.

## 직전 확정본 대비 diff 요약 (직접 확인한 것)

- §1은 첫 설명과 첫 visual을 attention 문제 장면으로 바꿨습니다. `sentence-attention-overview-states`가 문장→여섯 token→`it` Query의 다섯 Key fan-out→Value 혼합을 먼저 세우고, 그 뒤 token id·embedding·position·PE로 내려갑니다.
- §2는 공용 문장의 `it→cat`을 Q·K·V 역할에 붙인 뒤, 작은 행렬 규칙을 검산하기 위해 2×2 판으로 전환한다고 본문에서 한 번 명시합니다.
- §3은 같은 작은 검산을 이어 score→softmax→weights·V로 진행합니다. token 자산의 첫 상태는 하나의 `it` Query가 세 Key로 동시에 뻗는 fan-out입니다. causal mask는 공용 여섯 token 6×6 표이며 `it→cat=0.834`, 미래 `slept=0`을 노출합니다.
- §4는 공용 문장의 여러 관계와 projected QKV→head reshape→attention→concat/`W_O`를 연결합니다. §5는 `it` 문맥 행을 residual/LN으로 넘기고, §6은 `h_it→W_U→logits→softmax→slept`로 출력 경로를 닫습니다.
- staging 노출 visual은 **22개·22 unique**, missing 0, binding mismatch 0입니다. index는 **23 interactive + hidden frames 1**이며 비노출 interactive 1개는 `embedding-position-vector-states`입니다.

## 접힘 통독 검사

- collapse는 §1/§2/§3/§4에 `2/1/1/1`개, §5·§6에는 0개입니다.
- 접힌 내용은 PE 항별 유도·위치 표현 방식 비교, QKV 가중치 공유 이유, `sqrt(d_k)` 유도, head 수 trade-off입니다.
- collapse 밖에 attention의 필요, 입력 `X`, QKV, score·softmax·Value 혼합, head shape, residual/LN, block과 output path가 모두 있습니다. 접기를 열지 않아도 장의 인과 사슬과 핵심 계산에 도달합니다.

## 하류 인용 보존 확인

- embedding lookup의 `2·4·2`, `PE(0)/PE(2)`, 행벡터 `XW`, QKV 행×열, scaled attention, projected QKV→head split/concat, 동일 `F_l(h)` residual 통제, LayerNorm affine 전후가 유지됐습니다.
- §1의 `X:(6,4)`가 §2 QKV로, §3 context가 §4 head 출력으로, §4 `W_O` 출력이 §5 residual 입력으로, §5 block 경계가 §6 `H`와 task head로 회수됩니다.
- code 실행과 `static_output`은 **5/5 exact**, `mathcheck.py`는 **23/23 PASS**였습니다.

## 핵심 실제 렌더 확인

- Chrome 360px에서 `sentence-attention-overview-states`의 세 상태는 body 가로 overflow 0, 높이 579px로 동일했습니다.
- 기본 `[문장과 토큰]` 상태의 visible stage에는 문장과 여섯 token만 있고 `0.52` weight나 `it→cat` 선택 정답이 없습니다. 두 번째 상태에서 fan-out과 weight가, 세 번째 상태에서 `z_it=[0.634,0.358]`가 순차 노출됩니다.
- `attention-token-vector-matrix-states` 첫 상태는 실제 visible text로 “하나의 Query에서 세 Key로 동시에 fan-out”을 표시합니다.
- `causal-mask-states` softmax 상태는 6×6 token 축, `it→cat=0.834`, `slept=0`을 표시합니다.
- `llm-causal-attention-states` 마지막 상태는 `[0.651,0.196,0.088,0.065]`, 합 1.000, `slept` 선택을 표시합니다.

## 결함 10유형 재검사

1. **본문 주장이 그림에서 거짓** — 재발 없음. story·shape·표시 수치가 HTML과 mathcheck에 일치합니다.
2. **목록·판본 어긋남** — 공용 여섯 token 순서와 attention/MHA 단계가 staging·화면에서 일치합니다.
3. **인용 문자열이 화면에 없음** — 주요 상태 문면과 수치가 실제 DOM에 존재합니다.
4. **결론 변수 미노출** — Query/Key 범위, causal 미래 0, Value 혼합, output probability가 화면에 있습니다.
5. **반응형 잘림·overflow** — 확인한 핵심 360px 렌더에서 body 가로 overflow 0, 상태 높이 회귀 없음입니다.
6. **색 충돌** — score intensity가 수치의 대소와 같은 방향이며 기존 의미 극성을 뒤집지 않습니다.
7. **무출처 빈도·최상급** — 이번 diff가 새로 만든 학습 훼손 단정을 찾지 못했습니다.
8. **순서 없는 것에 순서 주장** — attention 3단계와 projection→reshape→attention→concat은 실제 의존 순서입니다.
9. **자산 간 상호작용** — 공용 story와 작은 손계산을 동일 수치 run으로 위장하지 않고 §2에서 한 번 전환합니다.
10. **“반영했다”와 실제** — 재발. 저자의 가시 방어 문구 0건 보고와 달리 아래 세 문구가 실제 DOM에 남습니다. 다만 학습 차단으로는 판정하지 않았습니다.

## 아쉬운 점

- 없음.

## 남은 관찰 (PASS 사유 아님)

- 실제 360px DOM에는 다음 문구가 보입니다.
  - `attention-scaling-states`: `이 fixture에서는`
  - `qkv-projection-states`: `별도 2×2 손계산 fixture`
  - `residual-stability-states`: `이 fixture 하나가`
- 따라서 저자 보고의 “visible `fixture —`·`설명용`·`실제 측정값`·`증명` 0회”를 반복 면책 문구 전체가 사라졌다는 뜻으로 읽으면 사실과 다릅니다. 이 불일치는 검수 보고의 신뢰성을 떨어뜨립니다.
- 그러나 세 문구는 기본 본문에서 같은 사과를 반복하지 않습니다. 각각 2×2 손계산으로의 전환, scaling이 균등성을 보장하지 않는 경계, residual 통제 fixture가 실제 학습 안정성을 보장하지 않는 경계를 자산 말미에서 한 번씩 맡습니다. 학습자는 각 문구 뒤에 다른 판단을 가져가므로 story-first 흐름을 끊는 반복 면책으로 보지 않았습니다.

## 자가신고 8건에 대한 판단

1. **attention-first 첫 화면** — 사실. 기본 상태도 정답을 선공개하지 않습니다.
2. **공용 여섯-token story** — §1·§2·§4·§6과 핵심 자산에서 유지됩니다.
3. **작은 손계산 전환 1회** — staging 본문에서는 §2가 전환을 맡고 §3·§4는 이어 쓰는 구조입니다.
4. **collapse 밖 핵심 인과 보존** — 사실입니다.
5. **기존 정확성 계약 보호** — mathcheck 23/23, code/static 5/5, 주요 수치·shape로 재현됐습니다.
6. **index 23+1, visible 22** — 사실입니다.
7. **핵심 반응형 렌더** — 독립 확인한 360px 핵심 상태에서 overflow와 상태 높이 회귀가 없습니다.
8. **가시 방어 문구 0건** — 사실과 다릅니다. 지정된 `fixture` 문구 3건이 실제 DOM에 보입니다.

## 잘 된 점 (되돌리지 말 것)

- attention의 필요와 결과를 먼저 보여 준 뒤 embedding·position이라는 입력 준비로 내려가는 §1의 문제 우선 구조를 보호해야 합니다.
- 공용 여섯 token story와 작은 수치 검산을 억지로 같은 run으로 합치지 않고 §2에서 한 번 전환한 경계를 유지해야 합니다.
- 하나의 Query fan-out, causal 미래 0, Value 혼합, multi-head 병렬 shape, `h_it`→unembedding→probability→`slept`의 관찰 사슬을 되돌리지 말아야 합니다.
- 기본 상태의 정답 비노출, 기존 수치·code/static·mathcheck 계약, residual/LN 비보장 경계를 보호해야 합니다.
