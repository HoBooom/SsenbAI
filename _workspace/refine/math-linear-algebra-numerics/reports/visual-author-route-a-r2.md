# 챕터 2 Route-A 시각자료 개선 — 저자 보고 Round 2

## 범위와 보호 항목

- 독립 검증 Round 1의 미해소 4건만 수정했습니다.
- Round 1에서 해소 판정을 받은 rank의 동일 `(x,y)`·다른 `z` 3D 기하, 행렬곱 행×열 교차, broadcasting 방향·칸별 산식, CPU/GPU 공통 그림·공통 시간 조각, precision의 촘촘/성긴 눈금과 중간 후보 경로는 바꾸지 않았습니다.
- section id·title, `AB=[[19,22],[43,50]]`, broadcasting fixture와 결과, `1e16+1===1e16`, 모든 code와 `static_output`은 보존했습니다. 단 2.4의 code `explanation_md`는 동일 실행 결과를 잘못 분류하던 설명만 바로잡았습니다.

## Round 1 지적 해소

### 1. 동률 반올림의 판정 변수를 화면에 추가

- `10¹⁶`, `10¹⁶+2`가 십진수로 둘 다 짝수라는 혼동을 제거했습니다.
- 화면과 staging 해설 모두 ties-to-even의 짝홀은 **십진수 마지막 숫자가 아니라 float64 저장 가수의 마지막 비트(LSB)**라고 명시합니다.
- 가운데 후보 아래에 `LSB 0 선택`, 양옆 후보에 `LSB 1`을 표시해 두 저장 후보를 실제로 구별합니다.
- 고정 HTML note에도 같은 판정 문장을 옮겨 좁은 화면에서 SVG 내부 라벨을 읽지 못해도 결론 변수를 잃지 않게 했습니다.

### 2. 작은 가수 흡수와 파국적 상쇄 분리

- `(1e16+1)-1e16=0`은 `+1`이 덧셈 순간 사라지는 **작은 가수 흡수(absorption)**의 사례라고 고쳤습니다.
- 파국적 상쇄는 가까운 두 근사값을 빼면서 상대오차가 커지는 별도 현상이라고 분리했습니다.
- 각각 경계할 연산을 `큰 수+작은 수`와 `비슷한 두 근사값의 뺄셈`으로 대조했습니다.

### 3. loss scaling의 보호 대상 수정

- 보호 대상을 작은 loss scalar가 아니라 역전파의 작은 **gradient**로 명시했습니다.
- loss에 scale을 곱하면 gradient도 커지고, 가중치에 적용하기 전에 다시 나눈다는 인과를 추가했습니다.
- 작은 gradient underflow가 가중치 갱신을 멈추게 한다는 진단 지점을 노출했습니다.

### 4. 212px 폭에서 한정 문면 보호

- route-A 공통 `.note`를 데스크톱 15px, 420px 이하 14px의 HTML 문면으로 고정했습니다. 이 문면은 SVG와 함께 축소되지 않습니다.
- broadcasting note에는 `실제 메모리 복사가 아닌 가상 확장`, precision note에는 `ULP=2·LSB 0`, CPU/GPU note에는 `같은 시간 조각·CPU도 병렬·GPU도 여러 차례/reduction/메모리 비용`을 직접 넣었습니다.
- rank의 readout/story도 15px, 모바일 14px로 높였습니다.
- 행렬곱의 고정 note는 이미 `각 결과 칸은 자기 행과 열만 읽는다`를 HTML 15/14px로 제공하므로 유지했습니다.

## 생성·검증 증거

- 생성기: `backend/.venv/bin/python .../src/ch2-v3-diagrams.py`
- 두 번 연속 재생성 후 5개 HTML SHA-256이 모두 동일했습니다.
  - matmul `c2fc092c13f8bf46f54b63d8f63d6058225b23a402357e2b434534c82ae6d952`
  - rank `5b77f19e20fedc24149ebdc7eac75b7467c22f12d6978702be4474b0f8c052a7`
  - broadcasting `71a7945d93802a9c6d727bd632b2b1aaa8f4cdd7c091b3562c1142c0a0a66968`
  - precision `d6c5be47230dd968340452cc737480d0893326c02577482b4f0507705c1e1166`
  - CPU/GPU `698939678f0a1c6bd9032a60d765de00891329cc07d71ae0907e9ea950570fec`
- `mathcheck.py`: 5/5 PASS.
- staging 04 JSON 파싱: PASS.
- 2D 상태별 viewBox: 자산 안에서 각각 동일.
  - matmul `0 0 560 400`
  - broadcasting·CPU/GPU `0 0 560 360`
  - precision `0 0 560 350`
- 외부 네트워크·무작위 상태 로직은 없습니다. rank는 Plotly/Kaleido 고정 카메라 PNG 세 상태를 HTML에 자체 포함합니다.

## 미확인·검증 요청

- Round 2 저장 HTML의 장시간 브라우저 전 상태 재검증은 리더 요청에 따라 생략했습니다. Round 1에서 12개 상태 렌더와 rank 원본 PNG를 확인한 기하 구조는 유지됐습니다.
- 212px에서 SVG 내부의 모든 보조 글자가 커진 것은 아닙니다. 대신 오개념을 막는 필수 한정 문면을 축소되지 않는 HTML note/readout/story로 이중화했습니다. 독립 검증자는 실제 212px pane에서 이 HTML 문면이 14px로 유지되고, 전체 높이가 600px 안인지 확인해야 합니다.
- source→frontend mirror·backend reseed·실제 학습 URL 콘솔 검증은 장 전체 PASS 후 리더 통합 단계 소관입니다.

## 자가신고

- rank 첫 상태의 고정 readout에는 `투영 거리=0`이 계속 보입니다. 복원 불가 결론은 선노출하지 않지만 발견성은 줄 수 있습니다. Round 1에서 비차단 관찰로 판정돼 유지했습니다.
- precision의 LSB 라벨은 저장 형식의 판정 변수만 보여 주며, IEEE 754 비트 배열 전체를 가르치지는 않습니다. 이 절의 목표는 동률 결과를 검산하는 데 필요한 최소 정보까지입니다.
