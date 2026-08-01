# 수학 8장 `transformer-math` 개선 검증 — Round 1

## 판정: FAIL

- 6개 절 평균 진단 점수: **92.0/100**
- 절별 게이트: **PASS 5개 / FAIL 1개**
- 본문에서 Q/K/V 행벡터 규약, scaling의 목적, 직사각 attention의 범위, projection 뒤 head reshape, residual/LN의 보장 범위, 실제 Transformer block의 포함 관계는 모두 기준선 결함을 해소했습니다.
- 다만 §5의 `residual-stability-states`는 화면과 본문이 “residual 항 하나만 바꾼 비교”라고 선언하는 동안 source가 residual 상태에서만 하위층 출력을 `0.1`배로 줄입니다. 곡선 차이를 residual identity 경로에 귀속할 수 없으므로 학습을 실제로 방해하는 결함이 남아 있습니다.

## 절별 점수와 게이트

| 절 | 점수 | 게이트 | 직접 확인한 판단 |
|---|---:|:---:|---|
| §1 embedding·위치 | **88** | PASS | 본문 0블록 변경으로 baseline PASS를 보존했습니다. 3개 visual은 한국어 자체완결 HTML로 바뀌었고 주소→룩업→위치 덧셈→주파수 직관이 같은 fixture를 유지합니다. 16.1분 분량은 여전히 목표 상단을 넘지만 학습 결함은 아닙니다. |
| §2 Q·K·V | **96** | PASS | `$xW`, `$XW_Q` 행벡터 convention이 본문·숫자 격자·코드에서 일치합니다. Q·K=점수, V=운반 내용, fused QKV의 수학적 동치가 이어집니다. |
| §3 scaled attention | **95** | PASS | self-attention의 `n×n`과 길이가 다른 Q/K의 `n_q×n_k`를 구분했고, `2×3` fixture를 직사각/cross-attention 예시로 화면에도 명시했습니다. scaling은 초기 점수 규모·softmax 포화 완화로 한정됐고 균등화 보장은 철회됐습니다. |
| §4 multi-head | **94** | PASS | `projection → reshape → head별 attention → concat → W^O`가 본문·시각자료에서 일치합니다. raw X 열을 head 의미로 고정하는 오개념과 설명용 head weight를 실제 측정값처럼 읽는 문제가 해소됐습니다. |
| §5 residual·LN | **84** | **FAIL** | `$I+J_F`의 도움과 보장 범위, affine 전 `x̂`와 affine 후 LayerNorm 출력, pre/post-LN 구분은 정확해졌습니다. 그러나 residual 비교 visual의 두 조건이 residual 유무 외에 하위층 계수까지 달라 인과 비교가 성립하지 않습니다. |
| §6 AI 연결 | **95** | PASS | embedding은 반복 밖, block 안에는 `MHA → residual/norm → FFN → residual/norm` 두 sublayer 경계가 있고 MHA가 scaled attention을 포함한다는 구조가 정확합니다. LLM·ViT·추천의 weight도 설명용 fixture임을 명시했습니다. |

## 직전 확정본 대비 diff 요약 (직접 확인한 것)

- 대조군은 `/tmp/ssenbai-transformer-math-concept-before-ch6-8.json`과 `/tmp/ssenbai-transformer-math-viz-index-before-ch6-8.json`입니다. staging `sections/`는 Round 1 개선본이므로 이를 대조군으로 오인하지 않았습니다.
- section id·title·flow 블록 수는 `28/31/32/32/31/34`로 전부 보존됐습니다.
- 실제 변경 블록은 저자 보고와 같은 **0/2/9/7/10/7**, 합계 **35개**입니다.
- §1 본문은 canonical JSON 기준 변경 0건입니다.
- 5개 code 블록의 `code`·`static_output`·`language`·`binds_cells` 보호 필드는 기준선과 모두 동일합니다.
- visible 19개는 `frames`에서 `interactive` HTML로 바뀌었습니다. index id와 순서는 보존됐고, hidden `multi-head-pattern-states` 1개는 기존 `frames` 상태로 남았습니다.
- visible 19개가 참조하는 기존 source는 `src/*.v2-frames.py.bak` **19개**로 보존됐고 기존 frame 디렉터리도 남아 있습니다.
- concept·frontend 미반영 주장은 현재 워킹트리에서 사실입니다. 이번 저자 라운드의 변경 범위는 staging section과 원본 visual/index입니다.

## 접힘 통독 검사

- 6개 절 모두 collapse 0개라 접기를 열지 않는 경로가 전체 학습 경로입니다.
- §1의 embedding+위치 → §2의 Q/K/V 역할 분리 → §3의 점수·행별 softmax·V 가중합 → §4의 projected head 병렬화 → §5의 residual/LN → §6의 block 조립과 도메인 확장이 접힘 없이 이어집니다.
- §2·§3·§4·§6은 처음 읽는 학습자가 “왜 배우는가 → 작은 shape/fixture → 구현 판단 → 다음 절”에 도달합니다.
- §5도 본문만 읽으면 목표에 도달하지만, 기본 경로에 배치된 첫 visual이 residual 효과를 혼입 비교로 보여 주므로 해당 절만 통독 게이트를 통과하지 못합니다.

## 하류 인용 보존 확인

- §1의 `토큰 번호는 뜻이 아니라 주소`, embedding+위치 정보, PE fixture는 §2 입력 X와 §3 위치 역참조에서 살아 있습니다.
- §2의 `$Q=XW_Q`, `$K=XW_K`, `$V=XW_V`와 Q·K=점수/V=내용은 §3과 §6에서 실제로 회수됩니다.
- §3의 행별 softmax, `0.707/0.401/6.017`, causal mask 순서는 §4·§6과 시각자료에서 유지됩니다.
- §4의 `d_head=d_model/h`, projected tensor reshape, concat·`W^O`는 §6 종합 구조와 일치합니다.
- §5의 residual 식, 토큰 내부 LayerNorm 축, `[-2,0,2]→[-1.225,0,1.225]`, affine 전후, pre/post-LN은 §6의 두 sublayer 경계 설명에 살아 있습니다.
- 사라진 문장을 뒤 절이 허위로 부르는 경우는 찾지 못했습니다.

## 시각자료·실행 검증

- `mathcheck.py`: visible HTML **19/19 PASS**
- staging 6절을 concept에 메모리 병합한 `validate_concept`: 위반 **0**
- index: **20개 = interactive 19 + hidden frames 1**, orphan 0, `bound_section` 불일치 0, visible HTML 누락 0
- 상태: **19개 visual / 53상태**, 상태 버튼별 유일성·`aria-pressed` 단일 활성·선택 상태 전환 **53/53 PASS**
- 실제 브라우저 렌더:
  - 360px: 19개·53상태 가로 넘침 0, 720px 고정 높이 초과 0
  - 768px: 가로 넘침 0, 720px 초과 0
  - 실제 학습 본문 최대폭 820px: 가로 넘침 0, 720px 초과 0
- 1200px standalone 폭에서는 matplotlib 3개가 720px을 넘지만, 제품의 `max-w-[820px]` 학습 본문 안에서는 해당 폭에 도달하지 않습니다.
- 19개 생성물을 source에서 다시 생성한 전후 SHA-256 변경은 **0건**입니다.
- `Math.random`·`Date.now`·`eval(`·외부 script/link/fetch는 0건이고, 모든 visible HTML에 상태 접근성 표지와 `role="img"`, `viz-math`가 있습니다.
- QKV 행렬, attention shape/scaling, projected head split, LayerNorm affine, Transformer block pipeline의 핵심 상태를 실제 스크린 렌더로 확인했습니다.

## 결함 10유형 재검사

1. **본문 주장이 그림에서 거짓** — **재발 1건.** §5는 “residual 항 하나만” 바꿨다고 하지만 source는 residual 상태에만 `0.1` 계수를 적용합니다.
2. **목록·판본 어긋남** — 해소. Q/K/V convention, `n×n`/`2×3`, projection/reshape, MHA 포함 관계가 통일됐습니다.
3. **인용 문자열이 화면에 없음** — 재발 없음. 다중 상태 52개와 단일 상태 1개를 실제 버튼/화면에서 확인했습니다.
4. **결론을 가르는 변수가 화면에 없음** — **재발 1건.** §5 곡선 차이를 가르는 하위층 계수 차이가 “fixed conditions”와 본문 비교 조건에서 빠져 있습니다.
5. **고정 높이·좁은 폭 잘림** — 제품 유효폭 360/768/820, 전 53상태에서 재발 없음.
6. **같은 문자열·개념의 색 충돌** — visible 19개 전역에서 결론을 반대로 읽게 하는 색 극성 충돌을 찾지 못했습니다.
7. **무출처 빈도·최상급 단정** — scaling 균등화, gradient 보장, 고정 head 역할, “유일한 엔진” 단정이 제거됐습니다. 새 FAIL 결함 없음.
8. **순서 없는 것에 순서 주장** — 해소. mask→softmax, projection→reshape, scaled attention⊂MHA, embedding 밖/block 반복 안의 순서와 포함 관계가 맞습니다.
9. **자산 간 상호작용** — visible 19개 **171쌍**을 fixture·shape·색·결론 선공개 관점에서 대조했습니다. 자산 사이의 새 충돌은 없고, §5의 문제는 단일 자산 내부 두 상태의 통제 조건 충돌입니다.
10. **“반영했다”와 실제** — 저자 보고의 변경 블록, index 수, HTML 수, backup 수, determinism, mathcheck, schema, 보호 코드 주장은 재현됐습니다. actual product route 반영은 저자가 미수행으로 정확히 신고했습니다.

## 아쉬운 점

### [중대] residual 비교에서 residual 유무 외의 하위층 계수도 함께 바뀝니다

- **위치**: §5 flow 3 `residual-stability-states`; `src/residual-stability-states.py`의 `run()`; 생성 HTML 제목·readout
- **무엇이 아쉬운가**: 본문과 화면 제목은 같은 seed·차원·40개 선형변환에서 “residual 항 하나만” 바꿨다고 선언합니다. 실제 source의 without 상태는 `h = W @ h`, residual 상태는 `h = h + 0.1 * (W @ h)`입니다. residual 상태에서만 하위층 출력 계수가 `1.0`에서 `0.1`로 줄어 두 조건은 residual 유무 외에도 한 변수가 다릅니다. 화면의 fixed conditions에는 이 비대칭이 비교 조건으로 드러나지 않고, 저자 보고의 “residual-only 비교”와도 일치하지 않습니다.
- **왜 문제인가**: 학습자는 residual 경로가 활성화 norm을 시작값 근처에 붙잡았다고 읽지만, 관찰한 곡선 차이 중 얼마가 identity 항 때문이고 얼마가 10분의 1로 줄인 update 때문인지 분리할 수 없습니다. baseline의 residual+LayerNorm 동시 변경은 제거됐지만 다른 혼입 변수가 들어와, 이 visual이 훈련하려는 인과 판단 자체가 여전히 성립하지 않습니다.

## 남은 관찰 (PASS 사유 아님)

- §1은 약 16.1분으로 목표 10~15분 상단을 넘습니다. baseline PASS 본문 보호 때문에 Round 1에서 건드리지 않은 판단은 확인했습니다.
- §3의 일반 shape 표기는 `n_q,n_k`를 도입했지만 softmax 식의 분모 상한은 여전히 `n`입니다. 바로 앞뒤 문맥에서 “한 행의 Key 수”로 읽혀 학습을 실제로 무너뜨리지는 않아 FAIL로 올리지 않았습니다.
- source visual은 아직 frontend mirror와 실제 lesson route에 동기화되지 않았습니다. 저자가 이를 미수행으로 신고했고, source HTML 자체의 실제 브라우저 렌더는 완료했습니다.
- 1200px standalone 폭의 matplotlib 문서는 높이 720px을 넘지만 현재 제품 본문 최대폭은 820px입니다. 제품 레이아웃 계약이 바뀌면 다시 확인할 대상입니다.

## 자가신고 9건에 대한 판단

1. **§1 본문 변경 0** — 일치.
2. **§2~§6 변경 블록 2/9/7/10/7** — 기계적 diff와 일치.
3. **visible 19개 interactive 이관·hidden 1개 frames 보존** — 일치.
4. **v2 source backup 19개·기존 frame 보존** — 일치.
5. **code/static output 보호 5/5** — 보호 필드 기준 일치.
6. **index 20·visible 53상태·orphan 0** — 일치.
7. **mathcheck 19/19·schema 0** — 직접 재실행해 일치.
8. **source 재실행 결정론·CSP/ARIA 계약** — 재생성 SHA 변경 0, 금지 API 0, 상태 활성 53/53으로 일치.
9. **actual product iframe QA는 미수행** — 신고 자체는 정확합니다. 이번 검증에서 source를 제품 유효폭 360/768/820으로 실제 렌더했지만 frontend route 반영은 아직 아닙니다.

## 잘 된 점 (되돌리지 말 것)

- §1 PASS 본문의 주소→embedding lookup→위치 정보 흐름과 4차원 fixture를 그대로 보존한 점.
- §2에서 행벡터 `$xW` convention을 숫자 격자·본문·코드 전부에 고정하고 열벡터 표기와 섞지 말아야 한다고 명시한 점.
- §3에서 self-attention `n×n`과 cross-attention `n_q×n_k`를 구분하고, scaling을 점수 분산·softmax 포화 관리로 제한한 문장.
- §4에서 raw X가 아니라 projected Q·K·V를 head 축으로 reshape하고, 설명용 head fixture를 실제 모델의 고정 역할·인과 증거와 구분한 점.
- §5에서 `$I+J_F`가 직접 경로를 더할 뿐 전체 gradient를 보장하지 않는다고 제한하고, affine 전 `x̂`와 affine 후 LayerNorm 출력을 분리한 점.
- §6에서 embedding을 block 반복 밖에 두고, `MHA → residual/norm → FFN → residual/norm`의 두 sublayer와 `scaled attention ⊂ MHA` 포함 관계를 복원한 점.
- LLM·ViT·추천의 고정 attention weight를 모두 “설명용 fixture”로 공개하고 의미 이해·추천 이유의 실측 증거가 아니라고 한정한 점.
- visible 19개를 한국어 자체완결 HTML로 바꾸면서 53상태, index id/순서, hidden 자산, 기존 source/frame, code/static output을 보존한 점.
