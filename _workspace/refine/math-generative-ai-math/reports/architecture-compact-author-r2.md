# Chapter 9 VAE·GAN 구조도 경계 보완 — 저작 라운드 2

## 결과 요약

- R1의 큰 높이 압축은 유지하면서 실제 렌더에서 발견된 559→560, 720→721 글자 크기 급락을 제거했습니다.
- VAE·GAN 두 자산만 tablet 표시 구간을 560–1080px로 넓히고 desktop 전환을 1081px로 옮겼습니다. tablet은 720×360 SVG를 최대 520px로 표시하며 모든 SVG text를 22unit로 통일했습니다. desktop의 작은 보조 라벨도 17unit로 보정했습니다.
- 실제 Chrome의 최종 SVG `<text>` bbox 최솟값은 559/560/720/721/1080/1081px에서 모두 **19px**입니다. 기존 두 경계뿐 아니라 새 전환 경계에서도 글자 크기 회귀가 없습니다.
- 360/559/560/647/720/721/1080/1081/1200px × VAE 4상태/GAN 3상태, 총 63상태의 overflow·표시 mode·높이·글자 bbox를 전수 측정했고 위반은 0건입니다.

## R1 검수 지적과 R2 해소

독립 검수에서 R1의 실제 Chrome 글자 bbox가 559→560에서 15.8→9.35px, 720→721에서 12.24→9.79px로 작아지는 문제가 확인됐습니다. R2는 작은 글자를 그대로 둔 채 경계만 미루지 않았습니다. compact 라벨을 역할·shape·loss 귀속 중심으로 짧게 정리하고 tablet/desktop 양쪽의 최종 렌더 글자 크기를 맞췄습니다.

| 경계 | R1 검수값 | R2 mode | R2 실제 최소 text bbox | 판정 |
|---:|---:|---|---:|---|
| 559→560px | 15.8→9.35px | mobile→tablet | 19→19px | 급락 제거 |
| 720→721px | 12.24→9.79px | tablet→tablet | 19→19px | SVG 전환 자체 제거 |
| 1080→1081px | 신규 경계 | tablet→desktop | 19→19px | 새 경계 연속 |

측정값은 CSS `font-size` 선언이 아니라 보이는 활성 SVG의 모든 `<text>`에 대한 `getBoundingClientRect().height` 최솟값입니다.

## 실제 렌더 전수 결과

아래 수치는 두 자산의 모든 상태에서 동일했습니다. `body/stage`는 px이며 각 폭 안에서 상태 전환에 따른 높이 변화가 없습니다.

| viewport | mode | 최소 text bbox | body / stage | 상태 수 | 표시·overflow 판정 |
|---:|---|---:|---:|---:|---|
| 360 | mobile | 12 | 747 / 609.44 | 7 | visible SVG=1, 위반 0 |
| 559 | mobile | 19 | 1086 / 951.47 | 7 | visible SVG=1, 위반 0 |
| 560 | tablet | 19 | 412 / 277 | 7 | visible SVG=1, 위반 0 |
| 647 | tablet | 19 | 413 / 278 | 7 | visible SVG=1, 위반 0 |
| 720 | tablet | 19 | 413 / 278 | 7 | visible SVG=1, 위반 0 |
| 721 | tablet | 19 | 413 / 278 | 7 | visible SVG=1, 위반 0 |
| 1080 | tablet | 19 | 413 / 278 | 7 | visible SVG=1, 위반 0 |
| 1081 | desktop | 19 | 532 / 397.61 | 7 | visible SVG=1, 위반 0 |
| 1200 | desktop | 19 | 532 / 397.61 | 7 | visible SVG=1, 위반 0 |

위반 판정은 page 가로 overflow, stage 밖 SVG, SVG 밖 text, 동시에 보이는 SVG 수를 모두 포함합니다. 560px에서 7상태, 1081px에서 대표 VAE/GAN 상태를 screenshot으로 추가 육안 검수해 라벨 중첩·잘림이 없음을 확인했습니다.

## 보호 관계

| 자산 | 보호 결과 |
|---|---|
| VAE 4상태 | 버튼 라벨 4개, x/x̂ `[B,1,28,28]`, μ/log σ²/z `[B,d_z]`, `μ·σ·ε→z` 재매개변수화, `z→Decoder→x̂` 보존 |
| VAE 피드백 | KL loss는 Encoder만, reconstruction loss는 Encoder+Decoder를 갱신한다는 텍스트와 점선 도착 관계 보존 |
| GAN 3상태 | 버튼 라벨 3개, G-step의 fixed D 통과 gradient와 G-only 갱신, D-step의 real+fake 결합 loss와 D-only 갱신, D/G 교대 관계 보존 |

tablet에서 긴 보조 문장은 삭제하지 않고 `역할(trainable/frozen)`, `shape`, `loss 항`, `갱신 대상`으로 압축했습니다. 따라서 화면 높이를 줄이면서 판단에 필요한 관계는 그대로 남습니다.

## 보조 플롯·회귀 보호

- `vae-reparam-states`, `gan-convergence-states`, `gan-mode-collapse-states`는 R2에서 수정·재생성하지 않았습니다.
- 공용 생성기에서 §9.4 `diffusion-denoiser-train-sample`의 기존 560–720/721+ 반응형 CSS를 별도 분기로 보존했습니다. R2의 560–1080/1081+ 규칙은 VAE·GAN 두 target에만 적용됩니다.
- index `max_height_px: 560`, 본문/staging, frontend mirror, 다른 Chapter 9 산출물은 변경하지 않았습니다.

## 생성·품질 게이트

- `python3 -m py_compile _v31.py`: PASS.
- target 2개 `tools/viz/.venv/bin/python tools/viz/mathcheck.py`: 각 1/1, 총 2/2 PASS.
- target 2개만 연속 재생성한 SHA-256은 byte-identical입니다.
  - VAE `8f3d0f12bb47cedb161dc20b2c3130527f617819f81e23b67a00bbf030e43ea4`
  - GAN `ac5aa7bf4e5ae1c6d8b60dfd293b93ea9709d40a22b411f56a7f81712c8a58bb`
- target HTML의 외부 `src`/`href`, `Math.random`, `Date.now`, `new Date`: 0건.
- `git diff --check`는 이 라운드 소유 파일에 대해 PASS입니다.

## 결론

R1의 실제 결함이었던 글자 크기 경계 회귀를 제거했고, 647px 레슨 pane의 compact body 높이는 455px에서 413px로 더 줄었습니다. VAE/GAN 관계 계약과 넓은 화면 desktop 구조를 모두 유지하므로 독립 검수 재진입 준비가 됐습니다.
