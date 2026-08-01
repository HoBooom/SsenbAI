# §1 `sets-and-data` 개선 자기보고 — R2

## 이전 지적 해소 표

| R1 검증의 아쉬운 점 | 원인 | R2 반영 | 재검증 |
|---|---|---|---|
| [치명] 본문이 요구하는 120·96/24·34와 실제 배치 화면의 데이터 판본이 다름 | `visualizations/index.json`의 동일 ID가 신규 HTML이 아니라 구판 `frames`를 가리킴 | id=`data-as-sets` 항목 하나만 `type:"interactive"`, `asset:"data-as-sets.html"`로 국소 교체 | index JSON 재읽기 결과 동일 ID가 신규 HTML을 가리킴. HTML fixture는 120개, train 96, test 24, selected 34이며 조건 소속 불일치 0개 |
| [중대] 제안 높이 620px가 772px Chrome 문서 높이 643px보다 작아 하단을 자름 | `max_height_px`가 최대치가 아니라 고정 iframe 높이인데 실측보다 23px 작게 제안함 | `max_height_px:660`으로 등록 | 검증자의 실제 Chrome 전 상태 실측은 260px 폭 417~435px, 360px 폭 411px, 772px 폭 643px. 등록 높이 660px는 최대 실측보다 17px 커서 좁은/넓은 폭 모두 하단을 자르지 않음 |

## 잘 된 점 보호

R1 검증의 `잘 된 점(되돌리지 말 것)`은 전부 유지했습니다. staging 원고에는 이번 라운드 수정이 없습니다.

- AI의 실제 데이터 결정으로 여는 도입과 다음 절 질문으로 닫는 기승전결 유지
- 집합·원소·소속 정의와 명단 비유의 1:1 대응 유지
- `∈`, `⊆`, 무순서·무중복, 수학 집합과 저장 구조 차이 유지
- 합집합/교집합의 두 분할 판단과 누수의 평가 불신 인과 유지
- formula 핵심 수식·vars와 code/static output 유지
- 다음 절 숫자 그릇 및 6절 후보 집합 $D$ 앵커 유지
- seed-7 좌표·train/test 소속·조건 선택 fixture 유지

## 실제 diff

### `visualizations/index.json`

- id=`data-as-sets`인 첫 항목 하나만 수정했습니다.
- `type:"frames"` 및 그 항목의 `frames` 객체를 제거했습니다.
- `type:"interactive"`, `asset:"data-as-sets.html"`, sandbox, `design_tokens:"inherit"`를 추가했습니다.
- 다른 항목의 키·순서·포매팅은 `git diff`에 나타나지 않습니다.

수정 전후 불변식·통제된 변화:

| 검사 | 수정 전 | 수정 후 | 판정 |
|---|---:|---:|---|
| 전체 item 수 | 13 | 13 | 불변 |
| ID 고유성 | 13/13 | 13/13 | 불변 |
| animation | 1 | 1 | 불변 |
| frames | 10 | 9 | 동일 ID 1건의 의도된 이관 |
| interactive | 2 | 3 | 동일 ID 1건의 의도된 이관 |

즉 type 분포의 변화는 `data-as-sets` 한 건이 frames에서 interactive로 이동한 `frames -1 / interactive +1`뿐입니다.

### `data-as-sets.html`

- R1 화면과 좌표·상태·문면은 유지했습니다.
- 화면 렌더가 사용하는 `train_flags`와 `selected_flags`를 `viz-math.fixture`에 두어, 수학 검증과 화면 소속의 입력을 하나로 만들었습니다.
- 기존 합계 기반 claims를 실제 원소 소속 기반 4 claims로 바꿨습니다.
  - train 플래그 합 = 96
  - train 플래그의 여집합 수 = test 24
  - 각 원소의 train 플래그와 그 여집합이 동시에 참인 수 = overlap 0
  - 선택 플래그 합 = 34
- 원본 좌표에서 조건 `x+0.5y>1.1`을 다시 계산한 결과와 `selected_flags`의 원소별 불일치는 0개입니다.

### staging JSON

- `_workspace/refine/math-data-representation/sections/01-sets-and-data.json`은 수정하지 않았습니다. R1에서 통과한 교육 흐름과 보호 앵커를 그대로 유지했습니다.

## 높이 결정 근거

- R1 검증자가 실제 Chrome에서 세 상태를 모두 측정한 최대 문서 높이는 772px 폭에서 643px입니다.
- 좁은 폭은 260px에서 417~435px, 360px에서 411px로 모두 643px보다 작습니다.
- `VisualizationFrame`이 선언값을 고정 height로 쓰므로, 전체 측정 최댓값 643px보다 큰 660px를 선택했습니다.
- 여유는 17px이며, 하단 수치 카드와 상태 해설이 잘리지 않습니다. R1의 620px 제안은 폐기했습니다.

## 재검증

- index JSON parse: PASS
- staging JSON parse: PASS
- index item 수 13 및 ID 고유성: PASS
- index 동일 ID 연결: `type=interactive`, `asset=data-as-sets.html`, `max_height_px=660`: PASS
- `/opt/homebrew/anaconda3/bin/python3 tools/viz/mathcheck.py .../data-as-sets.html`: `1/1 통과`
- HTML 실제 소속 검산: `n=120`, `train=96`, `test=24`, `selected=34`, `condition_membership_mismatches=0`: PASS
- `git diff --check`: PASS
- 금지된 연속 입력·랜덤·날짜 API: 0개 유지
- `concept.json`, `notes.md`, 다른 절·자산: 수정하지 않음

## 결함 10유형 R2 점검

1. 본문 주장 120·96/24·34가 실제 연결된 HTML fixture와 같습니다.
2. 본문·visual 해설·index 연결·HTML의 상태와 수치 판본이 일치합니다.
3. 세 상태 라벨, 조건, 34가 실제 DOM에 있습니다.
4. 선택을 가르는 조건과 결과 수가 함께 노출됩니다.
5. Chrome 실측 최대 643px에 대해 고정 높이 660px를 등록했습니다.
6. 색 의미는 R1 통과 상태를 유지했습니다.
7. 원고를 수정하지 않아 무출처 빈도·최상급 0건을 유지했습니다.
8. 원고를 수정하지 않아 순서 없는 집합에 순서를 부여하지 않습니다.
9. 이 절의 배치 자산은 1개이고 formula·code의 판본과 같습니다.
10. index 재읽기, HTML fixture 검산, mathcheck, 실제 git diff로 반영을 확인했습니다.

## 자가신고 — 남은 약점

- R2에서는 검증 보고서의 실제 Chrome 측정값을 근거로 높이를 결정했으며, 수정 후 별도의 새 Chrome 세션에서 660px iframe 스크린샷을 다시 찍지는 않았습니다. 다만 자산 자체 높이는 바뀌지 않았고 등록 높이만 620 제안에서 실측 최대보다 큰 660으로 변경했습니다.
- 좁은 폭에서는 고정 iframe 660px가 실제 문서보다 높아 아래 여백이 생길 수 있습니다. 현재 렌더러 계약이 고정 높이를 사용하므로, 하단 잘림을 막는 쪽을 우선한 결과입니다.
- 레거시 webp와 Python 소스는 검수 이력 보존 규칙에 따라 삭제하지 않았습니다. index에서 참조가 해제되어 학습자 화면에는 노출되지 않습니다.
