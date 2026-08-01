# 수학 8장 geometry·matrix·token 개선 저자 보고 r2

## 판정

- 독립 검증 r1의 `아쉬운 점` 3건을 교정했습니다.
- 저자 자체 게이트 결과는 **PASS**입니다.
- 대상: staging 6절, current interactive 22개·64상태, source와 index.
- canonical concept·frontend mirror·dev ledger는 수정하지 않았습니다.

## critic r1 해소표

| r1 결함 | 교정 | 직접 확인 결과 |
|---|---|---|
| §3 방향 설명과 동일 score 충돌 | `Q_it=[1,0]`과 세 Key의 길이를 모두 1로 통제했습니다. `K_cat=[1,0]`, `K_ate=[√0.5,√0.5]`, `K_it=[0,1]`입니다. | scaled score가 `0.707 > 0.500 > 0.000`으로 갈려 정렬 정도와 점수 순서가 일치합니다. |
| Path C 모바일 글자 5.5–8.5px | 모바일에서는 각 상태의 실제 SVG viewBox 중 가장 좁은 비율을 공통 frame 비율로 사용해 폭 기준 축소가 되게 했습니다. SVG 글자는 모바일 source-unit 17로 보정했습니다. | 실제 글자 bounding height 최솟값은 298/360/770px에서 각각 약 **11/14/17px**입니다. |
| head ③·④ 소수 줄바꿈·세로 잘림 | 두 상태의 수치 행렬을 각각 단일 폭 패널로 만들고, 이 자산의 numeric cell에만 줄바꿈 금지를 적용했습니다. | 전 viewport에서 cell `scrollHeight-clientHeight=0`, `scrollWidth-clientWidth=0`입니다. |

## 1. §3 방향→내적→score 교정

`attention-token-vector-matrix-states`는 바로 앞 attention 자료와 token 이름·직사각 shape만 공유하고, 방향 효과를 격리하는 **별도 단위벡터 fixture**라고 staging과 HTML에 명시했습니다.

| Key | 벡터 | Q와의 관계 | 내적 | `÷√2` score |
|---|---:|---|---:|---:|
| `cat` | `[1,0]` | 같은 방향 | 1.000 | 0.707 |
| `ate` | `[√0.5,√0.5]` | 45도 | 0.707 | 0.500 |
| `it` | `[0,1]` | 직각 | 0.000 | 0.000 |

- 상태 ②의 화면 결론은 `Key 길이=1: 같은 방향일수록 큼`입니다.
- 상태 ③의 실제 행과 aria 설명은 `[0.707,0.500,0.000]`입니다.
- `viz-math`에 `ate` claim을 추가했고 SymPy 재유도와 일치합니다.
- 별도 fixture·설명용 좌표·의미 이해의 증거가 아니라는 한정은 유지했습니다.
- 앞 자료의 `[0.707,0.707,0.000]→[0.401,0.401,0.198]`과 같은 수치 run으로 오해시키던 문면은 제거했습니다.

## 2. Path C 모바일 판독성

대상은 다음 6개입니다.

- `positional-encoding-frequency-states`
- `attention-scaling-states`
- `residual-stability-states`
- `qkv-projection-states`
- `embedding-position-vector-states`
- `attention-token-vector-matrix-states`

기존에는 tight-cropped SVG를 원래 figure 비율의 frame에 넣어 좁은 화면에서 높이 기준으로 한 번 더 축소했습니다. r2에서는 source가 생성된 각 SVG의 실제 `viewBox`를 읽고, 모바일 공통 frame을 가장 좁은 실제 비율로 고정합니다. 따라서 모든 상태는 높이가 같으면서 SVG가 가로폭을 충분히 사용합니다.

모바일 media query에서 SVG text를 17 source-unit으로 보정했습니다. CSS 선언값이 아니라 실제 `getBoundingClientRect().height`를 모든 표시 상태에서 측정했습니다.

| viewport | Path C 실제 글자 bounding height 최솟값 | 상태 높이 변화 | 외부 overflow |
|---:|---:|---:|---:|
| 298px | 약 11px | 0px | 0 |
| 360px | 약 14px | 0px | 0 |
| 770px | 약 17px | 0px | 0 |

§1 의미공간 token·축, §2 `x/Q/K/V`, §3 `Q_it/K_cat/K_ate/K_it`과 score 설명이 모두 이 검사 대상에 포함됩니다.

## 3. head 숫자 cell 교정

`head-split-concat-states`의 학습 순서는 보존했습니다.

1. projected Q·K·V
2. head 축 reshape
3. head별 scaled attention
4. concat → `W_O`

상태 ③은 `head 0 weights` 행렬과 두 head 출력의 shape·첫 token 수치를 한 개의 폭 넓은 패널에서 읽습니다. 상태 ④도 concat `(3,4)` 숫자판과 `W_O→residual input` 전달을 한 패널에서 읽습니다. 숫자는 삭제하지 않았습니다.

| 검사 | 298px | 360px | 770px |
|---|---:|---:|---:|
| 전체 numeric cell 최대 `scrollHeight-clientHeight` | 0px | 0px | 0px |
| 전체 numeric cell 최대 `scrollWidth-clientWidth` | 0px | 0px | 0px |
| head ③·④ cell 잘림 | 0 | 0 | 0 |

교정 중 기존 embedding 숫자판에서도 고정 높이 때문에 잠재적 세로 초과가 드러나, 모바일 일반 cell은 `height:auto; min-height:25px`로 바꿨습니다. `embedding table`의 행 선택 설명은 하나의 full-width 패널로 합쳐 높이를 다시 720px 안으로 낮췄습니다. 최종 최대 body 높이는 298px에서 718px입니다.

## 4. 실제 Chromium 전수 검사

22개 interactive HTML의 64상태를 각 viewport에서 모두 클릭했습니다. 각 상태에서 document overflow, HTML cell/token overflow, 실제 SVG text bounding height, cell scroll/client 크기, body 높이를 측정했습니다. 마지막 상태 선택 뒤 resize 시 `aria-pressed`와 화면 상태도 대조했습니다.

| viewport | body 높이 범위 | 외부 overflow | 내부 overflow | 상태 높이 변화 | Path C 실제 글자 최소 | cell V/H 초과 | console/page error |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 298px | 463–718px | 0 | 0 | 0px | 약 11px | 0 / 0px | 0 |
| 360px | 469–704px | 0 | 0 | 0px | 약 14px | 0 / 0px | 0 |
| 770px | 392–668px | 0 | 0 | 0px | 약 17px | 0 / 0px | 0 |

- resize 뒤 선택 상태·`aria-pressed` 불일치: **0**.
- 298px 최대 718px로 current index의 720px 높이 힌트 안입니다.
- r1에서 잘 된 것으로 확인된 바깥 overflow 0·상태 점프 0·선택 상태 보존을 유지했습니다.

## 5. 요청된 자동 게이트 재실행

### 생성·수학

- active source `python3 -m py_compile`: **PASS**.
- `backend/.venv/bin/python tools/viz/mathcheck.py .../visualizations`: **22/22 PASS**.
- direct generator + Path C 6개 source를 **두 번 연속 실행**했습니다.
- 각 실행 뒤 22 HTML + index, 총 23파일 SHA-256을 비교했습니다: **23/23 byte-identical**.

### aggregate schema·code

- staging section JSON: 6개 parse 성공.
- canonical 메타에 staging 6절을 메모리 병합한 `validate_concept`: **violations 0**.
- staging code 직접 실행과 `static_output`: **5/5 exact**.
- index: `23 = interactive 22 + hidden frames 1`.
- visible ref 22, unique 22, missing 0, `bound_section` mismatch 0.

### 상태 라벨 literal

- 22개 visual의 버튼 상태 라벨 64개를 HTML에서 다시 읽어 각 `visual.body_md`의 `[상태 라벨]`과 대조했습니다.
- 결과: **64/64 literal match, mismatch 0**.
- §5 residual의 수치·동일 `F_l(h)`·비보장·LayerNorm 경계는 그대로 두고, 상태 표지만 `residual 없음` / `residual만 추가`로 맞췄습니다. 영문 `without residual` / `residual only`는 괄호 병기로 보존했습니다.

## 6. 분량 표

추정식은 정본대로 `주 흐름 글자수/600 + visual×1.0 + code cell×2.5`를 사용했습니다. collapse는 0개입니다.

| 절 | 주 흐름 글자수 | visual | code cell | 추정 시간 |
|---|---:|---:|---:|---:|
| §1 embedding·position | 6,689 | 4 | 1 | 17.65분 |
| §2 Q·K·V | 5,520 | 3 | 1 | 14.70분 |
| §3 scaled attention | 6,087 | 4 | 1 | 16.64분 |
| §4 multi-head | 5,758 | 3 | 1 | 15.10분 |
| §5 residual·LayerNorm | 6,010 | 3 | 1 | 15.52분 |
| §6 AI 연결 | 6,244 | 5 | 0 | 15.41분 |
| **평균** | **6,051** | **3.67** | **0.83** | **15.84분** |

평균은 15분 상단보다 0.84분 높습니다. §1·§3의 4개 visual과 1개 code cell만으로 고정비가 각각 6.5분이고, 두 절의 추가 visual은 기준선에서 빠졌던 의미공간·token→vector→matrix 관찰 근거입니다. 이번 r2에서는 독립 검수의 세 학습 차단 결함만 교정하고, 이미 검증된 설명·보호 앵커를 분량 때문에 삭제하지 않았습니다. 분량 추가 압축은 별도 리더 판단 대상으로 남깁니다.

## 7. 보호 확인

- 서로 다른 fixture의 전환 이유·입력/출력 shape·다음 전달은 유지했습니다.
- fused QKV의 `X` fan-out과 block 전체 포함 관계는 유지했습니다.
- §2 행벡터 오른쪽 곱, `qkv-matmul-grid` 검산, projected QKV→reshape→attention→concat/`W_O` 순서는 유지했습니다.
- §5 동일 하위층 함수 통제, `I+J_F` 비보장, LayerNorm affine 전후, pre/post-LN 경계는 유지했습니다.
- legacy frames와 `.v2-frames.py.bak`는 삭제·재작성하지 않았습니다.

## 독립 재검수 요청

다음 세 항목을 먼저 확인해 주세요.

1. 단위 Key fixture에서 방향 정렬과 `0.707 > 0.500 > 0.000` score가 실제 화면상 일치하는가.
2. Path C 6개를 298/360px에서 열었을 때 핵심 축·token·벡터 이름의 실제 bounding height가 10px 이상인가.
3. head ③·④의 모든 소수 cell에서 `scrollHeight<=clientHeight`, `scrollWidth<=clientWidth`인가.
