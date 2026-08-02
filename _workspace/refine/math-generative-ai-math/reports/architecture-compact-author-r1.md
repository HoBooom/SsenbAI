# Chapter 9 VAE·GAN 구조도 높이 압축 — 저작 라운드 1

## 결과 요약

- `vae-pipeline-states` 4상태와 `gan-two-player-states` 3상태에 720×360 tablet 전용 가로형 SVG를 추가했습니다.
- 647px 실제 렌더에서 두 자산의 body 높이는 **1,092px → 455px(-58.3%)**, stage 높이는 **956.9px → 320.5px(-66.5%)**로 줄었습니다.
- 글자를 줄인 것이 아니라 세로형 카드의 반복 여백을 가로 연산 흐름과 2행 loss 비교로 재배치했습니다. tablet의 기본 글자 14unit·보조 글자 13unit은 647px에서 각각 약 11.8px·10.9px로 렌더됩니다.
- 360px mobile과 넓은 폭 desktop은 각 목적을 유지하며, 560–720px에서만 tablet이 표시됩니다.

## 설계와 보호 관계

| 자산·상태 | tablet에서 보이는 완결 관계 | 보호 확인 |
|---|---|---|
| VAE `1. 인코딩` | `x → Encoder → μ / log σ² → 잠재분포` | 입력 `[B,1,28,28]`, 두 출력 `[B,d_z]`, 인코더가 점이 아닌 두 파라미터를 출력한다는 결론 보존 |
| VAE `2. 샘플링` | `μ, σ, ε → 재매개변수화 → z` | shape `[B,d_z]`, ε를 σ로 늘리고 μ만큼 옮기는 reparameterization과 μ·σ까지 흐르는 gradient 보존 |
| VAE `3. 디코딩` | `z → Decoder → x̂` | `[B,d_z] → [B,1,28,28]` reconstruction 경로 보존 |
| VAE `4. 학습 피드백` | 위쪽 forward 아래쪽 KL/reconstruction loss와 점선 feedback | KL은 Encoder만, reconstruction은 Encoder+Decoder를 갱신하는 귀속을 텍스트와 화살표로 모두 보존 |
| GAN `생성자 경로` | `z → G → fake → fixed D → D(fake)`와 G feedback | fixed D는 계산만 하고 gradient가 G에서 멈추는 관계·shape 보존 |
| GAN `판별자 채점` | real/fake 두 입력 → 공유 D → 두 점수 → 결합 D loss → D feedback | `real 항 + fake 항` 결합 loss와 D-only 갱신 보존 |
| GAN `번갈아 학습 루프` | D-step과 G-step을 두 행으로 비교 | D-step의 G fixed, G-step의 D fixed, 한 step에서 한 네트워크만 갱신하고 두 step을 교대하는 관계 보존 |

버튼 라벨은 VAE `1. 인코딩 / 2. 샘플링 / 3. 디코딩 / 4. 학습 피드백`, GAN `생성자 경로 / 판별자 채점 / 번갈아 학습 루프` 그대로입니다. 모든 tablet 상태는 동일한 `viewBox="0 0 720 360"`을 사용합니다.

## 기존 대비 예상·측정 높이

647px viewport의 stage 안 가용 폭은 605px입니다. 720×360 SVG를 비율대로 렌더하면 예상 SVG 높이는 302.5px, stage padding·border를 합친 예상 stage는 약 320.5px, 제목·버튼·note까지 합친 예상 body는 약 455px이었습니다.

| viewport | 기존 mode / body / stage | 개선 mode / body / stage | 판정 |
|---:|---|---|---|
| 360px | mobile / 747px / 609.4px | mobile / 747px / 609.4px | 휴대폰 순차 읽기 보존 |
| 647px | mobile / 1,092px / 956.9px | tablet / 455px / 320.5px | 예상치와 일치, 주 결함 해소 |
| 1200px | desktop / 620px / 485.6px | desktop / 532px / 397.6px | 940px cap으로 관계를 유지하며 여백 감소 |

VAE 4상태와 GAN 3상태 모두 각 viewport에서 같은 body·stage 높이였습니다. 상태 전환에 따른 iframe 높이 점프가 없습니다.

## 실제 렌더 검증

- 허용된 Chrome 렌더를 사용해 647px에서 VAE 4상태와 GAN 3상태를 각각 버튼으로 전환하고 full-page screenshot으로 육안 검수했습니다.
- 360·647·1200px에서 총 21상태를 재전환했습니다. 매 상태 visible SVG=1, 가로 overflow=0, console error=0입니다.
- breakpoint 경계 559·560·720·721px에서 총 28상태를 전환했습니다. 표시 mode는 각각 mobile/tablet/tablet/desktop 한 개이며 실패 0건입니다.
- 잘림, 내부 스크롤, 텍스트·카드 중첩, 상태별 높이 변화는 발견되지 않았습니다.

## 보조 플롯 3개 감사

보조 plot은 수정·재생성하지 않았습니다. 647px 실제 렌더와 full-page screenshot에서 축·곡선·분포가 canvas를 사용하고 외부 공백·overflow·상태별 높이 변화가 없었습니다.

| 보조 자산 | viewBox 비율 | 647px body / stage | 판단 |
|---|---:|---:|---|
| `vae-reparam-states` | 373.10×267.44 (1.40:1) | 614px / 451.1px | 2D 분포 타원과 이동 방향을 읽는 데 필요한 높이이며 한 viewport 안에 들어옴 |
| `gan-convergence-states` | 527.45×254.61 (2.07:1) | 475px / 312.3px | 넓고 얕은 곡선 plot로 이미 compact |
| `gan-mode-collapse-states` | 494.13×250.81 (1.97:1) | 490px / 327.0px | 3-mode histogram과 분포 곡선이 폭을 채워 이미 compact |

두 target의 index `max_height_px: 560`은 개선 후 body 455px의 초기 로딩 hint로 허용 범위여서 변경하지 않았습니다.

## 생성·품질 게이트

- 대상 2개만 재생성했습니다. 보조 plot과 다른 Chapter 9 산출물은 재생성하지 않았습니다.
- `py_compile`: `_v31.py` PASS.
- `mathcheck`: VAE 1/1, GAN 1/1, 총 2/2 PASS.
- 생성기를 연속 2회 실행한 SHA-256이 byte-identical입니다.
  - VAE `46b767b8034095f8905848f2072aac9ca0c60c5de36859c2cdc8f988f135784e`
  - GAN `194440a11e80a3781135d84134166dc9c4be9e8cb6373f1bee225c5beb9a8dc8`
- 외부 `src`/`href`, `Math.random`, `Date.now`, `new Date`: 0건.

## 변경 범위·남은 관찰

- 변경: 공용 source의 두 target tablet 분기·두 생성 HTML·BRIEF·notes·이 보고서.
- 변경하지 않음: Chapter 9 본문/staging, 보조 plot 3개, index hint, 다른 생성물, frontend mirror.
- 559px까지는 휴대폰용 세로형 관계를 우선하므로 body가 길고 560px에서 tablet으로 전환됩니다. 이번 목표의 실제 pane 647px과 명시된 560–720px 범위는 해소됐으며, 360px의 읽기 순서를 희생하지 않았습니다.
