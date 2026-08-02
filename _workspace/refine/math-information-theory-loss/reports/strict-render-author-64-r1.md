# §6.4 strict render author report — R1

## 판정

**PASS (소스·산출물 기준).** 두 번째 시각자료 `softmax-stability-states`를 숫자 블록과 연산 흐름이 먼저 보이는 구조로 다시 만들었고, 360/772/1200px 실제 브라우저 렌더에서 세 상태 모두 가로 잘림과 내부 스크롤이 없었습니다.

## 변경 내용

- desktop: 입력 로짓 3칸 → 연산 → 결과 3칸 → 실패/안전 결론의 수직 흐름으로 재구성했습니다.
- 360px: 760px SVG를 축소하지 않고 별도 모바일 계산판을 표시합니다. 결정 숫자는 19~20px, 연산과 결과는 독립 카드로 읽힙니다.
- `그대로 exp`는 `inf / inf → nan`, `최댓값 빼기`는 `[0,-1,-2] → [1.000,0.368,0.135] → 합 1.503`, `결과는 동일`은 `÷ 1.503 → [0.665,0.245,0.090]`을 화면에 직접 표시합니다.
- 생성기는 대상 ID만 재생성할 수 있게 해 비대상 자산을 건드리지 않도록 했습니다.
- staging 본문은 바뀐 화면의 숫자 블록·실패 배너를 따라 읽도록 `body.flow[14].body_md`만 조정했습니다.

## 전후 치수·가독성

| 항목 | 이전 | 이후 |
|---|---:|---:|
| desktop SVG viewBox | 760×430 | 760×430 |
| 360px 표현 | 전체 SVG 약 0.45배 축소; 주요 18~25px 글자가 약 8~11px로 축소 | 모바일 카드 분기; 결정 숫자 19~20px |
| 화면 구조 | 한 줄 식 중심 | 입력·연산·결과·판정 카드 |

## 실제 렌더 증거

정적 소스 산출물을 HTTP로 제공하고 Chrome에서 버튼을 실제 클릭해 임의 상태 점프를 확인했습니다.

| 폭 | 상태 | stage 높이(px) | body 높이(px) | 가로 넘침 | 내부 스크롤 |
|---:|---|---:|---:|---|---|
| 360 | overflow / shifted / same-result | 294 / 341 / 326 | 445 / 492 / 476 | 없음 | 없음 |
| 772 | 세 상태 | 429 | 586 | 없음 | 없음 |
| 1200 | 세 상태 | 448 | 606 | 없음 | 없음 |

- 각 버튼 locator count는 1이었고, 클릭 후 `aria-pressed`와 표시 상태가 일치했습니다.
- 스크린샷: `/private/tmp/ssenbai-strict-render-final-20260802/softmax-{360,772,1200}-{overflow,shifted,same-result}.png`

## 보호 항목·회귀

- fixture `[1000,999,998]`, shifted `[0,-1,-2]`, exp `[1.000,0.368,0.135]`, 합 `1.503`, softmax `[0.665,0.245,0.090]`을 유지했습니다.
- 기존 3상태, 제목·캡션·시각자료 ID와 수학적 결론을 유지했습니다.
- canonical `concept.json`, `index.json`, frontend mirror, `notes.md`, 코드 셀과 static output은 수정하지 않았습니다.
- baseline JSON과 비교한 staging 차이는 `body.flow[14].body_md` 한 곳뿐입니다.
- `tools/viz/.venv/bin/python tools/viz/mathcheck.py .../softmax-stability-states.html`: **1/1 통과**.
- 대상 재생성 전후 SHA-256이 `533e4891...b45a7b7`로 동일했습니다.
- 정보이론 시각자료 디렉터리의 비대상 HTML 체크섬 diff는 0건입니다.

## 자가 점검 한계

- 이 라운드는 지시된 소스·산출물 범위만 검증했습니다. frontend mirror 동기화 전 공식 앱은 오래된 HTML을 표시하므로 앱 iframe 높이 재검증은 독립 검수 라운드로 넘깁니다. 위 body 높이는 동기화 뒤 iframe resize가 수용해야 할 기준값입니다.
- 콘솔 버퍼에는 브라우저 확장 경고와 앞선 공식 앱 점검 때 Playwright가 iframe에 주입한 속성으로 인한 hydration 경고가 남았지만, 정적 산출물 자체의 실행 오류는 관찰되지 않았습니다.
