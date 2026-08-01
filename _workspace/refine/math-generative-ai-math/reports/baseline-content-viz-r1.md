# 챕터 9 기준선 독립 검증 — Round 1

## 판정: FAIL (진단 61/100)

독립 `refinement-critic`이 6개 섹션, 코드 6개, 노출 frames 16개·상태 이미지 40개를 전수 대조했다. 코드와 `static_output` 6/6은 실제 실행 결과가 문자 단위로 일치했지만, 본문·수식·시각자료 결함이 학습을 실제로 방해한다.

## 섹션별 판정
- §9.1 68 FAIL — `data-manifold-states`와 `latent-to-data-mapping-states`가 16:9 안의 좁은 정사각 플롯이라 360px에서 핵심 도형이 폭의 44~50%만 차지한다.
- §9.2 72 FAIL — VAE 핵심 흐름은 좋지만 `vae-reparam-states`가 폭의 62%만 사용하고 작은 래스터 글자가 직관을 약화한다.
- §9.3 78 FAIL — GAN의 두 역할·수렴·mode collapse 흐름과 코드 출력은 보호한다. 레거시 영문 래스터의 작은 라벨은 전환 대상이다.
- §9.4 55 FAIL — reverse 상태 설명에서 t=200 문단이 독립되지 않았고, 본문은 화살표를 예측 노이즈라 부르지만 그림은 상태 위치 차이를 그려 의미가 다르다. 전·역방향 정사각 플롯이 폭의 44~47%만 쓴다.
- §9.5 42 FAIL — `score-field-states`는 화살표 길이를 정규화했는데 본문은 멀수록 길다고 말한다. SDE/ODE 차이를 동일 score field에 노이즈가 있는지로만 축약해 수학적 관계가 왜곡된다.
- §9.6 52 FAIL — 출력 빈도는 `흐립니다` 3, `좋습니다` 2인데 본문은 `좋습니다`가 가장 자주 나왔다고 반대로 해석한다.

## 시각자료 우선순위
- 치명/중대: `score-field-states`, `sde-ode-paths-states`, `diffusion-reverse-denoise-states`, `data-manifold-states`, `latent-to-data-mapping-states`.
- 높은 공백·축소: `diffusion-forward-noising-states`, `vae-reparam-states`, `score-noise-levels-states`.
- 목적은 보존하되 HTML로 이관: `vae-pipeline-states`, `gan-two-player-states`, `gan-convergence-states`, `gan-mode-collapse-states`, `noise-schedule-curves-states`, `generative-common-map`, `next-token-temperature-states`, `modality-shapes`.

360px에서 1280px 래스터가 약 298px로 축소되어 내부 글자·눈금 판독성이 크게 떨어졌다. 문서 전체 overflow는 없지만, 이것은 내용이 잘 맞았기 때문이 아니라 큰 이미지를 통째로 축소했기 때문이다.

## 잘 된 점 (되돌리지 말 것)
- 6개 코드의 결정론·주석·`static_output` 정합.
- VAE의 인코더→분포→샘플→디코더 순서, GAN의 생성자/판별자 역할 분리, diffusion 전·역방향 대비.
- section id/title, fixture, 상태 수와 상태 순서, 본문이 세운 AI 활용 앵커.
