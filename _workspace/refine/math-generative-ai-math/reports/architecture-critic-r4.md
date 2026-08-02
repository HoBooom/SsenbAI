# 9장 모델 구조 시각자료 개선 독립 검증 — Architecture Round 4

## 판정: PASS

R3의 유일한 major였던 공용 생성기와 `modality-shapes`의 결합 회귀가 해소됐습니다. 현재 source는 모바일 대체 SVG가 있는 구조 자산 4개에만 `desktop-viz` class를 붙이고, `modality-shapes`는 class 없는 단일 반응형 SVG로 생성합니다. 임시 출력 디렉터리에서 5개 DIRECT 자산을 다시 생성한 결과 5/5가 저장소 artifact와 byte-identical이었고, `modality-shapes`는 1080px 이하에서도 숨김 선택자에 걸리지 않습니다. 이번 변경이 만든 학습 파괴 결함은 없습니다.

## R3 결함 해소표

| R3 major | 직접 확인한 R4 상태 | 판정 |
|---|---|---|
| 공용 source로 `modality-shapes`를 재생성하면 1080px 이하에서 유일한 SVG가 숨음 | `write_direct()`는 `viz_id in mobile_ids`인 구조 자산 4개에만 `desktop-viz`를 붙입니다. `modality-shapes`의 현재·재생성 artifact는 SVG 1개, `desktop-viz` 0개, `mobile-viz` 0개, class 없음입니다. 공통 미디어쿼리는 classless SVG를 숨기지 않습니다. | **해소** |
| source와 저장소 artifact 불일치 | 임시 OUT에서 VAE·GAN·diffusion·common map·modality 5개를 재생성해 `cmp`한 결과 5/5 `cmp=0`이었습니다. 보고된 SHA-256 다섯 값도 모두 재현됐습니다. | **해소** |

## 직전 확정본 대비 diff 요약 (직접 확인한 것)

- R4의 기능 변경은 `_v31.py::write_direct()`의 class 부여 대상을 `mobile_ids`로 제한한 것과, 그 source로 `modality-shapes.html`을 재생성한 것입니다.
- `modality-shapes.html`의 실제 DOM은 SVG 1개, viewBox `0 0 720 300`, class 없음, 텍스트 노드 5개입니다. TEXT·IMAGE·AUDIO·VIDEO 네 카드의 라벨이 모두 존재합니다.
- CSS의 `@media(max-width:1080px){svg.desktop-viz{display:none}...}`는 유지됐지만 classless modality SVG에는 적용되지 않습니다. stage 가용 폭은 360/420/421/768/1080/1081px에서 각각 332/392/379/726/1038/1039px이고 가로 overflow를 만드는 고정 CSS 폭은 없습니다.
- 독립 재생성 SHA-256은 VAE `84e8e...cd9`, GAN `dc5356...f89`, diffusion `72f390...0ce`, common map `e4729c...405`, modality `b66b3b...bd1`로 저자 보고와 일치했습니다.
- `_v31.py`와 `modality-shapes.py`의 `py_compile`이 통과했고, 5개 DIRECT artifact의 `mathcheck`도 5/5 통과했습니다.
- R3에서 해소된 diffusion 모바일 계산 경로, 1080/1081 구조도 전환, VAE의 `주황 점/주황 타원` 설명은 R4 변경 범위에서 훼손되지 않았습니다.
- 브라우저 플러그인의 로컬 `file://` 보안 차단 때문에 저자의 Chrome 실측·클릭·스크린샷은 독립 재현하지 못했습니다. 반응형 판정은 실제 artifact DOM·CSS, viewBox, 폭 계산과 source 재생성을 근거로 했습니다.

## 접힘 통독 검사

PASS. R4는 본문이나 collapse를 변경하지 않았습니다. §9.4는 접기를 열지 않아도 forward 노이즈 추가, 시간 조건부 노이즈 예측, MSE 학습, sampler 반복, DDIM 토이의 한계를 주 흐름에서 읽을 수 있습니다. canonical과 staging의 collapse 1개가 같고, R3에서 확인한 §9.4 표준 분량 14.41분도 그대로입니다.

## 하류 인용 보존 확인

PASS. §9.4의 `t=200` 독립 해설, DDIM 화살표의 상태 간 순이동, 숨은 정답 fixture의 한계가 유지됩니다. §9.5의 정규화 score 화살표와 SDE/ODE score 계수·무작위항 차이, §9.6의 `흐립니다` 3회·`좋습니다` 2회 소표본 판독도 남아 있습니다. GAN `D=0.5`, VAE 재구성·KL 손실의 서로 다른 도착점 역시 R4 변경에서 되돌아가지 않았습니다.

## 결함 10유형 재검사

1. **본문 주장이 그림에서 거짓 — 재발 없음**: modality의 네 형식과 실제 SVG 카드가 일치하고, R3에서 고친 VAE 색·diffusion 경로도 보존됐습니다.
2. **목록 판본 어긋남 — 없음**: TEXT·IMAGE·AUDIO·VIDEO 네 항목과 데이터 shape가 source·artifact에서 같습니다.
3. **인용 문자열이 화면에 없음 — 재발 없음**: modality의 5개 `<text>`가 DOM에 존재하며 classless SVG가 전 폭에서 표시 대상입니다.
4. **결론 변수 미노출 — 없음**: 구조 자산의 입력·모듈·출력·손실/학습 신호 계약이 유지됩니다.
5. **반응형 공백·잘림·내부 스크롤 — R3 회귀 해소**: modality는 360·420·421·768·1080·1081px 모두 가용 폭에 맞는 단일 SVG이며 숨김 분기가 없습니다.
6. **같은 의미의 색 충돌 — 재발 없음**: VAE orange 설명과 자산, GAN·diffusion·공통 구조도의 역할 색이 유지됩니다.
7. **무출처 빈도·최상급 — 없음**: R4에서 새 빈도·성능·최상급 주장을 추가하지 않았습니다.
8. **근거 없는 순서 주장 — 없음**: 표시 순서는 실제 모델 계산·학습 의존성과 일치합니다.
9. **자산 간 상호작용 — R3 회귀 해소**: 공용 DIRECT source와 모바일 대체 SVG가 없는 modality의 조합이 더는 표시 계약을 깨지 않습니다. 5자산의 10쌍에서 공용 class/CSS 계약이 일관됩니다.
10. **“반영됨” 보고 실재성 — 핵심 주장 일치**: 분기, DOM 수, 결정론 hash, `py_compile`, `mathcheck`를 독립 실행해 확인했습니다. Chrome 실측만 독립 미확인입니다.

## 아쉬운 점

없음.

## 남은 관찰 (PASS 사유 아님)

- `modality-shapes`는 720×300의 기존 2×2 SVG를 360px 화면에서 약 332px로 축소하므로 내부 14px 라벨의 기하학적 환산 크기는 약 6.5px입니다. 이번 R4가 새로 만든 결함은 아니고 완전 비표시 회귀는 해소됐지만, 작은 화면에서의 판독 여유는 계속 관찰 대상입니다.
- 구조도 4개는 1080px에서 최대 520px 모바일 SVG, 1081px에서 약 1039px desktop SVG로 전환되어 경계에서 점유 폭과 세로 길이 변화가 큽니다. 양쪽의 핵심 글자·경로는 판독 가능하므로 FAIL 사유는 아닙니다.
- 저자의 360·420·421·768·1080·1081px Chrome 실측, 360px screenshot, console error 0건은 source/artifact와 양립하지만 이번 독립 검증에서는 브라우저 렌더 미확인입니다.
- 저자 보고가 다시 인용한 §9.4 예상 시간 `14.94분`이 있다면 표준식 직접값은 R3에서 확인한 `14.41분`입니다. 실제 값은 10–15분 예산 안이며 R4 기능 판정에는 영향이 없습니다.

## 자가신고 15건에 대한 판단

| # | 저자 주장 | 독립 판단 |
|---:|---|---|
| 1 | `desktop-viz` class를 모바일 대체가 있는 4개 자산에만 부여 | **사실** |
| 2 | `modality-shapes`를 수정 source로 재생성 | **사실** |
| 3 | modality는 일반 SVG 1, desktop 0, mobile 0 | **사실** |
| 4 | 360·420·421·768·1080·1081px에서 `display:block` | **DOM·CSS상 사실**. browser computed style는 독립 미확인 |
| 5 | 전 폭에서 텍스트 5개와 네 카드가 존재 | **사실** |
| 6 | 전 폭 가로 overflow 0 | **DOM·CSS와 폭 계산상 사실**. browser 계측은 독립 미확인 |
| 7 | 보고한 렌더 폭 332·392·379·726·1038·1039px | **CSS 계산과 일치** |
| 8 | 360 screenshot에서 네 카드 모두 보임 | **독립 미확인** |
| 9 | 1080 reload에서 class 없음·console error 0 | **class 없음은 사실**, reload·console은 독립 미확인 |
| 10 | `py_compile` PASS | **사실** |
| 11 | DIRECT `mathcheck` 5/5 PASS | **사실** |
| 12 | 5개 DIRECT source→artifact byte-identical | **사실** |
| 13 | 보고 SHA-256 5개 | **모두 일치** |
| 14 | 외부 `src`/`href`와 시간·난수 비결정성 없음 | **사실** |
| 15 | R3 해소 항목과 canonical/index/frontend/staging/notes를 변경하지 않음 | **R4 변경 표면과 일치** |

## 잘 된 점 (되돌리지 말 것)

- `desktop-viz` class를 대체 mobile SVG가 실제로 존재하는 DIRECT 자산에만 붙이는 source 계약.
- `modality-shapes`가 class 없는 단일 반응형 SVG로 재생성되고 source와 artifact가 byte-identical인 상태.
- 5개 DIRECT consumer 전체를 함께 재생성해 공용 source 변경의 파급 범위를 검증한 점.
- diffusion 모바일 학습도에서 $x_t$, 시간, 조건, 예측 $\hat\epsilon$, 두 MSE 입력, gradient를 모두 닫은 경로.
- 1080px 이하 mobile·1081px 이상 desktop 구조도 전환과 variant별 동일 viewBox.
- VAE의 `주황 점`·`주황 타원`, GAN real+fake 결합 손실, D/G trainable·frozen·gradient 구분.
- VAE 재구성/KL 손실의 서로 다른 도착점과 공통 구조 비교판의 입력→모듈→출력→학습/생성 흐름.
- §9.4의 14.41분 예산, 동일 collapse, `t=200`·DDIM 순이동·fixture 한계와 §9.5·§9.6 보호 앵커.
