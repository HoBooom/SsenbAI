# Chapter 9 VAE·GAN 구조도 경계 보완 — 독립 검수 라운드 2

## 판정: PASS

R1의 유일한 반려 원인이었던 반응형 경계의 글자 크기 급락은 해소됐습니다. 실제 Chrome에서 VAE 4상태와 GAN 3상태를 9개 폭으로 전수 측정한 63개 조합 모두에서 활성 SVG 1개, 가로 overflow 0, SVG 밖 text 0, 동일 폭 내 상태 전환 높이 차 0을 확인했습니다. 559→560px, 720→721px, 1080→1081px의 최소 렌더 text bbox는 모두 19→19px입니다.

| R1 지적 | R2 직접 측정 | 해소 여부 |
|---|---|---|
| 559→560px에서 15.8→9.35px 급락 | mobile→tablet, 19→19px | 해소 |
| 720→721px에서 12.24→9.79px 급락 | tablet 유지, 19→19px | 해소 |
| 새 desktop 경계가 또 급락할 가능성 | 1080→1081px, tablet→desktop, 19→19px | 해소 |

## 직전 확정본 대비 diff 요약 (직접 확인한 것)

- 변경 범위는 공용 생성기 `_v31.py`의 VAE·GAN 전용 반응형 분기와 두 생성 산출물입니다.
- VAE·GAN은 560–1080px에서 720×360 compact SVG를 최대 520px로 표시하고, 1081px부터 desktop SVG로 전환합니다.
- tablet의 최종 text는 22unit, desktop의 기존 9–12unit 보조 라벨은 17unit로 보정됐습니다.
- compact 도형의 문장은 역할, shape, loss 귀속, 갱신 대상으로 압축됐지만 교육 계약은 삭제되지 않았습니다.
- 임시 디렉터리에서 VAE·GAN·Diffusion을 다시 생성해 현 산출물과 `cmp`한 결과 모두 byte-identical이었습니다. VAE SHA-256은 `8f3d0f12...e43ea4`, GAN은 `ac5aa7bf...a58bb`로 저자 보고와 일치했습니다.
- `py_compile`, 대상 및 임시 재생성본 mathcheck 6/6, 대상 파일 `git diff --check`가 통과했습니다. 외부 `src`/`href`와 `Math.random`·시간 의존 호출은 없었습니다.

## 실제 렌더 전수 검사

두 자산의 모든 상태가 아래와 같은 결과를 냈습니다.

| viewport | 표시 mode | 최소 text bbox | body / stage(px) | 상태 수 | 표시·overflow·경계 밖 text |
|---:|---|---:|---:|---:|---|
| 360 | mobile | 12 | 747 / 609.44 | 7 | 1개 / 0 / 0 |
| 559 | mobile | 19 | 1086 / 951.47 | 7 | 1개 / 0 / 0 |
| 560 | tablet | 19 | 412 / 277 | 7 | 1개 / 0 / 0 |
| 647 | tablet | 19 | 413 / 278 | 7 | 1개 / 0 / 0 |
| 720 | tablet | 19 | 413 / 278 | 7 | 1개 / 0 / 0 |
| 721 | tablet | 19 | 413 / 278 | 7 | 1개 / 0 / 0 |
| 1080 | tablet | 19 | 413 / 278 | 7 | 1개 / 0 / 0 |
| 1081 | desktop | 19 | 532 / 397.61 | 7 | 1개 / 0 / 0 |
| 1200 | desktop | 19 | 532 / 397.61 | 7 | 1개 / 0 / 0 |

560px VAE 학습 피드백·GAN 교대 루프와 1081px GAN 판별 경로를 screenshot으로 육안 검사했습니다. 글자 중첩이나 잘림은 없었습니다.

## 공식 앱 확인 범위

frontend 동기화·Next build·3013 서버 재시작 뒤 공식 앱을 하드리로드했습니다.

- `/lessons/math.generative-ai-math/s/2`: 실제 iframe 폭 770px에서 VAE 4상태 모두 tablet SVG 1개, 최소 text bbox 약 19.2px, overflow 0, SVG 밖 text 0, body 약 412.05px, stage 약 277.60px로 동일했습니다.
- `/lessons/math.generative-ai-math/s/3`: 동일 조건에서 GAN 3상태 모두 같은 수치를 보였습니다.
- 두 페이지의 브라우저 error 로그는 0건이었습니다.

따라서 standalone 산출물뿐 아니라 공식 레슨 임베드에 반영된 상태까지 확인했습니다. 공식 앱에서는 실제 레슨 pane 폭의 7개 상태를 확인했으며, 9개 viewport 전수 검사는 standalone에서 수행했습니다.

## 접힘 통독 검사

R2는 본문·접기 구조를 변경하지 않았습니다. 접기를 열지 않아도 VAE의 인코딩→샘플링→디코딩→손실 귀속과 GAN의 G-step→D-step→교대 학습 관계가 본문과 항상 보이는 구조도 상태에서 완결됩니다. 수식 상세 접기에 의존해야만 기본 학습 목표에 도달하는 새 경로는 생기지 않았습니다.

## 하류 인용 보존 확인

- 9.2 본문의 `[1. 인코딩]`~`[4. 학습 피드백]` 설명과 구조도의 버튼·shape·갱신 대상이 대응합니다.
- `x/x̂ [B,1,28,28]`, `μ/log σ²/z [B,d_z]`, `μ·σ·ε→z`, `z→Decoder→x̂`가 보존됐습니다.
- KL loss는 Encoder만, 재구성 loss는 Encoder와 Decoder를 갱신한다는 본문과 점선 도착 관계가 일치합니다.
- 9.3의 G-step 고정 D 통과·G-only 갱신, D-step real+fake 결합 loss·D-only 갱신, D/G 교대 설명이 모두 보존됐습니다.
- 제거·압축된 보조 문장을 뒤 절이 고유 앵커로 호출하는 사례는 없습니다.

## 결함 10유형 재검사

1. **Body claims false in the figure:** 본문과 VAE/GAN 구조·shape·손실 귀속이 일치합니다.
2. **List-version mismatch:** 9.2의 4단계, 9.3의 3상태와 버튼 수가 일치합니다.
3. **Quoted string absent from screen:** 본문이 직접 부르는 단계명과 핵심 역할 문자열이 화면에 있습니다.
4. **Decision-driving variable not on screen:** μ, log σ², ε, z, real/fake, trainable/frozen, loss와 갱신 대상이 남아 있습니다.
5. **Responsive height/whitespace/clipping/internal scroll:** 63조합에서 clipping·overflow·내부 scroll·상태 높이 점프가 없습니다.
6. **Same string, different colors:** 두 구조도의 파랑 순전파·붉은 점선 피드백 의미가 일관됩니다.
7. **Unsourced frequency/superlative claims:** R2가 새 빈도·최상급 주장을 만들지 않았습니다.
8. **Order claimed where none exists:** VAE 단계와 GAN 교대 순서가 버튼·화살표·본문에서 함께 표현됩니다.
9. **Asset-pair interactions:** 변경 자산 2개와 직접 보호 자산 4개 총 6개, 15쌍을 대조했으며 새 용어·색·shape 충돌은 없습니다.
10. **Applied not actually applied:** 생성 산출물과 공식 앱 iframe에서 변경된 breakpoint와 글자 크기가 실제 적용됐습니다.

## 아쉬운 점

없음. 이번 변경이 새로 만든 학습 훼손 결함은 확인되지 않았습니다.

## 남은 관찰 (PASS 사유 아님)

- 559→560px에서는 세로형 mobile에서 compact tablet으로 바뀌므로 body 높이가 크게 줄고, 1080→1081px에서는 desktop으로 바뀌며 높이가 늘어납니다. 이는 상태 전환 중 높이 흔들림이 아니라 의도한 layout mode 전환이며 글자 크기 연속성과 clipping 조건을 만족합니다.
- Diffusion은 승인된 별도 계약인 560–720px tablet, 721px 이상 desktop을 유지합니다. 직접 렌더에서 활성 SVG 1개·overflow 0·SVG 밖 text 0·상태 높이 차 0을 확인했고, 임시 재생성본도 현 산출물과 byte-identical이었습니다.
- R1부터 관찰된 `generative-common-map`·`modality-shapes`의 공용 생성기 재생성본과 현 산출물 차이는 남아 있으나, R2가 만든 변화가 아니며 이번 VAE·GAN 경계 보완의 학습 결과를 훼손하지 않습니다.

## 자가신고 8건에 대한 판단

| 자가신고 | 판단 |
|---|---|
| 세 경계에서 19→19px | 실제 bbox 측정과 일치 |
| 9폭×7상태 63조합 위반 0 | 독립 전수 측정과 일치 |
| VAE 4상태 관계 보존 | 본문·SVG·상태 전환 대조로 확인 |
| GAN 3상태 관계 보존 | 본문·SVG·상태 전환 대조로 확인 |
| 보조 플롯 3개 미재생성 | 파일 mtime이 R2 저작 시각보다 이전이며 R2 변경 없음 확인 |
| Diffusion 별도 breakpoint 보존 | 소스 분기·실제 렌더·byte-identical 재생성으로 확인 |
| 대상 2개 결정론적 재생성 | SHA-256·cmp 결과와 일치 |
| mathcheck 2/2 및 외부 의존 0 | 독립 실행·정적 검색과 일치 |

## 잘 된 점 (되돌리지 말 것)

- 560–1080px compact 구간과 1081px desktop 경계를 분리하면서 세 경계의 실제 글자 bbox를 19px로 연속시킨 점.
- 647px 레슨 pane에서 7개 상태 모두 body 약 413px·stage 약 278px로 고정한 점.
- compact 문장을 줄이면서도 역할, tensor shape, loss 구성, 갱신 대상이라는 학습 판단 근거를 보존한 점.
- VAE의 두 손실 도착점과 GAN의 trainable/frozen 경로를 선·색·텍스트 세 방식으로 중복 부호화한 점.
- Diffusion의 승인된 별도 반응형 계약과 보조 플롯을 R2 변경 범위 밖으로 보호한 점.
