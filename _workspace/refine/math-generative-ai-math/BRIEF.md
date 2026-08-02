# 개선 브리프 — math.generative-ai-math (챕터 9)

## 대상과 목표
- 대상: 수학 배경을 중학생 수준부터 다시 설명해야 하지만 AI 엔지니어를 희망하는 대학생.
- 6개 섹션을 작은 강의로 보고 도입 훅 → 직관 → 정의·공식 → 판단·활용 → 구체적 AI 연결 → 마무리의 완결성을 검증·개선한다.
- 수식은 기호·연산 순서·결과의 의미를 본문에서 먼저 설명한다. 긴 유도·두 번째 계산·경계 사례만 구체적 제목의 접기에 둔다. 접기를 열지 않아도 핵심 목표에 도달해야 한다.
- 코드가 있으면 학습 포인트를 설명하는 주석과 실제 `static_output`을 점검하고, 그래프·표가 결과 이해에 필요하면 typed output 또는 본문 시각자료로 연결한다.

## 2026-08-01 추가 목표 — 실제 모델 구조를 눈으로 읽기
- 사용자 기준 자료처럼 입력 → 신경망 모듈 → 중간 표현(실제 tensor shape) → 출력의 방향을 한 화면에서 읽게 한다.
- VAE·GAN·diffusion·생성 모델 계열 비교에서 단순 분포 상자만 보여 주지 말고 encoder/decoder, generator/discriminator, denoiser U-Net, latent 경로와 학습 신호의 역방향을 구분한다.
- 그림을 본 학습자는 “어떤 데이터가 어느 블록으로 들어가고, 블록이 무엇을 내며, 어느 손실이 어느 모듈을 바꾸는가”를 판단할 수 있어야 한다.
- 기존 수학 플롯은 구조 이해를 대체하지 못할 때만 교체하며, 동일한 결론을 중복하는 장식성 visual은 늘리지 않는다.
- 공통 시각 문법: 입력/데이터=`paper·ink`, 학습 모듈=`primary`, 잠재·중간표현=`orange`, 최종 출력·판단=`accent`, 학습 갱신=`accent` 점선 역방향. shape 배지는 `[B,C,H,W]`, `[B,d]`, `[T,d_model]`처럼 실제 축 의미를 함께 쓴다.

## 시각자료 규율
- 각 자료가 무엇을 관찰시키고 어떤 판단을 남기는지 재정의한다. 장식성 자료는 보호하지 않는다.
- 360px·태블릿·데스크톱에서 과도한 빈 공간, 잘림, 내부/외부 스크롤, 상태별 높이 변화가 없어야 한다.
- 콘텐츠 폭에 맞게 실제 도형이 캔버스를 사용하며, 공백을 없애기 위해 라벨을 압착하거나 기하 관계를 왜곡하지 않는다.
- 플롯은 mplsvg, 3D는 공간 격자·원근과 단일 재생/일시정지·리셋 규약, 행렬·파이프라인은 직접 HTML을 사용한다.
- 상태 2~4개, 상태 라벨과 해설 문단 일치, 전 상태 MathML·ARIA·수치·본문 정합, `mathcheck` 통과.

## 보호·작업 규율
- `_workspace/content/math/generative-ai-math/notes.md`의 검수 반영분, section id/title, fixture, 하류 인용 앵커를 보존한다.
- 개선은 `_workspace/refine/math-generative-ai-math/sections/`에서 수행하고 canonical 병합은 리더만 한다.
- 다른 챕터와 frontend mirror를 수정하지 않는다. 공유 파일을 되돌리거나 전체 재직렬화하지 않는다.
- 검증자는 수정법을 제시하지 않고 위치·현상·학습상 문제의 인과만 기록한다.

## 결함 게이트
- 개념 정확성, 접근성, 왜 배우는지, AI 사용 지점, 기승전결, 앞뒤 연결, 분량 10~15분, 접힘 통독, 본문↔수식↔코드↔시각자료 정합.
- 시각자료의 목적 전달, 화면 점유율, 축·격자·공간감, 모바일 overflow, 고정 높이 잘림, 상태 전환·레이아웃 점프, 접근성.
## 2026-08-02 엄격 렌더 재검수 — 9.4

- 사용자 확정 목표: §9.4의 네 visual이 화면을 과도하게 길게 점유해 전체 과정을 한눈에 읽지 못하는 문제를 해소한다.
- 현재 772px 학습 pane 실측 높이 910/555/1259/910px를 기준선으로 삼고, 각 상태의 핵심 정보가 한 viewport 또는 짧은 이동 안에 들어오도록 실제 ink 밀도를 높인다.
- 보호 항목: forward 4상태 fixture와 $\sqrt{\bar\alpha_t}$, linear/cosine schedule 수치, 학습의 $x_t,t,조건→U-Net→\hat\epsilon→MSE$와 gradient, sampling 반복, reverse의 DDIM 순이동·숨은 정답 fixture 한계·t=200 독립 해설.
- visual 수·section id/title·code/static_output은 바꾸지 않는다. 단순히 글자를 작게 축소해 높이를 줄이는 것은 실패다.
- 렌더 게이트: 360/772/1200px 실제 캡처에서 정보 손실 없이 높이·공백·한눈에 읽기성을 함께 재채점한다.

## 2026-08-02 §9.2·§9.3 구조도 높이 압축

- 사용자 확정 목표: 약 647px 폭의 레슨 pane에서 `vae-pipeline-states`와 `gan-two-player-states`가 360×650 세로형 SVG로 길게 늘어나는 문제를 해소합니다. 9.4 구조도처럼 휴대폰·중간 폭·데스크톱에 각각 맞는 배치를 사용하되 글자 축소가 아니라 여백·중복·배치를 줄입니다.
- 대상 2개만 재생성하며 다른 시각자료·본문·index는 변경하지 않습니다. 360px에서는 기존 순차 세로형, 중간 폭에서는 전용 가로형 tablet, 넓은 폭에서는 기존 desktop 관계를 유지합니다.
- VAE 보호 관계: 4상태와 버튼 라벨, 모든 tensor shape, `μ·log σ²→ε→z` 재매개변수화, `z→Decoder→x̂`, 재구성 손실은 Encoder+Decoder에·KL 손실은 Encoder에 도착하는 갱신 귀속을 보존합니다.
- GAN 보호 관계: 3상태와 버튼 라벨, G-step의 fixed D 통과 gradient, D-step의 real+fake 결합 loss와 D-only 갱신, D-step↔G-step 교대 관계를 보존합니다.
- 렌더 게이트: 360px·중간 실폭 약 647px·1200px에서 상태별 표시 SVG가 정확히 하나이고, overflow·잘림·상태 높이 점프 없이 전체 관계가 한눈에 닫혀야 합니다. 기존 대비 document/stage 높이를 기계적으로 측정합니다.

### 설계-우선 4문항

| 자산 | 난점 스캔 | 표현 선택과 이유 | 상태별 스토리보드 | 관찰 뒤 판단 |
|---|---|---|---|---|
| `vae-pipeline-states` | 중간 폭에서 세로 650-unit SVG가 전체 pipeline과 두 loss 귀속을 여러 화면으로 쪼갭니다. | 자유 배치 box-arrow(Path A)의 tablet 전용 가로 흐름. 수학 연산 순서와 gradient 목적지가 핵심이라 플롯보다 구조도가 맞습니다. | 인코딩: x→Encoder→μ/logσ² · 샘플링: μ/σ/ε→reparam→z · 디코딩: z→Decoder→x̂ · 피드백: 한 줄 forward 아래 KL/reconstruction loss와 각 갱신 모듈. | 인코더가 점이 아닌 분포 파라미터를 내며, 두 손실이 같은 모듈을 갱신하지 않는다고 판단합니다. |
| `gan-two-player-states` | 중간 폭에서 세로형 G/D 카드와 loss 루프가 길어 경쟁 관계를 동시에 비교하기 어렵습니다. | 자유 배치 box-arrow(Path A)의 tablet 전용 가로 흐름. trainable/frozen 테두리와 gradient 방향을 같은 화면에서 비교해야 합니다. | G-step: z→G→fake→fixed D→D(fake)와 G feedback · D-step: real/fake→D→두 점수→결합 loss→D · loop: D-step과 G-step 두 행을 압축 비교. | D loss는 real+fake 두 항이며, G-step에서는 fixed D를 지나온 gradient가 G만 바꾸고 두 step을 번갈아야 한다고 판단합니다. |

### R2 렌더 경계 보완

- R1의 720→721 전환은 compact SVG에서 desktop SVG로 바뀌며 실제 글자 bbox가 급격히 작아졌습니다. 두 구조도만 tablet 구간을 560–1080px로 넓히고 desktop 전환을 1081px로 옮깁니다. §9.4 diffusion 자산은 승인된 기존 560–720/721+ 규칙을 별도 분기로 보존합니다.
- 글자 크기는 CSS 선언값이 아니라 실제 Chrome의 보이는 SVG `<text>` bbox 최솟값으로 게이트합니다. 559/560, 720/721, 1080/1081에서 각각 19→19px, 19→19px, 19→19px이어야 합니다.
- compact tablet은 720×360 viewBox를 520px로 제한하고 긴 설명을 관계 손실 없는 짧은 라벨로 재작성합니다. 상태·shape·재매개변수화·loss 귀속·fixed D·real+fake 결합·교대 학습 계약은 R1과 동일하게 보호합니다.
- 렌더 게이트는 360/559/560/647/720/721/1080/1081/1200px × VAE 4상태/GAN 3상태 전수입니다. 표시 SVG 1개, page/SVG/text overflow 0, 상태별 높이 일치, 실제 글자 bbox 경계 연속성을 모두 만족해야 합니다.
