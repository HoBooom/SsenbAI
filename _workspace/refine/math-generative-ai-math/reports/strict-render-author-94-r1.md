# §9.4 strict render author report — Diffusion과 noise schedule

- 판정: **AUTHOR PASS**
- 범위: source/staging 시각자료 4개와 공용 생성기 `_v31.py`
- 정본 `concept.json`, frontend mirror, `index.json`, `notes.md`: 수정하지 않음
- 검수 방식: 로컬 HTTP의 실제 Chromium에서 360 / 772 / 1200 px, 모든 상태 버튼을 직접 선택한 뒤 full-page capture와 DOM 치수를 확인

## 변경 결과

| 시각자료 | 772 px 이전 body/stage | 772 px 이후 body/stage | 핵심 수정 |
|---|---:|---:|---|
| forward noising | 910 / 747 | 712 / 548 | 정사각 좌표계를 548 px stage로 제한하고 네 시점의 원본 비중을 note에 고정 |
| noise schedule | 554 / 390 | 509 / 346 | matplotlib 높이 3.70→3.15, 모바일 SVG 라벨 14 px, desktop stage 상한 적용 |
| denoiser train/sample | 1,257 / 1,116 | 454 / 313 | 721 px 이상에서 가로 실행 그래프 사용, 작은 shape 라벨 보강 |
| reverse denoise | 910 / 747 | 712 / 548 | 정사각 좌표계 상한 적용, DDIM 상태 이동·숨은 fixture 역할을 note에 명시 |

`body/stage`는 CSS 픽셀입니다. 기존 772 px 렌더와 같은 Chromium 측정 함수로 다시 잰 값입니다.

## 최종 반응형·상태 회귀

| 시각자료 | 상태 수 | bodyH @360 | bodyH @772 | bodyH @1200 |
|---|---:|---:|---:|---:|
| forward noising | 4 | 555 | 712 | 712 |
| noise schedule | 2 | 345 | 509 | 599 |
| denoiser train/sample | 2 | 854 | 454 | 539 |
| reverse denoise | 4 | 516 | 712 | 712 |

- 12개 상태 × 3개 폭 = 36개 조합에서 선택 상태와 `aria-pressed="true"`가 1:1로 일치했습니다.
- 36/36 조합에서 가로 overflow 0, 내부 스크롤러 0입니다.
- 실제 capture에서 360 px schedule의 `t=200`, `t=600` 주석과 축 라벨, 772 px denoiser의 입력→U-Net→예측→MSE→gradient 경로를 시각 확인했습니다.
- 360 px denoiser는 관계와 shape 글자를 보존하려고 세로 전용 SVG를 유지합니다. bodyH 854 px의 한 번 짧은 페이지 스크롤은 남지만, 내부 스크롤이나 가로 잘림은 없습니다.

## 보호 항목

- staging JSON은 작업 전 백업과 byte-identical입니다.
- section id/title, flow 31개, visual 4개, code 1개와 `static_output`을 그대로 보존했습니다.
- forward의 네 상태와 `sqrt(alpha_bar)` 값 `1.000→0.810→0.160→0.006`을 보존했습니다.
- schedule의 linear/cosine 및 `t=200/600` 값 `0.66/0.03`, `0.90/0.34`를 보존했습니다.
- train 경로 `x_t,t,condition → U-Net → epsilon-hat → MSE → gradient`와 sample 반복을 보존했습니다.
- reverse의 DDIM 상태 간 변위, 숨은 `x0` fixture의 검증 전용 역할, `t=200` 독립 해설을 보존했습니다.

## 기계 검증

- `tools/viz/mathcheck.py`: 대상 4/4 PASS (전체 동시 실행은 5/5 PASS)
- 동일 생성 함수를 연속 2회 실행한 SHA-256이 일치했습니다.
  - forward `30d62f9b…`
  - schedule `983c610d…`
  - denoiser `27332326…`
  - reverse `552750dc…`
- 전체 생성기 main은 실행하지 않고 네 target id만 선택 생성해 비대상 chapter asset을 재작성하지 않았습니다.

## 남은 약점

정사각 산점도는 360 px에서 데이터 영역을 더 키우면 축/본문을 밀어내므로 현재 약 307 px 그래픽을 유지했습니다. 수치 플롯의 핵심 비교는 읽히지만, 데스크톱처럼 넉넉한 여백은 기대할 수 없습니다. 학습 의미를 잃는 축약이나 숨김은 하지 않았습니다.
