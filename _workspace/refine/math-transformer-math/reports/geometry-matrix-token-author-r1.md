# 8장 geometry·matrix·token 개선 — 저자 r1

- 대상: `math.transformer-math`
- 날짜: 2026-08-01
- 판정: **저자 단계 완료 — 독립 검수 요청 가능**
- 범위: staging 6절, visual index, 노출 interactive HTML 22개와 생성 source

## 결과 요약

기준선 FAIL의 네 핵심 원인을 닫았습니다.

1. **fixture·shape 사슬**: 서로 다른 교육 목적의 fixture를 억지로 하나로 합치지 않고, 각 visual과 staging 본문에 입력·출력·다음 전달·fixture 전환 이유를 명시했습니다.
2. **결론 변수 미노출**: §1에 의미공간과 위치 벡터 덧셈, §3에 동일 `it` Query의 텍스트→Q/K 방향→`QKᵀ` 행 전환 visual을 추가했습니다.
3. **독립 투영의 직렬 오독**: fused QKV를 `X`에서 Q/K/V로 동시에 갈라지는 fan-out 구조로 바꿨습니다.
4. **모바일 공백·overflow·높이 변화**: 공통 340/400px 강제 높이와 9px 활성 라벨을 제거하고, finite state 높이를 잠갔으며 토큰 화살표를 독립 DOM 요소로 바꿨습니다. 298px에서 가장 높은 자산도 710px로 index의 720px 상한 안입니다.

## 절별 개선

### §1 embedding과 positional encoding

- `embedding-position-vector-states` 신규: `의미공간 — 설명용 2D 투영` → `pos 0 — 벡터 덧셈` → `pos 2 — 벡터 덧셈`.
- 의미공간은 설명용 투영임을 명시하고, 위치 덧셈은 기존 `d=4` fixture의 첫 두 성분을 정확히 사용했습니다.
- `positional-encoding-frequency-states`의 상태 라벨을 한국어 학습 문장과 일치시켰습니다.
- 절 마지막 전달값을 `X:(3,4)`로 고정했습니다.

### §2 Q·K·V

- `qkv-projection-states`를 축 있는 2D 벡터 플롯으로 재구성해 같은 `x=[1,2]`가 `Q=[3,2]`, `K=[2,1]`, `V=[2,2]`의 서로 다른 방향이 되는 것을 보이게 했습니다.
- §1의 `(3,4)`와 별개인 **2×2 손계산 fixture**임을 본문과 자산에 표시했습니다.
- fused 상태를 순차 화살표가 아닌 `X → {Q,K,V}` fan-out으로 바꾸고, `Q/K`는 score로, `V`는 weighted sum으로 전달됨을 분리했습니다.

### §3 scaled dot-product attention

- `attention-token-vector-matrix-states` 신규: 동일 `it` Query를 `① 텍스트 토큰 관계` → `② Q·K 방향과 내적` → `③ QKᵀ의 it 행`으로 추적합니다.
- `attention-three-steps-states`는 실제 토큰 행·열과 shape를 표시합니다: score `(2,3)` → 행별 softmax `(2,3)` → `weights·V` `(2,2)`.
- 기존 핵심 수치 `0.707`, `0.401`, `6.017`을 보존했습니다.
- scaling visual은 별도의 6-key 포화 비교 fixture임을 명시하고 상태 라벨을 `스케일링 전` / `1/√d로 스케일링`으로 맞췄습니다.

### §4 multi-head attention

- `head-split-concat-states`를 `projected Q·K·V` → `head 축 reshape` → `head별 scaled attention` → `concat → W_O`로 재구성했습니다.
- raw `X`가 아니라 projection 결과가 reshape 대상임을 고정했습니다.
- Q/K/V와 두 head의 실제 수치 예를 유지하되, 좁은 화면에서는 중복 행렬을 요약 tile로 합쳐 298px 높이를 709px로 낮췄습니다.

### §5 residual과 layer norm

- 기존 PASS인 residual 비교 fixture, LayerNorm affine 전후, 수식 경계를 보존했습니다.
- 경로 C visual의 상태별 SVG crop 차이는 공통 frame aspect ratio로 흡수해 상태 전환 높이 변화만 제거했습니다.

### §6 전체 구조와 AI 연결

- `transformer-block-pipeline-states`를 전체 구조도로 바꿔 embedding이 반복 블록 밖에 있고, MHA 안에 QKV·scaled attention·concat/`W_O`가 포함되며, residual/norm 경계가 두 번 있고, 그 전체 block이 `×N`임을 보였습니다.
- LLM은 token strip, ViT는 patch grid→sequence→position→attention, 추천은 item timeline→vector token→next-item 예측으로 바꿨습니다.
- 서사·연결 절의 코드 0개 원칙은 그대로 유지했습니다.

## fixture·shape 연결표

| 범위 | 입력 | 출력 | 다음 전달 | 전환 이유 |
|---|---|---|---|---|
| §1 본문 | token id / embedding row / PE row | `X:(3,4)` | QKV projection | 문장 입력의 실제 shape |
| §2 손계산 | `X:(2,2)`, `W_*:(2,2)` | `Q,K,V:(2,2)` | `QKᵀ`, `weights·V` | 투영을 손으로 검산하기 위한 별도 fixture |
| §3 cross-attention | `Q:(2,2)`, `K,V:(3,2)` | score/weight `(2,3)`, context `(2,2)` | multi-head | 직사각 행렬 shape를 관찰하기 위한 별도 fixture |
| §3 scaling | score row `(6,)`, `d_k=64` | weight `(6,)` | `weights·V` | softmax 포화만 격리 |
| §4 head split | projected `Q,K,V:(3,4)` | heads `(2,3,2)` → concat `(3,4)` | residual | head 축 reshape·복원을 관찰 |

이 표의 각 전환은 자산의 `입력 / 출력 / 다음 전달 / fixture` 문구와 staging 해설에도 같은 뜻으로 회수했습니다.

## 모바일·상태 동작

- 토큰 화살표를 pseudo-element의 음수 위치에서 실제 flex item으로 변경했습니다.
- matrix cell·axis label·token·SVG text의 최솟값을 10px로 확인했습니다.
- direct HTML은 모든 상태의 최대 높이를 측정해 stage를 잠그고, resize 때 사용자가 선택한 `current` 상태와 `aria-pressed`를 보존합니다.
- matplotlib HTML은 tight crop이 상태마다 달라도 frame이 공통 aspect ratio를 소유합니다.
- 활성 source/HTML에서 기준선의 `min-height:340px`, `min-height:400px`, `font-size:9px` 패턴은 0건이었습니다. 동결 legacy `.v2-frames.py.bak`는 수정하지 않았습니다.

## 검증 증거

### schema·index·code

- staging section JSON: **6/6 parse**.
- staging을 canonical 메타에 메모리 병합한 `validate_concept`: **violations 0**.
- code 직접 실행과 `static_output`: **5/5 일치**.
- index: **23개 = interactive 22 + hidden frames 1**.
- staging visible ref: **22**, unique **22**, missing **0**, `bound_section` mismatch **0**.
- 상태 버튼: **64개**.

### 수학·생성 재현성

- `python3 -m py_compile visualizations/src/*.py`: **PASS**.
- `tools/viz/mathcheck.py`: **22/22 PASS**.
- 22 HTML + index, 총 **23파일**을 source에서 두 번 생성한 SHA-256: **byte-identical**.
- `Math.random`, `Date.now`, `requestAnimationFrame`, slider/input, 외부 network 참조: **0**. SVG namespace는 제외했습니다.

### 실제 Chromium 전수

22개 HTML의 64상태를 298/360/770px에서 모두 클릭하고, 선택 후 resize까지 검사했습니다.

| viewport | 외부 overflow | 내부 cell/token overflow | 상태 높이 변화 | 높이 범위 | 최소 글자 | console/page error |
|---:|---:|---:|---:|---:|---:|---:|
| 298px | 0 | 0 | 0px | 459–710px | 10px | 0 |
| 360px | 0 | 0 | 0px | 469–704px | 10px | 0 |
| 770px | 0 | 0 | 0px | 392–668px | 10px | 0 |

resize 뒤 선택 버튼과 렌더 상태의 불일치도 0건이었습니다.

## 보호·미수정 범위

- canonical `concept.json`, `notes.md`, frontend mirror, dev ledger는 수정하지 않았습니다.
- §5의 수치 fixture·설명 경계는 보존했습니다.
- 기존 code/static_output 5개와 §6 코드 0개를 보존했습니다.
- legacy frames와 `.v2-frames.py.bak`를 삭제하거나 재작성하지 않았습니다.

## 독립 검수 요청

다음 네 지점을 우선 확인해 주세요.

1. 서로 다른 fixture 전환 이유가 학습자에게 충분히 명시적인가.
2. §1 의미공간과 §3 토큰→벡터→행렬 bridge가 “설명용 좌표 = 실제 이해의 증거”로 과장되지 않는가.
3. fused QKV와 multi-head의 포함·병렬 관계가 순차 파이프라인으로 오독되지 않는가.
4. 298px에서 10px 라벨과 720px 높이 상한을 지키면서 행렬/tensor 정보가 충분히 읽히는가.
