# 2.4 `precision-loss-states` +1 직관 개선 — Round 2 독립 재검증

## 판정: PASS

Round 1의 단일 FAIL이 해소됐습니다. 현재 source index의 target title, HTML `<title>`·`<h1>`, staging caption이 모두 `같은 +1, 다른 float64 저장 결과`로 일치합니다. 이 source 세트를 브라우저의 iframe·figcaption DOM으로 실제 렌더했을 때도 iframe `title`과 가시 figcaption이 같은 문자열이었고, 첫 상태 버튼·본문 라벨·핵심 수치가 회귀하지 않았습니다. 학습을 실제로 방해하는 결함은 남지 않았습니다.

## 이전 지적 해소표

| Round 1 지적 | Round 2 직접 확인 | 판정 |
|---|---|---|
| 구 index title `부동소수점 눈금자 — 작은 수는 촘촘, 큰 수는 성김`이 실제 iframe 접근성 title·가시 figcaption에 남아 새 개선 목적과 충돌 | `_workspace/content/.../visualizations/index.json`의 target title은 `같은 +1, 다른 float64 저장 결과`입니다. HTML `<title>`·`<h1>`, staging caption도 동일하며, source-fed 브라우저 렌더의 iframe `title`·figcaption도 글자 그대로 같았습니다. | **해소** |

## 직전 확정본 대비 diff 요약 (직접 확인한 것)

- Round 1 보고서가 기록한 구 target title과 현재 index를 대조했습니다. 변경된 의미 필드는 target item의 `title` 하나입니다.
- target은 현재도 `items[6]`이며 `id=precision-loss-states`, `bound_section=floating-point-stability`, `type=interactive`, `asset=precision-loss-states.html`, `max_height_px=660`입니다.
- index는 전체 13개, `interactive` 11개·`plot` 1개·`frames` 1개이며 Round 1 불변식과 같습니다.
- HTML, generator, staging section은 Round 1 이후 수정 시각이 바뀌지 않았습니다. 저장 HTML SHA-256도 Round 1과 같은 `c1e58ebfc01eba8feeb6eab9b676a09931a629f32e5830887981f68b6409a990`입니다.
- HTML을 임시 디렉터리에서 대상 선택 생성으로 두 번 재생성했습니다. 두 산출물과 저장본 해시가 모두 위 값으로 일치했습니다.

## 실제 렌더 계약 확인

- `VisualizationFrame`이 소비하는 것과 같은 `item.title → iframe title + figcaption` 경로로 current source index와 HTML을 브라우저 렌더했습니다.
- 실제 DOM 값은 다음과 같습니다.
  - iframe `title`: `같은 +1, 다른 float64 저장 결과`
  - 가시 figcaption: `같은 +1, 다른 float64 저장 결과`
  - iframe 문서 `<title>`: `같은 +1, 다른 float64 저장 결과`
  - iframe 문서 `<h1>`: `같은 +1, 다른 float64 저장 결과`
  - staging visual caption: `같은 +1, 다른 float64 저장 결과`
- 상태 버튼은 `결과 비교`·`저장 이유`이고 staging `body_md`의 문단 라벨도 같은 순서·문면으로 2/2 일치합니다. 첫 렌더의 `aria-pressed`는 `결과 비교=true`, `저장 이유=false`였습니다.
- 첫 활성 상태에는 `3 + 1 → 4`와 `10¹⁶ + 1 → 10¹⁶`, 입력, `+1`, 정확한 결과 후보, float64 저장 결과가 모두 실제 렌더 텍스트로 존재했습니다. 둘째 상태는 computed `display:none`이라 ULP·LSB 답이 선노출되지 않았습니다.

## 접힘 통독 검사 (접힌 내용 없이 학습 목표에 도달하는가)

- 2.4에는 `collapse`가 없습니다.
- 유한한 float 눈금 → 같은 `+1`의 다른 저장 결과 → 흡수 → `=`와 `==` 구분 → `np.isclose` → log-sum-exp·mixed precision의 흐름은 Round 1과 동일합니다.
- 바로 앞 이산 표현 설명과 바로 뒤 `눈금 간격은 수가 커질수록 넓어져` 한 줄 정리가 남아, ULP·LSB를 보조 상태로 내린 뒤에도 원인 설명이 끊기지 않습니다.

## 하류 인용 보존 확인

- 2.5가 회수하는 `float로 정확히 표현되지 않는 값과 일부 연산 결과에는 반올림 오차가 생길 수 있음`은 2.4 주 흐름에 그대로 있습니다.
- 2.6이 회수하는 부동소수점 오차·condition number·수치 안정성 연결도 그대로입니다.
- Round 2는 index title만 바꿨으므로 본문 삭제나 새 하류 허위 인용은 없습니다.

## 결함 10유형 재검사

1. **본문 주장이 그림에서 거짓** — 없음. `3+1=4`, `10¹⁶+1` 저장 소실, ULP=2, 중간 동률, LSB 0 선택이 본문·화면·독립 계산과 같습니다.
2. **목록·판본 어긋남** — Round 1 결함 해소. index title·HTML title/h1·staging caption 및 버튼·문단 라벨이 일치합니다.
3. **본문 인용 문자열이 화면에 없음** — 없음. 두 상태 라벨, 정확한 후보, 저장 결과, ULP·LSB가 해당 활성 상태에 있습니다.
4. **결론을 가르는 변수 미노출** — 없음. 첫 상태의 동일 `+1` 비교와 둘째 상태의 ULP·두 후보·LSB가 보존됐습니다.
5. **좁은 폭 잘림** — 재발 없음. Round 1의 실제 360px 페이지 폭 조건에서 문서 높이 470.7px·가로 넘침 0·660px 프레임 안 잘림 0이었고 HTML 해시가 동일합니다.
6. **같은 문자열의 색 충돌** — 새 색 변경이 없고 단일 자산 안 충돌도 없습니다.
7. **무출처 빈도·최상급** — title 한 필드만 바뀌어 새 세계 빈도·최상급 단정이 없습니다.
8. **근거 없는 순서 주장** — 입력 → 연산 → 정확한 후보 → 저장 결과의 계산 순서가 그대로입니다.
9. **자산 간 상호작용** — 2.4 노출 자산 N=1이므로 쌍 검사 0회입니다.
10. **반영 주장과 실제 반영** — source, 생성물, staging, 브라우저 DOM에서 새 title을 각각 확인했습니다.

## 아쉬운 점

없습니다.

## 남은 관찰 (PASS 사유 아님)

- 실제 360px 학습 페이지에서 iframe 내부 보조 글자는 9~10px까지 작아지고 coral 대비도 낮다는 Round 1 관찰은 남습니다. 핵심 결과가 잉크색 등식과 상태 aria-label에 중복되고, 보조 문면도 판독 가능해 학습 방해 결함으로 올리지 않았습니다.
- `large_lost` claim의 `ref="1"`·`in_asset:false` 때문에 `mathcheck` 통과만으로 큰 수 저장 동일성을 독립 증명하지 못하는 기존 한계가 남습니다. 이번에도 `float(10**16)+1 == float(10**16)`, `np.spacing=2`, 다음 float의 LSB 1을 별도 계산해 실제 수학은 확인했습니다.
- source 승인 전 staging 경계라 프론트 미러는 아직 구 판본입니다. 이번 판정은 current source index+HTML+staging을 `VisualizationFrame` 소비 형태로 실제 렌더한 결과에 대한 것이며, 발행·동기화 완료 판정은 아닙니다.

## 자가신고 4건에 대한 판단

1. **공유 파일 한 줄 패치** — 타당합니다. Round 1 기록과 현재 파일 사이의 의미 변경은 target title 하나이며, 나머지 target 필드는 같습니다.
2. **변경 경로 `/items/6/title` 하나** — 타당합니다. current target의 배열 위치는 6이고 Round 1 기록의 구 값이 새 값으로 바뀌었습니다.
3. **인덱스 불변식** — 타당합니다. 13개 항목과 타입 분포 11/1/1, target 바인딩·타입·asset·sandbox를 직접 재계산했습니다.
4. **Round 1 통과 항목 무변경** — 타당합니다. HTML·generator·staging의 수정 시각과 HTML 해시가 그대로이며, mathcheck·선택 재생성·독립 수치 계산도 재통과했습니다.

## 잘 된 점 (되돌리지 말 것)

- index title·HTML `<title>`·`<h1>`·staging caption·실제 iframe title·figcaption을 하나의 문면으로 맞춘 Round 2 수정은 되돌리지 말아야 합니다.
- 첫 상태의 좌우 동일 배치와 `3 + 1 → 4` 대 `10¹⁶ + 1 → 10¹⁶` 대비는 되돌리지 말아야 합니다.
- 입력 → `+1` → 정확한 후보 → float64 저장 결과의 네 단계와 `변화가 보입니다`/`변화가 없습니다` 결론은 되돌리지 말아야 합니다.
- ULP=2·중간 후보·LSB 0 선택·십진수 짝홀 아님을 `[저장 이유]`로 내린 위계는 되돌리지 말아야 합니다.
- 첫 상태에서 둘째 상태를 `display:none`으로 숨긴 설계, 버튼 `aria-pressed`, 상태별 한국어 aria-label은 되돌리지 말아야 합니다.
- fixture와 수학 결과, 결정론적 생성 해시, absorption/파국적 상쇄 구분, gradient 보호 설명은 되돌리지 말아야 합니다.
