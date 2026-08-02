# 9장 모델 구조 시각자료 개선 — 저작 라운드 1

## 결과 요약

- `vae-pipeline-states`: 3→4상태. 인코딩·샘플링·디코딩·학습 피드백을 분리하고, `x [B,1,28,28]`, `μ/log σ² [B,d_z]`, `ε/z [B,d_z]`, `x̂ [B,1,28,28]` shape을 표시했습니다. 재구성 손실의 점선 gradient는 Encoder+Decoder로, KL 손실은 Encoder로 돌아가게 그렸습니다.
- `gan-two-player-states`: 3상태 유지. `z [B,d_z]`, real/fake `[B,C,H,W]`, 판별 출력 `[B,1]`을 표시했습니다. D-step/G-step마다 trainable=실선 테두리, frozen=옅은 점선 테두리, gradient=붉은 점선 역방향으로 분리했습니다.
- `diffusion-denoiser-train-sample`: 신규 2상태 경로 A. 학습은 `x₀+ε+t(+text condition)→x_t→U-Net→ε̂→MSE→backward`, 샘플링은 `x_t→ε̂→sampler→x_{t-1}`와 반복을 한 화면에서 비교합니다.
- `generative-common-map`: 1→2상태. VAE·GAN·Diffusion·Autoregressive 네 행을 학습 구조/생성 구조로 비교합니다. 본문 범위 밖인 Flow는 제외했습니다.

## staging 최소 delta

- §9.2 visual 해설을 새 4상태 라벨과 shape·손실별 gradient 도착점에 맞췄습니다.
- §9.3 visual 해설을 3상태 라벨 그대로 유지하면서 D-step/G-step의 trainable/frozen과 실제 shape 설명으로 보강했습니다.
- §9.4 reverse 시연 앞에 신규 diffusion 학습/샘플링 visual 블록 1개를 추가했습니다. section id/title과 기존 블록은 보존했습니다.
- §9.6 공통 지도 해설을 네 모델 비교판의 두 상태와 맞췄습니다.

## index item 제안 — 리더 병합용

```json
{
  "id": "diffusion-denoiser-train-sample",
  "title": "Diffusion 노이즈 제거기의 학습과 샘플링",
  "type": "interactive",
  "bound_section": "diffusion-and-noise-schedule",
  "asset": "diffusion-denoiser-train-sample.html",
  "sandbox": {
    "iframe_attrs": "allow-scripts",
    "csp": "default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'",
    "max_height_px": 600
  }
}
```

## 검증 수치

- 생성 HTML: 4개(교체 3, 신규 1), source wrapper 신규 1개.
- 상태 수: VAE 4, GAN 3, diffusion 2, 공통 비교판 2.
- `jq empty`: staging 4파일 PASS.
- `tools/viz/.venv/bin/python tools/viz/mathcheck.py ...`: 4/4 PASS.
- 동일 생성기를 2회 실행한 SHA-256: 4/4 동일.
  - VAE `8fcb6fe9b4eb0632db4a827139b6030c5f6fc736d4b089bae986eed6b5b52632`
  - GAN `b3df4eef6950bef4c26e34ad9c1c82d754f59d7593b8c934faaeefdfb8c08592`
  - diffusion `3aa7483946b37c61258b78a0e4a50ccd7df73e383c6805b9449fad503db846e4`
  - common map `98ea197fbfdfe1441ba9d7d445f5f68ecf7aa526ac9a3a4717ee561f363eecd4`
- 외부 URL·`Math.random`·날짜 기반 비결정성: 0건.
- 상태별 viewBox: 자산마다 단일값(VAE/GAN/diffusion `1040×420`, 공통 비교판 `1040×535`).

## 보호 확인

- canonical `concept.json`, `visualizations/index.json`, frontend mirror, `notes.md`는 수정하지 않았습니다.
- 기존 section id/title, 기존 visual id, fixture, 기존 플롯·frame 백업을 변경하지 않았습니다.
- 다른 작업자의 변경을 되돌리지 않았습니다.

## 남은 위험

- 신규 diffusion 자산은 의도적으로 index 미등록 상태이며 리더 병합이 필요합니다.
- 실제 학습 모델의 채널 수·latent 차원은 구현별로 달라질 수 있어 배지는 일반형 `[B,C,H,W]`, `[B,d_z]`로 두었습니다. VAE 예시는 입문자가 읽기 쉬운 MNIST형 `[B,1,28,28]`입니다.
- 모바일에서는 전체 비교판이 축소되어 세부 글자가 작아질 수 있습니다. SVG 자체 overflow와 상태별 높이 변화는 없지만, 실제 레슨 iframe에서 360px 육안 검수는 리더의 통합 브라우저 QA 항목으로 남깁니다.
