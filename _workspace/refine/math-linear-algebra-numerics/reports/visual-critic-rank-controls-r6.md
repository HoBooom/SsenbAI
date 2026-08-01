# 챕터 2 2.4 숨김·`rank-collapse-states` 동일 SVG 회전 제어 — Round 6 독립 검증

- 개선본: `_workspace/refine/math-linear-algebra-numerics/sections/04-floating-point-stability.json`, 현재 `visualizations/src/rank-collapse-states.py`, 생성 `rank-collapse-states.html`
- 직전 확정본: 현재 `_workspace/content/math/linear-algebra-numerics/concept.json`의 `floating-point-stability`, Round 5 PASS 보고와 현재 `visualizations/index.json`·`notes.md`
- 저자 자기 보고: `visual-author-rank-controls-r6.md`
- 판정 기준: `BRIEF.md` 마지막 「2026-07-31 사용자 재결정 — 2.4 숨김·동일 장면 회전·통합 제어」
- 직접 확인: 블록 단위 JSON diff, source/HTML 정독, 독립 재생성 byte exact, `mathcheck`, 실제 Chrome 760px·360px 렌더, play/pause/resume/reset/state-change/20.5초 자동 종료

## 판정: FAIL

`rank-collapse-states`는 재생 순간에도 정지 화면과 같은 SVG·축·격자·범위를 유지하고, 단일 `▶/Ⅱ`·`↻` 제어와 20초 유한 회전 계약을 실제 렌더에서 모두 지켰습니다. 그러나 2.4는 visual을 숨기면서 정확한 후보가 두 float64 눈금의 한가운데 놓인 뒤 **왜 $10^{16}$ 쪽이 선택되는지**를 가르는 동률 결정 규칙을 주 흐름에서 잃었고, 뒤 코드 해설은 사라진 `눈금자 그림`을 계속 호출합니다. 시각자료 없이 원인을 완결한다는 이번 라운드의 핵심 계약과 배치 해제 시 화면 인용 제거 계약을 충족하지 못합니다.

## 이전 지적·사용자 재결정 해소 확인

| 확인 항목 | 직접 확인 결과 | 판정 |
|---|---|---|
| 2.4 visual 배치 해제, 자산·index 보존 | staging의 `precision-loss-states` 참조 0건·visual 0개. workspace HTML 11,356 bytes와 index 항목이 존재하고, 해당 index 항목은 frontend 미러와 JSON exact입니다. | 배치/보존 자체는 해소 |
| 2.4가 visual 없이 `3+1→4`, `$10^{16}+1→10^{16}$`, ULP=2 원인을 완결 | 두 결과와 ULP=2·중간 위치는 text에 있으나, 중간값에서 어느 이웃을 택하는지를 가르는 규칙은 staging 전체에서 0건입니다. | 미해소 |
| 배치 해제 뒤 화면 인용 제거 | 후속 code `explanation_md`에 `눈금자 그림` 1건이 남았습니다. | 미해소 |
| 재생 순간 별도 이미지·축·투영 교체 제거 | 실제 DOM은 전 구간 SVG 1개·`viewBox="0 0 560 340"`·자식 31개·`img` 0개를 유지했습니다. | 해소 |
| 별도 재생/정지 버튼을 단일 toggle+reset으로 통합 | 우상단 가시 제어는 `▶/Ⅱ` 한 버튼과 `↻` 한 버튼, 정확히 2개였습니다. | 해소 |
| 8초 회전을 20초 유한 한 바퀴로 변경 | `ROTATION_MS=20000`; 실제 20.5초 뒤 최초 좌표·`▶`·`aria-pressed=false`·정지 상태로 exact 복귀했습니다. | 해소 |

## 직전 확정본 대비 diff 요약 (직접 확인한 것)

- canonical 2.4와 staging은 모두 23블록입니다. 기계적 diff는 `flow[6]` 한 블록뿐입니다: `visual(viz=precision-loss-states, caption, body_md)`이 `text(body_md)`로 교체됐습니다. `flow[6]`을 제외한 섹션 객체는 byte-normalized JSON exact입니다.
- 교체 text는 `3 + 1`의 저장 결과 4, `$10^{16}+1$`의 저장 결과 `$10^{16}$`, `$10^{16}$ 부근 float64 ULP=2`, 정확한 후보가 두 저장 눈금 사이에 놓인다는 관계를 보존했습니다. 직전 visual 해설에 있던 round-to-nearest ties-to-even·저장 가수 LSB 결정은 사라졌습니다.
- `precision-loss-states` HTML과 index 등록은 남아 있고 flow에서만 참조가 0이므로 숨김 후보 보존 형태는 맞습니다.
- Round 5의 rank HTML은 48개 WebP를 단일 `<img src>`에 교체하는 992,707-byte 판본이었습니다. 현재 HTML은 13,260 bytes이며 SVG 1개, `<img>`·`data:image`·프레임 배열 0개입니다. 고정 노드는 바닥·격자·x/y/z축·원점·A/B·투영선·그림자·출력 S이고, 회전 중 `projector(angle)` 결과로 기존 노드의 좌표 속성만 갱신합니다.
- 현재 rank index는 `type=interactive`, `allow-scripts`, `max_height_px=660`을 유지합니다. fixture `A=(1,1,3)`, `B=(1,1,1.5)`와 claims `same_xy=1`, `depth_gap=1.5`, `projected_gap=0`도 보존됐습니다.

## 접힘 통독 검사 (접힌 내용 없이 학습 목표에 도달하는가)

- 2.4는 collapse 0개라 접힘 통독과 전체 통독이 같습니다. 노출 산문 3,344자, visual 0개, code 2개로 추정 `3344/600 + 0 + 2×2.5 = 10.57분`입니다.
- 통독자는 `3+1→4`와 `$10^{16}+1→10^{16}$`, ULP=2, 정확한 후보의 중간 위치까지 읽습니다. 그러나 그 중간값이 왜 위 이웃 `$10^{16}+2$`가 아니라 아래 이웃 `$10^{16}$`으로 저장되는지는 본문에서 도출할 수 없습니다. 결과는 제시되지만 마지막 인과가 끊겨 있습니다.
- 같은 경로의 뒤 code 해설은 화면에 없는 `눈금자 그림`을 전제로 삼습니다. 배치 해제된 그림을 찾는 순간 코드→흡수 개념의 연결이 실제 화면 바깥 정보에 의존합니다.
- rank는 정지 최초 화면만으로 같은 `(x,y)`·다른 `z`를 읽고, `그림자`에서 공통 중심 투영을 거쳐 `겹침`에서만 S·복원 불가 결론에 도달합니다. 회전하지 않아도 핵심 판단은 성립했습니다.

## 하류 인용 보존 확인

- 2.5가 회수하는 “float로 정확히 표현되지 않는 값과 일부 연산 결과에는 반올림 오차가 생긴다”는 앵커는 2.4 도입과 마무리에 남아 있습니다. 2.6의 부동소수점 오차·수치 안정성 회수도 유지됩니다.
- 삭제된 visual 문면을 뒤 절이 직접 인용하지는 않습니다.
- 그러나 같은 2.4의 후속 `flow[11].explanation_md`가 `눈금자 그림의 작은 가수 흡수`라고 부릅니다. flow에는 visual이 0개이므로, 삭제된 화면을 부르는 하류 인용 1건이 남았습니다.
- rank의 같은 절 후반 “3D 그림에서 깊이가 다른 A와 B가 같은 그림자 S로 겹친 것”과 2.5의 rank 붕괴·2.6의 LoRA 회수는 현재 3상태가 그대로 뒷받침합니다.

## 결함 10유형 재검사

1. **본문 주장이 그림에서 거짓 — 새 거짓은 없음.** rank의 A/B 좌표와 투영은 실제 렌더·claim 계산에 일치합니다. 2.4는 그림을 노출하지 않습니다.
2. **목록 판본 어긋남 — 없음.** rank의 `3D 물체→그림자→겹침` 수·순서·문면이 버튼·story·aria-label과 일치합니다.
3. **인용 문자열이 화면에 없음 — 재발.** 2.4 code 해설의 `눈금자 그림`은 배치 해제 뒤 학습 화면에 존재하지 않습니다.
4. **결론을 가르는 변수가 화면에 없음 — rank에는 없음.** x/y/z축·격자·A/B 높이·투영선·공통 출력이 필요한 상태에서 보입니다. 2.4의 동률 결정 규칙 소실은 아래 아쉬운 점의 본문 인과 결함입니다.
5. **고정 높이·좁은 폭 잘림 — 없음.** 실제 760px body 642.20px, 360px body 463.20px로 index 660px 안이고 두 폭 모두 가로 overflow 0입니다.
6. **같은 문자열·개념 색 충돌 — 없음.** rank의 A=blue, B=ink, S=orange 역할이 세 상태와 회전 중 유지됩니다.
7. **무출처 빈도·최상급 — 새 결함 없음.** 이번 교체 text와 rank 제어는 세계에 대한 새 빈도·최상급을 만들지 않았습니다. 2.4의 기존 표현은 이번 diff 밖이라 재판정하지 않았습니다.
8. **순서 없는 것에 순서 주장 — 없음.** 다른 깊이 확인→xy 투영→공통 출력의 점진 공개에 실제 인과가 있습니다.
9. **자산 간 상호작용 — 충돌 없음.** 2.4 노출 자산 N=0이라 쌍 검사 0회, rank 절 노출 자산 N=1이라 쌍 검사 0회입니다. rank 내부 3상태의 3쌍은 선공개·색·기하 충돌이 없습니다.
10. **“반영했다”가 실제로 반영됐는가 — 부분 불일치.** rank의 생성·렌더·동작 보고는 재현됐지만, “visual 해설에만 있던 핵심을 text로 옮겨 float64 원인을 완결했다”는 보고는 동률 결정 규칙 소실과 화면 인용 잔재 때문에 성립하지 않습니다.

추가 실행 증거:

- 임시 경로 독립 생성 HTML과 저장 HTML이 SHA-256 `5db0f623af8545dab14d861baebe0192ee7192a1a46cbfa4dff90a8dbec2500f`로 byte exact였습니다.
- 저장 HTML `mathcheck`는 `1/1 통과`했습니다.
- 정적 검색에서 `<img>`, `data:image`, `rotation-frames`, Plotly/Kaleido, `FRAME_COUNT`, `Math.random`, 날짜 기반 상태, `fetch`/XHR/WebSocket, 외부 script/link는 0건이었습니다. 실제 DOM의 외부 `src`/`href` 자원도 0개였습니다.
- 실제 재생 0.7초 뒤 바닥·축 좌표는 바뀌었지만 SVG 1개·31개 자식·고정 viewBox·img 0은 유지됐습니다. pause 뒤 0.4초 동안 좌표 exact, resume 뒤 좌표 재변화, reset·state change 뒤 최초 좌표 exact를 확인했습니다.
- 360px에서 `html/body scrollWidth=360`, 제목 right=263·제어 left=270으로 겹침 0, 제어 right=351, stage right=351, readout·story까지 body 463.20px 안에 있었습니다. 760px에서도 title right=658·제어 left=665로 겹침 0이었습니다.

## 아쉬운 점

### [심각도: 중대] ULP=2의 중간 후보에서 저장 결과를 가르는 마지막 인과가 사라졌습니다

- **위치**: `sections/04-floating-point-stability.json:45`, `flow[6].body_md`
- **무엇이 아쉬운가**: text는 `$10^{16}+1$`이 `$10^{16}$`과 `$10^{16}+2$` 사이에 놓인다는 데까지 설명하고 `$10^{16}$`으로 저장된다고 선언하지만, 정확히 중간인 후보가 두 이웃 중 아래쪽을 선택하게 하는 결정 규칙은 없습니다. 직전 확정 visual 해설의 ties-to-even·저장 가수 LSB 문면은 staging 전체에서 사라졌습니다.
- **왜 문제인가**: 처음 읽는 학습자는 ULP=2만으로 두 후보 중 어느 쪽이 저장되는지 결정할 수 없습니다. 일상적인 “절반이면 올림” 직관은 오히려 `$10^{16}+2$`를 예측하므로, 화면 없이 원인을 이해하는 대신 `$10^{16}+1→10^{16}$` 결과를 예외처럼 외우게 됩니다.

### [심각도: 중대] 배치 해제된 화면을 뒤 코드 해설이 계속 호출합니다

- **위치**: `sections/04-floating-point-stability.json:68`, `flow[11].explanation_md`
- **무엇이 아쉬운가**: staging 2.4의 visual은 0개인데 code 해설은 `뒤 두 줄은 눈금자 그림의 작은 가수 흡수를 확인합니다`라고 적혀 있습니다.
- **왜 문제인가**: 학습자는 코드의 `True`·`0.0`이 어느 화면 요소와 대응하는지 찾지만 그 대상이 존재하지 않습니다. 따라서 코드가 흡수를 확인한다는 연결이 현재 주 흐름만으로 닫히지 않고, 배치 해제 전 화면을 본 사람만 자연스럽게 이어 읽을 수 있습니다.

## 남은 관찰 (PASS 사유 아님)

- Chrome 경고 로그는 확장 content script의 `MaxListenersExceededWarning`·`ObjectMultiplex`뿐이었고 자산 URL의 error/warn은 0건이었습니다.
- `img-src data:`가 rank index CSP에 남아 있으나 실제 HTML·DOM에는 이미지가 없고 외부 요청도 없어 학습 결함으로 보지 않았습니다.
- 360px에서는 SVG 내부 글자가 데스크톱보다 작아지지만 x/y/z·A/B·S와 공간 관계가 실제 캡처에서 식별됐고, 잘림이나 겹침으로 판단을 막지는 않았습니다.

## 자가신고 9묶음에 대한 판단

1. **2.4 `precision-loss-states` 참조 0·visual 0** — 일치.
2. **자산과 index 보존** — 일치. workspace 자산·항목이 존재하고 index 항목은 frontend 미러와 exact입니다.
3. **`3+1→4`, `$10^{16}+1→10^{16}$`, ULP=2 원인을 text로 완결** — 부분 불일치. 결과·ULP·중간 위치는 있으나 특정 저장 이웃을 가르는 원인이 빠졌습니다.
4. **48 WebP 교체를 폐기하고 하나의 SVG scene graph 좌표만 갱신** — 일치. source·HTML·실제 DOM에서 확인했습니다.
5. **3상태 fixture·claims·점진 공개 보존** — 일치. mathcheck와 전 상태 렌더에서 확인했습니다.
6. **우상단 2개 통합 제어와 pause/resume/reset/state-change 계약** — 일치. 각 경로를 실제 클릭해 좌표·pressed 상태로 재현했습니다.
7. **20초 유한 360°·자동재생/무한/랜덤/외부 네트워크 0** — 일치. 실제 20.5초 종료와 초기 0.5초 정지, 정적 금지 항목, DOM 외부 자원 0을 확인했습니다.
8. **결정론·mathcheck·해시·크기** — 일치. 임시 독립 생성 byte exact, `1/1 통과`, 13,260 bytes, 보고 해시를 재현했습니다.
9. **760px·360px overflow/겹침/높이와 전 상호작용 브라우저 검증** — 일치. 저자 보고의 핵심 계측값과 상태 전이를 독립 재현했습니다. 다만 이 사실은 2.4 본문 회귀를 상쇄하지 않습니다.

## 잘 된 점 (되돌리지 말 것)

- 2.4에서 `precision-loss-states` visual 참조를 정확히 0으로 만들면서 자산과 공유 index 항목을 숨김 후보로 보존한 경계를 되돌리지 말아야 합니다.
- `3+1→4`와 `$10^{16}+1→10^{16}$`의 같은 `+1` 대비, float64 ULP=2, 정확한 후보가 두 눈금 사이에 놓인다는 주 흐름 앵커를 되돌리지 말아야 합니다.
- rank의 하나뿐인 SVG, 고정 `viewBox`, 동일 바닥·격자·x/y/z축·A/B·투영·S 노드가 재생 중 좌표만 바꾸는 구조를 되돌리지 말아야 합니다. WebP/`img src` 프레임 교체로 돌아가면 안 됩니다.
- 우상단 가시 제어를 단일 `▶/Ⅱ` toggle과 `↻` reset 두 개로 제한한 계약, pause 각도 보존·resume 이어가기·reset 최초 각도+정지·state change 최초 각도+정지를 되돌리지 말아야 합니다.
- 20초 유한 한 바퀴 뒤 최초 좌표·정지로 exact 복귀하고 자동재생·무한회전·랜덤·외부 네트워크를 만들지 않는 계약을 되돌리지 말아야 합니다.
- `3D 물체→그림자→겹침`에서 A/B의 같은 xy·다른 z, 공통 중심 투영, 마지막 상태에서만 S·복원 불가를 공개하는 3단계 인과를 되돌리지 말아야 합니다.
- 360px와 desktop 모두에서 제목·제어가 겹치지 않고, 가로 overflow 0·660px 고정 높이 안·정지 첫 화면만으로 공간 관계 식별이 가능한 배치를 되돌리지 말아야 합니다.
- `A=(1,1,3)`, `B=(1,1,1.5)`, `same_xy=1`, `depth_gap=1.5`, `projected_gap=0`, 결정론 생성과 `mathcheck` 계약을 되돌리지 말아야 합니다.
