# 9장 모델 구조 시각자료 개선 — 저작 라운드 2

## R1 FAIL 해결표

| 결함 | 해결 위치 | 해결 근거 |
|---|---|---|
| 360px에서 내부 글자 4~6px | `_v31.py`의 반응형 CSS, `_direct_mobile_svg()`, `write_direct()` | 420px 이하에서는 1040px desktop SVG를 숨기고 360px 세로 전용 SVG를 표시합니다. Chrome 360px 실측 11상태 모두 `.mobile-viz`, SVG 폭 332px, 최소 글자 높이 11~12px, 중앙값 13~14.5px였습니다. `body.scrollWidth == body.clientWidth == 360`으로 overflow 0건입니다. |
| diffusion 학습 상태의 `t→U-Net` 누락 | `_direct_svg()`의 diffusion train desktop 경로, `_direct_mobile_svg()`의 diffusion train, staging §9.4 신규 visual 해설 | desktop은 시간 `t [B]`에서 U-Net으로 가는 별도 실선과 `시간 t도 U-Net 조건으로 입력` 라벨을 추가했습니다. mobile은 `t`를 forward 혼합 입력과 U-Net 조건 입력에 각각 표시합니다. staging도 “$t$는 혼합과 U-Net 판단 양쪽에 입력”이라고 일치시켰습니다. |
| GAN D-step의 real 항 feedback 누락 | `_direct_svg()`의 GAN discriminator 상태, `_direct_mobile_svg()`의 discriminator 상태, staging §9.3 visual 해설 | `D(real)→1`과 `D(fake)→0` 두 출력에서 `D 손실 = real 항 + fake 항`으로 각각 실선을 연결하고, 결합 손실에서 D로 붉은 점선 gradient를 돌렸습니다. 본문도 두 항을 합친 D 손실이 D를 갱신한다고 명시합니다. |
| 구조도·플롯 간 색 문법 충돌 | `_v31.py`의 `generative-common-map`, `plot_reparam`, `plot_forward`, `plot_reverse`, 네 mobile 구조도 | 실제 데이터·prompt=`paper·ink`, 학습 모듈=`primary`, latent/noise/intermediate=`orange`, 출력·판단=`accent`로 통일했습니다. 공통판의 혼합 입력은 paper 바탕+orange stripe, 순수 latent/noise 입력은 orange입니다. VAE reparameterization의 μ·분포·z를 orange로, diffusion forward의 원본은 ink/중간상태는 orange, reverse의 중간상태는 orange/최종 출력은 accent로 맞췄습니다. |

## 모바일·데스크톱 브라우저 검증

- Chrome viewport 360×1000, 전체 11상태를 버튼으로 직접 전환해 계측했습니다.
- VAE 4상태: 최소 12px, 중앙값 14.5px, body overflow 0.
- GAN 3상태: 최소 12px, 중앙값 14.5px, body overflow 0.
- diffusion 2상태: 최소 12px, 중앙값 14.5px, body overflow 0.
- 공통 비교판 2상태: 최소 11~13px, 중앙값 13px, body overflow 0.
- Chrome viewport 1200×1000에서도 11상태 모두 `.desktop-viz`가 선택됐고, `scrollWidth == clientWidth == 1200`, 상태별 body 높이 동일이었습니다.
- VAE 학습 피드백, GAN D-step, diffusion 학습, 공통 학습 비교판을 full-page screenshot으로 육안 확인했습니다. 잘림·중첩·내부 스크롤은 없었습니다.

## §9.4 분량 예산 대응

- R1에서 신규 visual을 설명하기 위해 기존 reverse 도입 문단과 중복된 522자를 그대로 더한 점을 바로잡았습니다.
- canonical 대조군: main-flow `body_md+explanation_md` 6,348자, visual 3개, flow 31블록.
- R2 staging: main-flow 6,246자, visual 4개, flow 31블록.
- 새 구조도가 대신 설명하는 기존 402자 문단을 삭제하고 신규 visual 해설을 299자로 압축해, main-flow는 대조군보다 102자 줄었습니다. block 수는 `기존 text -1 + visual +1`로 동일합니다.
- 직전 독립 검증의 확정 추정치 14.11분에 표준식 delta `-102/600 + 1 visual = +0.83분`을 적용하면 **약 14.94분**입니다. 새 자산의 학습/샘플링 경계는 유지하면서 10~15분 예산 안으로 복귀했습니다.
- 삭제한 문단의 핵심인 `$x_t,t→\hat\epsilon`, 조건 입력, `$x_{t-1}$` 반복은 신규 visual 해설과 기존 reverse visual 해설에 남아 있어 접힘 없이 목표에 도달합니다.

## 회귀·생성 검증

- `jq empty`: staging §9.2·9.3·9.4·9.6 PASS.
- `mathcheck`: 구조도 4개 + 색 문법에 맞춰 재생성한 VAE reparameterization/forward diffusion/reverse diffusion, 총 7/7 PASS.
- 생성기를 연속 2회 실행한 SHA-256: 7/7 byte-identical.
  - VAE pipeline `fba8ec7c270854620380f231c7f938cf1239e7cd9319242ec42f214957de2a09`
  - GAN `31885edeb0dcd8a14922f70fda71dd519f9843139b2e86ccbafac100203025f3`
  - diffusion architecture `b789132ac958f59313310d9fa00a7bc16da789eb7652da1ea10dca41a2dd7b93`
  - common map `6d5ed5e283b1bc1f5e7252167b948cd8cfa1a2d9ee4a85097dee03f6e74f0ecc`
  - VAE reparameterization `bf23a9763b36cc31214c4d156e859c5989145fe78a8ab1cfb397bfe86ecef486`
  - forward diffusion `263001e5517d83060c381af0ca2e19025ec8f1f1032f1b7e2be3fc7f0a8df771`
  - reverse diffusion `2047010e4ad3e4b7facb038c8268b3550b07d43f527c80671dac0137757781da`
- 외부 `src`/`href`, `Math.random`, `Date.now`, `new Date`: 0건. matplotlib SVG의 XML namespace 선언은 네트워크 요청이 아닙니다.

## 보호 확인

- R1의 VAE 4상태, GAN 3상태, diffusion 2상태, 공통판 2상태와 실제 tensor shape를 보존했습니다.
- §9.4 `t=200` 독립 해설·DDIM 화살표 의미·숨은 fixture 한계, §9.5 정규화·SDE/ODE 구분, §9.6 소표본 판독을 변경하지 않았습니다.
- canonical `concept.json`, `visualizations/index.json`, frontend mirror, `notes.md`는 수정하지 않았습니다.
- 신규 diffusion index item은 R1 제안 상태 그대로이며 리더 병합 대상입니다.

## 남은 위험

- mobile 비교판은 가독성을 위해 세로 길이가 959px까지 늘어납니다. 내부 스크롤 없이 본문 흐름에서 자연스럽게 길어지는 선택이며, 상태 간 높이는 같습니다.
