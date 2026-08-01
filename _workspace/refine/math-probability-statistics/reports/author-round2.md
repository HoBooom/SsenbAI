# 5장 확률과 통계 개선 저자 보고 — round 2

## 리더 정정

critic R1의 frontend mirror 연결 항목은 Phase 4 리더 소관입니다. 이번 author R2의 결함 및 수정 범위에서 제외했으며 frontend·concept는 수정하지 않았습니다.

## 실제 diff

### 본문이 호출하는 판단 장면 복원

- `random-variable-mapping-states`: 주사위 여섯 면 전체가 숫자 1~6에 대응하는 장면, 동전 H/T→1/0, cat/dog/bird→0/1/2를 각각 표시했습니다.
- `pmf-pdf-states`: 주사위 막대에 `높이=P(X=3)=0.167` 화살표를 넣고, PDF에는 `구간 넓이=0.683`과 `한 점의 높이는 확률이 아님` 경고를 넣었습니다.
- `variance-squared-deviations`: 데이터 `[2,4,6,8]`, 평균선 `μ=5`, 편차 `-3,-1,+1,+3`의 방향 화살표와 제곱편차 `[9,1,1,9]`, 분산 5를 한 화면에서 결속했습니다.
- `bayes-natural-frequency-states`: prior의 400/600 두 열, evidence의 300/60 강조와 제외 100/540(총 640) 흐림, posterior 83/17 재정규화 막대를 상태별로 복원했습니다.
- `bayes-four-boxes`: prior 0.40, likelihood 0.75, evidence 0.36, posterior 0.833의 네 상자와 `0.75×0.40÷0.36=0.833`을 표시했습니다.
- `mle-map-peak-states`: Posterior 상태에 원 likelihood와 MLE 0.700 비교선을 남겨 MAP 0.667 이동을 직접 비교할 수 있게 했습니다.
- `temperature-topk-topp-states`: 절단 상태에 top-k=3 경계와 top-p=0.9 경계, top-p 5개·누적 0.930을 동시에 표시했습니다.
- `cross-entropy-training-states`: 손실 곡선에 정답확률 0.40→0.92와 손실 0.916→0.083의 감소 화살표를 넣었습니다.

A 경로의 수학 선언도 identity placeholder에서 실제 fixture 검산으로 바꿨습니다. Bayes 자연빈도는 `300/(300+60)`, 네 상자는 `.40×.75/.36`을 JS와 독립 ref로 교차검산합니다.

### 높이와 상태 안정성

- 플롯형 9개 `max_height_px`를 520에서 920으로 올려 critic이 확인한 768px 하단 536~547px와 1280px standalone 836~867px을 모두 수용했습니다.
- matplotlib 상태별 tight bbox의 합집합을 계산해 한 자산의 모든 SVG에 동일 viewBox를 기록하도록 생성기를 수정했습니다.
- 검산 결과 플롯형 9개 모두 자산 안의 viewBox 고유값이 정확히 1개입니다. PMF·log-likelihood·softmax·cross-entropy의 캔버스 점프를 포함해 상태별 viewBox 차이를 제거했습니다.

## 보호 항목

- PASS §1·§4·§5와 개선된 §2·§3·§6 staging 본문은 수정하지 않았습니다.
- 이메일 Bayes `1000/400/600/300/60/83.3%`, 동전 `7/10·MLE .700·MAP .667`, sampling seed 7, temperature logits와 top-p 누적 0.930, softmax/cross-entropy fixture를 유지했습니다.
- 15개 index id·순서, 13개 상태 수, 레거시 frames와 `.v2-frames.py.bak`를 유지했습니다.

## 독립 검산

- `mathcheck.py`: 13/13 통과, exit 0.
- builder를 연속 두 번 실행한 13개 HTML SHA-256 diff 없음.
- 플롯형 9개에서 상태별 viewBox 고유값 1개 확인.
- critic이 지적한 핵심 문자열·변수 29개를 실제 HTML에서 대조해 누락 0개 확인.
- index JSON 파싱 및 플롯 9개 높이 920 확인.
- `git diff --check` 통과.
