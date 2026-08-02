# Chapter 9 VAE·GAN 구조도 높이 압축 — 독립 검증 라운드 1

## 판정: FAIL

647px의 주 목표에서는 두 구조도가 실제로 compact해졌고, VAE 4상태와 GAN 3상태의 교육 관계도 모두 보존됐습니다. 그러나 새 반응형 분기가 559→560px와 720→721px에서 더 넓어진 화면의 핵심 라벨을 각각 약 41%, 20% 작게 만듭니다. 실제 Chrome에서 두 자산 모두 560px의 최소 글자 크기는 9.35px, 721px에서는 9.79px였습니다. 특히 tensor shape, `Encoder만 갱신`, `Encoder + Decoder 갱신`, `real + fake 항`, trainable/frozen처럼 그림의 결론을 결정하는 문자열이 이 크기로 축소됩니다. 높이 압축이 가독성을 보존한다는 이번 라운드의 핵심 계약이 breakpoint 양끝에서 깨지므로 FAIL입니다.

검수한 화면은 현재 source로 생성된 독립 HTML입니다. 루트의 frontend asset sync/build/서버 재기동 전이라 공식 레슨 앱은 아직 구버전을 표시하며, 앱 통합 렌더는 이번 판정의 근거로 사용하지 않았습니다.

## 직전 확정본 보호·관찰 재확인표

| 직전 확정본 보호 항목 | R1 직접 확인 상태 | 판정 |
|---|---|---|
| VAE의 shape·재매개변수화·재구성/KL 갱신 귀속 | mobile/tablet/desktop 세 variant 모두 입력·중간·출력 shape와 손실 도착 문자열을 보존합니다. tablet 피드백에는 KL→Encoder, reconstruction→Encoder+Decoder의 점선 도착도 존재합니다. | **보존** |
| GAN real+fake 결합 D loss·fixed D 경유 G gradient·교대 학습 | tablet을 포함한 세 variant에서 두 D 입력, 공유 D, 두 score, 결합 loss, G-step의 frozen D와 G 귀속, 두 step 교대를 확인했습니다. | **보존** |
| R4의 `modality-shapes` classless 표시 계약 | 현 artifact는 classless SVG 1개로 그대로 보입니다. 현재 source 재생성본도 classless SVG라는 표시 의미는 같습니다. | **보존** |
| R4의 source→artifact 전체 DIRECT 결정성 | target 2개와 diffusion은 일치하지만 common map과 modality는 공통 CSS 한 줄 차이로 현재 source 재생성본과 artifact가 다릅니다. 표시 결과 차이는 없습니다. | **부분 회귀 — 남은 관찰** |
| §9.4·§9.5·§9.6 보호 앵커 | 이번 변경이 본문·staging을 건드리지 않아 `t=200`, DDIM 순이동·fixture 한계, score 정규화, SDE/ODE 계수, 소표본 판독이 유지됩니다. | **보존** |

## 직전 확정본 대비 diff 요약 (직접 확인한 것)

- `_v31.py`에 VAE·GAN용 720×360 `tablet-viz`가 추가됐고, 두 generated HTML에 상태마다 desktop/tablet/mobile SVG가 하나씩 존재합니다.
- VAE는 4상태 × 3 variant의 SVG payload hash가 전부 서로 달랐고 버튼은 `encode/sample/decode/feedback`과 정확히 대응했습니다. GAN도 3상태 × 3 variant의 payload hash가 전부 달랐고 `generator/discriminator/loop`와 대응했습니다.
- 같은 variant의 viewBox는 VAE 4상태와 GAN 3상태 모두 desktop `0 0 1040 420`, tablet `0 0 720 360`, mobile `0 0 360 650`으로 고정돼 상태 전환 시 canvas jump가 없습니다.
- 실제 Chrome에서 두 자산의 모든 상태를 360·647·1200·559·560·720·721px에서 전환했습니다. 49회 상태×폭 조합 모두 visible SVG 1개, pressed 버튼 1개, 활성 state 1개, body horizontal overflow 0이었습니다. 자산 자체의 console error는 0건이었습니다.
- browser에 기록된 warning은 제3자 Chrome extension content script에서 나온 것으로 자산 URL의 오류가 아닙니다.
- 647px에서 두 자산 모두 body 455px, stage 320.5px로 저자 보고와 일치했습니다. 360px은 747/609.4px, 1200px은 532/397.6px였습니다.
- `_v31.py` `py_compile` PASS, 두 target의 `mathcheck` 2/2 PASS였습니다. 임시 OUT 재생성은 target 2개 모두 artifact와 `cmp=0`이었고 SHA-256도 VAE `46b767...784e`, GAN `194440...dc8`로 보고와 일치했습니다.
- 공유 source의 다른 DIRECT consumer까지 넓혀 재생성하자 diffusion은 `cmp=0`, common map과 modality는 `cmp=1`이었습니다. 두 불일치는 `.mobile-viz` 숨김 선언에 `.tablet-viz`가 추가된 공통 CSS 한 줄뿐이며 현재 표시 의미는 변하지 않습니다.
- 두 target에는 외부 `src`/`href`, `Math.random`, `Date.now`, `new Date`가 없습니다.

## 실제 반응형 렌더 대조

두 target은 각 폭에서 같은 body/stage 높이와 동일한 authored font 체계를 사용했습니다.

| viewport | 표시 mode | body / stage | 실제 최소–최대 SVG 글자 | visible / overflow | 판정 |
|---:|---|---:|---:|---:|---|
| 360 | mobile | 747 / 609.4px | 10.14–11.99px | 1 / 0 | 순차 관계 보존 |
| 559 | mobile | 1,086 / 951.5px | 15.80–18.67px | 1 / 0 | 세로형, 판독 가능 |
| 560 | tablet | 412 / 277px | **9.35–10.07px** | 1 / 0 | 1px 증가 후 핵심 글자 급축소 |
| 647 | tablet | 455 / 320.5px | 10.92–11.76px | 1 / 0 | 주 목표 높이 해소 |
| 720 | tablet | 492 / 357px | 12.24–13.18px | 1 / 0 | 판독 가능 |
| 721 | desktop | 427 / 292.2px | **9.79px** | 1 / 0 | 1px 증가 후 핵심 글자 급축소 |
| 1200 | desktop | 532 / 397.6px | 13.56px | 1 / 0 | 판독 가능 |

- 559→560px에서 최소 글자는 15.80→9.35px로 약 40.8% 줄었습니다.
- 720→721px에서 최소 글자는 12.24→9.79px로 약 20.0% 줄었습니다.
- 721px은 1040-unit desktop SVG를 679px에 맞추는 scale 0.653입니다. source가 작은 desktop label을 15 unit로 강제해도 실제 결과는 9.79px입니다.
- 560px은 720-unit tablet SVG를 518px에 맞추는 scale 0.719입니다. 13–14 unit 라벨이 9.35–10.07px로 렌더됩니다.

## 핵심 교육 계약 대조

| 자산·상태 | source·artifact·실제 visible text에서 확인한 관계 | 판정 |
|---|---|---|
| VAE `1. 인코딩` | `x [B,1,28,28] → Encoder → μ/log σ²`, 두 출력 `[B,d_z]`, “잠재점 하나가 아님” | 보존 |
| VAE `2. 샘플링` | `μ`, `log σ²→σ`, `ε`가 각각 `[B,d_z]`; ε를 σ로 늘리고 μ만큼 옮겨 `z [B,d_z]`; μ·σ까지 gradient | 보존 |
| VAE `3. 디코딩` | `z [B,d_z] → Decoder → x̂ [B,1,28,28]` | 보존 |
| VAE `4. 학습 피드백` | reconstruction은 `Encoder + Decoder 갱신`, KL은 `Encoder만 갱신`; 점선 도착점도 문자열과 일치 | 보존 |
| GAN `생성자 경로` | `z→G→fake→frozen D→D(fake)`; D는 계산에 참여하고 gradient는 G만 갱신 | 보존 |
| GAN `판별자 채점` | real/fake가 공유 D에 들어가 `D(real)→1`, `D(fake)→0`; `D loss = real 항 + fake 항`; D-only feedback | 보존 |
| GAN `번갈아 학습 루프` | D-step의 G fixed·D trainable, G-step의 G trainable·D frozen, 한 step에서 한 네트워크만 갱신하며 반복 | 보존 |

## 보조 플롯 3개 감사

647px에서 모든 상태를 실제 전환했습니다. visible SVG 1개, overflow 0, 상태별 동일 body/stage 높이였습니다.

| 보조 자산 | 상태 | body / stage | 실제 글자 범위 | 정보 밀도 판단 |
|---|---:|---:|---:|---|
| `vae-reparam-states` | 2 | 614 / 451.1px | 12.72–15.89px | 타원·μ·σ 축과 이동 표본이 canvas를 사용하며 한 viewport 안에서 읽힘 |
| `gan-convergence-states` | 3 | 475 / 312.3px | 8.99–10.12px | 넓고 얕은 이중축 plot이며 분포·`D*`·경계·`D=0.5`가 동시에 노출됨 |
| `gan-mode-collapse-states` | 2 | 490 / 327px | 9.60–10.80px | 세 mode와 생성 표본이 가로 폭을 사용하고 외부 blank canvas가 없음 |

세 plot을 이번 compact 라운드에서 재배치하지 않은 판단은 타당합니다. VAE reparameterization artifact는 이 라운드 이전의 orange 정합 변경 때문에 작업트리상 이미 modified였지만 수정시각과 target diff를 대조하면 이번 저자가 재생성한 흔적은 없습니다. 나머지 두 plot도 이번 라운드 변경이 없습니다.

## 접힘 통독 검사

PASS. 이번 변경은 §9.2·§9.3 본문과 collapse를 바꾸지 않았습니다. 접기를 열지 않아도 VAE의 인코더→분포 파라미터→재매개변수화→디코더→두 손실 귀속, GAN의 G-step→D-step→교대 학습 논리를 주 흐름과 visual commentary에서 읽을 수 있습니다. 상태 버튼 라벨과 commentary의 `**[label]**`도 전부 일치합니다.

## 하류 인용 보존 확인

PASS. §9.6이 회수하는 VAE의 인코더·디코더·잠재분포·ELBO, GAN의 생성자·판별자 경쟁과 분포 맞추기 설명은 그대로입니다. §9.2의 reparameterization과 §9.3의 수식상 동시 최적화↔코드상 교대 업데이트 연결도 본문이 변경되지 않아 보존됐습니다. 사라진 본문 문장은 없습니다.

## 결함 10유형 재검사

1. **본문 주장이 그림에서 거짓 — 내용 재발 없음**: VAE shape·손실 귀속과 GAN 결합 loss·fixed 경로는 body와 그림이 일치합니다. 다만 “글자를 줄인 것이 아니다”라는 저자 보고는 실제 breakpoint 렌더와 일치하지 않습니다.
2. **목록 판본 어긋남 — 없음**: VAE 4상태, GAN 3상태의 수·순서·버튼·commentary가 같습니다.
3. **인용 문자열이 화면에 없음 — 없음**: shape, loss, trainable/frozen, real/fake 핵심 문자열이 각 visible variant에 존재합니다.
4. **결론 변수 미노출 — 없음**: 손실의 입력과 gradient 도착점, 고정/학습 모듈이 모두 화면에 있습니다.
5. **반응형 공백·잘림·내부 스크롤 — 새 회귀**: overflow·clipping은 없지만 560·721px에서 핵심 글자가 10px 미만으로 떨어져 판독 계약이 깨집니다.
6. **같은 의미의 색 충돌 — 재발 없음**: 입력/latent/module/output/loss와 trainable/frozen 문법이 두 target과 body 설명에서 일관됩니다.
7. **무출처 빈도·최상급 — 없음**: 이번 변경에 새 세계 빈도·성능 최상급 주장이 없습니다.
8. **근거 없는 순서 주장 — 없음**: VAE 상태 순서와 GAN 교대 순서는 실제 계산·업데이트 의존성으로 설명됩니다.
9. **자산 간 상호작용 — 가독성 회귀 공유**: 두 target의 semantic color는 충돌하지 않지만 공용 breakpoint CSS 때문에 같은 두 폭에서 동일한 글자 축소가 함께 발생합니다. target·보조 plot 5자산의 10쌍에서는 결론을 미리 노출하거나 의미색을 뒤집는 새 충돌은 없습니다.
10. **“반영됨” 보고 실재성 — 부분 불일치**: 높이·상태·overflow·hash·교육 관계 보고는 사실입니다. “글자를 줄인 것이 아니다”와 shared source 전체 결정성은 실제 렌더·재생성 결과와 다릅니다.

## 아쉬운 점

### [심각도: major] 두 breakpoint에서 화면이 1px 넓어질수록 결론 라벨이 더 작아집니다

- **위치**: `_v31.py`의 target 전용 `@media(min-width:560px) and (max-width:720px)` / `@media(min-width:721px)`와 VAE·GAN의 tablet/desktop SVG 전 상태
- **무엇이 아쉬운가**: 559→560px에서 visible variant가 360×650 mobile에서 720×360 tablet으로 바뀌며 실제 최소 글자가 15.80→9.35px로 줄고, 720→721px에서는 720×360 tablet에서 1040×420 desktop으로 바뀌며 12.24→9.79px로 줄어듭니다. 두 자산의 모든 상태에서 동일하게 재현됐습니다. 721px VAE 피드백과 GAN 교대 루프 screenshot에서도 shape, 손실 귀속, frozen/trainable 보조 라벨이 본문·버튼보다 현저히 작았습니다.
- **왜 문제인가**: 이 그림의 학습 목표는 상자 존재가 아니라 작은 shape와 갱신 귀속 문자열을 따라 “어느 손실이 어느 모듈을 바꾸는가”를 판단하는 것입니다. 초보 학습자가 viewport를 1px 넓혔을 뿐인데 그 판단 근거가 10px 미만으로 축소되면, 전체가 한 화면에 들어오는 대신 핵심 관계를 읽기 어려워집니다. 이는 단순 미관 문제가 아니라 “높이는 줄이되 글자 축소로 해결하지 않는다”는 사용자 계약을 직접 훼손합니다.

## 남은 관찰 (PASS 사유 아님)

- 647px 주 목표에서 min 10.92px, max 11.76px입니다. 관계는 실제 screenshot에서 읽혔고 455px body로 높이 목표도 달성했지만, 판독 여유가 큰 편은 아닙니다.
- 559→560px에서 body가 1,086→412px로 급변합니다. 모드가 의도대로 하나씩만 표시되고 overflow는 없지만 높이와 글자 크기 변화가 한 경계에 함께 몰립니다.
- common map과 modality는 현재 shared source 재생성본과 artifact가 공통 CSS 한 줄만 다릅니다. 현재 학습 화면의 표시 결과는 같지만, R4에서 회복한 DIRECT source→artifact 신뢰가 다시 5/5가 아닌 3/5가 됐습니다.
- target index의 `max_height_px:560`은 실제 647px body 455px의 초기 loading hint로 허용 가능한 범위입니다.
- **통합 전 결함**: 공식 레슨 앱은 frontend asset sync/build/서버 재기동 전의 구버전입니다. 따라서 이 보고서의 source/generated 판정과 별개로, 앱에서는 새 tablet 구조와 breakpoint 문제가 아직 같은 방식으로 노출된다고 볼 수 없습니다. 동기화 후 앱 iframe·페이지 overflow·auto-height 재검수가 남습니다.

## 자가신고 18건에 대한 판단

| # | 저자 주장 | 독립 판단 |
|---:|---|---|
| 1 | VAE 4상태·GAN 3상태에 720×360 tablet SVG 추가 | **사실** |
| 2 | 647px body 1,092→455px, stage 956.9→320.5px | **개선 후 수치 사실**. 기존 수치는 source의 mobile 비율과 저자 측정에 부합 |
| 3 | 글자를 줄인 것이 아니라 배치만 재구성 | **렌더 기준 불일치**. 560px 9.35px, 721px 9.79px |
| 4 | 360 mobile·560–720 tablet·721 이상 desktop | **사실** |
| 5 | VAE encode shape·분포 파라미터 보존 | **사실** |
| 6 | VAE reparameterization·μ/σ gradient 보존 | **사실** |
| 7 | VAE decode reconstruction shape 보존 | **사실** |
| 8 | VAE reconstruction/KL 갱신 귀속 보존 | **사실** |
| 9 | GAN fixed D 경유 G gradient 보존 | **사실** |
| 10 | GAN real+fake 결합 D loss·D-only 갱신 보존 | **사실** |
| 11 | GAN D-step/G-step 교대 보존 | **사실** |
| 12 | 모든 target 상태의 동일 viewBox와 높이 | **사실** |
| 13 | 49개 breakpoint 상태 조합 visible SVG 1·overflow 0·console error 0 | **사실**. asset error 0; extension warning은 별개 |
| 14 | 보조 plot 3개는 이미 compact해 미수정 | **이번 라운드 기준 사실이며 판단 타당** |
| 15 | target `max_height_px:560` 유지 | **사실** |
| 16 | `py_compile`·`mathcheck` PASS | **사실** |
| 17 | target 2개 결정론 hash·byte equality | **사실** |
| 18 | target만 재생성하고 다른 asset/index/body/frontend는 미변경 | **target 범위는 사실**. 다만 shared CSS 변경으로 common map·modality source→artifact equality는 깨짐; 공식 앱은 아직 미동기화 |

## 잘 된 점 (되돌리지 말 것)

- 647px에서 두 target을 body 455px·stage 320.5px로 줄이면서 상태별 높이를 완전히 같게 유지한 점.
- VAE tablet 4상태의 모든 tensor shape와 `μ/log σ²→σ/ε→z→Decoder→x̂` 관계.
- VAE feedback에서 KL은 Encoder만, reconstruction은 Encoder와 Decoder 모두에 도착하는 문자열·화살표의 이중 근거.
- GAN G-step에서 frozen D가 계산에 참여하되 기울기가 G만 갱신하는 관계.
- GAN D-step에서 real·fake 두 경로가 공유 D와 두 score를 거쳐 하나의 결합 D loss를 만드는 관계.
- GAN loop에서 D-step과 G-step의 trainable/frozen 역할, loss, gradient 도착을 두 행으로 직접 비교한 구성.
- 각 상태와 responsive variant의 고유 payload, 동일 viewBox, visible SVG 1개, overflow 0, ARIA·MathML·결정론 계약.
- VAE reparameterization·GAN convergence·mode collapse 보조 plot을 실제 정보 밀도로 감사하고 불필요하게 재배치하지 않은 판단.
- 기존 `modality-shapes`의 classless 표시, diffusion 학습 경로, 본문과 하류 보호 앵커를 되돌리지 않은 점.
