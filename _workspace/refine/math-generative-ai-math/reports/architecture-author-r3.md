# 9장 모델 구조 시각자료 개선 — 저작 라운드 3

## R2 FAIL 해결표

| 결함 | 해결 위치 | 해결 근거 |
|---|---|---|
| 모바일 diffusion 학습 그래프의 연산·손실 경로가 끊김 | `_v31.py`의 `_direct_mobile_svg()` diffusion train 분기 | `x_t`·시간 `t`·텍스트 조건에서 U-Net으로 들어가는 세 입력, U-Net에서 예측 `ε̂`로 나가는 출력, 정답 `ε`와 예측 `ε̂`에서 MSE로 들어가는 두 비교 입력, MSE에서 U-Net으로 돌아가는 붉은 점선 gradient를 각각 닫았습니다. Chrome 421px full-page 육안 확인에서 네 구간이 모두 카드 경계까지 연결되고 잘림·중첩이 없었습니다. |
| 420→421px에서 1040px desktop SVG로 급전환되어 글자가 축소됨 | `_v31.py` 공통 반응형 CSS | 구조 SVG 전환점을 `max-width:1080px`로 옮겼습니다. 모바일 SVG는 `max-width:520px`로 제한해 태블릿 폭에서 과도하게 커지지 않으며, 1081px부터만 1040 viewBox desktop SVG를 거의 1:1로 표시합니다. |
| §9.2 VAE 재매개변수화 설명의 색 이름이 자산과 불일치 | staging `02-vae-and-elbo.json` | 평균 `μ`의 “파란 점”과 분포·샘플의 “파란 타원”을 각각 “주황 점”, “주황 타원”으로 바꿨습니다. 수식·설명 순서·학습 목표는 변경하지 않았습니다. |

## 반응형 브라우저 검증

- diffusion 단독 경계 계측:
  - 420px: mobile SVG, 렌더 폭 392px, 최소 글자 11px, 가로 overflow 없음.
  - 421px: mobile SVG, 렌더 폭 379px, 최소 글자 11px, 가로 overflow 없음.
  - 768px·1080px: mobile SVG, 렌더 폭 520px, 최소 글자 11px, 가로 overflow 없음.
  - 1081px: desktop SVG, 렌더 폭 1039px / viewBox 1040px, 최소 글자 11px, 가로 overflow 없음.
  - 1200px: desktop SVG, 렌더 폭 1158px, 최소 글자 11px, 가로 overflow 없음.
- Chrome 421px와 1081px에서 VAE 4상태 + GAN 3상태 + diffusion 2상태 + 공통판 2상태, 총 **11상태를 각각 버튼으로 전환**했습니다.
  - 421px: 11/11 mobile SVG, 전체 최소 글자 10px, overflow 0건.
  - 1081px: 11/11 desktop SVG, 전체 최소 글자 9px, overflow 0건.
- 최종 reload 후 diffusion 학습 상태는 mobile 표시 / desktop 숨김, 가로 overflow 없음, console error 0건이었습니다.

## 회귀·생성 검증

- `py_compile`: `_v31.py` PASS.
- `jq empty`: staging §9.2·§9.4 PASS.
- `mathcheck`: VAE pipeline, GAN, diffusion architecture, common map, VAE reparameterization 총 5/5 PASS.
- 구조 자산 생성기를 연속 실행한 SHA-256은 4/4 byte-identical이었습니다.
  - VAE pipeline `84e8e766043b30e64353048f891a8dec843fd26c7b7cefbd1beef0195a4a4cd9`
  - GAN `dc5356b019588a5210984469ef27633ceaad2426aa7d221cc89780d6e94abf89`
  - diffusion architecture `72f390b253864de07f9176e824323bf659ec8f1af35c17c8312bf8e7829fd0ce`
  - common map `e4729c0f11fb2a6aa736e181c3fe0e172ef82e2ec6f3cd5ee31da347055ae405`

## R1·R2 고정점 보호

- VAE 4상태, GAN 3상태, diffusion 2상태, 공통판 2상태와 tensor shape를 보존했습니다.
- GAN D-step의 real+fake 결합 손실, desktop diffusion의 `t→U-Net`, 모델군 공통 색 문법을 유지했습니다.
- §9.4는 R2의 flow 31블록, main-flow 6,246자, 추정 14.94분을 그대로 유지했습니다.
- canonical `concept.json`, `visualizations/index.json`, frontend mirror, `notes.md`는 수정하지 않았습니다.

## 남은 위험

- 421~1080px에서는 가독성을 위해 세로형 SVG를 최대 520px 폭으로 표시합니다. 공통 비교판의 세로 길이는 길지만 내부 스크롤은 없고 상태 간 높이가 같아 학습 흐름을 흔들지 않습니다.
