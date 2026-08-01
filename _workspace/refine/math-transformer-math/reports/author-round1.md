# 수학 8장 `transformer-math` 개선 저자 보고 — Round 1

## 결과

- §1은 baseline PASS 원문을 그대로 유지했습니다(변경 블록 0).
- FAIL이었던 §2~§6은 각각 QKV convention, attention shape/scaling, projected head reshape, residual/LN 보장 범위, 실제 Transformer block 포함 관계를 교정했습니다.
- concept가 참조하는 visible visual 19개를 `frames`에서 자체완결 HTML `interactive`로 이관했습니다. hidden `multi-head-pattern-states` 1개는 frames 상태로 유지했습니다.
- 원본 19개 source는 같은 id의 `src/*.v2-frames.py.bak`으로 보존했고 `frames/` 20개 디렉터리와 webp는 삭제하지 않았습니다.
- `concept.json`, notebook, frontend, 다른 장은 수정하지 않았습니다. staging section과 visual/index만 변경했습니다.

## 본문 diff와 판단

| 절 | 변경 블록 | 핵심 개선 | 관찰 뒤 학습자가 내릴 판단 |
|---|---:|---|---|
| §1 embedding·위치 | 0 | baseline PASS 보호 | token id는 주소이고 embedding+위치가 §2의 X가 됩니다. |
| §2 Q·K·V | 2 | 첫 visual을 열벡터 $Wx$ 화살표에서 본문과 같은 행벡터 $xW$ 숫자 격자로 교체했습니다. | $X:(n,d_{model})$ 오른쪽에 $W:(d_{model},d_k)$를 곱합니다. |
| §3 scaled attention | 9 | self-attention $n×n$과 $n_q×n_k$ 일반 범위를 연결하고 scaling을 softmax 포화 완화로 한정했습니다. | 직사각 shape는 길이가 다른 attention 예이고, scaling은 균등화 보장이 아닙니다. |
| §4 multi-head | 7 | `projection→reshape→attention→concat→W^O`를 고정하고 설명용 head weight의 provenance를 밝혔습니다. | raw X 열을 head에 고정 배정하지 않으며 특정 head 역할은 자동 보장되지 않습니다. |
| §5 residual·LN | 10 | residual-only 비교로 변수를 격리하고 $I+J_F$의 보장 범위, affine 전후를 분리했습니다. | identity 항은 도움이지 gradient 보장이 아니며 평균0·분산1은 affine 전 $\hat{x}$의 성질입니다. |
| §6 AI 연결 | 7 | embedding 반복을 block 밖으로, scaled attention을 MHA 안으로, FFN과 두 번째 residual/norm 경계를 block 안으로 옮겼습니다. | 한 block은 MHA와 FFN 두 sublayer이고 embedding은 층마다 반복되지 않습니다. |

보호된 code/static output은 원본과 5/5 정확히 같습니다. §4의 보호 코드 변수 `X`는 바꾸지 않고, projection을 재현하는 코드가 아니라 projected tensor 자리에서 reshape/restore shape만 확인하는 fixture라고 explanation을 한정했습니다.

## 분량

추정식: `주 흐름 문자수/600 + visible visual×1.0 + code×2.5`. collapse는 전 절 0개입니다.

| 절 | baseline 문자/분 | Round 1 문자/분 | 판단 |
|---|---:|---:|---|
| §1 | 6,357 / 16.1 | 6,357 / 16.1 | PASS 절 불필요 재작성 금지에 따라 유지 |
| §2 | 5,746 / 15.1 | 5,605 / 14.8 | 목표 대역 |
| §3 | 6,188 / 15.8 | 5,440 / 14.6 | 반복 설명을 덜고 shape·scaling 판단은 강화 |
| §4 | 6,329 / 16.0 | 5,712 / 15.0 | 목표 상단 |
| §5 | 6,216 / 15.9 | 5,652 / 14.9 | 목표 대역 |
| §6 | 6,317 / 14.5 | 5,928 / 13.9 | 목표 대역 |

## 시각자료 경로와 관찰 결정

| 절 | visual | 경로 | 상태 | 관찰 뒤 결정 |
|---|---|---|---:|---|
| §1 | `embedding-lookup-states` | A 숫자 격자 | 3 | id는 크기가 아닌 행 주소입니다. |
| §1 | `position-added-input-states` | A 숫자 격자 | 2 | 같은 embedding도 PE가 다르면 입력이 달라집니다. |
| §1 | `positional-encoding-frequency-states` | C mplsvg 곡선 | 3 | 차원마다 변화 속도가 다르고 묶음이 위치를 나타냅니다. |
| §2 | `qkv-projection-states` | A 숫자 격자 | 3 | 행벡터 convention에서 오른쪽 가중치만 달라집니다. |
| §2 | `qkv-matmul-grid` | A 숫자 격자 | 1 | 행×열 내적으로 결과 칸을 검산합니다. |
| §2 | `fused-qkv-states` | A 박스·화살표 | 2 | fused 한 곱은 세 곱과 수학적으로 같습니다. |
| §3 | `attention-three-steps-states` | A 숫자 격자 | 3 | $(2,3)$ weight가 V $(3,2)$를 섞어 $(2,2)$를 만듭니다. |
| §3 | `attention-scaling-states` | C mplsvg 막대 | 2 | 이 fixture의 90.1%→29.1%는 포화 완화이지 균등화 보장이 아닙니다. |
| §3 | `causal-mask-states` | A 숫자 격자 | 3 | mask는 softmax 전에 들어가 미래 weight를 0으로 만듭니다. |
| §4 | `multi-head-roles-states` | A 숫자 heatmap | 3 | 설계 fixture는 가능한 패턴이며 고정 문법 역할의 증거가 아닙니다. |
| §4 | `head-split-concat-states` | A shape·박스 | 4 | raw X가 아니라 projected Q·K·V를 head 축으로 reshape합니다. |
| §4 | `head-loop-vs-parallel-states` | A tensor 도식 | 2 | 수학 나열과 batched head 축은 같은 계산의 다른 표기입니다. |
| §5 | `residual-stability-states` | C mplsvg 곡선 | 2 | layer norm을 섞지 않고 residual update만 비교합니다. |
| §5 | `residual-path-states` | A 회로·박스 | 3 | $I$ 항은 직접 경로를 더하지만 전체 gradient를 보장하지 않습니다. |
| §5 | `layer-norm-steps-states` | A 숫자 격자 | 3 | $\hat{x}$와 $\gamma\hat{x}+\beta$의 범위가 다릅니다. |
| §6 | `transformer-block-pipeline-states` | A pipeline | 4 | embedding은 반복 밖, MHA·FFN은 block 안의 두 sublayer입니다. |
| §6 | `llm-causal-attention-states` | A 숫자 격자 | 3 | 0.82는 causal 참조 구조를 위한 설명용 fixture입니다. |
| §6 | `vit-patch-states` | A 격자·pipeline | 4 | 패치→token→position 뒤 attention을 적용하며 weight는 설명용입니다. |
| §6 | `recsys-sequence-states` | A 박스·가중치 | 3 | item sequence의 가중합을 보여 주며 추천 이유의 측정값은 아닙니다. |

직접 HTML 16개는 선택한 상태만 DOM에 그려 다음 상태 답을 미리 노출하지 않습니다. 계산식 라벨은 MathML, 계산값은 `viz-math` + 순수 `VIZMATH`로 선언했습니다. 축이 핵심인 주파수·weight 분포·norm 곡선 3개만 `mplsvg`를 사용했습니다.

## 인덱스·파일 불변식

- index 항목: 20개 유지.
- 타입: `interactive` 19 + hidden `frames` 1.
- visible state: 19개 자산, 53상태 유지. `attention-scaling-states` 기본 상태 `scaled` 유지.
- orphan ref 0, visible HTML 누락 0.
- v2 backup source 19, 기존 frame 디렉터리 20 유지.
- index sandbox는 `allow-scripts`, 외부망 없는 CSP, `max_height_px: 720`입니다.
- direct HTML은 430px 이하에서 2열 숫자 격자와 400px stage로 전환하고, 768px에서는 auto-fit panel을 사용합니다. actual product iframe 렌더·클릭 QA는 리더/critic 통합 단계로 넘깁니다.

## 검증 증거

- `backend/.venv/bin/python tools/viz/mathcheck.py .../visualizations` → **19/19 PASS**.
- staging 6절을 concept에 메모리 병합한 `validate_concept` → 위반 **0**.
- section `id/title/binds_cells` 원본 일치, code/static output **5/5 원본 일치**.
- source 재실행 전후 HTML 19개+index SHA-256 diff → **0줄**(결정론).
- `Math.random`·`Date.now`·`eval(` 0, 외부 네트워크 참조 0(`www.w3.org` SVG namespace 제외), `aria-pressed`·`role=img` 전 visible 자산 존재.

## 결함 10유형 자가신고

1. 본문↔그림 거짓: QKV convention, raw-X head split, residual/LN 동시 비교, block pipeline을 교정했습니다.
2. 판본 어긋남: $n×n$과 $2×3$의 범위를 연결했고 projection/reshape 포함 관계를 통일했습니다.
3. 인용 문자열: 다중 상태 body label과 버튼 label을 동일하게 유지했습니다.
4. 결론 변수: projection 선후, scaling 범위, residual-only 조건, LN affine, FFN 경계를 화면에 올렸습니다.
5. 좁은 폭: 반응형 CSS와 720px iframe 계약을 넣었습니다. 실제 제품 렌더는 통합 QA 잔여입니다.
6. 색: primary=현재 계산/주 개념, orange=비교 범주를 유지했습니다.
7. 과장 단정: 균등화, gradient 보장, 고정 head 역할, attention 해석 증거, “유일한 엔진”을 제거했습니다.
8. 순서 주장: mask→softmax, projection→reshape, MHA 포함, block 반복 범위에 근거를 붙였습니다.
9. 자산 상호작용: §2 projection↔grid, §4 split↔parallel, §5 stability↔path↔LN, §6 pipeline↔도메인 fixture의 판본을 통일했습니다.
10. 반영 확인: source·HTML·index·staging을 다시 읽어 수치와 불변식을 검산했습니다.

## 저자 자가신고

- §1은 시각자료 형식 이관만 했고 본문은 수정하지 않았습니다.
- 실제 LLM/ViT/추천 모델의 측정 weight를 새로 주장하지 않았습니다. 해당 값은 모두 설명용 fixture라고 표시했습니다.
- product iframe의 360/768 실제 스크린샷·콘솔 클릭 전수는 이 저자 라운드에서 수행하지 않았으며, 리더가 예고한 critic/통합 QA에서 확인해야 합니다.
