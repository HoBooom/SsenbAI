# 9장 모델 구조 시각자료 개선 독립 검증 — Architecture Round 1

## 판정: FAIL

구조도 자체의 개념 방향은 좋아졌고 VAE 손실별 갱신 대상, GAN의 trainable/frozen 구분, diffusion의 노이즈 예측 출력, 네 생성 계열의 학습/생성 대비는 대체로 정확합니다. 그러나 사용자가 명시한 360px에서 네 구조도 내부 글자가 실제 4~6px로 축소되어 shape·모듈·학습 신호를 읽을 수 없고, diffusion 학습도의 시간 입력 경로와 GAN D-step의 양쪽 판별 손실 경로가 본문 설명을 화면에서 완결하지 못합니다. 공통 색 문법도 기존 플롯 및 구조도 사이에서 충돌합니다. 이 결함들은 이번 개선의 핵심 목표인 “실제 모델 구조를 눈으로 읽기”를 직접 훼손하므로 R1은 FAIL입니다.

### 직전 검증(`critic-r2.md`) 보호 항목 회귀 확인

| 보호 항목 | 직접 확인 결과 | 상태 |
|---|---|---|
| 잠재공간↔데이터공간의 같은 표본 추적 | 이번 변경 대상이 아니며 canonical·산출물 모두 유지됨 | 보존 |
| GAN 3상태가 서로 다른 시각 페이로드를 가짐 | 생성자 경로·판별자 채점·교대 루프는 여전히 서로 다르고 trainable/frozen 표시는 강화됨 | 보존, 단 D-step 신호 경로는 아래 결함 |
| GAN 수렴 플롯의 독립 `D*` 축·판별 경계 | 기존 플롯과 본문은 변경되지 않음 | 보존 |
| 역확산 화살표의 DDIM 변위·이상적 예측기 한계 | 기존 reverse 자산과 보호 해설은 staging에 그대로 남음 | 보존 |
| §9.4 `t=200`, §9.5 정규화·SDE/ODE, §9.6 소표본 판독 | 네 앵커 모두 main flow에 그대로 존재함 | 보존 |
| `lang=ko`, 한국어 ARIA, 상태별 동일 viewBox | 변경 4자산 모두 `lang=ko`; 상태 그룹은 한국어; 자산별 viewBox 단일값 | 보존 |

## 직전 확정본 대비 diff 요약 (직접 확인한 것)

- 대조군은 canonical `concept.json`의 §9.2·9.3·9.4·9.6이고, 개선본은 `sections/02,03,04,06-*.json`입니다. 전량 block diff에서 §9.2·9.3·9.6은 기존 visual 블록의 `body_md`만 교체됐고, §9.4는 `diffusion-denoiser-train-sample` visual 블록 1개가 추가됐습니다. 나머지 text·formula·collapse·code·`static_output`, section id/title/citations는 동일합니다.
- 블록 수는 §9.2 `29→29`, §9.3 `29→29`, §9.4 `31→32`, §9.6 `28→28`입니다.
- `vae-pipeline-states`는 3→4상태, `generative-common-map`은 1→2상태이고, `gan-two-player-states`는 3상태 유지, 신규 diffusion 자산은 2상태입니다.
- HEAD 대비 변경 자산은 `_v31.py`, VAE/GAN/common HTML 3개와 신규 diffusion HTML·wrapper입니다. canonical `concept.json`, `index.json`, `notes.md`는 수정되지 않았습니다.
- 상태 해설 라벨은 버튼과 전부 verbatim 일치했습니다: VAE 4/4, GAN 3/3, diffusion 2/2, 공통 비교판 2/2.
- `jq empty`는 staging 4/4 PASS, `mathcheck.py`는 자산 4/4 PASS였습니다.
- `_v31.py`를 임시 출력 디렉터리에서 직접 실행한 결과 4개 HTML 모두 저장소 산출물과 byte-identical이었습니다. SHA-256도 저자 보고의 네 값과 정확히 일치했습니다.
- 실제 Chrome에서 변경 4자산 11상태를 360·768·1200px로 총 33회 렌더했습니다. 모든 버튼 상태에서 console/page error 0, 문서 수평 overflow 0, 자산별 상태 높이 변화 0이었습니다. 이 브라우저 검증은 self-contained HTML 단독 렌더이며 레슨의 실제 `VisualizationFrame` iframe auto-height까지 통합 측정한 것은 아닙니다.

## 접힘 통독 검사 (접힌 내용 없이 학습 목표 도달 여부)

PASS. §9.2·9.3·9.6에는 접기가 없고, §9.4의 유일한 접기는 forward 식 제곱근의 분산 유도입니다. 접기를 닫아도 $x_t$ 생성, 노이즈 예측기 출력 $\hat\epsilon$, MSE 학습, sampler의 $x_t\to x_{t-1}$ 반복, 기존 DDIM 토이 시연의 한계까지 main flow에서 이해할 수 있습니다. 신규 구조도 역시 접기 안의 계산을 전제로 하지 않습니다.

분량은 이번 변경으로 main-flow `body_md+explanation_md`가 §9.2 `+196자`, §9.3 `+59자`, §9.4 `+522자와 visual +1`, §9.6 `+138자` 늘었습니다. 현재 표준 산식으로 §9.4는 약 17.95분이며, 아래 `남은 관찰`에 기록합니다.

## 하류 인용 보존 확인

PASS. 교체된 문장은 네 visual의 옛 상태 해설뿐이며, 뒤 절이 직접 호출하는 VAE의 분포 출력·재매개변수화, GAN의 교대 최적화, diffusion의 $x_t,t\mapsto\epsilon$ 예측, reverse sampler와 score 연결은 인접 main prose와 새 visual 해설에 모두 남아 있습니다. §9.6의 기존 회수 문단과 마무리도 삭제되지 않았고, 접힌 문장만 전제로 한 고아 인용은 없습니다.

## 결함 10유형 재검사

1. **본문 주장이 그림에서 거짓 — 재발**: diffusion 해설은 U-Net이 $x_t,t,$ 조건을 입력받는다고 하나 학습 상태의 `시간 t` 화살표는 forward 혼합에서 끝납니다. GAN 해설은 real/fake 두 출력으로 D를 학습한다고 하나 D-step의 붉은 피드백은 `D(fake)` 쪽만 그려집니다.
2. **목록 판본 어긋남 — 없음**: 모델 4종, VAE 손실 2종, GAN step 2종, diffusion 학습/샘플링 2종의 수·극성·순서는 body와 화면이 같습니다.
3. **인용 문자열이 화면에 없음 — 없음**: 상태 라벨 11/11, shape 배지, trainable/frozen, $\hat\epsilon$, sampler, 손실 문자열은 source·render에 존재합니다.
4. **결론 변수 미노출 — 재발**: diffusion의 시간 $t$는 화면에 존재하지만 U-Net으로 들어가는 데이터 흐름이 보이지 않아 “시간 조건부 예측기”라는 결론을 화살표만으로 판정할 수 없습니다.
5. **반응형 공백·잘림·내부 스크롤 — 재발**: overflow·clipping·layout jump는 없었지만, 360px에서 SVG scale이 `0.3173`으로 줄며 VAE/GAN/diffusion의 최소 글자 높이는 4~5px, 중앙값은 6px, 공통 비교판은 최소·중앙값 모두 5px였습니다. 글자가 사실상 판독 불가여서 responsive gate를 통과하지 못합니다.
6. **같은 의미의 색 충돌 — 재발**: 새 VAE 구조도의 $\mu,z$는 orange인데 기존 `vae-reparam-states`의 같은 잠재분포·$z$는 primary이고 $\mu$는 accent입니다. 신규 공통 비교판은 실제 데이터 $x$, $x_0$, prompt까지 모두 orange 입력 칸에 넣어 BRIEF의 입력/데이터=`paper·ink`, 잠재/중간표현=`orange` 구분을 무너뜨립니다.
7. **무출처 빈도·최상급 — 이번 변경에서 없음**: 교체·추가된 visual 해설에는 새 세계 빈도·최상급 주장이 없습니다.
8. **근거 없는 순서 주장 — 없음**: VAE의 4단계, GAN의 D/G 교대, diffusion의 학습/샘플링 경계는 계산 의존성이 있고 화면 화살표와 본문이 순서를 설명합니다.
9. **자산 간 상호작용 — 재발**: 제안 자산을 포함한 챕터 17자산의 136쌍을 상태 답 노출·shape·색 문법 관점에서 정적 대조했습니다. VAE 구조도↔reparameterization 플롯, diffusion 구조도↔forward/reverse 플롯, 공통 비교판↔세 구조도에서 동일 개념의 색 채널이 달라집니다. 기존 플롯이 새 구조도의 다음 상태 답을 미리 보여 주는 문제는 확인되지 않았습니다.
10. **“반영됨” 보고 실재성 — 부분 불일치**: 파일 수·상태 수·JSON·mathcheck·SHA·viewBox·비결정성 0건은 사실입니다. 그러나 “SVG 자체 overflow와 상태별 높이 변화는 없다”는 좁은 주장은 맞아도, 이를 포함한 모바일 위험은 실제 360px에서 핵심 텍스트 4~6px로 확인돼 학습 가능한 반응형 상태가 아닙니다. GAN·diffusion의 구조 완결성 주장도 아래 결함 때문에 부분적입니다.

## 아쉬운 점

### [심각도: major] 360px에서 구조를 읽게 하는 내부 정보가 4~6px로 축소됩니다

- **위치**: `vae-pipeline-states`, `gan-two-player-states`, `diffusion-denoiser-train-sample`, `generative-common-map`; `_v31.py:35-48, 427-432`
- **무엇이 아쉬운가**: 네 자산은 1040px 폭의 단일 SVG를 `width:100%`로 비례 축소합니다. Chrome 360px 실측에서 SVG 폭은 330px, scale은 0.3173이었고 내부 `<text>`의 최소/중앙 높이가 각각 VAE `4~5/6px`, GAN `4~5/6px`, diffusion `4/6px`, 공통판 `5/5px`였습니다. 11상태 모두 overflow와 clipping은 없었지만 shape·모듈·학습 신호 글자가 육안으로 읽히지 않았습니다.
- **왜 문제인가**: 이 자료의 학습 목표는 상자 모양을 보는 것이 아니라 `[B,C,H,W]`, trainable/frozen, 손실 도착점, 반복 여부를 읽고 구조를 판정하는 것입니다. 핵심 정보가 판독되지 않으면 초급 학습자는 그림을 관찰해 결론을 만들 수 없고, 아래 본문을 믿는 것만 남습니다.

### [심각도: major] diffusion 학습 상태에서 시간 $t$가 U-Net의 입력 경로로 이어지지 않습니다

- **위치**: `diffusion-denoiser-train-sample` 학습 상태; `_v31.py:495-502`; §9.4 staging visual block
- **무엇이 아쉬운가**: 본문은 U-Net이 `$x_t$, $t$, 선택적 텍스트 조건`을 받는다고 명시하고 U-Net 상자 안에도 `$\epsilon_\theta(x_t,t,조건)$`가 적혀 있습니다. 그러나 화면의 `시간 t [B]`에서 나온 실선 화살표는 `forward 혼합`으로만 들어가고, U-Net으로 향하는 입력 화살표는 `$x_t$`와 텍스트 조건 두 개뿐입니다. 같은 자산의 샘플링 상태에서는 `t + 텍스트 조건`이 U-Net으로 연결되어 두 상태의 데이터 흐름도 서로 다릅니다.
- **왜 문제인가**: 학습자는 시간 $t$가 노이즈를 만드는 데만 쓰이고 denoiser에는 전달되지 않는다고 읽을 수 있습니다. 그러면 “노이즈 수준마다 다른 예측 문제를 하나의 시간 조건부 모델이 푼다”는 diffusion의 핵심 구조와 학습/샘플링의 같은 모델 공유를 놓칩니다.

### [심각도: major] GAN D-step의 real/fake 두 손실 경로 중 한쪽만 학습 신호로 보입니다

- **위치**: `gan-two-player-states`의 `판별자 채점`; `_v31.py:479-487`; §9.3 staging visual block
- **무엇이 아쉬운가**: 진짜와 가짜 두 순전파와 `D(real)→1`, `D(fake)→0` 출력은 보이지만, 붉은 점선 피드백은 `D(fake)` 출력에서 D로 돌아가는 한 경로만 있습니다. `D(real)`에서는 손실 또는 D로 돌아가는 피드백이 없고, 별도의 두 항 결합 손실도 화면에 없습니다. 해설은 real/fake가 모두 D에 들어가 두 출력을 낸 뒤 D가 학습된다고 말합니다.
- **왜 문제인가**: 초급 학습자는 D-step이 가짜를 0으로 만드는 항만으로 D를 갱신하고 진짜를 1로 만드는 항은 평가용이라고 오해할 수 있습니다. 이는 GAN 목적함수의 두 기대값이 함께 판별자를 학습시킨다는 바로 다음 수식과 충돌합니다.

### [심각도: major] 공통 색 문법이 구조도끼리와 기존 수학 플롯 사이에서 같은 개념을 다르게 부호화합니다

- **위치**: `generative-common-map`의 출발 입력 열 `_v31.py:511-533`; `vae-pipeline-states`↔`vae-reparam-states`; `diffusion-denoiser-train-sample`↔forward/reverse diffusion 플롯
- **무엇이 아쉬운가**: BRIEF는 입력/데이터=`paper·ink`, 학습 모듈=`primary`, 잠재·중간표현=`orange`, 출력·판단=`accent`를 공통 문법으로 고정했습니다. 개별 VAE 구조도에서는 입력 $x$가 paper·ink이고 $\mu,z$가 orange이지만, 공통 비교판은 VAE의 실제 데이터 $x$, diffusion의 $x_0$, autoregressive prompt까지 출발 입력 전체를 orange로 칠합니다. 기존 reparameterization 플롯에서는 같은 $\mu,z$가 각각 accent·primary이고, 기존 diffusion 플롯의 $x_t$ 점도 primary입니다.
- **왜 문제인가**: 비교판은 여러 모델을 같은 시각 문법으로 압축해 읽게 하는 자료입니다. 같은 색이 한 화면에서는 실제 데이터, 다른 화면에서는 잠재·중간표현을 뜻하면 학습자는 색으로 입력·중간값·결과를 추적할 수 없습니다. 특히 좁은 화면에서 글자가 읽히지 않을 때 이 충돌이 구조 오독을 더 크게 만듭니다.

## 남은 관찰 (PASS 사유 아님)

- §9.4는 이번 변경으로 visual 1개와 main-flow 522자가 늘어 현재 표준 산식 약 17.95분입니다. 새 자산은 학습/샘플링 경계를 보여 주므로 장식이라고 단정할 수 없지만, 10~15분 예산을 넘어선 분량 증가를 저자 보고가 다루지 않았습니다.
- 768px에서는 내부 글자 중앙값이 약 14px였지만 일부는 8~10px였고, 공통 비교판은 중앙값 10px였습니다. 데스크톱 1200px에서는 구조 판독이 가능했습니다.
- VAE 학습 피드백 상태의 재구성·KL 점선은 각각 Decoder+Encoder, Encoder에 실제로 도착해 이번 핵심 요청을 충족합니다. 다만 재구성 손실과 $x,\hat x$의 검은 비교 연결은 화살표 방향만 보면 손실→$\hat x$로 보이고 원본 $x$ 연결은 없어서, 본문 판독에 일부 의존합니다.
- 공통 비교판의 Flow-based 모델 제외는 이 장 본문 범위와 일치하고, 네 계열 비교의 큰 수준에서 명백한 사실 오류는 확인되지 않았습니다. Autoregressive 라벨이 모델 칸 밖으로 나가지만 다음 열과 겹치거나 잘리지는 않았습니다.
- 신규 diffusion index 미등록은 리더 병합 전 staging 계약이므로 FAIL 사유로 잡지 않았습니다. 제안 JSON은 기존 schema와 bound section·asset·CSP가 일치합니다.
- 브라우저 확인은 변경된 self-contained HTML을 `file://`로 직접 연 결과입니다. 실제 레슨 iframe의 outer height≈body scrollHeight와 페이지 전체 overflow는 통합 환경에서 재측정하지 않았습니다.

## 자가신고 22건에 대한 판단

| # | 저자 주장 | 독립 판단 |
|---:|---|---|
| 1 | VAE 3→4상태, shape와 재구성/KL gradient 도착점 표시 | **대체로 사실**. 상태·shape·도착점은 맞음. 좁은 화면 판독 실패와 검은 loss 비교 연결의 불완전성은 미신고. |
| 2 | GAN 3상태, shape·trainable/frozen·gradient 분리 | **부분 사실**. 상태·shape·G-step은 맞으나 D-step은 fake 쪽 피드백만 보임. |
| 3 | diffusion 신규 2상태가 학습과 샘플링을 비교 | **부분 사실**. $\hat\epsilon$ 출력과 학습/샘플링 경계는 맞으나 학습 상태의 $t\to$U-Net 입력 경로가 없음. |
| 4 | 공통판 1→2상태, 네 계열 비교, Flow 제외 | **사실**. 큰 수준의 네 행 내용도 본문 범위와 맞음. 색 문법과 360px 판독은 실패. |
| 5 | §9.2 해설을 4상태·shape·gradient에 맞춤 | **사실**. 버튼 라벨 4/4 verbatim 일치. |
| 6 | §9.3 해설을 기존 3라벨과 shape/status에 맞춤 | **부분 사실**. 라벨·shape/status는 맞지만 D-step 양쪽 학습 신호의 화면 근거는 불완전. |
| 7 | §9.4 reverse 앞에 신규 visual 1개 추가, 기존 블록 보존 | **사실**. block diff에서 추가 1개 외 기존 내용은 동일. |
| 8 | §9.6 해설을 네 모델·두 상태에 맞춤 | **사실**. 상태 문단 2개와 버튼 라벨이 일치. |
| 9 | 신규 diffusion index item 제안 | **정합**. 아직 미등록인 것은 staging 계약이며 제안 JSON의 ID·section·asset·sandbox는 유효. |
| 10 | HTML 4개, 신규 source wrapper 1개 | **사실**. git diff/status와 일치. |
| 11 | 상태 수 VAE4/GAN3/diffusion2/common2 | **사실**. DOM 버튼·SVG 상태 수와 일치. |
| 12 | staging JSON 4/4 PASS | **사실**. `jq empty` 직접 PASS. |
| 13 | mathcheck 4/4 PASS | **사실**. 직접 재실행 PASS. 단 내장 claim은 주로 state count라 구조 의미까지 증명하지는 않음. |
| 14 | 동일 생성 SHA 4/4 | **사실**. 임시 OUT 재생성 4/4 byte-identical, 보고 hash 정확 일치. |
| 15 | 외부 URL·난수/날짜 비결정성 0건 | **사실**. 변경 4 HTML/source에서 외부 URL·`Math.random`·날짜 기반 상태 없음. |
| 16 | 자산별 viewBox 단일값 | **사실**. VAE/GAN/diffusion 1040×420, common 1040×535로 상태 간 동일. |
| 17 | canonical concept/index/frontend/notes 미수정 | **사실**. 현재 변경 목록에서 해당 canonical 네 표면은 깨끗함. |
| 18 | section id/title·기존 viz id·fixture·플롯/백업 보존 | **사실**. staging diff와 source diff에서 확인. |
| 19 | 다른 작업자의 변경을 되돌리지 않음 | **확인 가능한 범위에서 사실**. 변경 목록은 스코프 파일과 보고/brief에 한정되고 삭제·복구 흔적 없음. |
| 20 | 신규 diffusion은 의도적으로 index 미등록 | **사실**. canonical index에 없고 제안 블록만 보고에 존재. 이것 자체는 FAIL 아님. |
| 21 | 구현별 차원을 고려해 일반 shape, VAE는 MNIST형 | **사실**. 공통 비교는 `[B,C,H,W]`·`[B,d_z]`, VAE 상세는 `[B,1,28,28]`. |
| 22 | 모바일 세부 글자가 작을 수 있고 overflow/height 변화는 없음 | **위험을 과소평가**. overflow·height 불변은 사실이나 360px 실측 4~6px로 “작을 수 있음”이 아니라 핵심 정보 판독 실패임. |

## 잘 된 점 (되돌리지 말 것)

- VAE를 인코딩→재매개변수화 샘플링→디코딩→학습 피드백의 4상태로 분리하고, 입력·잠재·복원 shape을 함께 보여 준 구조.
- VAE 재구성 손실의 점선이 Decoder와 Encoder에, KL 손실의 점선이 Encoder에 도착하도록 구분한 핵심 관계.
- GAN G-step에서 frozen D를 통과한 기울기가 G에 도착하고, D-step/G-step마다 실선·옅은 점선 테두리로 trainable/frozen을 구분한 구조.
- diffusion에서 denoiser 출력이 깨끗한 이미지가 아니라 입력과 같은 shape의 **예측 노이즈 $\hat\epsilon$** 임을 화면·MathML note·본문 세 곳에 일치시킨 점.
- diffusion 학습(MSE와 backward)과 샘플링(고정된 U-Net, sampler, 반복)을 서로 직접 왕복 가능한 두 상태로 분리한 점.
- 공통 비교판이 VAE·GAN·Diffusion·Autoregressive를 학습 구조와 생성 구조로 나눠, 한 번 forward와 반복 생성의 차이를 한 축에서 비교하게 한 점.
- 상태 해설의 버튼 라벨 verbatim 일치, 11상태 동일 viewBox, 한국어 `lang`·ARIA·영문 보존 `data-en`, MathML note, 결정론·source→artifact byte 재현성.
- 이전 라운드의 잠재 표본 추적, GAN 수렴 축·경계, DDIM 변위·fixture 한계, §9.4/9.5/9.6 보호 문장을 되돌리지 않은 점.
