# 9장 모델 구조 시각자료 개선 독립 검증 — Architecture Round 2

## 판정: FAIL

R1의 GAN 양쪽 판별 손실과 diffusion의 시간 조건 입력은 데스크톱 구조에서 정확히 복원됐고, §9.4 분량도 표준 예산 안으로 돌아왔습니다. 360px 전용 세로 SVG로 글자 크기도 크게 개선됐습니다. 그러나 새 모바일 diffusion 학습도는 핵심 입력·손실 연결을 화살표로 완결하지 못하고, 반응형 전환점 바로 위에서는 R1과 같은 3~6px 축소가 재발합니다. 또한 색 문법을 바꾼 VAE 재매개변수화 플롯과 본문 해설의 색 이름이 서로 달라졌습니다. 세 결함 모두 학습자가 구조와 본문을 실제로 잘못 읽게 하므로 R2는 FAIL입니다.

## R1 결함·관찰 해소표

| R1 항목 | 직접 확인한 R2 상태 | 판정 |
|---|---|---|
| 360px에서 내부 글자 4~6px | 360px에서는 360폭 모바일 SVG가 선택되고, 가용 SVG 폭 332px·scale 0.922로 계산됩니다. 모바일 내부 명목 글자는 대체로 10~14 user-unit이라 R1의 4~6px 축소는 해소됐습니다. 다만 `@media(max-width:420px)` 바로 위 421px에서는 1040폭 데스크톱 SVG가 379px에 들어가 scale 0.364가 되며 작은 라벨이 약 3.3~3.6px로 다시 줄어듭니다. | **부분 해소** — 정확히 360px는 해소, 반응형 결함은 재발 |
| diffusion 학습 상태의 `t→U-Net` 누락 | 데스크톱에는 `시간 t도 U-Net 조건으로 입력` 경로가 생겼고, 모바일에도 별도 `시간 t` 입력이 U-Net으로 연결됩니다. staging 문장도 두 용도를 명시합니다. | **해소** — 단, 모바일에서 다른 핵심 연결이 새로 끊김 |
| GAN D-step의 real 항 feedback 누락 | 데스크톱·모바일 모두 `D(real)→1`, `D(fake)→0`이 결합 D 손실로 모이고, 그 손실의 점선 기울기가 D로 돌아갑니다. staging도 두 항의 합을 명시합니다. | **해소** |
| 구조도·플롯 간 색 문법 충돌 | 공통 비교판의 실제 데이터·prompt는 paper/ink, 혼합 입력은 paper+orange stripe, 순수 latent/noise는 orange가 됐습니다. VAE `μ,z`, diffusion 중간 상태·최종 출력도 자산 간 큰 문법은 맞춰졌습니다. 그러나 §9.2 해설은 orange로 바뀐 VAE 분포와 표본을 계속 `파란 점`, `파란 타원`이라고 부릅니다. | **부분 해소** — 자산끼리의 핵심 충돌은 해소, 본문↔자산 충돌 재발 |
| §9.4 약 17.95분 관찰 | canonical은 6,348자+visual 3개=13.58분, R2 staging은 6,246자+visual 4개=14.41분입니다. flow는 31블록으로 같고, collapse도 byte-equivalent입니다. | **해소** |

## 직전 확정본 대비 diff 요약 (직접 확인한 것)

- canonical `concept.json`과 staging의 §9.4를 block 단위로 대조하면 31블록은 유지되고, 401자의 reverse 도입 text 1개가 299자의 `diffusion-denoiser-train-sample` visual 1개로 교체됐습니다. main-flow 문자는 `6,348→6,246`, visual은 `3→4`입니다.
- R2 현재 산출물은 구조도 4개와 색 문법에 맞춰 재생성한 플롯 3개입니다: `vae-pipeline-states`, `gan-two-player-states`, `diffusion-denoiser-train-sample`, `generative-common-map`, `vae-reparam-states`, `diffusion-forward-noising-states`, `diffusion-reverse-denoise-states`.
- 구조도 4개는 11상태, 플롯 3개는 10상태로 총 21상태입니다. 모든 자산에서 버튼 `data-s`와 대응 frame/state의 `data-s`가 전부 일치하고, 초기 `aria-pressed=true`와 `.on`은 각각 정확히 하나입니다. 공통 click handler는 임의 상태 점프와 복귀를 같은 방식으로 처리합니다.
- 구조도는 상태마다 데스크톱·모바일 viewBox가 각각 고정되어 있습니다. VAE/GAN은 `1040×420`·`360×650`, diffusion은 `1040×420`·`360×760`, 공통판은 `1040×535`·`360×880`입니다. 플롯 3개도 각 자산 내 전 상태 viewBox가 하나뿐입니다.
- staging JSON은 `jq empty` 4/4 PASS입니다. 프로젝트 시각자료 가상환경의 `mathcheck.py`는 7/7 PASS입니다. 시스템 Python 실행은 `sympy` 부재로 환경 실패했으며, 콘텐츠 실패로 세지 않았습니다.
- `_v31.py`의 `OUT`만 임시 디렉터리로 바꿔 7개를 재생성한 결과 저장소 HTML과 모두 byte-identical이었습니다. SHA-256은 저자 보고의 7개 값과 전부 일치했습니다.
- `src`/`href` 외부 네트워크 참조, `Math.random`, `Date.now`, `new Date`는 변경 7자산과 생성기에서 0건입니다.
- 브라우저 플러그인은 로컬 `file://` 자산 접근을 보안 정책으로 차단했습니다. 따라서 R2의 실제 브라우저 상태 전환·글자 bounding box·console error는 이번 검증에서 독립 재현하지 못했습니다. 아래 반응형 수치는 source/artifact CSS·viewBox·가용 폭을 계산한 결과이며, 렌더 미확인 사실을 판정 근거와 분리합니다.

## 접힘 통독 검사

PASS. §9.4의 유일한 접기는 forward 식 제곱근의 분산 유도이고, canonical과 staging의 collapse 해시가 정확히 같습니다. 접기를 열지 않아도 $x_t$ 생성, 시간 조건부 노이즈 예측, MSE 학습, sampler 반복, 기존 DDIM 토이의 한계를 main flow에서 읽을 수 있습니다. 교체된 401자 문단의 핵심은 신규 visual 해설과 기존 reverse visual 해설에 남아 있습니다.

단, 이 통독 PASS는 아래 모바일 구조도의 화살표 결함을 상쇄하지 않습니다. prose만 읽으면 개념은 남지만, 이번 개선 목표는 그림에서 입력과 학습 신호를 판정하게 하는 것이기 때문입니다.

## 하류 인용 보존 확인

PASS. §9.4의 `t=200` 독립 해설, DDIM 화살표가 예측 노이즈 자체가 아니라 상태 간 순이동이라는 문장, 숨은 정답 fixture의 한계가 모두 남아 있습니다. §9.5의 정규화 화살표·SDE/ODE score 계수와 무작위항 차이, §9.6의 `흐립니다 3회·좋습니다 2회` 소표본 판독도 그대로입니다. VAE 같은 표본 추적, GAN 판별 경계와 `D=0.5` 앵커도 보존됐습니다.

## 결함 10유형 재검사

1. **본문 주장이 그림에서 거짓 — 재발**: §9.2는 평균과 타원을 `파란`으로 부르지만 R2 asset은 `--viz-orange`입니다. 모바일 diffusion 해설은 $x_t,t,$ 조건과 MSE 입력을 말하지만 화살표 그래프는 그 연결을 완결하지 않습니다.
2. **목록 판본 어긋남 — 없음**: VAE 4상태, GAN 3상태, diffusion 2상태, 공통판 2상태와 손실 항·shape 목록은 body와 자산에서 같은 수·순서를 유지합니다.
3. **인용 문자열이 화면에 없음 — 재발**: 본문의 `파란 점`, `파란 타원`에 대응하는 파란 분포 표식이 화면에 없습니다. 상태 라벨 자체는 구조도 11/11 verbatim 일치합니다.
4. **결론 변수 미노출 — 재발**: 모바일 diffusion 학습 상태에서 $x_t$ 선이 U-Net까지 이어지지 않고, 정답 $\epsilon$과 예측 $\hat\epsilon$이 MSE로 모이는 경로도 보이지 않습니다.
5. **반응형 공백·잘림·내부 스크롤 — 재발**: 360px 전용 자산은 개선됐지만 421px에서 데스크톱 SVG로 전환되어 작은 라벨이 다시 약 3~6px가 됩니다. 768px에서도 가장 작은 명목 라벨은 약 6.3~7.0px 계산값이고, 1200px에서는 약 10~11px 이상입니다. source에는 고정 stage 높이·min-width가 없고 상태별 viewBox는 고정입니다.
6. **같은 의미의 색 충돌 — 재발**: R1에서 지적한 `μ,z,x_t,x_0,prompt`의 큰 자산 간 충돌은 해소됐지만, VAE 본문 색 이름이 자산과 충돌합니다. VAE의 표준 노이즈 $\epsilon$은 pipeline에서 paper/ink, reparameterization 플롯에서 muted, diffusion의 노이즈 $\epsilon$은 orange라 `noise`까지 모두 orange라는 저자 보고도 실제보다 넓습니다.
7. **무출처 빈도·최상급 — 이번 R2 변경에서 없음**: 새 visual 해설에는 새 세계 빈도·최상급 주장이 없습니다.
8. **근거 없는 순서 주장 — 없음**: VAE 순서, GAN D/G 교대, diffusion 학습/샘플링의 의존 관계는 계산 순서로 뒷받침됩니다.
9. **자산 간 상호작용 — 재발**: 제안된 신규 diffusion을 포함한 17자산 136쌍을 상태 답 노출·shape·색 문법 관점에서 정적으로 다시 대조했습니다. R1의 핵심 자산쌍 색 충돌은 대부분 해소됐고 `display:none` 상태가 다음 답을 미리 보이는 문제도 없습니다. 그러나 VAE body↔reparameterization asset의 색 계약과 noise 계열 색의 잔여 불일치가 남습니다.
10. **“반영됨” 보고 실재성 — 불일치 있음**: 7개 hash·결정론·mathcheck·상태 수·canonical 미수정은 사실입니다. 색 문법 완전 통일과 모바일 구조 완결성은 실제와 다릅니다. §9.4의 예산 복귀 결론은 맞지만 저자 보고의 약 14.94분은 표준식 직접 계산값 14.41분과 다릅니다.

## 아쉬운 점

### [심각도: major] 모바일 diffusion 학습도의 핵심 입력·손실 흐름이 화살표로 닫히지 않습니다

- **위치**: `diffusion-denoiser-train-sample` 모바일 `학습 구조`; `_v31.py`의 `_direct_mobile_svg()` diffusion train 분기; 생성 HTML의 `viewBox="0 0 360 760"` 상태
- **무엇이 아쉬운가**: $x_t$ 상자 아래 선은 `y=378→392`에서 끝나고 U-Net은 `y=527`에서 시작합니다. U-Net으로 실제 도착하는 두 경로는 아래에 다시 그린 `시간 t`와 `텍스트 조건`뿐입니다. U-Net 아래의 순전파 선도 두 결과 상자 사이에서 끝나며 `예측 ε̂`에 닿지 않습니다. 상단 정답 $ε$과 하단 `예측 ε̂`에서 `MSE(ε,ε̂)`로 모이는 연결도 없습니다. 상자 내부 문구는 `xₜ + t + 조건`, `MSE(ε,ε̂)`라고 쓰지만 그래프의 선은 그 관계를 보여 주지 않습니다.
- **왜 문제인가**: 이 자산의 목표는 prose를 되풀이하는 것이 아니라 “어떤 텐서가 어느 블록에 들어가고 어느 손실이 모듈을 바꾸는가”를 화살표로 판정하게 하는 것입니다. 초급 학습자는 360px 화면에서 $t$와 텍스트만 denoiser 입력이고 $x_t$는 forward 혼합의 출력에서 멈춘다고 읽을 수 있으며, MSE가 어떤 두 값을 비교하는지도 경로로 확인하지 못합니다.

### [심각도: major] 모바일/데스크톱 전환점 바로 위에서 R1의 판독 불가 축소가 재발합니다

- **위치**: 변경 구조도 4개 공통 CSS `@media(max-width:420px)`와 1040폭 desktop SVG
- **무엇이 아쉬운가**: 420px 이하에서는 360폭 모바일 SVG가 보이지만 421px부터 즉시 1040폭 desktop SVG가 보입니다. 421px의 가용 stage 폭은 약 379px이므로 scale은 `379/1040≈0.364`입니다. desktop 내부의 9~12 user-unit 라벨은 약 3.3~4.4px, 기본 16 user-unit 글자도 약 5.8px로 줄어듭니다. 360px에서는 mobile SVG scale이 `332/360≈0.922`라 개선됐지만, 폭이 1px 커지는 순간 R1 수준으로 되돌아갑니다.
- **왜 문제인가**: 421~수백 px 구간의 휴대폰·좁은 학습 pane에서는 shape, trainable/frozen, 손실 도착점이 다시 판독되지 않습니다. 학습자가 화면 폭을 조금 넓혔는데 오히려 핵심 정보가 사라지는 반응형 단절이라, “360px에서 읽힘”만으로 모바일 학습 경험이 보존됐다고 할 수 없습니다.

### [심각도: major] VAE 재매개변수화 해설이 실제 orange 표식을 `파란`이라고 부릅니다

- **위치**: §9.2 staging `vae-reparam-states` visual `body_md`; `_v31.py::plot_reparam`; `vae-reparam-states.html`
- **무엇이 아쉬운가**: body는 평균 $μ$를 `파란 점`, 잠재분포와 표본을 `파란 타원`이라고 두 번 지정합니다. R2 source와 artifact의 평균·타원·$z$ 표본은 모두 `P.ORANGE`/`--viz-orange`입니다. 회색 $ε$ 구름과 검은 이동 화살표는 body와 맞지만, 핵심 잠재분포 색만 반대입니다.
- **왜 문제인가**: 학습자는 설명이 지시한 색을 따라 평균과 변환된 표본을 찾습니다. 화면에 그 파란 표식이 없으면 어떤 점·타원을 읽어야 하는지 멈칫하고, 공통 색 문법을 새로 배운 직후에도 본문과 자산 중 어느 쪽이 정본인지 판단할 수 없습니다.

## 남은 관찰 (PASS 사유 아님)

- 768px에서는 desktop SVG 가용 폭 약 726px, scale 약 0.698이라 기본 텍스트는 읽을 수 있어도 9~10 user-unit의 작은 shape 라벨은 약 6.3~7.0px 계산값입니다. R1의 실제 브라우저 관찰에서도 일부가 8~10px였습니다. 이번 라운드에서는 브라우저 렌더를 재현하지 못했습니다.
- 모바일 공통 비교판은 SVG만 약 812px 높이이고 머리말·버튼·note를 더하면 저자 보고처럼 전체 body가 약 959px가 될 수 있습니다. 상태 간 viewBox는 같고 내부 세로 스크롤을 만드는 고정 stage는 없지만, index의 loading hint 560px와 실제 높이 차이는 큽니다.
- 신규 diffusion index 미등록은 리더 병합 전 staging 계약이므로 이번에도 FAIL 사유가 아닙니다.
- `mathcheck` 7/7은 계산 claim의 형식·값을 검증하지만, 모바일 SVG 화살표의 연결 의미나 body의 색 이름까지 검증하지 않습니다.
- 실제 브라우저·통합 lesson iframe의 outer height, console error, page overflow는 R2에서 미확인입니다. author의 360/1200 Chrome 실측은 source 구조와 양립하지만 독립 검증으로 간주하지 않았습니다.

## 자가신고 22건에 대한 판단

| # | 저자 주장 | 독립 판단 |
|---:|---|---|
| 1 | 420px 이하에서 모바일 SVG 표시 | **사실**. CSS와 artifact에 존재함. |
| 2 | 360px 최소 글자 11~12px·중앙값 13~14.5px | **렌더 미확인**. source 계산은 R1보다 큰 글자를 지지하지만 browser bounding box는 독립 재현하지 못함. |
| 3 | 360px overflow 0 | **source상 개연**. width 100%, min-width 없음, 도형 좌표가 viewBox 안에 있음. 실제 browser 측정은 미확인. |
| 4 | diffusion desktop `t→U-Net` 추가 | **사실**. 별도 경로와 라벨이 source·artifact에 있음. |
| 5 | diffusion mobile도 `t`를 혼합과 U-Net 양쪽에 표시 | **사실**. 다만 같은 모바일 graph에서 $x_t$와 MSE 입력 경로가 끊김. |
| 6 | GAN 두 출력이 결합 D 손실로 모임 | **사실**. desktop·mobile 모두 확인함. |
| 7 | 결합 D 손실이 D를 갱신 | **사실**. accent 점선이 D에 도착함. |
| 8 | 실제 데이터/prompt=paper·ink | **사실**. 공통판과 구조도 핵심 입력에서 확인함. |
| 9 | latent/noise/intermediate=orange | **부분 사실**. 주요 latent·diffusion 상태는 맞지만 VAE 표준 $ε$은 pipeline에서 paper/ink, reparam plot에서 muted임. |
| 10 | 출력·판단=accent | **대체로 사실**. 같은 값도 학습 중 intermediate와 생성 최종 출력일 때 역할 차이가 있음. |
| 11 | VAE reparameterization의 μ·분포·z를 orange로 변경 | **사실**. source·artifact에 확인함. 본문 `파란` 해설은 동기화되지 않음. |
| 12 | diffusion forward/reverse 색 문법 정렬 | **사실**. forward 원본 ink·중간 orange, reverse 중간 orange·최종 accent임. |
| 13 | 1200px 전체 11상태 desktop 선택·overflow 0·높이 동일 | **부분 확인**. CSS 선택과 viewBox 동일은 사실, 실제 browser overflow는 미확인. |
| 14 | 360px 전체 11상태 직접 전환 | **독립 미확인**. 버튼↔state 11/11 정적 계약과 handler는 정상임. |
| 15 | §9.4 canonical 6,348자·visual 3·31블록 | **사실**. 직접 재계산과 일치함. |
| 16 | §9.4 R2 6,246자·visual 4·31블록 | **사실**. 직접 재계산과 일치함. |
| 17 | 기존 402자 문단을 299자 visual로 교체해 -102자 | **부분 사실**. 실제 기존 `body_md`는 401자, 신규는 299자이고 총 delta -102자는 맞음. |
| 18 | §9.4 약 14.94분 | **수치 불일치**. 표준식 직접값은 `6,246/600+4=14.41분`. 예산 복귀 결론은 맞음. |
| 19 | `jq empty` 4/4·mathcheck 7/7 | **사실**. 프로젝트 venv에서 직접 PASS. |
| 20 | 생성 7개가 연속 실행 byte-identical·보고 SHA 일치 | **사실**. 임시 OUT 재생성·cmp·SHA로 직접 확인함. |
| 21 | 외부 네트워크·난수/날짜 비결정성 0 | **사실**. XML namespace URL은 네트워크 fetch가 아님. |
| 22 | 보호 앵커와 canonical/index/frontend/notes 미수정 | **사실**. 보호 문자열과 git 상태의 해당 표면을 직접 확인함. |

## 잘 된 점 (되돌리지 말 것)

- GAN D-step에서 real 항과 fake 항을 각각 결합 손실로 모은 뒤 D에만 기울기가 돌아가도록 만든 관계.
- GAN G-step에서 frozen D를 통과한 기울기가 G까지 도착하고, D/G step의 trainable·frozen 테두리 문법을 유지한 점.
- diffusion 데스크톱 학습도에서 시간 $t$가 forward 혼합과 U-Net 조건 양쪽에 들어가는 경로를 명시한 점.
- VAE 재구성 손실이 Encoder+Decoder, KL 손실이 Encoder에 도착하는 구분과 4상태 구조.
- 360px용 세로 SVG에서 글자와 shape를 단순 축소하지 않고 구조를 다시 배치한 방향 자체.
- 공통 비교판에서 실제 입력과 혼합 입력·순수 latent/noise 입력을 분리하고, VAE·GAN·Diffusion·Autoregressive를 학습/생성 두 상태로 유지한 점.
- VAE `μ,z`, diffusion forward/reverse의 중간·최종 상태를 큰 수준의 공통 색 문법으로 맞춘 자산 간 정렬.
- §9.4에서 장식성 중복을 늘리지 않고 text 1개를 visual 1개로 교체해 14.41분으로 복귀한 점.
- 21상태의 버튼↔frame 계약, 상태별 고정 viewBox, 한국어 라벨·ARIA, source→artifact byte 재현성, `mathcheck` 7/7.
- 이전 라운드의 `t=200`, DDIM 순이동·fixture 한계, 정규화 score, SDE/ODE 계수, 소표본 판독 보호 문장을 되돌리지 않은 점.
