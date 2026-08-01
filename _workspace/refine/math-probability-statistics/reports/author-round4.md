# 5장 확률과 통계 개선 저자 보고 — round 4

## 실제 diff

posterior 막대의 flex 배분 방식만 수정했습니다.

R3의 `flex:5 1 0`과 `flex:1 1 0`은 비율 자체는 5:1이지만, 각 `.box`의 좌우 padding과 border가 먼저 고정 폭을 차지한 뒤 남은 공간만 5:1로 나눴습니다. 360px에서는 각 칸의 고정 폭이 작은 정상 칸에 특히 크게 작용해 실제 외곽 폭이 약 76:24가 됐습니다.

R4에서는 전역 `box-sizing:border-box`를 이용해 **외곽 폭 자체**를 고정했습니다.

- 스팸 막대: `flex:0 0 83.333333%`
- 정상 막대: `flex:0 0 16.666667%`
- 부모: `width:100%; gap:0; flex-wrap:nowrap`
- 두 막대: `min-width:0; padding:8px 2px`

border와 padding은 퍼센트 외곽 폭 안에 포함됩니다. 따라서 360px에서 posterior row가 294px이면 외곽 폭은 약 245px와 49px이며 합은 정확히 294px입니다. 비율은 `245/294=83.333…%`, `49/294=16.666…%`로 fixture `300:60=5:1`과 일치합니다.

## 보호 항목

- Bayes 네 항 700px, 자연빈도 600px 높이는 유지했습니다.
- `300/60`, `83%/17%`, `300/360=0.833`과 실제 수학 선언을 유지했습니다.
- R1~R3에서 해소한 본문·도형·높이·단일 viewBox·fixture·상태·index 계약은 수정하지 않았습니다.
- staging, concept, frontend, 타 장은 수정하지 않았습니다.

## 독립 검산

- 294px container 기준 외곽 폭 계산: 244.999999px + 49.000001px = 294px.
- 비율 계산: 0.83333333 / 0.16666667.
- border-box·고정 basis·gap 0·nowrap 선언이 생성 HTML에 존재함을 확인했습니다.
- builder 연속 2회 실행: 13개 HTML SHA-256 diff 없음.
- `mathcheck.py`: 13/13 통과, exit 0.
- `git diff --check` 통과.
