# 정보이론과 손실함수 수식·시각자료 저자 개선 R1

## 판정

- 대상: baseline FAIL이었던 §3, §4, §6만 수정했습니다. canonical `concept.json`, PASS §1·§2·§5, 타 절의 visual 항목은 수정하지 않았습니다.
- 저자 자체 점수: §3 **84 → 96**, §4 **86 → 95**, §6 **82 → 96**.
- 세 결함 모두 핵심 판단을 접기 밖에서 완결했습니다. 선택형 유도나 두 번째 예시를 추가하지 않아 collapse는 새로 만들지 않았습니다.

## §3 — 결합표에서 MI를 실제로 계산하도록 보완

- `p(x,y)`라는 이름만 제시하던 흐름에 `[[0.40,0.10],[0.10,0.40]]` 결합표를 추가했습니다.
- 행·열 합으로 `p(X)=[0.5,0.5]`, `p(Y)=[0.5,0.5]`를 얻고, 독립 가정에서는 네 칸이 모두 `0.25`가 된다는 계산을 주 흐름에 남겼습니다.
- 실제 결합표와 독립표를 MI 식에 넣어 `I(X;Y)=0.1927 nat`이고, 네 칸이 모두 `0.25`이면 0이라는 판정까지 닫았습니다.
- 새 자산 `mutual-information-joint-grid`는 `Joint table → Independent table → MI sum` 3상태입니다. 본문 상태 라벨, fixture, 화면 숫자가 일치합니다.

## §4 — log-sum-exp 양변의 같은 값을 직접 관찰

- `z=[2,1,0]`, `m=2`를 넣어 원래 식 `log(11.1073)=2.4076`과 안정화 식 `2+log(1.5032)=2.4076`을 모두 계산했습니다.
- 교차 엔트로피와의 연결을 `-z_y + log Σ exp(z_j)`로 명시해, LSE가 어느 항을 안전하게 계산하는지 본문에서 읽을 수 있게 했습니다.
- 새 자산 `log-sum-exp-equality-grid`는 `Original form`과 `Max-shift form` 2상태에서 같은 최종값 `2.4076`을 보여 줍니다.
- 기존 softmax fixture `[2.0,1.0,0.3,-1.0]`, 안정화 fixture `[1000,999,998]`, temperature 출력은 변경하지 않았습니다.

## §6 — contrastive 이름 전체를 지도 밖으로 보내던 오류 수정

- 거리·margin 기반 contrastive는 정보이론 지도 밖이지만, InfoNCE류는 유사도를 softmax 분포로 만들고 양성 쌍에 교차 엔트로피를 적용하므로 CE 갈래임을 도입·지도 해설·새 손실 체크리스트·오해 교정에 일관되게 반영했습니다.
- `loss-family-pipeline`의 desktop/mobile 모두 바꿨습니다. 지도 밖은 `MSE · ranking · distance/margin`, CE 갈래는 `분류 · LLM · InfoNCE`로 표시합니다.
- 이름이 아니라 실제 계산식으로 첫 갈림길을 판정하도록 질문을 바꿨습니다.

## 보호 항목과 정합성

- 세 section의 `id`, `title`, `binds_cells`는 유지했습니다.
- code와 `static_output`의 정규화 SHA는 originals와 절별로 동일합니다.
  - §3 `ce0076c0…`
  - §4 `e512e51f…`
  - §6 `11a764f2…`
- visual 참조 15개 = index 15개 = 실제 HTML 15개이며 중복 ID와 누락 asset이 없습니다. 기존 13개에 교육적 공백을 메우는 MI 3상태, LSE 2상태만 추가했습니다.

## 검증 증거

- JSON 파싱: 변경 section 3개와 visual index 모두 `jq empty` 통과.
- `mathcheck.py`: 정보이론 장 HTML **15/15 통과**.
- 변경 자산 재생성 결정론:
  - `mutual-information-joint-grid.html` `fdb50cd4…`
  - `log-sum-exp-equality-grid.html` `dab008af…`
  - `loss-family-pipeline.html` `5b1d5a58…`
  - 같은 source 명령을 다시 실행한 뒤 SHA가 모두 동일했습니다.
- 실제 렌더:
  - 360px breakpoint에서 브라우저 내부 유효 폭 276~288px까지 좁혀 세 자산의 모든 6상태를 확인했습니다.
  - MI와 LSE는 `scrollWidth == clientWidth`, 상태 버튼의 `aria-pressed` 전환, 고정 stage geometry를 확인했습니다.
  - pipeline은 첫 검사에서 두 갈림길 설명이 좁게 잘리는 문제를 발견해 모바일 두 칸을 세로 1열로 바꾸고 `overflow-wrap`을 추가했습니다. 재검사에서 수평 overflow 0, corrected InfoNCE/거리·margin 라벨 노출을 확인했습니다.
  - pipeline desktop에서도 세 계약 박스의 우측 경계가 stage 안에 있고 mobile 대체 지도가 숨겨지는 것을 확인했습니다.

## 남은 비차단 관찰

- §4는 code 2개와 visual 3개가 되어 15분 상단을 넘을 수 있습니다. 다만 새 LSE 자산은 기존 공식의 계산 공백을 메우는 2상태 짧은 관찰이며, 핵심을 접기 안으로 숨기지 않는 편이 현재 학습 목표에는 낫습니다.
- 새 MI·LSE 자산 내부 텍스트는 시각자료 표준에 맞춰 영문·숫자로 두고, 한국어 본문이 상태 라벨을 그대로 인용해 해설합니다.
