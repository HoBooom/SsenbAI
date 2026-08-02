# §9.4 strict render author report R2 — denoiser iframe 647px 대응

- 저작 상태: **AUTHOR PASS / 독립 검수 준비 완료**
- 대상: `diffusion-denoiser-train-sample`의 source generator와 source HTML
- 변경 금지 대상인 canonical `concept.json`, `index.json`, frontend mirror, `notes.md`는 수정하지 않았습니다.
- 검수 환경: 격리된 실제 Chromium 문서 폭 360 / 647 / 770px. 각 폭에서 `학습 → 샘플링 → 학습 복귀`를 실행했습니다.

## 반려 원인과 보정

공식 앱 viewport 772px 안의 iframe document 폭은 약 647px입니다. 기존 CSS는 이 폭에서 760-unit 모바일 세로 SVG를 선택해 stage가 약 1,116px까지 늘어났고, 입력과 최종 loss/sampler가 한 화면의 관계로 읽히지 않았습니다.

560~720px 구간에 전용 `tablet-viz`(viewBox `720×430`)를 추가해 다음 계약을 한 구조 안에 유지했습니다.

- 학습: `x₀ + 정답 ε + t → forward 혼합 → xₜ`, `xₜ + t + 조건 → U-Net → 예측 ε̂ → MSE → U-Net gradient`
- 샘플링: `현재 xₜ + t + 조건 → 고정 U-Net → 예측 ε̂`, `현재 xₜ + ε̂ → sampler → xₜ₋₁ → 반복`
- 정답 ε→MSE 선은 파란 순전파 경로와 교차하지 않도록 바깥 아래쪽으로 우회했습니다.
- loss→U-Net gradient는 오른쪽 외곽에 분리했습니다.
- 샘플링에서 잘못 중복돼 보이던 U-Net→sampler 직결선을 제거하고, 현재 `xₜ`가 sampler에도 들어가는 별도 파란 경로로 교체했습니다.
- `xₜ₋₁→xₜ` 반복 점선은 sampler를 가로지르지 않도록 SVG 외곽으로 이동했습니다.
- tablet node sublabel을 authored 13px, root text를 14px로 올렸습니다.

## 실제 Chromium 계측

| document 폭 | 선택 SVG | 상태 | SVG 높이 | stage 높이 | 콘텐츠 하단 | 최소 렌더 글자 |
|---:|---|---|---:|---:|---:|---:|
| 360 | mobile-viz | 학습/샘플링 | 701px | 711px | 854px | 10.1px |
| 647 | tablet-viz | 학습/샘플링 | 361px | 379px | 516px | 10.9px |
| 770 | desktop-viz | 학습 | 294px | 312px | 448px | 10.5px |
| 770 | desktop-viz | 샘플링 | 294px | 312px | 448px | 10.5px |

- 360/647/770px의 학습·샘플링·학습 복귀 9회 모두 실제 state와 유일한 `aria-pressed="true"`가 일치했습니다.
- 전 조합에서 horizontal overflow 0, 내부 scroll 0, SVG 바깥으로 잘린 text 0, text 간 bbox 겹침 0입니다.
- 647px stage는 반려 렌더의 약 1,116px에서 379px로 줄어 입력과 loss/sampler가 동시에 보입니다.
- 647px 학습·샘플링은 full-page capture로 확인했습니다. 샘플링의 반복선과 sampler가 더 이상 교차하지 않습니다.
- 770px desktop SVG의 `font-size="9"`, `"10"`, `"11"`, `"12"` 선언과 12px 범례 그룹을 authored 15px로 통일했습니다. 두 상태의 실제 최소 글자는 10.5px이며, 새 캡처에서도 노드·화살표 겹침이나 라벨 잘림이 없습니다.

## 수학·결정성 검증

- `tools/viz/mathcheck.py diffusion-denoiser-train-sample.html`: **1/1 PASS**
- 동일 target 생성 전후 SHA-256: `66b033c9df97335570c0223de76554f6646420bac90f2ab0f7e124a12b87b99b`로 일치
- 전체 generator main이 아니라 `generate("diffusion-denoiser-train-sample")`만 실행해 비대상 asset을 재생성하지 않았습니다.

## 독립 검수 인계

자가 신고했던 770px 보조 shape 라벨 문제는 두 상태 모두 최소 10.5px로 해소했습니다. 360/647/770px에서 의미 계약, 상태 복귀, 글자 최소값, 잘림·겹침·overflow 검증을 마쳤습니다. 정식 앱의 iframe 높이 산정과 frontend asset 동기화는 리더의 통합 검수 범위로 남깁니다.
