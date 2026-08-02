# 9장 모델 구조 시각자료 개선 독립 검증 — Architecture Round 3

## 판정: FAIL

R2의 major 3건은 모두 해소됐습니다. 모바일 diffusion 학습 그래프는 입력→U-Net→예측→MSE→gradient 경로가 닫혔고, 420/421px의 글자 축소도 사라졌으며, VAE 재매개변수화 해설의 색 이름도 orange 자산과 일치합니다. 그러나 공용 생성기 `_v31.py`의 새 반응형 CSS가 모바일 SVG가 없는 기존 `modality-shapes`에도 적용됩니다. 이 자산을 현재 source로 재생성하면 저장소 artifact와 달라지고, 1080px 이하에서 유일한 desktop SVG가 숨겨져 시각자료가 완전히 비게 됩니다. 공유 source→artifact 회귀는 기존 §9.6 학습자산을 다음 재생성에서 제거하므로 R3는 FAIL입니다.

## R2 결함 해소표

| R2 major | 직접 확인한 R3 상태 | 판정 |
|---|---|---|
| 모바일 diffusion 학습도의 입력·손실 흐름 단절 | `$x_t`, 시간 `t`, 텍스트 조건의 세 경로가 U-Net 경계에 도착합니다. U-Net 출력은 `예측 ε̂`에 연결되고, 상단 정답 `ε`과 예측 `ε̂`은 MSE로 들어가며 MSE의 accent 점선은 U-Net으로 돌아갑니다. source와 생성 HTML이 동일합니다. | **해소** |
| 420→421px에서 3~6px 축소 재발 | 구조도 4개는 1080px 이하에서 모바일 SVG를 사용하고 폭을 최대 520px로 제한합니다. 계산상 420px scale 1.089, 421px 1.053, 768·1080px 1.444이며, 1081px부터 desktop SVG가 scale 0.999로 표시됩니다. 이전의 축소 구간은 없습니다. | **해소** |
| VAE 재매개변수화 해설이 orange를 `파란`으로 지칭 | staging §9.2의 두 표현이 `주황 점`, `주황 타원`으로 바뀌었고 source/artifact의 `--viz-orange`와 일치합니다. 다른 설명·수식 순서는 보존됐습니다. | **해소** |

## 직전 확정본 대비 diff 요약 (직접 확인한 것)

- R3 변경은 공통 CSS의 구조 SVG 전환점 `420→1080`, 모바일 SVG `max-width:520px`, diffusion 모바일 학습 경로 보완, §9.2 색 이름 2곳입니다.
- 구조도 4개는 저자 보고 SHA와 정확히 일치했고 임시 OUT 재생성 결과 4/4 byte-identical이었습니다.
- R2에서 색을 바꾼 플롯 3개도 임시 OUT 재생성 결과 artifact와 byte-identical이었습니다.
- 동일 공용 source를 사용하는 `modality-shapes`는 임시 재생성 결과 artifact와 **불일치**했습니다. 현재 artifact는 class 없는 단일 SVG를 사용하지만, 재생성본은 그 SVG에 `desktop-viz`를 붙이고 모바일 SVG는 만들지 않습니다.
- 현재 CSS는 1080px 이하에서 `svg.desktop-viz{display:none}`와 `svg.mobile-viz{display:block}`을 적용합니다. 따라서 재생성된 `modality-shapes`는 1080px 이하에서 표시 가능한 SVG가 0개입니다.
- 구조도 11상태와 플롯 10상태, 총 21상태에서 버튼 `data-s`와 frame/state `data-s`는 전부 일치하고 초기 pressed/on은 자산마다 정확히 하나입니다. 구조도는 responsive variant별 동일 viewBox, 플롯은 자산별 단일 viewBox를 유지합니다.
- `py_compile` PASS, staging JSON `jq empty` PASS, 현재 artifact의 `mathcheck`는 구조·플롯·`modality-shapes` 포함 8/8 PASS였습니다. 그러나 `mathcheck`는 CSS로 모든 SVG가 숨는 상태를 검출하지 않습니다.
- 브라우저 플러그인의 로컬 `file://` 차단 때문에 R3 저자의 Chrome 실측은 독립 재현하지 못했습니다. 반응형 판정은 source/artifact CSS와 viewBox 계산, 임시 재생성본의 DOM 구조를 근거로 했습니다.

## 접힘 통독 검사

PASS. §9.4 collapse는 canonical과 staging에서 같은 1개이며 해시도 동일합니다. 접기를 열지 않아도 $x_t$ 생성, 시간 조건부 노이즈 예측, MSE 학습, sampler 반복, DDIM 토이 한계를 main flow에서 읽을 수 있습니다.

## 하류 인용 보존 확인

PASS. §9.4 `t=200`, DDIM 상태 간 순이동, 숨은 정답 fixture 한계, §9.5 정규화 화살표와 SDE/ODE 차이, §9.6 소표본 판독이 모두 유지됩니다. GAN real+fake 결합 손실, VAE 손실별 gradient 도착점, 공통 색 문법도 R3 변경에서 되돌아가지 않았습니다.

## 결함 10유형 재검사

1. **본문 주장이 그림에서 거짓 — R2 결함 해소, 새 회귀 있음**: VAE 색과 diffusion 경로는 맞습니다. 다만 재생성된 `modality-shapes`는 1080px 이하에서 본문이 호출하는 네 데이터 모양을 전혀 표시하지 않습니다.
2. **목록 판본 어긋남 — 없음**: 모델 4종, VAE·GAN·diffusion 상태와 shape 목록이 보존됐습니다.
3. **인용 문자열이 화면에 없음 — R2 결함 해소, 새 회귀 있음**: `주황 점/타원`은 화면과 맞습니다. 재생성된 `modality-shapes`의 전체 화면 문자열은 1080px 이하에서 CSS로 보이지 않습니다.
4. **결론 변수 미노출 — R2 결함 해소**: diffusion 모바일 학습도의 세 입력·예측·두 MSE 입력·gradient가 모두 연결됩니다.
5. **반응형 공백·잘림·내부 스크롤 — 새 회귀**: 구조도 4개는 420/421/768/1080/1081/1200에서 판독 가능한 scale입니다. 공유 source로 재생성한 `modality-shapes`는 1080px 이하에서 전체 visual이 숨습니다.
6. **같은 의미의 색 충돌 — R2 major 해소**: VAE body와 orange plot이 일치하고 R1의 주요 자산쌍 문법도 유지됩니다. VAE `ε`의 역할별 muted/paper 표시는 기존 관찰로 남지만 새 학습 파괴는 아닙니다.
7. **무출처 빈도·최상급 — 없음**: R3 변경 문장에 새 세계 빈도·최상급 주장이 없습니다.
8. **근거 없는 순서 주장 — 없음**: 표시 순서는 실제 계산 의존성과 일치합니다.
9. **자산 간 상호작용 — 새 회귀**: 신규 diffusion을 포함한 17자산 136쌍의 기존 색·shape 관계는 보존됐지만, 공용 direct 생성기와 모바일 미보유 `modality-shapes`의 조합이 반응형 표시 계약을 깨뜨립니다.
10. **“반영됨” 보고 실재성 — 불일치 있음**: R3 구조도 4개 hash·브라우저 대응 source·색 이름·diffusion 경로는 실제입니다. 그러나 공용 source 변경 후 결정론 검사를 4개 구조도에만 한 보고는 `modality-shapes`의 source→artifact 불일치와 1080px 이하 blank 회귀를 놓쳤습니다. §9.4의 `14.94분` 재인용도 표준식 직접값 `14.41분`과 다릅니다.

## 아쉬운 점

### [심각도: major] 공용 source로 `modality-shapes`를 재생성하면 1080px 이하에서 시각자료가 완전히 사라집니다

- **위치**: `_v31.py`의 공통 CSS·`write_direct()`·`mobile_ids`; `visualizations/src/modality-shapes.py`; `modality-shapes.html`
- **무엇이 아쉬운가**: `write_direct()`는 모든 DIRECT 자산의 SVG에 `desktop-viz` class를 붙입니다. 새 CSS는 1080px 이하에서 이 class를 숨깁니다. 그러나 `mobile_ids`에는 구조도 4개만 있고 `modality-shapes`는 없어 대체 `mobile-viz`가 생성되지 않습니다. 임시 OUT에서 실제 재생성했을 때 구조·플롯 7개는 artifact와 일치했지만 `modality-shapes`만 불일치했고, 재생성본에는 `desktop-viz` 한 개와 `mobile-viz` 0개가 있었습니다. 현재 저장소 artifact가 보이는 것은 아직 새 공용 source로 재생성되지 않았기 때문입니다.
- **왜 문제인가**: §9.6은 텍스트·이미지·음성·영상의 shape를 한 화면에서 비교해 “형식이 달라도 모두 $x\sim p(x)$의 표본”이라는 결론을 만듭니다. 정상적인 자산 재생성이나 이후 콘텐츠 빌드가 실행되면 1080px 이하 학습자는 이 비교 화면을 전혀 볼 수 없습니다. 재현 source와 배포 artifact가 다른 상태라 현재 화면 확인만으로 회귀를 막을 수도 없습니다.

## 남은 관찰 (PASS 사유 아님)

- 1080px에서 구조도 모바일 SVG는 520px 폭으로 제한됩니다. stage 가용 폭은 약 1038px이므로 좌우 빈 공간이 약 518px이고, common map SVG 높이는 약 1,271px입니다. 1081px에서는 desktop SVG가 약 1039×534px로 바뀝니다. 양쪽 모두 판독 가능하지만 경계에서 점유 폭·세로 길이 변화가 큽니다.
- 420→421px에서는 body padding 규칙이 바뀌어 모바일 SVG 폭이 392→379px로 13px 줄지만, scale은 1.089→1.053이라 핵심 글자 판독은 유지됩니다.
- R3 저자의 Chrome 420/421/768/1080/1081/1200 측정과 11상태 클릭 보고는 source와 양립하지만 이번 독립 검증에서는 브라우저 렌더 미확인입니다.
- 신규 diffusion index 미등록은 리더 병합 전 staging 계약이므로 FAIL 사유가 아닙니다.

## §9.4 분량 회귀 점검

- canonical: 31블록, main-flow 6,348자, visual 3개, 표준식 **13.58분**.
- R3 staging: 31블록, main-flow 6,246자, visual 4개, 표준식 **14.41분**.
- collapse 1개는 canonical과 동일 해시입니다. R2의 예산 복귀 상태가 보존됐습니다.

## 자가신고 16건에 대한 판단

| # | 저자 주장 | 독립 판단 |
|---:|---|---|
| 1 | diffusion 모바일 세 입력이 U-Net에 도착 | **사실** |
| 2 | U-Net→ε̂, ε·ε̂→MSE, MSE→U-Net 경로 완결 | **사실** |
| 3 | 1080px 이하 mobile, 1081px부터 desktop | **사실** |
| 4 | mobile SVG max-width 520px | **사실** |
| 5 | 420/421/768/1080/1081/1200에서 글자 축소 없음 | **source 계산상 사실**. browser 수치는 독립 미확인 |
| 6 | 421·1081px 11상태 직접 전환 | **정적 계약 확인, 실제 클릭은 독립 미확인** |
| 7 | VAE `주황 점/주황 타원` 반영 | **사실** |
| 8 | `py_compile` PASS | **사실** |
| 9 | staging §9.2·9.4 jq PASS | **사실** |
| 10 | mathcheck 5/5 PASS | **사실**. 독립 범위를 8개로 넓혀도 현재 artifact는 PASS |
| 11 | 구조도 4개 source→artifact byte-identical | **사실** |
| 12 | 보고 SHA 4개 | **모두 일치** |
| 13 | 상태 수와 tensor shape 보존 | **사실** |
| 14 | GAN·desktop diffusion·공통 색 문법 보존 | **사실** |
| 15 | §9.4 6,246자·31블록 보존 | **사실**. 다만 14.94분은 실제 14.41분 |
| 16 | canonical/index/frontend/notes 미수정 | **사실**. 그러나 공용 source의 미재생성 consumer 회귀는 별개로 남음 |

## 잘 된 점 (되돌리지 말 것)

- diffusion 모바일 학습도에서 $x_t$, 시간, 조건, 예측, 두 MSE 입력, gradient를 모두 닫은 경로.
- 420·421·768·1080에서 모바일 세로 SVG, 1081·1200에서 거의 1:1 desktop SVG를 사용해 R2의 판독 불가 축소를 제거한 점.
- VAE 재매개변수화 body의 `주황 점`, `주황 타원`과 orange artifact 정합.
- GAN real+fake 결합 손실과 D/G trainable·frozen·gradient 구분.
- VAE 재구성/KL 손실의 서로 다른 도착점, diffusion의 desktop 시간 조건 입력과 노이즈 예측 출력.
- 구조도 11상태와 플롯 10상태의 버튼↔frame 계약, variant별 동일 viewBox, 한국어 라벨·ARIA.
- §9.4 14.41분 예산, 동일 collapse, `t=200`·DDIM 순이동·fixture 한계와 §9.5·§9.6 보호 앵커.
